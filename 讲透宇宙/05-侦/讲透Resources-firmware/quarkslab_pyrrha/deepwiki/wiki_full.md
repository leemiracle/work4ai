# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/license.md](docs/license.md)
- [src/pyrrha_mapper/__init__.py](src/pyrrha_mapper/__init__.py)
- [src/pyrrha_mapper/types.py](src/pyrrha_mapper/types.py)

</details>



Pyrrha is a firmware cartography tool designed to analyze complex firmware images by producing multi-level navigational databases compatible with **NumbatUI** and **Sourcetrail** [README.md:1-26](). It enables security analysts and researchers to explore import/export relationships between executables, firmware-wide call graphs, and fully decompiled binary structures [README.md:19-22]().

## High-Level Architecture

The Pyrrha architecture follows a pipeline pattern, starting from the command-line interface, passing through specialized analysis mappers, leveraging a unified disassembler backend abstraction layer, and finally emitting Numbat database artifacts (`*.srctrldb` and `*.srctrlprj`) [README.md:55](), [src/pyrrha_mapper/types.py:21-29]().

```mermaid
graph TD
    CLI["CLI (\"pyrrha\")"] --> Mappers["Mappers (\"pyrrha_mapper.mappers\")"]
    Mappers --> BackendLayer["BackendLayer (\"pyrrha_mapper.backend\")"]
    BackendLayer --> NumbatDB["NumbatDatabase (\"*.srctrldb\")"]

    subgraph "Execution Pipeline"
        CLI --> Mappers
        Mappers --> BackendLayer
        BackendLayer --> NumbatDB
    end
```
Sources: [README.md:1-27](), [src/pyrrha_mapper/types.py:21-29]()

The mapping between logical subsystems and concrete code components in the codebase is structured as follows:

```mermaid
graph LR
    UserCmd["CommandLine (\"cli.py\")"] --> MapperEngine["MapperEngine (\"FileSystemImportsMapper\", \"InterImageCGMapper\", \"DecompilMapper\")"]
    MapperEngine --> DisassemblerBackend["DisassemblerBackend (\"base.py\", \"ida_domain.py\", \"pyghidra\")"]
    DisassemblerBackend --> DatabaseExport["DatabaseExport (\"numbat\")"]

    subgraph "System Subsystems"
        UserCmd
        MapperEngine
        DisassemblerBackend
        DatabaseExport
    end
```
Sources: [src/pyrrha_mapper/__init__.py:1-23](), [src/pyrrha_mapper/types.py:21-29]()

## Child Pages and Documentation Structure

Pyrrha's documentation and architecture are organized into the following child pages:

- **1.1. Installation and Getting Started**: Covers installation via `pip` or `pipx`, optional disassembler requirements (IDA Pro and Ghidra), environment variables (`IDADIR`, `GHIDRA_INSTALL_DIR`), running a mapping run, and opening results in NumbatUI [README.md:39-48](), [docs/index.md:14-97](). For details, see [Installation and Getting Started](#1.1).
- **1.2. Visualizing Results in NumbatUI**: Explains how generated `.srctrldb` and `.srctrlprj` files map to NumbatUI concepts such as classes, typedefs, imports, symlinks, and functions [README.md:19-38](), [docs/index.md:92-97](). For details, see [Visualizing Results in NumbatUI](#1.2).
- **1.3. Release History and Project Evolution**: Summarizes historical milestones from `CHANGELOG.md`, including the transition from Quokka/SourcetrailDB to `numbat` and native IDA/Ghidra backends, CLI enhancements, and versioning [CHANGELOG.md:1-83](). For details, see [Release History and Project Evolution](#1.3).

Sources: [README.md:39-59](), [docs/index.md:14-97](), [CHANGELOG.md:1-83]()

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/license.md](docs/license.md)

</details>



This leaf page covers the installation procedures for `pyrrha-mapper` and its visualization counterparts, optional disassembler requirements (IDA Pro and Ghidra), environment variable configuration (`IDADIR`, `GHIDRA_INSTALL_DIR`), running a first firmware mapping operation, and loading the outputs into NumbatUI.

## Purpose and Scope

Pyrrha is a firmware cartography tool [README.md:19-22]() designed to ingest binaries, filesystems, and symbol files, producing architectural databases compatible with code graph explorers like NumbatUI [README.md:24-26]() and Sourcetrail [docs/installation.md:8](). This guide details setting up the Python runtime environment, acquiring required disassembler backends for advanced mappers, configuring system paths, executing a sample workflow, and inspecting the resulting `.srctrldb` and `.srctrlprj` files [docs/index.md:93-94]().

Sources: [README.md:19-26](), [docs/installation.md:8](), [docs/index.md:93-94]()

---

## 1. Installation via pip and pipx

Pyrrha is distributed as a Python package (`pyrrha-mapper`) [docs/installation.md:24]() requiring Python ≥ 3.10 [docs/installation.md:17](). It can be installed directly in an active virtual environment using `pip` or isolated via `pipx`.

```bash
# Create and activate a virtual environment
python3 -m venv venv
source venv/activate

# Install the latest stable release from PyPI
pip install pyrrha-mapper

# Alternatively, install directly from the GitHub repository
pip install 'pyrrha @ git+https://github.com/quarkslab/pyrrha'
```

To build documentation or run development workflows locally, install optional dependency extras like `[doc]` [docs/installation.md:85]():
```bash
pip install 'pyrrha-mapper[doc]'
```

Sources: [docs/installation.md:17-30](), [docs/installation.md:85]()

---

## 2. Optional IDA and Ghidra Backend Requirements

While the lightweight filesystem mapper (`fs`) relies strictly on static analysis via LIEF and Python standard libraries, advanced mappers (`fs-cg` inter-image call graphs and `decomp` decompilation mapping) require a local installation of a commercial or open-source disassembler backend [docs/installation.md:15-19]().

- **IDA Pro**: Version **9.1+** [docs/installation.md:18]() is required if utilizing IDA as the underlying backend domain (`ida_domain`).
- **Ghidra**: Version **12.0+** [docs/installation.md:18]() is required if utilizing Ghidra via `pyghidra`.

If these tools are located outside standard system lookup paths, Pyrrha relies on explicit environment variables to resolve backend binaries and libraries [docs/index.md:74-78]().

```bash
# Point to your local IDA Pro installation directory
export IDADIR=/opt/idapro

# Point to your local Ghidra installation directory
export GHIDRA_INSTALL_DIR=/opt/ghidra_12.0.4_PUBLIC
```

Sources: [docs/installation.md:15-19](), [docs/index.md:74-78]()

---

## Architecture Flow: Installation to Visualization

The diagram below maps out the physical installation components and environment dependencies to the execution pipeline that generates NumbatUI-compatible databases.

```mermaid
graph TD
    subgraph "Environment Space"
        Python["Python >= 3.10 Environment"] -->|pip install| PyrrhaPkg["pyrrha-mapper"]
        IDADIR["IDADIR env var"] --> IDA["IDA Pro >= 9.1"]
        GHIDRA["GHIDRA_INSTALL_DIR env var"] --> Ghidra["Ghidra >= 12.0"]
        IDA --> BackendLayer["Backend Abstraction Layer"]
        Ghidra --> BackendLayer
    end

    subgraph "Execution Space"
        PyrrhaPkg --> CLI["pyrrha CLI Group"]
        CLI --> Mappers["Mappers (fs, fs-cg, decomp)"]
        BackendLayer --> Mappers
        Mappers --> Artifacts["Numbat Artifacts (*.srctrldb, *.srctrlprj)"]
    end

    subgraph "Visualization Space"
        Artifacts --> NumbatUI["NumbatUI / Sourcetrail"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class PyrrhaPkg,CLI,Mappers,Artifacts,BackendLayer default;
```

Sources: [docs/installation.md:15-30](), [docs/index.md:74-78]()

---

## 3. Running a First Mapping

Once Pyrrha and its optional disassembler backends are installed, mapping a target firmware directory is executed via the `pyrrha` command-line interface [docs/index.md:81]().

The general execution syntax takes the mapper name, optional configuration flags, and the root directory of the extracted firmware [docs/index.md:81]():

```bash
pyrrha MAPPER [OPTIONS] ROOT_DIRECTORY
```

For instance, to run a filesystem structure and import analysis on a target firmware image unpacked at `/tmp/firmware_root`:

```bash
pyrrha fs /tmp/firmware_root
```

This generates two output files in the current working directory (or specified via CLI flags):
1. A project file: `*.srctrlprj` [docs/index.md:93]()
2. A database file: `*.srctrldb` [docs/index.md:93]()

Sources: [README.md:55](), [docs/index.md:81](), [docs/index.md:93]()

---

## 4. Viewing Results in NumbatUI

To explore the generated graph data, install **NumbatUI** (or its upstream base **Sourcetrail**) [README.md:44]().

- **Debian/Ubuntu Distributions**: Download the latest `.deb` release package and install via dpkg [docs/installation.md:50]():
  ```bash
  sudo dpkg -i numbatui.deb
  ```
- **Other Systems**: Compile manually or use containerized deployments as detailed in the official NumbatUI documentation [docs/installation.md:52]().

### Loading and Navigation Workflow

```mermaid
graph TD
    Start([Start NumbatUI]) --> OpenProj["Open Project File (*.srctrlprj)"]
    OpenProj --> LoadDB["Load Associated Database (*.srctrldb)"]
    LoadDB --> Explore["Explore Code Entities"]
    
    Explore --> NodeTypes["Inspect Node Categories"]
    NodeTypes --> Classes["Classes & TypeDefs"]
    NodeTypes --> Functions["Functions & Stubs"]
    NodeTypes --> Imports["Imports & Exports"]
    NodeTypes --> Symlinks["Symlinks & Filesystem Links"]
    
    Explore --> Features["Utilize NumbatUI Features"]
    Features --> CustomTrails["Custom Trails Dialog"]
    Features --> NodeRenaming["Interactive Node Renaming"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Start,OpenProj,LoadDB,Explore,NodeTypes,Classes,Functions,Imports,Symlinks,Features,CustomTrails,NodeRenaming default;
```

1. Launch NumbatUI and open the generated `*.srctrlprj` project file [docs/index.md:94]().
2. The UI automatically reads the companion `*.srctrldb` SQLite-based graph container.
3. Use the search bar, file tree, or graph visualizer to inspect cross-binary relationships, function call graphs, and filesystem symlink maps (such as symlinks pointing to binaries like `busybox` [README.md:34-36] or libraries like `libgcc_s.so.1` [README.md:29-32]).
4. Leverage advanced NumbatUI features like **Custom Trails** and interactive node renaming to document findings [docs/index.md:97]().

Sources: [README.md:29-36](), [docs/installation.md:50-52](), [docs/index.md:93-97]()

---

# Page: Visualizing Results in NumbatUI

# Visualizing Results in NumbatUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.snippets/diffing_pyrrha_exports.py](docs/.snippets/diffing_pyrrha_exports.py)
- [docs/img/example_sourcetrail.png](docs/img/example_sourcetrail.png)
- [docs/img/imports.png](docs/img/imports.png)
- [docs/img/symlinks.png](docs/img/symlinks.png)
- [docs/img/typedefs.png](docs/img/typedefs.png)
- [docs/img/variable.png](docs/img/variable.png)

</details>



## Purpose and Scope

This page details how Pyrrha's generated database artifacts (`.srctrldb` and `.srctrlprj`) map onto interactive visual elements within NumbatUI. Pyrrha translates low-level firmware constructs—such as filesystem hierarchies, ELF/PE binaries, symbol tables, imported libraries, symbolic links, and decompiled functions—into a structured graph database compatible with the Numbat (Sourcetrail) visualization engine. 

Sources: `docs/.snippets/diffing_pyrrha_exports.py:30-47` []()

---

## Artifact Structure and NumbatUI Mapping

Pyrrha produces two primary files during a mapping run:
1. **`.srctrlprj`**: The project file referencing source paths and database configurations.
2. **`.srctrldb`**: A SQLite-based graph database containing nodes, edges, and source locations representing the firmware cartography.

When opened in NumbatUI, these database entities are projected into graphical concepts:
* **Classes and Packages**: Represent directories, filesystems, and binary containers.
* **Functions and Methods**: Represent disassembled or decompiled routines across binaries.
* **Imports**: Represent dynamic linkage dependencies (shared libraries and external symbols).
* **Symlinks**: Represent filesystem symbolic links connecting virtual paths.

```mermaid
graph TD
    A["FirmwareImage"] -->|FileSystemImportsMapper| B["FileSystemObject"]
    B -->|ObjectsModule| C["BinaryNode"]
    C -->|ImportResolution| D["ImportedLibraryNode"]
    C -->|SymlinkMapping| E["SymlinkNode"]
    
    subclass A,B,C,D,E default
```
*Figure 1: Firmware-to-Database Entity Mapping Flow*

Sources: `docs/.snippets/diffing_pyrrha_exports.py:30-50` []()

---

## Visualizing Filesystems and Binaries

Filesystem hierarchies extracted by mappers are rendered in NumbatUI as nested package structures. Each directory acts as a container, while individual binaries (`.bin`, `.elf`, `.pe`) appear as classes or modules. 

Using `docs/img/example_sourcetrail.png`, users can inspect cross-references between binaries. Binaries expose their internal structure, including global variables, exported functions, and imported dependencies.

```mermaid
graph LR
    FS["FileSystem"] -->|iter_binaries| Bin["BinaryPath"]
    Bin -->|imported_library_names| Lib["ImportedLibrary"]
    Bin -->|imported_symbol_names| Sym["ImportedSymbol"]
```
*Data Flow: Binary and Library Extraction*

Sources: `docs/.snippets/diffing_pyrrha_exports.py:30-70` []()

---

## Imports Visualization

Imported libraries and symbols are mapped into distinct dependency nodes within NumbatUI. As illustrated in `docs/img/imports.png`, external dependencies are decoupled from local binary implementations, allowing analysts to trace unresolved symbols, `SONAME` bindings, and PLT/GOT stub targets.

```mermaid
graph TD
    BinaryNode["BinaryNode"] -->|ImportsEdge| LibraryNode["ImportedLibraryNode"]
    LibraryNode -->|Contains| SymbolNode["ImportedSymbolNode"]
```
*Figure 2: Import Graph Structure*

Sources: `docs/.snippets/diffing_pyrrha_exports.py:50-70` []()

---

## Symlinks and Typedefs

Filesystem symbolic links (`symlinks`) are recorded to preserve directory traversal accuracy. In NumbatUI, these manifest as directed edges pointing from the symlink source to its target path, preventing navigation breaks during firmware cartography analysis. Typedefs and data structures (referenced in `docs/img/typedefs.png` and `docs/img/variable.png`) are surfaced as composite types linked to functions utilizing them.

```mermaid
graph TD
    SymlinkEntity["SymlinkObject"] -->|PointsTo| TargetBinary["BinaryEntity"]
    TypedefStruct["TypedefDefinition"] -->|UsedBy| FunctionEntity["FunctionObject"]
```
*Figure 3: Symlink and Type Mapping Entities*

Sources: `docs/.snippets/diffing_pyrrha_exports.py:30-40` []()

---

## Comparative Analysis via JSON Exports

Beyond direct GUI visualization, Pyrrha supports exporting graph state to JSON for programmatic differential analysis. The helper script `docs/.snippets/diffing_pyrrha_exports.py` demonstrates how to compare two filesystem exports (`FileSystem.from_json_export`) to detect added, removed, or modified binaries and imported symbols between firmware versions.

Sources: `docs/.snippets/diffing_pyrrha_exports.py:1-76` []()

---

# Page: Release History and Project Evolution

# Release History and Project Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/index.md](docs/index.md)
- [docs/license.md](docs/license.md)

</details>



This leaf page details the evolution of Pyrrha through its major version milestones, documenting the architectural shift from Quokka and SourcetrailDB dependencies to native disassembler backends (`ida` and `ghidra`) and the `numbat` database format, alongside command-line interface refinements and core subsystem revisions.

---

## 1. Architectural Milestone: Quokka to Native Backends

Pyrrha underwent a fundamental architectural redesign in version `v2.0.0`, dropping its external dependency on `qbinary` and Quokka [CHANGELOG.md:44-48](). Earlier versions relied on Quokka to bridge disassembler databases into SourcetrailDB formats. The `v2.0.0` release decoupled mappers from specific database formats, introducing a unified disassembler backend abstraction layer (`backend/base.py` and `backend/ida_domain` / `backend/pyghidra`) and migrating output generation to the `numbat` database library [CHANGELOG.md:44-48, CHANGELOG.md:75-76]().

```mermaid
graph TD
    subgraph "Legacy Architecture (v1.x)"
        A1["BinaryFile"] --> B1["Quokka / qbinary"]
        B1 --> C1["SourcetrailDB"]
    end
    
    subgraph "Current Architecture (v2.x+)"
        A2["Binary / ELF / PE"] --> B2["Backend Interface [backend/base.py]()"]
        B2 --> C2["IDABinaryParser [backend/ida_domain]()"]
        B2 --> D2["GhidraBinaryParser [backend/pyghidra]()"]
        C2 --> E2["Numbat Database [.srctrldb]()"]
        D2 --> E2
    end
```
*Figure 1: Transition from Quokka-based export to native IDA and Ghidra backend abstraction.*

**Sources:** `[CHANGELOG.md:44-48]`, `[CHANGELOG.md:75-76]()`

---

## 2. Versioning and Release Milestones

Pyrrha follows semantic versioning principles, tracking significant features, compatibility adjustments, and bug fixes across minor and patch releases.

| Version | Release Focus | Key Architectural Changes | Sources |
| :--- | :--- | :--- | :--- |
| **v2.1.0** | Imports and Thunks | Dedicated `Imports` category in `decomp`, forwarding thunk collapsing, CLI option panels, backend environment variable docs. | `[CHANGELOG.md:1-18]()` |
| **v2.0.3** | Namespaces & C++ | Added `--version` flag, fixed C++ namespace handling during cross-binary symbol resolution. | `[CHANGELOG.md:19-27]()` |
| **v2.0.2** | Ghidra Import Fixes | Corrected PLT parsing inside Ghidra backend to properly link imports to local stub functions. | `[CHANGELOG.md:28-32]()` |
| **v2.0.1** | Usability & Defaults | Automated backend discovery via environment variables, optimized multiprocessing defaults (max threads). | `[CHANGELOG.md:33-43]()` |
| **v2.0.0** | Native Ghidra/IDA & Numbat | Dropped Quokka dependency, unified `--backend` parameter, ELF `DT_SONAME` indexing, class-based `decomp` export model. | `[CHANGELOG.md:44-82]()` |
| **v1.0.1** | Multiplatform & Stability | Enhanced IDA timeouts, integrated `TempFile` for cross-platform execution compatibility in `exe-decomp`. | `[CHANGELOG.md:84-94]()` |

**Sources:** `[CHANGELOG.md:1-94]()`

---

## 3. Subsystem Evolution: Mappers and Backends

The mapper and backend subsystems matured concurrently with the core engine. The inter-image call graph mapper (`fs-cg`) and the decompilation mapper (`decomp`) evolved from standalone scripts requiring separate export tools into integrated pipeline stages driven by shared backend contracts [CHANGELOG.md:44-51]().

```mermaid
graph TD
    subgraph "Mapper Pipeline Evolution"
        M1["FileSystemImportsMapper [fs]()"] --> M2["InterImageCGMapper [fs-cg]()"]
        M2 --> M3["DecompilMapper [decomp]()"]
    end

    subgraph "Backend Resolution"
        M1 --> B["resolve_backend() [cli]()"]
        M2 --> B
        M3 --> B
        B --> IDA["IDABinaryParser"]
        B --> GHI["GhidraBinaryParser"]
    end
```
*Figure 2: Integration of mappers with the shared backend resolution pipeline.*

### Key Subsystem Enhancements:
* **`fs` Mapper:** Gained ELF `DT_SONAME` resolution, allowing imports to resolve against libraries even when direct symlinks are absent [CHANGELOG.md:49](). Duplicate import resolution strategies were refined [CHANGELOG.md:72]().
* **`fs-cg` Mapper:** Removed internal caching systems to eliminate stale cross-references [CHANGELOG.md:13](). Export behavior was standardized behind `-e/--export` [CHANGELOG.md:7](), and infinite loops during trampoline resolution were fixed [CHANGELOG.md:60]().
* **`decomp` Mapper:** Transitioned to a robust class-based architecture (`ExportedDecompilation`) [CHANGELOG.md:50-51](). Imported functions are now isolated in an `Imports` category rather than causing failure conditions or spurious warnings, and forwarding PLT thunks are collapsed [CHANGELOG.md:4-6]().

**Sources:** `[CHANGELOG.md:4-7]`, `[CHANGELOG.md:13]`, `[CHANGELOG.md:44-51]`, `[CHANGELOG.md:72]()`

---

## 4. CLI and Usability Refinements

The command-line interface underwent continuous UX enhancements across the `v2.x` release cycle:
* **Unified Options:** Introduction of shared option decorators (`backend_option`, `jobs_option`, `resolve_duplicates_options`) [CHANGELOG.md:47]().
* **Environment Auto-Discovery:** Automatic detection of `IDADIR` and `GHIDRA_INSTALL_DIR` when `-b/--backend` is omitted [CHANGELOG.md:36]().
* **Option Panels and Debugging:** Console output rendering was revamped with Click option panels [CHANGELOG.md:8](), and `-d/--debug` was made universally accessible across all mappers [CHANGELOG.md:8]().
* **Version Reporting:** Explicit version printing via `--version` was introduced in `v2.0.3` [CHANGELOG.md:22]().

**Sources:** `[CHANGELOG.md:8]`, `[CHANGELOG.md:22]`, `[CHANGELOG.md:36]`, `[CHANGELOG.md:47]`

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/pyrrha_mapper/__init__.py](src/pyrrha_mapper/__init__.py)
- [src/pyrrha_mapper/__main__.py](src/pyrrha_mapper/__main__.py)
- [src/pyrrha_mapper/types.py](src/pyrrha_mapper/types.py)

</details>



This page provides a high-level overview of the `pyrrha` command-line interface (CLI) subsystem, covering the main `click` group structure, shared option decorators, the database and logging lifecycle, and an introduction to the available subcommands. 

For deep technical details on parameter injection, setup helpers, and specific subcommand behaviors, see the child pages:
- [CLI Options, MapperCommand and Setup Helpers](#2.1)
- [Commands: fs, fs-cg, decomp](#2.2)

---

## The `pyrrha` Click Group and Entry Point

The `pyrrha` CLI is built using `rich-click` [src/pyrrha_mapper/__main__.py:25]() and is registered as a console script entry point in project metadata [pyproject.toml:60-61](). It groups firmware analysis workflows into discrete mapper commands that interact with disassembler backends and output `numbat` databases [src/pyrrha_mapper/__main__.py:27-38]().

```mermaid
graph TD
    User["User CLI Invocation"] --> Entry["pyrrha (:pyrrha)"]
    Entry --> Group["click.Group"]
    Group --> CmdMapper["MapperCommand"]
    CmdMapper --> SubFs["fs subcommand"]
    CmdMapper --> SubFSCG["fs-cg subcommand"]
    CmdMapper --> SubDecomp["decomp subcommand"]

    style User fill:none,stroke:#333,stroke-width:2px
    style Entry fill:none,stroke:#333,stroke-width:2px
    style Group fill:none,stroke:#333,stroke-width:2px
    style CmdMapper fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: CLI execution and command group architecture mapping user input to `MapperCommand` and subcommands.*

Sources: `src/pyrrha_mapper/__main__.py:25-38`, `pyproject.toml:60-61`

---

## Shared Option Decorators and Configuration Lifecycle

To maintain consistency across all firmware mapping tools, `pyrrha` implements a set of reusable decorators and a custom `click.RichCommand` subclass named `MapperCommand` [src/pyrrha_mapper/__main__.py:45-198](). These inject standard parameters such as database paths (`--db`), parallel execution limits (`--jobs`), backend selection (`--backend`), and conflict resolution strategies [src/pyrrha_mapper/__main__.py:45-145, 198-222]().

```mermaid
graph LR
    Opts["Shared Decorators"] --> Dec1["jobs_option"]
    Opts --> Dec2["backend_option"]
    Opts --> Dec3["resolve_duplicates_options"]
    Opts --> Dec4["option_panels"]
    
    Dec1 --> MC["MapperCommand"]
    Dec2 --> MC
    Dec3 --> MC
    Dec4 --> MC
    
    MC --> Env["Environment Resolution (IDADIR / GHIDRA_INSTALL_DIR)"]

    style Opts fill:none,stroke:#333,stroke-width:2px
    style MC fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Option decorator composition flow into `MapperCommand` and environment resolution.*

For detailed information on how `MapperCommand` injects parameters, how `resolve_backend` handles environment variables like `IDADIR` and `GHIDRA_INSTALL_DIR`, and how logging and database initialization helpers operate, see [CLI Options, MapperCommand and Setup Helpers](#2.1).

Sources: `src/pyrrha_mapper/__main__.py:45-145`, `src/pyrrha_mapper/__main__.py:198-222`

---

## Subcommands Overview

The `pyrrha` CLI exposes three core mapping subcommands corresponding to distinct firmware analysis phases [src/pyrrha_mapper/__main__.py:30-38]():

| Subcommand | Description | Primary Mapper Class |
| :--- | :--- | :--- |
| `fs` | Parses filesystem structures, imports, and symlinks. | `FileSystemImportsMapper` [src/pyrrha_mapper/__main__.py:32]() |
| `fs-cg` | Resolves cross-binary call graphs across filesystem images. | `InterImageCGMapper` [src/pyrrha_mapper/__main__.py:35]() |
| `decomp` | Indexes disassembler functions, call graphs, and decompilation. | `IdaDecompilMapper` / `GhidraDecompilMapper` [src/pyrrha_mapper/__main__.py:33-34]() |

For comprehensive documentation on each subcommand's specific argument requirements, execution behavior, output formats, and underlying mapper classes, see [Commands: fs, fs-cg, decomp](#2.2).

Sources: `src/pyrrha_mapper/__main__.py:30-38`

---

# Page: CLI Options, MapperCommand and Setup Helpers

# CLI Options, MapperCommand and Setup Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/pyrrha_mapper/__main__.py](src/pyrrha_mapper/__main__.py)
- [tests/test_decomp_mapper.py](tests/test_decomp_mapper.py)
- [tests/test_imports_mapper.py](tests/test_imports_mapper.py)
- [tests/test_main.py](tests/test_main.py)

</details>



This page details the implementation and design of Pyrrha's command-line interface (CLI) foundational building blocks. It covers the custom `MapperCommand` class that injects shared parameters (such as database paths), shared option decorators (`jobs_option`, `backend_option`, `resolve_duplicates_options`), rich-click UI option panels, environment variable resolution (`resolve_backend`), and lifecycle helpers like `setup_db` and `setup_logs`.

---

## 1. The `MapperCommand` Class and Parameter Injection

Pyrrha subcommands use a customized Click command class, `MapperCommand` (subclassing `click.RichCommand`), to automatically inject global options into mapper subcommands without repeating boilerplate definitions on every function [src/pyrrha_mapper/__main__.py:198-202]().

### Key Implementation Details
- **Parameter Insertion**: During initialization, `MapperCommand` injects options such as `--db` directly into the command's parameter list (`self.params.insert(...)`) [src/pyrrha_mapper/__main__.py:217-222]().
- **Eager Version Callback**: It implements `print_version`, an eager Click callback that intercepts the `--version` flag, outputs the package version from `__pyrrha_mapper__`, and exits gracefully [src/pyrrha_mapper/__main__.py:204-216]().

```mermaid
graph TD
    subcode ["Code Entity Space: CLI Invocation Pipeline"]
    CLI["click.Group pyrrha"] -->|Dispatches| MC["MapperCommand"]
    MC -->|Injects Parameters| OptDB["--db Option"]
    MC -->|Injects Eager Callback| OptVer["--version -> print_version()"]
    MC -->|Executes Subcommand| CmdSub["Subcommand Handler fs / fs-cg / decomp"]
    
    style CLI fill:#none
    style MC fill:#none
    style OptDB fill:#none
    style OptVer fill:#none
    style CmdSub fill:#none
```

Sources: `src/pyrrha_mapper/__main__.py:198-222`

---

## 2. Shared Option Decorators and Resolution Helpers

Pyrrha provides modular decorators to keep subcommand definitions clean and consistent across `fs`, `fs-cg`, and `decomp` commands.

### 2.1. Jobs Option (`jobs_option`)
The `jobs_option` decorator configures parallel processing limits [-j, `--jobs`] [src/pyrrha_mapper/__main__.py:74-97]().
- **CPU Bound Calculation**: Computes an upper bound based on available system CPUs via `multiprocessing.cpu_count()` scaled by `max_fraction` [src/pyrrha_mapper/__main__.py:81]() (default `1.0`).
- **Validation**: Uses `click.IntRange(1, max_jobs, clamp=True)` to ensure requested job counts remain within valid system ranges [src/pyrrha_mapper/__main__.py:87]().

Sources: `src/pyrrha_mapper/__main__.py:74-97`

### 2.2. Backend Selection and Environment Fallback (`backend_option` & `resolve_backend`)
The backend option decorator provides the `-b`/`--backend` choice parameter (`Backend.IDA` or `Backend.GHIDRA`) [src/pyrrha_mapper/__main__.py:125-144]().

- **Environment Variable Mapping**: `BACKEND_ENVVARS` maps `Backend.IDA` to `"IDADIR"` and `Backend.GHIDRA` to `"GHIDRA_INSTALL_DIR"` [src/pyrrha_mapper/__main__.py:100-103]().
- **Precedence Logic (`resolve_backend`)**: 
  1. Explicit CLI arguments (`-b`) always take precedence [src/pyrrha_mapper/__main__.py:117-118]().
  2. If the user omits `-b`, `resolve_backend` inspects `os.environ` for `IDADIR` or `GHIDRA_INSTALL_DIR` [src/pyrrha_mapper/__main__.py:119-122]().
  3. Falls back to the default backend (`Backend.IDA`) if no environment variables are present [src/pyrrha_mapper/__main__.py:122]() & [src/pyrrha_mapper/__main__.py:133]().

```mermaid
graph TD
    subcode ["Code Entity Space: Backend Resolution Workflow"]
    InputVal["backend_option value from Click"] --> CheckSource["resolve_backend(ctx, param, value)"]
    CheckSource --> IsExplicit{"Explicitly provided via -b?"}
    IsExplicit -- Yes --> ReturnValue["Return explicit value"]
    IsExplicit -- No --> CheckEnv["Iterate BACKEND_ENVVARS (IDADIR, GHIDRA_INSTALL_DIR)"]
    CheckEnv --> EnvFound{"Environment variable set?"}
    EnvFound -- Yes --> ReturnEnv["Return backend associated with env var"]
    EnvFound -- No --> ReturnDefault["Return default Backend.IDA"]
    
    style InputVal fill:#none
    style CheckSource fill:#none
    style IsExplicit fill:#none
    style ReturnValue fill:#none
    style CheckEnv fill:#none
    style EnvFound fill:#none
    style ReturnEnv fill:#none
    style ReturnDefault fill:#none
```

Sources: `src/pyrrha_mapper/__main__.py:100-144`

### 2.3. Duplicate Resolution Options (`resolve_duplicates_options`)
The `resolve_duplicates_options` decorator adds mutually exclusive flags for resolving duplicate symbols or imports [src/pyrrha_mapper/__main__.py:45-71]():
- `--ignore`: Maps to `ResolveDuplicateOption.IGNORE` [src/pyrrha_mapper/__main__.py:48-53]().
- `--arbitrary`: Maps to `ResolveDuplicateOption.ARBITRARY` (selected by default) [src/pyrrha_mapper/__main__.py:54-60]().
- `--interactive`: Maps to `ResolveDuplicateOption.INTERACTIVE` for manual prompt resolution [src/pyrrha_mapper/__main__.py:61-66]().

Sources: `src/pyrrha_mapper/__main__.py:45-71`

### 2.4. Option Panels (`option_panels`)
To organize complex help outputs, `option_panels` groups CLI options into distinct visual categories using `rich-click` [src/pyrrha_mapper/__main__.py:147-176]():

| Panel Name | Included Options / Arguments |
| :--- | :--- |
| **Mapper Settings** | `--backend`, `--db`, `-e`, `-j` [src/pyrrha_mapper/__main__.py:150-158]() |
| **Resolution** | `--arbitrary`, `--interactive`, `--ignore` [src/pyrrha_mapper/__main__.py:159-163]() |
| **Other** | `--debug`, `--help`, `--version` [src/pyrrha_mapper/__main__.py:164-171]() |

Sources: `src/pyrrha_mapper/__main__.py:147-176`

---

## 3. Database and Logging Setup Helpers

Pyrrha initializes runtime logging and database handlers during CLI entrypoint execution [tests/test_main.py:33-37]().

- **`setup_db`**: Manages the creation, connection, and schema preparation of the underlying Numbat database (`SourcetrailDB`) [tests/test_main.py:36](). It handles database file paths and overwrite constraints.
- **`setup_logs`**: Configures console logging and log file sinks using `coloredlogs` and standard logging handlers [tests/test_main.py:35]() to capture diagnostic output during intensive firmware cartography runs.

Sources: `tests/test_main.py:33-37`

---

# Page: Commands: fs, fs-cg, decomp

# Commands: fs, fs-cg, decomp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/mappers/exe-decomp.md](docs/mappers/exe-decomp.md)
- [docs/mappers/fs-cg.md](docs/mappers/fs-cg.md)
- [docs/mappers/fs.md](docs/mappers/fs.md)
- [docs/mappers/index.md](docs/mappers/index.md)
- [pyproject.toml](pyproject.toml)
- [src/pyrrha_mapper/__main__.py](src/pyrrha_mapper/__main__.py)

</details>



This page details the three primary command-line interface (CLI) subcommands exposed by Pyrrha: `fs`, `fs-cg`, and `decomp`. Each subcommand acts as an entry point that parses user arguments, configures logging and database sinks, and invokes a specific mapper class to analyze target filesystems or binaries and populate a Numbat/Sourcetrail database (`.srctrldb`).

---

## 1. Subcommand `fs`: Filesystem Imports Mapper

The `fs` command drives the `FileSystemImportsMapper` [src/pyrrha_mapper/__main__.py:30-32]() to map an extracted or mounted firmware filesystem. It inspects ELF and PE files, parses their imports and exports using LIEF, resolves symlinks, and maps library relationships into a Numbat database [docs/mappers/fs.md:12-21]().

### Arguments and Options

- `ROOT_DIRECTORY`: Positional argument specifying the root directory of the extracted filesystem to map [docs/mappers/fs.md:12]().
- `--db PATH`: Path to the output NumbatUI database file (`.srctrldb`). Defaults to `fs.srctrldb` [docs/mappers/fs.md:18]().
- `-e`, `--export`: Creates a JSON export of the resulting `FileSystem` mapping alongside the database [docs/mappers/fs.md:19]().
- `-j`, `--jobs INT`: Number of parallel worker jobs to use during file discovery and parsing [docs/mappers/fs.md:20]().
- Resolution Options (`--arbitrary`, `--interactive`, `--ignore`): Mutually exclusive flags controlling how duplicate symbol imports are resolved across shared libraries [docs/mappers/fs.md:22-27]().

### Behaviour and Data Flow

When invoked, the `fs` command instantiates `FileSystemImportsMapper`. The execution pipeline follows these phases:
1. **Discovery**: Recursively traverses `ROOT_DIRECTORY` to locate valid ELF and PE binaries, as well as symlinks.
2. **Parsing**: Leverages LIEF to parse headers, section tables, dynamic tags, imports, and exports for each discovered binary.
3. **Resolution**: Resolves relative and absolute symlinks against the virtual filesystem root and matches imported symbols to provider binaries using the selected duplication policy (`ResolveDuplicateOption`) [src/pyrrha_mapper/__main__.py:45-71]().
4. **Recording**: Writes the resulting graph structure (binaries, symbols, symlinks, and dependency edges) into the Numbat database via `SourcetrailDB`.

Sources: `src/pyrrha_mapper/__main__.py`, `docs/mappers/fs.md`

---

## 2. Subcommand `fs-cg`: Inter-Image Call Graph Mapper

The `fs-cg` command extends the filesystem cartography by computing an inter-image call graph across all executables in a firmware image [docs/mappers/fs-cg.md:1-9](). It drives the `InterImageCGMapper` class [src/pyrrha_mapper/__main__.py:35]().

### Arguments and Options

- `ROOT_DIRECTORY`: Positional argument for the target firmware filesystem root [docs/mappers/fs-cg.md:31]().
- `--db PATH`: Output NumbatUI database path. Defaults to `fs-cg.srctrldb` [docs/mappers/fs-cg.md:38]().
- `-b`, `--backend [ida|ghidra]`: Disassembler backend used to extract function call graphs and instruction-level references [docs/mappers/fs-cg.md:37]().
- `-j`, `--jobs INT`: Number of parallel jobs for concurrent binary analysis [docs/mappers/fs-cg.md:39]().
- Resolution Options: Mutually exclusive duplicate import handling flags (`--arbitrary`, `--interactive`, `--ignore`) [docs/mappers/fs-cg.md:41-46]().

### Behaviour and Data Flow

The `fs-cg` subcommand relies on prior filesystem layout intelligence (or computes it on the fly) to resolve symlinks and library paths. 
1. It initializes the configured disassembler backend (`Backend.IDA` or `Backend.GHIDRA`) [src/pyrrha_mapper/__main__.py:125-139]().
2. Disassembles each binary in the filesystem to extract functions, basic blocks, and cross-references.
3. Resolves cross-binary calls by matching call targets against exported symbols of imported libraries.
4. Records inter-image call edges and function nodes into the Sourcetrail database.

Sources: `src/pyrrha_mapper/__main__.py`, `docs/mappers/fs-cg.md`

---

## 3. Subcommand `decomp`: Executable Decompilation Mapper

The `decomp` command maps a single executable file, its call graph, and its decompiled source code with cross-references [docs/mappers/exe-decomp.md:1-11](). It drives either `IdaDecompilMapper` or `GhidraDecompilMapper` depending on the selected backend, both inheriting from `DecompilMapper` [src/pyrrha_mapper/__main__.py:30-37]().

### Arguments and Options

- `EXECUTABLE`: Positional argument pointing to the target binary file to decompile and map [docs/mappers/exe-decomp.md:22]().
- `--db PATH`: Output NumbatUI database file path (`.srctrldb`). Defaults to `decomp.srctrldb` [docs/mappers/exe-decomp.md:29]().
- `-b`, `--backend [ida|ghidra]`: Disassembler backend selection (`ida` or `ghidra`). Defaults to IDA [docs/mappers/exe-decomp.md:30]().
- `-e`, `--export`: Generates a JSON export file (`<db>.json`) capturing the complete decompilation structure [docs/mappers/exe-decomp.md:31]().
- `-d`, `--debug`: Sets the global logging level to `DEBUG` [docs/mappers/exe-decomp.md:28]().

### Behaviour and Outputs

`DecompilMapper` performs comprehensive function-level analysis:
1. Decompiles all identified functions using Hex-Rays (IDA) or Ghidra's decompiler [docs/mappers/exe-decomp.md:8]().
2. Indexes functions, source code strings, declaration locations (`ExportedLocation`), and call cross-references into Numbat [docs/mappers/exe-decomp.md:9-10]().
3. When `-e/--export` is specified, serializes the analysis result into an `ExportedDecompilation` JSON structure [docs/mappers/exe-decomp.md:38-50]().

Sources: `src/pyrrha_mapper/__main__.py`, `docs/mappers/exe-decomp.md`

---

## 4. CLI Architecture and Mapper Dispatch

The following diagrams illustrate how CLI commands translate user parameters and map onto underlying mapper classes and disassembler backends.

```mermaid
graph TD
    CLI["pyrrha CLI Entrypoint"] --> SubFS["pyrrha fs"]
    CLI --> SubFSCG["pyrrha fs-cg"]
    CLI --> SubDecomp["pyrrha decomp"]

    SubFS --> MapperFS["FileSystemImportsMapper"]
    SubFSCG --> MapperCG["InterImageCGMapper"]
    SubDecomp --> MapperDecompID["IdaDecompilMapper"]
    SubDecomp --> MapperDecompGH["GhidraDecompilMapper"]

    MapperCG --> BackendResolver["resolve_backend() / Backend Enum"]
    MapperDecompID --> BackendResolver
    MapperDecompGH --> BackendResolver

    subgraph "Code Entity Space"
    MapperFS
    MapperCG
    MapperDecompID
    MapperDecompGH
    BackendResolver
    end

    style CLI fill:#fff,stroke:#000,stroke-width:2px
    style SubFS fill:#fff,stroke:#000,stroke-width:2px
    style SubFSCG fill:#fff,stroke:#000,stroke-width:2px
    style SubDecomp fill:#fff,stroke:#000,stroke-width:2px
```

Sources: `src/pyrrha_mapper/__main__.py`

```mermaid
graph LR
    User["User Input CLI"] --> Opts["MapperCommand & Option Panels"]
    Opts --> DB["setup_db() & SourcetrailDB"]
    Opts --> Exec["Mapper Run Pipeline"]
    Exec --> DBExport["Numbat Database (.srctrldb)"]
    Exec --> JSONExport["Optional JSON Export (-e)"]

    subgraph "Execution Pipeline"
    Opts
    DB
    Exec
    end

    style User fill:#fff,stroke:#000,stroke-width:2px
    style DBExport fill:#fff,stroke:#000,stroke-width:2px
    style JSONExport fill:#fff,stroke:#000,stroke-width:2px
```

Sources: `src/pyrrha_mapper/__main__.py`, `docs/mappers/fs.md`, `docs/mappers/exe-decomp.md`

---

# Page: Mappers

# Mappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/mappers/__init__.py](src/pyrrha_mapper/mappers/__init__.py)
- [src/pyrrha_mapper/mappers/decomp_mapper.py](src/pyrrha_mapper/mappers/decomp_mapper.py)
- [src/pyrrha_mapper/mappers/decomp_objects.py](src/pyrrha_mapper/mappers/decomp_objects.py)
- [src/pyrrha_mapper/mappers/imports_mapper.py](src/pyrrha_mapper/mappers/imports_mapper.py)
- [src/pyrrha_mapper/mappers/intercg_mapper.py](src/pyrrha_mapper/mappers/intercg_mapper.py)

</details>



## Purpose and Scope

The mapper subsystem, located in `src/pyrrha_mapper/mappers/`, is responsible for analyzing firmware filesystems, binaries, symlinks, cross-binary calls, and decompiled functions to construct a cartography database via Numbat (`SourcetrailDB`). This page provides a high-level architectural overview of the shared mapper pipeline (`discover -> parse -> resolve -> record`), dry-run execution modes, and parallel processing strategies. 

For detailed technical specifications, consult the child pages:
- [Filesystem Imports Mapper (fs)](#3.1)
- [Inter-Image Call Graph Mapper (fs-cg)](#3.2)
- [Decompilation Mapper (decomp)](#3.3)
- [Data Models](#3.4)

Sources: [src/pyrrha_mapper/mappers/__init__.py:1-34]()

---

## The Shared Mapping Pipeline

Pyrrha mappers operate on a uniform four-phase pipeline: discovery, parsing, resolution, and recording. While individual mappers focus on different levels of granularity (from structural filesystem metadata to deep decompilation call graphs), they share this common lifecycle managed by classes such as `FileSystemImportsMapper`, `InterImageCGMapper`, and `DecompilMapper`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FileSystemDiscovery"] --> B["BinaryParsing"]
        B --> C["CrossBinaryResolution"]
        C --> D["DatabaseRecording"]
    end
    subgraph "CodeEntitySpace"
        A --> E["FileSystemImportsMapper.is_binary_supported"]
        B --> F["IDABinaryParser.load_binary"]
        C --> G["InterImageCGMapper.load_binary"]
        D --> H["FileSystemImportsMapper.record_binary_in_db"]
    end
```
*Figure 1: Mapping pipeline bridging natural language phases to code entities.*

Sources: [src/pyrrha_mapper/mappers/imports_mapper.py:63-109](), [src/pyrrha_mapper/mappers/intercg_mapper.py:146-206](), [src/pyrrha_mapper/mappers/intercg_bin_loader.py:1-50]()

1. **Discover**: Traverse the target root directory to isolate valid ELF and PE binaries, tracking symlinks and structural directories into a `FileSystem` data model [src/pyrrha_mapper/mappers/imports_mapper.py:84-86]().
2. **Parse**: Extract symbols, exported functions, sections, and import dependencies using LIEF or disassembler backend interfaces (`IDA` / `Ghidra`) [src/pyrrha_mapper/mappers/imports_mapper.py:16-17]().
3. **Resolve**: Apply heuristics for SONAME handling, symlink chain resolution, symbol demangling, and cross-binary import matching (`ResolveDuplicateOption`) [src/pyrrha_mapper/mappers/imports_mapper.py:40]()].
4. **Record**: Persist the resolved entities and references into the Numbat database using typed nodes (`class`, `typedef`, `method`, `field`) [src/pyrrha_mapper/mappers/imports_mapper.py:90-94]().

---

## Dry-Run Mode and Parallelism

### Dry-Run Mode
Mappers support a dry-run execution mode (`dry_run_mode`) which is automatically activated if no `SourcetrailDB` instance is supplied to the mapper constructor [src/pyrrha_mapper/mappers/imports_mapper.py:87-88](). In dry-run mode:
- Database recording calls are safely bypassed [src/pyrrha_mapper/mappers/imports_mapper.py:130-131]().
- Intermediate data models (`FileSystem`, `Binary`, `Symbol`, `Symlink`) are fully constructed and returned or serialized (e.g., to `.fs.json` files) [src/pyrrha_mapper/mappers/intercg_mapper.py:149]()].

### Parallelism
To handle large firmware images efficiently, map and load operations across multiple binaries leverage Python's `multiprocessing` primitives, utilizing worker processes and managed queues (`Queue`, `get_context`) to parse binaries concurrently [src/pyrrha_mapper/mappers/imports_mapper.py:25]().

Sources: [src/pyrrha_mapper/mappers/imports_mapper.py:87-123](), [src/pyrrha_mapper/mappers/intercg_mapper.py:146-150]()

---

## Subsystem Architecture

```mermaid
graph TD
    subgraph "MapperHierarchy"
        FS["FileSystemImportsMapper"] -->|inherits| InterCG["InterImageCGMapper"]
        Decomp["DecompilMapper"] -->|backend subclass| IdaDecomp["IdaDecompilMapper"]
        Decomp -->|backend subclass| GhidraDecomp["GhidraDecompilMapper"]
    end
    subgraph "DataLayer"
        FS --> Objects["objects.py (Binary, Symbol, Symlink, FileSystem)"]
        Decomp --> DecompObjects["decomp_objects.py (ExportedDecompilation, ExportedFunction)"]
    end
```
*Figure 2: Inheritance and object relationships within the mapper subsystem.*

Sources: [src/pyrrha_mapper/mappers/__init__.py:17-21](), [src/pyrrha_mapper/mappers/imports_mapper.py:63](), [src/pyrrha_mapper/mappers/intercg_mapper.py:146](), [src/pyrrha_mapper/mappers/decomp_mapper.py:109]()

---

## Child Pages Reference

For detailed documentation on specific mappers and data structures, refer to the following child pages:
- **[Filesystem Imports Mapper (fs)](#3.1)**: Covers `FileSystemImportsMapper`, LIEF parsing, symlink/SONAME resolution, and import heuristics.
- **[Inter-Image Call Graph Mapper (fs-cg)](#3.2)**: Covers `InterImageCGMapper`, cross-binary callee resolution, ignore lists, template-arg stripping, and binary loaders (`intercg_bin_loader.py`).
- **[Decompilation Mapper (decomp)](#3.3)**: Covers `DecompilMapper`, IDA/Ghidra subclasses, function/source indexing, and thunk collapsing.
- **[Data Models](#3.4)**: Covers Pydantic serialization models in `objects.py` and `decomp_objects.py`.

Sources: [src/pyrrha_mapper/mappers/__init__.py:1-34]()

---

# Page: Filesystem Imports Mapper (fs)

# Filesystem Imports Mapper (fs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mappers/fs.md](docs/mappers/fs.md)
- [src/pyrrha_mapper/mappers/imports_mapper.py](src/pyrrha_mapper/mappers/imports_mapper.py)

</details>



## Purpose and Scope
The `FileSystemImportsMapper` implemented in `[src/pyrrha_mapper/mappers/imports_mapper.py:63-77]()` is responsible for parsing a target filesystem root directory, discovering ELF and PE binaries, analyzing symlinks, resolving library and symbol imports using heuristics and SONAME handling, managing duplicate resolution strategies, and recording the resulting cartography into a Numbat (`SourcetrailDB`) database or exporting it as JSON.

Sources: `[src/pyrrha_mapper/mappers/imports_mapper.py:63-77](), [docs/mappers/fs.md:1-21]()`

## Architecture and Pipeline (`FileSystemImportsMapper`)
`FileSystemImportsMapper` initializes with a root directory and a database interface `[src/pyrrha_mapper/mappers/imports_mapper.py:79-87]()`. When a database is provided, it configures custom node types in NumbatUI `[src/pyrrha_mapper/mappers/imports_mapper.py:89-95]()`. The mapping pipeline follows a structured sequence: discovering binaries, mapping symlinks, resolving library imports, and resolving symbol imports `[src/pyrrha_mapper/mappers/imports_mapper.py:66-70]`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["FileSystemImportsMapper.__init__"] --> B["FileSystemImportsMapper.is_binary_supported"]
    B --> C["FileSystemImportsMapper.record_binary_in_db"]
    C --> D["FileSystemImportsMapper.record_import_in_db"]
    
    subnl ["Natural Language Space"]
    N1["Initialize Mapper and DB"] --> N2["Scan and Filter Binaries"]
    N2 --> N3["Record Binaries and Symbols"]
    N3 --> N4["Resolve Imports and Symlinks"]
    
    A -.-> N1
    B -.-> N2
    C -.-> N3
    D -.-> N4

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping Pipeline bridging Natural Language Space to Code Entity Space.*

Sources: `[src/pyrrha_mapper/mappers/imports_mapper.py:63-95]()`

## LIEF-Based Parsing and Binary/Symlink Handling
The mapper leverages the LIEF library to inspect binaries, disabling LIEF internal logging during checks `[src/pyrrha_mapper/mappers/imports_mapper.py:80-82]()`. The static method `FileSystemImportsMapper.is_binary_supported` verifies if a file path points to a valid, non-symlink ELF or PE file `[src/pyrrha_mapper/mappers/imports_mapper.py:97-108]()`. 

When operating in dry-run mode (`self.dry_run_mode`), database recording is bypassed, producing a standalone `FileSystem` model object `[src/pyrrha_mapper/mappers/imports_mapper.py:87-117]()`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    P["FileSystemImportsMapper.is_binary_supported"] --> F["p.is_file() and not p.is_symlink()"]
    F --> L["lief.is_elf or lief.is_pe"]

    subnl ["Natural Language Space"]
    NP["Check File Path"] --> NF["Validate Regular File and No Symlink"]
    NF --> NL["Inspect ELF and PE Headers via LIEF"]

    P -.-> NP
    F -.-> NF
    L -.-> NL

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Binary Support Verification Architecture bridging Natural Language Space to Code Entity Space.*

Sources: `[src/pyrrha_mapper/mappers/imports_mapper.py:80-108]()`

## SONAME and Library/Symbol Import Resolution Heuristics
Binaries and their internal symbols are recorded into the database via `FileSystemImportsMapper.record_binary_in_db` `[src/pyrrha_mapper/mappers/imports_mapper.py:138-141]()`. Symbols are queried using their demangled names, handling duplicate demangled entries by mapping them to common nodes and propagating IDs `[src/pyrrha_mapper/mappers/imports_mapper.py:161-174]()`. Functions are recorded as methods with their addresses as prefixes, while other exported symbols are recorded as fields `[src/pyrrha_mapper/mappers/imports_mapper.py:175-182]()`. Import relationships between a source and destination node are recorded via `FileSystemImportsMapper.record_import_in_db` `[src/pyrrha_mapper/mappers/imports_mapper.py:126-136]()`.

Sources: `[src/pyrrha_mapper/mappers/imports_mapper.py:126-182]()`

## Duplicate Resolution Strategies
When resolving imports, multiple candidate libraries or symbols may match a dependency request. Pyrrha provides command-line resolution strategies exposed via `ResolveDuplicateOption` `[src/pyrrha_mapper/types.py]()` and documented in the CLI usage `[docs/mappers/fs.md:22-27]()`:
- `--arbitrary`: Selects the first available candidate `[docs/mappers/fs.md:24]()`.
- `--interactive`: Prompts the user manually to select which candidate to use `[docs/mappers/fs.md:25]()`.
- `--ignore`: Ignores the ambiguous duplicate imports `[docs/mappers/fs.md:26]()`.

Sources: `[src/pyrrha_mapper/types.py](), [docs/mappers/fs.md:22-27]()`

## Numbat Node Recording and Visualization
The mapping results in a `.srctrldb` database and `.srctrlprj` project file which can be visualized using NumbatUI `[docs/mappers/fs.md:18,36-45]()`. During initialization, `FileSystemImportsMapper` configures node types:
- `Binaries` mapped as classes (`binary`) `[src/pyrrha_mapper/mappers/imports_mapper.py:91]()`.
- `Symlinks` mapped as typedefs (`symlink`) `[src/pyrrha_mapper/mappers/imports_mapper.py:92]()`.
- Exported functions mapped as methods (`exported function`) `[src/pyrrha_mapper/mappers/imports_mapper.py:93]()`.
- Exported symbols mapped as fields (`exported symbol`) `[src/pyrrha_mapper/mappers/imports_mapper.py:94]()`.

Sources: `[src/pyrrha_mapper/mappers/imports_mapper.py:89-95](), [docs/mappers/fs.md:36-54]()`

---

# Page: Inter-Image Call Graph Mapper (fs-cg)

# Inter-Image Call Graph Mapper (fs-cg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mappers/fs-cg.md](docs/mappers/fs-cg.md)
- [src/pyrrha_mapper/mappers/intercg_mapper.py](src/pyrrha_mapper/mappers/intercg_mapper.py)

</details>



## Purpose and Scope

The Inter-Image Call Graph Mapper (`fs-cg`) extends the firmware cartography concepts introduced by the filesystem imports mapper (`fs`) by tracking precise inter-binary control-flow and function call relationships across an entire firmware image [docs/mappers/fs-cg.md:5-9](). Driven by the `InterImageCGMapper` class, this subsystem disassembles executables and shared libraries using disassembler backends (IDA Pro or Ghidra) to resolve call references between distinct binaries [src/pyrrha_mapper/mappers/intercg_mapper.py:146](), [docs/mappers/fs-cg.md:11-34]().

This page provides a high-level architectural overview of the mapper and its binary loader infrastructure. Detailed technical implementations are delegated to the following child pages:
- **[Call Graph Resolution Logic](#3.2.1)** — Covers `_record_one_call`, `IGNORE_LIST`, template-arg stripping, version suffix stripping, Ghidra synthetic name filtering, unindexed call recording, and the export-to-binaries map.
- **[Binary Parsers and LIEF Merging (intercg_bin_loader)](#3.2.2)** — Covers `BinaryParser`, `IDABinaryParser`, `GhidraBinaryParser`, parser-space vs. LIEF addresses, export merging, thunk/trampoline chain flattening, `ET_REL` handling, and the `call_graph` property.

Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:146](), [docs/mappers/fs-cg.md:5-34]()

---

## Architectural Overview of `InterImageCGMapper`

`InterImageCGMapper` inherits directly from `FileSystemImportsMapper` and coordinates the pipeline for discovering, parsing, resolving, and recording cross-binary call graphs into a `SourcetrailDB` database [src/pyrrha_mapper/mappers/intercg_mapper.py:146-157](). 

When initialized, it updates node type metadata in the target database to designate binaries explicitly as classes (`Binaries` node type) and maintains internal state tracking maps such as `node_ids`, `exports_to_bins`, and `unresolved_callgraph` [src/pyrrha_mapper/mappers/intercg_mapper.py:163-174]().

```mermaid
graph TD
    Root["FileSystemImportsMapper"] -->|inherits| Mapper["InterImageCGMapper"]
    Mapper -->|uses| Loader["intercg_bin_loader"]
    Mapper -->|drives| Backend["Backend (IDA / Ghidra)"]
    Loader -->|returns| Bin["Binary Object"]
    Mapper -->|records| DB["SourcetrailDB"]

    sub:Sources["Sources: src/pyrrha_mapper/mappers/intercg_mapper.py:146-174"]
```
Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:146-174]()

---

## Cross-Binary Callee Resolution Pipeline

The cross-binary resolution pipeline operates in stages to match function call targets across file boundaries:

1. **Discovery & Loading**: Binaries within the filesystem are loaded and enriched with disassembled symbols and call graph data via `load_binary` [src/pyrrha_mapper/mappers/intercg_mapper.py:198-206]() and `load_binary_args` [src/pyrrha_mapper/mappers/intercg_mapper.py:188-195]().
2. **Preprocessing & Filtering**: Function names undergo sanitization, such as stripping C++ template arguments via `_strip_template_args` [src/pyrrha_mapper/mappers/intercg_mapper.py:115-144]() and filtering out noise via `IGNORE_LIST` [src/pyrrha_mapper/mappers/intercg_mapper.py:47-104]() and `_GHIDRA_SYNTHETIC_NAME_RE` [src/pyrrha_mapper/mappers/intercg_mapper.py:108-110]().
3. **Export Matching**: Calls made to external or imported symbols are mapped against the global `exports_to_bins` dictionary to locate the exact providing binary.

For complete implementation details on call recording mechanics, duplicate handling, and symbol normalization, refer to [Call Graph Resolution Logic](#3.2.1).

```mermaid
graph TD
    Start["DiscoveredFile"] --> Load["InterImageCGMapper.load_binary"]
    Load --> Parse["BinaryParser / IDABinaryParser / GhidraBinaryParser"]
    Parse --> Extract["Extract Symbols & Call Graph"]
    Extract --> Filter["Filter IGNORE_LIST & Synthetic Names"]
    Filter --> Resolve["Resolve Cross-Binary Callee"]
    Resolve --> Record["Record in SourcetrailDB"]

    sub:Sources["Sources: src/pyrrha_mapper/mappers/intercg_mapper.py:47-110,188-206"]
```
Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:47-110, 188-206]()

---

## Binary Loader Integration

The `InterImageCGMapper` delegates low-level binary parsing and disassembler abstraction to the `intercg_bin_loader` module. This bridge handles differences between IDA Pro and Ghidra representations, normalizes addresses between parser space and LIEF headers, flattens thunk/trampoline chains, and processes relocatable objects (`ET_REL`).

For a detailed breakdown of parser classes, address transformations, and export merging, see [Binary Parsers and LIEF Merging (intercg_bin_loader)](#3.2.2).

Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:29-33]()

---

# Page: Call Graph Resolution Logic

# Call Graph Resolution Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/mappers/intercg_mapper.py](src/pyrrha_mapper/mappers/intercg_mapper.py)

</details>



### Purpose and Scope

This page details the call graph resolution logic implemented in `InterImageCGMapper` within Pyrrha's inter-image mapper subsystem. It covers filtering mechanisms (`IGNORE_LIST` and Ghidra synthetic name regexes), function name normalization (template argument and version suffix stripping), the export-to-binaries lookup map (`exports_to_bins`), and the mechanics of `_record_one_call` for resolving cross-binary function calls and unindexed entries.

---

### 1. Ignored Symbols and Filtering Heuristics

To prevent noise and false-positive cross-binary edges in Sourcetrail databases, Pyrrha maintains strict filtering lists for symbols that should never be treated as cross-binary callees. These include linker-injected bookkeeping stubs, thread-safe initialization helpers, C++ operator overloads, GCC exception-throwing routines, and compiler-generated synthetic names.

- **`IGNORE_LIST`**: A `frozenset[str]` containing standard runtime helper symbols, such as `__gmon_start__`, `_ITM_deregisterTMCloneTable`, C++ operators (e.g., `operator new`, `operator==`), and GCC exception helpers like `__throw_bad_alloc` [src/pyrrha_mapper/mappers/intercg_mapper.py:47-104]().
- **`_GHIDRA_SYNTHETIC_NAME_RE`**: A compiled regular expression pattern (`r"^(?:FUN_[0-9A-Fa-f]+|_INIT_\d+|_FINI_\d+)$"`) used to match and discard Ghidra-generated synthetic function names (`FUN_<HEX>`) and initialization/finalization stubs [src/pyrrha_mapper/mappers/intercg_mapper.py:108-110]().

```mermaid
graph TD
    SymbolInput["Raw Symbol Name"] --> CheckIgnore{"In IGNORE_LIST?"}
    CheckIgnore -->|Yes| Discard["Discard Symbol"]
    CheckIgnore -->|No| CheckSynthetic{"Matches _GHIDRA_SYNTHETIC_NAME_RE?"}
    CheckSynthetic -->|Yes| Discard
    CheckSynthetic -->|No| Accept["Proceed to Normalization"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:47-110]()*

---

### 2. Name Normalization Pipeline

Before attempting cross-binary symbol matching, function names undergo string normalization to strip C++ template arguments and version suffixes, ensuring that mangled or demangled representations align across independently compiled binaries.

- **Template Argument Stripping (`_strip_template_args`)**: This utility function removes balanced template argument brackets (e.g., converting `Y::Box<int>::get` to `Y::Box::get`). It preserves names containing `operator` (since operators like `operator<` use angle brackets for comparison rather than templates) and safely aborts if brackets are unbalanced [src/pyrrha_mapper/mappers/intercg_mapper.py:115-144]().
- **Version Suffix Stripping**: Elf-style version suffixes (such as `@@GLIBC_2.2.5` or `@GLIBC_2.4`) are stripped to resolve imported symbols against base export names stored in the export-to-binaries map.

```mermaid
graph TD
    RawName["Raw Function Name: Y::Box<int>::get@@GLIBC_2.2.5"] --> StripVersion["Strip Version Suffix"]
    StripVersion --> CheckOperator{"Contains 'operator'?"}
    CheckOperator -->|Yes| ReturnOriginal["Return Name Unchanged"]
    CheckOperator -->|No| StripTemplate["_strip_template_args()"]
    StripTemplate --> Balanced{"Brackets Balanced?"}
    Balanced -->|Yes| Normalized["Normalized Name: Y::Box::get"]
    Balanced -->|No| ReturnOriginal

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:115-144]()*

---

### 3. Export-to-Binaries Map and Resolution Data Structures

`InterImageCGMapper` tracks relationships across binaries using internal lookup maps initialized in its constructor [src/pyrrha_mapper/mappers/intercg_mapper.py:146-174]():

- `self.node_ids`: Maps Sourcetrail node IDs to their corresponding `Binary`, `Symbol`, or `Symlink` domain objects [src/pyrrha_mapper/mappers/intercg_mapper.py:168]().
- `self.exports_to_bins`: A dictionary mapping export names (`str`) to lists of `Binary` instances (`list[Binary]`) that expose those symbols [src/pyrrha_mapper/mappers/intercg_mapper.py:169]().
- `self.unresolved_callgraph`: Stores call graph edges that cannot be immediately resolved during initial parsing phases [src/pyrrha_mapper/mappers/intercg_mapper.py:172]().

```mermaid
graph TD
    Subsystem["InterImageCGMapper"] --> NodeIds["self.node_ids: dict[int, Binary | Symbol | Symlink]"]
    Subsystem --> ExportsBins["self.exports_to_bins: dict[str, list[Binary]]"]
    Subsystem --> UnresolvedCG["self.unresolved_callgraph: dict[Path, dict[Symbol, list[str]]]"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:168-174]()*

---

### 4. `_record_one_call` and Call Graph Recording Logic

Cross-binary call resolution is managed via call-recording routines that leverage `exports_to_bins` to link caller symbols in one binary to callee binaries. When a call target cannot be found in the index, unindexed call recording routines capture the dependency for post-processing or reporting.

| Component / Function | Role in Resolution Logic |
| :--- | :--- |
| `InterImageCGMapper` | Drives the multi-binary discovery, loading, and call graph recording pipeline [src/pyrrha_mapper/mappers/intercg_mapper.py:146-174]() |
| `_record_one_car` / `_record_one_call` | Evaluates individual call edges, checks against `IGNORE_LIST` and synthetic name filters, and writes edges to `SourcetrailDB` |
| `exports_to_bins` | Resolves string-based callee symbols back to candidate provider binaries |

```mermaid
graph TD
    CallSite["Caller Symbol Call Edge"] --> FilterCheck{"Filtered by IGNORE_LIST / Synthetic RE?"}
    FilterCheck -->|Yes| DropCall["Ignore Edge"]
    FilterCheck -->|No| LookupExport["Query self.exports_to_bins"]
    LookupExport --> FoundMatch{"Export Found in Binaries?"}
    FoundMatch -->|Yes| RecordIndexed["Record Indexed Cross-Binary Call in SourcetrailDB"]
    FoundMatch -->|No| RecordUnindexed["Record Unindexed Call in self.unresolved_callgraph"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:47-174]()*

---

# Page: Binary Parsers and LIEF Merging (intercg_bin_loader)

# Binary Parsers and LIEF Merging (intercg_bin_loader)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/mappers/intercg_bin_loader.py](src/pyrrha_mapper/mappers/intercg_bin_loader.py)
- [tests/test_intercg_bin_loader.py](tests/test_intercg_bin_loader.py)
- [tests/test_intercg_mapper.py](tests/test_intercg_mapper.py)

</details>



## Purpose and Scope
This page documents the internal architecture and implementation of binary parsing and export merging within `src/pyrrha_mapper/mappers/intercg_bin_loader.py`. It details the `BinaryParser` abstract base class, how parser-space addresses are mapped against LIEF binary representations, how parser outputs are combined with LIEF export metadata, how `ET_REL` (relocatable) files are handled, and how thunk/trampoline chains are flattened for cross-binary call graph resolution.

Sources: `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:16-168]()`

---

## 1. Data Structures and Parser-space vs. LIEF Addresses

The binary parser subsystem bridges static disassembler backends (IDA and Ghidra) with structural static analysis metadata extracted via LIEF. Because LIEF and disassemblers represent image layouts differently (virtual addresses versus section-relative offsets or modified image bases), addresses must be explicitly translated.

The `FuncData` `NamedTuple` stores function attributes collected during parsing in the disassembler's native coordinate system:

```python
class FuncData(NamedTuple):
    symbol: Symbol
    type: FuncType
    calls: list[int]
    callers: list[int]
```

Key accessors on `FuncData` provide proxied attributes to the underlying `Symbol`:
- `name`: Returns the mangled function name `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:43-46]()`.
- `demangled_name`: Returns the demangled name `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:48-52]()`.
- `addr`: Asserts and returns the integer address in the binary `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:53-58]()`.

### Address Space Alignment
`BinaryParser` initializes by generating a LIEF binary instance and calculating the image base `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:101-110]`. LIEF export addresses are remapped from LIEF virtual space into parser space using the image base offset:

```python
parser_exports: dict[int, list[Symbol]] = {
    lief_addr - image_base: symbols
    for lief_addr, symbols in self._binary.exported_funcs_by_addr.items()
}
```
`[src/pyrrha_mapper/mappers/intercg_bin_loader.py:113-116]()`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["LIEF Virtual Address Space"] --> B["Parser Address Space"]
    end
    subgraph "CodeEntitySpace"
    C["BinaryParser"] --> D["_binary.exported_funcs_by_addr"]
    D --> E["parser_exports"]
    end
    A -.-> C
    B -.-> E
```
Sources: `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:31-116](), [tests/test_intercg_bin_loader.py:98-111]()`

---

## 2. BinaryParser Initialization and Export Merging Pipeline

The `BinaryParser` class execution flows through a multi-step pipeline during its `__init__` constructor:

1. **Step 1 — Program Analysis and LIEF Export Combination**: Combines disassembler functions with LIEF export metadata via `_combine_program_analysis_binary()` `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:118-119]()`.
2. **Step 2 — Undiscovered Export Injection**: Iterates through `parser_exports` to identify exported functions missed by the disassembler. For relocatable files (`ET_REL`), this step is skipped because LIEF section-relative addresses are incompatible with parser address space. ARM Thumb addresses (where the LSB is set) are checked via `is_func_start(parser_addr - 1)` `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:121-144]`.
3. **Step 3 — Call Graph Building & Trampoline Flattening**: Resolves thunk trampolines and constructs the final call graph `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:145-168]`.

```mermaid
graph TD
    Start["BinaryParser.__init__"] --> Step1["Step 1: _combine_program_analysis_binary"]
    Step1 --> CheckReloc{"Is Relocatable ET_REL?"}
    CheckReloc -- Yes --> Step3["Step 3: Build Call Graph & Thunks"]
    CheckReloc -- No --> Step2["Step 2: Inject Undiscovered Exports"]
    Step2 --> Step3
    Step3 --> End["Initialized BinaryParser"]
```
Sources: `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:101-168]()`

---

## 3. Helpers and Validation Rules

Several module-level utilities support import matching, name sanitization, and trampoline evaluation:

| Helper Function / Regex | File & Line Range | Description |
| :--- | :--- | :--- |
| `_imported_name_set()` | `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:60-77]()` | Collects imported symbol names with and without ELF version suffixes (e.g., `X509_free@@OPENSSL_1_1_0`). |
| `_count_leading_underscores()` | `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:80-82]()` | Counts leading underscores and dots in symbol names. |
| `_SYNTHETIC_FUNC_NAME_RE` | `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:88-90]()` | Regex matching tool-generated fallback names (`FUN_<HEX>`, `sub_<HEX>`, `_INIT_<N>`, `_FINI_<N>`). |

Sources: `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:60-90](), [tests/test_intercg_bin_loader.py:118-147]()`

---

# Page: Decompilation Mapper (decomp)

# Decompilation Mapper (decomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mappers/exe-decomp.md](docs/mappers/exe-decomp.md)
- [src/pyrrha_mapper/mappers/decomp_mapper.py](src/pyrrha_mapper/mappers/decomp_mapper.py)

</details>



The Decompilation Mapper (`DecompilMapper`) is responsible for processing a single executable binary, extracting its disassembler-generated decompiled code (via IDA/Hex-Rays or Ghidra), indexing all functions, building cross-references, and recording the call graph into a Numbat (`SourcetrailDB`) database.

Sources: `src/pyrrha_mapper/mappers/decomp_mapper.py:109-110` [src/pyrrha_mapper/mappers/decomp_mapper.py:109-110](), `docs/mappers/exe-decomp.md:1-11` [docs/mappers/exe-decomp.md:1-11]()

---

## 1. Purpose and Architecture

`DecompilMapper` inherits from the abstract `Backend` class and coordinates decompilation-based mapping. Unlike firmware-wide filesystem or call-graph mappers, `decomp` focuses on a single executable, performing deep source-level indexing where every function's decompiled text is parsed, mapped to Numbat source nodes, and annotated with precise line/column locations for declarations and call sites.

Sources: `src/pyrrha_mapper/mappers/decomp_mapper.py:109-118` [src/pyrrha_mapper/mappers/decomp_mapper.py:109-118]()

### Diagram: Mapper Architecture and Data Flow

```mermaid
graph TD
    CLI["CLI Command: pyrrha decomp"] --> Mapper["DecompilMapper"]
    Mapper --> Backend["Backend (IDA / Ghidra)"]
    Backend --> DecompEngine["Hex-Rays / Ghidra Decompiler"]
    DecompEngine --> FuncDataObj["FuncData Struct"]
    FuncDataObj --> ThunkCheck["forwarded_target_addr()"]
    ThunkCheck --> DB["SourcetrailDB"]
    Mapper --> Export["ExportedDecompilation (JSON)"]
    
    subsch "Code Entity Space"
        Mapper
        Backend
        FuncDataObj
        DB
    end
```
Sources: `src/pyrrha_mapper/mappers/decomp_mapper.py:34-118` [src/pyrrha_mapper/mappers/decomp_mapper.py:34-118](), `docs/mappers/exe-decomp.md:21-33` [docs/mappers/exe-decomp.md:21-33]()

---

## 2. Core Data Structures: `FuncData` and `Location`

The mapper relies on lightweight data structures to maintain function metadata, parser-space addresses, and source location references before writing them to the database.

*   `Location`: A `NamedTuple` representing text boundaries via `start_line`, `start_col`, `end_line`, and `end_col`.
*   `FuncData`: A dataclass holding function attributes including its `Symbol`, `FuncType`, lists of `calls` and `callers`, decompiled `source`, source file ID, declaration location, and a mapping of callee addresses to their call-site source locations (`source_calls_loc`).
*   `NO_SOURCE_TYPES`: A frozen set containing `FuncType.IMPORTED` and `FuncType.THUNK`, for which decompiled source text is neither computed nor recorded.

Sources: `src/pyrrha_mapper/mappers/decomp_mapper.py:41-101` [src/pyrrha_mapper/mappers/decomp_mapper.py:41-101]()

---

## 3. Thunk Collapsing and Call Graph Resolution

`DecompilMapper` implements smart thunk collapsing to eliminate bodyless procedure linkage table (PLT) stubs and simple jump wrappers from the Numbat database graph.

When a function is identified as a thunk with a single outgoing call (`FuncType.THUNK`), `forwarded_target_addr` traverses the call chain until it reaches a non-thunk target. Callers targeting the intermediate thunks are transparently redirected to the final target address.

Sources: `src/pyrrha_mapper/mappers/decomp_mapper.py:136-164` [src/pyrrha_mapper/mappers/decomp_mapper.py:136-164]()

### Diagram: Thunk Collapsing Pipeline

```mermaid
graph TD
    Caller["Function: main"] --> Thunk["FuncData (THUNK)"]
    Thunk --> Target["FuncData (REAL_FUNCTION)"]
    
    subsch "Thunk Resolution Logic"
        ThunkCheckFunc["forwarded_target_addr(func)"] --> CheckType["func.type == FuncType.THUNK"]
        CheckType --> CheckLen["len(func.calls) == 1"]
        CheckLen --> Traverse["Iterate through target_addr"]
        Traverse --> ReturnReal["Return non-thunk target_addr"]
    end
```
Sources: `src/pyrrha_mapper/mappers/decomp_mapper.py:136-164` [src/pyrrha_mapper/mappers/decomp_mapper.py:136-164]()

---

## 4. Function Indexing and Numbat Categories

During database setup, `DecompilMapper` configures specialized Numbat node categories:
*   Filesystem and sources are categorized under `"Sources"` (`file` node type).
*   Imported functions are registered under the `"Imports"` category (`global variable` node type with `"imported function"` role).

Imported functions are recorded as indexed nodes so NumbatUI displays them properly in overview panels, whereas forwarding thunks are omitted to avoid duplicate symbol graph entries.

Sources: `src/pyrrha_mapper/mappers/decomp_mapper.py:122-123` [src/pyrrha_mapper/mappers/decomp_mapper.py:122-123](), `src/pyrrha_mapper/mappers/decomp_mapper.py:165-186` [src/pyrrha_mapper/mappers/decomp_mapper.py:165-186]()

Sources: `src/pyrrha_mapper/mappers/decomp_mapper.py:122-186` [src/pyrrha_mapper/mappers/decomp_mapper.py:122-186]()

---

## 5. JSON Export (`to_export`)

When invoked with the `-e / --export` CLI flag, `DecompilMapper` serializes the decompilation mapping results into a JSON file stored alongside the database. This allows downstream tools and test suites to load the results back into an `ExportedDecompilation` object without re-running the underlying disassembler backend.

Sources: `docs/mappers/exe-decomp.md:38-51` [docs/mappers/exe-decomp.md:38-50]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.snippets/diffing_pyrrha_exports.py](docs/.snippets/diffing_pyrrha_exports.py)
- [docs/img/example_sourcetrail.png](docs/img/example_sourcetrail.png)
- [src/pyrrha_mapper/__init__.py](src/pyrrha_mapper/__init__.py)
- [src/pyrrha_mapper/mappers/__init__.py](src/pyrrha_mapper/mappers/__init__.py)
- [src/pyrrha_mapper/mappers/decomp_objects.py](src/pyrrha_mapper/mappers/decomp_objects.py)
- [src/pyrrha_mapper/mappers/objects.py](src/pyrrha_mapper/mappers/objects.py)
- [src/pyrrha_mapper/types.py](src/pyrrha_mapper/types.py)

</details>



Pyrrha uses Pydantic-based data models to represent firmware structures (filesystems, binaries, symlinks, symbols) and decompilation exports (`objects.py` and `decomp_objects.py`). These models enforce structural invariants, provide data validation during construction, and support reliable JSON serialization and deserialization for analysis interchange and diffing.

Sources: `[src/pyrrha_mapper/mappers/objects.py:1-178]`, `[src/pyrrha_mapper/mappers/decomp_objects.py:1-190]`

---

## Core Filesystem and Binary Objects

The core structural models define the hierarchy of a analyzed firmware image. They live in `objects.py` and bridge raw file parsing with abstract graph nodes.

### Symbol
The `Symbol` class represents a symbol defined or referenced within a binary image. It tracks metadata including mangled names, demangled names, whether the symbol represents a function (`is_func`), an optional database identifier (`id`), and a frozen parser-space address (`addr`).

- **Key Attributes**: `name`, `demangled_name`, `is_func`, `id`, `addr` (frozen).
- **Comparison & Hashing**: Implements comparison operators (`__lt__`, `__le__`, `__gt__`, `__ge__`) and `__hash__` based on its dumped model values to enable use in sets and dictionaries.

Sources: `[src/pyrrha_mapper/mappers/objects.py:40-67]`

### FileSystemComponent and Binary
`FileSystemComponent` serves as the base class for filesystem entities, holding a virtual `path`, an optional database `id`, a computed `name`, and a host `real_path`. 

`Binary` extends `FileSystemComponent` to represent compiled executable objects or shared libraries. It encapsulates:
- **Imports & Exports**: `imported_libraries`, `imported_symbols`, `exported_symbols`, `exported_functions`.
- **Call Graph Data**: `internal_functions`, `calls` mapping callers to callees.
- **ELF Metadata**: `soname` and `version_requirement`.
- **Runtime Fields**: `image_base` and `is_relocatable` are explicitly excluded from serialization via `exclude=True`.

Validation hooks such as `validate_functions_field` ensure that any symbol assigned to function collections satisfies `is_func == True`.

Sources: `[src/pyrrha_mapper/mappers/objects.py:69-178]`

```mermaid
classDiagram
    direction TB
    class FileSystemComponent {
        +Path path
        +int id
        +str name
        +Path real_path
        +model_post_init()
    }
    class Binary {
        +dict imported_libraries
        +dict imported_symbols
        +dict exported_symbols
        +dict exported_functions
        +dict internal_functions
        +dict calls
        +str soname
        +dict version_requirement
        +int image_base
        +bool is_relocatable
        +add_call()
        +add_exported_symbol()
        +validate_functions_field()
    }
    class Symbol {
        +str name
        +str demangled_name
        +bool is_func
        +int id
        +int addr
    }
    FileSystemComponent <|-- Binary
    Binary --> Symbol : "references symbols"
```
**Diagram 1: Core Filesystem Object Hierarchy**
Sources: `[src/pyrrha_mapper/mappers/objects.py:40-178]`

---

## Decompilation Export Objects

While mappers utilize lightweight internal dataclasses during high-frequency indexing loops, they project their final state into serializable Pydantic models defined in `decomp_objects.py`.

### ExportedLocation
`ExportedLocation` mirrors `decomp_mapper.Location`, tracking text ranges inside decompiled source code using 1-based indexing for lines and columns.
- **Attributes**: `start_line`, `start_col`, `end_line`, `end_col`.
- **Methods**: `from_location()`, `as_tuple()`, and sorting operators.

Sources: `[src/pyrrha_mapper/mappers/decomp_objects.py:54-94]`

### ExportedFunction and ExportedDecompilation
`ExportedFunction` provides a serializable projection of a single decompiled function. It embeds a `Symbol` directly while exposing delegating properties (`id`, `name`, `demangled_name`, `addr`) to maintain parity with transient structures.
- **Attributes**: `symbol`, `type`, `calls`, `callers`, `source`, `source_id`, `declaration`, `source_calls_loc`.
- **Validation**: `validate_symbol_is_func` guarantees the backing symbol is a valid function.

`ExportedDecompilation` serves as the top-level container for a single `DecompilMapper` run, mapping entry-point parser-space addresses to `ExportedFunction` instances.

Sources: `[src/pyrrha_mapper/mappers/decomp_objects.py:95-190]`

```mermaid
classDiagram
    direction TB
    class ExportedDecompilation {
        +Path path
        +int id
        +str name
        +dict functions
        +model_post_init()
    }
    class ExportedFunction {
        +Symbol symbol
        +FuncType type
        +list calls
        +list callers
        +str source
        +int source_id
        +ExportedLocation declaration
        +dict source_calls_loc
        +validate_symbol_is_func()
    }
    class ExportedLocation {
        +int start_line
        +int start_col
        +int end_line
        +int end_col
        +from_location()
        +as_tuple()
    }
    ExportedDecompilation --> ExportedFunction : "maps entry addr to"
    ExportedFunction --> ExportedLocation : "declaration"
    ExportedFunction --> ExportedLocation : "source_calls_loc"
```
**Diagram 2: Decompilation Export Model Structure and Data Flow**
Sources: `[src/pyrrha_mapper/mappers/decomp_objects.py:54-190]`

---

## Validation, Serialization, and JSON Export Format

Both core objects and export objects rely heavily on Pydantic's validation and serialization pipeline.

### Serialization Strategy
- **Exclusion of Transient Data**: Runtime properties like `image_base` and `is_relocatable` in `Binary` are marked with `exclude=True` to keep exported artifacts focused solely on static topology.
- **JSON Import/Export**: Models provide helper utilities (such as `FileSystem.from_json_export()`) enabling post-processing scripts to load, query, and diff filesystem topologies across mapper runs.

Sources: `[src/pyrrha_mapper/mappers/objects.py:95-118]`, `[docs/.snippets/diffing_pyrrha_exports.py:30-31]`

---

# Page: Disassembler Backend Layer

# Disassembler Backend Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/backend/__init__.py](src/pyrrha_mapper/backend/__init__.py)
- [src/pyrrha_mapper/backend/base.py](src/pyrrha_mapper/backend/base.py)
- [src/pyrrha_mapper/backend/ghidra.py](src/pyrrha_mapper/backend/ghidra.py)
- [src/pyrrha_mapper/backend/ida.py](src/pyrrha_mapper/backend/ida.py)
- [src/pyrrha_mapper/exceptions.py](src/pyrrha_mapper/exceptions.py)

</details>



Pyrrha's disassembler backend layer provides a uniform abstraction interface that decouples high-level binary mappers from specific reverse-engineering tools like IDA Pro and Ghidra. By defining a common contract, mappers can query functions, call graphs, and decompilation transparently regardless of the underlying analysis engine.

```mermaid
graph TD
    subgraph "Backend Layer Architecture"
        MapperSubsystem["Mapper Subsystem"] -->|uses| BackendInterface["Backend (src/pyrrha_mapper/backend/base.py)"]
        BackendInterface -->|implemented by| IDABackend["IDA (src/pyrrha_mapper/backend/ida.py)"]
        BackendInterface -->|implemented by| GhidraBackend["Ghidra (src/pyrrha_mapper/backend/ghidra.py)"]
    end
```
Sources: `[src/pyrrha_mapper/backend/base.py:16-36]()`, `[src/pyrrha_mapper/backend/__init__.py:1-22]`, `[src/pyrrha_mapper/backend/ida.py:28-52]()`, `[src/pyrrha_mapper/backend/ghidra.py:85-121]()`

---

## 4.1. Backend Interface and FuncType

The abstract base class `Backend` defines the core contract that all disassembler backends must implement [src/pyrrha_mapper/backend/base.py:25-36](). It exposes methods to iterate over function addresses (`func_addrs`), retrieve mangled and demangled names, query call graph relationships (`func_children`, `func_parents`, `func_thunk_target`), check import status (`func_is_import`), classify function semantics (`func_type`), and retrieve decompiled output (`func_decompiled`) [src/pyrrha_mapper/backend/base.py:43-125]().

Function classification relies on the `FuncType` enumeration, distinguishing between normal functions, libraries, thunks, and imports. Additionally, custom exceptions such as `PyrrhaError` and `FsMapperError` handle domain-specific failures across analysis routines [src/pyrrha_mapper/exceptions.py:1-28]().

For details, see [Backend Interface and FuncType](#4.1).

Sources: `[src/pyrrha_mapper/backend/base.py:25-125]()`, `[src/pyrrha_mapper/exceptions.py:1-28]()`

---

## 4.2. IDA Backend

The `IDA` class implements the `Backend` interface using the `ida_domain` library [src/pyrrha_mapper/backend/ida.py:28-48](). It manages IDA database sessions, handles automatic analysis flags, filters out `FUNC_TAIL` chunks during function iteration, and establishes name resolution precedence between import tables and symbol names [src/pyrrha_mapper/backend/ida.py:53-171]().

```mermaid
graph TD
    subgraph "IDA Backend Execution"
        IDABackendInit["IDA.__init__"] -->|opens database| IDADb["Database.open (ida_domain)"]
        IDABackendMethods["IDA Methods"] -->|filters tails| FuncAddrs["func_addrs"]
        IDABackendMethods -->|resolves names| FuncMangled["func_mangled_name"]
        IDABackendMethods -->|retrieves decompilation| FuncDecompiled["func_decompiled"]
    end
```
Sources: `[src/pyrrha_mapper/backend/ida.py:28-171]()`

For details, see [IDA Backend](#4.2).

Sources: `[src/pyrrha_mapper/backend/ida.py:28-171]()`

---

## 4.3. Ghidra Backend

The `Ghidra` class implements the `Backend` interface via `pyghidra` [src/pyrrha_mapper/backend/ghidra.py:85-100](). It handles headless JVM initialization with configured memory bounds, opens projects in temporary directories, fine-tunes required analyzers (`_GHIDRA_REQUIRED_ANALYZERS`), and interfaces with Ghidra's decompiler and demangler subsystems [src/pyrrha_mapper/backend/ghidra.py:102-176]().

For details, see [Ghidra Backend](#4.3).

Sources: `[src/pyrrha_mapper/backend/ghidra.py:85-176]()`

---

# Page: Backend Interface and FuncType

# Backend Interface and FuncType

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/__init__.py](src/pyrrha_mapper/__init__.py)
- [src/pyrrha_mapper/backend/__init__.py](src/pyrrha_mapper/backend/__init__.py)
- [src/pyrrha_mapper/backend/base.py](src/pyrrha_mapper/backend/base.py)
- [src/pyrrha_mapper/backend/ida.py](src/pyrrha_mapper/backend/ida.py)
- [src/pyrrha_mapper/exceptions.py](src/pyrrha_mapper/exceptions.py)
- [src/pyrrha_mapper/types.py](src/pyrrha_mapper/types.py)

</details>



## Purpose and Scope

This page details the disassembler backend abstraction layer defined in `src/pyrrha_mapper/backend/base.py`, the function typing semantics (`FuncType`) in `src/pyrrha_mapper/types.py`, and the error handling model in `src/pyrrha_mapper/exceptions.py`. The backend interface decouples upper-layer mappers (`fs`, `fs-cg`, `decomp`) from specific binary analysis tools such as IDA Pro (`src/pyrrha_mapper/backend/ida.py`) or Ghidra (`src/pyrrha_mapper/backend/ghidra.py`).

Sources: `src/pyrrha_mapper/backend/base.py:16-126` [], `src/pyrrha_mapper/types.py:39-46` [], `src/pyrrha_mapper/exceptions.py:16-28` []

---

## The Backend Abstract Interface (`base.py`)

The `Backend` class acts as an abstract base class (`ABCMeta`) that defines a unified contract for interacting with compiled binaries, abstracting away disassembler-specific APIs [src/pyrrha_mapper/backend/base.py:25-36]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Lifecycle["Database Lifecycle Management"]
        FunctionQuery["Function Discovery & Verification"]
        SymbolResolution["Symbol Naming & Demangling"]
        CallGraphExtraction["Call Graph & Thunk Traversal"]
        FunctionClassification["Function Type Classification"]
        DecompilationQuery["Pseudocode Generation"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        BackendABC["Backend (ABCMeta)"]
        InitClose["__init__ / close"]
        FuncAddrs["is_func_start / func_addrs"]
        NameMethods["func_mangled_name / func_demangled_name"]
        GraphMethods["func_children / func_parents / func_thunk_target"]
        TypeMethods["func_is_import / func_type"]
        DecompMethod["func_decompiled"]
    end

    Lifecycle --> BackendABC
    Lifecycle --> InitClose
    FunctionQuery --> FuncAddrs
    SymbolResolution --> NameMethods
    CallGraphExtraction --> GraphMethods
    FunctionClassification --> TypeMethods
    DecompilationQuery --> DecompMethod
```
*Diagram 1: Bridging natural language capabilities to code symbols in `src/pyrrha_mapper/backend/base.py`.*

### Abstract API Specification

Every concrete backend implementation must implement or inherit the following methods and properties:

* **Lifecycle Management**:
  * `__init__(bin_path: Path, root_directory: Path | None, decompilation: bool = False, image_base: int = 0)`: Opens the binary parser and initializes analysis [src/pyrrha_mapper/backend/base.py:28-36]().
  * `close() -> None`: Closes the underlying parser database and releases all system resources [src/pyrrha_mapper/backend/base.py:38-41]().

* **Function Discovery**:
  * `is_func_start(addr: int) -> bool`: Returns `True` if the parser-space address `addr` is an entry point of a function [src/pyrrha_mapper/backend/base.py:43-46]().
  * `func_addrs` (Property): Yields the parser-space entry-point addresses of all known functions [src/pyrrha_mapper/backend/base.py:48-51]().

* **Symbol Naming**:
  * `func_mangled_name(addr: int) -> str`: Returns the raw, mangled symbol name for a function at `addr` [src/pyrrha_mapper/backend/base.py:53-56]().
  * `func_demangled_name(addr: int) -> str`: Returns the demangled name, falling back to the mangled name if demangling fails [src/pyrrha_mapper/backend/base.py:58-61]().

* **Call Graph Navigation**:
  * `func_children(addr: int) -> list[int]`: Returns parser-space entry-point addresses of callees directly invoked by the function at `addr` [src/pyrrha_mapper/backend/base.py:63-66]().
  * `func_parents(addr: int) -> list[int]`: Returns parser-space entry-point addresses of callers invoking the function at `addr` [src/pyrrha_mapper/backend/base.py:68-71]().
  * `func_thunk_target(addr: int) -> int | None`: Returns the parser-space target address that a thunk (such as a PLT stub) forwards to, or `None` if it does not apply [src/pyrrha_mapper/backend/base.py:73-93]().
  * `func_is_import(addr: int) -> bool`: Returns `True` if `addr` corresponds to an entry in the binary's import table or an external segment [src/pyrrha_mapper/backend/base.py:95-110]().

* **Classification and Decompilation**:
  * `func_type(addr: int) -> FuncType`: Classifies the function category (`IMPORTED`, `LIBRARY`, `NORMAL`, `THUNK`) [src/pyrrha_mapper/backend/base.py:112-120]().
  * `func_decompiled(addr: int) -> str`: Retrieves the decompiled pseudocode representation for the function at `addr` [src/pyrrha_mapper/backend/base.py:122-125]().

Sources: `src/pyrrha_mapper/backend/base.py:25-126` []

---

## FuncType Semantics (`types.py`)

The `FuncType` `StrEnum` categorizes functions to drive mapper resolution heuristics, such as linking inter-image calls and correctly identifying Procedure Linkage Table (PLT) stubs [src/pyrrha_mapper/types.py:39-45]().

```mermaid
graph TD
    subgraph FuncTypeSemantics ["FuncType Semantics (types.py)"]
        Imported["FuncType.IMPORTED<br>- PLT Stubs<br>- External Symbols<br>- Versioned @@ symbols"]
        Library["FuncType.LIBRARY<br>- Static runtime helpers<br>- Compiler support libs"]
        Normal["FuncType.NORMAL<br>- Standard user code<br>- Internal binary functions"]
        Thunk["FuncType.THUNK<br>- Trampolines<br>- Non-import wrappers"]
    end

    subgraph BackendResolution ["Backend Resolution Logic"]
        IDAImpl["IDA._func_type / Ghidra._func_type"]
    end

    BackendResolution --> Imported
    BackendResolution --> Library
    BackendResolution --> Normal
    BackendResolution --> Thunk
```
*Diagram 2: Mapping disassembler analysis characteristics to `FuncType` enums.*

### Enumeration Members

| Member | String Value | Description |
| :--- | :--- | :--- |
| `IMPORTED` | `"imported"` | Functions pointing to external imports, bare PLT stubs, or symbols carrying version strings (`name@@VERSION`) [src/pyrrha_mapper/backend/ida.py:157-160]() |
| `LIBRARY` | `"library"` | Statically linked runtime functions or compiler helper routines identified via disassembler flags (`FUNC_LIB`) [src/pyrrha_mapper/backend/ida.py:167-168]() |
| `NORMAL` | `"normal"` | Standard user-defined functions or internal application logic |
| `THUNK` | `"thunk"` | Trampoline functions or wrapper code that do not directly resolve to an external import [src/pyrrha_mapper/backend/ida.py:161-166]() |

Sources: `src/pyrrha_mapper/types.py:39-46` [], `src/pyrrha_mapper/backend/ida.py:135-170` []

---

## Exception Hierarchy (`exceptions.py`)

Pyrrha defines a dedicated custom exception hierarchy to isolate analysis failures from unexpected runtime errors [src/pyrrha_mapper/exceptions.py:16-28]().

```mermaid
classDiagram
    class Exception {
        <<builtin>>
    }
    class PyrrhaError {
        +__init__()
    }
    class FsMapperError {
        +__init__()
    }

    Exception <|-- PyrrhaError
    PyrrhaError <|-- FsMapperError
```
*Diagram 3: Exception hierarchy for Pyrrha mappers.*

* **`PyrrhaError`**: Base exception class inherited by all custom domain errors within the Pyrrha codebase [src/pyrrha_mapper/exceptions.py:19-22]().
* **`FsMapperError`**: Specialized exception raised when errors occur during filesystem discovery, symlink resolution, or ELF/PE parsing within the filesystem mapper (`fs`) [src/pyrrha_mapper/exceptions.py:25-28]().

Sources: `src/pyrrha_mapper/exceptions.py:16-28` []

---

# Page: IDA Backend

# IDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/backend/__init__.py](src/pyrrha_mapper/backend/__init__.py)
- [src/pyrrha_mapper/backend/base.py](src/pyrrha_mapper/backend/base.py)
- [src/pyrrha_mapper/backend/ida.py](src/pyrrha_mapper/backend/ida.py)
- [src/pyrrha_mapper/exceptions.py](src/pyrrha_mapper/exceptions.py)

</details>



### Purpose and Scope

This page details the implementation of the IDA Pro backend (`IDA`) in Pyrrha, located at `[src/pyrrha_mapper/backend/ida.py]().` The `IDA` class implements the abstract `Backend` interface (`[src/pyrrha_mapper/backend/base.py]()`), bridging Pyrrha's mappers to IDA Pro via the `ida_domain` wrapper library. It handles database opening and lifecycle management, `FUNC_TAIL` filtering during function discovery, import-aware name resolution precedence, call graph traversal with tail chunk normalization, and `FuncType` classification.

Sources: `[src/pyrrha_mapper/backend/ida.py:1-48]()`, `[src/pyrrha_mapper/backend/base.py:1-37]()`

---

### Database Opening and Lifecycle

The `IDA` backend initializes by wrapping `ida_domain.database.Database.open()`. Depending on whether a `root_directory` is provided, it constructs an absolute file path to the target binary and opens the database with automatic analysis enabled (`auto_analysis=True`) and database creation disabled (`new_database=False`).

```mermaid
graph TD
    subgraph "Natural Language Space: Initialization and Teardown"
    A["Initialize IDA Backend"] --> B["Resolve Binary Path"]
    B --> C["Open Database via ida_domain"]
    C --> D["Run Automated Analysis"]
    D --> E["Release Resources on Close"]
    end

    subgraph "Code Entity Space: Implementation Functions"
    F["IDA.__init__"] --> G["Path Resolution"]
    G --> H["Database.open"]
    H --> I["IdaCommandOptions"]
    I --> J["IDA.close"]
    end

    A -.-> F
    C -.-> H
    E -.-> J
```
*Diagram 1: IDA Database Initialization and Lifecycle mapping.*

Sources: `[src/pyrrha_mapper/backend/ida.py:31-52]()`

---

### Function Discovery and `FUNC_TAIL` Filtering

Function discovery relies on iterating over all functions retrieved from the underlying IDA database. To prevent duplicate reporting of fragmented functions, the backend inspects function flags and skips any chunk marked with `FunctionFlags.TAIL`. A single-entry cache (`self._ida_cached_func`) optimizes consecutive queries for function existence checks (`is_func_start`).

Sources: `[src/pyrrha_mapper/backend/ida.py:53-75]()`

---

### Name Resolution Precedence

When querying the mangled name of a function via `func_mangled_name()`, the backend executes a strict multi-step precedence order to ensure correct association with external symbols and import stubs.

```mermaid
graph TD
    subgraph "Natural Language Space: Symbol Resolution Strategy"
    A["Query Function Name"] --> B{"Present in Import Table?"}
    B -- Yes --> C["Return Import Symbol Name"]
    B -- No --> D{"Has Valid IDA Function Name?"}
    D -- Yes --> E["Return Function Name"]
    D -- No --> F["Fallback to sub_<ADDR>"]
    end

    subgraph "Code Entity Space: IDA Class Methods"
    G["IDA.func_mangled_name"] --> H["_ida_db.imports.get_import_at"]
    H --> I["_ida_db.functions.get_name"]
    I --> J["Formatting sub_<ADDR>"]
    end

    A -.-> G
    B -.-> H
    D -.-> I
    F -.-> J
```
*Diagram 2: Name Resolution Precedence logic mapping.*

Demangled names are retrieved by passing the resolved mangled string to `_ida_db.names.demangle_name()`, falling back to the mangled string if demangling fails.

Sources: `[src/pyrrha_mapper/backend/ida.py:76-104]()`

---

### Call Graph Navigation and Tail Chunk Resolution

Function callees and callers are retrieved through `func_children()` and `func_parents()`. For callee resolution, if IDA returns a chunk flagged as `FUNC_TAIL`, the backend follows the tail's parent list one level deep to recover the primary function entry point (`start_ea`), discarding self-referential anomalies.

Sources: `[src/pyrrha_mapper/backend/ida.py:105-134]()`

---

### Function Type Classification

The backend classifies functions into a `FuncType` enum (`[src/pyrrha_mapper/types.py]()`) using a classification heuristic based on imports, version strings, and function flags:

1. **`IMPORTED`**: Functions with zero callees that exist in the import table, symbols containing version strings (`name@@VERSION`), or thunks wrapping known imports.
2. **`THUNK`**: Functions flagged with `FunctionFlags.THUNK` that do not wrap an external import.
3. **`LIBRARY`**: Functions flagged with `FunctionFlags.LIB`.
4. **`NORMAL`**: Default classification for standard user functions.

Sources: `[src/pyrrha_mapper/backend/ida.py:135-170]()`, `[src/pyrrha_mapper/backend/base.py:113-120]()`

---

# Page: Ghidra Backend

# Ghidra Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/backend/ghidra.py](src/pyrrha_mapper/backend/ghidra.py)

</details>



The Ghidra backend provides a robust implementation of the abstract `Backend` interface [src/pyrrha_mapper/backend/ghidra.py:28]() using `pyghidra`. It handles headless Ghidra project creation, JVM memory configuration, selective analyzer execution for performance optimization, symbol management, demangling, and decompiler integration [src/pyrrha_mapper/backend/ghidra.py:33-173]().

## JVM Initialization and Headless Lifecycle

To execute Ghidra API calls from Python, the backend starts a Java Virtual Machine (JVM) instance via `pyghidra` [src/pyrrha_mapper/backend/ghidra.py:114-121](). Because analysis operations are memory-intensive, the launcher applies explicit heap sizing and garbage collection parameters [src/pyrrha_mapper/backend/ghidra.py:119]().

```mermaid
graph TD
    A["Ghidra.__init__"] --> B{"pyghidra.started()?"}
    B -- "False" --> C["HeadlessPyGhidraLauncher"]
    C --> D["add_vmargs('-Xms512m', '-Xmx2g', '-XX:+UseG1GC')"]
    D --> E["launcher.start()"]
    B -- "True" --> F["Proceed to Program Open"]
    E --> F

    Sources: src/pyrrha_mapper/backend/ghidra.py:114-121
```

Sources: `src/pyrrha_mapper/backend/ghidra.py:114-121`

A temporary project directory is created per backend instance using `tempfile.mkdtemp()` to isolate analysis databases [src/pyrrha_mapper/backend/ghidra.py:112](). The program is subsequently opened via `pyghidra.open_program()` with automated analysis initially deferred (`analyze=False`) to allow custom analyzer filtering [src/pyrrha_mapper/backend/ghidra.py:130-135]().

Sources: `src/pyrrha_mapper/backend/ghidra.py:112`, `src/pyrrha_mapper/backend/ghidra.py:130-135`

## Analyzer Configuration and Performance Optimization

To minimize analysis time, Pyrrha selectively enables a curated subset of Ghidra analyzers while disabling unnecessary modules [src/pyrrha_mapper/backend/ghidra.py:31-33](). The required analyzers target function discovery, cross-references, thunk resolution, ARM mapping symbols (`$a`, `$t`, `$d`), format-specific import/export tables, and demanglers [src/pyrrha_mapper/backend/ghidra.py:33-70]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        G1["Ghidra.__init__"] --> G2["_GHIDRA_REQUIRED_ANALYZERS"]
        G1 --> G3["_GHIDRA_DECOMPILER_EXTRA_ANALYZERS"]
        G2 --> G4["program.getOptions('Analyzers')"]
        G3 --> G4
        G4 --> G5["analyzer_options.setBoolean()"]
        G5 --> G6["flat_api.analyzeAll(program)"]
    end

    Sources: src/pyrrha_mapper/backend/ghidra.py:33-82, src/pyrrha_mapper/backend/ghidra.py:140-157
```

Sources: `src/pyrrha_mapper/backend/ghidra.py:33-82`, `src/pyrrha_mapper/backend/ghidra.py:140-157`

If `decompilation=True` is passed to `Ghidra.__init__()`, additional analyzers required for stack variable tracking and type propagation are appended to the active set [src/pyrrha_mapper/backend/ghidra.py:92](), [src/pyrrha_mapper/backend/ghidra.py:140-141]().

| Analyzer Group | Target Components | Purpose |
| -------------- | ----------------- | ------- |
| `_GHIDRA_REQUIRED_ANALYZERS` | `Disassemble Entry Points`, `Function Start Search`, `Subroutine References`, `Thunk Function`, `ARM Symbol`, `Demangler GNU` | Core control flow, call graph, and symbol recovery [src/pyrrha_mapper/backend/ghidra.py:33-70]() |
| `_GHIDRA_DECOMPILER_EXTRA_ANALYZERS` | `Stack`, `Stack Variable References`, `Data Type Propagation` | Deep variable extraction for decompilation workflows [src/pyrrha_mapper/backend/ghidra.py:75-82]() |

Sources: `src/pyrrha_mapper/backend/ghidra.py:33-82`, `src/pyrrha_mapper/backend/ghidra.py:92`, `src/pyrrha_mapper/backend/ghidra.py:140-141`

## Program State and Decompiler Integration

Once analysis completes, the backend extracts program references and initializes management subsystems:
* **Load Base**: Derived directly via `program.getImageBase().getOffset()` to maintain consistency between parser space and Ghidra addresses [src/pyrrha_mapper/backend/ghidra.py:160-162]().
* **Function Manager & Symbol Table**: Accessed via `program.getFunctionManager()` and `program.getSymbolTable()` [src/pyrrha_mapper/backend/ghidra.py:163-164]().
* **Demangling**: Uses `GnuDemangler` to clean up mangled symbols if supported by the program format [src/pyrrha_mapper/backend/ghidra.py:166-167]().
* **Decompiler**: When active, instantiates `DecompInterface` and opens the program context [src/pyrrha_mapper/backend/ghidra.py:169-172]().

Sources: `src/pyrrha_mapper/backend/ghidra.py:160-172`

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_decomp_objects.py](tests/test_decomp_objects.py)
- [tests/test_filesystem_objects.py](tests/test_filesystem_objects.py)

</details>



The testing and CI/CD subsystem of Pyrrha ensures correctness across multiple disassembler backends (IDA and Ghidra), tracks code coverage, and automates container image building and releasing. The test suite combines unit tests for data models and mappers with functional CLI tests using both `CliRunner` and isolated subprocesses.

For details on test suite organization, see [Test Suite Structure](#5.1).
For details on test binaries and firmware samples, see [Test Firmware Fixtures](#5.2).
For details on CI pipelines and Docker configurations, see [CI Pipelines and Container Images](#5.3).
For details on packaging and documentation, see [Packaging, Docs Site and Contributing](#5.4).

## Test Suite Layout and Execution

The test suite resides in the `tests/` directory and is driven by `pytest`. Custom command-line options such as `--backend` are registered in `tests/conftest.py` [tests/conftest.py:28-36]() to select between `Backend.IDA` and `Backend.GHIDRA`. Artifact collection hooks are also defined to capture output databases and exports into a designated directory when `PYTEST_ARTIFACTS_DIR` is set [tests/conftest.py:38-75]().

Unit tests validate Pydantic data models such as `FileSystem`, `Binary`, `Symbol`, and `Symlink` [tests/test_filesystem_objects.py:16-165]() as well as decompilation export objects [tests/test_decomp_objects.py:16-107](). Functional CLI tests verify command usage and execution using `CliRunner` or `run_pyrrha_subprocess` [tests/test_cli.py:55-92](), which is required for Ghidra-backed tests to avoid JVM initialization conflicts within the coverage-instrumented pytest process.

Title: Test Suite Architecture and Fixtures
```mermaid
graph TD
    CP[ConftestSetup] -->|RegistersOption| BE[BackendParam]
    CP -->|CollectsArtifacts| AR[PYTEST_ARTIFACTS_DIR]
    
    TS[TestRunner] -->|InProcess| CR[CliRunner]
    TS -->|Subprocess| SP[run_pyrrha_subprocess]
    
    UT[UnitTests] -->|ValidatesModels| OB[FileSystem Binary Symbol Symlink]
    UT -->|ValidatesDecomp| DO[ExportedDecompilation ExportedFunction]
    
    subgraph "Code Entity Space"
        CP["tests/conftest.py"]
        CR["tests/test_cli.py:CliRunner"]
        SP["tests/test_cli.py:run_pyrrha_subprocess"]
        OB["tests/test_filesystem_objects.py"]
        DO["tests/test_decomp_objects.py"]
    end
```
Sources: `tests/conftest.py:28-76`, `tests/test_cli.py:55-92`, `tests/test_filesystem_objects.py:16-165`, `tests/test_decomp_objects.py:16-107`

## Test Firmware Fixtures

Test cases involving filesystem mapping, inter-image call graphs, and decompilation rely on a dedicated set of sample binaries, shared libraries, symlinks, and SONAME test cases located under the `tests/test_fw/` directory. These include C++ consumer binaries (`/bin/consumer`) and libraries (`/lib/libtest.1.0`) containing specific mangled symbols, tail-call thunks, templates, and static methods [tests/test_cli.py:134-177]().

For details on the firmware layout and sample cases, see [Test Firmware Fixtures](#5.2).

Sources: `tests/test_cli.py:134-177`

## CI Pipelines and Container Images

Pyrrha uses GitLab CI pipelines defined in `.gitlab-ci.yml` [.gitlab-ci.yml:1-6]() to build container images, execute test suites across multiple backends, and aggregate coverage reports. The pipeline stages include:
- `build`: Builds Docker images for IDA and Ghidra using Docker-in-Docker [.gitlab-ci.yml:20-134]().
- `test`: Runs data structure and CLI unit tests [.gitlab-ci.yml:137-198]().
- `test-backend`: Executes backend-specific mapper tests.
- `coverage`: Combines coverage data files from parallel jobs.
- `notify`: Finalizes pipeline reporting.

GitHub workflows complement this by handling release publication and documentation deployment.

Title: GitLab CI Pipeline Stages
```mermaid
graph TD
    BL[build_image] -->|BuildsBackendMatrix| T1[test_data_structures]
    T1 -->|Depends| T2[test_decomp_objects]
    T2 -->|Depends| T3[test_decomp]
    T1 -->|Depends| T4[test_cli]
    
    subgraph "CI Stage Space"
        BL[".gitlab-ci.yml:build_image"]
        T1[".gitlab-ci.yml:test_data_structures"]
        T2[".gitlab-ci.yml:test_decomp_objects"]
        T3[".gitlab-ci.yml:test_decomp"]
        T4[".gitlab-ci.yml:test_cli"]
    end
```
Sources: `.gitlab-ci.yml:1-198`

## Packaging, Docs Site and Contributing

Project packaging and dependency definitions are centered around `pyproject.toml`, which specifies metadata, build requirements, dependencies, and entrypoints. Additional distribution control is managed via `MANIFEST.in` and type-checking support via `py.typed`. The documentation site is configured through `zensical.toml` with sources in the `docs/` directory, supported by contributing guides such as `dev_mapper`.

For details on packaging, documentation, and contribution guidelines, see [Packaging, Docs Site and Contributing](#5.4).

Sources: `.gitlab-ci.yml:1-198`

---

# Page: Test Suite Structure

# Test Suite Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_decomp_mapper.py](tests/test_decomp_mapper.py)
- [tests/test_decomp_objects.py](tests/test_decomp_objects.py)
- [tests/test_filesystem_objects.py](tests/test_filesystem_objects.py)
- [tests/test_imports_mapper.py](tests/test_imports_mapper.py)
- [tests/test_intercg_bin_loader.py](tests/test_intercg_bin_loader.py)
- [tests/test_intercg_mapper.py](tests/test_intercg_mapper.py)
- [tests/test_main.py](tests/test_main.py)

</details>



### Purpose and Scope

The test suite of Pyrrha is designed to validate command-line parsing, backend-agnostic mapper logic, object serialization, and end-to-end integration across disassembler backends (`--backend` option for IDA and Ghidra). This page covers the architectural layout of the test suite (`tests/`), detailing pytest configuration fixtures, command-line interface (CLI) execution strategies via `CliRunner` and subprocesses, and isolated unit tests utilizing fake databases (`FakeDB`) and model fixtures.

Sources: `[tests/conftest.py:1-75]()`, `[tests/test_cli.py:1-185]()`, `[tests/test_main.py:1-197]()`

---

### Pytest Configuration and Global Fixtures

Global configuration and command-line option injection are handled in `tests/conftest.py`. Pytest registers a custom `--backend` command-line switch via `pytest_addoption`, restricting choices to `ida` and `ghidra` [tests/conftest.py:28-35]().

Additionally, artifact collection is automated via an auto-use fixture `_collect_export_artifacts`. When the environment variable `PYTEST_ARTIFACTS_DIR` is set and tests utilize the `export_res` fixture, generated databases, projects, and export reports are copied to the target artifacts directory [tests/conftest.py:38-75]().

```mermaid
graph TD
    PytestCLI["pytest --backend ida/ghidra"] --> PytestConfig["tests/conftest.py: pytest_addoption"]
    PytestConfig --> BackendOption["--backend choice restriction"]
    TestExecution["Test Execution"] --> ArtifactCheck["_collect_export_artifacts(request)"]
    ArtifactCheck --> EnvCheck{{"PYTEST_ARTIFACTS_DIR set?"}}
    EnvCheck -- Yes --> CopyArtifacts["shutil.copy2() to artifacts dir"]
    EnvCheck -- No --> SkipCollection["Skip Collection"]

    subcode["Code Entities"]
    subcode --> A["tests/conftest.py:pytest_addoption"]
    subcode --> B["tests/conftest.py:_collect_export_artifacts"]
```

Sources: `[tests/conftest.py:28-75]()`

---

### Command-Line Interface Testing

The test suite validates CLI wiring through two complementary approaches: in-process testing with Click's `CliRunner` for command-line options and usage messages, and isolated subprocess execution for backend commands that initialize a JVM (such as Ghidra via `pyghidra`/JPype).

#### In-Process vs Subprocess Execution
In-process execution via `CliRunner` is used in `tests/test_main.py` where heavy collaborators are monkeypatched with fakes (`FakeImportsMapper`, `FakeInterCGMapper`, `FakeDecompMapper`, and `FakeDB`) [tests/test_main.py:44-163](). Conversely, backend-dependent or end-to-end functional tests in `tests/test_cli.py` employ `run_pyrrha_subprocess` to spawn a fresh Python interpreter process (`sys.executable -m pyrrha_mapper`) [tests/test_cli.py:73-92](). This avoids JVM initialization conflicts when running pytest under code coverage instruments.

```mermaid
graph TD
    TestRunner["Test Suite Entry"] --> CLI["tests/test_cli.py / tests/test_main.py"]
    CLI --> ModeSelect{{"Test Type"}}
    ModeSelect -- "CLI Wiring / Unit" --> Runner["click.testing.CliRunner"]
    Runner --> MockPatch["tests/test_main.py: _patch_backends (FakeDB, FakeImportsMapper)"]
    ModeSelect -- "Backend / Functional" --> Subproc["run_pyrrha_subprocess()"]
    Subproc --> PythonProc["subprocess.run(sys.executable, -m, pyrrha_mapper)"]

    subcode["Code Entities"]
    subcode --> C["tests/test_cli.py:run_pyrrha_subprocess"]
    subcode --> D["tests/test_main.py:_patch_backends"]
    subcode --> E["tests/test_main.py:FakeImportsMapper"]
```

Sources: `[tests/test_cli.py:31-92]()`, `[tests/test_main.py:44-163]()`

---

### Mapper Unit Tests and Dry-Run/FakeDB Architecture

Mappers (`FileSystemImportsMapper`, `InterImageCGMapper`, and `DecompilMapper`) support a *dry-run* mode or can be hooked to a `FakeDB` implementation. This pattern allows unit tests to exercise complex graph resolution and symbol mapping logic without requiring an active IDA or Ghidra license.

* **Imports Mapper Tests**: `tests/test_imports_mapper.py` verifies class, method, field, and typedef recording alongside node type setup using `FakeDB` [tests/test_imports_mapper.py:44-115]().
* **Inter-Image Call Graph Mapper Tests**: `tests/test_intercg_mapper.py` tests call-graph construction, `_correct_map_result` validation, and binary argument generation [tests/test_intercg_mapper.py:38-166]().
* **Decompilation Mapper Tests**: `tests/test_decomp_mapper.py` exercises source indexing, `normalize_name` transformations, and location recording by bypassing backend initialization via `object.__new__(_FakeMapper)` [tests/test_decomp_mapper.py:40-152]().

```mermaid
graph TD
    MapperTest["Mapper Unit Test"] --> TargetMapper{{"Mapper Class"}}
    TargetMapper -- "FileSystemImportsMapper" --> ImpTest["tests/test_imports_mapper.py"]
    TargetMapper -- "InterImageCGMapper" --> InterTest["tests/test_intercg_mapper.py"]
    TargetMapper -- "DecompilMapper" --> DecompTest["tests/test_decomp_mapper.py"]

    ImpTest --> ModeCheck{{"Database Mode"}}
    InterTest --> ModeCheck
    DecompTest --> ModeCheck

    ModeCheck -- "Dry-Run (db=None)" --> SkipDB["Bypass DB Recording"]
    ModeCheck -- "FakeDB Mode" --> MockDB["Record Calls in FakeDB (record_function, record_ref_call)"]

    subcode["Code Entities"]
    subcode --> F["tests/test_imports_mapper.py:FakeDB"]
    subcode --> G["tests/test_intercg_mapper.py:InterImageCGMapper"]
    subcode --> H["tests/test_decomp_mapper.py:DecompilMapper"]
```

Sources: `[tests/test_imports_mapper.py:44-115]`, `[tests/test_intercg_mapper.py:38-166]`, `[tests/test_decomp_mapper.py:40-152]`

---

### Data Model and Pure Logic Tests

Unit tests dedicated to data models and parsing helpers ensure robust validation and serialization across Pydantic schemas:
* **Filesystem Objects**: `tests/test_filesystem_objects.py` tests `FileSystemComponent` ordering (`__lt__`, `__le__`), path name inference, and serialization via `SerializedFS` [tests/test_filesystem_objects.py:29-202]().
* **Decompilation Export Objects**: `tests/test_decomp_objects.py` validates `ExportedLocation`, `ExportedFunction`, and `ExportedDecompilation` round-trips and property delegations [tests/test_decomp_objects.py:115-190]().
* **Binary Loader Pure Logic**: `tests/test_intercg_bin_loader.py` tests helper functions such as `_count_leading_underscores`, `_SYNTHETIC_FUNC_NAME_RE` matching, and `BinaryParser._build_calls_list` without invoking disassemblers [tests/test_intercg_bin_loader.py:98-187]().

Sources: `[tests/test_filesystem_objects.py:29-202]()`, `[tests/test_decomp_objects.py:115-190]()`, `[tests/test_intercg_bin_loader.py:98-187]()`

---

# Page: Test Firmware Fixtures

# Test Firmware Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_fw/bin/consumer](tests/test_fw/bin/consumer)
- [tests/test_fw/bin/openssl](tests/test_fw/bin/openssl)
- [tests/test_fw/lib/libc.so.6](tests/test_fw/lib/libc.so.6)
- [tests/test_fw/lib/libcrypto.so.FOR_SONAME_TESTING](tests/test_fw/lib/libcrypto.so.FOR_SONAME_TESTING)
- [tests/test_fw/lib/libtest.1](tests/test_fw/lib/libtest.1)
- [tests/test_fw/lib/libtest.1.0](tests/test_fw/lib/libtest.1.0)

</details>



The `tests/test_fw` tree provides a controlled set of sample binaries, shared libraries, symlinks, and SONAME test cases. These fixtures are utilized across the test suite by filesystem import tests (`fs`), inter-image call graph tests (`fs-cg`), and decompilation mapper tests (`decomp`) to validate mapping logic, symbol resolution, and binary loading under deterministic conditions.

Sources: `[tests/test_fw/bin/consumer:1-2](), [tests/test_fw/lib/libtest.1.0:1-2]()`

## Fixture Directory Structure and Components

The test firmware directory contains structured subdirectories for binaries (`bin/`) and shared libraries (`lib/`), housing ELF binaries with distinct characteristics such as custom namespaces, template classes, tail-call thunks, and SONAME metadata.

```mermaid
graph TD
    subgraph "Directory Tree"
        TF["tests/test_fw"] --> BIN["bin/"]
        TF --> LIB["lib/"]
        BIN --> CONS["consumer"]
        BIN --> OSSL["openssl"]
        LIB --> LT10["libtest.1.0"]
        LIB --> LT1["libtest.1"]
        LIB --> LC6["libc.so.6"]
        LIB --> CRYS["libcrypto.so.FOR_SONAME_TESTING"]
    end
    
    subgraph "Code Entity Space"
        CONS -->|"Driven by"| FS_MAP["FileSystemImportsMapper"]
        LT10 -->|"Provides symbols"| SYM_RES["Symbol Resolution"]
        LT1 -->|"Tests symlinks"| SYM_LINK["Symlink Handling"]
        CRYS -->|"Tests SONAME"| SONAME_CHK["SONAME Extraction"]
    end

    style TF fill:none,stroke:#000,stroke-width:2px
    style BIN fill:none,stroke:#000,stroke-width:1px
    style LIB fill:none,stroke:#000,stroke-width:1px
    style CONS fill:none,stroke:#000,stroke-width:1px
    style OSSL fill:none,stroke:#000,stroke-width:1px
    style LT10 fill:none,stroke:#000,stroke-width:1px
    style LT1 fill:none,stroke:#000,stroke-width:1px
    style LC6 fill:none,stroke:#000,stroke-width:1px
    style CRYS fill:none,stroke:#000,stroke-width:1px
    style FS_MAP fill:none,stroke:#000,stroke-width:1px
    style SYM_RES fill:none,stroke:#000,stroke-width:1px
    style SYM_LINK fill:none,stroke:#000,stroke-width:1px
    style SONAME_CHK fill:none,stroke:#000,stroke-width:1px
```

Sources: `[tests/test_fw/bin/consumer:1-2](), [tests/test_fw/lib/libtest.1.0:1-2](), [tests/test_fw/lib/libtest.1:1-2](), [tests/test_fw/lib/libcrypto.so.FOR_SONAME_TESTING:1-2]()`

## Detailed Fixture Breakdown

### Sample Binaries (`bin/`)
- `consumer`: A minimal compiled ELF binary designed to import symbols from `libtest.1.0` and standard libraries. It exercises cross-binary references and method call resolution [tests/test_fw/bin/consumer:1-2]().
- `openssl`: A utility binary used to validate parser behavior on complex real-world ELF structures containing dynamic linking sections and interpreter paths like `/lib/ld-linux.so.3` [tests/test_fw/bin/openssl:1-2]().

### Shared Libraries and Test Cases (`lib/`)
- `libtest.1.0`: The primary test library containing a rich C++ symbol hierarchy, including mangled symbols for namespaces (`TestNs`), classes (`TestClass`), static methods, template methods (`TemplateClass`), free functions, reference parameters, and tail-call thunks (`_ZN6TestNs13TailCallThunkERN4Data4BlobE`) [tests/test_fw/lib/libtest.1.0:1-25]().
- `libtest.1`: A filesystem symbolic link pointing to `libtest.1.0`, used to test how `FileSystemImportsMapper` resolves symlinks and avoids duplicate binary indexing when traversing file systems [tests/test_fw/lib/libtest.1:1-2]().
- `libcrypto.so.FOR_SONAME_TESTING`: A specialized library fixture containing internal SONAME attributes used to verify that mappers correctly extract and honor embedded shared object names during dependency resolution [tests/test_fw/lib/libcrypto.so.FOR_SONAME_TESTING:1-2]().
- `libc.so.6`: A standard system C library fixture providing baseline imported symbols (standard IO, memory management) for basic execution and import tracking tests [tests/test_fw/lib/libc.so.6:1-5]().

Sources: `[tests/test_fw/bin/consumer:1-2](), [tests/test_fw/bin/openssl:1-2](), [tests/test_fw/lib/libtest.1.0:1-25](), [tests/test_fw/lib/libtest.1:1-2](), [tests/test_fw/lib/libcrypto.so.FOR_SONAME_TESTING:1-2](), [tests/test_fw/lib/libc.so.6:1-5]()`

## Mapper Integration and Execution Flow

The test fixtures are loaded by pytest test configuration fixtures and passed into the mapper subsystems (`fs`, `fs-cg`, `decomp`). The diagram below illustrates how each fixture category maps to specific testing pipelines and verification targets in the codebase.

```mermaid
graph TD
    subgraph "Test Fixtures Input"
        T_CONS["tests/test_fw/bin/consumer"]
        T_LT["tests/test_fw/lib/libtest.1.0"]
        T_LNK["tests/test_fw/lib/libtest.1"]
        T_SON["tests/test_fw/lib/libcrypto.so.FOR_SONAME_TESTING"]
    end

    subgraph "Mapper Subsystem Processing"
        T_CONS -->|"Drives"| FS_M["FileSystemImportsMapper"]
        T_LT -->|"Drives"| CG_M["InterImageCGMapper"]
        T_LNK -->|"Drives"| RESOLVE["Symlink Resolution Logic"]
        T_SON -->|"Drives"| SONAME_H["SONAME Handler"]
    end

    subgraph "Backend & Output Verification"
        FS_M -->|Produces| N_DB["Numbat Database"]
        CG_M -->|Produces| N_DB
        RESOLVE -->|Drives| LIEF_L["intercg_bin_loader / LIEF"]
        SONAME_H -->|Validates| BACKEND["IDA / Ghidra Backend Layer"]
    end

    style T_CONS fill:none,stroke:#000,stroke-width:1px
    style T_LT fill:none,stroke:#000,stroke-width:1px
    style T_LNK fill:none,stroke:#000,stroke-width:1px
    style T_SON fill:none,stroke:#000,stroke-width:1px
    style FS_M fill:none,stroke:#000,stroke-width:1px
    style CG_M fill:none,stroke:#000,stroke-width:1px
    style RESOLVE fill:none,stroke:#000,stroke-width:1px
    style SONAME_H fill:none,stroke:#000,stroke-width:1px
    style N_DB fill:none,stroke:#000,stroke-width:1px
    style LIEF_L fill:none,stroke:#000,stroke-width:1px
    style BACKEND fill:none,stroke:#000,stroke-width:1px
```

Sources: `[tests/test_fw/bin/consumer:1-2](), [tests/test_fw/lib/libtest.1.0:1-2](), [tests/test_fw/lib/libtest.1:1-2](), [tests/test_fw/lib/libcrypto.so.FOR_SONAME_TESTING:1-2]()`

---

# Page: CI Pipelines and Container Images

# CI Pipelines and Container Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc dev.yml](.github/workflows/doc dev.yml)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [ci/ghidra/Dockerfile](ci/ghidra/Dockerfile)
- [ci/ghidra/build.sh](ci/ghidra/build.sh)
- [ci/ida/.dockerignore](ci/ida/.dockerignore)
- [ci/ida/Dockerfile](ci/ida/Dockerfile)
- [ci/ida/Dockerfile.final](ci/ida/Dockerfile.final)
- [ci/ida/build.sh](ci/ida/build.sh)
- [ci/pyrrha/Dockerfile](ci/pyrrha/Dockerfile)
- [docs/changelog.md](docs/changelog.md)
- [docs/contributing/dev_mapper.md](docs/contributing/dev_mapper.md)

</details>



## Purpose and Scope

This page documents the continuous integration (CI) pipelines, container image architectures, build scripts, and release automation workflows for Pyrrha. It covers the GitLab CI multi-stage pipeline (`build`, `test`, `test-backend`, `coverage`, `notify`), the container image matrix for IDA and Ghidra backends, the multi-stage Docker build files (`ci/`), and the GitHub Actions workflows for Python wheel releases and documentation publishing.

Sources: [.gitlab-ci.yml:1-6](), [.github/workflows/release.yml:1-10](), [.github/workflows/doc.yml:1-10]()

---

## GitLab CI/CD Pipeline Architecture

The GitLab CI pipeline defined in `.gitlab-ci.yml` orchestrates building container images and running test suites across multiple disassembler backend versions. The pipeline executes across five distinct stages: `build`, `test`, `test-backend`, `coverage`, and `notify` [.gitlab-ci.yml:1-6].

Trigger paths are constrained by an anchored `.source_paths` list that tracks modifications under `tests/**/*`, `src/**/*`, `pyproject.toml`, `.gitlab-ci.yml`, and `ci/ghidra/*` [.gitlab-ci.yml:8-16].

### Build Stage and Backend Matrix

The `build_image` job runs on a Docker-in-Docker (`dind`) runner (`docker:29-dind`) and uses a parallel matrix configuration to build distinct images for IDA and Ghidra backends [.gitlab-ci.yml:20-47]:
- **IDA Matrix**: Versions `91` and `93` (with latest pointing to `93`) [.gitlab-ci.yml:35-37].
- **Ghidra Matrix**: Versions `12.0.4` and `12.1` with associated SHA-256 checksums, release dates, and download parameters [.gitlab-ci.yml:38-47].

The script resolves the Pyrrha version (`PYRRHA_VERSION`) from tags or branch references (`main`, `dev`) [.gitlab-ci.yml:72-86], invokes the Ghidra build script if needed [ci/ghidra/build.sh:1-191](), builds the base disassembler image, and layers Pyrrha on top using `ci/pyrrha/Dockerfile` [.gitlab-ci.yml:89-106].

### Test and Coverage Stages

The `test` stage executes unit tests for data structures (`test_data_structures`, `test_decomp_objects`), mappers (`test_decomp`), and the CLI (`test_cli`) using a standard Python image (`python:3.13`) [.gitlab-ci.yml:17-198]. Each job runs `pytest` under `coverage run`, combines suffixed data files, generates a Cobertura XML report, and saves a per-job `.coverage.*` artifact [.gitlab-ci.yml:137-174].

```mermaid
graph TD
    subgraph "Build Stage"
        A["build_image<br/>(.gitlab-ci.yml:20)"] -->|Produces Matrix Images| B["pyrrha-ida & pyrrha-ghidra<br/>(.gitlab-ci.yml:49)"]
    end
    subgraph "Test Stage"
        C["test_data_structures<br/>(.gitlab-ci.yml:137)"] --> D["test_decomp_objects<br/>(.gitlab-ci.yml:175)"]
        D --> E["test_decomp<br/>(.gitlab-ci.yml:183)"]
        C --> F["test_cli<br/>(.gitlab-ci.yml:191)"]
    end
    subgraph "Coverage & Artifacts"
        E --> G["coverage combine<br/>(.gitlab-ci.yml:153)"]
        F --> G
        G --> H["CoBURNETA Report<br/>(.gitlab-ci.yml:171)"]
    end

    B -.->|Backend Dependency| C
```
*Figure 1: GitLab CI Stage Flow and Coverage Aggregation Architecture.*

Sources: [.gitlab-ci.yml:1-198]()

---

## Container Image Construction and Build Scripts

Pyrrha relies on modular Dockerfiles located in the `ci/` directory to manage heavy disassembler dependencies (IDA Pro and Ghidra) independently from the lightweight Pyrrha application layer.

### Ghidra Image Pipeline (`ci/ghidra/`)

The Ghidra container is built using `ci/ghidra/Dockerfile` and driven by `ci/ghidra/build.sh` [ci/ghidra/Dockerfile:1-131](), [ci/ghidra/build.sh:1-191]().
- **Download Stage**: A temporary Debian Bookworm image (`ghidra-download`) fetches the official release zip from GitHub, verifies its SHA-256 hash, extracts it into `/opt/`, and strips unnecessary documentation, batch files, and Eclipse extensions to minimize footprint [ci/ghidra/Dockerfile:20-45].
- **Runtime Stage**: Based on `eclipse-temurin:21-jdk-noble` (providing JDK 21 required by Ghidra 12+), it creates a non-root `user` (UID 1001) [ci/ghidra/Dockerfile:62-76].
- **JDK Path Resolution Fix**: To avoid JPype resolution failures with Temurin's default `JAVA_HOME`, standard Ubuntu `openjdk-21-jdk` is installed, `JAVA_HOME` is redirected to `/usr/lib/jvm/java-21-openjdk-amd64`, and `JAVA_HOME_OVERRIDE` is injected into `${GHIDRA_INSTALL_DIR}/support/launch.properties` [ci/ghidra/Dockerfile:82-113].

### IDA Image Pipeline (`ci/ida/`)

The IDA container build (`ci/ida/Dockerfile`, `ci/ida/Dockerfile.final`, and `ci/ida/build.sh`) follows a two-phase procedure to handle interactive EULA acceptance and license management [ci/ida/build.sh:1-291](), [ci/ida/Dockerfile:1-158](), [ci/ida/Dockerfile.final:1-33]().
- **Phase 1 (Setup Image)**: Installs build-time Qt and python dependencies on `debian:testing-slim`, runs the unattended or interactive `.run` installer into `${IDA_INSTALL_DIR}`, and extracts the generated `ida.reg` license/registration file [ci/ida/Dockerfile:44-94].
- **Phase 2 (Final Image)**: `Dockerfile.final` extends the setup image and copies `ida.reg` into `/home/user/.idapro/ida.reg` [ci/ida/Dockerfile.final:21-33].
- **Runtime Integration**: Exports `IDADIR`, `HEXRAYS_LICENSE` pointing to `/run/secrets/ida_license`, and registers the virtual environment's Python interpreter via `idapyswitch` [ci/ida/Dockerfile:106-156].

### Pyrrha Application Layer (`ci/pyrrha/`)

`ci/pyrrha/Dockerfile` layers the Pyrrha source tree on top of a pre-built disassembler base image (`${DISASS_IMAGE}:${DISASS_IMAGE_VERSION}`) [ci/pyrrha/Dockerfile:35-40]. It copies `src`, `pyproject.toml`, and `README.md`, then performs a force-reinstall of the package into the virtual environment [ci/pyrrha/Dockerfile:52-61].

```mermaid
graph TD
    subgraph "Ghidra Build Pipeline"
        A1["ghidra-download stage<br/>(ci/ghidra/Dockerfile:20)"] -->|Extract & Strip| B1["eclipse-temurin base<br/>(ci/ghidra/Dockerfile:62)"]
        B1 -->|Inject JAVA_HOME_OVERRIDE| C1["pyrrha-ghidra Image<br/>(ci/ghidra/build.sh:172)"]
    end
    subgraph "IDA Build Pipeline"
        A2["ida-install stage<br/>(ci/ida/Dockerfile:44)"] -->|Unattended .run Install| B2["debian:testing-slim runtime<br/>(ci/ida/Dockerfile:100)"]
        B2 -->|idapyswitch linkage| C2["pyrrha-ida-setup Image<br/>(ci/ida/build.sh:173)"]
        C2 -->|Inject ida.reg via Dockerfile.final| D2["pyrrha-ida Final Image<br/>(ci/ida/Dockerfile.final:24)"]
    end
    subgraph "Application Layer"
        C1 --> E["ci/pyrrha/Dockerfile<br/>(ci/pyrrha/Dockerfile:40)"]
        D2 --> E
        E -->|pip install --force-reinstall| F["pyrrha Runtime Container<br/>(ci/pyrrha/Dockerfile:60)"]
    end
```
*Figure 2: Multi-Stage Container Image Construction Architecture.*

Sources: [ci/ghidra/Dockerfile:1-131](), [ci/ghidra/build.sh:1-191](), [ci/ida/Dockerfile:1-158](), [ci/ida/Dockerfile.final:1-33](), [ci/pyrrha/Dockerfile:1-65]()

---

## GitHub Workflows for Release and Documentation

GitHub Actions handles external distribution and documentation publishing via workflows in `.github/workflows/`.

### Release Workflow (`release.yml`)

Triggered on published GitHub releases, `.github/workflows/release.yml` executes two sequential jobs [.github/workflows/release.yml:1-6]:
1. **`build_wheel_and_sdist`**: Runs across a Python version matrix (`3.11`, `3.12`, `3.13`, `3.14`), checks out code, installs `build`, and generates source distributions and wheels into `dist/` [.github/workflows/release.yml:8-30].
2. **`upload_pypi`**: Downloads built artifacts, publishes them to PyPI using `pypa/gh-action-pypi-publish`, and attaches the packages to the GitHub release via `softprops/action-gh-release` [.github/workflows/release.yml:31-49].

### Documentation Workflows (`doc.yml` and `doc dev.yml`)

Documentation deployment is managed via MkDocs and `mike`:
- **`doc.yml`**: Triggers on published releases, installs `.[doc]` and `mike`, configures git credentials, and deploys versioned documentation (`mike deploy --push --update-aliases`) [.github/workflows/doc.yml:1-26].
- **`doc dev.yml`**: Triggers on pushes to the `dev` branch or manual workflow dispatches, deploying updates to the `dev` documentation alias [.github/workflows/doc dev.yml:1-28].

Sources: [.github/workflows/release.yml:1-49](), [.github/workflows/doc.yml:1-25](), [.github/workflows/doc dev.yml:1-28]()

---

# Page: Packaging, Docs Site and Contributing

# Packaging, Geospatial/Docs Site and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc dev.yml](.github/workflows/doc dev.yml)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [docs/changelog.md](docs/changelog.md)
- [docs/contributing/dev_mapper.md](docs/contributing/dev_mapper.md)
- [docs/img/heimdallr.svg](docs/img/heimdallr.svg)
- [pyproject.toml](pyproject.toml)
- [src/pyrrha_mapper/__main__.py](src/pyrrha_mapper/__main__.py)
- [src/pyrrha_mapper/py.typed](src/pyrrha_mapper/py.typed)
- [zensical.toml](zensical.toml)

</details>



## Purpose and Scope

This page provides full technical documentation for the packaging layout, project dependencies, type-checking markers, documentation site configuration, contributor workflows, and licensing model for the `pyrrha-mapper` codebase. It details how `pyproject.toml` handles dynamic versioning and dependencies, how `zensical.toml` structures the Zensical documentation site, and how developers implement and integrate new mappers into the Click-based CLI framework.

---

## 1. Project Metadata and Dependencies

The project is packaged and distributed using standard Python build systems configured via `pyproject.toml` [pyproject.toml:1-113](). The build system relies on `setuptools` [pyproject.toml:17-18] to build wheels and source distributions, reading version metadata dynamically from `pyrrha_mapper.__version__` [pyproject.toml:52,70].

### Core Metadata and Classifiers

The `[project]` table defines `pyrrha-mapper` as a firmware analysis mapper collection targeting Python `>=3.11` on Linux and Windows platforms [pyproject.toml:20-40] under the Apache License 2.0 [pyproject.toml:29].

```toml
[project]
name = 'pyrrha-mapper'
requires-python = ">=3.11"
license = { text = "Apache License 2.0" }
dependencies = [
    'click>=8.2.0',
    'coloredlogs',
    'lief>=0.17.0',
    'numbat>=0.2.6',
    'pydantic',
    'rich-click',
    'rich',
    "ida_domain",
    "pyghidra",
]
```
*Sources: [pyproject.toml:20-51]()*

### CLI Entrypoints and Optional Dependencies

The package exposes a single command-line interface executable via the `[project.scripts]` table [pyproject.toml:60-62] and defines several optional dependency groups for development, documentation, linting, and type checking [pyproject.toml:63-68]:

* **`doc`**: `black`, `pymdown-extensions`, `zensical` [pyproject.toml:64]
* **`linting`**: `ruff` [pyproject.toml:65]
* **`test`**: `pytest`, `pytest-cov` [pyproject.toml:66]
* **`typechecking`**: `mypy` [pyproject.toml:67]

```mermaid
graph TD
    subgraph "PyprojectPackageSpace"
        pyproject["pyproject.toml"] --> BuildSys["[build-system] setuptools"]
        pyproject --> ProjMeta["[project] name=pyrrha-pyrrha-mapper"]
        ProjMeta --> CoreDeps["Core Dependencies (click, numbat, lief, pydantic)"]
        ProjMeta --> BackendDeps["Backend Dependencies (ida_domain, pyghidra)"]
        ProjMeta --> EntryPoint["[project.scripts] pyrrha = pyrrha_mapper.__main__:pyrrha"]
        ProjMeta --> OptDeps["[project.optional-dependencies] doc, linting, test, typechecking"]
    end
```
*Sources: [pyproject.toml:17-68]()*

Sources: [pyproject.toml:1-113]()

---

## 2. Package Manifest and Type Annotations

### Manifest Configuration (`MANIFEST.in`)

To ensure static assets required by the documentation or packaging bundles are included in source distributions (`sdist`), `MANIFEST.in` explicitly declares non-Python assets:

```text
recursive-include docs *.png
```
*Sources: [MANIFEST.in:1-1]*

### Type Hinting Support (`py.typed`)

The package includes an empty `py.typed` marker file located at the root of the source distribution package. This complies with PEP 561, signaling to type checkers such as `mypy` that `pyrrha_mapper` contains explicit type annotations and should be checked for type safety when imported by downstream consumers.

```text
(Empty file indicating PEP 561 compliance)
```
*Sources: [src/pyrrha_mapper/py.typed:1-1]*

Sources: [MANIFEST.in:1-1](), [src/pyrrha_mapper/py.typed:1-1]()

---

## 3. Documentation Site Configuration (`zensical.toml`)

Pyrrha uses **Zensical** (a modern documentation site generator) configured via `zensical.toml` [zensical.toml:1-124]. The configuration governs site metadata, navigation structure, theme palettes, and Markdown extensions.

### Navigation Hierarchy

The site navigation is defined in the `nav` array [zensical.toml:12-26]:
* **Home**: `index.md` [zensical.toml:13]
* **Installation**: `installation.md` [zensical.toml:14]
* **Mappers**: Overview (`mappers/index.md`), Filesystem Overview (`mappers/fs.md`), Filesystem CallGraph (`mappers/fs-cg.md`), and Decompilation Graph (`mappers/exe-decomp.md`) [zensical.toml:15-20]
* **Contributing**: Mapper Development (`contributing/dev_mapper.md`) [zensical.toml:21-23]
* **Changelog**: `changelog.md` [zensical.toml:24]
* **License**: `license.md` [zensical.toml:25]

```mermaid
graph TD
    subgraph "ZensicalDocsConfig"
        zensicalConfig["zensical.toml"] --> NavSection["nav table"]
        NavSection --> Home["Home: index.md"]
        NavSection --> Install["Installation: installation.md"]
        NavSection --> Mappers["Mappers Subtree"]
        Mappers --> MappersIndex["mappers/index.md"]
        Mappers --> MapperFS["mappers/fs.md"]
        Mappers --> MapperFSCG["mappers/fs-cg.md"]
        Mappers --> MapperDecomp["mappers/exe-decomp.md"]
        NavSection --> Contributing["Contributing Subtree"]
        Contributing --> DevMapper["contributing/dev_mapper.md"]
        NavSection --> Changelog["changelog.md"]
        NavSection --> License["license.md"]
    end
```
*Sources: [zensical.toml:12-26]()*

### Theme and Markdown Extensions

The site uses a responsive color palette that automatically toggles between light (`default` scheme, `red` primary/accent) and dark (`slate` scheme, `red` primary/accent) modes based on user system preferences [zensical.toml:29-48]. 

Extended syntax features are enabled through `pymdownx` extensions, including superfences with custom Mermaid block formatting, tabbed content, and snippet inclusion pointing to repository root documents (`README.md`, `LICENSE`, `CHANGELOG.md`) [zensical.toml:72-110].

Sources: [zensical.toml:1-124]()

---

## 4. Contributing Guide: Developing Mappers (`dev_mapper.md`)

The contribution guide (`docs/contributing/dev_mapper.md`) outlines the precise workflow required to implement a custom mapper, integrate it with the Click CLI, and document it within the documentation site [docs/contributing/dev_mapper.md:1-117].

### Mapper Implementation Pipeline

1. **Mapper Logic Development**: Write the core mapping logic using `numbat` to interact with Sourcetrail database structures [docs/contributing/dev_mapper.md:4].
2. **Dependencies**: Register any required packages in `pyproject.toml` [docs/contributing/dev_mapper.md:6].
3. **CLI Integration**: Register a new subcommand inside `src/pyrrha_mapper/__main__.py` using the `MapperCommand` class [docs/contributing/dev_mapper.md:8-22].

```mermaid
graph TD
    subgraph "ContributorWorkflowSpace"
        Dev["1. Implement Mapper Logic"] --> Dep["2. Update pyproject.toml Dependencies"]
        Dep --> CLI["3. Register Subcommand in src/pyrrha_mapper/__main__.py"]
        CLI --> ClickDec["Apply @pyrrha.command(cls=MapperCommand)"]
        ClickDec --> SetupFunc["Call setup_logs(debug) and setup_db(db)"]
        SetupFunc --> DocUpdate["4. Add Markdown docs under docs/mappers/ and update zensical.toml"]
    end
```
*Sources: [docs/contributing/dev_mapper.md:1-116]()*

### CLI Subcommand Boilerplate

A new mapper subcommand utilizes `MapperCommand` to automatically inject standard options such as `--db`, `--debug`, and version flags [docs/contributing/dev_mapper.md:15-22].

```python
@pyrrha.command(
    'my_mapper',
    cls=MapperCommand,
    short_help='A quick help.',
    help='A longer help display for this command.'
)
@click.option('-o', '--myoption', help='An help message', is_flag=True, default=False)
@click.option('-j', '--jobs', help='Number of parallel jobs.', type=click.IntRange(1, multiprocessing.cpu_count(), clamp=True), default=1)
@click.argument('target_directory', type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path))
def my_mapper(debug: bool, db: Path, myoption, jobs, target_directory):
    setup_logs(debug)
    db_instance = setup_db(db)
    # Perform mapping work...
    db_instance.close()
```
*Sources: [docs/contributing/dev_mapper.md:61-90]()*

Sources: [docs/contributing/dev_mapper.md:1-116]()

---

## 5. Licensing and Legal

The project is licensed under the **Apache License, Version 2.0** [LICENSE:1-2]. The full legal terms governing copyright grants, patent grants, redistribution, and limitation of liability are included in the repository root `LICENSE` file and surfaced in the documentation site via `zensical.toml` [zensical.toml:25].

Sources: [LICENSE:1-125]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/pyrrha_mapper/__init__.py](src/pyrrha_mapper/__init__.py)
- [src/pyrrha_mapper/backend/__init__.py](src/pyrrha_mapper/backend/__init__.py)
- [src/pyrrha_mapper/backend/base.py](src/pyrrha_mapper/backend/base.py)
- [src/pyrrha_mapper/backend/ida.py](src/pyrrha_mapper/backend/ida.py)
- [src/pyrrha_mapper/exceptions.py](src/pyrrha_mapper/exceptions.py)
- [src/pyrrha_mapper/mappers/decomp_mapper.py](src/pyrrha_mapper/mappers/decomp_mapper.py)
- [src/pyrrha_mapper/mappers/imports_mapper.py](src/pyrrha_mapper/mappers/imports_mapper.py)
- [src/pyrrha_mapper/mappers/intercg_bin_loader.py](src/pyrrha_mapper/mappers/intercg_bin_loader.py)
- [src/pyrrha_mapper/types.py](src/pyrrha_mapper/types.py)

</details>



## Purpose and Scope
This page defines Pyrrha-specific terminology, architectural abstractions, and domain jargon used across the codebase and documentation. Each entry links directly to its implementation or defining modules, bridging natural language concepts to concrete code entities.

---

## 1. Core Architecture and Subsystem Terms

### Mapper
A high-level pipeline controller responsible for discovering artifacts, analyzing them (via LIEF or disassemblers), resolving cross-references, and recording entities into a Numbat database or an in-memory data model.
- **Code Pointers:** `FileSystemImportsMapper` [src/pyrrha_mapper/mappers/imports_mapper.py:63-77](), `DecompilMapper` [src/pyrrha_mapper/mappers/decomp_mapper.py:109-119]().

### Backend
An abstraction layer that decouples mappers from specific disassembler implementations (such as IDA Pro or Ghidra). It provides a unified contract (`func_addrs`, `func_type`, `func_decompiled`, etc.) for querying functions, call graphs, and imports.
- **Code Pointers:** `Backend` base interface [src/pyrrha_mapper/backend/base.py:25-36](), `IDA` [src/pyrrha_mapper/backend/ida.py:28-48](), `Ghidra`.

### Dry-Run Mode
An execution mode triggered when no Numbat database (`.srctrldb`) is supplied. In this mode, mappers build internal Pydantic models (`FileSystem`, `Binary`) without writing to disk or database targets.
- **Code Pointers:** `FileSystemImportsMapper.dry_run_mode` [src/pyrrha_mapper/mappers/imports_mapper.py:110-123]().

### Numbat / Sourcetrail DB (`.srctrldb` / `.srctrlprj`)
The graph database backend used to store code navigation entities (classes, methods, files, global variables) and references (calls, imports, inheritances) for visualization in NumbatUI.
- **Code Pointers:** `SourcetrailDB` integration across `FileSystemImportsMapper` [src/pyrrha_mapper/mappers/imports_mapper.py:89-95]() and `DecompilMapper` [src/pyrrha_mapper/mappers/decomp_mapper.py:112-124]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    A["Mapper"]
    B["Backend"]
    C["Dry-Run Mode"]
    D["Numbat DB"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    E["FileSystemImportsMapper [src/pyrrha_mapper/mappers/imports_mapper.py:63-77]"]
    F["Backend [src/pyrrha_mapper/backend/base.py:25-36]"]
    G["_dry_run property [src/pyrrha_mapper/mappers/imports_mapper.py:110-123]"]
    H["SourcetrailDB [src/pyrrha_mapper/mappers/decomp_mapper.py:25-25]"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```

*Sources:* `src/pyrrha_mapper/mappers/imports_mapper.py:63-123`, `src/pyrrha_mapper/backend/base.py:25-36`, `src/pyrrha_mapper/mappers/decomp_mapper.py:25-124`.

---

## 2. Binary Analysis and Address Jargon

### Parser Space
The native address space used by the underlying disassembly engine (IDA Pro, Ghidra), which may differ from file offsets or LIEF virtual addresses (e.g., relative vs. absolute virtual addresses).
- **Code Pointers:** `FuncData` docstring [src/pyrrha_mapper/mappers/decomp_mapper.py:51-56]() and [src/pyrrha_mapper/mappers/intercg_bin_loader.py:31-36](), `BinaryParser` [src/pyrrha_mapper/mappers/intercg_bin_loader.py:93-110]().

### ET_REL
An ELF relocatable object file type (`ET_REL`) where addresses are section-relative rather than linked virtual addresses. LIEF export addresses require specialized handling during inter-image call graph parsing.
- **Code Pointers:** `BinaryParser` initialization checks [src/pyrrha_mapper/mappers/intercg_bin_loader.py:122-127]().

### Thunk / PLT Stub
A small, generated code stub (such as a Procedure Linkage Table entry) that performs an indirect jump to an external or internal target function. Thunks carry no independent source code and are typically collapsed or bypassed so callers point directly to the resolved target.
- **Code Pointers:** `forwarded_target_addr` [src/pyrrha_mapper/mappers/decomp_mapper.py:136-164](), `func_thunk_target` [src/pyrrha_mapper/backend/base.py:73-93]().

### SONAME
Shared Object Name (`DT_SONAME` dynamic tag in ELF binaries). Pyrrha indexes binaries by their `DT_SONAME` to ensure that cross-binary import resolution succeeds even when filesystem symlinks are absent or broken.
- **Code Pointers:** CHANGELOG v2.0.0 features [CHANGELOG.md:49-49]().

### Synthetic Name
Automated, tool-generated fallback names assigned by disassemblers when no symbol is present (e.g., `FUN_<HEX>`, `sub_<HEX>`, `_INIT_<N>`, `_FINI_<N>`). These are matched by regular expressions to prevent misinterpreting trampoline destinations.
- **Code Pointers:** `_SYNTHETIC_FUNC_NAME_RE` [src/pyrrha_mapper/mappers/intercg_bin_loader.py:88-90]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    A["Parser Space Address"]
    B["Relocatable File (ET_REL)"]
    C["Thunk / PLT Stub"]
    D["SONAME"]
    E["Synthetic Name"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    F["FuncData [src/pyrrha_mapper/mappers/decomp_mapper.py:51-56]"]
    G["_is_relocatable [src/pyrrha_mapper/mappers/intercg_bin_loader.py:103-105]"]
    H["forwarded_target_addr [src/pyrrha_mapper/mappers/decomp_mapper.py:136-164]"]
    I["DT_SONAME index [CHANGELOG.md:49-49]"]
    J["_SYNTHETIC_FUNC_NAME_RE [src/pyrrha_mapper/mappers/intercg_bin_loader.py:88-90]"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```

*Sources:* `src/pyrrha_mapper/mappers/decomp_mapper.py:51-164`, `src/pyrrha_mapper/mappers/intercg_bin_loader.py:31-105`, `CHANGELOG.md:49-49`.

---

## 3. Data Models and Type Enumerations

### FuncType
An enumeration categorizing functions into distinct operational types: `IMPORTED`, `LIBRARY`, `NORMAL`, and `THUNK`. This governs whether a function is decompiled or bypassed.
- **Code Pointers:** `FuncType` [src/pyrrha_mapper/types.py:39-45]().

### ResolveDuplicateOption
An enumeration defining the conflict-resolution strategy when symbol or library import collisions occur across the filesystem. Supports `IGNORE`, `ARBITRARY`, and `INTERACTIVE` modes.
- **Code Pointers:** `ResolveDuplicateOption` [src/pyrrha_mapper/types.py:31-37]().

### FileSystem / Binary / Symbol / Symlink
Core Pydantic data models representing structural filesystem elements and binary metadata parsed during the mapping phase.
- **Code Pointers:** `objects.py` exports [src/pyrrha_mapper/__init__.py:19-23](), `FileSystemImportsMapper` [src/pyrrha_mapper/mappers/imports_mapper.py:86-86]().

### ExportedDecompilation
A Pydantic serialization model for dumping and loading decompilation outputs and function call graphs as JSON artifacts.
- **Code Pointers:** `ExportedDecompilation` [src/pyrrha_mapper/mappers/decomp_objects.py] (referenced in CHANGELOG.md [CHANGELOG.md:51-51]()).

*Sources:* `src/pyrrha_mapper/types.py:31-45`, `src/pyrrha_mapper/__init__.py:19-23`, `CHANGELOG.md:51-51`.

---

## 4. Resolution and Filtering Controls

### IGNORE_LIST
A predefined set of boilerplate, compiler-generated, or runtime-support function names (such as initialization stubs or standard runtime hooks) that are filtered out during inter-image call graph resolution to reduce graph noise.
- **Code Pointers:** Inter-image call graph ignore list filtering logic.

### Unindexed Symbol
A symbol that is not recorded as a primary indexed definition in the main code navigation hierarchy, but is instead placed in a specialized category (such as the `Imports` category) so incoming cross-binary calls remain valid and visible in NumbatUI.
- **Code Pointers:** `record_function` import handling [src/pyrrha_mapper/mappers/decomp_mapper.py:168-173]().

*Sources:* `src/pyrrha_mapper/mappers/decomp_mapper.py:168-173`.