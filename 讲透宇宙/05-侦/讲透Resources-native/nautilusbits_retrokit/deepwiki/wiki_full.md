# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [retrokit/__init__.py](retrokit/__init__.py)

</details>



`retrokit` is a specialized headless Ghidra toolkit designed for the reverse engineering of 32-bit DOS LE/LX and Win32 PE games released roughly between 1993 and 2010 [README.md:1-13](). The toolkit bridges the gap between raw binary executables and structured human-readable source code workspaces, providing automated symbol recovery, compiler-specific calling convention handling, library signature matching, and AI agent integration via the Model Context Protocol (MCP) [README.md:5-17]().

Out of scope for the project are 64-bit binaries, .NET applications, console ROMs, 16-bit real-mode DOS code, and the circumvention of copy protection mechanisms [docs/ROADMAP.md:4]().

### Architecture Overview

The system architecture coordinates Python command-line dispatchers, standalone utility scripts, headless Ghidra extensions, and structured workspace outputs.

```mermaid
graph TD
    CLI["CLI Dispatcher cli.py"] --> Info["Format Detection info"]
    CLI --> Analyze["Pipeline Orchestration analyze"]
    CLI --> MCP["MCP Server mcp"]
    
    Analyze --> Loader["LE/LX Loader & PE Loader"]
    Analyze --> Scripts["Headless Ghidra ghidra_scripts/"]
    Analyze --> Sigs["Library Matching sigs.py"]
    
    Scripts --> Output["Workspace decomp/ & notes/"]
    MCP --> Output
```
Sources: [README.md:35-72](), [README.md:118-123]()

---

## 1.1. Getting Started and Environment Setup

To run `retrokit`, you need Python 3.10+, a JDK 21+ environment, and an unpacked installation of Ghidra 12.x [README.md:21-22](). Additional prerequisites include Open Watcom and `capstone` [README.md:8]().

Core setup commands involve installing the Python package, checking environment health via diagnostic checks, and compiling the custom LE/LX loader into your Ghidra installation:

```bash
pipx install git+https://github.com/nautilusbits/retrokit
retrokit doctor
retrokit install-loader
```
[README.md:25-28]()

For detailed installation instructions, environment validation, variable configuration (`$GHIDRA_INSTALL_DIR`), and packaging details, see [Getting Started and Environment Setup](#1.1).

Sources: [README.md:19-34]()

---

## 1.2. Typical Analysis Workflow

The end-to-end user journey moves from binary inspection to fully analyzed workspaces containing decompiled source code, cross-references, fixup maps, and symbol notes [README.md:37-60]().

### Analysis Pipeline and Artifact Generation

```mermaid
graph LR
    Bin["Binary GAME.EXE"] --> InfoCmd["retrokit info"]
    InfoCmd --> AnCmd["retrokit analyze"]
    AnCmd --> WS["Workspace Directory"]
    WS --> Decomp["decomp/_decompiled.c"]
    WS --> Tables["retrokit tables"]
    WS --> Names["retrokit names"]
    Names --> Reexport["retrokit reexport"]
```
Sources: [README.md:37-44](), [README.md:51-60]()

The typical workflow relies on the following sequential commands:
1. `retrokit info GAME.EXE`: Identifies format, DOS extender, compiler, and calling convention [README.md:38]()
2. `retrokit analyze GAME.EXE`: Executes the full headless Ghidra pipeline, generating an analysis workspace [README.md:39]()
3. `retrokit show`: Inspects specific functions or symbols [README.md:40]()
4. `retrokit tables`: Extracts function-pointer and string tables using pointer fixups [README.md:41]()
5. `retrokit names` & `retrokit reexport`: Applies community or agent-driven symbol proposals from CSV notes and regenerates export files [README.md:42-43]()

For a comprehensive walkthrough of the user journey, workspace directory structures (`decomp/`, `notes/`, `logs/`), and analysis parameters, see [Typical Analysis Workflow](#1.2).

Sources: [README.md:35-60]()

---

## 1.3. Project Roadmap and Changelog

The project development tracks structured milestones spanning DOS LE/LX support, Win32 PE analysis, library recognition knowledge bases, and MCP server capabilities [docs/ROADMAP.md:9-42](). Active releases follow semantic versioning, with current builds tracking version `0.2.1` [retrokit/__init__.py:2]().

Known decompiler limitations—such as stack conventions on pointer-table-only functions and decompiler noise within runtime libraries—are continually tracked against regression test baselines [docs/ROADMAP.md:59-71]().

For detailed version histories, feature additions, known decompiler issues, and planned milestones, see [Project Roadmap and Changelog](#1.3).

Sources: [docs/ROADMAP.md:1-71](), [CHANGELOG.md:1-69](), [retrokit/__init__.py:1-2]()

---

# Page: Getting Started and Environment Setup

# Getting Started and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [retrokit/doctor.py](retrokit/doctor.py)
- [retrokit/ghidra_scripts/ApplyLibraryPrototypes.java](retrokit/ghidra_scripts/ApplyLibraryPrototypes.java)

</details>



## Purpose and Scope
This section covers the installation procedure, environmental prerequisites, and validation mechanisms required to run `retrokit`. It details how `retrokit` interfaces with Ghidra 12, JDK 21, Open Watcom, and Python dependencies, and explains the implementation of environment diagnostics via `retrokit.doctor` and loader installation procedures [README.md:19-34](), [retrokit/doctor.py:1-92]().

Sources: [README.md:19-34](), [retrokit/doctor.py:1-92]()

---

## System Prerequisites and Dependencies
`retrokit` relies on several external runtimes and Python packages to perform headless reverse engineering, binary analysis, and disassembler integration:

- **Python 3.10+**: Core runtime environment for the CLI dispatcher and analysis orchestration [pyproject.toml:12]().
- **Capstone Disassembler (`capstone>=5`)**: Used for instruction parsing, calling-convention detection, and pattern matching [pyproject.toml:13](), [retrokit/doctor.py:19-24]().
- **Ghidra 12.x**: Headless binary analysis framework (`GHIDRA_INSTALL_DIR` or `--ghidra DIR`) [README.md:21](), [retrokit/doctor.py:26-32]().
- **Java JDK 21+**: Required by Ghidra and for compiling the custom LE/LX loader extension (`JAVA_HOME`) [README.md:21](), [retrokit/doctor.py:34-45]().
- **Open Watcom (Optional for DOS LE/LX targets)**: Used to supply Watcom C/C++ run-time signatures and build custom library signatures via `wlink` [README.md:84-87]().

Sources: [README.md:21-22](), [pyproject.toml:12-13](), [retrokit/doctor.py:13-45]()

---

## Packaging and Installation
`retrokit` is packaged as a standard Python project using `pyproject.toml` with `setuptools` [pyproject.toml:1-3]() as the build backend. It defines entry points and required package data, including headless Ghidra scripts, standalone tools, precompiled signature sets (`.sig.gz`), knowledge headers, and the Java-based LE/LX loader source tree [pyproject.toml:23-44]().

### Installation Methods
Users can install `retrokit` via `pipx` for isolated CLI execution or via editable local installations for development [README.md:25]():
```bash
pipx install git+https://github.com/nautilusbits/retrokit
# or from a local source checkout:
pip install .
```

Diagram: Installation and Environment Component Architecture
```mermaid
graph TD
    CLI["cli.py:main"] --> Doctor["doctor.py:checks"]
    CLI --> Installer["install-loader"]
    Doctor --> Capstone["capstone package"]
    Doctor --> Ghidra["ghidra.find()"]
    Ghidra --> Java["JDK 21+ java/javac"]
    Ghidra --> Loader["le-loader status"]
    Installer --> Javac["javac compilation"]
    Installer --> Extensions["Ghidra/Extensions"]
    Installer --> CSpecs["data/languages/"]
```
Sources: [README.md:25](), [pyproject.toml:1-44](), [retrokit/doctor.py:13-60]()

---

## Environment Validation: `retrokit doctor`
The environment validation subsystem, implemented in `retrokit/doctor.py`, inspects the host system to ensure all dependencies, Java runtime versions, native binary permissions, and Ghidra extensions are correctly configured [retrokit/doctor.py:13-81]().

### Diagnostic Checks (`retrokit.doctor.checks`)
The `checks(ghidra_dir)` function yields diagnostic tuples `(status, what, detail)` where status is one of `OK`, `WARN`, or `FAIL` [retrokit/doctor.py:10-12]():

1. **Python Version**: Verifies Python is `>= 3.10` [retrokit/doctor.py:15-18]().
2. **Capstone Presence**: Checks for the `capstone` package spec via `importlib.util.find_spec("capstone")` [retrokit/doctor.py:19-24]().
3. **Ghidra Installation**: Resolves the Ghidra installation directory via `gh.find(ghidra_dir)` and extracts version properties from application metadata [retrokit/doctor.py:25-32]().
4. **Java Runtime and JDK**: Verifies that `java` meets Ghidra's minimum version requirement (Java 21+) and checks for `javac`/`jar` tooling required for compiling extensions [retrokit/doctor.py:34-45]().
5. **LE/LX Loader Extension**: Validates whether the custom linear executable loader and its associated Watcom compiler specifications (`__watcall`, `__watcall_stack`) are registered in Ghidra [retrokit/doctor.py:46-58]().
6. **Native Permissions**: On non-Windows platforms, recursively verifies that Ghidra native binaries and support shell scripts (`analyzeHeadless`, `launch.sh`) possess execution permissions (`os.access(p, os.X_OK)`) [retrokit/doctor.py:60-71]().
7. **Ghidra Scripts**: Counts available `.java` automation scripts inside `paths.GHIDRA_SCRIPTS` [retrokit/doctor.py:73-74]().
8. **Optional Tools**: Checks for `ffmpeg` and `Pillow` for media conversion features [retrokit/doctor.py:76-79]().

Diagram: Doctor Diagnostic Data Flow
```mermaid
graph TD
    Start[A] -->|"retrokit doctor"| B[retrokit/doctor.py:run]
    B --> C["retrokit/doctor.py:checks"]
    C --> D1["gh.find()"]
    C --> D2["gh.java_version()"]
    C --> D3["gh.loader_status()"]
    D3 --> E{Valid?}
    E -- No --> F[FAIL status]
    E -- Yes --> G[OK status]
    F --> H["retrokit install-loader"]
```
Sources: [retrokit/doctor.py:13-92]()

---

## Loader Installation and Watcom Compiler Specs (`install-loader`)
For DOS LE/LX binaries (such as those compiled with Watcom C/C++ targeting DOS/4GW or PMODE/W), `retrokit` requires a custom Ghidra loader extension [README.md:7-9](). 

The `install-loader` command compiles the loader Java source code from `le-loader/src` using `javac` against the target Ghidra installation, places the compiled extension into `Ghidra/Extensions`, and registers the Watcom compiler specifications (`data/languages/`) [README.md:31-33](), [pyproject.toml:41-43](). 

If an update to Ghidra is performed, `retrokit doctor` detects version mismatches between the loader build metadata and Ghidra's application version, prompting the user to re-run `retrokit install-loader` [retrokit/doctor.py:46-52]().

Sources: [README.md:31-33](), [pyproject.toml:41-43](), [retrokit/doctor.py:46-52]()

---

# Page: Typical Analysis Workflow

# Typical Analysis Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/WORKFLOW.md](docs/WORKFLOW.md)

</details>



This page details the end-to-end user journey through `retrokit`, covering binary inspection, headless Ghidra analysis pipelines, interactive querying, name proposal management, and the re-export loop. It also documents the physical layout of the generated analysis workspace.

---

## 1. End-to-End CLI User Journey

The `retrokit` command-line interface provides a sequential workflow designed to take a raw 32-bit DOS LE/LX or Win32 PE binary and transform it into a structured, queryable, and agent-navigable source workspace.

```
retrokit info -> retrokit analyze -> retrokit show/tables -> retrokit names -> retrokit reexport
```

### 1.1 Binary Inspection (`retrokit info`)
Before invoking full analysis, `retrokit info GAME.EXE` inspects the binary header to identify the target format, DOS extender, compiler toolchain, and calling convention [README.md:38](), [docs/WORKFLOW.md:8](). 
- **LE/LX Binaries**: Identifies DOS/4GW, DOS/32A, PMODE/W, CauseWay, or OS/2 LX loaders [README.md:7](), [docs/WORKFLOW.md:11](). It parses the relocation/fixup chains and checks for bound DOS/4G structures (`BW` headers) [docs.WORKFLOW.md:16-20]().
- **Win32 PE Binaries**: Inspects MSVC Rich header versions, PE sections, and compiler signatures [README.md:10-12]().

### 1.2 Full Pipeline Execution (`retrokit analyze`)
The `retrokit analyze GAME.EXE` command orchestrates headless Ghidra to ingest the binary, execute format-specific analysis passes, recover prototypes, match known libraries, and serialize output files into a dedicated workspace directory (`GAME_analysis/`, or custom `-o DIR`) [README.md:39]().

### 1.3 Inspection and Tables (`retrokit show` and `retrokit tables`)
Once a workspace is generated, analysts or AI agents can inspect individual functions and pointer tables without touching Ghidra again:
- `retrokit show GAME_analysis FUN_00012345 main`: Displays decompiled code, cross-references, and local symbol information.
- `retrokit tables GAME_analysis`: Extracts function-pointer tables and string reference tables derived from fixup analysis [README.md:41]().

### 1.4 Iterative Renaming and Re-export (`retrokit names` and `retrokit reexport`)
Analysts record discoveries by writing CSV proposals to the workspace `notes/` directory [README.md:42](). Running `retrokit names` applies these proposals (with verified `V` entries overriding guess `G` entries), handles collision resolution by appending addresses, and triggers a re-export [README.md:74-76](). `retrokit reexport` runs fix-up passes and refreshes exports without re-running the heavy import phase [README.md:43]().

Sources: [README.md:35-44](), [docs/WORKFLOW.md:3-27]()

---

## 2. Workspace Layout and Artifact Anatomy

When `retrokit analyze` completes, it establishes a deterministic workspace directory structure. Every artifact serves a specific role in downstream text-based analysis, grep workflows, or LLM agent integration.

```mermaid
graph TD
    WS["GAME_analysis/"] --> Config["retrokit.json"]
    WS --> Decomp["decomp/"]
    WS --> Notes["notes/"]
    WS --> Project["ghidra_project/"]
    WS --> Logs["logs/"]
    
    Decomp --> CFile["_decompiled.c"]
    Decomp --> CSV["functions.csv"]
    Decomp --> Fixups["fixups.txt"]
    
    Notes --> NamesCSV["names_<topic>.csv"]
    Notes --> LibMD["libraries.md"]
```

### 2.1 Directory Structure Breakdown
- `retrokit.json`: Serialized configuration recording the exact binary format, loader type, and compiler specification (`--cspec watcom|watcomreg`) used during analysis [README.md:46-52]().
- `decomp/`: Contains text representations of the entire binary:
  - `<exe>_decompiled.c`: A monolithic C file holding all decompiled functions, serving as the primary text corpus for grep and AI agents [README.md:14]().
  - `functions.csv`: CSV index containing address, name, size, callers, callees, calling convention, and signature [README.md:53]().
  - `calls.txt`, `strings.txt`, `data_symbols.txt`, `memory_blocks.txt`: Structural indexes of the binary layout [README.md:54]().
  - `fixups.txt`: Maps every pointer source to its target, forming the backbone for identifying function-pointer tables and string references [README.md:55]().
  - `imports.txt`: External imported symbols (PE binaries) [README.md:56]().
- `notes/`: Human or agent findings, including library identification notes (`libraries.md`) and symbol proposals (`names_<topic>.csv`) [README.md:57]().
- `ghidra_project/`: The underlying native Ghidra project directory, which can also be opened directly in the Ghidra GUI [README.md:58]().
- `logs/`: Headless execution logs [README.md:59]().

Sources: [README.md:35-60]()

---

## 3. Analysis Pipeline & Headless Ghidra Execution Flow

The analysis pipeline bridges natural language inspection and binary code entities by passing execution through headless Ghidra Java scripts and Python parsers.

### 3.1 Pipeline Execution Flow

```mermaid
graph TD
    Binary["GAME.EXE"] --> Loader["LE/LX or PE Loader"]
    Loader --> Auto["Ghidra Auto-Analysis"]
    Auto --> FixupPass["CreateFunctionsFromFixups.java"]
    FixupPass --> TruncPass["FixTruncatedCallers.java"]
    TruncPass --> StringPass["MarkStringsConstant.java"]
    StringPass --> SigPass["ApplyLibraryPrototypes.java"]
    SigPass --> StackPass["ApplyStackConvention.java"]
    StackPass --> ProtoPass["RecoverPrototypes.java"]
    ProtoPass --> ExportPass["Export Artifacts"]
```

### 3.2 Key Pipeline Phases (LE/LX Focus)
1. **Import and Relocation**: The custom LE loader assigns memory blocks with proper read/write/execute permissions and resolves fixups into Ghidra's relocation table [docs/WORKFLOW.md:31-35]().
2. **Fixup-Driven Function Discovery (`CreateFunctionsFromFixups.java`)**: Walks relocation tables to locate 32-bit pointers referencing code objects, automatically instantiating functions at jump-table targets and indirect call locations [docs/WORKFLOW.md:64-71]().
3. **No-Return Correction (`FixTruncatedCallers.java`)**: Detects and clears incorrect "no-return" flags set by Ghidra heuristics, re-enabling code blocks following truncated call sites [docs/WORKFLOW.md:75-79]().
4. **String Constant Marking (`MarkStringsConstant.java`)**: Defines short strings (<5 chars) and marks data object strings as `constant` so the decompiler renders literal strings instead of raw data references (`&DAT_xxx`) [docs/WORKFLOW.md:80-84]().
5. **Library Signature & Prototype Injection**: Scans for known signatures (e.g., Open Watcom run-time) and injects prototypes from header definitions in `retrokit/knowledge/*.h` [README.md:82-87](), [docs/WORKFLOW.md:85-89]().
6. **Parameter Count and Prototype Recovery**: 
   - `ApplyStackConvention.java`: Parses `ADD ESP, n` sequences immediately following calls to infer parameter counts and conventions [docs/WORKFLOW.md:92-97]().
   - `RecoverPrototypes.java`: Bottom-up call-graph traversal recovering return types and parameter structures while filtering out uncommitted 8-byte/void returns and invalid caller-saved register spills [docs/WORKFLOW.md:98-107]().

Sources: [README.md:78-95](), [docs/WORKFLOW.md:28-107]()

---

# Page: Project Roadmap and Changelog

# Project Roadmap and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [retrokit/__init__.py](retrokit/__init__.py)

</details>



The purpose of this page is to document the planned scope and future milestones of `retrokit`, known issues within the headless decompiler and analysis pipeline, and the historical versioning and changelog tracking.

`retrokit` targets 32-bit x86 games spanning roughly 1993 to 2010, focusing primarily on DOS (LE/LX, with an emphasis on Open Watcom) and Win32 PE architectures. Out-of-scope targets include 64-bit architectures, .NET executables, console ports, 16-bit real-mode DOS, and bypassing copy protection schemes.

---

## 1. Release History and Versioning

`retrokit` follows a semantic versioning model. The project history, key releases, and added features are maintained via `CHANGELOG.md` [CHANGELOG.md:1-69]() and package versions in `retrokit/__init__.py` [retrokit/__init__.py:1-2]().

### Version 0.2.1 (2026-10-27)
- **Fixes**: Resolved crashes in `analyze` and `sigs match` due to `struct.error` exceptions during the export stage on large Win32 PE files (false positives parsing `LE\0\0` headers within data). PE and NE files are now isolated from LE searches, and corrupt LE object tables are treated as explicit format errors [CHANGELOG.md:3-12]().
- **Feature Additions**: Detection of packed, encrypted, and DRM-wrapped executables. Section names associated with protectors (UPX, SteamStub, ASPack, Themida, VMProtect, Enigma, SecuROM, SafeDisc, StarForce) and high-entropy code sections trigger warnings in `info` and `analyze` workflows [CHANGELOG.md:13-20]().
- **Migration**: Repository URL updated to `github.com/nautilusbits/retrokit` [CHANGELOG.md:21-24]().

### Version 0.2.0 (2026-10-14)
- **Win32 Enhancements**: Added DirectX COM interface profiling (DirectDraw 1-7, DirectSound, DirectInput 1-8, Direct3D 3-9). Interface pointers are automatically typed from creation methods, and vtable invocations expose method names [CHANGELOG.md:27-30]().
- **Signatures & RTTI**: Added `retrokit classes` for MSVC RTTI extraction (classes, base classes, vtables, virtual methods), Rich header version detection, and COFF library signature generation via `sigs build --coff` [CHANGELOG.md:31-35]().

### Version 0.1.0 (2026-10-14)
- **Initial Public Release**: Complete end-to-end DOS (LE/LX, Watcom) and Win32 PE analysis pipeline, including CLI orchestration, custom LE/LX loader extension for Ghidra 12, signature matching, and MCP server integration [CHANGELOG.md:38-69]().

Sources: `CHANGELOG.md`, `retrokit/__init__.py`

---

## 2. Project Roadmap

The immediate and long-term trajectory of `retrokit` development is tracked in `docs/ROADMAP.md` [docs/ROADMAP.md:1-71]().

```mermaid
graph TD
    A["Phase 1-3: Core CLI & Test Corpus"] --> B["Phase 4: LE/LX Loader & Python Model"]
    B --> C["Phase 5: Library KB & Signatures"]
    C --> D["Phase 6: Media Conversions"]
    D --> E["Phase 7: MCP Server Integration"]
    E --> F["Phase 9: Win32 RTTI & DirectX Support"]
    F --> G["Future Ideas: 16-bit Real-Mode DOS"]

    subgraph "Current Roadmap Status"
        B1["Open: Watcom debug info, PMODE/W, EXEPACK2"] --> B
        C1["Open: PE (MSVC) fuzzy tuning & FP prototypes"] --> C
        F1["Open: __thiscall ECX this-pointer & structures"] --> F
    end
```
*Diagram 1: Roadmap Progression and Open Milestones*

### Completed and Active Roadmap Items
1. **License & Repository Hygiene**: Apache 2.0 licensing with structured repository tests [docs/ROADMAP.md:9-9]().
2. **Test Corpus & CI**: Synthetic programs built with Open Watcom evaluated against linker maps under automated CI [docs/ROADMAP.md:10-10]().
3. **Python CLI Dispatcher**: Comprehensive command-line routing across cross-platform environments [docs/ROADMAP.md:11-13]().
4. **LE/LX Linear Executable Loader**: Custom Java Ghidra extension matching independent Python parsing models [docs/ROADMAP.md:14-19]().
5. **Library Knowledge Base**: Catalog definitions (`knowledge/libraries.json`), automated signature generation (`sigs build`, `sigs learn`), and fuzzy matching routines (`retrokit/fuzzy.py`) [docs/ROADMAP.md:20-33]().
6. **Media Conversions**: Asset translation pipelines via `retrokit convert` supporting XMIDI, HMI, HMP, VOC, and video container transformations [docs/ROADMAP.md:34-37]().
7. **MCP Server**: JSON-RPC over stdio interface for LLM agent interaction (`retrokit mcp`) [docs/ROADMAP.md:38-39]().
8. **Win32 Analysis Pipeline**: MSVC RTTI, COM interfaces, and CRT profiling [docs/ROADMAP.md:41-47]().

### Out-of-Scope and Deferred Ideas
- **16-bit Real-Mode DOS (Plain MZ, ~1985–1993)**: Evaluated in response to GitHub Issue #1 (SimEarth). While Ghidra supports `x86:LE:16:Real Mode`, segmented addresses (`seg:off`), overlay blocks, and the sprawling diversity of 16-bit compilers (Borland C, Turbo Pascal, hand-written assembly) present significant signature maintenance hurdles [docs/ROADMAP.md:48-57]().

Sources: `docs/ROADMAP.md`

---

## 3. Known Decompiler and Pipeline Issues

Analysis runs against test corpora (`tests/baseline.json`) reveal systemic edge cases within the headless Ghidra orchestration and decompiler output [docs/ROADMAP.md:59-71]().

```mermaid
graph TD
    subcode["Analysis Pipeline"]
    subcode -->|Fixup / Entries| A[Function Discovery]
    A -->|Signature Injection| B[Library Matching]
    B -->|Decompilation| C[Decompiler Output]
    
    C -.->|Issue: Pointer-only targets| D[Missing stack parameter cleanup]
    C -.->|Issue: Unoptimized code -od| E[64-bit helpers keep 0 parameters]
    C -.->|Issue: Raw data pointer usage| F[Bogus function overlapping next symbol]

    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
```
*Diagram 2: Known Decompiler Pipeline Failure Modes*

### Known Limitations and Open Problems
- **Stack Convention and Pointer Tables**: Functions reached exclusively through function pointer tables lack explicit call-site cleanup instructions, causing the decompiler to occasionally drop parameters that are never actively read (e.g., empty draw handlers) [docs/ROADMAP.md:66-68]().
- **Unoptimized Binaries (`-od`)**: Binaries compiled without optimizations preserve helper routines that maintain zero parameters [docs/ROADMAP.md:69-70]().
- **Data Address Ambiguity (PE Pipeline)**: Code addresses referenced as data tables (`mov esi, offset table`) can be incorrectly misidentified as separate functions, causing decompilation ranges to bleed into subsequent routines [docs/ROADMAP.md:45-46]().
- **Noise Signatures**: Remaining decompiler artifacts (`extraout_`, `unaff_`, `in_*`) are predominantly generated inside unannotated Watcom runtime procedures, which are progressively resolved via the library knowledge base and signature injection [docs/ROADMAP.md:70-71]().

Sources: `docs/ROADMAP.md`, `tests/baseline.json`

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/cli.py](retrokit/cli.py)

</details>



The `retrokit` command-line interface acts as the central command dispatcher for the toolkit, driving headless Ghidra automation, project workspace lifecycle management, format analysis, and standalone utility pipelines. The entire CLI architecture is anchored in `retrokit/cli.py`, which parses arguments and delegates tasks to specialized modules [retrokit/cli.py:1-46]().

## Subcommand Catalog

The dispatcher supports a broad catalog of subcommands ranging from environment validation (`doctor`) and binary introspection (`info`) to full workspace analysis (`analyze`), targeted exports (`show`, `tables`, `entries`), signature generation (`sigs`), format conversion (`convert`), and MCP agent integration (`mcp`) [retrokit/cli.py:3-25]().

| Subcommand | Purpose / Action | Code Reference |
| :--- | :--- | :--- |
| `doctor` | Check Python, Ghidra, Java, loader, and cspecs environment | [retrokit/cli.py:3]() |
| `install-loader` | Build and install LE/LX loader and Watcom cspecs into Ghidra | [retrokit/cli.py:4]() |
| `info` | Inspect format, extender, compiler, and calling conventions | [retrokit/cli.py:5]() |
| `analyze` | Run full headless Ghidra pipeline into a workspace | [retrokit/cli.py:6]() |
| `reexport` | Run fix-up passes and re-export artifacts from an existing workspace | [retrokit/cli.py:7]() |
| `names` | Apply custom `names_*.csv` proposals and trigger re-export | [retrokit/cli.py:8]() |
| `show` | Print decompiled functions for specified addresses or symbols | [retrokit/cli.py:9]() |
| `tables` | Extract pointer tables from `fixups.txt` for LE binaries | [retrokit/cli.py:10]() |
| `entries` | Find code addresses lacking function boundaries (PE binaries) | [retrokit/cli.py:11]() |
| `modules` | Map functions to source files via assert paths | [retrokit/cli.py:12]() |
| `strings` | Perform string inventory scan without Ghidra | [retrokit/cli.py:13]() |
| `classes` | Scan MSVC C++ classes, vtables, and bases via RTTI | [retrokit/cli.py:14]() |
| `libs` | Identify linked period libraries and evidence | [retrokit/cli.py:15]() |
| `sigs` | Match or build signature catalogs (`.sig.gz`) | [retrokit/cli.py:16-19]() |
| `le` | Direct inspection of Linear Executable internal tables | [retrokit/cli.py:21]() |
| `mcp` | Start Model Context Protocol server (stdio) for AI agents | [retrokit/cli.py:22]() |
| `convert` | Convert XMIDI/HMI/HMP, VOC, Smacker, Bink, and FLIC media | [retrokit/cli.py:23]() |
| `rnc` | Decompress RNC ProPack files | [retrokit/cli.py:24]() |

Sources: [retrokit/cli.py:1-26]()

### CLI Dispatch Architecture

```mermaid
graph TD
    User([UserTerminal]) -->|Calls| MainCLI[cli.py:main]
    MainCLI -->|Dispatches| CmdInfo[cli.py:cmd_info]
    MainCLI -->|Dispatches| CmdAnalyze[cli.py:cmd_analyze]
    MainCLI -->|Dispatches| CmdConvert[cli.py:cmd_convert]
    MainCLI -->|Dispatches| ToolExec[cli.py:_tool]
    
    CmdInfo -->|Identifies| FormatMod[formats.identify]
    CmdAnalyze -->|Orchestrates| PipelineMod[pipeline.run]
    CmdConvert -->|Processes| MediaMod[media.convert]
    ToolExec -->|ShellsInto| PathRes[paths.tool_cmd]

    subgraph "Code Entity Space"
        MainCLI
        CmdInfo
        CmdAnalyze
        CmdConvert
        ToolExec
    end
```

Sources: [retrokit/cli.py:27-51]()

---

## Workspace Model and Paths

Workspaces are persistent directories containing state files (`retrokit.json`), decompiled C outputs (`_decompiled.c`), raw symbol notes, logs, and exported CSV artifacts. The CLI validates workspaces using helper functions like `_workspace()` which verify the existence of workspace markers [retrokit/cli.py:53-58]().

For detailed information on workspace directory conventions, state serialization, and path resolution via `paths.py`, see [Workspace Model and Paths (#2.1)](../2.1).

Sources: [retrokit/cli.py:53-58](), [retrokit/workspace.py:1-45]()

---

## Standalone Tools (`retrokit/tools`)

Certain diagnostic and utility scripts reside as standalone executable scripts under `retrokit/tools/`. The CLI invokes these via subprocess helpers (`_tool()`), passing environment variables and arguments directly to scripts such as `showfn`, `find_entries`, `find_tables`, `rnc`, and `flic` [retrokit/cli.py:48-51]().

For details on individual tool scripts, invocation syntax, and tool resolution, see [Standalone Tools (retrokit/tools) (#2.2)](../2.2).

Sources: [retrokit/cli.py:48-51]()

---

## Media and Compression Conversion

The `retrokit convert` and `retrokit rnc` commands provide media transcoding and data decompression services. They handle legacy game assets by routing requests through `media.py` (translating XMIDI/HMI/HMP to MIDI, VOC to WAV, and invoking FFmpeg for Smacker/Bink/FLIC videos) as well as decompressing RNC ProPack data [retrokit/cli.py:23-24]().

For detailed format specs and conversion pipelines, see [Media and Compression Conversion (#2.3)](../2.3).

Sources: [retrokit/cli.py:23-25](), [retrokit/media.py:1-60]()

---

# Page: Workspace Model and Paths

# Workspace Model and Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/cli.py](retrokit/cli.py)
- [retrokit/paths.py](retrokit/paths.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



## Purpose and Scope
This section details the workspace layout, the internal state managed by `retrokit.json`, and how tool resolution and relative paths are orchestrated via `retrokit/paths.py` [retrokit/paths.py:1-22]() and `retrokit/workspace.py`. A retrokit workspace is a self-contained directory containing analysis artifacts, configuration files, decompilation outputs, and logs resulting from processing a target binary.

---

## Workspace State and `retrokit.json`
When an analysis is initialized via `retrokit analyze GAME.EXE` [retrokit/cli.py:6](), a workspace directory (defaulting to `<game>_analysis/`) is provisioned. The state of this workspace is persisted in a JSON file named `retrokit.json`. 

The workspace dictionary captures parameters such as target executable paths, detected compiler convention specs (`cspec`), selected signature files, and active pipeline flags.

```json
{
  "dir": "/path/to/game_analysis",
  "exe": "/path/to/GAME.EXE",
  "format": "LE",
  "pipeline": "le",
  "cname": "game_decompiled.c",
  "prototypes": true,
  "sigs": true,
  "fuzzy_sigs": true,
  "loader": "auto",
  "cspec": "watcom_watcall",
  "extender": "DOS/4GW",
  "compiler": "Open Watcom 1.9"
}
```

### Directory Conventions
Inside a workspace directory, retrokit structures data into standardized subdirectories:
* `decomp/`: Contains extracted artifacts like `functions.csv`, `calls.txt`, `strings.txt`, `fixups.txt`, `imports.txt`, and the unified source file `_decompiled.c`.
* `notes/`: Human or agent-provided annotations, CSV name proposals (`names_*.csv`), and scratchpads.
* `logs/`: Headless Ghidra analysis logs and execution traces.

```
game_analysis/
├── retrokit.json
├── decomp/
│   ├── _decompiled.c
│   ├── functions.csv
│   ├── calls.txt
│   ├── strings.txt
│   ├── fixups.txt
│   └── imports.txt
├── notes/
│   └── names_custom.csv
└── logs/
    └── analyze.log
```

---

## Tool Resolution and Paths (`paths.py`)
The `retrokit/paths.py` module defines the absolute layout of the files and directories the toolkit ships next to its core package code [retrokit/paths.py:1-2]() (whether running from a repository checkout or an installation in `site-packages`).

```
+-----------------------------------------------------------------+
|                        Natural Language Space                   |
|  - "paths.py tool resolution"                                   |
|  - "Bundle Tools Directory"                                     |
|  - "Compiler Specifications & Loaders"                          |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|                                                                 |
|  [retrokit/paths.py]                                            |
|    ├── PACKAGE = os.path.dirname(...)                           |
|    ├── KIT_ROOT = os.path.dirname(PACKAGE)                      |
|    ├── GHIDRA_SCRIPTS = os.path.join(PACKAGE, "ghidra_scripts") |
|    ├── TOOLS = os.path.join(PACKAGE, "tools")                   |
|    ├── LE_LOADER = os.path.join(PACKAGE, "le-loader")           |
|    ├── CSPECS = os.path.join(LE_LOADER, "data", "languages")    |
|    ├── KNOWLEDGE = os.path.join(PACKAGE, "knowledge")           |
|    └── SIGS = os.path.join(PACKAGE, "sigs")                     |
|                                                                 |
|  [Tool Execution Helpers]                                       |
|    ├── tool(name) -> os.path.join(TOOLS, name)                  |
|    └── tool_cmd(name) -> [sys.executable, "-E", tool(name)]     |
+-----------------------------------------------------------------+
```

### Diagram: Tool and Path Resolution Architecture
```mermaid
graph TD
    A["retrokit package"] --> B["paths.py"]
    B -->|Defines| C["GHIDRA_SCRIPTS"]
    B -->|Defines| D["TOOLS"]
    B -->|Defines| E["LE_LOADER"]
    B -->|Defines| F["CSPECS"]
    B -->|Defines| G["KNOWLEDGE"]
    B -->|Defines| H["SIGS"]
    
    D -->|tool_cmd(name)| I["subprocess.run / CLI shell"]
    E -->|Provides| J["LE/LX loader extension"]
    F -->|Provides| K["Watcom cspecs"]
    
    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style I fill:#none,stroke:#000,stroke-width:1px
```
Sources: [retrokit/paths.py:1-22]()

---

## Workspace Lifecycle and Dispatcher Interaction
The CLI command dispatcher uses helper functions like `_workspace()` [retrokit/cli.py:53-57]() and `_tool()` [retrokit/cli.py:48-50]() to validate workspace integrity and interact with standalone tools.

```mermaid
graph TD
    CLI["retrokit CLI (cli.py)"] -->|cmd_analyze| WS_CHECK["wsp.is_workspace(path)"]
    WS_CHECK -->|Valid| LOAD["wsp.load(path)"]
    WS_CHECK -->|Invalid| NEW["_new_workspace(a)"]
    NEW -->|Writes| STATE["retrokit.json"]
    LOAD -->|Reads| STATE
    
    CLI -->|_tool(name, args)| P["paths.tool_cmd(name)"]
    P -->|Executes via sys.executable -E| TOOLS["retrokit/tools/*"]

    style CLI fill:#none,stroke:#000,stroke-width:1px
    style STATE fill:#none,stroke:#000,stroke-width:1px
    style TOOLS fill:#none,stroke:#000,stroke-width:1px
```
Sources: [retrokit/cli.py:48-58](), [retrokit/paths.py:19-22]()

---

## Sources
* [retrokit/cli.py:48-78]()
* [retrokit/paths.py:1-22]()

---

# Page: Standalone Tools (retrokit/tools)

# Standalone Tools (retrokit/tools)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/paths.py](retrokit/paths.py)
- [retrokit/tools/le.py](retrokit/tools/le.py)
- [retrokit/tools/match_names.py](retrokit/tools/match_names.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



The `retrokit/tools/` directory contains a suite of standalone Python helper scripts designed for low-level binary inspection, format decoding (RNC compression, FLIC animations, LE/LX linear executables), calling convention detection, and cross-version name propagation. These tools operate independently of Ghidra, enabling fast iteration, scripting, and offline analysis. The main `retrokit` CLI invokes these scripts by shelling into them using isolated interpreter configurations.

Sources: `retrokit/paths.py:1-22](), [retrokit/tools/le.py:1-12](), [retrokit/tools/match_names.py:1-37]()`

---

## Tool Execution and CLI Integration Architecture

The `retrokit` command-line interface interacts with the scripts in `retrokit/tools/` through helper functions defined in `retrokit/paths.py`. Specifically, `tool_cmd(name)` builds an execution vector using `sys.executable` with the `-E` flag, ensuring environment variables do not corrupt tool execution while retaining access to third-party dependencies such as `capstone`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CLI Dispatcher"] --> B["Tool Command Resolver"]
        B --> C["Standalone Python Script"]
    end
    subgraph "Code Entity Space"
        D["retrokit.paths.tool_cmd(name)"] --> E["sys.executable -E"]
        E --> F["retrokit/tools/le.py"]
        E --> G["retrokit/tools/match_names.py"]
        E --> H["retrokit/tools/flic.py"]
        E --> I["retrokit/tools/rnc.py"]
    end
    A -.-> D
    C -.-> F
    C -.-> G
    C -.-> H
    C -.-> I
```

Sources: `retrokit/paths.py:15-22](), [tests/test_tools.py:39-43]()`

---

## Binary Inspection and Parsing: `le.py`

`le.py` implements a minimal reader for LE (Linear Executable) and LX formats used by DOS/4GW games. It maps linear addresses directly to raw file bytes, bypassing Ghidra when developers need to read constant tables or data structures that the decompiler cannot type.

### Core Implementation
* **`find_le()`**: Locates the LE/LX header offset within plain executables or DOS/4G bound binaries (`BW`-bound EXEs), resolving the MZ base header [retrokit/tools/le.py:18-54]().
* **Object Mapping**: Parses the object table (`obj_tab`) and page map (`page_map`) to reconstruct virtual memory segments into memory buffers (`mem`) [retrokit/tools/le.py:56-88]().
* **CLI Commands**: Provides subcommands including `info`, `dump`, `rec` (record tables), `s16`, and `s32` for inspecting memory spaces [retrokit/tools/le.py:95-122]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw LE Binary"] --> B["Header Locator"]
        B --> C["Object & Page Table Parser"]
        C --> D["Virtual Memory Map"]
    end
    subgraph "Code Entity Space"
        E["find_le()"] --> F["objs list"]
        F --> G["obj_bytes(i)"]
        G --> H["mem dictionary"]
        H --> I["read(addr, n)"]
    end
    A -.-> E
    C -.-> F
    D -.-> H
```

Sources: `retrokit/tools/le.py:1-122]()`

---

## Cross-Version Name Propagation: `match_names.py`

`match_names.py` transfers function and data names from an analyzed LE executable (`A`) to a related binary (`B`, such as a sequel, patch, or alternate version). It relies on multiple weighted signals evaluated to a fixpoint.

### Matching Signals
1. **Exact**: Identical code bytes with LE fixup fields and `rel32` call/jmp targets masked, verified for hash uniqueness in both executables [retrokit/tools/match_names.py:44-50]().
2. **Strings**: Identical set of referenced string literals, checked for uniqueness with a fuzzy ratio sanity check [retrokit/tools/match_names.py:44-50]().
3. **Graph**: Neighborhood alignment of matched pairs, pairing callers and callees by mutual instruction stream similarity (`difflib`) [retrokit/tools/match_names.py:44-50]().
4. **Anchors**: Pairing unmatched functions via shared anchors (mapped data globals, matched callers/callees) combined with instruction similarity [retrokit/tools/match_names.py:44-50]().
5. **Fuzzy**: Global mutual best similarity fallback using Capstone disassembly and normalized instruction tokens [retrokit/tools/match_names.py:44-50]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Source Executable A"] --> B["Prog Analysis A"]
        C["Target Executable B"] --> D["Prog Analysis B"]
        B --> E["Multi-Tier Matcher"]
        D --> E
        E --> F["Name & Data Transfer"]
    end
    subgraph "Code Entity Space"
        B -.-> G["Prog.__init__(exe, decomp)"]
        D -.-> G
        G -.-> H["Image class / le.py"]
        G -.-> I["capstone.Cs disassembly"]
        E -.-> J["difflib.SequenceMatcher"]
    end
```

Sources: `retrokit/tools/match_names.py:1-151]()`

---

## Compression and Media Format Tools: `rnc.py` and `flic.py`

### `rnc.py` (RNC ProPack)
Provides routines for handling ProPack compressed data streams, featuring built-in CRC-16 (ARC) checksum verification and header validation (`is_rnc`) to unpack resource files commonly found in 1990s PC titles [tests/test_tools.py:75-83]().

### `flic.py` (FLI/FLC Animations)
Decodes Autodesk FLIC animation files. The `Flic` class parses file headers, calculates frame rates (scaling 6-bit VGA color palettes to standard RGB), and iterates through animation chunks such as color maps, delta compression blocks, and direct copy frames [tests/test_tools.py:54-73]().

Sources: `tests/test_tools.py:24-25, 54-83]()`

---

## Additional Helper Scripts Catalog

Beyond `le.py`, `match_names.py`, `rnc.py`, and `flic.py`, `retrokit/tools/` includes several targeted utilities:

* **`detect_cc.py`**: Analyzes calling conventions and prologues for functions.
* **`showfn`**: Quick inspection utility for function boundaries and metadata.
* **`find_entries`**: Discovers entry points and startup stubs.
* **`find_tables`**: Locates pointer tables and jump tables in raw binaries.
* **`module_map`**: Maps module layout, segments, and imports.
* **`strings_scan.py`**: Scans binary sections for embedded ASCII/Unicode strings.

Sources: `tests/test_tools.py:1-114]()`

---

# Page: Media and Compression Conversion

# Media and Compression Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/knowledge/libraries.json](retrokit/knowledge/libraries.json)
- [retrokit/libs.py](retrokit/libs.py)
- [retrokit/media.py](retrokit/media.py)
- [tests/fixtures/win32/src/media.c](tests/fixtures/win32/src/media.c)
- [tests/test_media.py](tests/test_media.py)

</details>



The purpose and scope of this subsystem is to convert proprietary and obsolete audio, video, and compression formats from 1993–2010 DOS and Win32 games into modern standard formats (`.mid`, `.wav`, `.mp4`). These routines are orchestrated by the `retrokit convert` command-line interface, which relies on converters implemented in `retrokit/media.py` and external utility integrations [retrokit/media.py:1-25](), [retrokit/knowledge/libraries.json:58]().

---

## 1. Conversion Architecture and Dispatch

The media subsystem identifies files by examining their internal content signatures (magic bytes and structural chunks) rather than relying on file extensions [retrokit/media.py:5-11](). When a user invokes `retrokit convert FILE|DIR`, the dispatcher scans the target, determines the file type, and routes it to the appropriate parsing or conversion pipeline.

```mermaid
graph TD
    CLI["CLI Command: retrokit convert"] --> Scan["media.scan() / media.kind()"]
    Scan -->|XMIDI| XMI["media.xmi_to_midi()"]
    Scan -->|HMI| HMI_C["media.hmi_to_midi()"]
    Scan -->|HMP| HMP_C["media.hmp_to_midi()"]
    Scan -->|VOC| VOC_C["media.voc_to_wav()"]
    Scan -->|Smacker/Bink/FLIC| FF["subprocess.run(ffmpeg)"]
```
*Sources: [retrokit/media.py:1-25](), [tests/test_media.py:130-143]()*

---

## 2. Audio Converters (XMIDI, HMI, HMP, and VOC)

### XMIDI Conversion (`.XMI`)
XMIDI files, commonly used by Miles Sound System (`AIL`) and MIDPAK, are structured as IFF containers (`FORM XDIR` or `FORM XMID`) containing `EVNT` chunks [retrokit/media.py:12-16](), [retrokit/knowledge/libraries.json:58](). 
- **Delays and Events:** XMIDI event data lacks running status. Time delays are calculated as the sum of consecutive bytes below `0x80` [retrokit/media.py:12-14]().
- **Note Off and Duration:** Note-on events (`0x9x`) carry their duration as a variable-length quantity (VLQ) rather than a separate note-off command [retrokit/media.py:12-14](). The converter translates these into absolute-timed MIDI events using a priority queue (`heapq`) and constructs standard MIDI tracks via `Track` and `midi_file()` [retrokit/media.py:36-157]().
- **Tempo:** Original XMIDI tempo events are dropped, and the output MIDI file is standardized to a fixed tempo at 60 ticks per quarter note (120 bpm) [retrokit/media.py:14-16]().

### HMI and HMP Conversions
- **HMI (HMI SOS):** Identified by the song header `HMI-MIDISONG061595` [retrokit/media.py:17-20](). Tracks start with `HMI-MIDITRACK`, and proprietary loop/branch markers (`0xFE` events) are skipped during conversion [retrokit/media.py:17-20]().
- **HMP (HMI SOS):** Identified by `HMIMIDIP` (with variant marker `013195`), containing little-endian VLQ delta times and standard MIDI event payloads [retrokit/media.py:21-24]().

### VOC to WAV Conversion
Creative Voice Files (`.VOC`) are parsed to extract raw PCM audio blocks (such as 8-bit unsigned PCM) and re-containerized into standard RIFF WAV files via `voc_to_wav()` using Python's `wave` module [retrokit/media.py:9(), 31(), 115-127](), [tests/test_media.py:115-128]().

```mermaid
graph TD
    Data["Raw XMIDI Bytes"] --> Seq["media.xmi_sequences()"]
    Seq --> Walk["IFF Parser _iff()"]
    Walk --> Evnt["EVNT Chunk Data"]
    Evnt --> Convert["media.xmi_to_midi()"]
    Convert --> TrackObj["media.Track()"]
    TrackObj --> Sort["heapq.heappush / sorted()"]
    Sort --> MidiBuild["media.midi_file()"]
```
*Sources: [retrokit/media.py:36-185](), [tests/test_media.py:53-114]()*

---

## 3. Video Conversion and FFmpeg Integration

Proprietary video containers from the DOS and early Win32 eras—such as Smacker (`.SMK`), Bink (`.BIK`), and Autodesk Animator animations (`.FLI`/`.FLC`)—are converted by shelling out to an external `ffmpeg` installation [retrokit/media.py:10-11](). 
- **Smacker / Bink:** RAD Game Tools formats [retrokit/knowledge/libraries.json:148, 177]() are decoded directly to modern MP4 containers when `ffmpeg` is available in the environment path.
- **FLIC Support:** Handled via helper procedures mapping legacy 8-bit palettised animations to modern video streams [retrokit/media.py:10-11]().

*Sources: [retrokit/media.py:1-11](), [retrokit/knowledge/libraries.json:148, 177]()*

---

## 4. RNC ProPack Compression

Rob Northen Compression (RNC ProPack methods 1 and 2) is a common packing algorithm used in period DOS executables, resource archives, and data files. Retrokit provides helper utilities in `retrokit/tools` and core decoding modules to unpack RNC-compressed sections during binary inspection and unpacking workflows.

*Sources: [retrokit/tools/rnc.py]() (referenced in table of contents / architecture)*

---

# Page: Binary Format Analysis

# Binary Format Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/formats.py](retrokit/formats.py)
- [retrokit/mcp_server.py](retrokit/mcp_server.py)
- [tests/test_formats.py](tests/test_formats.py)

</details>



## Purpose and Scope

The binary format analysis subsystem of `retrokit` is responsible for identifying, validating, and parsing executable files prior to or independently of headless Ghidra ingestion. Located primarily in `[retrokit/formats.py]()`, this module inspects raw binary images to determine target architectures, detect DOS extenders [retrokit/formats.py:14-21](), compile toolchains [retrokit/formats.py:22-28](), parse Microsoft Visual C++ Rich headers [retrokit/formats.py:51-68](), and parse LE/LX Linear Executable object maps [retrokit/formats.py:150-168](). 

As a parent wiki page, this section provides a high-level architectural overview of how format identification feeds the broader reverse-engineering pipeline. For deep technical specifications, consult the dedicated child pages:
- LE/LX Linear Executables and the Ghidra Loader: See [#3.1]()
- Win32 PE: Rich Headers, RTTI and COM: See [#3.2]()
- Packer and Protection Detection: See [#3.3]()

Sources: `[retrokit/formats.py:1-168]()`, `[tests/test_formats.py:1-84]()`

---

## Architecture Overview

When a binary image enters the toolkit, `[retrokit/formats.py]()` evaluates headers to route the file to the correct analysis pipeline. The process distinguishes between linear DOS extenders (LE/LX) and Windows Portable Executables (PE), handling complex binding wrappers such as DOS/4G "BW" chains `[retrokit/formats.py:118-147]()`.

Title: "Format Identification Workflow"
```mermaid
graph TD
    Input["BinaryImageBytes"] --> Identify["formats.identify(path)"]
    Identify --> CheckLE{"find_le(d)?"}
    CheckLE -- "Found LE/LX" --> LEModel["formats.LinearExecutable"]
    CheckLE -- "Not LE/LX" --> CheckPE{"PE Header Check"}
    CheckPE -- "Valid PE" --> PERich["formats.rich_header & msvc_version"]
    CheckPE -- "Unknown/Other" --> Fallback["Plain MZ or NE Fallback"]
    
    LEModel --> CodeSpaceLE["retrokit/formats.py:find_le"]
    PERich --> CodeSpacePE["retrokit/formats.py:rich_header"]

    style Input fill:#f9f,stroke:#333,stroke-width:2px
    style LEModel fill:#dfd,stroke:#333,stroke-width:2px
    style PERich fill:#dfd,stroke:#333,stroke-width:2px
```
Sources: `[retrokit/formats.py:118-168]()`

---

## LE/LX Linear Executables and DOS Extenders

For 1993–2000 era DOS games running in protected mode, executables often employ the Linear Executable (LE/LX) format wrapped in a DOS MZ stub. `retrokit` implements a pure Python parser in `[retrokit/formats.py:150-168]()` that maps linear addresses shown by Ghidra back to exact file offsets without requiring Ghidra to be running.

The module recognizes common DOS extenders via signature matching against strings embedded in the stub `[retrokit/formats.py:14-21]()`:
- `DOS/32A` `[retrokit/formats.py:15-15]()`
- `PMODE/W` `[retrokit/formats.py:16-16]()`
- `CauseWay` `[retrokit/formats.py:17-17]()`
- `WDOSX` `[retrokit/formats.py:18-18]()`
- `Phar Lap` `[retrokit/formats.py:19-19]()`
- `DOS/4GW` `[retrokit/formats.py:20-20]()`

For comprehensive documentation on LE/LX object mapping, cspecs, and custom Ghidra loader extensions, see [LE/LX Linear Executables and the Ghidra Loader](#3.1).

Sources: `[retrokit/formats.py:14-21]`, `[retrokit/formats.py:118-168]()`

---

## Win32 PE Identification and Rich Headers

For 32-bit Windows binaries (Win32 PE), `retrokit` extracts compiler metadata, linker versions, and toolchain provenance using the MSVC Rich Header parser `[retrokit/formats.py:51-68]()`. 

Title: "PE Metadata and Rich Header Extraction"
```mermaid
graph TD
    PEFile["PEFileBytes"] --> ReadHeaders["formats.rich_header(d, lfanew)"]
    ReadHeaders --> DecodeDanS["DecryptDanSKey"]
    DecodeDanS --> ExtractProds["ExtractProductIdsAndBuilds"]
    ExtractProds --> MapVersion["formats.msvc_version(rich)"]
    MapVersion --> CodeMatch["MS_BUILDS & MS_PRODIDS Lookup"]

    style PEFile fill:#f9f,stroke:#333,stroke-width:2px
    style MapVersion fill:#dfd,stroke:#333,stroke-width:2px
    style CodeMatch fill:#dfd,stroke:#333,stroke-width:2px
```

The build numbers and product IDs extracted from the Rich header are mapped to specific Visual Studio toolchains (`[retrokit/formats.py:34-48]`). For example, product IDs `>= 0x5a` identify Visual C++ versions from VS .NET 2003 onwards `[retrokit/formats.py:78-81]()`.

For details on Run-Time Type Information (RTTI) recovery, vtable layout parsing, and COM interface type propagation, see [Win32 PE: Rich Headers, RTTI and COM](#3.2).

Sources: `[retrokit/formats.py:34-89]()`

---

## Packer, Protection, and Entropy Analysis

`retrokit` includes heuristics to flag compressed sections, custom packers, or digital rights management stubs (such as SteamStub) prior to deep analysis `[tests/test_formats.py:56-71]()`.

| Detection Type | Target Mechanism | Code Reference |
| -------------- | ---------------- | -------------- |
| **Entropy Heuristics** | High randomness in code/data sections indicating packing or encryption | `[tests/test_formats.py:67-71]()` |
| **SteamStub Detection** | Identifies bind sections and entry points situated in the final section | `[tests/test_formats.py:60-66]()` |
| **Header Integrity** | Raises `FormatError` on malformed object tables or out-of-bounds RVAs | `[tests/test_formats.py:72-81]()` |

For details on how warning flags are surfaced during `retrokit info` and `retrokit analyze`, see [Packer and Protection Detection](#3.3).

Sources: `[tests/test_formats.py:43-81]()`

---

# Page: LE/LX Linear Executables and the Ghidra Loader

# LE/LX Linear Executables and the Ghidra Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/le-loader/README.md](retrokit/le-loader/README.md)
- [retrokit/le-loader/data/languages/x86watcom.cspec](retrokit/le-loader/data/languages/x86watcom.cspec)
- [retrokit/le-loader/src/main/java/retrokit/le/LinearExecutableLoader.java](retrokit/le-loader/src/main/java/retrokit/le/LinearExecutableLoader.java)
- [retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java](retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java)
- [retrokit/loader.py](retrokit/loader.py)
- [tests/check_loader.py](tests/check_loader.py)

</details>



## Purpose and Scope
This page details the binary format analysis and Ghidra loader implementation for 32-bit Linear Executable (`LE`) and OS/2 Linear Executable (`LX`) modules within `retrokit`. It covers the image parsing model, the `retrokit-le-loader` Java extension, Open Watcom compiler specifications (`cspecs`), DOS extender compatibility, and the automated installation and validation pipeline.

Sources: `[retrokit/le-loader/README.md:1-26]()`, `[retrokit/le-loader/src/main/java/retrokit/le/LinearExecutableLoader.java:42-54]()`

---

## 1. Linear Executable Architecture and DOS Extenders
Linear Executables (`LE` / `LX`) are 32-bit flat address space binaries common in 1993–2000 DOS games and OS/2 applications. `retrokit` targets several key variants:
- **DOS Extenders**: Programs running under DOS/4GW, DOS/32A, PMODE/W, and CauseWay (`[retrokit/le-loader/README.md:5-7]()`).
- **Bound Files**: DOS/4G "BW"-bound files featuring an old-style `MZ` stub, a `BW` header chain, and a secondary `MZ` header whose `e_lfanew` points to the `LE` header (`[retrokit/le-loader/README.md:5-7]`, `[retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java:19-22]()`).
- **OS/2 Modules & VxDs**: OS/2 `LX` modules with ordinal/name imports and Windows Virtual Device Drivers (`[retrokit/le-loader/README.md:8-10]()`).

```mermaid
graph TD
    A["MZStub"] -->|e_lfanew or BW Chain| B["LinearImage.locate()"]
    B --> C["LE/LX Header"]
    C --> D["ObjectTable"]
    C --> E["PageMap"]
    C --> F["FixupRecords"]
    D --> G["MemoryBlock .objectN"]
    E --> H["Object Bytes"]
    F --> I["Relocation Table APPLIED"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for image location and parsing.*

Sources: `[retrokit/le-loader/README.md:1-17]()`, `[retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java:19-22]()`, `[retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java:129-163]()`

---

## 2. Python Image Model (`LinearImage`)
The `LinearImage` class provides an independent parser for `LE`/`LX` headers, object tables, page maps, fixups, and entry points, decoupled from Ghidra's internal APIs (`[retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java:14-23]()`).

### Core Data Structures
- `ObjectEntry`: Represents loadable objects with virtual size, base address, flags (`OBJ_READ`, `OBJ_WRITE`, `OBJ_EXEC`, `OBJ_ZEROFILL`), and page ranges (`[retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java:38-46]()`).
- `PageEntry`: Maps file offsets, storage size, and page types (legal, iterated, zero-filled, etc.) (`[retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java:48-52]()`).
- `Fixup`: Stores page associations, source types (`SRC_BYTE`, `SRC_OFFSET32`, `SRC_SELFREL32`), target types (`TGT_INTERNAL`, `TGT_IMPORT_ORDINAL`, `TGT_ENTRY`), offsets, and additives (`[retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java:54-66]()`).

Sources: `[retrokit/le-loader/src/main/java/retrokit/le/LinearImage.java:23-118]()`

---

## 3. Ghidra Java Loader Extension (`le-loader`)
The Ghidra loader extension is implemented by `LinearExecutableLoader`, extending `AbstractProgramWrapperLoader` (`[retrokit/le-loader/src/main/java/retrokit/le/LinearExecutableLoader.java:54-70]()`). 

### Execution Workflow in `Mapper`
The nested `Mapper` class coordinates the mapping process (`[retrokit/le-loader/src/main/java/retrokit/le/LinearExecutableLoader.java:141-176]()`):
1. **Object Allocation**: Iterates over `LinearImage.ObjectEntry`, creating memory blocks named `.objectN` with appropriate read/write/execute permissions (`[retrokit/le-loader/README.md:12-16]()`, `[retrokit/le-loader/src/main/java/retrokit/le/LinearExecutableLoader.java:158-174]()`).
2. **Fixup Application**: Resolves internal and external fixups, writing modified pointer values into memory and recording them as Ghidra `Relocation` entries with status `APPLIED` (`[retrokit/le-loader/README.md:12-16]`, `[retrokit/le-loader/src/main/java/retrokit/le/LinearExecutableLoader.java:171-175]()`).
3. **Overlay Mapping**: Maps the raw file as an overlay block `.image` containing typed headers (`[retrokit/le-loader/README.md:12-16]()`).

```mermaid
graph TD
    A["LinearExecutableLoader.load()"] --> B["LinearImage(ByteProvider)"]
    B --> C["Mapper.run()"]
    C --> D["MemoryBlockUtils.createBlock() .objectN"]
    C --> E["applyFixups()"]
    E --> F["program.getRelocationTable().add()"]
    C --> G["Map Raw File .image"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Code Entity Space execution flow for `LinearExecutableLoader` and `Mapper`.*

Sources: `[retrokit/le-loader/src/main/java/retrokit/le/LinearExecutableLoader.java:42-176]()`

---

## 4. Compiler Specs and Calling Conventions (`cspecs`)
The package ships specialized Open Watcom compiler specifications under `data/languages/x86watcom.cspec` (`[retrokit/le-loader/README.md:18-19]`, `[retrokit/le-loader/data/languages/x86watcom.cspec:4-23]()`):
- `__watcall_stack` (`-3s` / `-5s`): Stack-based convention where all arguments are pushed right-to-left, caller cleans up stack (`[retrokit/le-loader/data/languages/x86watcom.cspec:6-9]()`).
- `__watcall` (`-3r` / `-5r`): Register convention passing up to four 1–4 byte arguments in `EAX`, `EDX`, `EBX`, `ECX` (`[retrokit/le-loader/data/languages/x86watcom.cspec:12-15]()`).

Sources: `[retrokit/le-loader/data/languages/x86watcom.cspec:1-198]()`

---

## 5. Loader Installation and Registration (`loader.py`)
Management of the LE/LX loader build and registration is handled via `retrokit/loader.py` (`[retrokit/loader.py:1-117]()`):
- `build()`: Compiles Java sources against Ghidra framework and feature JARs using `javac` and packages them into `retrokit-le-loader.jar` (`[retrokit/loader.py:31-73]()`).
- `register_cspecs()`: Copies Watcom cspecs into Ghidra's `x86` language directory and idempotently inserts them into `x86.ldefs` following the Borland C++ entry (`[retrokit/loader.py:76-98]()`).
- `install()`: Orchestrates building, copying into `<ghidra>/Ghidra/Extensions/retrokit-le-loader`, and cspec registration (`[retrokit/loader.py:100-117]()`).

Sources: `[retrokit/loader.py:1-117]()`

---

## 6. Testing and Verification (`check_loader.py`)
Loader correctness is validated by `tests/check_loader.py` (`[tests/check_loader.py:1-40]()`):
- Imports built LE/LX test fixtures headlessly using `DumpLoadedImage.java` (`[tests/check_loader.py:28-36]()`).
- Compares generated memory blocks, relocations, entry points, and imports against the independent Python model (`retrokit.formats.LinearExecutable`) or another loader instance (`[tests/check_loader.py:36-71]()`).

Sources: `[tests/check_loader.py:1-92]()`

---

# Page: Win32 PE: Rich Headers, RTTI and COM

# Win32 PE: Rich Headers, RTTI and COM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/coff.py](retrokit/coff.py)
- [retrokit/ghidra_scripts/PropagateComTypes.java](retrokit/ghidra_scripts/PropagateComTypes.java)
- [retrokit/rtti.py](retrokit/rtti.py)
- [scripts/gen_com.py](scripts/gen_com.py)
- [tests/test_win32.py](tests/test_win32.py)

</details>



The scope of this page covers binary identification and structural analysis of Win32 PE (Portable Executable) files within `retrokit`. This includes parsing MSVC Rich headers, recovering C++ Run-Time Type Information (RTTI) classes and vtables via `retrokit/rtti.py` [], propagating COM and DirectX types through Ghidra pcode analysis via `retrokit/ghidra_scripts/PropagateComTypes.java` [], generating COM header knowledge via `scripts/gen_com.py` [], and extracting static signatures from MSVC COFF `.lib` archives via `retrokit/coff.py` [].

---

## 1. PE Identification and MSVC Rich Headers

Binary format validation begins by inspecting the DOS header magic (`MZ`), reading the PE header offset at e_lfanew (`0x3c`), and verifying the signature `PE\0\0`. For PE32 binaries, the optional header magic must equal `0x10b` (32-bit PE).

MSVC compilers embed a "Rich header" between the DOS stub and the PE header. This encrypted structure contains a XOR key followed by packed DWORD tuples identifying the toolchain components (compiler versions, assembler versions, and build numbers) used to build the binary.

### Key Data Structures and Functions
- `rtti.Image`: Maps PE sections at their virtual addresses to facilitate raw-to-RVA translation and safe memory reads (`u32`, `cstr`, `is_code`, `is_data`).
- Section parsing flags: Identifies executable sections (`0x20000020` / `IMAGE_SCN_CNT_CODE`) versus read-only/data sections (`0x40000040`).

Sources: `retrokit/rtti.py:21-69`, `tests/test_win32.py:20-42`

---

## 2. RTTI Class and Vtable Recovery (`rtti.py`)

When compiling polymorphic C++ classes with RTTI enabled (`/GR`), MSVC embeds type descriptors, complete object locators, and class hierarchy metadata into read-only data sections (`.rdata`). The module `retrokit/rtti.py` parses these structures directly from the binary without requiring Ghidra runtime initialization.

### RTTI Structure Layout
1. **TypeDescriptor**: Contains a pointer to the VFTable, a spare field, and a null-terminated decorated type name (e.g., `.?AVClass@@`).
2. **CompleteObjectLocator (COL)**: Contains signature flags, constructor offset, displacement offset, a pointer to the `TypeDescriptor`, and a pointer to the `ClassHierarchyDescriptor`.
3. **ClassHierarchyDescriptor (CHD)**: Specifies base class attributes, the total count of base classes, and a pointer to the base class descriptor array.
4. **BaseClassDescriptor (BCD)**: Points to a base class `TypeDescriptor` and defines containment metrics and PMD (pointer-to-member displacement) data.

Vtables are preceded immediately in memory by a pointer pointing directly to the class's `CompleteObjectLocator`.

```mermaid
graph TD
    A["ImageBinary"] --> B["rtti.scan(data)"]
    B --> C["rtti.Image(data)"]
    C --> D["FindTypeDescriptors"]
    C --> E["FindCompleteObjectLocators"]
    D --> F["rtti.class_name"]
    E --> G["ExtractVtablesAndMethods"]
    F --> H["BaseClassesAndHierarchy"]
    G --> I["rtti.name_proposals"]
    H --> I
    I --> J["VftableLabelsAndGhidraSymbols"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: RTTI scanning and class recovery workflow mapping binary sections to `rtti.py` data structures.*

### Demangling and Name Recovery
The function `rtti.class_name(decorated)` decodes MSVC decorated symbols into readable namespace formats:
- `.?AVCPlayer@@` becomes `CPlayer`
- `.?AVInner@Outer@@` becomes `Outer::Inner`
- Templates retain their mangled form for manual inspection.

The function `rtti.name_proposals(classes, functions)` generates proposal lists assigning `vftable_<Class>` labels (`V` confidence) and virtual method names (`Class_vfunc_N`, `G` confidence) to addresses.

Sources: `retrokit/rtti.py:1-170`, `tests/test_win32.py:44-89`

---

## 3. COM and DirectX Type Propagation (`PropagateComTypes.java` & `gen_com.py`)

Win32 DirectX and COM games rely heavily on Component Object Model interfaces accessed through vtables (e.g., `(**(code **)(*g_dd + 0x18))(...)`). Ghidra's default decompiler does not automatically recognize these vtable structures. `retrokit` solves this using two integrated components: `scripts/gen_com.py` and `retrokit/ghidra_scripts/PropagateComTypes.java`.

### DirectX Header Generation (`gen_com.py`)
`scripts/gen_com.py` parses standard MinGW/MSVC headers (`ddraw.h`, `dsound.h`, `dinput.h`, `d3d9.h`, etc.) to produce simplified C declarations (`retrokit/knowledge/win32/directx.h`). It retains interface layouts, method order, and parameter types (preserving interface pointers while replacing complex pointers with `void *` and scalars with 32-bit integers).

### Type Propagation Pipeline (`PropagateComTypes.java`)
The headless Ghidra script `PropagateComTypes` executes iterative rounds of decompiler analysis to propagate COM interface types through local and global variables:

```mermaid
graph TD
    A["ExternalImportSeeds"] -->|ProducesInterface| B["PropagateComTypes.run()"]
    B --> C["DecompileCallerFunctions"]
    C --> D["PcodeOpASTWalk"]
    D -->|CallOrCallInd| E["SignatureOfOperation"]
    E --> F["ExtractInterfaceOutParameters"]
    F --> G["TypeGlobalOrStackSymbol"]
    G --> H["WriteOverrideAndRecompile"]
    H -->|RoundsIterate| C

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: COM type propagation rounds executed by `PropagateComTypes.java` over Ghidra high functions.*

### Key Methods in `PropagateComTypes.java`
- `stdcallMethods()`: Iterates through all data structures ending in `Vtbl` and forces the `__stdcall` calling convention on member function pointers [retrokit/ghidra_scripts/PropagateComTypes.java:88-108].
- `process(Function f, HighFunction hf)`: Walks pcode operations (`CALL` and `CALLIND`), identifies out-parameters receiving interface pointers, and updates global memory locations or stack symbols with pointer types (`PointerDataType`) [retrokit/ghidra_scripts/PropagateComTypes.java:111-176].

Sources: `retrokit/ghidra_scripts/PropagateComTypes.java:1-378`, `scripts/gen_com.py:1-126`

---

## 4. COFF Library Signatures (`coff.py`)

To identify standard library functions statically linked into Win32 PE binaries, `retrokit/coff.py` parses Microsoft COFF library archives (`.lib` files packaged in Unix `ar` archive format).

### Extraction and Undecoration Workflow
- `coff.members(data)` parses archive member headers and handles long file name lookup tables (`//`) [retrokit/coff.py:34-53].
- `coff.object_sigs(obj, module)` iterates through i386 COFF object sections, strips bytes covered by relocations (`MASK`), and identifies direct calls (`REL32` to external symbols) [retrokit/coff.py:56-119].
- `coff.msvc_name(sym)` undecorates C/C++ symbol names:
  - `_strlen` $\rightarrow$ `strlen`
  - `_Sleep@4` $\rightarrow$ `Sleep`
  - `??2@YAPAXI@Z` $\rightarrow$ `operator_new`
  - Special internal symbols (`?`, `__imp_`, `$`) are filtered out [retrokit/coff.py:22-32].

Sources: `retrokit/coff.py:1-129`, `tests/test_win32.py:90-143`

---

# Page: Packer and Protection Detection

# Packer and Protection Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/formats.py](retrokit/formats.py)
- [retrokit/mcp_server.py](retrokit/mcp_server.py)
- [retrokit/pipeline.py](retrokit/pipeline.py)
- [tests/test_formats.py](tests/test_formats.py)

</details>



## Purpose and Scope

The packer and protection detection subsystem identifies whether a target binary is packed, encrypted, or wrapped with digital rights management (DRM) or anti-tamper stubs before full headless Ghidra analysis commences. By inspecting section characteristics, calculating section entropy, and recognizing known stub signatures (such as SteamStub or custom protectors), `retrokit` surfaces critical warnings during the triage (`retrokit info`) and analysis (`retrokit analyze`) phases. This prevents wasted compute cycles on un-unpacked code and warns the reverse engineer about obfuscated control flows.

Sources: `retrokit/pipeline.py:159-164` [retrokit/pipeline.py](), `tests/test_formats.py:1-71` [tests/test_formats.py]()

---

## Entropy Heuristics and Randomness Metrics

Packed and encrypted payloads exhibit high Shannon entropy compared to standard compiled machine code. The protection analysis mechanism evaluates individual section byte arrays to flag abnormalities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawBinaryPayload"] --> B["SectionEntropyEvaluation"]
        B --> C["HighRandomnessDetection"]
    end
    subgraph "CodeEntitySpace"
        C --> D["formats.protection()"]
        D --> E["tests/test_formats.py:test_encrypted_code"]
    end
```
Sources: `retrokit/pipeline.py:159-164` [retrokit/pipeline.py](), `tests/test_formats.py:67-71` [tests/test_formats.py]()

When a section's bit-pattern randomness exceeds standard compiler output thresholds (such as random byte distributions produced by LZ/entropy packers), `formats.protection()` appends an entropy warning to the analysis log. This flags sections that likely require dynamic unpacking or manual script assistance before structural decompiler passes can succeed.

Sources: `retrokit/pipeline.py:160-164` [retrokit/pipeline.py](), `tests/test_formats.py:67-71` [tests/test_formats.py]()

---

## Packer Section and Stub Signatures

Beyond statistical entropy, `retrokit` recognizes specific structural anomalies and signature patterns associated with period-correct distribution wrappers and digital distribution platforms.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BinarySectionInspection"] --> B["LastSectionAnalysis"]
        B --> C["SteamStubIdentification"]
    end
    subgraph "CodeEntitySpace"
        C --> D["formats.protection()"]
        D --> E["tests/test_formats.py:test_steamstub"]
    end
```
Sources: `tests/test_formats.py:60-66` [tests/test_formats.py]()

Common heuristics implemented include:
* **Entry Point in Last Section**: Many packers or wrappers (such as SteamStub) place their unpacking entry point inside an appended or final section (e.g., `.bind`) rather than standard primary code sections like `.text`.
* **Signature Strings and Stub Markers**: Detection routines match specific byte patterns or section naming conventions against known distribution wrappers.

Sources: `tests/test_formats.py:60-66` [tests/test_formats.py]()

---

## Pipeline Warnings and CLI Integration

During workspace initialization and the entry point of `retrokit/pipeline.py`, file buffers are read directly to evaluate protection metrics prior to launching the headless Ghidra engine.

```mermaid
graph TD
    A["workspace.run"] --> B["formats.protection"]
    B --> C{"Protection Detected?"}
    C -->|Yes| D["Log WARNING to User"]
    C -->|No| E["Proceed to Pipeline Import"]
    D --> E
```
Sources: `retrokit/pipeline.py:159-164` [retrokit/pipeline.py]()

When protection vectors are identified, they are bound to the workspace state dictionary (`ws["protection"]`) and printed directly to standard output, providing immediate context regarding potential analysis obstacles.

Sources: `retrokit/pipeline.py:160-164` [retrokit/pipeline.py]()

---

# Page: Analysis Pipeline

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/ghidra.py](retrokit/ghidra.py)
- [retrokit/pipeline.py](retrokit/pipeline.py)

</details>



## Purpose and Scope

The analysis pipeline is the core orchestration engine of `retrokit`, responsible for driving headless Ghidra (`analyzeHeadless`) to analyze 32-bit DOS LE/LX and Win32 PE binaries [retrokit/pipeline.py:1-8](). It coordinates import procedures, custom compiler specifications, library matching, function discovery, prototype recovery, and final export steps [retrokit/pipeline.py:1-164]().

This is a parent page providing a high-level architectural overview. Detailed mechanics are delegated to the child pages:
- Ghidra Scripts Reference ([Ghidra Scripts Reference](#4.1))
- Calling Conventions and Prototype Recovery ([Calling Conventions and Prototype Recovery](#4.2))
- Export Artifacts and Re-export Loop ([Export Artifacts and Re-export Loop](#4.3))

---

## LE vs PE Pipeline Architecture

The pipeline bifurcates based on the target binary format:
- **LE/LX (Watcom-based DOS extenders)**: Uses a custom Linear Executable loader and Watcom compiler specifications (`watcom` or `watcomreg`). Functions are discovered from fixup targets, followed by extensive fix-up passes, parameter counting, prototype recovery, and export [retrokit/pipeline.py:3-4]().
- **Win32 PE (MSVC era)**: Uses Ghidra's built-in PE loader and standard auto-analysis. Functions are subsequently discovered at pointer-table targets and via code-scanning after padding (using `tools/find_entries.py`) until no new functions emerge [retrokit/pipeline.py:5-7]().

```mermaid
graph TD
    sub5["Workspace Config"] --> pipe["retrokit/pipeline.py:run()"]
    pipe -->|"Format: LE/LX"| le["LE Pipeline\nLinear Executable Loader + Watcom CSpecs"]
    pipe -->|"Format: PE"| pe["PE Pipeline\nStandard PE Loader + MSVC RTTI / Rich Headers"]
    le --> phases["Analysis Phases\nSignatures -> Entries -> Prototypes -> Export"]
    pe --> phases
    phases --> artifacts["Decomp Artifacts\nfunctions.csv, calls.txt, _decompiled.c"]

    classDef default stroke:#000,fill:#fff;
```
**Sources:** `retrokit/pipeline.py:1-26`, `retrokit/ghidra.py:8-15`

---

## Analysis Phases and Logging

Headless execution runs sequentially through structured phases, logging progress and errors via `retrokit/ghidra.py` [retrokit/ghidra.py:116-122](). The orchestration inspects logs using specific summary regular expressions to track execution success [retrokit/pipeline.py:23-25]().

| Phase | Description | Key Scripts / Modules |
| :--- | :--- | :--- |
| **Import & Setup** | Clears locks, configures project paths, and imports the binary with appropriate loader and compiler specs. | `retrokit/workspace.py`, `retrokit/ghidra.py` |
| **Library Identification** | Scans for known library signatures and injects known library prototypes. | `retrokit/sigs.py`, `retrokit/pipeline.py:library_names` |
| **Function Discovery** | Creates functions at entry points, fixups, or pointer tables. | `CreateFunctionsAtEntries.java`, `retrokit/pipeline.py:_entries_args` |
| **Prototype & Convention** | Applies stack conventions and recovers function prototypes using headers. | `ApplyStackConvention.java`, `RecoverPrototypes.java` |
| **Export** | Dumps CSV summaries, call graphs, strings, fixups, imports, and consolidated C code. | `retrokit/pipeline.py`, `ExportDecomp.java` |

**Sources:** `retrokit/pipeline.py:23-77`, `retrokit/ghidra.py:107-130`

---

## Child Pages

For granular technical details, refer to the following child sections:

- **[4.1] Ghidra Scripts Reference**: Comprehensive guide to Java scripts located in `ghidra_scripts/`, covering function discovery, string marking, prototype recovery, name application, and dumpers.
- **[4.2] Calling Conventions and Prototype Recovery**: Deep dive into `ApplyStackConvention`, `RecoverPrototypes`, Watcom cspecs, calling convention detection, and prototype injection from `knowledge/*.h`.
- **[4.3] Export Artifacts and Re-export Loop**: Detailed breakdown of `decomp/` outputs (`functions.csv`, `calls.txt`, `strings.txt`, `fixups.txt`, `imports.txt`, `_decompiled.c`), name proposals (`names_*.csv`), and the re-export workflow.

---

# Page: Ghidra Scripts Reference

# Ghidra Scripts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/ghidra_scripts/ApplyStackConvention.java](retrokit/ghidra_scripts/ApplyStackConvention.java)
- [retrokit/ghidra_scripts/CreateFunctionsAtEntries.java](retrokit/ghidra_scripts/CreateFunctionsAtEntries.java)
- [retrokit/ghidra_scripts/CreateFunctionsFromFixups.java](retrokit/ghidra_scripts/CreateFunctionsFromFixups.java)
- [retrokit/ghidra_scripts/DumpFixups.java](retrokit/ghidra_scripts/DumpFixups.java)
- [retrokit/ghidra_scripts/DumpLoadedImage.java](retrokit/ghidra_scripts/DumpLoadedImage.java)
- [retrokit/ghidra_scripts/RecoverPrototypes.java](retrokit/ghidra_scripts/RecoverPrototypes.java)
- [retrokit/knowledge/watcom_clib.h](retrokit/knowledge/watcom_clib.h)
- [tests/test_mcp.py](tests/test_mcp.py)

</details>



## Purpose and Scope

The `retrokit/ghidra_scripts/` directory contains custom Java automation scripts designed to run inside Ghidra’s headless analyzer engine (`analyzeHeadless`). These scripts bridge the gap between raw binary loading and deep semantic analysis for 1993–2010 32-bit DOS LE/LX and Win32 PE games. They handle tasks that Ghidra's default auto-analysis misses, such as discovering functions from data-segment pointer tables, recovering Watcom calling conventions from stack cleanup sequences, managing bottom-up prototype recovery via the decompiler, and dumping cross-references and fixups for external parsing.

Sources: [`retrokit/ghidra_scripts/CreateFunctionsAtEntries.java:1-35`](), [`retrokit/ghidra_scripts/CreateFunctionsFromFixups.java:1-14`](), [`retrokit/ghidra_scripts/ApplyStackConvention.java:1-23`](), [`retrokit/ghidra_scripts/RecoverPrototypes.java:1-24`]()

---

## Function Discovery Scripts

Watcom flat-model binaries and other DOS/Windows targets frequently store code entry points in data pointer tables (state machines, handler arrays, and dispatch tables) rather than direct call instructions. Ghidra's standard auto-analysis often fails to locate these routines. The repository provides specialized scripts to discover and instantiate functions from relocation fixups, entry point lists, and gap heuristics.

### CreateFunctionsAtEntries.java
`CreateFunctionsAtEntries.java` processes explicit entry addresses passed via command-line arguments or files (`@entries.txt`), and supports several advanced scanning modes:
* **`--fixup-insns`**: Iterates through applied 32-bit LE offset fixups (type 7). If a target points to an already-disassembled instruction not currently contained within any function, it promotes that instruction to a function start [rel: `retrokit/ghidra_scripts/CreateFunctionsAtEntries.java:10-16`].
* **`--fixup-code=LO-HI`**: Scans applied type-7 fixups whose targets lie within a specified code range `[LO, HI)` but whose sources originate outside it (identifying handler table entries embedded in data) [rel: `retrokit/ghidra_scripts/CreateFunctionsAtEntries.java:18-22`].
* **`--gap-prologues=LO-HI`**: Scans undefined byte runs within code ranges, skipping padding bytes (`00`, `90`, and Watcom's `87 DB` `xchg ebx,ebx`), and disassembles whenever a PUSH instruction (`50-57`) is encountered [rel: `retrokit/ghidra_scripts/CreateFunctionsAtEntries.java:24-29`].
* **`--split`**: Splits existing functions when trusted library signatures or starts overlap an outer function's body [rel: `retrokit/ghidra_scripts/CreateFunctionsAtEntries.java:31-34`].

### CreateFunctionsFromFixups.java
`CreateFunctionsFromFixups.java` automates the discovery of code pointer tables located in data objects. It parses the program's relocation table for 32-bit offset fixups pointing into executable memory blocks [rel: `retrokit/ghidra_scripts/CreateFunctionsFromFixups.java:48-82`]. It also implements `splitSwitchTables` to identify Watcom switch jump tables located in code objects, wiring jump table slots, marking case targets, and removing false functions created at case jump destinations [rel: `retrokit/ghidra_scripts/CreateFunctionsFromFixups.java:139-205`].

```mermaid
graph TD
    A["RelocationTable"] -->|RelocationIterator| B["CreateFunctionsFromFixups.java"]
    B -->|FilterType7| C["MemoryBlockExecutionCheck"]
    C -->|TargetInCode| D["splitSwitchTables"]
    D -->|IdentifyJumpTable| E["ClearListingAndCreateData"]
    D -->|CaseTargets| F["FilterCaseEntries"]
    F -->|ValidTarget| G["DisassembleCommand"]
    G -->|Success| H["CreateFunctionCmd"]
    
    I["ScriptArgs"] -->|--fixup-insns| J["CreateFunctionsAtEntries.java"]
    I -->|--gap-prologues| K["gapPrologues"]
    J -->|ValidInstruction| L["CreateFunctionCmd"]
    K -->|PushPrologueFound| L
```
*Sources: `retrokit/ghidra_scripts/CreateFunctionsAtEntries.java:1-177`, `retrokit/ghidra_scripts/CreateFunctionsFromFixups.java:35-137`*

---

## Prototype Recovery and Calling Convention Scripts

Watcom compilers use non-standard calling conventions (`__watcall` passing parameters in `EAX`, `EDX`, `EBX`, `ECX`) and handle stack cleanup at call sites via instructions like `ADD ESP, n`. Ghidra requires explicit calling convention hints and stack analysis to render clean pseudocode.

### ApplyStackConvention.java
`ApplyStackConvention.java` inspects call sites across the program to determine argument counts and calling conventions:
* **Call-Site Cleanup Analysis**: Looks for `ADD ESP, n` immediately following a `CALL` instruction. The cleanup amount `n` divided by 4 yields the parameter count [rel: `retrokit/ghidra_scripts/ApplyStackConvention.java:1-4`].
* **Varargs Detection**: If call sites for the same function disagree on cleanup size `n`, the function is flagged as variadic (`varargs`) with fixed parameters determined by format string signatures [rel: `retrokit/ghidra_scripts/ApplyStackConvention.java:15-22`].
* **Callee Pop Detection**: Identifies functions whose `RET n` instructions clean their own stack (`__stdcall`) [rel: `retrokit/ghidra_scripts/ApplyStackConvention.java:18-21`].

### RecoverPrototypes.java
`RecoverPrototypes.java` executes a bottom-up parallel decompiler pass over the call graph (leaves first) to lock down function prototypes and parameter signatures [rel: `retrokit/ghidra_scripts/RecoverPrototypes.java:1-12`]:
* **Call-Graph Leveling**: Ensures callers are decompiled only after their callees have committed signatures, preventing register pollution (`EBX`, `ECX`, `EDX`) [rel: `retrokit/ghidra_scripts/RecoverPrototypes.java:5-10`].
* **Spurious Parameter Filtering**: Drops trailing `unaff_` register parameters unless direct call sites load those registers immediately before the `CALL` [rel: `retrokit/ghidra_scripts/RecoverPrototypes.java:12-20`].

```mermaid
graph TD
    A["FunctionManager"] -->|GetFunctions| B["RecoverPrototypes.java"]
    B -->|BottomUpLevels| C["ParallelDecompiler"]
    C -->|DecompileResults| D["HighFunction"]
    D -->|CommitParamsToDatabase| E["CheckUnaffParameters"]
    E -->|CallerLoadedRegister| F["KeepParameter"]
    E -->|NoCallerEvidence| G["RemoveParameter"]
    
    H["ReferenceManager"] -->|GetReferencesTo| I["ApplyStackConvention.java"]
    I -->|InspectCleanup| J["InstructionAddEsp"]
    J -->|CalculateParamCount| K["SetFunctionPrototype"]
    K -->|TagFunction| L["STACK_ARGS"]
```
*Sources: `retrokit/ghidra_scripts/ApplyStackConvention.java:44-143`, `retrokit/ghidra_scripts/RecoverPrototypes.java:48-146`*

---

## Dumpers, Exporters, and Inspection Scripts

To allow offline analysis, comparison, and integration with Python tools and MCP agents, dedicated scripts export program structures, fixups, and image states into flat text files.

### DumpFixups.java
`DumpFixups.java` iterates through all valid program relocations (LE offset fixups types 7, 5, 2 and PE base relocations type 3) and writes tab-separated records to `fixups.txt` [rel: `retrokit/ghidra_scripts/DumpFixups.java:1-4`]. Each record contains:
1. Source address
2. Target address
3. Relocation type ID
4. Kind (`FUNC`, `INFUNC`, `CODE?`, or `DATA`)
5. Containing function name (or `-`)
6. String content or data type description for data targets [rel: `retrokit/ghidra_scripts/DumpFixups.java:54-77`].

### DumpLoadedImage.java
`DumpLoadedImage.java` extracts raw loader output immediately after import (without running auto-analysis) for loader test assertions [rel: `retrokit/ghidra_scripts/DumpLoadedImage.java:1-6`]:
* Serializes memory blocks with permissions (`r`, `w`, `x`) and SHA-1 checksums of block contents [rel: `retrokit/ghidra_scripts/DumpFixups.java:27-43`].
* Dumps relocation status codes and current memory values [rel: `retrokit/ghidra_scripts/DumpLoadedImage.java:44-60`].
* Enumerates external entry points and imported external library locations [rel: `retrokit/ghidra_scripts/DumpLoadedImage.java:61-71`].

Sources: [`retrokit/ghidra_scripts/DumpFixups.java:1-81`](), [`retrokit/ghidra_scripts/DumpLoadedImage.java:1-74`]()

---

# Page: Calling Conventions and Prototype Recovery

# Calling Conventions and Prototype Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [pyproject.toml](pyproject.toml)
- [retrokit/ghidra_scripts/ApplyLibraryPrototypes.java](retrokit/ghidra_scripts/ApplyLibraryPrototypes.java)
- [retrokit/ghidra_scripts/ApplyStackConvention.java](retrokit/ghidra_scripts/ApplyStackConvention.java)
- [retrokit/ghidra_scripts/RecoverPrototypes.java](retrokit/ghidra_scripts/RecoverPrototypes.java)
- [retrokit/knowledge/watcom_clib.h](retrokit/knowledge/watcom_clib.h)
- [retrokit/le-loader/data/languages/x86watcom_reg.cspec](retrokit/le-loader/data/languages/x86watcom_reg.cspec)

</details>



## Purpose and Scope

This page details how `retrokit` identifies calling conventions and recovers function prototypes for 1993–2010 DOS LE/LX and Win32 PE binaries. Because Open Watcom and MSVC compiler conventions (such as register-based argument passing and callee/caller stack cleanup) differ significantly from standard Ghidra defaults, `retrokit` orchestrates a specialized multi-phase pipeline consisting of custom compiler specifications (`cspecs`), stack-cleanup analysis (`ApplyStackConvention.java`), knowledge-base header parsing (`ApplyLibraryPrototypes.java`), and bottom-up decompiler-driven refinement (`RecoverPrototypes.java`).

Sources: `pyproject.toml:5-12`, `retrokit/ghidra_scripts/ApplyStackConvention.java:1-23`, `retrokit/ghidra_scripts/ApplyLibraryPrototypes.java:1-17` [()]

---

## Watcom Compiler Specifications and Calling Conventions

To correctly interpret Open Watcom binaries, `retrokit` registers custom compiler specifications within its Ghidra LE loader extension. The primary specification, `x86watcom_reg.cspec`, defines the default `__watcall` calling convention where the first four 1–4 byte integer or pointer arguments are passed via registers `EAX`, `EDX`, `EBX`, and `ECX` from left to right, while remaining arguments are pushed on the stack right-to-left [retrokit/le-loader/data/languages/x86watcom_reg.cspec:4-11]().

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["DefaultWatcomRegisterConvention"] -->|ImplementedIn| B["x86watcom_reg.cspec"]
        B -->|DefinesPrototype| C["__watcall"]
        B -->|DefinesAlternate| D["__watcall_stack"]
        C -->|UsesRegisters| E["EAX"]
        C -->|UsesRegisters| F["EDX"]
        C -->|UsesRegisters| G["EBX"]
        C -->|UsesRegisters| H["ECX"]
    end
```
Sources: `retrokit/le-loader/data/languages/x86watcom_reg.cspec:27-98` [()]

The `__watcall` specification models `EBX`, `ECX`, and `EDX` as preserved (`unaffected`) across calls because Watcom callees routinely save modified registers, and compilers rarely re-read argument registers post-call [retrokit/le-loader/data/languages/x86watcom_reg.cspec:15-22](). Conversely, functions called through the stack (such as variadic functions like `sprintf` or Miles AIL library hooks) fall back to `__cdecl` or `__watcall_stack` [retrokit/le-loader/data/languages/x86watcom_reg.cspec:23-25]().

Sources: `retrokit/le-loader/data/languages/x86watcom_reg.cspec:83-133` [()]

---

## Stack Convention and Parameter Count Analysis

The Ghidra script `ApplyStackConvention.java` inspects call sites to determine exact parameter counts based on stack cleanup (`ADD ESP, n` instructions immediately following a `CALL`) [retrokit/ghidra_scripts/ApplyStackConvention.java:1-5]().

```mermaid
graph TD
    subgraph "Analysis Pipeline Flow"
        I["FunctionManagerExtractsFunctions"] --> J["ApplyStackConvention.java"]
        J -->|InspectsReferencesTo| K["FunctionEntryPoint"]
        K -->|FindsInstruction| L["InstructionCall"]
        L -->|EvaluatesNextInstruction| M["InstructionAddEspN"]
        M -->|ComputesParameterCount| N["ParameterCountNdiv4"]
        N -->|AppliesTag| O["STACK_ARGS"]
    end
```
Sources: `retrokit/ghidra_scripts/ApplyStackConvention.java:60-128` [()]

For stack-model binaries or explicit `__stdcall` helpers, the script also detects callee-side cleanup (`RET n`) to assign parameter lengths [retrokit/ghidra_scripts/ApplyStackConvention.java:69-78](). If call sites disagree on `n`, the function is flagged as variadic (`varargs`) and split at the format string position or minimum cleanup size [retrokit/ghidra_scripts/ApplyStackConvention.java:108-123]().

Sources: `retrokit/ghidra_scripts/ApplyStackConvention.java:135-162` [()]

---

## Library Prototype Injection

To assign accurate prototypes to standard C library functions and third-party APIs, `ApplyLibraryPrototypes.java` parses C header files located in `retrokit/knowledge/` using Ghidra's built-in `CParser` [retrokit/ghidra_scripts/ApplyLibraryPrototypes.java:1-60]().

```mermaid
graph TD
    subgraph "Knowledge Base to Ghidra Database"
        P["knowledge/watcom_clib.h"] -->|ParsedBy| Q["ApplyLibraryPrototypes.java"]
        Q -->|GeneratesMap| R["FunctionDefinitionMap"]
        R -->|AppliesSignatures| S["ApplyFunctionSignatureCmd"]
        S -->|TagsFunction| T["LIBRARY"]
    end
```
Sources: `retrokit/ghidra_scripts/ApplyLibraryPrototypes.java:33-67`, `retrokit/knowledge/watcom_clib.h:1-15` [()]

For Watcom programs, functions whose names match entries in `watcom_clib.h` receive documented signatures under the program's default calling convention, skipping floating-point types due to variable 8087 coprocessor conventions [retrokit/ghidra_scripts/ApplyLibraryPrototypes.java:3-7, 69-92](). For Win32 PE binaries, imported functions are matched against undecorated import names, verifying that argument byte counts match the decorated `@N` suffix [retrokit/ghidra_scripts/ApplyLibraryPrototypes.java:9-13, 97-137]().

Sources: `retrokit/ghidra_scripts/ApplyLibraryPrototypes.java:141-177`, `retrokit/knowledge/watcom_clib.h:1-232` [()]

---

## Bottom-Up Decompiler Prototype Recovery

Once stack conventions and library prototypes are established, `RecoverPrototypes.java` runs a parallel, bottom-up decompiler-driven analysis over the call graph [retrokit/ghidra_scripts/RecoverPrototypes.java:1-16]().

```mermaid
graph TD
    subgraph "Decompiler Recovery Pipeline"
        U["LoadFunctionsFilterLibrary"] --> V["bottomUpLevelsFunctionGraph"]
        V -->|IterateLevels| W["ParallelDecompilerCallback"]
        W -->|InspectsHighFunction| X["HighFunctionDBUtil.commitParamsToDatabase"]
        X -->|FiltersUnaffRegisters| Y["DropUnaffParametersUnlessLoaded"]
        Y -->|CommitsAnalysis| Z["FunctionDatabaseRecord"]
    end
```
Sources: `retrokit/ghidra_scripts/RecoverPrototypes.java:62-146` [()]

The script processes leaf functions first so callers are analyzed after callees have committed their parameter signatures [retrokit/ghidra_scripts/RecoverPrototypes.java:5-9](). It drops trailing `unaff_` register parameters unless direct call sites load those registers immediately preceding the call, preventing callee-saved register state from polluting caller parameter lists [retrokit/ghidra_scripts/RecoverPrototypes.java:121-139]().

Sources: `retrokit/ghidra_scripts/RecoverPrototypes.java:48-146`, `NOTICE:1-20` [()]

---

# Page: Export Artifacts and Re-export Loop

# Export Artifacts and Re-export Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WORKFLOW.md](docs/WORKFLOW.md)
- [retrokit/pipeline.py](retrokit/pipeline.py)

</details>



## Purpose and Scope

This section details the terminal phase of the headless Ghidra analysis pipeline within `retrokit`: the generation of structured analysis artifacts in the workspace `decomp/` directory and the iterative re-export loop. The re-export loop allows automated discoveries (such as library signatures and RTTI vtables) and human annotations (`notes/` CSV files) to be fed back into the Ghidra project database via name proposals and `ApplyNames.java`.

---

## 1. Export Artifacts Catalog (`decomp/`)

When a pipeline run completes, headless Ghidra exporter scripts dump the database contents into standardized flat files inside the workspace `decomp/` directory [retrokit/pipeline.py:28-32](). These artifacts provide an external, text-searchable representation of the binary suitable for source control, grep-based auditing, and AI agent consumption.

| Artifact Filename | Description |
|-------------------|-------------|
| `functions.csv`   | Tabulation of all discovered functions, including entry addresses, symbol names, function body sizes, and inferred return/parameter types. Used by `_function_count()` to track analysis progress [retrokit/pipeline.py:136-137](). |
| `calls.txt`       | Directed call-graph edges representing cross-references (`CALL` instructions) between functions. |
| `strings.txt`     | Extracted and marked ASCII/Unicode strings, including addresses and references pointing to them. |
| `fixups.txt`      | 32-bit relocation and fixup entries mapped into code and data segments [docs/WORKFLOW.md:33-35](). |
| `imports.txt`     | External symbols and dynamically linked imports resolved by the loader or binary headers. |
| `_decompiled.c`   | The aggregate decompiled C source output (`ws["cname"]`) generated by Ghidra's decompiler engine [retrokit/pipeline.py:141-143](). |
| `classes.txt`     | (PE binaries only) MSVC RTTI class hierarchy report containing recovered classes and virtual method tables [retrokit/pipeline.py:117-118](). |

```
Sources: [retrokit/pipeline.py:28-146](), [docs/WORKFLOW.md:33-107]()
```

---

## 2. Name Proposals and Storage (`notes/` and `notes/sigs/`)

Beyond direct Ghidra exports, `retrokit` gathers name suggestions from external static analysis heuristics before and during the pipeline run. These suggestions are serialized into CSV format (`addr,name,confidence,comment`) inside the `notes/` and `notes/sigs/` directories.

- **Library Signatures (`names_sigs.csv`):** Generated by `library_names()` when matching shipped `.sig.gz` sets or workspace signature files against the binary. Functions found are tagged with confidence indicators (`V` for verified, `G` for guessed) [retrokit/pipeline.py:79-104]().
- **MSVC RTTI (`names_rtti.csv`):** Generated for PE binaries by `rtti_names()`, extracting mangled class names and virtual method tables directly from raw binary buffers via `rtti.scan()` [retrokit/pipeline.py:109-128]().
- **User Annotations:** Custom human-authored or agent-proposed name CSVs stored under `notes/` take precedence during the re-export phase.

```
Sources: [retrokit/pipeline.py:79-128]()
```

---

## 3. The Re-export Loop and Name Application

The re-export loop ensures that external discoveries (signatures, RTTI, and manual edits) are reliably pushed back into the Ghidra project database (`ghidra_project/`) via post-script execution.

### Data Flow and Re-export Architecture

```mermaid
graph TD
    subcode["Code Entity Space"]
    Bin["Binary File (EXE/LE/PE)"] --> Pipeline[retrokit.pipeline.run]
    Pipeline --> GhidraProj["ghidra_project/ Database"]
    
    subgraph Proposals ["Proposal Generation"]
        Sigs[sigs.match_file] --> NamesSigs["notes/sigs/names_sigs.csv"]
        RTTI[rtti.scan] --> NamesRTTI["notes/sigs/names_rtti.csv"]
        User[User / AI Agent] --> NotesNames["notes/names.csv"]
    end

    GhidraProj --> ExportPass[Decompiler & Dumper Scripts]
    ExportPass --> DecompDir["decomp/ (*.csv, _decompiled.c)"]

    NamesSigs --> ApplyNames["ApplyNames.java"]
    NamesRTTI --> ApplyNames
    NotesNames --> ApplyNames

    ApplyNames -->|"Post-Script Injection"| GhidraProj
    DecompDir --> Analysis["Human / LLM Analysis"]
    Analysis --> User

    Sources: [retrokit/pipeline.py:40-45](), [retrokit/pipeline.py:79-128]()
```

### Execution Mechanics of `ApplyNames.java`

When names or proposals are updated, `retrokit` dispatches `ApplyNames.java` as a Ghidra post-script via `_names_args()` [retrokit/pipeline.py:40-45](). 

1. **Argument Parsing:** `_names_args` accepts multiple CSV file paths or directories, constructing the CLI argument list: `["-postScript", "ApplyNames.java", path1, path2, ...]` [retrokit/pipeline.py:40-45]().
2. **Precedence Resolution:** When multiple CSV files provide names for the same target address, earlier arguments in the command-line list take precedence over later ones [retrokit/pipeline.py:40-45](). Typically, user-defined name proposals in `notes/` are placed before automatic signature proposals in `notes/sigs/`.
3. **Database Commit:** `ApplyNames.java` iterates through the CSV rows, resolves the symbol addresses within the `ghidra_project/` database, updates symbol names and namespaces, and appends comments where provided.

```
Sources: [retrokit/pipeline.py:40-45]()
```

---

## 4. Lifecycle of Workspace Artifacts

The interaction between export artifacts and proposal inputs creates a continuous refinement cycle during reverse engineering sessions.

```mermaid
sequenceDiagram
    participant User as "User / Agent"
    participant CLI as "retrokit CLI"
    participant Pipe as "retrokit.pipeline"
    participant Proj as "ghidra_project"
    participant Decomp as "decomp/ Artifacts"

    User->>CLI: retrokit analyze
    CLI->>Pipe: run(ws, ghidra)
    Pipe->>Proj: Import binary & run analysis scripts
    Pipe->>Proj: Apply signature & RTTI proposals (ApplyNames.java)
    Pipe->>Decomp: Dump functions.csv, _decompiled.c, calls.txt
    Decomp-->>User: Inspection & analysis (_decompiled.c)
    User->>Proposals: Propose new names (notes/names.csv)
    User->>CLI: retrokit names (or reexport)
    CLI->>Proj: Run ApplyNames.java with updated CSVs
    Proj-->>Decomp: Re-export updated symbols

    Sources: [retrokit/pipeline.py:40-146](), [docs/WORKFLOW.md:84-107]()
```

```
Sources: [retrokit/pipeline.py:40-146](), [docs/WORKFLOW.md:84-107]()
```

---

# Page: Library Identification and Signatures

# Library Identification and Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/knowledge/libraries.json](retrokit/knowledge/libraries.json)
- [retrokit/libs.py](retrokit/libs.py)
- [retrokit/media.py](retrokit/media.py)
- [retrokit/sigs.py](retrokit/sigs.py)
- [tests/test_media.py](tests/test_media.py)

</details>



Retrokit provides a multi-tiered subsystem for identifying, cataloging, and matching third-party libraries commonly embedded in 32-bit DOS and Win32 games from the 1993–2010 era. Because games frequently link static run-times (such as Open Watcom C/C++ libraries) or bundle proprietary middleware (such as Miles Sound System, Smacker video, and Bink), recognizing these code components is critical for automated de-anonymization and prototype recovery.

The identification subsystem combines static manifest data, exact binary signatures with wildcard support, and instruction-shape fuzzy matching.

---

## 5.1 Library Knowledge Base

The first tier of identification relies on a structured JSON catalog located at `retrokit/knowledge/libraries.json`, which pairs known third-party runtimes and middleware with heuristic evidence. The detection engine is implemented in `retrokit/libs.py`, which scans target binaries and their surrounding directory structures for strings, imported Dynamic Link Libraries (DLLs), import name prefixes, auxiliary files, and magic bytes [retrokit/libs.py:85-135, retrokit/knowledge/libraries.json:1-63].

Detected libraries are mapped to architectural notes and corresponding C header prototypes (such as `watcom_clib.h`, `win32/mss.h`, and `win32/rad.h`) stored within the `retrokit/knowledge/` directory [retrokit/knowledge/libraries.json:20,62,153].

For details, see [Library Knowledge Base](#5.1).

**Sources:**
- `retrokit/knowledge/libraries.json:1-222`
- `retrokit/libs.py:1-171`

---

## 5.2 Signature Format, Building and Learning

When libraries are statically linked into linear executables (LE/LX) or portable executables (PE), string heuristics alone are insufficient to identify individual functions. Retrokit implements a binary signature engine in `retrokit/sigs.py` that utilizes pattern matching with wildcard bytes to locate library functions without requiring Ghidra [retrokit/sigs.py:1-16,35-56].

Signatures are stored in compressed text files (`.sig.gz`) conforming to the `# retrokit-sigs 1` format specification [retrokit/sigs.py:18,34,105]. Users can compile custom signature sets directly from original Open Watcom OMF libraries using `retrokit sigs build`, leveraging `wlink` map files to extract exact linker output bytes [retrokit/sigs.py:8-10,132-179].

For details, see [Signature Format, Building and Learning](#5.2).

**Sources:**
- `retrokit/sigs.py:1-179`

---

## 5.3 Fuzzy Matching Tier

To handle compiler optimizations, minor version shifts, and register allocation differences that break exact byte signatures, retrokit incorporates a fuzzy matching tier implemented in `retrokit/fuzzy.py`. This tier normalizes instruction bytes, extracts instruction shapes, computes 4-gram structural signatures, scores callee cross-references, and applies caching thresholds to propose probable function identities.

For details, see [Fuzzy Matching Tier](#5.3).

**Sources:**
- `retrokit/sigs.py:1-64`

---

## Subsystem Architecture and Code Flow

The following diagrams illustrate how natural-language identification queries and binary inputs map onto concrete code entities within the retrokit library subsystem, and how detection flows from catalog evaluation to signature and fuzzy matching.

```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["Library Catalog Query"]
        L2["Binary Signature Match"]
        L3["Fuzzy Instruction Match"]
    end

    subgraph "Code Entity Space"
        C1["retrokit/libs.py:detect()"]
        C2["retrokit/knowledge/libraries.json"]
        C3["retrokit/sigs.py:Sig"]
        C4["retrokit/sigs.py:read()"]
        C5["retrokit/fuzzy.py"]
    end

    L1 --> C1
    L1 --> C2
    L2 --> C3
    L2 --> C4
    L3 --> C5
```
**Sources:**
- `retrokit/libs.py:85-135`
- `retrokit/knowledge/libraries.json:1-10`
- `retrokit/sigs.py:41-96`

```mermaid
graph TD
    A["TargetGameBinary"] --> B["retrokit/libs.py"]
    A --> C["retrokit/sigs.py"]
    A --> D["retrokit/fuzzy.py"]

    B -->|"Reads"| E["retrokit/knowledge/libraries.json"]
    C -->|"Loads"| F["retrokit/sigs/*.sig.gz"]
    D -->|"Normalizes"| G["Instruction Shapes"]

    B --> H["Detected Library List"]
    C --> I["Exact Symbol Matches"]
    D --> J["Fuzzy Proposals"]

    H --> K["Workspace Notes / Proposals"]
    I --> K
    J --> K
```
**Sources:**
- `retrokit/libs.py:85-135`
- `retrokit/sigs.py:79-96`
- `retrokit/knowledge/libraries.json:1-10`

---

# Page: Library Knowledge Base

# Library Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/knowledge/libjpeg.h](retrokit/knowledge/libjpeg.h)
- [retrokit/knowledge/libraries.json](retrokit/knowledge/libraries.json)
- [retrokit/knowledge/win32/00_types.h](retrokit/knowledge/win32/00_types.h)
- [retrokit/knowledge/win32/directx.h](retrokit/knowledge/win32/directx.h)
- [retrokit/knowledge/win32/fmod_bass.h](retrokit/knowledge/win32/fmod_bass.h)
- [retrokit/knowledge/win32/mss.h](retrokit/knowledge/win32/mss.h)
- [retrokit/knowledge/win32/rad.h](retrokit/knowledge/win32/rad.h)
- [retrokit/knowledge/zlib.h](retrokit/knowledge/zlib.h)
- [retrokit/libs.py](retrokit/libs.py)
- [retrokit/media.py](retrokit/media.py)
- [tests/test_media.py](tests/test_media.py)

</details>



The library knowledge base subsystem in `retrokit` identifies period libraries (1993–2010 32-bit DOS and Win32 games) by cataloging structural evidence, scanning binary executables and workspace directories, and providing C header definitions (`knowledge/*.h`) for headless Ghidra type propagation and prototype recovery.

---

## 1. The Library Catalog (`knowledge/libraries.json`)

The catalog file `retrokit/knowledge/libraries.json` contains a structured JSON index of run-times, middleware, audio/video engines, and compression libraries [retrokit/knowledge/libraries.json:1-222](). Each catalog entry defines identification rules and metadata used by detection scripts and analysis pipelines:

- `id` and `name`: Unique machine identifier and human-readable name [retrokit/knowledge/libraries.json:5-6]().
- `vendor` and `license`: Originating company and distribution terms [retrokit/knowledge/libraries.json:7-8]().
- `platforms`: Target operating environments (`dos`, `win32`, `os2`) [retrokit/knowledge/libraries.json:9-13]().
- `strings`: Literal byte strings searched case-sensitively within the executable image [retrokit/knowledge/libraries.json:14-17]().
- `version`: Regular expression whose capture group 1 extracts the library version string [retrokit/knowledge/libraries.json:18]().
- `imports`: PE DLL dependency names [retrokit/knowledge/libraries.json:38-42]().
- `import_prefix`: Exported symbol prefixes matched against PE import tables [retrokit/knowledge/libraries.json:43-46]().
- `files`: File glob patterns searched within the game directory [retrokit/knowledge/libraries.json:47-57]().
- `magic`: Magic byte headers of accompanying data or driver files [retrokit/knowledge/libraries.json:59-61]().
- `signatures` and `prototypes`: Pointers to associated binary signature sets and C header files [retrokit/knowledge/libraries.json:19-20]().

Sources: [retrokit/knowledge/libraries.json:1-222]()

---

## 2. Detection Engine (`retrokit/libs.py`)

The module `retrokit/libs.py` implements the library detection logic [retrokit/libs.py:1-170](). It reads the catalog, parses PE import directories without executing code, scans local game directories for auxiliary files, and runs regular expression matchers over the executable binary.

### Key Functions and Data Flow

```mermaid
graph TD
    A["MainExecutable (.exe/.dll)"] --> B["libs.detect()"]
    C["GameDirectory"] --> D["libs._game_files()"]
    B --> E["libs._pe_import_names()"]
    B --> F["libraries.json CATALOG"]
    D --> G["File & Magic Matcher"]
    E --> H["PE Import / Prefix Matcher"]
    F --> I["String & Regex Matcher"]
    G --> J["Evidence Collection"]
    H --> J
    I --> J
    J --> K["Detected Libraries Report"]
    K --> L["libs.write_notes() -> notes/libraries.md"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```

- `catalog()`: Loads and returns the list of library definitions from `retrokit/knowledge/libraries.json` [retrokit/libs.py:19-21]().
- `_pe_import_names(data)`: Parses DOS (`MZ`) and PE headers manually from raw binary bytes to extract imported DLL names and decorated/undecorated function symbols [retrokit/libs.py:24-68]().
- `_game_files(d)`: Walks the game directory up to `MAX_DEPTH = 3` and `MAX_FILES = 5000` to gather auxiliary files [retrokit/libs.py:71-82]().
- `detect(exe, game_dir)`: Iterates over the catalog, compiling evidence arrays (`string`, `imports`, `files`, `data files with signature`) and executing version regex extraction [retrokit/libs.py:85-135]().
- `write_notes(path, exe, found)`: Formats analysis findings into workspace notes (`notes/libraries.md`) [retrokit/libs.py:154-170]().

Sources: [retrokit/libs.py:1-170]()

---

## 3. Knowledge Headers and Prototype Integration

To improve decompiler output readability, `retrokit` packages C header files under `retrokit/knowledge/`. These headers define standard library and middleware prototypes, structures, and calling conventions (`__stdcall`) which are injected during the Ghidra analysis pipeline.

### Header Catalog

| Header File Path | Target Library / Subsystem | Key Components & Conventions |
| :--- | :--- | :--- |
| `retrokit/knowledge/zlib.h` | zlib (1.0 - 1.2) | `z_stream`, `inflate`, `deflate`, `compress`, `uncompress`, `gzopen` [retrokit/knowledge/zlib.h:1-83]() |
| `retrokit/knowledge/libjpeg.h` | IJG libjpeg (6/6b) | `jpeg_compress_struct`, `jpeg_decompress_struct`, `jpeg_read_header`, `jpeg_write_scanlines` [retrokit/knowledge/libjpeg.h:1-55]() |
| `retrokit/knowledge/watcom_clib.h` | Open Watcom C/C++ Run-time | Standard C library prototypes, register calling conventions (`EAX`, `EDX`, `EBX`, `ECX`) [retrokit/knowledge/libraries.json:21]() |
| `retrokit/knowledge/win32/00_types.h` | Win32 Base Types | `DWORD`, `LONG`, `BOOL`, `HRESULT`, `GUID`, `HANDLE` [retrokit/knowledge/win32/00_types.h:1-19]() |
| `retrokit/knowledge/win32/mss.h` | Miles Sound System (MSS32.DLL) | `HDIGDRIVER`, `HSAMPLE`, `HSEQUENCE`, `AIL_startup`, `AIL_open_digital_driver`, `__stdcall` [retrokit/knowledge/win32/mss.h:1-92]() |
| `retrokit/knowledge/win32/rad.h` | RAD Game Tools (Smacker & Bink) | `Smack`, `BINK`, `SmackOpen`, `BinkOpen`, `__stdcall` [retrokit/knowledge/win32/rad.h:1-91]() |
| `retrokit/knowledge/win32/fmod_bass.h` | FMOD 3 & BASS 2.x | `FSOUND_Init`, `FMUSIC_LoadSong`, `BASS_Init`, `__stdcall` [retrokit/knowledge/win32/fmod_bass.h:1-54]() |
| `retrokit/knowledge/win32/directx.h` | DirectX 3-9 COM Interfaces | `IUnknown`, `IDirectDraw`, `IDirectSound`, `IDirect3D9`, virtual method tables (`Vtbl`) [retrokit/knowledge/win32/directx.h:1-129]() |

### Type Propagation Flow

```mermaid
graph TD
    A["knowledge/*.h Headers"] --> B["Ghidra C Parser"]
    C["PE Import Directory / Symbols"] --> D["PropagateComTypes() / ApplyPrototypes"]
    B --> D
    D --> E["Decompiled C Output (_decompiled.c)"]
    E --> F["Readable Method Calls e.g. lpVtbl->QueryInterface()"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [retrokit/knowledge/zlib.h:1-83](), [retrokit/knowledge/libjpeg.h:1-55](), [retrokit/knowledge/win32/00_types.h:1-19](), [retrokit/knowledge/win32/directx.h:1-129](), [retrokit/knowledge/win32/fmod_bass.h:1-54](), [retrokit/knowledge/win32/mss.h:1-92](), [retrokit/knowledge/win32/rad.h:1-91]()

---

# Page: Signature Format, Building and Learning

# Signature Format, Building and Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/sigs.py](retrokit/sigs.py)
- [retrokit/sigs/jpeg-6b-ow2.sig.gz](retrokit/sigs/jpeg-6b-ow2.sig.gz)
- [retrokit/sigs/watcom-ow2-dos-clib3.sig.gz](retrokit/sigs/watcom-ow2-dos-clib3.sig.gz)
- [retrokit/sigs/zlib-1.2.3-ow2.sig.gz](retrokit/sigs/zlib-1.2.3-ow2.sig.gz)
- [scripts/build_sigs.py](scripts/build_sigs.py)

</details>



## Purpose and Scope
This page covers the implementation and workflow of library function signatures in `retrokit`. Located primarily in `retrokit/sigs.py` and maintained via `scripts/build_sigs.py`, the signature subsystem allows `retrokit` to recognize standard compiler runtime functions and third-party libraries (such as Watcom C libraries, zlib, and libjpeg) in compiled 32-bit DOS and Windows binaries without requiring Ghidra during the matching phase.

Sources: `retrokit/sigs.py:1-21` [retrokit/sigs.py:1-21]()

---

## Signature File Format (`sigs.py`)
A signature file is a line-oriented, tab-separated text file (optionally compressed with gzip) that maps function names to byte patterns and outgoing call targets. Each file starts with a specific magic identifier.

### File Layout and Data Structures
- **Magic Header**: `# retrokit-sigs 1` [retrokit/sigs.py:34-34]()
- **Ignored Lines**: Comments starting with `#` and empty lines [retrokit/sigs.py:86-88]().
- **Fields per line**: `name`, `module`, `pattern` (hexadecimal string with `..` for wildcards), and `callees` (comma-separated list of offset-to-name mappings) [retrokit/sigs.py:16-21]().

The core representation is managed by the `Sig` class, which compiles patterns into regular expressions on demand and computes indexing keys for fast scanning [retrokit/sigs.py:41-56]().

```python
class Sig:
    __slots__ = ("name", "module", "pattern", "callees", "fixed", "_rx", "key", "key_at", "lib")
```
* `MIN_FIXED = 6`: Minimum number of fixed bytes required to form a valid signature [retrokit/sigs.py:35-35]().
* `STRONG = 16`: Threshold of fixed bytes for a match to stand independently [retrokit/sigs.py:36-36]().
* `KEY = 4`: Number of bytes used for the index lookup key [retrokit/sigs.py:37-37]().

Sources: `retrokit/sigs.py:34-75` [retrokit/sigs.py:34-75](), `retrokit/sigs.py:79-113` [retrokit/sigs.py:79-113]()

---

## Shipped Signature Sets
`retrokit` packages pre-built signature databases under `retrokit/sigs/`. These include runtime configurations and popular open-source libraries compiled across multiple compiler switches.

* `watcom-ow2-dos-clib3.sig.gz`: Open Watcom 2.0 DOS C library and math library signatures [retrokit/sigs/watcom-ow2-dos-clib3.sig.gz:1-3]()
* `zlib-1.2.3-ow2.sig.gz`: zlib compression routines [retrokit/sigs/zlib-1.2.3-ow2.sig.gz:1-3]()
* `jpeg-6b-ow2.sig.gz`: Independent JPEG Group library routines [retrokit/sigs/jpeg-6b-ow2.sig.gz:1-3]()

The `sig_files()` function resolves paths from the shipped directory or user-specific overrides in `~/.retrokit/sigs` [retrokit/sigs.py:115-127]().

Sources: `retrokit/sigs.py:38-38` [retrokit/sigs.py:38-38](), `retrokit/sigs.py:115-128` [retrokit/sigs.py:115-128]()

---

## Building Signatures via `wlink` (`sigs build`)
Signatures are constructed by compiling library modules and linking them into a reference executable using Open Watcom tools (`wlib` and `wlink`). This ensures byte sequences match what linkers produce in actual games of the era.

### Build Data Flow
1. **Module Extraction**: `lib_modules()` queries library objects via `wlib -l` to obtain public symbols grouped by module [retrokit/sigs.py:132-146]().
2. **Reference Linking**: `link_reference()` invokes `wlink` to generate a combined executable and map file [retrokit/sigs.py:172-179]().
3. **Map Parsing**: `parse_map()` reads segmented addresses and public symbols from the linker map [retrokit/sigs.py:149-161]().

```mermaid
graph TD
    A["wlib"] -->|"lib_modules()"| B["Module Publics"]
    B -->|"link_reference()"| C["wlink Executable & Map"]
    C -->|"parse_map()"| D["Symbol Addresses"]
    D -->|"sigs.extract()"| E["Sig Instances"]
```
Sources: `retrokit/sigs.py:130-179` [retrokit/sigs.py:130-179]()

---

## Learning and Rebuilding Signatures (`scripts/build_sigs.py`)
Maintainers use `scripts/build_sigs.py` to regenerate shipped signature sets against different versions of Open Watcom (`--ow2`, `--ow19`) and source trees (`--src`) [scripts/build_sigs.py:1-11]().

### Compiler Variant Matrix
To capture variations in compiler optimization and calling conventions, source libraries are compiled across a product of compiler switches defined in `VARIANTS`:
- CPU targets (`-3`, `-5`) [scripts/build_sigs.py:26-26]()
- Optimization levels (`-ox`, `-oneatx`) [scripts/build_sigs.py:26-26]()
- Stack check flags (`-s` or none) [scripts/build_sigs.py:27-27]()
- Calling conventions (`r` for register, `s` for stack) [scripts/build_sigs.py:24-27]()

```mermaid
graph TD
    sub5["CodeEntitySpace"]
    A["scripts/build_sigs.py"] -->|"watcom_runtime()"| B["retrokit/sigs/*.sig.gz"]
    A -->|"source_lib()"| C["compile_lib() wcc386"]
    C -->|"VARIANTS Matrix"| D["OMF Objects wlib"]
    D -->|"link_reference()"| E["Extract & Deduplicate"]
    E -->|"sigs.write()"| B
```
Sources: `scripts/build_sigs.py:1-54` [scripts/build_sigs.py:1-54](), `scripts/build_sigs.py:80-130` [scripts/build_sigs.py:80-130]()

---

## Component Architecture

```mermaid
graph TD
    subgraph CodeEntitySpace
        S[sigs.py] --> C[Sig Class]
        S --> R[read function]
        S --> W[write function]
        S --> LR[link_reference]
        BS[build_sigs.py] --> SL[source_lib]
        BS --> CL[compile_lib]
    end
    subgraph Filesystem
        SG[retrokit/sigs/*.sig.gz]
    end
    R --> SG
    W --> SG
    LR --> SG
```
Sources: `retrokit/sigs.py:41-113` [retrokit/sigs.py:41-113](), `scripts/build_sigs.py:80-130` [scripts/build_sigs.py:80-130]()

---

# Page: Fuzzy Matching Tier

# Fuzzy Matching Tier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/fuzzy.py](retrokit/fuzzy.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



The fuzzy matching tier (`retrokit/fuzzy.py`) handles library function identification where candidate code differs from known signatures due to compiler variations, register allocation shifts, instruction reordering, or minor patch levels (for example, Watcom 10.x runtime code versus Open Watcom signatures). Every signature and program candidate function is converted into a normalized instruction stream and shape sequence, filtered via 4-gram indexes, and scored using sequence and bag-of-words metrics.

---

### Instruction Normalization and Shapes

The normalization engine processes raw binary streams using Capstone disassembly (`md`) via `normalise()` [retrokit/fuzzy.py:62-87]. Registers are abstracted by width into generic categories (`r32`, `r16`, `r8`) using lookup dictionaries `_REG` [retrokit/fuzzy.py:30-36]. Numeric constants and immediate values are processed by `_norm_num()` [retrokit/fuzzy.py:41-45], preserving small constants while masking larger absolute addresses to a uniform token (`N`). 

Control flow instructions (`call`, `jmp`, conditional jumps, and loops) are mapped to control-flow-agnostic tokens (`call F`, `jmp F`, `cmp L`) [retrokit/fuzzy.py:67-80]. Instruction shapes are derived by extracting the instruction mnemonic combined with comma-separated operand type specifiers (`m` for memory operands, `r` for registers, and `i` for immediates) [retrokit/fuzzy.py:84-85].

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["RawInstructionStream"] --> B["RegisterAbstraction"]
      B --> C["AddressAndConstantMasking"]
    end
    subgraph "Code Entity Space"
      D["retrokit/fuzzy.py:normalise"] --> E["retrokit/fuzzy.py:_operand"]
      E --> F["retrokit/fuzzy.py:_norm_num"]
      F --> G["ShapeSequenceGeneration"]
    end
    A --> D
```
*Figure 1: Normalization Pipeline mapping raw instructions to shape tokens.*

Sources: `retrokit/fuzzy.py:30-87`

---

### 4-Gram Indexing and Candidate Filtering

To prevent costly pairwise string comparisons across thousands of library signatures, the `Model` class [retrokit/fuzzy.py:89-110] builds an inverted index over instruction shape 4-grams. The helper function `_grams()` [retrokit/fuzzy.py:148-150] slides a window of size `GRAM` (4) across the shape sequence. 

During index construction, 4-grams that appear in more than 5% of all signatures (or a threshold of 50) are flagged as common and excluded from the inverted index lookup (`self.common`) [retrokit/fuzzy.py:107-108]. Candidates are filtered by matching their rare 4-grams against the inverted index, restricting deep evaluations to the top matching signature candidates (`TOP = 10`) [retrokit/fuzzy.py:25].

```mermaid
graph TD
    subgraph "Natural Language Space"
      H["SignatureDatabase"] --> I["FourGramExtraction"]
      I --> J["InvertedIndexLookup"]
    end
    subgraph "Code Entity Space"
      K["retrokit/fuzzy.py:Model"] --> L["retrokit/fuzzy.py:_grams"]
      L --> M["Model.index"]
      M --> N["CommonGramFilter"]
    end
    H --> K
```
*Figure 2: Indexing and candidate filtering architecture.*

Sources: `retrokit/fuzzy.py:89-110`, `retrokit/fuzzy.py:148-150`

---

### Caching Layer

Normalizing thousands of signature byte patterns during every execution phase is computationally expensive. The `_Cache` class [retrokit/fuzzy.py:111-146] caches normalized signatures on disk inside `~/.retrokit/cache/fuzzy-v1.pickle` [retrokit/fuzzy.py:117]. 

Signatures are keyed using a SHA-1 hash (`hashlib.sha1`) calculated from the raw byte pattern (with masked bytes represented uniformly) combined with a boolean mask array [retrokit/fuzzy.py:126-127]. If the cache file is missing or corrupted, the system falls back gracefully to live normalization and attempts to flush a new cache file upon completion (`_Cache.save`) [retrokit/fuzzy.py:121-122, 135-146].

Sources: `retrokit/fuzzy.py:111-146`

---

### Scoring, Callee Agreement, and Thresholds

Once candidate signatures are shortlisted, similarity is computed using sequence matching and order-free bag comparisons. The ratio metric uses `difflib.SequenceMatcher` via `_ratio()` [retrokit/fuzzy.py:152-158], guarded by quick-ratio preconditions. Order-free bag similarity is evaluated via `_bag()` [retrokit/fuzzy.py:161-168], which survives basic-block reordering by comparing bigram counters of instruction shapes.

Key matching thresholds and constraints are defined as module constants [retrokit/fuzzy.py:20-29]:
* `MIN_INSNS`: 10 instructions (shorter functions are excluded or require strict callee corroboration) [retrokit/fuzzy.py:20].
* `ACCEPT`: 0.80 similarity required independently [retrokit/fuzzy.py:21].
* `ACCEPT_CALLEES`: 0.70 similarity required when at least one callee name agrees [retrokit/fuzzy.py:22].
* `MARGIN`: 0.08 separation required over the second-best mismatching name [retrokit/fuzzy.py:23].
* `WRAPPER`: 20 instructions; functions shorter than this that call other functions require a callee match [retrokit/fuzzy.py:27].

Sources: `retrokit/fuzzy.py:20-29`, `retrokit/fuzzy.py:152-173`

---

# Page: MCP Server and AI Agent Integration

# MCP Server and AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MCP.md](docs/MCP.md)
- [retrokit/formats.py](retrokit/formats.py)
- [retrokit/mcp_server.py](retrokit/mcp_server.py)
- [tests/test_formats.py](tests/test_formats.py)

</details>



The purpose of this section is to provide an overview of the agent-facing Model Context Protocol (MCP) server interface implemented in `retrokit`. This subsystem exposes analyzed game workspaces to AI coding assistants via standard input/output, enabling automated reverse engineering workflows, querying of decompiled structures, recording name proposals, and triggering re-exports.

Sources: [docs/MCP.md:1-7](), [retrokit/mcp_server.py:1-15]()

---

## 6.1 MCP Tools and Protocol

The `retrokit mcp` command runs a local server speaking newline-delimited JSON-RPC 2.0 over `stdin` and `stdout` [docs/MCP.md:32-34](). It requires no external network packages and uses workspace caching to inspect exports safely [docs/MCP.md:32-36](), [retrokit/mcp_server.py:70-83](). Read-only tools inspect the decompiled output (`decomp/*`) for functions, cross-references, strings, and control flow graphs, while mutating tools write safely to the `notes/` directory (`notes/names_<topic>.csv` and `notes/<topic>.md`) [docs/MCP.md:12-14](). 

For full details on transport specifics, workspace caching behavior, individual read parameters, and mutating tools like `propose_names`, `write_note`, and `reexport`, see [MCP Tools and Protocol](#6.1).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["AgentDecompilationQuery"] --> B["IdentifyTargetFunction"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        B --> C["retrokit/mcp_server.py:Workspace.resolve"]
        C --> D["retrokit/mcp_server.py:Workspace.load"]
        D --> E["decomp/functions.csv"]
        D --> F["decomp/_decompiled.c"]
    end

    A:::class
    Sources: [docs/MCP.md:81-100](), [retrokit/mcp_server.py:70-168]()
```

Sources: [docs/MCP.md:32-103](), [retrokit/mcp_server.py:70-182]()

---

## 6.2 Agent Guidance and Prompts

To drive effective reverse engineering sessions, AI agents require explicit behavioral guidelines, naming conventions, and analysis patterns. The repository supplies operational instructions through `AGENTS.md` and systematic prompt recipes in `docs/AGENT_PROMPTS.md`. These guidelines instruct agents on how to systematically traverse pointer tables, analyze library functions, verify confidence markers (`V` for verified vs. `G` for guessed), and stage batch re-exports safely.

For conventions, operational guardrails, and automated recipes for driving multi-step analysis tasks with LLM agents, see [Agent Guidance and Prompts](#6.2).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL1["AgentAnalysisTask"] --> NL2["ReviewLibrarySignatures"]
        NL2 --> NL3["ProposeVerifiedNames"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        NL3 --> CE1["retrokit/mcp_server.py:Workspace.LABEL"]
        CE1 --> CE2["notes/names_topic.csv"]
        CE2 --> CE3["retrokit/mcp_server.py:Workspace.job"]
    end

    Sources: [docs/MCP.md:104-124](), [retrokit/mcp_server.py:70-90]()
```

Sources: [docs/MCP.md:104-124](), [retrokit/mcp_server.py:70-90]()

---

# Page: MCP Tools and Protocol

# MCP Tools and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MCP.md](docs/MCP.md)
- [retrokit/formats.py](retrokit/formats.py)
- [retrokit/ghidra_scripts/CreateFunctionsAtEntries.java](retrokit/ghidra_scripts/CreateFunctionsAtEntries.java)
- [retrokit/mcp_server.py](retrokit/mcp_server.py)
- [tests/test_formats.py](tests/test_formats.py)
- [tests/test_mcp.py](tests/test_mcp.py)

</details>



This document covers the Model Context Protocol (MCP) server implementation in `retrokit`, providing AI agents and external clients with direct, structured query and mutation access to reverse-engineering workspaces over newline-delimited JSON-RPC via standard input/output (`stdio`) [docs/MCP.md:1-7, retrokit/mcp_server.py:1-15]().

---

## 1. Protocol Architecture and JSON-RPC Transport

The MCP server runs as a local subcommand process (`retrokit mcp`) and communicates using JSON-RPC 2.0 messages formatted as newline-delimited JSON objects over `sys.stdin` and `sys.stdout` [docs/MCP.md:34-36, retrokit/mcp_server.py:7-15](). It requires no network sockets or external dependencies beyond standard library modules.

The protocol lifecycle consists of:
1. **Initialization**: The client sends an `initialize` request with a protocol version (e.g. `"2025-06-18"`), and the server responds with server metadata (`serverInfo`, supported capabilities) [tests/test_mcp.py:82-85]().
2. **Notification**: The client acknowledges with `notifications/initialized` [tests/test_mcp.py:86]().
3. **Tool Discovery**: The client requests available tools via `tools/list`, receiving a JSON schema array for each tool [tests/test_mcp.py:87-90]().
4. **Tool Execution**: The client invokes tools using `tools/call` with parameters, returning result payloads wrapped in MCP content blocks [tests/test_mcp.py:76-80]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLMAgentOrClient"]
    end
    subgraph "CodeEntitySpace"
        B["retrokit/mcp_server.py:Server.handle"]
        C["retrokit/mcp_server.py:Workspace"]
        D["decomp/* Files"]
    end
    A -->|"JSON-RPC stdio"| B
    B -->|"dispatch tool call"| C
    C -->|"read cache"| D
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `docs/MCP.md:34-36`, `retrokit/mcp_server.py:1-15`, `tests/test_mcp.py:76-92`

---

## 2. Workspace Caching and State Management

To maintain low latency during interactive agent sessions, the server encapsulates workspace state inside the `Workspace` class [retrokit/mcp_server.py:70-83](). Because analysis outputs can be regenerated asynchronously via re-export tasks, the workspace implements a lazy-loading synchronization mechanism based on file modification stamps (`_files_stamp()`) [retrokit/mcp_server.py:85-95]().

When any tool accesses workspace data, `Workspace.load()` checks modification times on core export artifacts (`functions.csv`, `calls.txt`, `fixups.txt`, `strings.txt`, and the decompiled C source file). If timestamps differ from the cached stamp, dictionaries for functions, call graphs, fixups, strings, data symbols, and line offsets are rebuilt in memory [retrokit/mcp_server.py:85-155]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        E["retrokit/mcp_server.py:Workspace._files_stamp"]
        F["retrokit/mcp_server.py:Workspace.load"]
        G["decomp/functions.csv"]
        H["decomp/calls.txt"]
        I["decomp/fixups.txt"]
        J["decomp/strings.txt"]
    end
    E -->|"check mtime"| G
    E -->|"check mtime"| H
    E -->|"check mtime"| I
    E -->|"check mtime"| J
    E -->|"stale ? reload"| F
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `retrokit/mcp_server.py:70-155`

---

## 3. Read-Only Query Tools

Read tools inspect the analysis output directory (`decomp/`) without altering workspace files, ensuring fast and side-effect-free execution [docs/MCP.md:101-102, retrokit/mcp_server.py:12-14](). 

The core read tools include:
* `workspace_info`: Returns high-level metadata regarding the executable format, DOS extender, compiler, calling convention, and function naming statistics [docs/MCP.md:83]().
* `libraries`: Reports detected period libraries (Miles, HMI, Smacker, zlib) with evidence and version notes [docs/MCP.md:84]().
* `list_functions`: Filters and sorts functions by name regex patterns, categorization (`all`/`named`/`unnamed`), address, size, or caller counts [docs/MCP.md:85]().
* `get_function`: Extracts decompiled C source code alongside caller/callee metadata for up to 20 functions simultaneously [docs/MCP.md:87]().
* `call_graph`: Traverses call trees in callers, callees, or bidirectional modes up to a specified depth [docs/MCP.md:88]().
* `xrefs`: Locates all code references (calls) and data references (relocations/fixups) pointing to a specific address [docs/MCP.md:89]().
* `search_code`: Executes regular expression searches across the decompiled C codebase [docs/MCP.md:90]().
* `strings`: Matches string literals and links them to referencing functions [docs/MCP.md:91]().
* `pointer_tables`: Resolves function pointer tables and structured record arrays stored in data sections [docs/MCP.md:92]().
* `disassemble` and `read_bytes`: Provide direct inspection of raw x86 instructions and patched binary image memory [docs/MCP.md:93-94]().

Sources: `docs/MCP.md:81-94`, `retrokit/mcp_server.py:70-182`

---

## 4. Mutating and State-Writing Tools

Unlike read queries, mutating tools record agent discoveries or trigger heavy background processing. Writes are strictly sandboxed to the `notes/` and `logs/` subdirectories [docs/MCP.md:101-102, retrokit/mcp_server.py:12-14]().

### Proposing Names (`propose_names`)
Agents submit name and confidence proposals for functions or data addresses via `propose_names` [docs/MCP.md:95](). Proposals are written to `notes/names_<topic>.csv` [docs/MCP.md:95](). The server validates input identifiers against regular expression constraints (`IDENT`) and checks address validity before persisting [retrokit/mcp_server.py:32-33, test_mcp.py:115-128](). Subsequent proposals for the same address within a topic overwrite previous entries [docs/MCP.md:95, test_mcp.py:124-126]().

### Writing Notes (`write_note`)
Agents record structured findings, structure offsets, format descriptions, or open questions using `write_note`, which appends text entries into topic-specific markdown files under `notes/<topic>.md` [docs/MCP.md:97, test_mcp.py:132-136]().

### Re-export Pipeline (`reexport`)
To apply accumulated name proposals (`notes/names_*.csv`) back into Ghidra and regenerate the export artifacts (`decomp/`), the agent invokes `reexport` with `confirm=true` [docs/MCP.md:98](). This spawns a background subprocess running the Ghidra headless pipeline [docs/MCP.md:98, retrokit/mcp_server.py:12-14](). Progress and exit codes are tracked asynchronously via `reexport_status`, and the `Workspace` instance automatically reloads upon detecting updated export timestamps [docs/MCP.md:98-99]().

Sources: `docs/MCP.md:95-99`, `retrokit/mcp_server.py:1-15`, `tests/test_mcp.py:114-140`

---

# Page: Agent Guidance and Prompts

# Agent Guidance and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/AGENT_PROMPTS.md](docs/AGENT_PROMPTS.md)

</details>



## Purpose and Scope
This section details the conventions, operational recipes, and prompt templates designed for Large Language Model (LLM) agents assisting with reverse-engineering legacy 32-bit DOS (LE/LX, Watcom) and Win32 PE games using `retrokit`. It covers workspace interaction protocols via the Model Context Protocol (MCP), structured task templates defined in `docs/AGENT_PROMPTS.md` [docs/AGENT_PROMPTS.md:1-76](), environment setup guidelines from `AGENTS.md` [AGENTS.md:1-38](), and safety rules governing game assets versus repository code contributions.

---

## 1. AGENTS.md Conventions and Environment Setup

When an AI agent is deployed to analyze a game binary workspace, it operates primarily through the Model Context Protocol (MCP) server or by parsing flat files generated during the analysis pipeline. 

### Environment Initialization
An agent or developer must verify the environment before launching analysis workflows:
1. Run diagnostic checks using `retrokit doctor` [AGENTS.md:9-10]().
2. Install the LE loader extension if required: `retrokit install-loader` [AGENTS.md:9-10]().
3. Initialize the analysis workspace: `retrokit info GAME.EXE` followed by `retrokit analyze GAME.EXE`, which populates the `<GAME>_analysis/` directory [AGENTS.md:11]().
4. Connect the MCP client to the workspace [AGENTS.md:12-13]() using the standard command structure:
   ```bash
   claude mcp add retrokit -- retrokit mcp /abs/path/GAME_analysis
   ```

### Natural Language Space to Code Entity Space Mapping
The following diagram illustrates how natural language agent goals map to concrete code entities, MCP server handlers, and workspace file artifacts within `retrokit`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A1["Identify Main Game Loop"]
        A2["Analyze PRNG / World Gen"]
        A3["Inspect Function Code"]
    end

    subgraph MCPToolSpace ["MCP Server & Client Tools"]
        B1["workspace_info()"]
        B2["get_function() / search_code()"]
        B3["propose_names() / write_note()"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C1["retrokit/mcp_server.py"]
        C2["retrokit/pipeline.py"]
        C3["decomp/functions.csv"]
        C4["decomp/*_decompiled.c"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B2
    B1 --> C1
    B2 --> C1
    B3 --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
```
*Sources: [AGENTS.md:1-23](), [docs/AGENT_PROMPTS.md:1-10]()*

---

## 2. Task Recipes and Prompt Structures (`docs/AGENT_PROMPTS.md`)

Structured task templates provide rigorous constraints for LLM agents operating on decompiled outputs. Every prompt template enforces strict rules regarding verification, confidence notation, and output formats.

### Common Header Structure
Prompts supplied to agents include a standard header defining the target platform, workspace paths, and output conventions [docs/AGENT_PROMPTS.md:12-38]():
* **Platform Specification**: E.g., DOS/4GW + Watcom C or Win32 + MSVC [docs/AGENT_PROMPTS.md:15-16]().
* **Workspace Inventory**: 
  * `decomp/<exe>_decompiled.c`: Decompiled C source for all functions (`FUN_<addr>`) [docs/AGENT_PROMPTS.md:20-21]().
  * `decomp/memory_blocks.txt`: Code and data ranges [docs/AGENT_PROMPTS.md:20-22]().
  * `decomp/functions.csv`, `calls.txt`, `strings.txt`, `fixups.txt`, `imports.txt` [docs/AGENT_PROMPTS.md:22-27]().
* **Confidence Marking**: Agents must mark claims as either `V` (verified by code analysis) or `G` (guess) [docs/AGENT_PROMPTS.md:33-34]().
* **Output Artifacts**: Findings are written to `<OUT>/notes/<topic>.md` and name proposals to `<OUT>/notes/names_<topic>.csv` with headers `addr,name,confidence,comment` [docs/AGENT_PROMPTS.md:35-36]().

### Agent Operation Lifecycle
```mermaid
sequenceDiagram
    participant Agent as "LLM Agent"
    participant MCP as "mcp_server.py"
    participant Workspace as "Analysis Workspace"
    participant Ghidra as "Headless Ghidra / reexport"

    Agent->>MCP: call workspace_info()
    MCP->>Workspace: Read metadata & memory blocks
    Workspace-->>MCP: Return layout info
    MCP-->>Agent: Workspace details
    Agent->>MCP: call get_function(FUN_00012345)
    MCP->>Workspace: Read decomp/*_decompiled.c
    Workspace-->>MCP: Return function body
    MCP-->>Agent: Decompiled code source
    Agent->>MCP: propose_names(addr, name, confidence)
    MCP->>Workspace: Write to notes/names_*.csv
    Note over Agent,Workspace: One agent coordinates re-export
    Agent->>Ghidra: reexport(confirm=true)
    Ghidra->>Workspace: Apply names to Ghidra database
```
*Sources: [AGENTS.md:12-18](), [docs/AGENT_PROMPTS.md:1-10]()*

---

## 3. Specialized Analysis Workflows (Tasks A through D)

`docs/AGENT_PROMPTS.md` outlines four distinct analytical tasks that divide complex game codebases into manageable agent workloads.

### Task A — Program Structure and Game State
* **Focus**: `main()` and startup sequences, command-line argument parsing, main game loop order (input, tick, render, flip), timer/tick rates, level initialization and teardown [docs/AGENT_PROMPTS.md:40-46]().
* **Data Tracking**: Tracing every data file load operation to its receiving global variable and in-memory struct layout, cross-checked against save-game dumps [docs/AGENT_PROMPTS.md:43-45]().

### Task B — World / Level Generator (Deterministic Core)
* **Focus**: Full understanding of world generation routines, Pseudo-Random Number Generator (PRNG) formula extraction with exact bit-width semantics [docs/AGENT_PROMPTS.md:48-55]().
* **Deliverables**: Notes detailing function maps, constant tables, and a faithful Python port featuring a `__main__` block that compares output against reference binary dumps to report percentage match metrics [docs/AGENT_PROMPTS.md:50-54]().

### Task C — Entities / AI / Rules
* **Focus**: Entity ("thing") struct size and field offsets, pool allocation mechanisms, spatial indices, class descriptor tables containing function pointers, state machine update dispatchers, and weapon/ability tables [docs/AGENT_PROMPTS.md:58-63]().

### Task D — Renderer and World Representation
* **Focus**: Map memory layouts used by rendering subsystems (planes, strides, coordinate scales), camera models (position, FOV, near/far planes, fog), terrain texturing math, and sprite drawing routines (scaling, animation frames, translucency) [docs/AGENT_PROMPTS.md:65-72]().

---

## 4. Repository Contribution and Development Rules for Agents

When AI agents assist in developing `retrokit` itself (rather than analyzing a game binary), strict rules govern testing, signatures, and legal safety.

### Testing and Baselines
* **Unit Tests**: Run Python unit tests without Ghidra dependencies using [AGENTS.md:31]():
  ```bash
  python -m unittest discover -s tests
  ```
* **Full Pipeline Regression Tests**: Execute full integration tests against synthetic fixtures [AGENTS.md:32-34]():
  ```bash
  WATCOM=<Path> GHIDRA_INSTALL_DIR=<Path> python tests/run_tests.py -v
  ```
  Metrics are evaluated against `tests/baseline.json`. Regressions fail the test run; `--update-baseline` is permitted only after verified improvements [AGENTS.md:33-34]().

### Copyright and Safety Guardrails
* **No Game Assets in Repository**: Game executables, game data, decompiled game source code, and proper names of analyzed commercial games must **never** be committed to the repository, included in pull requests, or referenced in commit messages [AGENTS.md:24-25, 35-36]().
* **Library Signatures**: Library signatures (`.sig.gz`) must be built exclusively from open-source or public-domain code via `scripts/build_sigs.py` [AGENTS.md:36-37]().

---
Sources: [AGENTS.md:1-38](), [docs/AGENT_PROMPTS.md:1-76]()

---

# Page: Testing, CI and Project Governance

# Testing, CI and Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [retrokit/doctor.py](retrokit/doctor.py)

</details>



## Purpose and Scope

This page provides an overview of the quality gates, test harnesses, continuous integration (CI) workflows, and project governance frameworks established for `retrokit`. The testing and verification subsystem ensures that headless Ghidra orchestration, binary parsing, loader registration, and decompiler analysis remain deterministic and robust across supported platforms (Linux and Windows). 

As a parent page, this section summarizes the validation infrastructure at a high level. Detailed specifications, fixture generation steps, evaluation metrics, and contribution workflows are documented in the respective child pages.

Sources: [.github/workflows/tests.yml:1-88](), [retrokit/doctor.py:1-92]()

---

## 7.1 Test Suite and Fixtures

The testing infrastructure combines standard Python unit tests with end-to-end pipeline integration tests against historical DOS and Win32 executable fixtures. The test suite verifies both the standalone utility modules and the headless Ghidra analysis workflows. The test harness orchestrates fixture building, environment validation via diagnostic checks, and regression profiling.

For details, see [Test Suite and Fixtures](#7.1).

Sources: [.github/workflows/tests.yml:23-81]()

---

## 7.2 Quality Baselines and Evaluation

To prevent regressions in decompiler output quality, symbol recovery, and calling convention detection, `retrokit` utilizes structured performance baselines. Analysis metrics generated during test runs are compared against expected thresholds, tracking metrics such as identified functions, applied data types, and structural signature matches.

For details, see [Quality Baselines and Evaluation](#7.2).

Sources: [.github/workflows/tests.yml:75-79]()

---

## 7.3 CI, Mirroring and Contribution Policy

Continuous integration is managed via GitHub Actions workflows that execute automated unit testing, dependency caching, Ghidra installation, loader compilation, and matrix-based pipeline validation on Ubuntu and Windows runners. Repository operations coordinate synchronization, issue tracking templates, security advisories, and licensing requirements.

For details, see [CI, Mirroring and Contribution Policy](#7.3).

Sources: [.github/workflows/tests.yml:1-88](), [retrokit/doctor.py:1-92]()

---

## Validation and CI Architecture

The following diagram illustrates how natural language verification tasks map to the underlying code entities during continuous integration and local testing (`retrokit doctor`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Environment Validation"] --> B["Loader Installation"]
        B --> C["Pipeline Execution"]
        C --> D["Regression Comparison"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["retrokit/doctor.py:checks()"] --> F["retrokit/ghidra.py:loader_status()"]
        F --> G["tests/run_tests.py"]
        G --> H["tests/baseline.json"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```

*Figure 1: Mapping test verification steps to core code entities.*

Sources: [.github/workflows/tests.yml:67-81](), [retrokit/doctor.py:13-81]()

---

## Diagnostic Pipeline Mapping

The verification workflow leverages automated checks to guarantee that all runtime prerequisites—including Java runtimes, Ghidra installations, Open Watcom specifications, and native tool permissions—are correctly configured before pipeline execution.

```mermaid
graph TD
    subgraph VerificationFlow["Verification Workflow"]
        J1["retrokit doctor"] --> J2["Check Python Version"]
        J1 --> J3["Check Capstone & Pillow"]
        J1 --> J4["Verify Ghidra & Java 21"]
        J1 --> J5["Verify LE/LX Loader & Cspecs"]
        J1 --> J6["Verify Executable Permissions"]
    end

    subgraph ImplementationModules["Implementation Modules"]
        M1["retrokit/doctor.py:checks()"]
        M2["retrokit/ghidra.py:find()"]
        M3["retrokit/ghidra.py:loader_status()"]
        M4["retrokit/paths.py"]
    end

    J2 --> M1
    J3 --> M1
    J4 --> M2
    J5 --> M3
    J6 --> M4
```

*Figure 2: Diagnostic check execution flow and module relationships.*

Sources: [retrokit/doctor.py:13-81]()

---

# Page: Test Suite and Fixtures

# Test Suite and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [retrokit/fuzzy.py](retrokit/fuzzy.py)
- [tests/README.md](tests/README.md)
- [tests/build_fixtures.py](tests/build_fixtures.py)
- [tests/fixtures/dos/src/engine.h](tests/fixtures/dos/src/engine.h)
- [tests/fixtures/dos/src/entity.c](tests/fixtures/dos/src/entity.c)
- [tests/fixtures/dos/src/main.c](tests/fixtures/dos/src/main.c)
- [tests/fixtures/dos/src/render.c](tests/fixtures/dos/src/render.c)
- [tests/fixtures/dos/src/util.c](tests/fixtures/dos/src/util.c)
- [tests/fixtures/dos/src/world.c](tests/fixtures/dos/src/world.c)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope
This page details the testing infrastructure of `retrokit`, covering the unit test suite (`tests/test_cli.py`), the synthetic binary fixture generator (`tests/build_fixtures.py`), the source code architecture of the test engine (`tests/fixtures/dos/src/`), and the end-to-end regression harness (`tests/run_tests.py`).

---

## 1. Unit Testing Framework (`tests/test_cli.py`)
The unit test suite runs independently of Ghidra to validate format detection, compiler specification registration, workspace management, CLI argument parsing, and signature roundtripping `[tests/test_cli.py:1-29]()`.

Key test classes include:
- `TestFindLe`: Validates Linear Executable header location via `formats.find_le()`, testing standard `e_lfanew` pointers, BW chain headers, and invalid formats `[tests/test_cli.py:35-61]()`.
- `TestRegisterCspecs`: Tests idempotent registration of custom Watcom compiler specifications into a target Ghidra installation `[tests/test_cli.py:62-79]()`.
- `TestWorkspace`: Verifies workspace roundtrip persistence and default directory naming conventions `[tests/test_cli.py:80-89]()`.
- `TestCli`: Tests CLI subcommand parser mappings and workspace error exits `[tests/test_cli.py:91-102]()`.
- `TestSigs`: Validates signature serialization roundtrips and synthetic pattern matching algorithms `[tests/test_cli.py:138-158]()`.

Sources: `[tests/test_cli.py:1-158]()`

---

## 2. Synthetic Fixture Sources and Generation (`tests/build_fixtures.py`)
To evaluate decompiler precision without using copyrighted game binaries, `retrokit` compiles synthetic test programs using Open Watcom `[tests/README.md:3-6]()`. The source code resides in `tests/fixtures/dos/src/` and exercises control flow structures, function pointer tables, variable arguments, switch statements, 64-bit integer arithmetic, and heap allocations `[tests/README.md:3-6]()`.

### Variant Configuration
`tests/build_fixtures.py` defines multiple build variants targeting different DOS extenders, compiler switches, and execution pipelines `[tests/build_fixtures.py:39-50]`:
- `dos4g_s`: DOS/4GW, stack calling convention (`-5s`), optimized (`-oneatx`) `[tests/build_fixtures.py:41]()`.
- `dos4g_r`: DOS/4GW, register calling convention (`-5r`), optimized `[tests/build_fixtures.py:42]()`.
- `dos32a_r`: DOS/32A extender, register convention `[tests/build_fixtures.py:43]()`.
- `pmodew_s`: PMODE/W extender, stack convention `[tests/build_fixtures.py:44]()`.
- `nt_s`: Win32 PE console program evaluated via the PE pipeline `[tests/build_fixtures.py:46]()`.
- `os2_r`: OS/2 Linear Executable with 16-bit thunk objects and DLL imports `[tests/build_fixtures.py:47]()`.
- `dos4g_r_bw`: LE executable wrapped inside a traditional DOS/4G "BW" header chain processed by `bw_bind()` `[tests/build_fixtures.py:48,96-111]()`.

### Source Annotations
Functions in `tests/fixtures/dos/src/` utilize source-level comment annotations parsed or validated by the test evaluator `[tests/README.md:34-35]` (`tests/fixtures/dos/src/engine.h:4-9`):
- `@noreturn`: Designates functions that never return control (e.g., `fatal()`) `[tests/fixtures/dos/src/engine.h:6]`, `[tests/fixtures/dos/src/util.c:8]`.
- `@table`: Marks functions that are exclusively referenced via function-pointer tables (e.g., entity update routines) `[tests/fixtures/dos/src/engine.h:7]`, `[tests/fixtures/dos/src/entity.c:6,12,44,55,67]`.
- `@varargs`: Identifies variadic parameter functions `[tests/fixtures/dos/src/engine.h:8]`, `[tests/fixtures/dos/src/util.c:8,20]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Test Specifications"]
        A["Variant Definitions\n(VARIANTS in build_fixtures.py)"]
        B["Source Annotations\n(@noreturn, @table, @varargs)"]
    end

    subgraph CodeEntitySpace ["Code Entities & Build Pipeline"]
        C["build_fixtures.build()"] --> D["Host Binaries Detection\nhost_bin()"]
        D --> E["Linker Execution\nwcl386 & wlib"]
        E --> F["Post-Processing\nbw_bind()"]
        F --> G["Artifact Generation\nengine.exe, engine.map, variant.json"]
    end

    A --> C
    B --> E

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Fixture generation pipeline bridging variant specifications to compiled artifacts.*

Sources: `[tests/build_fixtures.py:39-111](), [tests/fixtures/dos/src/engine.h:1-9]()`

---

## 3. Test Harness and Execution Pipeline (`tests/run_tests.py`)
The regression test harness coordinates building, loader verification, headless Ghidra analysis, and scoring `[tests/run_tests.py:1-10]`.

### Execution Flow
1. **Fixture Compilation**: `run_tests.py` invokes `build_fixtures.build()` for requested variants using the Open Watcom environment `[tests/run_tests.py:95-99]`.
2. **Loader Verification**: Runs `check_loader.py` to compare the `retrokit-le-loader` Java extension output against the independent Python LE model `[tests/run_tests.py:101-105]`.
3. **Headless Analysis**: Spawns `retrokit analyze` via `subprocess.run()` inside a thread pool, validating that the detected calling convention matches the expected variant spec `[tests/run_tests.py:33-51,106-111]`.
4. **Scoring & Baseline Comparison**: Evaluates decompilation output against `engine.map` and asserts metric regressions against `tests/baseline.json` `[tests/run_tests.py:54-78,113-138]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Execution Policy"]
    H["CLI Arguments\n(run_tests.py main)"]
    I["Regression Baselines\n(tests/baseline.json)"]
    end

    subgraph CodeEntitySpace ["Execution Harness & Evaluator"]
    J["build_fixtures.build()"] --> K["check_loader.check()"]
    K --> L["run_tests.analyze()"]
    L --> M["evaluate.evaluate()"]
    M --> N["run_tests.compare()"]
    end

    H --> J
    N --> I

    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: End-to-end regression test flow from invocation to comparative evaluation.*

Sources: `[tests/run_tests.py:33-138]()`

---

## 4. Evaluation Metrics and Baselines
`tests/README.md` and `tests/run_tests.py` define metrics tracked across test variants `[tests/README.md:25-33]`, `[tests/run_tests.py:27-30]`:

| Metric Category | Metric Name | Meaning |
|---|---|---|
| **Counts** (`HIGHER`) | `own_found`, `lib_found`, `lib_named`, `expect_found`, `own_params_ok`, `calls_args_ok`, `strings_found` | Higher scores indicate better recovery of functions, parameters, calls, and strings `[tests/run_tests.py:27]()`. |
| **Noise & Warnings** (`LOWER`) | `own_truncated`, `extraout`, `unaff`, `undefined8`, `in_reg`, `warnings`, `*_own` | Lower scores indicate cleaner decompilation without truncated functions or decompiler artifacts `[tests/run_tests.py:28-29]()`. |
| **Totals** (`TOTALS`) | `own_total`, `lib_total`, `calls_total`, `strings_total`, `expect_total` | Baseline denominator counts expected by the test suite `[tests/run_tests.py:30]()`. |

If metrics improve, the improvement is reported; if metrics regress, the test runner exits with a non-zero status unless `--update-baseline` is specified `[tests/run_tests.py:54-78,130-137]`.

Sources: `[tests/README.md:25-33]`, `[tests/run_tests.py:27-30]()`

---

# Page: Quality Baselines and Evaluation

# Quality Baselines and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/baseline.json](tests/baseline.json)
- [tests/evaluate.py](tests/evaluate.py)

</details>



## Purpose and Scope

The quality baseline and evaluation subsystem provides automated regression testing for retrokit's headless Ghidra decompilation and analysis pipeline. By comparing retrokit export artifacts against synthetic test binaries with known ground truth, the framework tracks functional recovery accuracy, parameter matching, and decompiler noise. The evaluation script `tests/evaluate.py` [tests/evaluate.py:1-17]() processes workspace exports against linker maps and C source annotations, while `tests/baseline.json` [tests/baseline.json:1-202]() acts as the repository of recorded metrics across diverse target architectures (`DOS/32A`, `DOS/4G`, `PMODE/W`, Win32 NT, and OS/2).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Ground Truth Space"]
        FixtureSources[""C Source Fixtures (tests/fixtures/dos/src/*.c)""]
        LinkerMap[""Watcom Linker Map (engine.map)""]
    end

    subgraph CodeEntitySpace["Code Entity & Analysis Space"]
        EvalScript[""tests/evaluate.py (evaluate function)""]
        ParserSources[""tests/evaluate.py:parse_sources()""]
        ParserMap[""tests/evaluate.py:parse_map()""]
        BaselineStore[""tests/baseline.json""]
    end

    FixtureSources -->|"Annotated Parameters & Strings"| ParserSources
    LinkerMap -->|"Symbol Addresses & Modules"| ParserMap
    ParserSources --> EvalScript
    ParserMap --> EvalScript
    EvalScript -->|"Regression Comparison"| BaselineStore

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [tests/evaluate.py:1-78](), [tests/baseline.json:1-202]()*

---

## Evaluation Architecture and Ground Truth

The evaluation script `tests/evaluate.py` extracts ground truth data from two primary sources:
1. **Fixture C Sources**: Located in `tests/fixtures/dos/src/` [tests/evaluate.py:27](), these files contain function definitions annotated with parameter lists, varargs, and comments like `@noreturn` or `@table` [tests/evaluate.py:30-49]().
2. **Linker Maps**: Generated by the Watcom linker (`engine.map`), mapping exact segment-offset or flat memory addresses to function symbols and module names [tests/evaluate.py:5-7]().

The analysis engine evaluates a given variant directory by reading the decompilation output artifacts located under `analysis/decomp/` [tests/evaluate.py:128-131]().

```mermaid
graph TD
    subgraph CodeEntitySpace["Evaluation Data Flow"]
        DecompDir[""analysis/decomp/ (Workspace Export)""]
        BlocksTxt[""memory_blocks.txt (parse_blocks)""]
        FixupsTxt[""fixups.txt (Table Slot Detection)""]
        EvalMain[""tests/evaluate.py:evaluate()""]
        ScoreOutput[""Evaluated Metrics Dict""]
    end

    DecompDir --> BlocksTxt
    DecompDir --> FixupsTxt
    BlocksTxt --> EvalMain
    FixupsTxt --> EvalMain
    EvalMain --> ScoreOutput

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [tests/evaluate.py:85-165]*

---

## Baseline Metrics Schema

The file `tests/baseline.json` stores dictionary structures for each supported target variant [tests/baseline.json:1-202](). Each variant records specific performance metrics divided between test fixture functions (`_own`) and runtime library symbols (`lib`):

* **Function Discovery**: `own_found`, `lib_found`, `lib_total`, `own_total` [tests/baseline.json:3-16]() — Tracking functions starting exactly at linker map addresses [tests/evaluate.py:10]().
* **Parameter & Signature Accuracy**: `own_params_ok`, `calls_args_ok`, `expect_found`, `expect_total` [tests/baseline.json:3-16]() — Verifying correct fixed parameter counts [tests/evaluate.py:12]() and inter-function call argument matching [tests/evaluate.py:13]().
* **Decompiler Noise & Artifacts**: `extraout`, `unaff`, `undefined8`, `in_reg`, `warnings` (along with their `_own` counterparts) [tests/baseline.json:7-25]() — Measuring the frequency of extra output parameters, unaffected register clutter, generic pointer types (`undefined8`), register-passed variables, and Ghidra warnings [tests/evaluate.py:15-16]().
* **String Recovery**: `strings_found`, `strings_total` [tests/baseline.json:18-19]() — Counting literal strings properly embedded and recognized in decompiled output [tests/evaluate.py:14]().

Sources: [tests/baseline.json:1-202](), [tests/evaluate.py:9-17]()

---

## Target Variants and Regression Tracking

`tests/baseline.json` maintains entries for several execution environments and dos extenders:
* `dos32a_r`: DOS/32A protected mode extender (release build) [tests/baseline.json:2-26]()
* `dos4g_r`: DOS/4G protected mode extender (release build) [tests/baseline.json:27-51]()
* `dos4g_r_bw`: DOS/4G build variant [tests/baseline.json:52-76]()
* `dos4g_s`: DOS/4G static build variant [tests/baseline.json:77-101]()
* `dos4g_s_od`: DOS/4G static optimized variant [tests/baseline.json:102-126]()
* `nt_s`: Win32 NT static PE variant [tests/baseline.json:127-151]()
* `os2_r`: OS/2 Linear Executable (LE) release variant [tests/baseline.json:152-176]()
* `pmodew_s`: PMODE/W static protected mode variant [tests/baseline.json:177-202]()

Regression comparisons are invoked by running `tests/evaluate.py` against a target variant directory, which outputs scoring differentials against these baseline records [tests/evaluate.py:3-7]().

Sources: [tests/baseline.json:1-202](), [tests/evaluate.py:1-17]()

---

# Page: CI, Mirroring and Contribution Policy

# CI, Mirroring and Contribution Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitea/workflows/github-mirror.yml](.gitea/workflows/github-mirror.yml)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/library.yml](.github/ISSUE_TEMPLATE/library.yml)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [docs/MAINTAINING.md](docs/MAINTAINING.md)

</details>



## Purpose and Scope
This page documents the repository maintenance policies, synchronization infrastructure between the self-hosted primary repository and public mirrors, issue triage guidelines, security disclosure protocols, and licensing terms for `retrokit`. It governs how contributions are handled, how code changes are synchronized, and how security boundaries (such as headless Ghidra execution and Model Context Protocol interfaces) are managed.

Sources: [docs/MAINTAINING.md:1-52](), [SECURITY.md:1-13]()

---

## 1. Gitea-to-GitHub Mirroring Architecture and Workflow

The primary source of truth for `retrokit` is a self-hosted Gitea instance, while GitHub serves as a public distribution and collaboration copy [docs/MAINTAINING.md:3-3]. Synchronization is maintained through two complementary mechanisms: a Gitea native push mirror and a fallback GitHub Actions workflow [.gitea/workflows/github-mirror.yml:1-12].

```mermaid
graph TD
    subgraph "Primary Repository"
        Gitea["Gitea Instance docs/MAINTAINING.md"]
        GiteaPush["Gitea Push Mirror docs/MAINTAINING.md"]
    end

    subgraph "Fallback Workflow"
        Workflow[".gitea/workflows/github-mirror.yml"]
        Runner["GitHub Actions Runner"]
    end

    subgraph "Public Copy"
        GitHub["GitHub Repository github.com/nautilusbits/retrokit"]
        Ruleset["GitHub Branch Ruleset docs/MAINTAINING.md"]
    end

    Gitea -->| "Sync on Push" | GiteaPush
    GiteaPush -->| "Force Push (Protected)" | GitHub
    Gitea -->| "Trigger Event" | Workflow
    Workflow -->| "Plain Push (No Force)" | Runner
    Runner -->| "PushREF:REF" | GitHub
    GitHub --> Ruleset
```
*Figure 1: Repository synchronization topology showing Gitea as the primary authority pushing to the protected GitHub public mirror.*

The native push mirror is configured within Gitea repository settings (`Settings -> Repository -> Mirror Settings`) and uses a fine-grained token with Contents and Workflows read/write permissions [docs/MAINTAINING.md:4-6]. Because the native mirror performs force pushes, `main` on GitHub is protected via branch rulesets blocking force-pushes and deletions [docs/MAINTAINING.md:6-9]. If a pull request is merged directly on GitHub, the mirror sync fails safely rather than overwriting divergent history [docs/MAINTAINING.md:6-9]. In such cases, maintainers pull the changes into Gitea before resuming synchronization [docs/MAINTAINING.md:42-47]:

```bash
git fetch github pull/123/head:pr-123
git log --oneline main..pr-123
git merge --no-ff pr-123
git push origin main
```

Alternatively, `.gitea/workflows/github-mirror.yml` provides a non-force push workflow executed by Gitea actions when `GITHUB_MIRROR_REPO` and `GITHUB_MIRROR_TOKEN` variables/secrets are configured [.gitea/workflows/github-mirror.yml:7-11].

Sources: [docs/MAINTAINING.md:1-52](), [.gitea/workflows/github-mirror.yml:1-48]()

---

## 2. Issue Templates and Bug/Library Reporting Policies

To maintain reproducibility and prevent the leakage of proprietary commercial game binaries, `retrokit` enforces structured reporting via GitHub issue templates. 

```mermaid
graph TD
    subgraph "User Input Space"
        UserBug["Bug Report .github/ISSUE_TEMPLATE/bug.yml"]
        UserLib["Library Request .github/ISSUE_TEMPLATE/library.yml"]
        SecReport["Security Report .github/ISSUE_TEMPLATE/config.yml"]
    end

    subgraph "Code and Knowledge Entity Space"
        InfoCmd["retrokit info / retrokit libs"]
        Fixtures["tests/fixtures (Open Watcom)"]
        KnowledgeCatalog["retrokit/knowledge/libraries.json"]
        SecAdvisory["GitHub Security Advisories"]
    end

    UserBug -->| "Requires" | InfoCmd
    UserBug -->| "Prefers" | Fixtures
    UserLib -->| "Updates" | KnowledgeCatalog
    SecReport -->| "Routes to" | SecAdvisory
```
*Figure 2: Issue triage routing connecting user reports to internal diagnostic commands, test fixtures, and knowledge catalogs.*

The issue templates enforce the following validation constraints:
* **Bug Reports (`bug.yml`)**: Explicitly prohibit attaching commercial game files, executables, or decompiled excerpts [.github/ISSUE_TEMPLATE/bug.yml:7-10]. Reporters must supply outputs from `retrokit info` or `retrokit libs` [.github/ISSUE_TEMPLATE/bug.yml:8-9], environment diagnostics from `retrokit doctor` [.github/ISSUE_TEMPLATE/bug.yml:34-36], and ideally small Open Watcom test reproducers akin to those found in `tests/fixtures` [.github/ISSUE_TEMPLATE/bug.yml:9-10].
* **Library Requests (`library.yml`)**: Signatures are restricted to open-source or public-domain libraries [.github/ISSUE_TEMPLATE/library.yml:6-7]. For proprietary libraries, detection rules (strings, DLL names, magic bytes), documented API names, and format descriptions are accepted into the catalog (`retrokit/knowledge/libraries.json`) without containing proprietary binaries [.github/ISSUE_TEMPLATE/library.yml:7-10].
* **Configuration (`config.yml`)**: Directs security disclosures away from public issues and into the private vulnerability reporting mechanism [.github/ISSUE_TEMPLATE/config.yml:1-6].

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-5](), [.github/ISSUE_TEMPLATE/bug.yml:1-38](), [.github/ISSUE_TEMPLATE/library.yml:1-26]()

---

## 3. Security Policy and Threat Boundaries

The security posture of `retrokit` is defined in `SECURITY.md` [SECURITY.md:1-13]. Because the toolkit interacts with untrusted legacy binaries and exposes automated agent interfaces, strict trust boundaries are established:

* **Headless Ghidra Execution**: `retrokit` executes Java-based Ghidra scripts headlessly against user-provided executables [SECURITY.md:3-4].
* **Loader Installation**: `retrokit install-loader` compiles and registers custom Java extensions locally within the Ghidra installation [SECURITY.md:3-4].
* **MCP Server Isolation**: When operating via `retrokit mcp`, Model Context Protocol clients are granted read access to analysis states and write access restricted strictly to the workspace's `notes/` directory [SECURITY.md:4-5].

Maintainers request that vulnerabilities allowing crafted executables, malformed data files, or workspace escapes to execute arbitrary code or write outside `notes/` be reported privately via the GitHub **Security** tab (`Report a vulnerability`) rather than public issues [SECURITY.md:9-11]. Only the latest release line receives security maintenance [SECURITY.md:13-13].

Sources: [SECURITY.md:1-13]()

---

## 4. Licensing and Notice Terms

The project is distributed under the Apache License, Version 2.0 [LICENSE:1-125]. Key compliance requirements derived from the license terms include:
* **Redistribution Terms**: Recipients of source or object forms must receive a copy of the Apache 2.0 License [LICENSE:89-95].
* **Modification Notices**: Modified files must carry prominent notices indicating that the files were altered [LICENSE:97-99].
* **Attribution**: Copyright, patent, trademark, and attribution notices from the source form must be retained in derivative works [LICENSE:100-104], along with any accompanying `NOTICE` text files [LICENSE:106-121].

Sources: [LICENSE:1-125]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [retrokit/cli.py](retrokit/cli.py)
- [retrokit/formats.py](retrokit/formats.py)
- [retrokit/mcp_server.py](retrokit/mcp_server.py)
- [tests/test_formats.py](tests/test_formats.py)

</details>



## Purpose and Scope

This wiki page defines domain-specific terms, binary file formats, compiler terminology, and internal architectural concepts used throughout the `retrokit` codebase. Each entry includes technical details regarding its implementation, data flow, and direct code pointers to the modules where these concepts are parsed, analyzed, or manipulated.

---

## Binary Formats and Loaders

### LE/LX (Linear Executable)
A 32-bit linear executable format originally designed for IBM OS/2 2.0 and later adopted by Watcom C/C++ developers for 32-bit DOS extenders (e.g., DOS/4GW). Unlike PE files, LE/LX images use a page-mapped object model where sections are mapped to virtual memory pages.
- **Implementation & Parsing**: Handled in `retrokit/formats.py` via the `LinearExecutable` class, which maps linear Ghidra addresses back to physical file offsets using the object table and page map [retrokit/formats.py:150-168]().
- **Detection**: Identified via `formats.find_le()` which checks for the `LE` or `LX` magic bytes and verifies header integrity [retrokit/formats.py:118-148]().

### PE (Portable Executable)
The standard 32-bit (and 64-bit) executable format for Windows NT and Win32 applications, common among games built with Microsoft Visual C++ (MSVC) from the mid-1990s onward.
- **Implementation & Parsing**: Identified and validated in `retrokit/formats.py` through standard DOS header `lfanew` offsets pointing to the `PE\0\0` signature.
- **Pipeline Integration**: Processed using Ghidra's built-in PE loader coupled with custom post-processing passes in `retrokit/ghidra_scripts/` and `retrokit/pipeline.py`.

### DOS Extender (DOS/4GW, PMODE/W, CauseWay, WDOSX)
A software layer that allows 32-bit protected-mode x86 DOS applications to run on top of raw DOS or real-mode environments by providing a 32-bit flat memory model and bridging DOS/BIOS interrupts.
- **Extender Types**: `retrokit` recognizes major period extenders including `DOS/4GW`, `DOS/32A`, `PMODE/W`, `CauseWay`, `WDOSX`, and `Phar Lap` [retrokit/formats.py:14-21]().
- **Identification**: Detected by scanning binary headers and stub strings inside `formats.identify()` [retrokit/formats.py:14-21]().

```mermaid
graph TD
    A["Binary File Input"] --> B{{"formats.identify()"}}
    B -->|LE/LX Magic| C["LinearExecutable Model"]
    B -->|PE Magic| D["Win32 PE Parser"]
    C --> E["DOS Extender Detection: DOS/4GW / PMODE/W / CauseWay"]
    D --> F["Rich Header & MSVC Version Extraction"]
    
    subclass A,B,C,D,E,F codeNode;
```
*Sources: [retrokit/formats.py:14-21](), [retrokit/formats.py:118-168]()*

---

## Toolchain and Compilation Artifacts

### Fixup
A relocation record or pointer reference pointing from one location in a binary to another (e.g., a data pointer inside code or a reference in a pointer table). Watcom and MSVC binaries rely heavily on fixups for navigating virtual memory tables.
- **Usage**: Extracted during the headless Ghidra analysis phase and dumped to `decomp/fixups.txt`. They form the backbone of pointer-table discovery and cross-referencing in `retrokit/mcp_server.py` [retrokit/mcp_server.py:119-128]().

### Cspec (Compiler Specification)
An XML-based Ghidra architecture definition file that specifies register conventions, parameter passing rules, stack cleanup responsibility, and return value locations for specific compilers.
- **Implementation**: `retrokit` ships custom Open Watcom compiler specifications (`watcom` and `watcomreg`) in `retrokit/le-loader/data/languages/`, registered via `retrokit install-loader` [README.md:27-33]().
- **Detection**: Selected automatically or overridden via the `--cspec` CLI flag [retrokit/cli.py:134-138]().

### OMF and COFF
Object Module Format (OMF) and Common Object File Representation (COFF) are object file formats used by linkers to produce executable binaries.
- **Signatures**: `retrokit` builds function signature databases (`.sig.gz`) from OMF libraries (Watcom via `wlink`) and COFF libraries (MSVC) using `retrokit sigs build` [retrokit/cli.py:17-18]().

### Rich Header
An undocumented cryptographic structure embedded in MSVC PE files between the DOS stub and the PE header. It records a compressed tally of the exact Microsoft toolchain components, versions, and build numbers used to compile each object file.
- **Parsing**: Parsed in `retrokit/formats.py` via `rich_header()` by searching for the `DanS` key and XOR-decoding build identifiers [retrokit/formats.py:51-68]().
- **Mapping**: Mapped to specific Visual C++ product versions (e.g., VC++ 6.0, VS 2003) via `msvc_version()` [retrokit/formats.py:71-88]().

### RTTI (Run-Time Type Information) and vtable
C++ language features preserved in MSVC binaries that enable `dynamic_cast`, `typeid`, and virtual method dispatch.
- **Recovery**: `retrokit/rtti.py` scans binary buffers for complete MSVC RTTI hierarchies (`CompleteObjectLocator`, `ClassHierarchyDescriptor`, `BaseClassDescriptor`) to recover C++ class names, inheritance trees, and virtual method tables (`vtables`) [retrokit/cli.py:100-111]().

```mermaid
graph TD
    A["Binary Executable Buffer"] --> B["rtti.scan()"]
    B --> C["Locate CompleteObjectLocator"]
    C --> D["Extract ClassHierarchyDescriptor"]
    D --> E["Parse BaseClassDescriptor List"]
    E --> F["Reconstruct vtables & Class Names"]
    F --> G["Generate Name Proposals & CSV Output"]

    subclass A,B,C,D,E,F,G codeNode;
```
*Sources: [retrokit/cli.py:100-111](), [retrokit/rtti.py:1-50]() (implicit)*

---

## Analysis Concepts and Internals

### Noreturn
An attribute or optimization flag indicating that a specific function never returns control to its caller (e.g., `exit()`, `abort()`, or unrecoverable error handlers).
- **Handling**: Ghidra sometimes incorrectly flags functions as `noreturn`. The `retrokit` analysis pipeline identifies and removes incorrect noreturn flags to ensure proper control flow graph generation [README.md:92]().

### Varargs (Variable Arguments)
Functions that accept a variable number of arguments (e.g., `printf`).
- **Pipeline Adjustment**: The analysis pipeline corrects parameter counts on varargs functions to prevent decompiler stack corruption and argument mismatch issues [ROADMAP.md:61-64]().

### Headless Ghidra
Running the Ghidra reverse engineering framework without its graphical user interface via batch scripts and custom Java analysis extensions.
- **Orchestration**: `retrokit` manages headless Ghidra instances through `retrokit/ghidra.py`, passing custom automation scripts from `retrokit/ghidra_scripts/` to analyze binaries in automated pipelines.

### Protection / Packer
Binaries wrapped with software protection, compression, or copy-protection mechanisms (e.g., UPX, SteamStub, SecuROM, SafeDisc).
- **Detection**: `formats.protection()` analyzes section characteristics, entry point locations, and entropy heuristics to flag packed or encrypted binaries, warning the user that Ghidra's output may represent the stub rather than game logic [tests/test_formats.py:56-70]().

---

## Toolkit Architecture and Workspace Items

### MCP (Model Context Protocol)
An open JSON-RPC protocol over standard input/output that allows AI assistants (such as Claude Code) to query workspaces and invoke tools.
- **Server Implementation**: `retrokit mcp` initializes an MCP server via `retrokit/mcp_server.py`, allowing agents to inspect functions, call graphs, strings, and fixups, as well as propose names and trigger background re-exports [retrokit/mcp_server.py:1-15]().

### Workspace
An isolated directory structure containing the state, logs, Ghidra project files, and exported artifacts of an analyzed binary.
- **Layout**: Managed by `retrokit/workspace.py` and `retrokit/cli.py`, containing `retrokit.json`, a `decomp/` directory with code and indexes, a `notes/` directory for name proposals, and a `ghidra_project/` folder [README.md:46-60]().

```mermaid
graph TD
    A["retrokit analyze GAME.EXE"] --> B["Workspace Directory: GAME_analysis/"]
    B --> C["retrokit.json: Configuration & State"]
    B --> D["decomp/: C Code, CSV Indexes, Call Graphs"]
    B --> E["notes/: CSV Name Proposals & Markdown Notes"]
    B --> F["ghidra_project/: Underlying Ghidra Project"]
    B --> G["logs/: Pipeline Execution Logs"]

    subclass A,B,C,D,E,F,G codeNode;
```
*Sources: [README.md:46-60](), [retrokit/cli.py:121-144]() (implicit)*

### Decomp
The export subdirectory (`decomp/`) within a workspace containing all flattened text analysis artifacts.
- **Artifacts**: Includes `<exe>_decompiled.c`, `functions.csv`, `calls.txt`, `strings.txt`, `fixups.txt`, `data_symbols.txt`, and `imports.txt` [README.md:52-59]().

### Sig & Fuzzy Tier
A mechanism for identifying standard library functions compiled into third-party binaries.
- **Sig Files**: Compressed signature databases (`.sig.gz`) matched against binary code blocks [README.md:84-87]().
- **Fuzzy Tier**: Implemented in `retrokit/fuzzy.py`, this component handles approximate signature matching for different compiler versions using instruction shape normalization, 4-grams, and callee scoring [README.md:86-87]().

### Baseline
A quantitative metrics snapshot stored in `tests/baseline.json` that tracks pipeline effectiveness (e.g., function counts, unresolved references, prototype success rates) across a reference test corpus to prevent regressions.
- **Evaluation**: Evaluated using the regression harness and scoring functions in `tests/` [ROADMAP.md:59-60]().

---
Sources: [README.md:27-100](), [ROADMAP.md:20-64](), [retrokit/cli.py:100-144](), [retrokit/formats.py:14-88](), [retrokit/mcp_server.py:1-128](), [tests/test_formats.py:56-70]()