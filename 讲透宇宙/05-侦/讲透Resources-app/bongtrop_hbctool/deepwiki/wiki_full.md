# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hbctool/__init__.py](hbctool/__init__.py)
- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)
- [image/hbctool_example.gif](image/hbctool_example.gif)
- [image/hbctool_example.mp4](image/hbctool_example.mp4)

</details>



`hbctool` is a command-line interface (CLI) tool designed for disassembling and assembling Hermes Bytecode (`HBC`), which is commonly utilized by React Native applications on Android [README.md:1-7](). When React Native source code is compiled for the Hermes engine (often found in Android bundles as `index.android.bundle`), `hbctool` allows security researchers and developers to analyze, modify, and repackage the bytecode via an intermediate assembly format known as Hermes Assembly (`HASM`) [README.md:5-7, README.md:63]().

## High-Level Architecture

The architecture of `hbctool` follows a modular pipeline pattern. The CLI layer processes user arguments and delegates operations to the HBC version dispatcher. The dispatcher identifies the bytecode version using the file's magic number and version header, routing execution to the corresponding version module. These modules parse binary segments into internal representations or export them back to binary streams via low-bit I/O and translation utilities.

### High-Level Architecture Flow

```mermaid
graph TD
    CLI["hbctool/__init__.py:main()"] -->|docopt args| Dispatcher["hbctool/hbc/__init__.py:load() / dump()"]
    Dispatcher -->|Version Check| VersionMap["hbctool/hbc/__init__.py:HBC"]
    VersionMap -->|HBC59 - HBC85| VersionModule["hbctool/hbc/hbcXX/"]
    VersionModule -->|Translate / Parse| HASM["hbctool/hasm.py"]
```
*Sources: [README.md:31-61](), [hbctool/__init__.py:27-56](), [hbctool/hbc/__init__.py:11-53]()*

### Bytecode Processing Pipeline

```mermaid
graph LR
    InputFile["index.android.bundle"] -->|BitReader| HBCDispatcher["hbctool/hbc/__init__.py:load()"]
    HBCDispatcher -->|Version Module| Parser["parser.py / translator.py"]
    Parser -->|Internal JSON Object| HASMDump["hbctool/hasm.py:dump()"]
    HASMDump -->|HASM Files| OutputDir["HASM Output Directory"]
```
*Sources: [hbctool/__init__.py:30-41](), [hbctool/hbc/__init__.py:27-36]() *

## Supported Hermes Bytecode Versions

`hbctool` maintains support for multiple versions of the Hermes Bytecode specification. Version routing is centrally managed through the `HBC` dictionary mapping version integers to their respective implementation classes [hbctool/hbc/__init__.py:18-25]():

- **Version 85**: `HBC85` [hbctool/hbc/__init__.py:3](), [hbctool/hbc/__init__.py:19]()
- **Version 84**: `HBC84` [hbctool/hbc/__init__.py:4](), [hbctool/hbc/__init__.py:20]()
- **Version 76**: `HBC76` [hbctool/hbc/__init__.py:5](), [hbctool/hbc/__init__.py:21]()
- **Version 74**: `HBC74` [hbctool/hbc/__init__.py:6](), [hbctool/hbc/__init__.py:22]()
- **Version 62**: `HBC62` [hbctool/hbc/__init__.py:7](), [hbctool/hbc/__init__.py:23]()
- **Version 59**: `HBC59` [hbctool/hbc/__init__.py:8](), [hbctool/hbc/__init__.py:24]()

*Sources: [hbctool/hbc/__init__.py:3-25]()*

## Related Documentation and Child Pages

For more detailed information regarding specific subsystems, refer to the child pages:

- **Getting Started & Installation**: See [Getting Started & Installation](#1.1) for details on installing via pip or Poetry, building wheels, running disassembly and assembly workflows, and handling `index.android.bundle` files.
- **CLI Entry Point and Packaging**: See [CLI Entry Point and Packaging](#1.2) for details on the `docopt` usage definitions, `main()`, `disasm()`, and `asm()` routines in `hbctool/__init__.py`, project metadata constants, and script mappings.

*Sources: [README.md:23-61](), [hbctool/__init__.py:1-71]()*

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [hbctool/metadata.py](hbctool/metadata.py)
- [image/hbctool_example.gif](image/hbctool_example.gif)
- [image/hbctool_example.mp4](image/hbctool_example.mp4)
- [output/.gitkeep](output/.gitkeep)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope
This section covers the setup, packaging, and basic operational workflows for `hbctool`, a command-line interface designed to disassemble and assemble Hermes Bytecode (`.hbc`) files extracted from React Native Android applications [README.md:1-5](). Topics include standard installation via `pip`, building distributable wheels using Poetry, executing core CLI operations (`disasm` and `asm`), handling Hermes bundles such as `index.android.bundle`, and managing working directories like `output/` [README.md:23-61](), [pyproject.toml:1-34]().

---

## 1. Installation Methods

`hbctool` can be installed directly from the Python Package Index (PyPI) or built locally from source using Poetry [README.md:23-29](), [README.md:85-90](). 

### Installing via `pip`
The standard and fastest way to install the stable release of `hbctool` is via `pip`:

```bash
pip install hbctool
```

This retrieves the package and its runtime dependencies—specifically `docopt` [pyproject.toml:23-25]()—and registers the console script entry point `hbctool` [pyproject.toml:33-34]().

### Building and Installing Local Wheels with Poetry
For development or offline deployment, `hbctool` utilizes Poetry for dependency management and packaging [README.md:85-90](). The build workflow compiles standard wheel distributions into the `dist/` directory [README.md:85-90](), [.gitignore:13-13]():

```bash
poetry install
poetry build
pip install --force-reinstall dist/hbctool-0.1.5-py3-none-any.whl
```

The package metadata, version constraints (`version = '0.1.5'`), and script mappings are declared in configuration files [pyproject.toml:1-34](), [hbctool/metadata.py:1-4]().

```mermaid
graph TD
    A[""SourceCodeRepository""] -->|"poetry install"| B[""EnvironmentSetup""]
    B -->|"poetry build"| C[""WheelDistribution (dist/hbctool-0.1.5-py3-none-any.whl)""]
    C -->|"pip install --force-reinstall"| D[""PythonEnvironment""]
    D -->|"Exposes Script"| E[""CLI Entry Point (hbctool:main)""]

    subgraph "Natural Language Space"
        A
        B
        C
        D
    end

    subgraph "Code Entity Space"
        E
        F[""pyproject.toml ([tool.poetry.scripts])""]
        G[""hbctool/metadata.py (version = '0.1.5')""]
    end

    F -.-> E
    G -.-> C
```
*Sources: [README.md:85-90](), [pyproject.toml:1-34](), [hbctool/metadata.py:1-4]()*

---

## 2. CLI Usage & Operations

Once installed, the `hbctool` command-line utility provides operations for translating binary Hermes Bytecode into human-editable Hermes Assembly (`HASM`) directories, and vice-versa [README.md:31-61]().

Executing `hbctool --help` displays the core command structure [README.md:33-44]():

```text
Usage:
    hbctool disasm <HBC_FILE> <HASM_PATH>
    hbctool asm <HASM_PATH> <HBC_FILE>
    hbctool --help
    hbctool --version
```

### Core Operations
*   `disasm`: Parses a target binary HBC file, unpacks headers, string tables, and instruction streams, and dumps them into a structured directory containing `metadata.json`, `string.json`, and individual function assembly files [README.md:41](), [README.md:47]().
*   `asm`: Reads a target HASM directory path, validates schemas and instruction layouts, and recompiles the components back into a valid binary Hermes Bytecode file [README.md:42](), [README.md:48]().

```mermaid
graph LR
    A[""User Command (disasm)""] -->|"hbctool disasm index.android.bundle test_hasm"| B[""hbctool:main""]
    B -->|"Parses & Disassembles"| C[""HASM Directory (test_hasm/)""]
    C -->|"hbctool asm test_hasm index.android.bundle"| D[""hbctool:main""]
    D -->|"Assembles & Packs"| E[""Binary HBC File (index.android.bundle)""]

    subgraph "Natural Language Space"
        A
        C
        E
    end

    subgraph "Code Entity Space"
        B
        D
        F[""hbctool/__init__.py (main, disasm, asm)""]
    end

    B -.-> F
    D -.-> F
```
*Sources: [README.md:35-61](), [pyproject.toml:33-34]()*

---

## 3. Example Workflow: `index.android.bundle`

In React Native Android applications, compiled Hermes Bytecode files are commonly located within the application's `assets/` directory under the filename `index.android.bundle` [README.md:63]().

### Typical Analysis Pipeline
1.  **Extract the Bundle**: Extract `index.android.bundle` from the target APK's `assets/` folder.
2.  **Disassemble**:
    ```bash
    hbctool disasm index.android.bundle output/hasm_src
    ```
    This generates a modular text-based representation of the bytecode inside `output/hasm_src/`.
3.  **Inspect and Modify**: Edit individual function `.hasm` files, modify string constants in `string.json`, or adjust build metadata in `metadata.json`.
4.  **Assemble**:
    ```bash
    hbctool asm output/hasm_src index.android.bundle.patched
    ```
5.  **Repackage**: Replace the original bundle inside the APK assets with `index.android.bundle.patched` and sign the application package.

### Output Directory Conventions
Intermediate and build outputs, such as working HASM directories or temporary packaging results, are commonly directed to the `output/` directory. Per version control configurations, contents under `output/*` are ignored by git to prevent accidental tracking of large compiled artifacts, except for placeholder files [.__init__.py](), [.gitignore:140-142](), [output/.gitkeep:1-3]().

*Sources: [README.md:58-63](), [.gitignore:140-142](), [output/.gitkeep:1-3]()*

---

# Page: CLI Entry Point and Packaging

# CLI Entry Point and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [hbctool/__init__.py](hbctool/__init__.py)
- [hbctool/metadata.py](hbctool/metadata.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This section covers the command-line interface (CLI) entry point, argument parsing, execution routing, package metadata definition, build configuration, and licensing for `hbctool`. It details how user commands (`disasm` and `asm`) are parsed via `docopt`, dispatched to handler functions within `hbctool/__init__.py`, packaged via Poetry in `pyproject.toml`, and described through project constants in `hbctool/metadata.py`.

Sources: [hbctool/__init__.py:1-71](), [hbctool/metadata.py:1-11](), [pyproject.toml:1-34]()

---

## Docopt Usage String and Command-Line Interface

The command-line interface is defined entirely by a docopt-compatible docstring at the top of `hbctool/__init__.py`. The `docopt` library parses this string to validate command-line arguments and generate help messages.

```python
"""
A command-line interface for disassembling and assembling
the Hermes Bytecode.

Usage:
    hbctool disasm <HBC_FILE> <HASM_PATH>
    hbctool asm <HASM_PATH> <HBC_FILE>
    hbctool --help
    hbctool --version
...
"""
```

The CLI supports two primary commands:
1. `disasm`: Unpacks a compiled Hermes Bytecode (`HBC_FILE`) container into a structured HASM project directory (`HASM_PATH`).
2. `asm`: Compiles a HASM project directory (`HASM_PATH`) back into a binary Hermes Bytecode container (`HBC_FILE`).

Sources: [hbctool/__init__.py:1-26]()

---

## Core CLI Workflow (`main`, `disasm`, `asm`)

When the command-line script executes, control flows into `main()` in `hbctool/__init__.py`, which inspects the parsed arguments dictionary returned by `docopt`.

```mermaid
graph TD
    A["CLI Execution"] --> B["hbctool/__init__.py:main()"]
    B --> C["docopt(__doc__)"]
    C --> D{"args['disasm']?"}
    D -- Yes --> E["hbctool/__init__.py:disasm()"]
    D -- No --> F{"args['asm']?"}
    F -- Yes --> G["hbctool/__init__.py:asm()"]
    
    E --> H["hbc.load(f)"]
    H --> I["hasm.dump(hbco, hasmpath)"]
    
    G --> J["hasm.load(hasmpath)"]
    J --> K["hbc.dump(hbco, f)"]
```

### Key Functions in `hbctool/__init__.py`

- **`main()`**: Initializes `docopt` using module docstring, handles version requests via `metadata`, and dispatches to either `disasm()` or `asm()` [hbctool/__init__.py:58-64](). A secondary zero-argument entry point `entry_point()` is provided for compatibility with setuptools [hbctool/__init__.py:66-69]().
- **`disasm(hbcfile, hasmpath)`**: Opens the target HBC binary in read-binary mode, loads it via `hbc.load()`, prints header information (source hash and HBC version), and delegates serialization to `hasm.dump()` [hbctool/__init__.py:30-42]().
- **`asm(hasmpath, hbcfile)`**: Loads the HASM directory structure via `hasm.load()`, inspects the header metadata, and writes out the binary container via `hbc.dump()` [hbctool/__init__.py:44-56]().

Sources: [hbctool/__init__.py:30-69]()

---

## Package Metadata Constants (`metadata.py`)

Project-wide metadata constants are defined in `hbctool/metadata.py`. These variables are imported across the package for version reporting, project identification, and author attributions.

| Variable Name | Type | Value / Description |
| :--- | :--- | :--- |
| `package` | `str` | `'hbctool'` [hbctool/metadata.py:1]() |
| `project` | `str` | `'hbctool'` [hbctool/metadata.py:2]() |
| `version` | `str` | `'0.1.5'` [hbctool/metadata.py:4]() |
| `description` | `str` | Summary of CLI purpose [hbctool/metadata.py:5-6]() |
| `authors` | `list` | `['bongtrop', 'ErbaZZ']` [hbctool/metadata.py:7]() |
| `emails` | `list` | Maintainer email addresses [hbctool/metadata.py:9]() |
| `license` | `str` | `'MIT'` [hbctool/metadata.py:10]() |
| `url` | `str` | Repository URL [hbctool/metadata.py:11]() |

Sources: [hbctool/metadata.py:1-11]()

---

## Pyproject Script Mapping and Packaging

Dependency management and build configuration are handled by Poetry through `pyproject.toml`. The script entry point mapping connects the console command `hbctool` to the Python function `main()` in the `hbctool` package.

```toml
[tool.poetry.scripts]
hbctool = "hbctool:main"
```

```mermaid
graph LR
    A["Console Command: hbctool"] --> B["pyproject.toml: [tool.poetry.scripts]"]
    B --> C["hbctool/__init__.py:main()"]
    C --> D["hbctool/__init__.py:entry_point()"]
```

### Dependencies and Build System
- **Runtime Dependency**: `python = "^3.6"`, `docopt = "^0.6.2"` [pyproject.toml:24-25]()
- **Build Backend**: `poetry.core.masonry.api` [pyproject.toml:31]()

Sources: [pyproject.toml:1-34]()

---

## License

The project is distributed under the MIT License, granting permission free of charge to deal in the software without restriction, including rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies [LICENSE:1-21]().

Sources: [LICENSE:1-21]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hasm.py](hbctool/hasm.py)
- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)
- [hbctool/util.py](hbctool/util.py)

</details>



The core architecture of `hbctool` manages the bidirectional translation between binary Hermes Bytecode (`.hbc`) containers and human-readable Hermes Assembly (`HASM`) directories. A binary file flows through a central dispatcher, gets parsed by version-specific handlers using low-level bit I/O utilities and data-driven structure definitions, and is emitted as an editable HASM workspace. The reverse pipeline reads the HASM workspace and re-encodes it back into binary bytecode.

```mermaid
graph TD
    BinaryFile["BinaryHBCFile"] -->|"hbctool/hbc/__init__.py:load"| Dispatcher["HBCDispatcher"]
    Dispatcher -->|"HBC[version]"| VersionHandler["VersionHandlerClass"]
    VersionHandler -->|"hbctool/hasm.py:dump"| HASMDir["HASMDirectory"]
    HASMDir -->|"hbctool/hasm.py:load"| VersionHandlerBack["VersionHandlerClassBack"]
    VersionHandlerBack -->|"hbctool/hbc/__init__.py:dump"| BinaryFileOut["BinaryHBCFileOut"]

    sub-heading-1["Pipeline Flow"]
```
Sources: [hbctool/hbc/__init__.py:27-53](), [hbctool/hasm.py:33-68](), [hbctool/hasm.py:131-158]()

---

## 2.1 HBC Version Dispatcher

The HBC Version Dispatcher acts as the entry point for inspecting and routing binary Hermes Bytecode streams. It verifies the global file `MAGIC` constant (`0x1700000000000000` or `2240826417119764422`), reads the bytecode version number from the `INIT_HEADER`, and delegates parsing to the appropriate version handler class mapped in the `HBC` dictionary [hbctool/hbc/__init__.py:11-35](). 

It provides four primary functions: `load(f)` for parsing binary streams, `loado(obj)` for loading from in-memory objects, `dump(hbc, f)` for writing binary output, and `dumpo(hbc)` for exporting object representations [hbctool/hbc/__init__.py:27-53]().

For details, see [HBC Version Dispatcher](#2.1).

Sources: [hbctool/hbc/__init__.py:1-53]()

---

## 2.2 HASM Assembly Format

The HASM format represents a disassambled Hermes bytecode container as a structured directory containing metadata (`metadata.json`), string tables (`string.json`), and instruction code (`instruction.hasm`) [hbctool/hasm.py:44-68](). 

The `hbctool/hasm.py` module handles the translation between in-memory `hbc` handler objects and flat files. The `dump()` function serializes strings, metadata, and instructions [hbctool/hasm.py:33-68](), while `load()` parses `metadata.json`, restores strings, and processes the text-based function headers and opcodes via regular expression matching to rebuild the handler state [hbctool/hasm.py:130-158]().

For details, see [HASM Assembly Format](#2.2).

Sources: [hbctool/hasm.py:1-158]()

---

## 2.3 Bit-level I/O Utilities

Hermes bytecode files pack fields at arbitrary bit offsets rather than strict byte boundaries. The `hbctool/util.py` module supplies `BitReader` and `BitWriter` classes to handle granular bit-level reading and writing across stream positions [hbctool/util.py:6-168]().

```mermaid
graph LR
    Stream["RawBinaryStream"] -->|"hbctool/util.py:BitReader"| Reader["BitReader"]
    Reader -->|"hbctool/util.py:read"| FieldParser["StructureFieldParser"]
    FieldParser -->|"hbctool/util.py:readuint/readbits"| Memory["In-MemoryValue"]
    
    Memory -->|"hbctool/util.py:write"| FieldWriter["StructureFieldWriter"]
    FieldWriter -->|"hbctool/util.py:BitWriter"| Writer["BitWriter"]
    Writer -->|"hbctool/util.py:pad"| StreamOut["AlignedBinaryStream"]

    sub-heading-2["Bit I/O Pipeline"]
```
Sources: [hbctool/util.py:6-261]()

These utilities manage internal bit accumulators, byte alignment padding (`pad()`), and conversion helpers (`readuint`, `readint`, `writeuint`, `writebits`) required to decode compact binary structures [hbctool/util.py:76-88, 155-261]().

For details, see [Bit-level I/O Utilities](#2.3).

Sources: [hbctool/util.py:1-339]()

---

## 2.4 Data-Driven Structure and Opcode Definitions

Version modules rely on declarative schema files rather than hardcoded parsing logic. Structure definitions (`structure.json`) describe the sequential layout of binary segments like file headers, function headers, and table offsets. Meanwhile, `opcode.json` (derived from upstream `BytecodeList.def` via `opcode_generator.py`) maps instruction names to their specific operand types, bit widths, and encoding rules.

For details, see [Data-Driven Structure and Opcode Definitions](#2.4).

Sources: [hbctool/hbc/__init__.py:1-53]()

---

# Page: HBC Version Dispatcher

# HBC Version Dispatcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)

</details>



## Purpose and Scope
The HBC Version Dispatcher, located in `hbctool/hbc/__init__.py`, serves as the central routing and abstraction layer for handling different Hermes Bytecode (HBC) file versions. It inspects incoming binary streams or dictionary objects, identifies the bytecode version via magic number and version headers, and instantiates the appropriate version-specific handler (`HBC59`, `HBC62`, `HBC74`, `HBC76`, `HBC84`, or `HBC85`). Furthermore, it exposes uniform serialization and deserialization entry points (`load`, `loado`, `dump`, `dumpo`) used across the entire toolkit.

Sources: `hbctool/hbc/__init__.py:1-54`()

---

## Magic Number and Header Constants
The dispatcher relies on specific binary identifiers to validate that a file is a valid Hermes Bytecode container:

- **`MAGIC`**: A 64-bit integer constant (`2240826417119764422`, or `0x1F19030303030302` / Hermes magic bytes) [hbctool/hbc/__init__.py:11]().
- **`INIT_HEADER`**: A dictionary structure definition containing two fields used to bootstrap parsing: `magic` (64-bit unsigned int) and `version` (32-bit unsigned int) [hbctool/hbc/__init__.py:12-15]().
- **`BYTECODE_ALIGNMENT`**: Integer alignment restriction set to `4` bytes [hbctool/hbc/__init__.py:16]().

Sources: `hbctool/hbc/__init__.py:11-16`()

---

## HBC Version Map
Hermes bytecode formats have evolved across React Native releases. The `HBC` dictionary maps integer version numbers to their respective concrete handler classes, enabling extensible multi-version support [hbctool/hbc/__init__.py:18-25]():

| Version Key | Handler Class | File Module |
| :--- | :--- | :--- |
| `85` | `HBC85` | `hbctool.hbc.hbc85` [hbctool/hbc/__init__.py:3]() |
| `84` | `HBC84` | `hbctool.hbc.hbc84` [hbctool/hbc/__init__.py:4]() |
| `76` | `HBC76` | `hbctool.hbc.hbc76` [hbctool/hbc/__init__.py:5]() |
| `74` | `HBC74` | `hbctool.hbc.hbc74` [hbctool/hbc/__init__.py:6]() |
| `62` | `HBC62` | `hbctool.hbc.hbc62` [hbctool/hbc/__init__.py:7]() |
| `59` | `HBC59` | `hbctool.hbc.hbc59` [hbctool/hbc/__init__.py:8]() |

Sources: `hbctool/hbc/__init__.py:2-25`()

---

## Dispatcher Core Functions

The dispatcher exposes four primary public interfaces for reading and writing bytecode in either raw binary or intermediate dictionary representations:

```mermaid
graph TD
    InputFile["Binary File Stream"] --> LoadFunc["hbctool/hbc/__init__.py:load()"]
    LoadFunc --> BitReaderInst["hbctool/util.py:BitReader"]
    BitReaderInst --> ReadHeader["Read INIT_HEADER"]
    ReadHeader --> Validate["Assert Magic & Version"]
    Validate --> InstHBC["Instantiate HBC[version](f)"]

    InputObj["Dictionary Object"] --> LoadObjFunc["hbctool/hbc/__init__.py:loado()"]
    LoadObjFunc --> ValidateObj["Check header magic & version"]
    ValidateObj --> InstHBCo["HBC[version]() & setObj(obj)"]
```
Sources: `hbctool/hbc/__init__.py:27-46`()

### 1. `load(f)`
Wraps an input file stream `f` in a `BitReader` [hbctool/hbc/__init__.py:28](), reads the `INIT_HEADER` fields (`magic` and `version`) [hbctool/hbc/__init__.py:29-30](), resets the stream pointer [hbctool/hbc/__init__.py:31](), and performs assertion checks [hbctool/hbc/__init__.py:32-33](). If valid, it returns an instantiated version handler parsing the stream [hbctool/hbc/__init__.py:35]().

### 2. `loado(obj)`
Accepts an in-memory dictionary object representation (`obj`) [hbctool/hbc/__init__.py:37](), extracts and validates the header magic and version [hbctool/hbc/__init__.py:38-42](), instantiates the corresponding empty version handler class, and populates it using `setObj(obj)` [hbctool/hbc/__init__.py:44-46]().

### 3. `dump(hbc, f)`
Wraps an output file stream `f` in a `BitWriter` and delegates binary generation to the version handler's `export(f)` method [hbctool/hbc/__init__.py:48-51]().

### 4. `dumpo(hbc)`
Retrieves the dictionary representation of the bytecode container by invoking `hbc.getObj()` [hbctool/hbc/__init__.py:52-53]().

Sources: `hbctool/hbc/__init__.py:27-53`()

---

## Common Handler Interface

All version handlers returned by the dispatcher (`HBC59` through `HBC85`) implement a uniform common interface. This allows higher-level modules (such as the disassembler and assembler) to manipulate bytecode independently of the underlying version specifics.

```mermaid
graph TD
    Caller["hbctool CLI / Assembler"] --> Dispatcher["hbctool/hbc/__init__.py:load() / loado()"]
    Dispatcher --> Handler["Version Handler HBC84/HBC85"]
    Handler --> Interface["Common Handler Interface"]
    Interface --> GetFunc["getFunction()"]
    Interface --> SetFunc["setFunction()"]
    Interface --> GetStr["getString()"]
    Interface --> Export["export(f)"]
    Interface --> GetObj["getObj()"]
```
Sources: `hbctool/hbc/__init__.py:18-35`, `hbctool/hbc/__init__.py:48-53`()

Key methods expected on any version handler instance include:
- `getFunction(index)`: Retrieves parsed function headers and instructions.
- `setFunction(index, data)`: Updates or replaces a function definition.
- `getString(index)`: Resolves string table entries.
- `export(f)`: Serializes the entire bytecode container back into a binary stream via `BitWriter`.
- `getObj()` / `setObj(obj)`: Converts internal structure definitions to/from standard Python dictionaries for JSON/HASM dumping.

Sources: `hbctool/hbc/__init__.py:27-53`()

---

# Page: HASM Assembly Format

# HASM Assembly Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hasm.py](hbctool/hasm.py)

</details>



## Purpose and Scope

This page documents the HASM (Hermes Assembly) intermediate text representation and serialization format implemented in `hbctool/hasm.py`. HASM provides a human-readable and editable text-based format for Hermes Bytecode (HBC) functions, strings, and metadata. This module defines the directory layout (`metadata.json`, `string.json`, and `instruction.hasm`), the text syntax for instructions and operands, and the exact round-trip constraints required for `dump()` and `load()` operations.

Sources: `hbctool/hasm.py`

---

## Directory Layout

When an HBC container is disassembled via `dump(hbc, path, force=False)` [hbctool/hasm.py:33-68](), hbctool creates a target directory containing three core components:

| Component File | Description | Source Reference |
| :--- | :--- | :--- |
| `metadata.json` | Serialized global object representing container-level header and structure metadata via `hbc.getObj()` [hbctool/hasm.py:46](). | `hbctool/hasm.py:45-47` |
| `string.json` | JSON-formatted array of all strings in the bytecode, tracking ID, UTF-16 flag, and string value [hbctool/hasm.py:53-59](). | `hbctool/hasm.py:61-63` |
| `instruction.hasm` | Monolithic text file containing formatted assembly for all functions in the bytecode container [hbctool/hasm.py:65-68](). | `hbctool/hasm.py:65-68` |

Sources: `hbctool/hasm.py`

---

## Function and Instruction Text Syntax

Functions within `instruction.hasm` follow a strict structural grammar defined by `write_func()` [hbctool/hasm.py:8-31]() and parsed by `read_func()` [hbctool/hasm.py:89-129]().

### Function Header Syntax
Each function begins with a header defining its name, parameter count, register count, and symbol count:
```text
Function<functionName>index(paramCount params, registerCount registers, symbolCount symbols):
```
The function block concludes with:
```text
EndFunction
```

### Instruction and Operand Syntax
Inside a function block, instructions are indented with tabs. Each instruction line specifies an opcode followed by a comma-separated list of typed operands using `type:value` syntax:
```text
    OpcodeName          OperandType1:Val1, OperandType2:Val2
```
For string-referencing operands, an optional comment line is appended to assist readability:
```text
    ; Oper[index]: String(val) "string_content"
```

```mermaid
graph TD
    sub5["Natural Language Space: HASM Text File"] --> sub6["Code Entity Space: Text Parsers"]
    sub5 -->| "instruction.hasm" | parseText["read_func & read_all_func"]
    parseText -->| "Extracts Name/Params/Insts" | buildTuple["Function Tuple Structure"]
    buildTuple -->| "hbc.setFunction()" | hbcObj["HBC Handler Instance"]
    
    sub6 -->| "hbctool/hasm.py:89-129" | parseText
    sub6 -->| "hbctool/hasm.py:70-86" | read_all_func
    
    style parseText fill:#fff,stroke:#333,stroke-width:2px
    style buildTuple fill:#fff,stroke:#333,stroke-width:2px
    style hbcObj fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: HASM text parsing flow mapping text representations to internal function tuples.*

Sources: `hbctool/hasm.py`

---

## Dump and Load Round-Trip Rules

The round-trip process translates binary HBC containers into editable HASM directories and reconstructs valid binary-compatible HBC objects from modified HASM files.

```mermaid
graph TD
    sub1["Natural Language Space: File System"] --> sub2["Code Entity Space: Python Functions"]
    sub1 -->| "Directory Path" | loadCall["load(path)"]
    loadCall -->| "Reads metadata.json" | metaLoad["hbcl.loado()"]
    loadCall -->| "Reads string.json" | stringLoad["hbc.setString()"]
    loadCall -->| "Reads instruction.hasm" | funcLoad["read_all_func() & read_func()"]
    funcLoad -->| "Updates Functions" | hbcInstance["HBC Instance"]
    
    sub2 -->| "hbctool/hasm.py:131-158" | loadCall
    sub2 -->| "hbctool/hasm.py:33-68" | dumpCall["dump(hbc, path)"]

    style loadCall fill:#fff,stroke:#333,stroke-width:2px
    style metaLoad fill:#fff,stroke:#333,stroke-width:2px
    style stringLoad fill:#fff,stroke:#333,stroke-width:2px
    style funcLoad fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Architecture of the `dump()` and `load()` round-trip serialization pipeline.*

### Dump Constraints
* **Existing Path Handling**: If `path` already exists and `force=False`, `dump()` prompts the user to delete it or abort with exit code `1337` [hbctool/hasm.py:35-40]().
* **String Encoding**: Strings are exported with explicit UTF-16 indicators derived from header flags [hbctool/hasm.py:53-59]().

### Load Constraints
* **File Existence Assertion**: `load(path)` asserts the existence of `metadata.json`, `string.json`, and `instruction.hasm` before proceeding [hbctool/hasm.py:131-135]().
* **Function ID Bounds**: `read_all_func()` validates parsed function IDs against the expected `functionCount` retrieved from the HBC object to prevent out-of-bounds corruption [hbctool/hasm.py:70-86]().

Sources: `hbctool/hasm.py`

---

# Page: Bit-level I/O Utilities

# Bit-level I/O Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/test.py](hbctool/test.py)
- [hbctool/util.py](hbctool/util.py)

</details>



## Purpose and Scope

The bit-level I/O utilities implemented in `hbctool/util.py` provide low-level byte and bit manipulation capabilities required to parse and serialize packed structures within Hermes Bytecode (HBC) files. Because Hermes heavily packs fields into non-byte-aligned bit widths (such as 7-bit, 15-bit, or 23-bit integers within function headers and small structures), standard file streams are insufficient. 

`hbctool/util.py` defines two primary classes, `BitReader` and `BitWriter`, along with high-level format-driven helper functions (`read`, `write`, `readbits`, `writebits`, `readuint`, `writeuint`) that interface directly with structure specifications.

Sources: `hbctool/util.py:1-340`, `hbctool/test.py:1-112`

---

## `BitWriter` and `BitReader` Implementation

The `BitWriter` class (`hbctool/util.py:6-88`) and `BitReader` class (`hbctool/util.py:89-168`) manage streams at the individual bit level while maintaining compatibility with standard byte streams via a wrapper object `f`.

### `BitWriter`
`BitWriter` accumulates bits into an internal `accumulator` integer field, flushing completed bytes to the underlying stream once `bcount` reaches 8 bits (`hbctool/util.py:34-36`).
* **`_writebit(bit, remaining)`**: Inserts a single bit into `accumulator` at the position designated by `remaining` or current `bcount` and `remained` offsets (`hbctool/util.py:26-36`).
* **`writebits(v, n, remained)`**: Iterates through $n$ bits of value $v$, writing each bit sequentially (`hbctool/util.py:45-53`).
* **`flush()`**: Forces any buffered bits in `accumulator` out to the underlying file object (`hbctool/util.py:62-68`).
* **`pad(alignment)`**: Ensures the stream write position is aligned to a boundary up to 8 bytes by appending zero-bytes (`hbctool/util.py:76-84`).

### `BitReader`
`BitReader` reads byte chunks into an internal `accumulator` and extracts bits sequentially from most-significant to least-significant bits.
* **`_readbit(remaining)`**: Fetches a new byte from the input stream when `bcount` is zero, then extracts the requested bit (`hbctool/util.py:102-116`).
* **`readbits(n, remained)`**: Reads $n$ bits as an integer, handling bit-clearance rules when `remained` boundaries are crossed (`hbctool/util.py:128-138`).
* **`pad(alignment)`**: Advances the reader position to match the specified byte alignment boundary (`hbctool/util.py:155-163`).

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]

    sub5 -->|StreamInitialization| sub6
    
    sub6 --> ByteStream["ByteIO / Binary File"]
    ByteStream -->|RawBytes| BitReader["hbctool/util.py:BitReader"]
    BitReader -->|BitExtraction| ReadBits["BitReader.readbits()"]
    ReadBits -->|ParsedFields| StructureParser["Parser Modules"]

    StructureParser -->|PackedValues| BitWriter["hbctool/util.py:BitWriter"]
    BitWriter -->|BitAccumulation| WriteBits["BitWriter.writebits()"]
    WriteBits -->|SerializedBytes| ByteStreamOut["ByteIO / Binary File"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `hbctool/util.py:6-168`, `hbctool/test.py:13-28`*

---

## Structure-Defined Field Operations

To simplify reading and writing fields defined by schema lists (such as `["bit", 25, 1]` or `["uint", 32, 1]`), `hbctool/util.py` provides high-level helper functions.

### Reading Helpers
* **`readuint(f, bits, signed)`**: Reads an unsigned integer of arbitrary bit length (must be a multiple of 8 for byte streams) or falls back to byte reads (`hbctool/util.py:171-189`).
* **`readint(f, bits)`**: Wrapper around `readuint` with `signed=True` (`hbctool/util.py:190-192`).
* **`readbits(f, bits)`**: Reads bit-level fields, crossing byte boundaries if `bits` exceeds the remaining bits in the current accumulator byte (`hbctool/util.py:193-215`).
* **`read(f, format)`**: Parses a tuple or list descriptor format `[type, bits, count]`, invoking `readuint`, `readint`, or `readbits` depending on the `type` (`hbctool/util.py:217-236`).

### Writing Helpers
* **`writeuint(f, v, bits, signed)`**: Serializes unsigned or signed integers of given bit widths to the underlying `BitWriter` (`hbctool/util.py:238-253`).
* **`writebits(f, v, bits)`**: Writes arbitrary bit-width integers to a `BitWriter` stream (`hbctool/util.py:257-261`).

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]

    sub1 -->|FormatDescriptor| sub2

    sub2 --> ReadFunc["hbctool/util.py:read(f, format)"]
    ReadFunc --> CheckType{"format[0] type?"}
    
    CheckType -->|uint| ReadUInt["hbctool/util.py:readuint()"]
    CheckType -->|int| ReadInt["hbctool/util.py:readint()"]
    CheckType -->|bit| ReadBits["hbctool/util.py:readbits()"]

    ReadUInt --> BitReader["hbctool/util.py:BitReader"]
    ReadInt --> BitReader
    ReadBits --> BitReader

    classDef default stroke:#000,fill:#fff;
```
*Sources: `hbctool/util.py:171-261`*

---

## Alignment and Padding

Hermes bytecode structures frequently require byte alignment (e.g., 2-byte, 4-byte, or 8-byte alignment) before writing headers or tables. 

* Both `BitWriter.pad(alignment)` and `BitReader.pad(alignment)` validate that the `alignment` parameter is a positive power-of-two integer up to 8 (`hbctool/util.py:76-77`, `155-156`).
* Alignment is computed relative to the current stream position (`tell()`):
  $$\text{padding bytes} = (\text{alignment} - (\text{tell}() \pmod{\text{alignment}})) \pmod{\text{alignment}}$$

Sources: `hbctool/util.py:76-84`, `hbctool/util.py:155-163`

---

## Testing and Verification

The bit-level I/O logic is verified via unit tests in `hbctool/test.py` (`TestFileUtilization`), using a mock byte stream implementation (`ByteIO`) to assert correct bit packing and unpacking behavior.

* **`ByteIO`**: An in-memory buffer class implementing `read()`, `write()`, and byte operations (`hbctool/test.py:13-28`).
* **`test_bit_writer`**: Tests writing packed bitfields (e.g., 25-bit offset, 7-bit paramCount, 15-bit bytecodeSizeInBytes, 17-bit functionName) and asserts exact hexadecimal byte output (`hbctool/test.py:30-58`).
* **`test_bit_reader`**: Verifies that `BitReader` correctly decodes the packed hexadecimal buffers back into their respective integer values (`hbctool/test.py:59-84`).
* **`test_conversion`**: Performs a round-trip check ensuring data integrity through `BitWriter` and `BitReader` instances (`hbctool/test.py:85-106`).

Sources: `hbctool/test.py:1-112`

---

# Page: Data-Driven Structure and Opcode Definitions

# Data-Driven Structure and Opcode Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc84/__init__.py](hbctool/hbc/hbc84/__init__.py)
- [hbctool/hbc/hbc84/data/opcode.json](hbctool/hbc/hbc84/data/opcode.json)
- [hbctool/hbc/hbc84/data/structure.json](hbctool/hbc/hbc84/data/structure.json)
- [hbctool/hbc/hbc84/parser.py](hbctool/hbc/hbc84/parser.py)
- [hbctool/hbc/hbc84/tool/opcode_generator.py](hbctool/hbc/hbc84/tool/opcode_generator.py)
- [hbctool/hbc/hbc85/data/structure.json](hbctool/hbc/hbc85/data/structure.json)

</details>



## Purpose and Scope
This page details the data-driven architecture used by `hbctool` to process Hermes Bytecode files across different version modules. Instead of hardcoding binary layouts and instruction semantics, version packages (such as `hbctool/hbc/hbc84/`) define file layouts using `structure.json` and instruction operands using `opcode.json`. Furthermore, `opcode_generator.py` automates the derivation of `opcode.json` directly from Hermes source definitions (`BytecodeList.def`).

---

## 1. Binary Segment Definitions via `structure.json`

The file `hbctool/hbc/hbc84/data/structure.json` defines the precise bit-level and byte-level layout of all container segments, headers, and table entries. Each key in the JSON dictionary maps to either an array representing a primitive field (`[type, width_in_bits, count]`) or a nested dictionary of fields.

The schema types supported by the parsing engine include:
- `uint`: Unsigned integer fields with explicit bit widths (e.g., 8, 32, 64 bits).
- `bit`: Bit-packed fields sharing a storage unit (e.g., `SmallFuncHeader` or `SmallStringTableEntry`).

### Structure Schema Example
```json
{
    "header": {
        "magic": ["uint", 64, 1],
        "version": ["uint", 32, 1],
        "sourceHash": ["uint", 8, 20],
        ...
    },
    "SmallFuncHeader": {
        "offset": ["bit", 25, 1],
        "paramCount": ["bit", 7, 1],
        "bytecodeSizeInBytes": ["bit", 15, 1],
        "functionName": ["bit", 17, 1],
        ...
    }
}
```
*(See full definitions in `[hbctool/hbc/hbc84/data/structure.json:1-71]()` and `[hbctool/hbc/hbc85/data/structure.json:1-71]()`)*

### Consumption in Parser
The `hbctool/hbc/hbc84/parser.py` module loads `structure.json` at initialization and iterates through the dictionary definitions to read or write binary segments sequentially via bit-level I/O utility functions:

```python
structure = json.load(open(f"{basepath}/data/structure.json", "r"))
headerS = structure["header"]
```
*(Cited from `[hbctool/hbc/hbc84/parser.py:14-18]()`)*

During parsing (`[hbctool/hbc/hbc84/parser.py:32-169]()`), segments are populated dynamically:
```python
header = {}
for key in headerS:
    header[key] = read(f, headerS[key])
```
*(Cited from `[hbctool/hbc/hbc84/parser.py:36-39]()`)*

### Diagram: Data-Driven Parsing Flow

```mermaid
graph TD
    BytecodeFile["BytecodeFileBytes"] -->|Input Stream| Parser["hbctool/hbc/hbc84/parser.py:parse"]
    StructureJSON["hbctool/hbc/hbc84/data/structure.json"] -->|Field Schemas| Parser
    Parser -->|Reads Fields via| UtilReader["hbctool/util.py:read"]
    Parser -->|Outputs Structured Dict| ObjDict["ParsedObjectDictionary"]

    subcode["Code Entity Space"]
        Parser
        StructureJSON
        UtilReader
        ObjDict
    end
```

**Sources:**
- `hbctool/hbc/hbc84/data/structure.json:1-71`
- `hbctool/hbc/hbc84/parser.py:14-169`

---

## 2. Instruction Operand Definitions via `opcode.json`

Instruction sets vary across Hermes versions. The file `hbctool/hbc/hbc84/data/opcode.json` maps every Hermes bytecode instruction name to an ordered list of its operand types.

### Operand Types and Modifiers
- Register Operands: `Reg8`, `Reg32`
- Immediate Integers: `UInt8`, `UInt16`, `UInt32`, `Int32`
- Addresses (Jumps): `Addr8`, `Addr32`
- String Reference Modifier: `:S` suffix appended to integer types (e.g., `UInt32:S`, `UInt16:S`, `UInt8:S`) indicating that the numeric operand acts as an index into the string table.

### Opcode Mapping Example
```json
{
    "Unreachable": [],
    "NewObjectWithBuffer": [
        "Reg8",
        "UInt16",
        "UInt16",
        "UInt16",
        "UInt16"
    ],
    "DeclareGlobalVar": [
        "UInt32:S"
    ],
    "GetById": [
        "Reg8",
        "Reg8",
        "UInt8",
        "UInt16:S"
    ]
}
```
*(Cited from `[hbctool/hbc/hbc84/data/opcode.json:1-254]()`)*

**Sources:**
- `hbctool/hbc/hbc84/data/opcode.json:1-361`

---

## 3. Opcode Generation Pipeline (`opcode_generator.py`)

To prevent manual maintenance of `opcode.json`, version modules include `hbctool/hbc/hbc84/tool/opcode_generator.py`. This script parses Hermes' native C++ definitions (`BytecodeList.def`) and generates `opcode.json` automatically.

### Code Flow and Parsing Logic
1. **Reads Raw Definitions:** Opens `hbctool/hbc/hbc84/raw/BytecodeList.def` line by line (`[hbctool/hbc/hbc84/tool/opcode_generator.py:7-10]()`).
2. **Matches Opcode Macros:** Searches for `DEFINE_OPCODE_X(...)` patterns, extracting the instruction name and its operand type parameters (`[hbctool/hbc/hbc84/tool/opcode_generator.py:43-47]()`).
3. **Applies String Modifiers:** Matches `OPERAND_STRING_ID(name, operandID)` lines and appends the `:S` suffix to the corresponding operand type (`[hbctool/hbc/hbc84/tool/opcode_generator.py:49-59]()`).
4. **Expands Jumps:** Matches `DEFINE_JUMP_X` macros to automatically register both standard and `Long` jump variants with address and register operands (`[hbctool/hbc/hbc84/tool/opcode_generator.py:61-67]()`).
5. **Serializes Output:** Dumps the resulting dictionary into `hbctool/hbc/hbc84/data/opcode.json` (`[hbctool/hbc/hbc84/tool/opcode_generator.py:90-92]()`).

### Diagram: Opcode Generation Pipeline

```mermaid
graph TD
    DefFile["hbctool/hbc/hbc84/raw/BytecodeList.def"] -->|File Read Lines| GenScript["hbctool/hbc/hbc84/tool/opcode_generator.py"]
    GenScript -->|Matches DEFINE_OPCODE| AddOpFunc["hbctool/hbc/hbc84/tool/opcode_generator.py:addOp"]
    GenScript -->|Matches OPERAND_STRING_ID| StringMod["Appends ':S' Suffix"]
    GenScript -->|Matches DEFINE_JUMP| JumpGen["Generates Jump / JumpLong Variants"]
    AddOpFunc -->|Builds Dictionary| OpcodeJSON["hbctool/hbc/hbc84/data/opcode.json"]
    StringMod --> OpcodeJSON
    JumpGen --> OpcodeJSON
    OpcodeJSON -->|Loaded By| Translator["hbctool/hbc/hbc84/translator.py"]

    subcode["Code Entity Space"]
        GenScript
        AddOpFunc
        OpcodeJSON
        Translator
    end
```

### Key Excerpt from `opcode_generator.py`
```python
if line.startswith("DEFINE_OPCODE_"):
    match = re.search(r'\((\w+)((, \w+)*)\)', line)
    name = match.group(1)
    operands = match.group(2).split(', ')[1:]
    addOp(name, operands)

elif line.startswith("OPERAND_STRING_ID"):
    match = re.search(r'\((\w+), (\w+)\)', line)
    name = match.group(1)
    operandID = int(match.group(2)) - 1
    json_op[name][operandID] += ":S"
```
*(Cited from `[hbctool/hbc/hbc84/tool/opcode_generator.py:43-59]()`)*

**Sources:**
- `hbctool/hbc/hbc84/tool/opcode_generator.py:1-93`

---

# Page: Hermes Bytecode File Format

# Hermes Bytecode File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h](hbctool/hbc/hbc84/raw/BytecodeFileFormat.h)
- [hbctool/hbc/hbc84/raw/BytecodeList.def](hbctool/hbc/hbc84/raw/BytecodeList.def)
- [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h](hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h)
- [hbctool/hbc/hbc85/raw/BytecodeFileFormat.h](hbctool/hbc/hbc85/raw/BytecodeFileFormat.h)

</details>



## Purpose and Scope

This section serves as a high-level reference for the Hermes Bytecode (HBC) container format parsed and generated by `hbctool`. The HBC file format is a tightly packed binary representation optimized for fast startup and efficient execution within the Hermes JavaScript engine. It contains global file headers, function metadata headers, string tables, regular expression storage, CommonJS module lists, and serialized literal pools. 

This page provides an architectural overview of how these binary structures relate to one another. For deep technical specifications, algorithms, and bit layouts, refer to the child pages:
- File Layout, Headers and String Tables: See [#3.1]()
- Serialized Literal Pool (Arrays, Object Keys/Values): See [#3.2]()
- Instruction Set and Operand Types: See [#3.3]()

---

## HBC Container Architecture

```mermaid
graph TD
    sub0["BytecodeFileHeader"] --> sub1["SmallStringTableEntry"]
    sub0 --> sub2["FuncHeader"]
    sub0 --> sub3["SerializedLiteralGenerator"]
    sub0 --> sub4["BytecodeList.def"]

    style sub0 fill:none,stroke:#000,stroke-width:2px
    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
    style sub3 fill:none,stroke:#000,stroke-width:2px
    style sub4 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: HBC Container Layout and Code Entity Mapping*

Sources: `hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:69-142`(), `hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:54-88`()

---

## 3.1. File Layout, Headers and String Tables

The binary container begins with a primary file header (`BytecodeFileHeader`) that specifies global properties such as magic numbers, version identifiers, section lengths, and counts for strings, functions, and buffers [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:69-142](). Function metadata is stored sequentially using compact representations (`SmallFuncHeader` or overflowed `FuncHeader`) to minimize cache line misses during execution.

String tables utilize packed entries (`SmallStringTableEntry`) combining UTF-16 flags, bit-field offsets, and string lengths, falling back to overflow entries when limits are exceeded [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:162-197](). The raw character blob stores UTF-8 or UTF-16 encoded strings referenced throughout bytecode instructions.

For detailed parsing logic, header bitfields, and storage formats, see [File Layout, Headers and String Tables](#3.1).

Sources: `hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:69-197`()

---

## 3.2. Serialized Literal Pool (Arrays, Object Keys/Values)

Literal values for arrays and objects are stored in compact, variable-length serialized buffers (`SerializedLiteralGenerator`). To conserve space, sequences of similarly typed literals are preceded by tags encoding both the data type and sequence length [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:22-53]().

Supported tag types include `NullTag`, `TrueTag`, `FalseTag`, `NumberTag`, `LongStringTag`, `ShortStringTag`, `ByteStringTag`, and `IntegerTag`, distinguished using a bitwise `TagMask` [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:69-77](). Values are decoded from these buffers during disassembly and re-encoded during assembly.

For complete details on tag decoding masks and buffer parsing routines, see [Serialized Literal Pool (Arrays, Object Keys/Values)](#3.2).

```mermaid
graph TD
    SLP["SerializedLiteralGenerator"] --> T1["NullTag"]
    SLP --> T2["TrueTag/FalseTag"]
    SLP --> T3["NumberTag"]
    SLP --> T4["StringTags: Long/Short/Byte"]
    SLP --> T5["IntegerTag"]

    style SLP fill:none,stroke:#000,stroke-width:2px
    style T1 fill:none,stroke:#000,stroke-width:2px
    style T2 fill:none,stroke:#000,stroke-width:2px
    style T3 fill:none,stroke:#000,stroke-width:2px
    style T4 fill:none,stroke:#000,stroke-width:2px
    style T5 fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Serialized Literal Pool Tag Hierarchy*

Sources: `hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:54-88`()

---

## 3.3. Instruction Set and Operand Types

Hermes bytecode instructions are generated from definition files (`BytecodeList.def`), which define the complete opcode inventory and their corresponding operand signatures. Operand types vary from register references (`Reg8`, `Reg32`) and immediate integers (`UInt8`, `UInt16`, `UInt32`, `Imm32`) to jump addresses (`Addr8`, `Addr32`) and floating-point doubles (`Double`) [hbctool/hbc/hbc84/raw/BytecodeList.def:61-69]().

String references are explicitly flagged (often denoted with `:S`), linking instructions directly to the string table. The instruction set includes register operations, control flow jumps, object/array allocations (`NewObjectWithBuffer`, `NewArrayWithBuffer`), and arithmetic evaluations.

For a full catalog of opcodes, operand types, and instruction categorization, see [Instruction Set and Operand Types](#3.3).

Sources: `hbctool/hbc/hbc84/raw/BytecodeList.def:61-105`()

---

# Page: File Layout, Headers and String Tables

# File Layout, Headers and String Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc59/raw/BytecodeFileFormat.h](hbctool/hbc/hbc59/raw/BytecodeFileFormat.h)
- [hbctool/hbc/hbc59/raw/BytecodeList.def](hbctool/hbc/hbc59/raw/BytecodeList.def)
- [hbctool/hbc/hbc59/raw/SerializedLiteralGenerator.h](hbctool/hbc/hbc59/raw/SerializedLiteralGenerator.h)
- [hbctool/hbc/hbc62/raw/BytecodeFileFormat.h](hbctool/hbc/hbc62/raw/BytecodeFileFormat.h)
- [hbctool/hbc/hbc74/raw/BytecodeFileFormat.h](hbctool/hbc/hbc74/raw/BytecodeFileFormat.h)
- [hbctool/hbc/hbc76/raw/BytecodeFileFormat.h](hbctool/hbc/hbc76/raw/BytecodeFileFormat.h)
- [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h](hbctool/hbc/hbc84/raw/BytecodeFileFormat.h)
- [hbctool/hbc/hbc84/raw/BytecodeList.def](hbctool/hbc/hbc84/raw/BytecodeList.def)
- [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h](hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h)

</details>



## Purpose and Scope
This page details the binary layout of the Hermes Bytecode (HBC) container format, focusing on the global `BytecodeFileHeader`, the distinction between compact and overflowed function headers (`SmallFuncHeader` vs `FuncHeader`), the string table design using `SmallStringTableEntry` and `OverflowStringTableEntry`, and the underlying UTF-8/UTF-16 string storage mechanisms.

Sources: `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:1-206]()`, `[hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:1-201]()`

---

## 1. Global `BytecodeFileHeader`

The binary file begins with a fixed-size `BytecodeFileHeader` that describes the offsets, counts, and sizes of all subsequent sections within the HBC file. Across different Hermes bytecode versions (e.g., HBC74 and HBC84), the header layout maintains core metadata fields while adapting specific fields like segment identifiers and source counts.

### Key Fields in `BytecodeFileHeader`
* `magic`: A 64-bit magic number (`0x1F1903C103BC1FC6`), representing "Hermes" in ancient Greek encoded in UTF-16BE and truncated to 8 bytes, or its bitwise negation (`DELTA_MAGIC`) for delta-prepped files `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:25-30]()`.
* `version`: The bytecode version integer (e.g., `74`, `84`) `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:33]()`.
* `sourceHash`: SHA-1 hash of the source code `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:74]()`.
* `fileLength`: Total length of the binary file `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:75]()`.
* `functionCount`: Total number of functions defined in the bytecode module `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:77]()`.
* `stringCount` & `overflowStringCount`: Counts for standard and overflowed string table entries `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:80-81]()`.
* `stringStorageSize`: Total bytes allocated in the raw string content blob `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:82]()`.
* `options`: A `BytecodeOptions` bitfield union storing flags like `staticBuiltins` and `cjsModulesStaticallyResolved` `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:52-60]()`.

### Diagram: Header Structure to Code Entities
```mermaid
graph TD
    File[""Hermes Bytecode File""] --> Header[""BytecodeFileHeader (hbctool/hbc/hbc74/raw/BytecodeFileFormat.h)""]
    Header --> Magic[""uint64_t magic (MAGIC)""]
    Header --> Version[""uint32_t version""]
    Header --> Counts[""Function & String Counts (functionCount, stringCount)""]
    Header --> Buffers[""Buffer Sizes (arrayBufferSize, objKeyBufferSize)""]
    Header --> Opts[""BytecodeOptions options""]
```
Sources: `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:25-141]`, `[hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:26-142]()`

---

## 2. Function Headers: `SmallFuncHeader` vs Overflowed `FuncHeader`

Hermes bytecode optimizes function header storage by utilizing compact structures (`SmallFuncHeader`) for functions whose attributes fit within restricted bit widths, falling back to overflowed/extended `FuncHeader` structures when parameters, register counts, or bytecode offsets exceed small-field limits.

* `FunctionHeaderFlag`: Manages function-level compilation flags such as `prohibitInvoke`, `strictMode`, `hasExceptionHandler`, `hasDebugInfo`, and `overflowed` `[hbctool/hbc/hbc59/raw/BytecodeFileFormat.h:193-206]()`.
* If the `overflowed` flag or attribute limits are crossed, the parser reads an extended header layout.

### Diagram: Function Header Dispatch
```mermaid
graph TD
    Stream[""Bytecode Binary Stream""] --> ReadHeader[""Function Header Parser""]
    ReadHeader --> CheckFlag{""Is overflowed flag set?""}
    CheckFlag -- ""No"" --> Small[""SmallFuncHeader (Compact Bitfields)""]
    CheckFlag -- ""Yes"" --> Overflow[""Overflowed FuncHeader (Extended Layout)""]
```
Sources: `[hbctool/hbc/hbc59/raw/BytecodeFileFormat.h:193-206]()`

---

## 3. String Table and Overflow Entries

The string table consists of an array of fixed-size `SmallStringTableEntry` structures, immediately followed by an array of `OverflowStringTableEntry` structures for strings whose lengths or storage offsets exceed the bitfield capacities of the small entries `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:143-145]`.

### `SmallStringTableEntry` Bitfield Layout
Each `SmallStringTableEntry` is exactly 4 bytes (`32 bits`) structured as follows:
* `isUTF16`: 1 bit (indicates whether the string is stored in UTF-16 encoding) `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:154]()`.
* `offset`: 23 bits (byte offset into the string storage blob) `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:155]()`.
* `length`: 8 bits (string length in characters/bytes) `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:156]()`.

When `length == INVALID_LENGTH` (`(1 << 8) - 1`), the entry is considered overflowed, and its `offset` field indexes into the `OverflowStringTableEntry` array `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:159-195]()`.

```c++
struct SmallStringTableEntry {
  uint32_t isUTF16 : 1;
  uint32_t offset : 23;
  uint32_t length : 8;
  // ...
};
```
*(Reference implementation: `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:146-181]()*)*

Sources: `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:143-195]()`

---

## 4. String Storage (UTF-8 / UTF-16)

String content is packed into a contiguous byte blob defined by `stringStorageSize` in the `BytecodeFileHeader` `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:82]()`. 

* **UTF-8 Strings**: Stored as standard null-terminated or length-prefixed ASCII/UTF-8 byte sequences when `isUTF16` is `0`.
* **UTF-16 Strings**: Stored as arrays of 16-bit code units (`uint16_t`) when `isUTF16` is `1`.

The string table parser resolves string references by reading the corresponding `SmallStringTableEntry`, checking for overflow status, and slicing the string storage blob using the resolved offset and length.

Sources: `[hbctool/hbc/hbc74/raw/BytecodeFileFormat.h:143-195]()`

---

# Page: Serialized Literal Pool (Arrays, Object Keys/Values)

# Serialized Literal Pool (Arrays, Object Keys/Values)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc62/raw/SerializedLiteralGenerator.h](hbctool/hbc/hbc62/raw/SerializedLiteralGenerator.h)
- [hbctool/hbc/hbc74/raw/SerializedLiteralGenerator.h](hbctool/hbc/hbc74/raw/SerializedLiteralGenerator.h)
- [hbctool/hbc/hbc76/raw/SerializedLiteralGenerator.h](hbctool/hbc/hbc76/raw/SerializedLiteralGenerator.h)
- [hbctool/hbc/hbc85/__init__.py](hbctool/hbc/hbc85/__init__.py)
- [hbctool/hbc/hbc85/raw/SerializedLiteralGenerator.h](hbctool/hbc/hbc85/raw/SerializedLiteralGenerator.h)

</details>



The Serialized Literal Pool (SLP) is a compressed storage format used in Hermes bytecode to represent sequences of literals (such as array elements, object keys, and object values). The layout is designed to minimize space overhead by grouping sequences of similarly typed literals and using variable-length tags and value widths. 

This page details the bit-level tag structure, type definitions, and the Python implementation used by `hbctool` to decode these buffers via `_checkBufferTag` and `_SLPToString`.

Sources: [hbctool/hbc/hbc85/__init__.py:1-200](), [hbctool/hbc/hbc85/raw/SerializedLiteralGenerator.h:1-93]()

## SLP Tag Structure and Bit Masks

The SLP format differentiates between short sequences (fewer than 16 items) and long sequences (up to 4095 items) using the most significant bit (MSB) of the tag byte(s).

1. **Short Sequences (< 16 items)**: Packed into a single byte.
   ```
   0 ttt llll
   | |   |
   7 6   3  0
   ```
   - Bit 7 is `0`.
   - Bits 6-4 (`ttt`) represent the type tag (`TagMask = 0x70`) [hbctool/hbc/hbc85/__init__.py:14]().
   - Bits 3-0 (`llll`) represent the sequence length (0 to 15).

2. **Long Sequences (16 to 4095 items)**: Spans two bytes.
   ```
   1  ttt  llll,llllllll
   |  |    |
   15 14   11          0
   ```
   - Bit 15 is `1`.
   - Bits 14-12 (`ttt`) represent the type tag.
   - Bits 11-0 (`llll,llllllll`) represent the sequence length (up to 4095).

### Literal Type Tags
The following tag constants define the sequence types within the pool:
- `NullTag = 0` [hbctool/hbc/hbc85/__init__.py:6]()
- `TrueTag = 1 << 4` [hbctool/hbc/hbc85/__init__.py:7]()
- `FalseTag = 2 << 4` [hbctool/hbc/hbc85/__init__.py:8]()
- `NumberTag = 3 << 4` [hbctool/hbc/hbc85/__init__.py:9]()
- `LongStringTag = 4 << 4` [hbctool/hbc/hbc85/__init__.py:10]()
- `ShortStringTag = 5 << 4` [hbctool/hbc/hbc85/__init__.py:11]()
- `ByteStringTag = 6 << 4` [hbctool/hbc/hbc85/__init__.py:12]()
- `IntegerTag = 7 << 4` [hbctool/hbc/hbc85/__init__.py:13]()

Sources: [hbctool/hbc/hbc85/__init__.py:6-14](), [hbctool/hbc/hbc85/raw/SerializedLiteralGenerator.h:65-78]()

Title: "Bitmask Tag Extraction Layout"
```mermaid
graph TD
    TagByte["ByteBuffer[iid]"] --> CheckMSB{"Bit 7 Set?"}
    CheckMSB -->|No| ShortSeq["Short Sequence: 1 Byte Tag"]
    CheckMSB -->|Yes| LongSeq["Long Sequence: 2 Byte Tag"]
    ShortSeq --> ExtractShort["Length = keyTag & 0x0f\nTag = keyTag & 0x70"]
    LongSeq --> ExtractLong["Length = ((keyTag & 0x0f) << 8) | buf[iid + 1]\nTag = keyTag & 0x70"]
```
Sources: [hbctool/hbc/hbc85/__init__.py:146-152]()

## Buffer Decoding: `_checkBufferTag` and `_SLPToString`

To parse arrays or object property tables from raw bytecode buffers, handlers implement tag inspection and value parsing logic. In `HBC85`, this is handled by `_checkBufferTag()` and `_SLPToString()`.

### `_checkBufferTag`
This function examines the tag at index `iid` in the buffer `buf`. If the highest bit (`0x80`) is set, it reads an additional byte to compute a 12-bit length; otherwise, it extracts a 4-bit length. It always masks the type bits using `TagMask` (`0x70`).

### `_SLPToString`
Once the tag type and sequence length are known, `_SLPToString` advances the buffer index (`ind`) based on the data type width:
- **ByteStringTag**: Reads 1 byte (`val = buf[start]`, offset +1).
- **ShortStringTag**: Reads 2 bytes (little-endian unsigned short, offset +2).
- **LongStringTag / IntegerTag**: Reads 4 bytes (little-endian unsigned long, offset +4).
- **NumberTag**: Reads 8 bytes (IEEE 754 double precision float, offset +8).
- **NullTag / TrueTag / FalseTag**: Consumes 0 additional bytes (values are derived directly from the tag).

Sources: [hbctool/hbc/hbc85/__init__.py:146-189]()

Title: "SLP Decoding Data Flow"
```mermaid
graph TD
    GetArray["HBC85.getArray(aid)"] --> CheckTag["HBC85._checkBufferTag(buf, aid)"]
    CheckTag --> Loop["Iterate over sequence length"]
    Loop --> ParseVal["HBC85._SLPToString(tag, buf, iid, ind)"]
    ParseVal --> SwitchType{"Match tag type"}
    SwitchType -->|ByteStringTag| Read1["Read 1 Byte"]
    SwitchType -->|ShortStringTag| Read2["Read 2 Bytes (uint16)"]
    SwitchType -->|LongStringTag/IntegerTag| Read4["Read 4 Bytes (uint32)"]
    SwitchType -->|NumberTag| Read8["Read 8 Bytes (double)"]
    SwitchType -->|Null/True/False| Read0["No extra bytes"]
    Read1 --> Append["Append to Array"]
    Read2 --> Append
    Read4 --> Append
    Read8 --> Append
    Read0 --> Append
```
Sources: [hbctool/hbc/hbc85/__init__.py:146-200]()

---

# Page: Instruction Set and Operand Types

# Instruction Set and Operand Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc62/raw/BytecodeList.def](hbctool/hbc/hbc62/raw/BytecodeList.def)
- [hbctool/hbc/hbc74/raw/BytecodeList.def](hbctool/hbc/hbc74/raw/BytecodeList.def)
- [hbctool/hbc/hbc76/raw/BytecodeList.def](hbctool/hbc/hbc76/raw/BytecodeList.def)
- [hbctool/hbc/hbc84/data/opcode.json](hbctool/hbc/hbc84/data/opcode.json)
- [hbctool/hbc/hbc85/raw/BytecodeList.def](hbctool/hbc/hbc85/raw/BytecodeList.def)

</details>



## Purpose and Scope

This page provides a technical reference for the Hermes bytecode instruction set and operand types utilized across different Hermes Bytecode (HBC) versions in `hbctool`. It details how instructions are defined in raw Hermes upstream definitions (`BytecodeList.def`), how operands are typed and formatted (including register indices, numeric immediates, jump addresses, and string table references), and how these definitions map into structural representations used by the disassembler and assembler subsystems.

---

## Operand Types Reference

Hermes bytecode instructions accept a fixed sequence of operands that dictate register allocations, constant table offsets, jump targets, and immediate values. These operand types are formally declared in version-specific C++ header definitions (`BytecodeList.def`) and mirrored in structured JSON metadata (`opcode.json`).

The core operand types recognized by `hbctool` include:

| Operand Type | C++ Underlying Type | Description |
| :--- | :--- | :--- |
| `Reg8` | `uint8_t` | 8-bit register index representing local variables or temporary evaluation stack slots [hbctool/hbc/hbc85/raw/BytecodeList.def:61]() |
| `Reg32` | `uint32_t` | 32-bit register index used in long-form register access (`MovLong`) [hbctool/hbc/hbc85/raw/BytecodeList.def:62]() |
| `UInt8` | `uint8_t` | 8-bit unsigned integer immediate (e.g., environment nesting levels) [hbctool/hbc/hbc85/raw/BytecodeList.def:63]() |
| `UInt16` | `uint16_t` | 16-bit unsigned integer immediate (e.g., small buffer size hints) [hbctool/hbc/hbc85/raw/BytecodeList.def:64]() |
| `UInt32` | `uint32_t` | 32-bit unsigned integer immediate (e.g., extended buffer indices) [hbctool/hbc/hbc85/raw/BytecodeList.def:65]() |
| `Addr8` | `int8_t` | 8-bit signed relative branch offset for local control flow [hbctool/hbc/hbc85/raw/BytecodeList.def:66]() |
| `Addr32` | `int32_t` | 32-bit signed relative branch offset for extended control flow jumps [hbctool/hbc/hbc85/raw/BytecodeList.def:67]() |
| `Imm32` | `int32_t` | 32-bit signed immediate integer constant [hbctool/hbc/hbc85/raw/BytecodeList.def:68]() |
| `Double` | `double` | Double-precision floating-point immediate value [hbctool/hbc/hbc85/raw/BytecodeList.def:69]() |

### String Reference Suffix (`:S`)

Operands specifying string pool references carry a `:S` type modifier suffix in `opcode.json` (e.g., `UInt8:S`, `UInt16:S`, `UInt32:S`) [hbctool/hbc/hbc84/data/opcode.json:247-260](). When the translator encounters an operand flagged with `:S`, it automatically resolves the raw numeric index to or from the string table during disassembly and assembly passes.

```json
"DeclareGlobalVar": [
    "UInt32:S"
],
"GetById": [
    "Reg8",
    "Reg8",
    "UInt8",
    "UInt16:S"
]
```

Sources: [hbctool/hbc/hbc85/raw/BytecodeList.def:61-69](), [hbctool/hbc/hbc84/data/opcode.json:240-272]()

---

## Opcode Definitions and Categories

Opcodes are generated from the upstream Hermes `BytecodeList.def` file macros (`DEFINE_OPCODE_0` through `DEFINE_OPCODE_6`), which associate an instruction name with its ordered sequence of operand types [hbctool/hbc/hbc85/raw/BytecodeList.def:12-32](). 

```mermaid
graph TD
    subgraph "Upstream Source"
        BD["BytecodeList.def"]
    end
    subgraph "Generator Pipeline"
        OG["opcode_generator.py"]
    end
    subgraph "hbctool Entities"
        OJ["opcode.json"]
        TR["translator.py"]
    end
    BD -->|Parsed by| OG
    OG -->|Generates| OJ
    OJ -->|Consumed by| TR
```
Sources: [hbctool/hbc/hbc85/raw/BytecodeList.def:12-32](), [hbctool/hbc/hbc84/data/opcode.json:1-15]()

### Instruction Categories

Instructions fall into several functional groupings based on their behavior within the Hermes VM execution model:

1. **Object and Array Allocation**: Instructions like `NewObject`, `NewObjectWithBuffer`, `NewArray`, and `NewArrayWithBuffer` allocate container instances, referencing static buffer tables for initial property keys and values [hbctool/hbc/hbc85/raw/BytecodeList.def:75-108]().
2. **Arithmetic and Logical Operations**: Unary and binary operators such as `Add`, `Sub`, `Mul`, `Div`, `Negate`, and their numeric-optimized fast-path variants (`AddN`, `SubN`, `MulN`) operate on local register operands [hbctool/hbc/hbc85/raw/BytecodeList.def:116-191]().
3. **Environment & Closure Management**: `GetEnvironment`, `CreateEnvironment`, and `LoadFromEnvironment` manage lexical scope chains across function frames [hbctool/hbc/hbc85/raw/BytecodeList.def:200-230]() (as seen in older and newer HBC versions alike).
4. **Property Access**: Dynamic and optimized property lookups (`GetById`, `GetByIdShort`, `GetByIdLong`, `PutById`, `PutOwnByIndex`) map object property names via string identifiers (`:S`) [hbctool/hbc/hbc84/data/opcode.json:243-331]().

---

## Jump Opcodes and Control Flow

Conditional and unconditional branching instructions use `Addr8` or `Addr32` relative address operands. During the disassembly phase, relative byte offsets are translated into symbolic labels (e.g., `L0`, `L1`), freeing the HASM author from manual branch target calculations.

```mermaid
graph TD
    subgraph "Bitstream Space"
        BS["Raw Bytecode Stream\n(Addr8 / Addr32 offset)"]
    end
    subgraph "hbctool Conversion"
        TR["translator.py\n(_disassemble / _assemble)"]
    end
    subgraph "HASM Text Space"
        HT["Symbolic Jump Target\n(e.g., Jmp L1)"]
    end
    BS -->|Decodes relative offset| TR
    TR -->|Emits label reference| HT
    HT -->|Resolves target offset| TR
    TR -->|Encodes relative offset| BS
```
Sources: [hbctool/hbc/hbc85/raw/BytecodeList.def:66-67](), [hbctool/hbc/hbc84/data/opcode.json:1-361]()

Sources: [hbctool/hbc/hbc85/raw/BytecodeList.def:1-70](), [hbctool/hbc/hbc84/data/opcode.json:1-361]()

---

# Page: Version Modules

# Version Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)
- [hbctool/hbc/hbc84/__init__.py](hbctool/hbc/hbc84/__init__.py)
- [hbctool/hbc/hbc84/parser.py](hbctool/hbc/hbc84/parser.py)
- [hbctool/hbc/hbc84/tool/opcode_generator.py](hbctool/hbc/hbc84/tool/opcode_generator.py)

</details>



The version modules package per-version handling logic for different Hermes Bytecode (HBC) formats (`hbc59`, `hbc62`, `hbc74`, `hbc76`, `hbc84`, and `hbc85`). The dispatcher defined in `hbctool/hbc/__init__.py` routes bytecode files to the appropriate version handler based on the magic number and version header `[hbctool/hbc/__init__.py:11-35](). Each version module follows a standardized template comprising a version handler class (`__init__.py`), a binary structure parser (`parser.py`), an instruction translator (`translator.py`), schema definitions (`data/`), raw definition files (`raw/`), and generation utilities (`tool/`).

```mermaid
graph TD
    A["HBCDispatcher"] -->| "load(f)" | B["HBCVersionMap"]
    B -->| "version 85" | C["HBC85"]
    B -->| "version 84" | D["HBC84"]
    B -->| "version 76" | E["HBC76"]
    B -->| "version 74" | F["HBC74"]
    B -->| "version 62" | G["HBC62"]
    B -->| "version 59" | H["HBC59"]
    
    C --> I["parser.py"]
    C --> J["translator.py"]
    C --> K["data/structure.json"]
    C --> L["data/opcode.json"]
```
Sources: `hbctool/hbc/__init__.py:11-35()`, `hbctool/hbc/hbc84/__init__.py:16-35()`

---

## 4.1 Parser and Exporter Pattern

Each version module includes a `parser.py` module that implements `parse(f)` and `export(obj, f)`. These functions rely on structural definitions stored in `data/structure.json` to sequentially read and write binary segments—such as `BytecodeFileHeader`, `FuncHeader`, `SmallFuncHeader`, string tables, and various literal buffers. They handle stream alignment (`BYTECODE_ALIGNMENT`), large function overflow headers, and byte-level offset calculations.

For deep technical details on segment iteration, pointer arithmetic, and overflow handling across different versions, see [Parser and Exporter Pattern](#4.1).

Sources: `hbctool/hbc/hbc84/parser.py:1-170()`

---

## 4.2 Translator: disassemble / assemble

The `translator.py` module in each version package translates raw bytecode byte arrays into human-readable HASM instruction strings and vice-versa. It uses version-specific opcode maps derived from Hermes C++ definitions via `opcode_generator.py` [hbctool/hbc/hbc84/tool/opcode_generator.py:1-93()](). It handles operand decoding/encoding, register mappings, and string reference flagging (`:S`).

For full details on instruction mapping tables, operand formatting, and assembly routines, see [Translator: disassemble / assemble](#4.2).

Sources: `hbctool/hbc/hbc84/tool/opcode_generator.py:1-93()`

---

## 4.3 HBC84 and HBC85 Modules

`HBC84` and `HBC85` represent the newest Hermes bytecode implementations supported by `hbctool`. These modules implement container classes (`HBC84`, `HBC85`) that provide accessors for functions (`getFunction`, `setFunction`), strings (`getString`, `setString`), and serialized literal pools (arrays, object keys, and object values). They incorporate support for `SmallFuncHeader` optimization blocks and variable-length string table overflow records.

```mermaid
graph TD
    sub5["HBC84"] -->| "getFunction(fid)" | sub6["FunctionHeader"]
    sub5 -->| "getString(sid)" | sub7["StringTableEntry"]
    sub5 -->| "getArray(aid)" | sub8["ArrayBuffer"]
    sub7 -->| "Overflow Check" | sub9["OverflowStringTableEntry"]
```
Sources: `hbctool/hbc/hbc84/__init__.py:16-200()`

For a granular breakdown of class methods, buffer decoding logic, and format updates in recent Hermes releases, see [HBC84 and HBC85 Modules](#4.3).

Sources: `hbctool/hbc/hbc84/__init__.py:16-234()`

---

## 4.4 Legacy Modules: HBC59, HBC62, HBC74, HBC76

Older version handlers (`HBC59`, `HBC62`, `HBC74`, `HBC76`) maintain compatibility with legacy React Native deployments. While they share the core `parse`/`export` and `disassemble`/`assemble` interfaces, their underlying binary structures, header layouts, and instruction sets differ significantly from modern versions.

For historical layout specifications, legacy opcode definitions, and migration nuances, see [Legacy Modules: HBC59, HBC62, HBC74, HBC76](#4.4).

Sources: `hbctool/hbc/__init__.py:5-8()`

---

## 4.5 Adding Support for a New Bytecode Version

Adding support for a newly released Hermes bytecode version requires introducing a new package directory under `hbctool/hbc/`. The implementation process involves:
1. Copying the raw Hermes header and definition files (`BytecodeList.def`) into `raw/`.
2. Executing `opcode_generator.py` to auto-generate `data/opcode.json` [hbctool/hbc/hbc84/tool/opcode_generator.py:1-93()]().
3. Authoring `data/structure.json` to define binary headers and tables.
4. Implementing `parser.py` and `translator.py`.
5. Registering the new version handler class in the central `HBC` version map inside `hbctool/hbc/__init__.py` [hbctool/hbc/__init__.py:18-25]().
6. Providing validation test suites and example fixtures.

For a step-by-step tutorial on implementing a new version module, see [Adding Support for a New Bytecode Version](#4.5).

Sources: `hbctool/hbc/__init__.py:18-25()`, `hbctool/hbc/hbc84/tool/opcode_generator.py:1-93()`

---

# Page: Parser and Exporter Pattern

# Parser and Exporter Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc59/parser.py](hbctool/hbc/hbc59/parser.py)
- [hbctool/hbc/hbc62/parser.py](hbctool/hbc/hbc62/parser.py)
- [hbctool/hbc/hbc74/parser.py](hbctool/hbc/hbc74/parser.py)
- [hbctool/hbc/hbc76/parser.py](hbctool/hbc/hbc76/parser.py)
- [hbctool/hbc/hbc84/__init__.py](hbctool/hbc/hbc84/__init__.py)
- [hbctool/hbc/hbc84/parser.py](hbctool/hbc/hbc84/parser.py)
- [hbctool/hbc/hbc84/tool/opcode_generator.py](hbctool/hbc/hbc84/tool/opcode_generator.py)
- [hbctool/hbc/hbc85/parser.py](hbctool/hbc/hbc85/parser.py)

</details>



## Purpose and Scope
This page details the implementation of the parser and exporter pattern used across all Hermes Bytecode version modules (`hbc59`, `hbc62`, `hbc74`, `hbc76`, `hbc84`, `hbc85`). It covers how `parse(f)` and `export(obj, f)` systematically walk binary segment structures defined in `structure.json`, manage memory alignment, handle header and string table overflows, and preserve segment sequencing during round-trip disassembler/assembler execution.

---

## Architecture & Flow of Parsing and Exporting

The core parsing and exporting logic is implemented uniformly across version modules (e.g., `hbctool/hbc/hbc84/parser.py` and `hbctool/hbc/hbc85/parser.py`). The `parse(f)` function consumes a binary stream `f` and returns a hierarchical Python dictionary (`obj`) containing headers, tables, buffers, and raw instruction blobs. Conversely, `export(obj, f)` reads this dictionary and serializes it back into the binary file stream.

```mermaid
graph TD
    BinaryStream["BinaryStream (f)"] --> Parse["parse(f) [hbctool/hbc/hbc84/parser.py:32]"]
    Parse --> ObjectDict["ObjectDictionary (obj) [hbctool/hbc/hbc84/__init__.py:19]"]
    ObjectDict --> Export["export(obj, f) [hbctool/hbc/hbc84/parser.py:171]"]
    Export --> SerializedBinary["SerializedStream (f)"]

    subgraph "Parser Walk"
        Parse --> ReadHeader["Read Header [hbctool/hbc/hbc84/parser.py:37]"]
        ReadHeader --> ReadFuncs["Read Function Headers [hbctool/hbc/hbc84/parser.py:45]"]
        ReadFuncs --> ReadStrings["Read String Tables [hbctool/hbc/hbc84/parser.py:84]"]
        ReadStrings --> ReadBuffers["Read Buffers & Tables [hbctool/hbc/hbc84/parser.py:107]"]
        ReadBuffers --> ReadInsts["Read Instructions [hbctool/hbc/hbc84/parser.py:166]"]
    end
```

Sources: `hbctool/hbc/hbc84/parser.py:32-170`, `hbctool/hbc/hbc84/__init__.py:16-24`

---

## Structure Definition Walking & Segment Ordering

Each version package maintains a `data/structure.json` file that dictates the field-by-field layout of Hermes binary structures. The `parse(f)` function walks these definitions in strict sequential order to deserialize segments. 

The segment ordering enforced by `parse(f)` is:

1. **Bytecode File Header** (`headerS`): Reads file-level metadata such as `functionCount`, `stringCount`, and buffer sizes [hbctool/hbc/hbc84/parser.py:36-40].
2. **Function Headers** (`smallFunctionHeaderS` and `functionHeaderS`): Iterates through `functionCount` to read function descriptors [hbctool/hbc/hbc84/parser.py:44-60].
3. **String Kinds** (`stringKinds`): Reads 32-bit integer arrays for string kinds [hbctool/hbc/hbc84/parser.py:67-71].
4. **Identifier Hashes / Translations** (`identifierHashes`): Reads identifier mapping hashes [hbctool/hbc/hbc84/parser.py:76-80].
5. **String Table Entries** (`stringTableEntryS`): Deserializes small string table structures [hbctool/hbc/hbc84/parser.py:84-92].
6. **String Table Overflow Entries** (`overflowStringTableEntryS`): Deserializes overflow entries for strings exceeding small table dimensions [hbctool/hbc/hbc84/parser.py:96-104].
7. **String Storage** (`stringStorageS`): Reads raw string bytes matching `stringStorageSize` [hbctool/hbc/hbc84/parser.py:107-111].
8. **Array Buffer** (`arrayBufferS`): Reads serialized literal array pools [hbctool/hbc/hbc84/parser.py:114-118].
9. **Object Key & Value Buffers** (`objKeyBufferS`, `objValueBufferS`): Reads object property keys and values [hbctool/hbc/hbc84/parser.py:121-132].
10. **RegExp Table & Storage** (`regExpTableEntryS`, `regExpStorageS`): Reads regular expression metadata and source bytecode [hbctool/hbc/hbc84/parser.py:135-151].
11. **CommonJS Module Table** (`cjsModuleTableS`): Deserializes CJS module entries [hbctool/hbc/hbc84/parser.py:154-163].
12. **Instruction Stream** (`inst`): Reads all remaining bytes as bytecode instructions [hbctool/hbc/hbc84/parser.py:166-167].

Sources: `hbctool/hbc/hbc84/parser.py:35-168`

---

## Handling Alignment and Padding

Hermes bytecode files mandate boundary alignment between distinct structural segments to satisfy memory padding rules. `hbctool` uses a shared `align(f)` helper function across version parsers.

```python
def align(f):
    f.pad(BYTECODE_ALIGNMENT)
```
Where `BYTECODE_ALIGNMENT` is statically set to `4` bytes [hbctool/hbc/hbc84/parser.py:9-30]. Every major segment boundary invocation of `parse(f)` and `export(obj, f)` immediately executes `align(f)` to ensure file pointers land on 4-byte boundaries [hbctool/hbc/hbc84/parser.py:41,63,72].

Sources: `hbctool/hbc/hbc84/parser.py:9-30`

---

## Overflow Headers and Large Structures

Hermes optimizes space by using compact headers (`SmallFuncHeader` and `SmallStringTableEntry`) by default, falling back to overflow structures when fields exceed bit-width limits.

### Function Header Overflow
When parsing function headers, if the 5th bit of the `flags` field is asserted (`(functionHeader["flags"] >> 5) & 1`), the function metadata has overflowed its small header representation [hbctool/hbc/hbc84/parser.py:50].

```mermaid
graph TD
    SmallHeader["Read SmallFuncHeader [hbctool/hbc/hbc84/parser.py:47]"] --> CheckFlags{"Check flag bit 5 [hbctool/hbc/hbc84/parser.py:50]"}
    CheckFlags -- "Bit Set (Overflow)" --> SavePos["Save Stream Position [hbctool/hbc/hbc84/parser.py:52]"]
    SavePos --> CalcOffset["Compute large_offset = (infoOffset << 16) | offset [hbctool/hbc/hbc84/parser.py:53]"]
    CalcOffset --> SeekLarge["Seek to large_offset [hbctool/hbc/hbc84/parser.py:54]"]
    SeekLarge --> ReadFull["Read Full FuncHeader [hbctool/hbc/hbc84/parser.py:56]"]
    ReadFull --> RestorePos["Restore Stream Position [hbctool/hbc/hbc84/parser.py:58]"]
    CheckFlags -- "Not Set" --> KeepSmall["Keep Small Header"]
```

Sources: `hbctool/hbc/hbc84/parser.py:43-60`

### String Table Overflow
Similarly, strings check whether their length exceeds `INVALID_LENGTH` (`(1 << 8) - 1`). If tripped, the parser indexes into `stringTableOverflowEntries` using the entry's offset to retrieve actual 32-bit offsets and lengths [hbctool/hbc/hbc84/__init__.py:108-112].

Sources: `hbctool/hbc/hbc84/__init__.py:97-112`, `hbctool/hbc/hbc84/parser.py:11-13`

---

## Version Comparison and Evolution

While the parser and exporter pattern remains uniform across Hermes versions `hbc59` through `hbc85`, minor structural property names evolve between parser implementations.

| Version Module | Magic Number | Identifier Field Name | Structure JSON Source |
| :--- | :--- | :--- | :--- |
| `hbc59` | `2240826417119764422` | `identifierTranslations` | `hbctool/hbc/hbc59/data/structure.json` [hbctool/hbc/hbc59/parser.py:8,80]() |
| `hbc62` | `2240826417119764422` | `identifierTranslations` | `hbctool/hbc/hbc62/data/structure.json` [hbctool/hbc/hbc62/parser.py:8,80]() |
| `hbc74` | `2240826417119764422` | `identifierHashes` | `hbctool/hbc/hbc74/data/structure.json` [hbctool/hbc/hbc74/parser.py:8,80]() |
| `hbc76` | `2240826417119764422` | `identifierHashes` | `hbctool/hbc/hbc76/data/structure.json` [hbctool/hbc/hbc76/parser.py:8,80]() |
| `hbc84` | `2240826417119764422` | `identifierHashes` | `hbctool/hbc/hbc84/data/structure.json` [hbctool/hbc/hbc84/parser.py:8,80]() |
| `hbc85` | `2240826417119764422` | `identifierHashes` | `hbctool/hbc/hbc85/data/structure.json` [hbctool/hbc/hbc85/parser.py:8,80]() |

Sources: `hbctool/hbc/hbc59/parser.py:8-80`, `hbctool/hbc/hbc84/parser.py:8-80`, `hbctool/hbc/hbc85/parser.py:8-80`

---

# Page: Translator: disassemble / assemble

# Translator: disassemble / assemble

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc59/translator.py](hbctool/hbc/hbc59/translator.py)
- [hbctool/hbc/hbc62/translator.py](hbctool/hbc/hbc62/translator.py)
- [hbctool/hbc/hbc74/translator.py](hbctool/hbc/hbc74/translator.py)
- [hbctool/hbc/hbc76/translator.py](hbctool/hbc/hbc76/translator.py)
- [hbctool/hbc/hbc84/translator.py](hbctool/hbc/hbc84/translator.py)
- [hbctool/hbc/hbc85/translator.py](hbctool/hbc/hbc85/translator.py)

</details>



This page details the implementation of `translator.py`, which exists within each version-specific module (e.g., `hbc84/translator.py`) of `hbctool`. The translator component is responsible for translating raw Hermes bytecode instruction streams into structured internal instruction representations (disassembly) and converting structured instructions back into raw bytecode sequences (assembly).

---

## Overview of the Translator Pattern

Each version directory contains a `translator.py` module that relies on a data-driven mapping file (`opcode.json`) and primitive conversion utilities (`hbctool/util.py`) [hbctool/hbc/hbc84/translator.py:1-62](). 

The translator architecture consists of:
- **`operand_type` Registry**: A dictionary mapping operand type names (such as `Reg8`, `UInt32`, `Double`) to their binary size in bytes, a decoding function, and an encoding function [hbctool/hbc/hbc84/translator.py:7-18]().
- **`opcode.json` Mapping**: Loads opcode specifications, providing an ordered list (`opcode_mapper`) and an inverse lookup table (`opcode_mapper_inv`) for quick byte-to-opcode and opcode-to-byte translations [hbctool/hbc/hbc84/translator.py:20-27]().
- **`disanssemble(bc)`**: Parses a flat byte array (`bc`) of instructions into structured tuples containing instruction mnemonics and operand metadata [hbctool/hbc/hbc84/translator.py:29-49]().
- **`assemble(insts)`**: Compiles a list of instruction tuples back into a flat array of bytecode bytes [hbctool/hbc/hbc84/translator.py:51-62]().

---

## Operand Types and Byte Conversion

The `operand_type` dictionary defines how individual operands are read from and written to the byte streams. Every supported version translator uses the identical layout of operand widths and helper functions from `hbctool.util` [hbctool/hbc/hbc84/translator.py:7-18]():

| Operand Type | Size (Bytes) | Decoder Function | Encoder Function |
| :--- | :--- | :--- | :--- |
| `Reg8` | 1 | `to_uint8` | `from_uint8` |
| `Reg32` | 4 | `to_uint32` | `from_uint32` |
| `UInt8` | 1 | `to_uint8` | `from_uint8` |
| `UInt16` | 2 | `to_uint16` | `from_uint16` |
| `UInt32` | 4 | `to_uint32` | `from_uint32` |
| `Addr8` | 1 | `to_int8` | `from_int8` |
| `Addr32` | 4 | `to_int32` | `from_int32` |
| `Imm32` | 4 | `to_uint32` | `from_uint32` |
| `Double` | 8 | `to_double` | `from_double` |

Sources: `hbctool/hbc/hbc84/translator.py`

---

## Opcode Mapper Tables

Opcode tables are dynamically loaded from `data/opcode.json` at module initialization time [hbctool/hbc/hbc84/translator.py:20-27](). 
- `opcode_mapper`: A `list` where the index corresponds to the byte value of the opcode in the binary, and the value is the string mnemonic (e.g., `Mov`, `Add`, `Jmp`) [hbctool/hbc/hbc84/translator.py:22]().
- `opcode_mapper_inv`: A dictionary mapping string mnemonics back to their integer byte codes [hbctool/hbc/hbc84/translator.py:23-25]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    OP_JSON["hbctool/hbc/hbc84/data/opcode.json"] -->|json.load| OCP_OP["opcode_operand"]
    OCP_OP -->|list keys| OCP_MAP["opcode_mapper list"]
    OCP_OP -->|enumerate/invert| OCP_INV["opcode_mapper_inv dict"]
    OCP_MAP --> DISASM["disassemble(bc)"]
    OCP_INV --> ASSM["assemble(insts)"]
    end
```
Sources: `hbctool/hbc/hbc84/translator.py`, `hbctool/hbc/hbc84/data/opcode.json`

---

## Disassembly Workflow

The `disassemble(bc)` function iterates sequentially through the bytecode array `bc` [hbctool/hbc/hbc84/translator.py:29-32](). 

For each byte encountered:
1. It looks up the opcode mnemonic via `opcode_mapper[bc[i]]` [hbctool/hbc/hbc84/translator.py:33]().
2. It fetches the expected operand types list from `opcode_operand[opcode]` [hbctool/hbc/hbc84/translator.py:36]().
3. It inspects each operand type for the string reference suffix `:S` [hbctool/hbc/hbc84/translator.py:37-41]().
4. It reads the appropriate number of bytes using the size defined in `operand_type`, converts them to a numeric value, and records a tuple `(oper_t, is_str, val)` [hbctool/hbc/hbc84/translator.py:42-45]().

```mermaid
graph TD
    subgraph "Disassembly Flow"
    START["disassemble(bc: bytes)"] --> LOOP{i < len(bc)?}
    LOOP -->|Yes| GET_OP["opcode = opcode_mapper[bc[i]]"]
    GET_OP --> READ_TYPES["operand_ts = opcode_operand[opcode]"]
    READ_TYPES --> CHECK_STR{"oper_t ends with ':S'?"}
    CHECK_STR -->|Yes| SET_FLAG["is_str = True, strip ':S'"]
    CHECK_STR -->|No| SET_FLAG_NO["is_str = False"]
    SET_FLAG --> SLICE["Fetch slice size from operand_type[oper_t]"]
    SET_FLAG_NO --> SLICE
    SLICE --> CONV["val = conv_to(bc[i:i+size])"]
    CONV --> APPEND["inst[1].append((oper_t, is_str, val))"]
    APPEND --> ADVANCE["i += size"]
    ADVANCE --> LOOP
    LOOP -->|No| RETURN["return insts"]
    end
```
Sources: `hbctool/hbc/hbc84/translator.py`

---

## String Operand Flagging

Certain operands in Hermes bytecode represent references into the global string table. In `opcode.json`, these are annotated with the `:S` suffix (e.g., `UInt32:S` or `UInt16:S`). 

During `disassemble()`, the translator strips this suffix to determine the correct binary underlying type (`UInt32`, `UInt16`, etc.) while setting `is_str = True` [hbctool/hbc/hbc84/translator.py:37-44](). This metadata informs the HASM dumper whether the operand should be rendered as a string literal reference or a raw numeric value.

---

## Assembly Workflow

The `assemble(insts)` function reverses the process, turning a list of structured instruction tuples back into a raw bytecode list [hbctool/hbc/hbc84/translator.py:51-62]().

1. It iterates through each `(opcode, operands)` pair [hbctool/hbc/hbc84/translator.py:53]().
2. It translates the mnemonic to its numeric byte representation via `opcode_mapper_inv[opcode]` [hbctool/hbc/hbc84/translator.py:54-55]().
3. It validates that the number of provided operands matches `opcode_operand[opcode]` [hbctool/hbc/hbc84/translator.py:56]().
4. It calls the appropriate `conv_from` function from `operand_type` to serialize the value back into bytes, appending them to the output bytecode stream [hbctool/hbc/hbc84/translator.py:57-60]().

Sources: `hbctool/hbc/hbc84/translator.py`

---

# Page: HBC84 and HBC85 Modules

# HBC84 and HBC85 Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc84/__init__.py](hbctool/hbc/hbc84/__init__.py)
- [hbctool/hbc/hbc84/parser.py](hbctool/hbc/hbc84/parser.py)
- [hbctool/hbc/hbc84/tool/opcode_generator.py](hbctool/hbc/hbc84/tool/opcode_generator.py)
- [hbctool/hbc/hbc85/__init__.py](hbctool/hbc/hbc85/__init__.py)
- [hbctool/hbc/hbc85/data/opcode.json](hbctool/hbc/hbc85/data/opcode.json)
- [hbctool/hbc/hbc85/tool/opcode_generator.py](hbctool/hbc/hbc85/tool/opcode_generator.py)

</details>



The purpose and scope of this section is to provide a comprehensive technical walk-through of the `HBC84` and `HBC85` modules within `hbctool`. These modules represent the handlers for Hermes Bytecode versions 84 and 85, implementing container parsing, bytecode disassembly and assembly coordination, string resolution, and structured access to arrays, object keys, and object values via the Serialized Literal Pool (SLP).

---

## 1. Class Interface and Core Accessors (`HBC84` / `HBC85`)

The core entry point for version 84 is the `HBC84` class defined in `hbctool/hbc/hbc84/__init__.py` [hbctool/hbc/hbc84/__init__.py:16-35](), and for version 85 is the `HBC85` class defined in `hbctool/hbc/hbc85/__init__.py` [hbctool/hbc/hbc85/__init__.py:16-35](). Both classes encapsulate the entire binary representation of a Hermes bytecode bundle, exposing methods to inspect, query, and modify headers, functions, strings, and buffers.

### Initialization and Metadata Methods
- `__init__(f=None)`: Initializes the handler instance. If a file-like object `f` is provided, it invokes `parse(f)` to build the object representation (`self.obj`) [hbctool/hbc/hbc84/__init__.py:17-21]().
- `export(f)`: Serializes `self.obj` back into the binary format via `export(self.getObj(), f)` [hbctool/hbc/hbc84/__init__.py:23-24]().
- `getVersion()`: Returns the integer bytecode version (`84`) [hbctool/hbc/hbc84/__init__.py:33-34]().
- `getHeader()`: Returns the global file header dictionary dictionary [hbctool/hbc/hbc84/__init__.py:36-37]().

```mermaid
graph TD
    FileObj["FileObject (f)"] -->|parse(f)| HBC84Class["HBC84.__init__"]
    HBC84Class --> StoreObj["self.obj"]
    StoreObj --> GetHeader["getHeader()"]
    StoreObj --> GetFunc["getFunction(fid)"]
    StoreObj --> GetStr["getString(sid)"]
    StoreObj --> GetArr["getArray(aid)"]
    StoreObj --> ExportCall["export(f)"]
    ExportCall --> BinaryOut["Binary Stream"]

    subcode(Natural Language to Code Entity Space)
    style subcode fill:none,stroke:none
```
*Sources: [hbctool/hbc/hbc84/__init__.py:16-38](), [hbctool/hbc/hbc84/parser.py:32-170]()*

### Function Inspection and Manipulation
Functions within the bytecode bundle are indexed via function IDs (`fid`). The `getFunction(fid, disasm=True)` method extracts a function's metadata, bytecodes, and disassembles the instruction stream if requested [hbctool/hbc/hbc84/__init__.py:42-63](). Conversely, `setFunction(fid, func, disasm=True)` updates function parameters, frame size, environment size, and writes back assembled bytecode into the global instruction stream `self.obj["inst"]` [hbctool/hbc/hbc84/__init__.py:65-92]().

| Method | Role / Action |
| :--- | :--- |
| `getFunctionCount()` | Returns total number of functions from `header["functionCount"]` [hbctool/hbc/hbc84/__init__.py:39-40]() |
| `getFunction(fid)` | Returns `(functionNameStr, paramCount, registerCount, symbolCount, insts, functionHeader)` [hbctool/hbc/hbc84/__init__.py:42-63]() |
| `setFunction(fid, func)` | Updates function parameters and writes back instruction stream with assembly [hbctool/hbc/hbc84/__init__.py:65-92]() |

*Sources: [hbctool/hbc/hbc84/__init__.py:39-93]()*

---

## 2. String Table and Storage Management

Strings are maintained via string table entries (`stringTableEntries`), overflow entries (`stringTableOverflowEntries`), and raw byte storage (`stringStorage`) [hbctool/hbc/hbc84/__init__.py:94-117]().

### String Resolution Logic
When `getString(sid)` is invoked:
1. Validates that `sid` falls within bounds `[0, getStringCount())` [hbctool/hbc/hbc84/__init__.py:97-98]().
2. Inspects `stringTableEntry` to determine `isUTF16`, `offset`, and `length` [hbctool/hbc/hbc84/__init__.py:104-106]().
3. If `length` meets or exceeds `INVALID_LENGTH`, it redirects the lookup to `stringTableOverflowEntries[offset]` [hbctool/hbc/hbc84/__init__.py:108-111]().
4. Decodes the slice from `stringStorage` as UTF-16 hex or UTF-8 string [hbctool/hbc/hbc84/__init__.py:113-117]().

```mermaid
graph TD
    Start["getString(sid)"] --> CheckBounds["Assert 0 <= sid < stringCount"]
    CheckBounds --> GetEntry["Fetch stringTableEntry[sid]"]
    GetEntry --> CheckLen{"length >= INVALID_LENGTH?"}
    CheckLen -->|Yes| Overflow["Fetch stringTableOverflowEntries[offset]"]
    CheckLen -->|No| BaseOffset["Use entry offset & length"]
    Overflow --> Storage["Slice stringStorage"]
    BaseOffset --> Storage
    Storage --> CheckUTF{"isUTF16?"}
    CheckUTF -->|Yes| DecodeHex["Return s.hex()"]
    CheckUTF -->|No| DecodeUTF8["Return s.decode('utf-8')"]

    subcode(String Resolution Data Flow)
    style subcode fill:none,stroke:none
```
*Sources: [hbctool/hbc/hbc84/__init__.py:97-117](), [hbctool/hbc/hbc84/parser.py:11-13]()*

*Sources: [hbctool/hbc/hbc84/__init__.py:94-145]()*

---

## 3. Serialized Literal Pool (SLP) and Buffer Accessors

HBC84 and HBC85 use specialized buffers for arrays, object keys, and object values. Tag masks and primitive types govern how literal values are unpacked.

### SLP Tags and Constants
The modules define tags shifted by 4 bits with a mask of `0x70` [hbctool/hbc/hbc84/__init__.py:6-14]():
- `NullTag`: `0`
- `TrueTag`: `1 << 4`
- `FalseTag`: `2 << 4`
- `NumberTag`: `3 << 4`
- `LongStringTag`: `4 << 4`
- `ShortStringTag`: `5 << 4`
- `ByteStringTag`: `6 << 4`
- `IntegerTag`: `7 << 4`
- `TagMask`: `0x70`

### Buffer Tag Checking and Parsing
Buffer inspection uses `_checkBufferTag(buf, iid)` to inspect key/value tags [hbctool/hbc/hbc84/__init__.py:146-151]() and `_SLPToString(tag, buf, iid, ind)` to unpack specific primitive types (Strings, Numbers, Integers, Null, Booleans) [hbctool/hbc/hbc84/__init__.py:153-188]().

*Sources: [hbctool/hbc/hbc84/__init__.py:146-200]()*

---

## 4. Parser and Structure Integration

The parser module (`hbctool/hbc/hbc84/parser.py`) controls binary layout ingestion based on `structure.json` [hbctool/hbc/hbc84/parser.py:14-28]().

### Segment Parsing Workflow
The `parse(f)` function iterates through consecutive file segments, ensuring 4-byte alignment (`BYTECODE_ALIGNMENT = 4`) [hbctool/hbc/hbc84/parser.py:9-31]() between structures:
1. **Header**: Reads global file header fields [hbctool/hbc/hbc84/parser.py:36-41]().
2. **Function Headers**: Iterates over `functionCount`, parsing `SmallFuncHeader` and conditionally expanding to `FuncHeader` if overflow flags are set (`(flags >> 5) & 1`) [hbctool/hbc/hbc84/parser.py:43-63]().
3. **StringKinds & IdentifierHashes**: Reads metadata arrays [hbctool/hbc/hbc84/parser.py:65-81]().
4. **String Tables & Storage**: Parses string entries, overflow entries, and raw `stringStorage` bytes [hbctool/hbc/hbc84/parser.py:83-112]().
5. **Buffers & RegExp**: Ingests `arrayBuffer`, `objKeyBuffer`, `objValueBuffer`, `regExpTable`, `regExpStorage`, and `cjsModuleTable` [hbctool/hbc/hbc84/parser.py:114-164]().
6. **Instruction Stream**: Captures remaining bytes as the bytecode instruction buffer (`inst`) [hbctool/hbc/hbc84/parser.py:166-168]().

```mermaid
graph TD
    ParseStart["parse(f)"] --> ReadHeader["Header Segment"]
    ReadHeader --> Align1["align(f)"]
    Align1 --> ReadFunc["Function Headers (Small/Large)"]
    ReadFunc --> Align2["align(f)"]
    Align2 --> ReadTables["StringKinds & IdentifierHashes"]
    ReadTables --> Align3["align(f)"]
    Align3 --> ReadStrings["StringTable & Overflow & Storage"]
    ReadStrings --> Align4["align(f)"]
    Align4 --> ReadBuffers["Array, ObjKey, ObjValue Buffers"]
    ReadBuffers --> Align5["align(f)"]
    Align5 --> ReadRegExp["RegExp & CJS Module Tables"]
    ReadRegExp --> Align6["align(f)"]
    Align6 --> ReadInst["Instruction Stream (inst)"]

    subcode(Parser Segment Flow Architecture)
    style subcode fill:none,stroke:none
```
*Sources: [hbctool/hbc/hbc84/parser.py:32-169]()*

*Sources: [hbctool/hbc/hbc84/parser.py:1-293]()*

---

## 5. Differences from Older Versions

Compared to legacy modules (such as HBC59, HBC62, HBC74, HBC76):
- **Magic Number**: HBC84/HBC85 uses magic number `2240826417119764422` [hbctool/hbc/hbc84/parser.py:8]().
- **Function Header Overflows**: Employs `SmallFuncHeader` combined with large function header overflow checks via `infoOffset` and `offset` bit-shifting (`(functionHeader["infoOffset"] << 16) | functionHeader["offset"]`) [hbctool/hbc/hbc84/parser.py:50-58]().
- **Opcode Generation**: Leverages `opcode_generator.py` to automatically parse `BytecodeList.def` and construct `opcode.json` with support for wide variants (`Long`), string operand markers (`:S`), and jump instruction groups [hbctool/hbc/hbc84/tool/opcode_generator.py:1-92]().

*Sources: [hbctool/hbc/hbc84/parser.py:8-58](), [hbctool/hbc/hbc84/tool/opcode_generator.py:1-92]()*

---

# Page: Legacy Modules: HBC59, HBC62, HBC74, HBC76

# Legacy Modules: HBC59, HBC62, HBC74, HBC76

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc59/__init__.py](hbctool/hbc/hbc59/__init__.py)
- [hbctool/hbc/hbc59/data/opcode.json](hbctool/hbc/hbc59/data/opcode.json)
- [hbctool/hbc/hbc59/data/structure.json](hbctool/hbc/hbc59/data/structure.json)
- [hbctool/hbc/hbc59/example/index.android.bundle](hbctool/hbc/hbc59/example/index.android.bundle)
- [hbctool/hbc/hbc62/__init__.py](hbctool/hbc/hbc62/__init__.py)
- [hbctool/hbc/hbc62/data/opcode.json](hbctool/hbc/hbc62/data/opcode.json)
- [hbctool/hbc/hbc62/data/structure.json](hbctool/hbc/hbc62/data/structure.json)
- [hbctool/hbc/hbc74/__init__.py](hbctool/hbc/hbc74/__init__.py)
- [hbctool/hbc/hbc74/data/opcode.json](hbctool/hbc/hbc74/data/opcode.json)
- [hbctool/hbc/hbc74/data/structure.json](hbctool/hbc/hbc74/data/structure.json)
- [hbctool/hbc/hbc76/__init__.py](hbctool/hbc/hbc76/__init__.py)
- [hbctool/hbc/hbc76/data/opcode.json](hbctool/hbc/hbc76/data/opcode.json)
- [hbctool/hbc/hbc76/data/structure.json](hbctool/hbc/hbc76/data/structure.json)

</details>



## Purpose and Scope
This page documents the legacy Hermes Bytecode (HBC) version modules (`hbc59`, `hbc62`, `hbc74`, and `hbc76`) implemented in `hbctool`. These modules handle older versions of Hermes bytecode files extracted from React Native Android applications. The document covers their class interfaces, structural layouts (`structure.json`), opcode mappings (`opcode.json`), string management, Serialized Literal Pool (SLP) handling, and key implementation differences compared to modern versions.

Sources: `hbctool/hbc/hbc59/__init__.py:1-35()`, `hbctool/hbc/hbc62/__init__.py:1-35()`, `hbctool/hbc/hbc74/__init__.py:1-35()`, `hbctool/hbc/hbc76/__init__.py:1-35()`

---

## Legacy Handler Class Architecture

The legacy modules expose version-specific handler classes (`HBC59`, `HBC62`, `HBC74`, and `HBC76`) that follow a uniform public interface. Each class wraps a parsed bytecode dictionary (`self.obj`) and exposes methods to inspect and modify headers, functions, strings, and literal buffers.

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    
    A["HBCDispatcher"] --> B1["HBC59"]
    A --> B2["HBC62"]
    A --> B3["HBC74"]
    A --> B4["HBC76"]
    
    B1 --> C["parse(f)"]
    B2 --> C
    B3 --> C
    B4 --> C
    
    subCode1["HBC59.__init__()"] --> D1["getFunction(fid)"]
    subCode1 --> D2["getString(sid)"]
    subCode1 --> D3["getArray(aid)"]
    subCode1 --> D4["setFunction(fid, func)"]
    
    B1 --- subCode1
```
*Diagram 1: Bridging natural language concepts of legacy handler dispatching to code entities like `HBC59`, `parse()`, and `getFunction()`.*

Sources: `hbctool/hbc/hbc59/__init__.py:16-118()`, `hbctool/hbc/hbc62/__init__.py:16-118()`, `hbctool/hbc/hbc74/__init__.py:16-118()`, `hbctool/hbc/hbc76/__init__.py:16-118()`

---

## Structure and Opcode Data Definitions

Each legacy version maintains its own binary layout and instruction set definitions in `data/structure.json` and `data/opcode.json`. 

### Binary Structures
The `structure.json` file defines the layout of the `header`, function headers (`SmallFuncHeader` and `FuncHeader`), string table entries (`SmallStringTableEntry`, `OverflowStringTableEntry`), and storage buffers (`StringStorage`, `ArrayBuffer`, `ObjKeyBuffer`, `ObjValueBuffer`).

```json
{
    "SmallFuncHeader": {
        "offset": ["bit", 25, 1],
        "paramCount": ["bit", 7, 1],
        "bytecodeSizeInBytes": ["bit", 15, 1],
        "functionName": ["bit", 17, 1],
        "infoOffset": ["bit", 25, 1],
        "frameSize": ["bit", 7, 1],
        "environmentSize": ["bit", 8, 1],
        "highestReadCacheIndex": ["bit", 8, 1],
        "highestWriteCacheIndex": ["bit", 8, 1],
        "flags": ["uint", 8, 1]
    }
}
```

### Opcode Metadata
The `opcode.json` file maps each instruction mnemonic to its exact operand types (e.g., `Reg8`, `UInt16`, `UInt32:S` for string references). For instance, `NewObjectWithBuffer`, `MovLong`, and `DeclareGlobalVar` are defined with specific operand widths.

Sources: `hbctool/hbc/hbc62/data/structure.json:1-71()`, `hbctool/hbc/hbc59/data/opcode.json:1-60()`

---

## String Table and Serialized Literal Pool (SLP) Processing

Legacy modules handle string tables with support for UTF-8 and UTF-16 encodings, utilizing overflow table entries when string lengths exceed standard bitfield limits (`INVALID_LENGTH`).

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;

    S1["getString(sid)"] --> S2["stringTableEntries[sid]"]
    S2 --> S3{"length >= INVALID_LENGTH?"}
    S3 -- Yes --> S4["stringTableOverflowEntries[offset]"]
    S3 -- No --> S5{"isUTF16?"}
    S4 --> S5
    S5 -- Yes --> S6["Decode UTF-16 Hex"]
    S5 -- No --> S7["Decode UTF-8 String"]
    
    SLP1["getArray(aid)"] --> SLP2["_checkBufferTag(arrayBuffer, aid)"]
    SLP2 --> SLP3["_SLPToString(tag, buf, iid, ind)"]
```
*Diagram 2: Data flow for string retrieval and Serialized Literal Pool parsing via `getString()`, `_checkBufferTag()`, and `_SLPToString()`.*

### Serialized Literal Pool (SLP) Tags
The SLP decoder uses bit-shifted tags to distinguish literal data types within `ArrayBuffer`, `ObjKeyBuffer`, and `ObjValueBuffer`:
- `NullTag = 0` (`hbctool/hbc/hbc59/__init__.py:6()`)
- `TrueTag = 1 << 4` (`hbctool/hbc/hbc59/__init__.py:7()`)
- `FalseTag = 2 << 4` (`hbctool/hbc/hbc59/__init__.py:8()`)
- `NumberTag = 3 << 4` (`hbctool/hbc/hbc59/__init__.py:9()`)
- `LongStringTag = 4 << 4` (`hbctool/hbc/hbc59/__init__.py:10()`)
- `ShortStringTag = 5 << 4` (`hbctool/hbc/hbc59/__init__.py:11()`)
- `ByteStringTag = 6 << 4` (`hbctool/hbc/hbc59/__init__.py:12()`)
- `IntegerTag = 7 << 4` (`hbctool/hbc/hbc59/__init__.py:13()`)
- `TagMask = 0x70` (`hbctool/hbc/hbc59/__init__.py:14()`)

Sources: `hbctool/hbc/hbc59/__init__.py:97-188()`, `hbctool/hbc/hbc62/__init__.py:97-188()`, `hbctool/hbc/hbc74/__init__.py:97-188()`, `hbctool/hbc/hbc76/__init__.py:97-188()`

---

## Notable Format Differences Across Legacy Versions

While `HBC59`, `HBC62`, `HBC74`, and `HBC76` share identical parsing and serialization workflows through `parser.py` and `translator.py`, several internal nuances distinguish them:
- **Header Versions:** `HBC59` explicitly returns version `74` in `getVersion()` (`hbctool/hbc/hbc59/__init__.py:33-34()`), matching Hermes compilation version alignments used during React Native 0.59/0.62 transitions.
- **Bitfield Packing:** `SmallFuncHeader` and `SmallStringTableEntry` definitions rely heavily on `BitReader` and `BitWriter` utilities (`hbctool/util.py`) to parse packed bitfields (e.g., 25-bit offsets, 7-bit parameter counts, and 1-bit `isUTF16` flags).
- **Instruction Mutation Limitations:** Methods like `setFunction()` enforce strict bytecode size checks (`assert len(bc) <= bytecodeSizeInBytes`) because resizing instructions in legacy blocks without adjusting subsequent function offsets is not fully supported (`hbctool/hbc/hbc59/__init__.py:90()`).

Sources: `hbctool/hbc/hbc59/__init__.py:33-93()`, `hbctool/hbc/hbc62/__init__.py:33-93()`, `hbctool/util.py:1-50()`

---

# Page: Adding Support for a New Bytecode Version

# Adding Support for a New Bytecode Version

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)
- [hbctool/hbc/hbc59/tool/opcode_generator.py](hbctool/hbc/hbc59/tool/opcode_generator.py)
- [hbctool/hbc/hbc62/tool/opcode_generator.py](hbctool/hbc/hbc62/tool/opcode_generator.py)
- [hbctool/hbc/hbc74/tool/opcode_generator.py](hbctool/hbc/hbc74/tool/opcode_generator.py)
- [hbctool/hbc/hbc76/tool/opcode_generator.py](hbctool/hbc/hbc76/tool/opcode_generator.py)
- [hbctool/hbc/hbc85/tool/opcode_generator.py](hbctool/hbc/hbc85/tool/opcode_generator.py)

</details>



This page details the procedural and architectural requirements for adding support for a new Hermes bytecode version to `hbctool`. Adding a new version entails importing Hermes header definitions, generating machine instruction metadata, authoring binary structure definitions, implementing parsing and translation logic, and registering the new handler module within the core dispatcher.

---

## 1. Step-by-Step Integration Workflow

To support a newly released Hermes bytecode version (e.g., version `NN`), the integration pipeline follows a sequential flow from raw C++ header definitions to Python handler registration.

```mermaid
graph TD
    A["Raw Hermes Header (\"BytecodeList.def\")"] --> B["Opcode Generator (\"hbctool/hbc/hbcNN/tool/opcode_generator.py\")"]
    B --> C["Opcode Metadata (\"opcode.json\")"]
    C --> D["Binary Layout Schema (\"structure.json\")"]
    D --> E["Parser & Handler Implementation (\"parser.py\" & Version Class)"]
    E --> F["HBC Map Registration (\"hbctool/hbc/__init__.py\")"]
    F --> G["Test Suite & Example Fixtures"]

    classDef default stroke:#000,fill:none;
```
*Sources: `hbctool/hbc/__init__.py:1-54`(), `hbctool/hbc/hbc85/tool/opcode_generator.py:1-93`()*

---

## 2. Step 1: Acquiring Raw Hermes Headers

Each version package maintains a `raw/` subdirectory containing the source definitions from the Hermes C++ codebase. 
1. Create a new module directory under `hbctool/hbc/hbcNN/`.
2. Place the matching Hermes `BytecodeList.def` file into `hbctool/hbc/hbcNN/raw/`. This file defines all opcodes, jump targets, and operand string identifiers used by the virtual machine for version `NN`.

*Sources: `hbctool/hbc/hbc85/tool/opcode_generator.py:8-10`()*

---

## 3. Step 2: Generating Opcode Metadata

`hbctool` uses a generation script (`opcode_generator.py`) to parse `BytecodeList.def` and compile it into a structured JSON representation (`opcode.json`).

The generator script reads `BytecodeList.def`, parses macro definitions like `DEFINE_OPCODE_`, `OPERAND_STRING_ID`, and `DEFINE_JUMP_`, and assigns numeric opcode indices sequentially.

```mermaid
graph TD
    subgraph "Parser Script"
        O["hbctool/hbc/hbcNN/tool/opcode_generator.py"] -->|Reads| L["hbctool/hbc/hbcNN/raw/BytecodeList.def"]
        O -->|Extracts| M["DEFINE_OPCODE_* & DEFINE_JUMP_*"]
        M -->|Flags| S["OPERAND_STRING_ID (:S)"]
    end
    subgraph "Output Artifact"
        S -->|Dumps JSON| J["hbctool/hbc/hbcNN/data/opcode.json"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `hbctool/hbc/hbc85/tool/opcode_generator.py:37-92`()*

The resulting `opcode.json` maps instruction names to lists of operand types, appending `:S` markers to operands that reference string IDs [hbctool/hbc/hbc85/tool/opcode_generator.py:59]().

---

## 4. Step 3: Authoring Binary Structure Definitions (`structure.json`)

Each version package requires a `structure.json` file inside its `data/` directory. This file defines the binary layout of the Hermes container, including:
* File headers (`BytecodeFileHeader`)
* Function headers (`FuncHeader`, `SmallFuncHeader`)
* Segment offsets, lengths, and alignment parameters.

The parser framework reads `structure.json` dynamically to read and write binary fields via `BitReader` and `BitWriter`.

*Sources: `hbctool/hbc/__init__.py:27-54`()*

---

## 5. Step 4: Implementing Parser and Handler

With the data definitions in place, implement the version-specific parsing and translation modules:
* `parser.py`: Implements `parse(f)` and `export(obj, f)` by walking the `structure.json` definitions, handling struct alignments, overflow headers, and section ordering.
* `translator.py`: Implements instruction disassembly and assembly via `opcode_mapper` tables, translating raw byte streams into Hermes Assembly (HASM) and vice versa.
* Handler Class (e.g., `HBC85`): Implements standard accessors for functions, strings, arrays, object keys, and object values.

*Sources: `hbctool/hbc/__init__.py:18-25`()*

---

## 6. Step 5: Registering in the Core HBC Dispatcher

To make the new version accessible to the CLI and core routines, import the new handler class and register it in the `HBC` version dictionary within `hbctool/hbc/__init__.py`.

```mermaid
graph LR
    I["hbctool/hbc/__init__.py"] -->|Imports| H["HBCNN Class"]
    I -->|Maps| D["HBC Dictionary"]
    D -->|Key NN| H
    I -->|Validates| V["load(f) & loado(obj)"]
    V -->|Dispatches| D

    classDef default stroke:#000,fill:none;
```
*Sources: `hbctool/hbc/__init__.py:3-8`(), `hbctool/hbc/__init__.py:18-25`(), `hbctool/hbc/__init__.py:33-35`()*

Registration requires updating the version map:
* Import the new module (e.g., `from hbctool.hbc.hbcNN import HBCNN`) [hbctool/hbc/__init__.py:3-8]().
* Add the version integer and class reference to the `HBC` dictionary [hbctool/hbc/__init__.py:18-25]().

---

## 7. Step 6: Adding Tests and Example Fixtures

Verify round-trip integrity by adding test cases and sample bundles:
1. Add a sample Hermes bytecode bundle for version `NN` under `hbctool/hbc/hbcNN/example/`.
2. Add reference dumps (`raw.out`, `pretty.out`, `objdump.out`) to validate disassembler accuracy.
3. Update unit tests in `hbctool/test.py` to include version `NN` in assertion pipelines.

*Sources: `hbctool/hbc/__init__.py:27-54`()*

---

# Page: Testing and Example Fixtures

# Testing and Institute Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/test.py](hbctool/test.py)

</details>



The testing and example fixture infrastructure in `hbctool` ensures round-trip fidelity when disassembling Hermes Bytecode (HBC) to HASM and assembling it back into binary form. The test suite validates bit-level serialization, low-level primitives, and version-specific parsing logic. 

For detailed information, refer to the child pages:
- [Test Suites](#5.1) — Covers `hbctool/test.py` [hbctool/test.py:1-111](), the `ByteIO` mock, `BitReader`/`BitWriter` validation, and version-specific test modules.
- [Example Bundles and Reference Dumps](#5.2) — Covers `index.android.bundle` fixtures and reference output comparisons (`raw.out`, `pretty.out`, `objdump.out`).

---

## Test Infrastructure and Execution Flow

The test framework runs unit tests using Python's built-in `unittest` module [hbctool/test.py:1-1]. It mocks file I/O operations and tests bit-level manipulations across various Hermes bytecode revisions.

```mermaid
graph TD
    sub51["TestRunner"] --> unittest["unittest.TestCase"]
    unittest --> ioMock["ByteIO"]
    unittest --> bitWriter["BitWriter"]
    unittest --> bitReader["BitReader"]
    
    sub51 --> testFileUtil["TestFileUtilization"]
    testFileUtil --> testWriter["test_bit_writer"]
    testFileUtil --> testReader["test_bit_reader"]
    testFileUtil --> testConv["test_conversion"]
    
    classDef default fill:none,stroke:black,stroke-width:2px;
```
*Diagram 1: Test execution components and file utilization test cases in `hbctool/test.py`.*

Sources: [hbctool/test.py:1-111]()

---

## Version-Specific Test Integration

In addition to core bit-level utility tests, `hbctool/test.py` integrates version-specific test suites for supported Hermes releases (`hbc59`, `hbc62`, `hbc74`, `hbc76`, etc.) [hbctool/test.py:3-7] to confirm that version handlers correctly parse and serialize bytecode structures.

```mermaid
graph TD
    testPy["hbctool/test.py"] --> hbc76Test["hbctool.hbc.hbc76.test"]
    testPy --> hbc74Test["hbctool.hbc.hbc74.test"]
    testPy --> hbc62Test["hbctool.hbc.hbc62.test"]
    testPy --> hbc59Test["hbctool.hbc.hbc59.test"]
    testPy --> util["hbctool.util"]
    testPy --> hasm["hbctool.hasm"]
    
    classDef default fill:none,stroke:black,stroke-width:2px;
```
*Diagram 2: Module dependencies and version test imports within `hbctool/test.py`.*

Sources: [hbctool/test.py:1-12]()

---

## Summary of Child Topics

### 5.1 Test Suites
For details, see [Test Suites](#5.1). This sub-topic covers `hbctool/test.py` [hbctool/test.py:1-111](), the `ByteIO` class [hbctool/test.py:13-29] used for buffer mocking, bit-level assertions in `TestFileUtilization` [hbctool/test.py:30-106], and the integration of version-specific test modules [hbctool/test.py:3-6].

Sources: [hbctool/test.py:1-111]()

### 5.2 Example Bundles and Reference Dumps
For details, see [Example Bundles and Reference Dumps](#5.2). This sub-topic covers the raw bytecode fixtures derived from React Native Android bundles (such as `index.android.bundle`) and reference output files (`raw.out`, `pretty.out`, `objdump.out`) utilized to verify parser correctness and structure mapping.

Sources: [hbctool/test.py:1-12]()

---

# Page: Test Suites

# Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc59/test.py](hbctool/hbc/hbc59/test.py)
- [hbctool/hbc/hbc62/test.py](hbctool/hbc/hbc62/test.py)
- [hbctool/hbc/hbc74/test.py](hbctool/hbc/hbc74/test.py)
- [hbctool/hbc/hbc76/test.py](hbctool/hbc/hbc76/test.py)
- [hbctool/test.py](hbctool/test.py)

</details>



## Purpose and Scope
This page details the testing infrastructure of `hbctool`, covering low-level bit I/O verification via `hbctool/test.py` and the per-version integration/regression test suites located in individual version packages (e.g., `hbctool/hbc/hbc76/test.py`). These tests ensure correct binary packing/unpacking, bitstream reading/writing, instruction translation round-trips, and semantic preservation across Hermes bytecode versions.

---

## 1. Core Bit I/O Mocking and Utilities Testing (`hbctool/test.py`)

The foundational utility tests reside in `hbctool/test.py`. Because binary parsing requires precise manipulation of packed bit-fields, `hbctool/test.py` defines a lightweight file-like mock called `ByteIO` to exercise `BitWriter` and `BitReader` without touching physical disk storage [hbctool/test.py:1-111]().

### The `ByteIO` Mock Class
The `ByteIO` class mimics standard Python binary stream objects (`io.BytesIO`) using an internal byte buffer (`self.buf`) [hbctool/test.py:13-28]().
* **`__init__(v=b"")`**: Initializes the buffer with optional initial bytes [hbctool/test.py:13-15]().
* **`write(b)`**: Appends raw bytes `b` to the internal buffer [hbctool/test.py:17-18]().
* **`read(n=-1)`**: Consumes and returns `n` bytes from the buffer, or drains the entire buffer if `n == -1` [hbctool/test.py:20-28]().

### Test Cases in `TestFileUtilization`
The `TestFileUtilization` test case validates bit-level serialization and deserialization [hbctool/test.py:30-106]().
* **`test_bit_writer`**: Writes structured header fields (such as offsets, parameter counts, bytecode sizes, and function name indices) using bit-length specifications into a `BitWriter` wrapping `Byteio`, then asserts the resulting hex representation matches expected byte sequences [hbctool/test.py:31-58]().
* **`test_bit_reader`**: Feeds known hex byte strings into `ByteIO` and reads them back using a `BitReader`, verifying that extracted integers match expected values [hbctool/test.py:59-84]().
* **`test_conversion`**: Performs a simultaneous write-read round-trip check on `ByteIO` to guarantee stream offset consistency [hbctool/test.py:85-106]().

```mermaid
graph TD
    A["ByteIO"] -->|"write(b)"| B["Internal Buffer self.buf"]
    B -->|"read(n)"| C["BitReader"]
    D["BitWriter"] -->|"write(fw, val, spec)"| A
    C -->|"read(fr, spec)"| E["Decoded Field Values"]

    sub51_d1["Sources: hbctool/test.py:13-106"]
```
Sources: hbctool/test.py:13-106

---

## 2. Per-Version Test Modules (`hbctool/hbc/*/test.py`)

Each supported Hermes bytecode version package (e.g., `hbc59`, `hbc62`, `hbc74`, `hbc76`) implements a dedicated test module (`test.py`) to validate version-specific parsing rules, string tables, function headers, and opcode translation logic [hbctool/hbc/hbc76/test.py:1-94]().

### Test Suite Structure
Version test modules typically define two primary `unittest.TestCase` classes:
1. **`TestHBC<Version>`**:
   * **Initialization**: Loads a reference bundle fixture (`example/index.android.bundle`) alongside parsed textual references (`pretty.out`, `objdump.out`, `raw.out`) [hbctool/hbc/hbc76/test.py:9-16]().
   * **`test_get_function()`**: Verifies that `hbc.getFunction(i)` correctly extracts function metadata (name, parameter count, register count, symbol count, and header offsets) and reconciles counts against regular expression matches on pretty-printed reference files [hbctool/hbc/hbc76/test.py:17-38]().
   * **`test_get_string()`**: Validates string table extraction, UTF-8/UTF-16 flags, offsets, and lengths against expected text dumps [hbctool/hbc/hbc76/test.py:39-61]().
   * **`test_translator()`**: Iterates through all functions, disassembles their bytecode, re-assembles it, and asserts byte-for-byte identity with the original bytecode (`assemble(disassemble(bc)) == bc`) [hbctool/hbc/hbc76/test.py:62-68]().

2. **`TestParser<Version>`**:
   * **`test_hbc()`**: Loads a reference bundle, dumps it back out to disk via `hbcl.dump()`, and asserts that re-packed binary output matches the original input byte stream [hbctool/hbc/hbc76/test.py:69-86]().
   * **`test_hasm()`**: Tests HASM round-trip conversion by dumping an loaded HBC instance into HASM format (`hasm.dump()`), reloading it via `hasm.load()`, and comparing their JSON object representations (`a.getObj()`) [hbctool/hbc/hbc76/test.py:87-94]().

```mermaid
graph TD
    subgraph TestEntities ["Test Case Entities"]
        TC["TestHBC76"]
        TP["TestParser76"]
    end

    subgraph CodebaseEntities ["Codebase Implementation"]
        LOAD["hbcl.load()"]
        GF["getFunction()"]
        GS["getString()"]
        DA["disassemble() / assemble()"]
        HD["hasm.dump() / hasm.load()"]
    end

    TC -->|"Calls"| LOAD
    TC -->|"Validates"| GF
    TC -->|"Validates"| GS
    TC -->|"Round-trips"| DA
    TP -->|"Round-trips"| HD

    sub51_d2["Sources: hbctool/hbc/hbc76/test.py:9-94"]
```
Sources: hbctool/hbc/hbc76/test.py:9-94

---

# Page: Example Bundles and Reference Dumps

# Example Bundles and Reference Dumps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/hbc59/example/pretty.out](hbctool/hbc/hbc59/example/pretty.out)
- [hbctool/hbc/hbc59/example/raw.out](hbctool/hbc/hbc59/example/raw.out)
- [hbctool/hbc/hbc62/example/index.android.bundle](hbctool/hbc/hbc62/example/index.android.bundle)
- [hbctool/hbc/hbc62/example/pretty.out](hbctool/hbc/hbc62/example/pretty.out)
- [hbctool/hbc/hbc74/example/index.android.bundle](hbctool/hbc/hbc74/example/index.android.bundle)
- [hbctool/hbc/hbc74/example/objdump.out](hbctool/hbc/hbc74/example/objdump.out)
- [hbctool/hbc/hbc76/example/index.android.bundle](hbctool/hbc/hbc76/example/index.android.bundle)
- [hbctool/hbc/hbc76/example/objdump.out](hbctool/hbc/hbc76/example/objdump.out)
- [hbctool/hbc/hbc76/example/pretty.out](hbctool/hbc/hbc76/example/pretty.out)
- [hbctool/hbc/hbc76/example/raw.out](hbctool/hbc/hbc76/example/raw.out)

</details>



The purpose of this page is to document the example Hermes bytecode bundles (`index.android.bundle`) and reference output dumps (`raw.out`, `pretty.out`, `objdump.out`) housed within version-specific package directories (e.g., `hbctool/hbc/hbc59/`, `hbctool/hbc/hbc62/`, `hbctool/hbc/hbc74/`, and `hbctool/hbc/hbc76/`). These fixtures provide the ground-truth data required by the test suite to validate binary parsing, container structure deserialization, and instruction disassembly round-trips.

Sources: `hbctool/hbc/hbc76/example/index.android.bundle` [hbctool/hbc/hbc76/example/index.android.bundle:1-355]()

---

## 1. Fixture Directory Layout and Artifact Roles

Each version module maintains an isolated `example/` subdirectory containing standard artifact types used during testing and debugging:

*   **`index.android.bundle`**: A compiled Hermes bytecode binary container produced by the Metro bundler and Hermes compiler for React Native Android applications. It serves as the primary input fixture for testing parser routines.
*   **`raw.out`**: A structured text dump representing the raw diagnostic output of bytecode container segments, header states, and table lengths.
*   **`pretty.out`**: A human-readable representation detailing global string tables, entry hash values, ASCII/UTF encodings, character ranges, and bytecode file options.
*   **`objdump.out`**: A complete disassembly listing of the `.text` code section, mapping absolute file offsets to hex opcode sequences, instruction names, register operands, and literal pool references.

Sources: `hbctool/hbc/hbc76/example/pretty.out` [hbctool/hbc/hbc76/example/pretty.out:1-163](), `hbctool/hbc/hbc76/example/objdump.out` [hbctool/hbc/hbc76/example/objdump.out:1-69]()

---

## 2. Validation Pipeline and Data Flow

To ensure that changes to parsing logic or translation tables do not corrupt binary interpretation, `hbctool` relies on these reference dumps to check outputs against expected disassembly states.

```mermaid
graph TD
    IB["index.android.bundle"] -->|LoadedBy| PR["Parser.parse()"]
    PR -->|Produces| OBJ["BytecodeObject"]
    OBJ -->|ProcessedBy| TR["Translator.disassemble()"]
    TR -->|Generates| OD["objdump.out"]
    TR -->|Generates| PO["pretty.out"]
    OD -->|ComparedAgainst| REF_OD["Reference objdump.out"]
    PO -->|ComparedAgainst| REF_PO["Reference pretty.out"]
```

Sources: `hbctool/hbc/hbc76/example/index.android.bundle` [hbctool/hbc/hbc76/example/index.android.bundle:1-355](), `hbctool/hbc/hbc76/example/objdump.out` [hbctool/hbc/hbc76/example/objdump.out:1-69]()

---

## 3. Comparative Structure Across Bytecode Versions

Different Hermes versions alter header structures, string entry counts, and instruction sets. The reference files capture these version-specific mutations:

*   **HBC59 (`hbctool/hbc/hbc59/example/`)**: Features version number `59`, 3,707 functions, 4,540 strings, and 5 string kind entries.
*   **HBC62 (`hbctool/hbc/hbc62/example/`)**: Features version number `62`, 3,864 functions, 4,538 strings, and 5 string kind entries.
*   **HBC74 (`hbctool/hbc/hbc74/example/`)**: Introduces shifted header offsets and alternative base hashes (`d0310a88a868dfb1ee21d12e9011725b1f716875`).
*   **HBC76 (`hbctool/hbc/hbc76/example/`)**: Features version number `76`, source hash `bd7126cec6b6d018a55f958e8aa95a5eb6f0a5b3`, 3,946 functions, and 4,656 strings.

Sources: `hbctool/hbc/hbc59/example/pretty.out` [hbctool/hbc/hbc59/example/pretty.out:1-15](), `hbctool/hbc/hbc62/example/pretty.out` [hbctool/hbc/hbc62/example/pretty.out:1-15](), `hbctool/hbc/hbc74/example/objdump.out` [hbctool/hbc/hbc74/example/objdump.out:1-5](), `hbctool/hbc/hbc76/example/pretty.out` [hbctool/hbc/hbc76/example/pretty.out:1-14]()

---

## 4. Test Harness Integration

The testing framework uses these files to execute assertion checks against parser and translator modules. 

```mermaid
graph TD
    TST["test.py"] -->|ReadsBinary| BND["index.android.bundle"]
    BND -->|BitReader| PRS["parser.parse()"]
    PRS -->|RoundTripSerialize| WRI["BitWriter.dump()"]
    WRI -->|ValidatesMatches| RAW["raw.out"]
    PRS -->|ValidatesMetadata| PRY["pretty.out"]
```

Sources: `hbctool/hbc/hbc76/example/index.android.bundle` [hbctool/hbc/hbc76/example/index.android.bundle:1-355](), `hbctool/hbc/hbc76/example/raw.out` [hbctool/hbc/hbc76/example/raw.out:1-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hbctool/hasm.py](hbctool/hasm.py)
- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)
- [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h](hbctool/hbc/hbc84/raw/BytecodeFileFormat.h)
- [hbctool/hbc/hbc84/raw/BytecodeList.def](hbctool/hbc/hbc84/raw/BytecodeList.def)
- [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h](hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h)
- [hbctool/util.py](hbctool/util.py)
- [image/hbctool_example.gif](image/hbctool_example.gif)
- [image/hbctool_example.mp4](image/hbctool_example.mp4)

</details>



## Purpose and Scope
This wiki page provides a comprehensive glossary of technical terms, data structures, file formats, and architectural components used across the `hbctool` codebase. Each entry details its definition, role in Hermes Bytecode (`HBC`) processing, and precise code citations.

---

## Terminology Reference

### HBC (Hermes Bytecode)
The compiled binary format produced by the Hermes JavaScript compiler from React Native JavaScript source bundles. It is optimized for fast startup times and low memory consumption on Android devices.
* **Sources:** `README.md:5-9` [README.md:5-9]()

### HASM (Hermes Assembly)
A human-readable text representation of Hermes Bytecode generated during the disassembly process. It exposes function signatures, register counts, symbol lists, and instruction opcodes with their operands, allowing security analysts and developers to patch or inspect bytecode.
* **Sources:** `hbctool/hasm.py:8-31` [hbctool/hasm.py:8-31]()

### Magic Number
A constant 64-bit signature located at the very beginning of a Hermes Bytecode file, used to validate file integrity and verify compatibility before parsing. The standard execution magic number is `2240826417119764422` (`0x1F1903C103BC1FC6`).
* **Sources:** `hbctool/hbc/__init__.py:11-11` [hbctool/hbc/__init__.py:11-11](), `hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:26-26` [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:26-26]()

### Metro Bundler
React Native’s default JavaScript bundler that aggregates source files into a single bundle (commonly named `index.android.bundle`), which is subsequently compiled into an HBC file when Hermes is enabled.
* **Sources:** `README.md:63-63` [README.md:63-63]()

### SmallFuncHeader & FuncHeader
Compact function headers used to store function metadata (such as parameter count, register count, and bytecode size). If function attributes exceed standard bitfield capacities, overflow mechanisms are utilized.
* **Sources:** `hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:1-201` [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:1-201]()

### Overflow String Entry
An entry in the overflow string table used when a string's length or file offset exceeds the bitfield limits allocated in standard entries like `SmallStringTableEntry`.
* **Sources:** `hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:162-197` [hbctool/hbc/hbc84/raw/BytecodeFileFormat.h:162-197]()

### SLP Tags (Serialized Literal Pool Tags)
Bit-packed tags used in object key, object value, and array literal buffers to indicate both the data type (e.g., `NullTag`, `TrueTag`, `FalseTag`, `NumberTag`, `IntegerTag`, `ShortStringTag`, `LongStringTag`, `ByteStringTag`) and the sequence length of serialized literals.
* **Sources:** `hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:65-77` [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:65-77]()

### BitReader / BitWriter
Low-level stream utility classes that manage bit-level and byte-level reading and writing, stream alignment (`pad`), and bit-field extraction for binary serialization and deserialization.
* **Sources:** `hbctool/util.py:6-168` [hbctool/util.py:6-168]()

### opcode_mapper
Data mapping tables and translator logic that convert binary opcode representations into human-readable HASM instruction mnemonics and encode operands back into binary streams.
* **Sources:** `hbctool/hasm.py:11-28` [hbctool/hasm.py:11-28]()

### structure.json
A declarative configuration file defining the exact binary segment layout, field widths, and parsing sequence required to unpack and export file headers and internal tables for a specific Hermes Bytecode version.
* **Sources:** `hbctool/hbc/__init__.py:12-15` [hbctool/hbc/__init__.py:12-15]()

---

## Architectural Mapping Diagrams

The following diagram bridges natural language conceptual terms to their underlying code entities within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Magic Number"]
        B["Bit I/O Engine"]
        C["Assembly Form"]
        D["Literal Pool Tags"]
    end

    subgraph "Code Entity Space"
        E["hbctool/hbc/__init__.py:MAGIC"]
        F["hbctool/util.py:BitReader / BitWriter"]
        G["hbctool/hasm.py:dump() / load()"]
        H["hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:TagType"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
* **Sources:** `hbctool/hbc/__init__.py:11-11` [hbctool/hbc/__init__.py:11-11](), `hbctool/util.py:6-168` [hbctool/util.py:6-168](), `hbctool/hasm.py:33-68` [hbctool/hasm.py:33-68](), `hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:65-77` [hbctool/hbc/hbc84/raw/SerializedLiteralGenerator.h:65-77]()

---

## Data Flow and Parsing Pipeline

This diagram illustrates how parsing utilities interact during the disassembly and assembly life cycle of a Hermes Bytecode file.

```mermaid
graph LR
    File["HBC File"] --> Reader["BitReader\nhbctool/util.py"]
    Reader --> Parser["Version Handler\nhbctool/hbc/"]
    Parser --> Dump["HASM Exporter\nhbctool/hasm.py"]
    Dump --> Output["HASM Directory\nmetadata.json, string.json, instruction.hasm"]
```
* **Sources:** `hbctool/hbc/__init__.py:27-36` [hbctool/hbc/__init__.py:27-36](), `hbctool/hasm.py:33-68` [hbctool/hasm.py:33-68](), `hbctool/util.py:89-168` [hbctool/util.py:89-168]()