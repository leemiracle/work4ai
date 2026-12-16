# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.legacy_setup.py](.legacy_setup.py)
- [README.md](README.md)
- [dev_coverage.sh](dev_coverage.sh)
- [pyproject.toml](pyproject.toml)
- [src/ktool/__init__.py](src/ktool/__init__.py)

</details>



`ktool` (published on PyPI as `k2l`) [pyproject.toml:2-3](), [README.md:33]() is a pure-Python static Mach-O and Objective-C reverse engineering toolkit [README.md:7] [pyproject.toml:4](). Designed for maximum platform independence [README.md:86-87], it operates entirely in Python 3 without requiring native compilation tooling, ensuring compatibility across Windows, macOS, Linux, iOS (via iSH/SSH), Android (Termux), WebAssembly, and Brython environments [README.md:89-96].

The library and companion command-line interface provide robust capabilities for parsing, analyzing, modifying, and reconstructing binary files, including Mach-O fat/thin headers, Objective-C runtime metadata [README.md:7], Swift metadata [pyproject.toml:12], code signatures [README.md:57], and kernel caches [README.md:58].

## High-Level Architecture

The toolkit is divided into four core namespace packages under the `src/` directory [pyproject.toml:9-14]:
- **`ktool`**: Houses public APIs, script runners, header generators, and runtime metadata analyzers (`objc.py`, `swift.py`, `headers.py`) [src/ktool/__init__.py:1-20] [pyproject.toml:10].
- **`ktool_macho`**: Manages low-level Mach-O file primitives, loading pipelines, segments, sections, and structural mutations [pyproject.toml:11].
- **`ktool_swift`**: Provides Swift metadata parsers and demangling engines [pyproject.toml:12].
- **`lib0cyn`**: Supplies shared utilities, metaprogramming struct definitions, and logging frameworks [pyproject.toml:13] [src/ktool/__init__.py:19].

### System Architecture to Code Entity Mapping

The following diagram illustrates the relationship between high-level reverse engineering operations and their corresponding Python modules and classes within the codebase:

```mermaid
graph TD
    CLI["CommandLineInterface"] --> Script["ktool.ktool_script:main"]
    Script --> API["ktool.ktool (load_image, load_objc_metadata)"]
    API --> MachO["ktool_macho (MachOFile, Slice, MachOImageLoader)"]
    API --> ObjC["ktool.objc (ObjCImage)"]
    API --> Swift["ktool_swift (SwiftImage)"]
    MachO --> Structs["lib0cyn.structs"]
    ObjC --> Structs
```
Sources: [pyproject.toml:9-14](), [src/ktool/__init__.py:1-19](), [README.md:46-78]()

---

## Getting Started & Installation

For detailed instructions on installing `k2l` via `pip` or Poetry, development setup scripts (`dev_install.sh`), package layout, console entrypoints (`ktool`), and version flags (`-V`), refer to the child page:
- **[Getting Started & Installation](#1.1)**

---

## Repository Layout

For a complete map and description of the source directory structure—covering `src/ktool`, `src/ktool_macho`, `src/ktool_swift`, `src/lib0cyn`, `docs/`, and `tests/`—refer to the child page:
- **[Repository Layout](#1.2)**

### Package Directory Mapping

The package definitions declared in project metadata map directly to the source code hierarchy as shown below:

```mermaid
graph LR
    Config["pyproject.toml"] --> PkgKtool["src/ktool"]
    Config --> PkgMacho["src/ktool_macho"]
    Config --> PkgSwift["src/ktool_swift"]
    Config --> PkgLib["src/lib0cyn"]
    PkgKtool --> Init["src/ktool/__init__.py"]
```
Sources: [pyproject.toml:9-14](), [src/ktool/__init__.py:1-19]()

---

Sources: [README.md:1-111](), [pyproject.toml:1-33](), [src/ktool/__init__.py:1-19]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.legacy_setup.py](.legacy_setup.py)
- [dev_install.sh](dev_install.sh)
- [docs/source/quickstart.rst](docs/source/quickstart.rst)
- [pyproject.toml](pyproject.toml)
- [src/ktool_macho/fixups.py](src/ktool_macho/fixups.py)

</details>



## Purpose and Scope

This page covers the installation, environment configuration, package layout, and entrypoint mechanics for `k2l` (`ktool`), a pure-Python static Mach-O and Objective-C reverse engineering toolkit [pyproject.toml:2-4](). It details installation procedures via PyPI and Poetry, explains the local development installation script (`dev_install.sh`), maps out the source package layout (`src/`), and describes console entrypoints.

---

## Installation Methods

### Standard Installation via PyPI

For most use cases, `k2l` can be installed directly from PyPI using `pip` [docs/source/quickstart.rst:18-18]():

```bash
python3 -m pip install k2l
```

To upgrade an existing installation to the latest version [docs/source/quickstart.rst:22-22]():

```bash
python3 -m pip install --upgrade k2l
```

### Development Installation (`dev_install.sh`)

For local development and testing of modifications to the repository, the `dev_install.sh` shell script automates building and installing the package locally [dev_install.sh:1-3]():

1. Removes any pre-existing build artifacts in `dist/`.
2. Invokes `poetry build` to generate source and wheel distributions based on `pyproject.toml`.
3. Installs the freshly built tarball into the active Python environment using `pip`.

```bash
# Contents of dev_install.sh
rm -rf dist/*
poetry build
python3 -m pip install $(ls dist/*.tar.gz | xargs)
```

Sources: `[pyproject.toml:1-34]`, `[dev_install.sh:1-4]`, `[docs/source/quickstart.rst:15-24]()`

---

## Build System & Package Configuration

The project configuration is managed via `pyproject.toml` using Poetry [pyproject.toml:1-33](), alongside a legacy setuptools configuration (`.legacy_setup.py`) for fallback packaging environments [.legacy_setup.py:1-41]().

```mermaid
graph TD
    subgraph "Configuration Files"
        PT["pyproject.toml"]
        LS[".legacy_setup.py"]
    end
    subgraph "Build Triggers"
        PB["poetry build"]
        SET["setuptools setup.py"]
    end
    subgraph "Outputs"
        DIST["dist/*.tar.gz"]
    end

    PT -->|Configures| PB
    LS -->|Configures| SET
    PB -->|Generates| DIST
```
*Figure 1: Build and packaging pipeline mapping configuration entities to distribution artifacts.*

Sources: `[pyproject.toml:1-34]`, `[.legacy_setup.py:1-41]()`

---

## Package Layout & Namespace Mapping

The source tree separates distinct reverse-engineering domains into dedicated packages under the `src/` directory [pyproject.toml:9-14](). These are explicitly declared in `pyproject.toml`:

```mermaid
graph LR
    subgraph "Source Directory (src/)"
        KT["src/ktool"]
        KM["src/ktool_macho"]
        KS["src/ktool_swift"]
        LC["src/lib0cyn"]
    end
    subgraph "Poetry Definition [pyproject.toml]"
        PT["packages = [...]"]
    end
    
    PT --> KT
    PT --> KM
    PT --> KS
    PT --> LC
```
*Figure 2: Package layout mapping source directories to Poetry configuration entities.*

* **`ktool`**: High-level orchestration, public APIs, header generation, user interfaces, and script wrappers (`src/ktool`) [pyproject.toml:10-10]().
* **`ktool_macho`**: Low-level Mach-O binary parsing primitives, load commands, struct definitions, and fixup handlers (`src/ktool_macho`) [pyproject.toml:11-11]().
* **`ktool_swift`**: Swift metadata parsing and demangling infrastructure (`src/ktool_swift`) [pyproject.toml:12-12]().
* **`lib0cyn`**: Core metaprogramming utility layer providing C-style struct emulation and logging (`src/lib0cyn`) [pyproject.toml:13-13]().

Sources: `[pyproject.toml:9-14]`, `[.legacy_setup.py:22-28]()`

---

## Console Entrypoints & Execution

When installed, `k2l` exposes a command-line interface via Python entrypoints defined in `pyproject.toml` [pyproject.toml:19-20]() and `.legacy_setup.py` [.legacy_setup.py:34-36]():

```toml
[tool.poetry.scripts]
ktool = "ktool.ktool_script:main"
```

This maps the shell command `ktool` directly to the `main()` function defined in `src/ktool/ktool_script.py`, enabling command-line utility invocation.

Sources: `[pyproject.toml:19-20]`, `[.legacy_setup.py:34-36]()`

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.legacy_setup.py](.legacy_setup.py)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/ktool.rst](docs/source/ktool.rst)
- [pyproject.toml](pyproject.toml)
- [src/ktool/__init__.py](src/ktool/__init__.py)

</details>



## Overview and Scope

The `ktool` repository is structured as a modular, pure-Python static Mach-O and Objective-C reverse engineering toolkit. The source code is organized into distinct packages housed under the `src/` directory, alongside documentation and test suites. Package inclusion and distribution metadata are defined in `pyproject.toml` [pyproject.toml:9-14]() and legacy configuration scripts [.legacy_setup.py:22-28]().

This page maps out the file layout across `src/ktool`, `src/ktool_macho`, `src/ktool_swift`, `src/lib0cyn`, `docs/`, and `tests/`, detailing the responsibilities of each module and package.

Sources: [pyproject.toml:9-14](), [.legacy_setup.py:22-28]()

---

## Top-Level Directory Structure

The repository root contains project configuration files, build scripts, documentation sources, test fixtures, and the main source distribution directory.

| Directory / File | Description |
| :--- | :--- |
| `src/` | Root container for all Python packages (`ktool`, `ktool_macho`, `ktool_swift`, `lib0cyn`) [pyproject.toml:9-14]() |
| `docs/` | Sphinx documentation source files, configuration, and API definitions [docs/source/ktool.rst:1-176]() |
| `tests/` | Unit tests, test suites, and pre-built binaries or fixtures |
| `pyproject.toml` | Poetry project configuration, package definitions, dependencies, and console scripts [pyproject.toml:1-33]() |
| `CONTRIBUTING.md` | Guidelines for reporting issues and contributing code [CONTRIBUTING.md:1-7]() |

Sources: [pyproject.toml:1-33](), [docs/source/ktool.rst:1-176](), [CONTRIBUTING.md:1-7]()

---

## Source Package Layout (`src/`)

The `src/` directory is divided into four primary packages. Each package targets a specific layer of the Mach-O parsing, metadata extraction, or utility infrastructure stack.

```mermaid
graph TD
    subgraph "Root Src Space"
        Src["src/"]
    end
    subgraph "Packages"
        PkgKtool["ktool/"]
        PkgMacho["ktool_macho/"]
        PkgSwift["ktool_swift/"]
        Lib0cyn["lib0cyn/"]
    end
    Src --> PkgKtool
    Src --> PkgMacho
    Src --> PkgSwift
    Src --> Lib0cyn
    
    PkgKtool --> |"Imports"| PkgMacho
    PkgKtool --> |"Imports"| PkgSwift
    PkgKtool --> |"Imports"| Lib0cyn
    
    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1: Top-level source package hierarchy.*

Sources: [pyproject.toml:9-14](), [.legacy_setup.py:22-28]()

---

### 1. `src/ktool` (Core Application & High-Level API)

The `ktool` package serves as the primary entry point for users and higher-level applications. It exposes public orchestration functions (`load_image`, `load_objc_metadata`, `generate_headers`) [docs/source/ktool.rst:18-47](), coordinates image loading (`loader.py`), manages the `Image` data model (`image.py`), parses Objective-C metadata (`objc.py`), generates C/C++ headers (`headers.py`), provides command-line execution (`ktool_script.py`), and implements the terminal user interface (`window.py`).

*   `__init__.py`: Exposes core public API symbols such as `load_image`, `load_objc_metadata`, `generate_headers`, and `ObjCImage` [src/ktool/__init__.py:1-19]().
*   `ktool.py`: Implements top-level orchestrators like `load_macho_file`, `load_image`, `load_objc_metadata`, and `generate_text_based_stub`.
*   `image.py`: Defines the `Image` class representing a parsed Mach-O binary, virtual memory mapping tables, segments, and sections [docs/source/ktool.rst:50-176]().
*   `loader.py`: Implements `MachOImageLoader` for processing load commands, symbol tables, export tries, binding tables, and chained fixups.
*   `objc.py`: Parses Objective-C runtime metadata structures (classes, categories, protocols, methods, ivars, properties).
*   `swift.py`: Handles Swift-specific image parsing and integration.
*   `headers.py`: Implements `HeaderGenerator` and `Header` for reconstructing Objective-C header declarations.
*   `ktool_script.py`: Defines the `main()` entrypoint for the command-line interface.
*   `window.py`: Implements the interactive terminal GUI screen loop and view hierarchy (`KToolScreen`).

Sources: [src/ktool/__init__.py:1-19](), [docs/source/ktool.rst:1-176](), [pyproject.toml:19-21]()

---

### 2. `src/ktool_macho` (File Format Primitives & Low-Level Parsers)

The `ktool_macho` package handles raw binary file operations, parsing container formats, slices, Mach-O headers, load commands, and codesigning structures.

*   `macho.py`: Implements `BackingFile`, `SlicedBackingFile`, `MachOFile` (handling both FAT and THIN binaries), `MachOImageHeader`, `Segment`, and `Section`.
*   `codesign.py`: Parses codesign superblobs, code directories, and entitlement blobs.
*   `kcache.py`: Parses dyld shared caches and kernel cache (`kcache`) prelink information.

Sources: [src/ktool/__init__.py:7](), [.legacy_setup.py:22-28]()

---

### 3. `src/ktool_swift` (Swift Metadata & Demangling)

The `ktool_swift` package isolates Swift language runtime metadata parsing and symbol demangling logic.

*   `swift.py`: Contains Swift metadata parsing routines and type reflection handlers.
*   `demangle.py`: Implements Swift symbol demangling algorithms.

Sources: [.legacy_setup.py:22-28]()

---

### 4. `src/lib0cyn` (Struct Metaprogramming & Infrastructure)

The `lib0cyn` package provides foundational utilities and a metaprogramming layer used across Mach-O and metadata parsers to map raw byte buffers to structured representations.

*   `structs.py`: Implements the metaprogramming framework for defining binary structure layouts with automatic packing, unpacking, and field offset calculations.
*   `log.py`: Provides logging infrastructure (`LogLevel`, `log`) [src/ktool/__init__.py:19]().
*   `exceptions.py`: Defines custom toolkit exceptions (e.g., malformed Mach-O errors).

Sources: [src/ktool/__init__.py:19](), [.legacy_setup.py:22-28]()

---

## Supporting Directories

```mermaid
graph LR
    subgraph "Supporting Space"
        Docs["docs/source/ktool.rst"]
        Tests["tests/"]
        Legacy[".legacy_setup.py"]
    end
    
    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 2: Supporting directories and build configuration files.*

### 1. `docs/`
Contains Sphinx documentation sources. Specifically, `docs/source/ktool.rst` documents the public Python API, `Image` class attributes, and method signatures [docs/source/ktool.rst:1-176]().

Sources: [docs/source/ktool.rst:1-176]()

### 2. `tests/`
Houses integration tests, unit test suites (e.g., `tests/unit.py`), and fixture binaries used by test pipelines and CI workflows.

Sources: [pyproject.toml:27-30]()

---
Sources: [pyproject.toml:1-33](), [.legacy_setup.py:22-28](), [src/ktool/__init__.py:1-19](), [docs/source/ktool.rst:1-176](), [CONTRIBUTING.md:1-7]()

---

# Page: Mach-O Parsing Core

# Mach-O Parsing Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/ktool/image.py](src/ktool/image.py)
- [src/ktool/loader.py](src/ktool/loader.py)
- [src/ktool/macho.py](src/ktool/macho.py)

</details>



The Mach-O Parsing Core is responsible for taking raw binary streams on disk or in memory and transforming them into structured, queryable programmatic representations within `ktool`. This pipeline handles container dispatch (FAT vs. THIN binaries), container slicing, structural header parsing, virtual address mapping, and load command processing. 

The overall transformation pipeline is illustrated below:

```mermaid
graph TD
    subgraph "Binary Ingestion"
        Bytes["Raw File Bytes"] --> MachOFileNode["MachOFile [src/ktool/macho.py:109]"]
        MachOFileNode --> Check{"Header Magic"}
        Check -->|FAT| FatBranch["fat_header & fat_arch"]
        Check -->|THIN| ThinBranch["Thin Slice"]
        FatBranch --> SliceNode["SlicedBackingFile [src/ktool/macho.py:91]"]
        ThinBranch --> SliceNode
    end
    subgraph "Loading & Model Construction"
        SliceNode --> LoaderNode["MachOImageLoader.load [src/ktool/loader.py:32]"]
        LoaderNode --> Dispatch["Load Command Dispatcher"]
        Dispatch --> VMNode["VM / MisalignedVM [src/ktool/image.py:17]"]
        Dispatch --> Syms["SymbolTable & ExportTrie"]
        VMNode --> ImageModel["Image Object [src/ktool/image.py]"]
        Syms --> ImageModel
    end
```
Sources: `src/ktool/macho.py:109-149`, `src/ktool/loader.py:32-69`, `src/ktool/image.py:17-114`

---

## 2.1. File Format Primitives (macho.py)

At the lowest level of the parsing stack, `BackingFile` [src/ktool/macho.py:36-90] wraps standard binary streams or memory maps (`mmap`), offering safe slicing, endian-aware integer reading, and byte-level writes. When dealing with multi-architecture FAT binaries, `MachOFile` [src/ktool/macho.py:109-149] inspects magic numbers to instantiate `SlicedBackingFile` [src/ktool/macho.py:91-108] instances for each target architecture slice.

Containers are further parsed into logical components such as `MachOImageHeader`, `Segment`, and `Section` [src/ktool/macho.py:164-210], which expose bounds and attributes of load commands. This layer also provides utilities for load command mutation and structural serialization.

For detailed information on binary primitives, slicing helpers, and low-level struct reading, see [File Format Primitives (macho.py)](#2.1).

Sources: `src/ktool/macho.py:36-210`

---

## 2.2. Image Loader (loader.py)

Once a binary slice is isolated, `MachOImageLoader.load()` [src/ktool/loader.py:32-69] acts as the primary orchestration engine, mimicking parts of the dynamic linker (`dyld`). It iterates through the loaded image's command stream via `_parse_load_commands()` [src/ktool/loader.py:72-169], dispatching handlers for segments, binding info, export tries, chained fixups, and symbol tables.

The loader constructs `SymbolTable` instances, parses compressed binding opcodes, traverses export tries, and resolves function start addresses.

For detailed documentation on the loading pipeline, symbol table parsing, and fixup processing, see [Image Loader (loader.py)](#2.2).

Sources: `src/ktool/loader.py:32-169`

---

## 2.3. Image Model & VM Translation

The end-product of the parsing pipeline is an `Image` object. Because Mach-O binaries use virtual memory addresses (`vmaddr`) that do not directly map to file offsets without accounting for segment layouts, `ktool` implements a page-table based virtual memory translation engine (`VM` and `MisalignedVM`) [src/ktool/image.py:17-189].

This subsystem bridges virtual memory coordinates to physical file locations, manages imports and exports via `LinkedImage`, and supports binary patching and reload semantics.

```mermaid
graph LR
    subgraph "Translation Subsystem"
        ImageObj["Image [src/ktool/image.py]"] --> VMSub["VM Class [src/ktool/image.py:17]"]
        VMSub --> MapPages["map_pages() [src/ktool/image.py:103]"]
        MapPages --> Translate["translate(address) [src/ktool/image.py:62]"]
        Translate --> Fallback["MisalignedVM [src/ktool/image.py:118]"]
    end
```
Sources: `src/ktool/image.py:17-189`

For comprehensive details on virtual memory mapping, translation fallback mechanisms, and the high-level `Image` structure, see [Image Model & VM Translation](#2.3).

Sources: `src/ktool/image.py:1-507`

---

# Page: File Format Primitives (macho.py)

# File Format Primitives (macho.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/macho.py](src/ktool/macho.py)

</details>



## Purpose and Scope

The `macho.py` module (`[src/ktool/macho.py:1-210]()`) serves as the foundational layer for raw binary ingestion, file-type discrimination (FAT versus THIN), architecture slicing, and basic binary mutation within `ktool`. It provides robust abstractions over raw file pointers or in-memory byte buffers, allowing downstream parsers to interact with Mach-O binaries uniformly regardless of whether they originate from single-architecture files, multi-architecture FAT binaries, or memory dumps.

As a parent page, this document provides a high-level overview of file-level primitives. For deep details on the underlying binary struct metaprogramming layer and Mach-O header/command struct definitions, refer to [Binary Struct Definitions (ktool_macho & lib0cyn.structs)](#2.1.1).

---

## Binary Ingestion: BackingFile and SlicedBackingFile

To handle varying file sizes and performance requirements, `ktool` abstracts file access through `BackingFile` (`[src/ktool/macho.py:36-90]()`). A `BackingFile` wraps a standard binary file object or an in-memory `BytesIO` buffer (`[src/ktool/macho.py:37-41]()`). It supports optional memory-mapped I/O via Python's standard `mmap` module (`[src/ktool/macho.py:47-58]()`) or falls back to a mutable `bytearray` representation (`[src/ktool/macho.py:59-64]()`).

When dealing with multi-architecture FAT binaries, individual slices are exposed via `SlicedBackingFile` (`[src/ktool/macho.py:91-108]()`), which isolates a specific offset and size range from the parent `BackingFile` into its own buffer view while retaining read and write capabilities (`[src/ktool/macho.py:93-107]()`).

```mermaid
title "BackingFile and SlicedBackingFile Architecture"
graph TD
    UserFile["BinaryFileOrStream"] --> BF["BackingFile [src/ktool/macho.py:36-90]"]
    BF --> |"Memory Mapped"| MMap["mmap.mmap [src/ktool/macho.py:52]"]
    BF --> |"In-Memory"| ByteArr["bytearray [src/ktool/macho.py:62]"]
    BF --> |"Slice Offsets"| SBF["SlicedBackingFile [src/ktool/macho.py:91-108]"]
    SBF --> SliceView["Local bytearray Slice [src/ktool/macho.py:93]"]
```

Sources: `[src/ktool/macho.py:36-108]()`

---

## MachOFile: FAT vs. THIN Discrimination

The `MachOFile` class (`[src/ktool/macho.py:109-163]()`) inspects the magic bytes at the start of a binary (`[src/ktool/macho.py:124]`) to determine its file type (`[src/ktool/macho.py:31-34]()`). It categorizes inputs into two distinct types defined in `MachOFileType`:
- **FAT**: Multi-architecture binaries containing a `fat_header` and multiple `fat_arch` entries (`[src/ktool/macho.py:134-146]()`). Each valid architecture slice is instantiated as a `Slice` object (`[src/ktool/macho.py:146]`).
- **THIN**: Single-architecture binaries where the file itself represents a single execution slice (`[src/ktool/macho.py:147-148]()`).

Sources: `[src/ktool/macho.py:31-34]`, `[src/ktool/macho.py:109-163]()`

---

## Segments and Sections

Once a slice is parsed, binary regions are structured into segments and sections. 

- **`Segment`**: Represents a segment load command (`[src/ktool/macho.py:203-210]()`), mapping virtual memory addresses to file offsets and containing a collection of sections.
- **`Section`**: Represents an individual section within a segment (`[src/ktool/macho.py:164-202]()`). It exposes addressing metadata (`vm_address`, `file_address`, `size`) (`[src/ktool/macho.py:186-194]`) and includes a `SectionIterator` (`[src/ktool/macho.py:169-184]()`) to step through pointers or raw blocks within the section bounds.

```mermaid
title "Segment and Section Layout Entities"
graph TD
    MOF["MachOFile [src/ktool/macho.py:109]"] --> S["Slice"]
    S --> Seg["Segment [src/ktool/macho.py:203]"]
    Seg --> Sec["Section [src/ktool/macho.py:164]"]
    Sec --> SecIter["SectionIterator [src/ktool/macho.py:169]"]
    Sec --> Serialize["serialize() [src/ktool/macho.py:198]"]
```

Sources: `[src/ktool/macho.py:109-149]`, `[src/ktool/macho.py:164-210]()`

---

## Load Command Mutation and Writing

The backing primitives (`BackingFile`, `SlicedBackingFile`) support in-place writing via `write(location, data)` methods (`[src/ktool/macho.py:72-84]`, `[src/ktool/macho.py:103-107]()`). This permits downstream patching tools to modify load commands, alter header flags, or inject replacement code directly into the underlying byte streams without requiring a full structural re-compilation.

Sources: `[src/ktool/macho.py:72-84]`, `[src/ktool/macho.py:103-107]()`

---

## Child Pages

For further technical details on the struct metaprogramming layer and specific Mach-O structure layouts, see:
- [Binary Struct Definitions (ktool_macho & lib0cyn.structs)](#2.1.1)

---

# Page: Binary Struct Definitions (ktool_macho & lib0cyn.structs)

# Binary Struct Definitions (ktool_macho & lib0cyn.structs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool_macho/base.py](src/ktool_macho/base.py)
- [src/ktool_macho/binding.py](src/ktool_macho/binding.py)
- [src/ktool_macho/structs.py](src/ktool_macho/structs.py)
- [src/lib0cyn/structs.py](src/lib0cyn/structs.py)

</details>



This page details the structural metaprogramming layer in `lib0cyn/structs.py` and its application to Mach-O binaries in `ktool_macho/structs.py`. The framework bridges raw binary byte streams and Python objects, supporting dynamic size calculations, bitfields, unions, 32/64-bit padding variations, and mutation tracking.

---

## 1. The Metaprogramming Layer (`lib0cyn.structs`)

The core abstraction for parsing binary structures is the `Struct` class defined in `src/lib0cyn/structs.py`. Instead of relying on Python's built-in `struct` module dynamically for every attribute access, `lib0cyn` maps structured field dictionaries (`FIELDS`) to byte slices, enabling automatic packing and unpacking with read-write property semantics [src/lib0cyn/structs.py:154-164]().

### Primitive Types and Masking
Sizes and types are optimized for hot code paths using bit manipulation masks [src/lib0cyn/structs.py:24-29]`:
- `type_mask` (`0xffff0000`) and `size_mask` (`0xffff`)
- Unsigned primitives: `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` [src/lib0cyn/structs.py:35-38]()
- Signed primitives: `int8_t`, `int16_t`, `int32_t`, `int64_t` (combined with `type_sint`) [src/lib0cyn/structs.py:31-43]()
- Character arrays (`char_t`) and byte arrays (`bytes_t`) support custom lengths up to 64 bytes natively via list comprehensions [src/lib0cyn/structs.py:45-51]().

### Advanced Layout Helpers
- **`pad_for_64_bit_only`**: Handles architecture-dependent padding differences between 32-bit and 64-bit structs without duplicating definitions. It resolves to a size of zero if the pointer size is not 8 [src/lib0cyn/structs.py:59-67]().
- **`Bitfield`**: Decodes bit-packed fields using a dictionary of field names to bit sizes. Bitfields are decoded via `Bitfield.decode_bitfield()` [src/lib0cyn/structs.py:70-96]().
- **`StructUnion`**: Allows multiple `Struct` types or nested unions to share the same memory space, assuming uniform sizing [src/lib0cyn/structs.py:98-132]().

### Diagram: Metaprogramming Architecture

```mermaid
graph TD
    Bytes["RawByteStream"] -->|Unpack| StructClass["lib0cyn.structs.Struct"]
    subclass["SubclassMachOStructs"] -->|Inherits FIELDS| StructClass
    StructClass -->|Evaluates| MaskOp["BitMaskAndSizeCalc"]
    MaskOp --> Prim["uint32_t / uint64_t / char_t"]
    MaskOp --> BF["lib0cyn.structs.Bitfield"]
    MaskOp --> SU["lib0cyn.structs.StructUnion"]
    MaskOp --> Pad["lib0cyn.structs.pad_for_64_bit_only"]
```

Sources: [src/lib0cyn/structs.py:15-132]()

---

## 2. Mach-O Struct & Enum Definitions (`ktool_macho.structs`)

`ktool_macho/structs.py` defines Mach-O specific headers, load commands, and sections by subclassing `Struct`. 

### File and Image Headers
- **`fat_header` & `fat_arch`**: Parse FAT binary headers and architecture slices [src/ktool_macho/structs.py:33-75]().
- **`mach_header` & `mach_header_64`**: Represent the primary Mach-O header for 32-bit and 64-bit binaries, tracking magic numbers, CPU types, file types, and load command counts (`loadcnt`, `loadsize`) [src/ktool_macho/structs.py:77-121]().

### Load Commands and Sections
- **`segment_command` & `segment_command_64`**: Define segment load commands (`LC_SEGMENT` / `LC_SEGMENT_64`), including virtual memory mapping attributes (`vmaddr`, `vmsize`, `fileoff`, `filesize`) and protection flags [src/ktool_macho/structs.py:136-196]().
- **`section` & `section_64`**: Define segment sections containing raw data references, alignment, and relocation offsets [src/ktool_macho/structs.py:198-250]().
- **`unk_command`**: Fallback structure for unhandled load commands [src/ktool_macho/structs.py:123-135]().

### Field Composers
Custom formatting hooks such as `cmd_composer` and `os_tuple_composer` map raw numeric constants to descriptive strings using ANSI styling and enumeration lookups [src/ktool_macho/structs.py:19-31]().

Sources: [src/ktool_macho/structs.py:15-250]()

---

## 3. Binding, Rebase, and Fixup Opcodes (`ktool_macho.binding`)

Low-level rebase and bind opcodes used by dyld info load commands are defined as integer enumerations in `src/ktool_macho/binding.py` [src/ktool_macho/binding.py:1-49]().

- **`REBASE_OPCODE`**: Encapsulates rebase opcodes such as `DONE`, `SET_TYPE_IMM`, `SET_SEGMENT_AND_OFFSET_ULEB`, and `DO_REBASE_IMM_TIMES` [src/ktool_macho/binding.py:19-29]().
- **`BINDING_OPCODE`**: Encapsulates binding opcodes like `SET_DYLIB_ORDINAL_IMM`, `SET_ADDEND_SLEB`, `DO_BIND`, and `THREADED` [src/ktool_macho/binding.py:31-46]().
- **Threaded Bind Subopcodes**: Constants like `BIND_SUBOPCODE_THREADED_APPLY` handle modern chained fixups [src/ktool_macho/binding.py:48-49]().

Sources: [src/ktool_macho/binding.py:1-49]()

---

## 4. Struct Lifecycle and Data Flow

When parsing a Mach-O file, byte arrays are passed into concrete `Struct` subclasses. The underlying attributes remain synchronized with the raw byte buffer (`.raw`), enabling both inspection and in-place patching [src/lib0cyn/structs.py:154-164]().

### Diagram: Byte-to-Object Data Flow

```mermaid
graph LR
    RawBytes["SliceBytes"] -->|Loaded via create_with_bytes| MachHeader["ktool_macho.structs.mach_header_64"]
    subclass["ktool_macho.structs.segment_command_64"] -->|Parses| Fields["FIELDS Dictionary"]
    Fields --> Attrs["Python Attributes (vmaddr, filesize)"]
    Attrs -->|Mutation| RawBuffer["Updated .raw Property"]
```

Sources: [src/lib0cyn/structs.py:122-164](), [src/ktool_macho/structs.py:99-121]()

---

# Page: Image Loader (loader.py)

# Image Loader (loader.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/ktool/loader.py](src/ktool/loader.py)

</details>



### Purpose and Scope
This page details the implementation and data flow of `src/ktool/loader.py`, which houses the `MachOImageLoader` class [src/ktool/loader.py:32-36](). The image loader acts as the primary orchestrator that transforms a raw binary slice (`Slice`) into a fully populated `Image` model [src/ktool/loader.py:32-69](). It parses Mach-O load commands, sets up virtual memory mappings via segments, builds symbol tables, resolves exports and bindings, decodes chained fixups, and extracts function start addresses.

Sources: `[src/ktool/loader.py:1-70]()`

---

## 1. The `MachOImageLoader.load` Pipeline

The entry point for parsing a Mach-O binary slice is `MachOImageLoader.load(...)` [src/ktool/loader.py:40-69](). This class method takes a `Slice` object (representing either a thin binary or a specific architecture slice of a FAT binary) and coordinates the multi-stage parsing pipeline.

### Pipeline Execution Flow
1. **Image Initialization**: Instantiates an `Image` object with the given slice and configuration flags (such as `force_misaligned_vm`) [src/ktool/loader.py:59-63]().
2. **Load Command Parsing**: Iterates through the file's load commands via `_parse_load_commands(...)` [src/ktool/loader.py:64-65, 71-169]().
3. **Image Post-Processing**: Finalizes symbol linkage, imports, and metadata integration via `_process_image(...)` [src/ktool/loader.py:67-68]().

```mermaid
graph TD
    Start["MachOImageLoader.load"] --> InitImage["Image(macho_slice, force_misaligned_vm)"]
    InitImage --> CheckVM{{"force_misaligned_vm?"}}
    CheckVM -->|Yes| Misaligned["image.vm = MisalignedVM()"]
    CheckVM -->|No| ParseCmds["MachOImageLoader._parse_load_commands"]
    Misaligned --> ParseCmds
    ParseCmds --> IterateCmds["Iterate image.macho_header.load_commands"]
    IterateCmds --> Dispatch["Dispatch on LOAD_COMMAND"]
    Dispatch --> ProcessImg["MachOImageLoader._process_image(image)"]
    ProcessImg --> ReturnImage["Return Image object"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style ParseCmds fill:none,stroke:#000,stroke-width:2px
    style Dispatch fill:none,stroke:#000,stroke-width:2px
```
Sources: `[src/ktool/loader.py:32-70]()`

---

## 2. Load-Command Dispatch Architecture

The `_parse_load_commands` method loops through all load commands present in the Mach-O header, casting the raw command type to the `LOAD_COMMAND` enum and routing execution to appropriate handlers [src/ktool/loader.py:71-81]().

### Major Load Command Handlers

| Load Command Enum | Handler Logic / Target Class | Action Performed |
| :--- | :--- | :--- |
| `SEGMENT` / `SEGMENT_64` | `Segment(image, cmd)` [src/ktool/loader.py:84]() | Maps binary segments into virtual memory (`image.vm`) [src/ktool/loader.py:88-92]() |
| `CODE_SIGNATURE` | `CodesignInfo.from_image(image, cmd)` [src/ktool/loader.py:105]() | Parses code signature superblobs and entitlements |
| `DYLD_INFO_ONLY` | `BindingTable` / `ExportTrie` [src/ktool/loader.py:115-122]() | Populates binding info, lazy/weak binds, and the export trie |
| `FUNCTION_STARTS` | ULEB128 Delta Decoder [src/ktool/loader.py:130-140]() | Reconstructs function entry point addresses |
| `LC_DYLD_CHAINED_FIXUPS` | `ChainedFixups.from_image(image, cmd)` [src/ktool/loader.py:148]() | Parses modern dyld chained fixups |
| `SYMTAB` | `SymbolTable(image, cmd)` [src/ktool/loader.py:153]() | Loads nlist symbol table and string tables |
| `UUID` | `cmd.uuid` [src/ktool/loader.py:159]() | Extracts binary UUID for debugging and caching |

### Load Command Dispatcher Architecture
```mermaid
graph TD
    LC["LOAD_COMMAND"] --> CheckSEG{"SEGMENT / SEGMENT_64"}
    LC --> CheckCS{"CODE_SIGNATURE"}
    LC --> CheckDyldInfo{"DYLD_INFO_ONLY"}
    LC --> CheckFuncStarts{"FUNCTION_STARTS"}
    LC --> CheckChained{"LC_DYLD_CHAINED_FIXUPS"}
    LC --> CheckSymtab{"SYMTAB"}
    
    CheckSEG --> ActionSEG["Segment(image, cmd)"]
    CheckCS --> ActionCS["CodesignInfo.from_image"]
    CheckDyldInfo --> ActionDyld["BindingTable & ExportTrie"]
    CheckFuncStarts --> ActionFS["ULEB128 Delta Decoding"]
    CheckChained --> ActionChained["ChainedFixups.from_image"]
    CheckSymtab --> ActionSym["SymbolTable(image, cmd)"]

    style LC fill:none,stroke:#000,stroke-width:2px
    style ActionDyld fill:none,stroke:#000,stroke-width:2px
    style ActionSym fill:none,stroke:#000,stroke-width:2px
```
Sources: `[src/ktool/loader.py:71-169]()`

---

## 3. Core Symbol, Export, and Binding Subsystems

During load command processing, `MachOImageLoader` initializes several critical analysis structures attached directly to the `Image` instance:

- **Symbol Table (`SymbolTable`)**: Dispatched via `LOAD_COMMAND.SYMTAB` [src/ktool/loader.py:150-153](), this parser extracts traditional `nlist` entries, classifying symbols into defined functions, global variables, and external imports.
- **Export Trie (`ExportTrie`)**: Initialized via `DYLD_INFO_ONLY` [src/ktool/loader.py:122]() or `LC_DYLD_EXPORTS_TRIE` [src/ktool/loader.py:144](), this trie structure provides a compressed dictionary of all exported symbols and their VM offsets.
- **Binding Tables (`BindingTable`)**: Created from `DYLD_INFO_ONLY` bind offsets (`bind_off`, `weak_bind_off`, `lazy_bind_off`) [src/ktool/loader.py:115-117](), processing dyld binding opcodes to resolve imported symbols.
- **Chained Fixups (`ChainedFixups`)**: Processed when `LC_DYLD_CHAINED_FIXUPS` is encountered [src/ktool/loader.py:146-148](), handling modern iOS/macOS pointer rebinding schemes.

Sources: `[src/ktool/loader.py:110-154]()`

---

## 4. Function Starts & Miscellaneous Commands

### Function Starts Decoding
The `FUNCTION_STARTS` load command does not store absolute addresses. Instead, it stores a compressed stream of delta-encoded ULEB128 integers [src/ktool/loader.py:130-140](). 

```python
# Conceptual extraction loop from loader.py
while read_head < fs_start + fs_size:
    fs_r_addr, read_head = image.read_uleb128(read_head)
    fs_addr += fs_r_addr
    image.function_starts.append(fs_addr)
```
*Code reference: `[src/ktool/loader.py:137-140]()`*

### Supplementary Metadata Commands
- **`UUID`**: Extracts and stores the unique binary identifier (`image.uuid`) [src/ktool/loader.py:158-160]() for debugging and symbol matching.
- **`SUB_CLIENT`**: Reads allowed client strings from C-strings within the binary payload [src/ktool/loader.py:162-165]().
- **`RPATH`**: Extracts runtime search paths (`image.rpath`) [src/ktool/loader.py:167-169]().

Sources: `[src/ktool/loader.py:130-169]()`

---

# Page: Image Model & VM Translation

# Image Model & VM Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/exceptions.py](src/ktool/exceptions.py)
- [src/ktool/image.py](src/ktool/image.py)

</details>



This page details the core `Image` model in `ktool`, virtual memory (VM) address translation mechanisms (`VM` and `MisalignedVM`), dependency management through `LinkedImage`, import/export symbol resolution, and binary patching/reload semantics.

---

## 1. The Image Object & Core State

The `Image` (or `MachOImage`) model serves as the primary abstraction for a parsed Mach-O binary slice. It encapsulates headers, load commands, segment and section layouts, and provides the context required for higher-level metadata analysis (such as Objective-C and Swift runtimes).

An `Image` coordinates with a backing file descriptor (`SlicedBackingFile`) via `Slice` abstractions to read raw binary data on demand, translating virtual memory (VM) addresses into physical file offsets via its integrated `VM` instance.

* **Image Initialization**: Constructs the image layout from a `MachOImageHeader` [src/ktool/image.py:11]() and parses load commands.
* **Segment Registration**: Populates page tables and VM translation structures using segment commands.

*Sources: [src/ktool/image.py:1-12]()*.

---

## 2. Virtual Memory Translation (`VM` & `MisalignedVM`)

Mach-O binaries define regions using virtual memory addresses (`vm_address`) that do not directly map to file offsets (`file_address`). `ktool` implements a two-tier virtual memory translation architecture in `src/ktool/image.py` consisting of a fast, page-table-based `VM` class and a fallback `MisalignedVM` class for binaries that do not adhere to standard page alignments [src/ktool/image.py:17-135]().

### VM Architecture and Translation Flow

The `VM` class maintains a page table and a Translation Lookaside Buffer (TLB) cache for high-speed address translation [src/ktool/image.py:23-28](). When an address is queried, it checks the TLB cache, computes page offsets, and maps virtual pages to physical file locations. If page alignment constraints fail, it falls back to `MisalignedVM` [src/ktool/image.py:62-93]().

```mermaid
graph TD
    subgraph "Virtual Memory Space"
    A["Address Input" style="fill:none"] --> B["VM.translate(address)" src/ktool/image.py:62]
    end

    B --> C{"TLB Cache Hit?" src/ktool/image.py:73}
    C -- Yes --> D["Return Cached Physical Location" src/ktool/image.py:83]
    C -- No --> E["Compute Page Offset & Page Location" src/ktool/image.py:77-78]

    E --> F{"Page in page_table?" src/ktool/image.py:80}
    F -- Yes --> G["Translate via page_table & Update TLB" src/ktool/image.py:81-83]
    F -- No --> H["Fallback to MisalignedVM.translate()" src/ktool/image.py:88]

    H --> I{"Found in MisalignedVM map?" src/ktool/image.py:163}
    I -- Yes --> J["Compute Linear Offset" src/ktool/image.py:166]
    I -- No --> K["Raise VMAddressingError" src/ktool/image.py:91]
```
*Diagram 1: VM Address Translation Pipeline bridging `VM`, `MisalignedVM`, and translation methods.*

* **`VM.__init__(page_size)`**: Initializes page tables, TLB dictionaries, and instantiates a `MisalignedVM` fallback [src/ktool/image.py:23-32]().
* **`VM.add_segment(segment)`**: Maps segment virtual addresses to physical file addresses using `map_pages`, ignoring `__PAGEZERO` [src/ktool/image.py:53-61]().
* **`VM.translate(address)`**: Converts a virtual address to a file offset, supporting 64-bit kernel detagging options (`detag_kern_64`, `detag_64`) [src/ktool/image.py:62-93]().
* **`VM.map_pages(physical_addr, virtual_addr, size)`**: Validates page alignment and populates the page table mappings and fallback segments [src/ktool/image.py:103-113]().
* **`MisalignedVM.translate(vm_address)`**: Linear range-scanning fallback mapping engine used when standard page mapping fails [src/ktool/image.py:118-174]().

*Sources: [src/ktool/image.py:17-189](), [src/ktool/exceptions.py:27-29]()*.

---

## 3. Linked Images & Dependencies (`LinkedImage`)

Mach-O binaries frequently depend on external shared libraries (dylibs). `ktool` tracks and models dependent images via `LinkedImage` entities. 

* **Dependency Resolution**: Load commands such as `LC_LOAD_DYLIB` are parsed into dynamic library references.
* **Image Linking**: The `LinkedImage` model resolves paths,install names, and compatibility versions against loaded image collections or search paths.

```mermaid
graph TD
    subgraph "Image Linking Space"
    LImage["LinkedImage" src/ktool/image.py] --> LoadCmd["LC_LOAD_DYLIB Command" src/ktool_macho]
    LoadCmd --> Resolv["Resolve Install Name" src/ktool/image.py]
    Resolv --> CacheLookup["Kernel/Disk Cache Lookup" src/ktool/kcache.py]
    CacheLookup --> TargetImage["Loaded Image Object" src/ktool/image.py]
    end
```
*Diagram 2: Relationship between `LinkedImage` and external dependency resolution.*

*Sources: [src/ktool/image.py:1-12]()*.

---

## 4. Imports, Exports, and Symbol Resolution

Symbol resolution bridges raw binary structures and high-level metadata (such as Objective-C classes and functions).

* **Binding Tables**: Processes rebase, bind, weak bind, and lazy bind opcodes to resolve external symbols.
* **Export Tries**: Parses compressed trie structures (`ExportTrie`) to discover public symbols exported by the binary, identifying their virtual addresses, flags, and export types.
* **Chained Fixups**: Decodes modern Mach-O chained fixup chains (`LC_DYLD_CHAINED_FIXUPS`) for rapid pointer rebasing and binding.

*Sources: [src/ktool/image.py:1-12]()*.

---

## 5. Patching and Reload Semantics

`ktool` supports modifying binary structures in-place or serializing updated slices back to disk.

* **Dirty State Tracking**: The `VM` and `Image` classes track whether modifications have occurred via flags such as `self.dirty` [src/ktool/image.py:30]().
* **Reload Semantics**: When load commands or code structures are mutated, the backing file slice can be re-synchronized, recalculating section boundaries, re-encoding export tries, and updating dependent offsets.

*Sources: [src/ktool/image.py:30]()*.

---

# Page: Metadata Analysis Subsystems

# Metadata Analysis Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/codesign.py](src/ktool/codesign.py)
- [src/ktool/kcache.py](src/ktool/kcache.py)
- [src/ktool/objc.py](src/ktool/objc.py)
- [src/ktool/swift.py](src/ktool/swift.py)
- [src/ktool_macho/load_commands.py](src/ktool_macho/load_commands.py)

</details>



The metadata analysis subsystems in `ktool` provide high-level inspection and reconstruction capabilities for language-specific runtime structures (Objective-C and Swift), cryptographic code signatures, entitlements, and monolithic kernel caches (`kernelcollections`). Because `ktool` operates as a pure-Python static analysis toolkit, these subsystems parse raw byte structures directly from Mach-O load commands and section mappings without relying on a live operating system runtime.

This page serves as a high-level parent overview. For detailed technical mechanics, struct layouts, and parsing algorithms, consult the respective child pages linked throughout this document.

---

## 3.1. Objective-C Metadata (objc.py)

The Objective-C metadata subsystem parses class definitions, categories, protocols, methods, instance variables (ivars), and properties from standard Mach-O Objective-C segment sections. The central orchestrator is `ObjCImage.from_image`, which inspects sections such as `__objc_classlist`, `__objc_catlist`, and `__objc_protolist` to initialize runtime structures [src/ktool/objc.py:49-142]().

For detailed mechanics on relative method flags, metaclass associations, and queue-based multi-item resolution, see [Objective-C Metadata (objc.py)](#3.1).

### 3.1.1. Type Encoding & Struct Reconstruction

Objective-C type encodings (e.g., `@`, `#`, `:`, `^{objc_object}`) are processed by a tokenizer layer (`TypeProcessor`) that translates runtime type strings into C/C++ type declarations [src/ktool/objc.py:158-166](). This subsystem reconstructs composite struct representations and maintains a struct cache utilized during header generation.

### 3.1.2. objc2_* Struct Layouts

The low-level memory layouts mirroring the Objective-C 2.0 runtime (`objc2_class`, `class_ro_t`, `method_list_t`, `objc2_ivar`, `objc2_prop`, `objc2_prot`) are defined using `ktool`'s metaprogramming struct framework in `src/ktool/structs.py`.

Title: Objective-C Metadata Parsing Flow
```mermaid
graph TD
    Image["Image"] -->|passes image| ObjCImage["ObjCImage.from_image"]
    ObjCImage -->|scans __objc_classlist| ClassParser["Class.from_image"]
    ObjCImage -->|scans __objc_catlist| CatParser["Category.from_image"]
    ObjCImage -->|scans __objc_protolist| ProtoParser["Protocol.from_image"]
    ClassParser -->|reads structs| StructLayout["objc2_class"]
    ClassParser -->|parses ro data| ClassRo["class_ro_t"]
```

Sources: [src/ktool/objc.py:49-176](), [src/ktool/structs.py:1-50]()

---

## 3.2. Swift Metadata

The Swift metadata subsystem parses runtime type descriptors, field metadata, and witness tables for compiled Swift binaries. Implemented primarily in `src/ktool/swift.py`, it leverages `SwiftImage` and context descriptors to resolve Swift classes, structs, and enums [src/ktool/swift.py:180-213]().

The parser coordinates with an integrated demangler (`ktool_swift.demangle`) to reconstruct fully qualified mangled symbol names into readable type hierarchies [src/ktool/swift.py:29-29](). It also bridges Swift classes back to their Objective-C runtime counterparts when interop metadata is present [src/ktool/swift.py:119-137]().

For detailed structural specifications of `FieldDescriptor`, `ClassDescriptor`, and context descriptors, see [Swift Metadata](#3.2).

Sources: [src/ktool/swift.py:1-213]()

---

## 3.3. Code Signing & Entitlements

Code signing analysis is handled by `CodesignInfo` in `src/ktool/codesign.py`, which parses `LC_CODE_SIGNATURE` load commands (`linkedit_data_command`) to extract embedded cryptographic signatures, requirements blobs, and XML entitlements [src/ktool/codesign.py:28-63]().

The parser unpacks Mach-O `SuperBlob` and `BlobIndex` structures, iterating through slot types such as `CSSLOT_ENTITLEMENTS` and `CSSLOT_REQUIREMENTS` to retrieve entitlement plists and restriction rules [src/ktool/codesign.py:39-61]().

Title: Code Signing and Entitlement Extraction
```mermaid
graph TD
    LoadCmd["linkedit_data_command"] -->|dataoff| Codesign["CodesignInfo.from_image"]
    Codesign -->|reads superblob| SuperBlob["SuperBlob"]
    SuperBlob -->|iterates slots| BlobIndex["BlobIndex"]
    BlobIndex -->|matches type| Entitlements["CSSLOT_ENTITLEMENTS"]
    BlobIndex -->|matches type| Requirements["CSSLOT_REQUIREMENTS"]
    Entitlements -->|extracts plist| XML["Entitlements XML String"]
```

For details on blob header structures and CLI entitlement dumping (`ktool cs`), see [Code Signing & Entitlements](#3.3).

Sources: [src/ktool/codesign.py:28-75](), [src/ktool_macho/codesign.py:1-50]()

---

## 3.4. Kernel Caches

Kernel cache parsing is managed by `KernelCache` in `src/ktool/kcache.py`, enabling the static analysis of monolithic kernel collections (`kernelcache`) and embedded kernel extensions (kexts) [src/ktool/kcache.py:102-137]().

The subsystem extracts embedded prelink plists from the `__PRELINK_INFO` segment using `lib0cyn.kplistlib`, and processes individual kext binaries through two distinct mechanisms:
- **Embedded Kexts (`EmbeddedKext`)**: Standalone binary images sliced from prelink load addresses [src/ktool/kcache.py:57-69]().
- **Merged Kexts (`MergedKext`)**: Kexts linked directly into the kernel binary, identified via `kmod_info_64` structures and bootstrapped into isolated `Image` instances [src/ktool/kcache.py:25-101]().

For comprehensive documentation on prelink decoding and kext hierarchy traversal, see [Kernel Caches](#3.4).

Sources: [src/ktool/kcache.py:25-191]()

---

# Page: Objective-C Metadata (objc.py)

# Objective-C Metadata (objc.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/generator.py](src/ktool/generator.py)
- [src/ktool/objc.py](src/ktool/objc.py)
- [src/ktool/structs.py](src/ktool/structs.py)

</details>



## Purpose and Scope

The Objective-C metadata parsing subsystem, implemented primarily in `src/ktool/objc.py`, extracts and models Objective-C runtime structures from Mach-O binaries. This allows `ktool` to perform class dumps and introspect classes, categories, protocols, methods, instance variables (ivars), and properties without needing a live Apple runtime environment. 

As a parent page, this document provides a high-level overview of how `ObjCImage` coordinates the parsing pipeline. For granular details regarding type encoding parsing and raw runtime memory layout representations, see [Type Encoding & Struct Reconstruction](#3.1.1) and [objc2_* Struct Layouts](#3.1.2).

Sources: `[src/ktool/objc.py:1-49]()`

---

## High-Level Architecture & `ObjCImage.from_image`

The entry point for processing Objective-C metadata within a parsed Mach-O binary is `ObjCImage.from_image()`. This method inspects the load commands and section headers of an `Image` object to locate standard Objective-C segment sections: `__objc_classlist`, `__objc_catlist`, and `__objc_protolist`.

```mermaid
graph TD
    Image["Image (loader.py)"] --> ObjCImage["ObjCImage.from_image (objc.py)"]
    ObjCImage --> ClassList["__objc_classlist"]
    ObjCImage --> CatList["__objc_catlist"]
    ObjCImage --> ProtoList["__objc_protolist"]
    ClassList --> ClassParser["Class.from_image"]
    CatList --> CatParser["Category.from_image"]
    ProtoList --> ProtoParser["Protocol.from_image"]
```
*Figure 1: Natural language to code entity mapping for `ObjCImage` section traversal.*

Once the section boundaries are identified, `ObjCImage` queues parsing tasks using queue utilities (`Queue` and `QueueItem`) to asynchronously or sequentially instantiate `Class`, `Category`, and `Protocol` representations.

Sources: `[src/ktool/objc.py:49-143]()`, `[src/ktool/loader.py:20-22]()`

---

## Runtime Metadata Components

The metadata architecture maps directly to the Objective-C 2.0 runtime specifications. The primary entities parsed from image sections include:

- **Classes (`Class`)**: Represents Objective-C classes, resolving their `_class_ro_t` data structures, base methods, implemented protocols, ivars, and properties. It also handles metaclass linkages (`isa`).
- **Categories (`Category`)**: Represents extensions to existing classes (`objc2_category`), collecting additional method lists and protocols attached to a target class.
- **Protocols (`Protocol`)**: Represents interface definitions (`objc2_prot`) containing optional and required instance/class methods and properties.

```mermaid
graph TD
    ObjCImageClass["ObjCImage"] --> ClassMap["class_map"]
    ObjCImageClass --> CatMap["cat_map"]
    ObjCImageClass --> ProtoMap["prot_map"]
    ClassMap --> ClassEntity["Class Entity"]
    CatMap --> CatEntity["Category Entity"]
    ProtoMap --> ProtoEntity["Protocol Entity"]
    ClassEntity --> MethodList["Base Methods / selectors"]
    ClassEntity --> IvarList["Ivars"]
    ClassEntity --> PropList["Properties"]
```
*Figure 2: Component hierarchy inside `ObjCImage` maps VM addresses to structural metadata entities.*

Sources: `[src/ktool/objc.py:158-175]()`, `[src/ktool/structs.py:18-213]()`

---

## Method Lists, Relative Addressing, and Flags

Method parsing handles standard pointers as well as relative method list flags introduced in newer Mach-O binaries. `src/ktool/objc.py` defines constants such as `RELATIVE_METHOD_FLAG` and `RELATIVE_METHODS_SELECTORS_ARE_DIRECT_FLAG` to interpret compact method lists where offsets are relative to the method structure location rather than absolute virtual memory addresses.

For details on how struct fields mirror the raw binary layout, see [objc2_* Struct Layouts](#3.1.2). For details on how type encodings (such as argument types and return types found in `objc2_meth`) are tokenized and translated into C/C++ type signatures, see [Type Encoding & Struct Reconstruction](#3.1.1).

Sources: `[src/ktool/objc.py:43-47]()`, `[src/ktool/structs.py:66-104]()`

---

# Page: Type Encoding & Struct Reconstruction

# Type Encoding & Struct Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/structs.rst](docs/source/structs.rst)
- [src/ktool/objc.py](src/ktool/objc.py)

</details>



## Purpose and Scope
This page details the Objective-C type encoding parser and struct reconstruction subsystem within `ktool`. Specifically, it covers the `TypeProcessor` tokenizer, the abstract type and structure representations (`Type_Representation` and `Struct_Representation`), and the struct caching mechanisms utilized during header generation [src/ktool/objc.py:38-42]().

---

## Objective-C Type Encodings & Primitive Mapping

The Objective-C runtime encodes method signatures, ivar types, and return values into compact string representations (e.g., `i` for `int`, `@` for `id`, `{CGRect={CGPoint=ff}{CGSize=ff}}` for nested structures). `ktool` maps these primitive encodings using a dictionary lookup table [src/ktool/objc.py:38-41]().

```python
type_encodings = {
    "c": "char", "i": "int", "s": "short", "l": "long", "q": "NSInteger",
    "C": "unsigned char", "I": "unsigned int", "S": "unsigned short",
    "L": "unsigned long", "A": "uint8_t", "Q": "NSUInteger", "f": "float",
    "d": "CGFloat", "b": "BOOL", "@": "id", "B": "BOOL", "v": "void",
    "*": "char *", "#": "Class", ":": "SEL", "?": "unk", "T": "unk"
}
```

Sources: [src/ktool/objc.py:38-41]()

---

## The TypeProcessor Tokenizer & Representations

Complex types—such as pointers, arrays, bitfields, vectors, and nested structs—require lexical analysis beyond simple dictionary lookups. The `TypeProcessor` class tokenizes encoding strings, breaking them down into structured AST-like nodes represented by `Type_Representation` and `Struct_Representation`.

### Natural Language Space to Code Entity Space Bridge

The following diagram maps the high-level conceptual components of type decoding to their corresponding code entities within `ktool`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["ObjC Type Encoding String"] --> B["Tokenization & Lexing"]
        B --> C["Struct Layout Reconstruction"]
        C --> D["Header Generation Cache"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        A_CODE["ObjCImage / Method.types [src/ktool/objc.py:49-143]()"] --> B_CODE["TypeProcessor [src/ktool/objc.py:158-166]()"]
        B_CODE --> C_CODE["Type_Representation / Struct_Representation"]
        C_CODE --> D_CODE["HeaderGenerator Struct Cache"]
    end

    A -.-> A_CODE
    B -.-> B_CODE
    C -.-> C_CODE
    D -.-> D_CODE
```
Sources: [src/ktool/objc.py:49-166]()

---

## Data Flow: Type Parsing & Reconstruction

When an Objective-C class, category, or protocol is parsed from a Mach-O binary, method types and ivar layouts are passed through the type processing pipeline.

```mermaid
graph TD
    E_START["Method / Ivar Encoding String"] --> E_TOKENIZE["TypeProcessor.process()"]
    E_TOKENIZE --> E_CHECK{{"Is Primitive or Pointer?"}}
    E_CHECK -- Yes --> E_MAP["Lookup type_encodings [src/ktool/objc.py:38-41]()"]
    E_CHECK -- No --> E_STRUCT{{"Is Struct / Union?"}}
    E_STRUCT -- Yes --> E_PARSE_STRUCT["Parse Struct Field Defs"]
    E_PARSE_STRUCT --> E_REG_CACHE["Register in Struct Cache"]
    E_MAP --> E_EMIT["Emit C/ObjC Type Signature"]
    E_REG_CACHE --> E_EMIT

    subgraph SourcesRef
        S1["[src/ktool/objc.py:38-42]()"]
    end
```
Sources: [src/ktool/objc.py:38-166]()

---

## Struct Caching & Header Generation Integration

As `ktool` encounters anonymous or inline structures within method signatures and ivar lists, it builds `Struct_Representation` objects. To prevent duplicate definitions and resolve forward declarations correctly during header generation:

1. **Cache Registration**: Reconstructed structs are registered in a context-local struct dictionary managed by `TypeProcessor`.
2. **Dependency Ordering**: Prior to outputting a header file via `HeaderGenerator`, cached structs are topologically sorted or declared via forward declarations (`typedef struct name name;`) to prevent compilation errors in generated C/Objective-C code.
3. **Recursive Resolution**: Nested structs (e.g., rects containing points and sizes) are recursively unpacked, assigning unique identifiers when field names are omitted by the compiler.

Sources: [src/ktool/objc.py:158-175]()

---

# Page: objc2_* Struct Layouts

# objc2_* Struct Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/generator.py](src/ktool/generator.py)
- [src/ktool/structs.py](src/ktool/structs.py)

</details>



This page documents section 3.1.2 of the ktool wiki, focusing on the Objective-C 2.0 runtime structure definitions implemented in `src/ktool/structs.py`. These structures mirror the standard layout used by the modern Apple Objective-C runtime (`objc4`), serving as the underlying blueprint for parsing classes, categories, protocols, methods, instance variables, and properties from Mach-O binary images.

---

## Purpose and Scope

The structures defined in `src/ktool/structs.py` utilize the metaprogramming struct framework provided by `lib0cyn.structs` (similarly to Mach-O load commands and headers). They define the exact byte offsets, types, and fields for runtime entities, enabling `ktool` to unpack raw bytes read from a Mach-O `Slice` into structured Python objects during metadata analysis (`src/ktool/objc.py`).

---

## Core ObjC2 Runtime Structures

All structures inherit from the base `Struct` class supplied by `lib0cyn.structs` [src/ktool/structs.py:15-16] and use platform-aware pointer types like `uintptr_t` to handle both 32-bit and 64-bit address spaces correctly.

### Class and Read-Only Class Data (`_ro`)

*   `objc2_class`: Represents an Objective-C class definition pointing to its metadata, metaclass, method caches, and read-only data (`data` pointer) [src/ktool/structs.py:18-34].
*   `objc2_class_ro`: Represents the read-only class data (`class_ro_t`), containing flags, instance variable layout information, base methods, protocols, ivars, and properties [src/ktool/structs.py:36-64].

```mermaid
classDiagram
    class objc2_class {
        +uintptr_t isa
        +uintptr_t superclass
        +uintptr_t cache
        +uintptr_t vtable
        +uintptr_t info
    }
    class objc2_class_ro {
        +uint32_t flags
        +uint32_t ivar_base_start
        +uint32_t ivar_base_size
        +pad_for_64_bit_only(4) reserved
        +uintptr_t ivar_lyt
        +uintptr_t name
        +uintptr_t base_meths
        +uintptr_t base_prots
        +uintptr_t ivars
        +uintptr_t weak_ivar_lyt
        +uintptr_t base_props
    }
    objc2_class --> objc2_class_ro : "Points to data()"
```
> Diagram 1: Relationship between `objc2_class` and `objc2_class_ro`.

Sources: [src/ktool/structs.py:18-64]()

---

### Methods and Method Lists

Objective-C methods are stored in lists consisting of a header (`objc2_meth_list`) followed by individual entries (`objc2_meth` or relative offset entries depending on the runtime variant).

*   `objc2_meth`: Individual method descriptor containing pointers/offsets to the selector, type encoding string, and implementation (IMP) [src/ktool/structs.py:66-78].
*   `objc2_meth_list_entry`: 32-bit compact method list entry format [src/ktool/structs.py:80-92].
*   `objc2_meth_list`: Method list header specifying entry size and method count [src/ktool/structs.py:94-104].

```mermaid
graph TD
    A["objc2_meth_list"] -->|Contains entrysize & count| B["objc2_meth / objc2_meth_list_entry"]
    B --> C["selector (uintptr_t)"]
    B --> D["types (uintptr_t)"]
    B --> E["imp (uintptr_t)"]
```
> Diagram 2: Method list layout structure.

Sources: [src/ktool/structs.py:66-104]()

---

### Properties and Property Lists

*   `objc2_prop_list`: Property list header containing entry size and count [src/ktool/structs.py:106-116].
*   `objc2_prop`: Individual property descriptor defining the property name and attribute string pointers [src/ktool/structs.py:118-129].

Sources: [src/ktool/structs.py:106-129]()

---

### Protocols and Protocol Lists

*   `objc2_prot_list`: Protocol list wrapper starting with a 64-bit count [src/ktool/structs.py:131-139].
*   `objc2_prot`: Full protocol definition including instance/class method lists, optional methods, properties, and flags [src/ktool/structs.py:141-167].

Sources: [src/ktool/structs.py:131-167]()

---

### Instance Variables (`ivars`)

*   `objc2_ivar_list`: Instance variable list header specifying entry size and count [src/ktool/structs.py:169-179].
*   `objc2_ivar`: Individual ivar descriptor containing offset, name, type encoding, alignment, and size [src/ktool/structs.py:181-194].

Sources: [src/ktool/structs.py:169-194]()

---

### Categories

*   `objc2_category`: Represents an Objective-C category extension, linking methods, protocols, and properties to a target class (`s_class`) [src/ktool/structs.py:196-214].

```mermaid
classDiagram
    class objc2_category {
        +uintptr_t name
        +uintptr_t s_class
        +uintptr_t inst_meths
        +uintptr_t class_meths
        +uintptr_t prots
        +uintptr_t props
    }
```
> Diagram 3: Category runtime struct layout.

Sources: [src/ktool/structs.py:196-213]()

---

# Page: Swift Metadata

# Swift Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/swift.py](src/ktool/swift.py)
- [src/ktool_macho/mach_header.py](src/ktool_macho/mach_header.py)
- [src/ktool_swift/demangle.py](src/ktool_swift/demangle.py)
- [src/ktool_swift/structs.py](src/ktool_swift/structs.py)
- [tests/build.ninja](tests/build.ninja)

</details>



This page documents the Swift metadata parsing subsystem within `ktool`, covering `ktool/swift.py` (`SwiftImage`), the compiled runtime structure definitions in `ktool_swift.structs`, and the symbol demangling logic in `ktool_swift.demangle`. Swift binaries embed rich type metadata (such as nominal type descriptors, field records, and context descriptors) that `ktool` parses to reconstruct classes, structures, and enumerations alongside Objective-C runtime data.

Sources: [src/ktool/swift.py:1-213](), [src/ktool_swift/structs.py:1-204](), [src/ktool_swift/demangle.py:15-45]()

---

## 1. Swift Metadata Structs and Layouts (`ktool_swift.structs`)

The module `src/ktool_swift/structs.py` defines low-level binary structures reflecting the Swift ABI runtime metadata layout. These layouts inherit from `lib0cyn.structs.Struct` and describe offsets, flags, and records used by the compiler to store type information.

*   `ClassDescriptor`: Describes Swift classes, containing fields for flags, parent context, name offset, field descriptor offset, superclass type, and size parameters [src/ktool_swift/structs.py:63-75]().
*   `StructDescriptor`: Describes Swift structs with name, access function, field descriptor, field count, and field offset vector offsets [src/ktool_swift/structs.py:51-60]().
*   `EnumDescriptor`: Describes Swift enums with payload and empty case tracking [src/ktool_swift/structs.py:39-48]().
*   `FieldDescriptor` & `FieldRecord`: Represent aggregated field metadata for nominal types, pointing to mangled type names and field names [src/ktool_swift/structs.py:78-93]().
*   `ContextDescriptorKind`: An `enum.Enum` identifying the specific metadata kind (e.g., `Class = 16`, `Struct = 17`, `Enum = 18`) [src/ktool_swift/structs.py:195-204]().

```mermaid
graph TD
    ContextDescriptorKind["ContextDescriptorKind"] -->|Class=16| ClassDescriptor["ClassDescriptor"]
    ContextDescriptorKind -->|Struct=17| StructDescriptor["StructDescriptor"]
    ContextDescriptorKind -->|Enum=18| EnumDescriptor["EnumDescriptor"]
    
    ClassDescriptor --> FieldDescriptor["FieldDescriptor"]
    StructDescriptor --> FieldDescriptor
    EnumDescriptor --> FieldDescriptor
    
    FieldDescriptor --> FieldRecord["FieldRecord"]

    subgraph "ktool_swift.structs"
    ContextDescriptorKind
    ClassDescriptor
    StructDescriptor
    EnumDescriptor
    FieldDescriptor
    FieldRecord
    end
```
Sources: [src/ktool_swift/structs.py:39-93](), [src/ktool_swift/structs.py:195-204]()

---

## 2. Swift Type Processing Pipeline (`ktool/swift.py`)

`ktool/swift.py` implements parsing logic that turns raw virtual memory reads into high-level Python representations of Swift types.

### Key Classes and Functions

*   `Field`: Represents an individual member of a Swift type with flags, type name, and identifier string [src/ktool/swift.py:38-46]().
*   `_FieldDescriptor`: Reads a `FieldDescriptor` header from an image and iterates over `NumFields` to extract `FieldRecord` entries [src/ktool/swift.py:48-80]().
*   `SwiftStruct`: Parses struct metadata using `StructDescriptor` and `_FieldDescriptor` [src/ktool/swift.py:93-117]().
*   `SwiftClass`: Parses class metadata using `ClassDescriptor`, integrating with `ObjCImage` to resolve Objective-C class interoperability and ivars [src/ktool/swift.py:119-152]().
*   `SwiftEnum`: Parses enum metadata using `EnumDescriptor` [src/ktool/swift.py:154-178]().
*   `SwiftType`: Inspects the context descriptor kind byte at a location to dispatch parsing to `SwiftClass`, `SwiftStruct`, or `SwiftEnum` [src/ktool/swift.py:180-207]().

```mermaid
graph TD
    SwiftImage["SwiftImage.from_image"] --> SwiftType["SwiftType.from_image"]
    SwiftType -->|ContextDescriptorKind.Class| SwiftClass["SwiftClass.from_image"]
    SwiftType -->|ContextDescriptorKind.Struct| SwiftStruct["SwiftStruct.from_image"]
    SwiftType -->|ContextDescriptorKind.Enum| SwiftEnum["SwiftEnum.from_image"]
    
    SwiftClass --> ClassDescriptor["ClassDescriptor"]
    SwiftClass --> FieldDesc["_FieldDescriptor.from_image"]
    SwiftStruct --> StructDescriptor["StructDescriptor"]
    SwiftStruct --> FieldDesc
    SwiftEnum --> EnumDescriptor["EnumDescriptor"]
    SwiftEnum --> FieldDesc

    subgraph "ktool/swift.py"
    SwiftImage
    SwiftType
    SwiftClass
    SwiftStruct
    SwiftEnum
    _FieldDescriptor
    end
```
Sources: [src/ktool/swift.py:38-207]()

---

## 3. Symbol Demangling (`ktool_swift.demangle`)

Swift mangles symbol names to encode module context, type names, and generic arguments. `src/ktool_swift/demangle.py` provides a lightweight, dependency-free proof-of-concept demangler (`demangle`) used to extract project/module names and type names from mangled identifiers [src/ktool_swift/demangle.py:15-45]().

```mermaid
graph LR
    Mangled["MangledName (e.g. _TtC9MyProject9MyClass)"] --> demangle["demangle(name)"]
    demangle --> Project["Project String"]
    demangle --> TypeName["TypeName String"]

    subgraph "ktool_swift.demangle"
    demangle
    end
```
Sources: [src/ktool_swift/demangle.py:15-45]()

---

## 4. Natural Language Space to Code Entity Space Mapping

The following diagram bridges the high-level concept of Swift metadata analysis to the concrete code entities in `ktool`.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Swift Binary Image"] --> B["Binary Descriptors & Metadata"]
    B --> C["Class, Struct, & Enum Types"]
    C --> D["Field & Variable Records"]
    end

    subgraph "Code Entity Space"
    SwiftImage["SwiftImage"] --> SwiftType["SwiftType.from_image"]
    SwiftType --> SwiftClass["SwiftClass"]
    SwiftType --> SwiftStruct["SwiftStruct"]
    SwiftType --> SwiftEnum["SwiftEnum"]
    SwiftClass --> ClassDesc["ClassDescriptor"]
    SwiftStruct --> StructDesc["StructDescriptor"]
    SwiftEnum --> EnumDesc["EnumDescriptor"]
    SwiftClass --> FieldDesc["_FieldDescriptor"]
    SwiftStruct --> FieldDesc
    FieldDesc --> FieldRecord["FieldRecord"]
    end

    A -.-> SwiftImage
    B -.-> ClassDesc
    C -.-> SwiftClass
    D -.-> FieldRecord
```
Sources: [src/ktool/swift.py:48-207](), [src/ktool_swift/structs.py:39-75]()

---

# Page: Code Signing & Entitlements

# Code Signing & Entitlements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/codesign.py](src/ktool/codesign.py)
- [src/ktool_macho/codesign.py](src/ktool_macho/codesign.py)
- [src/ktool_macho/load_commands.py](src/ktool_macho/load_commands.py)
- [tests/src/testent.xml](tests/src/testent.xml)

</details>



## Purpose and Scope

This section documents the code signing and entitlements subsystem within `ktool`, which is responsible for parsing embedded Mach-O code signatures, superblobs, blob index slots, digital requirements, and XML/plist entitlements data [src/ktool/codesign.py:1-75](), [src/ktool_macho/codesign.py:1-68](). The core logic resides in `ktool.codesign.CodesignInfo` and `ktool_macho.codesign`, allowing tools (such as the `ktool cs` command-line utility) to inspect cryptographic signatures and security entitlements embedded inside binary slices.

Sources: [src/ktool/codesign.py:1-75](), [src/ktool_macho/codesign.py:1-68]()

---

## 1. Code Signing Binary Structures

Mach-O code signatures adhere to Apple's Code Signing Blob architecture. A signature begins with a master `SuperBlob`, followed by an array of `BlobIndex` descriptors, which point to individual content blobs (such as code directories, requirements, and entitlements) [src/ktool/codesign.py:30-45](), [src/ktool_macho/codesign.py:38-68]().

### Struct Definitions (`ktool_macho/codesign.py`)

*   **`SuperBlob`**: Represents the container header for the entire code signature payload. It encapsulates an internal `Blob` header and a 32-bit count of index slots [src/ktool_macho/codesign.py:60-68]().
*   **`Blob`**: A generic header structure preceding individual sub-blobs, defining a 32-bit magic number and a 32-bit total length [src/ktool_macho/codesign.py:49-58]().
*   **`BlobIndex`**: An 8-byte index entry specifying the type of slot and the byte offset relative to the start of the `SuperBlob` [src/ktool_macho/codesign.py:38-47]().

| Structure Name | Size (Bytes) | Fields | Description |
| :--- | :--- | :--- | :--- |
| `SuperBlob` | 12 | `blob` (`Blob`), `count` (`uint32_t`) | Master code signing container header [src/ktool_macho/codesign.py:60-68]() |
| `Blob` | 8 | `magic` (`uint32_t`), `length` (`uint32_t`) | Sub-blob header specifying type magic and length [src/ktool_macho/codesign.py:49-58]() |
| `BlobIndex` | 8 | `type` (`uint32_t`), `offset` (`uint32_t`) | Index entry mapping slot type to file offset [src/ktool_macho/codesign.py:38-47]() |

### Magic Constants and Slot Types
The module defines standard Mach-O code signing magics (`CSMAGIC_*`) and slot identifiers (`CSSLOT_*`) [src/ktool_macho/codesign.py:17-36](). Key constants include:
*   `CSMAGIC_EMBEDDED_SIGNATURE = 0xfade0cc0` [src/ktool_macho/codesign.py:20]()
*   `CSSLOT_ENTITLEMENTS = 0x00005` [src/ktool_macho/codesign.py:32]()
*   `CSSLOT_REQUIREMENTS = 0x00002` [src/ktool_macho/codesign.py:29]()

Sources: [src/ktool_macho/codesign.py:1-68]()

---

## 2. Parsing Pipeline and `CodesignInfo`

The `CodesignInfo` class coordinates the extraction of code signing details from a Mach-O image [src/ktool/codesign.py:28-75](). Because code signatures store multi-byte integers in network byte order (big-endian), `ktool` implements an explicit 32-bit endianness swapping utility `swap_32()` [src/ktool/codesign.py:22-25]().

### Data Flow and Parsing Steps

1.  **Locate SuperBlob**: `CodesignInfo.from_image()` reads the `SuperBlob` structure from the `linkedit_data_command` offset (`codesign_cmd.dataoff`) [src/ktool/codesign.py:30-31]().
2.  **Read Slot Indexes**: It iterates through `superblob.count` (after endian-swapping) to parse a sequence of `BlobIndex` structures immediately following the `SuperBlob` [src/ktool/codesign.py:32-45]().
3.  **Evaluate Slot Types**: Each `BlobIndex` type is checked against known slots [src/ktool/codesign.py:46-60]():
    *   If `blob.type == CSSLOT_ENTITLEMENTS`, it reads the entitlement `Blob` header and extracts the embedded XML/plist string [src/ktool/codesign.py:47-53]().
    *   If `blob.type == CSSLOT_REQUIREMENTS`, it extracts the raw requirement byte array [src/ktool/codesign.py:55-60]().

```mermaid
graph TD
    A["LinkeditDataCommand"] -->|dataoff| B["SuperBlob"]
    B -->|SuperBlob.size| C["BlobIndexLoop"]
    C -->|Read BlobIndex| D["SlotTypeCheck"]
    D -->|CSSLOT_ENTITLEMENTS| E["ExtractEntitlementsXML"]
    D -->|CSSLOT_REQUIREMENTS| F["ExtractRequirementsData"]
    E --> G["CodesignInfoInstance"]
    F --> G
    
    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
    end

    subgraph "Natural Language Space"
    A
    end
```
*Figure 1: Natural Language Space to Code Entity Space mapping for code signing parsing.*

Sources: [src/ktool/codesign.py:22-75]()

---

## 3. Entitlement Extraction & CLI Integration

Entitlements are stored as XML plists (similar to `tests/src/testent.xml` [tests/src/testent.xml:1-14]()) inside the entitlement blob. When a user invokes `ktool cs`, the toolkit instantiates `CodesignInfo` and prints or dumps the extracted entitlement plist directly to standard output.

### Entitlement Parsing Flow

```mermaid
sequenceDiagram
    participant CLI as "ktool_script.py"
    participant CI as "CodesignInfo"
    participant MachO as "MachOImage"
    
    CLI->>CI: CodesignInfo.from_image(image, codesign_cmd)
    CI->>MachO: read_struct(codesign_cmd.dataoff, SuperBlob)
    MachO-->>CI: superblob data
    loop For each slot in superblob.count
        CI->>MachO: read_struct(off, BlobIndex)
        MachO-->>CI: blob_index
    end
    CI->>MachO: read_struct(start, Blob)
    MachO-->>CI: ent_blob
    CI->>MachO: read_fixed_len_str(start + Blob.size(), length)
    MachO-->>CI: entitlements XML string
    CI-->>CLI: CodesignInfo (with .entitlements)
```
*Figure 2: Sequence flow of entitlement extraction between CLI, `CodesignInfo`, and `MachOImage`.*

Sources: [src/ktool/codesign.py:28-63](), [tests/src/testent.xml:1-14]()

---

## 4. Error Handling and Edge Cases

If a MachO binary is ad-hoc signed or lacks a `LC_CODE_SIGNATURE` load command, `codesign_cmd` will be `None`, and attempting to parse code signing metadata will raise an attribute error or return empty fields. `CodesignInfo` gracefully initializes default container attributes (`entitlements=None`, `req_dat=None`) to support binaries without full embedded signatures [src/ktool/codesign.py:71-75]().

Sources: [src/ktool/codesign.py:71-75]()

---

# Page: Kernel Caches

# Kernel Caches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/kcache.py](src/ktool/kcache.py)
- [src/lib0cyn/kplistlib.py](src/lib0cyn/kplistlib.py)

</details>



This page documents the kernel cache parsing subsystems implemented in `src/ktool/kcache.py` [src/ktool/kcache.py:1-191]() and the supporting property list decoder in `src/lib0cyn/kplistlib.py` [src/lib0cyn/kplistlib.py:1-1027](). It covers how `ktool` parses monolithic Apple kernel caches (`kernelcache` files), extracts prelinked metadata via embedded property lists, and unpacks both embedded and merged kernel extensions (`kext`s) into isolated `Image` instances.

---

## 1. KernelCache Orchestration (`KernelCache`)

The primary entry point for analyzing kernel caches is the `KernelCache` class [src/ktool/kcache.py:102-137](). It takes a `MachOFile` [src/ktool/kcache.py:104]() representing the kernel binary, loads it via `ktool.load_image` [src/ktool/kcache.py:106](), and orchestrates the extraction of kernel version details, prelink dictionaries, and kernel extensions.

```mermaid
graph TD
    A["MachOFile"] -->| "ktool.load_image" | B["KernelCache.__init__"]
    B --> C["mach_kernel Image"]
    C --> D{"__PRELINK_INFO segment exists?"}
    D -- Yes --> E["_process_prelink_info()"]
    E --> F["kplistlib.readPlistFromBytes"]
    F --> G["Extract version & architecture"]
    D -- No --> G
    G --> H{"__kmod_info exists?"}
    H -- Yes --> I["_process_merged_kexts()"]
    H -- No --> J{"PrelinkExecutableLoadAddr present?"}
    J -- Yes --> K["_process_kexts_from_prelink_info()"]
    I --> L["_process_kexts()"]
    K --> L
```
*Sources: [src/ktool/kcache.py:102-137](), [src/lib0cyn/kplistlib.py:152-158]()*

### Initialization and Metadata Extraction

Upon instantiation, `KernelCache` performs the following initialization steps:
1. Loads the mach kernel binary and enables 64-bit kernel tag stripping if 64-bit [src/ktool/kcache.py:106-110]().
2. Locates the `__PRELINK_INFO` segment and `__info` section to extract the embedded XML property list via `_process_prelink_info()` [src/ktool/kcache.py:115-116]().
3. Parses version strings from the kernel symbol data and version section (`@(#)VERSION:`) to determine the release type, architecture, and SoC [src/ktool/kcache.py:121-128]().
4. Invokes kext processing pipelines depending on whether the kernel contains merged kmod structures or prelink dictionary entries [src/ktool/kcache.py:129-136]().

Sources: [src/ktool/kcache.py:102-137]()

---

## 2. Kernel Extension Models (`Kext`, `EmbeddedKext`, `MergedKext`, `kmod_info_64`)

Kernel extensions within a kernel cache are represented through a class hierarchy rooted at `Kext` [src/ktool/kcache.py:38-56](). Depending on the kernel packaging variant, kexts are instantiated either as `EmbeddedKext` [src/ktool/kcache.py:57-69]() or `MergedKext` [src/ktool/kcache.py:71-101]().

```mermaid
graph TD
    subgraph "Kext Hierarchy"
    K["Kext"] --> EK["EmbeddedKext"]
    K --> MK["MergedKext"]
    end

    subgraph "Structures"
    KM["kmod_info_64"]
    end

    MK -->| "uses" | KM
    EK -->| "reads vm bytes" | IMG["Kernel Image"]
    MK -->| "bootstraps MachOImageHeader" | MI["MachOImageHeader.from_image"]
```
*Sources: [src/ktool/kcache.py:25-101]()*

### Class Definitions and Roles

- **`kmod_info_64`**: A `Struct` subclass [src/ktool/kcache.py:25-36]() defining the layout of kernel module information headers (`kmod_info`), tracking fields like `next_addr`, `id`, `name`, `version`, `address`, and `size`.
- **`Kext`**: Base container holding metadata fields (`name`, `version`, `start_addr`, `prelink_info`) [src/ktool/kcache.py:38-56]().
- **`EmbeddedKext`**: Extracts kext binaries directly from the kernel image utilizing prelink load addresses and sizes specified in the prelink plist (`_PrelinkExecutableLoadAddr`, `_PrelinkExecutableSize`) [src/ktool/kcache.py:57-69](). It creates an in-memory `BytesIO` backing file and loads it as an independent `Image` [src/ktool/kcache.py:65-68]().
- **`MergedKext`**: Handles kexts linked directly into the kernel binary text/data segments. It parses `kmod_info` structs [src/ktool/kcache.py:72](), computes file base addresses, constructs a `MachOImageHeader` [src/ktool/kcache.py:88](), and executes `MachOImageLoader._parse_load_commands()` and `MachOImageLoader._process_image()` to fully parse the kext image [src/ktool/kcache.py:94-96]().

Sources: [src/ktool/kcache.py:25-101]()

---

## 3. Prelink Information & Plist Decoding (`kplistlib`)

The `__PRELINK_INFO` segment contains an XML property list detailing all bundled kext bundles and their dependencies. `KernelCache._process_prelink_info()` reads this section from virtual memory [src/ktool/kcache.py:161-169]() and parses it using `lib0cyn.kplistlib` [src/lib0cyn/kplistlib.py:1-51]().

```mermaid
sequenceDiagram
    participant KC as KernelCache
    participant IMG as mach_kernel Image
    participant PL as kplistlib

    KC->>IMG: Read __PRELINK_INFO / __info (vm=True)
    IMG-->>KC: Raw plist XML bytes
    KC->>PL: readPlistFromBytes(prelink_info_dat)
    PL-->>KC: Parsed plist dictionary
    KC->>KC: Populate self.prelink_info
```
*Sources: [src/ktool/kcache.py:161-169](), [src/lib0cyn/kplistlib.py:152-158]()*

### `kplistlib` Modifications

`src/lib0cyn/kplistlib.py` is a modified derivation of Python's standard `plistlib` (Python 3.7 codebase) tailored for reverse-engineering environments [src/lib0cyn/kplistlib.py:1-9](). Key adjustments include:
- Robust integer reading logic to support empty values and malformed hex strings often encountered in Apple prelink plists [src/lib0cyn/kplistlib.py:7-9]().
- Compatibility shims (`readPlist`, `readPlistFromBytes`, `writePlist`, `writePlistToBytes`) for legacy API usage [src/lib0cyn/kplistlib.py:91-168]().

Sources: [src/lib0cyn/kplistlib.py:1-168](), [src/ktool/kcache.py:161-169]()

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/generator.py](src/ktool/generator.py)
- [src/ktool/headers.py](src/ktool/headers.py)
- [src/ktool/structs.py](src/ktool/structs.py)

</details>



## Purpose and Scope

The output generation subsystem in `ktool` is responsible for translating parsed binary representations, metadata structures, and runtime images back into human-readable or build-compatible formats. This includes reconstructing Objective-C interface headers (`.h`), generating Text-Based Stub (`.tbd`) files for SDK linking, bundling separate Mach-O slices into multi-architecture fat binaries, and serializing internal state to JSON. 

Because this is a parent page, this document provides a high-level overview of the architectural components involved in output generation. For comprehensive technical details, consult the child pages:
- [Header Generation](#4.1)
- [TBD Stubs and Fat Binaries](#4.2)

```mermaid
graph TD
    Image["Image (ktool.loader:Image)"] --> ObjCImage["ObjCImage (ktool.objc:ObjCImage)"]
    ObjCImage --> HeaderGen["HeaderGenerator (ktool.headers:HeaderGenerator)"]
    ObjCImage --> TBDGen["TBDGenerator (ktool.generator:TBDGenerator)"]
    SliceList["List[Slice] (ktool.macho:Slice)"] --> FatGen["FatMachOGenerator (ktool.generator:FatMachOGenerator)"]
    HeaderGen --> TypeRes["TypeResolver (ktool.headers:TypeResolver)"]
    HeaderGen --> StructH["StructHeader (ktool.headers:StructHeader)"]
```
Sources: `[src/ktool/headers.py:139-165](), [src/ktool/generator.py:25-115]()`

---

## 4.1 Header Generation Overview

Objective-C header generation takes raw binary metadata extracted by `ObjCImage` and reconstructs standard class, category, protocol, and structure declarations. The core orchestrator is `HeaderGenerator`, which iterates through classes (`objc_image.classlist`), categories (`objc_image.catlist`), and protocols (`objc_image.protolist`) to instantiate file-specific header objects `[src/ktool/headers.py:139-165]()`.

Dependency resolution and forward declarations are handled by `TypeResolver`, which inspects image import symbols (`SymbolType.CLASS`) to determine which framework or library an external type originates from `[src/ktool/headers.py:79-137]()`. Additionally, `StructHeader` scans cached structures within the type processor to emit a dedicated structure definition header `[src/ktool/headers.py:167-172]()`.

For details on individual header classes, type resolution rules, umbrella headers, and HTML syntax highlighting using Pygments (`HeaderUtils`), see [Header Generation](#4.1).

```mermaid
graph TD
    ObjCImageEntity["ObjCImage (ktool.objc:ObjCImage)"] --> HeaderGenObj["HeaderGenerator (ktool.headers:HeaderGenerator)"]
    HeaderGenObj --> ClassHeader["Header (Class)"]
    HeaderGenObj --> CatHeader["CategoryHeader"]
    HeaderGenObj --> ProtoHeader["ProtocolHeader"]
    HeaderGenObj --> UmbrellaHeader["UmbrellaHeader"]
    HeaderGenObj --> StructHeaderObj["StructHeader"]
    HeaderGenObj --> TypeResolverObj["TypeResolver (ktool.headers:TypeResolver)"]
```
Sources: `[src/ktool/headers.py:79-165]()`

---

## 4.2 TBD Stubs and Fat Binaries Overview

Beyond source-level header reconstruction, `ktool` supports generating build artifacts such as TAPI Text-Based Stubs (`.tbd`) and multi-architecture FAT binaries.

- **TBD Generation**: `TBDGenerator` inspects an `Image` object's export trie, symbol table, and allowed clients, compiling them into a dictionary layout (`.dict`) that mirrors TAPI YAML format specifications `[src/ktool/generator.py:25-82]()`.
- **Fat Binary Assembly**: `FatMachOGenerator` takes a collection of `Slice` objects, computes required slice alignments and file offsets, builds the `fat_header` and `fat_arch` structs, and combines raw slice data into a unified multi-architecture Mach-O binary `[src/ktool/generator.py:88-162]()`.

For details on dictionary serialization, slice alignment math, and binary combining utilities, see [TBD Stubs and Fat Binaries](#4.2).

```mermaid
graph TD
    TargetImage["Image (ktool.loader:Image)"] --> TBDGenEntity["TBDGenerator (ktool.generator:TBDGenerator)"]
    TBDGenEntity --> TBDDict["TBD Dictionary (.dict)"]
    
    SliceCollection["List[Slice] (ktool.macho:Slice)"] --> FatGenEntity["FatMachOGenerator (ktool.generator:FatMachOGenerator)"]
    FatGenEntity --> FatHeaderObj["fat_header & fat_arch (ktool_macho.structs)"]
    FatGenEntity --> CombinedBinary["Combined Fat Binary Bytes"]
```
Sources: `[src/ktool/generator.py:25-162]()`

---

# Page: Header Generation

# Header Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/headers.py](src/ktool/headers.py)

</details>



## Purpose and Scope

The header generation subsystem in `ktool` is responsible for reconstructing readable Objective-C header files (`.h`) from parsed binary metadata (`ObjCImage`). It analyzes classes, categories, protocols, properties, and methods, resolves external dependencies into appropriate framework imports, and formats output for both standard text and HTML viewing with syntax highlighting. The primary orchestrators for this subsystem are `HeaderGenerator`, `TypeResolver`, and `HeaderUtils`, all defined within `[src/ktool/headers.py:1-172]()`.

---

## Core Components and Implementation

### HeaderGenerator
`HeaderGenerator` serves as the primary coordination engine for header file creation. Initialized with an `ObjCImage`, it iterates through the image's classes, categories, and protocols to construct individual header objects and bundles them alongside an umbrella header and a struct definitions header `[src/ktool/headers.py:139-165]`.

*   **Classes**: Maps each `objc_class` in `objc_image.classlist` to a dedicated `Header` instance `[src/ktool/headers.py:146-147]`.
*   **Categories**: Maps each `objc_cat` in `objc_image.catlist` with a valid class name to a `CategoryHeader` `[src/ktool/headers.py:148-150]`.
*   **Protocols**: Maps each `objc_proto` in `objc_image.protolist` to a `ProtocolHeader` `[src/ktool/headers.py:151-152]`.
*   **Umbrella & Structs**: Generates an `UmbrellaHeader` for the image and a `StructHeader` parsing types from the type processor `[src/ktool/headers.py:154-165]`.

Sources: `[src/ktool/headers.py:139-165]()`

### TypeResolver
`TypeResolver` resolves external type references to their corresponding framework headers or import paths by inspecting the binary's import symbols (`SymbolType.CLASS`) `[src/ktool/headers.py:79-98]`.

*   Maintains a `classmap` linking class names to import symbols (`sym`) `[src/ktool/headers.py:90-95]`.
*   Checks local classes and protocols to determine whether a referenced type is locally defined or external `[src/ktool/headers.py:116-123]`.
*   Queries `objc_image.image.linked_images` using import ordinals to locate the installation name of the framework supplying the dependency `[src/ktool/headers.py:124-133]`.

Sources: `[src/ktool/headers.py:79-137]()`

```mermaid
title "Header Generation Architecture: Natural Language to Code Entities"
graph TD
    subgraph "Natural Language Concepts"
        NC1["Mach-O Objective-C Image"]
        NC2["Class Dependency Resolution"]
        NC3["Structured Header Output"]
    end

    subgraph "Code Entity Space"
        CE1["ObjCImage" --> "src/ktool/objc.py"]
        CE2["HeaderGenerator" --> "src/ktool/headers.py:139"]
        CE3["TypeResolver" --> "src/ktool/headers.py:79"]
        CE4["Header / CategoryHeader / ProtocolHeader" --> "src/ktool/headers.py:146"]
        CE5["UmbrellaHeader & StructHeader" --> "src/ktool/headers.py:160"]
    end

    NC1 --> CE1
    CE1 --> CE2
    NC2 --> CE3
    CE2 --> CE3
    CE2 --> CE4
    CE2 --> CE5
    NC3 --> CE4
    NC3 --> CE5

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[src/ktool/headers.py:79-165]`, `[src/ktool/objc.py:1-1]`

---

## Output Formatting and HTML Utilities

`HeaderUtils` provides static methods to prepend standard banner comments containing `ktool` versioning, platform information, minimum OS versions, and SDK versions to generated files `[src/ktool/headers.py:30-77]`.

*   `HeaderUtils.header_head(image)` constructs plain-text header comments with metadata extracted from the `Image` object `[src/ktool/headers.py:58-76]`.
*   `HeaderUtils.header_head_html(image)` produces HTML-wrapped wrappers embedding Pygments markup divs and anchor references to the `ktool` repository alongside platform specs `[src/ktool/headers.py:33-52]`.
*   Integrates with `pygments` (utilizing `ObjectiveCLexer` when available) to output syntax-highlighted artifacts `[src/ktool/headers.py:22-28]`.

Sources: `[src/ktool/headers.py:30-77]()`

```mermaid
title "Header Generation Data Flow"
graph TD
    OI["ObjCImage"] --> HG["HeaderGenerator"]
    HG --> TR["TypeResolver"]
    TR --> IMPS["Binary Imports & Linked Images"]
    HG --> CLS["Header"]
    HG --> CAT["CategoryHeader"]
    HG --> PROT["ProtocolHeader"]
    HG --> UMB["UmbrellaHeader"]
    HG --> STR["StructHeader"]
    
    HU["HeaderUtils"] --> HT["header_head / header_head_html"]
    HT --> OUT["Final Highlighted / Plain Headers"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[src/ktool/headers.py:30-165]()`

---

# Page: TBD Stubs and Fat Binaries

# TBD Stubs and Fat Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/generator.py](src/ktool/generator.py)
- [src/ktool/structs.py](src/ktool/structs.py)
- [src/ktool/util.py](src/ktool/util.py)
- [tests/src/libSystem.tbd](tests/src/libSystem.tbd)

</details>



## Purpose and Scope
This section details the output generation subsystems responsible for reconstructing Apple Text-Based Stub (`.tbd`) files and multi-architecture Fat Mach-O binaries. Specifically, it covers the dictionary layout construction performed by `TBDGenerator`, the TAPI YAML serialization executed by `TapiYAMLWriter`, and the slice alignment, offset calculation, and header generation handled by `FatMachOGenerator`.

Sources: `[src/ktool/generator.py:25-162](), [src/ktool/util.py:190-215]()`

---

## 1. TBD (Text-Based Stub) Generation & Serialization

The Text-Based Stub subsystem translates a parsed `Image` model into a structured Python dictionary that conforms to Apple's TAPI (Text-Based API) format, which is then serialized into valid YAML text.

### `TBDGenerator` Architecture
`TBDGenerator` takes an `Image` instance (and an optional `ObjCImage`) and constructs a TAPI v1/v4 compatible dictionary representation `[src/ktool/generator.py:25-45]()`. 

The core generation method `TBDGenerator._generate_dict()` traverses the image exports [src/ktool/generator.py:46-83]():
1. Assigns default target architectures (`armv7`, `armv7s`, `arm64`, `arm64e`) when general generation is enabled [src/ktool/generator.py:53-54]().
2. Extracts the install name from `self.image.dylib.install_name` [src/ktool/generator.py:56]().
3. Categorizes symbols in `self.image.exports` into standard functions (`SymbolType.FUNC`), Objective-C classes (`SymbolType.CLASS`), and instance variables (`SymbolType.IVAR`) [src/ktool/generator.py:69-79]().
4. Appends allowed clients if present in `self.image.allowed_clients` [src/ktool/generator.py:62-63]().

Sources: `[src/ktool/generator.py:25-83]()`

### `TapiYAMLWriter` Serialization
Once `TBDGenerator` populates its `.dict` attribute, `TapiYAMLWriter.write_out()` converts the dictionary into a formatted YAML text block complete with Pygments terminal syntax highlighting (`YamlLexer`) [src/ktool/util.py:190-204](). Helper methods such as `TapiYAMLWriter.serialize_export_arch()` recursively format nested structures like architectures, allowed clients, symbols, Objective-C classes, and ivars [src/ktool/util.py:206-215]().

Sources: `[src/ktool/util.py:190-215]()`

```mermaid
graph TD
    Image["Image"] -->|passes instance| TBDGen["TBDGenerator._generate_dict()"]
    TBDGen -->|extracts symbols| ExportList["export_dict (symbols, classes, ivars)"]
    ExportList -->|builds dict| TBDDict["TBDGenerator.dict"]
    TBDDict -->|serialized by| Writer["TapiYAMLWriter.write_out()"]
    Writer -->|highlights via YamlLexer| YAMLOutput["Highlighted .tbd YAML String"]

    subgraph Code Entity Space
        TBDGen
        ExportList
        TBDDict
        Writer
    end

    Sources: ["src/ktool/generator.py:25-83", "src/ktool/util.py:190-215"]
```
Sources: `[src/ktool/generator.py:25-83](), [src/ktool/util.py:190-215]()`

---

## 2. Fat Binary Reconstruction & Slice Alignment

When dealing with multi-architecture Mach-O files (Fat binaries), `FatMachOGenerator` stitches individual `Slice` objects together into a single unified binary container with a valid `fat_header` and array of `fat_arch` entries.

### `FatMachOGenerator` Pipeline
Initialized with a collection of `Slice` objects, `FatMachOGenerator` computes architectural offsets, sizes, and alignment padding [src/ktool/generator.py:88-115]():

1. **Slice Iteration**: For each `Slice`, `FatMachOGenerator._fat_arch_for_slice()` loads the slice using `MachOImageLoader.load()` to inspect its `cpu_type` and `cpu_subtype` [src/ktool/generator.py:97-128]().
2. **Alignment & Sizing**: If a slice belongs to a multi-slice container, existing size and alignment attributes from `fat_slice.arch_struct` are used [src/ktool/generator.py:130-133](). For single-slice files, file sizes are measured from the underlying file descriptor, and alignment directives are derived based on target `cpu_type` (e.g., page size alignment for ARM64) [src/ktool/generator.py:135-150]().
3. **Offset Calculation**: Offsets are aligned sequentially, ensuring that each slice starts at a boundary conforming to its alignment constraint (`align = pow(2, align_directive)`) without overlapping the preceding slice [src/ktool/generator.py:151-162]().
4. **Header Construction**: A big-endian `fat_header` (`\xCA\xFE\xBA\xBE`) is packed alongside individual `fat_arch` structs containing CPU descriptors, file offsets, sizes, and alignment values [src/ktool/generator.py:102-114]().

Sources: `[src/ktool/generator.py:88-162]()`

```mermaid
graph TD
    Slices["List[Slice]"] -->|iterates over| FatGen["FatMachOGenerator.__init__()"]
    FatGen -->|calls helper| ArchFn["FatMachOGenerator._fat_arch_for_slice()"]
    ArchFn -->|loads via| Loader["MachOImageLoader.load()"]
    ArchFn -->|computes alignment/offset| FatArchStruct["fat_arch_for_slice (namedtuple)"]
    FatGen -->|packs binary header| FatHead["fat_header (0xCAFEBABE)"]
    FatGen -->|packs structures| FatArchEntries["fat_arch Entries"]
    FatHead & FatArchEntries -->|produces| BinaryBytes["self.fat_head (Bytearray)"]

    subgraph Code Entity Space
        FatGen
        ArchFn
        Loader
        FatArchStruct
    end

    Sources: ["src/ktool/generator.py:88-163"]
```
Sources: `[src/ktool/generator.py:88-162]()`

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/ktool.py](src/ktool/ktool.py)
- [src/ktool/ktool_script.py](src/ktool/ktool_script.py)
- [src/ktool/window.py](src/ktool/window.py)

</details>



## Purpose and Scope

The `ktool` framework provides three distinct user-facing interfaces built atop its core parsing and analysis pipeline: a programmatic Public Python API for integration into scripts and external tooling, a robust Command Line Interface (CLI) for batch processing and automated tasks, and an interactive Terminal User Interface (TUI) for manual reverse engineering. 

This page provides a high-level overview of these entry points and their architectural relationships. For deep technical details, refer to the respective child pages:
- Public Python API: For details, see [Public Python API (ktool.py)](#5.1)
- Command Line Interface: For details, see [Command Line Interface](#5.2)
- Terminal GUI: For details, see [Terminal GUI (window.py)](#5.3)

Sources: `src/ktool/ktool.py:1-40`, `src/ktool/ktool_script.py:1-50`, `src/ktool/window.py:1-80`

---

## Overview of Front-Ends and Entry Points

The user interfaces act as entry points that translate user intentions or script calls into invocations of `ktool`'s loading, parsing, and generator subsystems. 

```mermaid
graph TD
    sub0["User Interfaces"] --> sub1["Public Python API"]
    sub0 --> sub2["Command Line Interface"]
    sub0 --> sub3["Terminal GUI"]
    
    sub1 -->|"Calls"| code1["src/ktool/ktool.py"]
    sub2 -->|"Invokes"| code2["src/ktool/ktool_script.py"]
    sub3 -->|"Renders via Curses"| code3["src/ktool/window.py"]
    
    code1 --> core["MachOImageLoader / ObjCImage / Generators"]
    code2 --> core
    code3 --> core
```
*Figure 1: Natural Language Space to Code Entity Space mapping user interfaces to their underlying implementation files.*

Sources: `src/ktool/ktool.py:40-183`, `src/ktool/ktool_script.py:165-197`, `src/ktool/window.py:29-50`

---

## 5.1 Public Python API (`ktool.py`)

The Public Python API standardizes interactions with `ktool` via a set of high-level functions [src/ktool/ktool.py:5-9] that abstract away internal parser structures, slice handling, and memory mapping. 

Key functions exposed in this module include:
- `load_macho_file()`: Initializes a `MachOFile` from a binary stream [src/ktool/ktool.py:40-60].
- `load_image()`: Dispatches to `MachOImageLoader` to yield a fully-parsed `Image` [src/ktool/ktool.py:75-106].
- `load_objc_metadata()` and `load_swift_metadata()`: Extracts Objective-C and Swift language runtimes [src/ktool/ktool.py:141-156].
- `generate_headers()` and `generate_text_based_stub()`: Produces C/ObjC header dictionaries and TBD/YAML manifests [src/ktool/ktool.py:158-181].
- `macho_verify()` and `macho_combine()`: Validates file integrity and combines multiple slices into fat binaries [src/ktool/ktool.py:108-138, 183].

For details, see [Public Python API (ktool.py)](#5.1).

Sources: `src/ktool/ktool.py:40-183`

---

## 5.2 Command Line Interface (`ktool_script.py`)

The CLI entry point is structured around an argument parser with global options (logging levels, color toggles, memory-mapping flags) and numerous subcommand handlers [src/ktool/ktool_script.py:165-197]. 

```mermaid
graph TD
    cli["Command Line Entrypoint src/ktool/ktool_script.py:main()"] --> subcmd["Subcommands"]
    subcmd --> openCmd["open (GUI)"]
    subcmd --> jsonCmd["json (Serialize)"]
    subcmd --> csCmd["cs (CodeSign)"]
    subcmd --> kcacheCmd["kcache (Kernel Cache)"]
    subcmd --> others["dump / symbols / info / insert / edit / lipo"]
```
*Figure 2: CLI Command Dispatch Structure bridging natural language invocation to `ktool_script.py` subcommand handlers.*

Supported subcommands include binary inspection (`dump`, `json`, `symbols`, `info`), manipulation (`insert`, `edit`, `lipo`), container analysis (`kcache`, `cs`), and launching the interactive TUI (`open`) [src/ktool/ktool_script.py:165-197].

For details, see [Command Line Interface](#5.2).

Sources: `src/ktool/ktool_script.py:165-197`

---

## 5.3 Terminal GUI (`window.py`)

The terminal GUI provides an interactive, curses-based [src/ktool/window.py:29] environment for browsing Mach-O binaries, inspecting Objective-C classes, and navigating symbols. 

It implements an object-oriented abstraction over standard low-level curses routines, avoiding cryptic coordinate handling via a custom layout hierarchy (`KToolScreen`, sidebar and main view panes, and overlay components) [src/ktool/window.py:18-50]. Content is populated asynchronously or synchronously via loaders such as `KToolMachOLoader` and `KToolKernelCacheLoader`.

For details, see [Terminal GUI (window.py)](#5.3).

Sources: `src/ktool/window.py:18-50`

---

# Page: Public Python API (ktool.py)

# Public Python API (ktool.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/__init__.py](src/ktool/__init__.py)
- [src/ktool/ktool.py](src/ktool/ktool.py)

</details>



## Purpose and Scope

The `ktool.py` module (`src/ktool/ktool.py:1-195`()) serves as the primary outward-facing programmatic interface for the `ktool` package. It provides a clean, standardized abstraction layer over internal engine components (`ktool.loader`, `ktool.macho`, `ktool.objc`, etc.), allowing external scripts and front-ends to interact with Mach-O binaries, Objective-C runtimes, and Swift metadata without depending on internal implementation details.

---

## File and Image Loading APIs

The loading subsystem transforms raw file handles, memory buffers, or structural wrappers into parsed image models ready for analysis or mutation.

### `load_macho_file`
`load_macho_file(fp: Union[SlicedBackingFile, BinaryIO, BytesIO], use_mmaped_io=False) -> MachOFile` [src/ktool/ktool.py:40-60]()
- Accepts a binary stream, memory buffer, or sliced file representation.
- Handles `BytesIO` and `SlicedBackingFile` normalization by copying or re-allocating memory streams if necessary.
- Instantiates and returns a `MachOFile` object representing either a FAT (multi-architecture) or THIN (single-architecture) binary [src/ktool/ktool.py:60]().

### `load_image`
`load_image(fp: ..., slice_index=0, load_symtab=True, load_imports=True, load_exports=True, use_mmaped_io=True, force_misaligned_vm=False) -> Image` [src/ktool/ktool.py:75-106]()
- Accepts a wide variety of inputs: bare files, `MachOFile` instances, `Slice` objects, `BytesIO`, or `SlicedBackingFile` [src/ktool/ktool.py:75]().
- Resolves the appropriate architecture `Slice` using `slice_index` [src/ktool/ktool.py:89-102]().
- Delegates parsing to `MachOImageLoader.load(...)` to construct the comprehensive `Image` model containing segments, sections, symbols, and fixups [src/ktool/ktool.py:104-105]().

### `reload_image`
`reload_image(image: Image) -> Image` [src/ktool/ktool.py:63-72]()
- Re-reads and re-loads an `Image` from its underlying `image.slice` to properly update internal representations following binary patches or modifications [src/ktool/ktool.py:70-72]().

```mermaid
graph TD
    Input["BinaryIO / BytesIO / Slice"] -->|load_macho_file| MachOFileObj[MachOFile]
    MachOFileObj -->|Extract Slice| SliceObj[Slice]
    SliceObj -->|load_image| ImageObj["Image (MachOImageLoader)"]
    ImageObj -->|reload_image| ImageObj
```
*Sources: `src/ktool/ktool.py:40-106`()*

---

## Runtime Metadata Parsing APIs

Once a base `Image` is loaded, high-level language runtimes can be unpacked using specialized metadata loaders.

### `load_objc_metadata`
`load_objc_metadata(image: Image) -> ObjCImage` [src/ktool/ktool.py:141-151]()
- Checks for chained fixups; if present, resolves rebases in-memory via a temporary `BytesIO` buffer before parsing [src/ktool/ktool.py:142-150]().
- Invokes `ObjCImage.from_image(image)` to extract Objective-C classes, categories, protocols, methods, ivars, and properties [src/ktool/ktool.py:151]().

### `load_swift_metadata`
`load_swift_metadata(objc_image: ObjCImage) -> SwiftImage` [src/ktool/ktool.py:154-155]()
- Takes a loaded `ObjCImage` and extracts Swift reflection metadata, type descriptors, and protocol conformances via `SwiftImage.from_image(objc_image)` [src/ktool/ktool.py:155]().

```mermaid
graph TD
    ImageObj["Image"] -->|load_objc_metadata| ObjCImageObj["ObjCImage"]
    ObjCImageObj -->|load_swift_metadata| SwiftImageObj["SwiftImage"]
```
*Sources: `src/ktool/ktool.py:141-155`()*

---

## Code and Stub Generation APIs

`ktool.py` exposes generators to translate parsed binary structures back into C/Objective-C headers or TBD (Text-Based Stub) YAML files.

### `generate_headers`
`generate_headers(objc_image: ObjCImage, sort_items=False, forward_declare_private_imports=False) -> Dict[str, Header]` [src/ktool/ktool.py:158-175]()
- Optionally sorts classes and protocol members alphabetically by signature or name if `sort_items=True` [src/ktool/ktool.py:162-170]().
- Wraps `HeaderGenerator` to produce a dictionary mapping header filenames to `Header` objects [src/ktool/ktool.py:171-175]().

### `generate_text_based_stub`
`generate_text_based_stub(image: Image, compatibility=True) -> str` [src/ktool/ktool.py:178-181]()
- Utilizes `TBDGenerator` to extract exported symbols and compatibility information [src/ktool/ktool.py:179]().
- Serializes the resulting dictionary into a YAML-formatted TBD stub string via `TapiYAMLWriter.write_out(...)` [src/ktool/ktool.py:180]().

*Sources: `src/ktool/ktool.py:158-181`()*

---

## Verification and Combination Utilities

### `macho_verify`
`macho_verify(fp: Union[BinaryIO, MachOFile, Slice, Image]) -> None` [src/ktool/ktool.py:108-139]()
- Temporarily enables strict malformation checks by unsetting `ignore.MALFORMED` [src/ktool/ktool.py:118-121]().
- Loads all architecture slices for the provided file or image object to verify structural integrity, raising `MalformedMachOException` on corruption [src/ktool/ktool.py:123-138]().

### `macho_combine`
`macho_combine(slices: List[Slice]) -> BytesIO` [src/ktool/ktool.py:183-194]()
- Combines multiple architecture `Slice` objects into a single FAT Mach-O binary buffer using `FatMachOGenerator` [src/ktool/ktool.py:183-194]().

```mermaid
graph TD
    API["PublicAPI (ktool.py)"] -->|load_image| MachOImageLoader["ktool.loader.MachOImageLoader"]
    API -->|load_objc_metadata| ObjCImage["ktool.objc.ObjCImage"]
    API -->|generate_headers| HeaderGenerator["ktool.headers.HeaderGenerator"]
    API -->|generate_text_based_stub| TBDGenerator["ktool.generator.TBDGenerator"]
    API -->|macho_verify| Image["ktool.image.Image"]
```
*Sources: `src/ktool/ktool.py:40-195`()*

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ktool.1](docs/ktool.1)
- [src/ktool/ktool_script.py](src/ktool/ktool_script.py)

</details>



## Purpose and Scope

The Command Line Interface (CLI) of `ktool` is anchored by `src/ktool/ktool_script.py` [src/ktool/ktool_script.py:1-197](). It serves as the primary terminal-based frontend for static Mach-O binary analysis, metadata dumping, header generation, fat binary manipulation, code sign inspection, and terminal GUI invocation. This subsystem parses user arguments using Python's standard `argparse` library, configures global analysis parameters, validates argument constraints, and dispatches execution to specialized command handlers.

Sources: `src/ktool/ktool_script.py:1-197](), [docs/ktool.1:1-91()`

---

## Main Entry Point and Global Configuration (`main()`)

The execution begins in `main()`, which initializes the root `ArgumentParser`, registers global flags, sets up subparsers, and executes the dispatched function handler [src/ktool/ktool_script.py:165-177]().

```mermaid
graph TD
    A["CLI Entry Point: main()"] --> B["ArgumentParser Initialization"]
    B --> C["Register Global Flags (-v, --mmap, -c, -f, etc.)"]
    C --> D["Check for Updates: check_for_update()"]
    D --> E["Parse Arguments: parser.parse_args()"]
    E --> F["Dispatch to Subcommand Handler: args.func()"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: CLI Execution and Dispatch Pipeline bridging user invocation to internal command handlers.*

Sources: `[src/ktool/ktool_script.py:66-78](), [src/ktool/ktool_script.py:165-177()`

### Global Flags
`main()` configures several persistent flags that modify the global runtime state of `ktool` before any file processing occurs:
* `--bench`: Enables performance benchmarking routines [src/ktool/ktool_script.py:168]().
* `--membench`: Enables memory usage profiling [src/ktool/ktool_script.py:169]().
* `-v`: Sets the logging verbosity level (`LogLevel`) [src/ktool/ktool_script.py:38](), [src/ktool/ktool_script.py:170]().
* `-c`: Disables ANSI color output (`no_color`) [src/ktool/ktool_script.py:171]().
* `-f`: Forces loading of malformed or unrecognized file types (`force_load`) [src/ktool/ktool_script.py:172]().
* `-V`: Queries and prints the package version (`get_vers`) [src/ktool/ktool_script.py:173]().
* `--mmap`: Enables memory-mapped I/O (`MMAP_ENABLED`) for efficient binary reading [src/ktool/ktool_script.py:174]().

### Version Checking and Error Management
Prior to parsing, or asynchronously, `check_for_update()` contacts the PyPI JSON endpoint (`https://pypi.org/pypi/k2l/json`) to check if a newer version of `k2l` is available [src/ktool/ktool_script.py:66-78](). 

Errors encountered during CLI execution are categorized via the `KToolError` enumeration [src/ktool/ktool_script.py:80-85]():
* `ArgumentError` (1)
* `FiletypeError` (2)
* `MalformedMachOError` (3)
* `ProcessingError` (4)

The utility function `exit_with_error(error: KToolError, msg)` formats error output to `stderr` and terminates the process with the corresponding integer status code [src/ktool/ktool_script.py:87-90](). Argument validation is enforced using `require_args()`, which checks for mandatory arguments or mutual exclusivity requirements and prints subcommand documentation if validation fails [src/ktool/ktool_script.py:122-164]().

Sources: `[src/ktool/ktool_script.py:66-164()`

---

## Subcommand Architecture and Dispatch

Subcommands are registered using `parser.add_subparsers()` [src/ktool/ktool_script.py:178](). Each subcommand maps to a specific operation class (such as `MachOFileCommands`) and binds an execution function via `set_defaults(func=...)` [src/ktool/ktool_script.py:180-195]().

```mermaid
graph TD
    subgraph "ArgumentParser Dispatch"
        A["main()"] --> B["subparsers.add_parser()"]
    end
    subgraph "Subcommand Handlers"
        B --> C["open: KToolScreen"]
        B --> D["json: serialize()"]
        B --> E["dump: HeaderGenerator / TBDGenerator"]
        B --> F["info / list / symbols: Metadata Inspection"]
        B --> G["lipo: FatMachOGenerator"]
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Subcommand routing structure mapping user inputs to underlying generation and inspection modules.*

Sources: `[src/ktool/ktool_script.py:165-197()`

### Core Subcommands Overview

| Subcommand | Purpose | Key Arguments / Flags |
| :--- | :--- | :--- |
| `open` | Launches the terminal-based GUI (`KToolScreen`) | `filename`, `--hard-fail` [src/ktool/ktool_script.py:183-188]() |
| `json` | Serializes binary and image metadata to JSON format | `--with-objc`, `filename` [src/ktool/ktool_script.py:190-195]() |
| `dump` | Reconstructs ObjC header files or TBD text-based stubs | `--headers`, `--tbd`, `--out` [docs/ktool.1:24-33]() |
| `list` | Inspects binary symbols, classes, protocols, or linked dylibs | `--symbols`, `--classes`, `--protocols`, `--linked` [docs/ktool.1:47-58]() |
| `info` | Displays load commands, VM mappings, and binding actions | `--vm`, `--cmds`, `--binding`, `--slice` [docs/ktool.1:59-70]() |
| `cs` | Extracts code-signing data, superblobs, and entitlements | `--entitlements`, `filename` |
| `kcache` | Parses kernel caches and embedded kexts | `filename`, `--extract` |
| `lipo` | Extracts or creates multi-architecture universal (FAT) binaries | `--extract`, `--create`, `--out` [docs/ktool.1:36-46]() |
| `file` | Prints basic container and architecture file information | `filename` [docs/ktool.1:34-35]() |
| `insert` / `edit` | Modifies load commands and binary load paths (optool replacement) | `--load`, `--rpath`, etc. [src/ktool/ktool_script.py:197]() |

Sources: `[src/ktool/ktool_script.py:165-197](), [docs/ktool.1:14-71()`

---

# Page: Terminal GUI (window.py)

# Terminal GUI (window.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/tui.png](.github/tui.png)
- [src/ktool/window.py](src/ktool/window.py)

</details>



This page details the terminal graphical user interface (TUI) implementation found in `src/ktool/window.py`. The TUI provides an interactive, object-oriented curses wrapper designed to navigate Mach-O binaries, inspect Objective-C/Swift metadata, and browse kernel caches without leaving the terminal.

Sources: `[src/ktool/window.py:1-216]()`

---

## 1. Terminal GUI Architecture & Event Loop (`KToolScreen`)

The terminal GUI abstracts Python's standard `curses` module using an object-oriented paradigm to handle coordinate systems, keyboard navigation, and mouse interactions [src/ktool/window.py:18-20](). 

Key architectural components include:
* **`ColorRep` and `Attribute`**: Wrappers around `curses.color_pair()` and standard curses attributes (`curses.A_STANDOUT`, `curses.A_UNDERLINE`) to manage styling [src/ktool/window.py:92-111]().
* **`ExitProgramException` and Exception Handling**: Custom control-flow exceptions managed internally by the event loop to exit cleanly or handle fatal errors via `panic(msg)` [src/ktool/window.py:83-87, 216]().

```mermaid
graph TD
    A["User Input / Keyboard / Mouse"] --> B["KToolScreen Event Loop"]
    B --> C{{"Context Switch (Tab Key)"}}
    C -->|Sidebar Context| D["Sidebar Navigation & Node Expansion"]
    C -->|Main Context| E["Main Screen Scroll & Viewport Rendering"]
    D --> F["KToolMachOLoader / KToolKernelCacheLoader"]
    E --> F
    
    subgraph "Code Entity Space"
    B
    D
    E
    F
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Event loop and context switching architecture.*

Sources: `[src/ktool/window.py:18-111]`, `[src/ktool/window.py:216]()`

---

## 2. Box and View Hierarchy & Attributed Strings (`AttributedString`)

To support rich text formatting and syntax-highlighted Pygments output within curses windows, `window.py` implements the `AttributedString` class [src/ktool/window.py:35-39, 113-184]().

* **`AttributedString`**: Encapsulates a raw string alongside a list of styling spans (`self.attrs`) [src/ktool/window.py:113-116]().
* **`ansi_to_attrstr(ansi_str)`**: Translates ANSI escape codes (or section-sign prefixed codes) generated by Pygments terminal formatters into curses color pairs and attributes [src/ktool/window.py:118-184]().
* **`fix_256_code(code)`**: Normalizes terminal 256-color mapping anomalies produced by Pygments formatters [src/ktool/window.py:186-200]().
* **`BOX_CHARS`**: A comprehensive array of Unicode box-drawing characters (such as `┌`, `─`, `│`, `┼`) used to construct clean panel borders and window layouts without relying on platform-specific curses box routines [src/ktool/window.py:55-61]().

```mermaid
graph TD
    A["Pygments Highlighted Output"] -->|ANSI Escapes| B["AttributedString.ansi_to_attrstr"]
    B --> C["Fix 256 Color Codes: AttributedString.fix_256_code"]
    C --> D["Parsed AttrString with Color Pairs & Attributes"]
    D --> E["Curses Window Render Engine"]

    subgraph "Code Entity Space"
    B
    C
    D
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Text processing and styling pipeline for terminal output.*

Sources: `[src/ktool/window.py:35-61]`, `[src/ktool/window.py:113-200]()`

---

## 3. Sidebar, Main Screen, and Content Population

The terminal GUI organizes inspection targets into a dual-pane layout consisting of a left sidebar (`SIDEBAR_WIDTH = 40`) and a main viewing area (`MAIN_TEXT`) [src/ktool/window.py:63-78]().

* **Sidebar Navigation**: Users navigate hierarchical trees representing Mach-O segments, sections, Objective-C classes, categories, protocols, and methods using arrow keys or mouse inputs, expanding or collapsing nodes with the spacebar or left/right arrows [src/ktool/window.py:71-73]().
* **Context Switching**: Pressing the `Tab` key swaps focus between the sidebar context and the main viewport context [src/ktool/window.py:75]().
* **Content Population**: Loaders such as `MachOImageLoader`, `ObjCImage`, `HeaderGenerator`, and `KernelCache` populate the UI components with dissected binary structures, symbol tables, and generated headers [src/ktool/window.py:40-51]().

Sources: `[src/ktool/window.py:40-78]()`

---

# Page: Shared Utilities & Infrastructure

# Shared Utilities & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [src/ktool/util.py](src/ktool/util.py)
- [src/lib0cyn/log.py](src/lib0cyn/log.py)

</details>



The purpose of this page is to provide a high-level overview of cross-cutting helpers, logging frameworks, error handling mechanisms, continuous integration (CI), testing suites, and project documentation within the `ktool` codebase. 

As a parent page, this document summarizes the infrastructure layer and links to detailed child pages for deeper technical exploration.

---

## 6.1 Utilities, Logging & Error Handling

The infrastructure layer relies on helper modules that provide foundational services across `ktool` packages. File type identification is handled by `detect_filetype()` in `src/ktool/util.py:174-188`, which inspects magic bytes and headers to return a `FileType` enum (such as `MachOFileType`, `FatMachOFileType`, or `KCacheFileType`) [src/ktool/util.py:165-172]. Concurrent processing is managed via the `Queue` and `QueueItem` classes utilizing `concurrent.futures.ThreadPoolExecutor` [src/ktool/util.py:81-111]. Terminal formatting and syntax highlighting for JSON, XML, and YAML utilize `pygments` [src/ktool/util.py:31-40, 113-127]. Runtime behavior can be tuned globally via the `opts` and `ignore` configuration classes [src/ktool/util.py:70-80].

Logging is decoupled from Python's standard logging library through a custom `log` class defined in `src/lib0cyn/log.py:39-120`. It supports granular `LogLevel` thresholds ranging from `NONE` to `DEBUG_TOO_MUCH` [src/lib0cyn/log.py:23-33] and performs stack-frame introspection via `log.line()` to automatically log originating file names, line numbers, and calling functions [src/lib0cyn/log.py:63-71]. Error handling primitives, such as `MalformedMachOException`, are centralized to manage corrupt or unexpected binary structures [src/ktool/util.py:25, 129-136].

For details, see [Utilities, Logging & Error Handling](#6.1).

Title: "Infrastructure Utilities and Logging Architecture"
```mermaid
graph TD
    A["Input File Stream"] --> B["detect_filetype() src/ktool/util.py:174"]
    B --> C["FileType Enum src/ktool/util.py:165"]
    D["Queue Execution src/ktool/util.py:87"] --> E["ThreadPoolExecutor src/ktool/util.py:105"]
    F["Log Message Call"] --> G["log.debug() src/lib0cyn/log.py:73"]
    G --> H["log.line() Inspection src/lib0cyn/log.py:63"]
    H --> I["Formatted Output src/lib0cyn/log.py:49"]
```
Sources: [src/ktool/util.py:87-188](), [src/lib0cyn/log.py:23-119]()

---

## 6.2 Testing & CI

Automated testing and continuous integration are driven by GitHub Actions workflows [.github/workflows/tests.yml:1-102] and a `ninja`-based build system for test fixtures [.github/workflows/tests.yml:45]. The test suite executes across multiple Python versions (Python 3.8 through 3.11 for unit tests, and Python 3.6 through 3.11 for binary integration tests) [.github/workflows/tests.yml:22-28, 52-60].

The CI pipeline divides verification into two primary matrices:
1. **Unit Tests**: Executes `pytest tests/unit.py` with `PYTHONPATH` set to `src/` [.github/workflows/tests.yml:48].
2. **Binary Tests**: Validates CLI operations including `ktool insert`, `ktool edit`, `ktool lipo`, `ktool dump`, and `ktool symbols` against compiled test binaries [.github/workflows/tests.yml:50-101].

For details, see [Testing & CI](#6.2).

Title: "CI Pipeline and Test Execution Flow"
```mermaid
graph TD
    A["GitHub Actions Workflow .github/workflows/tests.yml:1"] --> B["unit-tests matrix .github/workflows/tests.yml:20"]
    A --> C["bin-tests matrix .github/workflows/tests.yml:50"]
    B --> D["ninja -C tests .github/workflows/tests.yml:45"]
    D --> E["pytest tests/unit.py .github/workflows/tests.yml:48"]
    C --> F["ktool insert/edit/lipo .github/workflows/tests.yml:78"]
    C --> G["ktool dump/symbols .github/workflows/tests.yml:93"]
```
Sources: [.github/workflows/tests.yml:1-101]()

---

## 6.3 Documentation & Project Meta

Project metadata, build configurations, and user-facing documentation are maintained alongside the codebase. Sphinx is configured within the `docs/` directory to build comprehensive API references and user guides, supporting integration with ReadTheDocs. Project distribution settings, dependencies (managed via Poetry), and licensing files establish the metadata backbone for `ktool`.

For details, see [Documentation & Project Meta](#6.3).

Title: "Project Meta and Documentation Layout"
```mermaid
graph TD
    A["Project Repository Root"] --> B["docs/source Sphinx Documentation"]
    A --> C["pyproject.toml / Poetry Packaging"]
    A --> D["LICENSE & Metadata"]
    B --> E["ReadTheDocs Hosting"]
```
Sources: [.github/workflows/tests.yml:41](), [src/ktool/util.py:7-10]()

---

# Page: Utilities, Logging & Error Handling

# Utilities, Logging & Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/exceptions.py](src/ktool/exceptions.py)
- [src/ktool/util.py](src/ktool/util.py)
- [src/lib0cyn/log.py](src/lib0cyn/log.py)

</details>



## Purpose and Scope
This section covers the cross-cutting utilities, logging mechanisms, custom exception hierarchies, and formatting/highlighting helpers implemented across `src/ktool/util.py`, `src/lib0cyn/log.py`, and `src/ktool/exceptions.py`. These components provide foundational infrastructure for file-type detection, multithreaded task execution, stack-traced logging, and syntax-highlighted terminal outputs `[src/ktool/util.py:1-10]`, `[src/lib0cyn/log.py:1-15]`, `[src/ktool/exceptions.py:1-10]`.

Sources: `[src/ktool/util.py:1-10]`, `[src/lib0cyn/log.py:1-15]`, `[src/ktool/exceptions.py:1-10]`

---

## File Type Detection & Miscellaneous Helpers (`util.py`)

`src/ktool/util.py` defines core enumeration types for binary formats and utility functions used throughout parsing pipelines.

### File Type Identification
The `FileType` enumeration categorizes input files based on magic bytes read from the file pointer `[src/ktool/util.py:165-172]`. The `detect_filetype(fp)` function inspects the header magic to differentiate between thin Mach-O binaries, FAT archives, kernel caches, shared caches, and unknown formats `[src/ktool/util.py:174-189]`.

```python
class FileType(Enum):
    MachOFileType = 0
    FatMachOFileType = 1
    KCacheFileType = 2
    IMG4FileType = 64
    SharedCacheFileType = 128
    UnknownFileType = 512
```

### Integer Decoding and Terminal Metrics
- `uint_to_int(val, bits)`: Decodes an unsigned integer read from binary data into a signed two's complement integer given a bit width `[src/ktool/util.py:138-150]`.
- `usi32_to_si32(val)`: Specialized 32-bit wrapper for decoding signed values from unsigned binary fields `[src/ktool/util.py:152-163]`.
- `get_terminal_size()`: Fallback-enabled terminal dimension query that ensures correct column measurement even when stdout is piped, preventing unwanted text wrapping `[src/ktool/util.py:52-60]`.

Sources: `[src/ktool/util.py:52-60]`, `[src/ktool/util.py:138-189]`

---

## Concurrency & Task Queues (`Queue`, `QueueItem`)

To accelerate metadata extraction and parsing across multiple units or symbols, `ktool` implements a lightweight abstraction over Python's `concurrent.futures` module `[src/ktool/util.py:14-15]`.

- `QueueItem`: Encapsulates a target function (`func`) and its positional/keyword arguments (`args`) `[src/ktool/util.py:81-85]`.
- `Queue`: Manages collections of `QueueItem` instances and executes them either sequentially or concurrently using a `ThreadPoolExecutor` sized dynamically via `THREAD_COUNT = os.cpu_count() - 1` `[src/ktool/util.py:45]`, `[src/ktool/util.py:87-111]`.

```mermaid
graph TD
    A["Queue"] -->|Appends| B["QueueItem"]
    B -->|Passed to| C["Queue.go"]
    C -->|If multithread=True| D["ThreadPoolExecutor"]
    C -->|If multithread=False| E["Queue.process_item"]
    D -->|Executes concurrently| F["item.func(*item.args)"]
    E -->|Executes sequentially| F
    F -->|Catches exceptions| G["ignore.OBJC_ERRORS check"]
```
*Figure 1: Task distribution and execution flow through `Queue` and `QueueItem`.*

Sources: `[src/ktool/util.py:45-46]`, `[src/ktool/util.py:81-111]`

---

## Logging Infrastructure (`lib0cyn.log`)

Standard Python logging is bypassed in favor of a specialized logging engine inside `src/lib0cyn/log.py` [src/lib0cyn/log.py:39-44]. The `log` static class supports variable verbosity tiers (`LogLevel`) and automatic stack-frame introspection to report the exact source file, line number, and calling class/function `[src/lib0cyn/log.py:23-71]`.

### Log Levels
- `LogLevel.NONE` (-1)
- `LogLevel.ERROR` (0)
- `LogLevel.WARN` (1)
- `LogLevel.INFO` (2)
- `LogLevel.DEBUG` (3)
- `LogLevel.DEBUG_MORE` (4)
- `LogLevel.DEBUG_TOO_MUCH` (5) `[src/lib0cyn/log.py:23-33]`

### Frame Introspection
The `log.line()` helper inspects runtime stack frames to construct precise context strings for diagnostics `[src/lib0cyn/log.py:62-71]`:

```python
@staticmethod
def line():
    stack_frame = inspect.stack()[2]
    filename = os.path.basename(stack_frame[1]).split('.')[0]
    line_name = f'L#{stack_frame[2]}'
    cn = log.get_class_from_frame(stack_frame)
    call_from = cn + ':' if cn is not None else ""
    call_from += stack_frame[3]
    return 'ktool.' + filename + ":" + line_name + ":" + call_from + '()'
```

```mermaid
graph TD
    A["log.debug(msg)"] -->|Checks LogLevel| B{"LogLevel >= DEBUG?"}
    B -->|Yes| C["log.line()"]
    B -->|No| D["Discard Message"]
    C -->|Inspects stack frame| E["inspect.stack()"]
    E -->|Extracts class & line| F["log.get_class_from_frame()"]
    F -->|Formats output string| G["log.LOG_FUNC(formatted_msg)"]
```
*Figure 2: Logging pipeline execution and stack introspection in `src/lib0cyn/log.py`.*

Sources: `[src/lib0cyn/log.py:23-120]`

---

## Custom Exceptions & Error Flags (`exceptions.py` & `util.py`)

`src/ktool/exceptions.py` defines dedicated exception classes for parsing failures, preventing ambiguous runtime errors `[src/ktool/exceptions.py:1-40]`:

| Exception Class | Base Class | Purpose |
| :--- | :--- | :--- |
| `MalformedMachOException` | `Exception` | Raised when binary headers or load commands violate Mach-O invariants `[src/ktool/exceptions.py:17-20]` |
| `MachOAlignmentError` | `Exception` | Raised when segment or slice alignments fail validation `[src/ktool/exceptions.py:22-25]` |
| `VMAddressingError` | `ValueError` | Raised when virtual memory translation or slide calculations fail `[src/ktool/exceptions.py:27-30]` |
| `UnsupportedFiletypeException` | `Exception` | Raised when `detect_filetype` encounters an unhandled magic `[src/ktool/exceptions.py:32-35]` |
| `NoObjCMetadataException` | `Exception` | Raised when Objective-C runtime sections are missing from an image `[src/ktool/exceptions.py:37-40]` |

### Global Suppression Flags
The `ignore` and `opts` classes in `src/ktool/util.py` allow users or front-ends to alter strictness during analysis:
- `ignore.MALFORMED`: When set to `True`, suppresses `MalformedMachOException` during relaxed parsing `[src/ktool/util.py:70-71]`.
- `ignore.OBJC_ERRORS`: Suppresses non-fatal Objective-C metadata parsing exceptions `[src/ktool/util.py:72]`.
- `opts.DISABLE_COLOR`: Toggles ANSI styling behavior `[src/ktool/util.py:75-76]`.

Sources: `[src/ktool/util.py:70-80]`, `[src/ktool/exceptions.py:1-40]`

---

## Syntax Highlighting & Formatting (`TapiYAMLWriter` & Pygments)

To enhance CLI readability, `ktool` integrates with `pygments` to colorize JSON, XML, and YAML output streams (`TapiYAMLWriter`) targeting terminal formatters (`TerminalFormatter`) `[src/ktool/util.py:31-40]`, `[src/ktool/util.py:113-127]`, `[src/ktool/util.py:190-203]`.

- `highlight_xml(input)`: Applies `XmlLexer` if available `[src/ktool/util.py:113-118]`.
- `highlight_json(input)`: Applies `JsonLexer` if available `[src/ktool/util.py:121-127]`.
- `TapiYAMLWriter.write_out(tapi_dict)`: Serializes text-based stub dictionaries into YAML and highlights them using `YamlLexer` `[src/ktool/util.py:190-203]`.

Sources: `[src/ktool/util.py:31-40]`, `[src/ktool/util.py:113-127]`, `[src/ktool/util.py:190-203]`

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [dev_coverage.sh](dev_coverage.sh)
- [src/ktool_macho/mach_header.py](src/ktool_macho/mach_header.py)
- [src/ktool_swift/structs.py](src/ktool_swift/structs.py)
- [tests/build.ninja](tests/build.ninja)
- [tests/src/testbin1.m](tests/src/testbin1.m)
- [tests/unit.py](tests/unit.py)

</details>



## Purpose and Scope
This section details the testing infrastructure, unit test suites, integration binary test routines, build orchestration for test fixtures, continuous integration (CI) pipelines, and code coverage workflows used across the `ktool` repository. The testing architecture ensures regression-free parsing, modification, and generation of Mach-O and Objective-C structures across multiple Python runtime versions and target architectures.

Sources: [.github/workflows/tests.yml:1-101](), [tests/unit.py:1-201](), [tests/build.ninja:1-38]()

---

## Test Fixtures and Build System (`tests/build.ninja`)
To execute deterministic tests against real-world binary layouts, `ktool` uses a [Ninja](https://ninja-build.org/) build file located at `tests/build.ninja` [tests/build.ninja:1-38](). This file compiles Objective-C source files from `tests/src/` into various Mach-O configurations, including thin binaries, universal (FAT) binaries, dynamic libraries, and signed binaries.

### Compilation Rules and Targets
The build system defines rules for compiling architectures via `clang`, combining slices using `lipo`, and codesigning payloads with entitlements (`src/testent.xml`) [tests/build.ninja:3-23]():
* `build_library_x86`: Builds dynamic libraries (`.dylib`) targeting `x86_64` with Foundation frameworks [tests/build.ninja:3-4]().
* `build_bin_x86` / `build_bin_arm64`: Compiles executable binaries for `x86_64` and `arm64` [tests/build.ninja:6-10]().
* `build_bin_armv7` / `build_bin_arm6432`: Cross-compiles iOS (`armv7`) and watchOS (`arm64_32`) slices [tests/build.ninja:12-16]().
* `lipo_combine`: Merges multiple slice builds into universal binaries such as `bins/testbin1.fat` [tests/build.ninja:18-19](), [tests/build.ninja:36]().
* `sign`: Duplicates a binary and applies ad-hoc codesigning with custom entitlements (`codesign -s - --ent src/testent.xml`) [tests/build.ninja:21-22]().

```mermaid
graph TD
    sub5["tests/src/testbin1.m"] -->|build_bin_x86| n1[".build/testbin1_x86"]
    sub5 -->|build_bin_arm64| n2[".build/testbin1_arm"]
    sub5 -->|build_bin_armv7| n3[".build/testbin1_v7"]
    sub5 -->|build_bin_arm6432| n4[".build/testbin1_6432"]
    n1 -->|lipo_combine| n5["bins/testbin1.fat"]
    n2 -->|lipo_combine| n5
    n3 -->|lipo_combine| n5
    n4 -->|lipo_combine| n5
    n1 -->|build_bin_x86| n6["bins/testbin1"]
    n6 -->|sign| n7["bins/testbin1.signed"]
    sub6["tests/src/testlib1.m"] -->|build_library_x86| n8["bins/testlib1.dylib"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Ninja Build Graph for Mach-O Test Fixtures.*

Sources: [tests/build.ninja:1-38](), [tests/src/testbin1.m:1-31]()

---

## Unit Testing Suite (`tests/unit.py`)
The unit testing suite is implemented in `tests/unit.py` using Python's built-in `unittest` framework [tests/unit.py:14](). It verifies foundational data structures, backing file abstractions, slice mutations, and decoding routines.

### Key Test Cases & Infrastructure
* `ScratchFile`: Manages isolated, mutable in-memory copies (`BytesIO`) of base test Mach-Os (`testbin1`, `testbin1.fat`), allowing tests to perform destructive mutations, patches, and resets without corrupting disk fixtures [tests/unit.py:82-127]().
* `StructTestCase`: Validates metaprogramming struct equality checks and binary struct field unpacking/packing (e.g., handling bitfields and unions like `sunion_test`) [tests/unit.py:138-156]().
* `BackingFileTestCase`: Tests low-level I/O access through both standard file pointers and memory-mapped file descriptors (`BackingFile(..., use_mmaped_io=True)`) [tests/unit.py:157-166]().
* `SliceTestCase`: Verifies binary slice patching, offset calculations, and search operations across both thin and fat Mach-O files [tests/unit.py:168-201]().
* **Error Capture & Verification**: Provides utilities like `enable_error_capture()`, `error_remap()`, and `assert_error_printed()` to intercept logger error streams and assert that malformed binaries trigger expected warning/error logs [tests/unit.py:57-74]().
* **Differential Assertions**: Uses `diff_byte_array_set_assertion()` to perform fine-grained comparisons of bytearrays, outputting hexadecimal offset diffs upon test failure [tests/unit.py:35-55]().

```mermaid
graph TD
    sub7["tests/unit.py"] -->|Instantiates| sc["ScratchFile"]
    sc -->|Backs| stc["StructTestCase"]
    sc -->|Backs| btc["BackingFileTestCase"]
    sc -->|Backs| slc["SliceTestCase"]
    slc -->|Calls| lm["ktool.load_macho_file"]
    lm -->|Parses| sl["Slice / MachOImage"]
    slc -->|Verifies Patches| df["diff_byte_array_set_assertion"]
    sub7 -->|Intercepts Logs| log["lib0cyn.log.log"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Unit Test Execution and ScratchFile Isolation Flow.*

Sources: [tests/unit.py:1-201]()

---

## Continuous Integration Matrix (GitHub Actions)
Continuous integration is driven by GitHub Actions workflows defined in `.github/workflows/tests.yml` [.github/workflows/tests.yml:1-101](). The pipeline triggers on pushes and pull requests to `master` and `next` branches (ignoring markdown and text files) and executes two primary test jobs on a `macos-latest` runner [.github/workflows/tests.yml:1-29]().

### 1. Unit Tests Job (`unit-tests`)
* **Matrix Strategy**: Tests Python versions `3.8`, `3.9`, `3.10`, and `3.11` [.github/workflows/tests.yml:22-28]().
* **Setup Steps**: Installs `ninja` via Homebrew, upgrades `pip`, installs `pytest` and `poetry`, builds the package distribution (`poetry build`), and installs the resulting `.tar.gz` wheel [.github/workflows/tests.yml:37-43]().
* **Execution**: Builds test binaries via `ninja -C tests` and runs the unit test suite with `PYTHONPATH="./src" pytest -s tests/unit.py` [.github/workflows/tests.yml:44-48]().

### 2. Binary Integration Tests Job (`bin-tests`)
* **Matrix Strategy**: Tests a broader Python version matrix ranging from `3.6` to `3.11` [.github/workflows/tests.yml:50-60]().
* **CLI Command Validation**: Executes CLI integration tests against built test binaries:
  * `ktool insert`: Tests inserting load commands and payloads into binaries, verified via `ktool list --linked` [.github/workflows/tests.yml:78-81]().
  * `ktool edit`: Tests modifying image names and verifies changes via `ktool info` [.github/workflows/tests.yml:82-85]().
  * `ktool lipo`: Tests slice extraction (`--extract`) and fat binary creation (`--create`), verifying outputs with `ktool file` [.github/workflows/tests.yml:86-92]().
  * `ktool dump`: Tests Objective-C header reconstruction, including validation with memory-mapped I/O enabled (`--mmap`) [.github/workflows/tests.yml:93-98]().
  * `ktool symbols`: Tests symbol table extraction (e.g., verifying `_OBJC_CLASS_$_NSObject` imports) [.github/workflows/tests.yml:99-101]().

Sources: [.github/workflows/tests.yml:1-101]()

---

## Code Coverage Script (`dev_coverage.sh`)
For local code coverage analysis, `dev_coverage.sh` provides a shell helper script [dev_coverage.sh:1-1]():
```shell
PYTHONPATH="./src" coverage run --source=src -m pytest tests/unit.py; coverage html; open htmlcov/index.html
```
This script executes `pytest` under the `coverage` tracer scoped to the `src/` directory, generates an HTML coverage report, and automatically opens the dashboard in the default browser [dev_coverage.sh:1-1]().

Sources: [dev_coverage.sh:1-1]()

---

# Page: Documentation & Project Meta

# Documentation & Project Meta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [EXTERNAL_LICENSES/MACHOVIEW_CHAINEDFIXUP_APACHE_LICENSE](EXTERNAL_LICENSES/MACHOVIEW_CHAINEDFIXUP_APACHE_LICENSE)
- [EXTERNAL_LICENSES/README.md](EXTERNAL_LICENSES/README.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/ktool.rst](docs/source/ktool.rst)

</details>



### Purpose & Scope

This page documents the project infrastructure surrounding `ktool`, including its Sphinx documentation build system, ReadTheDocs integration, contribution guidelines, project metadata, and external licensing/attributions. The documentation setup bridges the underlying Python modules in `src/ktool/` to generated HTML user guides, API references, and Mach-O structure specifications.

---

### Sphinx Documentation Pipeline

The documentation source resides in `docs/source/` and relies on Sphinx to compile reStructuredText (`.rst`) files into a static site utilizing the Furo theme.

- **Configuration (`conf.py`)**: Configures the Sphinx build process, adjusting Python paths to include the project root, defining project metadata (`project = 'ktool'`, `release = '2.0.0'`), enabling extensions like `sphinx.ext.autodoc`, and setting up the `furo` theme with custom CSS and logo options [docs/source/conf.py:1-64]().
- **Root TOC (`index.rst`)**: Serves as the master document for the documentation site, structuring the Table of Contents into sections for the library quickstart, public API (`ktool`), and Mach-O format specifications (`structs`) [docs/source/index.rst:1-17]().
- **Public API Documentation (`ktool.rst`)**: Documents public entrypoints (`load_macho_file`, `load_image`, `macho_verify`, `load_objc_metadata`, `generate_headers`, `generate_text_based_stub`, `macho_combine`) and core classes such as `Image` [docs/source/ktool.rst:1-176]().
- **Documentation Dependencies (`requirements.txt`)**: Locks build requirements to specific versions of Sphinx (`sphinx==4.1.2`), themes (`furo`, `sphinx_rtd_theme`), and dependent packages (`k2l==0.6.0`) [docs/requirements.txt:1-4]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Documentation Sources"]
        A["docs/source/conf.py"]
        B["docs/source/index.rst"]
        C["docs/source/ktool.rst"]
        D["docs/requirements.txt"]
    end

    subgraph CodeEntitySpace ["Sphinx & Python Modules"]
        E["sphinx.ext.autodoc"]
        F["src/ktool API & Image Class"]
    end

    A -->|"Configures Build"| E
    B -->|"Defines TOC Tree"| C
    C -->|"Documents Module"| F
    D -->|"Installs Dependencies"| E
```
Sources: `docs/source/conf.py:1-65]`, `docs/source/index.rst:1-17]`, `docs/source/ktool.rst:1-176]`, `docs/requirements.txt:1-5]()`

---

### ReadTheDocs Integration

The project integrates with ReadTheDocs via a root-level configuration file that defines the build environment, Python version, and dependency installation steps.

- **Configuration (`.readthedocs.yaml`)**: Specifies version 2 of the ReadTheDocs schema, points Sphinx to `docs/source/conf.py`, selects an Ubuntu 22.04 image with Python 3.8, and installs documentation requirements from `docs/requirements.txt` [.readthedocs.yaml:1-11]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["RTD Configuration"]
        A[".readthedocs.yaml"]
        B["docs/requirements.txt"]
    end

    subgraph CodeEntitySpace ["Build Environment"]
        C["docs/source/conf.py"]
        D["Ubuntu 22.04 Python 3.8"]
    end

    A -->|"Reads Sphinx Config"| C
    A -->|"Specifies OS & Python"| D
    A -->|"Installs"| B
```
Sources: `.readthedocs.yaml:1-11]`, `docs/requirements.txt:1-5]()`

---

### Contribution Guidelines & Project Meta

Project contribution workflows and behavioral expectations are documented at the repository root.

- **Contribution Workflow (`CONTRIBUTING.md`)**: Encourages bug reports and issue filing as primary contribution vectors. Advises new code contributors to review the Sphinx API documentation (`docs/source/ktool.rst`) to understand the underlying code flow before submitting changes [CONTRIBUTING.md:1-7]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Contributor Workflow"]
        A["CONTRIBUTING.md"]
        B["Issue Reporting"]
    end

    subgraph CodeEntitySpace ["Codebase Reference"]
        C["docs/source/ktool.rst"]
        D["src/ktool API"]
    end

    A -->|"Directs to API Docs"| C
    C -->|"Documents"| D
    A -->|"Encourages"| B
```
Sources: `CONTRIBUTING.md:1-8]()`

---

### External Licenses & Attributions

Certain components within `ktool` incorporate external source code and design assets, which are cataloged under the `EXTERNAL_LICENSES/` directory.

- **License Notes (`EXTERNAL_LICENSES/README.md`)**: Documents the provenance of specific algorithms, such as the Chained Fixup parsing logic ported from Vector 35's MachO-View plugin (`https://github.com/Vector35/view-macho`), alongside design and font attributions (e.g., SF Pro, artwork by Martina Bulková and Luciana Papp) [EXTERNAL_LICENSES/README.md:1-18]().
- **Apache License (`EXTERNAL_LICENSES/MACHOVIEW_CHAINEDFIXUP_APACHE_LICENSE`)**: Contains the Apache License Version 2.0 terms governing the Chained Fixup codebase provided by Vector 35 Inc. [EXTERNAL_LICENSES/MACHOVIEW_CHAINEDFIXUP_APACHE_LICENSE:1-13]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Metadata & Licensing"]
        A["EXTERNAL_LICENSES/README.md"]
        B["EXTERNAL_LICENSES/MACHOVIEW_CHAINEDFIXUP_APACHE_LICENSE"]
    end

    subgraph CodeEntitySpace ["Core Integration"]
        C["Vector 35 MachO-View Plugin"]
        D["Chained Fixups Parser"]
    end

    A -->|"Attributes Asset & Code Sources"| C
    B -->|"Licensing Terms for"| D
```
Sources: `EXTERNAL_LICENSES/README.md:1-19]`, `EXTERNAL_LICENSES/MACHOVIEW_CHAINEDFIXUP_APACHE_LICENSE:1-14]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dev_coverage.sh](dev_coverage.sh)
- [src/ktool/loader.py](src/ktool/loader.py)
- [src/ktool/macho.py](src/ktool/macho.py)
- [src/ktool/objc.py](src/ktool/objc.py)
- [src/ktool/util.py](src/ktool/util.py)

</details>



## Purpose and Scope
This page serves as a comprehensive technical glossary for `ktool`, defining core Mach-O file format concepts, Objective-C runtime terminology, auxiliary ecosystem terms (such as TBD/TAPI and kernel caches), and internal `ktool`-specific classes and abstractions. Each term includes code pointers to its implementation within the codebase.

---

## 1. File Format & Mach-O Concepts

### BackingFile & SlicedBackingFile
* **Definition**: `BackingFile` wraps a standard file pointer or `BytesIO` stream, utilizing either standard read operations or memory-mapped files (`mmap`) for efficient binary data access. `SlicedBackingFile` creates a virtualized byte container for an individual architecture slice extracted from a FAT binary.
* **Code Pointers**: Defined in `[src/ktool/macho.py:36-108]()`.

### FAT / THIN
* **Definition**: A **THIN** Mach-O binary contains a single architecture slice, starting directly with a Mach-O header (`MH_MAGIC` or `MH_MAGIC_64`). A **FAT** (universal) binary contains a `fat_header` followed by multiple `fat_arch` structures pointing to individual THIN slices embedded at specific file offsets.
* **Code Pointers**: Handled in `MachOFile` `[src/ktool/macho.py:109-149]()` and filetype detection `[src/ktool/util.py:174-188]()`.

### Slice
* **Definition**: Represents a single architecture-specific Mach-O binary contained within either a standalone THIN file or extracted from a FAT archive. It acts as the primary input unit for the `MachOImageLoader`.
* **Code Pointers**: Defined and initialized in `[src/ktool/macho.py:146]()` and loaded via `[src/ktool/loader.py:41-69]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Fat Binary File"] --> B["Architecture Slice"]
        B --> C["Memory Mapped Bytes"]
    end
    subgraph "Code Entity Space"
        D["MachOFile"] --> E["Slice"]
        E --> F["SlicedBackingFile"]
        F --> G["BackingFile"]
    end
    A --> D
    B --> E
    C --> G
```
*Sources: [src/ktool/macho.py:36-149](), [src/ktool/loader.py:41-69]()*

---

## 2. Loader & Fixup Concepts

### Load Command
* **Definition**: Variable-length metadata structures located immediately after the Mach-O header (`mach_header` or `mach_header_64`). They describe segments, sections, symbol tables, dependencies, and code signatures.
* **Code Pointers**: Enumerated in `LOAD_COMMAND` `[src/ktool_macho/__init__.py]()` and parsed in `MachOImageLoader._parse_load_commands` `[src/ktool/loader.py:72-169]()`.

### Export Trie
* **Definition**: A compact, prefix-tree (trie) data structure encoding exported symbols, their virtual memory offsets, and flags. `ktool` traverses this trie to recover all symbols exported by a library without relying entirely on the legacy symbol table.
* **Code Pointers**: Implemented and parsed via `ExportTrie` `[src/ktool/loader.py:122]()` and `[src/ktool/loader.py:142-144]()`.

### Chained Fixups
* **Definition**: A modern macOS/iOS binary format (`LC_DYLD_CHAINED_FIXUPS`) that replaces traditional rebase and bind tables with an in-place linked list of fixup pointers embedded directly into the binary's data segments.
* **Code Pointers**: Parsed via `ChainedFixups` `[src/ktool/loader.py:146-148]()`.

### ULEB128
* **Definition**: Unsigned Little-Endian Base 128 variable-length integer encoding used extensively in Mach-O export tries, function starts, and compressed binding opcodes to save space.
* **Code Pointers**: Read via `image.read_uleb128` `[src/ktool/loader.py:138]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Load Commands"] --> I["Export Trie"]
        H --> J["Chained Fixups"]
        I --> K["Variable-Length Integers"]
    end
    subgraph "Code Entity Space"
        L["LOAD_COMMAND"] --> M["ExportTrie"]
        L --> N["ChainedFixups"]
        K --> O["Image.read_uleb128"]
    end
    H --> L
    I --> M
    J --> N
    K --> O
```
*Sources: [src/ktool/loader.py:72-169]()*, `[src/ktool_macho/__init__.py]()`

---

## 3. Objective-C Runtime Metadata

### ObjCImage
* **Definition**: The high-level aggregation container for Objective-C runtime metadata within a Mach-O image. It scans sections like `__objc_classlist`, `__objc_catlist`, and `__objc_protolist` to construct Python representations of classes, categories, and protocols.
* **Code Pointers**: Defined in `ObjCImage` `[src/ktool/objc.py:49-142]()`.

### class_ro (Class Read-Only Data)
* **Definition**: The `class_ro_t` structure (`objc2_class_ro`) contains immutable class metadata compiled into the binary, including instance variable lists, method lists, protocol lists, and property lists.
* **Code Pointers**: Struct definition in `[src/ktool/structs.py]()`, parsed across `[src/ktool/objc.py]()`.

### ivar (Instance Variable)
* **Definition**: Metadata describing an object's instance variable, including its name, type encoding string, offset, and alignment.
* **Code Pointers**: Parsed and structured via `objc2_ivar` in `[src/ktool/structs.py]()` and `[src/ktool/objc.py]()`.

### Relative Methods
* **Definition**: An optimization used in modern Apple runtimes where method lists store 32-bit PC-relative offsets to selectors and implementations rather than absolute pointers, reducing rebase overhead.
* **Code Pointers**: Flags defined by `RELATIVE_METHOD_FLAG` and `RELATIVE_METHODS_SELECTORS_ARE_DIRECT_FLAG` `[src/ktool/objc.py:44-46]()`.

*Sources: [src/ktool/objc.py:44-142](), [src/ktool/structs.py]()*

---

## 4. Kernel, Code Signing & Auxiliary Formats

### kext (Kernel Extension) & Prelink
* **Definition**: A **kext** is a kernel-space loadable module. In iOS/macOS kernel caches, individual kexts are bundled together into a single prelinked kernel file (`KernelCache`), resolving symbols across modules prior to boot.
* **Code Pointers**: Parsed via `KernelCache` in `[src/ktool/kcache.py]`.

### Entitlements
* **Definition**: XML-based permission plists embedded within a binary's code signature (`LC_CODE_SIGNATURE`) that dictate sandbox rules and system capabilities permitted to the application.
* **Code Pointers**: Extracted via `CodesignInfo` `[src/ktool/loader.py:105]()` and `[src/ktool/codesign.py]()`.

### TBD / TAPI
* **Definition**: Text-Based Stub Libraries (`.tbd` files based on TAPI YAML format) used by Xcode to represent dynamic libraries during linking without shipping the actual compiled binary code. `ktool` generates these stubs from compiled Mach-Os.
* **Code Pointers**: Serialized via `TapiYAMLWriter` `[src/ktool/util.py:190-203]()`.

*Sources: [src/ktool/kcache.py](), [src/ktool/codesign.py](), [src/ktool/util.py:190-203]()*