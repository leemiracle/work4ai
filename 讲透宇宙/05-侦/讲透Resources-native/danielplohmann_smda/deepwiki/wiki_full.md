# Page: SMDA Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/data/malpedia.zip](.github/workflows/data/malpedia.zip)
- [.github/workflows/scripts/count_instructions.py](.github/workflows/scripts/count_instructions.py)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [analyze.py](analyze.py)
- [profiling/README.md](profiling/README.md)
- [profiling/__init__.py](profiling/__init__.py)
- [profiling/_target.py](profiling/_target.py)
- [profiling/profile_smda.py](profiling/profile_smda.py)
- [pyproject.toml](pyproject.toml)
- [src/smda/dalvik/DalvikDisassembler.py](src/smda/dalvik/DalvikDisassembler.py)
- [src/smda/dalvik/DalvikInstructionEscaper.py](src/smda/dalvik/DalvikInstructionEscaper.py)
- [src/smda/dalvik/DalvikOpcodeDecoder.py](src/smda/dalvik/DalvikOpcodeDecoder.py)
- [tests/testAnalyzeCliRouting.py](tests/testAnalyzeCliRouting.py)
- [tests/testDalvikDisassembler.py](tests/testDalvikDisassembler.py)
- [tests/testDemangleSchemes.py](tests/testDemangleSchemes.py)
- [tests/testInstructionCounts.py](tests/testInstructionCounts.py)

</details>



## Purpose and Scope
This page covers the foundational steps for working with SMDA, including installation procedures, package dependencies defined in `pyproject.toml` [pyproject.toml:27-38](), the development workflow automated by the `Makefile` [Makefile:1-53](), global engine configuration via `SmdaConfig` [src/smda/SmdaConfig.py:7-44](), basic usage patterns for the `Disassembler` interface (`disassembleFile`, `disassembleBuffer`, `disassembleUnmappedBuffer`), and the command-line interface tools (`analyze.py` and `batch_analyze.py`).

Sources: [pyproject.toml:27-38](), [Makefile:1-53](), [src/smda/SmdaConfig.py:7-44](), [README.md:11-125]()

---

## Installation and Dependencies

SMDA is available on PyPI and requires Python 3.11 or newer [pyproject.toml:9](), [README.md:13-17](). Installation is performed via pip:

```bash
pip install smda
```

### Core Dependencies
The package metadata and dependency specifications are managed in `pyproject.toml` [pyproject.toml:27-38]():
*   `capstone` (`>=5.0.2,<6`): Handles native instruction decoding for x86/x64 and AArch64 backends [pyproject.toml:43-51](). Note that Capstone 6 renames modules/constants incompatibly, requiring version locking below 6. The floor `5.0.2` is due to `StringExtractor` requiring `CS_GRP_BRANCH_RELATIVE` (missing in 4.x) and `5.0.0.post1`/`5.0.1` importing `distutils` (removed in Python 3.12) [pyproject.toml:48-51]().
*   `lief` (`>=0.16.0`): Provides robust container format parsing for PE, ELF, and Mach-O binaries [pyproject.toml:60]().
*   `dncil` and `dnfile`: Used by the CIL backend for parsing .NET assembly metadata and bytecode [pyproject.toml:58-59]().
*   `demangle` (`==0.6.0`): Utilized for symbol demangling across binary providers [pyproject.toml:54]().
*   `purepdb` (`>=0.3.0`): Used for PDB symbol parsing [pyproject.toml:61]().

Sources: [pyproject.toml:27-62](), [README.md:11-18]()

---

## Development Workflow (`Makefile`)

Development tasks, test execution, linting, and formatting are orchestrated via the repository root `Makefile` [Makefile:1-53](). 

*   `make init`: Upgrades package tooling, installs the editable package with development extras (`.[dev]`), and configures `pre-commit` hooks [Makefile:14-17]().
*   `make test`: Executes the fast subset of the `pytest` test suite (`-m "not slow"`), keeping local feedback loops short [Makefile:37-38]().
*   `make test-all`: Runs the complete test suite including slow fixture corpora [Makefile:39-40]().
*   `make lint`: Runs `ruff check` to enforce code style and lint rules [Makefile:29]().
*   `make format`: Runs `ruff format` to automatically format code [Makefile:30]().
*   `make typecheck`: Invokes `ty` for static type verification across source files [Makefile:34]().

Sources: [Makefile:1-53]()

---

## Configuration via `SmdaConfig`

Analysis behavior is globally tuned via the `SmdaConfig` class [src/smda/SmdaConfig.py:7-44](). This configuration controls analysis timeouts, memory budgets, candidate generation queues, and backend-specific feature flags.

| Parameter | Default | Description |
|:---|:---|:---|
| `TIMEOUT` | `300` | Cooperative budget in seconds for disassembly, polled between candidates and passes [src/smda/SmdaConfig.py:31](). |
| `MAX_IMAGE_SIZE` | `100 * 1024 * 1024` | Maximum bytes to allocate during binary loading [src/smda/SmdaConfig.py:33](). |
| `STORE_BUFFER` | `False` | Embeds the raw binary buffer inside `SmdaReport` to enable data carving [src/smda/SmdaConfig.py:34-35](). |
| `CANDIDATE_QUEUE` | `"PriorityQueue"` | Selection queue for recursive function candidates (`"BracketQueue"`, `"PriorityQueue"`, or equivalents) [src/smda/SmdaConfig.py:42](). |
| `USE_ALIGNMENT` | `True` | Improves disassembly by resolving references through data flows [src/smda/SmdaConfig.py:43-44](). |
| `USE_SYMBOLS_AS_CANDIDATES` | `True` | Seeds function candidates from binary symbol tables [src/smda/SmdaConfig.py:45](). |

Sources: [src/smda/SmdaConfig.py:7-45]()

---

## Basic Usage Patterns

The primary programmatic entry point is `smda.Disassembler.Disassembler`, which exposes three core disassembly functions depending on input characteristics [README.md:25-27]().

### 1. `disassembleFile`
Processes files residing on disk by leveraging `LIEF` loaders to parse container headers, map sections into virtual memory, and configure the appropriate architecture backend [README.md:27]().
```python
from smda.Disassembler import Disassembler

disassembler = Disassembler()
report = disassembler.disassembleFile("/bin/cat")
print(report)
```

### 2. `disassembleBuffer`
Processes mapped memory dumps where container headers (PE/ELF) are preserved. If the architecture is omitted, SMDA infers it via instruction pattern heuristics [README.md:81-94]().
```python
report = disassembler.disassembleBuffer(data_buffer, base_addr=0x400000)
```

### 3. `disassembleUnmappedBuffer`
Evaluates raw code blobs (such as shellcode or isolated memory sections) that lack container headers [README.md:80-94]().
```python
report = disassembler.disassembleUnmappedBuffer(raw_bytes, architecture="intel", bitness=64)
```

Sources: [README.md:20-94](), [src/smda/Disassembler.py:68-146]()

---

## CLI Tools and Batch Analysis

SMDA provides command-line interfaces for both single-binary evaluation and large-scale corpus processing.

### `analyze.py`
The `analyze.py` script [analyze.py:131-252]() is a command-line tool for disassembling a single file or memory dump. It automatically detects container formats (PE, ELF, Mach-O, Delphi KB, DEX) and maps them, unless a base address (`-a/--base_addr`) or entry point (`-i/--oep`) is provided, which forces raw buffer mode [README.md:104-108](). The script also supports specifying the architecture (`-r/--architecture`), bitness (`-b/--bitness`), and an optional PDB path (`-d/--pdb_path`) for enhanced disassembly [README.md:109-111]().

The `shouldParseHeader` function [analyze.py:25-44]() determines whether to treat the input as a container file or a raw buffer. It checks for explicit `parse_header` arguments, `base_addr` or `oep` arguments, or a base address embedded in the filename (e.g., `_0x<addr>`) [analyze.py:35-40](). If none of these conditions force raw mode, it iterates through registered `FileLoader` instances to see if any loader recognizes the buffer as a compatible container format [analyze.py:41-44](). For PE files, it specifically checks for the `PE\0\0` signature at the `e_lfanew` offset to avoid misinterpreting shellcode starting with `MZ` [analyze.py:42](), [analyze.py:47-51]().

```bash
$ python analyze.py /path/to/sample -o report.smda
```

### `batch_analyze.py`
The `batch_analyze.py` script is a multiprocessing runner for analyzing binary corpora. It leverages batch processor utilities to distribute tasks using the `spawn` start method, preventing worker state corruption. Key options include:
*   `-w/--workers`: Specifies the number of parallel workers.
*   `-c/--resume`: Skips inputs for which a report already exists.
*   `-m/--max_tasks_per_child`: Recycles workers after processing N files.
*   `-t/--timeout`: Sets a per-file analysis timeout.

```bash
$ python batch_analyze.py /path/to/corpus -o /path/to/reports
```

Sources: [README.md:95-125](), [analyze.py:131-252](), [analyze.py:25-44](), [analyze.py:47-51](), [tests/testAnalyzeCliRouting.py:38-56]()

---

## Data Flow and Code Entities

### Disassembly Initialization Flow
This diagram maps the natural language concept of initiating analysis to the concrete Python classes and methods responsible for loading and dispatching backends.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserScriptOrCLI"]
        B["InputBinaryOrMemoryDump"]
    end

    subgraph "CodeEntitySpace"
        A --> C["smda.Disassembler.Disassembler"]
        B --> D["smda.utility.FileLoader.FileLoader"]
        C -- "disassembleFile(path)" --> D
        C -- "disassembleBuffer(buffer, base_addr)" --> G["smda.RecursiveDisassembler.RecursiveDisassembler"]
        C -- "disassembleUnmappedBuffer(buffer, arch, bitness)" --> G
        D -- "loadFile(path)" --> E["smda.utility.PeFileLoader.PeFileLoader"]
        D -- "loadFile(path)" --> F["smda.utility.ElfFileLoader.ElfFileLoader"]
        D -- "loadFile(path)" --> I["smda.utility.DexFileLoader.DexFileLoader"]
        D -- "returns BinaryInfo" --> G
        G -- "analyzeBuffer(BinaryInfo)" --> H["smda.Intel.IntelBackend"]
        G -- "analyzeBuffer(BinaryInfo)" --> J["smda.AArch64.AArch64Backend"]
        G -- "analyzeBuffer(BinaryInfo)" --> K["smda.dalvik.DalvikDisassembler.DalvikDisassembler"]
    end
```
Sources: [README.md:25-27](), [src/smda/Disassembler.py:1-50](), [src/smda/utility/FileLoader.py:1-40](), [src/smda/dalvik/DalvikDisassembler.py:1-23]()

### CLI `analyze.py` Execution Flow
This diagram illustrates the flow of execution when using the `analyze.py` command-line tool, from argument parsing to the final disassembly report.

```mermaid
graph TD
    subgraph "User Interaction"
        A["Command Line Input"]
    end

    subgraph "analyze.py Script"
        A --> B["argparse.ArgumentParser"]
        B --> C["readFileContent(input_path)"]
        C --> D["shouldParseHeader(buffer, args)"]
        D -- "True (parse header)" --> E["Disassembler().disassembleFile(input_path, buffer=file_content)"]
        D -- "False (raw buffer)" --> F["parseBaseAddrFromArgs(args)"]
        D -- "False (raw buffer)" --> G["parseOepFromArgs(args)"]
        F --> H["Disassembler().disassembleBuffer(file_content, base_addr, oep, architecture, bitness)"]
        G --> H
        E --> I["SmdaReport"]
        H --> I
        I --> J["_printDalvikSummary(report, output_path, input_filename)"]
        I --> K["report.toFile(output_path)"]
    end
```
Sources: [analyze.py:131-252](), [analyze.py:123-127](), [analyze.py:25-44](), [analyze.py:54-68](), [analyze.py:70-78](), [analyze.py:80-115]()

---

# Page: SmdaConfig Reference

# SmdaConfig Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/smda/SmdaConfig.py](src/smda/SmdaConfig.py)
- [src/smda/__init__.py](src/smda/__init__.py)

</details>



## Purpose and Scope

The `SmdaConfig` class serves as the central configuration hub for the SMDA disassembler. It defines parameters that control the recursive disassembly pipeline, cooperative execution budgets, memory safeguards, post-disassembly graph metrics, and version compatibility thresholds. These settings enable users to tune the balance between analysis thoroughness, execution speed, and memory consumption. Configuration objects are instantiated and passed directly to the `Disassembler` or architecture backends.

Sources: [src/smda/SmdaConfig.py:7-18]()

---

## Core Disassembly Pipeline Controls

These parameters govern the behavior of the `RecursiveDisassembler` and the multi-pass candidate evaluation strategy.

### TIMEOUT
* **Default:** `300` (seconds)
* **Description:** A cooperative execution budget for disassembly tasks. The engine polls this timer between function candidates, between analysis passes, every 256 basic blocks within a function and between tailcall resolutions.
* **Implementation:** The verdict latches the first time it trips, so a function the budget cut short is not re-promoted by a later pass; work already in flight still finishes, so a run overshoots rather than being cut off; 0 disables it.

Sources: [src/smda/SmdaConfig.py:25-32]()

### CONFIDENCE_THRESHOLD
* **Default:** `0.0`
* **Description:** The minimum heuristic score required for a function candidate discovered during gap analysis to be accepted and enqueued for recursive analysis. Heuristic candidates discovered in Phase 1 bypass this threshold.
* **Implementation:** Acts as a gatekeeper for candidate promotion in the candidate manager queue.

Sources: [src/smda/SmdaConfig.py:43-46]()

### RESOLVE_TAILCALLS
* **Default:** `False`
* **Description:** Promotes jump targets that leave a function's boundaries into new function candidates during a post-gap analysis pass.
* **Impact:** Enabling this increases function recovery in heavily optimized binaries (e.g., Go binaries or tail-call heavy C++ code). On standard corpora, it can recover additional functions while increasing runtime significantly. It is ignored by the managed CIL and Dalvik backends.

Sources: [src/smda/SmdaConfig.py:39-41]()

### USE_ELF_FDE_INTERIOR_GAPS
* **Default:** `True` (enabled by default)
* **Description:** Restricts the gap scan from promoting candidates located inside function ranges explicitly declared by ELF `.eh_frame` FDE (Frame Description Entry) headers, unless specific exception rules apply.

Sources: [src/smda/SmdaConfig.py:81-105]()

---

## Post-Disassembly CFG Metrics

These configuration flags toggle the calculation of graph-theoretic properties and cryptographic hashing on recovered functions during final report generation.

| Parameter | Default | Description | Performance Cost |
| :--- | :--- | :--- | :--- |
| `CALCULATE_HASHING` | `True` | Generates PIC (Position Independent Code) and Opcode hashes (`getPicHash`, `getOpcHash`) for functions. | ~10.0% of total calls |
| `CALCULATE_NESTING` | `True` | Computes the maximum nesting depth of control flow structures within basic blocks. | ~4.6% of total calls |
| `CALCULATE_SCC` | `True` | Identifies Strongly Connected Components (loops) using Tarjan's algorithm. | ~3.2% of total calls |

Sources: [src/smda/SmdaConfig.py:39-45]()

---

## Memory Safeguards and Performance Limits

SMDA enforces strict upper bounds to prevent resource exhaustion and Out-Of-Memory (OOM) failures when processing pathological, malformed, or massive binary inputs.

### MAX_FUNCTION_CANDIDATES
* **Default:** `200000`
* **Description:** Bounds the maximum number of function entry point candidates tracked simultaneously by the `FunctionCandidateManager`. This prevents memory exhaustion on junk buffers or binaries with excessive false-positive candidate generation.

Sources: [src/smda/SmdaConfig.py:43-46]()

### MAX_IMAGE_SIZE
* **Default:** `100 * 1024 * 1024` (100 MB)
* **Description:** The maximum allowable buffer size in bytes allocated during binary loading via `FileLoader`. This prevents OOM exceptions when LIEF parses malformed headers specifying inflated section boundaries.

Sources: [src/smda/SmdaConfig.py:33-34]()

### STORE_BUFFER
* **Default:** `False`
* **Description:** When set to `True`, embeds the raw binary buffer inside the generated `SmdaReport`. This is required if downstream tools need to carve data strings or raw constants directly using report references.

Sources: [src/smda/SmdaConfig.py:35-36]()

### ESCAPER_DOWNWARD_COMPATIBILITY
* **Default:** `"5.0.2"`
* **Description:** A string version marker utilized by downstream indexing systems (such as MCRIT) to detect stale report shingles. Bumping the instruction escaper logic across architecture backends requires updating this version constant. This constant versions the escaped-operand form that escaped-block shingles and minhashes are built from.

Sources: [src/smda/SmdaConfig.py:9-15](), [CHANGELOG.md:16-16]()

---

## Architectural Configuration Mapping

The following diagram bridges natural language configuration parameters to their concrete code entities and subsystems within the codebase, demonstrating how configuration state propagates into execution handlers.

**Diagram: Configuration-to-Subsystem Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigParam1["DisassemblyTimeout"]
        ConfigParam2["MaxImageSize"]
        ConfigParam3["StoreBuffer"]
        ConfigParam4["EscaperCompatibility"]
        ConfigParam5["UseAlignment"]
        ConfigParam6["UseSymbolsAsCandidates"]
        ConfigParam7["UsePeArm64PdataCandidates"]
        ConfigParam8["UseAArch64BtiTargetType"]
        ConfigParam9["UsePeX64PdataEnds"]
        ConfigParam10["UseArmExidxCandidates"]
        ConfigParam11["UsePeArmPdataCandidates"]
    end

    subgraph "CodeEntitySpace"
        SC["SmdaConfig"]
        RD["RecursiveDisassembler"]
        FL["FileLoader"]
        SR["SmdaReport"]
        IntelBackend["IntelDisassembler"]
        AArch64Backend["AArch64Disassembler"]
        ArmBackend["ArmDisassembler"]
    end

    ConfigParam1 -->|Sets| SC
    ConfigParam2 -->|Sets| SC
    ConfigParam3 -->|Sets| SC
    ConfigParam4 -->|Sets| SC
    ConfigParam5 -->|Sets| SC
    ConfigParam6 -->|Sets| SC
    ConfigParam7 -->|Sets| SC
    ConfigParam8 -->|Sets| SC
    ConfigParam9 -->|Sets| SC
    ConfigParam10 -->|Sets| SC
    ConfigParam11 -->|Sets| SC

    SC --> RD
    SC --> FL
    SC --> SR
    SC --> IntelBackend
    SC --> AArch64Backend
    SC --> ArmBackend
```
Sources: [src/smda/SmdaConfig.py:25-105]()

---

## Pipeline Execution Control Flow

This diagram illustrates how specific `SmdaConfig` toggles dictate execution paths through the analysis pipeline, connecting configuration parameters directly to their evaluation points in `Disassembler` and `RecursiveDisassembler`.

**Diagram: Pipeline Steering via Configuration**
```mermaid
graph TD
    Start["Disassembler.disassembleBuffer"] --> Load["FileLoader.parse"]
    Load --> CheckSize{"MAX_IMAGE_SIZE Exceeded?"}
    CheckSize -- "Yes" --> Abort["RaiseAllocationError"]
    CheckSize -- "No" --> InitManager["FunctionCandidateManager.init"]
    
    InitManager --> Phase1["Phase1HeuristicDiscovery"]
    Phase1 --> GapPhase["Phase2GapScan"]
    
    GapPhase --> CheckPdataArm64{"USE_PE_ARM64_PDATA_CANDIDATES?"}
    CheckPdataArm64 -- "Yes" --> SeedArm64Pdata["Seed AArch64 Candidates from .pdata"]
    SeedArm64Pdata --> CheckBtiTargetType{"USE_AARCH64_BTI_TARGET_TYPE?"}
    CheckPdataArm64 -- "No" --> CheckBtiTargetType
    
    CheckBtiTargetType -- "Yes" --> FilterBtiJ["Filter 'bti j' as entries"]
    FilterBtiJ --> CheckArmExidx{"USE_ARM_EXIDX_CANDIDATES?"}
    CheckBtiTargetType -- "No" --> CheckArmExidx

    CheckArmExidx -- "Yes" --> SeedArmExidx["Seed ARM Candidates from .ARM.exidx"]
    SeedArmExidx --> CheckPeArmPdata{"USE_PE_ARM_PDATA_CANDIDATES?"}
    CheckArmExidx -- "No" --> CheckPeArmPdata

    CheckPeArmPdata -- "Yes" --> SeedPeArmPdata["Seed ARM Candidates from PE .pdata"]
    SeedPeArmPdata --> CheckPdataX64{"USE_PE_X64_PDATA_ENDS?"}
    CheckPeArmPdata -- "No" --> CheckPdataX64
    
    CheckPdataX64 -- "Yes" --> SplitX64Pdata["Force splits at x64 .pdata EndAddresses"]
    SplitX64Pdata --> PostAnalysis["PostDisassemblyMetricsCalculation"]
    CheckPdataX64 -- "No" --> PostAnalysis
    
    PostAnalysis --> CalculateHashing["CALCULATE_HASHING?"]
    PostAnalysis --> CalculateNesting["CALCULATE_NESTING?"]
    PostAnalysis --> CalculateSCC["CALCULATE_SCC?"]
    
    CalculateHashing --> Finalize["SmdaReportGeneration"]
    CalculateNesting --> Finalize
    CalculateSCC --> Finalize
```
Sources: [src/smda/SmdaConfig.py:32-34](), [src/smda/SmdaConfig.py:45-105]()

---

# Page: Core Disassembly Engine

# Core Disassembly Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/FunctionCandidateManager.py](src/smda/common/FunctionCandidateManager.py)
- [src/smda/common/RecursiveDisassembler.py](src/smda/common/RecursiveDisassembler.py)
- [tests/testCandidateSafeguards.py](tests/testCandidateSafeguards.py)
- [tests/testFailedGapResume.py](tests/testFailedGapResume.py)
- [tests/testFdeInteriorGaps.py](tests/testFdeInteriorGaps.py)

</details>



The **Core Disassembly Engine** is the central orchestration layer of SMDA. It implements an architecture-agnostic recursive disassembly strategy that balances thoroughness with performance. The engine is designed to recover Control Flow Graphs (CFGs) from potentially messy inputs like memory dumps, where standard file headers might be missing or corrupted.

The primary entry point for this subsystem is the `RecursiveDisassembler` class [src/smda/common/RecursiveDisassembler.py:33-41](), which manages the lifecycle of disassembly across three distinct analysis passes.

Sources: [src/smda/common/RecursiveDisassembler.py:33-41]()

## Pipeline Architecture

The disassembly process is structured as a multi-pass pipeline managed by `RecursiveDisassembler` [src/smda/common/RecursiveDisassembler.py:33-41](). It coordinates between architecture-specific backends and high-level analysis components.

### Analysis Passes
1.  **Heuristic Pass:** Seeds initial function candidates based on entry points, exports, and known prologues via `FunctionCandidateManager` [src/smda/common/FunctionCandidateManager.py:29-35]().
2.  **Gap Pass:** Scans unassigned bytes between identified functions to find missed code, using architecture-specific sequences.
3.  **Tailcall Pass:** Refines function boundaries by identifying tail-call patterns that might otherwise be misidentified as jumps within a single function via `TailcallAnalyzer` [src/smda/common/RecursiveDisassembler.py:23-23]().

For a deep dive into the orchestration logic, analysis budgets, and gap reversion, see [RecursiveDisassembler and Analysis Pipeline](#2.1).

### The Orchestration Flow
The following diagram illustrates how the engine moves from raw binary data to a structured `DisassemblyResult`, bridging natural concepts to their corresponding code entities.

**Orchestration Flow from Binary to Disassembly Result**
```mermaid
graph TD
    InputBinary["Input Binary Data"] --> RecursiveDisassembler_analyzeBuffer["RecursiveDisassembler.analyzeBuffer()"]

    subgraph "RecursiveDisassembler Orchestration"
        RecursiveDisassembler_analyzeBuffer --> HeuristicPass["Heuristic Pass (FunctionCandidateManager)"]
        HeuristicPass --> GapPass["Gap Pass (Scan Unassigned Bytes)"]
        GapPass --> TailcallPass["Tailcall Pass (TailcallAnalyzer)"]
    end

    subgraph "Per-Function Analysis & Aggregation"
        HeuristicPass --> FunctionAnalysisState["FunctionAnalysisState (per function)"]
        FunctionAnalysisState --> ArchBackend["ArchBackend"]
        ArchBackend --> DisassemblyResult["DisassemblyResult (global aggregation)"]
    end

    DisassemblyResult --> SmdaReport["SmdaReport (Final Output)"]
```
Sources: [src/smda/common/RecursiveDisassembler.py:33-66](), [src/smda/DisassemblyResult.py:76-90](), [src/smda/common/FunctionCandidateManager.py:29-35]()

## Key Components

### RecursiveDisassembler
The `RecursiveDisassembler` is the primary driver [src/smda/common/RecursiveDisassembler.py:33-41](). It is responsible for:
*   Managing `LabelProvider` plugins for API and symbol resolution [src/smda/common/RecursiveDisassembler.py:68-89]().
*   Enforcing the analysis budget to prevent OOM or infinite loops on malformed binaries [src/smda/common/analysis_budget.py:9-9]().
*   Interfacing with the `ArchBackend` to perform instruction classification and jump table analysis [src/smda/common/RecursiveDisassembler.py:37-41]().

For details, see [RecursiveDisassembler and Analysis Pipeline](#2.1).

Sources: [src/smda/common/RecursiveDisassembler.py:9-66](), [src/smda/common/RecursiveDisassembler.py:68-89](), [src/smda/common/analysis_budget.py:9-9]()

### FunctionAnalysisState and DisassemblyResult
The `FunctionAnalysisState` tracks the state of a *single* function during its recursive traversal [src/smda/common/FunctionAnalysisState.py:20-30](). It maintains the `block_queue`, tracks `processed_bytes` to detect collisions, and manages the reconstruction of basic blocks [src/smda/common/FunctionAnalysisState.py:33-43](). Architecture-specific subclasses such as `FunctionAnalysisState` for Intel [src/smda/intel/FunctionAnalysisState.py:13-17](), Dalvik [src/smda/dalvik/DalvikFunctionAnalysisState.py:29-36](), and CIL [src/smda/cil/FunctionAnalysisState.py:9-17]() adapt block boundary rules.

The `DisassemblyResult` acts as the global aggregator [src/smda/DisassemblyResult.py:76-90](), storing the cumulative findings of the disassembler, including the `code_map`, `data_map`, `function_borders`, and cross-references [src/smda/DisassemblyResult.py:84-119](). For details on state lifecycle, collision detection, and architecture subclasses, see [FunctionAnalysisState and DisassemblyResult](#2.2).

### State and Aggregation Architecture
The following diagram shows how individual function states aggregate into the global result container.

**Function State to Disassembly Aggregation**
```mermaid
graph TD
    subgraph "Per-Function Analysis State"
        FunctionAnalysisState_Instance["FunctionAnalysisState"]
        FunctionAnalysisState_Instance -->|addInstruction()| InstructionTracking["Instruction Tracking (processed_bytes)"]
        FunctionAnalysisState_Instance -->|addCodeRef()| CodeReferences["Code References (code_refs_from)"]
        FunctionAnalysisState_Instance -->|finalizeAnalysis()| DisassemblyResult_Aggregator
    end

    subgraph "Global Disassembly Aggregator"
        DisassemblyResult_Aggregator["DisassemblyResult"]
        DisassemblyResult_Aggregator -->|stores| SmdaFunction_Collection["Collection of SmdaFunction objects"]
        DisassemblyResult_Aggregator -->|manages| CodeMap["MemoryMap (ins2fn)"]
        DisassemblyResult_Aggregator -->|manages| DataMap["DataMap (data_map)"]
    end
```
Sources: [src/smda/common/FunctionAnalysisState.py:20-55](), [src/smda/DisassemblyResult.py:76-119]()

## Data & Reference Tracking

The engine distinguishes between code and data through active reference tracking. Architecture backends use regex-based operand analysis to identify absolute memory references and book them as data in the `FunctionAnalysisState` [src/smda/common/FunctionAnalysisState.py:51-55]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `block_queue` | Addresses waiting to be disassembled as new blocks. | [src/smda/common/FunctionAnalysisState.py:33-33] |
| `instruction_start_bytes` | Set of addresses where valid instructions begin. | [src/smda/common/FunctionAnalysisState.py:40-40] |
| `jump_targets` | Targets of CFG redirection (used for block boundary detection). | [src/smda/common/FunctionAnalysisState.py:44-44] |
| `data_refs` | Tracked references to non-executable memory regions. | [src/smda/common/FunctionAnalysisState.py:52-52] |

Sources: [src/smda/common/FunctionAnalysisState.py:20-55]()

## Post-Disassembly Analysis
Once the recursive traversal is complete, SMDA performs higher-level graph analysis and candidate scoring:
*   **Function Candidate Management:** Prioritizing and scoring potential function starts using `FunctionCandidateManager`, supporting candidate queues, scoring tiers, and safeguards like `MAX_FUNCTION_CANDIDATES`. For details, see [Function Candidate Management](#2.3).
*   **CFG Metrics:** Construction of Lengauer-Tarjan dominator trees and Tarjan Strongly Connected Components (SCC) identification to calculate nesting depth and loop structures in `SmdaFunction`. For details, see [CFG Metrics: Dominator Trees, SCC, and Nesting Depth](#2.4).

Sources: [src/smda/common/RecursiveDisassembler.py:1-66](), [src/smda/common/FunctionAnalysisState.py:20-30](), [src/smda/DisassemblyResult.py:76-90]()

---

# Page: RecursiveDisassembler and Analysis Pipeline

# RecursiveDisassembler and Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/FunctionCandidateManager.py](src/smda/common/FunctionCandidateManager.py)
- [src/smda/common/RecursiveDisassembler.py](src/smda/common/RecursiveDisassembler.py)
- [src/smda/common/arch/ArchBackend.py](src/smda/common/arch/ArchBackend.py)
- [tests/testCandidateSafeguards.py](tests/testCandidateSafeguards.py)
- [tests/testFailedGapResume.py](tests/testFailedGapResume.py)
- [tests/testFdeInteriorGaps.py](tests/testFdeInteriorGaps.py)
- [tests/testGapScanTimeout.py](tests/testGapScanTimeout.py)

</details>



This page provides a deep architectural dive into the `RecursiveDisassembler` [src/smda/common/RecursiveDisassembler.py:33-41]() and the overarching analysis pipeline in SMDA. It covers buffer and function analysis entry points, the three-pass traversal strategy, budget enforcement, the pluggable label/symbol resolution architecture, and gap function reversion/resume mechanics.

---

## 1. Analysis Orchestration: `analyzeBuffer` and `analyzeFunction`

The `RecursiveDisassembler` acts as the architecture-agnostic core orchestrator for control-flow graph (CFG) recovery [src/smda/common/RecursiveDisassembler.py:33-41](). It delegates format parsing and raw byte access to `BinaryInfo` and architecture-specific behaviors (such as instruction decoding and classification) to an injected `ArchBackend` [src/smda/common/arch/ArchBackend.py:1-23]().

- **`analyzeBuffer(binary_info)`**: Initializes label providers via `_updateLabelProviders()` [src/smda/common/RecursiveDisassembler.py:102-111](), instantiates the candidate manager (`fc_manager`), and coordinates the iterative execution of analysis passes until queues are exhausted or the analysis budget is tripped.
- **`analyzeFunction(start_address)`**: Instantiates a `FunctionAnalysisState` for the target address [src/smda/common/arch/ArchBackend.py:48-50](), performs recursive basic block extraction via Capstone, evaluates conditional and unconditional branches, checks for tailcalls, and commits or reverts blocks into the global `DisassemblyResult` [src/smda/common/RecursiveDisassembler.py:33-41]().

Sources:
- `src/smda/common/RecursiveDisassembler.py:33-41`
- `src/smda/common/RecursiveDisassembler.py:102-111`
- `src/smda/common/arch/ArchBackend.py:1-50`

---

## 2. The Three Analysis Passes

SMDA employs a cooperative, multi-pass strategy coordinated by the `RecursiveDisassembler` and architecture-specific subclasses of `FunctionCandidateManager` [src/smda/common/FunctionCandidateManager.py:29-34]() to ensure high recall without unbounded traversal.

1. **Pass 1: Heuristic & Reference Pass**: The `FunctionCandidateManager` populates the initial priority queue using high-confidence seeds: exported symbols, exception directory records (`.pdata`, `.eh_frame`), architecture-specific function prologues, and code cross-references [src/smda/common/FunctionCandidateManager.py:77-97]().
2. **Pass 2: Gap Analysis Pass**: Once candidate queues are exhausted, the engine runs a gap analysis pass via `nextGapCandidate()` [src/smda/common/arch/ArchBackend.py:1-46](). It scans unanalyzed byte ranges between recovered functions for instruction alignment and padding-delimited entry points.
3. **Pass 3: Tailcall Analysis Pass**: Managed by the `TailcallAnalyzer`, the final pass evaluates unresolved or conditional/unconditional tail-calls (`JMP` instructions pointing outside current function boundaries) to discover secondary function entries [src/smda/common/RecursiveDisassembler.py:23-23]().

### Pipeline Architecture Diagram
This diagram bridges natural language traversal concepts to concrete code entities in `RecursiveDisassembler` and `FunctionCandidateManager`.

**RecursiveDisassembler and Pipeline Flow**
```mermaid
graph TD
    Start["RecursiveDisassembler.analyzeBuffer()"] --> UpdateLabels["RecursiveDisassembler._updateLabelProviders()"]
    UpdateLabels --> InitMgr["FunctionCandidateManager.init()"]
    InitMgr --> Locate["FunctionCandidateManager.locateCandidates()"]
    Locate --> Pass1["Pass 1: Heuristic Traversal<br/>(RecursiveDisassembler.analyzeFunction)"]
    
    subgraph "Recursive Traversal Loop"
        Pass1 --> NextCand["FunctionCandidateManager.getNextFunctionStartCandidate()"]
        NextCand -->|Candidate Found| AnalyzeFn["RecursiveDisassembler.analyzeFunction()"]
        AnalyzeFn --> Pass1
    end

    NextCand -->|Queue Empty| Pass2["Pass 2: Gap Analysis<br/>(FunctionCandidateManager.nextGapCandidate)"]
    Pass2 -->|New Gap Candidates| NextCand
    Pass2 -->|No Gaps| Pass3["Pass 3: Tailcall Analysis<br/>(TailcallAnalyzer.analyze)"]
    
    Pass3 -->|New Tailcall Targets| NextCand
    Pass3 -->|Complete| Finish["Finalize DisassemblyResult"]
```
Sources:
- `src/smda/common/RecursiveDisassembler.py:33-41`
- `src/smda/common/FunctionCandidateManager.py:77-97`
- `src/smda/common/TailcallAnalyzer.py:23-23`

---

## 3. Analysis Budget and Safeguards

To prevent infinite loops, memory explosion, or excessive runtimes on obfuscated or extremely large binaries, the pipeline implements strict budget and timeout mechanisms:

*   **Timeout Latching**: The function `analysisTimeoutTripped` monitors wall-clock limits and callback functions (`_cb_analysis_timeout`) [src/smda/common/analysis_budget.py:9-9](). Once tripped, `DisassemblyResult.analysis_timeout` is set to `True`, aborting subsequent traversal passes.
*   **Polling Intervals**: Long-running scans (such as gap scans over unmapped memory or padding blocks) periodically check the timeout status every `_TIMEOUT_POLL_BLOCKS` (e.g., `256` blocks) [src/smda/common/RecursiveDisassembler.py:30-30]() or interval bytes [tests/testGapScanTimeout.py:55-59]().
*   **Candidate Caps**: `MAX_FUNCTION_CANDIDATES` bounds registry growth in binaries with pathological control flow structures [tests/testCandidateSafeguards.py:83-90]().

Sources:
- `src/smda/common/analysis_budget.py:9-9`
- `src/smda/common/RecursiveDisassembler.py:30-30`
- `tests/testGapScanTimeout.py:55-59`
- `tests/testCandidateSafeguards.py:83-90`

---

## 4. Label Provider Plugin Architecture

The `RecursiveDisassembler` delegates symbol and API resolution to a pluggable provider architecture registered via `_addLabelProviders()` and `_registerLabelProvider()` [src/smda/common/RecursiveDisassembler.py:70-91]().

| Provider Category | Representative Classes | Role |
| :--- | :--- | :--- |
| **API Resolvers** | `WinApiResolver`, `ElfApiResolver` | Resolves IAT/GOT import slots to DLL/SO names and API strings [src/smda/common/RecursiveDisassembler.py:71-72](). |
| **Language Providers** | `GoSymbolProvider`, `RustSymbolProvider`, `DelphiKbSymbolProvider` | Extracts and demangles language-specific metadata (`pclntab`, Delphi symbol tables) [src/smda/common/RecursiveDisassembler.py:74-78](). |
| **Format Providers** | `PeSymbolProvider`, `ElfSymbolProvider`, `MachoSymbolProvider`, `PdbSymbolProvider` | Parses native symbol tables and external PDB files [src/smda/common/RecursiveDisassembler.py:80-83](). |

### Symbol Resolution Data Flow
This diagram maps abstract symbol resolution concepts to concrete methods and caches inside `RecursiveDisassembler`.

**Symbol and API Resolution Flow**
```mermaid
graph LR
    ReqSym["RecursiveDisassembler.resolveSymbol()"] --> CacheCheck["RecursiveDisassembler._symbol_cache"]
    CacheCheck -->|Miss| ActiveSym["RecursiveDisassembler.active_symbol_providers"]
    ActiveSym --> ProviderGet["PdbSymbolProvider.getSymbol() / GoSymbolProvider.getSymbol()"]

    ReqApi["RecursiveDisassembler.resolveApi()"] --> ApiCache["RecursiveDisassembler._api_cache"]
    ApiCache -->|Miss| ActiveApi["RecursiveDisassembler.active_api_providers"]
    ActiveApi --> ApiGet["WinApiResolver.getApi() / ElfApiResolver.getApi()"]
```
Sources:
- `src/smda/common/RecursiveDisassembler.py:70-91`
- `src/smda/common/RecursiveDisassembler.py:123-150`

---

## 5. Gap Function Reversion and Resume Mechanism

During the Gap Analysis pass, candidate functions that fail verification or conflict with higher-confidence functions undergo reversion and ownership adjustment in the `DisassemblyResult` and `FunctionAnalysisState`.

Additionally, architecture-specific managers implement intelligent gap resumption via `_failedGapResumeTarget()` [tests/testFailedGapResume.py:76-77](). When a gap candidate fails, the engine searches within a bounded window for compiler padding sequences (`0xCC`, `0x90`) to locate the true aligned function entry point immediately following the padding [tests/testFailedGapResume.py:74-77](). This prevents the gap scan from stalling on embedded data tables or misinterpreting padding.

Furthermore, `USE_ELF_FDE_INTERIOR_GAPS` configuration parameters and `.eh_frame` FDE range decoders ensure that switch-case labels or instructions embedded inside declared function ranges are correctly suppressed from triggering false positive gap candidates [tests/testFdeInteriorGaps.py:49-62]().

Sources:
- `tests/testFailedGapResume.py:74-77`
- `tests/testFdeInteriorGaps.py:49-62`

---

# Page: FunctionAnalysisState and DisassemblyResult

# FunctionAnalysisState and DisassemblyResult

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/DisassemblyResult.py](src/smda/DisassemblyResult.py)
- [src/smda/cil/FunctionAnalysisState.py](src/smda/cil/FunctionAnalysisState.py)
- [src/smda/common/FunctionAnalysisState.py](src/smda/common/FunctionAnalysisState.py)
- [src/smda/dalvik/DalvikFunctionAnalysisState.py](src/smda/dalvik/DalvikFunctionAnalysisState.py)
- [src/smda/intel/FunctionAnalysisState.py](src/smda/intel/FunctionAnalysisState.py)
- [tests/testDisassemblerCollector.py](tests/testDisassemblerCollector.py)
- [tests/testDisassemblyResultRefs.py](tests/testDisassemblyResultRefs.py)
- [tests/testFunctionAnalysisState.py](tests/testFunctionAnalysisState.py)
- [tests/testIntegration.py](tests/testIntegration.py)

</details>



## Purpose and Scope

This page details the state management and data aggregation layers used during the recursive disassembly pipeline. It covers `FunctionAnalysisState` and its architecture-specific subclasses (`smda.intel.FunctionAnalysisState`, `smda.dalvik.DalvikFunctionAnalysisState`, and `smda.cil.FunctionAnalysisState`), which manage instruction traversal, basic block queueing, collision detection, and architecture-specific block boundary rules for individual functions `[src/smda/common/FunctionAnalysisState.py:1-7](), [src/smda/intel/FunctionAnalysisState.py:1-6](), [src/smda/dalvik/DalvikFunctionAnalysisState.py:1-5](), [src/smda/cil/FunctionAnalysisState.py:1-3]()`. Additionally, it covers `DisassemblyResult`, the central aggregator for all recovered functions, blocks, instructions, references, and metadata across an entire binary `[src/smda/DisassemblyResult.py:7-52]()`.

Sources: `[src/smda/common/FunctionAnalysisState.py:1-7]`, `[src/smda/intel/FunctionAnalysisState.py:1-6]`, `[src/smda/dalvik/DalvikFunctionAnalysisState.py:1-5]`, `[src/smda/cil/FunctionAnalysisState.py:1-3]`, `[src/smda/DisassemblyResult.py:7-52]`

---

## FunctionAnalysisState

`FunctionAnalysisState` is an architecture-neutral base class that coordinates the analysis lifecycle of a single function candidate `[src/smda/common/FunctionAnalysisState.py:30-70]()`. It tracks control flow graph (CFG) construction, instruction streams, references, and collision indicators.

### Core Mechanics & Responsibilities
*   **Block Queue & Traversal**: Analysis begins at `start_addr`. Discovered control flow targets and branch destinations are queued via `addBlockToQueue()` and retrieved via `chooseNextBlock()` `[src/smda/common/FunctionAnalysisState.py:71-85]()`.
*   **Instruction Tracking**: Decoded instructions are registered through `addInstruction()`, updating `processed_bytes`, instruction boundaries, and conditional/unconditional fall-through references `[src/smda/common/FunctionAnalysisState.py:93-105]()`.
*   **Collision Detection**: The state maintains `processed_bytes` and evaluates overlapping constraints via flags like `has_collision` and `colliding_addresses` to prevent code/data corruption or invalid overlaps `[src/smda/common/FunctionAnalysisState.py:43-61]()`.
*   **Backtracking**: Analyzers can inspect preceding instructions using `backtrackInstructions()` to gather context for heuristics like jump tables or indirect calls `[src/smda/common/FunctionAnalysisState.py:157-166]()`.
*   **Reference Management**: Code and data cross-references are managed via `addCodeRef()`, `removeCodeRef()`, and `addDataRef()` `[src/smda/common/FunctionAnalysisState.py:108-156]()`.

Sources: `[src/smda/common/FunctionAnalysisState.py:30-167]`

---

## Architecture-Specific Subclasses

Target architectures define customized basic block termination rules and instruction classification sets by extending or sub-classing the analysis state logic.

| Architecture | Subclass Path | Call Mnemonics | End Mnemonics | Key Characteristics |
| :--- | :--- | :--- | :--- | :--- |
| **Intel x86/x64** | `smda.intel.FunctionAnalysisState` `[src/smda/intel/FunctionAnalysisState.py:13-17]()` | `CALL_INS` (`call`, etc.) `[src/smda/intel/FunctionAnalysisState.py:16-16]()` | `END_INS` (`ret`, `int3`, etc.) `[src/smda/intel/FunctionAnalysisState.py:17-17]()` | Inherits architecture-neutral traversal and block-queue logic from `smda.common.FunctionAnalysisState`. |
| **Dalvik (Android DEX)** | `smda.dalvik.DalvikFunctionAnalysisState` `[src/smda/dalvik/DalvikFunctionAnalysisState.py:29-65]()` | `invoke-*` `[src/smda/dalvik/DalvikFunctionAnalysisState.py:7-24]()` | `return-*`, `throw` `[src/smda/dalvik/DalvikFunctionAnalysisState.py:25-26]()` | Manages DEX-specific metadata, partial decoding errors, and distinct block start sets. Commits via `_finalizeRegularAnalysis()` `[src/smda/dalvik/DalvikFunctionAnalysisState.py:156-180]()`. |
| **CIL (.NET)** | `smda.cil.FunctionAnalysisState` `[src/smda/cil/FunctionAnalysisState.py:9-44]()` | `call`, `calli`, `callvirt` `[src/smda/cil/FunctionAnalysisState.py:5-5]()` | `ret`, `throw`, `rethrow`, `endfinally`, `endfilter` `[src/smda/cil/FunctionAnalysisState.py:6-6]()` | Handles CIL method headers, exception handling try/catch ranges, and stack state flags. Commits via `finalizeAnalysis()` `[src/smda/cil/FunctionAnalysisState.py:102-148]()`. |

Sources: `[src/smda/common/FunctionAnalysisState.py:30-70]`, `[src/smda/intel/FunctionAnalysisState.py:1-17]`, `[src/smda/dalvik/DalvikFunctionAnalysisState.py:1-65]`, `[src/smda/cil/FunctionAnalysisState.py:1-44]`, `[src/smda/dalvik/DalvikFunctionAnalysisState.py:156-180]`, `[src/smda/cil/FunctionAnalysisState.py:102-148]`

---

## DisassemblyResult

`DisassemblyResult` is the global container that aggregates all recovered artifacts across a disassembly session `[src/smda/DisassemblyResult.py:76-121]()`. It includes memory access helpers (`getByte`, `getRawBytes`) `[src/smda/DisassemblyResult.py:149-176]()`, confidence threshold settings `[src/smda/DisassemblyResult.py:178-182]()`, and duration calculations `[src/smda/DisassemblyResult.py:184-187]()`.

### Key Data Structures & Optimizations
*   **`functions`**: Maps function start addresses to basic block lists `[src/smda/DisassemblyResult.py:88-88]()`.
*   **`instructions`**: Global map storing instruction address keys to `(mnemonic, size)` tuples `[src/smda/DisassemblyResult.py:97-97]()`.
*   **`code_map` / `data_map`**: Byte-level classifications marking memory image offsets as code versus data `[src/smda/DisassemblyResult.py:84-84](), [src/smda/DisassemblyResult.py:123-129]()`.
*   **`code_refs_from` / `code_refs_to`**: Global control flow edge registries, utilizing the memory-optimized `AddressRefs` class `[src/smda/DisassemblyResult.py:9-17](), [src/smda/DisassemblyResult.py:103-104]()`. `AddressRefs` stores a lone reference bare (as an integer) to save memory overhead across large binaries and dynamically promotes it to a `set` upon receiving subsequent references `[src/smda/DisassemblyResult.py:57-66]()`.
*   **`apis` / `import_slots`**: Resolved external API call destinations and referencing pointer slots `[src/smda/DisassemblyResult.py:106-109]()`.
*   **`function_metadata`**: Stores metadata such as exception handling try ranges and language indicators `[src/smda/DisassemblyResult.py:95-95]()`.

Sources: `[src/smda/DisassemblyResult.py:9-187]`

---

## Data Flow and Entity Mappings

### Analysis Data Flow
```mermaid
graph TD
    subgraph RecursiveTraversal["Recursive Traversal"]
        RD["smda.RecursiveDisassembler"] -- "1. Init" --> FAS["smda.common.FunctionAnalysisState"]
        FAS -- "2. Decodes" --> INS["InstructionsAndEdges"]
        INS -- "3. Queue" --> FAS
    end

    subgraph FinalizationPhase["Finalization Phase"]
        FAS -- "finalizeAnalysis() / _finalizeRegularAnalysis()" --> DR["smda.DisassemblyResult"]
        DR -- "update mappings" --> CM["code_map"]
        DR -- "update functions" --> FN["functions"]
        DR -- "update refs" --> XR["code_refs_from / to"]
        DR -- "update metadata" --> FM["function_metadata"]
    end

    subgraph ReversionPhase["Reversion Phase"]
        RD -- "revertAnalysis()" --> FAS
        FAS -- "purge entries" --> DR
    end
```
Sources: `[src/smda/common/FunctionAnalysisState.py:159-180]`, `[src/smda/cil/FunctionAnalysisState.py:102-148]`, `[src/smda/dalvik/DalvikFunctionAnalysisState.py:156-180]`, `[src/smda/DisassemblyResult.py:76-121]`

### Entity Space Mapping
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        BBlock["BasicBlock"]
        XRef["CodeCrossReference"]
        Import["APIImport"]
        FuncRange["FunctionBoundaries"]
        OEP["OriginalEntryPoint"]
        EHInfo["ExceptionHandlingInfo"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BBlock -- "represented as" --> FAS_blocks["smda.common.FunctionAnalysisState.blocks"]
        XRef -- "stored in" --> DR_refs["smda.DisassemblyResult.code_refs_from"]
        Import -- "resolved in" --> DR_apis["smda.DisassemblyResult.apis"]
        FuncRange -- "tracked by" --> DR_borders["smda.DisassemblyResult.function_borders"]
        OEP -- "stored in" --> DR_oep["smda.DisassemblyResult.oep"]
        EHInfo -- "stored in" --> DR_metadata["smda.DisassemblyResult.function_metadata"]
    end
```
Sources: `[src/smda/common/FunctionAnalysisState.py:30-70]`, `[src/smda/DisassemblyResult.py:84-117]`

---

## Summary Table: State Management Functions

| Class | Method | Purpose |
| :--- | :--- | :--- |
| `FunctionAnalysisState` | `addInstruction` | Logs a decoded instruction and updates `processed_bytes`. `[src/smda/common/FunctionAnalysisState.py:93-105]()` |
| `FunctionAnalysisState` | `addCodeRef` | Adds an edge to the function-local CFG; tracks jump targets. `[src/smda/common/FunctionAnalysisState.py:108-126]()` |
| `FunctionAnalysisState` | `backtrackInstructions` | Retrieves preceding instructions via binary search over sorted instruction list. `[src/smda/common/FunctionAnalysisState.py:157-166]()` |
| `DisassemblyResult` | `getByte` | Fetches a byte from the mapped memory image safely. `[src/smda/DisassemblyResult.py:149-155]()` |
| `DisassemblyResult` | `setBinaryInfo` | Connects the result to the underlying `BinaryInfo` and normalizes exports. `[src/smda/DisassemblyResult.py:132-137]()` |

Sources: `[src/smda/common/FunctionAnalysisState.py:93-166]`, `[src/smda/DisassemblyResult.py:132-155]`

---

# Page: Function Candidate Management

# Function Candidate Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/aarch64/FunctionAnalysisState.py](src/smda/aarch64/FunctionAnalysisState.py)
- [src/smda/aarch64/FunctionCandidate.py](src/smda/aarch64/FunctionCandidate.py)
- [src/smda/common/FunctionCandidate.py](src/smda/common/FunctionCandidate.py)
- [src/smda/common/TailcallAnalyzer.py](src/smda/common/TailcallAnalyzer.py)
- [src/smda/intel/FunctionCandidate.py](src/smda/intel/FunctionCandidate.py)
- [src/smda/utility/BracketQueue.py](src/smda/utility/BracketQueue.py)
- [tests/testBracketQueue.py](tests/testBracketQueue.py)
- [tests/testDisassemblyResultGetOutRefs.py](tests/testDisassemblyResultGetOutRefs.py)
- [tests/testDominatorTree.py](tests/testDominatorTree.py)
- [tests/testExceptionHandling.py](tests/testExceptionHandling.py)
- [tests/testShrinkWrappedEntry.py](tests/testShrinkWrappedEntry.py)

</details>



The Function Candidate Management subsystem identifies, scores, and prioritizes potential function entry points within a binary file or memory dump. It acts as the foundational seeding mechanism for the recursive disassembly engine, ensuring that both high-confidence locations (such as exported symbols or exception handlers) and heuristic-based discoveries (such as instruction prologues, dead-space gaps, or tail calls) are systematically processed and analyzed.

Sources: `[src/smda/common/FunctionCandidate.py:1-9]()`, `[src/smda/common/arch/ArchBackend.py:44-46]()`

## FunctionCandidate and Architecture Subclasses

The `FunctionCandidate` class serves as an architecture-neutral container for metadata associated with a potential function start `[src/smda/common/FunctionCandidate.py:1-9]()`. It tracks various evidence flags that collectively establish confidence in the validity of a function entry point.

### Key Evidence Flags and Scoring

`FunctionCandidate` tracks multiple binary analysis heuristics via distinct boolean flags and reference sets:
*   **`is_symbol`**: Indicates the address corresponds to a known symbol resolved from PDB, ELF, or export tables `[src/smda/common/FunctionCandidate.py:150-153]()`.
*   **`call_ref_sources`**: A `set` tracking inbound `CALL` instructions targeting the candidate address `[src/smda/common/FunctionCandidate.py:37-37]()`.
*   **`is_exception_handler`**: Indicates reference within structured exception handling metadata such as `.pdata` or `.eh_frame` `[src/smda/common/FunctionCandidate.py:55-55]()`.
*   **`is_gap_candidate`**: Indicates the address was discovered during a linear sweep of unmapped or unvisited gaps between functions `[src/smda/common/FunctionCandidate.py:40-40]()`.
*   **`lang_spec`**: Stores compiler- or language-specific metadata signatures (e.g., Go `pclntab`) `[src/smda/common/FunctionCandidate.py:34-34]()`.
*   **`is_stub`**: Marks import stubs or thunks `[src/smda/common/FunctionCandidate.py:53-53]()`.
*   **`is_tailcall`**: Indicates the candidate was identified as a tail call target `[src/smda/common/FunctionCandidate.py:41-41]()`.

Candidates located below the image base address have their byte windows safely cleared to prevent slicing errors `[src/smda/common/FunctionCandidate.py:25-33]()`. Candidate priority is computed via `calculateScore()`, which aggregates weighted evidence types `[src/smda/common/FunctionCandidate.py:173-173]()`:

| Evidence Type | Score Contribution | Code Reference |
| :--- | :--- | :--- |
| `is_symbol` | +10,000 | `[src/smda/common/FunctionCandidate.py:173-173]()` |
| `is_exception_handler` | +5,000 | `[src/smda/common/FunctionCandidate.py:173-173]()` |
| `is_stub` | +1,000 | `[src/smda/common/FunctionCandidate.py:173-173]()` |
| `lang_spec` | +100 | `[src/smda/common/FunctionCandidate.py:173-173]()` |
| `getFunctionStartScore()` | Architecture-specific prologue match score | `[src/smda/common/FunctionCandidate.py:173-173]()` |
| `call_ref_sources` | 10 points per reference (scaled for $\ge 10$ refs) | `[src/smda/common/FunctionCandidate.py:173-173]()` |
| `alignment` | +1 if aligned to 4/16-byte boundaries | `[src/smda/common/FunctionCandidate.py:173-173]()` |

Confidence estimation (`getConfidence()`) combines structural prologue matching with TF-IDF mnemonic scoring and inbound call density `[src/smda/common/FunctionCandidate.py:65-85]()`.

### Architecture-Specific Subclasses

*   **Intel (`smda.intel.FunctionCandidate`)**: Implements `_lookupPrologueScore()` against pre-sorted `COMMON_PROLOGUES` definitions `[src/smda/intel/FunctionCandidate.py:14-27]()`. It handles Control Enforcement Technology (CET) `endbr64` landing pad prefixes by stripping them before scoring the underlying prologue bytes `[src/smda/intel/FunctionCandidate.py:28-39]()`.
*   **AArch64 (`smda.aarch64.FunctionCandidate`)**: Implements `hasCommonFunctionStart()` using instruction-word checks against BTI landing pads and function prologues `[src/smda/aarch64/FunctionCandidate.py:6-14]()` while returning `0` for `getFunctionStartScore()` to prevent mid-function frame-record stores (`stp x29,x30,[sp,#-imm]!`) from outranking inbound call references `[src/smda/aarch64/FunctionCandidate.py:21-29]()`.

#### Diagram: Function Candidate Evidence and Scoring Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CandidateDiscovery["Discovered Candidate Address"]
        NL_EvidenceEval["Evidence and Prologue Evaluation"]
    end
    subgraph "Code Entity Space"
        NL_CandidateDiscovery --> FC_Init["FunctionCandidate.__init__"]
        NL_EvidenceEval --> FC_Score["FunctionCandidate.calculateScore"]
        FC_Init --> FC_Score
        FC_Score --> FC_Conf["FunctionCandidate.getConfidence"]
    end
```
Sources: `[src/smda/common/FunctionCandidate.py:1-180]()`, `[src/smda/intel/FunctionCandidate.py:1-39]()`, `[src/smda/aarch64/FunctionCandidate.py:1-29]()`

## FunctionCandidateManager and Safeguards

The `FunctionCandidateManager` base class manages the candidate lifecycle, registration, and queue orchestration across analysis passes. It is instantiated by the architecture backend via `ArchBackend.createCandidateManager()` `[src/smda/common/arch/ArchBackend.py:44-46]()`.

### Initialization and Candidate Discovery
The `init()` method is called once per disassembly run. It sets up the `LanguageAnalyzer`, determines the binary's bitness, and then calls `locateCandidates()` to populate the initial set of function candidates. Finally, it calls `_buildQueue()` to construct the priority queue.

### Safeguards and Limits
To protect the recursive disassembly engine against path combinatorial explosions, malformed binaries, or infinite loops, the manager enforces strict numerical limits:
*   **`MAX_FUNCTION_CANDIDATES`**: Bounds the maximum number of active candidates tracked simultaneously. If this limit is reached, new candidates are refused.
*   **`MAX_CALL_REFS_PER_CANDIDATE`**: Bounds the growth of `call_ref_sources` sets to limit rescoring overhead during intensive inter-procedural call graph construction.
*   **Analysis Timeout**: Architecture-specific candidate searches respect global analysis timeout checks to prevent excessive candidate generation.

Late candidate production ensures that dynamically uncovered function starts are correctly pushed to active queue iterators even after initial queue freezing (`_buildQueue()`), maintaining completeness during recursive analysis.

Sources: `[src/smda/common/arch/ArchBackend.py:44-46]()`

## BracketQueue vs PriorityQueue Prioritization

Function candidates are queued using one of two selectable strategies configured via `SmdaConfig`. The `FunctionCandidateManager` uses a `PriorityQueue` by default.

### PriorityQueue
`PriorityQueue` implements a standard binary heap via `heapq`, sorting elements by negated total scores (`-_HeapItem`) and addresses to ensure deterministic order `[src/smda/utility/PriorityQueue.py:1-42]()`. When scores tie, lower memory addresses take precedence.

### BracketQueue
`BracketQueue` is a specialized queue tailored for entry-point recovery research `[src/smda/utility/BracketQueue.py:1-4]()`. It groups candidates into three categorical brackets based on inbound call reference counts `[src/smda/utility/BracketQueue.py:32-38]()`:
*   **Bracket 2**: Candidates with 2 or more inbound call references `[src/smda/utility/BracketQueue.py:9-9]()`.
*   **Bracket 1**: Candidates with exactly 1 inbound call reference `[src/smda/utility/BracketQueue.py:9-9]()`.
*   **Bracket 0**: Candidates with 0 inbound call references (heuristic or gap discoveries) `[src/smda/utility/BracketQueue.py:9-9]()`.

Analysis always pops from the highest active bracket downward (Bracket 2 $\to$ Bracket 1 $\to$ Bracket 0). Within each bracket, candidates are sorted by `FunctionCandidate.getScore()` `[src/smda/utility/BracketQueue.py:53-59]()`.

#### Diagram: BracketQueue Inbound Reference Allocation and Sorting
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CallRefGrouping["Inbound Call Reference Bracketing"]
        NL_ScoreSorting["Score-Based Sorting"]
    end
    subgraph "Code Entity Space"
        NL_CallRefGrouping --> BQ_Add["BracketQueue.add"]
        BQ_Add --> BQ_Sort["BracketQueue._sort_bracket"]
        NL_ScoreSorting --> BQ_Sort
        BQ_Sort --> BQ_Next["BracketQueue.next"]
    end
```
Sources: `[src/smda/utility/BracketQueue.py:1-67]()`, `[src/smda/utility/PriorityQueue.py:1-58]()`

## TailcallAnalyzer and Boundary Refinement

The `TailcallAnalyzer` is a post-analysis component responsible for refining function boundaries when a function terminates with an unconditional jump (tail call) into another function or an interior address `[src/smda/common/TailcallAnalyzer.py:12-12]()`.

### Analysis and Resolution Workflow
1.  **Collection**: During traversal, architecture backends register unconditional branches targeting external addresses via `addJump(source, destination)` `[src/smda/common/TailcallAnalyzer.py:21-23]()`. The `__tmp_jumps` dictionary temporarily stores these jumps per function, which are then merged into `__jumps` upon `finalizeFunction()` `[src/smda/common/TailcallAnalyzer.py:18-28]()`.
2.  **Detection**: `getTailcalls()` maps function instruction address intervals using `__getFunctionIntervals()` `[src/smda/common/TailcallAnalyzer.py:73-86]()` and isolates jumps originating outside a function's bounds that land inside it (excluding its formal entry point) `[src/smda/common/TailcallAnalyzer.py:33-71]()`.
3.  **Resolution**: `resolveTailcalls()` orchestrates re-analysis `[src/smda/common/TailcallAnalyzer.py:101-152]()`:
    *   The target address is promoted by invoking `disassembler.analyzeFunction()` `[src/smda/common/TailcallAnalyzer.py:111-112]()`.
    *   The original function containing the interior jump target is reverted via `function.revertAnalysis()` and re-disassembled to enforce correct block boundaries `[src/smda/common/TailcallAnalyzer.py:116-120]()`.

#### Diagram: TailcallAnalyzer Inter-Procedural Boundary Adjustment
```mermaid
graph TD
    subgraph "RecursiveDisassembler"
        RD_Analyze["RecursiveDisassembler.analyzeFunction"]
    end

    subgraph "TailcallAnalyzer"
        TA_AddJump["TailcallAnalyzer.addJump"]
        TA_Finalize["TailcallAnalyzer.finalizeFunction"]
        TA_GetTailcalls["TailcallAnalyzer.getTailcalls"]
        TA_Resolve["TailcallAnalyzer.resolveTailcalls"]
    end

    RD_Analyze -- "reports jumps" --> TA_AddJump
    TA_AddJump -- "stores temporary jumps" --> TA_Finalize
    TA_Finalize -- "merges jumps" --> TA_GetTailcalls
    TA_GetTailcalls -- "identifies boundary crossings" --> TA_Resolve
    TA_Resolve -- "reverts and re-analyzes" --> RD_Analyze
```
Sources: `[src/smda/common/TailcallAnalyzer.py:12-153]()`

---

# Page: CFG Metrics: Dominator Trees, SCC, and Nesting Depth

# CFG Metrics: Dominator Trees, SCC, and Nesting Depth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/scripts/run_perf_check.py](.github/workflows/scripts/run_perf_check.py)
- [src/smda/aarch64/AArch64Disassembler.py](src/smda/aarch64/AArch64Disassembler.py)
- [src/smda/arm/ArmDisassembler.py](src/smda/arm/ArmDisassembler.py)
- [src/smda/common/DominatorTree.py](src/smda/common/DominatorTree.py)
- [src/smda/common/Tarjan.py](src/smda/common/Tarjan.py)
- [src/smda/utility/BracketQueue.py](src/smda/utility/BracketQueue.py)
- [tests/testBracketQueue.py](tests/testBracketQueue.py)
- [tests/testDisasmWindowBounds.py](tests/testDisasmWindowBounds.py)
- [tests/testDisassemblyResultGetOutRefs.py](tests/testDisassemblyResultGetOutRefs.py)
- [tests/testDominatorTree.py](tests/testDominatorTree.py)
- [tests/testExceptionHandling.py](tests/testExceptionHandling.py)
- [tests/testTarjan.py](tests/testTarjan.py)

</details>



This page documents the post-disassembly Control Flow Graph (CFG) analysis performed by SMDA. Once the recursive disassembler recovers the basic blocks and edges of a function, SMDA applies graph-theoretical algorithms to derive structural metrics. These metrics—including dominator trees, strongly connected components (SCC), and nesting depth—are calculated and stored within `SmdaFunction` metadata for advanced binary analysis tasks and structural similarity matching.

---

## CFG Analysis Orchestration

The calculation of CFG metrics is triggered during the finalization and analysis phase of an `SmdaFunction`. The results are embedded into the function's structural metadata.

### Entity Mapping: Analysis Logic to Code
The following diagram illustrates how graph-theoretical concepts map to specific implementation classes and functions within the SMDA codebase, bridging natural language concepts to code entities.

**CFG Metric Implementation Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DOM["Dominator Tree Construction"]
        SCC["Loop Detection via SCC"]
        ND["Complexity Metric"]
    end

    subgraph "CodeEntitySpace"
        LT["DominatorTree"] --- BUILD_DOM["build_dominator_tree"]
        TJ["Tarjan"] --- SCC_METHOD["calculateScc"]
        DEPTH_FUNC["get_nesting_depth"] --- MAX_COSTS["maximum_costs"]
        
        BUILD_DOM --> DT_FILE["src/smda/common/DominatorTree.py"]
        TJ --- TJ_FILE["src/smda/common/Tarjan.py"]
        MAX_COSTS --> DT_FILE
    end

    subgraph "DataStorage"
        SMDA_FUNC["SmdaFunction"]
        SMDA_FUNC --- METADATA["strongly_connected_components"]
        SMDA_FUNC --- ND_ATTR["nesting_depth"]
    end

    DOM --> LT
    SCC --> TJ
    ND --> DEPTH_FUNC

    BUILD_DOM -.-> SMDA_FUNC
    SCC_METHOD -.-> SMDA_FUNC
    MAX_COSTS -.-> SMDA_FUNC
```
Sources: [src/smda/common/DominatorTree.py:127-172](), [src/smda/common/Tarjan.py:12-75]()

---

## Dominator Tree Construction

SMDA implements the **Lengauer-Tarjan algorithm** to construct the dominator tree of a function's CFG [src/smda/common/DominatorTree.py:4-12](). A node $d$ dominates a node $n$ if every path from the function entry node to $n$ must pass through $d$.

*   **`DominatorTree` Class**: Handles depth-first search numbering, ancestor linking via `LINK`, and tree compression via `EVAL` [src/smda/common/DominatorTree.py:20-111]().
*   **Graph Pre-processing**: The `fix_graph()` function ensures adjacency lists are complete, explicitly populating leaf nodes that lack outgoing edges [src/smda/common/DominatorTree.py:113-120]().
*   **Tree Inversion**: The `build_dominator_tree()` function invokes the algorithm and returns an inverted tree mapping dominators to lists of their immediate dominated children [src/smda/common/DominatorTree.py:127-140]().

Sources: [src/smda/common/DominatorTree.py:4-140]()

---

## Nesting Depth Calculation

Nesting depth quantifies control flow complexity by measuring deeply nested loops or conditional structures.

*   **Significant Nodes**: A node is deemed significant if it contains multiple successors in the original CFG (`len(v) > 1`), representing a branching decision point [src/smda/common/DominatorTree.py:143-146]().
*   **Iterative Traversal**: `get_nesting_depth()` utilizes an explicit stack (`maximum_costs`) to execute an iterative post-order traversal over the dominator tree, preventing Python recursion limit violations on deep functions [src/smda/common/DominatorTree.py:149-165]().
*   **Cost Accumulation**: Path cost accumulates weights (1 for significant nodes, 0 otherwise) along the dominator hierarchy, returning the maximum depth found [src/smda/common/DominatorTree.py:157-172]().

Sources: [src/smda/common/DominatorTree.py:143-172]()

---

## Strongly Connected Components (SCC)

SMDA uses **Tarjan's algorithm** (`Tarjan`) to locate strongly connected components inside the CFG for loop detection [src/smda/common/Tarjan.py:1-10](). Any component containing multiple nodes or a self-loop indicates a cyclic control flow structure.

*   **`Tarjan` Class**: Operates on a dictionary graph representation (`{vertex: successors}`) and computes components via `calculateScc()` [src/smda/common/Tarjan.py:12-75]().
*   **Component Retrieval**: Results are gathered through `getResult()` and persisted into function metadata [src/smda/common/Tarjan.py:96-97]().

Sources: [src/smda/common/Tarjan.py:1-97]()

---

## Data Flow and Storage

The computed metrics are integrated into `SmdaFunction` during the finalization step of function analysis.

**CFG Metric Data Flow**
```mermaid
sequenceDiagram
    participant RD as "RecursiveDisassembler"
    participant SF as "SmdaFunction"
    participant DT as "DominatorTree"
    participant TJ as "Tarjan"

    RD->>SF: "Finalize Blocks and Edges"
    SF->>DT: "build_dominator_tree(graph, entry)"
    DT-->>SF: "InvertedDominatorTree"
    SF->>DT: "get_nesting_depth(graph, domtree, entry)"
    DT-->>SF: "DepthValue"
    SF->>TJ: "Tarjan(graph).calculateScc()"
    TJ-->>SF: "SccList"
    SF->>SF: "Update Attributes (nesting_depth, strongly_connected_components)"
```
Sources: [src/smda/common/DominatorTree.py:127-172](), [src/smda/common/Tarjan.py:23-75]()

### Storage in `SmdaFunction`
The calculated metrics are stored in the following attributes:
*   `self.nesting_depth`: Integer representing maximum branching depth.
*   `self.strongly_connected_components`: List of lists containing basic block offsets forming cycles.

Sources: [src/smda/common/DominatorTree.py:127-172](), [src/smda/common/Tarjan.py:23-75]()

---

# Page: Architecture Backends

# Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/arch/ArchBackend.py](src/smda/common/arch/ArchBackend.py)

</details>



This page provides an overview of the `ArchBackend` interface [src/smda/common/arch/ArchBackend.py:29-38]() and the supported architecture backends in SMDA: Intel x86/x64, AArch64, CIL/.NET, Dalvik (Android DEX), and ARM (32-bit). As a parent reference page, it maintains a high-level focus and links to child pages for detailed technical deep-dives.

---

## The ArchBackend Interface and Engine Delegation

The `RecursiveDisassembler` serves as the architecture-agnostic control-flow recovery engine [src/smda/common/arch/ArchBackend.py:1-7](). To support multiple instruction sets without coupling the core engine to any specific architecture, SMDA relies on the `ArchBackend` abstract base class [src/smda/common/arch/ArchBackend.py:29-38](). Concrete backends implement architecture-specific collaborator factories and analysis routines [src/smda/common/arch/ArchBackend.py:35-87]().

Title: Engine Delegation and Backend Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RD["RecursiveDisassembler"]
        FCM_Base["FunctionCandidateManager"]
    end

    subgraph "CodeEntitySpace"
        AB["ArchBackend"]
        
        subgraph "IntelBackend"
            X86B["X86Backend"]
            X86FCM["FunctionCandidateManager"]
        end

        subgraph "AArch64Backend"
            A64B["AArch64Backend"]
            A64FCM["AArch64FunctionCandidateManager"]
        end
    end

    RD -- "delegates to" --> AB
    AB <|-- X86B
    AB <|-- A64B
    FCM_Base <|-- X86FCM
    FCM_Base <|-- A64FCM
```
Sources: [src/smda/common/arch/ArchBackend.py:1-38](), [src/smda/common/FunctionCandidate.py:1-23]()

The interface defines hooks for Capstone instantiation (`createCapstone`), TF-IDF scoring models (`createTfIdf`), function candidate management (`createCandidateManager`), per-function analysis states (`createAnalysisState`), indirect branch analyzers (`createJumpTableAnalyzer`, `createIndirectCallAnalyzer`), and instruction-level control-flow analysis (`analyzeInstruction`) [src/smda/common/arch/ArchBackend.py:36-87]().

Sources: [src/smda/common/arch/ArchBackend.py:29-87]()

---

## Supported Architecture Backends

### Intel x86/x64 Backend <a id="3.1"></a>
The Intel backend (`X86Backend`) supports 32-bit and 64-bit x86 architectures [src/smda/intel/X86Backend.py:161-164](). It manages instruction classification and drives sophisticated heuristics such as `JumpTableAnalyzer` [src/smda/intel/X86Backend.py:28]() and `IndirectCallAnalyzer` [src/smda/intel/X86Backend.py:27](). Function candidates are seeded using extensive prologue signatures, exception records (`.pdata`), and gap scanning.

For details, see [Intel x86/x64 Backend](#3.1).

### AArch64 Backend <a id="3.2"></a>
Tailored for ARM 64-bit binaries across ELF, Mach-O, and PE formats, the AArch64 backend handles fixed-width instruction decoding, Pointer Authentication Codes (PAC), and Branch Target Identification (BTI) landing pads. It includes constant propagation to resolve `adrp`/`add` sequences for data references and Global Offset Table (GOT) thunks.

For details, see [AArch64 Backend](#3.2).

### CIL (.NET) Backend <a id="3.3"></a>
The CIL backend operates on managed .NET bytecode rather than native machine code. It interacts with `dnfile` and `dncil` to parse metadata tables (such as `MethodDef`), handle exception handler ranges, resolve metadata tokens for API calls, and maintain report determinism despite malformed inputs.

For details, see [CIL (.NET) Backend](#3.3).

### Dalvik (Android DEX) Backend <a id="3.4"></a>
The Dalvik backend processes Android DEX bytecode. It implements `DalvikOpcodeDecoder` for LEB128 parsing and instruction decoding, manages control-flow edges for `packed-switch` and `sparse-switch` constructs, tracks exception handling blocks (`try_blocks`), and applies heuristics for string references.

For details, see [Dalvik (Android DEX) Backend](#3.4).

### ARM (32-bit) Backend <a id="3.5"></a>
The ARM (32-bit) backend handles 32-bit ARM and Thumb instruction sets. It provides its own `ArmDisassembler`, `ArmBackend`, and `ArmInstructionEscaper`. This backend includes definitions for instruction classification, a `FunctionCandidateManager` for discovering function starts, and dataflow analysis specific to ARM, supporting both Thumb and ARM modes.

For details, see [ARM (32-bit) Backend](#3.5).

Sources: [src/smda/common/arch/ArchBackend.py:29-117](), [src/smda/intel/X86Backend.py:161-191]()

---

## Instruction Set Probing and Candidate Scoring

When analyzing unmapped raw buffers or memory dumps without format headers, SMDA invokes instruction set probes and candidate management logic [src/smda/Disassembler.py:1-20](). Furthermore, all discovered function starts are evaluated by architecture-neutral and architecture-specific scoring routines within `FunctionCandidate` [src/smda/common/FunctionCandidate.py:14-23]().

Title: Probing and Candidate Scoring Architecture
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        BufferInput["RawBufferInput"]
        ScoreEval["CandidateScoring"]
        UnsupportedIS["UnsupportedInstructionSetDetection"]
    end

    subgraph "CodeEntitySpace"
        FC["FunctionCandidate"]
        FC_Mgr["FunctionCandidateManager"]
        CalcScore["calculateScore"]
        GetScore["getFunctionStartScore"]
        DetectIS["detectUnsupportedInstructionSet"]
        ReturnSignatures["RETURN_SIGNATURES"]
    end

    BufferInput --> FC_Mgr
    FC_Mgr --> FC
    FC --> CalcScore
    CalcScore --> GetScore
    CalcScore --> ScoreEval
    BufferInput --> DetectIS
    DetectIS --> ReturnSignatures
    DetectIS --> UnsupportedIS
```
Sources: [src/smda/Disassembler.py:1-20](), [src/smda/common/FunctionCandidate.py:14-23](), [src/smda/common/instruction_set_probe.py:41-53]()

The `calculateScore` method combines symbol presence, exception handlers, stub flags, language specifics, and architecture prologue matching scores (`getFunctionStartScore`) to order the priority queue of functions to explore [src/smda/common/FunctionCandidate.py:87-166](). For raw buffers without headers, SMDA employs heuristics to detect unsupported instruction sets like MIPS, PowerPC, SPARC, Nios II, OpenRISC, SH4, M68K, and Xtensa [src/smda/common/instruction_set_probe.py:41-53](). This detection relies on identifying dense runs of architecture-specific function return patterns within a sliding window, while also filtering out patterns that appear to be UTF-16 text [src/smda/common/instruction_set_probe.py:40-69]().

Sources: [src/smda/common/FunctionCandidate.py:87-166](), [tests/testFunctionCandidateBelowBase.py:8-13](), [src/smda/common/instruction_set_probe.py:1-132](), [tests/testUnsupportedInstructionSetProbe.py:75-78]()

---

# Page: Intel x86/x64 Backend

# Intel x86/x64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/intel/BitnessAnalyzer.py](src/smda/intel/BitnessAnalyzer.py)
- [src/smda/intel/FunctionCandidateManager.py](src/smda/intel/FunctionCandidateManager.py)
- [src/smda/intel/IntelDisassembler.py](src/smda/intel/IntelDisassembler.py)
- [src/smda/intel/X86Backend.py](src/smda/intel/X86Backend.py)
- [src/smda/intel/definitions.py](src/smda/intel/definitions.py)
- [tests/testBitnessAnalyzer.py](tests/testBitnessAnalyzer.py)
- [tests/testBitnessProbe.py](tests/testBitnessProbe.py)
- [tests/testDeclaredArchitecture.py](tests/testDeclaredArchitecture.py)
- [tests/testIntelDisassembler.py](tests/testIntelDisassembler.py)
- [tests/testIntelPdataCarving.py](tests/testIntelPdataCarving.py)
- [tests/testPdataExtraction.py](tests/testPdataExtraction.py)
- [tests/testPdataInteriorGaps.py](tests/testPdataInteriorGaps.py)

</details>



## Purpose and Scope

The Intel backend provides the architecture-specific logic required by the core recursive disassembler (`RecursiveDisassembler`) to recover Control Flow Graphs (CFG) from x86 (32-bit) and x64 (64-bit) binaries [src/smda/intel/IntelDisassembler.py:23-29](), [src/smda/common/RecursiveDisassembler.py:33-41](). It handles instruction classification, function candidate discovery, bitness detection, and serves as the integration bridge for advanced analysis modules such as jump tables, indirect calls, and instruction escaping.

Sources: [src/smda/intel/IntelDisassembler.py:23-29](), [src/smda/common/RecursiveDisassembler.py:33-41]()

## Overview of Architecture Entities

The Intel backend is orchestrated through the `X86Backend` class, which implements the `ArchBackend` interface and coordinates specialized collaborators like `IntelDisassembler`, `FunctionCandidateManager`, and `BitnessAnalyzer` [src/smda/intel/X86Backend.py:166-190]().

### Backend Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        RD["RecursiveDisassembler"]
        ID["IntelDisassembler"]
        XB["X86Backend"]
        FCM["FunctionCandidateManager"]
        BA["BitnessAnalyzer"]
        JTA["JumpTableAnalyzer"]
        ICA["IndirectCallAnalyzer"]
        MTI["MnemonicTfIdf"]
    end

    RD --> ID
    ID --> XB
    XB --> FCM
    XB --> BA
    XB --> JTA
    XB --> ICA
    XB --> MTI
    
    subgraph "Natural Language Space"
        P1["Orchestrates Disassembly"]
        P2["Intel-specific Backend Interface"]
        P3["Finds Function Starts & Gaps"]
        P4["Identifies 32-bit vs 64-bit"]
        P5["Resolves Switch Statements"]
        P6["Resolves API/IAT Calls"]
        P7["Confidence Scoring"]
    end

    ID -.-> P1
    XB -.-> P2
    FCM -.-> P3
    BA -.-> P4
    JTA -.-> P5
    ICA -.-> P6
    MTI -.-> P7
```
Sources: [src/smda/intel/IntelDisassembler.py:23-29](), [src/smda/intel/X86Backend.py:166-190]()

## Instruction Classification

The `X86Backend` classifies Intel instructions into specific control-flow kinds using `_INS_KIND` lookup tables to guide the recursive traversal pipeline [src/smda/intel/X86Backend.py:143-164]().

| Kind | Intel Mnemonics (Examples) | Role in CFG |
|:---|:---|:---|
| `CALL` | `call`, `lcall` | Creates a call reference and a return edge. |
| `JMP` | `jmp`, `ljmp` | Unconditional jump; terminates basic block. |
| `CJMP` | `je`, `jne`, `jg`, `jl`, etc. | Conditional jump; creates two outgoing execution paths. |
| `RET` | `ret`, `retn`, `retf`, `iret` | Function termination. |
| `TRAP` | `int3`, `hlt`, `ud2` | Terminates execution/block. |
| `SYSCALL` | `syscall`, `sysenter`, `sysexit` | System call; checked for process exit-group patterns. |

Sources: [src/smda/intel/X86Backend.py:143-164](), [src/smda/intel/X86Backend.py:82-95]()

## Function Candidate Management

The Intel `FunctionCandidateManager` extends the architecture-neutral base class to implement x86/x64-specific byte-level scanning and seeding strategies [src/smda/intel/FunctionCandidateManager.py:1-8](), [src/smda/intel/FunctionCandidateManager.py:118-136]().

*   **Prologue Seeding:** Uses `COMMON_PROLOGUES`, `DEFAULT_PROLOGUES`, and `DEFAULT_PROLOGUES_64` to identify standard function entry patterns [src/smda/intel/FunctionCandidateManager.py:19-26](), [src/smda/intel/definitions.py:137-162](). The `FunctionCandidate` class scores these prologues, handling `ENDBR64_BYTES` as a CET landing pad prefix [src/smda/intel/FunctionCandidateManager.py:23]().
*   **Reference Scanning:** Scans for `0xE8` call instructions to discover target addresses [src/smda/intel/FunctionCandidateManager.py:5-6]().
*   **Exception Records (.pdata):** Parses PE x64 `.pdata` runtime function tables (or carves them from headerless memory dumps) to recover guaranteed function bounds and entry points [src/smda/intel/FunctionCandidateManager.py:6-7](), [tests/testPdataExtraction.py:127-156](). It also handles zero entries and chained unwind info [tests/testPdataExtraction.py:158-203]().
*   **Stub Chain Detection:** Identifies PLT entries and import stubs using regular expressions like `_RE_STUB_BLOCK` and `_RE_PLT_BLOCK` [src/smda/intel/FunctionCandidateManager.py:74-85]().
*   **Gap Scanning & Padding:** Scans inter-function gaps using `GAP_SEQUENCES` and padding checks to locate missed function entries and alignment filler [src/smda/intel/FunctionCandidateManager.py:7-8](), [src/smda/intel/FunctionCandidateManager.py:30-60](). It includes logic for resuming gap scanning after a failed candidate, looking for padding runs and aligned entries [src/smda/intel/FunctionCandidateManager.py:107-114]().
*   **Alignment Cuts & Hotpatch Prologues:** Handles compiler alignment padding (`_CODE_ALIGNMENT`, `_ENTRY_ALIGNMENT`) and hotpatch landing pads like `mov edi, edi` (`_ENTRY_PAD_SEQUENCES`) [src/smda/intel/FunctionCandidateManager.py:54-63](), [src/smda/intel/FunctionCandidateManager.py:107-114]().

### Candidate Discovery Workflow
```mermaid
flowchart LR
    Start["Binary Buffer"] --> PData["PE .pdata Scan"]
    PData --> Prologue["Prologue Pattern Match"]
    Prologue --> RefScan["Call Reference Scan (0xE8)"]
    RefScan --> GapScan["Gap Sequence Scan"]
    GapScan --> Final["Function Candidates Queue"]

    subgraph "Logic Entities"
        direction TB
        FCM_L["FunctionCandidateManager"]
        GS_L["GAP_SEQUENCES"]
        CP_L["COMMON_PROLOGUES"]
    end

    PData -.-> FCM_L
    Prologue -.-> CP_L
    GapScan -.-> GS_L
```
Sources: [src/smda/intel/FunctionCandidateManager.py:1-136](), [src/smda/intel/definitions.py:137-185]()

## Bitness Analysis

The `BitnessAnalyzer` automatically determines whether a binary buffer contains 32-bit or 64-bit code when not explicitly declared [src/smda/intel/BitnessAnalyzer.py:37-51](). It employs two main heuristics:
1.  **REX.W Share Probing:** Measures the frequency of `0x48` bytes acting as valid REX.W prefixes introducing common 64-bit opcodes (`REX_W_OPCODES`) versus 32-bit `dec eax` instructions across code regions [src/smda/intel/BitnessAnalyzer.py:13-35](), [src/smda/intel/BitnessAnalyzer.py:75-89](). This probe is bounded by `REX_W_MAX_SAMPLES` and requires `REX_W_MIN_SAMPLES` for a decision [src/smda/intel/BitnessAnalyzer.py:31-34](), [tests/testBitnessProbe.py:34-40]().
2.  **Start-Byte Scoring Fallback:** If REX.W samples are insufficient, it evaluates call destinations against `COMMON_START_BYTES` score tables for 32-bit and 64-bit architectures [src/smda/intel/BitnessAnalyzer.py:90-112]().

The analyzer first checks for a declared bitness in PE headers before falling back to these probes [src/smda/intel/BitnessAnalyzer.py:38-51](), [tests/testBitnessProbe.py:132-153](). When code areas are specified by the loader, the REX.W probe is applied only to those regions; otherwise, it scans the entire binary [src/smda/intel/BitnessAnalyzer.py:64-73](), [tests/testBitnessProbe.py:73-98]().

Sources: [src/smda/intel/BitnessAnalyzer.py:37-136](), [tests/testBitnessProbe.py]()

## Specialized Subsystems (Child Pages)

For detailed technical specifications on advanced Intel backend analysis pipelines, refer to the child pages below:

*   **Intel Jump Table and Indirect Call Analysis:** Covers `JumpTableAnalyzer` (backtracking, bound recovery, pattern matching, and data claiming) and `IndirectCallAnalyzer` (backward dataflow and import slot resolution). For details, see [Intel Jump Table and Indirect Call Analysis](#3.1.1).
*   **Intel Instruction Escaping and MnemonicTfIdf:** Covers `IntelInstructionEscaper` (escaping mnemonics, operands, binary, prefixes, RIP-relative wildcarding), mnemonic groups, hashes (`PicHash`/`OpcHash`), and `MnemonicTfIdf` confidence scoring. For details, see [Intel Instruction Escaping and MnemonicTfIdf](#3.1.2).

Sources: [src/smda/intel/X86Backend.py:182-192](), [src/smda/intel/IntelDisassembler.py:23-29]()

---

# Page: Intel Jump Table and Indirect Call Analysis

# Intel Jump Table and Indirect Call Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/intel/IndirectCallAnalyzer.py](src/smda/intel/IndirectCallAnalyzer.py)
- [src/smda/intel/IntelInstructionEscaper.py](src/smda/intel/IntelInstructionEscaper.py)
- [src/smda/intel/JumpTableAnalyzer.py](src/smda/intel/JumpTableAnalyzer.py)
- [tests/testEscaper.py](tests/testEscaper.py)
- [tests/testIndirectCallAnalyzer.py](tests/testIndirectCallAnalyzer.py)
- [tests/testIntelCorrectnessSweep.py](tests/testIntelCorrectnessSweep.py)
- [tests/testJumpTableAnalyzer.py](tests/testJumpTableAnalyzer.py)
- [tests/testJumpTableIndexBound.py](tests/testJumpTableIndexBound.py)
- [tests/testSmdaInstructionDetail.py](tests/testSmdaInstructionDetail.py)
- [tests/testSwitchTableAfterNoReturnCall.py](tests/testSwitchTableAfterNoReturnCall.py)
- [tests/testTwoLevelSwitchIndexTable.py](tests/testTwoLevelSwitchIndexTable.py)

</details>



This page covers the implementation details of specialized analyzers used by the x86/x64 backend (`X86Backend`) to resolve control-flow transfers that lack a static destination. Specifically, `JumpTableAnalyzer` handles compiler-generated switch constructs, while `IndirectCallAnalyzer` performs backward dataflow analysis to resolve virtual method dispatches and dynamic API calls.

Sources: `[src/smda/intel/X86Backend.py:161-188]()`, `[src/smda/intel/JumpTableAnalyzer.py:116-138]()`, `[src/smda/intel/IndirectCallAnalyzer.py:23-43]()`

---

## JumpTableAnalyzer

The `JumpTableAnalyzer` identifies and resolves jump tables commonly generated by compilers for `switch-case` constructs. It combines byte-pattern regex matching, backward instruction backtracking, index-tie validation, and memory image validation to recover jump targets and claim data regions.

### Supported Patterns

The analyzer recognizes three primary compiler patterns for jump table dispatch:

| Pattern | Description | Example Implementation |
|:---|:---|:---|
| **A** | Multiplicative | `cmp eax, jumptable_size; ja loc_default; mov eax, ds:off_jumptable[eax*4]; jmp eax` `[src/smda/intel/JumpTableAnalyzer.py:119-123]()` |
| **B** | Additive | `cmp [ebp+arg_4], jumptable_size; ja loc_default; mov eax, [ebp+arg_4]; shl eax, 2; add eax, off_jumptable; mov eax, [eax]; jmp eax` `[src/smda/intel/JumpTableAnalyzer.py:124-131]()` |
| **C** | Multiplicative, Relative | `cmp rcx, jumptable_size; lea r11, off_jumptable; movsxd rcx, ds:(off_jumptable)[r11+rdx*4]; lea rcx, [r11+rcx]; jmp rcx` `[src/smda/intel/JumpTableAnalyzer.py:132-137]()` |

Sources: `[src/smda/intel/JumpTableAnalyzer.py:116-138]()`

### Analysis Workflow

1. **Initial Scan**: During initialization, `_findJumpTables()` performs a byte-pattern search over the binary image to locate potential `lea` instructions referencing relative jump tables `[src/smda/intel/JumpTableAnalyzer.py:150-151]()`. It also identifies direct table patterns using `_DIRECT_TABLE_RE`, `_DIRECT_TABLE_QWORD_RE`, and `_BASEREG_TABLE_RE` `[src/smda/intel/JumpTableAnalyzer.py:15-34]()`.
2. **Backtracking**: When an indirect jump instruction is encountered, a backward instruction walk traverses the basic block and preceding instructions to identify the table base and index register.
3. **Bound Recovery**: `_findJumpTableSize()` scans backward for a bounds check (`cmp` instruction) against the table size, utilizing index-tie validation to ensure the comparison tests the active index register `[src/smda/intel/JumpTableAnalyzer.py:348-406]()`.
4. **Target Extraction**: Depending on the table layout, extraction methods like `_extractDirectTableOffsets()` and `_extractRelativeTableOffsets()` read image memory at the calculated address to retrieve absolute or relative jump targets `[src/smda/intel/JumpTableAnalyzer.py:438-518]()`.

Sources: `[src/smda/intel/JumpTableAnalyzer.py:15-34]`, `[src/smda/intel/JumpTableAnalyzer.py:150-151]`, `[src/smda/intel/JumpTableAnalyzer.py:348-406]`, `[src/smda/intel/JumpTableAnalyzer.py:438-518]`

### Index Tie Validation

To prevent false bounds assignment from unrelated comparisons, SMDA tracks the exact "tie" between the register indexing the jump and the comparison instruction. If an instruction redefines or shifts the index register (or a function call clobbers registers) between the check and the jump, the tie is dropped `[tests/testJumpTableIndexBound.py:128-155]()`. This is crucial for correctly identifying the actual bounds of the jump table.

Sources: `[src/smda/intel/JumpTableAnalyzer.py:1-115]()`, `[tests/testJumpTableIndexBound.py:128-155]()`

#### Diagram: Jump Table Analysis Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        SwitchStatement["Switch Statement Logic"]
        JumpTableData["Jump Table Binary Data"]
        IndexTableData["Index Table Binary Data (Two-Level Switch)"]
    end

    subgraph "Code Entity Space"
        JTA[JumpTableAnalyzer]
        FindTables["JTA._findJumpTables()"]
        SizeScan["JTA._findJumpTableSize()"]
        DirectExt["JTA._extractDirectTableOffsets()"]
        RelExt["JTA._extractRelativeTableOffsets()"]
        IndexTableExt["JTA._indexTableExtent()"]
        AddDataRef["disassembly.addDataRef()"]
    end

    SwitchStatement --> JTA
    JTA -- "Initial Scan (Regex Patterns)" --> FindTables
    FindTables -- "Identified Direct Table Patterns" --> DirectExt
    FindTables -- "Identified LEA/RIP-relative Patterns" --> RelExt
    JTA -- "Backtracking from indirect jump" --> SizeScan
    SizeScan -- "Direct Table" --> DirectExt
    SizeScan -- "Relative Table" --> RelExt
    SizeScan -- "Two-Level Switch Index Table" --> IndexTableExt
    DirectExt -- "Claim Data" --> AddDataRef
    RelExt -- "Claim Data" --> AddDataRef
    IndexTableExt -- "Claim Data" --> AddDataRef
    AddDataRef --> JumpTableData
    AddDataRef --> IndexTableData
```
Sources: `[src/smda/intel/JumpTableAnalyzer.py:15-34]`, `[src/smda/intel/JumpTableAnalyzer.py:116-151]`, `[src/smda/intel/JumpTableAnalyzer.py:348-406]`, `[src/smda/intel/JumpTableAnalyzer.py:438-518]`

---

## IndirectCallAnalyzer

The `IndirectCallAnalyzer` resolves the targets of calls made through registers (e.g., `call rax`) or memory slots (e.g., `call dword ptr [rbx + 0x10]`). This is vital for resolving virtual method dispatches and dynamic API calls.

### Backward Dataflow Analysis

The analyzer performs a backward walk through basic blocks to trace the source of values loaded into target registers `[src/smda/intel/IndirectCallAnalyzer.py:190-200]()`:

* **Register Copy Tracking**: It tracks assignments between registers (`RE_MOV_REG_REG`) and immediate constants (`RE_MOV_REG_CONST`) `[src/smda/intel/IndirectCallAnalyzer.py:29-30]()`. It also handles `lea` instructions that put an address into a register `[tests/testIntelCorrectnessSweep.py:143-152]()`.
* **Callee-Saved ABI Awareness**: The backward walk can cross function call boundaries if the tracked register is designated as callee-saved by the active ABI (e.g., `rbx`, `rbp`, `r12`-`r15` on x86-64) `[src/smda/intel/IndirectCallAnalyzer.py:17-20]()`. The `_callPreserves()` method checks this `[src/smda/intel/IndirectCallAnalyzer.py:126-131]()`.
* **Memory Slot Resolution**: It recognizes expressions loading from global absolute addresses (`RE_REG_DWORD_PTR_ADDR`) or RIP-relative offsets (`RE_REG_QWORD_PTR_RIP_ADDR`), which typically point into the Import Address Table (IAT) `[src/smda/intel/IndirectCallAnalyzer.py:31-36]()`.

Sources: `[src/smda/intel/IndirectCallAnalyzer.py:17-43]`, `[src/smda/intel/IndirectCallAnalyzer.py:126-131]`, `[src/smda/intel/IndirectCallAnalyzer.py:190-200]`, `[tests/testIntelCorrectnessSweep.py:143-152]`

### Computed IAT Slot Resolution

The method `resolveComputedImportSlots()` handles patterns like `call dword ptr [<reg> + <disp>]` `[src/smda/intel/IndirectCallAnalyzer.py:98-124]()`. It traces the base register value, computes the effective address of the import slot, dereferences it, and registers the resolved API name and import slot via `disassembly.addApiReference()` and `disassembly.addImportSlot()` `[src/smda/intel/IndirectCallAnalyzer.py:85-96]()`.

Sources: `[src/smda/intel/IndirectCallAnalyzer.py:85-124]()`

#### Diagram: Indirect Call Resolution Pipeline
```mermaid
graph TD
    subgraph "Instruction Patterns"
        IndRegCall["Call Register (e.g., call rax)"]
        IndMemCall["Call Memory Slot (e.g., call dword ptr [rbx + 0x10])"]
        ComputedIATCall["Call Computed IAT Slot (e.g., call dword ptr [reg + disp])"]
    end

    subgraph "Code Entity Space"
        ICA[IndirectCallAnalyzer]
        SearchBlk["ICA.searchBlock()"]
        ProcBlk["ICA.processBlock()"]
        ResolveComputedSlots["ICA.resolveComputedImportSlots()"]
        AddApiRef["disassembly.addApiReference()"]
        AddImportSlot["disassembly.addImportSlot()"]
        AddCandidate["fc_manager.addCandidate()"]
    end

    IndRegCall --> ICA
    IndMemCall --> ICA
    ComputedIATCall --> ICA

    ICA -- "Initiate backward walk for register/memory calls" --> SearchBlk
    SearchBlk -- "Process instructions in block" --> ProcBlk
    ProcBlk -- "Resolved target address" --> AddCandidate

    ICA -- "Resolve IAT-like patterns" --> ResolveComputedSlots
    ResolveComputedSlots -- "Resolved API" --> AddApiRef
    ResolveComputedSlots -- "Resolved Slot" --> AddImportSlot
```
Sources: `[src/smda/intel/IndirectCallAnalyzer.py:23-43]`, `[src/smda/intel/IndirectCallAnalyzer.py:98-124]`, `[src/smda/intel/IndirectCallAnalyzer.py:190-200]`

---

## Key Implementation Details

### Register Canonicalization
SMDA uses `canonicalRegister()` to normalize various bit-width register spellings (e.g., `al`, `ax`, `eax`, `rax`) to their widest canonical representation `[src/smda/intel/definitions.py:9-9]()`. This ensures that writes to partial registers correctly invalidate or establish definitions for subsequent wider reads `[tests/testJumpTableIndexBound.py:38-50]()`.

Sources: `[src/smda/intel/definitions.py:5-11]`, `[tests/testJumpTableIndexBound.py:38-50]`

### Memory Image Validation
Both analyzers ensure safety by invoking `self.disassembly.isAddrWithinMemoryImage(addr)` before reading memory or following pointers, protecting the engine from unmapped regions or corrupted pointers `[src/smda/intel/IndirectCallAnalyzer.py:71-73]()`.

Sources: `[src/smda/intel/JumpTableAnalyzer.py:1-795]`, `[src/smda/intel/IndirectCallAnalyzer.py:71-73]`

### Backtracking Constraints
To guard against performance degradation and state space explosion:
* **Block Depth**: The indirect call dataflow walk restricts block-level recursion to a configurable depth (default: `3`) `[src/smda/intel/IndirectCallAnalyzer.py:98-98]()`.
* **Per-Block Call Caps**: `MAX_INDIRECT_CALLS_PER_BASIC_BLOCK` (default: `50`) bounds the number of indirect calls analyzed per basic block `[src/smda/intel/IndirectCallAnalyzer.py:108-109]()`.

Sources: `[src/smda/intel/IndirectCallAnalyzer.py:98-109]`

### Data Claiming
Upon successfully resolving jump tables, the analyzers record data references and claim the table space as data, preventing the recursive disassembly pipeline from misinterpreting table entries as executable instructions `[src/smda/intel/JumpTableAnalyzer.py:520-524]()`. This is also applied to two-level switch index tables `[src/smda/intel/JumpTableAnalyzer.py:650-651]()`.

Sources: `[src/smda/intel/JumpTableAnalyzer.py:520-524]`, `[src/smda/intel/JumpTableAnalyzer.py:650-651]`

---

# Page: Intel Instruction Escaping and MnemonicTfIdf

# Intel Instruction Escaping and MnemonicTfIdf

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/labelprovider/OrdinalHelper.py](src/smda/common/labelprovider/OrdinalHelper.py)
- [src/smda/intel/IndirectCallAnalyzer.py](src/smda/intel/IndirectCallAnalyzer.py)
- [src/smda/intel/IntelInstructionEscaper.py](src/smda/intel/IntelInstructionEscaper.py)
- [tests/testArmDisassembler.py](tests/testArmDisassembler.py)
- [tests/testDefinitionsExpansion.py](tests/testDefinitionsExpansion.py)
- [tests/testEscaper.py](tests/testEscaper.py)
- [tests/testEscaperFingerprint.py](tests/testEscaperFingerprint.py)
- [tests/testIndirectCallAnalyzer.py](tests/testIndirectCallAnalyzer.py)
- [tests/testPackageMetadata.py](tests/testPackageMetadata.py)
- [tests/testSmdaInstructionDetail.py](tests/testSmdaInstructionDetail.py)

</details>



## Purpose and Scope
This page documents the `IntelInstructionEscaper` and `MnemonicTfIdf` subsystems (`[src/smda/intel/IntelInstructionEscaper.py:51-56]()`). These components provide a normalization and abstraction layer over raw x86/x64 instructions, enabling robust binary similarity hashing (`PicHash`, `OpcHash`) and statistical confidence scoring for function candidates.

Sources: `[src/smda/intel/IntelInstructionEscaper.py:51-56]()`

## IntelInstructionEscaper

The `IntelInstructionEscaper` class (`[src/smda/intel/IntelInstructionEscaper.py:51-56]()`) abstracts information from Capstone-disassembled instructions. It provides methods to categorize mnemonics, wildcard operands, and generate normalized binary representations.

### Mnemonic Grouping
Instructions are categorized into groups (`A`, `C`, `M`, `S`, `X`) to facilitate structural analysis:
*   **A (Arithmetic/Logic):** Includes `add`, `sub`, `xor`, `and`, etc. (`[src/smda/intel/IntelInstructionEscaper.py:57-162]()`). This group also includes bit manipulation instructions like `bzhil`, `bextr`, `blcfill`, etc. (`[src/smda/intel/IntelInstructionEscaper.py:120-162]()`).
*   **C (Control Flow):** Includes `call`, `jmp`, `ret`, `je`, `jne`, `endbr64`, etc. (`[src/smda/intel/IntelInstructionEscaper.py:163-242]()`). This group also includes Control-flow Enforcement Technology (CET) instructions like `endbr32` and `endbr64` (`[src/smda/intel/IntelInstructionEscaper.py:239-242]()`).
*   **M (Memory/Data Move):** Includes `mov`, `lea`, `movzx`, `cmovcc`, etc. (`[src/smda/intel/IntelInstructionEscaper.py:243-319]()`). This group also includes direct store instructions like `movdir64b` and `movdiri` (`[src/smda/intel/IntelInstructionEscaper.py:318-319]()`).
*   **S (Stack):** Includes `push`, `pop`, `enter`, `leave`.
*   **X (Extension/Other):** SIMD instructions (SSE/AVX), system instructions, and others not in the above groups.

Sources: `[src/smda/intel/IntelInstructionEscaper.py:57-319]()`

### Escaping and Wildcarding
The escaper supports several levels of abstraction for instructions:

| Method | Description |
|:---|:---|
| `escapeMnemonic` | Maps a mnemonic to its group (`A`/`C`/`M`/`S`/`X`). |
| `escapeOperands` | Replaces specific values with generic types like `REG`, `IMM`, or `PTR`. |
| `escapeBinary` | Wildcards immediate values and memory displacements in the instruction's byte sequence. |
| `escapeToOpcodeOnly` | Aggressively wildcards all bytes except the primary opcode. |

**RIP-Relative Wildcarding:** The escaper handles x64 RIP-relative addressing by identifying patterns like `[rip + 0x1234]` and wildcarding the corresponding displacement in the binary string (`[src/smda/intel/IntelInstructionEscaper.py:47-49]()`).

**Prefix Handling:** The implementation explicitly skips common Intel prefixes (e.g., `LOCK`, `REP`, `REX`) when calculating where wildcarding should begin in the binary representation (`[tests/testEscaper.py:143-170]()`).

Sources: `[src/smda/intel/IntelInstructionEscaper.py:47-49]()`, `[tests/testEscaper.py:54-183]()`

### Data Flow: Instruction to Escaped Representation

Title: "InstructionEscapingDataFlow"
```mermaid
graph TD
    A["RawInstructionBytes"] --> B["SmdaInstruction"]
    B --> C["IntelInstructionEscaper"]
    C --> D{"EscapingMethod"}
    D -->|getMnemonicGroup| E["GroupA_C_M_S_X"]
    D -->|getEscapedOperands| F["NormalizedOperandsREG_PTR"]
    D -->|escapeBinary| G["WildcardedHexstring"]
    
    subgraph "EscapingLogic"
    C1["_ALL_JUMP_MNEMONICS"]
    C2["_IMMEDIATE_RE"]
    C3["_PTR_REF_RE"]
    end
```
Sources: `[src/smda/intel/IntelInstructionEscaper.py:22-49]()`, `[tests/testEscaper.py:20-53]()`

## PicHash and OpcHash Generation

SMDA uses the escaper to generate two types of hashes for `SmdaFunction` to aid in identification:
1.  **OpcHash:** Generated by concatenating the result of `escapeToOpcodeOnly` for every instruction in the function and hashing the result.
2.  **PicHash (Position-Independent Code Hash):** Generated by concatenating the result of `escapeBinary` (which wildcards relative offsets and immediates) for every instruction and hashing the result.

Sources: `[src/smda/intel/IntelInstructionEscaper.py:51-56]()`

## MnemonicTfIdf Confidence Scoring

The `MnemonicTfIdf` component implements a confidence scoring mechanism based on Term Frequency-Inverse Document Frequency (TF-IDF). It measures how "natural" a sequence of mnemonics looks compared to a large corpus of legitimate code.

### Implementation Details
*   **Corpus Statistics:** Pre-calculated mnemonic frequencies derived from ground-truth datasets for x86 and x64. These statistics are stored in collection counters.
*   **IDF Table:** An Inverse Document Frequency table penalizes very common mnemonics (like `mov`) and rewards rare ones. Immutable mapping controls are used to ensure the IDF table remains read-safe.
*   **Scoring:** Calculates the cumulative information content of a function's mnemonics. A higher score indicates a more "standard" instruction distribution.

Sources: `[src/smda/intel/IntelInstructionEscaper.py:51-56]()`, `[tests/testEscaperFingerprint.py:11-80]()`

### Mnemonic Confidence Data Flow (Natural Language Space to Code Entity Space)

Title: "MnemonicConfidenceBridge"
```mermaid
graph LR
    subgraph "CodeEntitySpace"
    MN["SmdaFunction.mnemonics"] --> TFIDF["MnemonicTfIdf"]
    TFIDF --> SCORE["ConfidenceScore"]
    end

    subgraph "NaturalLanguageSpace"
    CORPUS["GroundTruthCorpusAndriesse"] --> IDF["_build_idf_table"]
    IDF -.-> TFIDF
    end
```
Sources: `[src/smda/intel/IntelInstructionEscaper.py:51-56]()`

### Escaper Fingerprint and Compatibility Bridge

Title: "EscaperFingerprintBridge"
```mermaid
graph LR
    subgraph "CodeEntitySpace"
    INS["SmdaInstruction"] --> ESC["IntelInstructionEscaper"]
    ESC --> HASH["EscaperOutputFingerprint"]
    end

    subgraph "NaturalLanguageSpace"
    CORPUS["_CORPUS"] --> FINGERPRINT["ESCAPER_OUTPUT_FINGERPRINT"]
    FINGERPRINT -.-> VERSION["SmdaConfig.ESCAPER_DOWNWARD_COMPATIBILITY"]
    end
```
Sources: `[tests/testEscaperFingerprint.py:11-80]()`, `[tests/testPackageMetadata.py:60-66]()`

## Summary of Escaping Patterns

The following table demonstrates how specific Intel instructions are transformed by the `IntelInstructionEscaper`:

| Original Instruction | Mnemonic Group | Escaped Operands | Escaped Binary (Wildcarded) |
|:---|:---:|:---|:---|
| `push ebp` | S | `REG` | `55` |
| `and dword ptr [ebp - 4], 0` | A | `PTR, CONST` | `8365fc00` |
| `mov eax, 0x80004003` | M | `REG, IMM` | `b803400080` (if outside image) |
| `jmp dword ptr [eax*4 + 0x401000]` | C | `PTR` | `ff2485????????` |
| `vcvtss2sd xmm2, xmm14, xmm3` | X | `XREG, XREG, XREG` | `c58e5ad3` |

Sources: `[tests/testEscaper.py:21-42]()`, `[src/smda/intel/IntelInstructionEscaper.py:51-56]()`

---

# Page: AArch64 Backend

# AArch64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/aarch64/AArch64Backend.py](src/smda/aarch64/AArch64Backend.py)
- [src/smda/aarch64/FunctionCandidateManager.py](src/smda/aarch64/FunctionCandidateManager.py)
- [src/smda/aarch64/definitions.py](src/smda/aarch64/definitions.py)
- [tests/aarch64_macho_corpus/README.md](tests/aarch64_macho_corpus/README.md)
- [tests/aarch64_macho_corpus/manifest.json](tests/aarch64_macho_corpus/manifest.json)
- [tests/arm64_pe_probe_xored](tests/arm64_pe_probe_xored)
- [tests/testAArch64Disassembler.py](tests/testAArch64Disassembler.py)
- [tests/testAArch64GapRunTerminators.py](tests/testAArch64GapRunTerminators.py)
- [tests/testAArch64GapScanExecSkip.py](tests/testAArch64GapScanExecSkip.py)
- [tests/testAArch64GapScanLogging.py](tests/testAArch64GapScanLogging.py)
- [tests/testAArch64HoistedGuardEntry.py](tests/testAArch64HoistedGuardEntry.py)
- [tests/testAArch64MachoCorpus.py](tests/testAArch64MachoCorpus.py)
- [tests/testAArch64MachoMetadataCandidates.py](tests/testAArch64MachoMetadataCandidates.py)
- [tests/testAArch64MetadataCoverageGate.py](tests/testAArch64MetadataCoverageGate.py)
- [tests/testAArch64PdataExtraction.py](tests/testAArch64PdataExtraction.py)
- [tests/testArm64PeInteriorGapFixture.py](tests/testArm64PeInteriorGapFixture.py)
- [tests/testMachoFunctionStartCandidates.py](tests/testMachoFunctionStartCandidates.py)
- [tests/testRawBufferArchProbe.py](tests/testRawBufferArchProbe.py)

</details>



## Purpose and Scope
The AArch64 backend provides specialized architecture support for disassembling 64-bit ARM binaries (`ARMv8`/`v9`) within SMDA. It implements the `ArchBackend` interface (`[src/smda/common/arch/ArchBackend.py]`) to drive the architecture-agnostic recursive disassembly engine, handling fixed-width 4-byte instructions (`[src/smda/aarch64/definitions.py:39-40]()`), Pointer Authentication (`PAC`), and Branch Target Identification (`BTI`).

For deep technical details regarding constant propagation, jump table recovery, indirect call resolution, and instruction escaping, refer to the child page:
- **[AArch64 Dataflow, Jump Tables, and Instruction Escaping](#3.2.1)**

Sources: [src/smda/common/arch/ArchBackend.py](), [src/smda/aarch64/definitions.py:39-40]()

---

## Backend Architecture Overview

The backend centers around the `AArch64Backend` class (`[src/smda/aarch64/AArch64Backend.py:123-162]()`), which orchestrates instruction decoding via Capstone (`CS_ARCH_ARM64`), candidate management, and control-flow classification. Unlike variable-length architectures like x86, AArch64 utilizes a fixed instruction width of 4 bytes (`INSTRUCTION_SIZE`), simplifying the look-ahead and recursion window during disassembly.

SmdaAArch64BackendArchitecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AArch64BackendOrchestrator"] --> B["InstructionClassifier"]
        A --> C["CandidateDiscoveryManager"]
    end

    subgraph "CodeEntitySpace"
        D["smda.aarch64.AArch64Backend.AArch64Backend"] -- "implements" --> E["smda.common.arch.ArchBackend.ArchBackend"]
        D -- "instantiates" --> F["smda.aarch64.FunctionCandidateManager.FunctionCandidateManager"]
        D -- "classifies" --> G["smda.aarch64.definitions"]
    end

    A -.-> D
    B -.-> G
    C -.-> F

    style D stroke-width:2px
    style E stroke-dasharray: 5 5
```
Sources: [src/smda/common/arch/ArchBackend.py](), [src/smda/aarch64/AArch64Backend.py:123-162](), [src/smda/aarch64/FunctionCandidateManager.py:119-148](), [src/smda/aarch64/definitions.py:39-40]()

---

## Instruction Classification, PAC, and BTI

AArch64 control flow is classified by `AArch64Backend` using an ordered combination of Capstone mnemonic groups and raw bitmasking for performance. The backend explicitly accounts for security extensions and architecture-specific nuances:

*   **Terminators:** Instructions like `ret`, `retaa`, `retab` (PAC-enabled returns), and exception returns (`eret`, `drps`) are marked as function or block endings (`[src/smda/aarch64/definitions.py:45-48]()`).
*   **Branches:** Conditional branches (`cbz`, `tbz`, `b.eq`) and unconditional jumps (`b`, `br`) are identified to construct Control Flow Graph (CFG) edges (`[src/smda/aarch64/definitions.py:53-65]()`).
*   **PAC & BTI:** The backend recognizes ARMv8.3 Pointer Authentication branch/call variants (`braa`, `blraa`) and ARMv8.5 BTI landing pads (`bti c`) to ensure correct function boundary and entry validation (`[src/smda/aarch64/definitions.py:16-20]()`, `[src/smda/aarch64/definitions.py:52-52]()`). The configuration option allows distinguishing between `bti j` (jump target) and `bti c` (call target) for function entry points.

| Instruction Category | Mnemonics / Logic | Role |
|:---|:---|:---|
| **CALL** | `bl`, `blr`, `blra*` | Sequential; target added to candidate queue. |
| **RET** | `ret`, `retaa`, `eret` | Terminator; ends current basic block. |
| **TRAP** | `brk`, `hlt`, `udf` | Terminator; ends current basic block. |
| **BTI** | `bti` | Valid function entry point (Landing Pad). |

Sources: [src/smda/aarch64/AArch64Backend.py:123-193](), [src/smda/aarch64/definitions.py:43-74]()

---

## Function Candidate Management

The `FunctionCandidateManager` (`[src/smda/aarch64/FunctionCandidateManager.py:119-148]()`) implements specialized strategies to locate function entry points in stripped or complex binaries:

1.  **Prologue Scanning:** Searches for common patterns such as `stp x29, x30, [sp, #-n]!` (frame-record setup) (`[src/smda/aarch64/FunctionCandidateManager.py:9-11]()`).
2.  **Exception Directory Parsing (.pdata):** For PE ARM64 binaries, it parses `RUNTIME_FUNCTION` records, validating entries against `.xdata` unwind headers (`[src/smda/aarch64/FunctionCandidateManager.py:19-22]()`). This is an opt-in feature via `USE_PE_ARM64_PDATA_CANDIDATES`.
3.  **Data Pointer Scan:** Scans ELF `.init_array`/`.fini_array` and data sections for pointers landing within executable image ranges (`[src/smda/aarch64/FunctionCandidateManager.py:12-14]()`).
4.  **Reference Scanning:** Detects `BL` (direct call) instructions and resolves PC-relative targets (`[src/smda/aarch64/FunctionCandidateManager.py:7-8]()`).

Sources: [src/smda/aarch64/FunctionCandidateManager.py:1-160](), [src/smda/aarch64/definitions.py:62]()

---

## Binary Format Specifics (Mach-O and PE)

The backend handles format-specific structures across platforms:
*   **Mach-O:** Utilizes `get_macho_stub_ranges` (`[src/smda/utility/MachoBinary.py]()`) to identify and skip dynamic linker stubs during candidate scanning (`[src/smda/aarch64/FunctionCandidateManager.py:36-37]()`). It also seeds candidates from Mach-O metadata sections like `__mod_init_func`, `__mod_term_func`, `__thread_init`, `__init_offsets`, and `__interpose` (`[tests/testAArch64MachoMetadataCandidates.py:148-154]()`).
*   **PE (ARM64):** Implements specialized handling for MSVC padding, section alignments, and `.pdata`/`.xdata` exception directory extractions (`[tests/testAArch64PdataExtraction.py:9-12]()`). The `USE_PE_ARM64_PDATA_INTERIOR_GAPS` configuration option allows for refusing candidates that fall within the interior of an already recovered function's extent, as defined by `.pdata` records.
*   **ELF:** Constrains candidate discovery using executable section flags (`SHF_EXECINSTR`) (`[src/smda/aarch64/FunctionCandidateManager.py:129-141]()`).

Sources: [src/smda/aarch64/FunctionCandidateManager.py:36-37](), [src/smda/utility/MachoBinary.py](), [tests/testAArch64PdataExtraction.py:9-12](), [tests/testAArch64MachoMetadataCandidates.py:148-154]()

---

## Dataflow, Jump Tables, and Escaping Overview

For detailed coverage of constant propagation (`adrp`/`add` pairs), jump table recovery (`AArch64JumpTableAnalyzer`), indirect call resolution (`AArch64IndirectCallAnalyzer`), instruction escaping, and Capstone verification, refer to the child page:

- **[AArch64 Dataflow, Jump Tables, and Instruction Escaping](#3.2.1)**

SmdaAArch64AnalyzersOverview
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ConstantPropagationEngine"] --> B["JumpTableResolver"]
        A --> C["IndirectCallResolver"]
    end

    subgraph "CodeEntitySpace"
        D["smda.aarch64.analyzers.AArch64JumpTableAnalyzer.AArch64JumpTableAnalyzer"] -- "uses" --> E["smda.aarch64.AArch64Backend"]
        F["smda.aarch64.analyzers.AArch64IndirectCallAnalyzer.AArch64IndirectCallAnalyzer"] -- "uses" --> E
        G["smda.aarch64.analyzers.AArch64TfIdf.AArch64TfIdf"] -- "creates" --> H["ArchBackend.createTfIdf"]
    end

    A -.-> D
    C -.-> F

    style D stroke-width:2px
    style F stroke-width:2px
```
Sources: [src/smda/aarch64/AArch64Backend.py:11-158](), [src/smda/common/arch/ArchBackend.py]()

---

# Page: AArch64 Dataflow, Jump Tables, and Instruction Escaping

# AArch64 Dataflow, Jump Tables, and Instruction Escaping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/aarch64/AArch64CapstoneVerification.py](src/smda/aarch64/AArch64CapstoneVerification.py)
- [src/smda/aarch64/AArch64InstructionEscaper.py](src/smda/aarch64/AArch64InstructionEscaper.py)
- [src/smda/aarch64/analyzers.py](src/smda/aarch64/analyzers.py)
- [src/smda/aarch64/dataflow.py](src/smda/aarch64/dataflow.py)
- [src/smda/common/SmdaInstruction.py](src/smda/common/SmdaInstruction.py)
- [tests/testAArch64BtiTargetType.py](tests/testAArch64BtiTargetType.py)
- [tests/testAArch64Dataflow.py](tests/testAArch64Dataflow.py)
- [tests/testAArch64EscaperCapstoneVerification.py](tests/testAArch64EscaperCapstoneVerification.py)
- [tests/testAArch64EscaperCoverage.py](tests/testAArch64EscaperCoverage.py)
- [tests/testAArch64JumpTableLsl.py](tests/testAArch64JumpTableLsl.py)
- [tests/testAArch64TailcallSeedEvidence.py](tests/testAArch64TailcallSeedEvidence.py)
- [tests/testLateCandidateProduction.py](tests/testLateCandidateProduction.py)
- [tests/testSmdaInstructionDetailAArch64.py](tests/testSmdaInstructionDetailAArch64.py)
- [tests/testSmdaReportPickle.py](tests/testSmdaReportPickle.py)

</details>



This page details the advanced analysis components for the AArch64 architecture backend in SMDA. It covers the mechanisms for constant propagation across basic blocks, the resolution of complex indirect control flow (Jump Tables and Indirect Calls), stack string recovery, instruction normalization via `AArch64InstructionEscaper`, and Capstone-ground-truth verification (`AArch64CapstoneVerification`).

Sources: [src/smda/aarch64/analyzers.py:1-5](), [src/smda/aarch64/dataflow.py:1-6](), [src/smda/aarch64/AArch64InstructionEscaper.py:1-9]()

---

## AArch64 Dataflow and Constant Propagation

SMDA implements a lightweight dataflow engine for AArch64 to track register values across basic blocks. This is primarily used to resolve branch targets and data references that are constructed via multi-instruction sequences (e.g., `adrp` + `add`).

### Constant Propagation Logic
The core logic resides in `propagateConstants`, which performs a forward pass over a sequence of instructions to maintain a mapping of registers to their constant values [src/smda/aarch64/dataflow.py:27-82]().

Key features include:
*   **ADRP/ADD Tracking**: Correctly calculates page-relative addresses by modeling `adrp` page math and subsequent `add` offsets [src/smda/aarch64/dataflow.py:96-125]().
*   **Shift Handling**: Explicitly models `LSL` (Logical Shift Left) applied to immediates and registers in `add` and `mov` instructions [src/smda/aarch64/dataflow.py:33-41](), [src/smda/aarch64/dataflow.py:102-123](). This includes handling `add` instructions where the second operand is an immediate with an `LSL` shift [tests/testAArch64Dataflow.py:43-55]() or a register with an `LSL` shift [tests/testAArch64Dataflow.py:57-69]().
*   **Writeback Invalidation**: Automatically invalidates registers used as bases in memory operands with pre/post-index writeback (e.g., `ldr x0, [x1], #8`), preventing stale values from polluting the state [src/smda/aarch64/dataflow.py:43-63](). This is tested for post-index loads [tests/testAArch64Dataflow.py:83-96]() and pre-index stores [tests/testAArch64Dataflow.py:98-108](). Plain offset loads do not invalidate the base register [tests/testAArch64Dataflow.py:110-119]().
*   **Implicit Write Tracking**: Detects registers modified implicitly by the hardware, such as the Link Register (`x30`/`lr`) being updated by `bl` or `blr` [src/smda/aarch64/dataflow.py:64-75](). This behavior is verified for `bl` [tests/testAArch64Dataflow.py:121-129]() and `blr` [tests/testAArch64Dataflow.py:131-138](), while `br` instructions correctly leave tracked registers alone [tests/testAArch64Dataflow.py:140-147]().
*   **Register Normalization**: Maps `wD` (32-bit) and `xD` (64-bit) registers to a unified representation (`norm_reg`) to ensure consistency across different instruction widths [src/smda/aarch64/dataflow.py:23-30]().
*   **Unmodeled Mnemonic Invalidation**: If an instruction's mnemonic is not explicitly modeled (e.g., `sub`), any previously tracked constant value for its destination register is dropped to avoid stale data [tests/testAArch64Dataflow.py:71-81]().

### Dataflow Entity Mapping
The following diagram bridges natural language dataflow concepts to code entities within `dataflow.py` and `analyzers.py`.

**AArch64 Dataflow Implementation Map**
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Concepts"]
        NL1["Constant Propagation Engine"]
        NL2["Register State Tracking"]
        NL3["Writeback & Implicit Clobbers"]
        NL4["Shifted Immediate/Register Handling"]
        NL5["Unmodeled Instruction Invalidation"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        CF["propagateConstants"] --> AW["_applyConstantWrite"]
        AW --> RW["_applyRegisterWrite"]
        AW --> II["_invalidateImplicitWrites"]
        AW --> IW["_invalidateWritebackBase"]
        RW --> NR["norm_reg"]
        RW --> MIV["movImmediateValue"]
        RW --> ADD_IMM["ADD (immediate) logic"]
        RW --> ADD_REG["ADD (shifted register) logic"]
        AW --> UNMODELED_FALLBACK["Generic CS_AC_WRITE fallback"]
    end

    NL1 --> CF
    NL2 --> RW
    NL3 --> II
    NL3 --> IW
    NL4 --> ADD_IMM
    NL4 --> ADD_REG
    NL5 --> UNMODELED_FALLBACK
```
Sources: [src/smda/aarch64/dataflow.py:23-153](), [src/smda/aarch64/analyzers.py:42-53](), [tests/testAArch64Dataflow.py:43-81]()

---

## AArch64 Jump Table Analysis

The `AArch64JumpTableAnalyzer` recovers targets for indirect branches (`br xN`) by identifying common compiler patterns for jump tables.

### Implementation Details
The analyzer performs a backward scan from the indirect branch to identify the base of the jump table and the indexing mechanism [src/smda/aarch64/analyzers.py:381-426]().

*   **Pattern Recognition**: It specifically looks for the `add xDest, xBase, xIndex, LSL #shift` pattern common in AArch64 switch statements [src/smda/aarch64/analyzers.py:410-420]().
*   **Entry Scaling**: Supports various entry sizes by detecting the `LSL` (Logical Shift Left) amount, typically `LSL #2` for 4-byte entries or `LSL #3` for 8-byte entries [src/smda/aarch64/analyzers.py:433-441](). This is tested with `LSL #2` for scaling entries [tests/testAArch64JumpTableLsl.py:10-76]().
*   **Relative Anchors**: Handles relative jump tables where entries are offsets from a specific anchor point (the "rebase base") [src/smda/aarch64/analyzers.py:443-460](). The anchor can be in the second operand of an `add` instruction [tests/testAArch64JumpTableLsl.py:78-142]().
*   **Signed Extensions**: Correctly interprets signed table entries by detecting `sxtw` (sign-extend word) modifiers, which are often folded into the `add` instruction [src/smda/aarch64/analyzers.py:39](), [src/smda/aarch64/analyzers.py:410-415](). This is crucial for correctly identifying signed tables where the sign-extension is part of the `add` instruction [tests/testAArch64JumpTableLsl.py:144-209]().

### Jump Table Entity Mapping
The following diagram links jump table analysis concepts to their corresponding code constructs.

**AArch64 Jump Table Resolution Flow**
```mermaid
graph TD
    subgraph Natural_Language_Space["Jump Table Concepts"]
        NL1["Indirect Branch Target Resolution"]
        NL2["Backward Predecessor Chasing"]
        NL3["Table Base & Scale Detection"]
        NL4["Signed Entry Unpacking"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        JT["AArch64JumpTableAnalyzer"] --> GJT["getJumpTargets"]
        GJT --> BT["state.backtrackInstructions"]
        GJT --> CPH["propagateConstantsHistory"]
        GJT --> ADRP_ADD["ADRP+ADD Base Extraction"]
        GJT --> LSL_SXTW["LSL / SXTW Scale & Sign Parsing"]
    end

    NL1 --> GJT
    NL2 --> BT
    NL3 --> CPH
    NL3 --> ADRP_ADD
    NL4 --> LSL_SXTW
```
Sources: [src/smda/aarch64/analyzers.py:32-495](), [tests/testAArch64JumpTableLsl.py:10-209]()

---

## AArch64 Indirect Call Analysis and Stack String Recovery

The `AArch64IndirectCallAnalyzer` resolves the targets of `blr xN` instructions, which are frequently used for API calls through the Global Offset Table (GOT) or for virtual function calls.

### Core Functions & Stack Strings
*   **BLR Resolution**: Uses the dataflow engine to trace the value of the branch register back to a constant address or a memory load from the GOT [src/smda/aarch64/analyzers.py:330-370]().
*   **Stack String Recovery**: Implements a specialized tracker for stack-allocated strings (`_recordStackStore`, `_emitStackStrings`). It monitors `str`/`stp` instructions relative to the stack pointer (`sp`) and reconstructs printable ASCII runs between `_MIN_STACK_STRING_LEN` (4) and `_MAX_STACK_STRING_LEN` (128) bytes [src/smda/aarch64/analyzers.py:87-162]().
*   **Context Gathering**: When a branch register cannot be resolved within the current block, `gatherContextInstructions` traverses predecessor blocks (bounded by `JUMPTABLE_PREDECESSOR_DEPTH`) to find the initialization of the register [src/smda/aarch64/analyzers.py:32-46](), [src/smda/aarch64/dataflow.py:1-6]().

Sources: [src/smda/aarch64/analyzers.py:32-162](), [src/smda/aarch64/analyzers.py:330-370]()

---

## AArch64 Instruction Escaping and Capstone Verification

The `AArch64InstructionEscaper` is responsible for normalizing AArch64 instructions into a canonical form. This is essential for generating architecture-independent similarity hashes like `PicHash` and `OpcHash`.

### Normalization Strategy
The escaper categorizes instructions into semantic groups and wildcards position-dependent immediates.

| Category | Group Symbol | Examples |
| :--- | :--- | :--- |
| Arithmetic/Logic | **A** | `add`, `sub`, `eor`, `mov`, `bfi`, `umulh`, `csel`, `ubfx`, `smull` |
| Control Flow | **C** | `b`, `bl`, `blr`, `cbz`, `ret` |
| Memory | **M** | `ldr`, `str`, `ldp`, `stp`, `cas`, `ldaxr`, `prfm` |
| Privileged/System | **P** | `svc`, `mrs`, `msr`, `brk`, `bti`, `smc` |
| Floating Point | **F** | `fadd`, `fmov`, `fcvtzs` |
| Vector/SIMD | **V** | `addp`, `aese`, `dup`, `ld1`, `and` (vector form) |
| Stack/Security | **S** | `paciasp`, `autiasp` |
| No-Operation | **N** | `nop`, `hint` |

### Implementation Details
*   **Mnemonic Grouping**: Uses predefined sets of mnemonics for semantic classification [src/smda/aarch64/AArch64InstructionEscaper.py:21-303](). The `escapeMnemonic` method handles various mnemonics and classifies them into the correct groups, including special cases like `smull` (Arithmetic) [tests/testSmdaInstructionDetailAArch64.py:131-135]() and `smc` (Privileged) [tests/testSmdaInstructionDetailAArch64.py:150-154]().
*   **Operand Escaping**: Converts operands into generic tokens such as `REG`, `PTR`, `CONST`, `SYSREG`, or `BARRIER` based on Capstone operand classes [src/smda/aarch64/AArch64InstructionEscaper.py:1-9](), [src/smda/aarch64/AArch64CapstoneVerification.py:124-145](). This includes handling memory operands with brackets [tests/testSmdaInstructionDetailAArch64.py:55-58](), vector register layout qualifiers [tests/testSmdaInstructionDetailAArch64.py:60-63](), extended shift operands [tests/testSmdaInstructionDetailAArch64.py:103-106](), `movk` and float immediates [tests/testSmdaInstructionDetailAArch64.py:108-113](), and system/barrier operands [tests/testSmdaInstructionDetailAArch64.py:141-148]().
*   **Opcode Masking**: For `PicHash` generation, `escapeToOpcodeOnly` masks out immediate bits in the binary representation while preserving opcode nibbles [src/smda/aarch64/AArch64InstructionEscaper.py:1-709]() (see also tests in [tests/testSmdaInstructionDetailAArch64.py:64-70]()).
*   **Capstone Verification**: `AArch64CapstoneVerification` provides ground-truth validation ensuring SMDA instruction decoding fidelity matches live Capstone disassembly, covering operand token matching, mnemonic groups, and PIC opcode masking [src/smda/aarch64/AArch64CapstoneVerification.py:1-218](). This verification is performed against a corpus of AArch64 binaries to ensure high fidelity [tests/testAArch64EscaperCapstoneVerification.py:1-260](). The tests check for decode mismatches [tests/testAArch64EscaperCapstoneVerification.py:112-121](), mnemonic group mismatches [tests/testAArch64EscaperCapstoneVerification.py:123-130](), operand escaping mismatches [tests/testAArch64EscaperCapstoneVerification.py:132-143](), and missing opcode masks [tests/testAArch64EscaperCapstoneVerification.py:145-152]().
*   **Coverage**: `testAArch64EscaperCoverage` ensures that every mnemonic and operand in the corpus is handled by the escaper, with no unhandled mnemonics or invalid operand tokens [tests/testAArch64EscaperCoverage.py:1-118](). It also verifies that the fallback classification matches Capstone's classification when Capstone details are unavailable [tests/testAArch64EscaperCoverage.py:95-114]().

### Escaping and Verification Code Mapping
The following diagram bridges the instruction escaping concept to specific validation routines in `AArch64CapstoneVerification.py`.

**AArch64 Escaping & Verification Code Map**
```mermaid
graph TD
    subgraph Natural_Language_Space["Escaping & Verification Concepts"]
        NL1["Mnemonic Normalization"]
        NL2["Operand Tokenization"]
        NL3["Live Capstone Ground Truth"]
        NL4["Opcode Masking for PIC"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        ESC["AArch64InstructionEscaper"] --> EM["escapeMnemonic(mnemonic, operands)"]
        ESC --> EMFI["escapeMnemonicForInstruction(instruction)"]
        ESC --> EO["escapeOperands(instruction)"]
        ESC --> ETOO["escapeToOpcodeOnly(instruction)"]
        CV["AArch64CapstoneVerification"] --> SM["smda_instruction_matches_capstone(smda_instruction, capstone_instruction)"]
        CV --> EOT["expected_operand_tokens(capstone_instruction)"]
        CV --> EMG["expected_mnemonic_group(capstone_instruction, capstone_engine)"]
        CV --> SOMI["should_opcode_mask_immediates(capstone_instruction)"]
    end

    NL1 --> EM
    NL1 --> EMFI
    NL2 --> EO
    NL3 --> SM
    NL3 --> EOT
    NL3 --> EMG
    NL4 --> ETOO
    NL4 --> SOMI
```
Sources: [src/smda/aarch64/AArch64InstructionEscaper.py:21-313](), [src/smda/aarch64/AArch64CapstoneVerification.py:1-218](), [tests/testSmdaInstructionDetailAArch64.py:64-70](), [tests/testAArch64EscaperCapstoneVerification.py:1-260](), [tests/testAArch64EscaperCoverage.py:1-118]()

---

# Page: CIL (.NET) Backend

# CIL (.NET) Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/DisassemblyStatistics.py](src/smda/DisassemblyStatistics.py)
- [src/smda/cil/CilDisassembler.py](src/smda/cil/CilDisassembler.py)
- [src/smda/cil/CilInstructionEscaper.py](src/smda/cil/CilInstructionEscaper.py)
- [src/smda/common/labelprovider/CilSymbolProvider.py](src/smda/common/labelprovider/CilSymbolProvider.py)
- [src/smda/py.typed](src/smda/py.typed)
- [tests/conftest.py](tests/conftest.py)
- [tests/dotnet_readytorun_pe_xored](tests/dotnet_readytorun_pe_xored)
- [tests/testCilAddressSpace.py](tests/testCilAddressSpace.py)
- [tests/testCilEscaperVerification.py](tests/testCilEscaperVerification.py)
- [tests/testCilExceptionHandling.py](tests/testCilExceptionHandling.py)
- [tests/testCilReportDeterminism.py](tests/testCilReportDeterminism.py)
- [tests/testCilRobustness.py](tests/testCilRobustness.py)
- [tests/testReadyToRunRouting.py](tests/testReadyToRunRouting.py)

</details>



### Purpose and Scope

The CIL (Common Intermediate Language) backend provides specialized disassembly and symbol resolution for .NET binaries. Unlike native backends that rely on recursive scanning of machine code, the CIL backend leverages .NET metadata structures to identify method boundaries and reconstruct control flow. It integrates `dnfile` for metadata parsing and `dncil` for instruction decoding.

This page covers the architectural design and implementation details of SMDA's CIL (.NET) backend, detailing `CilDisassembler`, `DnfileMethodBodyReader`, exception handler seeding, tail-call prefix handling, `CilSymbolProvider`, metadata token resolution, instruction escaping via `CilInstructionEscaper`, report determinism, and robustness against malformed .NET metadata.

Sources: `[src/smda/cil/CilDisassembler.py:1-165]()`, `[src/smda/common/labelprovider/CilSymbolProvider.py:1-30]()`, `[tests/testCilAddressSpace.py:18-39]()`

---

### Architecture Overview

The backend is centered around the `CilDisassembler` class, which orchestrates the transition from raw PE data to a structured `DisassemblyResult` containing CIL instructions and basic blocks. Every address reported by the CIL backend is a **file offset**, not a virtual address: a method body is located through `get_offset_from_rva`, and the instruction offsets reported by `dncil` are relative to the file as well `[src/smda/cil/CilDisassembler.py:142-153]()`, `[tests/testCilAddressSpace.py:18-39]()`.

#### Key Components and Data Flow

| Component | Role |
|:---|:---|
| `CilDisassembler` | Main orchestrator; iterates over `MethodDef` tables to seed analysis `[src/smda/cil/CilDisassembler.py:142-171]()`. |
| `DnfileMethodBodyReader` | A specialized reader that handles RVA-to-offset mapping and buffered reads from the PE `[src/smda/cil/CilDisassembler.py:105-140]()`. |
| `CilSymbolProvider` | Extracts method names and handles ambiguous symbols (e.g., overloads) `[src/smda/common/labelprovider/CilSymbolProvider.py:37-82]()`. |
| `CilInstructionEscaper` | Normalizes instruction mnemonics and operands for structural hashing (`PicHash` and `OpcHash`) `[src/smda/cil/CilInstructionEscaper.py:41-453]()`. |

Title: "CIL Analysis Pipeline Architecture"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Input["PE Binary (.NET)"]
        Syms["Method Names"]
        CFG["Control Flow Graph"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        L["FileLoader"] --> BI["BinaryInfo"]
        BI --> CD["CilDisassembler"]
        CD --> CSP["CilSymbolProvider.update()"]
        CD --> DMBR["DnfileMethodBodyReader"]
        DMBR --> DNCIL["dncil.cil.body.reader"]
        CD --> CIE["CilInstructionEscaper"]
        CD --> DR["DisassemblyResult"]
    end

    Input -.-> L
    Syms -.-> CSP
    CFG -.-> DR
```
Sources: `[src/smda/cil/CilDisassembler.py:142-171]()`, `[src/smda/common/labelprovider/CilSymbolProvider.py:14-82]()`, `[src/smda/cil/CilInstructionEscaper.py:41-453]()`

---

### CilDisassembler and Method Body Reader

The `CilDisassembler` performs a systematic iteration over the `MethodDef` metadata table rather than relying on heuristic code scanning `[src/smda/cil/CilDisassembler.py:142-171]()`.

#### Method Discovery and Body Reading
For every row in the `MethodDef` table, the disassembler checks for valid IL implementation flags and a non-zero RVA `[src/smda/common/labelprovider/CilSymbolProvider.py:52-54]()`. It uses `DnfileMethodBodyReader` to fetch the method body `[src/smda/cil/CilDisassembler.py:105-140]()`. This reader is robust against malformed metadata; for instance, it handles cases where `pe.get_offset_from_rva` might raise a `PEFormatError` due to out-of-image RVAs `[tests/testCilRobustness.py:18-33]()`.

Title: "Method Analysis Execution Flow"
```mermaid
sequenceDiagram
    participant CD as CilDisassembler
    participant CSP as CilSymbolProvider
    participant DMBR as DnfileMethodBodyReader
    participant DNCIL as dncil.cil.body

    CD->>CSP: update(binary_info)
    CD->>CD: Iterate MethodDef Table
    CD->>DMBR: DnfileMethodBodyReader(pe, row)
    CD->>DNCIL: parse_method_body(reader)
    DNCIL-->>CD: CilMethodBody
    CD->>CD: Disassemble instructions
```
Sources: `[src/smda/cil/CilDisassembler.py:105-171]()`, `[src/smda/common/labelprovider/CilSymbolProvider.py:52-54]()`, `[tests/testCilRobustness.py:18-33]()`

#### Exception Handler Seeding and Tail-Call Prefix
The `CilDisassembler` also seeds exception handler entries as block starts. This is crucial because exception handler blocks often do not have direct branches pointing to them, and without explicit seeding, they might not be recovered `[tests/testCilExceptionHandling.py:100-103]`, `[tests/testCilExceptionHandling.py:131-133]()`.

The `tail.` prefix, which indicates a tail call, is recognized and handled during instruction processing. This prefix affects control flow and is important for accurate CFG recovery and analysis, as it implies that the current method's stack frame is reused by the called method. The `CilInstructionEscaper` includes `tail.` in its `_prefix_group` for consistent handling `[src/smda/cil/CilInstructionEscaper.py:283]()`.

Sources: `[tests/testCilExceptionHandling.py:100-133]()`, `[src/smda/cil/CilInstructionEscaper.py:277-284]()`

---

### Token Resolution and Operand Formatting

CIL instructions use metadata tokens (e.g., `0x06000001`) to refer to strings, types, and methods. The `resolve_token` function maps these to `dnfile` row objects, while `read_dotnet_user_string` extracts user strings from the `#US` stream `[src/smda/cil/CilDisassembler.py:27-63]()`.

To ensure report determinism, `format_operand` converts these objects into strings without embedding memory addresses, which would otherwise cause hash mismatches between runs `[src/smda/cil/CilDisassembler.py:65-103]()`, `[tests/testCilReportDeterminism.py:33-41]()`.

Sources: `[src/smda/cil/CilDisassembler.py:27-103]()`, `[tests/testCilReportDeterminism.py:33-49]()`

---

### CilSymbolProvider

The `CilSymbolProvider` maps file offsets to method names `[src/smda/common/labelprovider/CilSymbolProvider.py:14-82]()`. It handles .NET metadata symbol particularities:
*   **Ambiguity:** Multiple methods can share the same name (e.g., `.ctor` or overloaded methods). The provider tracks these in `_ambiguous_func_symbols` and returns `None` for `getAddress` calls on such names to prevent incorrect cross-referencing `[src/smda/common/labelprovider/CilSymbolProvider.py:37-80]()`, `[tests/testCilRobustness.py:79-90]()`.
*   **Encoding:** It ensures proper UTF-8 decoding of metadata strings via `decodeSymbolName` `[src/smda/common/labelprovider/CilSymbolProvider.py:33-36]()`.

Title: "Symbol Resolution Mapping Architecture"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        MName["Overloaded Method Name (.ctor)"]
        UString["User String (#US)"]
        Off["File Offset"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        CSP["CilSymbolProvider"] --> Amb["_ambiguous_func_symbols"]
        CSP --> AddrMap["_addr_to_func_symbols"]
        DN["dnfile.dnPE"] --> RT["resolve_token()"]
        RT --> US["read_dotnet_user_string()"]
    end

    MName -.-> CSP
    UString -.-> DN
    Off -.-> AddrMap
```
Sources: `[src/smda/common/labelprovider/CilSymbolProvider.py:14-82]()`, `[tests/testCilRobustness.py:79-103]()`, `[src/smda/cil/CilDisassembler.py:27-63]()`

---

### CilInstructionEscaper and Hashing

Instruction escaping in the CIL backend is handled by `CilInstructionEscaper` to normalize instructions for structural hashing (`PicHash` and `OpcHash`) `[src/smda/cil/CilInstructionEscaper.py:41-453]()`. It categorizes opcodes into groups such as `_aritlog_group`, `_cfg_group`, `_mem_group`, `_stack_group`, and `_prefix_group` (which includes prefixes like `tail.`) `[src/smda/cil/CilInstructionEscaper.py:42-284]()`.

#### Deterministic Escaping Logic
*   **Metadata Tokens:** Operands containing metadata tokens (`_TOKEN_OPERAND_TYPES`) wildcard the RID (Relative Identifier) while maintaining table type identifiers `[src/smda/cil/CilInstructionEscaper.py:19-28]()`.
*   **Branch Targets:** Intraprocedural jump targets (`_BRANCH_OPERAND_TYPES`) are wildcarded entirely to ensure hash stability across minor code layout shifts `[src/smda/cil/CilInstructionEscaper.py:32-38]()`.
*   **Prefix Handling:** Explicit prefix handling (such as `tail.`) ensures instruction signatures reflect control-flow redirection accurately `[src/smda/cil/CilInstructionEscaper.py:277-284]()`.

Sources: `[src/smda/cil/CilInstructionEscaper.py:1-453]()`, `[tests/testCilEscaperVerification.py:1-267]()`

---

### Robustness and Error Handling

The backend is hardened against malformed .NET files through several defensive strategies:
1.  **Missing Streams:** If the `#US` (User String) stream is missing, `read_dotnet_user_string` returns an `InvalidToken` rather than raising an `AttributeError` `[src/smda/cil/CilDisassembler.py:27-40]()`, `[tests/testCilRobustness.py:41-53]()`.
2.  **Corrupt Signatures:** If the metadata header is corrupted, the disassembler gracefully reports zero functions instead of crashing `[tests/testCilRobustness.py:56-69]()`.
3.  **Partial Parsing:** Failures in one method body (e.g., malformed `MethodDef` rows causing `PEFormatError`) do not abort the analysis of the remaining binary `[src/smda/cil/CilDisassembler.py:105-140]()`, `[tests/testCilRobustness.py:18-39]()`.

Sources: `[src/smda/cil/CilDisassembler.py:27-140]()`, `[tests/testCilRobustness.py:1-70]()`

---

# Page: Dalvik (Android DEX) Backend

# Dalvik (Android DEX) Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyze.py](analyze.py)
- [src/smda/dalvik/DalvikDisassembler.py](src/smda/dalvik/DalvikDisassembler.py)
- [src/smda/dalvik/DalvikInstructionEscaper.py](src/smda/dalvik/DalvikInstructionEscaper.py)
- [src/smda/dalvik/DalvikOpcodeDecoder.py](src/smda/dalvik/DalvikOpcodeDecoder.py)
- [src/smda/utility/DexFileLoader.py](src/smda/utility/DexFileLoader.py)
- [tests/testDalvikDisassembler.py](tests/testDalvikDisassembler.py)
- [tests/testDalvikStringRefsWithStrings.py](tests/testDalvikStringRefsWithStrings.py)

</details>



The Dalvik backend provides comprehensive support for disassembling and analyzing Android DEX files. It is designed to handle standard DEX structures and malformed binaries often found in malware. The backend integrates with LIEF for initial parsing while implementing a custom recursive disassembler to recover complex Control Flow Graphs (CFGs), including exception handling edges and dynamic dispatch.

Sources: `[src/smda/dalvik/DalvikDisassembler.py:1-25]`, `[src/smda/utility/DexFileLoader.py:4-13]()`

## DalvikDisassembler and DexReferenceResolver

The `DalvikDisassembler` is the primary entry point for DEX analysis, orchestrating binary loading via `DexFileLoader` and performing recursive traversal of methods.

### Analysis Pipeline and Format Support
1.  **Format Validation**: `DexFileLoader` validates the standard DEX magic (`dex\n`) and supported versions (`035`, `037`, `038`, `039`, `040`) while explicitly rejecting unsupported formats like ODEX (`dey\n`) or CDEX (`cdex`) `[src/smda/utility/DexFileLoader.py:15-39]()`.
2.  **Buffer Analysis**: Iterates through all methods identified via LIEF and the DEX header pools `[src/smda/dalvik/DalvikDisassembler.py:317-320]()`.
3.  **Function Analysis**: For each method, recursive traversal handles Dalvik-specific control flow, including `packed-switch` and `sparse-switch` payloads `[src/smda/dalvik/DalvikDisassembler.py:465-475]()`.
4.  **Orphan Discovery**: The `_discoverOrphanCodeItems` pass scans the `TYPE_CODE_ITEM` sections of the DEX file to find code blocks not reachable through standard class/method definitions `[src/smda/dalvik/DalvikDisassembler.py:339-354]()`.

### Reference Resolution
The `DexReferenceResolver` class maps Dalvik instruction pool indices (string IDs, type IDs, method IDs, field IDs) to their actual values by parsing the DEX header and associated symbol pools `[src/smda/dalvik/DalvikDisassembler.py:138-165]()`. String references are reliably recovered directly from the parsed DEX structure independently of configuration flags like `WITH_STRINGS` `[tests/testDalvikStringRefsWithStrings.py:2-8]()`.

### Analysis Pipeline Mapping
Title: "Dalvik Analysis Pipeline Mapping"
```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_Load["BinaryLoading"]
        NL_Ref["ReferenceResolution"]
        NL_Disc["OrphanDiscovery"]
    end

    subgraph Code_Entity_Space
        NL_Load --> DFL["DexFileLoader.isCompatible"]
        DFL --> DD_AB["DalvikDisassembler.analyzeBuffer"]
        DD_AB --> DRR["DexReferenceResolver"]
        DD_AB --> DOC["_discoverOrphanCodeItems"]
    end
```
Sources: `[src/smda/dalvik/DalvikDisassembler.py:138-165]`, `[src/smda/utility/DexFileLoader.py:15-39]`, `[tests/testDalvikStringRefsWithStrings.py:2-8]()`

## DalvikOpcodeDecoder

The decoder translates raw bytecode units into `DecodedDalvikInstruction` objects. It supports the full Dalvik bytecode specification, including variable-length instructions and LEB128-encoded metadata.

### Key Components
*   **LEB128 Parsing**: Implements `read_uleb128` and `read_sleb128` to decode variable-length integers used across DEX headers, method definitions, and debug information `[src/smda/dalvik/DalvikOpcodeDecoder.py:6-44]()`.
*   **Instruction Decoding**:
    *   `decode_instruction`: Performs full instruction decoding, operand extraction, and branch target calculation `[src/smda/dalvik/DalvikOpcodeDecoder.py:456-460]()`.
    *   `decode_instruction_shallow`: A high-performance variant identifying only the opcode and size during initial scanning passes `[src/smda/dalvik/DalvikDisassembler.py:14-15]()`.
*   **Opcode Metadata**: The `OPCODES` dictionary maps opcodes to `DalvikOpcode` instances storing flags such as `can_throw`, `is_terminator`, and `payload_kind` `[src/smda/dalvik/DalvikOpcodeDecoder.py:68-108]()`.

Sources: `[src/smda/dalvik/DalvikOpcodeDecoder.py:6-44]`, `[src/smda/dalvik/DalvikOpcodeDecoder.py:68-108]`, `[src/smda/dalvik/DalvikOpcodeDecoder.py:456-460]()`

## DalvikFunctionAnalysisState

This class manages the state of a single function's analysis, extending core SMDA analysis to support Dalvik's unique execution model.

### CFG Construction Heuristics
Dalvik basic blocks are terminated or branched by:
1.  **Terminators**: `return-*`, `throw`, and `goto` instructions `[src/smda/dalvik/DalvikOpcodeDecoder.py:147-154]()`, `[src/smda/dalvik/DalvikOpcodeDecoder.py:180-183]()`.
2.  **Exception Edges**: Instructions marked with `can_throw=True` (e.g., `monitor-enter`, `check-cast`, `div-int`) generate edges to exception handlers defined in the method's `try_blocks` `[src/smda/dalvik/DalvikOpcodeDecoder.py:168-171]()`.
3.  **Switch Payloads**: `packed-switch` and `sparse-switch` instructions reference data payloads located in the bytecode. The analysis state resolves these payloads to recover all branch destinations `[src/smda/dalvik/DalvikDisassembler.py:465-475]()`.

### Analysis Lifecycle Diagram
Title: "Dalvik Function Analysis Flow"
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["MethodEntryPoint"]
        B["RecursiveTraversal"]
        C["CFGRecovery"]
    end

    subgraph Code_Entity_Space
        A --> DD_AF["DalvikDisassembler.analyzeFunction"]
        DD_AF --> DFAS["DalvikFunctionAnalysisState"]
        DFAS --> DOD_DI["DalvikOpcodeDecoder.decode_instruction"]
        
        DOD_DI --> B_Check{"is_terminator"}
        B_Check -- "Yes" --> DFAS_EB["DalvikFunctionAnalysisState.endBlock"]
        B_Check -- "No" --> DFAS_AI["DalvikFunctionAnalysisState.addInstruction"]
        
        DFAS_AI --> T_Check{"can_throw"}
        T_Check -- "Yes" --> DFAS_ABQ["DalvikFunctionAnalysisState.addBlockToQueue"]
    end
```
Sources: `[src/smda/dalvik/DalvikFunctionAnalysisState.py:29-65]`, `[src/smda/dalvik/DalvikFunctionAnalysisState.py:93-117]`, `[src/smda/dalvik/DalvikOpcodeDecoder.py:68-102]()`

## DalvikInstructionEscaper and String Reference Heuristics

The `DalvikInstructionEscaper` normalizes instructions for stable hashing (`PicHash` and `OpcHash`) by masking volatile pool indices and branch offsets `[src/smda/dalvik/DalvikInstructionEscaper.py:15-27]()`.

### Instruction Grouping
Instructions are categorized into semantic groups to facilitate heuristic analysis:
*   `_aritlog_group`: Arithmetic and logical operations `[src/smda/dalvik/DalvikInstructionEscaper.py:29-139]()`.
*   `_cfg_group`: Control flow instructions (invokes, returns, branches) `[src/smda/dalvik/DalvikInstructionEscaper.py:141-178]()`.
*   `_mem_group`: Memory operations (array and field access) `[src/smda/dalvik/DalvikInstructionEscaper.py:180-229]()`.
*   `_stack_group`: Move and constant loading instructions `[src/smda/dalvik/DalvikInstructionEscaper.py:231-262]()`.

### Semantic Heuristics
The backend detects behavioral patterns during disassembly, storing them in the `heuristics` metadata tag as summarized below `[analyze.py:58-62]()`.

| Heuristic | Code Entity | Description |
| :--- | :--- | :--- |
| **reflection-hotspot** | `analyzeFunction` | Detects heavy use of `Ljava/lang/reflect/Method;->invoke` for obfuscation. |
| **string-staging** | `analyzeFunction` | Identifies centralized decoders for encrypted strings. |
| **advanced-dispatch** | `analyzeFunction` | Detects custom dispatch logic using `invoke-polymorphic` or `invoke-custom`. |

### Semantic Mapping Diagram
Title: "Dalvik Semantic Mapping"
```mermaid
graph LR
    subgraph Natural_Language_Space
        NL_OP["OpcodeAnalysis"]
        NL_GRP["SemanticGrouping"]
        NL_HEUR["BehavioralHeuristics"]
    end

    subgraph Code_Entity_Space
        OP_INV["invoke-*"] --> DIE_CFG["DalvikInstructionEscaper._cfg_group"]
        OP_CONST["const-string"] --> DIE_STK["DalvikInstructionEscaper._stack_group"]
        OP_MOVE["move-result"] --> DIE_STK
        
        DIE_CFG --> H_REFL["reflection-hotspot"]
        DIE_STK --> H_STR["string-staging"]
    end
```
Sources: `[src/smda/dalvik/DalvikInstructionEscaper.py:15-27]`, `[src/smda/dalvik/DalvikInstructionEscaper.py:29-178]`, `[src/smda/dalvik/DalvikInstructionEscaper.py:231-262]`, `[analyze.py:58-62]()`

---

# Page: ARM (32-bit) Backend

# ARM (32-bit) Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/scripts/run_perf_check.py](.github/workflows/scripts/run_perf_check.py)
- [src/smda/aarch64/AArch64Disassembler.py](src/smda/aarch64/AArch64Disassembler.py)
- [src/smda/arm/ArmBackend.py](src/smda/arm/ArmBackend.py)
- [src/smda/arm/ArmDisassembler.py](src/smda/arm/ArmDisassembler.py)
- [src/smda/arm/ArmInstructionEscaper.py](src/smda/arm/ArmInstructionEscaper.py)
- [src/smda/arm/FunctionAnalysisState.py](src/smda/arm/FunctionAnalysisState.py)
- [src/smda/arm/FunctionCandidate.py](src/smda/arm/FunctionCandidate.py)
- [src/smda/common/DominatorTree.py](src/smda/common/DominatorTree.py)
- [src/smda/common/Tarjan.py](src/smda/common/Tarjan.py)
- [tests/testArmDisassembler.py](tests/testArmDisassembler.py)
- [tests/testDisasmWindowBounds.py](tests/testDisasmWindowBounds.py)
- [tests/testEscaperFingerprint.py](tests/testEscaperFingerprint.py)
- [tests/testPackageMetadata.py](tests/testPackageMetadata.py)
- [tests/testTarjan.py](tests/testTarjan.py)

</details>



The ARM (32-bit) backend in SMDA, located in `src/smda/arm/`(), provides comprehensive disassembly and analysis capabilities for 32-bit ARM binaries, supporting both A32 (ARM mode) and T32 (Thumb-2 mode) instruction sets. The backend integrates seamlessly with the architecture-agnostic recursive disassembly engine (`RecursiveDisassembler`), delegating architecture-specific operations such as instruction decoding, function candidate identification, control flow analysis, and literal/constant pool tracking.

Sources:
- [src/smda/arm/ArmDisassembler.py:12-54]()
- [src/smda/arm/ArmBackend.py:124-141]()

## Core Components

The ARM backend consists of specialized classes and modules that work together to manage dual instruction set execution, interworking, and CFG reconstruction.

### `ArmDisassembler`

The `ArmDisassembler` class [src/smda/arm/ArmDisassembler.py:12-54]() acts as the primary entry point for disassembling ARM binaries, extending `RecursiveDisassembler` [src/smda/common/RecursiveDisassembler.py:3](). It manages interworking between A32 and T32 modes by selecting the correct instruction set for each function prior to analysis and recording this choice in the function's `architecture_metadata` [src/smda/arm/ArmDisassembler.py:48](). It also handles literal pools via `_dataBytesByFunction()` and resolves mode conflicts through `_redecodeInMode()` [src/smda/arm/ArmDisassembler.py:65-87]().

Sources:
- [src/smda/arm/ArmDisassembler.py:12-87]()
- [src/smda/common/RecursiveDisassembler.py:3]()

### `ArmBackend`

The `ArmBackend` class [src/smda/arm/ArmBackend.py:124-141]() implements the `ArchBackend` interface [src/smda/common/arch/ArchBackend.py:29-117]() for 32-bit ARM. It provides factory methods for creating the dual-mode Capstone wrapper (`ArmCapstone`), statistical scorers (`ArmTfIdf`), candidate managers (`FunctionCandidateManager`), analysis states (`FunctionAnalysisState`), and control flow analyzers (`ArmJumpTableAnalyzer`, `ArmIndirectCallAnalyzer`). Bitness is fixed to `32` [src/smda/arm/ArmBackend.py:163-165]().

Sources:
- [src/smda/arm/ArmBackend.py:124-165]()
- [src/smda/common/arch/ArchBackend.py:29-117]()

### `ArmCapstone`

The `ArmCapstone` wrapper [src/smda/arm/ArmBackend.py:58-122]() manages Capstone's ARM (`CS_MODE_ARM`) and Thumb (`CS_MODE_THUMB`) decoder instances [src/smda/arm/ArmBackend.py:68-69](). It tracks state across disassembly window boundaries to ensure that Thumb IT (If-Then) blocks are correctly re-decoded from their `it` instruction anchors, preserving condition flags [src/smda/arm/ArmBackend.py:96-107]().

Sources:
- [src/smda/arm/ArmBackend.py:58-122]()

### `FunctionAnalysisState`

The ARM-specific `FunctionAnalysisState` [src/smda/arm/FunctionAnalysisState.py:13-51]() extends the common analysis state with tracking attributes such as `arm_pending` (register values from literal loads or `movw` toward `add rd, pc`), `arm_movw`, `arm_indirect_jumps`, and `arm_declared` [src/smda/arm/FunctionAnalysisState.py:19-23](). It overrides `endsBlock` for return patterns (`bx lr`, `pop {.., pc}`) [src/smda/arm/FunctionAnalysisState.py:26-30]() and validates against branches leaving the binary memory image in `finalizeAnalysis` [src/smda/arm/FunctionAnalysisState.py:46-51]().

Sources:
- [src/smda/arm/FunctionAnalysisState.py:13-51]()

### `FunctionCandidate` and `FunctionCandidateManager`

`FunctionCandidate` [src/smda/arm/FunctionCandidate.py:6-39]() includes an `is_thumb` flag to denote target instruction sets [src/smda/arm/FunctionCandidate.py:18](). The `FunctionCandidateManager` [src/smda/arm/ArmBackend.py:151-152]() discovers entry points using prologue signatures (`is_a32_prologue` and `is_t32_prologue`) [src/smda/arm/FunctionCandidate.py:23-24]() with baseline scoring [src/smda/arm/FunctionCandidate.py:32-34]().

Sources:
- [src/smda/arm/FunctionCandidate.py:6-39]()
- [src/smda/arm/ArmBackend.py:151-152]()

### Diagram: ARM Backend Architecture and Code Entity Mapping

```mermaid
graph TD
    RecursiveDisassembler["RecursiveDisassembler"] --> ArmDisassembler["ArmDisassembler.py"]
    ArmDisassembler --> ArmBackend["ArmBackend.py"]
    ArmDisassembler --> ArmCapstone["ArmCapstone"]
    ArmDisassembler --> FunctionAnalysisState["FunctionAnalysisState.py"]
    ArmDisassembler --> FunctionCandidateManager["FunctionCandidateManager"]
    ArmBackend --> ArmCapstone
    ArmBackend --> ArmTfIdf["ArmTfIdf"]
    ArmBackend --> FunctionCandidateManager
    ArmBackend --> FunctionAnalysisState
    ArmBackend --> ArmJumpTableAnalyzer["ArmJumpTableAnalyzer"]
    ArmBackend --> ArmIndirectCallAnalyzer["ArmIndirectCallAnalyzer"]
    FunctionCandidateManager --> FunctionCandidate["FunctionCandidate.py"]
    FunctionCandidate --> definitions["definitions.py"]
    FunctionAnalysisState --> definitions
    ArmInstructionEscaper["ArmInstructionEscaper.py"] --> definitions
```
Sources:
- [src/smda/arm/ArmDisassembler.py:12-54]()
- [src/smda/arm/ArmBackend.py:124-161]()
- [src/smda/arm/FunctionAnalysisState.py:13-19]()
- [src/smda/arm/FunctionCandidate.py:6-18]()
- [src/smda/arm/ArmInstructionEscaper.py:171-182]()

---

## Dataflow and Analyzers

The ARM backend utilizes specialized analysis modules to resolve complex control flow structures and constant references.

- `ArmJumpTableAnalyzer`: Resolves switch-cases and jump tables driven by base registers and literal/offset pools [src/smda/arm/ArmBackend.py:157-158]().
- `ArmIndirectCallAnalyzer`: Resolves indirect branches and function pointers, including GOT-based import stubs [src/smda/arm/ArmBackend.py:160-161]().
- `ArmTfIdf`: Computes statistical frequency distributions over mnemonic groups to support function scoring [src/smda/arm/ArmBackend.py:148-149]().

Sources:
- [src/smda/arm/ArmBackend.py:148-161]()

### Diagram: ARM Instruction Analysis Data Flow

```mermaid
graph TD
    CapstoneTuple["CapstoneInstructionTuple"] --> ModeCheck{"ThumbMode?"}
    ModeCheck -- Yes --> ThumbDecoder["ArmCapstone.thumb"]
    ModeCheck -- No --> ArmDecoder["ArmCapstone.arm"]
    ThumbDecoder --> Decode["ArmCapstone.disasm_lite"]
    ArmDecoder --> Decode
    Decode --> Analyze["ArmBackend.analyzeInstruction"]
    Analyze --> UpdateState["FunctionAnalysisState"]
    UpdateState --> TrackPending["arm_pending"]
    UpdateState --> TrackMovw["arm_movw"]
    UpdateState --> TrackJumps["arm_indirect_jumps"]
    Analyze --> ExtractCFG["ControlFlowAndReturns"]
    ExtractCFG --> Result["DisassemblyResult"]
    UpdateState --> Finalize["FunctionAnalysisState.finalizeAnalysis"]
    Finalize --> CheckBounds{"BranchesOutsideImage?"}
    CheckBounds -- Yes --> Revert["RevertFunctionCandidate"]
    CheckBounds -- No --> Store["StoreSmdaFunction"]
```
Sources:
- [src/smda/arm/ArmBackend.py:58-122]()
- [src/smda/arm/ArmBackend.py:189-772]()
- [src/smda/arm/FunctionAnalysisState.py:19-51]()

---

## `ArmInstructionEscaper`

The `ArmInstructionEscaper` [src/smda/arm/ArmInstructionEscaper.py:171-313]() is responsible for generating normalized architecture-agnostic hashes (`PicHash` and `OpcHash`). It operates via:
- **Mnemonic Escaping**: Reduces conditional mnemonics and aliases to base operations (e.g., `addeq.w` and `adds` map to `add`) and categorizes them into functional groups [src/smda/arm/ArmInstructionEscaper.py:181-200]().
- **Operand Escaping**: Wildcards relocation-sensitive operands, branch targets, PC-relative literals, and immediate loads [src/smda/arm/ArmInstructionEscaper.py:202-204]().
- **Binary Escaping**: Normalizes instruction byte representations across A32, T16, and T32 formats [src/smda/arm/ArmInstructionEscaper.py:92-168]().

Sources:
- [src/smda/arm/ArmInstructionEscaper.py:92-313]()

---

## Thumb/ARM Mode Handling

The backend handles dual instruction set execution explicitly:
- **Mode Detection**: `FunctionCandidateManager` inspects symbol tables, pointer bit 0, and calling contexts to assign execution modes [src/smda/arm/ArmBackend.py:128-132]().
- **Dynamic Switching**: `ArmCapstone` toggles decoding modes per function [src/smda/arm/ArmDisassembler.py:45-47]().
- **Mode Conflicts**: `ArmDisassembler._redecodeInMode` handles contradictions by reverting incorrectly decoded functions and re-queueing them in the correct instruction set [src/smda/arm/ArmDisassembler.py:65-87]().

Sources:
- [src/smda/arm/ArmDisassembler.py:45-87]()
- [src/smda/arm/ArmBackend.py:128-132]()

---

## Current Maturity Relative to AArch64

The 32-bit ARM backend shares foundational design patterns with `AArch64Backend`. While AArch64 focuses on 64-bit address spaces and hardening features (PAC/BTI), the ARM backend handles A32/T32 interworking, IT block window tracking, and literal pool management. Both components are validated against regression corpora in the test suite (`tests/testArmDisassembler.py`()).

Sources:
- [tests/testArmDisassembler.py:1-163]()

---

# Page: Data Model: SmdaReport, SmdaFunction, and Related Classes

# Data Model: SmdaReport, SmdaFunction, and Related Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/SmdaFunction.py](src/smda/common/SmdaFunction.py)
- [src/smda/common/SmdaReport.py](src/smda/common/SmdaReport.py)
- [tests/testCommonModels.py](tests/testCommonModels.py)
- [tests/testSmdaReportBuffer.py](tests/testSmdaReportBuffer.py)

</details>



This page provides a high-level overview of the SMDA data model hierarchy, which represents the final output of the disassembly engine. The model is organized as a hierarchical tree of objects encapsulating the recovered Control Flow Graph (CFG), metadata, and binary characteristics. 

For detailed specifications, field definitions, and low-level methods, see the child pages:
- **[SmdaReport](#4.1)** — SmdaReport fields, methods, IAT population, buffer embedding, and pickling.
- **[SmdaFunction, SmdaBasicBlock, and SmdaInstruction](#4.2)** — SmdaFunction details, hashing, block structures, and instruction-level attributes.

---

## Overview of the Data Hierarchy

The SMDA data model follows a strict parent-child relationship designed to facilitate easy traversal of a binary's structure. At the top level, a single `SmdaReport` represents the entire analyzed artifact, which then contains multiple `SmdaFunction` objects. Each function is further broken down into `SmdaBasicBlock` objects, which finally contain individual `SmdaInstruction` objects.

### Entity Relationship Diagram

The following diagram illustrates how the natural language concepts of a binary report map to specific code entities within the `smda.common` namespace.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BinaryAnalysisReport"]
        B["Function"]
        C["BasicBlock"]
        D["Instruction"]
    end

    subgraph "CodeEntitySpace"
        A1["SmdaReport"]
        B1["SmdaFunction"]
        C1["SmdaBasicBlock"]
        D1["SmdaInstruction"]
    end

    A -- "represented by" --> A1
    B -- "represented by" --> B1
    C -- "represented by" --> C1
    D -- "represented by" --> D1

    A1 -->|contains many| B1
    B1 -->|contains many| C1
    C1 -->|contains many| D1
```
Sources: [src/smda/common/SmdaReport.py:79-125](), [src/smda/common/SmdaFunction.py:175-180](), [src/smda/common/SmdaInstruction.py:13-33]()

---

## SmdaReport Overview

The `SmdaReport` class is the primary container for all analysis results. It stores global information such as the `base_addr`, `architecture`, `bitness`, and various cryptographic hashes (`sha256`, `pe_header_hash`) [src/smda/common/SmdaReport.py:79-125](). It also manages the `xcfg`, a dictionary mapping function offsets to `SmdaFunction` objects [src/smda/common/SmdaReport.py:114]().

Key capabilities managed at the report level include:
*   **CFG Management:** Methods to retrieve functions by address or iterate through them [tests/testCommonModels.py:70-71]().
*   **Binary Synthesis:** Support for reconstructing a valid binary from the report data.
*   **Buffer Storage:** Options to embed and pack the original binary buffer using base85 and zlib compression for standalone portability [src/smda/common/SmdaReport.py:609-629]().

For detailed field definitions, IAT population logic, buffer packing (`_packBuffer`), and metadata handling, see **[SmdaReport](#4.1)**.

Sources: [src/smda/common/SmdaReport.py:79-125](), [src/smda/common/SmdaReport.py:114](), [src/smda/common/SmdaReport.py:609-629](), [tests/testCommonModels.py:70-71]()

---

## SmdaFunction, SmdaBasicBlock, and SmdaInstruction Overview

The lower levels of the hierarchy focus on code structure and semantics:

*   **SmdaFunction:** Represents a single recovered function, storing graph metrics like `nesting_depth` and strongly connected components (`strongly_connected_components`) [src/smda/common/SmdaFunction.py:175-180](). It also generates specialized hashes like `pic_hash` and `opc_hash` for similarity matching [src/smda/common/SmdaFunction.py:600-601]().
*   **SmdaBasicBlock:** A contiguous sequence of instructions with a single entry and exit point [src/smda/common/SmdaBasicBlock.py:13-33]().
*   **SmdaInstruction:** The smallest unit, containing raw `bytes`, `mnemonic`, and `operands` [src/smda/common/SmdaInstruction.py:13-33](). It can lazily provide detailed Capstone instruction objects via `getDetailed()` [src/smda/common/SmdaInstruction.py:153-157]().

For details on hashing algorithms, block normalization, data references, and exception handling try ranges, see **[SmdaFunction, SmdaBasicBlock, and SmdaInstruction](#4.2)**.

Sources: [src/smda/common/SmdaFunction.py:175-180](), [src/smda/common/SmdaFunction.py:600-601](), [src/smda/common/SmdaBasicBlock.py:13-33](), [src/smda/common/SmdaInstruction.py:13-33](), [src/smda/common/SmdaInstruction.py:153-157]()

---

## Serialization and Persistence

SMDA is designed for interoperability and efficient storage. The data model supports three primary forms of persistence:

1. **Dictionary Serialization (`toDict` / `fromDict`):** All classes implement `toDict()` to export their state into standard Python dictionaries suitable for JSON serialization. `fromDict()` reconstructs the object graph from these dictionaries.
2. **Pickling and Multiprocessing:** The model is compatible with Python's `pickle` module, enabling usage in `multiprocessing` workflows. To support pickling across process boundaries, classes like `SmdaInstruction` exclude non-picklable `ctypes` pointers (such as Capstone instruction details) during state export and recreate them lazily upon access [src/smda/common/SmdaInstruction.py:142-145]().
3. **Lazy Loading with `LazyIntKeyDict`:** To handle large reports efficiently, SMDA uses `LazyIntKeyDict` [src/smda/common/SmdaFunction.py:90-174](). This enables dictionaries with integer keys (common in CFGs) to be stored as strings in JSON formats while converting back to integers transparently upon access [tests/testCommonModels.py:41-45]().

### Serialization Flow Diagram

```mermaid
graph LR
    A["SmdaReportObject"] -- "toDict()" --> B["PythonDict"]
    B -- "json.dump()" --> C["JSONFile"]
    C -- "json.load()" --> D["PythonDict"]
    D -- "fromDict()" --> E["SmdaReportObject"]
    
    A -- "pickle.dumps()" --> F["ByteStream"]
    F -- "pickle.loads()" --> A
```
Sources: [src/smda/common/SmdaInstruction.py:142-145](), [src/smda/common/SmdaFunction.py:90-174](), [tests/testCommonModels.py:41-45]()

---

## Version Compatibility

The SMDA data model includes logic to handle legacy reports. When importing older reports via `fromDict()`, SMDA inspects the `smda_version` string and recomputes fields that may have changed due to algorithm or escaper updates:
* **Hashing:** `pic_hash` is recalculated if the report was generated by an older engine version with different instruction escaping rules. This includes specific version checks for AArch64, Intel, CIL, and Dalvik PIC hashing [src/smda/common/SmdaFunction.py:38-64]().
* **Metrics:** If structural metrics like `nesting_depth` are missing from legacy metadata, they are re-derived during the import process [tests/testCommonModels.py:172-175](). The `_reportVersionKey` and `_isBeforeEscapeVersion` functions are used to determine if a report's version is older than a specific escaper version, triggering recalculation [src/smda/common/SmdaFunction.py:72-81]().

Sources: [src/smda/common/SmdaFunction.py:38-64](), [src/smda/common/SmdaFunction.py:72-81](), [tests/testCommonModels.py:172-175]()

---

# Page: SmdaReport

# SmdaReport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/BinaryInfo.py](src/smda/common/BinaryInfo.py)
- [src/smda/common/SmdaFunction.py](src/smda/common/SmdaFunction.py)
- [src/smda/common/SmdaReport.py](src/smda/common/SmdaReport.py)
- [src/smda/common/labelprovider/MachoSymbolProvider.py](src/smda/common/labelprovider/MachoSymbolProvider.py)
- [tests/testCommonModels.py](tests/testCommonModels.py)
- [tests/testSmdaReportBuffer.py](tests/testSmdaReportBuffer.py)
- [tests/testSmdaReportFromXmetadata.py](tests/testSmdaReportFromXmetadata.py)
- [tests/testXmetadataNormalization.py](tests/testXmetadataNormalization.py)

</details>



The `SmdaReport` class serves as the primary data container and entry point for accessing the results of an SMDA analysis [src/smda/common/SmdaReport.py:79-114](). It encapsulates the recovered Control Flow Graph (CFG) via `SmdaFunction` and `SmdaBasicBlock` instances, binary metadata, disassembly statistics, format-specific symbol tables (`xmetadata`), and global cross-references [src/smda/common/SmdaReport.py:115-181](). It is engineered for complete serialization via JSON dictionaries and Python `pickle` streams, and it provides robust lookup and navigation routines [tests/testCommonModels.py:72-87]().

Sources: [src/smda/common/SmdaReport.py:79-114](), [src/smda/common/SmdaReport.py:115-181](), [tests/testCommonModels.py:72-87]()

---

## Core Fields and Structure

An `SmdaReport` instance aggregates structural metadata from `BinaryInfo` and runtime states generated by the recursive disassembly engine [src/smda/common/SmdaReport.py:115-181]().

| Field | Description | Source |
|:---|:---|:---|
| `xcfg` | A dictionary mapping function offsets (`int`) to `SmdaFunction` objects. | [src/smda/common/SmdaReport.py:114-114]() |
| `xmetadata` | Static format tables: `exported_functions`, `exported_symbols`, `imported_functions`, and `symbols`. | [src/smda/common/SmdaReport.py:144-144]() |
| `xheader` | Raw header bytes of the analyzed binary. | [src/smda/common/SmdaReport.py:115-115]() |
| `base_addr` | Virtual base address used during analysis. | [src/smda/common/SmdaReport.py:82-82]() |
| `architecture` | Target CPU architecture (e.g., `"intel"`, `"aarch64"`, `"cil"`, `"dalvik"`). | [src/smda/common/SmdaReport.py:80-80]() |
| `bitness` | Word size of the binary (32 or 64). | [src/smda/common/SmdaReport.py:85-85]() |
| `pe_header_hash` | IMPhash-like cryptographic structural hash of the PE header. | [src/smda/common/SmdaReport.py:116-116]() |
| `buffer` | Original binary content (optional, compressed via zlib and base85). | [src/smda/common/SmdaReport.py:87-87]() |

Sources: [src/smda/common/SmdaReport.py:79-114](), [src/smda/common/SmdaReport.py:115-181]()

---

## Data Flow: Analysis to Report

The following diagram illustrates how the `SmdaReport` constructor ingests disassembly results and `BinaryInfo` data to materialize the report structure, bridging high-level analytical concepts to the underlying code entities.

Title: "SmdaReport Initialization and CFG Conversion Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DisassemblyResult["DisassemblyEngineResult"]
        BinaryInfo["BinaryFileMetadata"]
    end

    subgraph "CodeEntitySpace"
        SmdaReport_init["SmdaReport.__init__(disassembly, config, buffer)"]
        _convertCfg["SmdaReport._convertCfg(disassembly, config)"]
        DisassemblyStatistics["DisassemblyStatistics(disassembly)"]
        xmetadata_pop["SmdaReport.xmetadata Normalization"]
    end

    BinaryInfo -->|"architecture, base_addr, bitness"| SmdaReport_init
    DisassemblyResult -->|"errors, status, duration"| SmdaReport_init
    DisassemblyResult -->|"xcfg dictionary"| _convertCfg
    _convertCfg -->|"SmdaFunction instances"| SmdaReport_init
    DisassemblyResult -->|"statistics"| DisassemblyStatistics
    DisassemblyStatistics --> SmdaReport_init
    BinaryInfo -->|"export/import tables"| xmetadata_pop
    xmetadata_pop --> SmdaReport_init
```

Sources: [src/smda/common/SmdaReport.py:115-181]()

---

## Key Methods and Navigation API

`SmdaReport` exposes helper methods to inspect functions, basic blocks, and instructions across the recovered binary:

*   `getFunctions()`: Returns an iterator yielding all `SmdaFunction` instances stored in `xcfg`.
*   `getFunction(offset)`: Retrieves a specific `SmdaFunction` by its starting virtual address, returning `None` if absent.
*   `findBlockByContainedAddress(address)`: Utilizes an internal `BlockLocator` index to resolve which `SmdaBasicBlock` contains the target virtual address [src/smda/common/SmdaReport.py:25-25]().
*   `getCapstone()`: Maintains a lazily initialized `capstone.Cs` instance configured for the target architecture and bitness, supporting instruction re-decoding [src/smda/common/SmdaReport.py:128-130]().
*   `synthesizeBinary()`: Reconstructs an executable binary image using the report contents and binary buffer.

Sources: [src/smda/common/SmdaReport.py:25-25](), [src/smda/common/SmdaReport.py:128-130](), [src/smda/common/SmdaReport.py:79-114]()

---

## IAT Population and Xmetadata Normalization

The `xmetadata` attribute aggregates symbol tables and export/import maps across executable formats [src/smda/common/BinaryInfo.py:25-50](). 

*   **Static Symbols:** Collected via format-specific providers (`PeSymbolProvider`, `ElfSymbolProvider`, `MachoSymbolProvider`), mapping virtual addresses to symbol names [src/smda/common/BinaryInfo.py:9-11]().
*   **Import Resolution:** Mappings are normalized to consistently record imported APIs as addresses pointing to `(library_name, function_name)` tuples [tests/testXmetadataNormalization.py:90-96]().
*   **Validation:** `fromDict()` enforces structural invariants on `xmetadata` keys (`exported_functions`, `exported_symbols`, `imported_functions`, `symbols`) to prevent downstream type errors during analysis [tests/testSmdaReportFromXmetadata.py:6-17]().

Title: "Metadata and IAT Normalization Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PeSymbolProvider["PeSymbolProvider.collectSymbols()"]
        ElfSymbolProvider["ElfSymbolProvider.collectSymbols()"]
        MachoSymbolProvider["MachoSymbolProvider.collectSymbols()"]
    end

    subgraph "CodeEntitySpace"
        BinaryInfo["BinaryInfo"]
        SmdaReport_xmetadata["SmdaReport.xmetadata"]
        fromDict["SmdaReport.fromDict()"]
    end

    PeSymbolProvider -->|"PE Exports/Imports"| BinaryInfo
    ElfSymbolProvider -->|"ELF Symbols/Relocations"| BinaryInfo
    MachoSymbolProvider -->|"Mach-O Trie/N_LIST"| BinaryInfo
    BinaryInfo -->|"normalized dicts"| SmdaReport_xmetadata
    SmdaReport_xmetadata -->|"JSON serialization"| fromDict
    fromDict -->|"validation & dict casting"| SmdaReport_xmetadata
```

Sources: [src/smda/common/BinaryInfo.py:9-50](), [tests/testSmdaReportFromXmetadata.py:6-17](), [tests/testXmetadataNormalization.py:90-96]()

---

## Buffer Embedding and Compression

When `STORE_BUFFER` is enabled in `SmdaConfig`, the raw binary payload can be embedded directly within the report.

*   **Compression and Encoding (`_packBuffer`)**: Raw bytes are compressed using `zlib` and encoded into ASCII-safe `base85` strings to ensure JSON compatibility [tests/testSmdaReportBuffer.py:61-65]().
*   **Decompression (`_unpackBuffer`)**: Reverses the base85 decoding and zlib decompression to recover exact buffer bytes [tests/testSmdaReportBuffer.py:61-65]().
*   **Robustness**: Corrupt or malformed buffer strings gracefully degrade to `None` during report loading rather than aborting deserialization [tests/testSmdaReportBuffer.py:94-103]().
*   **Binary Synthesis (`synthesizeBinary`)**: Leverages the embedded buffer and report structure to reconstruct executable binaries via `BinarySynthesizer`.

Sources: [tests/testSmdaReportBuffer.py:61-103]()

---

## Serialization, Pickling, and Lazy Loading

`SmdaReport` instances support complete round-trip serialization through JSON (`toDict()` / `fromDict()`) and Python `pickle`.

*   **LazyIntKeyDict**: JSON keys are always strings. `LazyIntKeyDict` wraps dictionaries with integer keys (such as `xcfg` and block references), converting string keys to integers on first access or comparison to optimize memory overhead and startup time [src/smda/common/SmdaFunction.py:90-174]().
*   **Pickle Safety**: Ctypes pointers inside `capstone.Cs` and `CsInsn` instances cannot be pickled directly. Instruction objects strip unpicklable `detailed` instruction objects during serialization, allowing lazy re-initialization via `getCapstone()` upon unpickling.

Sources: [src/smda/common/SmdaFunction.py:90-174]()

---

# Page: SmdaFunction, SmdaBasicBlock, and SmdaInstruction

# SmdaFunction, SmdaBasicBlock, and SmdaInstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/aarch64/AArch64InstructionEscaper.py](src/smda/aarch64/AArch64InstructionEscaper.py)
- [src/smda/common/ExceptionHandling.py](src/smda/common/ExceptionHandling.py)
- [src/smda/common/SmdaBasicBlock.py](src/smda/common/SmdaBasicBlock.py)
- [src/smda/common/SmdaInstruction.py](src/smda/common/SmdaInstruction.py)
- [src/smda/common/labelprovider/GoLabelProvider.py](src/smda/common/labelprovider/GoLabelProvider.py)
- [tests/testGoSymbolProvider.py](tests/testGoSymbolProvider.py)
- [tests/testLazyIntKeyDict.py](tests/testLazyIntKeyDict.py)
- [tests/testSmdaFunctionPicHashNone.py](tests/testSmdaFunctionPicHashNone.py)
- [tests/testSmdaInstructionDetailAArch64.py](tests/testSmdaInstructionDetailAArch64.py)
- [tests/testSmdaReportPickle.py](tests/testSmdaReportPickle.py)

</details>



## Purpose and Scope

This page details the primary data models representing the disassembled Control Flow Graph (CFG) in SMDA: `SmdaFunction`, `SmdaBasicBlock`, and `SmdaInstruction`, alongside supporting structures like `LazyIntKeyDict`. These classes provide the core interface for traversing functions, basic blocks, and instructions while managing complex analytical metrics, position-independent hashing, and data reference recovery.

Sources: `[src/smda/common/SmdaFunction.py:90-192]`, `[src/smda/common/SmdaBasicBlock.py:14-30]`, `[src/smda/common/SmdaInstruction.py:13-33]()`

---

## SmdaFunction and LazyIntKeyDict

The `SmdaFunction` class represents a single recovered function within an SMDA analysis report. It acts as a container for basic blocks and provides methods for calculating graph-theoretic properties and position-independent hashes.

### Key Implementation Details
*   **Lazy Initialization**: To optimize memory usage and JSON deserialization overhead during large-scale analysis, `SmdaFunction` uses `LazyIntKeyDict` (`[src/smda/common/SmdaFunction.py:90-174]`) for mapping offsets to blocks and references, delaying full key materialization until access occurs.
*   **Graph Analysis**: Upon finalization, the function calculates its Strongly Connected Components (SCC) using Tarjan's algorithm, nesting depth via dominator tree construction, binary weight (`binweight`), and API thunk detection (`isApiThunk`).
*   **Hashing & Escaping Versioning**: Position-independent hashing relies on architecture-specific escapers (`[src/smda/aarch64/AArch64InstructionEscaper.py:22-313]`, `[src/smda/intel/IntelInstructionEscaper.py]()`). SMDA tracks version constants to ensure compatibility across analysis runs, such as `AARCH64_PIC_HASH_ESCAPE_VERSION`, `INTEL_PIC_HASH_ESCAPE_VERSION`, `CIL_PIC_HASH_ESCAPE_VERSION`, and `DALVIK_PIC_HASH_ESCAPE_VERSION`.
*   **Exception Handling Try Ranges**: Functions may incorporate exception handling metadata outlining try-except or landing pad ranges (e.g., via structured exception handling or language-specific runtimes like .NET CIL / C++ EH), mapping protected byte ranges to handler blocks.

### Significant Methods
| Method | Description |
|:---|:---|
| `fromDict(data, smda_report)` | Reconstructs a function instance from a dictionary, ensuring required metadata fields like `binweight` and `blocks` are present. |
| `getNormalizedBlockRefs()` | Returns a dictionary of block transitions where targets are normalized to offsets relative to the function start. |
| `isApiThunk()` | Identifies if the function is a simple wrapper (thunk) around an API call. |
| `getPicHashAsHex()` | Returns the PicHash as a hexadecimal string. Handles cases where `pic_hash` is `None` by returning `None` instead of raising an error `[tests/testSmdaFunctionPicHashNone.py:8-15]()`. |

### Data Model Structure
The following diagram illustrates the relationship between `SmdaFunction` and its constituent components, bridging conceptual CFG elements to concrete code entities.

**SmdaFunction Composition**
```mermaid
classDiagram
class SmdaFunction {
    +int offset
    +int binweight
    +float confidence
    +Dict blocks
    +Dict apirefs
    +List inrefs
    +getPicHash()
    +getInstructions()
    +getPicHashAsHex()
}
class SmdaBasicBlock {
    +int offset
    +int length
    +List instructions
    +getPredecessors()
    +getSuccessors()
}
class SmdaInstruction {
    +int offset
    +string bytes
    +string mnemonic
    +string operands
    +getDetailed()
    +getDataRefs()
}
SmdaFunction "1" *-- "many" SmdaBasicBlock : "contains"
SmdaBasicBlock "1" *-- "many" SmdaInstruction : "contains"
SmdaFunction ..> LazyIntKeyDict : "uses for storage"
```
Sources: `[src/smda/common/SmdaFunction.py:90-192]`, `[src/smda/common/SmdaBasicBlock.py:14-30]`, `[src/smda/common/SmdaInstruction.py:13-33]`, `[tests/testSmdaFunctionPicHashNone.py:8-15]()`

---

## SmdaBasicBlock

`SmdaBasicBlock` (`[src/smda/common/SmdaBasicBlock.py:15-30]()`) represents a sequence of instructions characterized by a single entry point and one or more exit points.

*   **Hashing**: It provides `getPicBlockHash()` and `getOpcBlockHash()`, which apply localized versioned hashing to the block's instruction sequence (`[src/smda/common/SmdaBasicBlock.py:71-125]()`). These methods compute sha256 digests over escaped binary or opcode sequences, truncating to 64 bits (`[src/smda/common/SmdaBasicBlock.py:71-114]()`). The hashes are lazily computed and cached in `_picblockhash` and `_opcblockhash` fields, initialized to a `_UNSET` sentinel value (`[src/smda/common/SmdaBasicBlock.py:11-38]()`).
*   **CFG Traversal**: Predecessors and successors are resolved by querying the parent function's `blockrefs` map and a lazily computed `_blockrefs_reverse` index (`[src/smda/common/SmdaBasicBlock.py:127-142]()`).
*   **Pickling**: Custom `__getstate__` and `__setstate__` methods handle the `_UNSET` sentinel during pickling to ensure correct hash state restoration (`[src/smda/common/SmdaBasicBlock.py:40-57]()`).

Sources: `[src/smda/common/SmdaBasicBlock.py:11-142]`, `[tests/testSmdaReportPickle.py:40-109]()`

---

## SmdaInstruction

The `SmdaInstruction` class (`[src/smda/common/SmdaInstruction.py:15-31]()`) wraps raw disassembly metadata (`bytes`, `mnemonic`, `operands`) and bridges into the Capstone engine for detailed operand inspection.

### Detailed Analysis and x87 Handling
The `getDetailed()` method returns a Capstone `CsInsn` object (`[src/smda/common/SmdaInstruction.py:154-180]()`). A specific edge case handled here involves x87 instructions (like `FSTCW`) that may include a `WAIT` (`0x9b`) prefix (`[src/smda/common/SmdaInstruction.py:32-35]()`). Capstone decodes these as two separate instructions (`wait` + `fnstcw`), which `SmdaInstruction` reconciles to return the span-consistent operation. Furthermore, `__getstate__` suppresses the cached `detailed` field during pickling since Capstone `CsInsn` structures contain unpicklable ctypes pointers (`[src/smda/common/SmdaInstruction.py:143-146]()`).

### Data Reference Recovery
`getDataRefs()` identifies memory addresses referenced by the instruction (`[src/smda/common/SmdaInstruction.py:65-141]()`):
1.  **Static Analysis**: Consults `smda_report.data_refs_from` for previously indexed references (`[src/smda/common/SmdaInstruction.py:82-86]()`).
2.  **Intel Backend**: Parses `X86_OP_IMM` and `X86_OP_MEM` operands (including RIP-relative addressing) to locate in-image targets (`[src/smda/common/SmdaInstruction.py:87-108]()`).
3.  **AArch64 Backend**: Parses `ARM64_OP_IMM` and base-zero `ARM64_OP_MEM` operands against valid memory image bounds (`[src/smda/common/SmdaInstruction.py:109-139]()`).

**Instruction Data Flow**
```mermaid
flowchart TD
subgraph "InstructionEntity"
SI["SmdaInstruction"]
end

subgraph "ExternalProviders"
CAP["CapstoneEngine"]
REP["SmdaReport.data_refs_from"]
end

SI -- "getDetailed()" --> CAP
SI -- "getDataRefs()" --> REP

CAP -- "x86/AArch64 Operands" --> SI
REP -- "Static Data Xrefs" --> SI

SI -- "IntelInstructionEscaper" --> M["MnemonicGrouping(A/C/M/S/X)"]
```
Sources: `[src/smda/common/SmdaInstruction.py:15-147]`, `[tests/testSmdaInstructionDetailAArch64.py:40-51]()`

---

## LazyIntKeyDict

`LazyIntKeyDict` (`[src/smda/common/SmdaFunction.py:90-174]()`) is a specialized dictionary subclass designed for storing function and block collections keyed by integer memory addresses.

*   **Motivation**: JSON serialization enforces string-only keys. When reports are loaded via `fromDict`, address keys are initially strings.
*   **Behavior**: It preserves raw string-keyed data and converts keys to integers (`int(k)`) transparently upon first access or comparison (`__getitem__`, `keys()`, `__eq__`, etc.) (`[src/smda/common/SmdaFunction.py:110-147]()`).
*   **Pickling Safety**: It implements custom `__new__` logic to ensure conversion state variables are initialized even when the `__init__` constructor is bypassed during unpickling or multiprocessing worker delegation (`[src/smda/common/SmdaFunction.py:91-98]()`).
*   **Serialization**: `LazyIntKeyDict` can be directly serialized to JSON, preserving its string-keyed state if no integer key access has occurred (`[tests/testLazyIntKeyDict.py:8-15]()`).

Sources: `[src/smda/common/SmdaFunction.py:90-174]`, `[tests/testLazyIntKeyDict.py:8-25]()`

---

# Page: Binary Loading and Format Parsing

# Binary Loading and Format Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/utility/ElfFileLoader.py](src/smda/utility/ElfFileLoader.py)
- [src/smda/utility/FileLoader.py](src/smda/utility/FileLoader.py)
- [src/smda/utility/MachoFileLoader.py](src/smda/utility/MachoFileLoader.py)
- [src/smda/utility/PeFileLoader.py](src/smda/utility/PeFileLoader.py)
- [tests/elf_header_segment_aarch64_xored](tests/elf_header_segment_aarch64_xored)
- [tests/testElfFileLoader.py](tests/testElfFileLoader.py)
- [tests/testFileFormatParsers.py](tests/testFileFormatParsers.py)
- [tests/testMachoFileLoader.py](tests/testMachoFileLoader.py)
- [tests/testPeFileLoader.py](tests/testPeFileLoader.py)

</details>



The binary loading subsystem is responsible for transforming raw input bytes into a structured memory representation suitable for disassembly. It handles format identification, virtual memory mapping (applying section/segment layouts), and metadata extraction (architecture, bitness, and base addresses).

### Overview of the Loading Pipeline

The loading process follows a standardized lifecycle orchestrated by the `FileLoader` class [src/smda/utility/FileLoader.py:13-35](). When a file or buffer is provided, SMDA attempts to identify the container format and map it into a virtual address space [src/smda/utility/FileLoader.py:58-88]().

1.  **Format Identification**: Each loader implements `isCompatible(data)` to check for magic bytes (e.g., `MZ`, `\x7fELF`) [src/smda/utility/ElfFileLoader.py:150-152](), [src/smda/utility/PeFileLoader.py:29-30]().
2.  **Shared Parsing**: For supported formats, a single `lief.parse()` call is performed to avoid redundant parsing across different metadata accessors [src/smda/utility/FileLoader.py:59-70]().
3.  **Virtual Mapping**: The `mapBinary()` method creates a `bytearray` representing the process memory, copying sections or segments from the raw file to their respective virtual offsets [src/smda/utility/PeFileLoader.py:39-129]().
4.  **Metadata Extraction**: The orchestrator extracts the `base_addr`, `architecture`, `bitness`, and `code_areas` to populate a `BinaryInfo` object [src/smda/utility/FileLoader.py:75-87](), [src/smda/common/BinaryInfo.py:25-75]().

Sources: [src/smda/utility/FileLoader.py:13-88](), [src/smda/common/BinaryInfo.py:25-75](), [src/smda/utility/ElfFileLoader.py:150-152](), [src/smda/utility/PeFileLoader.py:29-30](), [src/smda/utility/PeFileLoader.py:39-129]()

### Code Entity Map: Loading Orchestration

The following diagram illustrates how requests from natural language space interact with the binary loading subsystem and its code entities.

**Binary Loading Orchestration**
```mermaid
graph TD
    subgraph "Natural Language: Loading Request"
        Input["Raw Binary / File Path"]
    end

    subgraph "Code Entity Space: smda.utility"
        FL["FileLoader"]
        PE["PeFileLoader"]
        ELF["ElfFileLoader"]
        MACHO["MachoFileLoader"]
        DELPHI["DelphiKbFileLoader"]
        DEX["DexFileLoader"]
        BI["BinaryInfo"]
    end

    Input -->|"Initializes"| FL
    FL -->|"Calls isCompatible"| PE
    FL -->|"Calls isCompatible"| ELF
    FL -->|"Calls isCompatible"| MACHO
    FL -->|"Calls isCompatible"| DELPHI
    FL -->|"Calls isCompatible"| DEX
    
    PE -.->|"Returns mapped bytes"| FL
    ELF -.->|"Returns mapped bytes"| FL
    MACHO -.->|"Returns mapped bytes"| FL
    DELPHI -.->|"Returns mapped bytes"| FL
    DEX -.->|"Returns mapped bytes"| FL

    FL -->|"Populates"| BI
    
    style BI stroke-width:2px
```
Sources: [src/smda/utility/FileLoader.py:13-27](), [src/smda/utility/FileLoader.py:59-70]()

---

## Component Details

### FileLoader and BinaryInfo [5.1]
The `FileLoader` acts as collaborative entry point for file-based analysis, maintaining the `file_loaders` registry (`PeFileLoader`, `ElfFileLoader`, `MachoFileLoader`, `DelphiKbFileLoader`, `DexFileLoader`) [src/smda/utility/FileLoader.py:26](). The `FileLoader` orchestrates the parsing and mapping process, ensuring that a single `lief.parse()` call is shared across all accessors for efficiency [src/smda/utility/FileLoader.py:59-70](). The resulting `BinaryInfo` object functions as a Data Transfer Object (DTO) that carries the mapped buffer and metadata throughout the disassembly pipeline [src/smda/common/BinaryInfo.py:25-75]().

For details, see [FileLoader and BinaryInfo](#5.1).

Sources: [src/smda/utility/FileLoader.py:26](), [src/smda/utility/FileLoader.py:59-70](), [src/smda/common/BinaryInfo.py:25-75]()

### PE, ELF, and Mach-O Loaders [5.2]
These loaders handle standard executable formats using the LIEF library:
*   **PE**: Handles `e_lfanew` validation and section mapping, including clamping logic to prevent truncation issues [src/smda/utility/PeFileLoader.py:39-129](). It also identifies the architecture and bitness from the PE header [src/smda/utility/PeFileLoader.py:19-20]().
*   **ELF**: Supports various machine types and implements segment-first mapping to handle cases with bogus section headers [src/smda/utility/ElfFileLoader.py:123-157](). It resolves architecture and bitness from the ELF header, including handling width-ambiguous architectures [src/smda/utility/ElfFileLoader.py:57-81]().
*   **Mach-O**: Manages Fat/Universal binaries by selecting the appropriate architecture slice before mapping [src/smda/utility/MachoFileLoader.py:139-148](). It also identifies the CPU type, architecture, and bitness [src/smda/utility/MachoFileLoader.py:44-77]().

For details, see [PE, ELF, and Mach-O Loaders](#5.2).

Sources: [src/smda/utility/PeFileLoader.py:19-20](), [src/smda/utility/PeFileLoader.py:39-129](), [src/smda/utility/ElfFileLoader.py:57-81](), [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:44-77](), [src/smda/utility/MachoFileLoader.py:139-148]()

### EhFrame Decoder and DEX/Delphi Loaders [5.3]
Specialized parsing logic is encapsulated in dedicated modules:
*   **EhFrameDecoder**: Used by the ELF loader to parse `.eh_frame` and `.eh_frame_hdr` sections for function candidate discovery.
*   **DexFileLoader**: Integrates with LIEF to handle Android DEX files, identifying code items for Dalvik disassembly.
*   **DelphiKbFileLoader**: Parses IDR Knowledge Base files to recover symbols for Delphi binaries.

For details, see [EhFrame Decoder and DEX/Delphi Loaders](#5.3).

Sources: [src/smda/utility/FileLoader.py:26]()

---

## Memory Mapping Pipeline

The mapping pipeline ensures that the disassembler operates on a buffer mirroring the binary's runtime layout in memory. This is critical for resolving absolute references and jump targets.

### Code Entity Map: Virtual Memory Mapping Pipeline

The following diagram links abstract virtual mapping operations to their implementation classes.

**Virtual Memory Mapping Pipeline**
```mermaid
graph TD
    subgraph "Natural Language: Virtual Mapping Pipeline"
        NL_Step1["Calculate Base Address"]
        NL_Step2["Determine Boundaries"]
        NL_Step3["Allocate and Populate Mapped Buffer"]
    end

    subgraph "Code Entity Space: smda.utility"
        FL["FileLoader"]
        PE["PeFileLoader"]
        ELF["ElfFileLoader"]
        ML["MachoFileLoader"]
    end

    FL -->|"Calls getBaseAddress()"| PE
    FL -->|"Calls getBaseAddress()"| ELF
    FL -->|"Calls getBaseAddress()"| ML

    PE -->|"Calls getBaseAddress()"| PE_CALC_BASE[PeFileLoader.getBaseAddress]
    ELF -->|"Calls _calculate_base_address()"| ELF_CALC_BASE[ElfFileLoader._calculate_base_address]
    ML -->|"Calls _calculate_base_address()"| ML_CALC_BASE[MachoFileLoader._calculate_base_address]

    FL -->|"Calls mapBinary()"| PE
    FL -->|"Calls mapBinary()"| ELF
    FL -->|"Calls mapBinary()"| ML

    PE -->|"Performs section mapping"| PE_MAP[PeFileLoader.mapBinary]
    ELF -->|"Performs segment/section mapping"| ELF_MAP[ElfFileLoader.mapBinary]
    ML -->|"Performs segment/section mapping"| ML_MAP[MachoFileLoader.mapBinary]

    NL_Step1 --> FL
    NL_Step2 --> FL
    NL_Step3 --> FL
```
Sources: [src/smda/utility/FileLoader.py:58-88](), [src/smda/utility/PeFileLoader.py:39-129](), [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:96-111]()

### Key Mapping Constraints
| Feature | Implementation Detail |
|:---|:---|
| **Base Address** | Determined by finding the minimum virtual address across all sections/segments [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:96-111](). For PE files, it's extracted from the optional header [src/smda/utility/PeFileLoader.py:136-139](). |
| **Safety Clamping** | Loaders clamp copy operations to the actual length of the raw input to prevent out-of-bounds indexing on malformed files [src/smda/utility/PeFileLoader.py:102-114](). ELF loaders also handle cases where the raw file is truncated [src/smda/utility/ElfFileLoader.py:123-157](). |
| **Size Limits** | Images exceeding `SmdaConfig.MAX_IMAGE_SIZE` are rejected to prevent excessive memory consumption [src/smda/utility/PeFileLoader.py:96-97](). |
| **Code Areas** | Loaders identify executable regions to restrict the disassembler's search scope [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:114-136](). |

Sources: [src/smda/utility/PeFileLoader.py:96-114](), [src/smda/utility/PeFileLoader.py:136-139](), [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:96-111](), [src/smda/utility/MachoFileLoader.py:114-136]()

---

# Page: FileLoader and BinaryInfo

# FileLoader and BinaryInfo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fuzzing/smda.dict](fuzzing/smda.dict)
- [fuzzing/targets.py](fuzzing/targets.py)
- [src/smda/common/BinaryInfo.py](src/smda/common/BinaryInfo.py)
- [src/smda/common/instruction_set_probe.py](src/smda/common/instruction_set_probe.py)
- [src/smda/common/labelprovider/MachoSymbolProvider.py](src/smda/common/labelprovider/MachoSymbolProvider.py)
- [src/smda/utility/ElfFileLoader.py](src/smda/utility/ElfFileLoader.py)
- [src/smda/utility/FileLoader.py](src/smda/utility/FileLoader.py)
- [src/smda/utility/MachoFileLoader.py](src/smda/utility/MachoFileLoader.py)
- [src/smda/utility/PeFileLoader.py](src/smda/utility/PeFileLoader.py)
- [tests/elf_header_segment_aarch64_xored](tests/elf_header_segment_aarch64_xored)
- [tests/testElfFileLoader.py](tests/testElfFileLoader.py)
- [tests/testFileFormatParsers.py](tests/testFileFormatParsers.py)
- [tests/testFuzzRegressions.py](tests/testFuzzRegressions.py)
- [tests/testMachoFileLoader.py](tests/testMachoFileLoader.py)
- [tests/testPeFileLoader.py](tests/testPeFileLoader.py)
- [tests/testUnrecognizedInput.py](tests/testUnrecognizedInput.py)
- [tests/testUnsupportedInstructionSetProbe.py](tests/testUnsupportedInstructionSetProbe.py)
- [tests/testXmetadataNormalization.py](tests/testXmetadataNormalization.py)
- [tests/test_fuzz_label_providers.py](tests/test_fuzz_label_providers.py)

</details>



The binary loading subsystem in SMDA transforms raw file buffers or memory dumps into a standardized, mapped memory representation suitable for recursive disassembly. This page documents the `FileLoader` orchestrator, the `BinaryInfo` data transfer object, architecture probing, and the virtual memory mapping lifecycle.

---

## FileLoader Orchestrator

`FileLoader` acts as the central dispatcher for format-specific loading logic, coordinating parsing, memory mapping, and metadata extraction.

### Loader Dispatch and Compatibility
The `FileLoader` maintains a prioritized list of format-specific loader classes in `file_loaders`: `PeFileLoader`, `ElfFileLoader`, `MachoFileLoader`, `DelphiKbFileLoader`, and `DexFileLoader` [src/smda/utility/FileLoader.py:26](). During initialization, if `map_file` is enabled, `FileLoader` iterates through these loaders, checking `loader.isCompatible(self._raw_data)` until a compatible parser claims the buffer [src/smda/utility/FileLoader.py:58-88]().

To optimize performance, loaders expose `parseBinary()` so that a single `lief.parse(...)` invocation can be shared across all accessors rather than repeatedly re-parsing the binary [src/smda/utility/FileLoader.py:61-70](). Loaders use an internal sentinel (`_NOT_PROVIDED`) to distinguish between callers that did not supply parsed results versus those where parsing explicitly failed [src/smda/utility/ElfFileLoader.py:15-18](), [src/smda/utility/MachoFileLoader.py:19-22](), [src/smda/utility/PeFileLoader.py:12-15]().

### Natural Language to Code Entity Mapping: Loading Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Format["FormatIdentification"]
        NL_Parse["StructuralParsing"]
        NL_Map["MemoryMapping"]
        NL_Base["BaseAddressDiscovery"]
    end

    subgraph "CodeEntitySpace"
        CE_Loader["FileLoader.file_loaders"]
        CE_Compat["PeFileLoader.isCompatible"]
        CE_Parse["PeFileLoader.parseBinary"]
        CE_Map["PeFileLoader.mapBinary"]
        CE_Base["PeFileLoader.getBaseAddress"]
    end

    NL_Format --> CE_Loader
    CE_Loader --> CE_Compat
    NL_Parse --> CE_Parse
    NL_Map --> CE_Map
    NL_Base --> CE_Base
```
*Figure 1: Bridging loading concepts to FileLoader and loader implementations.*

Sources: [src/smda/utility/FileLoader.py:13-136]()

---

## BinaryInfo Data Transfer Object

`BinaryInfo` is a data transfer object (DTO) that aggregates all metadata, memory buffers, and structural properties associated with a binary being analyzed [src/smda/common/BinaryInfo.py:25-49](). It serves as the primary context object passed to disassemblers and symbol providers.

### Key Fields and Attributes
*   **`binary`**: The mapped byte buffer used for disassembly [src/smda/common/BinaryInfo.py:54]().
*   **`base_addr`**: The virtual load address of the binary [src/smda/common/BinaryInfo.py:53]().
*   **`code_areas`**: A list of `[start, end]` ranges defining executable memory regions [src/smda/common/BinaryInfo.py:58]().
*   **`architecture` / `bitness`**: Strings and integers defining the target CPU family and bit width (e.g., `"intel"`, `64`) [src/smda/common/BinaryInfo.py:52](), [src/smda/common/BinaryInfo.py:57]().
*   **`_lief_binary`**: Cached LIEF container object used for symbol, export, and import parsing [src/smda/common/BinaryInfo.py:82]().

### Label Views: xmetadata vs. function_name
`BinaryInfo` and SMDA maintain two distinct label views that must not be conflated:
1.  **`xmetadata` (`SmdaReport.xmetadata`)**: Static container format tables only (exported functions, dynamic symbols, imported functions from PE/ELF/Mach-O format providers) [src/smda/common/BinaryInfo.py:28-34]().
2.  **`function_name` (`SmdaFunction.function_name`)**: Resolved function names after recursive disassembly merges all active label providers (PDB, Go pclntab, Rust demangling, Delphi, API resolvers) [src/smda/common/BinaryInfo.py:35-39]().

Additionally, `BinaryInfo.isPositionIndependentElf()` evaluates whether an ELF image is positioned independently, controlling switch-table resolution strategies [src/smda/common/BinaryInfo.py:105-124]().

Sources: [src/smda/common/BinaryInfo.py:25-124]()

---

## Architecture Declaration, Probing, and ReadyToRun Routing

Before initiating full disassembly, SMDA determines the target instruction set and bitness via container headers or heuristic probes.

### Container Header Probing
For container formats (PE, ELF, Mach-O), loaders read instruction sets directly from container headers. The `FileLoader`'s internal logic determines the architecture by calling `loader.getArchitecture` [src/smda/utility/FileLoader.py:78]().
*   **PE**: `PeFileLoader.ARCHITECTURE_MAP` is used with `PeFileLoader.getMachineType` [src/smda/utility/PeFileLoader.py:20-21]().
*   **ELF**: `ElfFileLoader.getArchitecture` uses `_resolve_elf_machine` [src/smda/utility/ElfFileLoader.py:57-81]().
*   **Mach-O**: `MachoFileLoader.getArchitecture` uses `_resolve_macho_cpu` [src/smda/utility/MachoFileLoader.py:68-78]().

### ReadyToRun Native Routing
Managed PE assemblies containing .NET Common Intermediate Language (CIL) often ship precompiled native code bodies via ReadyToRun (RTR) headers (`IMAGE_COR20_HEADER`). When enabled via configuration, SMDA inspects the native header pointer and signature (`READY_TO_RUN_SIGNATURE`) to route analysis directly to the precompiled native architecture rather than pure CIL bytecode. The `FileLoader.getReadyToRunArchitecture` method provides this information [src/smda/utility/FileLoader.py:113-119]() [src/smda/utility/PeFileLoader.py:22-26]().

### Heuristic Probing for Unmapped Buffers
For raw, unmapped buffers without container headers, SMDA employs heuristic probing to identify the instruction set. The `instruction_set_probe` module [src/smda/common/instruction_set_probe.py:1-148]() looks for dense runs of architecture-specific return instruction patterns. This method is biased towards silence to avoid false positives, which would lead to incorrect disassembly. It checks for `MIN_RETURN_SITES` within a `WINDOW_BYTES` span, and also uses `looksLikeText` to avoid misinterpreting UTF-16 data as code [src/smda/common/instruction_set_probe.py:40-89]().

### Natural Language to Code Entity Mapping: Architecture Probing

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_HeaderProbe["ContainerHeaderProbing"]
        NL_HeuristicProbe["HeuristicProbingUnmapped"]
        NL_RTR["ReadyToRunRouting"]
        NL_Backend["BackendVerification"]
    end

    subgraph "CodeEntitySpace"
        CE_FileLoaderArch["FileLoader.getArchitecture"]
        CE_ElfResolve["_resolve_elf_machine"]
        CE_MachoResolve["_resolve_macho_cpu"]
        CE_PeMap["PeFileLoader.ARCHITECTURE_MAP"]
        CE_InstructionProbe["instruction_set_probe.hasDenseReturnRun"]
        CE_RTR["FileLoader.getReadyToRunArchitecture"]
        CE_HasBackend["FileLoader.getHasBackend"]
    end

    NL_HeaderProbe --> CE_FileLoaderArch
    CE_FileLoaderArch --> CE_ElfResolve
    CE_FileLoaderArch --> CE_MachoResolve
    CE_FileLoaderArch --> CE_PeMap
    NL_HeuristicProbe --> CE_InstructionProbe
    NL_RTR --> CE_RTR
    NL_Backend --> CE_HasBackend
```
*Figure 2: Mapping conceptual architecture detection to specific loader attributes and probing mechanisms.*

Sources: [src/smda/utility/FileLoader.py:78](), [src/smda/utility/FileLoader.py:113-119](), [src/smda/utility/FileLoader.py:121-123](), [src/smda/utility/PeFileLoader.py:20-26](), [src/smda/utility/ElfFileLoader.py:57-81](), [src/smda/utility/MachoFileLoader.py:68-78](), [src/smda/common/instruction_set_probe.py:1-148]()

---

## The Mapping Lifecycle and Buffer Allocation

The transformation from raw bytes to a mapped virtual image follows a strict lifecycle designed to handle truncated or malformed files safely.

### 1. Base Address Calculation
Loaders determine the virtual base address. For PE files, this is read directly from the optional header [src/smda/utility/PeFileLoader.py:136-139](). For ELF and Mach-O, SMDA calculates the base by subtracting the file offset from the virtual address of the lowest loadable segment or section [src/smda/utility/ElfFileLoader.py:123-158]() [src/smda/utility/MachoFileLoader.py:96-111](). The `FileLoader.getBaseAddress` method retrieves this value [src/smda/utility/FileLoader.py:104-105]().

### 2. Boundary Determination and Buffer Allocation
Loaders determine boundaries by iterating over all valid sections and segments [src/smda/utility/ElfFileLoader.py:117-145]() [src/smda/utility/MachoFileLoader.py:114-136]().
*   **Size Guard**: The calculated size is validated against `SmdaConfig.MAX_IMAGE_SIZE` to prevent out-of-memory (OOM) allocation attacks [src/smda/utility/PeFileLoader.py:96-97]().
*   **Allocation**: A `bytearray` of the required virtual image size is initialized with zero bytes [src/smda/utility/PeFileLoader.py:98]().

### 3. Clamping and Copying
To process truncated or malformed files gracefully, SMDA employs clamped slice assignments. When copying file sections into the mapped buffer, copy lengths are bounded by the actual available raw bytes, preventing Python from raising buffer errors or shrinking arrays [src/smda/utility/PeFileLoader.py:102-114](). The `FileLoader.getData` method returns the mapped buffer [src/smda/utility/FileLoader.py:98-99]().

### Data Flow: Raw Buffer to Mapped Memory
```mermaid
graph TD
    subgraph "RawInputSpace"
        A["rawDataBytes"]
    end

    subgraph "FileLoaderOrchestrator"
        B["FileLoader._loadFile"]
        C["Loader.isCompatible"]
        D["Loader.parseBinary"]
        E["Loader.mapBinary"]
    end

    subgraph "MappedMemorySpace"
        F["mappedBinaryBytearray"]
        G["Section1"]
        H["Section2"]
    end

    A --> B
    B --> C
    C -- "Match" --> D
    D --> E
    E -- "AllocateAndClamp" --> F
    A --> G
    A --> H
    F --> I["BinaryInfo.binary"]
```
*Figure 3: Data flow from raw input buffer through FileLoader to mapped memory.*

Sources: [src/smda/utility/FileLoader.py:44-97](), [src/smda/utility/FileLoader.py:98-99](), [src/smda/utility/FileLoader.py:104-105](), [src/smda/utility/PeFileLoader.py:96-114](), [src/smda/utility/ElfFileLoader.py:123-158](), [src/smda/utility/MachoFileLoader.py:96-111]()

---

## LIEF Integration and Robustness

SMDA relies on LIEF for structural binary parsing, but wraps calls in defensive helper utilities to ensure stability against malformed inputs. `safe_lief_parse` intercepts low-level allocation failures and structural exceptions, returning `None` to allow SMDA to degrade gracefully rather than crashing the host process [src/smda/common/BinaryInfo.py:143]() [src/smda/utility/lief_helper.py](). The `FileLoader` also checks if `parsed` is `None` after calling `loader.parseBinary` and logs a warning if parsing failed [src/smda/utility/FileLoader.py:70-74]().

Sources: [src/smda/common/BinaryInfo.py:143](), [src/smda/utility/FileLoader.py:70-74]()

---

# Page: PE, ELF, and Mach-O Loaders

# PE, ELF, and Mach-O Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/utility/DelphiKbFileLoader.py](src/smda/utility/DelphiKbFileLoader.py)
- [src/smda/utility/ElfFileLoader.py](src/smda/utility/ElfFileLoader.py)
- [src/smda/utility/FileLoader.py](src/smda/utility/FileLoader.py)
- [src/smda/utility/MachoBinary.py](src/smda/utility/MachoBinary.py)
- [src/smda/utility/MachoFileLoader.py](src/smda/utility/MachoFileLoader.py)
- [src/smda/utility/PeFileLoader.py](src/smda/utility/PeFileLoader.py)
- [tests/dotnet_readytorun_pe_xored](tests/dotnet_readytorun_pe_xored)
- [tests/elf_header_segment_aarch64_xored](tests/elf_header_segment_aarch64_xored)
- [tests/elf_shared_exports_x64_xored](tests/elf_shared_exports_x64_xored)
- [tests/testElfFileLoader.py](tests/testElfFileLoader.py)
- [tests/testElfMappedBuffer.py](tests/testElfMappedBuffer.py)
- [tests/testFileFormatParsers.py](tests/testFileFormatParsers.py)
- [tests/testMachoFileLoader.py](tests/testMachoFileLoader.py)
- [tests/testPeFileLoader.py](tests/testPeFileLoader.py)
- [tests/testReadyToRunRouting.py](tests/testReadyToRunRouting.py)

</details>



## Purpose and Scope

This page details the implementation of format-specific binary loaders in SMDA: `PeFileLoader`, `ElfFileLoader`, and `MachoFileLoader`, along with the shared `MachoBinary` utility module. These loaders are responsible for parsing executable headers, resolving virtual memory layouts, handling file truncations or malformations, identifying code areas, and routing specialized container structures (such as .NET ReadyToRun assemblies, ELF PLT/GOT tables, and Mach-O fat/universal binaries or chained fixups).

Sources: [src/smda/utility/PeFileLoader.py:1-270](), [src/smda/utility/ElfFileLoader.py:1-503](), [src/smda/utility/MachoFileLoader.py:1-369]()

---

## 1. PE Loader (`PeFileLoader`)

The `PeFileLoader` handles Windows Portable Executable files, providing robust virtual mapping and metadata extraction that withstands truncated binaries or malformed headers.

### Implementation Details
- **`e_lfanew` Validation**: The loader reads the DOS header, validates the `MZ` magic (`0x5A4D`) [tests/testPeFileLoader.py:16](), and extracts a full 4-byte little-endian `e_lfanew` offset from bytes `0x3C:0x40` to locate the PE signature (`PE\x00\x00`) [src/smda/utility/PeFileLoader.py:42-44](), [tests/testPeFileLoader.py:39-49]().
- **VirtualSize Fallback**: When unpacking section tables, if a section defines a `VirtualSize` of `0`, the loader falls back to using the `RawSize` for virtual memory allocation calculations [src/smda/utility/PeFileLoader.py:78-84]().
- **`MEM_EXECUTE` Code Areas**: Executable sections are identified by inspecting section characteristics/flags for the `IMAGE_SCN_MEM_EXECUTE` bit (`0x20000000`) [src/smda/utility/PeFileLoader.py:165-171]().
- **ReadyToRun Routing**: The loader inspects the CLR header's `ManagedNativeHeader` offset (located 64 bytes into the CLR header) to check for the `RTR\x00` signature via `getReadyToRunArchitecture()`, routing assemblies that ship precompiled native code alongside their CIL to the appropriate architecture backend [src/smda/utility/PeFileLoader.py:22-26](), [tests/testPeFileLoader.py:1-284]().
- **Truncation Clamping**: During `mapBinary()`, raw slices and header copies are strictly clamped against both the available bytes in the raw buffer and the target `bytearray` capacity, preventing out-of-bounds errors or shrinking operations on malformed inputs [src/smda/utility/PeFileLoader.py:99-114]().

Sources: [src/smda/utility/PeFileLoader.py:18-171](), [tests/testPeFileLoader.py:11-144]()

---

## 2. ELF Loader (`ElfFileLoader`)

The `ElfFileLoader` processes Executable and Linkable Format files, emphasizing segment-first memory mapping and robust handling of stripped or corrupted section headers.

### Implementation Details
- **Segment-First Mapping**: To correctly reflect runtime memory layout when section headers are absent or stripped, the loader maps `PT_LOAD` segments first [src/smda/utility/ElfFileLoader.py:101-110]().
- **Bogus Section Detection**: The helper `has_bogus_sections()` checks whether virtual address ranges calculated from sections exceed `sys.maxsize`, automatically falling back to segment-only boundary parsing if anomalies are detected [src/smda/utility/ElfFileLoader.py:108-114]().
- **`SHF_EXECINSTR` and `PF_X` Code Areas**: Code areas are gathered by examining segment execute flags (`PF_X`, value `5`) and section flags (`SHF_EXECINSTR`), while filtering out zero-width or degenerate ranges [src/smda/utility/ElfFileLoader.py:80-138](), [tests/testElfFileLoader.py:73-138]().
- **PLT and GOT Ranges**: The loader resolves Procedure Linkage Table (PLT) sections (`.plt`, `.plt.sec`, `.plt.got`, `.iplt`) via `getPltRanges()` and Global Offset Table bases (`.got.plt`, `.got`) via `getGotBases()` to support symbol and import resolution [src/smda/utility/ElfFileLoader.py:47-48](), [tests/testElfFileLoader.py:50-71]().

Sources: [src/smda/utility/ElfFileLoader.py:45-170](), [tests/testElfFileLoader.py:20-174]()

---

## 3. Mach-O Loader (`MachoFileLoader`) and `MachoBinary` Utilities

The `MachoFileLoader` manages macOS and iOS binaries, delegating multi-architecture slice selection and adjustments to the shared `MachoBinary` module.

### Implementation Details
- **Fat and Universal Binaries**: `_looks_like_fat_macho()` verifies fat headers (`FAT_MAGIC`, `FAT_CIGAM`, etc.) and ensures Java class files (which share `0xcafebabe`) are correctly rejected [src/smda/utility/MachoFileLoader.py:33-40](), [src/smda/utility/MachoFileLoader.py:150-183]().
- **Slice Selection**: `get_active_macho_binary()` in `MachoBinary.py` parses `lief.MachO.FatBinary` containers and selects the thin slice matching the active `bitness` and `architecture` metadata [src/smda/utility/MachoBinary.py:8-31]().
- **Dyld Chained Fixups & Address Adjustment**: `get_macho_address_adjustment()` normalizes LIEF Mach-O virtual addresses to SMDA's active mapping base, accommodating modern chained fixups and load commands [src/smda/utility/MachoBinary.py:34-50]().
- **Code Area Extraction**: Code boundaries are extracted from sections possessing executable attributes or instruction flags [src/smda/utility/MachoFileLoader.py:114-136]().

Sources: [src/smda/utility/MachoFileLoader.py:1-183](), [src/smda/utility/MachoBinary.py:1-74](), [tests/testMachoFileLoader.py:97-168]()

---

## Technical Diagrams

### Loader Orchestration and Dispatch
This diagram illustrates the bridge between natural language loader concepts and the concrete Python classes (`FileLoader`, `PeFileLoader`, `ElfFileLoader`, `MachoFileLoader`) responsible for binary ingestion.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLInput["Raw Binary Buffer"]
        NLMap["Virtual Memory Mapping"]
        NLMeta["Bitness and Architecture"]
    end

    subgraph CodeEntitySpace
        FL["FileLoader.getData"]
        PFL["PeFileLoader.mapBinary"]
        EFL["ElfFileLoader.parseBinary"]
        MFL["MachoFileLoader._getMachoBinary"]
        BI["BinaryInfo"]
    end

    NLInput --> FL
    FL --> PFL
    FL --> EFL
    FL --> MFL
    PFL --> NLMap
    EFL --> NLMap
    MFL --> NLMap
    NLMap --> BI
    PFL --> NLMeta
    EFL --> NLMeta
    MFL --> NLMeta
    NLMeta --> BI
```
Sources: [src/smda/utility/FileLoader.py:57-84](), [src/smda/utility/PeFileLoader.py:33-129](), [src/smda/utility/ElfFileLoader.py:57-81](), [src/smda/utility/MachoFileLoader.py:139-148]()

### Mach-O Slice Resolution and Address Adjustment
This diagram details the helper functions in `MachoBinary` that resolve active slices from universal binaries and adjust virtual addresses.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        FatContainer["Universal Binary Container"]
        TargetArch["Target Architecture and Bitness"]
        ResolvedVA["Normalized Virtual Address"]
    end

    subgraph CodeEntitySpace
        FatBin["lief.MachO.FatBinary"]
        ActiveSlice["MachoBinary.get_active_macho_binary"]
        Adj["MachoBinary.get_macho_address_adjustment"]
        StubRanges["MachoBinary.get_macho_stub_ranges"]
    end

    FatContainer --> FatBin
    TargetArch --> ActiveSlice
    FatBin --> ActiveSlice
    ActiveSlice --> Adj
    Adj --> ResolvedVA
    ActiveSlice --> StubRanges
```
Sources: [src/smda/utility/MachoBinary.py:8-74](), [src/smda/utility/MachoFileLoader.py:140-147]()

---

## Implementation Summary Table

| Format | Loader Class | Magic / Signature | Key Mapping Strategy | Code Area Flag / Section |
| :--- | :--- | :--- | :--- | :--- |
| **PE** | `PeFileLoader` [src/smda/utility/PeFileLoader.py:18]() | `MZ` [src/smda/utility/PeFileLoader.py:30]() | Section table VA mapping with truncation clamping [src/smda/utility/PeFileLoader.py:39-129]() | `IMAGE_SCN_MEM_EXECUTE` [src/smda/utility/PeFileLoader.py:165-171]() |
| **ELF** | `ElfFileLoader` [src/smda/utility/ElfFileLoader.py:148]() | `\x7fELF` [src/smda/utility/ElfFileLoader.py:152]() | Segment-first mapping with bogus section fallback [src/smda/utility/ElfFileLoader.py:101-110]() | `PF_X` / `SHF_EXECINSTR` [src/smda/utility/ElfFileLoader.py:80-138]() |
| **Mach-O** | `MachoFileLoader` [src/smda/utility/MachoFileLoader.py:139]() | `0xfeedface` / `0xcafebabe` [src/smda/utility/MachoFileLoader.py:25-40]() | Fat binary slice iteration & VA adjustment [src/smda/utility/MachoBinary.py:8-50]() | `S_ATTR_PURE_INSTRUCTIONS` [src/smda/utility/MachoFileLoader.py:114-136]() |

Sources: [src/smda/utility/PeFileLoader.py:1-270](), [src/smda/utility/ElfFileLoader.py:1-503](), [src/smda/utility/MachoFileLoader.py:1-369](), [src/smda/utility/MachoBinary.py:1-74]()

---

# Page: EhFrame Decoder and DEX/Delphi Loaders

# EhFrame Decoder and DEX/Delphi Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/EhFrameDecoder.py](src/smda/common/EhFrameDecoder.py)
- [src/smda/utility/DelphiKbFileLoader.py](src/smda/utility/DelphiKbFileLoader.py)
- [src/smda/utility/DexFileLoader.py](src/smda/utility/DexFileLoader.py)
- [src/smda/utility/MachoBinary.py](src/smda/utility/MachoBinary.py)
- [tests/elf_ehframe_hdr_x64_xored](tests/elf_ehframe_hdr_x64_xored)
- [tests/testEhFrameCandidates.py](tests/testEhFrameCandidates.py)
- [tests/testLsdaLandingPads.py](tests/testLsdaLandingPads.py)

</details>



This page covers specialized parsing logic for ELF exception frames (`.eh_frame` and `.eh_frame_hdr`), Mach-O function-start candidates, and binary loaders for Android DEX and Delphi Knowledge Base files [src/smda/common/EhFrameDecoder.py:1-18](), [src/smda/utility/MachoBinary.py:3-7](), [src/smda/utility/DexFileLoader.py:4-13](), [src/smda/utility/DelphiKbFileLoader.py:6-10](). These components extend SMDA's analysis capabilities beyond standard PE/ELF/Mach-O headers by leveraging compiler metadata, debugging records, and alternative bytecode formats to improve control flow graph recovery.

---

## EhFrame Decoder and Exception Frame Parsing

The `EhFrameDecoder` module provides bounded, robust parsing for ELF exception frame sections (`.eh_frame`, `.eh_frame_hdr`) [src/smda/common/EhFrameDecoder.py:1-18](). Its primary role is to extract function boundaries (`<initial_location, address_range>`) and landing pad references, which are injected as high-confidence candidates or used to constrain heuristic gap scanning.

### Implementation Details and Data Flow

Rather than building full Call Frame Information (CFI) evaluation virtual machines, the decoder parses only the Common Information Entries (CIEs) and Frame Description Entries (FDEs) necessary to extract PC begin pointers [src/smda/common/EhFrameDecoder.py:1-7]().

*   **`decodeEhFrameHdrStarts`**: Parses the binary search table in `.eh_frame_hdr` to quickly discover FDE-covered function entry points, essential for memory images that retain program headers but lack section tables [tests/testEhFrameCandidates.py:8-10]().
*   **`decodeEhFrameFdeRanges`**: Scans raw `.eh_frame` byte streams, resolving CIE augmentations (such as `zR` pointer encodings) to extract initial locations and extents [src/smda/common/EhFrameDecoder.py:96-176](). It handles pointer encodings like `DW_EH_PE_absptr`, `DW_EH_PE_sdata4`, and `DW_EH_PE_udata4` [tests/testEhFrameCandidates.py:75-93]().
*   **`decodeEhFrameLandingPads`**: Inspects Language-Specific Data Area (LSDA) headers referenced via CIE augmentation records (`L`) to identify exception handling landing pads [src/smda/common/EhFrameDecoder.py:90-104](), [tests/testLsdaLandingPads.py:8-14]().

Title: EhFrame Candidate Discovery Pipeline
```mermaid
graph TD
    ELF[".eh_frame_hdr_and_.eh_frame"] --> EH_DEC["EhFrameDecoder.py"]
    EH_DEC --> D_EH_FDE["decodeEhFrameFdeRanges()"]
    EH_DEC --> D_EH_HDR["decodeEhFrameHdrStarts()"]
    EH_DEC --> D_LSDA["_decodeLsdaLandingPads()"]
    D_EH_FDE -->|"List_of_start_size_pairs"| FCM["FunctionCandidateManager"]
    D_EH_HDR -->|"List_of_entry_starts"| FCM
    D_LSDA -->|"Landing_pad_exclusion_set"| FCM
```
Sources: [src/smda/common/EhFrameDecoder.py:1-176](), [tests/testEhFrameCandidates.py:21-25]()

### FDE Interior Gap Rules and LSDA Landing Pads

SMDA uses exception frame data to seed candidates and suppress false positives via interior filtering:
*   **FDE Interior Gaps (`USE_ELF_FDE_INTERIOR_GAPS`)**: When enabled, gap scan candidates residing strictly inside a declared FDE range are suppressed unless they meet specific safety criteria (e.g., Procedure Linkage Tables or verified function entry alignment) [src/smda/common/EhFrameDecoder.py:1-18](), [tests/testEhFrameCandidates.py:21-25]().
*   **LSDA Landing Pads (`USE_LSDA_LANDING_PADS`)**: Language-specific exception landing pads (such as C++ `catch` blocks) sit interior to functions and often share instruction prologues (like `endbr64` or `bti j`) that would otherwise trick heuristic function detection. The decoder parses LSDA tables via `_decodeLsdaLandingPads` to identify and exclude these landing pads from being booked as separate functions [tests/testLsdaLandingPads.py:8-14](). The helper function `_read_lsda_value` supports `uleb128` and `sleb128` encodings common in GCC-emitted call-site tables [src/smda/common/EhFrameDecoder.py:90-103]().

### Security and Robustness
The decoder enforces strict safety limits:
*   **Bounded Records**: Limits processing to `MAX_RECORDS` (200,000) [src/smda/common/EhFrameDecoder.py:44]().
*   **Safe Length Skipping**: Unknown or unsupported CIE versions/augmentations cause individual records to be skipped via their length fields rather than aborting the parse [src/smda/common/EhFrameDecoder.py:13-17]().
*   **Pointer Encoding Support**: Only absolute and PC-relative pointer encodings are supported for FDEs, with `uleb128`/`sleb128` encoded pointers being explicitly unsupported for FDE headers to avoid misinterpretation [src/smda/common/EhFrameDecoder.py:82-83](), [src/smda/common/EhFrameDecoder.py:175-176]().

Sources: [src/smda/common/EhFrameDecoder.py:1-176](), [tests/testEhFrameCandidates.py:21-142](), [tests/testLsdaLandingPads.py:1-148]()

---

## Mach-O Function-Start Candidates and Slice Management

For Mach-O binaries, SMDA extracts function start addresses from the `LC_FUNCTION_STARTS` load command via `FunctionCandidateManager.locateMachoFunctionStartCandidates()` when `USE_MACHO_FUNCTION_STARTS` is enabled [tests/testMachoFunctionStartCandidates.py:103-105](). This mechanism recovers functions that primary disassembly passes might miss in stripped binaries.

### Mach-O Slice Management (`MachoBinary.py`)
Universal/Fat binaries are handled via shared helper utilities in `MachoBinary.py` to isolate the correct architecture slice [src/smda/utility/MachoBinary.py:8-31]().

Title: Mach-O Slice Selection Logic
```mermaid
graph LR
    CONFIG["SmdaConfig_bitness_and_arch"] --> GAB["get_active_macho_binary()"]
    FAT["lief.MachO.FatBinary"] --> GAB
    GAB --> THIN["lief.MachO.Binary"]
    THIN --> GAA["get_macho_address_adjustment()"]
    THIN --> GSR["get_macho_stub_ranges()"]
```
Sources: [src/smda/utility/MachoBinary.py:8-74]()

*   **`get_active_macho_binary`**: Selects the thin binary slice matching the configured architecture and bitness from a `lief.MachO.FatBinary` object [src/smda/utility/MachoBinary.py:8-31]().
*   **`get_macho_address_adjustment`**: Computes the relocation delta between LIEF virtual addresses and SMDA mapping bases [src/smda/utility/MachoBinary.py:34-51]().
*   **`get_macho_stub_ranges`**: Identifies stub sections (`__stubs`, `__symbol_stub`) to separate thunks from user code [src/smda/utility/MachoBinary.py:53-74]().

Sources: [src/smda/utility/MachoBinary.py:1-74]()

---

## DexFileLoader

The `DexFileLoader` parses Android Dalvik Executable (DEX) files for the `DalvikDisassembler` backend [src/smda/utility/DexFileLoader.py:4-102]().

### Supported Formats and Version Validation
*   **Supported Versions**: Standard DEX (`dex\n`) files with versions `035`, `037`, `038`, `039`, and `040` are supported [src/smda/utility/DexFileLoader.py:15-16](), [src/smda/utility/DexFileLoader.py:45-51]().
*   **Unsupported Variants**: ODEX (`dey\n`) and CDEX (`cdex`) are recognized by `isRecognizedUnsupported()` but rejected for analysis because they utilize quickened opcodes or compact code item layouts [src/smda/utility/DexFileLoader.py:21-39]().

Title: DexFileLoader Dispatch Flow
```mermaid
graph TD
    DATA["Raw_Buffer"] --> IS_REC["DexFileLoader.isRecognizedUnsupported()"]
    IS_REC -->|"ODEX/CDEX"| UNSUP["Reject_Unsupported_Container"]
    IS_REC -->|"Standard"| IS_COMP["DexFileLoader.isCompatible()"]
    IS_COMP -->|"Valid_Header"| PARSE["DexFileLoader.parseBinary()"]
    PARSE --> MAPPING["DexFileLoader.getCodeAreas()"]
```
Sources: [src/smda/utility/DexFileLoader.py:4-118]()

### Binary Mapping and Metadata

| Method | Value / Behavior |
| :--- | :--- |
| `getArchitecture` | Returns `"dalvik"` [src/smda/utility/DexFileLoader.py:101]() |
| `getBitness` | Returns `32` [src/smda/utility/DexFileLoader.py:97]() |
| `getBaseAddress` | Returns `0` [src/smda/utility/DexFileLoader.py:93]() |
| `getCodeAreas` | Returns data section extents from the DEX header, specifically `data_off` and `data_size` if present, otherwise the entire file size [src/smda/utility/DexFileLoader.py:112-118]() |

Sources: [src/smda/utility/DexFileLoader.py:4-118]()

---

## DelphiKbFileLoader

The `DelphiKbFileLoader` parses IDR (Interactive Delphi Reconstructor) Knowledge Base files, extracting symbol information and signatures used to recover Delphi procedure names and structures [src/smda/utility/DelphiKbFileLoader.py:6-39]().

### Implementation Characteristics
*   **Magic Validation**: Verifies files open with the header string `IDR Knowledge Base File` using `isCompatible()` [src/smda/utility/DelphiKbFileLoader.py:8-10]().
*   **Targeting**: Targets x86 Delphi binaries by hardcoding architecture to `"intel"` [src/smda/utility/DelphiKbFileLoader.py:30-31](), bitness to `32` [src/smda/utility/DelphiKbFileLoader.py:21-23](), and base address to `0x400000` [src/smda/utility/DelphiKbFileLoader.py:12-14](). This fixed base address is crucial for instruction escaping and correct address resolution.
*   **Code Areas**: The `getCodeAreas` method returns an empty list, indicating that the loader relies on other discovery mechanisms [src/smda/utility/DelphiKbFileLoader.py:26-28]().

Sources: [src/smda/utility/DelphiKbFileLoader.py:6-39]()

---

# Page: Label Providers and Symbol Resolution

# Label Providers and Symbol Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/labelprovider/AbstractLabelProvider.py](src/smda/common/labelprovider/AbstractLabelProvider.py)
- [src/smda/common/labelprovider/DelphiKbSymbolProvider.py](src/smda/common/labelprovider/DelphiKbSymbolProvider.py)
- [src/smda/common/labelprovider/ElfApiResolver.py](src/smda/common/labelprovider/ElfApiResolver.py)
- [src/smda/common/labelprovider/WinApiResolver.py](src/smda/common/labelprovider/WinApiResolver.py)
- [tests/testDelphiKbSymbolProvider.py](tests/testDelphiKbSymbolProvider.py)

</details>



SMDA utilizes a plugin-based architecture for resolving labels, symbols, and API imports. This system abstracts the differences between binary formats (PE, ELF, Mach-O) and languages (Go, Rust, Delphi), allowing the disassembler to enrich its output with meaningful names for functions and external calls.

Sources: [src/smda/common/labelprovider/AbstractLabelProvider.py:9-45](), [src/smda/common/labelprovider/WinApiResolver.py:17-154]()

## Plugin Architecture

The label provider system is built around the `AbstractLabelProvider` interface [src/smda/common/labelprovider/AbstractLabelProvider.py:9-45](). Every provider must implement a specific lifecycle and set of capabilities to participate in the disassembly process.

### AbstractLabelProvider Interface
Providers are categorized into two functional types, though a single provider can act as both:
*   **API Providers**: Responsible for resolving calls to external libraries (e.g., `kernel32.dll!CreateFileW`). Indicated by `isApiProvider()` [src/smda/common/labelprovider/AbstractLabelProvider.py:29-31]().
*   **Symbol Providers**: Responsible for resolving internal function names within the binary (e.g., `main`, `TObject.Create`). Indicated by `isSymbolProvider()` [src/smda/common/labelprovider/AbstractLabelProvider.py:34-36]().

Sources: [src/smda/common/labelprovider/AbstractLabelProvider.py:9-45]()

### Lifecycle and Resolution
The `RecursiveDisassembler` manages providers through a standard lifecycle:
1.  **Initialization**: Providers are instantiated with the global `SmdaConfig`.
2.  **Update**: When a new binary is loaded, `update(binary_info)` is called [src/smda/common/labelprovider/AbstractLabelProvider.py:14-16](). Providers use this to parse the `BinaryInfo` (via LIEF or custom parsers) and populate internal maps.
3.  **Resolution**: During disassembly, the engine queries `getApi(to_addr, absolute_addr)` [src/smda/common/labelprovider/AbstractLabelProvider.py:19-21]() for calls and `getSymbol(address)` [src/smda/common/labelprovider/AbstractLabelProvider.py:24-26]() for function entry points.

Sources: [src/smda/common/labelprovider/AbstractLabelProvider.py:14-26](), [src/smda/common/labelprovider/WinApiResolver.py:64-74]()

### Label Provider Interaction
The following diagram illustrates how the `RecursiveDisassembler` interacts with the provider ecosystem to resolve an address, bridging code entity space with natural language output.

**Label Resolution Workflow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        RD["RecursiveDisassembler"]
        BI["BinaryInfo"]
        ALP["AbstractLabelProviderImplementation"]
    end

    subgraph "Natural Language Space"
        API["\"kernel32.dll!ExitProcess\""]
        SYM["\"sub_401000\" or \"main\""]
    end

    RD -->|"\"1. update(binary_info)\""| ALP
    ALP -->|"\"2. getLiefBinary()\""| BI
    RD -->|"\"3. getApi(target)\""| ALP
    RD -->|"\"4. getSymbol(target)\""| ALP
    ALP -->|"\"Returns String\""| API
    ALP -->|"\"Returns String\""| SYM
```
Sources: [src/smda/common/labelprovider/AbstractLabelProvider.py:9-45](), [src/smda/common/labelprovider/WinApiResolver.py:64-74]()

## Provider Categories

SMDA organizes its resolvers into specialized categories based on the source of the metadata.

### API Resolvers
These providers focus on the Import Address Table (IAT) for PE files or relocation tables for ELF/Mach-O files.
*   **WinApiResolver**: Uses `ApiScout` JSON databases for memory dump resolution and LIEF for standard PE IAT parsing [src/smda/common/labelprovider/WinApiResolver.py:17-143](). It handles both direct and delay-loaded imports [src/smda/common/labelprovider/WinApiResolver.py:72-73]().
*   **ElfApiResolver**: Maps relocation slot addresses to symbol names, including GLIBC versioning [src/smda/common/labelprovider/ElfApiResolver.py:10-53](). It uses `lief.ELF.Binary` to parse relocation imports [src/smda/common/labelprovider/ElfApiResolver.py:21-25]().

For details, see [API Resolvers: WinApiResolver and ElfApiResolver](#6.1).

### Symbol Providers
These providers extract internal names from debug information or export tables.
*   **ElfSymbolProvider**: Extracts symbols from `.symtab` and `.dynsym` sections.
*   **PeSymbolProvider**: Resolves names from the PE Export Directory.
*   **PdbSymbolProvider**: Parses standalone PDB files to recover symbols for MSVC binaries.
*   **MachoSymbolProvider**: Extracts symbols from Mach-O binaries.
*   **DelphiKbSymbolProvider**: Parses Delphi knowledge base files to recover function names [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:14-122](). It uses `DelphiKbFileLoader` to check compatibility [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:27-28]() and `parseKbBuffer` [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:56-122]() to extract module and function information.

For details, see [Symbol Providers: PDB, ELF, PE, and Mach-O](#6.2).

### Language-Specific Providers
Certain languages embed their own symbol tables or metadata structures that persist even when standard symbols are stripped.
*   **GoLabelProvider**: Parses the `pclntab` (PC Line Table) to recover function names and boundaries in Go binaries.
*   **RustSymbolProvider**: Recovers symbols from Rust binaries, often involving demangling.
*   **DelphiPythiaProvider**: Uses VMT scanning to identify Delphi methods.
*   **DelphiReSymProvider**: Another Delphi-specific provider for symbol recovery.

For details, see [Language-Specific Providers: Go, Rust, and Delphi](#6.3).

Sources: [src/smda/common/labelprovider/WinApiResolver.py:17-143](), [src/smda/common/labelprovider/ElfApiResolver.py:10-53](), [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:14-122]()

## Language Analysis and Scoring

The `LanguageAnalyzer` acts as a meta-provider. It doesn't just resolve labels; it identifies the programming language and toolchain used to create the binary. It uses heuristics like prologue patterns, string constants, and the presence of specific symbol formats (e.g., Rust demangling patterns) to assign scores to different languages. This information is then used to prioritize which label providers should be active.

For details, see [Language Analyzer](#6.4).

### Entity Mapping: From Binary to Metadata
This diagram shows how different code entities are mapped to specific provider logic, mapping low-level structures to semantic symbols.

**Provider Specialization Map**
```mermaid
graph LR
    subgraph "Binary Metadata (Code Entity Space)"
        IAT["\"PE IAT / ELF .reloc\""]
        PCLNTAB["\"Go pclntab\""]
        DELPHI_KB["\"Delphi Knowledge Base (KB_MAGIC)\""]
        ELF_SYMTAB["\"ELF .symtab / .dynsym\""]
    end

    subgraph "Provider Logic"
        WinApiResolverNode["WinApiResolver"]
        GoLabelProviderNode["GoLabelProvider"]
        DelphiKbSymbolProviderNode["DelphiKbSymbolProvider"]
        ElfSymbolProviderNode["ElfSymbolProvider"]
    end

    IAT --> WinApiResolverNode
    PCLNTAB --> GoLabelProviderNode
    DELPHI_KB --> DelphiKbSymbolProviderNode
    ELF_SYMTAB --> ElfSymbolProviderNode

    WinApiResolverNode -->|"\"Resolves\""| ExternalApi["\"External API (e.g., kernel32.dll!CreateFileW)\""]
    GoLabelProviderNode -->|"\"Resolves\""| GoFunction["\"Go Function (e.g., main.init)\""]
    DelphiKbSymbolProviderNode -->|"\"Resolves\""| DelphiMethod["\"Delphi Method (e.g., TObject.Create)\""]
    ElfSymbolProviderNode -->|"\"Resolves\""| ElfSymbol["\"ELF Symbol (e.g., _start)\""]
```
Sources: [src/smda/common/labelprovider/WinApiResolver.py:64-74](), [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:23-29](), [tests/testDelphiKbSymbolProvider.py:7]()

## Summary of Core Providers

| Provider Class | Primary Target | Provider Type | Key Source |
|:---|:---|:---|:---|
| `WinApiResolver` | Windows PE | API | IAT / ApiScout DB |
| `ElfApiResolver` | Linux ELF | API | Relocation Table |
| `ElfSymbolProvider` | Linux ELF | Symbol | `.symtab`, `.dynsym` |
| `PeSymbolProvider` | Windows PE | Symbol | Export Directory |
| `MachoSymbolProvider` | macOS/iOS Mach-O | Symbol | Symbol Table |
| `PdbSymbolProvider` | Windows PE (MSVC) | Symbol | PDB file |
| `DelphiKbSymbolProvider` | Delphi | Symbol | IDR Knowledge Base |
| `GoLabelProvider` | Go | Symbol | `pclntab` |
| `RustSymbolProvider` | Rust | Symbol | `rust_v0` / `legacy` demangling |
| `DelphiPythiaProvider` | Delphi | Symbol | VMT scanning |
| `DelphiReSymProvider` | Delphi | Symbol | Heuristics |

Sources: [src/smda/common/labelprovider/WinApiResolver.py:17-143](), [src/smda/common/labelprovider/ElfApiResolver.py:10-53](), [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:14-122]()

---

# Page: API Resolvers: WinApiResolver and ElfApiResolver

# API Resolvers: WinApiResolver and ElfApiResolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/labelprovider/AbstractLabelProvider.py](src/smda/common/labelprovider/AbstractLabelProvider.py)
- [src/smda/common/labelprovider/DelphiKbSymbolProvider.py](src/smda/common/labelprovider/DelphiKbSymbolProvider.py)
- [src/smda/common/labelprovider/ElfApiResolver.py](src/smda/common/labelprovider/ElfApiResolver.py)
- [src/smda/common/labelprovider/ElfSymbolProvider.py](src/smda/common/labelprovider/ElfSymbolProvider.py)
- [src/smda/common/labelprovider/OrdinalHelper.py](src/smda/common/labelprovider/OrdinalHelper.py)
- [src/smda/common/labelprovider/PeSymbolProvider.py](src/smda/common/labelprovider/PeSymbolProvider.py)
- [src/smda/common/labelprovider/RustSymbolProvider.py](src/smda/common/labelprovider/RustSymbolProvider.py)
- [src/smda/common/labelprovider/WinApiResolver.py](src/smda/common/labelprovider/WinApiResolver.py)
- [src/smda/common/labelprovider/import_parsers.py](src/smda/common/labelprovider/import_parsers.py)
- [tests/testDefinitionsExpansion.py](tests/testDefinitionsExpansion.py)
- [tests/testDelphiKbSymbolProvider.py](tests/testDelphiKbSymbolProvider.py)
- [tests/testElfSymbolProvider.py](tests/testElfSymbolProvider.py)
- [tests/testPeSymbolProvider.py](tests/testPeSymbolProvider.py)

</details>



The API resolution subsystem in SMDA identifies external function calls made by binaries. It separates **Symbols** (internal or exported functions defined within the binary) from **APIs** (functions imported from external libraries). The `WinApiResolver` and `ElfApiResolver` classes implement the `AbstractLabelProvider` interface to handle Windows and Linux binaries respectively [src/smda/common/labelprovider/WinApiResolver.py:17](), [src/smda/common/labelprovider/ElfApiResolver.py:10](), [src/smda/common/labelprovider/AbstractLabelProvider.py:9]().

### Architecture Overview

API resolution is initiated via the `update()` method [src/smda/common/labelprovider/WinApiResolver.py:64](), [src/smda/common/labelprovider/ElfApiResolver.py:16]() when a binary is loaded into a `BinaryInfo` context. Depending on whether the file format is PE or ELF, and whether it represents an unmapped memory dump or a file on disk, different parsing strategies are executed.

**Diagram: API Resolution Data Flow (Natural Language Space to Code Entity Space)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["BinaryInputFileOrMemoryDump"]
        WinDB["ApiScoutJSONDatabase"]
        ImportTable["PEImportAddressTable"]
        RelocTable["ELFRelocationTable"]
    end

    subgraph "CodeEntitySpace"
        BI["smda.common.BinaryInfo"]
        WAR["smda.common.labelprovider.WinApiResolver"]
        EAR["smda.common.labelprovider.ElfApiResolver"]
        IP["smda.common.labelprovider.import_parsers"]
        OH["smda.common.labelprovider.OrdinalHelper"]
        
        BI -- "is_buffer" --> WAR
        BI -- "getLiefBinary()" --> IP
        
        WAR -- "parse_pe_imports()" --> IP
        WAR -- "_loadDbFile()" --> WinDB
        
        IP -- "resolveOrdinal()" --> OH
        
        EAR -- "parse_elf_relocation_imports()" --> IP
    end
```
Sources: `[src/smda/common/labelprovider/WinApiResolver.py:35-74](), [src/smda/common/labelprovider/ElfApiResolver.py:16-25](), [src/smda/common/labelprovider/import_parsers.py:15-92]()`

---

### WinApiResolver

The `WinApiResolver` [src/smda/common/labelprovider/WinApiResolver.py:17-154]() processes PE binaries and memory dumps using a class-level cache (`_db_cache`) to prevent redundant parsing of large ApiScout JSON collection files [src/smda/common/labelprovider/WinApiResolver.py:20-23]().

#### Key Mechanisms
1. **File Mode**: When `binary_info.is_buffer` is `False`, the resolver uses `LIEF` via `parse_pe_imports` and `parse_pe_delay_imports` to inspect the Import Table and Delay Import Table [src/smda/common/labelprovider/WinApiResolver.py:67-73]().
2. **Buffer Mode (Memory Dumps)**: When analyzing memory dumps (`is_buffer=True`), the resolver uses pre-loaded ApiScout JSON databases defined in `SmdaConfig.API_COLLECTION_FILES` to map absolute virtual addresses to `(dll_name, api_name)` [src/smda/common/labelprovider/WinApiResolver.py:104-109]().
3. **Deferred Database Parsing**: Parsing ApiScout databases is deferred until the first `getApi()` call is made, avoiding startup overhead for analyses that do not require API resolution [src/smda/common/labelprovider/WinApiResolver.py:31-39]().

#### Data Structures
| Attribute | Type | Description |
|:---|:---|:---|
| `_api_map["lief"]` | `dict` | Maps IAT addresses to `(dll_name, func_name)` for file inputs [src/smda/common/labelprovider/WinApiResolver.py:28](). |
| `_api_map[os_name]` | `dict` | Maps absolute virtual addresses to `(dll_name, api_name)` from ApiScout DBs [src/smda/common/labelprovider/WinApiResolver.py:109](). |
| `_is_buffer` | `bool` | Flag indicating if input is an unmapped memory dump [src/smda/common/labelprovider/WinApiResolver.py:30](). |

Sources: `[src/smda/common/labelprovider/WinApiResolver.py:17-154]()`

---

### ElfApiResolver

The `ElfApiResolver` [src/smda/common/labelprovider/ElfApiResolver.py:10-53]() extracts external symbols from ELF binaries through relocation parsing [src/smda/common/labelprovider/import_parsers.py:62-92]().

#### Implementation Details
* **Relocation Mapping**: Relocation tables (such as `.rela.plt`) are parsed via `parse_elf_relocation_imports` to link slot addresses to symbol names [src/smda/common/labelprovider/import_parsers.py:62-92]().
* **Symbol Versioning**: For versioned ELF libraries, the library return value of `getApi()` corresponds to the dynamic version identifier (e.g., `"GLIBC_2.2.5"`) retrieved via `symbol_version_auxiliary` [src/smda/common/labelprovider/ElfApiResolver.py:40-49](), [src/smda/common/labelprovider/import_parsers.py:86-89]().
* **Buffer Resilience**: Resolution checks whether LIEF successfully parses the buffer as an `lief.ELF.Binary`, allowing API recovery from memory dumps if ELF structural headers remain intact [src/smda/common/labelprovider/ElfApiResolver.py:21-23]().

Sources: `[src/smda/common/labelprovider/ElfApiResolver.py:10-53](), [src/smda/common/labelprovider/import_parsers.py:62-92]()`

---

### OrdinalHelper

Windows PE files frequently export or import functions by numeric **ordinals** rather than strings. `OrdinalHelper` provides a stable internal lookup table for common system DLLs across Windows versions.

#### Supported Libraries
* **`ws2_32.dll` / `wsock32.dll`**: Resolves networking APIs (e.g., Ordinal `23` maps to `socket`, `115` maps to `WSAStartup`).
* **`oleaut32.dll`**: Resolves COM and automation memory management functions (e.g., Ordinal `2` maps to `SysAllocString`, `6` maps to `SysFreeString`).

Unresolved ordinals fall back to a formatted string representation (`"#<ordinal>"`) [src/smda/common/labelprovider/import_parsers.py:31]().

Sources: `[src/smda/common/labelprovider/import_parsers.py:29-35]()`

---

### Import Parsers Utilities

The `import_parsers.py` module encapsulates LIEF-dependent extraction routines for PE, ELF, and Mach-O binary formats [src/smda/common/labelprovider/import_parsers.py:1-110]().

**Diagram: Import Parsing Subsystem Architecture (Natural Language Space to Code Entity Space)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PEBin["PEBinaryImportTables"]
        ELFBin["ELFRelocationSection"]
        MachOBin["MachOBindingOpcodes"]
    end

    subgraph "CodeEntitySpace"
        PEParser["smda.common.labelprovider.import_parsers.parse_pe_imports"]
        PEDelayParser["smda.common.labelprovider.import_parsers.parse_pe_delay_imports"]
        ELFParser["smda.common.labelprovider.import_parsers.parse_elf_relocation_imports"]
        MachOParser["smda.common.labelprovider.import_parsers.parse_macho_bindings"]
        OH["smda.common.labelprovider.OrdinalHelper"]
        
        PEBin --> PEParser
        PEBin --> PEDelayParser
        ELFBin --> ELFParser
        MachOBin --> MachOParser
        
        PEParser -- "resolveOrdinal()" --> OH
        PEDelayParser -- "resolveOrdinal()" --> OH
    end
```
Sources: `[src/smda/common/labelprovider/import_parsers.py:15-110]()`

#### Key Functions
* **`parse_pe_imports`**: Iterates over standard PE imports, adding `active_base` to each entry's `iat_address` [src/smda/common/labelprovider/import_parsers.py:15-36]().
* **`parse_pe_delay_imports`**: Parses delay-load imports, accounting for pointer width differences (PE32 vs PE32+) when computing slot offsets [src/smda/common/labelprovider/import_parsers.py:39-59]().
* **`parse_elf_relocation_imports`**: Scans ELF relocation records, filtering for function-type imported symbols to build a relocation address to `(version, symbol_name)` mapping [src/smda/common/labelprovider/import_parsers.py:62-92]().

Sources: `[src/smda/common/labelprovider/import_parsers.py:1-110]()`

---

# Page: Symbol Providers: PDB, ELF, PE, and Mach-O

# Symbol Providers: PDB, ELF, PE, and Mach-O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [src/smda/common/labelprovider/ItaniumDemangler.py](src/smda/common/labelprovider/ItaniumDemangler.py)
- [src/smda/common/labelprovider/MachoDemangler.py](src/smda/common/labelprovider/MachoDemangler.py)
- [src/smda/common/labelprovider/MsvcDemangler.py](src/smda/common/labelprovider/MsvcDemangler.py)
- [src/smda/common/labelprovider/PdbSymbolProvider.py](src/smda/common/labelprovider/PdbSymbolProvider.py)
- [src/smda/common/labelprovider/RustSymbolEvidence.py](src/smda/common/labelprovider/RustSymbolEvidence.py)
- [src/smda/common/labelprovider/rust_demangler/main.py](src/smda/common/labelprovider/rust_demangler/main.py)
- [tests/msvc_cxx_pdb_pe_xored](tests/msvc_cxx_pdb_pe_xored)
- [tests/msvc_cxx_pdb_xored](tests/msvc_cxx_pdb_xored)
- [tests/pe_export_label_test_xored](tests/pe_export_label_test_xored)
- [tests/testMachoBinary.py](tests/testMachoBinary.py)
- [tests/testMachoProviderClassification.py](tests/testMachoProviderClassification.py)
- [tests/testMachoSymbolProvider.py](tests/testMachoSymbolProvider.py)
- [tests/testMsvcDemangler.py](tests/testMsvcDemangler.py)
- [tests/testPdbSymbolProvider.py](tests/testPdbSymbolProvider.py)

</details>



Symbol providers in SMDA are specialized plugins responsible for recovering function names and API information from binary metadata, such as export tables, symbol tables, and external debug files. These providers implement the `AbstractLabelProvider` interface and are integrated into the `RecursiveDisassembler` pipeline to label discovered functions and resolve indirect calls.

## The Label Provider Architecture

All symbol providers inherit from `AbstractLabelProvider`, which defines the lifecycle for symbol resolution:
1. `update(binary_info)`: Initializes the provider with the current binary's context.
2. `getSymbol(address)`: Returns a symbol name for a given internal address.
3. `getApi(to_addr, absolute_addr)`: Resolves an address to an external API.

### Symbol Provider Data Flow

The following diagram illustrates how different binary formats are processed by their respective providers to populate the internal function symbol map, bridging natural language binary formats and metadata artifacts to concrete Python code entities.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        PE_EXP["PE Export Directory"]
        PDB_FILE["PDB File (.pdb)"]
        ELF_SYM["ELF Symtab / Dynsym"]
        MACHO_EXP["Mach-O Export Trie"]
    end

    subgraph CodeEntitySpace
        PE_SP["PeSymbolProvider"]
        PDB_SP["PdbSymbolProvider"]
        ELF_SP["ElfSymbolProvider"]
        MACHO_SP["MachoSymbolProvider"]
        
        DEM_MSVC["demangle_msvc_symbol"]
        DEM_ITA["demangle_itanium_symbol"]
        DEM_RUST["demangle"]
    end

    PE_EXP --> PE_SP
    PDB_FILE --> PDB_SP
    ELF_SYM --> ELF_SP
    MACHO_EXP --> MACHO_SP

    PE_SP --> DEM_MSVC
    PE_SP --> DEM_ITA
    PDB_SP --> DEM_MSVC
    PDB_SP --> DEM_RUST
    MACHO_SP --> DEM_ITA
    
    PE_SP -- "update()" --> FS["_func_symbols"]
    PDB_SP -- "update()" --> FS
    ELF_SP -- "update()" --> FS
    MACHO_SP -- "update()" --> FS
```
Sources: [tests/testMachoSymbolProvider.py:118-135](), [src/smda/common/labelprovider/PdbSymbolProvider.py:58-79]()

---

## PdbSymbolProvider

The `PdbSymbolProvider` [src/smda/common/labelprovider/PdbSymbolProvider.py:37-144]() parses Microsoft PDB files using the `purepdb` library to recover symbols for MSVC and Rust binaries.

*   **Initialization**: The `__init__` method initializes internal state, including `_func_symbols`, `_procedure_starts`, `_procedure_extents`, and `_base_addr` [src/smda/common/labelprovider/PdbSymbolProvider.py:41-48]().
*   **Update Mechanism**: The `update` method [src/smda/common/labelprovider/PdbSymbolProvider.py:58-79]() is responsible for loading PDB data. It checks if `binary_info.file_path` exists and if the file starts with `PDB_MAGIC` [src/smda/common/labelprovider/PdbSymbolProvider.py:68](). If valid, it uses `purepdb.PDB.from_bytes` to parse the PDB and then calls `_parseSymbols` [src/smda/common/labelprovider/PdbSymbolProvider.py:72-73]().
*   **Symbol Parsing**: The `_parseSymbols` method [src/smda/common/labelprovider/PdbSymbolProvider.py:104-123]() iterates through `pdb.functions()`. For each function with a valid RVA, it calculates the absolute address, demangles the name using `_demangleSymbolName` [src/smda/common/labelprovider/PdbSymbolProvider.py:110](), and stores it in `_func_symbols`. It also populates `_procedure_starts` and `_procedure_extents` for fragment attribution.
*   **Fragment Attribution**: A unique feature of this provider is its ability to label code fragments. If an address falls within the `code_size` of a known procedure but not at the start, it generates a label via `_getFragmentLabel` [src/smda/common/labelprovider/PdbSymbolProvider.py:124-133]() in the format `name$+0xoffset`. This is demonstrated in `test_a_fragment_of_an_msvc_procedure_is_labelled_with_the_readable_name` [tests/testPdbSymbolProvider.py:117-118]().
*   **Demangling**: The `_demangleSymbolName` helper function [src/smda/common/labelprovider/PdbSymbolProvider.py:22-34]() dispatches names starting with `?` to `demangle_msvc_symbol` [src/smda/common/labelprovider/PdbSymbolProvider.py:25]() and checks for Rust evidence using `is_rust_language_evidence` [src/smda/common/labelprovider/PdbSymbolProvider.py:26]() to call `demangle` [src/smda/common/labelprovider/PdbSymbolProvider.py:27]().

Sources: [src/smda/common/labelprovider/PdbSymbolProvider.py:37-144](), [tests/testPdbSymbolProvider.py:117-118]()

---

## PeSymbolProvider

The `PeSymbolProvider` extracts symbols from Portable Executable (PE) files, specifically targeting the Export Directory and COFF symbol tables.

*   **Export Parsing**: Uses `lief_binary.get_export()` to iterate through entries via `parseExports`. It explicitly ignores `is_extern` or `is_forwarded` entries as they do not point to local code.
*   **COFF Symbols**: Resolves symbols where the symbol properties designate function scopes. It uses section indexes to map symbols to their respective virtual addresses within sections.
*   **Import Resolution**: While primarily a symbol provider, it also implements `parseImports` to handle both standard and delay-loaded imports via `import_parsers`.

Sources: [src/smda/common/labelprovider/import_parsers.py:15-59]()

---

## ElfSymbolProvider

The `ElfSymbolProvider` resolves local and exported function symbols from ELF binaries while avoiding PLT-backed imported symbols.

*   **Symbol Classification**: Utilizes checks for function flags, import states, and section indices to verify defined symbols.
*   **TLS Filtering**: Excludes thread-local storage symbols because their values represent offsets inside a TLS block rather than absolute virtual addresses.
*   **Symbol Extraction**: Aggregates entries from `exported_functions`, `symtab_symbols`, and `dynamic_symbols`, running demangling on raw symbol names.
*   **Import Parsing**: `parseImports` uses `parse_elf_relocation_imports` [src/smda/common/labelprovider/import_parsers.py:62-92]() to extract relocation-backed imports.

Sources: [src/smda/common/labelprovider/import_parsers.py:62-92]()

---

## MachoSymbolProvider

The `MachoSymbolProvider` handles Mach-O binaries, including Fat/Universal binaries, and integrates specialized demanglers for Apple ecosystems.

*   **Address Adjustment**: Mach-O symbols often require adjustment based on the `__TEXT` segment's VM address.
*   **Export Trie & N_LIST**: The `collectSymbols` method [tests/testMachoSymbolProvider.py:128-135]() merges symbols found in the export trie (via LIEF's `exported_symbols`) and the standard symbol table (`symbols`).
*   **Swift Support**: Mach-O binaries frequently contain Swift code. The provider supports in-process demangling of Swift symbols via `demangle_macho_symbol` [src/smda/common/labelprovider/MachoDemangler.py:23-36](). This is tested by `test_swift_is_spelled_the_way_swift_demangle_spells_it` [tests/testMachoSymbolProvider.py:107-111]().
*   **Robustness**: The provider is designed to handle malformed symbol names gracefully, as demonstrated by `test_malformed_symbol_name_does_not_drop_later_macho_symbols` [tests/testMachoSymbolProvider.py:114-123]().
*   **Import Parsing**: `parseImports` uses `parse_macho_bindings` [src/smda/common/labelprovider/import_parsers.py:95-110]() to extract imports from Mach-O binding information. The `test_frostyferret_cxx_imports_stay_decorated_in_both_views` test [tests/testMachoSymbolProvider.py:151-163]() verifies that C++ imports are correctly parsed and demangled.

Sources: [src/smda/common/labelprovider/MachoDemangler.py:23-36](), [src/smda/common/labelprovider/import_parsers.py:95-110](), [tests/testMachoSymbolProvider.py:107-111](), [tests/testMachoSymbolProvider.py:114-123](), [tests/testMachoSymbolProvider.py:128-135](), [tests/testMachoSymbolProvider.py:151-163]()

---

## Demangler Utilities

SMDA includes several demangling utilities to transform mangled linker names into human-readable signatures.

| Utility | Target Language | Logic / Library |
| :--- | :--- | :--- |
| `MsvcDemangler` | C++ (MSVC) | Internal implementation for `?` prefixed symbols via `demangle_msvc_symbol` [src/smda/common/labelprovider/MsvcDemangler.py:38-65](). It includes checks for malformed names and control characters [src/smda/common/labelprovider/MsvcDemangler.py:56-62](). |
| `ItaniumDemangler` | C++ (GCC/Clang) | Handles `_Z` and `__Z` prefixes via `demangle_itanium_symbol` [src/smda/common/labelprovider/ItaniumDemangler.py](). It explicitly avoids demangling Rust symbols that might share prefixes. |
| `rust_demangler` | Rust | Supports `v0` and `legacy` mangling schemes via `demangle` [src/smda/common/labelprovider/rust_demangler/main.py](). The `NOTICE` file [NOTICE:10-39]() details its derivation from the `rust_demangler` package. |
| `MachoDemangler` | Swift / C++ | Orchestrates C++ Itanium and Swift demangling via `demangle_macho_symbol` [src/smda/common/labelprovider/MachoDemangler.py:23-36](). It uses `demangle_itanium_symbol` for C++ and the `demangle` library for Swift [src/smda/common/labelprovider/MachoDemangler.py:33-34](). |

### Demangler Pattern Association

The following diagram maps raw mangled string identifiers from the binary to specific demangling functions in the codebase.

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        S1["?measure@text@@..."]
        S2["_ZN7HLoader..."]
        S3["_$s7HLoader..."]
        S4["_RNvCs8JfRD..."]
    end

    subgraph CodeEntitySpace
        MSVC["demangle_msvc_symbol"]
        ITA["demangle_itanium_symbol"]
        SWIFT["demangle_macho_symbol"]
        RUST["demangle"]
    end

    S1 -- "starts with '?'" --> MSVC
    S2 -- "starts with '_Z'" --> ITA
    S3 -- "starts with '_$s'" --> SWIFT
    S4 -- "is_rust_language_evidence" --> RUST
```
Sources: [src/smda/common/labelprovider/MsvcDemangler.py:38-65](), [src/smda/common/labelprovider/ItaniumDemangler.py](), [src/smda/common/labelprovider/MachoDemangler.py:23-36](), [src/smda/common/labelprovider/PdbSymbolProvider.py:22-34]()

---

# Page: Language-Specific Providers: Go, Rust, and Delphi

# Language-Specific Providers: Go, Rust, and Delphi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [profiling/delphi_audit/README.md](profiling/delphi_audit/README.md)
- [profiling/delphi_audit/audit.py](profiling/delphi_audit/audit.py)
- [profiling/delphi_audit/manifest.json](profiling/delphi_audit/manifest.json)
- [src/smda/common/SmdaBasicBlock.py](src/smda/common/SmdaBasicBlock.py)
- [src/smda/common/labelprovider/DelphiPythiaProvider.py](src/smda/common/labelprovider/DelphiPythiaProvider.py)
- [src/smda/common/labelprovider/DelphiReSymProvider.py](src/smda/common/labelprovider/DelphiReSymProvider.py)
- [src/smda/common/labelprovider/GoLabelProvider.py](src/smda/common/labelprovider/GoLabelProvider.py)
- [src/smda/common/labelprovider/rust_demangler/__init__.py](src/smda/common/labelprovider/rust_demangler/__init__.py)
- [src/smda/common/labelprovider/rust_demangler/rust_legacy.py](src/smda/common/labelprovider/rust_demangler/rust_legacy.py)
- [src/smda/common/labelprovider/rust_demangler/rust_v0.py](src/smda/common/labelprovider/rust_demangler/rust_v0.py)
- [tests/go_corpus/README.md](tests/go_corpus/README.md)
- [tests/go_corpus/build_matrix.py](tests/go_corpus/build_matrix.py)
- [tests/go_corpus/matrix.json](tests/go_corpus/matrix.json)
- [tests/go_corpus/sample/cgo/main.go](tests/go_corpus/sample/cgo/main.go)
- [tests/go_corpus/sample/main.go](tests/go_corpus/sample/main.go)
- [tests/testDelphiPythiaProvider.py](tests/testDelphiPythiaProvider.py)
- [tests/testGoCorpusMatrix.py](tests/testGoCorpusMatrix.py)
- [tests/testGoSymbolProvider.py](tests/testGoSymbolProvider.py)
- [tests/testRustSymbolProvider.py](tests/testRustSymbolProvider.py)

</details>



SMDA includes specialized label providers designed to recover function names and metadata from binaries compiled with Go, Rust, and Delphi. These providers implement the `AbstractLabelProvider` interface [src/smda/common/labelprovider/GoLabelProvider.py:13]() and integrate into the `RecursiveDisassembler` pipeline to provide symbols where standard symbol tables (like PDB or ELF symtab) may be missing, stripped, or insufficient.

---

## GoLabelProvider

The `GoSymbolProvider` is responsible for recovering function names by parsing the `pclntab` (Process Line Number Table) structure, which is a core component of the Go runtime used for stack traces and garbage collection [src/smda/common/labelprovider/GoLabelProvider.py:60-61]().

### Version Detection and Magic Bytes
Go has evolved its `pclntab` layout across versions. The provider detects these versions by scanning for specific magic bytes defined in `_PCLNTAB_VERSIONS` [src/smda/common/labelprovider/GoLabelProvider.py:25-30]().

| Magic (Hex) | Go Versions |
|:---|:---|
| `0xFFFFFFFB` | Go 1.2 - 1.15 |
| `0xFFFFFFFA` | Go 1.16 - 1.17 |
| `0xFFFFFFF0` | Go 1.18 - 1.19 |
| `0xFFFFFFF1` | Go 1.20+ |

### Implementation Details
1. **Header Location**: The provider first attempts to locate the `.gopclntab` (ELF) or `__gopclntab` (Mach-O) section using LIEF [src/smda/common/labelprovider/GoLabelProvider.py:88-101](). If sections are missing or the binary is a memory dump, it performs a regex-based scan using `findPcLntabHeaderOffsets` [src/smda/common/labelprovider/GoLabelProvider.py:41-57]().
2. **Text Start Resolution**: Modern Go binaries often omit the `text_start` field in the header to avoid relocations. `getTextStart()` resolves this by looking for the `runtime.text` symbol or using container-specific section addresses [src/smda/common/labelprovider/GoLabelProvider.py:149-156]().
3. **Truncation Resilience**: To handle memory dumps or corrupt files, the provider caps symbol name length via `_MAX_SYMBOL_NAME_LEN` set to 4096 bytes [src/smda/common/labelprovider/GoLabelProvider.py:21]() and uses bounds checking in `_readPcLntabHeader` to prevent OOM or crashes [src/smda/common/labelprovider/GoLabelProvider.py:137-147]().

Sources: [src/smda/common/labelprovider/GoLabelProvider.py:21-156](), [tests/testGoSymbolProvider.py:71-109]()

---

## Go Corpus Matrix

SMDA maintains a comprehensive test corpus matrix (`tests/go_corpus/matrix.json`) that records symbol recall and parsing accuracy across real Go toolchains (Go 1.2 through current), covering multiple operating systems (`GOOS`), architectures (`GOARCH`), pointer sizes, byte orders, and linking modes (default, stripped, PIE, and external `cgo`) [tests/go_corpus/build_matrix.py:43-77]().

### Corpus Matrix Architecture and Validation Workflow
```mermaid
graph TD
    A["build_matrix.py"] -->|"Invokes"| B["GoToolchains"]
    B -->|"BuildsTestBinary"| C["SampleBinaries"]
    C -->|"EvaluatedBy"| D["GoSymbolProvider.getPcLntabOffset()"]
    D --> E["testGoCorpusMatrix.py"]
    E -->|"ComparesAgainst"| F["go_tool_nm_Baseline"]
    F -->|"ValidatesRecall"| G["MatrixJsonResult"]
```
Sources: [tests/go_corpus/README.md:1-100](), [tests/testGoSymbolProvider.py:1-180](), [tests/go_corpus/build_matrix.py:1-157]()

### Go Code Entity Mapping to System Concepts
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        GoBinary["Go Executable Image"]
        ProcessLineTable["Go pclntab Structure"]
        RuntimeSymbols["Function Symbol Table"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BinaryInfo["BinaryInfo.getLiefBinary()"]
        HeaderParser["GoSymbolProvider._readPcLntabHeader()"]
        SymbolMap["GoSymbolProvider._func_symbols"]
    end

    GoBinary --> BinaryInfo
    ProcessLineTable --> HeaderParser
    RuntimeSymbols --> SymbolMap
```
Sources: [src/smda/common/labelprovider/GoLabelProvider.py:60-120](), [tests/go_corpus/build_matrix.py:159-172]()

---

## RustSymbolProvider and Demanglers

The `RustSymbolProvider` handles the identification of Rust binaries and the demangling of Rust-specific function names [tests/testRustSymbolProvider.py:17]().

### Rust Evidence Detection
The provider identifies Rust binaries using `is_rust_language_evidence()`, checking for mangled prefixes like `_ZN` (legacy) or `_RN` (v0) in the symbol table [tests/testRustSymbolProvider.py:98-101]().

### Demangling Architecture
SMDA implements two distinct demanglers for Rust:
1. **Legacy Demangler**: Handles `_ZN...E` mangling via `LegacyDemangler`. It includes logic to hide the 16-digit hex hash (prefixed with `17h`) commonly found at the end of legacy symbols [src/smda/common/labelprovider/rust_legacy.py:14-23]().
2. **v0 Demangler**: Handles the modern `_RN...` mangling scheme via `V0Demangler`. It supports complex features like Punycode decoding for non-ASCII identifiers through `demangle.demangle_strict` [src/smda/common/labelprovider/rust_v0.py:16-23]().

### Rust Symbol Data Flow
```mermaid
graph TD
    A["RustSymbolProvider.update()"] --> B["is_rust_language_evidence()"]
    B -- "True" --> C["RustSymbolProvider._parse_lief_symbols()"]
    C --> D["rust_demangler.demangle()"]
    D --> E{"PrefixCheck"}
    E -- "_RN" --> F["V0Demangler.demangle()"]
    E -- "_ZN" --> G["LegacyDemangler.demangle()"]
    F --> H["demangle.demangle_strict(language='rust')"]
    G --> I["demangle.demangle_strict(language='rust')"]
    H --> J["FinalSymbolMapEntry"]
    I --> J
```
Sources: [tests/testRustSymbolProvider.py:17](), [src/smda/common/labelprovider/rust_legacy.py:14-23](), [src/smda/common/labelprovider/rust_v0.py:16-23]()

---

## DelphiPythiaProvider and DelphiReSymProvider

SMDA provides two distinct approaches for Delphi symbol recovery: `DelphiPythiaProvider` (heuristic VMT scanning) and `DelphiReSymProvider` (structured metadata parsing).

### DelphiPythiaProvider
This provider focuses on identifying the **Virtual Method Table (VMT)** structure by scanning code sections linearly on pointer alignment for the `TObject` class name and validating fixed VMT method offsets [src/smda/common/labelprovider/DelphiPythiaProvider.py:1-51]().
* **VMT Scan**: Uses `DelphiVmtProfile` structures to locate pointers to class name strings and validates the VMT structure by checking the consistency of method pointers [src/smda/common/labelprovider/DelphiPythiaProvider.py:53-134]().
* **Interface Detection**: Recovers methods from interface tables and dynamic method tables [tests/testDelphiPythiaProvider.py:55-89]().

### DelphiReSymProvider
A more robust provider adapted from the *DelphiReSym* project by Lukas Wenz, supporting Delphi versions from 2010 through modern releases [src/smda/common/labelprovider/DelphiReSymProvider.py:3-12]().
* **Metadata Traversal**: It follows the chain from VMT to **MDT** (Method Definition Table) and **RTTI** (Runtime Type Information) via `VMT_MDT_FIELD_INDEX` and `VMT_RTTI_FIELD_INDEX` to extract precise method names and offsets [src/smda/common/labelprovider/DelphiReSymProvider.py:25-38]().

### Delphi Metadata Resolution Pipeline
```mermaid
graph LR
    subgraph "VmtStructure"
        VMT["VmtPointer"]
        RTTI_PTR["DelphiReSymProvider.VMT_RTTI_FIELD_INDEX"]
        MDT_PTR["DelphiReSymProvider.VMT_MDT_FIELD_INDEX"]
    end

    subgraph "ParserAndSettings"
        AS["ArchitectureSettings"]
    end

    VMT --> RTTI_PTR
    VMT --> MDT_PTR
    RTTI_PTR --> AS
    MDT_PTR --> AS
    AS --> |"Calculates"| MO["MethodOffsets"]
    MO --> FINAL["FinalSymbolMap"]
```
Sources: [src/smda/common/labelprovider/DelphiPythiaProvider.py:53-134](), [src/smda/common/labelprovider/DelphiReSymProvider.py:25-182](), [tests/testDelphiPythiaProvider.py:21-111]()

### Delphi Code Entity Mapping to System Concepts
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        VirtualMethodTable["Virtual Method Table (VMT)"]
        RuntimeTypeInfo["Runtime Type Information (RTTI)"]
        MethodDefinitionTable["Method Definition Table (MDT)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PythiaScan["DelphiPythiaProvider._scan_code_range()"]
        ReSymProvider["DelphiReSymProvider._parse_delphi_symbols()"]
        SymbolDict["DelphiPythiaProvider._func_symbols"]
    end

    VirtualMethodTable --> PythiaScan
    RuntimeTypeInfo --> ReSymProvider
    MethodDefinitionTable --> SymbolDict
```
Sources: [src/smda/common/labelprovider/DelphiPythiaProvider.py:116-175](), [src/smda/common/labelprovider/DelphiReSymProvider.py:45-124]()

---

## Provider Integration Summary

| Provider | Primary Data Source | Key Function/Class |
|:---|:---|:---|
| **Go** | `pclntab` structure | `GoSymbolProvider.getPcLntabOffset()` [src/smda/common/labelprovider/GoLabelProvider.py:68]() |
| **Rust** | Export/Symtab + Signatures | `V0Demangler.demangle()` [src/smda/common/labelprovider/rust_demangler/rust_v0.py:21]() |
| **Delphi (Pythia)** | VMT Heuristics | `DelphiPythiaProvider.update()` [tests/testDelphiPythiaProvider.py:99]() |
| **Delphi (ReSym)** | MDT/RTTI Metadata | `DelphiReSymProvider.update()` [src/smda/common/labelprovider/DelphiReSymProvider.py:123]() |

Sources: [src/smda/common/labelprovider/GoLabelProvider.py:68](), [src/smda/common/labelprovider/rust_demangler/rust_v0.py:21](), [src/smda/common/labelprovider/DelphiReSymProvider.py:123](), [tests/testDelphiPythiaProvider.py:99]()

---

# Page: Language Analyzer

# Language Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/LanguageAnalyzer.py](src/smda/common/LanguageAnalyzer.py)
- [tests/testLabelProviderBoundary.py](tests/testLabelProviderBoundary.py)
- [tests/testLanguageAnalyzer.py](tests/testLanguageAnalyzer.py)

</details>



## Purpose and Scope

The `LanguageAnalyzer` is a core component of the SMDA framework implemented in `[src/smda/common/LanguageAnalyzer.py:24-40]()`. Its primary responsibility is identifying the source compiler or programming language used to generate a target binary. By employing a multi-layered scoring system that spans raw string extraction, PE header inspection, Virtual Method Table (VMT) validation, and symbol demangling patterns, the `LanguageAnalyzer` establishes a language profile that guides downstream disassembly and symbol resolution.

Sources: `[src/smda/common/LanguageAnalyzer.py:24-40]()`

---

## Lifecycle: Identify and Rescore

The `LanguageAnalyzer` operates across two distinct phases within the analysis lifecycle:

1.  **Initial Identification (`identify()`):** Executed early in Trying loading pipeline to formulate a preliminary language hypothesis using format-agnostic string heuristics, imported library scans via `LIEF`, and PE header analysis.
2.  **Post-Disassembly Rescoring (`rescore()`):** Executed after the recursive disassembly engine completes its passes. This phase inspects recovered `SmdaFunction` objects and leverages specialized symbol provider plugins to confirm or re-evaluate the language guess with high fidelity.

### The `_deriveGuess` Priority Logic

The analyzer computes floating-point confidence scores (ranging from `0.0` to `1.0`) for supported ecosystems. The final language guess (`_guess`) is resolved via a strict priority-ordered evaluation hierarchy implemented in `[src/smda/common/LanguageAnalyzer.py:24-40]()`.

| Priority | Language | Evaluation Condition |
| :--- | :--- | :--- |
| 1 | **Go** | `getGoScore() > 0.5` |
| 2 | **Delphi** | `getDelphiScore() > 0.5` |
| 3 | **.NET** | `getDotNetScore() > 0.5` |
| 4 | **Visual Basic** | `getVisualBasicScore() > 0.5` |
| 5 | **Rust** | `getRustScore() > 0.5` |
| 6 | **C++** | `getCppSymbolScore() > 0.5` |
| 7 | **C/ASM** | Default fallback when no specific score exceeds `0.5` |

Sources: `[src/smda/common/LanguageAnalyzer.py:24-40]()`

---

## Language Scoring Methods

The analyzer implements tailored heuristics for each supported language, blending structural binary artifacts with pattern matching.

### C++ Symbol Scoring
C++ detection relies on identifying mangled symbol names within export and dynamic symbol tables (`[src/smda/common/LanguageAnalyzer.py:24-40]()`). It differentiates between compiler ABIs:
*   **Itanium / GNU ABI:** Validated via `is_itanium_cpp_symbol()` (`[src/smda/common/labelprovider/ItaniumDemangler.py:11-11]()`), recognizing prefixes such as `_Z` and `_ZN`.
*   **MSVC ABI:** Validated via `is_msvc_cpp_symbol()` (`[src/smda/common/labelprovider/ItaniumDemangler.py:11-11]()`), recognizing decorated names starting with `?`.

Scoring accumulates with each validated symbol and saturates at `0.8` once `CPP_SYMBOL_EVIDENCE_THRESHOLD` is reached (`[tests/testLanguageAnalyzer.py:129-131]()`).

### Delphi Detection
Delphi binaries are identified through three structural tiers:
*   **Borland Locales:** Case-insensitive substring searching for `borland\locales` (`[src/smda/common/LanguageAnalyzer.py:20-22]()`, `[src/smda/common/LanguageAnalyzer.py:121-136]()`).
*   **PE Timestamp:** Direct comparison against the Delphi compiler timestamp `0x2A425E19` (`[src/smda/common/LanguageAnalyzer.py:137-154]()`).
*   **VMT Validation:** Deep structural checks via `DelphiPythiaProvider` to locate valid Virtual Method Tables (`[src/smda/common/LanguageAnalyzer.py:31-33]()`).

### .NET and Visual Basic
*   **.NET (`getDotNetScore()`):** Scans for string imports like `mscorelib.dll` or `mscoree.dll`, validates PE headers, and inspects section headers for the .NET metadata header magic `\xdb\x4d\x00\x79` (`[src/smda/common/LanguageAnalyzer.py:94-112]()`).
*   **Visual Basic (`getVisualBasicScore()`):** Targets VB6 by inspecting `lief_binary.imported_libraries` for `msvbvm60.dll`, providing a weak string-only fallback for memory dumps lacking MZ headers (`[src/smda/common/LanguageAnalyzer.py:69-93]()`).

### Go and Rust
*   **Go (`GoSymbolProvider`):** Leverages `GoSymbolProvider` to scan for runtime type descriptors and `pclntab` structures (`[src/smda/common/LanguageAnalyzer.py:10-10]()`).
*   **Rust (`RustSymbolProvider` / `RustSymbolEvidence`):** Inspects symbol tables and mangling patterns using `is_rust_language_evidence()` (`[src/smda/common/LanguageAnalyzer.py:12-13]()`).

Sources: `[src/smda/common/LanguageAnalyzer.py:7-14]()`, `[src/smda/common/LanguageAnalyzer.py:69-154]`, `[tests/testLanguageAnalyzer.py:129-131]()`

---

## Borland Locale Detection and PE Timestamp Heuristics

To optimize performance across megabyte-scale binaries without regex compilation overhead, Borland locale strings are located using a manual window-scanning helper method:

```python
# src/smda/common/LanguageAnalyzer.py:121-136
    @staticmethod
    def _containsBorlandLocales(data):
        """Case-insensitive search for the literal "Borland\\Locales".

        Anchored on the backslash rather than lowercasing the whole image: the needle has no
        regex metacharacters, so this is a plain substring predicate over a buffer that can be
        megabytes wide.
        """
        position = data.find(b"\\", 7)
        while position != -1:
            # the start index is kept >= 7 so a negative slice can never wrap to the tail
            if data[position - 7 : position + 8].lower() == _BORLAND_LOCALES:
                return True
            position = data.find(b"\\", position + 1)
        return False
```

Similarly, the PE header timestamp is retrieved by manually unpacking the COFF header structure directly from the raw binary buffer at the offset specified by the PE header pointer (`0x3C`), ensuring robustness even when analyzing unmapped memory dumps where standard LIEF parsing might fail:

```python
# src/smda/common/LanguageAnalyzer.py:54-62
    def _getPETimestamp(self):
        try:
            pe_offset = struct.unpack("<I", self.disassembly.binary_info.binary[0x3C:0x40])[0]
            # Seek to PE header and read second DWORD
            ts_offset = pe_offset + 8
            return struct.unpack("<I", self.disassembly.binary_info.binary[ts_offset : ts_offset + 4])[0]
        except (struct.error, IndexError):
            return 0
```

Sources: `[src/smda/common/LanguageAnalyzer.py:54-62]`, `[src/smda/common/LanguageAnalyzer.py:121-136]()`

---

## Integration with Symbol Providers

The `LanguageAnalyzer` instantiates and coordinates multiple language-specific symbol provider plugins during its lifecycle. These providers expose specialized methods to bridge raw code artifacts to high-level language structures.

LanguageEvidenceMapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    CppLanguage["CppLanguage"]
    DelphiLanguage["DelphiLanguage"]
    GoLanguage["GoLanguage"]
    RustLanguage["RustLanguage"]
    end

    subgraph "CodeEntitySpace"
    E1["is_itanium_cpp_symbol"]
    E2["is_msvc_cpp_symbol"]
    E3["_containsBorlandLocales"]
    E4["GoSymbolProvider"]
    E5["RustSymbolProvider"]
    end

    E1 --> CppLanguage
    E2 --> CppLanguage
    E3 --> DelphiLanguage
    E4 --> GoLanguage
    E5 --> RustLanguage

    subgraph "LanguageAnalyzerFunctions"
    F1["getCppSymbolScore"]
    F2["getDelphiScore"]
    F3["getGoScore"]
    F4["getRustScore"]
    end

    F1 -.-> E1
    F2 -.-> E3
    F3 -.-> E4
    F4 -.-> E5
```
Sources: `[src/smda/common/LanguageAnalyzer.py:24-34]()`, `[src/smda/common/LanguageAnalyzer.py:121-136]()`

ProviderIntegrationMapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    DotNetLanguage["DotNetLanguage"]
    VisualBasicLanguage["VisualBasicLanguage"]
    DelphiEcosystem["DelphiEcosystem"]
    end

    subgraph "CodeEntitySpace"
    P1["DelphiKbSymbolProvider"]
    P2["DelphiPythiaProvider"]
    P3["DelphiReSymProvider"]
    P4["getDotNetScore"]
    P5["getVisualBasicScore"]
    end

    P1 --> DelphiEcosystem
    P2 --> DelphiEcosystem
    P3 --> DelphiEcosystem
    P4 --> DotNetLanguage
    P5 --> VisualBasicLanguage

    subgraph "LanguageAnalyzerMethods"
    M1["checkDelphi"]
    M2["getDelphiScore"]
    M3["getDotNetScore"]
    M4["getVisualBasicScore"]
    end

    M1 -.-> P2
    M2 -.-> P2
    M3 -.-> P4
    M4 -.-> P5
```
Sources: `[src/smda/common/LanguageAnalyzer.py:7-13]()`, `[src/smda/common/LanguageAnalyzer.py:69-120]()`

---

## Summary of Key Functions

| Function Name | Class / Module | Purpose |
| :--- | :--- | :--- |
| `identify()` | `LanguageAnalyzer` | Executes initial heuristics over strings, headers, and imports. |
| `rescore()` | `LanguageAnalyzer` | Refines language confidence scores post-disassembly using recovered functions and symbol providers. |
| `_deriveGuess()` | `LanguageAnalyzer` | Resolves the primary language string using priority-ordered score evaluations. |
| `_containsBorlandLocales()` | `LanguageAnalyzer` | Performs case-insensitive byte scanning for Borland locale markers. |
| `_getPETimestamp()` | `LanguageAnalyzer` | Extracts the PE compilation timestamp directly from raw header bytes. |
| `getVisualBasicScore()` | `LanguageAnalyzer` | Computes VB6 confidence via `msvbvm60.dll` import analysis. |
| `getDotNetScore()` | `LanguageAnalyzer` | Evaluates .NET assemblies via metadata magic and runtime library imports. |

Sources: `[src/smda/common/LanguageAnalyzer.py:24-40]()`

---

# Page: Binary Synthesis

# Binary Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/synthesis/BinarySynthesizer.py](src/smda/synthesis/BinarySynthesizer.py)
- [src/smda/synthesis/ElfSynthesizer.py](src/smda/synthesis/ElfSynthesizer.py)
- [src/smda/synthesis/MachoSynthesizer.py](src/smda/synthesis/MachoSynthesizer.py)
- [src/smda/synthesis/PeSynthesizer.py](src/smda/synthesis/PeSynthesizer.py)
- [tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored](tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored)
- [tests/fuzz_regressions/synthesis_oversized_section_span_xored](tests/fuzz_regressions/synthesis_oversized_section_span_xored)
- [tests/testSynthesis.py](tests/testSynthesis.py)

</details>



The binary synthesis subsystem is responsible for reconstructing fictive, unmapped executable files from an `SmdaReport` [src/smda/synthesis/BinarySynthesizer.py:22-29](). This capability allows analysis tooling to take disassembled memory dumps or raw shellcode analyses performed by SMDA and regenerate valid structural file formats (PE, ELF, or Mach-O) for further inspection, fuzz regression validation, or compatibility testing [src/smda/synthesis/BinarySynthesizer.py:22-29](), [tests/testSynthesis.py:2-8]().

This page provides a high-level overview of the binary synthesis architecture. For detailed technical information, refer to the following child pages:
- [BinarySynthesizer Base and Planting Pipeline](#7.1) — Covers the `BinarySynthesizer` base class, instruction planting logic, padding, section overflow handling, validation checks, and fuzz regressions [src/smda/synthesis/BinarySynthesizer.py:22-145]().
- [Format-Specific Synthesizers (PE, ELF, Mach-O)](#7.2) — Covers format implementations (`PeSynthesizer`, `ElfSynthesizer`, and `MachoSynthesizer`) including IAT reconstruction, dynamic linking structures, and segment/section layout strategies [src/smda/synthesis/PeSynthesizer.py:49-57](), [src/smda/synthesis/ElfSynthesizer.py:73-81](), [src/smda/synthesis/MachoSynthesizer.py:77-87]().

---

## Subsystem Architecture

Synthesis is coordinated by format-specific extensions of the core `BinarySynthesizer` base class [src/smda/synthesis/BinarySynthesizer.py:22-29](). Once instantiated, the synthesizer coordinates offset validation, layout parsing or minimal header fabrication, instruction and string planting, and metadata re-fusion.

### Diagram: Synthesis Dispatch Flow
```mermaid
graph TD
SmdaReport["SmdaReport"] --> BinarySynthesizer["BinarySynthesizer"]
BinarySynthesizer --> PeSynthesizer["PeSynthesizer"]
BinarySynthesizer --> ElfSynthesizer["ElfSynthesizer"]
BinarySynthesizer --> MachoSynthesizer["MachoSynthesizer"]
```
Sources: [src/smda/synthesis/BinarySynthesizer.py:22-29](), [src/smda/synthesis/PeSynthesizer.py:49-57](), [src/smda/synthesis/ElfSynthesizer.py:73-81](), [src/smda/synthesis/MachoSynthesizer.py:77-87]()

---

## 7.1. BinarySynthesizer Base and Planting Pipeline

The `BinarySynthesizer` base class provides common utilities for all format-specific synthesizers [src/smda/synthesis/BinarySynthesizer.py:22-29](). It handles function offset resolution within bounds (`MAX_IMAGE_SIZE`), entry-point validation, instruction chunk iteration per basic block, and dynamic section extension when basic blocks overflow standard section boundaries [src/smda/synthesis/BinarySynthesizer.py:43-131]().

### Diagram: Base Planting and Offset Resolution Pipeline
```mermaid
graph TD
_resolveFunctionOffsets["_resolveFunctionOffsets"] --> _syntheticSpan["_syntheticSpan"]
_syntheticSpan --> _plantFunctionChunks["_plantFunctionChunks"]
_plantFunctionChunks --> _growSectionForOverflow["_growSectionForOverflow"]
```
Sources: [src/smda/synthesis/BinarySynthesizer.py:43-131]()

The base class also defines helper routines for instruction planting and section overflow management [src/smda/synthesis/BinarySynthesizer.py:115-131](). Validation checks are performed to prevent issues like oversized image spans [src/smda/synthesis/BinarySynthesizer.py:55-60]() and invalid entry points [src/smda/synthesis/BinarySynthesizer.py:62-78](). Fuzz regressions, such as `synthesis_entry_point_beyond_rva_space_xored` [tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored:1-6]() and `synthesis_oversized_section_span_xored` [tests/fuzz_regressions/synthesis_oversized_section_span_xored:1-3](), are used to test the robustness of these checks.

For detailed coverage of instruction planting, nop-fill strategies, overflow handling, and fuzz regressions, see [BinarySynthesizer Base and Planting Pipeline](#7.1).

Sources: [src/smda/synthesis/BinarySynthesizer.py:22-145](), [tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored:1-6](), [tests/fuzz_regressions/synthesis_oversized_section_span_xored:1-3]()

---

## 7.2. Format-Specific Synthesizers (PE, ELF, Mach-O)

Format-specific synthesizers extend `BinarySynthesizer` to rebuild valid operating system executables:
- **`PeSynthesizer`**: Rebuilds Windows PE files, handling IAT and thunk reconstruction, import packaging, and ordinal validation [src/smda/synthesis/PeSynthesizer.py:49-57](). It uses constants like `IMAGE_SCN_CNT_CODE` [src/smda/synthesis/PeSynthesizer.py:10]() and `IMAGE_DIRECTORY_ENTRY_IMPORT` [src/smda/synthesis/PeSynthesizer.py:24]() for PE structure.
- **`ElfSynthesizer`**: Rebuilds ELF binaries around `PT_LOAD` segments, constructing synthetic dynamic symbol (`.dynsym`), string (`.dynstr`), and relocation tables [src/smda/synthesis/ElfSynthesizer.py:73-81](). Key constants include `PT_LOAD` [src/smda/synthesis/ElfSynthesizer.py:7]() and `SHT_DYNSYM` [src/smda/synthesis/ElfSynthesizer.py:17]().
- **`MachoSynthesizer`**: Handles Apple Mach-O files using either parsed `xheader` load commands or heuristic segment grouping (`__TEXT`, `__DATA`) along with indirect symbol resolution [src/smda/synthesis/MachoSynthesizer.py:77-87](). It leverages constants such as `LC_SEGMENT` [src/smda/synthesis/MachoSynthesizer.py:23]() and `S_ATTR_PURE_INSTRUCTIONS` [src/smda/synthesis/MachoSynthesizer.py:36]().

For detailed implementations, layout parsing rules, and fallback mechanisms, see [Format-Specific Synthesizers (PE, ELF, Mach-O)](#7.2).

Sources: [src/smda/synthesis/PeSynthesizer.py:10-57](), [src/smda/synthesis/ElfSynthesizer.py:7-81](), [src/smda/synthesis/MachoSynthesizer.py:23-87]()

---

# Page: BinarySynthesizer Base and Planting Pipeline

# BinarySynthesizer Base and Planting Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/BinaryFormat.py](src/smda/common/BinaryFormat.py)
- [src/smda/synthesis/BinarySynthesizer.py](src/smda/synthesis/BinarySynthesizer.py)
- [src/smda/synthesis/ElfSynthesizer.py](src/smda/synthesis/ElfSynthesizer.py)
- [src/smda/synthesis/MachoSynthesizer.py](src/smda/synthesis/MachoSynthesizer.py)
- [src/smda/synthesis/PeSynthesizer.py](src/smda/synthesis/PeSynthesizer.py)
- [src/smda/synthesis/__init__.py](src/smda/synthesis/__init__.py)
- [src/smda/utility/StringExtractor.py](src/smda/utility/StringExtractor.py)
- [tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored](tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored)
- [tests/fuzz_regressions/synthesis_oversized_section_span_xored](tests/fuzz_regressions/synthesis_oversized_section_span_xored)
- [tests/go_hello_amd64_xored](tests/go_hello_amd64_xored)
- [tests/testStringExtractor.py](tests/testStringExtractor.py)
- [tests/testStringExtractorFixtures.py](tests/testStringExtractorFixtures.py)
- [tests/testSynthesis.py](tests/testSynthesis.py)

</details>



## Purpose and Scope
This page documents the foundational mechanics of the SMDA binary synthesis subsystem, centered around the base class `BinarySynthesizer` defined in `[src/smda/synthesis/BinarySynthesizer.py:22-29]`. It covers the common pipeline for reconstructing binary images from `SmdaReport` data structures, including function offset resolution, instruction chunk iteration, synthetic span generation, section overflow management, NOP-padding strategies, RVA/entry-point validation, and fuzz regression test cases pinning synthesis edge cases.

Sources: `[src/smda/synthesis/BinarySynthesizer.py:22-29]`

---

## BinarySynthesizer Base Architecture

The `BinarySynthesizer` abstract base class provides shared state management and helper methods consumed by format-specific synthesizers (`PeSynthesizer`, `ElfSynthesizer`, and `MachoSynthesizer`). Instantiation requires an `SmdaReport` instance and initializes a warning log tracker (`[src/smda/synthesis/BinarySynthesizer.py:31-34]`).

```mermaid
graph TD
    SmdaReport["SmdaReport"] --> BinarySynthesizer["BinarySynthesizer"]
    BinarySynthesizer --> RFO["BinarySynthesizer._resolveFunctionOffsets"]
    BinarySynthesizer --> REP["BinarySynthesizer._resolveEntryPoint"]
    BinarySynthesizer --> SSP["BinarySynthesizer._syntheticSpan"]
    RFO --> FCE["BinarySynthesizer._functionExtentEnd"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language to Code Space mapping for `BinarySynthesizer` core initialization and resolution helpers (`[src/smda/synthesis/BinarySynthesizer.py:22-78]()`).*

Sources: `[src/smda/synthesis/BinarySynthesizer.py:22-78]`

---

## Function Offset and Entry Point Resolution

Before planting code or building section headers, synthesizers must resolve which function blocks are valid targets and verify that the target image span does not exceed memory constraints (`SmdaConfig.MAX_IMAGE_SIZE`) (`[src/smda/synthesis/BinarySynthesizer.py:43-60]`).

### Key Resolution Functions
* `_resolveFunctionOffsets(function_offsets)`: Filters requested or report-level function offsets, discarding functions with no basic blocks (`[src/smda/synthesis/BinarySynthesizer.py:43-60]`). It calculates the total extent span and raises a `ValueError` if `MAX_IMAGE_SIZE` is violated (`[src/smda/synthesis/BinarySynthesizer.py:55-59]`).
* `_resolveEntryPoint()`: Resolves the absolute entry point address, handling both relative `oep` offsets and absolute values based on `base_addr` (`[src/smda/synthesis/BinarySynthesizer.py:62-78]`).

Sources: `[src/smda/synthesis/BinarySynthesizer.py:43-78]`

---

## Instruction Planting Pipeline and Chunk Iteration

Function basic blocks are serialized into raw byte sequences and mapped into section regions. Because basic blocks within a single function are not guaranteed to be contiguous in virtual memory, instruction planting operates per block chunk via `_iterFunctionChunks()` (`[src/smda/synthesis/BinarySynthesizer.py:85-92]`).

```mermaid
graph TD
    PFC["BinarySynthesizer._plantFunctionChunks"] --> IFC["BinarySynthesizer._iterFunctionChunks"]
    IFC --> BB["BasicBlockIteration"]
    BB --> CHK["b.join(hex_instructions)"]
    CHK --> SEC["SectionOverlapCheck"]
    SEC --> OVF["BinarySynthesizer._growSectionForOverflow"]
    SEC --> WRT["WriteRawBytes"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 2: Natural Language to Code Space mapping for the `_plantFunctionChunks` and overflow execution flow (`[src/smda/synthesis/BinarySynthesizer.py:85-96]()`, `[src/smda/synthesis/BinarySynthesizer.py:126-147]()`).*

Sources: `[src/smda/synthesis/BinarySynthesizer.py:85-96]`, `[src/smda/synthesis/BinarySynthesizer.py:126-147]`

---

## Section Overflow Handling and nopFill

Discovered code can occasionally extend past the declared boundary of the section in which it starts (e.g., fall-through paths or trailing padding areas). The base class handles this via `_growSectionForOverflow()` (`[src/smda/synthesis/BinarySynthesizer.py:115-131]`).

### Overflow Logic and Padding
* **Section Extension**: `_growSectionForOverflow` expands an executable section's end address up to the target `block_end`, capped strictly by the start address of the next succeeding section (`[src/smda/synthesis/BinarySynthesizer.py:124-130]`).
* **NOP Filling**: Expanded regions and alignment gaps are padded using architecture-specific NOP constants:
  * AArch64 Nop: `AARCH64_NOP = bytes.fromhex("1f2003d5")` (`[src/smda/synthesis/BinarySynthesizer.py:7]`).
  * Intel Nop: `INTEL_NOP = b"\x90"` (`[src/smda/synthesis/BinarySynthesizer.py:8]`).
  * ARM Nop: `ARM_NOP = bytes.fromhex("00f020e3")` (`[src/smda/synthesis/BinarySynthesizer.py:10]`).
  * Thumb Nop: `THUMB_NOP = bytes.fromhex("00bf")` (`[src/smda/synthesis/BinarySynthesizer.py:11]`).

Sources: `[src/smda/synthesis/BinarySynthesizer.py:7-11]`, `[src/smda/synthesis/BinarySynthesizer.py:115-131]`

---

## Entry-Point and RVA Validation

To prevent malformed or malicious inputs from triggering buffer overflows or arithmetic wraparounds during struct packing, the synthesizer enforces strict boundary checks:

* **Unsigned Width Compliance**: `_fitsUnsigned(value, width_bits)` verifies values fit within target unsigned bit widths (`[src/smda/synthesis/BinarySynthesizer.py:80-82]`).
* **Synthetic Spans**: `_syntheticSpan(offsets, start_alignment, end_alignment)` computes page-aligned boundaries for headerless or synthetic sections, preventing inverted span calculations (`[src/smda/synthesis/BinarySynthesizer.py:97-113]`).

Sources: `[src/smda/synthesis/BinarySynthesizer.py:79-113]`

---

## Fuzz Regressions and Synthesis Edge Cases

Synthesis edge cases identified via fuzzing are pinned in `[tests/testSynthesis.py:87-164]` and stored as regression corpora under `[tests/fuzz_regressions/]`.

| Edge Case Test | Description | Code Reference |
| :--- | :--- | :--- |
| `testNegativeFunctionAddressIsRejectedOnImport` | Rejects negative function offsets in `xcfg` during report deserialization. | `[tests/testSynthesis.py:119-129]` |
| `testNegativeBlockAddressIsRejectedOnImport` | Rejects negative basic block keys within function dictionaries. | `[tests/testSynthesis.py:130-140]` |
| `testDerivedEntryPointOverflowIsRejected` | Validates that entry points derived from `base_addr + oep` do not exceed 64-bit bounds. | `[tests/testSynthesis.py:142-151]` |
| `testOversizedImageSpanIsRejected` | Ensures image spans exceeding `MAX_IMAGE_SIZE` raise a `ValueError`. | `[tests/testSynthesis.py:153-164]` |

Sources: `[tests/testSynthesis.py:119-164]`, `[tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored]`, `[tests/fuzz_regressions/synthesis_oversized_section_span_xored]`

---

# Page: Format-Specific Synthesizers (PE, ELF, Mach-O)

# Format-Specific Synthesizers (PE, ELF, Mach-O)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/synthesis/BinarySynthesizer.py](src/smda/synthesis/BinarySynthesizer.py)
- [src/smda/synthesis/ElfSynthesizer.py](src/smda/synthesis/ElfSynthesizer.py)
- [src/smda/synthesis/MachoSynthesizer.py](src/smda/synthesis/MachoSynthesizer.py)
- [src/smda/synthesis/PeSynthesizer.py](src/smda/synthesis/PeSynthesizer.py)
- [tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored](tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored)
- [tests/fuzz_regressions/synthesis_oversized_section_span_xored](tests/fuzz_regressions/synthesis_oversized_section_span_xored)
- [tests/testSynthesis.py](tests/testSynthesis.py)

</details>



## Purpose and Scope

This page details the implementation of format-specific binary synthesizers in SMDA (`PeSynthesizer`, `ElfSynthesizer`, and `MachoSynthesizer`). These components extend the base `BinarySynthesizer` [src/smda/synthesis/BinarySynthesizer.py:22-29]() to reconstruct loadable binary executables from an analysis report (`SmdaReport`). Each synthesizer handles structural layout, section allocation, function chunk planting, import resolution, and metadata embedding for its respective binary format (PE, ELF, or Mach-O).

Sources: `[src/smda/synthesis/BinarySynthesizer.py:22-29]`, `[src/smda/synthesis/PeSynthesizer.py:49-57]`, `[src/smda/synthesis/ElfSynthesizer.py:73-82]`, `[src/smda/synthesis/MachoSynthesizer.py:77-87]()`

---

## PeSynthesizer (.bspack IAT, Thunks)

The `PeSynthesizer` class rebuilds PE files from an `SmdaReport` [src/smda/synthesis/PeSynthesizer.py:49-57](). It operates in two primary modes:
1. **Header-Based Synthesis**: If a valid PE header is present in `SmdaReport.xheader`, the original section layout and optional headers are reused. Function bytes are planted into executable sections, and imports are fused into a synthetic `.bspack` section [src/smda/synthesis/PeSynthesizer.py:63-69]().
2. **Minimal Synthesis**: For unmapped buffers or headerless shellcode dumps, a minimal PE is fabricated around a synthetic `.text` section alongside necessary import and data sections [src/smda/synthesis/PeSynthesizer.py:68-69]().

### Key Data Structures and Methods

* `PeSynthesizer.synthesize()`: Orchestrates offset resolution, checks header presence, and dispatches to header-based or minimal reconstruction routines [src/smda/synthesis/PeSynthesizer.py:59-69]().
* `PeSynthesizer._plantFunctions()`: Iterates over resolved function offsets and basic block chunks, writing machine code into matching executable virtual memory regions [src/smda/synthesis/PeSynthesizer.py:109-124]().
* `PeSynthesizer._parseOrdinal()`: Resolves imports specified via ordinals versus named imports, ensuring bounds and validity checks (`WORD` size constraints up to `0xFFFF`) [src/smda/synthesis/PeSynthesizer.py:136-152]().
* `PeSynthesizer._buildImportTables()`: Groups imports by DLL name, constructs descriptors, hint-name tables, and DLL name strings inside the synthetic `.bspack` span [src/smda/synthesis/PeSynthesizer.py:154-156]() using placeholder thunks when necessary.

Title: PE Synthesis Control Flow and Function Dispatch
```mermaid
graph TD
    SmdaReport["SmdaReport"] --> synthesize["PeSynthesizer.synthesize"]
    synthesize --> _hasHeader{"PeSynthesizer._hasHeader"}
    _hasHeader -- "True" --> _synthesizeFromHeader["PeSynthesizer._synthesizeFromHeader"]
    _hasHeader -- "False" --> _synthesizeMinimal["PeSynthesizer._synthesizeMinimal"]
    _synthesizeFromHeader --> _plantFunctions["PeSynthesizer._plantFunctions"]
    _synthesizeFromHeader --> _buildImportTables["PeSynthesizer._buildImportTables"]
    _synthesizeMinimal --> _plantFunctions
    _synthesizeMinimal --> _buildImportTables
    _plantFunctions --> SynthesizedPEBytes["SynthesizedPEBytes"]
    _buildImportTables --> SynthesizedPEBytes
```
*Figure 1: PE Synthesis Control Flow and Function Dispatch bridging system execution steps to `PeSynthesizer` methods.*

Sources: `[src/smda/synthesis/PeSynthesizer.py:49-156]()`

---

## ElfSynthesizer (PT_LOAD, dynsym)

The `ElfSynthesizer` class generates ELF binaries from disassembly reports [src/smda/synthesis/ElfSynthesizer.py:73-82](). Section layouts are derived from `SmdaReport.code_sections`, and program headers (`PT_LOAD`) are constructed around them [src/smda/synthesis/ElfSynthesizer.py:73-82]().

### Section Classification and Dynamic Linking

* `ElfSynthesizer._collectSections()`: Extracts valid code and data sections from the report, handling unnamed or oversized sections by assigning synthetic names (e.g., `.smda0`) [src/smda/synthesis/ElfSynthesizer.py:128-149]().
* `ElfSynthesizer._classifySection()`: Determines whether a section contains executable code (`EXEC_SECTION_NAMES` like `.text`, `.plt`) or writable data (`WRITE_SECTION_NAMES` like `.data`, `.got`) [src/smda/synthesis/ElfSynthesizer.py:151-156]().
* **Synthetic Imports & Relocations**: Imports are fused into synthetic `.dynsym`, `.dynstr`, `.rela.dyn`, and `.dynamic` tables to ensure analysis tools resolve named imports at their original relocation slot addresses (`R_X86_64_JUMP_SLOT`, etc.) [src/smda/synthesis/ElfSynthesizer.py:73-82]().

Title: ELF Section Processing Pipeline
```mermaid
graph TD
    CodeSections["SmdaReport.code_sections"] --> _collectSections["ElfSynthesizer._collectSections"]
    _collectSections --> _classifySection["ElfSynthesizer._classifySection"]
    _classifySection --> _prepareSections["ElfSynthesizer._prepareSections"]
    _prepareSections --> _plantFunctionChunks["BinarySynthesizer._plantFunctionChunks"]
    _prepareSections --> _buildDynamicTables["ElfSynthesizer._buildDynamicTables"]
    _plantFunctionChunks --> ElfBinaryBytes["ElfBinaryBytes"]
    _buildDynamicTables --> ElfBinaryBytes
```
*Figure 2: ELF Section Processing Pipeline linking `ElfSynthesizer` data collection and classification methods.*

Sources: `[src/smda/synthesis/ElfSynthesizer.py:73-156]()`

---

## MachoSynthesizer (LC_SEGMENT, segment grouping)

The `MachoSynthesizer` class rebuilds thin Mach-O binaries from an `SmdaReport` [src/smda/synthesis/MachoSynthesizer.py:77-87](). 

### Segment Parsing and Heuristic Grouping

* **Header Reuse (`_parseXheaderLayout`)**: When an `xheader` is present, original load commands (`LC_SEGMENT` and `LC_SEGMENT_64`) are parsed. Section-to-segment assignments, segment protections (`VM_PROT_READ`, `VM_PROT_WRITE`, `VM_PROT_EXECUTE`), and flags are preserved while file offsets are recalculated [src/smda/synthesis/MachoSynthesizer.py:154-187]().
* **Heuristic Grouping**: Without an xheader, sections are grouped into `__TEXT` (read-execute) and `__DATA` (read-write) segments based on standard Mach-O section name heuristics (`DATA_SECTION_NAMES`, `POINTER_SECTION_NAMES` like `__la_symbol_ptr`, `STUBS_SECTION_NAMES`) [src/smda/synthesis/MachoSynthesizer.py:49-74]().
* **Symbol Tables**: Imports are mapped via `LC_SYMTAB` (undefined symbols), `LC_DYSYMTAB` (indirect symbol tables for stubs and pointer sections), and `LC_LOAD_DYLIB` commands [src/smda/synthesis/MachoSynthesizer.py:77-87]().

Title: Mach-O Synthesis Process
```mermaid
graph TD
    SmdaReport["SmdaReport"] --> synthesize["MachoSynthesizer.synthesize"]
    synthesize --> _collectSections["MachoSynthesizer._collectSections"]
    _collectSections --> _hasMachoHeader{"MachoSynthesizer._hasMachoHeader"}
    _hasMachoHeader -- "True" --> _parseXheaderLayout["MachoSynthesizer._parseXheaderLayout"]
    _hasMachoHeader -- "False" --> HeuristicGrouping["MachoSynthesizer.DATA_SECTION_NAMES"]
    _parseXheaderLayout --> SegmentCreation["MachoSynthesizer.LC_SEGMENT"]
    HeuristicGrouping --> SegmentCreation
    SegmentCreation --> SymbolTableGeneration["MachoSynthesizer.LC_SYMTAB"]
    SymbolTableGeneration --> MachOBinaryBytes["MachOBinaryBytes"]
```
*Figure 3: Mach-O Synthesis Process, illustrating the flow from report to binary, including header parsing and heuristic grouping.*

Sources: `[src/smda/synthesis/MachoSynthesizer.py:49-187]()`

---

## Base Synthesizer Utilities and Overflow Handling

All format-specific synthesizers inherit common helper utilities from `BinarySynthesizer` [src/smda/synthesis/BinarySynthesizer.py:22-29](). 

| Utility Function | Code Entity | Description |
| :--- | :--- | :--- |
| `align_up` / `align_down` | `smda.synthesis.BinarySynthesizer` | Boundary alignment helpers for virtual addresses and file offsets [src/smda/synthesis/BinarySynthesizer.py:14-19]() |
| `_resolveFunctionOffsets` | `BinarySynthesizer._resolveFunctionOffsets` | Validates and filters function offsets, verifying that total image spans stay within `MAX_IMAGE_SIZE` [src/smda/synthesis/BinarySynthesizer.py:43-60]() |
| `_growSectionForOverflow` | `BinarySynthesizer._growSectionForOverflow` | Extends executable sections dynamically when basic blocks cross original section boundaries into padding [src/smda/synthesis/BinarySynthesizer.py:115-131]() |
| `_syntheticSpan` | `BinarySynthesizer._syntheticSpan` | Computes page-aligned virtual address spans covering unmapped or orphan functions [src/smda/synthesis/BinarySynthesizer.py:97-114]() |

Sources: `[src/smda/synthesis/BinarySynthesizer.py:14-131]()`

---

# Page: Disassembler Tool Integrations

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

# Page: IdaExporter and Report Construction

# IdaExporter and Report Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [src/smda/export/BackendInterface.py](src/smda/export/BackendInterface.py)
- [src/smda/export/Exporter.py](src/smda/export/Exporter.py)
- [src/smda/export/__init__.py](src/smda/export/__init__.py)
- [src/smda/ida/BackendInterface.py](src/smda/ida/BackendInterface.py)
- [src/smda/ida/IdaExporter.py](src/smda/ida/IdaExporter.py)
- [src/smda/ida/IdaInterface.py](src/smda/ida/IdaInterface.py)
- [tests/testAnalysisTimeoutCallback.py](tests/testAnalysisTimeoutCallback.py)
- [tests/testComputedImportSlots.py](tests/testComputedImportSlots.py)
- [tests/testExporter.py](tests/testExporter.py)
- [tests/testIdaExporterReuse.py](tests/testIdaExporterReuse.py)

</details>



## Purpose and Scope
This document details the implementation and internal mechanisms of `IdaExporter`, located in `src/smda/ida/IdaExporter.py` [src/smda/ida/IdaExporter.py:1-18](). Unlike other SMDA backends that execute a recursive disassembly pass over raw byte buffers, `IdaExporter` acts as a bridge to pre-analyzed IDA Pro databases via the `IdaInterface` abstraction layer [src/smda/export/Exporter.py:22-31](). It extracts functions, basic blocks, instructions, control flow references, and API mappings from an open IDA workspace and structures them into a standard SMDA `DisassemblyResult` report [src/smda/export/Exporter.py:25-35]().

Sources: `src/smda/ida/IdaExporter.py:1-19`, `src/smda/export/Exporter.py:22-35`

---

## Initialization, Backend Selection, and Capstone Setup

When an instance of `IdaExporter` is created, its `__init__` method initializes configuration parameters, sets up the database connection via `IdaInterface`, resolves the target bitness and architecture, and instantiates a Capstone disassembly engine through `_initCapstone()` [src/smda/export/Exporter.py:25-35]().

The `IdaInterface` facade dynamically selects the appropriate backend depending on the detected IDA SDK version and environment availability, supporting headless domain exports and IDAPython wrappers (`Ida84Interface`, `Ida85Interface`, and `IdaDomainInterface`) [src/smda/ida/IdaInterface.py:40-67]().

Title: IdaExporter Initialization and Backend Architecture
```mermaid
graph TD
    sub1["IdaExporterInitialization"] -->|"__init__"| A["IdaInterface()"]
    A -->|"getIdaSdkVersion()"| B["_selectBackend()"]
    B -->|"SDK >= 910 and domain"| C["IdaDomainInterface"]
    B -->|"SDK >= 850"| D["Ida85Interface"]
    B -->|"SDK >= 840"| E["Ida84Interface"]
    A -->|"getArchitecture()"| F["IdaExporter._initCapstone()"]
    A -->|"getBitness()"| F
    F -->|"architecture == aarch64"| G["Cs(CS_ARCH_ARM64)"]
    F -->|"bitness == 64"| H["Cs(CS_ARCH_X86, CS_MODE_64)"]
    F -->|"bitness == 32"| I["Cs(CS_ARCH_X86, CS_MODE_32)"]
```
Sources: `src/smda/export/Exporter.py:25-35`, `src/smda/ida/IdaInterface.py:40-67`

---

## Buffer Analysis, State Isolation, and Timeout Callbacks

The core workflow of `IdaExporter` resides in its `analyzeBuffer` method [src/smda/export/Exporter.py:120-137](). Rather than running heuristics or gap-sweeps, `analyzeBuffer` queries the IDA database for recognized functions, their block layouts, and instruction bytes.

To support exporter reuse across multiple databases without leaking state (such as functions, instructions, and cross-references from previous runs), `analyzeBuffer` explicitly allocates a fresh `DisassemblyResult` container at the beginning of each invocation [src/smda/export/Exporter.py:128-132](). Furthermore, during function iteration, it polls the `cb_analysis_timeout` callback, instantly halting collection and flagging the result if timed out [src/smda/export/Exporter.py:120-137]().

Title: IdaExporter Buffer Analysis Workflow
```mermaid
graph TD
    sub2["IdaExporterPipeline"] -->|"analyzeBuffer()"| A["DisassemblyResult()"]
    A --> B["setBinaryInfo(binary_info)"]
    B --> C["ida_interface.getFunctions()"]
    C -->|"Iterate Functions"| D["ida_interface.getBlocks()"]
    D -->|"Iterate Blocks"| E["ida_interface.getInstructionBytes()"]
    E --> F["_convertInstruction()"]
    F --> G["Record Instructions & Code Refs"]
    G --> H["cb_analysis_timeout()"]
    H -->|"Tripped"| I["DisassemblyResult.analysis_timeout = True & Break"]
    H -->|"OK"| C
```
Sources: `src/smda/export/Exporter.py:120-137`, `tests/testIdaExporterReuse.py:62-96`, `tests/testAnalysisTimeoutCallback.py:116-141`

---

## AArch64 Macro-Head Splitting and Reference Anchoring

IDA Pro sometimes collapses multiple AArch64 instructions—such as a `MOVZ` and `MOVK` pair used to materialize a 32-bit constant across two 4-byte sequences—into a single logical "macro head" spanning 8 bytes [src/smda/export/Exporter.py:55-74](). To prevent structural divergence between SMDA's per-instruction architecture and IDA's exported representation, `IdaExporter` utilizes `_splitInstructionBytes` [src/smda/export/Exporter.py:55-74]().

When processing instruction bytes retrieved from IDA, Capstone's `disasm_lite` splits the payload into individual 4-byte sub-instructions [src/smda/export/Exporter.py:74-80](). Control flow references (`code_refs_in` and `code_refs_out`) are anchored appropriately: incoming references attach to the first sub-instruction (the entry macro head), while outgoing references attach to the final sub-instruction [src/smda/export/Exporter.py:55-96]().

Sources: `src/smda/export/Exporter.py:55-96`, `tests/testIdaExporterReuse.py:146-182`

---

## Import Slots, API Mapping, and Metadata Population

`IdaExporter` extracts external function references and API mappings provided by the IDA database via `self.interface.getApiMap()` [src/smda/export/Exporter.py:40-41](). When code out-references point to known import addresses or import slots, they are resolved and populated into the resulting report's import structures, preserving module and symbol names (e.g., `kernel32.dll!ExitProcess`) [tests/testIdaExporterReuse.py:97-111]().

Additionally, calling `setBinaryInfo()` ensures that critical report metadata fields such as `exported_functions` and `oep` are fully populated [src/smda/export/Exporter.py:134-136]().

Title: IDA Interface to SMDA Report Data Flow
```mermaid
graph TD
    A["IdaDatabase"] --> B["IdaInterface"];
    B -- "getFunctions()" --> C["FunctionOffsets"];
    B -- "getBlocks(func_offset)" --> D["BasicBlockInstructions"];
    B -- "getInstructionBytes(offset)" --> E["InstructionBytes"];
    B -- "getCodeInRefs(offset)" --> F["CodeInReferences"];
    B -- "getCodeOutRefs(offset)" --> G["CodeOutReferences"];
    B -- "getApiMap()" --> H["ApiMap"];

    C --> I["IdaExporter.analyzeBuffer()"];
    D --> I;
    E --> I;
    F --> I;
    G --> I;
    H --> I;

    I -- "Process & Transform" --> J["DisassemblyResult"];
    J -- "Populates" --> K["SmdaFunction"];
    J -- "Populates" --> L["SmdaBasicBlock"];
    J -- "Populates" --> M["SmdaInstruction"];
    J -- "Populates" --> N["import_slots"];
    J -- "Populates" --> O["code_refs_from"];
    J -- "Populates" --> P["code_refs_to"];
```
Sources: `src/smda/export/Exporter.py:120-137`, `tests/testIdaExporterReuse.py:97-123`

---

# Page: IdaInterface Compatibility and CLI Scripts

# IdaInterface Compatibility and CLI Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [export.py](export.py)
- [ida_analyze.py](ida_analyze.py)
- [ida_domain_export.py](ida_domain_export.py)
- [src/smda/ida/IdaDomainInterface.py](src/smda/ida/IdaDomainInterface.py)
- [src/smda/ida/IdaIdapythonInterface.py](src/smda/ida/IdaIdapythonInterface.py)
- [src/smda/ida/segment_mapping.py](src/smda/ida/segment_mapping.py)
- [tests/testIdaInterface.py](tests/testIdaInterface.py)
- [tests/testIdaScripts.py](tests/testIdaScripts.py)
- [tests/testIdaSegmentMapping.py](tests/testIdaSegmentMapping.py)

</details>



## Purpose and Scope
This document details the IDA Pro integration subsystem of SMDA, focusing on SDK version compatibility management via `IdaInterface`, legacy IDAPython adapters (`Ida84Interface`, `Ida85Interface`) [src/smda/ida/IdaIdapythonInterface.py:29-189](), modern headless workflows via `IdaDomainInterface` [src/smda/ida/IdaDomainInterface.py:46-191](), virtual memory segment mapping (`assembleSegmentBuffer`) [src/smda/export/segment_mapping.py:1](), and command-line interface (CLI) scripts (`export.py`, `ida_analyze.py`, `ida_domain_export.py`) [export.py:1-34](). These components bridge SMDA's analysis engine with interactive and headless IDA Pro database environments.

Sources: `src/smda/ida/IdaIdapythonInterface.py`(), `src/smda/ida/IdaDomainInterface.py`(), `src/smda/export/segment_mapping.py`(), `export.py`(), `ida_analyze.py`(), `ida_domain_export.py`()

---

## SDK Version Compatibility and Backend Interface Architecture
SMDA abstracts IDA Pro database operations through a polymorphic backend pattern managed by `IdaInterface`. Depending on the detected IDA SDK version and the availability of the optional `ida-domain` package (for IDA Pro 9.1+), `IdaInterface` delegates calls to the appropriate backend implementation [tests/testIdaInterface.py:15-37]().

### Backend Selection Logic
The selection mechanism inspects the target SDK version and optionally probes for `ida-domain` support:
- SDK versions below `8.4` (e.g., `< 840`) are explicitly rejected with a `ValueError` as SMDA requires IDA Pro 8.4 or newer [tests/testIdaInterface.py:21-25]().
- For SDK versions `8.4` (`840` to `849`), `Ida84Interface` is selected [src/smda/ida/IdaIdapythonInterface.py:134-164](), [tests/testIdaInterface.py:15-17]().
- For SDK versions `8.5` up to `< 9.1`, `Ida85Interface` is selected [src/smda/ida/IdaIdapythonInterface.py:166-189](), [tests/testIdaInterface.py:18-19]().
- For SDK version `9.1` and newer (`>= 910`), if the `ida-domain` package is installed and accessible, `IdaDomainInterface` is preferred; otherwise, the system falls back to `Ida85Interface` [src/smda/ida/IdaDomainInterface.py:46-75](), [tests/testIdaInterface.py:31-37]().

### Backend Class Hierarchy
The architecture distinguishes between interactive IDAPython-bound sessions and headless database sessions:
- `BackendInterface`: The abstract base class defining required capabilities such as `getFunctions()`, `getBlocks()`, `getInstructionBytes()`, `getCodeInRefs()`, `getApiMap()`, `makeFunction()`, and `makeNameEx()` [src/smda/export/BackendInterface.py:1-45](), [src/smda/ida/IdaDomainInterface.py:46-190]().
- `_ModernIdapythonInterface`: Shared implementation for IDAPython-based backends, handling instruction decoding, flowchart traversal via `ida_gdl.FlowChart`, import enumeration via `ida_nalt`, and demangling [src/smda/ida/IdaIdapythonInterface.py:32-132]().
- `Ida84Interface`: Implements architecture and bitness detection using legacy `idaapi.get_inf_structure()` APIs [src/smda/ida/IdaIdapythonInterface.py:134-164]().
- `Ida85Interface`: Implements architecture and bitness detection using modern `idaapi.inf_get_procname()` and `idaapi.inf_is_64bit()` APIs [src/smda/ida/IdaIdapythonInterface.py:166-189]().
- `IdaDomainInterface`: Implements headless database operations for IDA Pro 9.1+ using the `ida_domain` package, managing database lifecycles (`open()`, `close()`, and context manager support) [src/smda/ida/IdaDomainInterface.py:46-75]().

#### Diagram: Backend Selection and Initialization Flow (Code Entity Space)
```mermaid
graph TD
    Start["IdaInterface.__init__"] --> CheckSDK["getIdaSdkVersion"]
    CheckSDK --> Validate{"SDK >= 8.4?"}
    Validate -->|No| Reject["Raise ValueError"]
    Validate -->|Yes| CheckDomain{"SDK >= 9.1 & ida-domain present?"}
    CheckDomain -->|Yes| UseDomain["IdaDomainInterface"]
    CheckDomain -->|No| CheckLegacy{"SDK >= 8.5?"}
    CheckLegacy -->|Yes| Use85["Ida85Interface"]
    CheckLegacy -->|No| Use84["Ida84Interface"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `src/smda/ida/IdaIdapythonInterface.py`(), `src/smda/ida/IdaDomainInterface.py`(), `tests/testIdaInterface.py`()

---

## Virtual Memory Mapping and Segment Assembly (`segment_mapping.py`)
SMDA consumers rely on `getBinary()` to return a contiguous byte buffer addressable via virtual address arithmetic: `buffer[addr - getBaseAddr()]` [src/smda/export/segment_mapping.py:1](), [tests/testIdaSegmentMapping.py:8-18](). Because IDA databases contain segmented memory spaces with potential gaps, inter-segment gaps and leading offsets between the base address and the first segment must be correctly accounted for.

### Implementation of `assembleSegmentBuffer`
The function `assembleSegmentBuffer(base_addr, segment_ranges, read_bytes)` builds a unified buffer:
1. Filters and sorts segment ranges (`(start_ea, end_ea)` tuples) that lie at or above `base_addr` [src/smda/export/segment_mapping.py:1](), [tests/testIdaSegmentMapping.py:63-74]().
2. Calculates total span size up to the end of the last segment, enforcing safety bounds against `SmdaConfig.MAX_IMAGE_SIZE` [src/smda/export/segment_mapping.py:1](), [tests/testIdaSegmentMapping.py:79-88]().
3. Allocates a zero-filled `bytearray` of the computed size, ensuring that unmapped gaps and leading headers are padded with zero bytes (`0x00`) [src/smda/export/segment_mapping.py:1](), [tests/testIdaSegmentMapping.py:32-40]().
4. Copies bytes read from the database (`read_bytes(addr, size)`) into their exact virtual offsets relative to `base_addr` [src/smda/export/segment_mapping.py:1](), [tests/testIdaSegmentMapping.py:24-30]().

#### Diagram: Segment Buffer Assembly Data Flow (Code Entity Space)
```mermaid
graph TD
    Input["segment_ranges, base_addr"] --> SortFilter["assembleSegmentBuffer: Sort and Filter Ranges"]
    SortFilter --> SizeCalc["Compute Span and Check SmdaConfig.MAX_IMAGE_SIZE"]
    SizeCalc --> Alloc["Allocate zero-filled bytearray"]
    Alloc --> Populate["Iterate read_bytes and populate offsets"]
    Populate --> Output["Return VA-Addressable Buffer"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `src/smda/export/segment_mapping.py`(), `tests/testIdaSegmentMapping.py`()

---

## CLI and Integration Scripts
SMDA provides utility scripts to execute analyses or export reports directly from IDA databases, supporting both interactive and headless execution models.

### Interactive Export Script (`export.py`)
Executed from within a running IDA session to generate a `.smda` report:
1. Detects backend status via `detectBackend()` [export.py:13-18]().
2. Instantiates `Disassembler` with `SmdaConfig()` [export.py:23-24]().
3. Retrieves the memory buffer and base address from `ida_interface` [export.py:25-27]().
4. Disassembles the buffer via `disassembler.disassembleBuffer()` and writes out a JSON representation to `<IdbDir>/ConvertedFromIdb.smda` [export.py:28-32]().

### Interactive Analysis Script (`ida_analyze.py`)
Designed to be executed from *within* a running IDA GUI session [ida_analyze.py:1-25]():
1. Detects the execution backend using `detectBackend()` [export.py:13-18](), [ida_analyze.py:3]().
2. Instantiates `IdaInterface` to extract the binary image, base address, architecture, and bitness [ida_analyze.py:10-14]().
3. Runs the SMDA `Disassembler` across the buffer [ida_analyze.py:15-16]().
4. Iterates over recovered functions (`report.getFunctions()`), creating functions in the IDA database via `ida_interface.makeFunction()` and assigning discovered function names via `ida_interface.makeNameEx()` [ida_analyze.py:19-22]().

### Headless Export Script (`ida_domain_export.py`)
Designed for headless environments using IDA Pro 9.1+ and `ida-domain` [ida_domain_export.py:1-42]():
1. Parses command-line arguments for input database paths (`.idb`/`.i64`) and optional output paths (`.smda`) [ida_domain_export.py:44-48]().
2. Opens the database via `IdaInterface.fromPath(input_path)` using context management [ida_domain_export.py:30]().
3. Configures a `Disassembler` instance with an `IdaExporter` backend wrapper [ida_domain_export.py:31-32]().
4. Disassembles the buffer and serializes the resulting `SmdaReport` to JSON format [ida_domain_export.py:34-40]().

#### Diagram: CLI and Script Workflows (Code Entity Space)
```mermaid
graph TD
    Entry["Script Execution Entrypoint"] --> ScriptCheck{"Script Selector"}
    ScriptCheck -->|export.py| ExportScript["export.py: Main Loop"]
    ScriptCheck -->|ida_analyze.py| AnalyzeScript["ida_analyze.py: analyze()"]
    ScriptCheck -->|ida_domain_export.py| DomainExport["ida_domain_export.py: export_database()"]

    ExportScript --> GetBin["IdaInterface.getBinary"]
    ExportScript --> DumpJSON["JSON Report Serialization"]

    AnalyzeScript --> IdaInt["IdaInterface()"]
    AnalyzeScript --> DisasBuff["Disassembler.disassembleBuffer"]
    AnalyzeScript --> PushMeta["IdaInterface.makeFunction & makeNameEx"]

    DomainExport --> DomainOpen["IdaInterface.fromPath"]
    DomainExport --> ExporterWrap["IdaExporter"]
    DomainExport --> DomainDisas["Disassembler.disassembleBuffer"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `export.py`(), `ida_analyze.py`(), `ida_domain_export.py`(), `tests/testIdaScripts.py`()

---

# Page: Binary Ninja Integration

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binja_analyze.py](binja_analyze.py)
- [binja_export.py](binja_export.py)
- [src/smda/binja/BinjaExporter.py](src/smda/binja/BinjaExporter.py)
- [src/smda/binja/BinjaInterface.py](src/smda/binja/BinjaInterface.py)
- [src/smda/binja/__init__.py](src/smda/binja/__init__.py)
- [src/smda/export/segment_mapping.py](src/smda/export/segment_mapping.py)
- [tests/testBinjaInterface.py](tests/testBinjaInterface.py)
- [tests/testBinjaScripts.py](tests/testBinjaScripts.py)

</details>



This page details SMDA's integration with Binary Ninja, focusing on the `BinjaExporter` and `BinjaInterface` classes. These components facilitate two primary workflows: exporting Binary Ninja's analysis into an SMDA report and feeding SMDA-recovered functions and names back into a Binary Ninja view. We will also cover the `binja_export.py` and `binja_analyze.py` command-line scripts and their associated tests.

Sources:
- [src/smda/binja/BinjaInterface.py:1-261]()
- [src/smda/binja/BinjaExporter.py:1-21]()
- [binja_export.py:1-54]()
- [binja_analyze.py:1-37]()

## BinjaInterface: Bridging Binary Ninja and SMDA

The `BinjaInterface` class [src/smda/binja/BinjaInterface.py:24-261]() acts as an adapter between Binary Ninja's API and SMDA's generic `BackendInterface` [src/smda/export/BackendInterface.py](). It translates Binary Ninja's internal data structures (like `BinaryView`, `Function`, `BasicBlock`, `Symbol`) into a format consumable by SMDA's `Disassembler`.

### Key Responsibilities of `BinjaInterface`

*   **Architecture and Bitness Detection**: `getArchitecture()` [src/smda/binja/BinjaInterface.py:38-46]() and `getBitness()` [src/smda/binja/BinjaInterface.py:48-49]() map Binary Ninja's architecture names (e.g., "x86_64", "aarch64") to SMDA's internal representations ("intel", "aarch64", "arm").
*   **Function and Block Enumeration**: `getFunctions()` [src/smda/binja/BinjaInterface.py:99-100]() returns a list of function start addresses. `getBlocks()` [src/smda/binja/BinjaInterface.py:122-128]() retrieves basic block instruction addresses for a given function via `_instructionAddresses()` [src/smda/binja/BinjaInterface.py:102-120]().
*   **Instruction Bytes Retrieval**: `getInstructionBytes()` [src/smda/binja/BinjaInterface.py:130-135]() reads the raw bytes of an instruction at a specific offset.
*   **Code Reference Management**: `_buildCodeRefs()` [src/smda/binja/BinjaInterface.py:142-160]() constructs a comprehensive map of code references (both incoming and outgoing) by analyzing function call sites and basic block successors. This is crucial for SMDA's CFG reconstruction.
*   **Binary Image Assembly**: `getBinary()` [src/smda/export/BackendInterface.py]() assembles a contiguous byte buffer representing the binary's memory image. It handles segment mapping and zero-fills gaps between segments, ensuring that the buffer's offset corresponds correctly to virtual addresses via the shared `assembleSegmentBuffer` utility [src/smda/export/segment_mapping.py:20-52]().

### `BinjaInterface` Data Flow

Title: "BinjaInterface Code Entity Mapping and Flow"
```mermaid
graph TD
    subgraph "Binary Ninja API Space"
        BinaryView["binaryninja.BinaryView"]
        Function["binaryninja.Function"]
        BasicBlock["binaryninja.BasicBlock"]
        Symbol["binaryninja.Symbol"]
        Architecture["binaryninja.Architecture"]
        Segment["binaryninja.Segment"]
    end

    subgraph "smda.binja.BinjaInterface"
        BinjaInterface_init["BinjaInterface.__init__"]
        getArchitecture["BinjaInterface.getArchitecture"]
        getBitness["BinjaInterface.getBitness"]
        getFunctions["BinjaInterface.getFunctions"]
        getBlocks["BinjaInterface.getBlocks"]
        _instructionAddresses["BinjaInterface._instructionAddresses"]
        getInstructionBytes["BinjaInterface.getInstructionBytes"]
        _buildCodeRefs["BinjaInterface._buildCodeRefs"]
        getCodeInRefs["BinjaInterface.getCodeInRefs"]
        getCodeOutRefs["BinjaInterface.getCodeOutRefs"]
        getBaseAddr["BinjaInterface.getBaseAddr"]
        getBinary["BinjaInterface.getBinary"]
        makeFunction["BinjaInterface.makeFunction"]
        makeName["BinjaInterface.makeName"]
    end

    BinaryView --> BinjaInterface_init
    getArchitecture --> Architecture
    getBitness --> Architecture
    getFunctions --> BinaryView
    getBlocks --> Function & BasicBlock
    _instructionAddresses --> BasicBlock & BinaryView
    getInstructionBytes --> BinaryView
    _buildCodeRefs --> BinaryView & Function & BasicBlock
    getCodeInRefs --> _buildCodeRefs
    getCodeOutRefs --> _buildCodeRefs
    getBaseAddr --> Segment
    getBinary --> Segment & BinaryView
    makeFunction --> BinaryView
    makeName --> BinaryView
```
Sources:
- [src/smda/binja/BinjaInterface.py:24-261]()
- [src/smda/export/BackendInterface.py]()
- [src/smda/export/segment_mapping.py:20-52]()
- [tests/testBinjaInterface.py:99-157]()

## BinjaExporter: Exporting Binary Ninja Analysis to SMDA Reports

The `BinjaExporter` module [src/smda/binja/BinjaExporter.py:1-21]() (specifically through the `exportBinaryView` function [src/smda/binja/BinjaExporter.py:15-21]()) leverages `BinjaInterface` to create an `SmdaReport` from an open Binary Ninja `BinaryView`. This process involves:

1.  **Loading the BinaryView**: The `loadBinaryView()` function [src/smda/binja/BinjaExporter.py:8-12]() (used by `binja_export.py`) opens a binary file or a `.bndb` database in headless Binary Ninja.
2.  **Initializing `BinjaInterface`**: An instance of `BinjaInterface` is created, wrapping the Binary Ninja `BinaryView` [src/smda/binja/BinjaExporter.py:18]().
3.  **Disassembling with SMDA**: A `Disassembler` instance is configured with an `Exporter` [src/smda/export/Exporter.py]() that uses the `BinjaInterface` [src/smda/binja/BinjaExporter.py:19-20](). The `disassembleBuffer()` method is then called, passing the binary image and base address obtained from `BinjaInterface` [src/smda/binja/BinjaExporter.py:21]().

Sources:
- [src/smda/binja/BinjaExporter.py:1-21]()
- [src/smda/binja/BinjaInterface.py:24-261]()
- [src/smda/export/Exporter.py]()

## `binja_export.py`: Command-Line Export Tool

The `binja_export.py` script [binja_export.py:1-54]() provides a command-line interface to export Binary Ninja's analysis to an SMDA report. It can be run in two modes:

1.  **Inside Binary Ninja**: When run as a script within Binary Ninja, it exports the currently open `BinaryView` to a `.smda` file located next to the Binary Ninja database [binja_export.py:51-52]().
2.  **Headless from Shell**: It can also be executed from a shell, taking a path to a binary or `.bndb` file as input [binja_export.py:33-37](). In this mode, it uses `loadBinaryView()` [binja_export.py:29]() to open the file headlessly, performs the export via `export_file()` [binja_export.py:28-30](), and saves the `.smda` report.

### `binja_export.py` and `binja_analyze.py` Data Flow

Title: "Binja Export and Analysis Script Entity Mapping"
```mermaid
graph TD
    subgraph "Script Space"
        binja_export_main["binja_export.main"]
        binja_export_file["binja_export.export_file"]
        binja_export_view["binja_export.export_view"]
        binja_analyze_analyze["binja_analyze.analyze"]
    end

    subgraph "smda.binja Space"
        BinjaExporter_load["BinjaExporter.loadBinaryView"]
        BinjaExporter_export["BinjaExporter.exportBinaryView"]
        BinjaInterface_class["BinjaInterface"]
    end

    binja_export_main --> binja_export_file
    binja_export_file --> BinjaExporter_load
    binja_export_file --> binja_export_view
    binja_export_view --> BinjaExporter_export
    BinjaExporter_export --> BinjaInterface_class
    binja_analyze_analyze --> BinjaInterface_class
```
Sources:
- [binja_export.py:1-54]()
- [binja_analyze.py:1-37]()
- [src/smda/binja/BinjaExporter.py:1-21]()

## `binja_analyze.py`: Augmenting Binary Ninja with SMDA Analysis

The `binja_analyze.py` script [binja_analyze.py:1-37]() is designed to run *within* Binary Ninja. Its purpose is to take SMDA's recovered functions and names and apply them back to the open Binary Ninja `BinaryView`.

The `analyze()` function [binja_analyze.py:12-31]() performs the core logic:

1.  **Initialize `BinjaInterface`**: It creates a `BinjaInterface` instance from the current `BinaryView` [binja_analyze.py:13]().
2.  **SMDA Disassembly**: It uses SMDA's `Disassembler` to analyze the binary image obtained from `BinjaInterface` [binja_analyze.py:18-19]().
3.  **Apply SMDA Findings**: It iterates through the functions found by SMDA. For each SMDA function, it attempts to create new functions via `interface.makeFunction()` [binja_analyze.py:24]() and rename them via `interface.makeName()` [binja_analyze.py:28]() if default `sub_` names are present.
4.  **Update Analysis**: All changes are wrapped in an `undoable_transaction()` [binja_analyze.py:22]() and finalized with `bv.update_analysis_and_wait()` [binja_analyze.py:29]().

Sources:
- [binja_analyze.py:1-37]()

## Testing Binary Ninja Integration

The Binary Ninja integration is tested by two primary test suites:
*   `tests/testBinjaInterface.py` [tests/testBinjaInterface.py:1-447]()
*   `tests/testBinjaScripts.py` [tests/testBinjaScripts.py:1-220]()

### `testBinjaInterface.py`

This file focuses on unit testing the `BinjaInterface` class using fake stub classes (`_FakeBlock`, `_FakeFunction`, `_FakeBinaryView`) [tests/testBinjaInterface.py:12-96]() to simulate Binary Ninja objects without a runtime environment. Key tests include `test_architecture_and_bitness()` [tests/testBinjaInterface.py:104-113]() and `test_functions_and_blocks()` [tests/testBinjaInterface.py:114-120]().

### `testBinjaScripts.py`

This file tests `binja_export.py` and `binja_analyze.py` through mocking [tests/testBinjaScripts.py:1-220](). Key tests include `BinjaExporterTest` [tests/testBinjaScripts.py:105-145]() and `BinjaHeadlessTest` [tests/testBinjaScripts.py:147-166]().

Sources:
- [tests/testBinjaInterface.py:1-447]()
- [tests/testBinjaScripts.py:1-220]()

---

# Page: Batch Processing and Utilities

# Batch Processing and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_analyze.py](batch_analyze.py)
- [src/smda/utility/BatchProcessor.py](src/smda/utility/BatchProcessor.py)
- [tests/testBatchProcessor.py](tests/testBatchProcessor.py)

</details>



The purpose of this page is to provide a high-level overview of SMDA's batch processing infrastructure and supporting utility modules. These components enable high-throughput parallel analysis of large binary corpora and supply foundational data structures, safe parsing wrappers, and canonical hashing routines used across the core disassembler backends.

For deep technical details, see the child pages:
- [BatchProcessor and Parallel Disassembly](#9.1)
- [Utility Modules](#9.2)

---

### System Overview

The batch processing system is centered around `disassembleParallel`, which manages worker pools to distribute disassembly tasks [src/smda/utility/BatchProcessor.py:18-18](). It is complemented by general utilities for binary manipulation, canonical hashing, and safe parsing.

#### Code Entity Map: Batch Infrastructure

The following diagram maps high-level batch processing concepts to their corresponding code entities in the `smda.utility` namespace and CLI scripts, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLI["Batch Analysis CLI"]
        BP["Batch Processing Engine"]
        Common["Common Utilities"]
    end

    subgraph "Code_Entity_Space"
        Script["batch_analyze.py"]
        DP["smda.utility.BatchProcessor.disassembleParallel()"]
        CI["smda.utility.BatchProcessor.collectInputFiles()"]
        AW["smda.utility.BatchProcessor._analyzeOneFile()"]
        RP["smda.utility.BatchProcessor._runPartitions()"]
        CH["smda.utility.common.computeReportDictIdentityHash()"]
    end

    CLI --> Script
    BP --> DP
    Common --> CH

    Script -->|calls| CI
    Script -->|calls| DP
    DP -->|partitions tasks| RP
    RP -->|spawns| AW
    AW -->|uses| CH
```
Sources: [batch_analyze.py:10-10](), [src/smda/utility/BatchProcessor.py:18-18](), [src/smda/utility/BatchProcessor.py:84-128](), [src/smda/utility/BatchProcessor.py:169-175]()

---

### Batch Processing and Parallel Disassembly

SMDA provides a specialized batch processor to handle large-scale analysis. The primary entry point is `disassembleParallel`, which partitions input files into pools and manages process execution securely [src/smda/utility/BatchProcessor.py:18-18]().

*   **Task Partitioning:** Files are separated to manage memory budgets effectively, utilizing factor settings like `SmdaConfig.LARGE_INPUT_RSS_FACTOR` [src/smda/utility/BatchProcessor.py:161-166]().
*   **Memory Management:** The system detects `cgroup` memory limits (common in containerized environments) alongside physical memory via `sysconf` to establish a safe RSS budget [src/smda/utility/BatchProcessor.py:22-60]().
*   **Worker Recycling:** To mitigate memory fragmentation or leaks during extended runs, workers can be recycled after processing a configurable number of tasks via `max_tasks_per_child` [batch_analyze.py:70-76]().
*   **Resilience:** The driver uses a wave-loop pattern in `_runPartitions` to handle pool exceptions and ensure execution continuity [src/smda/utility/BatchProcessor.py:169-175]().

For deep technical details on task partitioning, worker recycling, CLI flags, BrokenProcessPool handling, and wave loops, see [BatchProcessor and Parallel Disassembly](#9.1).

Sources: [src/smda/utility/BatchProcessor.py:22-60](), [src/smda/utility/BatchProcessor.py:169-175](), [batch_analyze.py:70-76]()

---

### Utility Modules

The utility layer provides foundational functions used across the disassembler backends and batch processors. These utilities ensure consistency in data handling, report verification, and robust file parsing.

| Utility Component | Responsibility | Key Function / Class |
|:---|:---|:---|
| **Common Utils** | Merging overlapping code areas and canonical hashing. | `mergeCodeAreas`, `computeReportDictIdentityHash` |
| **Identity Hashing** | Generating stable identity hashes of reports while ignoring volatile metadata. | `computeReportDictIdentityHash` |
| **Path Handling** | Deriving unique report stems to prevent collisions in nested directories. | `deriveReportStem` [src/smda/utility/BatchProcessor.py:74-78]() |
| **LIEF Helper** | Safe parsing of malformed binaries with built-in OOM protection. | `safe_lief_parse` |

#### Data Integrity and Hashing Logic

SMDA relies on canonical representation and hashing to verify consistency across analysis runs and benchmark regressions, bridging Natural Language Space to Code Entity Space.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Report["Report Data Structure"]
        FilterLogic["Metadata Filtering"]
        Hashing["Identity Hashing"]
    end

    subgraph "Code_Entity_Space"
        RD["smda.dataModel.SmdaReport.toDict()"]
        HashFunc["smda.utility.common.computeReportDictIdentityHash()"]
        JSONDump["json.dumps(..., sort_keys=True)"]
        SHA["hashlib.sha256"]
    end

    Report --> RD --> FilterLogic --> HashFunc
    FilterLogic -.->|excludes timestamps| JSONDump
    HashFunc --> JSONDump --> SHA --> Hashing
```
Sources: [src/smda/utility/BatchProcessor.py:116-117]()

For detailed documentation on string extraction, queue data structures (`BracketQueue` and `PriorityQueue`), statistics collection (`DisassemblyStatistics`), disassembler reuse, and LIEF parsing guards, see [Utility Modules](#9.2).

Sources: [src/smda/utility/BatchProcessor.py:74-78](), [src/smda/utility/BatchProcessor.py:116-117]()

---

# Page: BatchProcessor and Parallel Disassembly

# BatchProcessor and Parallel Disassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_analyze.py](batch_analyze.py)
- [src/smda/utility/BatchProcessor.py](src/smda/utility/BatchProcessor.py)
- [tests/testBatchProcessor.py](tests/testBatchProcessor.py)

</details>



The purpose and scope of this page is to detail the parallel disassembly and batch analysis infrastructure provided by `BatchProcessor.py` and `batch_analyze.py`. This subsystem manages multi-process task partitioning, platform-specific memory budgeting, containerized cgroup detection, worker recycling, wave-loop execution, and report identity hash verification [src/smda/utility/BatchProcessor.py:1-175](), [batch_analyze.py:1-132]().

---

### Core Parallelization Logic

The primary entry point for parallel execution is `disassembleParallel`, which coordinates worker pools and task distribution across binaries [src/smda/utility/BatchProcessor.py:5-12](). It uses `ProcessPoolExecutor` to isolate tasks in distinct worker processes, ensuring that individual disassembly runs do not bleed mutable state or cache structures into one another [src/smda/utility/BatchProcessor.py:5-12]().

#### Task Partitioning, Memory Budgeting, and Cgroups
Heterogeneous workloads—such as small binaries mixed with massive memory dumps—are managed by partitioning tasks across distinct resource profiles:
1. **Small Input Pool**: Utilizes a standard worker count derived from available CPU cores.
2. **Large Input Pool**: Throttles concurrent workers based on available system RAM and largest input sizes via `_largeWorkerCount` and `DEFAULT_LARGE_INPUT_BYTES` [src/smda/utility/BatchProcessor.py:15-15](), [src/smda/utility/BatchProcessor.py:161-166]().

Memory budgeting is computed by `getMemoryBudget`, which queries host physical memory using `os.sysconf` and checks containerized resource limits via `_readCgroupMemoryLimit` (parsing cgroup v2 `/sys/fs/cgroup/memory.max` or cgroup v1 `/sys/fs/cgroup/memory/memory.limit_in_bytes`) [src/smda/utility/BatchProcessor.py:22-61](). Worker counts are determined by `getDefaultWorkerCount` via `os.process_cpu_count`, `os.sched_getaffinity`, or `os.cpu_count` [src/smda/utility/BatchProcessor.py:63-71]().

| Feature | Implementation Detail | Source |
|:---|:---|:---|
| **Cgroup Detection** | Reads `/sys/fs/cgroup/memory.max` and `memory.limit_in_bytes` | [src/smda/utility/BatchProcessor.py:19-36]() |
| **Worker Count** | Derived via `os.process_cpu_count`, `os.sched_getaffinity`, or `os.cpu_count` | [src/smda/utility/BatchProcessor.py:63-71]() |
| **Worker Recycling** | `max_tasks_per_child` parameter bounds per-worker memory growth | [batch_analyze.py:70-76]() |
| **Input Partitioning** | Managed via `_largeWorkerCount` using `DEFAULT_LARGE_INPUT_BYTES` | [src/smda/utility/BatchProcessor.py:15-15](), [src/smda/utility/BatchProcessor.py:161-166]() |

Sources: [src/smda/utility/BatchProcessor.py:15-71](), [src/smda/utility/BatchProcessor.py:161-166]()

### Implementation Diagram: Parallel Pipeline

The following diagram bridges natural language processing steps to the actual code entities in `BatchProcessor.py` and `Disassembler.py`.

**Parallel Disassembly Flow**
```mermaid
graph TD
    CLI["batch_analyze.py"] --> CP["collectInputFiles()"]
    CP --> DP["disassembleParallel()"]
    MB["getMemoryBudget()"] --> PART["_largeWorkerCount()"]
    DP --> MB
    
    subgraph "Pool_Orchestration"
        PART --> S_POOL["Small_Task_Pool<br/>(_runPartitions)"]
        PART --> L_POOL["Large_Task_Pool<br/>(_runPartitions)"]
    end
    
    S_POOL --> W1["_analyzeOneFile()"]
    L_POOL --> W2["_analyzeOneFile()"]
    
    W1 --> D["Disassembler.disassembleFile()"]
    W2 --> D
    
    D --> IDH["computeReportDictIdentityHash()"]
    IDH --> YIELD["Yield_Summary_Result"]
```
Sources: [src/smda/utility/BatchProcessor.py:84-128](), [src/smda/utility/BatchProcessor.py:161-175](), [batch_analyze.py:104-112]()

---

### Worker Execution, Identity Hash Verification, and Wave Loop

Worker execution is initiated via `_analyzeOneFile`, which runs entirely self-contained inside the worker process [src/smda/utility/BatchProcessor.py:84-90]():

1.  **Disassembler Initialization**: A fresh `Disassembler` instance is created per task to avoid shared `id()`-keyed caches or stale state leaks [src/smda/utility/BatchProcessor.py:105-108]().
2.  **Identity Hash Verification**: The resulting `SmdaReport` is serialized to a dictionary via `report.toDict()`, and `computeReportDictIdentityHash` generates a stable identity hash [src/smda/utility/BatchProcessor.py:116-117](). This guarantees determinism across independent verification runs. The `computeReportIdentityHash` function in `src/smda/utility/common.py` is used for this purpose, explicitly excluding volatile fields like `timestamp` and `execution_time` to ensure hash stability across different runs [src/smda/utility/common.py:5-10]().
3.  **Stem Derivation**: `deriveReportStem` creates a path-relative filename stem to avoid collisions between identically named files in different subdirectories [src/smda/utility/BatchProcessor.py:74-77]().
4.  **Wave Loop and BrokenProcessPool Handling**: `_runPartitions` uses a bounded wave loop (`wait` and `FIRST_COMPLETED`) to keep parent process memory bound to worker pool size rather than corpus size [src/smda/utility/BatchProcessor.py:169-175](). Process crashes or exceptions are caught and recorded in the summary dictionary as errors rather than aborting the entire batch run [src/smda/utility/BatchProcessor.py:125-128]().

Sources: [src/smda/utility/BatchProcessor.py:74-128](), [src/smda/utility/BatchProcessor.py:169-175](), [src/smda/utility/common.py:5-10]()

---

### CLI Usage: batch_analyze.py

The `batch_analyze.py` script serves as the command-line entry point to `disassembleParallel`. It provides argument parsing for worker counts, file paths, output directories, timeouts, worker recycling limits (`--max_tasks_per_child`), and resume capabilities (`--resume`) [batch_analyze.py:35-78](). Progress is reported using `tqdm` if available, or a stderr fallback ticker via `_iterateWithProgress` [batch_analyze.py:12-33]().

**Entity Mapping: CLI to Code**
```mermaid
graph LR
    subgraph "CLI_Arguments"
        A1["--workers"] --> W_VAL["workers"]
        A2["--resume"] --> R_VAL["resume"]
        A3["--max_tasks_per_child"] --> M_VAL["max_tasks_per_child"]
        A4["input_paths"] --> IP_VAL["input_paths"]
        A5["--output_path"] --> OP_VAL["output_path"]
        A6["--timeout"] --> T_VAL["timeout"]
    end

    subgraph "batch_analyze.py_Logic"
        IP_VAL --> COLLECTED["collectInputFiles(ARGS.input_paths)"]
        COLLECTED --> DP_CALL["disassembleParallel(...)"]
        W_VAL --> GWC["getDefaultWorkerCount()"]
        DP_CALL -- "workers=ARGS.workers" --> GWC
        DP_CALL -- "output_dir=ARGS.output_path" --> OP_VAL
        DP_CALL -- "timeout=ARGS.timeout" --> T_VAL
        DP_CALL -- "resume=ARGS.resume" --> R_VAL
        DP_CALL -- "max_tasks_per_child=ARGS.max_tasks_per_child" --> M_VAL
        DP_CALL -- "collected=COLLECTED" --> COLLECTED
    end

    subgraph "Output_Processing"
        DP_CALL --> IWP["_iterateWithProgress(RESULTS, TOTAL)"]
        IWP --> SUM["Summary_Dict"]
        SUM --> STATUS["RESULT['status']"]
        SUM --> FAILURES["FAILURES.append(...)"]
    end
```
Sources: [batch_analyze.py:35-78](), [batch_analyze.py:97-112](), [src/smda/utility/BatchProcessor.py:131-151]()

---

### Summary Result Structure

Every execution task processed via `disassembleParallel` returns a summary dictionary containing execution metadata:

| Key | Description | Source |
|:---|:---|:---|
| `status` | Execution status ("ok", "timeout", or "error") | [src/smda/utility/BatchProcessor.py:95-110]() |
| `report_stem` | Derived unique filename stem | [src/smda/utility/BatchProcessor.py:94-94]() |
| `report_hash` | Identity hash from `computeReportDictIdentityHash` | [src/smda/utility/BatchProcessor.py:117-117]() |
| `num_functions` | Count of successfully recovered functions | [src/smda/utility/BatchProcessor.py:111-111]() |
| `execution_time` | Total time taken for file disassembly | [src/smda/utility/BatchProcessor.py:113-113]() |
| `error` | Exception details and traceback upon failure | [src/smda/utility/BatchProcessor.py:125-127]() |

Sources: [src/smda/utility/BatchProcessor.py:91-128](), [src/smda/utility/common.py:11]()

---

# Page: Utility Modules

# Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/Disassembler.py](src/smda/Disassembler.py)
- [src/smda/DisassemblyStatistics.py](src/smda/DisassemblyStatistics.py)
- [src/smda/cil/CilInstructionEscaper.py](src/smda/cil/CilInstructionEscaper.py)
- [src/smda/common/BinaryFormat.py](src/smda/common/BinaryFormat.py)
- [src/smda/py.typed](src/smda/py.typed)
- [src/smda/synthesis/__init__.py](src/smda/synthesis/__init__.py)
- [src/smda/utility/StringExtractor.py](src/smda/utility/StringExtractor.py)
- [src/smda/utility/common.py](src/smda/utility/common.py)
- [src/smda/utility/lief_helper.py](src/smda/utility/lief_helper.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/go_hello_amd64_xored](tests/go_hello_amd64_xored)
- [tests/testCilEscaperVerification.py](tests/testCilEscaperVerification.py)
- [tests/testDisassemblerReuse.py](tests/testDisassemblerReuse.py)
- [tests/testLiefParseOom.py](tests/testLiefParseOom.py)
- [tests/testPartialObjectFormatting.py](tests/testPartialObjectFormatting.py)
- [tests/testPerfBenchmark.py](tests/testPerfBenchmark.py)
- [tests/testStringExtractor.py](tests/testStringExtractor.py)
- [tests/testStringExtractorFixtures.py](tests/testStringExtractorFixtures.py)

</details>



The SMDA utility layer provides cross-cutting functionality used by the binary loaders, disassembly engine, and backends. This includes safe wrappers for native library parsing, string and pointer extraction from memory images, specialized queue structures for function candidate prioritization, disassembly metric aggregation, and disassembler instance lifecycle management.

## Safe Native Library Integration

SMDA relies on `lief` for parsing binary headers across multiple formats (PE, ELF, MachO, DEX). Because `lief` is implemented in C++, crafted or malformed headers can trigger unbounded allocations that raise `std::bad_alloc` (surfacing in Python as `MemoryError`) or native parser validation failures (surfacing as `ValueError`). Without interception, these native exceptions abort the entire Python process.

### OOM and Exception Protection
`safe_lief_parse` wraps calls to `lief.parse` or format-specific parsers to catch both `MemoryError` and `ValueError` [src/smda/utility/lief_helper.py:40-52](). When caught, it returns `None`, allowing SMDA loaders to gracefully degrade and handle the input as unparseable [tests/testLiefParseOom.py:41-52](). Additionally, `lief_name` safely extracts text attributes from `lief` objects while guarding against `UnicodeDecodeError` and non-UTF-8 byte sequences frequently encountered in malformed symbol tables or memory dumps [src/smda/utility/lief_helper.py:24-37]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Raw Binary Buffer"
        "Safe Parsing & Degradation"
    end

    subgraph "Code Entity Space"
        LP["lief.parse"]
        SLP["smda.utility.lief_helper.safe_lief_parse"]
        EX["MemoryError / ValueError"]
        LD["Loaders (e.g. MachoFileLoader)"]

        "Raw Binary Buffer" --> SLP
        SLP --> LP
        LP -.->|"std::bad_alloc / bad header"| EX
        EX -->|"caught and returns None"| SLP
        SLP --> LD
    end

    "Safe Parsing & Degradation" -.-> SLP
```
Title: Safe LIEF Parse and Exception Handling Flow
Sources: [src/smda/utility/lief_helper.py:1-52](), [tests/testLiefParseOom.py:40-85]()

## Common Utilities: Code Areas and Identity Hash

The `common.py` module houses general-purpose algorithms utilized throughout binary loading and performance tracking [src/smda/utility/common.py:1-31]().

### Key Functions
- **`mergeCodeAreas`**: Merges overlapping or adjacent code address intervals `[[start, end], ...]` into a canonical, minimal list of non-overlapping intervals [src/smda/utility/common.py:21-31]().
- **`computeReportIdentityHash` / `computeReportDictIdentityHash`**: Generates a stable SHA-256 content hash of an `SmdaReport` or its dictionary representation, omitting volatile fields like timestamps and execution durations [src/smda/utility/common.py:5-18](). This hash is critical for performance regression testing and result verification [tests/testPerfBenchmark.py:130-153]().

Sources: [src/smda/utility/common.py:1-31](), [tests/testPerfBenchmark.py:130-153]()

## String Extraction and Pointer Chaining

The `StringExtractor` module provides robust memory reading, pointer dereferencing chains, ASCII/Unicode string length detection, and string feature extraction for instructions and functions [src/smda/utility/StringExtractor.py:1-181]().

### Key Functions
- **`read_bytes`**: Reads up to a maximum length (default `0x100`) from an `SmdaReport` buffer given a virtual address, converting virtual addresses via `base_addr` [src/smda/utility/StringExtractor.py:54-71]().
- **`derefs`**: Recursively follows pointer chains up to a depth of 10, validating memory bounds and preventing circular references [src/smda/utility/StringExtractor.py:74-116]().
- **`detect_ascii_len` / `detect_unicode_len`**: Scans buffers using compiled regular expressions (`_ASCII_RE`, `_UNICODE_RE`) to measure valid printable character sequences [src/smda/utility/StringExtractor.py:119-159]().
- **`read_go_string`**: Specifically handles Go strings, which require dereferencing a pointer to a `String` struct (containing pointer and length) and then dereferencing again to the actual string data.
- **`read_sized_string`**: Reads a string of a given length, determining its encoding (ASCII, UTF-8, UTF-16) and performing validation against control characters. This is particularly useful for Rust and Go binaries where string literals are often stored with explicit length prefixes [tests/testStringExtractor.py:150-155]().
- **`extract_strings`**: The main entry point for string extraction, which iterates through a function's instructions and attempts to identify string references based on various heuristics, including direct data references, stack string patterns, and language-specific string formats (Go, Rust).

Sources: [src/smda/utility/StringExtractor.py:1-727](), [tests/testStringExtractor.py:1-165](), [tests/testStringExtractorFixtures.py:1-136]()

## Queue Structures for Function Candidate Management

SMDA employs specialized queues to prioritize function candidates during the recursive disassembly process.

### BracketQueue vs PriorityQueue
- **`BracketQueue`**: Structures candidates into three discrete priority brackets (`0`, `1`, `2`) based on the number of inbound call reference sources (`min(2, len(candidate.call_ref_sources))`). Candidates within each bracket are automatically sorted by their heuristic score. When a candidate receives additional references, `update` shifts it to a higher bracket and re-sorts.
- **`PriorityQueue`**: Implements a standard binary heap via `heapq` wrapping `_HeapItem` elements ordered by negative score and address, supporting lazy updates and deduplication.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Candidate Prioritization"
        "Bracket Shifting"
    end

    subgraph "Code Entity Space"
        BQ["smda.utility.BracketQueue.BracketQueue"]
        ADD["BracketQueue.add"]
        UP["BracketQueue.update"]
        SB["BracketQueue._sort_bracket"]

        BQ -->|"categorizes by ref count"| ADD
        ADD -->|"sorts bracket"| SB
        UP -->|"shifts bracket on new ref"| BQ
    end

    "Candidate Prioritization" -.-> BQ
    "Bracket Shifting" -.-> UP
```
Title: BracketQueue Candidate Management Architecture
Sources: [src/smda/utility/BracketQueue.py:1-67](), [src/smda/utility/PriorityQueue.py:1-58]()

## Disassembly Statistics

The `DisassemblyStatistics` class aggregates metrics across a `DisassemblyResult`, tracking counts for functions, basic blocks, instructions, API calls, function calls, and analysis errors.

### Aggregation and Serialization
- **`__add__` / `__iadd__`**: Supports merging statistics instances across parallel batch analysis tasks.
- **`toDict` / `fromDict`**: Serializes and deserializes metrics for inclusion in `SmdaReport`.

Sources: [src/smda/DisassemblyStatistics.py:1-103]()

## Disassembler Instance Reuse Patterns

The `Disassembler` class manages analysis state and budget enforcement across runs. When reusing a `Disassembler` instance across multiple disassemblies, architecture specifications are validated per run (rejecting mismatched architectures). Furthermore, analysis timeouts evaluate elapsed time against `_timeout`, invoking timeout handling when execution exceeds its allocated budget.

### Disassembler Lifecycle and Architecture Management
The `Disassembler` constructor can optionally take a `backend` argument to explicitly pin the disassembler to a specific architecture (e.g., "intel", "aarch64", "cil", "dalvik") or an `Exporter` instance (e.g., `IdaExporter`) [src/smda/Disassembler.py:71-94]().

- **`initDisassembler(architecture)`**: This method is responsible for initializing or re-initializing the appropriate backend disassembler (e.g., `IntelDisassembler`, `AArch64Disassembler`) based on the requested `architecture` [src/smda/Disassembler.py:108-132]().
    - If a backend was explicitly set during construction (`_explicit_backend` is True) or the requested `architecture` matches the currently active one, no action is taken [src/smda/Disassembler.py:112-113]().
    - If the requested `architecture` is unsupported, the `disassembler` attribute is set to `None`, and `_active_architecture` is cleared to prevent silent mis-disassembly of foreign instruction sets [src/smda/Disassembler.py:125-130]().
- **`_callbackAnalysisTimeout()`**: This internal method checks if the configured `_timeout` has been exceeded since `_start_time`. If so, it logs a warning (only once per timeout event) and returns `True` to signal that analysis should stop [src/smda/Disassembler.py:136-150](). This mechanism ensures that long-running analyses can be gracefully terminated, producing an incomplete but usable report [tests/testDisassemblerReuse.py:38-53]().

```mermaid
graph TD
    subgraph "Disassembler Instance"
        D["Disassembler"]
        ID["initDisassembler"]
        CB["_callbackAnalysisTimeout"]
        DIS["disassembler"]
        ARCH["_active_architecture"]
        EXP["_explicit_backend"]
        TO["_timeout"]
        ST["_start_time"]
    end

    subgraph "Backend Disassemblers"
        INT["IntelDisassembler"]
        AARCH["AArch64Disassembler"]
        ARM["ArmDisassembler"]
        CIL["CilDisassembler"]
        DAL["DalvikDisassembler"]
        IDA["IdaExporter"]
    end

    D -- "constructor" --> EXP
    D -- "constructor" --> ARCH
    D -- "constructor" --> DIS

    ID -- "requested architecture" --> ARCH
    ID -- "creates/replaces" --> DIS
    ID -- "updates" --> ARCH

    D -- "configures" --> TO
    D -- "sets" --> ST

    CB -- "checks" --> TO
    CB -- "checks" --> ST
    CB -- "returns True if expired" --> D

    DIS -- "is one of" --> INT
    DIS -- "is one of" --> AARCH
    DIS -- "is one of" --> ARM
    DIS -- "is one of" --> CIL
    DIS -- "is one of" --> DAL
    DIS -- "is one of" --> IDA

    D -- "disassembleBuffer" --> ID
    D -- "disassembleBuffer" --> CB
```
Title: Disassembler Lifecycle, Architecture Routing, and Timeout Management
Sources: [src/smda/Disassembler.py:71-150](), [tests/testDisassemblerReuse.py:12-25](), [tests/testDisassemblerReuse.py:38-73]()

---

# Page: Testing, Fuzzing, and Performance

# Testing, Fuzzing, and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/perf_benchmark.yml](.github/workflows/perf_benchmark.yml)
- [.github/workflows/profile.yml](.github/workflows/profile.yml)

</details>



SMDA maintains a comprehensive quality assurance infrastructure designed to ensure disassembly correctness, prevent regressions in performance, and proactively discover edge-case crashes through fuzzing. The infrastructure is integrated into the CI/CD pipeline, gating pull requests based on both functional correctness and performance stability.

### QA Infrastructure Overview

The QA system bridges the gap between static unit tests and dynamic analysis of real-world malware samples across multiple CI workflows (`ci.yml`, `perf_benchmark.yml`, and `fuzzing.yml`).

High-Level QA Architecture
```mermaid
graph TD
    subgraph "Quality Assurance Infrastructure"
        TEST["pytest"]
        FUZZ["atheris / libFuzzer"]
        PERF["run_perf_check.py"]
    end

    subgraph "CI Workflow Files"
        CI_TEST[".github/workflows/ci.yml"]
        CI_PERF[".github/workflows/perf_benchmark.yml"]
        CI_FUZZ[".github/workflows/fuzzing.yml"]
    end

    TEST --> CI_TEST
    FUZZ --> CI_FUZZ
    PERF --> CI_PERF

    subgraph "Data Sources and Fixtures"
        FIX["EncryptedFixtures"]
        CORP["FuzzCorpus"]
        MALP["MalpediaSamples"]
    end

    FIX --> TEST
    CORP --> FUZZ
    MALP --> PERF
```
Sources: [.github/workflows/ci.yml:1-195](), [.github/workflows/perf_benchmark.yml:1-156](), [.github/workflows/fuzzing.yml:1-185]()

---

### Test Suite

The SMDA test suite is built on `pytest` and organized to handle both lightweight unit tests and heavy integration tests using a real-world fixture corpus. To comply with security policies and avoid hosting plaintext malware, fixtures are stored as XOR-encrypted blobs (`tests/*_xored`). Tests are categorized by markers, such as `slow` for integration tests that process full binary fixtures.

Key integration tests validate the entire disassembly pipeline from buffer loading to CFG recovery across various architecture modules. Correctness is continuously validated via `.github/workflows/ci.yml` across multiple operating systems and Python versions. The `tests/testFuzzRegressions.py` module also plays a crucial role by smoke-testing fuzz target bodies and replaying pinned crash reproducers, ensuring that API changes do not silently break fuzzing capabilities [tests/testFuzzRegressions.py:1-13]().

For details, see [Test Suite](#10.1).

Sources: [.github/workflows/ci.yml:68-172](), [tests/fuzz_regressions/README.md:1-20](), [tests/testFuzzRegressions.py:1-13]()

---

### Fuzzing Infrastructure

SMDA employs an automated fuzzing framework using `atheris` and libFuzzer (`fuzzing.yml`) to identify crashes, hangs, and memory exhaustion issues across loaders and architecture backends. Fuzzing entry points execute target bodies defined in `fuzzing/targets.py` for loaders, formats, disassembler buffers, reports, and synthesis modules [fuzzing/README.md:22-31]().

Seeds are initialized via `fuzzing/generate_seeds.py` from committed test fixtures and magic bytes [fuzzing/generate_seeds.py:1-140](). The `fuzzing/smda.dict` file provides libFuzzer with a dictionary of common binary format elements like magic numbers and section names to guide mutations [fuzzing/smda.dict:1-79](). Crash artifacts are reduced using `fuzzing/minimize.py` and `fuzzing/prune_corpus.py` to keep the corpus manageable and ensure efficient regression testing [fuzzing/minimize.py:1-81](), [fuzzing/prune_corpus.py:1-54](). Found crashes are triaged and moved into regression directories (`tests/fuzz_regressions/`) to serve as permanent regression tests [tests/fuzz_regressions/README.md:1-20]().

For details, see [Fuzzing Infrastructure](#10.2).

Sources: [.github/workflows/fuzzing.yml:1-185](), [fuzzing/generate_seeds.py:1-140](), [fuzzing/targets.py:1-254](), [fuzzing/prune_corpus.py:1-54](), [fuzzing/README.md:1-86](), [fuzzing/smda.dict:1-79](), [tests/fuzz_regressions/README.md:1-20]()

---

### Performance Benchmarking and Profiling

Performance is a core design goal for SMDA, particularly for large-scale batch processing. The project uses a multi-tiered approach to monitor and optimize execution time and memory usage. The CI performance gate (`perf_benchmark.yml`) runs counterbalanced benchmarking scripts (`run_perf_check.py`, `compare_perf.py`) to compare base and pull request code against standard fixtures and the Malpedia corpus [.github/workflows/perf_benchmark.yml:1-156]().

On-demand profiling workflows (`profile.yml`) leverage specialized profiling scripts (`profiling/profile_smda.py`) with `cProfile`, `memray`, and `py-spy` for deep CPU and memory analysis [.github/workflows/profile.yml:1-149](). These workflows are triggered manually or by specific PR labels, generating detailed artifacts like flamegraphs.

For details, see [Performance Benchmarking and Profiling](#10.3).

QA Code Entity Map
```mermaid
graph LR
    subgraph "Code Entity Space"
        PYTEST["pytest"]
        ATHERIS["atheris"]
        MEMRAY["memray"]
        PYSPY["py_spy"]
    end

    subgraph "SMDA Tooling Modules"
        PROF_SMDA["profiling.profile_smda"]
        RUN_PERF_CHECK["scripts.run_perf_check.py"]
        COMPARE_PERF["scripts.compare_perf.py"]
        HARNESS["fuzzing.harness.py"]
    end

    PYTEST --- RUN_PERF_CHECK
    ATHERIS --- HARNESS
    MEMRAY --- PROF_SMDA
    PYSPY --- PROF_SMDA
    RUN_PERF_CHECK --- COMPARE_PERF
```
Sources: [.github/workflows/perf_benchmark.yml:1-156](), [.github/workflows/profile.yml:1-149]()

---

### Sibling-Pair Checks

To maintain consistency across similar components (such as different file loaders or instruction escapers), the CI includes an advisory `sibling_check.py` script. This script warns developers if they modify one member of a defined sibling group without applying similar logic to its counterparts across backend and utility modules [.github/workflows/ci.yml:104-109]().

Sources: [.github/workflows/ci.yml:104-109]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/release.yml](.github/release.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/perf_benchmark.yml](.github/workflows/perf_benchmark.yml)
- [.github/workflows/profile.yml](.github/workflows/profile.yml)
- [.github/workflows/publish-release.yml](.github/workflows/publish-release.yml)
- [.github/workflows/scripts/release_guard.py](.github/workflows/scripts/release_guard.py)
- [.github/workflows/scripts/sibling_check.py](.github/workflows/scripts/sibling_check.py)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/semantic-pr-title.yml](.github/workflows/semantic-pr-title.yml)
- [RELEASING.md](RELEASING.md)
- [SECURITY.md](SECURITY.md)
- [src/smda/aarch64/__init__.py](src/smda/aarch64/__init__.py)
- [tests/aarch64_macho_corpus/malpedia/osx.amodaltea_2fbd34eed9db.xored](tests/aarch64_macho_corpus/malpedia/osx.amodaltea_2fbd34eed9db.xored)
- [tests/aarch64_macho_corpus/malpedia/osx.frostyferret_ef27a525ec0b.xored](tests/aarch64_macho_corpus/malpedia/osx.frostyferret_ef27a525ec0b.xored)
- [tests/aarch64_macho_corpus/malpedia/osx.gimmick_e0e9d940be95.xored](tests/aarch64_macho_corpus/malpedia/osx.gimmick_e0e9d940be95.xored)
- [tests/aarch64_macho_corpus/malpedia/osx.hloader_a03d13c9825e.xored](tests/aarch64_macho_corpus/malpedia/osx.hloader_a03d13c9825e.xored)
- [tests/aarch64_macho_corpus/malpedia/osx.interception_94a669041ef5.xored](tests/aarch64_macho_corpus/malpedia/osx.interception_94a669041ef5.xored)
- [tests/aarch64_macho_corpus/malpedia/osx.poseidonstealer_a494eb0be9d1.xored](tests/aarch64_macho_corpus/malpedia/osx.poseidonstealer_a494eb0be9d1.xored)
- [tests/aarch64_macho_corpus/objective-see/BlueNoroff_469fd8a280e8.xored](tests/aarch64_macho_corpus/objective-see/BlueNoroff_469fd8a280e8.xored)
- [tests/aarch64_macho_corpus/objective-see/JokerSpy_6d3eff4e029d.xored](tests/aarch64_macho_corpus/objective-see/JokerSpy_6d3eff4e029d.xored)
- [tests/aarch64_macho_corpus/objective-see/Kitty_33f0387ea327.xored](tests/aarch64_macho_corpus/objective-see/Kitty_33f0387ea327.xored)
- [tests/mirai_arm_xored](tests/mirai_arm_xored)
- [tests/mirai_i386_xored](tests/mirai_i386_xored)
- [tests/mirai_m68k_xored](tests/mirai_m68k_xored)
- [tests/mirai_mips_xored](tests/mirai_mips_xored)
- [tests/mirai_mipsel_xored](tests/mirai_mipsel_xored)
- [tests/mirai_nios2_xored](tests/mirai_nios2_xored)
- [tests/mirai_openrisc_xored](tests/mirai_openrisc_xored)
- [tests/mirai_ppc_xored](tests/mirai_ppc_xored)
- [tests/mirai_sh4_xored](tests/mirai_sh4_xored)
- [tests/mirai_sparc_xored](tests/mirai_sparc_xored)
- [tests/mirai_x64_xored](tests/mirai_x64_xored)
- [tests/msvc_smda384_corpus/README.md](tests/msvc_smda384_corpus/README.md)
- [tests/msvc_smda384_corpus/manifest.json](tests/msvc_smda384_corpus/manifest.json)
- [tests/msvc_smda384_corpus/msvc_smda384_arm64_O2_pdb_xored](tests/msvc_smda384_corpus/msvc_smda384_arm64_O2_pdb_xored)
- [tests/msvc_smda384_corpus/msvc_smda384_arm64_O2_xored](tests/msvc_smda384_corpus/msvc_smda384_arm64_O2_xored)
- [tests/msvc_smda384_corpus/msvc_smda384_x64_O2_pdb_xored](tests/msvc_smda384_corpus/msvc_smda384_x64_O2_pdb_xored)
- [tests/msvc_smda384_corpus/msvc_smda384_x64_O2_xored](tests/msvc_smda384_corpus/msvc_smda384_x64_O2_xored)
- [tests/msvc_smda384_corpus/msvc_smda384_x86_O2_pdb_xored](tests/msvc_smda384_corpus/msvc_smda384_x86_O2_pdb_xored)
- [tests/msvc_smda384_corpus/msvc_smda384_x86_O2_xored](tests/msvc_smda384_corpus/msvc_smda384_x86_O2_xored)
- [tests/msvc_smda384_corpus/src/cases.c](tests/msvc_smda384_corpus/src/cases.c)
- [tests/msvc_smda384_corpus/src/helpers.c](tests/msvc_smda384_corpus/src/helpers.c)
- [tests/msvc_smda384_corpus/src/repro.h](tests/msvc_smda384_corpus/src/repro.h)
- [tests/testReleaseGuard.py](tests/testReleaseGuard.py)

</details>



The SMDA test suite ensures disassembly correctness, architectural parity across backends, and robustness against malformed or obfuscated binaries. It combines unit tests for isolated classes, integration tests using real-world memory dumps and binaries, automated corpus regression sweeps, and continuous integration guardrails.

## Test Organization and Infrastructure

SMDA uses `pytest` as its primary test runner, configured via `pyproject.toml` with `pythonpath = ["src"]` and `testpaths = ["tests"]`. The test suite distinguishes between fast unit tests and long-running regression suites using a `@pytest.mark.slow` decorator [tests/testAArch64MachoCorpus.py:25]().

### XOR-Encrypted Fixture Pattern
To prevent antivirus interference during development and CI while avoiding raw malware storage in the repository, test fixtures (such as Asprox and Cutwail) are stored in an XOR-encrypted format using the byte-wise transformation `byte ^ (index % 256)` [tests/testAArch64MachoCorpus.py:56-57](). Tests decrypt these binaries in memory before passing them to loaders or disassemblers.

### Package Metadata and Packaging Guards
Additional test modules like `tests/testPackageMetadata.py` guard against silent regressions in version synchronization and endianness:
- `TestPackageMetadata` asserts that `smda.__version__` matches `SmdaConfig.VERSION`, that release versions follow three-part semantic versioning, and that `CHANGELOG.md` documents the active release [tests/testPackageMetadata.py:27-71]().
- `TestStructEndianness` statically scans source files to ensure all `struct` pack/unpack operations explicitly declare little-endian ordering (`<`) to guarantee cross-platform correctness [tests/testPackageMetadata.py:100-118]().

| Test Category | Primary Focus | Key Files |
|:---|:---|:---|
| **Unit Tests** | Validates individual core components like `FunctionAnalysisState` and edge book-keeping. | `tests/testFunctionAnalysisState.py`, `tests/testCilExceptionHandling.py` |
| **Integration Tests** | End-to-end disassembly runs on memory dumps and structured PE/ELF binaries. | `tests/testIntegration.py` |
| **Arch-Specific Tests** | Instruction classification, prologue scoring, jump tables, and .NET exception handling. | `tests/testIntelDisassembler.py`, `tests/testCilExceptionHandling.py` |
| **Corpus Regression** | Automated validation against Mach-O, Go, and multi-arch Mirai binary collections. | `tests/testAArch64MachoCorpus.py`, `tests/go_corpus/` |

Sources: [tests/testAArch64MachoCorpus.py:25](), [tests/testAArch64MachoCorpus.py:56-57](), [tests/testPackageMetadata.py:27-118]()

---

## Key Integration Tests

The integration suite exercises the complete analysis pipeline through `Disassembler` [src/smda/Disassembler.py](), coordinating `FileLoader` [src/smda/utility/FileLoader.py](), architecture backends, and label resolvers.

### `SmdaIntegrationTestSuite`
The integration suite [tests/testIntegration.py:23-157]() verifies end-to-end report generation across multiple formats:
*   **Asprox Memory Dump:** Validates function coverage, API reference aggregation, and string extractions [tests/testIntegration.py:65-112](). The Asprox binary is XOR-encrypted and decrypted in `setUpClass` [tests/testIntegration.py:31-40]().
*   **Cutwail PE File:** Validates `FileLoader` virtual mapping, OEP detection, and report marshalling/unmarshalling via `SmdaReport.fromDict()` [tests/testIntegration.py:73-77](), [tests/testIntegration.py:122-130](). The Cutwail binary is also XOR-encrypted and decrypted in `setUpClass` [tests/testIntegration.py:42-48]().
*   **Unmapped Buffer Parity:** Ensures `disassembleUnmappedBuffer` yields identical string offsets and reference structures to `disassembleFile` by resolving virtual addresses properly [tests/testIntegration.py:132-157]().

### Disassembly Validation Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T_INT["SmdaIntegrationTestSuite"]
        T_FIXTURE["XORedBinaryFixture"]
    end

    subgraph "CodeEntitySpace"
        D_ORCH["Disassembler.disassembleBuffer()"]
        B_INFO["BinaryInfo"]
        R_DIS["RecursiveDisassembler"]
        F_STATE["FunctionAnalysisState"]
        D_RES["DisassemblyResult"]
    end

    T_INT -- "1. Decrypts buffer" --> D_ORCH
    T_FIXTURE -- "2. Supplies bytes" --> T_INT
    D_ORCH -- "3. Initializes" --> B_INFO
    B_INFO -- "4. Disassembles via" --> R_DIS
    R_DIS -- "5. Tracks blocks/edges" --> F_STATE
    R_DIS -- "6. Aggregates report" --> D_RES
    D_RES -- "7. Asserts metrics & refs" --> T_INT
```
Title: "Disassembly Validation Data Flow"
Sources: [tests/testIntegration.py:23-157](), [tests/testIntegration.py:31-40](), [tests/testIntegration.py:42-48](), [src/smda/Disassembler.py](), [src/smda/utility/FileLoader.py]()

---

## Architecture-Specific and Correctness Testing

### Intel (x86/x64) and AArch64 Validation
- **Intel Backend (`tests/testIntelDisassembler.py`):** Exercises prologue scoring, alignment cuts, hotpatch patterns, and API resolver caching.
- **AArch64 Mach-O Corpus (`tests/testAArch64MachoCorpus.py`):** Validates pointer authentication (PAC) and branch target identification (BTI) prologue recognition, along with loader integration for Mach-O fat and thin binaries [tests/testAArch64MachoCorpus.py:18-22](), [tests/testAArch64MachoCorpus.py:157-168](). The `_count_code_words` helper function is used to count specific instruction patterns like PAC/BTI prologues [tests/testAArch64MachoCorpus.py:60-71]().

### CIL (.NET) Exception Handling Tests
`tests/testCilExceptionHandling.py` tests complex control flow edge cases in .NET assemblies, specifically addressing reachability and block demarcation around `try/catch/filter` blocks:
*   Verifies that unconditional branch instructions emit no spurious fall-through edges while keeping exception handler entry points correctly seeded as jump targets [tests/testCilExceptionHandling.py:115-132]().
*   Ensures that instructions terminating control flow terminate blocks correctly without duplicating instructions across fall-through paths [tests/testCilExceptionHandling.py:140-165]().

### FunctionAnalysisState Subclassing
The `FunctionAnalysisState` class [src/smda/common/FunctionAnalysisState.py:15-59]() provides a common base for architecture-specific analysis states. Subclasses like `DalvikFunctionAnalysisState` [src/smda/dalvik/DalvikFunctionAnalysisState.py:29-61]() and `CilFunctionAnalysisState` [src/smda/cil/FunctionAnalysisState.py:9-44]() inherit and extend this base, primarily by defining architecture-specific `CALL_MNEMONICS` and `END_MNEMONICS` sets [src/smda/intel/FunctionAnalysisState.py:16-17](), [src/smda/dalvik/DalvikFunctionAnalysisState.py:6-25](), [src/smda/cil/FunctionAnalysisState.py:5-6](). Tests in `tests/testFunctionAnalysisState.py` verify the correct behavior of `addCodeRef`, `removeCodeRef`, and `code_refs` property for these subclasses, ensuring proper management of control flow edges [tests/testFunctionAnalysisState.py:22-155]().

Sources: [tests/testAArch64MachoCorpus.py:18-22](), [tests/testAArch64MachoCorpus.py:60-71](), [tests/testAArch64MachoCorpus.py:157-168](), [tests/testCilExceptionHandling.py:115-165](), [src/smda/common/FunctionAnalysisState.py:15-59](), [src/smda/dalvik/DalvikFunctionAnalysisState.py:29-61](), [src/smda/cil/FunctionAnalysisState.py:9-44](), [src/smda/intel/FunctionAnalysisState.py:16-17](), [src/smda/dalvik/DalvikFunctionAnalysisState.py:6-25](), [src/smda/cil/FunctionAnalysisState.py:5-6](), [tests/testFunctionAnalysisState.py:22-155]()

---

## Corpus Suites

SMDA relies on extensive corpus datasets to catch regressions across compilers, toolchains, and architectures:

1.  **AArch64 Mach-O Corpus (`tests/aarch64_macho_corpus/`):** Contains 12 XOR-encrypted samples sourced from Malpedia and Objective-See. The test suite verifies SHA256 consistency, architectural metadata, and minimum function thresholds [tests/testAArch64MachoCorpus.py:118-155](). The `manifest.json` [tests/aarch64_macho_corpus/manifest.json]() defines the fixtures, their expected properties, and provenance.
2.  **Go Corpus Matrix (`tests/go_corpus/`):** Tests Go binaries compiled across versions 1.2 to 1.20, ensuring robust `pclntab` parsing, symbol resolution, and stack string reconstruction.
3.  **Mirai Multi-Architecture Corpus (`tests/mirai_*_xored`):** Includes XOR-encrypted binaries spanning multiple non-Intel architectures (e.g., MIPS, PowerPC, SPARC, ARM, Renesas SH4, Altera Nios II, OpenRISC) to validate cross-architecture disassembler stability [tests/mirai_mipsel_xored](), [tests/mirai_ppc_xored](), [tests/mirai_sparc_xored](), [tests/mirai_sh4_xored](), [tests/mirai_nios2_xored](), [tests/mirai_openrisc_xored](), [tests/mirai_x64_xored]().
4.  **MSVC SMDA384 Corpus (`tests/msvc_smda384_corpus/`):** This corpus contains XOR-encrypted binaries compiled with MSVC, specifically targeting the `smda384` hash function. It includes variants for x86, x64, and ARM64 architectures, with and without PDB information, and compiled with optimization level O2 [tests/msvc_smda384_corpus/msvc_smda384_x86_O2_xored](), [tests/msvc_smda384_corpus/msvc_smda384_x64_O2_xored](), [tests/msvc_smda384_corpus/msvc_smda384_arm64_O2_xored](), [tests/msvc_smda384_corpus/msvc_smda384_x86_O2_pdb_xored](), [tests/msvc_smda384_corpus/msvc_smda384_x64_O2_pdb_xored](), [tests/msvc_smda384_corpus/msvc_smda384_arm64_O2_pdb_xored](). The `manifest.json` [tests/msvc_smda384_corpus/manifest.json]() details the provenance and expected properties of these fixtures. The corpus is designed to test the correctness of disassembly and function recovery for MSVC-compiled binaries, particularly focusing on the `smda384` hash function's implementation across different architectures and compilation settings. The source code for the cases is available in `tests/msvc_smda384_corpus/src/cases.c` and `tests/msvc_smda384_corpus/src/helpers.c`.

### Corpus Ingestion and Verification Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CORPUS["MultiArchMiraiAndMachOCorpus"]
        MSVC_CORPUS["MSVC_SMDA384_Corpus"]
        MANIFEST["manifest.json"]
    end

    subgraph "CodeEntitySpace"
        XOR_FUNC["_xor_fixture()"]
        MEM_LOADER["MemoryFileLoader"]
        MACHO_LOADER["MachoFileLoader"]
        DISASM["Disassembler.disassembleUnmappedBuffer()"]
        SMDA_REPORT["SmdaReport"]
    end

    MANIFEST -- "1. Defines fixtures" --> CORPUS
    MANIFEST -- "1. Defines fixtures" --> MSVC_CORPUS
    CORPUS -- "2. Reads encrypted bytes" --> XOR_FUNC
    MSVC_CORPUS -- "2. Reads encrypted bytes" --> XOR_FUNC
    XOR_FUNC -- "3. Decrypts in memory" --> MEM_LOADER
    MEM_LOADER -- "4. Provides raw bytes" --> MACHO_LOADER
    MACHO_LOADER -- "5. Extracts architecture info" --> DISASM
    DISASM -- "6. Returns SmdaReport" --> SMDA_REPORT
    SMDA_REPORT -- "7. Verified against manifest" --> CORPUS
    SMDA_REPORT -- "7. Verified against manifest" --> MSVC_CORPUS
```
Title: "Corpus Ingestion and Verification Flow"
Sources: [tests/testAArch64MachoCorpus.py:29-116](), [tests/aarch64_macho_corpus/manifest.json:1-30](), [tests/testAArch64MachoCorpus.py:118-155](), [tests/mirai_mipsel_xored](), [tests/mirai_ppc_xored](), [tests/mirai_sparc_xored](), [tests/mirai_sh4_xored](), [tests/mirai_nios2_xored](), [tests/mirai_openrisc_xored](), [tests/mirai_x64_xored](), [tests/msvc_smda384_corpus/msvc_smda384_x86_O2_xored](), [tests/msvc_smda384_corpus/msvc_smda384_x64_O2_xored](), [tests/msvc_smda384_corpus/msvc_smda384_arm64_O2_xored](), [tests/msvc_smda384_corpus/msvc_smda384_x86_O2_pdb_xored](), [tests/msvc_smda384_corpus/msvc_smda384_x64_O2_pdb_xored](), [tests/msvc_smda384_corpus/msvc_smda384_arm64_O2_pdb_xored](), [tests/msvc_smda384_corpus/manifest.json](), [tests/msvc_smda384_corpus/src/cases.c](), [tests/msvc_smda384_corpus/src/helpers.c]()

---

## Continuous Integration Workflows and Release Guard

SMDA maintains a comprehensive set of GitHub Actions workflows in `.github/workflows/` and auxiliary verification scripts to ensure rigorous automated quality gates:

- **Code Quality & Linting (`ci.yml`):** Runs `ruff` for linting and formatting, `ty` for static type checking across source directories, and executes `pytest` across matrixes of Python versions (`3.11`, `3.12`, `3.13`, `3.14`) and operating systems [.github/workflows/ci.yml:111-129](). It also measures test coverage via `pytest-cov` and enforces differential code coverage gates [.github/workflows/ci.yml:156-195](). The `changes` job [.github/workflows/ci.yml:25-67]() classifies changed files to optimize CI runs, skipping linting or testing if only documentation or packaging files are modified.
- **Sibling-Pair Check (`sibling_check.py`):** Automatically warns when a PR modifies only one file within a known sibling group (such as PE, ELF, and Mach-O file loaders or instruction escapers) [.github/workflows/scripts/sibling_check.py:22-60](). This check is part of the `lint` job in `ci.yml` [.github/workflows/ci.yml:104-109]().
- **Performance & Correctness Benchmarks (`perf_benchmark.yml`):** Runs a two-stage gating pipeline. The first stage (`fixture_gate`) performs counterbalanced benchmark passes comparing PR code against the base branch using `.github/workflows/scripts/run_perf_check.py` and `.github/workflows/scripts/compare_perf.py` [.github/workflows/perf_benchmark.yml:77-131](). If the Malpedia zip password secret is available, the second stage executes heavier Malpedia sample benchmarking [.github/workflows/perf_benchmark.yml:156-299](). The `changes` job [.github/workflows/perf_benchmark.yml:39-76]() determines if the Malpedia benchmark needs to run based on changed paths.
- **Semantic PR Titles (`semantic-pr-title.yml`):** Enforces Conventional Commits naming standards with strict component scopes [.github/workflows/semantic-pr-title.yml:28-61](). This workflow uses `pull_request_target` to read PR titles from forks safely [.github/workflows/semantic-pr-title.yml:3-6]().
- **Changelog Validation (`changelog.yml`):** Asserts that any PR touching shipped source files (`src/smda/`) also updates `CHANGELOG.md` unless explicitly exempted by a `no-changelog` label or dependency-bot origin [.github/workflows/changelog.yml:23-64]().
- **Release Guard (`testReleaseGuard.py` & `release_guard.py`):** Validates release tagging hygiene, cross-checks declared package versions against tag identifiers, and extracts release notes sections directly from `CHANGELOG.md` immediately prior to publishing release artifacts [tests/testReleaseGuard.py:1-151](), [.github/workflows/scripts/release_guard.py:1-72](). This is integrated into the `publish-release.yml` workflow [tests/testReleaseGuard.py:1-151](), [.github/workflows/scripts/release_guard.py:1-72](), [.github/workflows/publish-release.yml:66-72](). The `publish-release.yml` workflow also includes checks to ensure the tag is on the `master` branch and that CI passed on the associated commit [.github/workflows/publish-release.yml:73-101](). It also verifies that the milestone for the tag is finished [.github/workflows/publish-release.yml:102-118]().
- **On-Demand Profiling (`profile.yml`):** Allows manual or label-triggered CPU/memory profiling of SMDA disassembly on Linux, supporting `py-spy` and `memray` for native C frame analysis. It generates artifacts like flamegraphs and `.prof` files [.github/workflows/profile.yml:1-149]().
- **Security Audits (`security.yml`):** Runs weekly dependency audits using `pip-audit` and workflow audits using `zizmor` to catch CVEs and potential security misconfigurations. These audits also run on push and pull requests, with a softer failure mode for non-cron triggers [.github/workflows/security.yml:1-150]().

Sources: [.github/workflows/ci.yml:111-129](), [.github/workflows/ci.yml:156-195](), [.github/workflows/ci.yml:25-67](), [.github/workflows/scripts/sibling_check.py:22-60](), [.github/workflows/ci.yml:104-109](), [.github/workflows/perf_benchmark.yml:77-131](), [.github/workflows/perf_benchmark.yml:156-299](), [.github/workflows/perf_benchmark.yml:39-76](), [.github/workflows/semantic-pr-title.yml:28-61](), [.github/workflows/semantic-pr-title.yml:3-6](), [.github/workflows/changelog.yml:23-64](), [tests/testReleaseGuard.py:1-151](), [.github/workflows/scripts/release_guard.py:1-72](), [.github/workflows/publish-release.yml:66-72](), [.github/workflows/publish-release.yml:73-101](), [.github/workflows/publish-release.yml:102-118](), [.github/workflows/profile.yml:1-149](), [.github/workflows/security.yml:1-150]()

---

# Page: Fuzzing Infrastructure

# Fuzzing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/fuzzing.yml](.github/workflows/fuzzing.yml)
- [fuzzing/README.md](fuzzing/README.md)
- [fuzzing/corpus_coverage.py](fuzzing/corpus_coverage.py)
- [fuzzing/fuzz_buffer.py](fuzzing/fuzz_buffer.py)
- [fuzzing/fuzz_disassembler.py](fuzzing/fuzz_disassembler.py)
- [fuzzing/fuzz_formats.py](fuzzing/fuzz_formats.py)
- [fuzzing/fuzz_loaders.py](fuzzing/fuzz_loaders.py)
- [fuzzing/fuzz_report.py](fuzzing/fuzz_report.py)
- [fuzzing/generate_seeds.py](fuzzing/generate_seeds.py)
- [fuzzing/harness.py](fuzzing/harness.py)
- [fuzzing/minimize.py](fuzzing/minimize.py)
- [fuzzing/prune_corpus.py](fuzzing/prune_corpus.py)
- [fuzzing/replay.py](fuzzing/replay.py)
- [fuzzing/smda.dict](fuzzing/smda.dict)
- [fuzzing/targets.py](fuzzing/targets.py)
- [src/smda/common/instruction_set_probe.py](src/smda/common/instruction_set_probe.py)
- [tests/fuzz_regressions/README.md](tests/fuzz_regressions/README.md)
- [tests/testFuzzCorpusCoverage.py](tests/testFuzzCorpusCoverage.py)
- [tests/testFuzzRegressions.py](tests/testFuzzRegressions.py)
- [tests/testUnrecognizedInput.py](tests/testUnrecognizedInput.py)
- [tests/testUnsupportedInstructionSetProbe.py](tests/testUnsupportedInstructionSetProbe.py)
- [tests/test_fuzz_label_providers.py](tests/test_fuzz_label_providers.py)
- [tests/test_fuzz_loaders.py](tests/test_fuzz_loaders.py)
- [tests/test_fuzz_rust_demangler.py](tests/test_fuzz_rust_demangler.py)
- [tests/test_property_invariants.py](tests/test_property_invariants.py)

</details>



This page documents SMDA's fuzzing infrastructure, covering the `atheris` / `libFuzzer` setup, defined fuzzing targets in `fuzzing/targets.py`, harness plumbing, corpus generation, dictionaries, local reproduction/minimization tools, regression pinning, and property-based testing workflows using Hypothesis.

Sources: [fuzzing/README.md:1-21](), [tests/testFuzzRegressions.py:1-13]()

---

## 1. Atheris and LibFuzzer Setup

SMDA uses **atheris** (Google's coverage-guided fuzzer for Python wrapping `libFuzzer`) to fuzz untrusted parser and disassembly surfaces. Because `atheris` ships binary wheels exclusively for Linux `x86_64`, fuzzing runs natively on Linux CI environments (`ubuntu-latest`) via [.github/workflows/fuzzing.yml](), while local reproduction tooling works across platforms without requiring `atheris`.

The integration consists of:
- **Harness Plumbing:** `fuzzing/harness.py` initializes `atheris` and sets up the execution loop [fuzzing/harness.py:1-31]().
- **Entry Points:** Individual scripts (`fuzzing/fuzz_loaders.py`, `fuzzing/fuzz_disassembler.py`, etc.) invoke the harness for each target.
- **Oracles & Exception Filtering:** Defined in `fuzzing/targets.py` to distinguish expected malformed-input exceptions from actual programming defects [fuzzing/targets.py:33-51]().

**Fuzzing Architecture and Code Execution Mapping**
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        Harness["fuzzing/harness.py:run"]
        TargetBody["fuzzing/targets.py:TARGETS"]
        LoaderTarget["fuzzing/fuzz_loaders.py"]
        DisasmTarget["fuzzing/fuzz_disassembler.py"]
        FormatTarget["fuzzing/fuzz_formats.py"]
        BufferTarget["fuzzing/fuzz_buffer.py"]
        ReportTarget["fuzzing/fuzz_report.py"]
        SynthesisTarget["fuzzing/fuzz_synthesis.py"]
    end

    subgraph ExternalEngine["External Tooling"]
        AtherisEngine["atheris / libFuzzer Engine"]
        CIWorkflow["GitHub Actions (.github/workflows/fuzzing.yml)"]
    end

    CIWorkflow -->|Executes| LoaderTarget
    CIWorkflow -->|Executes| DisasmTarget
    CIWorkflow -->|Executes| FormatTarget
    CIWorkflow -->|Executes| BufferTarget
    CIWorkflow -->|Executes| ReportTarget
    CIWorkflow -->|Executes| SynthesisTarget
    LoaderTarget --> Harness
    DisasmTarget --> Harness
    FormatTarget --> Harness
    BufferTarget --> Harness
    ReportTarget --> Harness
    SynthesisTarget --> Harness
    AtherisEngine -->|Bytes Input| Harness
    Harness -->|Dispatches Payload| TargetBody
```
Sources: [fuzzing/README.md:3-21](), [.github/workflows/fuzzing.yml:1-40](), [fuzzing/harness.py:1-31](), [fuzzing/targets.py:33-50]()

---

## 2. Fuzz Targets and Harness Implementation

SMDA defines fuzzing targets within `fuzzing/targets.py`, exposed through individual target runners. Certain targets consume leading selector bytes to index into specific architectures, formats, or code paths.

| Target Name | Script Entry Point | Surface Under Test | Selector Bytes | Description |
| :--- | :--- | :--- | :--- | :--- |
| `loaders` | `fuzzing/fuzz_loaders.py` | `MemoryFileLoader` and accessors | None | Tests generic dispatch, section mapping, and file header validation [fuzzing/README.md:27]() |
| `formats` | `fuzzing/fuzz_formats.py` | PE, ELF, Mach-O, DEX Loaders | 1 byte | Bypasses `isCompatible()` to force-feed payloads into format-specific parsers [fuzzing/README.md:28](), [fuzzing/targets.py:136-159]() |
| `disassembler` | `fuzzing/fuzz_disassembler.py` | `Disassembler.disassembleUnmappedBuffer()` | None | Exercises the complete recursive disassembly pipeline [fuzzing/README.md:29](), [fuzzing/targets.py:161-170]() |
| `buffer` | `fuzzing/fuzz_buffer.py` | `Disassembler.disassembleBuffer()` | 4 bytes | Directly exercises backend disassemblers with explicit architecture/bitness settings [fuzzing/README.md:30](), [fuzzing/targets.py:172-184]() |
| `report` | `fuzzing/fuzz_report.py` | `SmdaReport.fromDict()` | None | Fuzzes JSON deserialization, round-trip validation, and structure restoration [fuzzing/README.md:31]() |
| `synthesis` | `fuzzing/fuzz_synthesis.py` | `synthesizeBinary()` | 1 byte | Asserts that synthesized binaries successfully re-parse through original loaders [fuzzing/README.md:32]() |

Sources: [fuzzing/README.md:23-33](), [fuzzing/targets.py:111-184]()

---

## 3. Seed Generation, Corpus Management, and Dictionaries

### Seed Generation
`fuzzing/generate_seeds.py` builds an initial corpus from XOR-obfuscated repository test fixtures (`byte ^ (index % 256)`), truncating them to a header-sized prefix where parser logic makes crucial decisions.

- **Profiles:** `--profile` supports `binary`, `formats`, `buffer`, `report`, and `synthesis`. Parameter-carrying targets prepend selector bytes to ensure all backends and loaders are exercised immediately [fuzzing/README.md:82-84]().
- **Magic Seeds:** Known container magics (PE `MZ`, ELF `\x7fELF`, Mach-O, DEX) are injected as standalone seeds to bootstrap format recognition.

### libFuzzer Dictionary (`smda.dict`)
`fuzzing/smda.dict` contains domain-specific byte sequences and JSON keys that random mutation would rarely discover independently. It includes container magics (`pe_mz`, `elf_magic`, `macho_magic_64`), section names (`sec_text`, `.pdata`, `.eh_frame`), Go/Delphi markers, and JSON keys for the report target (`json_architecture`, `json_xcfg`, `json_blocks`) [fuzzing/smda.dict:1-79](). The `test_dictionary_uses_only_libfuzzer_escapes` test in `tests/testFuzzRegressions.py` verifies that the dictionary only uses allowed `libFuzzer` escape sequences (`\xAB`, `\\`, `\"`) [tests/testFuzzRegressions.py:138-164]().

Sources: [fuzzing/README.md:16-17](), [fuzzing/smda.dict:1-79](), [tests/testFuzzRegressions.py:138-164]()

---

## 4. The Fuzzing Oracle and Exception Classification

SMDA's public contract dictates that malformed inputs produce an error report or controlled operational exception rather than crashing the interpreter [fuzzing/README.md:33-37](). The fuzzing harness enforces a strict oracle implemented across `tests/testFuzzRegressions.py` and `fuzzing/targets.py` [tests/testFuzzRegressions.py:71-100](), [fuzzing/targets.py:33-102]().

- **Allowed Operational Exceptions:** `ValueError` and `UnicodeDecodeError` are permitted when handling invalid user input [fuzzing/targets.py:54](), [tests/testFuzzRegressions.py:87-98]().
- **Loader Struct Errors:** `struct.error` is allowed specifically during format header parsing (`PeFileLoader`, `MachoFileLoader`) [fuzzing/targets.py:56-59](), [tests/testFuzzRegressions.py:95-97]().
- **Defect Exceptions (Failures):** Programming errors such as `AssertionError`, `AttributeError`, `IndexError`, `KeyError`, `NameError`, `RecursionError`, `SyntaxError`, `TypeError`, and `ZeroDivisionError` immediately fail the fuzzer run [fuzzing/targets.py:36-51](), [tests/testFuzzRegressions.py:79-85]().
- **Native Crashes:** Segfaults or aborts in `capstone` or `lief` are intercepted by `libFuzzer` [fuzzing/README.md:40]().

Sources: [fuzzing/README.md:33-51](), [fuzzing/targets.py:33-102](), [tests/testFuzzRegressions.py:71-100]()

---

## 5. Reproduction, Minimization, and Regression Pinning

Because `libFuzzer`'s native `-merge=1` and `-minimize_crash=1` flags are incompatible with `atheris` (as they re-execute `argv[0]` without the Python harness), SMDA provides standalone tooling in `fuzzing/` [fuzzing/README.md:68-72]().

### Tooling Suite
- **`replay.py`**: Runs a specified target against crash files on disk without needing `atheris` [fuzzing/README.md:18,56-58]().
- **`minimize.py`**: Implements delta-debugging (`shrink`) to reduce crashing inputs down to small reproducers [fuzzing/README.md:19,60-64](), [tests/testFuzzRegressions.py:34]().
- **`prune_corpus.py`**: Binds the cached corpus size and file count (`prune`) to keep CI cache payloads manageable [fuzzing/README.md:20](), [tests/testFuzzRegressions.py:35]().

### Regression Pinning (`tests/fuzz_regressions/`)
Crash artifacts discovered in CI are minimized, XOR-obfuscated using the repository fixture scheme (`byte ^ (index % 256)`), and committed to `tests/fuzz_regressions/` [tests/fuzz_regressions/README.md:1-14](), [tests/testFuzzRegressions.py:10-13](). The test suite (`tests/testFuzzRegressions.py`) replays every pinned regression on test invocation to ensure bugs never silently reappear [tests/testFuzzRegressions.py:2-13](). The `decode_fixture` function handles the XOR-obfuscation for replay [tests/testFuzzRegressions.py:65-68]().

Sources: [fuzzing/README.md:52-72](), [tests/testFuzzRegressions.py:1-68]()

---

## 6. CI Workflow (`fuzzing.yml`) and Corpus Coverage

The GitHub Actions workflow [.github/workflows/fuzzing.yml]() automates fuzzing on pushes to core files, pull requests, and weekly schedules [.github/workflows/fuzzing.yml:1-25](). It dynamically computes changed path matrices and invokes per-target fuzz jobs [[.github/workflows/fuzzing.yml:43-113]()].

**Fuzzing CI Workflow and Corpus Management Data Flow**
Workflow execution orchestrates seed generation, fuzzer runs, crash minimization, and corpus pruning.
```mermaid
sequenceDiagram
    participant GitHubActions as "GitHubActions"
    participant SeedGen as "generate_seeds.py:main"
    participant FuzzHarness as "harness.py:run"
    participant CrashMin as "minimize.py:shrink"
    participant CorpusPrune as "prune_corpus.py:prune"

    GitHubActions->>SeedGen: "Run generate_seeds.py (Restore Cache)"
    SeedGen-->>GitHubActions: "Seed Corpus Generated"
    GitHubActions->>FuzzHarness: "Run fuzz_<target>.py (libFuzzer)"
    alt Crash Detected
        FuzzHarness-->>GitHubActions: "Non-Zero Exit Code"
        GitHubActions->>CrashMin: "Run minimize.py on crash artifact"
        GitHubActions->>GitHubActions: "Upload fuzz-artifacts-<target>"
    else Clean Run
        FuzzHarness-->>GitHubActions: "Zero Exit Code"
    end
    GitHubActions->>CorpusPrune: "Run prune_corpus.py"
    GitHubActions->>GitHubActions: "Save Pruned Corpus Cache"
```
Sources: [.github/workflows/fuzzing.yml:1-185](), [fuzzing/generate_seeds.py:1-136](), [fuzzing/harness.py:1-31]()

---

## 7. Property-Based Testing (Hypothesis)

In addition to coverage-guided fuzzing, SMDA uses **Hypothesis** for property-based testing of complex parsing and demangling components.

- **Rust Demangler (`tests/test_fuzz_rust_demangler.py`):** Ensures `demangle()` for Rust `v0` and legacy formats never hangs, exceeds recursion depth, or produces unencodable strings on arbitrary text inputs [tests/test_fuzz_rust_demangler.py:1-68]().
- **Label Providers (`tests/test_fuzz_label_providers.py`):** Fuzzes `GoSymbolProvider` and `DelphiKbSymbolProvider` methods like `getPcLntabOffset`, `getPcLntabInfo`, and `isCompatible` with malformed binary data to prevent crashes [tests/test_fuzz_label_providers.py:1-58]().
- **Binary Loaders (`tests/test_fuzz_loaders.py`):** Validates that `PeFileLoader`, `ElfFileLoader`, `MachoFileLoader`, and `DexFileLoader` methods (`isCompatible`, `mapBinary`, `getBaseAddress`) never crash on random byte streams up to 2KB.

Sources: [tests/test_fuzz_rust_demangler.py:1-68](), [tests/test_fuzz_label_providers.py:1-58](), [tests/test_fuzz_loaders.py:1-25]()

---

# Page: Performance Benchmarking and Profiling

# Performance Benchmarking and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/scripts/compare_perf.py](.github/workflows/scripts/compare_perf.py)
- [.github/workflows/scripts/count_instructions.py](.github/workflows/scripts/count_instructions.py)
- [.github/workflows/scripts/evaluate_runtime.py](.github/workflows/scripts/evaluate_runtime.py)
- [.github/workflows/scripts/process_malpedia.py](.github/workflows/scripts/process_malpedia.py)
- [.github/workflows/scripts/run_perf_check.py](.github/workflows/scripts/run_perf_check.py)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [profiling/README.md](profiling/README.md)
- [profiling/__init__.py](profiling/__init__.py)
- [profiling/_target.py](profiling/_target.py)
- [profiling/diff_profiles.py](profiling/diff_profiles.py)
- [profiling/profile_smda.py](profiling/profile_smda.py)
- [src/smda/aarch64/AArch64Disassembler.py](src/smda/aarch64/AArch64Disassembler.py)
- [src/smda/arm/ArmDisassembler.py](src/smda/arm/ArmDisassembler.py)
- [src/smda/common/DominatorTree.py](src/smda/common/DominatorTree.py)
- [src/smda/common/Tarjan.py](src/smda/common/Tarjan.py)
- [src/smda/utility/common.py](src/smda/utility/common.py)
- [tests/testBenchmarkEval.py](tests/testBenchmarkEval.py)
- [tests/testDisasmWindowBounds.py](tests/testDisasmWindowBounds.py)
- [tests/testInstructionCounts.py](tests/testInstructionCounts.py)
- [tests/testPerfBenchmark.py](tests/testPerfBenchmark.py)
- [tests/testProfileDiff.py](tests/testProfileDiff.py)
- [tests/testTarjan.py](tests/testTarjan.py)

</details>



## Purpose and Scope

The performance and profiling subsystem in SMDA ensures that changes to the recursive disassembly engine, binary loaders, and backend classifiers do not introduce runtime regressions, memory leaks, or non-deterministic behavior. The architecture combines automated CI benchmarking gates, instruction count measurement via Valgrind/Callgrind, a comprehensive manual profiling toolkit (`profiling/profile_smda.py`), large-scale corpus runtime evaluation (`evaluate_runtime.py`, `process_malpedia.py`), and strict correctness validation via canonical report identity hashes.

Sources: `[Makefile:43-62]()`, `[.github/workflows/scripts/run_perf_check.py:1-223]()`, `[.github/workflows/scripts/evaluate_runtime.py:1-1250]()`, `[profiling/README.md:1-121]()`

---

## Performance Benchmarking Pipeline

SMDA uses a multi-tiered benchmarking approach to validate performance and correctness across Pull Requests. The infrastructure relies on XOR-encrypted malware fixtures `[.github/workflows/scripts/run_perf_check.py:26-35]`, counterbalanced execution passes `[.github/workflows/scripts/run_perf_check.py:38-67]`, and the `Makefile` performance automation targets `[Makefile:43-49]()`.

### Fixture Benchmark Gate and Core Scripts

The benchmark pipeline executes a counterbalanced benchmark to cancel out environmental noise (such as VM CPU frequency scaling) by running analysis passes in a counterbalanced sequence `[.github/workflows/scripts/run_perf_check.py:38-67]()`.

*   **`run_perf_check.py`**: The core execution script defined at `[.github/workflows/scripts/run_perf_check.py:1-223]()`. It decrypts XOR-obfuscated fixtures `[.github/workflows/scripts/run_perf_check.py:26-35]()`, instantiates `Disassembler` `[.github/workflows/scripts/run_perf_check.py:70-76]()`, runs disassembly across multiple iterations using `time.perf_counter()` `[.github/workflows/scripts/run_perf_check.py:130-136]()`, and measures peak memory using `tracemalloc` `[.github/workflows/scripts/run_perf_check.py:149-156]()`.
*   **Correctness Validation**: It computes a canonical `computeReportIdentityHash()` for every disassembly result `[.github/workflows/scripts/run_perf_check.py:137-140]()`, `[src/smda/utility/common.py:5-18]()`. If a single fixture produces different hash values across iterations, the process aborts due to non-determinism `[.github/workflows/scripts/run_perf_check.py:141-147]()`.
*   **`compare_perf.py`**: Compares JSON reports generated by base and PR branches, enforcing thresholds for slowdown and peak-memory growth `[.github/workflows/scripts/compare_perf.py:11-38]()`.
*   **`testPerfBenchmark.py`**: Unit tests verifying `run_perf_check.py` result merging, counterbalanced aggregation math, and canonical report hash stability `[tests/testPerfBenchmark.py:1-155]()`.
*   **`Makefile` Targets**: `make benchmark` (`run_perf_check.py`), `make benchmark-determinism`, and `make benchmark-instructions` (`count_instructions.py measure`) provide local execution hooks `[Makefile:43-49]()`.

### Performance Data Flow & Code Space Bridge

The following diagram bridges natural language functional concepts to code entities within the benchmarking pipeline.

**Performance Benchmarking Data Flow**
```mermaid
graph TD
    subgraph "ExecutionSpace"
        A["run_perf_check.py"] -- "disassemble_fixture()" --> B["Disassembler"]
        A -- "tracemalloc.start()" --> C["peak_memory"]
        A -- "time.perf_counter()" --> D["execution_times"]
        A -- "computeReportIdentityHash()" --> E["report_hash"]
    end

    subgraph "DataSpace"
        F["benchmark_results.json"]
        G["pr_results.json"]
    end

    subgraph "DecisionSpace"
        H["compare_perf.py"]
        I{"ThresholdsValidation"}
        J["CIPassOrFail"]
    end

    D --> G
    C --> G
    E --> G
    G --> H
    F --> H
    H --> I
    I --> J
```
Sources: `[.github/workflows/scripts/run_perf_check.py:127-164]()`, `[.github/workflows/scripts/compare_perf.py:75-121]()`, `[src/smda/utility/common.py:5-18]()`, `[Makefile:43-49]()`

Sources: `[.github/workflows/scripts/run_perf_check.py:1-223]()`, `[.github/workflows/scripts/compare_perf.py:1-271]()`, `[tests/testPerfBenchmark.py:1-265]()`, `[Makefile:43-62]()`

---

## Corpus Processing and Runtime Evaluation

For broader coverage, large-scale sample sets are processed and evaluated:
*   **`process_malpedia.py`**: A multi-threaded harness `[.github/workflows/scripts/process_malpedia.py:8-10]()` that identifies native code samples (excluding .NET and Python wrappers) via `NativeCodeIdentifier` `[.github/workflows/scripts/process_malpedia.py:84-118]()` and disassembles them via `Disassembler` `[.github/workflows/scripts/process_malpedia.py:197]()` to generate `.smda` reports using multiprocessing pools `[.github/workflows/scripts/process_malpedia.py:8]()`.
*   **`evaluate_runtime.py`**: Aggregates execution results from Malpedia runs. It employs a paired per-file design, taking the `min-of-runs` as a low-noise estimator for compute cost `[.github/workflows/scripts/evaluate_runtime.py:176-200]()`. It performs a Wilcoxon signed-rank test (`wilcoxon_signed_rank`) and bootstrap confidence intervals (`bootstrap_ci`) to establish statistical significance `[.github/workflows/scripts/evaluate_runtime.py:44-84]()`.
*   **`testBenchmarkEval.py`**: Unit tests verifying bootstrap calculations, Wilcoxon signed-rank logic, and determinism checking for evaluation reports `[tests/testBenchmarkEval.py:44-165]()`.

Sources: `[.github/workflows/scripts/process_malpedia.py:1-294]()`, `[.github/workflows/scripts/evaluate_runtime.py:1-1250]()`, `[tests/testBenchmarkEval.py:1-560]()`

---

## Profiling Toolkit and Workload Harness

For manual optimization and deep performance analysis, SMDA provides a unified profiling tool at `profiling/profile_smda.py`, a shared workload definition at `profiling/_target.py`, and documentation at `profiling/README.md`. The `profile` optional dependency group in `pyproject.toml` lists required tools like `py-spy`, `memray`, `line_profiler`, `snakeviz`, and `psutil`.

### Supported Profilers and CLI
*   **cProfile**: `python -m profiling.profile_smda cpu` — High-level function call statistics and cumulative execution time, invoked via `profile_smda.py` `[profiling/profile_smda.py:1-246]()`.
*   **line_profiler**: `python -m profiling.profile_smda cpu --line` — Line-by-line timing of hot functions registered in `_hot_functions()` `[profiling/profile_smda.py:51-77]()`.
*   **memray**: `python -m profiling.profile_smda mem` — Tracks memory allocations, including native C frames from Capstone/LIEF via `memray.Tracker` `[profiling/profile_smda.py:136-181]()`.
*   **py-spy**: `py-spy record --native` — Sampling CPU profiler generating native flamegraphs, also wrapped by `make profile-flame` `[Makefile:55-57]()`, `[profiling/README.md:81-93]()`.

### Profiling Target Mapping & Code Bridge

The following diagram maps profiling engines to SMDA code entities.

**Profiling Target and Engine Mapping**
```mermaid
graph LR
    subgraph "ProfilingTools"
        T1["cProfile"]
        T2["LineProfiler"]
        T3["memrayTracker"]
    end

    subgraph "SMDACodeEntities"
        E1["_disassemble_fixture"]
        E2["Disassembler"]
        E3["RecursiveDisassembler"]
        E4["CapstoneCBindings"]
    end

    T1 --> E1
    E1 --> E2
    T2 --> E3
    T3 --> E4
```
Sources: `[profiling/_target.py:55-64]()`, `[profiling/profile_smda.py:51-77]()`, `[src/smda/Disassembler.py:1-50]()`

Sources: `[profiling/_target.py:1-114]()`, `[profiling/profile_smda.py:1-246]()`, `[profiling/README.md:1-121]()`, `[Makefile:50-57]()`

---

## CI Workflows and Automation Integration

Developers can invoke performance and quality assurance checks locally via standard workflow scripts and automation targets:
*   **`perf_benchmark.yml`**: GitHub Actions workflow running the fixture gate and Malpedia performance comparisons.
*   **`profile.yml`**: On-demand profiling workflow triggered manually or via PR labels (`profile`) to capture CPU/memory profiles and post results to PR comments `[profiling/README.md:111-121]()`.

Sources: `[.github/workflows/perf_benchmark.yml:1-156]()`, `[.github/workflows/profile.yml:1-149]()`, `[profiling/README.md:1-121]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/smda/SmdaConfig.py](src/smda/SmdaConfig.py)
- [src/smda/__init__.py](src/smda/__init__.py)
- [src/smda/common/FunctionCandidateManager.py](src/smda/common/FunctionCandidateManager.py)
- [src/smda/common/RecursiveDisassembler.py](src/smda/common/RecursiveDisassembler.py)
- [src/smda/common/SmdaFunction.py](src/smda/common/SmdaFunction.py)
- [src/smda/common/SmdaReport.py](src/smda/common/SmdaReport.py)
- [tests/testCandidateSafeguards.py](tests/testCandidateSafeguards.py)
- [tests/testCommonModels.py](tests/testCommonModels.py)
- [tests/testFailedGapResume.py](tests/testFailedGapResume.py)
- [tests/testFdeInteriorGaps.py](tests/testFdeInteriorGaps.py)
- [tests/testSmdaReportBuffer.py](tests/testSmdaReportBuffer.py)

</details>



This page defines codebase-specific terms, domain jargon, abbreviations, and architectural concepts used throughout the SMDA library, complete with code pointers to relevant classes, functions, and configuration parameters.

Sources: [README.md:2-9](), [src/smda/SmdaConfig.py:7-46]()

---

## Natural Language to Code Mappings

The following diagrams bridge high-level architectural concepts to concrete code entities in the SMDA repository.

Title: "Disassembly Lifecycle Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["BinaryLoading"]
        B["CandidateDiscovery"]
        C["RecursiveTraversal"]
        D["CFGMetrics"]
    end

    subgraph "Code Entity Space"
        A1["BinaryInfo"]
        B1["FunctionCandidateManager"]
        C1["RecursiveDisassembler"]
        D1["SmdaFunction"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
Sources: [src/smda/SmdaConfig.py:31-33](), [src/smda/common/FunctionCandidateManager.py:29-35](), [src/smda/common/RecursiveDisassembler.py:33-41](), [src/smda/common/SmdaFunction.py:75-83]()

Title: "Backend Architecture Mapping"
```mermaid
graph LR
    subgraph "Instruction Sets"
        X86["x86 / x64"]
        AArch64["AArch64"]
        ARM32["ARM (32-bit)"]
        DOTNET[".NET / CIL"]
        DEX["Dalvik"]
    end

    subgraph "Backend Classes"
        X86B["X86Backend"]
        AArch64B["AArch64Backend"]
        ARM32B["ArmBackend"]
        CILB["CilDisassembler"]
        DEXB["DalvikDisassembler"]
    end

    X86 --> X86B
    AArch64 --> AArch64B
    ARM32 --> ARM32B
    DOTNET --> CILB
    DEX --> DEXB
```
Sources: [README.md:9-12](), [src/smda/common/RecursiveDisassembler.py:33-41]()

---

## Core Domain Concepts

### Analysis Budget
A cooperative mechanism designed to prevent infinite loops or excessive resource consumption during recursive disassembly. It is polled between function candidates, between analysis passes, every 256 basic blocks within a function, and between tailcall resolutions [src/smda/SmdaConfig.py:25-31]().
*   **Configuration:** Controlled via `SmdaConfig.TIMEOUT` [src/smda/SmdaConfig.py:30-31]().

### Basic Block
A sequence of instructions possessing exactly one entry point and one exit point, represented in the report model by `SmdaBasicBlock` [src/smda/common/SmdaFunction.py:20-25]().

### Function Candidate
A potential starting address for a function identified during the initial discovery phase, prioritized and scored based on prologues, cross-references, and container metadata [src/smda/common/FunctionCandidateManager.py:1-11]().
*   **Implementation:** Managed by `FunctionCandidateManager` [src/smda/common/FunctionCandidateManager.py:29-35]() and architecture-specific subclasses.

### Gap Analysis
A secondary discovery pass that attempts to recover functions from unanalyzed executable areas ("gaps") left between successfully recovered functions in a binary image [README.md:20-23]().
*   **Implementation:** Handled via gap scanning routines in candidate managers using architectural padding definitions [src/smda/common/FunctionCandidateManager.py:53-57]().

Sources: [README.md:20-23](), [src/smda/SmdaConfig.py:25-31](), [src/smda/common/SmdaFunction.py:20-25](), [src/smda/common/FunctionCandidateManager.py:1-35](), [src/smda/common/FunctionCandidateManager.py:53-57]()

---

## Technical Jargon and Abbreviations

| Term / Jargon | Definition | Code Pointer |
| :--- | :--- | :--- |
| **API Reference** | Detected call to an external library function, resolved via database or IAT. | `SmdaFunction.apirefs` [src/smda/common/SmdaFunction.py:80-84]() |
| **Bitness** | CPU architecture execution mode (32-bit vs. 64-bit). | `BinaryInfo.bitness` [src/smda/common/SmdaReport.py:154-154]() |
| **Escaping** | Masking variable instruction components (like register variations or immediate offsets) to achieve position independence and support similarity hashing. | `IntelInstructionEscaper` [src/smda/common/SmdaFunction.py:23-27]() |
| **OpcHash** | Hash derived purely from instruction operation codes, ignoring operands. | `SmdaFunction` [src/smda/common/SmdaFunction.py:75-83]() |
| **PicHash** | Position-Independent Code hash generated from escaped function instructions. | `SmdaFunction` [src/smda/common/SmdaFunction.py:38-60]() |
| **Tailcall** | Compiler optimization replacing an inter-procedural function call with a direct jump (`jmp`). | `TailcallAnalyzer` [src/smda/common/RecursiveDisassembler.py:23-25]() |
| **TF-IDF** | Term Frequency-Inverse Document Frequency scoring used to evaluate mnemonic uniqueness across functions. | `MnemonicTfIdf` [src/smda/common/RecursiveDisassembler.py:50-51]() |

Sources: [src/smda/common/SmdaFunction.py:23-84](), [src/smda/common/FunctionCandidateManager.py:1-11](), [src/smda/common/RecursiveDisassembler.py:23-51](), [src/smda/common/SmdaReport.py:154-154]()

---

## Data Structures and Flow Architecture

The pipeline transforms raw bytes into structured reports through explicit architectural layers.

Title: "Data Flow Architecture"
```mermaid
graph TD
    RAW["RawBuffer"] --> LOAD["BinaryInfo"]
    LOAD --> CAND["FunctionCandidateManager"]
    CAND --> QUEUE["PriorityQueue"]
    QUEUE --> ENGINE["RecursiveDisassembler"]
    ENGINE --> STATE["FunctionAnalysisState"]
    STATE --> FINAL["SmdaReport"]

    subgraph "PerFunctionLoop"
        ENGINE
        STATE
    end
```
Sources: [src/smda/common/FunctionCandidateManager.py:29-45](), [src/smda/common/RecursiveDisassembler.py:33-41](), [src/smda/common/SmdaReport.py:68-115]()

### Control Flow Graph (CFG) Metrics

After initial function recovery, SMDA computes graph-theoretic metrics for each function to facilitate structural classification.

| Metric | Implementation | Purpose |
| :--- | :--- | :--- |
| **Dominator Tree** | `build_dominator_tree` | Establishes hierarchical control flow relationships and immediate dominators [src/smda/common/SmdaFunction.py:22-22]() |
| **Nesting Depth** | `get_nesting_depth` | Calculates maximum loop nesting level within the CFG [src/smda/common/SmdaFunction.py:22-22]() |
| **SCC (Strongly Connected Components)** | `Tarjan` | Identifies cyclic loops in the control flow graph [src/smda/common/SmdaFunction.py:25-25]() |

Sources: [src/smda/common/SmdaFunction.py:22-25]()