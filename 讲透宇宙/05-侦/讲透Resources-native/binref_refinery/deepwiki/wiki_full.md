# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [refinery/__init__.py](refinery/__init__.py)
- [refinery/lib/argformats.py](refinery/lib/argformats.py)
- [refinery/lib/loader.py](refinery/lib/loader.py)
- [refinery/lib/tools.py](refinery/lib/tools.py)
- [refinery/units/__init__.py](refinery/units/__init__.py)
- [refinery/units/pattern/urlguards.py](refinery/units/pattern/urlguards.py)
- [setup.py](setup.py)
- [test/lib/test_argformats.py](test/lib/test_argformats.py)
- [test/units/pattern/test_urlguards.py](test/units/pattern/test_urlguards.py)
- [test/units/test_grabbag.py](test/units/test_grabbag.py)
- [test/units/test_misc.py](test/units/test_misc.py)
- [update.ps1](update.ps1)
- [update.sh](update.sh)

</details>



Binary Refinery is a modular binary analysis and data transformation framework implementing a unit-based pipeline architecture. Each unit performs a single operation, and units compose into pipelines using standard shell piping operators. The framework targets malware triage and reverse engineering workflows, providing format parsing, pattern extraction, cryptographic operations, executable emulation, and data visualization capabilities [README.md:17-23]().

The system centers around the `Unit` base class [refinery/units/__init__.py:144-150](), dynamic unit loading via `__unit_loader__` [refinery/__init__.py:62-72](), and the `Chunk` data container that preserves metadata throughout processing pipelines [refinery/lib/frame.py:1-50]().

## System Architecture

Binary Refinery implements a modular pipeline architecture with four major subsystems: the core framework, data processing units, analysis engines, and infrastructure components.

### Overall System Architecture

```mermaid
graph TB
    subgraph "Core Framework"
        UnitSystem["Unit System<br/>__unit_loader__ & CLI"]
        Pipeline["Pipeline Orchestration<br/>Framed data processing"]
        MetaSystem["Metadata & Framing<br/>LazyMetaOracle & Chunk"]
        Patterns["Pattern Library<br/>IOCs & Format Detection"]
    end
    
    subgraph "Data Processing Units"
        Compression["Compression Units<br/>decompress, zl, lz4"]
        Crypto["Cryptographic Units<br/>CipherUnit, aes, xor"]
        Formats["Format Processing<br/>PE, XML, HTML, PDF"]
        Archives["Archive Extraction<br/>xt, xtzip, xt7z"]
        Blockwise["Block Operations<br/>XOR, arithmetic ops"]
    end
    
    subgraph "Analysis & Emulation"
        Executable["Executable Analysis<br/>vstack, PE metadata"]
        Emulation["Code Emulation<br/>Unicorn, Speakeasy"]
        InnoAnalysis["Inno Setup Analysis<br/>ifps emulation"]
    end
    
    subgraph "Infrastructure"
        Structures["Binary Data Structures<br/>MemoryFile, StructReader"]
        EntryPoints["Entry Points<br/>console_scripts generation"]
        Testing["Testing Framework<br/>CI/CD pipeline"]
    end
    
    UnitSystem --> Pipeline
    UnitSystem --> Compression
    UnitSystem --> Crypto
    UnitSystem --> Formats
    UnitSystem --> Archives
    MetaSystem --> Pipeline
    Patterns --> Formats
    Structures --> Formats
    Emulation --> Executable
```

**Sources:** [refinery/__init__.py:62-143](), [refinery/units/__init__.py:1-141](), [setup.py:69-82](), [refinery/lib/argformats.py:1-98]()

### Core Framework Data Flow

```mermaid
graph LR
    Input["Binary Input<br/>stdin/files"] --> UnitLoader["__unit_loader__<br/>Dynamic unit resolution"]
    UnitLoader --> Unit["Unit.process()<br/>Data transformation"]
    Unit --> Chunk["Chunk<br/>bytearray + metadata"]
    Chunk --> Pipeline["Pipeline<br/>| operator chaining"]
    Pipeline --> LazyMeta["LazyMetaOracle<br/>Variable resolution"]
    LazyMeta --> Output["Processed Output<br/>stdout/files"]
    
    subgraph "Argument Processing"
        DelayedArg["DelayedArgument<br/>Multibin expressions"]
        Multibin["multibin()<br/>Handler dispatch"]
        
        DelayedArg --> Multibin
    end
    
    Unit --> DelayedArg
```

**Sources:** [refinery/lib/loader.py:135-164](), [refinery/lib/argformats.py:108-140](), [refinery/units/__init__.py:82-100]()

### Pipeline Execution Model

The framework processes data through a pipeline where each `Unit.process()` method transforms `Chunk` objects while preserving metadata context through `LazyMetaOracle` [refinery/units/__init__.py:3-13]().

```mermaid
flowchart LR
    Input["Binary Input<br/>stdin/files/args"] --> ChunkCreation["Chunk Creation<br/>bytearray + metadata"]
    ChunkCreation --> UnitChain["Unit Pipeline<br/>unit1 | unit2 | unit3"]
    UnitChain --> FrameProcessing["Frame Processing<br/>Nested operations"]
    FrameProcessing --> MetaUpdates["Meta Variable Updates<br/>LazyMetaOracle resolution"]
    MetaUpdates --> Output["Output Chunks<br/>stdout/next unit"]
    
    subgraph "Argument Processing"
        CLI["Command Line Args"] --> DelayedArg["DelayedArgument<br/>Multibin expressions"]
        DelayedArg --> MultibinHandling["multibin() dispatch<br/>Handler resolution"]
        MultibinHandling --> UnitConfig["Unit Configuration"]
    end
    
    UnitConfig --> UnitChain
    
    subgraph "Metadata Context"
        MetaVars["path, size, index<br/>offset, name, etc."]
        Scope["Variable Scope<br/>Frame-based isolation"]
        
        MetaVars --> Scope
    end
    
    FrameProcessing -.-> MetaVars
```

**Sources:** [refinery/lib/argformats.py:4-38](), [refinery/lib/loader.py:135-164](), [refinery/units/__init__.py:56-103]()

## Unit Loading System

Binary Refinery uses a sophisticated unit discovery and caching mechanism to provide fast access to its extensive collection of processing units.

### Unit Discovery and Caching

```mermaid
graph TD
    Startup["Application Startup"] --> LoadCheck{"units.pkl<br/>exists?"}
    LoadCheck -->|Yes| VersionCheck{"Version<br/>matches?"}
    LoadCheck -->|No| Reload["reload()"]
    VersionCheck -->|Yes| LoadCache["Load from cache"]
    VersionCheck -->|No| Reload
    
    Reload --> Discover["get_all_entry_points()"]
    Discover --> BuildCache["Build units dict"]
    BuildCache --> SaveCache["Save units.pkl"]
    SaveCache --> Ready["System Ready"]
    LoadCache --> Ready
    
    Ready --> UnitRequest["Unit Request"]
    UnitRequest --> CacheHit{"In cache?"}
    CacheHit -->|Yes| Return["Return Unit"]
    CacheHit -->|No| ImportModule["Import Module"]
    ImportModule --> CacheStore["Cache Unit"]
    CacheStore --> Return
```

**Sources:** [refinery/__init__.py:62-143](), [refinery/lib/loader.py:29-61]()

The `__unit_loader__` singleton manages unit discovery and provides thread-safe access to the unit registry [refinery/__init__.py:62-70](). Units are discovered at build time and cached in `units.pkl` for fast startup performance [refinery/__init__.py:88-105]().

## Processing Unit Categories

Processing capabilities are organized into specialized categories that inherit from the base `Unit` class.

### Unit Type Hierarchy

```mermaid
graph TB
    Unit["refinery.units.Unit<br/>Base processing class"]
    
    subgraph "Format Processing"
        PathExtractor["PathExtractorUnit<br/>Base for file extraction"]
        ArchiveUnits["xt, xtzip, xt7z, xtnsis<br/>Archive extractors"]
        
        PathExtractor --> ArchiveUnits
    end
    
    subgraph "Cryptographic Operations"
        CipherUnit["CipherUnit<br/>Base crypto class"]
        CryptoUnits["aes, rc4, xor, chacha<br/>Cipher implementations"]
        
        CipherUnit --> CryptoUnits
    end
    
    subgraph "Block Operations"
        BlockwiseUnit["ArithmeticUnit<br/>Block transformations"]
        BlockOps["xor, add, sub, mul<br/>Arithmetic operations"]
        
        BlockwiseUnit --> BlockOps
    end
    
    Unit --> PathExtractor
    Unit --> CipherUnit
    Unit --> BlockwiseUnit
```

**Sources:** [refinery/units/__init__.py:2-15](), [CHANGELOG.md:12-44](), [setup.py:69-78]()

## Installation and Setup

Refinery requires Python 3.8 or later and is best installed within a virtual environment [README.md:27-31]().

For detailed instructions on environment configuration, optional dependency groups (like `arc` or `office`), and using the `REFINERY_PREFIX` to avoid command name collisions, see [Installation and Setup](#1.1).

**Sources:** [README.md:94-123](), [setup.py:54-67](), [update.ps1:1-21]()

## Command-Line Interface

Units are automatically exposed as shell commands through setuptools entry points [setup.py:200-220]().

**Example Usage Patterns:**

```bash
# Basic pipeline: decode base64, decompress, extract patterns
emit data.txt | b64 | zl | xtp url

# Archive analysis: extract ZIP, analyze PE metadata  
emit archive.zip | xtzip malware.dll | pemeta

# Cryptographic pipeline: decrypt AES using a PBKDF2 derived key
emit encrypted.bin | aes pbkdf2[32,salt]:password --iv cut::16
```

**Sources:** [README.md:107-114](), [test/units/test_grabbag.py:12-148](), [refinery/lib/argformats.py:4-38]()

## Metadata and Framing System

Binary Refinery provides metadata handling and framing capabilities that enable complex data processing workflows while maintaining context throughout the pipeline.

```mermaid
graph LR
    Chunk["Chunk<br/>bytearray + metadata"]
    LazyMeta["LazyMetaOracle<br/>Dynamic metadata resolver"]
    Variables["Meta Variables<br/>path, size, index, custom"]
    
    Chunk --> LazyMeta
    LazyMeta --> Variables
    
    subgraph "Frame Processing"
        Frame["Frame<br/>List of chunks"]
        Scope["Variable Scope<br/>Parent/child contexts"]
        
        Frame --> Scope
    end
    
    Chunk -.-> Frame
    Variables -.-> Scope
```

**Sources:** [refinery/lib/argformats.py:125-135](), [refinery/units/__init__.py:93-103](), [test/units/test_grabbag.py:63-72]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/test/action.yml](.github/actions/test/action.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [mptest.bat](mptest.bat)
- [mptest.sh](mptest.sh)
- [refinery/__init__.py](refinery/__init__.py)
- [refinery/lib/environment.py](refinery/lib/environment.py)
- [refinery/lib/loader.py](refinery/lib/loader.py)
- [refinery/lib/unrar/unpack.py](refinery/lib/unrar/unpack.py)
- [refinery/units/pattern/urlguards.py](refinery/units/pattern/urlguards.py)
- [run-tests.py](run-tests.py)
- [samples/__init__.py](samples/__init__.py)
- [setup.py](setup.py)
- [test/units/pattern/test_urlguards.py](test/units/pattern/test_urlguards.py)
- [test/units/test_grabbag.py](test/units/test_grabbag.py)
- [update.ps1](update.ps1)
- [update.sh](update.sh)

</details>



This document provides technical details on installing and configuring the `refinery` framework. It covers production installation via `pip`, development environment setup using provided scripts, the role of Cython extensions, and the configuration of environment variables such as `REFINERY_PREFIX`.

## Requirements and Compatibility

Refinery requires **Python 3.8** or later [README.md:27-27](). It is designed to be cross-platform, with active testing and support for the following environments:

| Platform | Environment / Shell | Status |
| :--- | :--- | :--- |
| **Windows** | PowerShell, cmd.exe | Fully Supported [README.md:141-143]() |
| **Linux** | bash, zsh | Fully Supported [README.md:144-144]() |
| **macOS** | zsh | Fully Supported [README.md:145-145]() |

### Optional Dependency Groups

Refinery uses "extras" to manage its extensive dependency tree, allowing users to install only what they need:

*   `arc`: Archive support (e.g., `py7zr`, `rarfile`) [setup.py:217-230]().
*   `office`: Tools for analyzing Microsoft Office documents and OLE files [setup.py:217-230]().
*   `extended`: A recommended collection of common analysis dependencies [README.md:30-31]().
*   `all`: Installs every optional dependency supported by the framework [update.sh:21]().

Sources: [README.md:27-31](), [setup.py:216-230]()

## Installation Methods

### Standard Installation (Production)

The preferred method for users is installation via `pip`. It is strongly recommended to use a virtual environment to avoid version conflicts [README.md:78-84]().

```bash
python -m pip install -U pip
python -m pip install -U binary-refinery[extended]
```

### Installation with Command Prefixing

To prevent naming collisions with existing system tools (e.g., `zip`, `xor`), refinery supports the `REFINERY_PREFIX` environment variable during installation.

*   **Linux/macOS**: `REFINERY_PREFIX=r. pip install binary-refinery` [README.md:107-109]().
*   **Windows**: `set REFINERY_PREFIX=r.` followed by `pip install binary-refinery` [README.md:111-113]().

If `REFINERY_PREFIX` is set to `!`, the framework installs as a library only, and no shell command shims are created [README.md:115-116]().

Sources: [README.md:94-116](), [setup.py:54-54]()

## Development Workflow

For contributors, refinery provides automation scripts to maintain a consistent development environment.

### Virtual Environment Scripts

The repository includes `update.sh` (POSIX) and `update.ps1` (Windows) to synchronize the local environment with the codebase.

```mermaid
graph TD
    subgraph "Environment Sync Flow"
        Start["Run update.sh / update.ps1"] --> VenvCheck{"Venv Exists?"}
        VenvCheck -- "No" --> CreateVenv["python -m venv venv"]
        VenvCheck -- "Yes" --> Activate["Source/Activate Venv"]
        CreateVenv --> Activate
        Activate --> PipUp["pip install --upgrade pip"]
        PipUp --> ClearCache["rm refinery/data/units.pkl"]
        ClearCache --> GitPull["git pull --rebase"]
        GitPull --> InstallDev["pip install -e .[all]"]
    end

    subgraph "Code Entities"
        ClearCache -.-> UnitsPkl["refinery/data/units.pkl"]
        InstallDev -.-> SetupPy["setup.py"]
        InstallDev -.-> UnitLoader["refinery.__unit_loader__"]
    end
```

Sources: [update.sh:1-21](), [update.ps1:1-21](), [refinery/__init__.py:62-79]()

### The Unit Loader and Cache

Refinery uses a dynamic loading system to keep startup times low. The `__unit_loader__` class manages a mapping of unit names to their module paths [refinery/__init__.py:62-68]().
*   **Cache File**: `refinery/data/units.pkl` stores this mapping [refinery/__init__.py:73-73]().
*   **Reloading**: During development or after adding new units, this cache must be cleared. The `update` scripts handle this automatically [update.sh:17](), [update.ps1:17-18]().
*   **Resolution**: When a unit is invoked, `__unit_loader__.resolve()` imports the module on demand [refinery/__init__.py:133-144]().

Sources: [refinery/__init__.py:61-144](), [refinery/lib/loader.py:65-71]()

## Cython Extensions

Refinery includes several performance-critical components implemented in Cython to accelerate CPU-intensive tasks like decompression and cryptography [CHANGELOG.md:67-71]().

### Extension Modules

The `EXTENSION_DICT` in `setup.py` defines the mapping of Python module paths to their `.pyx` source files:
*   `refinery.lib.fast.zipcrypto`: PKZIP encryption [setup.py:74-74]().
*   `refinery.lib.seven.lzx`: 7zip LZX decompression [setup.py:77-77]().
*   `refinery.lib.fast.argon2`: Argon2 hashing [setup.py:71-71]().

### Managing Extensions

The `setup.py` script provides custom commands for managing these compiled modules:
1.  **`build_ext --inplace`**: Compiles the extensions for local use [setup.py:16-52]().
2.  **`disable_ext`**: Renames `.pyd`/`.so` files to `.old` to force the use of pure-Python fallbacks [setup.py:84-117]().
3.  **`enable_ext`**: Restores previously disabled extensions [setup.py:119-151]().

Sources: [setup.py:69-82](), [CHANGELOG.md:67-71](), [.github/actions/test/action.yml:13-15]()

## Configuration and Environment

Refinery's behavior can be tuned via environment variables, which are abstracted by the `refinery.lib.environment.environment` class [refinery/lib/environment.py:187-198]().

| Variable | Class | Purpose |
| :--- | :--- | :--- |
| `REFINERY_VERBOSITY` | `EVLog` | Sets the default logging level (DEBUG, INFO, etc.) [refinery/lib/environment.py:191-191]() |
| `REFINERY_COLORLESS` | `EVBool` | Disables ANSI color output if set to true [refinery/lib/environment.py:193-193]() |
| `REFINERY_TERM_SIZE` | `EVInt` | Overrides detected terminal width for output formatting [refinery/lib/environment.py:192-192]() |
| `REFINERY_STOREPATH` | `EVPath` | Sets the directory for cached data and samples [refinery/lib/environment.py:194-194]() |

```mermaid
graph LR
    subgraph "Configuration Management"
        EnvVars["OS Environment Variables"] --> EVSetting["EnvironmentVariableSetting"]
        EVSetting --> EVBool["EVBool"]
        EVSetting --> EVPath["EVPath"]
        EVSetting --> EVLog["EVLog"]
        EVLog --> LogLevel["refinery.lib.environment.LogLevel"]
    end
    
    subgraph "Usage"
        LogLevel --> Logger["refinery.lib.environment.logger"]
        EVPath --> SampleStore["samples.SampleStore"]
    end
```

Sources: [refinery/lib/environment.py:110-198](), [samples/__init__.py:17-23]()

## Testing and Verification

To verify the installation, users can run the test suite. The framework uses `pytest` and a separate repository (`refinery-test-data`) for binary samples [samples/__init__.py:17-23]().

### Running Tests
*   **Pure Python**: `pytest test` [ .github/actions/test/action.yml:16-27]().
*   **Cythonized**: `pytest -m cythonized test` [ .github/actions/test/action.yml:31-42]().

The `SampleStore` class handles downloading and decrypting (using `AES-CBC` with key `REFINERYTESTDATA`) the binary samples required for integration tests [samples/__init__.py:26-101]().

Sources: [samples/__init__.py:68-76](), [.github/actions/test/action.yml:1-43](), [test/units/test_grabbag.py:10-151]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/argformats.py](refinery/lib/argformats.py)
- [refinery/lib/frame.py](refinery/lib/frame.py)
- [refinery/lib/meta.py](refinery/lib/meta.py)
- [refinery/lib/tools.py](refinery/lib/tools.py)
- [refinery/units/__init__.py](refinery/units/__init__.py)
- [refinery/units/meta/cm.py](refinery/units/meta/cm.py)
- [refinery/units/meta/push.py](refinery/units/meta/push.py)
- [test/lib/test_argformats.py](test/lib/test_argformats.py)
- [test/lib/test_frame.py](test/lib/test_frame.py)
- [test/lib/test_meta.py](test/lib/test_meta.py)
- [test/units/meta/test_push.py](test/units/meta/test_push.py)
- [test/units/pattern/test_resub.py](test/units/pattern/test_resub.py)
- [test/units/test_misc.py](test/units/test_misc.py)

</details>



The Core Framework provides the foundational architecture that powers all of Binary Refinery's data processing capabilities. It encompasses the unit system for dynamic loading and command-line interface generation, the data model for handling binary chunks with metadata, the argument processing system with multibin syntax, pipeline orchestration, and pattern-based format detection.

For information about specific processing units that build on this framework, see [Processing Units](#3). For details about development workflow and testing, see [Development](#5).

## Unit System and Pipeline

The unit system forms the backbone of refinery's plugin architecture, providing dynamic discovery, loading, and command-line interface generation for all processing units.

### Unit Base Class and Registration

```mermaid
graph TB
    Unit["Unit (refinery.units.Unit)"] --> process["process(data)"]
    Unit --> reverse["reverse(data)"]
    Unit --> filter["filter(chunks)"]
    
    subgraph "Execution Flow"
        run["run()"] --> main["_main()"]
        main --> filter
        filter --> process
    end

    subgraph "Metadata & Arguments"
        Arg["Arg Annotation"] --> ArgParser["ArgumentParserWithKeywordHooks"]
        Unit --> args["self.args (Namespace)"]
    end
```

Units inherit from the `Unit` base class and implement the `process` method for data transformation [refinery/units/__init__.py:1-13](). The framework uses a metaclass `Executable` to handle automatic boilerplate for constructors and command-line integration [refinery/units/__init__.py:392-410]().

- **Reversibility**: Units can implement a `reverse` method to support bidirectional operations, triggered by the `-R` flag or unary negation in Python [refinery/units/__init__.py:4-15]().
- **Argument System**: Command-line parameters are defined using `Arg` annotations in the `__init__` method, which refinery automatically maps to an internal `args` namespace [refinery/units/__init__.py:19-44]().

For details, see [Unit System and Pipeline](#2.1).

Sources: [refinery/units/__init__.py:1-44](), [refinery/units/__init__.py:392-410](), [refinery/units/__init__.py:845-900]()

## Data Model and Metadata

The framework operates on `Chunk` objects that encapsulate binary data with associated metadata and scope information.

### Chunk and Metadata Architecture

```mermaid
graph TB
    Chunk["refinery.lib.frame.Chunk"] --> data["bytearray"]
    Chunk --> meta["refinery.lib.meta.LazyMetaOracle"]
    
    meta --> derivations["Intrinsic Derivations (size, md5, entropy)"]
    meta --> history["Variable History (refinery.lib.meta.metavars)"]
    
    subgraph "Framing"
        MAGIC["MAGIC (FEED1985...)"] --> FrameUnpacker["FrameUnpacker"]
        FrameUnpacker --> NestedChunks["Nested Frame Tree"]
    end
```

Binary data is wrapped in `Chunk` objects, which inherit from `bytearray` [refinery/lib/frame.py:178-182](). Each chunk carries a `meta` attribute powered by a `LazyMetaOracle`, allowing for "Magic Variables" like `size`, `entropy`, and `md5` to be computed only when accessed [refinery/lib/meta.py:68-89]().

- **Framing Protocol**: Refinery uses a specific binary framing protocol (prefixed by a `MAGIC` constant) to pass multiple data chunks between units in a single stream [refinery/lib/frame.py:154-175]().
- **Metadata Units**: Specialized units like `put`, `push`, `pop`, and `cm` (Common Meta) are used to manipulate these variables within a pipeline [refinery/lib/meta.py:8-24](), [refinery/units/meta/cm.py:10-31]().

For details, see [Data Model and Metadata](#2.2).

Sources: [refinery/lib/frame.py:154-182](), [refinery/lib/meta.py:1-111](), [refinery/units/meta/cm.py:10-31]()

## Binary Data Structures

Refinery includes a suite of low-level primitives for efficient binary manipulation, centered around stream-based reading and declarative structures.

- **MemoryFile**: A fast, file-like wrapper for bytes/bytearray objects [refinery/lib/meta.py:126]().
- **StructReader**: Provides a high-level interface for parsing complex binary formats, including bit-level granularity with `StructReaderBits`.
- **Declarative Structs**: The framework supports a `Struct` interface for defining binary layouts similar to C structs but with Pythonic flexibility.

For details, see [Binary Data Structures](#2.3).

Sources: [refinery/lib/meta.py:126](), [refinery/lib/tools.py:209-224]()

## Argument Processing and Multibin System

The **multibin** syntax is a core feature that allows arguments to be pre-processed using handlers before they reach the unit.

### Multibin Syntax and Delayed Evaluation

```mermaid
graph TB
    Input["'md5:password'"] --> DelayedArgument["DelayedBinaryArgument"]
    DelayedArgument --> Handler["md5 Handler"]
    Handler --> Result["5f4dcc3b..."]
    
    subgraph "Advanced Handlers"
        s["s: (UTF8)"]
        h["h: (Hex)"]
        unit["b64: (Unit)"]
        var["var: (Meta Variable)"]
    end
```

Arguments like `xor[var:key]:file:data.bin` are parsed into `DelayedArgument` objects [refinery/lib/argformats.py:79-85]().
- **Handlers**: Prefixes like `h:`, `s:`, `b64:`, or `hex:` transform the argument data [refinery/lib/argformats.py:4-18]().
- **Delayed Evaluation**: Handlers like `copy:` or `cut:` (shortcut `x:`) are evaluated only when the input data chunk is available, allowing arguments to reference offsets within the data being processed [refinery/lib/argformats.py:24-35]().
- **Meta Integration**: The `var:` and `eat:` handlers allow units to use metadata variables from the current chunk as operational arguments [refinery/lib/meta.py:28-35]().

For details, see [Pattern System](#2.4).

Sources: [refinery/lib/argformats.py:1-98](), [refinery/lib/meta.py:28-35]()

## Pattern System

The pattern library provides a centralized repository of regular expressions and signatures for identifying IOCs and file formats.

- **Indicators**: Pre-defined patterns for URLs, IPv4/6 addresses, email addresses, and more [refinery/lib/meta.py:74-77]().
- **Format Detection**: Heuristics for identifying compression, encryption, and specific file types (e.g., PE, ZIP) used by units like `carve` and `xtp`.
- **TLD Database**: Integration with Top-Level Domain lists to improve the accuracy of domain and URL extraction.

For details, see [Pattern System](#2.4).

Sources: [refinery/lib/meta.py:74-77](), [refinery/lib/argformats.py:127-128]()

---

# Page: Unit System and Pipeline

# Unit System and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pdoc3-template/css.mako](pdoc3-template/css.mako)
- [pdoc3-template/html.mako](pdoc3-template/html.mako)
- [refinery/__init__.py](refinery/__init__.py)
- [refinery/lib/argformats.py](refinery/lib/argformats.py)
- [refinery/lib/argparser.py](refinery/lib/argparser.py)
- [refinery/lib/loader.py](refinery/lib/loader.py)
- [refinery/lib/powershell.py](refinery/lib/powershell.py)
- [refinery/lib/thirdparty/xxhash.py](refinery/lib/thirdparty/xxhash.py)
- [refinery/lib/tools.py](refinery/lib/tools.py)
- [refinery/shell.py](refinery/shell.py)
- [refinery/units/__init__.py](refinery/units/__init__.py)
- [refinery/units/crypto/hash/imphash.py](refinery/units/crypto/hash/imphash.py)
- [refinery/units/crypto/hash/xxhash.py](refinery/units/crypto/hash/xxhash.py)
- [refinery/units/formats/pe/pesig.py](refinery/units/formats/pe/pesig.py)
- [refinery/units/pattern/urlguards.py](refinery/units/pattern/urlguards.py)
- [run-ldeps.py](run-ldeps.py)
- [setup.py](setup.py)
- [test/lib/test_argformats.py](test/lib/test_argformats.py)
- [test/lib/test_powershell.py](test/lib/test_powershell.py)
- [test/units/crypto/hash/test_xxhash.py](test/units/crypto/hash/test_xxhash.py)
- [test/units/pattern/test_urlguards.py](test/units/pattern/test_urlguards.py)
- [test/units/test_grabbag.py](test/units/test_grabbag.py)
- [test/units/test_misc.py](test/units/test_misc.py)
- [update.ps1](update.ps1)
- [update.sh](update.sh)

</details>



This page documents the unit-based architecture and pipeline orchestration system of refinery. It explains how individual processing units are defined, dynamically loaded, and composed into data transformation pipelines using the pipe operator.

## System Architecture Overview

The refinery framework is built around a unit-based architecture where each unit performs a single, focused data transformation. Units are defined as classes inheriting from `refinery.units.Unit` [refinery/units/__init__.py:10-12]().

### Core Unit System Components

```mermaid
graph TB
    subgraph "Unit Base System"
        Unit["Unit<br/>(refinery.units.Unit)"]
        Executable["Executable<br/>(refinery.units.Executable)"]
        Arg["Arg<br/>(refinery.units.Arg)"]
    end
    
    subgraph "Dynamic Loading"
        UnitLoader["__unit_loader__<br/>(refinery.__unit_loader__)"]
        EntryPoints["get_all_entry_points()<br/>(refinery.lib.loader)"]
        UnitCache["units.pkl<br/>(cached registry)"]
    end
    
    subgraph "Argument Processing"
        DelayedArgument["DelayedArgument<br/>(refinery.lib.argformats)"]
        Multibin["Multibin Syntax<br/>(refinery.lib.argformats)"]
        ArgumentParser["ArgumentParserWithKeywordHooks<br/>(refinery.lib.argparser)"]
    end
    
    subgraph "Pipeline Execution"
        PipeOp["|<br/>(pipe operator)"]
        FrameSystem["Frame System<br/>(refinery.lib.frame)"]
        ChunkProcessing["Chunk<br/>(refinery.lib.frame.Chunk)"]
    end
    
    Unit --> Executable
    Unit --> Arg
    UnitLoader --> EntryPoints
    UnitLoader --> UnitCache
    Unit --> DelayedArgument
    DelayedArgument --> Multibin
    Unit --> ArgumentParser
    Unit --> PipeOp
    PipeOp --> FrameSystem
    FrameSystem --> ChunkProcessing
```
Sources: [refinery/units/__init__.py:144-154](), [refinery/__init__.py:62-80](), [refinery/lib/argformats.py:68-85](), [refinery/lib/loader.py:29-37]()

### Unit Lifecycle and Pipeline Flow

Units are instantiated with arguments, which are typically defined using the `Arg` annotation in the `__init__` method [refinery/units/__init__.py:26-28](). When a unit is executed as part of a pipeline, its `process` method is called for each input data chunk [refinery/units/__init__.py:1590-1610]().

```mermaid
sequenceDiagram
    participant CLI as "Command Line / REPL"
    participant Loader as "__unit_loader__"
    participant Unit as "Unit Instance"
    participant Pipeline as "Pipeline Orchestrator"
    
    CLI->>Loader: resolve(unit_name)
    Loader->>Unit: __init__(**args)
    Unit->>Unit: Bind Arg annotations to self.args
    CLI->>Pipeline: Compose via | operator
    Pipeline->>Unit: process(data)
    Unit-->>Pipeline: return transformed_data
    Pipeline->>CLI: Output final result
```
Sources: [refinery/__init__.py:133-141](), [refinery/units/__init__.py:26-34](), [refinery/units/__init__.py:82-91]()

## Dynamic Unit Loading System

Refinery uses a lazy-loading mechanism to minimize startup time. The `__unit_loader__` singleton manages a mapping of unit names to their module paths [refinery/__init__.py:62-68]().

### Unit Discovery and Caching
The loader maintains a `units.pkl` file in the data directory [refinery/__init__.py:73](). If this cache is missing or the refinery version has changed, it triggers a full reload by scanning all submodules in `refinery.units` for classes that inherit from `refinery.units.Entry` [refinery/__init__.py:88-106](), [refinery/lib/loader.py:29-37]().

### Console Script Generation
During installation via `setup.py`, refinery generates console scripts for every discovered unit [setup.py:216-225](). These scripts invoke the `run` method of the respective unit class [refinery/units/__init__.py:15](). The environment variable `REFINERY_PREFIX` can be used to add a prefix (e.g., `r.`) to all generated command names [setup.py:54](), [README.md:105-109]().

Sources: [refinery/__init__.py:62-145](), [refinery/lib/loader.py:29-71](), [setup.py:54-136]()

## Argument Parsing and Multibin Syntax

Refinery implements a sophisticated argument system that bridges CLI strings and Python objects.

### The Arg Annotation System
Units define their expected arguments in `__init__` using the `Arg` class [refinery/units/__init__.py:26-28](). Refinery's metaclass `Executable` automatically wraps these into an `argparse` configuration [refinery/units/__init__.py:145-155]().

### Multibin Syntax
Arguments of type `DelayedBinaryArgument` support **multibin** syntax, allowing preprocessing of arguments before they are passed to the unit [refinery/lib/argformats.py:4-12]().

| Handler | Description | Example |
| :--- | :--- | :--- |
| `s:` | Interpret as UTF-8 string | `s:password` |
| `h:` | Interpret as hex-encoded bytes | `h:414243` |
| `u:` | Interpret as UTF-16LE string | `u:admin` |
| `read:` | Read from file | `read:key.bin` |
| `env:` | Read from environment variable | `env:USER` |
| `b64:` | Base64 decode | `b64:Zm9v` |

Units themselves can act as handlers, e.g., `xor[0xAA]:h:4142` [refinery/lib/argformats.py:93-95]().

### Delayed Evaluation
The `DelayedArgument` class allows arguments to be evaluated only when input data is available [refinery/lib/argformats.py:79-85](). This is critical for handlers like `copy:` and `cut:`, which extract data from the current input buffer [refinery/lib/argformats.py:24-30]().

Sources: [refinery/units/__init__.py:17-56](), [refinery/lib/argformats.py:1-98](), [refinery/lib/argparser.py:68-77]()

## Pipeline Orchestration

The pipeline system allows units to be chained together using the `|` operator, both in the shell and in Python code [refinery/units/__init__.py:82-91]().

### Pipeline Implementation
A pipeline is essentially a sequence of units where the output of one becomes the input of the next. In Python, this is implemented by overloading the `__or__` operator in the `Unit` class [refinery/units/__init__.py:1120-1135]().

### Framing and Nesting
Refinery supports a unique framing syntax using square brackets `[]`. This allows applying a sub-pipeline to individual chunks of data [refinery/units/__init__.py:93-99]().
- `chop(2) [ ccp(B'F') | cca(B'.') ]`: Applies the bracketed pipeline to every 2-byte chunk.
- PowerShell compatibility is handled by detecting bracket tokens in the custom argument parser [refinery/lib/argparser.py:146-163]().

### Code Entity Mapping

```mermaid
graph TD
    subgraph "Python Space"
        P1["data | unit1 | unit2"]
        P2["unit1.process(data)"]
    end
    
    subgraph "Code Entities"
        UnitClass["refinery.units.Unit"]
        OrOp["Unit.__or__"]
        RunMethod["Unit.run"]
        ProcessMethod["Unit.process"]
    end
    
    subgraph "CLI Space"
        C1["emit data | unit1 | unit2"]
    end
    
    P1 --> OrOp
    C1 --> RunMethod
    RunMethod --> ProcessMethod
    OrOp --> UnitClass
    ProcessMethod --> UnitClass
```
Sources: [refinery/units/__init__.py:1-141](), [refinery/lib/loader.py:135-163]()

## Execution and Output Sinks

In Python code, pipelines can be connected to various "sinks" using the `|` operator [refinery/units/__init__.py:103-104]():
- **Ellipsis (`...`)**: Returns the raw output as a `bytearray` or list of chunks [refinery/units/__init__.py:111-116]().
- **Lists/Sets (`[str]`, `{str}`)**: Collects results into a list or set, applying a transformation function to each [refinery/units/__init__.py:118-125]().
- **Binary Streams**: Writes the pipeline output directly to an open file or `BytesIO` object [refinery/units/__init__.py:105-109]().

Sources: [refinery/units/__init__.py:103-141](), [refinery/lib/loader.py:109-131]()

---

# Page: Data Model and Metadata

# Data Model and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/frame.py](refinery/lib/frame.py)
- [refinery/lib/meta.py](refinery/lib/meta.py)
- [refinery/lib/types.py](refinery/lib/types.py)
- [refinery/units/meta/cm.py](refinery/units/meta/cm.py)
- [refinery/units/meta/eat.py](refinery/units/meta/eat.py)
- [refinery/units/meta/ef.py](refinery/units/meta/ef.py)
- [refinery/units/meta/group.py](refinery/units/meta/group.py)
- [refinery/units/meta/loop.py](refinery/units/meta/loop.py)
- [refinery/units/meta/mvg.py](refinery/units/meta/mvg.py)
- [refinery/units/meta/pop.py](refinery/units/meta/pop.py)
- [refinery/units/meta/push.py](refinery/units/meta/push.py)
- [refinery/units/meta/put.py](refinery/units/meta/put.py)
- [refinery/units/meta/reduce.py](refinery/units/meta/reduce.py)
- [refinery/units/meta/swap.py](refinery/units/meta/swap.py)
- [test/lib/test_frame.py](test/lib/test_frame.py)
- [test/lib/test_meta.py](test/lib/test_meta.py)
- [test/lib/test_types.py](test/lib/test_types.py)
- [test/units/crypto/cipher/test_rot.py](test/units/crypto/cipher/test_rot.py)
- [test/units/encoding/test_atbash.py](test/units/encoding/test_atbash.py)
- [test/units/encoding/test_b64.py](test/units/encoding/test_b64.py)
- [test/units/meta/test_cm.py](test/units/meta/test_cm.py)
- [test/units/meta/test_eat.py](test/units/meta/test_eat.py)
- [test/units/meta/test_ef.py](test/units/meta/test_ef.py)
- [test/units/meta/test_group.py](test/units/meta/test_group.py)
- [test/units/meta/test_loop.py](test/units/meta/test_loop.py)
- [test/units/meta/test_mvg.py](test/units/meta/test_mvg.py)
- [test/units/meta/test_pop.py](test/units/meta/test_pop.py)
- [test/units/meta/test_push.py](test/units/meta/test_push.py)
- [test/units/meta/test_reduce.py](test/units/meta/test_reduce.py)
- [test/units/meta/test_swap.py](test/units/meta/test_swap.py)
- [test/units/meta/test_xfcc.py](test/units/meta/test_xfcc.py)
- [test/units/pattern/test_resub.py](test/units/pattern/test_resub.py)

</details>



This document describes refinery's core data model and metadata management system. It covers the `Chunk` class that represents individual data units, the `LazyMetaOracle` system for metadata handling, the framing protocol for serialization, and the meta-processing units.

## Core Data Container: Chunk

The `Chunk` class is the fundamental data unit in refinery. It extends the Python `bytearray` to provide mutable binary data storage while attaching metadata and frame tree tracking.

```mermaid
graph TB
    subgraph "Chunk Class Structure [refinery.lib.frame:Chunk]"
        ChunkClass["Chunk<br/>(extends bytearray)"]
        ChunkData["Binary Data<br/>bytearray content"]
        ChunkMeta["meta: LazyMetaOracle<br/>metadata dictionary"]
        ChunkPath["_path: List[int]<br/>frame tree path"]
        ChunkView["_view: List[bool]<br/>visibility state"]
        ChunkUuid["uuid: UUID<br/>unique identifier"]
        ChunkTemp["temp: Any<br/>unit-local storage"]
    end
    
    subgraph "Frame Tree Properties"
        Scope["scope<br/>len(_path)"]
        Visible["visible<br/>current visibility"]
    end
    
    ChunkClass --> ChunkData
    ChunkClass --> ChunkMeta
    ChunkClass --> ChunkPath
    ChunkClass --> ChunkView
    ChunkClass --> ChunkUuid
    ChunkClass --> ChunkTemp
    
    ChunkPath --> Scope
    ChunkView --> Visible
```

**Sources:** [refinery/lib/frame.py:178-210](), [refinery/lib/frame.py:212-250]()

The `Chunk` class provides:
- **Mutable Data**: Inherits from `bytearray` for efficient in-place modifications.
- **Metadata**: A `LazyMetaOracle` instance (property `meta`) that stores variables [refinery/lib/frame.py:236-241]().
- **Frame Context**: Tracks its position in nested frames via `path` and its visibility status via `visible` [refinery/lib/frame.py:221-234]().
- **Persistence**: Implements `__reduce__` for serialization, preserving metadata and frame state [refinery/lib/frame.py:343-358]().

## Metadata Management: LazyMetaOracle

The `LazyMetaOracle` handles metadata variables, lazy evaluation of "magic" properties, and variable scoping.

```mermaid
graph TB
    subgraph "LazyMetaOracle [refinery.lib.meta:LazyMetaOracle]"
        LazyMeta["LazyMetaOracle"]
        Current["current: Dict[str, Any]<br/>Active variables"]
        History["history: Dict[str, List]<br/>Scope history stack"]
        Cache["cache: Dict[str, Any]<br/>Derived property cache"]
        Derivations["derivations: Dict[str, _Derivation]<br/>Magic variable logic"]
    end
    
    subgraph "Data Access Logic"
        GetItem["__getitem__"]
        Missing["__missing__"]
        Update["update()"]
    end
    
    LazyMeta --> Current
    LazyMeta --> History
    LazyMeta --> Cache
    LazyMeta --> Derivations
    
    GetItem --> Current
    GetItem -->|"if missing"| Missing
    Missing --> Derivations
    Missing -->|"cache result"| Cache
```

**Sources:** [refinery/lib/meta.py:403-450](), [refinery/lib/meta.py:586-620]()

### Magic Variables and Derivations
Refinery defines "Magic Variables" that are computed only when requested. These are defined via the `_derivation` decorator [refinery/lib/meta.py:936-943]().

| Variable | Description | Costly | Source |
| :--- | :--- | :--- | :--- |
| `size` | Length of the chunk data | No | [refinery/lib/meta.py:946-948]() |
| `entropy` | Shannon entropy of the data | Yes | [refinery/lib/meta.py:953-955]() |
| `ic` | Index of Coincidence | Yes | [refinery/lib/meta.py:957-959]() |
| `magic` | libmagic file type description | No | [refinery/lib/meta.py:961-963]() |
| `mime` | MIME type string | No | [refinery/lib/meta.py:965-967]() |
| `md5`/`sha256` | Hexadecimal cryptographic hashes | Yes | [refinery/lib/meta.py:973-983]() |
| `crc32` | Hexadecimal CRC32 checksum | No | [refinery/lib/meta.py:985-987]() |

**Sources:** [refinery/lib/meta.py:69-89](), [refinery/lib/meta.py:936-987]()

## Framing and Serialization

When units produce multiple outputs or operate in a pipeline, refinery uses a framing protocol to maintain the tree structure and metadata.

### The Frame Protocol
- **Magic Header**: Serialized frames start with `FEED1985C0CAC01AC0DE` [refinery/lib/frame.py:154-159]().
- **Depth Encoding**: A single byte following the magic indicates the frame tree depth [refinery/lib/frame.py:166-175]().
- **Serialization**: Chunks are serialized using `msgpack` (if available) or a fallback mechanism [refinery/lib/frame.py:139-142]().

### Frame Trees
Frames can be nested, creating a tree structure where parent metadata can be inherited by children.
- **`refinery.lib.frame.FrameUnpacker`**: Iterates over serialized frames from a stream [refinery/lib/frame.py:381-440]().
- **Visibility**: Chunks can be hidden (invisible) using `refinery.scope`. Invisible chunks are forwarded without processing by subsequent units [refinery/lib/frame.py:94-114]().

**Sources:** [refinery/lib/frame.py:1-55](), [refinery/lib/frame.py:154-175]()

## Meta-Processing Units

Several units are dedicated to manipulating the metadata of chunks within a frame.

### Variable Storage: `put`, `push`, and `pop`
- **`put`**: Stores a value (or the chunk itself) into a named metadata variable [refinery/units/meta/put.py:10-42]().
- **`push`**: Duplicates the current chunk and moves one copy out of scope (invisible) to be used later as a variable source [refinery/lib/meta.py:92-103]().
- **`pop`**: Consumes visible chunks and stores them as metadata variables on the remaining chunks in the frame [refinery/units/meta/pop.py:68-91]().

### Scope and Global Propagation: `mvg`
By default, variables are local to the frame they are defined in. The `mvg` (Make Variable Global) unit propagates variables to the parent frame [refinery/lib/meta.py:17-18]().

### Common Metadata: `cm`
The `cm` unit is a helper to explicitly populate common magic variables (like `size`, `md5`, `entropy`) into the metadata dictionary so they are persisted even if the chunk data changes [refinery/units/meta/cm.py:10-35]().

```mermaid
graph LR
    subgraph "Meta Data Flow [refinery.lib.meta]"
        Input["Input Chunk"]
        PutUnit["put x VALUE"]
        PopUnit["pop y"]
        Output["Output Chunk<br/>{x: VALUE, y: CHUNK_DATA}"]
    end
    
    Input --> PutUnit
    PutUnit --> PopUnit
    PopUnit --> Output
```

**Sources:** [refinery/lib/meta.py:6-25](), [refinery/units/meta/put.py:25-42](), [refinery/units/meta/pop.py:130-185]()

## Variable Name Validation
Refinery enforces strict naming for metadata variables to prevent collisions with the internal state machine (which uses single uppercase letters A-Z) or magic properties.
- **Reserved**: Single uppercase letters `A-Z` are reserved [refinery/lib/meta.py:301-304]().
- **Magic Names**: Names like `size` or `md5` can only be used if `allow_derivations` is enabled [refinery/lib/meta.py:305-308]().

**Sources:** [refinery/lib/meta.py:295-324]()

---

# Page: Binary Data Structures

# Binary Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/chunks.py](refinery/lib/chunks.py)
- [refinery/lib/structures.py](refinery/lib/structures.py)
- [refinery/units/blockwise/bitrev.py](refinery/units/blockwise/bitrev.py)
- [refinery/units/blockwise/map.py](refinery/units/blockwise/map.py)
- [refinery/units/compression/blz.py](refinery/units/compression/blz.py)
- [refinery/units/compression/lz4.py](refinery/units/compression/lz4.py)
- [refinery/units/formats/archive/xtnode.py](refinery/units/formats/archive/xtnode.py)
- [test/lib/test_chunks.py](test/lib/test_chunks.py)
- [test/lib/test_structures.py](test/lib/test_structures.py)
- [test/units/blockwise/test_map.py](test/units/blockwise/test_map.py)
- [test/units/compression/test_blz.py](test/units/compression/test_blz.py)
- [test/units/compression/test_lz4.py](test/units/compression/test_lz4.py)
- [test/units/crypto/hash/test_imphash.py](test/units/crypto/hash/test_imphash.py)
- [test/units/formats/archive/test_xtace.py](test/units/formats/archive/test_xtace.py)
- [test/units/formats/archive/test_xtnode.py](test/units/formats/archive/test_xtnode.py)

</details>



## Purpose and Scope

The binary data structures system provides the foundational layer for all binary data manipulation and parsing operations within refinery. This system enables efficient, memory-safe handling of byte sequences with file-like semantics, precise bit-level reading capabilities, and structured data parsing frameworks. It bridges the gap between raw byte buffers and high-level data models used in units.

Sources: [refinery/lib/structures.py:1-3]()

## Core Architecture

The binary data structures system is built around three primary classes that work together to provide comprehensive binary data handling capabilities. The hierarchy starts with `MemoryFileMethods` (providing file-like I/O), which is inherited by `StructReader` (adding structured parsing), and finally `StructReaderBits` (adding bit-level granularity).

### Reader Hierarchy and Component Overview

```mermaid
graph TD
    subgraph "Reader Hierarchy"
        MFM["MemoryFileMethods[T, B]<br/>(File-like Interface)"]
        SR["StructReader<br/>(Byte-aligned Parsing)"]
        SRB["StructReaderBits<br/>(Bit-level Parsing)"]
    end

    subgraph "Helper Primitives"
        SD["StreamDetour<br/>(Context Manager)"]
        EOF["EOF(EOFError)<br/>(Partial Data Carrier)"]
        LE["LimitExceeded<br/>(Memory Protection)"]
    end

    subgraph "Declarative Interface"
        S["Struct<br/>(Base Class)"]
        SM["StructMeta<br/>(Metaclass)"]
    end

    MFM --> SR
    SR --> SRB
    SD -.-> MFM
    EOF -.-> MFM
    LE -.-> MFM
    SM --> S
```

Sources: [refinery/lib/structures.py:122-126](), [refinery/lib/structures.py:385-388](), [refinery/lib/structures.py:735-738](), [refinery/lib/structures.py:764-767](), [refinery/lib/structures.py:821-824]()

## MemoryFile - File-like Byte Operations

`MemoryFile` (and its base `MemoryFileMethods`) provides a complete file-like interface over byte sequences, supporting both mutable and immutable data sources.

### Core Implementation Details
- **Data Encapsulation**: It wraps `bytes`, `bytearray`, or `memoryview` objects [refinery/lib/structures.py:171-185]().
- **State Management**: Tracks a `_cursor` for the current position [refinery/lib/structures.py:144]().
- **Memory Protection**: Supports an optional `maxlen` to prevent memory exhaustion during write operations [refinery/lib/structures.py:147]().
- **Replay Capability**: The `replay()` method allows for LZ-style backward references, copying data from a previous offset in the stream to the current cursor [refinery/lib/structures.py:356-377]().

### StreamDetour
The `StreamDetour` class is a context manager used to temporarily change the stream's position. Upon exiting the context, the original cursor position is restored automatically.

```python
with StreamDetour(stream, offset=0x100, whence=io.SEEK_SET):
    data = stream.read(10)
# Cursor is back to where it was before the 'with' block
```
Sources: [refinery/lib/structures.py:102-120](), [refinery/lib/structures.py:261-262]()

## StructReader - Structured Binary Parsing

`StructReader` extends the file-like interface with methods for reading common binary primitives (integers, strings, GUIDs) using the `struct` module.

### Integer and Floating Point Primitives
It provides methods for various widths and endianness:
- **Unsigned**: `u8()`, `u16()`, `u32()`, `u64()` [refinery/lib/structures.py:461-464]()
- **Signed**: `i8()`, `i16()`, `i32()`, `i64()` [refinery/lib/structures.py:466-469]()
- **Floating Point**: `f32()`, `f64()` [refinery/lib/structures.py:471-472]()
- **Variable Length**: `read_7bit_encoded_int()` used in .NET and other formats [refinery/lib/structures.py:596-608]()

### String Parsing
| Method | Description |
| :--- | :--- |
| `read_c_string()` | Reads a null-terminated ASCII string [refinery/lib/structures.py:532-540](). |
| `read_w_string()` | Reads a null-terminated UTF-16 string [refinery/lib/structures.py:542-550](). |
| `read_length_prefixed()` | Reads a block prefixed by its size (supports 8, 16, 32, 64-bit prefixes) [refinery/lib/structures.py:575-585](). |

Sources: [refinery/lib/structures.py:385-733]()

## StructReaderBits - Bit-level Parsing

`StructReaderBits` adds a bit-buffer (`_bbits`) and a bit-counter (`_nbits`) to allow reading data that is not byte-aligned.

### Bit Manipulation Logic
- **`read_integer(nbits)`**: The core method for reading an arbitrary number of bits into an integer. It manages the bit buffer, fetching new bytes from the underlying stream as needed [refinery/lib/structures.py:848-882]().
- **`read_bit()`**: Reads a single bit [refinery/lib/structures.py:884-885]().
- **`read_flags(n)`**: Reads `n` bits and returns them as a tuple of booleans [refinery/lib/structures.py:910-911]().
- **`byte_aligned`**: A property that checks if the current bit position is aligned to a byte boundary [refinery/lib/structures.py:838-840]().

### Integration Example: LZ4 Decompression
The `lz4` unit utilizes a specialized `LZ4Reader` (inheriting from `StructReaderBits`) to parse nibbles (4-bit values) and variable-sized integers during block decompression.

```python
class LZ4Reader(StructReaderBits):
    def read_size(self, size):
        if size < 0xF: return size
        # ... logic to read additional bytes ...
```
Sources: [refinery/lib/structures.py:821-932](), [refinery/units/compression/lz4.py:10-20]()

## Struct Declarative Interface

The `Struct` class provides a declarative way to define binary structures. It uses `StructMeta` to wrap the `__init__` method, ensuring that any data passed to the constructor is automatically wrapped in a `StructReader` if it isn't one already.

### Implementation of StructMeta
The metaclass `StructMeta` intercepts class creation. It wraps the `__init__` method of the subclass to ensure that the first argument is always a `StructReader`.

```mermaid
sequenceDiagram
    participant U as User Code
    participant S as Struct Subclass
    participant SM as StructMeta
    participant SR as StructReader

    U->>S: Subclass(data_bytes)
    SM->>SM: __call__ (intercept)
    SM->>SR: Wrap data_bytes
    SM->>S: __init__(reader)
    S-->>U: Initialized Instance
```

Sources: [refinery/lib/structures.py:735-789]()

## FlagAccessMixin

`FlagAccessMixin` is a utility class that allows accessing bits of an integer as if they were boolean attributes of an object. This is useful for parsing bit-fields in headers.

- **Usage**: A class inherits from `FlagAccessMixin` and defines a `_FLAGS` dictionary mapping attribute names to bit positions.
- **Mechanism**: It implements `__getattr__` to calculate the boolean value of the requested flag based on the instance's integer value.

Sources: [refinery/lib/structures.py:1034-1055]()

## Binary Primitive Utilities

Beyond the reader classes, the framework provides standalone utilities for bulk data packing and unpacking in `refinery.lib.chunks`.

- **`unpack(data, blocksize, bigendian, ...)`**: Efficiently converts a byte buffer into an iterable of integers of a specific size using `array.array` for performance when possible [refinery/lib/chunks.py:16-51]().
- **`pack(data, blocksize, bigendian)`**: Converts an iterable of integers back into a bytearray [refinery/lib/chunks.py:53-76]().

Sources: [refinery/lib/chunks.py:1-77]()

---

# Page: Pattern System

# Pattern System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/patterns/__init__.py](refinery/lib/patterns/__init__.py)
- [refinery/units/pattern/__init__.py](refinery/units/pattern/__init__.py)
- [refinery/units/pattern/carve.py](refinery/units/pattern/carve.py)
- [refinery/units/pattern/carve_json.py](refinery/units/pattern/carve_json.py)
- [refinery/units/pattern/carve_lnk.py](refinery/units/pattern/carve_lnk.py)
- [refinery/units/pattern/carve_rtf.py](refinery/units/pattern/carve_rtf.py)
- [refinery/units/pattern/carve_xml.py](refinery/units/pattern/carve_xml.py)
- [refinery/units/pattern/defang.py](refinery/units/pattern/defang.py)
- [refinery/units/pattern/dnsdomain.py](refinery/units/pattern/dnsdomain.py)
- [refinery/units/pattern/resplit.py](refinery/units/pattern/resplit.py)
- [refinery/units/pattern/resub.py](refinery/units/pattern/resub.py)
- [refinery/units/pattern/rex.py](refinery/units/pattern/rex.py)
- [refinery/units/pattern/xtp.py](refinery/units/pattern/xtp.py)
- [test/units/meta/test_put.py](test/units/meta/test_put.py)
- [test/units/pattern/test_carve.py](test/units/pattern/test_carve.py)
- [test/units/pattern/test_carve_json.py](test/units/pattern/test_carve_json.py)
- [test/units/pattern/test_carve_lnk.py](test/units/pattern/test_carve_lnk.py)
- [test/units/pattern/test_carve_xml.py](test/units/pattern/test_carve_xml.py)
- [test/units/pattern/test_defang.py](test/units/pattern/test_defang.py)
- [test/units/pattern/test_resplit.py](test/units/pattern/test_resplit.py)
- [test/units/pattern/test_rex.py](test/units/pattern/test_rex.py)
- [test/units/pattern/test_xtp.py](test/units/pattern/test_xtp.py)

</details>



The Pattern System provides a comprehensive infrastructure for pattern matching, extraction, and manipulation within Binary Refinery. It consists of a library of regular expression patterns for various data formats and indicators of compromise (IOCs), along with specialized units for pattern-based data extraction and processing.

## Core Pattern Infrastructure

The pattern system is built around the `pattern` class and a collection of pattern enumerations that define regular expressions for various data types and indicators.

### Pattern Class Architecture

The `pattern` class wraps regex pattern objects and provides automatic handling of both string and binary data. It compiles patterns for both contexts and dispatches method calls based on argument types.

```mermaid
classDiagram
    class PatternMethods {
        <<interface>>
        +split()
        +fullmatch()
        +search()
        +sub()
        +finditer()
    }
    class pattern {
        +str_pattern: str
        +bin_pattern: bytes
        +bin: re.Pattern
        +str: re.Pattern
        +__init__(pattern, flags)
    }
    class alphabet {
        +__init__(repeat, prefix, suffix, lower, upper)
    }
    class tokenize {
        +__init__(token, sep, bound, unique_sep)
    }
    class _PatternEnum {
        +get(name, default)
    }
    
    PatternMethods <|-- pattern
    pattern <|-- alphabet
    pattern <|-- tokenize
    _PatternEnum <|-- indicators
    _PatternEnum <|-- formats
```
Sources: [refinery/lib/patterns/__init__.py:93-149](), [refinery/lib/patterns/__init__.py:150-201](), [refinery/lib/patterns/__init__.py:202-222](), [refinery/lib/patterns/__init__.py:223-233]()

### Pattern Categories

The system organizes patterns into several enumerations:

| Category | Purpose | Examples |
|----------|---------|----------|
| `formats` | Data encoding and structure patterns | `b64`, `hex`, `ps1str`, `hexdump` |
| `indicators` | IOC and network indicator patterns | `domain`, `ipv4`, `email`, `url`, `guid` |
| `defanged` | Defanged indicator patterns | `host`, `url` |

Sources: [refinery/lib/patterns/__init__.py:345-525](), [refinery/units/pattern/carve.py:10-10]()

## Pattern Extraction Framework

The pattern extraction system provides a unified interface for extracting structured data from binary inputs.

### PatternExtractorBase Pipeline

The `PatternExtractorBase` class provides the core logic for finding matches, handling encodings (ASCII/UTF-16), and filtering results.

```mermaid
graph TD
    subgraph "PatternExtractorBase::process()"
        START["Input Data"] --> MATCHES["matches()"]
        MATCHES --> PRE["_prefilter()"]
        PRE --> MFILT["matchfilter()"]
        MFILT --> POST["_postfilter()"]
        POST --> END["Yield Results"]
    end

    subgraph "Data Handling"
        MATCHES -- "ascii=True" --> ASC["Standard Regex"]
        MATCHES -- "utf16=True" --> U16["Interlaced Null Search"]
    end

    subgraph "Filtering Logic"
        PRE -- "Deduplication" --> BLAKE["blake2b Hash Check"]
        PRE -- "Bounds" --> BND["_getbounds()"]
        POST -- "Ranking" --> SRT["Sort by Length"]
    end
```
Sources: [refinery/units/pattern/__init__.py:79-115](), [refinery/units/pattern/__init__.py:117-139](), [refinery/units/pattern/__init__.py:148-167](), [refinery/units/pattern/__init__.py:169-188]()

### IOC Extraction (`xtp`)

The `xtp` unit extracts IOC patterns and technical artifacts. It uses `LetterWeight` heuristics to reduce false positives.

| Filter Level | Logic |
|--------------|-------|
| **Level 1** | Basic whitelist (`_LEGITIMATE_HOSTS`) and TLD validation. |
| **Level 2** | `LetterWeights.IOC` analysis (frequency of punctuation vs alphanumeric). |
| **Level 3+** | Aggressive filtering including bracketing checks and entropy-like weighting. |

Sources: [refinery/units/pattern/xtp.py:19-54](), [refinery/units/pattern/xtp.py:57-101](), [refinery/units/pattern/xtp.py:105-181]()

### Format Carving (`carve`)

The `carve` unit extracts and optionally decodes data in specific formats. It maps `formats` enum values to specific refinery units for decoding.

```mermaid
graph LR
    subgraph "carve::process"
        IN["Input"] --> P["pattern_with_size_limits"]
        P --> M["matches_filtered"]
        M --> DEC{decode?}
        DEC -- "Yes" --> UNIT["Refinery Decoder Unit"]
        DEC -- "No" --> OUT["Raw Match"]
        UNIT --> OUT
    end

    subgraph "Decoder Mapping"
        F1["formats.hex"] --> U1["refinery.hex"]
        F2["formats.b64"] --> U2["refinery.b64"]
        F3["formats.hexdump"] --> U3["refinery.hexload"]
    end
```
Sources: [refinery/units/pattern/carve.py:13-47](), [refinery/units/pattern/carve.py:48-109](), [refinery/units/pattern/carve.py:111-125]()

## Specialized Pattern Operations

### Regular Expression Extraction (`rex`)

The `rex` unit applies a regular expression and can apply multibin suffix transformations to each match. It uses `RefinedMatch` to handle group indices when internal refinery patterns are embedded in the user's regex.

Sources: [refinery/units/pattern/rex.py:11-54](), [refinery/units/pattern/__init__.py:24-78]()

### Defanging and Refanging

The `defang` unit provides reversible indicator obfuscation.

*   **Defang**: Replaces dots with `[.]` (based on TLD database) and escapes protocols (e.g., `http` to `hxxp`).
*   **Refang**: Uses `defang.reverse()` to restore indicators by replacing `[.]` and `[:]//` with their original forms.

Sources: [refinery/units/pattern/defang.py:13-48](), [refinery/units/pattern/defang.py:53-61](), [refinery/units/pattern/defang.py:64-121]()

### JSON Carver

The `carve_json` unit uses a specialized `JSONCarver` class to identify balanced brackets and braces in binary data, attempting to validate them with `json.loads`.

Sources: [refinery/units/pattern/carve_json.py:18-54](), [refinery/units/pattern/carve_json.py:56-94](), [refinery/units/pattern/carve_json.py:96-110]()

## Advanced Matching Features

| Feature | Description |
|---------|-------------|
| **UTF-16 Search** | `PatternExtractorBase.matches` can search for patterns where a zero byte exists between every character, allowing detection of UTF-16 strings in binary blobs. |
| **RefinedMatch** | Wraps `re.Match` to hide internal groups used by library patterns (e.g., `__sep__` in `tokenize`), providing a clean group index to the user. |
| **TLD Database** | A comprehensive list of Top-Level Domains used by `defang` and `xtp` to distinguish between file extensions and domain names. |

Sources: [refinery/units/pattern/__init__.py:127-138](), [refinery/units/pattern/__init__.py:24-31](), [refinery/lib/patterns/tlds.py:1-21]()

---

# Page: Processing Units

# Processing Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/argformats.py](refinery/lib/argformats.py)
- [refinery/lib/tools.py](refinery/lib/tools.py)
- [refinery/lib/xml.py](refinery/lib/xml.py)
- [refinery/units/__init__.py](refinery/units/__init__.py)
- [refinery/units/encoding/wshenc.py](refinery/units/encoding/wshenc.py)
- [refinery/units/formats/__init__.py](refinery/units/formats/__init__.py)
- [refinery/units/formats/html.py](refinery/units/formats/html.py)
- [refinery/units/formats/xml.py](refinery/units/formats/xml.py)
- [refinery/units/sinks/ppxml.py](refinery/units/sinks/ppxml.py)
- [test/lib/test_argformats.py](test/lib/test_argformats.py)
- [test/lib/test_json.py](test/lib/test_json.py)
- [test/units/encoding/test_wshenc.py](test/units/encoding/test_wshenc.py)
- [test/units/formats/test_html.py](test/units/formats/test_html.py)
- [test/units/formats/test_xml.py](test/units/formats/test_xml.py)
- [test/units/sinks/test_ppxml.py](test/units/sinks/test_ppxml.py)
- [test/units/test_misc.py](test/units/test_misc.py)

</details>



Processing units are the core computational components of Binary Refinery that transform, analyze, and extract data from binary inputs. Each unit implements a specific operation and can be chained together to create complex data processing pipelines. Binary Refinery provides over 200 processing units organized into functional categories, from basic format processing to advanced cryptographic operations.

This page provides an overview of the unit system architecture and categorizes all processing units by functionality. For detailed information about the core unit infrastructure, see [Unit System and Pipeline](#2.1). For data handling concepts, see [Data Model and Metadata](#2.2).

## Unit Discovery and Loading

Binary Refinery uses a dynamic unit discovery system that automatically identifies and loads processing units from the codebase. The system maintains a cached registry of all available units for efficient access.

### Unit Loading Architecture

```mermaid
graph TD
    subgraph "Discovery System"
        EntryPoints["Entry Points<br/>console_scripts in setup.py"]
        UnitLoader["__unit_loader__<br/>Dynamic unit discovery"]
        Cache["units.pkl<br/>Cached unit registry"]
    end
    
    subgraph "Unit Registry"
        Names["Unit Names<br/>Normalized identifiers"]
        Modules["Module Paths<br/>refinery.units.*"]
        Classes["Unit Classes<br/>Cached instances"]
    end
    
    subgraph "Runtime Access"
        CLI["Command Line<br/>Individual unit commands"]
        Import["Python Import<br/>refinery.load(name)"]
        Pipeline["Pipeline Assembly<br/>String to unit chain"]
    end
    
    EntryPoints --> UnitLoader
    UnitLoader --> Cache
    Cache --> Names
    Names --> Modules
    Modules --> Classes
    
    Classes --> CLI
    Classes --> Import
    Classes --> Pipeline
```

Sources: [refinery/units/__init__.py:1-15](), [refinery/lib/loader.py:7-10]()

### Unit Base Architecture

The following diagram bridges the natural language concept of a "Unit" to the specific code entities that define its behavior.

```mermaid
classDiagram
    class Unit {
        <<refinery.units.Unit>>
        +process(data: bytearray) bytearray
        +reverse(data: bytearray) bytearray
        +run() void
        +args: Namespace
        +codec: str
    }
    
    class PathExtractorUnit {
        <<refinery.units.formats.PathExtractorUnit>>
        +unpack(data: bytes) UnpackResult[]
        +_get_path_separator() str
        +CustomPathSeparator: str
    }
    
    class XMLToPathExtractorUnit {
        <<refinery.units.formats.XMLToPathExtractorUnit>>
    }

    class ArithmeticUnit {
        <<refinery.units.blockwise.ArithmeticUnit>>
    }
    
    Unit <|-- PathExtractorUnit
    PathExtractorUnit <|-- XMLToPathExtractorUnit
    Unit <|-- ArithmeticUnit
```

Sources: [refinery/units/__init__.py:10-15](), [refinery/units/formats/__init__.py:89-132](), [refinery/lib/argformats.py:72-73]()

## Unit Categories Overview

Binary Refinery's processing units are organized into major categories. The following sections provide high-level summaries and links to dedicated child pages.

### 3.1 Format Processing
Units for processing structured file formats and extracting data. This category includes the `PathExtractorUnit` framework for navigating hierarchical structures.
*   **Structured Data:** `xtxml`, `xthtml`, `xtjson`.
*   **PE Analysis:** `pemeta`, `perc`, `vsect`.
*   **Email/Docs:** `xtmail`, `xtpdf`, `xtdoc`.

For details, see [Format Processing](#3.1).
Sources: [refinery/units/formats/__init__.py:89-120](), [refinery/units/formats/xml.py:11-14](), [refinery/units/formats/html.py:146-152]()

### 3.2 Archive Extraction
Generic and specialized archive extraction units. The `ArchiveUnit` base class handles various formats including ZIP, 7z, TAR, and specialized installers like Inno Setup and NSIS.
*   **Common:** `xtzip`, `xt7z`, `xttar`.
*   **Installers:** `xtinno`, `xtnsis`, `xtiss`.

For details, see [Archive Extraction](#3.2).

### 3.3 Compression and Decompression
Units for handling various compression algorithms. The `decompress` unit provides auto-detection capabilities, while specific units like `zl` (zlib) or `lz4` target individual algorithms.
*   **Algorithms:** `zl`, `lz4`, `lzo`, `zstd`, `brotli`.

For details, see [Compression and Decompression](#3.3).

### 3.4 Cryptographic Operations
A framework for ciphers and cryptographic primitives. Includes block ciphers, stream ciphers, RSA, and key derivation functions (KDFs).
*   **Ciphers:** `aes`, `rc4`, `salsa`, `chacha`, `tea`.
*   **KDF/Hash:** `pbkdf2`, `hkdf`, `sha256`, `md5`.

For details, see [Cryptographic Operations](#3.4).

### 3.5 Pattern Operations
Units for pattern-based data manipulation. This includes regex extraction (`rex`), IOC extraction with heuristics (`xtp`), and data carving (`carve`).
*   **Extraction:** `rex`, `xtp`, `carve`, `subfiles`.
*   **Manipulation:** `resub`, `resplit`, `defang`.

For details, see [Pattern Operations](#3.5).
Sources: [refinery/lib/argformats.py:73-74]()

### 3.6 Block-wise Operations
The `ArithmeticUnit` and `blockwise` framework allow performing operations on data blocks (e.g., XORing every 4-byte block with a key).
*   **Operations:** `xor`, `add`, `sub`, `alu`, `rol`, `ror`.
*   **Transformation:** `bitsnip`, `bitrev`, `byteswap`.

For details, see [Block-wise Operations](#3.6).
Sources: [refinery/lib/argformats.py:72-73]()

### 3.7 Conditional Processing
Units for filtering data based on conditions. The `iff` family allows for complex branching and metadata-based logic within pipelines.
*   **Filters:** `iff`, `iffx`, `iffp`, `ifrex`.
*   **Metadata:** `put`, `pop`, `mvg`, `eat`.

For details, see [Conditional Processing](#3.7).

### 3.8 Data Visualization and Output
Sinks for data preview and output. The `peek` unit is the primary multi-modal previewer, while `dump` handles file output.
*   **Viewing:** `peek`, `hexview`, `hexdmp`, `iemap`.
*   **Formatting:** `ppxml`, `ppjson`, `asm`.

For details, see [Data Visualization and Output](#3.8).
Sources: [refinery/units/sinks/ppxml.py:11-14]()

### 3.9 Encoding and String Operations
Handling of common encodings like Base64 and string manipulation tasks.
*   **Encodings:** `base64`, `hex`, `url`, `wshenc`.
*   **Strings:** `snip`, `rep`, `trim`, `bruteforce`.

For details, see [Encoding and String Operations](#3.9).
Sources: [refinery/units/encoding/wshenc.py:11-14]()

### 3.10 Obfuscation Deobfuscation
Specialized units for deobfuscating scripts, particularly PowerShell and VBA.
*   **Targets:** `deob-ps1`, `deob-vba`.

For details, see [Obfuscation Deobfuscation](#3.10).

## Unit Integration Patterns

### Multibin Expression Processing
Units integrate with the `DelayedArgument` system to support complex argument expressions. This allows arguments to be dynamically evaluated based on input data or metadata.

```mermaid
graph TD
    subgraph "DelayedArgument Hierarchy"
        DA["DelayedArgument"]
        DBA["DelayedBinaryArgument"]
        DNA["DelayedNumSeqArgument"]
        DRA["DelayedRegexpArgument"]
    end
    
    subgraph "Handlers"
        H_S["s: (String)"]
        H_H["h: (Hex)"]
        H_U["u: (UTF16)"]
        H_FILE["Path: (Read File)"]
        H_UNIT["Unit: (e.g. b64:)"]
    end

    DA <|-- DBA
    DA <|-- DNA
    DA <|-- DRA
    
    DBA --> H_S
    DBA --> H_H
    DBA --> H_FILE
    DBA --> H_UNIT
```

Sources: [refinery/lib/argformats.py:2-23](), [refinery/lib/argformats.py:68-76]()

### Reversible Operations
A core feature of the `Unit` class is the ability to implement a `reverse` method. This allows a unit to perform the inverse of its `process` method when the `-R` flag is used.

```python
class hex(Unit):
    def process(self, data): return bytes.fromhex(data.decode('ascii'))
    def reverse(self, data): return data.hex().encode(self.codec)
```

Sources: [refinery/units/__init__.py:10-12]()

### Path Extraction Framework
The `PathExtractorUnit` uses `PathPattern` to filter items extracted from hierarchical formats.

```mermaid
flowchart LR
    DATA["Input Data"] --> UNPACK["Unit.unpack()"]
    UNPACK --> RESULTS["UnpackResult List"]
    RESULTS --> FILTER["PathPattern.check()"]
    FILTER --> OUTPUT["Matching Chunks"]
    
    subgraph "UnpackResult"
        UR_P["Path String"]
        UR_D["Data/Callable"]
        UR_M["Metadata Dict"]
    end
```

Sources: [refinery/units/formats/__init__.py:32-45](), [refinery/units/formats/__init__.py:52-84](), [refinery/units/formats/__init__.py:89-120]()

---

# Page: Format Processing

# Format Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/dt.py](refinery/lib/dt.py)
- [refinery/lib/xml.py](refinery/lib/xml.py)
- [refinery/units/encoding/wshenc.py](refinery/units/encoding/wshenc.py)
- [refinery/units/formats/__init__.py](refinery/units/formats/__init__.py)
- [refinery/units/formats/archive/xt.py](refinery/units/formats/archive/xt.py)
- [refinery/units/formats/archive/xtasar.py](refinery/units/formats/archive/xtasar.py)
- [refinery/units/formats/csv.py](refinery/units/formats/csv.py)
- [refinery/units/formats/html.py](refinery/units/formats/html.py)
- [refinery/units/formats/json.py](refinery/units/formats/json.py)
- [refinery/units/formats/msi.py](refinery/units/formats/msi.py)
- [refinery/units/formats/office/xtmdb.py](refinery/units/formats/office/xtmdb.py)
- [refinery/units/formats/xml.py](refinery/units/formats/xml.py)
- [refinery/units/misc/datefix.py](refinery/units/misc/datefix.py)
- [refinery/units/sinks/ppxml.py](refinery/units/sinks/ppxml.py)
- [test/lib/test_json.py](test/lib/test_json.py)
- [test/lib/test_patterns.py](test/lib/test_patterns.py)
- [test/units/encoding/test_wshenc.py](test/units/encoding/test_wshenc.py)
- [test/units/formats/office/test_xtmdb.py](test/units/formats/office/test_xtmdb.py)
- [test/units/formats/test_csv.py](test/units/formats/test_csv.py)
- [test/units/formats/test_html.py](test/units/formats/test_html.py)
- [test/units/formats/test_xml.py](test/units/formats/test_xml.py)
- [test/units/misc/test_datefix.py](test/units/misc/test_datefix.py)
- [test/units/sinks/test_ppxml.py](test/units/sinks/test_ppxml.py)

</details>



## Purpose and Scope

This document covers Binary Refinery's format processing system, which provides a unified framework for extracting data from structured file formats. The system centers around the `PathExtractorUnit` framework that treats files as hierarchical data structures and extracts content using path-based patterns. This includes XML, HTML, JSON, and other document formats that can be represented as trees.

For detailed coverage of XML, HTML and structured data extraction, see [Structured Data Extraction](#3.1.1). For executable file analysis (PE, ELF, etc.), see [PE File Analysis](#3.1.2). For email and PDF document processing, see [Email and Document Processing](#3.1.3). For archive extraction capabilities, see [Archive Extraction](#3.2).

## Core Framework Architecture

The format processing system is built around a hierarchical extraction model where data is organized into tree-like structures with addressable paths. The core framework provides base classes and utilities that concrete format processors inherit from.

### PathExtractorUnit Class Hierarchy

```mermaid
classDiagram
    class Unit {
        +process(data: Chunk)
        +args: Namespace
        +codec: str
    }
    
    class PathExtractorUnit {
        +unpack(data: ByteString) Iterable~UnpackResult~
        +_patterns: List~PathPattern~
        +_get_path_separator() str
        +CustomPathSeparator: str
    }
    
    class XMLToPathExtractorUnit {
        +_make_path_builder(meta, root) Callable
        +_normalize_key(attribute: str) str
        +_normalize_val(attr: str) str
    }
    
    class xtxml {
        +unpack(data) Generator~UnpackResult~
        +handles(data) bool
    }
    
    class xthtml {
        +unpack(data) Generator~UnpackResult~
        +handles(data) bool
    }
    
    Unit <|-- PathExtractorUnit
    PathExtractorUnit <|-- XMLToPathExtractorUnit
    XMLToPathExtractorUnit <|-- xtxml
    XMLToPathExtractorUnit <|-- xthtml
    
    class UnpackResult {
        +path: str
        +data: Union~buf, Callable~
        +meta: Dict
        +get_data() buf
    }
    
    class PathPattern {
        +query: str
        +regex: bool
        +fuzzy: int
        +check(path: str, fuzzy: int) bool
        +reach(path: str) bool
    }
    
    PathExtractorUnit --> UnpackResult
    PathExtractorUnit --> PathPattern
```

Sources: [refinery/units/formats/__init__.py:89-170](), [refinery/units/formats/xml.py:11-41](), [refinery/units/formats/html.py:146-180]()

### PathExtractorUnit.process() Method Flow

The `PathExtractorUnit` provides a common interface for units that "unpack" a single input into multiple outputs based on internal structure.

```mermaid
flowchart TD
    RawData["Raw Binary Data"]
    UnpackCall["self.unpack(data)<br/>format-specific extraction"]
    PatternSetup["self._patterns<br/>PathPattern objects"]
    ResultList["Iterable[UnpackResult]<br/>from unpack()"]
    PathNorm["pathspec() function<br/>path normalization"]
    DedupeLogic["Deduplication logic<br/>Adler32 checksums"]
    PatternLoop["Pattern matching loop<br/>fuzzy search support"]
    ChunkOutput["self.labelled() chunks<br/>with metadata"]
    
    RawData --> UnpackCall
    UnpackCall --> PatternSetup
    UnpackCall --> ResultList
    ResultList --> PathNorm
    PathNorm --> DedupeLogic
    DedupeLogic --> PatternLoop
    PatternLoop --> ChunkOutput
    
    subgraph "PathExtractorUnit Internals"
        MetaVars["metavars(data)<br/>metadata extraction"]
        UnpackRes["UnpackResult class<br/>lazy data evaluation"]
    end
    
    RawData -.-> MetaVars
    ResultList -.-> UnpackRes
```

Sources: [refinery/units/formats/__init__.py:24-29](), [refinery/units/formats/__init__.py:89-120](), [refinery/units/formats/json.py:13-46]()

## Path Extraction System

The path extraction system provides pattern-based filtering of hierarchical data using wildcard or regex patterns. Each extracted item receives a path that describes its location within the source structure.

### PathPattern Class

The `PathPattern` class handles pattern matching against hierarchical paths with support for fuzzy matching and wildcard expansion [refinery/units/formats/__init__.py:52-87]().

The pattern matching system supports fuzzy levels controlled by the `fuzzy` parameter:

| Fuzzy Level | Behavior | Matcher Used |
|-------------|----------|--------------|
| 0 | Exact pattern match | `p1.fullmatch` |
| 1 | Leading wildcard added | `p2.fullmatch` |
| 2 | Full wildcard search | `p1.search` |

Sources: [refinery/units/formats/__init__.py:61-66](), [refinery/units/formats/__init__.py:81-83]()

### UnpackResult Data Structure

The `UnpackResult` class represents extracted data items with lazy evaluation support for memory efficiency. If the `data` attribute is a callable, it is only executed when `get_data()` is called [refinery/units/formats/__init__.py:32-42]().

## Structured Data Handling

### JSON and CSV Processing
Refinery provides specialized units for web-centric data formats:
- `xtjson`: Recursively crawls JSON objects and arrays, yielding paths like `root.key.0.subkey` [refinery/units/formats/json.py:13-46]().
- `xjl`: Splits JSON lists into individual chunks [refinery/units/formats/json.py:122-140]().
- `csv`: Converts CSV rows into JSON objects for further processing [refinery/units/formats/csv.py:62-102]().

### XML and HTML Infrastructure
The framework uses a custom `ForgivingXMLParser` to handle malformed XML often found in malware or obfuscated documents [refinery/lib/xml.py:40-78]().

```mermaid
flowchart LR
    XMLData["XML/HTML Data"]
    Parser["ForgivingXMLParser / HTMLTreeParser"]
    NodeTree["XMLNode / HTMLNode Tree"]
    Extraction["xtxml / xthtml"]
    Output["Output Chunks"]
    
    XMLData --> Parser
    Parser --> NodeTree
    NodeTree --> Extraction
    Extraction --> Output
```

- `xtxml`: Extracts nodes from XML documents, providing the subtree as a formatted string if the node has children [refinery/units/formats/xml.py:11-41]().
- `xthtml`: Specifically designed for DOM navigation, useful for extracting `<script>` tags or specific `<div>` content [refinery/units/formats/html.py:146-180]().

Sources: [refinery/lib/xml.py:25-37](), [refinery/units/formats/html.py:39-63](), [refinery/units/formats/json.py:13-17]()

## Specialized Formats

### MSI Analysis
The `xtmsi` unit extracts files and metadata from Microsoft Installer archives. It synthesizes a `MsiTables.json` file containing parsed table information and extracts binary streams and custom actions into virtual folders [refinery/units/formats/msi.py:138-146]().

### Automatic Extraction (xt)
The `xt` unit acts as a universal dispatcher. It iterates through a prioritized list of format handlers (archives, installers, documents, structured data) and uses the first one that "accepts" the data via its `handles()` method [refinery/units/formats/archive/xt.py:7-23]().

Sources: [refinery/units/formats/archive/xt.py:31-73](), [refinery/units/formats/msi.py:191-215]()

## Metadata Normalization

Format processing often involves converting varied timestamp formats into a unified representation. The `datefix` unit parses numeric timestamps (Unix/DOS) and string-based dates (ISO, RFC 822, etc.) into a standardized format [refinery/units/misc/datefix.py:48-72]().

Sources: [refinery/units/misc/datefix.py:99-145]()

---

# Page: Structured Data Extraction

# Structured Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/dt.py](refinery/lib/dt.py)
- [refinery/lib/json.py](refinery/lib/json.py)
- [refinery/lib/lnk/__init__.py](refinery/lib/lnk/__init__.py)
- [refinery/lib/lnk/flags.py](refinery/lib/lnk/flags.py)
- [refinery/lib/lnk/idlist.py](refinery/lib/lnk/idlist.py)
- [refinery/lib/lnk/linkinfo.py](refinery/lib/lnk/linkinfo.py)
- [refinery/lib/xml.py](refinery/lib/xml.py)
- [refinery/units/encoding/wshenc.py](refinery/units/encoding/wshenc.py)
- [refinery/units/formats/__init__.py](refinery/units/formats/__init__.py)
- [refinery/units/formats/archive/xt.py](refinery/units/formats/archive/xt.py)
- [refinery/units/formats/archive/xtasar.py](refinery/units/formats/archive/xtasar.py)
- [refinery/units/formats/archive/xtsql.py](refinery/units/formats/archive/xtsql.py)
- [refinery/units/formats/csv.py](refinery/units/formats/csv.py)
- [refinery/units/formats/html.py](refinery/units/formats/html.py)
- [refinery/units/formats/json.py](refinery/units/formats/json.py)
- [refinery/units/formats/lnk.py](refinery/units/formats/lnk.py)
- [refinery/units/formats/msi.py](refinery/units/formats/msi.py)
- [refinery/units/formats/office/xtmdb.py](refinery/units/formats/office/xtmdb.py)
- [refinery/units/formats/xml.py](refinery/units/formats/xml.py)
- [refinery/units/misc/datefix.py](refinery/units/misc/datefix.py)
- [refinery/units/sinks/ppxml.py](refinery/units/sinks/ppxml.py)
- [test/lib/test_json.py](test/lib/test_json.py)
- [test/lib/test_patterns.py](test/lib/test_patterns.py)
- [test/units/encoding/test_wshenc.py](test/units/encoding/test_wshenc.py)
- [test/units/formats/office/test_xtmdb.py](test/units/formats/office/test_xtmdb.py)
- [test/units/formats/test_csv.py](test/units/formats/test_csv.py)
- [test/units/formats/test_html.py](test/units/formats/test_html.py)
- [test/units/formats/test_lnk.py](test/units/formats/test_lnk.py)
- [test/units/formats/test_xml.py](test/units/formats/test_xml.py)
- [test/units/misc/test_datefix.py](test/units/misc/test_datefix.py)
- [test/units/sinks/test_ppxml.py](test/units/sinks/test_ppxml.py)

</details>



## Purpose and Scope

This page documents the structured data extraction capabilities of the refinery framework, focusing on the processing of hierarchical and tabular formats such as XML, HTML, JSON, and CSV. The system provides a unified path-based extraction interface through the `PathExtractorUnit` class, allowing users to navigate and extract specific elements from structured documents using wildcard patterns or regular expressions.

For binary format processing such as PE files, see [PE File Analysis](3.1.2). For email and document processing, see [Email and Document Processing](3.1.3).

## Core Architecture

The structured data extraction system is built around a hierarchy of abstract base classes that provide a common interface for extracting data from hierarchical structures.

### PathExtractorUnit Framework

The `PathExtractorUnit` serves as the foundation for all structured data extractors. It implements a common processing pipeline that parses input data, applies path filtering, and manages metadata.

```mermaid
classDiagram
    class PathExtractorUnit {
        <<abstract>>
        +unpack(data: ByteString) Iterable[UnpackResult]*
        +process(data: ByteString) ByteString
        +_patterns PathPattern[]
        +_get_path_separator() str
        +CustomPathSeparator str
    }
    
    class XMLToPathExtractorUnit {
        <<abstract>>
        +_make_path_builder(meta, root) Callable
        +_normalize_key(attribute: str) str
        +_normalize_val(attr: str) str
    }
    
    class xtxml {
        +unpack(data) Iterable[UnpackResult]
        +handles(data) bool
    }
    
    class xthtml {
        +unpack(data) Iterable[UnpackResult]
        +handles(data) bool
    }
    
    class UnpackResult {
        +path: str
        +data: Union[ByteString, Callable]
        +meta: dict
        +get_data() ByteString
    }
    
    class PathPattern {
        +query: str
        +regex: bool
        +fuzzy: int
        +matchers: list
        +check(path: str, fuzzy: int) bool
        +reach(path: str) bool
    }
    
    PathExtractorUnit --> UnpackResult : "creates"
    PathExtractorUnit --> PathPattern : "uses"
    XMLToPathExtractorUnit --|> PathExtractorUnit
    xtxml --|> XMLToPathExtractorUnit
    xthtml --|> XMLToPathExtractorUnit
```

Sources: [refinery/units/formats/__init__.py:89-132](), [refinery/units/formats/__init__.py:32-45](), [refinery/units/formats/__init__.py:52-87]()

### Path Management and Extraction Logic

The extraction process follows a structured flow from raw input to filtered output chunks. The `unpack` method in child classes generates `UnpackResult` objects which are then processed by the base class.

```mermaid
flowchart TD
    input["Input Data"] --> unpack["unpack() method"]
    unpack --> results["List[UnpackResult]"]
    results --> normalize["Path Normalization"]
    normalize --> dedup["Deduplication by Checksum"]
    dedup --> patterns["Pattern Matching"]
    patterns --> output["Filtered Output Chunks"]
    
    subgraph "Path Processing"
        normalize --> path_join["Join Path Logic"]
        normalize --> path_sep["Path Separator Handling"]
        path_join --> conflict["File System Conflict Resolution"]
    end
```

Sources: [refinery/units/formats/__init__.py:189-310](), [refinery/units/formats/__init__.py:32-45]()

## XML and HTML Processing

### Core XML Infrastructure

The XML processing system uses a custom parsing infrastructure designed to handle malformed or non-standard XML documents gracefully via the `ForgivingXMLParser`.

```mermaid
graph TD
    XMLNode["XMLNode"] --> XMLNodeBase["XMLNodeBase"]
    ForgivingXMLParser["ForgivingXMLParser"] --> XMLParser["et.XMLParser"]
    
    subgraph "XML Data Structures"
        XMLNodeBase --> attributes["attributes: Dict[str, Any]"]
        XMLNodeBase --> children["children: List[XMLNode]"]
        XMLNodeBase --> content["content: str"]
        XMLNodeBase --> parent["_parent: weakref.ReferenceType"]
    end
    
    subgraph "Parsing Pipeline"
        raw_data["Raw XML Data"] --> ForgivingParse["ForgivingParse()"]
        ForgivingParse --> ElementTree["ElementTree"]
        ElementTree --> translate["translate() function"]
        translate --> XMLNode
    end
```

Sources: [refinery/lib/xml.py:25-38](), [refinery/lib/xml.py:40-78](), [refinery/lib/xml.py:79-114](), [refinery/lib/xml.py:219-245]()

The `xtxml` unit implements this by walking the `XMLNode` tree and yielding `UnpackResult` objects for each node, including its attributes as metadata [refinery/units/formats/xml.py:15-41]().

### HTML Processing with HTMLTreeParser

HTML processing utilizes the `HTMLTreeParser`, which extends the standard `HTMLParser` to build a DOM-like tree of `HTMLNode` objects. It handles HTML-specific behaviors like self-closing tags and unclosed elements.

```mermaid
classDiagram
    class HTMLTreeParser {
        +root: HTMLNode
        +tos: HTMLNode
        +_SELF_CLOSING_TAGS: set
        +handle_starttag(tag, attributes)
        +handle_endtag(tag)
        +handle_data(data)
    }
    
    class HTMLNode {
        +indent: str
        +textual: bool
        +root: bool
        +recover(inner: bool) str
    }
    
    HTMLTreeParser --> HTMLNode : "creates"
    HTMLNode --|> XMLNodeBase
```

Sources: [refinery/units/formats/html.py:39-63](), [refinery/units/formats/html.py:15-36]()

The `xthtml` unit provides an `outer` switch to include the HTML tags in the extracted output [refinery/units/formats/html.py:155-165](). It is frequently used to extract `<script>` tags from malicious HTML documents [refinery/units/formats/html.py:148-152]().

## JSON and Tabular Data

### JSON Extraction (xtjson, xj0, xjl)

Refinery provides multiple units for JSON processing, optimized for different extraction scenarios:

| Unit | Purpose | Key Features |
| :--- | :--- | :--- |
| `xtjson` | Path-based extraction | Uses dot-separated paths (e.g., `root.key.0.item`) [refinery/units/formats/json.py:13-18](). |
| `xj0` | Depth-0 extraction | Extracts fields from a JSON dictionary directly into metadata [refinery/units/formats/json.py:53-72](). |
| `xjl` | List extraction | Splits a JSON list into individual chunks; can be reversed to wrap chunks into a list [refinery/units/formats/json.py:122-128](). |

Sources: [refinery/units/formats/json.py:13-46](), [refinery/units/formats/json.py:53-120](), [refinery/units/formats/json.py:122-157]()

### CSV and Tabular Formats

The `csv` unit extracts rows from delimited text files. It supports automatic delimiter detection and can convert rows into JSON objects if headers are present.

Sources: [refinery/units/formats/csv.py:11-82]()

## Path Pattern Matching System

The `PathPattern` class handles the logic for matching extracted paths against user-provided queries. It supports:

1.  **Wildcards**: Standard `*` and `?` patterns via `fnmatch.translate` [refinery/units/formats/__init__.py:61-63]().
2.  **Regular Expressions**: Enabled with the `--regex` switch [refinery/units/formats/__init__.py:55-57]().
3.  **Fuzzy Matching**: Three levels of matching (fullmatch, prefix match, and search) controlled by the `fuzzy` parameter [refinery/units/formats/__init__.py:64-66](), [refinery/units/formats/__init__.py:81-83]().

The `reach` method provides a heuristic to determine if a pattern can potentially match any child of a given path, allowing for performance optimizations during tree traversal [refinery/units/formats/__init__.py:68-79]().

## Specialized Format Extractors

### Microsoft Installer (xtmsi)

The `xtmsi` unit extracts files and metadata from MSI archives. It synthesizes a `MsiTables.json` file containing the parsed database tables and extracts binary streams (e.g., CAB files) and custom actions [refinery/units/formats/msi.py:138-146](). It utilizes `MSIStringData` to resolve string references from the MSI string pool [refinery/units/formats/msi.py:90-108]().

Sources: [refinery/units/formats/msi.py:138-195](), [refinery/units/formats/msi.py:211-215]()

### Windows Shortcuts (lnk)

The `lnk` unit parses Shell Link files, returning metadata such as target paths, timestamps, and link information in JSON format [refinery/units/formats/lnk.py:8-18]().

Sources: [refinery/units/formats/lnk.py:8-46]()

## Supporting Units

-   **`ppxml`**: A sink unit that "pretty-prints" XML data, handling indentation and entity restoration [refinery/units/sinks/ppxml.py:11-22]().
-   **`wshenc`**: Decodes Windows Script Host (WSH) encoded scripts (`.jse`, `.vbe`), often found embedded in HTML [refinery/units/encoding/wshenc.py:8-15]().
-   **`datefix`**: Normalizes various date and timestamp formats into a unified ISO representation [refinery/units/misc/datefix.py:48-72]().

Sources: [refinery/units/sinks/ppxml.py:11-77](), [refinery/units/encoding/wshenc.py:8-55](), [refinery/units/misc/datefix.py:48-146]()

---

# Page: PE File Analysis

# PE File Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/dotnet/deserialize.py](refinery/lib/dotnet/deserialize.py)
- [refinery/lib/dotnet/header.py](refinery/lib/dotnet/header.py)
- [refinery/lib/dotnet/resources.py](refinery/lib/dotnet/resources.py)
- [refinery/lib/dotnet/signatures.py](refinery/lib/dotnet/signatures.py)
- [refinery/lib/zip.py](refinery/lib/zip.py)
- [refinery/units/compression/zstd.py](refinery/units/compression/zstd.py)
- [refinery/units/formats/archive/xtiss.py](refinery/units/formats/archive/xtiss.py)
- [refinery/units/formats/archive/xtnuitka.py](refinery/units/formats/archive/xtnuitka.py)
- [refinery/units/formats/exe/__init__.py](refinery/units/formats/exe/__init__.py)
- [refinery/units/formats/exe/vaddr.py](refinery/units/formats/exe/vaddr.py)
- [refinery/units/formats/exe/vmemref.py](refinery/units/formats/exe/vmemref.py)
- [refinery/units/formats/exe/vsect.py](refinery/units/formats/exe/vsect.py)
- [refinery/units/formats/exe/vsnip.py](refinery/units/formats/exe/vsnip.py)
- [refinery/units/formats/pe/__init__.py](refinery/units/formats/pe/__init__.py)
- [refinery/units/formats/pe/dotnet/__init__.py](refinery/units/formats/pe/dotnet/__init__.py)
- [refinery/units/formats/pe/dotnet/dnarrays.py](refinery/units/formats/pe/dotnet/dnarrays.py)
- [refinery/units/formats/pe/dotnet/dnblob.py](refinery/units/formats/pe/dotnet/dnblob.py)
- [refinery/units/formats/pe/dotnet/dncode.py](refinery/units/formats/pe/dotnet/dncode.py)
- [refinery/units/formats/pe/dotnet/dnds.py](refinery/units/formats/pe/dotnet/dnds.py)
- [refinery/units/formats/pe/dotnet/dnfields.py](refinery/units/formats/pe/dotnet/dnfields.py)
- [refinery/units/formats/pe/dotnet/dnhdr.py](refinery/units/formats/pe/dotnet/dnhdr.py)
- [refinery/units/formats/pe/dotnet/dnmr.py](refinery/units/formats/pe/dotnet/dnmr.py)
- [refinery/units/formats/pe/dotnet/dnrc.py](refinery/units/formats/pe/dotnet/dnrc.py)
- [refinery/units/formats/pe/dotnet/dnsfx.py](refinery/units/formats/pe/dotnet/dnsfx.py)
- [refinery/units/formats/pe/dotnet/dnstr.py](refinery/units/formats/pe/dotnet/dnstr.py)
- [refinery/units/formats/pe/pecdb.py](refinery/units/formats/pe/pecdb.py)
- [refinery/units/formats/pe/pedebloat.py](refinery/units/formats/pe/pedebloat.py)
- [refinery/units/formats/pe/pefix.py](refinery/units/formats/pe/pefix.py)
- [refinery/units/formats/pe/pemeta.py](refinery/units/formats/pe/pemeta.py)
- [refinery/units/formats/pe/peoverlay.py](refinery/units/formats/pe/peoverlay.py)
- [refinery/units/formats/pe/perc.py](refinery/units/formats/pe/perc.py)
- [refinery/units/formats/pe/pestrip.py](refinery/units/formats/pe/pestrip.py)
- [refinery/units/formats/pkcs7.py](refinery/units/formats/pkcs7.py)
- [refinery/units/formats/pkcs7sig.py](refinery/units/formats/pkcs7sig.py)
- [refinery/units/pattern/carve_pe.py](refinery/units/pattern/carve_pe.py)
- [test/lib/test_dotnet.py](test/lib/test_dotnet.py)
- [test/units/formats/archive/test_xtiss.py](test/units/formats/archive/test_xtiss.py)
- [test/units/formats/exe/__init__.py](test/units/formats/exe/__init__.py)
- [test/units/formats/exe/test_vaddr.py](test/units/formats/exe/test_vaddr.py)
- [test/units/formats/exe/test_vsect.py](test/units/formats/exe/test_vsect.py)
- [test/units/formats/exe/test_vsnip.py](test/units/formats/exe/test_vsnip.py)
- [test/units/formats/java/test_jvdasm.py](test/units/formats/java/test_jvdasm.py)
- [test/units/formats/pe/dotnet/test_dnfields.py](test/units/formats/pe/dotnet/test_dnfields.py)
- [test/units/formats/pe/dotnet/test_dnhdr.py](test/units/formats/pe/dotnet/test_dnhdr.py)
- [test/units/formats/pe/dotnet/test_dnmr.py](test/units/formats/pe/dotnet/test_dnmr.py)
- [test/units/formats/pe/dotnet/test_dnrc.py](test/units/formats/pe/dotnet/test_dnrc.py)
- [test/units/formats/pe/dotnet/test_dnsfx.py](test/units/formats/pe/dotnet/test_dnsfx.py)
- [test/units/formats/pe/dotnet/test_dnstr.py](test/units/formats/pe/dotnet/test_dnstr.py)
- [test/units/formats/pe/test_pedebloat.py](test/units/formats/pe/test_pedebloat.py)
- [test/units/formats/pe/test_pefix.py](test/units/formats/pe/test_pefix.py)
- [test/units/formats/pe/test_pemeta.py](test/units/formats/pe/test_pemeta.py)
- [test/units/formats/pe/test_perc.py](test/units/formats/pe/test_perc.py)
- [test/units/formats/test_pkcs7.py](test/units/formats/test_pkcs7.py)
- [test/units/pattern/test_carve_pe.py](test/units/pattern/test_carve_pe.py)

</details>



This section covers the Portable Executable (PE) file analysis capabilities in refinery, focusing on metadata extraction, digital signature verification, .NET assembly analysis, and comprehensive header parsing. The primary entry point is the `pemeta` unit which provides a unified interface for extracting various types of information from PE files.

## Overview and Architecture

The PE analysis system is built around the `pemeta` unit which orchestrates multiple specialized parsers to extract comprehensive metadata from PE files. The system leverages the LIEF library for low-level PE parsing while providing custom implementations for .NET metadata and digital signature analysis.

### Core PE Analysis Architecture

```mermaid
graph TB
    subgraph "PE Analysis Entry Point"
        pemeta["pemeta Unit<br/>refinery.units.formats.pe.pemeta"]
    end
    
    subgraph "Core Parsing Components"
        lief["LIEF Library<br/>refinery.lib.lief"]
        dotnet["DotNetHeader<br/>refinery.lib.dotnet.header"]
        pkcs7["pkcs7 Unit<br/>refinery.units.formats.pkcs7"]
    end
    
    subgraph "Parsing Methods"
        header["parse_header()<br/>PE headers & characteristics"]
        version["parse_version()<br/>VERSION resource"]
        imports["parse_imports()<br/>Import table analysis"]
        exports["parse_exports()<br/>Export table analysis"]
        timestamps["parse_time_stamps()<br/>Various timestamps"]
        dotnetparse["parse_dotnet()<br/>.NET assembly info"]
        debug["parse_debug()<br/>PDB information"]
        signature["parse_signature()<br/>Digital signatures"]
    end
    
    subgraph "Output Processing"
        ppjson["ppjson<br/>JSON formatting"]
        tabular["Tabular output<br/>JSONTableUnit"]
    end
    
    pemeta --> lief
    pemeta --> dotnet
    pemeta --> pkcs7
    
    pemeta --> header
    pemeta --> version
    pemeta --> imports
    pemeta --> exports
    pemeta --> timestamps
    pemeta --> dotnetparse
    pemeta --> debug
    pemeta --> signature
    
    header --> ppjson
    version --> ppjson
    imports --> ppjson
    exports --> ppjson
    timestamps --> ppjson
    dotnetparse --> ppjson
    debug --> ppjson
    signature --> ppjson
    
    ppjson --> tabular
```

Sources: [refinery/units/formats/pe/pemeta.py:153-195](), [refinery/lib/dotnet/header.py:955-1034](), [refinery/units/formats/pkcs7.py:8-15]()

### Data Flow Through pemeta Unit

```mermaid
graph LR
    subgraph "Input Processing"
        pedata["PE File Data"]
        handles["handles()<br/>is_likely_pe"]
    end
    
    subgraph "LIEF Initialization"
        liefload["lief.load_pe_fast()"]
        nologging["NoLoggingProxy"]
    end
    
    subgraph "Conditional Parsing"
        argcheck["Argument Evaluation<br/>Param/Arg system"]
        parsers["Parser Methods"]
    end
    
    subgraph "Specialized Parsers"
        headerparser["parse_header()"]
        versionparser["parse_version()"]
        importparser["parse_imports()"]
        exportparser["parse_exports()"]
        timeparser["parse_time_stamps()"]
        dotnetparser["parse_dotnet()"]
        debugparser["parse_debug()"]
        sigparser["parse_signature()"]
    end
    
    subgraph "Output Generation"
        resultdict["Result Dictionary"]
        jsonoutput["JSON Output"]
    end
    
    pedata --> handles
    handles --> liefload
    liefload --> nologging
    nologging --> argcheck
    argcheck --> parsers
    
    parsers --> headerparser
    parsers --> versionparser
    parsers --> importparser
    parsers --> exportparser
    parsers --> timeparser
    parsers --> dotnetparser
    parsers --> debugparser
    parsers --> sigparser
    
    headerparser --> resultdict
    versionparser --> resultdict
    importparser --> resultdict
    exportparser --> resultdict
    timeparser --> resultdict
    dotnetparser --> resultdict
    debugparser --> resultdict
    sigparser --> resultdict
    
    resultdict --> jsonoutput
```

Sources: [refinery/units/formats/pe/pemeta.py:198-200](), [refinery/units/formats/pe/pemeta.py:600-671]()

## PE Header Analysis

The `parse_header()` method extracts fundamental information about the PE file structure, including machine type, subsystem, and RICH header analysis for build tool identification.

### RICH Header Analysis
The RICH header contains metadata about the tools used to compile and link the PE file. Refinery uses a `rich.json` database to map tool IDs to human-readable names.

*   **`VersionInfo`**: A dataclass storing tool PID, version, and error status [refinery/units/formats/pe/pemeta.py:65-76]().
*   **`ShortPID`**: An Enum providing shortened categories for tools (e.g., `LINKER`, `MASM`, `MSIL`) [refinery/units/formats/pe/pemeta.py:82-99]().
*   **`get_rich_info()`**: Decodes the RICH header entry into tool types and versions [refinery/units/formats/pe/pemeta.py:136-150]().

Sources: [refinery/units/formats/pe/pemeta.py:78-150](), [refinery/units/formats/pe/pemeta.py:687-713]()

## .NET Assembly Analysis

The .NET analysis capability is implemented through the `DotNetHeader` class in `refinery.lib.dotnet.header`. It provides comprehensive parsing of CLR metadata structures.

### .NET Metadata Structure

```mermaid
graph TB
    subgraph "DotNetHeader Initialization"
        pedata["PE Data Input"]
        liefpe["lief.load_pe_fast"]
        clrheader["DataDirectory.CLR_RUNTIME_HEADER"]
    end
    
    subgraph "Metadata Parsing"
        netmeta["NetMetaData<br/>refinery.lib.dotnet.header.NetMetaData"]
        streams["NetMetaDataStreams"]
        tables["NetMetaDataTables"]
        strings["Strings Stream"]
        guid["GUID Stream"]
        blob["Blob Stream"]
    end
    
    subgraph "Table Structures"
        assembly["Assembly Table"]
        module["Module Table"]
        typedef["TypeDef Table"]
        methoddef["MethodDef Table"]
        field["Field Table"]
    end
    
    pedata --> liefpe
    liefpe --> clrheader
    clrheader --> netmeta
    netmeta --> streams
    streams --> tables
    
    tables --> assembly
    tables --> module
    tables --> typedef
    tables --> methoddef
    tables --> field
```

Sources: [refinery/lib/dotnet/header.py:955-1034](), [refinery/lib/dotnet/header.py:223-255](), [refinery/lib/dotnet/header.py:313-331]()

### Field and Resource Extraction
Beyond metadata, refinery provides units for extracting data embedded within .NET structures:
*   **`dnfields`**: Extracts data from constant field variables. It uses heuristics to locate opcode sequences (`ldtoken`, `newarr`) that load static data and guesses the size based on type signatures [refinery/units/formats/pe/dotnet/dnfields.py:23-30]().
*   **`dnrc`**: Extracts .NET managed resources from the resource stream.

Sources: [refinery/units/formats/pe/dotnet/dnfields.py:48-100](), [refinery/lib/dotnet/header.py:225-227]()

## Digital Signature Analysis

Refinery processes PKCS#7 authenticode signatures to extract certificate information and timestamps.

*   **`parse_signature()`**: This method in `pemeta` uses the `pkcs7` unit to decode the digital signature data directory [refinery/units/formats/pe/pemeta.py:214-299]().
*   **`pesig`**: A standalone unit to extract the raw signature bytes from the PE security directory.
*   **`pkcs7`**: Converts the raw ASN.1 encoded signature into a JSON representation, including certificate fingerprints [refinery/units/formats/pkcs7.py:8-15]().

Sources: [refinery/units/formats/pe/pemeta.py:214-225](), [refinery/units/formats/pkcs7.py:12-15]()

## Specialized PE Analysis Units

### PE File Manipulation and Repair
*   **`pestrip`**: Removes the PE overlay [refinery/units/formats/pe/pestrip.py:6-20]().
*   **`pedebloat`**: Removes bloat (large sections of repeated bytes) from PE files, often used by malware to hinder analysis.
*   **`pefix`**: Repairs common PE header corruptions, such as invalid section alignments or sizes.

### Carving and Virtual Memory Analysis
*   **`carve-pe`**: Scans data for the `MZ` signature and attempts to parse the resulting buffer as a PE. It uses `get_pe_size()` to determine the exact end of the file [refinery/units/pattern/carve_pe.py:12-59]().
*   **`vsect`**: Extracts specific PE sections by name or index.
*   **`vaddr`**: Translates between file offsets and virtual addresses.
*   **`vsnip`**: Extracts data based on virtual memory addresses. It uses the `Executable` abstraction to map virtual addresses to physical file offsets [refinery/units/formats/exe/vsnip.py:29-60]().
*   **`vmemref`**: Scans functions for memory references and extracts the referenced data, useful for finding decrypted strings or configuration blocks [refinery/units/formats/exe/vmemref.py:15-23]().

### Resource Extraction
*   **`perc`**: Extracts PE resources (e.g., icons, bitmaps, manifests). It includes "pretty" printing logic to add missing headers back to extracted bitmaps and icons so they can be viewed by standard tools [refinery/units/formats/pe/perc.py:74-84]().

Sources: [refinery/units/formats/pe/__init__.py:16-73](), [refinery/units/pattern/carve_pe.py:35-59](), [refinery/units/formats/exe/vsnip.py:70-75](), [refinery/units/formats/pe/perc.py:156-161]()

---

# Page: Email and Document Processing

# Email and Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/dependencies.py](refinery/lib/dependencies.py)
- [refinery/lib/ole/__init__.py](refinery/lib/ole/__init__.py)
- [refinery/lib/ole/crypto.py](refinery/lib/ole/crypto.py)
- [refinery/lib/ole/decompiler.py](refinery/lib/ole/decompiler.py)
- [refinery/lib/ole/file.py](refinery/lib/ole/file.py)
- [refinery/lib/ole/forms.py](refinery/lib/ole/forms.py)
- [refinery/lib/ole/pcode.py](refinery/lib/ole/pcode.py)
- [refinery/lib/ole/rtf.py](refinery/lib/ole/rtf.py)
- [refinery/lib/ole/vba.py](refinery/lib/ole/vba.py)
- [refinery/lib/outlook.py](refinery/lib/outlook.py)
- [refinery/lib/rtfc.py](refinery/lib/rtfc.py)
- [refinery/lib/thirdparty/xlm/__init__.py](refinery/lib/thirdparty/xlm/__init__.py)
- [refinery/lib/thirdparty/xlm/interpreter.py](refinery/lib/thirdparty/xlm/interpreter.py)
- [refinery/lib/thirdparty/xlm/model.py](refinery/lib/thirdparty/xlm/model.py)
- [refinery/lib/thirdparty/xlm/parser.py](refinery/lib/thirdparty/xlm/parser.py)
- [refinery/lib/thirdparty/xlm/wrappers.py](refinery/lib/thirdparty/xlm/wrappers.py)
- [refinery/units/formats/email.py](refinery/units/formats/email.py)
- [refinery/units/formats/office/doctxt.py](refinery/units/formats/office/doctxt.py)
- [refinery/units/formats/office/rtfc.py](refinery/units/formats/office/rtfc.py)
- [refinery/units/formats/office/vbapc.py](refinery/units/formats/office/vbapc.py)
- [refinery/units/formats/office/xlmdeobf.py](refinery/units/formats/office/xlmdeobf.py)
- [refinery/units/formats/office/xlxtr.py](refinery/units/formats/office/xlxtr.py)
- [refinery/units/formats/office/xtdoc.py](refinery/units/formats/office/xtdoc.py)
- [refinery/units/formats/office/xtrtf.py](refinery/units/formats/office/xtrtf.py)
- [refinery/units/formats/pdf.py](refinery/units/formats/pdf.py)
- [refinery/units/sinks/ppjscript.py](refinery/units/sinks/ppjscript.py)
- [test/lib/test_rtfc.py](test/lib/test_rtfc.py)
- [test/units/formats/office/test_xlmdeobf.py](test/units/formats/office/test_xlmdeobf.py)
- [test/units/formats/office/test_xlxtr.py](test/units/formats/office/test_xlxtr.py)
- [test/units/formats/office/test_xtdoc.py](test/units/formats/office/test_xtdoc.py)
- [test/units/formats/office/test_xtrtf.py](test/units/formats/office/test_xtrtf.py)
- [test/units/formats/test_email.py](test/units/formats/test_email.py)
- [test/units/formats/test_pdf.py](test/units/formats/test_pdf.py)
- [test/units/sinks/test_ppjscript.py](test/units/sinks/test_ppjscript.py)

</details>



This document covers the units responsible for processing email messages and document formats within the refinery framework. This includes extraction from Outlook message files, MIME email documents, PDF files, and Microsoft Office formats (including VBA and XLM macro processing).

## Overview

The email and document processing system provides specialized units for extracting content from common document and communication formats. The system handles both binary document formats (PDF, Outlook MSG, OLE/Compound File) and text-based formats (MIME email) while providing robust extraction of embedded macros, attachments, and metadata.

### Email Processing Architecture

```mermaid
graph TB
    subgraph "xtmail_unit"["xtmail Unit"]
        xtmail_class["xtmail"]
        handles_method["handles()"]
        unpack_method["unpack()"]
    end
    
    subgraph "outlook_processing"["Outlook Processing"]
        MsgFile_lib["refinery.lib.outlook.MsgFile"]
        get_parts_outlook["_get_parts_outlook()"]
        make_message["make_message()"]
    end
    
    subgraph "mime_processing"["MIME Processing"]
        email_parser["email.parser.Parser"]
        chardet_lib["chardet library"]
        get_parts_regular["_get_parts_regular()"]
        mimewords_unit["mimewords unit"]
    end
    
    subgraph "output_generation"["Output Generation"]
        get_headparts["_get_headparts()"]
        headers_txt["headers.txt"]
        headers_json["headers.json"]
        body_files["body files (.txt/.htm/.rtf)"]
        attachments["attachments/"]
    end
    
    xtmail_class --> handles_method
    handles_method --> unpack_method
    unpack_method --> get_parts_outlook
    unpack_method --> get_parts_regular
    
    get_parts_outlook --> MsgFile_lib
    get_parts_outlook --> make_message
    
    get_parts_regular --> email_parser
    get_parts_regular --> chardet_lib
    get_parts_regular --> mimewords_unit
    
    get_parts_outlook --> get_headparts
    get_parts_regular --> get_headparts
    get_headparts --> headers_txt
    get_headparts --> headers_json
    make_message --> body_files
    get_parts_outlook --> attachments
    get_parts_regular --> attachments
```

Sources: [refinery/units/formats/email.py:19-151](), [refinery/lib/outlook.py:1-20]()

## Email Message Processing

The `xtmail` unit provides comprehensive email processing capabilities, supporting both Microsoft Outlook message files (`.msg`) and standard MIME email documents.

### Outlook Message Processing

For Outlook `.msg` files, refinery uses a custom implementation in `refinery.lib.outlook.MsgFile`. It extracts message headers, body parts (HTML, Plain Text, RTF), and attachments recursively.

*   **Body Extraction**: The `make_message` function within `_get_parts_outlook` handles the generation of `.htm`, `.txt`, and `.rtf` body files [refinery/units/formats/email.py:61-68]().
*   **Special Item Support**: It includes specific logic for `CONTACT` (vCard-like), `APPOINTMENT`, and `MEETING` message classes, exporting them as JSON [refinery/units/formats/email.py:101-123]().
*   **Recursive Attachments**: If an attachment is itself a `MsgFile` (embedded message), it is processed recursively [refinery/units/formats/email.py:127-138]().

### MIME Document Processing

Regular MIME documents are processed using Python's built-in `email.parser.Parser`. Refinery adds:
*   **Encoding Detection**: Uses `chardet` to identify the correct codec for the raw message [refinery/units/formats/email.py:151-164]().
*   **Heuristic Decoding**: If a MIME part fails to decode, refinery attempts to carve and decode Base64 payloads manually [refinery/units/formats/email.py:183-196]().

Sources: [refinery/units/formats/email.py:58-145](), [refinery/units/formats/email.py:151-200]()

## Office Document and Macro Analysis

Refinery provides a suite of tools for analyzing Microsoft Office documents, focusing on content extraction and macro deobfuscation.

### VBA P-Code Decompilation

The `vbapc` unit handles "VBA Code Stomping" scenarios where the source code in an Office document is modified to hide the actual functionality executed via compiled p-code.

```mermaid
graph TD
    subgraph "VBA_Pipeline"["VBA Analysis Pipeline"]
        doc_input["Office Document (OLE)"]
        vbapc_unit["vbapc Unit"]
        PCodeDisassembler["PCodeDisassembler"]
        PCodeParser["PCodeParser (Decompiler)"]
        output_vba["Decompiled VBA Source"]
    end

    subgraph "Code_Entities"["Code Entities"]
        PCodeDis_class["refinery.lib.ole.pcode.PCodeDisassembler"]
        VBADecompiler_class["refinery.lib.ole.decompiler.VBADecompiler"]
        VBAStack_class["refinery.lib.ole.decompiler.VBAStack"]
    end

    doc_input --> vbapc_unit
    vbapc_unit --> PCodeDis_class
    PCodeDis_class --> PCodeParser
    PCodeParser --> VBADecompiler_class
    VBADecompiler_class --> VBAStack_class
    VBADecompiler_class --> output_vba
```

Sources: [refinery/units/formats/office/vbapc.py:8-42](), [refinery/lib/ole/pcode.py:1-77](), [refinery/lib/ole/decompiler.py:1-112]()

*   **`vbapc`**: Extracts and decompiles VBA macro p-code. Use `-R` for raw disassembly [refinery/units/formats/office/vbapc.py:8-27]().
*   **`PCodeDisassembler`**: Iterates through OLE streams to find VBA projects and disassemble opcodes [refinery/lib/ole/pcode.py:30-77]().
*   **`VBADecompiler`**: Reconstructs VBA source text by executing opcodes against a `VBAStack` [refinery/lib/ole/decompiler.py:107-156]().

### Excel XLM (V4.0) Macro Deobfuscation

The `xlmdeobf` unit emulates Excel 4.0 macros, which are often used in malicious documents to bypass traditional VBA analysis.

*   **Emulation**: Uses `XLMInterpreter` to step through formulas and resolve obfuscated values [refinery/units/formats/office/xlmdeobf.py:133-147]().
*   **Extraction**: Can also be used in "extract-only" mode (`-x`) to simply dump cell formulas without emulation [refinery/units/formats/office/xlmdeobf.py:120-131]().

Sources: [refinery/units/formats/office/xlmdeobf.py:7-66](), [refinery/units/formats/office/xlmdeobf.py:106-150]()

### Document Text and Stream Extraction

*   **`doctxt`**: Extracts text body from `.doc` (OLE), `.docx` (OOXML), and `.odt` formats. It parses the internal XML structure (e.g., `word/document.xml`) or the OLE `WordDocument` stream [refinery/units/formats/office/doctxt.py:21-54]().
*   **`xtdoc`**: A general-purpose OLE/Zip extractor for Office files. It handles MSI-style name encoding via `convert_msi_name` [refinery/units/formats/office/xtdoc.py:10-47]().
*   **`xlxtr`**: Specialized Excel data extractor supporting `.xls`, `.xlsx`, and `.xlsb`. It abstracts over multiple libraries (`openpyxl`, `xlrd2`, `pyxlsb2`) via the `Workbook` wrapper [refinery/units/formats/office/xlxtr.py:140-180]().

## PDF Document Processing

The `xtpdf` unit extracts objects and embedded content from PDF documents. It primarily utilizes `pikepdf` for tree walking and `pymupdf` (MuPDF) for rendering or password handling.

### PDF Extraction Architecture

```mermaid
graph TB
    subgraph "PDF_Logic"["PDF Logic Space"]
        xtpdf_unit["xtpdf Unit"]
        mu_open["MuPDF Authentication"]
        pike_walk["PikePDF Tree Walk"]
        object_extract["Object Extraction"]
    end

    subgraph "PDF_Entities"["PDF Code Entities"]
        xtpdf_class["refinery.units.formats.pdf.xtpdf"]
        mupdf_lib["refinery.units.formats.pdf.xtpdf._mupdf"]
        pikepdf_lib["refinery.units.formats.pdf.xtpdf._pikepdf"]
        walk_pike_fn["_walk_pike()"]
        UnpackResult_obj["UnpackResult"]
    end

    xtpdf_unit --> xtpdf_class
    xtpdf_class --> mupdf_lib
    xtpdf_class --> pikepdf_lib
    xtpdf_class --> mu_open
    mu_open --> walk_pike_fn
    walk_pike_fn --> object_extract
    object_extract --> UnpackResult_obj
```

Sources: [refinery/units/formats/pdf.py:24-46](), [refinery/units/formats/pdf.py:192-214]()

*   **Object Walking**: The `_walk_pike` method recursively traverses the PDF dictionary and array structures, resolving indirect objects and handling cycles via a `memo` list [refinery/units/formats/pdf.py:132-155]().
*   **Stream Handling**: Extracts raw stream buffers (e.g., FlateDecode streams) and attempts to convert metadata dictionaries to JSON [refinery/units/formats/pdf.py:156-191]().
*   **Encryption**: Supports password-protected PDFs via the `--pwd` argument, using MuPDF for authentication [refinery/units/formats/pdf.py:198-205]().

Sources: [refinery/units/formats/pdf.py:132-214]()

## Summary of Units

| Unit | Description | Key Dependencies |
| :--- | :--- | :--- |
| `xtmail` | Extracts headers, body, and attachments from MSG and MIME. | `refinery.lib.outlook`, `email.parser` |
| `xtpdf` | Extracts objects and embedded files from PDF documents. | `pikepdf`, `pymupdf` |
| `doctxt` | Extracts text content from Word and OpenDocument files. | `defusedxml`, `refinery.lib.ole.file` |
| `xtdoc` | General OLE/Zip extractor for Office documents. | `refinery.lib.ole.file`, `xtzip` |
| `vbapc` | Decompiles VBA p-code (handles code stomping). | `refinery.lib.ole.pcode`, `refinery.lib.ole.decompiler` |
| `xlmdeobf` | Deobfuscates and emulates Excel 4.0 macros. | `refinery.lib.thirdparty.xlm` |
| `xlxtr` | Extracts data from Excel sheets (XLS, XLSX, XLSB). | `openpyxl`, `xlrd2`, `pyxlsb2` |
| `rtfc` | Processes and cleans RTF documents. | `refinery.lib.rtfc` |

Sources: [refinery/units/formats/email.py:19-23](), [refinery/units/formats/pdf.py:24-27](), [refinery/units/formats/office/doctxt.py:21-25](), [refinery/units/formats/office/vbapc.py:8-16](), [refinery/units/formats/office/xlmdeobf.py:7-11]()

---

# Page: Archive Extraction

# Archive Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest.ini](pytest.ini)
- [refinery/lib/asn1/__init__.py](refinery/lib/asn1/__init__.py)
- [refinery/lib/asn1/compiler.py](refinery/lib/asn1/compiler.py)
- [refinery/lib/asn1/defs.py](refinery/lib/asn1/defs.py)
- [refinery/lib/asn1/reader.py](refinery/lib/asn1/reader.py)
- [refinery/lib/asn1/schema.py](refinery/lib/asn1/schema.py)
- [refinery/lib/cab.py](refinery/lib/cab.py)
- [refinery/lib/chm.py](refinery/lib/chm.py)
- [refinery/lib/fast/_pkware_tables.py](refinery/lib/fast/_pkware_tables.py)
- [refinery/lib/fast/pkware.py](refinery/lib/fast/pkware.py)
- [refinery/lib/fast/pkware.pyx](refinery/lib/fast/pkware.pyx)
- [refinery/lib/iso/__init__.py](refinery/lib/iso/__init__.py)
- [refinery/lib/iso/eltorito.py](refinery/lib/iso/eltorito.py)
- [refinery/lib/iso/iso9660.py](refinery/lib/iso/iso9660.py)
- [refinery/lib/iso/udf.py](refinery/lib/iso/udf.py)
- [refinery/lib/lcid.py](refinery/lib/lcid.py)
- [refinery/lib/py.py](refinery/lib/py.py)
- [refinery/lib/seven/deflate.py](refinery/lib/seven/deflate.py)
- [refinery/lib/seven/lzx.py](refinery/lib/seven/lzx.py)
- [refinery/lib/seven/quantum.py](refinery/lib/seven/quantum.py)
- [refinery/lib/structures.py](refinery/lib/structures.py)
- [refinery/lib/thirdparty/pyflate.py](refinery/lib/thirdparty/pyflate.py)
- [refinery/lib/un7z/__init__.py](refinery/lib/un7z/__init__.py)
- [refinery/lib/un7z/bcj2.py](refinery/lib/un7z/bcj2.py)
- [refinery/lib/un7z/coders.py](refinery/lib/un7z/coders.py)
- [refinery/lib/un7z/headers.py](refinery/lib/un7z/headers.py)
- [refinery/lib/unrar/__init__.py](refinery/lib/unrar/__init__.py)
- [refinery/lib/unrar/crc.py](refinery/lib/unrar/crc.py)
- [refinery/lib/unrar/crypt.py](refinery/lib/unrar/crypt.py)
- [refinery/lib/unrar/filters.py](refinery/lib/unrar/filters.py)
- [refinery/lib/unrar/headers.py](refinery/lib/unrar/headers.py)
- [refinery/lib/unrar/reader.py](refinery/lib/unrar/reader.py)
- [refinery/lib/unrar/unpack15.py](refinery/lib/unrar/unpack15.py)
- [refinery/lib/unrar/unpack20.py](refinery/lib/unrar/unpack20.py)
- [refinery/lib/unrar/unpack30.py](refinery/lib/unrar/unpack30.py)
- [refinery/lib/unrar/unpack50.py](refinery/lib/unrar/unpack50.py)
- [refinery/units/compression/ap.py](refinery/units/compression/ap.py)
- [refinery/units/compression/blz.py](refinery/units/compression/blz.py)
- [refinery/units/compression/lz4.py](refinery/units/compression/lz4.py)
- [refinery/units/compression/lzg.py](refinery/units/compression/lzg.py)
- [refinery/units/compression/lzx.py](refinery/units/compression/lzx.py)
- [refinery/units/compression/nrv.py](refinery/units/compression/nrv.py)
- [refinery/units/compression/pkw.py](refinery/units/compression/pkw.py)
- [refinery/units/encoding/uuenc.py](refinery/units/encoding/uuenc.py)
- [refinery/units/formats/archive/__init__.py](refinery/units/formats/archive/__init__.py)
- [refinery/units/formats/archive/xt7z.py](refinery/units/formats/archive/xt7z.py)
- [refinery/units/formats/archive/xtace.py](refinery/units/formats/archive/xtace.py)
- [refinery/units/formats/archive/xtcab.py](refinery/units/formats/archive/xtcab.py)
- [refinery/units/formats/archive/xtchm.py](refinery/units/formats/archive/xtchm.py)
- [refinery/units/formats/archive/xtgz.py](refinery/units/formats/archive/xtgz.py)
- [refinery/units/formats/archive/xtiso.py](refinery/units/formats/archive/xtiso.py)
- [refinery/units/formats/archive/xtnode.py](refinery/units/formats/archive/xtnode.py)
- [refinery/units/formats/archive/xtnsis.py](refinery/units/formats/archive/xtnsis.py)
- [refinery/units/formats/archive/xtpyi.py](refinery/units/formats/archive/xtpyi.py)
- [refinery/units/formats/archive/xtrar.py](refinery/units/formats/archive/xtrar.py)
- [refinery/units/formats/archive/xtsf.py](refinery/units/formats/archive/xtsf.py)
- [refinery/units/formats/archive/xtsim.py](refinery/units/formats/archive/xtsim.py)
- [refinery/units/formats/archive/xttar.py](refinery/units/formats/archive/xttar.py)
- [refinery/units/formats/archive/xtzip.py](refinery/units/formats/archive/xtzip.py)
- [refinery/units/formats/archive/xtzpaq.py](refinery/units/formats/archive/xtzpaq.py)
- [refinery/units/formats/asn1.py](refinery/units/formats/asn1.py)
- [refinery/units/formats/office/officecrypt.py](refinery/units/formats/office/officecrypt.py)
- [refinery/units/formats/pyc.py](refinery/units/formats/pyc.py)
- [refinery/units/formats/pym.py](refinery/units/formats/pym.py)
- [refinery/units/formats/pymstr.py](refinery/units/formats/pymstr.py)
- [refinery/units/pattern/carve_7z.py](refinery/units/pattern/carve_7z.py)
- [refinery/units/pattern/carve_zip.py](refinery/units/pattern/carve_zip.py)
- [test/lib/test_structures.py](test/lib/test_structures.py)
- [test/lib/test_zip.py](test/lib/test_zip.py)
- [test/units/compression/test_ap.py](test/units/compression/test_ap.py)
- [test/units/compression/test_blz.py](test/units/compression/test_blz.py)
- [test/units/compression/test_lz4.py](test/units/compression/test_lz4.py)
- [test/units/compression/test_lzg.py](test/units/compression/test_lzg.py)
- [test/units/compression/test_lzx.py](test/units/compression/test_lzx.py)
- [test/units/compression/test_nrv.py](test/units/compression/test_nrv.py)
- [test/units/crypto/hash/test_imphash.py](test/units/crypto/hash/test_imphash.py)
- [test/units/encoding/test_uuenc.py](test/units/encoding/test_uuenc.py)
- [test/units/formats/archive/test_xt7z.py](test/units/formats/archive/test_xt7z.py)
- [test/units/formats/archive/test_xtace.py](test/units/formats/archive/test_xtace.py)
- [test/units/formats/archive/test_xtcab.py](test/units/formats/archive/test_xtcab.py)
- [test/units/formats/archive/test_xtchm.py](test/units/formats/archive/test_xtchm.py)
- [test/units/formats/archive/test_xtiso.py](test/units/formats/archive/test_xtiso.py)
- [test/units/formats/archive/test_xtnode.py](test/units/formats/archive/test_xtnode.py)
- [test/units/formats/archive/test_xtnsis.py](test/units/formats/archive/test_xtnsis.py)
- [test/units/formats/archive/test_xtpyi.py](test/units/formats/archive/test_xtpyi.py)
- [test/units/formats/archive/test_xtrar.py](test/units/formats/archive/test_xtrar.py)
- [test/units/formats/archive/test_xtsim.py](test/units/formats/archive/test_xtsim.py)
- [test/units/formats/archive/test_xtzip.py](test/units/formats/archive/test_xtzip.py)
- [test/units/formats/archive/test_xtzpaq.py](test/units/formats/archive/test_xtzpaq.py)
- [test/units/formats/office/test_xtone.py](test/units/formats/office/test_xtone.py)
- [test/units/formats/test_a3x.py](test/units/formats/test_a3x.py)
- [test/units/formats/test_asn1.py](test/units/formats/test_asn1.py)
- [test/units/formats/test_pyc.py](test/units/formats/test_pyc.py)
- [test/units/formats/test_pym.py](test/units/formats/test_pym.py)
- [test/units/pattern/test_carve_7z.py](test/units/pattern/test_carve_7z.py)
- [test/units/pattern/test_carve_zip.py](test/units/pattern/test_carve_zip.py)

</details>



Archive extraction in Binary Refinery provides comprehensive support for extracting files from various archive formats. This system implements a modular architecture where a generic handler automatically detects archive formats and delegates to specialized extractors.

For general format processing capabilities, see [Format Processing](#3.1). For compression and decompression operations, see [Compression and Decompression](#3.3).

## Architecture Overview

The archive extraction system follows a hierarchical design with a generic handler that coordinates multiple format-specific extractors:

```mermaid
classDiagram
    class PathExtractorUnit {
        +unpack() UnpackResult[]
        +_pack() UnpackResult
    }
    
    class ArchiveUnit {
        +CommonPasswords string[]
        +_pack() UnpackResult
        +pwd Param
        +date Param
    }
    
    class xt {
        +handlers() Type[]
        +unpack() UnpackResult[]
        +handles() bool
    }
    
    class xtzip {
        +unpack() UnpackResult[]
        +handles() bool
    }
    
    class xt7z {
        +unpack() UnpackResult[]
        +handles() bool
    }
    
    class xtnsis {
        +unpack() UnpackResult[]
        +handles() bool
    }
    
    class xttar {
        +unpack() UnpackResult[]
        +handles() bool
    }
    
    PathExtractorUnit <|-- ArchiveUnit
    ArchiveUnit <|-- xt
    ArchiveUnit <|-- xtzip
    ArchiveUnit <|-- xt7z
    ArchiveUnit <|-- xtnsis
    ArchiveUnit <|-- xttar
```

**Sources:** [refinery/units/formats/archive/__init__.py:14-34](), [refinery/units/formats/archive/xtzip.py:13-106](), [refinery/units/formats/archive/xt7z.py:17-106]()

## Generic Archive Handler

The `xt` unit serves as the primary entry point for archive extraction, implementing automatic format detection and handler delegation. It iterates through available handlers, checking their `handles()` method to determine compatibility.

The complete handler list includes specialized units for many formats, ranging from common ZIP and 7Z to specialized installers like Inno Setup and NSIS.

**Sources:** [refinery/units/formats/archive/__init__.py:14-34]()

## Base Framework

### ArchiveUnit Base Class

The `ArchiveUnit` class [refinery/units/formats/archive/__init__.py:14-64]() provides common functionality for all archive extractors:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Password Support | `pwd` argument | Handles password-protected archives [refinery/units/formats/archive/__init__.py:19-19]() |
| Date Handling | `date` argument | Extracts file modification times [refinery/units/formats/archive/__init__.py:17-18]() |
| Common Passwords | `CommonPasswords` list | Default passwords for encrypted archives [refinery/units/formats/archive/__init__.py:36-50]() |
| Result Packaging | `_pack()` method | Creates standardized `UnpackResult` objects [refinery/units/formats/archive/__init__.py:52-63]() |

**Sources:** [refinery/units/formats/archive/__init__.py:14-64]()

## Specific Archive Extractors

### ZIP Archives (xtzip)

The `xtzip` extractor [refinery/units/formats/archive/xtzip.py:13-106]() handles ZIP archives with password support and PE-overlay detection.

| Capability | Implementation |
|------------|----------------|
| Format Detection | Checks for `PK\x03\x04` or `PK\x07\x08` [refinery/units/formats/archive/xtzip.py:79-82]() |
| Password Testing | Tries provided and common passwords [refinery/units/formats/archive/xtzip.py:18-44]() |
| PE Integration | Detects ZIP archives appended to PE files [refinery/units/formats/archive/xtzip.py:84-104]() |
| Cave Detection | Logs and extracts data caves (gaps) in the archive [refinery/units/formats/archive/xtzip.py:55-59]() |

**Sources:** [refinery/units/formats/archive/xtzip.py:13-106]()

### 7-Zip Archives (xt7z)

The `xt7z` extractor [refinery/units/formats/archive/xt7z.py:17-106]() provides 7-Zip support with header scanning. It uses the `SIGNATURE` (7z\xBC\xAF\x27\x1C) to find archives within data [refinery/units/formats/archive/xt7z.py:23-24]().

**Sources:** [refinery/units/formats/archive/xt7z.py:17-106]()

### NSIS Installers (xtnsis)

The `xtnsis` extractor [refinery/units/formats/archive/xtnsis.py:26-908]() handles Nullsoft Scriptable Install System archives. It implements a complete parser for NSIS headers and scripts.

#### NSIS Archive Structure

```mermaid
classDiagram
    class NSHeader {
        +NSBlockHeaderOffset[] block_header_offsets
        +NSScriptInstruction[] instructions
        +bytearray string_data
    }
    
    class NSScriptInstruction {
        +int opcode
        +int[6] arguments
    }
    
    class NSMethod {
        <<enumeration>>
        Copy
        LZMA
        BZip2
        Deflate
        NSGzip
    }
    
    NSHeader --> NSScriptInstruction
```

#### Script Opcode Analysis

The extractor implements an analysis of NSIS opcodes [refinery/units/formats/archive/xtnsis.py:77-163]() to identify `ExtractFile` operations.

#### Compression Method Support

| Method | Implementation |
|---------|----------------|
| LZMA | `lzma` module + `parse_lzma_properties` [refinery/units/formats/archive/xtnsis.py:20-20]() |
| BZip2 | `BZip2File` [refinery/units/formats/archive/xtnsis.py:23-23]() |
| Deflate | `DeflateFile` wrapper around `zlib` [refinery/units/formats/archive/xtnsis.py:29-68]() |

**Sources:** [refinery/units/formats/archive/xtnsis.py:26-908]()

### Python PyInstaller (xtpyi)

The `xtpyi` unit [refinery/units/formats/archive/xtpyi.py:246-378]() extracts contents from PyInstaller executables. It handles both the `CArchive` (TOC based) and `PYZ` (Zlib compressed Python modules) structures.

```mermaid
flowchart TD
    subgraph "PyInstaller Layout"
        A["PE Executable"] --> B["Overlay / Archive"]
        B --> C["Cookie (Magic: MEI\014\013\012\013\012\005\0)"]
        B --> D["TOC (Table of Contents)"]
        D --> E["Compressed Entries"]
        E --> F["PYZ Archive"]
    end
    
    subgraph "xtpyi Processing"
        G["xtpyi.unpack()"] --> H["Find Cookie"]
        H --> I["Parse TOC"]
        I --> J["Extract Items"]
        J --> K{Is PYZ?}
        K -->|Yes| L["Parse PYZ TOC"]
        L --> M["Decrypt/Decompress Modules"]
        M --> N["Decompile (Optional)"]
    end
```

| Component | Code Entity | Role |
|-----------|-------------|------|
| TOC Entry | `PiTOCEntry` | Represents a single file in the PyInstaller archive [refinery/units/formats/archive/xtpyi.py:189-244]() |
| PYZ Parser | `PYZ` | Handles the internal Zlib-compressed Python module archive [refinery/units/formats/archive/xtpyi.py:92-186]() |
| Entry Types | `PiType` | Enum for binary, dependency, module, etc. [refinery/units/formats/archive/xtpyi.py:41-55]() |

**Sources:** [refinery/units/formats/archive/xtpyi.py:1-378]()

### Other Supported Formats

| Format | Extractor | Detection Method |
|--------|-----------|------------------|
| TAR | `xttar` | `b'ustar'` at offset 257 [refinery/units/formats/archive/xttar.py:35-35]() |
| ISO | `xtiso` | `B'CD001'` at multiple volume descriptor offsets [refinery/units/formats/archive/xtiso.py:46-51]() |
| ZPAQ | `xtzpaq` | Direct port of `unzpaq.cpp` logic [refinery/units/formats/archive/xtzpaq.py:1-5]() |

**Sources:** [refinery/units/formats/archive/xttar.py:10-35](), [refinery/units/formats/archive/xtiso.py:8-51](), [refinery/units/formats/archive/xtzpaq.py:1-29]()

## Data Flow and Memory Management

Archive extraction often involves large datasets. Refinery uses `MemoryFile` and `StructReader` to provide efficient, file-like access to binary buffers.

```mermaid
flowchart LR
    A["Input bytearray"] --> B["MemoryFile"]
    B --> C["StructReader"]
    C --> D["Archive Parser (e.g., PYZ)"]
    D --> E["StreamDetour"]
    E --> F["Seek/Read at Offset"]
    F --> G["Decompression/Extraction"]
    G --> H["UnpackResult"]
```

The `StreamDetour` context manager [refinery/lib/structures.py:102-120]() is used extensively to read metadata at different offsets without losing the original cursor position in the archive stream.

**Sources:** [refinery/lib/structures.py:102-120](), [refinery/units/formats/archive/xtpyi.py:117-118]()

## Password Handling

The `ArchiveUnit` base class implements a systematic approach to password-protected archives by attempting a list of `CommonPasswords` [refinery/units/formats/archive/__init__.py:36-50]() if no specific password is provided.

**Sources:** [refinery/units/formats/archive/__init__.py:36-50](), [refinery/units/formats/archive/xtzip.py:38-40]()

## Carving Archives

For archives embedded within other files, the toolkit provides carving units like `carve_zip` [refinery/units/pattern/carve_zip.py:7-25](). These units scan the input for archive signatures and attempt to determine the archive boundaries using internal metadata.

**Sources:** [refinery/units/pattern/carve_zip.py:7-25]()

---

# Page: Compression and Decompression

# Compression and Decompression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [MANIFEST.in](MANIFEST.in)
- [refinery/lib/array.py](refinery/lib/array.py)
- [refinery/lib/fast/argon2.py](refinery/lib/fast/argon2.py)
- [refinery/lib/fast/argon2.pyx](refinery/lib/fast/argon2.pyx)
- [refinery/lib/lzms.py](refinery/lib/lzms.py)
- [refinery/lib/seven/__init__.py](refinery/lib/seven/__init__.py)
- [refinery/lib/seven/deflate.pyx](refinery/lib/seven/deflate.pyx)
- [refinery/lib/seven/huffman.py](refinery/lib/seven/huffman.py)
- [refinery/lib/seven/huffman.pyx](refinery/lib/seven/huffman.pyx)
- [refinery/lib/seven/lzx.pyx](refinery/lib/seven/lzx.pyx)
- [refinery/lib/structures.py](refinery/lib/structures.py)
- [refinery/units/compression/ap.py](refinery/units/compression/ap.py)
- [refinery/units/compression/blz.py](refinery/units/compression/blz.py)
- [refinery/units/compression/brotli.py](refinery/units/compression/brotli.py)
- [refinery/units/compression/bz2.py](refinery/units/compression/bz2.py)
- [refinery/units/compression/decompress.py](refinery/units/compression/decompress.py)
- [refinery/units/compression/jcalg.py](refinery/units/compression/jcalg.py)
- [refinery/units/compression/lz.py](refinery/units/compression/lz.py)
- [refinery/units/compression/lz4.py](refinery/units/compression/lz4.py)
- [refinery/units/compression/lzf.py](refinery/units/compression/lzf.py)
- [refinery/units/compression/lzip.py](refinery/units/compression/lzip.py)
- [refinery/units/compression/lzo.py](refinery/units/compression/lzo.py)
- [refinery/units/compression/lzw.py](refinery/units/compression/lzw.py)
- [refinery/units/compression/mscf.py](refinery/units/compression/mscf.py)
- [refinery/units/compression/nrv.py](refinery/units/compression/nrv.py)
- [refinery/units/compression/szdd.py](refinery/units/compression/szdd.py)
- [refinery/units/compression/zl.py](refinery/units/compression/zl.py)
- [refinery/units/crypto/cipher/hc256.py](refinery/units/crypto/cipher/hc256.py)
- [refinery/units/encoding/uuenc.py](refinery/units/encoding/uuenc.py)
- [refinery/units/formats/archive/xtnode.py](refinery/units/formats/archive/xtnode.py)
- [refinery/units/formats/archive/xtzpaq.py](refinery/units/formats/archive/xtzpaq.py)
- [setup.cfg](setup.cfg)
- [test/lib/test_argon2.py](test/lib/test_argon2.py)
- [test/lib/test_structures.py](test/lib/test_structures.py)
- [test/units/compression/__init__.py](test/units/compression/__init__.py)
- [test/units/compression/test_ap.py](test/units/compression/test_ap.py)
- [test/units/compression/test_blz.py](test/units/compression/test_blz.py)
- [test/units/compression/test_brotli.py](test/units/compression/test_brotli.py)
- [test/units/compression/test_decompress.py](test/units/compression/test_decompress.py)
- [test/units/compression/test_jcalg.py](test/units/compression/test_jcalg.py)
- [test/units/compression/test_lz.py](test/units/compression/test_lz.py)
- [test/units/compression/test_lz4.py](test/units/compression/test_lz4.py)
- [test/units/compression/test_lzf.py](test/units/compression/test_lzf.py)
- [test/units/compression/test_lzw.py](test/units/compression/test_lzw.py)
- [test/units/compression/test_mscf.py](test/units/compression/test_mscf.py)
- [test/units/compression/test_nrv.py](test/units/compression/test_nrv.py)
- [test/units/compression/test_szdd.py](test/units/compression/test_szdd.py)
- [test/units/compression/test_zl.py](test/units/compression/test_zl.py)
- [test/units/crypto/cipher/test_hc256.py](test/units/crypto/cipher/test_hc256.py)
- [test/units/crypto/hash/test_argon2.py](test/units/crypto/hash/test_argon2.py)
- [test/units/crypto/hash/test_imphash.py](test/units/crypto/hash/test_imphash.py)
- [test/units/encoding/test_uuenc.py](test/units/encoding/test_uuenc.py)
- [test/units/formats/archive/test_xtace.py](test/units/formats/archive/test_xtace.py)
- [test/units/formats/archive/test_xtnode.py](test/units/formats/archive/test_xtnode.py)
- [test/units/formats/archive/test_xtzpaq.py](test/units/formats/archive/test_xtzpaq.py)

</details>



This document covers Binary Refinery's compression and decompression capabilities. The system provides automatic format detection and decompression through the `decompress` unit, alongside a comprehensive suite of individual algorithm-specific units for precise control.

## System Architecture

The compression system is organized around a central automatic decompression unit that coordinates multiple algorithm-specific units. Each algorithm implements decompression, and many provide compression (via the `reverse` method) where possible.

### Core Components Overview

```mermaid
graph TB
    subgraph "Auto Decompression Engine"
        DC["decompress"]
        RT["_R Rating System"]
        DC --> RT
    end
    
    subgraph "Algorithm Implementations"
        ZSTD["zstd"]
        SZDD["szdd"] 
        BZ2["bz2"]
        ZL["zl"]
        LZF["lzf"]
        LZMA["lzma"]
        LZW["lzw"]
        JCALG["jcalg"]
        LZO["lzo"]
        APLIB["aplib"]
        QLZ["qlz"]
        BROTLI["brotli"]
        BLZ["blz"]
        LZJB["lzjb"]
        LZ4["lz4"]
        LZNT1["lznt1"]
        NRV["nrv2b/d/e"]
        MSCF["mscf (XPRESS/HUFF)"]
    end
    
    subgraph "Data Processing"
        INPUT["Raw Data"]
        OUTPUT["Decompressed Data"]
        MANGLED["Mangled Data\n(prefix/cutoff)"]
    end
    
    INPUT --> DC
    DC --> ZSTD
    DC --> SZDD
    DC --> BZ2
    DC --> ZL
    DC --> LZF
    DC --> LZMA
    DC --> LZW
    DC --> JCALG
    DC --> LZO
    DC --> APLIB
    DC --> QLZ
    DC --> BROTLI
    DC --> BLZ
    DC --> LZJB
    DC --> LZ4
    DC --> LZNT1
    DC --> NRV
    DC --> MSCF
    
    MANGLED --> DC
    DC --> OUTPUT
```

Sources: [refinery/units/compression/decompress.py:150-191](), [refinery/units/compression/decompress.py:192-250]()

### Algorithm Priority and Selection

The `decompress` unit evaluates engines in a specific sequence. Specialized variants (like LZX with WIM windows or MSCF XPRESS/HUFFMAN) are initialized as separate engines. Algorithms known for high false-positive rates, particularly `lznt1`, are prioritized last.

```mermaid
flowchart LR
    subgraph "High Priority"
        MSCF["mscf"]
        PKW["pkw"]
        ZSTD["zstd"]
        SZDD["szdd"]
        BZ2["bz2"]
        ZL["zl"]
    end
    
    subgraph "Medium Priority"
        LZF["lzf"]
        FLZ["flz"]
        LZMA["lzma"]
        LZW["lzw"]
        JCALG["jcalg"]
        LZO["lzo"]
    end
    
    subgraph "Low Priority"
        AP["aplib"]
        QLZ["qlz"]
        BROTLI["brotli"]
        BLZ["blz"]
        LZJB["lzjb"]
        LZ4["lz4"]
    end
    
    subgraph "Fallback"
        LZNT1["lznt1"]
        NRV["nrv2b/d/e"]
    end
    
    MSCF --> PKW --> ZSTD --> SZDD --> BZ2 --> ZL --> LZF --> FLZ --> LZMA --> LZW --> JCALG --> LZO --> AP --> QLZ --> BROTLI --> BLZ --> LZJB --> LZ4 --> LZNT1 --> NRV
```

Sources: [refinery/units/compression/decompress.py:151-188]()

## Automatic Decompression Unit

The `decompress` unit implements sophisticated heuristics to automatically detect and decompress data.

### Rating System

The unit uses a flag-based rating system (`_R`) inheriting from `IntFlag` to evaluate the quality of each decompression attempt:

| Flag | Value | Description |
|------|-------|-------------|
| `NotMangled` | 0b000001 | No modifications (stripping/prepending) were needed. |
| `ValidData` | 0b000010 | The data appears to be valid binary data. |
| `KnownFormat` | 0b000100 | The input data matched a known magic signature. |
| `HadOutput` | 0b001000 | The algorithm produced a non-empty output. |
| `HadNoErrors` | 0b010000 | No exceptions occurred during the process. |
| `KnownFormatOut` | 0b100000 | The resulting output has a recognized file format. |

Sources: [refinery/units/compression/decompress.py:48-57]()

### Decompression Logic and Heuristics

The `process` method iterates through registered `engines`. For each engine, it attempts:
1. **Direct Decompression**: Processing the raw input.
2. **Tolerance Check**: Stripping up to `tolerance` bytes from the start to find a valid stream [refinery/units/compression/decompress.py:108-111]().
3. **Prepend Check**: If enabled, prefixing the data with a single byte (0x00-0xFF) to recover streams missing a header byte [refinery/units/compression/decompress.py:103-107]().

Decompression results are validated against `min_ratio` and `max_ratio`. Small buffers have these limits expanded by an `expand_factor` to account for the fact that small inputs often expand when compressed [refinery/units/compression/decompress.py:122-131]().

Sources: [refinery/units/compression/decompress.py:192-250]()

## Implementation Details

### LZMA Brute-Forcing

The `lzma` unit includes specialized logic for finding LZMA streams without standard containers. It brute-forces potential header properties and raw stream offsets using `parse_lzma_properties` from `refinery.lib.decompression`.

```mermaid
graph TD
    A["lzma.process"] --> B{"Try Default\nLZMADecompressor"}
    B -- Success --> C["Return Result"]
    B -- Failure --> D["Brute-force LZMA1/2\nProperties"]
    D --> E["Search Property Offsets\n(0-8 bytes)"]
    E --> F["Search Data Offsets\n(0, 8, 16, 24...)"]
    F --> G["Verify with\nBuffer Consistency"]
    G --> C
```

Sources: [refinery/units/compression/lz.py:101-160]()

### LZ4 Block and Frame Support

The `lz4` unit handles both raw blocks and LZ4 frames. It uses a custom `LZ4Reader` (extending `StructReaderBits`) to handle variable-length size fields [refinery/units/compression/lz4.py:10-18]().
- **Frame Support**: Detects the `0x184D2204` magic, parses frame descriptors, and validates header/content checksums using `xxhash` [refinery/units/compression/lz4.py:82-120]().
- **Block Support**: Implements the back-reference logic using `StreamDetour` to copy matches from the output buffer [refinery/units/compression/lz4.py:30-76]().

Sources: [refinery/units/compression/lz4.py:21-154]()

### ZLib/Deflate Versatility

The `zl` unit is a wrapper around the standard `zlib` module but extends it to handle various stream types automatically:
- **Automatic Mode Detection**: Tries different `window` settings to handle ZLIB headers, GZIP headers, and raw Deflate streams [refinery/units/compression/zl.py:48-52]().
- **Chunked Processing**: Processes data in steps to allow for `RefineryPartialResult` extraction if the stream is truncated or trailing data exists [refinery/units/compression/zl.py:27-45]().

Sources: [refinery/units/compression/zl.py:11-84]()

### LZO Stream Parsing

The `lzo` unit implements the LZO1X algorithm. It supports the `lzop` file format (with `\x89LZO\x00\x0D\x0A\x1A\x0A` signature) via the `LZO` and `LZOChunk` structures [refinery/units/compression/lzo.py:59-146](). It also provides a raw `_decompress_stream` method that follows the LZO stream state machine [refinery/units/compression/lzo.py:156-210]().

Sources: [refinery/units/compression/lzo.py:148-210]()

## Testing Framework

Compression units are tested using `TestUnitBase`, focusing on "mangled" data recovery.

```mermaid
graph LR
    subgraph "TestAutoDecompressor"
        MANGLE["_mangle"]
        MANGLE --> P1["Direct"]
        MANGLE --> P2["Prepend 0x00"]
        MANGLE --> P3["Prepend 0xF4"]
        MANGLE --> P4["Prepend 0x0140"]
    end
    
    subgraph "Validation"
        P1 --> VERIFY["Verify Original Buffer"]
        P2 --> VERIFY
        P3 --> VERIFY
        P4 --> VERIFY
    end
```

Sources: [test/units/compression/test_decompress.py:35-53](), [test/units/compression/test_decompress.py:54-71]()

## Technical Primitives

Binary Refinery provides several low-level primitives in `refinery.lib.structures` and `refinery.lib.array` to support these units:

- **`MemoryFile`**: A file-like wrapper around byte sequences that supports seeking, reading, and writing with boundary checks [refinery/lib/structures.py:122-153]().
- **`StructReaderBits`**: Facilitates bit-level reading, essential for algorithms like LZ4 or LZW [refinery/lib/structures.py:6-12]().
- **`make_array`**: A wrapper around the `array` module to create numeric arrays with specific bit-widths across different architectures [refinery/lib/array.py:28-52]().

Sources: [refinery/lib/structures.py:157-196](), [refinery/lib/array.py:1-65]()

---

# Page: Cryptographic Operations

# Cryptographic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/units/compression/lznt1.py](refinery/units/compression/lznt1.py)
- [refinery/units/crypto/cipher/__init__.py](refinery/units/crypto/cipher/__init__.py)
- [refinery/units/crypto/cipher/camellia.py](refinery/units/crypto/cipher/camellia.py)
- [refinery/units/crypto/cipher/chacha.py](refinery/units/crypto/cipher/chacha.py)
- [refinery/units/crypto/cipher/chaskey.py](refinery/units/crypto/cipher/chaskey.py)
- [refinery/units/crypto/cipher/rabbit.py](refinery/units/crypto/cipher/rabbit.py)
- [refinery/units/crypto/cipher/rc4mod.py](refinery/units/crypto/cipher/rc4mod.py)
- [refinery/units/crypto/cipher/rijndael.py](refinery/units/crypto/cipher/rijndael.py)
- [refinery/units/crypto/cipher/rncrypt.py](refinery/units/crypto/cipher/rncrypt.py)
- [refinery/units/crypto/cipher/rot.py](refinery/units/crypto/cipher/rot.py)
- [refinery/units/crypto/cipher/rsa.py](refinery/units/crypto/cipher/rsa.py)
- [refinery/units/crypto/cipher/rsakey.py](refinery/units/crypto/cipher/rsakey.py)
- [refinery/units/crypto/cipher/salsa.py](refinery/units/crypto/cipher/salsa.py)
- [refinery/units/crypto/cipher/seal.py](refinery/units/crypto/cipher/seal.py)
- [refinery/units/crypto/cipher/secstr.py](refinery/units/crypto/cipher/secstr.py)
- [refinery/units/crypto/cipher/simon.py](refinery/units/crypto/cipher/simon.py)
- [refinery/units/crypto/cipher/speck.py](refinery/units/crypto/cipher/speck.py)
- [refinery/units/crypto/cipher/tea.py](refinery/units/crypto/cipher/tea.py)
- [refinery/units/crypto/cipher/xtea.py](refinery/units/crypto/cipher/xtea.py)
- [refinery/units/crypto/cipher/xxtea.py](refinery/units/crypto/cipher/xxtea.py)
- [refinery/units/crypto/hash/__init__.py](refinery/units/crypto/hash/__init__.py)
- [refinery/units/crypto/hash/checksums.py](refinery/units/crypto/hash/checksums.py)
- [refinery/units/crypto/hash/cryptographic.py](refinery/units/crypto/hash/cryptographic.py)
- [refinery/units/crypto/hash/fnv.py](refinery/units/crypto/hash/fnv.py)
- [refinery/units/crypto/hash/maru.py](refinery/units/crypto/hash/maru.py)
- [refinery/units/crypto/hash/murmur.py](refinery/units/crypto/hash/murmur.py)
- [refinery/units/crypto/hash/password_hashes.py](refinery/units/crypto/hash/password_hashes.py)
- [refinery/units/crypto/keyderive/__init__.py](refinery/units/crypto/keyderive/__init__.py)
- [refinery/units/crypto/keyderive/hkdf.py](refinery/units/crypto/keyderive/hkdf.py)
- [refinery/units/crypto/keyderive/hmac.py](refinery/units/crypto/keyderive/hmac.py)
- [refinery/units/crypto/keyderive/kblob.py](refinery/units/crypto/keyderive/kblob.py)
- [refinery/units/crypto/keyderive/pbkdf1.py](refinery/units/crypto/keyderive/pbkdf1.py)
- [refinery/units/crypto/keyderive/pbkdf2.py](refinery/units/crypto/keyderive/pbkdf2.py)
- [refinery/units/crypto/keyderive/unixcrypt.py](refinery/units/crypto/keyderive/unixcrypt.py)
- [refinery/units/malware/__init__.py](refinery/units/malware/__init__.py)
- [refinery/units/malware/n40.py](refinery/units/malware/n40.py)
- [refinery/units/meta/pad.py](refinery/units/meta/pad.py)
- [test/units/crypto/cipher/__init__.py](test/units/crypto/cipher/__init__.py)
- [test/units/crypto/cipher/test_aes.py](test/units/crypto/cipher/test_aes.py)
- [test/units/crypto/cipher/test_camellia.py](test/units/crypto/cipher/test_camellia.py)
- [test/units/crypto/cipher/test_chacha.py](test/units/crypto/cipher/test_chacha.py)
- [test/units/crypto/cipher/test_chaskey.py](test/units/crypto/cipher/test_chaskey.py)
- [test/units/crypto/cipher/test_custom_cipher_modes.py](test/units/crypto/cipher/test_custom_cipher_modes.py)
- [test/units/crypto/cipher/test_rabbit.py](test/units/crypto/cipher/test_rabbit.py)
- [test/units/crypto/cipher/test_rc4.py](test/units/crypto/cipher/test_rc4.py)
- [test/units/crypto/cipher/test_rc4mod.py](test/units/crypto/cipher/test_rc4mod.py)
- [test/units/crypto/cipher/test_rijndael.py](test/units/crypto/cipher/test_rijndael.py)
- [test/units/crypto/cipher/test_rsa.py](test/units/crypto/cipher/test_rsa.py)
- [test/units/crypto/cipher/test_rsakey.py](test/units/crypto/cipher/test_rsakey.py)
- [test/units/crypto/cipher/test_salsa.py](test/units/crypto/cipher/test_salsa.py)
- [test/units/crypto/cipher/test_simon.py](test/units/crypto/cipher/test_simon.py)
- [test/units/crypto/cipher/test_speck.py](test/units/crypto/cipher/test_speck.py)
- [test/units/crypto/cipher/test_xxtea.py](test/units/crypto/cipher/test_xxtea.py)
- [test/units/crypto/hash/__init__.py](test/units/crypto/hash/__init__.py)
- [test/units/crypto/hash/test_checksums.py](test/units/crypto/hash/test_checksums.py)
- [test/units/crypto/hash/test_cryptographic.py](test/units/crypto/hash/test_cryptographic.py)
- [test/units/crypto/hash/test_fnv.py](test/units/crypto/hash/test_fnv.py)
- [test/units/crypto/hash/test_maru.py](test/units/crypto/hash/test_maru.py)
- [test/units/crypto/hash/test_murmur.py](test/units/crypto/hash/test_murmur.py)
- [test/units/crypto/keyderive/__init__.py](test/units/crypto/keyderive/__init__.py)
- [test/units/crypto/keyderive/test_kblob.py](test/units/crypto/keyderive/test_kblob.py)
- [test/units/crypto/test_cipher.py](test/units/crypto/test_cipher.py)
- [test/units/meta/test_pad.py](test/units/meta/test_pad.py)

</details>



This document covers the cryptographic processing units in refinery, including symmetric and asymmetric encryption, hashing, and key derivation. The framework provides a unified interface for various algorithms, cipher modes, and cryptographic primitives used in binary analysis and malware deobfuscation.

For archive extraction and compression operations, see [Archive Extraction](3.2) and [Compression and Decompression](3.3). For pattern-based cryptographic indicator extraction, see [Pattern Operations](3.5).

## Cipher Framework Architecture

The cryptographic system is built around a hierarchical class structure that abstracts common cipher operations while providing specialized implementations for different cipher types.

### Core Cipher Classes

```mermaid
classDiagram
    class CipherUnit {
        <<abstract>>
        +key_size: Collection[int]
        +block_size: int
        +decrypt(data: Chunk) buf*
        +encrypt(data: Chunk) buf*
        +process(data: Chunk) buf
        +reverse(data: Chunk) buf
    }
    
    class StreamCipherUnit {
        <<abstract>>
        +block_size = 1
        +keystream() Iterable[int]*
        +encrypt(data: Chunk) bytearray
        +decrypt = encrypt
    }
    
    class BlockCipherUnitBase {
        <<abstract>>
        +iv: buf
        +padding: str
        +_default_padding() Optional[str]
    }
    
    class StandardCipherUnit {
        +_cipher_factory: CipherObjectFactory
        +_cipher_interface: CipherInterface
        +_new_cipher(**optionals) CipherInterface
    }
    
    class StandardBlockCipherUnit {
        +mode: str
        +segment_size: int
        +tag: bytes
        +aad: bytes
        +little_endian: bool
    }
    
    class LatinCipherUnit {
        <<abstract>>
        +nonce: bytes
        +magic: bytes
        +offset: int
        +rounds: int
    }

    CipherUnit <|-- StreamCipherUnit
    CipherUnit <|-- BlockCipherUnitBase
    CipherUnit <|-- StandardCipherUnit
    BlockCipherUnitBase <|-- StandardBlockCipherUnit
    StandardCipherUnit <|-- StandardBlockCipherUnit
    StreamCipherUnit <|-- LatinCipherUnit
```

**Sources:** [refinery/units/crypto/cipher/__init__.py:30-439]()

The framework defines several key abstractions:

- **`CipherUnit`**: Base abstract class providing common cipher interface with `decrypt()`, `encrypt()`, `process()`, and `reverse()` methods [refinery/units/crypto/cipher/__init__.py:30-70]().
- **`StreamCipherUnit`**: Specialized for stream ciphers with keystream generation and XOR-based encryption [refinery/units/crypto/cipher/__init__.py:72-118]().
- **`BlockCipherUnitBase`**: Handles block cipher specifics including IV management and padding schemes [refinery/units/crypto/cipher/__init__.py:125-186]().
- **`StandardCipherUnit`**: Integrates with external cipher factories (like PyCryptodome) through the `CipherInterface` [refinery/units/crypto/cipher/__init__.py:241-281]().
- **`StandardBlockCipherUnit`**: Combines block cipher features with standard cipher factory integration [refinery/units/crypto/cipher/__init__.py:284-408]().

### Cipher Processing Flow

```mermaid
flowchart TD
    Input["Chunk"] --> KeyValidation["Key Size Validation"]
    KeyValidation --> CipherInit["Cipher Initialization"]
    CipherInit --> ModeSetup["Mode & IV Setup"]
    ModeSetup --> PaddingCheck["Padding Configuration"]
    PaddingCheck --> ProcessData["process()"]
    
    ProcessData --> IsReverse{"Reverse Mode?"}
    IsReverse -->|Yes| EncryptOp["encrypt()"]
    IsReverse -->|No| DecryptOp["decrypt()"]
    
    EncryptOp --> PaddingAdd["Add Padding"]
    DecryptOp --> PaddingRemove["Remove Padding"]
    
    PaddingAdd --> AuthTag["Generate Auth Tag"]
    PaddingRemove --> AuthVerify["Verify Auth Tag"]
    
    AuthTag --> Output["Result buf"]
    AuthVerify --> Output
    
    subgraph "Error Handling"
        KeyValidation --> KeyError["ValueError: invalid length"]
        PaddingRemove --> PaddingError["RefineryPartialResult"]
        AuthVerify --> AuthError["ValueError: MAC check failed"]
    end
```

**Sources:** [refinery/units/crypto/cipher/__init__.py:46-65](), [refinery/units/crypto/cipher/__init__.py:158-185]()

## Block Cipher System

Block ciphers operate on fixed-size blocks and support various cipher modes and padding schemes.

### Cipher Modes and Configuration

The framework supports multiple cipher modes through the `StandardBlockCipherUnit` [refinery/units/crypto/cipher/__init__.py:284-300]():

| Mode | Description | IV Required | Authentication |
|------|-------------|-------------|----------------|
| ECB | Electronic Codebook | No | No |
| CBC | Cipher Block Chaining | Yes | No |
| CFB | Cipher Feedback | Yes | No |
| OFB | Output Feedback | Yes | No |
| CTR | Counter | Yes (as nonce) | No |
| GCM | Galois/Counter Mode | Yes (as nonce) | Yes |
| EAX | EAX Mode | Yes (as nonce) | Yes |
| OCB | Offset Codebook | Yes (as nonce) | Yes |
| CCM | Counter with CBC-MAC | Yes (as nonce) | Yes |

**Sources:** [refinery/units/crypto/cipher/__init__.py:284-408]()

### Padding Schemes

The system implements automatic padding detection and removal during decryption [refinery/units/crypto/cipher/__init__.py:166-185]():

```python
PADDINGS_LIB = ['pkcs7', 'iso7816', 'x923']
PADDING_NONE = 'raw'
```

If no specific padding is selected, the unit attempts all supported schemes and returns the first one that validates correctly [refinery/units/crypto/cipher/__init__.py:171-182]().

## Stream Cipher System

Stream ciphers generate a keystream that is XORed with the input data.

### Performance and Optimization

The `StreamCipherUnit` provides optimized XOR operations [refinery/units/crypto/cipher/__init__.py:94-109]():
- **NumPy Acceleration**: If `numpy` is installed, it uses vectorized XOR operations for significant speed increases [refinery/units/crypto/cipher/__init__.py:104-108]().
- **Pure Python Fallback**: Uses a generator-based XOR loop when `numpy` is unavailable [refinery/units/crypto/cipher/__init__.py:102]().
- **Stateful Processing**: The `-s` / `--stateful` switch allows the keystream to persist across multiple chunks in a single frame [refinery/units/crypto/cipher/__init__.py:112-115]().

### Latin Cipher Family (Salsa/ChaCha)

The `LatinCipher` class implements the core permutation logic for Salsa and ChaCha algorithms [refinery/units/crypto/cipher/salsa.py:15-108]().

- **`salsa`**: Pure Python implementation of Salsa encryption [refinery/units/crypto/cipher/salsa.py:156-176]().
- **`xsalsa`**: XSalsa implementation supporting 24-byte nonces [refinery/units/crypto/cipher/salsa.py:178-194]().
- **`salsa20`**: Accelerated Salsa20 using PyCryptodome's C implementation [refinery/units/crypto/cipher/salsa.py:197-204]().
- **`chacha`**: Implementation of the ChaCha cipher family [refinery/units/crypto/cipher/chacha.py]().

## Specialized Cryptographic Units

### RSA and Public Key Infrastructure

Refinery provides units for RSA operations and key format conversion:

- **`rsa`**: Performs single-block RSA encryption/decryption [refinery/units/crypto/cipher/rsa.py:91-121](). Supports PKCS#1 v1.5 and OAEP padding [refinery/units/crypto/cipher/rsa.py:187-211]().
- **`rsakey`**: Parses and converts RSA keys between formats: PEM, DER, Microsoft BLOB, XKMS (XML), JSON, and hex-encoded custom strings [refinery/units/crypto/cipher/rsakey.py:26-40]().
- **`normalize_rsa_key`**: A utility function to identify and parse RSA keys from various binary formats [refinery/units/crypto/cipher/rsa.py:27-80]().

### TEA Family (TEA, XTEA, XXTEA)

The TEA family units handle various implementations of the Tiny Encryption Algorithm:

- **`tea`**: The original TEA algorithm [refinery/units/crypto/cipher/tea.py:70-96]().
- **`xtea`**: eXtended TEA implementation [refinery/units/crypto/cipher/xtea.py:8-34]().
- **`xxtea`**: Corrected Block TEA, often used to encrypt entire buffers as a single block [refinery/units/crypto/cipher/xxtea.py:10-51](). The unit dynamically adjusts block size based on input [refinery/units/crypto/cipher/xxtea.py:66-74]().

### PowerShell SecureString

The **`secstr`** unit implements the AES-CBC encryption scheme used by PowerShell's `ConvertTo-SecureString` and `ConvertFrom-SecureString` [refinery/units/crypto/cipher/secstr.py:13-17](). It automatically handles the magic header, UTF-16 encoding, and PKCS7 padding [refinery/units/crypto/cipher/secstr.py:60-94]().

## Hashing and Key Derivation

### Cryptographic Hashes

The `HashUnit` framework provides a standardized interface for hashing algorithms [refinery/units/crypto/hash/cryptographic.py:12]().

- **Supported Algorithms**: MD2, MD4, MD5, SHA1, SHA224, SHA256, SHA384, SHA512, SHA3 family, RIPEMD160, BLAKE2, and SHAKE [refinery/units/crypto/hash/cryptographic.py:54-74]().
- **Implementation**: Units dynamically wrap either `hashlib` (standard library) or `Cryptodome.Hash` [refinery/units/crypto/hash/cryptographic.py:38-52]().

### Key Derivation Functions (KDF)

Units in `refinery.units.crypto.keyderive` are primarily used to transform passwords into cryptographic keys:

- **`pbkdf2`**: Password-Based Key Derivation Function 2 [refinery/units/crypto/keyderive/pbkdf2.py]().
- **`hkdf`**: HMAC-based Extract-and-Expand Key Derivation Function [refinery/units/crypto/keyderive/hkdf.py]().
- **`CryptDeriveKey`**: Implements the legacy Windows CryptoAPI key derivation logic [refinery/units/crypto/keyderive/kblob.py]().

**Sources:** [refinery/units/crypto/keyderive/__init__.py:1-79]()

## Summary of Implementation Sources

| Component | File Path |
|-----------|-----------|
| Cipher Base Classes | [refinery/units/crypto/cipher/__init__.py]() |
| RSA Logic | [refinery/units/crypto/cipher/rsa.py](), [refinery/units/crypto/cipher/rsakey.py]() |
| Salsa/ChaCha | [refinery/units/crypto/cipher/salsa.py](), [refinery/units/crypto/cipher/chacha.py]() |
| TEA/XTEA/XXTEA | [refinery/units/crypto/cipher/tea.py](), [refinery/units/crypto/cipher/xtea.py](), [refinery/units/crypto/cipher/xxtea.py]() |
| Hashing | [refinery/units/crypto/hash/cryptographic.py]() |
| Key Derivation | [refinery/units/crypto/keyderive/__init__.py]() |
| SecureString | [refinery/units/crypto/cipher/secstr.py]() |

---

# Page: Pattern Operations

# Pattern Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/dmg/__init__.py](refinery/lib/dmg/__init__.py)
- [refinery/lib/dmg/arc.py](refinery/lib/dmg/arc.py)
- [refinery/lib/dmg/hfs.py](refinery/lib/dmg/hfs.py)
- [refinery/lib/fast/lzfse.py](refinery/lib/fast/lzfse.py)
- [refinery/lib/fast/lzfse.pyx](refinery/lib/fast/lzfse.pyx)
- [refinery/lib/patterns/__init__.py](refinery/lib/patterns/__init__.py)
- [refinery/lib/un7z/__init__.py](refinery/lib/un7z/__init__.py)
- [refinery/lib/un7z/bcj2.py](refinery/lib/un7z/bcj2.py)
- [refinery/lib/un7z/coders.py](refinery/lib/un7z/coders.py)
- [refinery/lib/un7z/headers.py](refinery/lib/un7z/headers.py)
- [refinery/units/crypto/hash/sm3.py](refinery/units/crypto/hash/sm3.py)
- [refinery/units/formats/archive/xtdmg.py](refinery/units/formats/archive/xtdmg.py)
- [refinery/units/pattern/__init__.py](refinery/units/pattern/__init__.py)
- [refinery/units/pattern/carve.py](refinery/units/pattern/carve.py)
- [refinery/units/pattern/carve_7z.py](refinery/units/pattern/carve_7z.py)
- [refinery/units/pattern/carve_json.py](refinery/units/pattern/carve_json.py)
- [refinery/units/pattern/carve_lnk.py](refinery/units/pattern/carve_lnk.py)
- [refinery/units/pattern/carve_rtf.py](refinery/units/pattern/carve_rtf.py)
- [refinery/units/pattern/carve_xml.py](refinery/units/pattern/carve_xml.py)
- [refinery/units/pattern/defang.py](refinery/units/pattern/defang.py)
- [refinery/units/pattern/dnsdomain.py](refinery/units/pattern/dnsdomain.py)
- [refinery/units/pattern/resplit.py](refinery/units/pattern/resplit.py)
- [refinery/units/pattern/resub.py](refinery/units/pattern/resub.py)
- [refinery/units/pattern/rex.py](refinery/units/pattern/rex.py)
- [refinery/units/pattern/struct_parser.py](refinery/units/pattern/struct_parser.py)
- [refinery/units/pattern/subfiles.py](refinery/units/pattern/subfiles.py)
- [refinery/units/pattern/xtp.py](refinery/units/pattern/xtp.py)
- [refinery/units/strings/pf.py](refinery/units/strings/pf.py)
- [test/units/compression/test_pkw.py](test/units/compression/test_pkw.py)
- [test/units/crypto/hash/test_sm3.py](test/units/crypto/hash/test_sm3.py)
- [test/units/formats/archive/test_xt7z.py](test/units/formats/archive/test_xt7z.py)
- [test/units/formats/archive/test_xtdmg.py](test/units/formats/archive/test_xtdmg.py)
- [test/units/formats/archive/test_xtsf.py](test/units/formats/archive/test_xtsf.py)
- [test/units/meta/test_put.py](test/units/meta/test_put.py)
- [test/units/pattern/test_carve.py](test/units/pattern/test_carve.py)
- [test/units/pattern/test_carve_7z.py](test/units/pattern/test_carve_7z.py)
- [test/units/pattern/test_carve_json.py](test/units/pattern/test_carve_json.py)
- [test/units/pattern/test_carve_lnk.py](test/units/pattern/test_carve_lnk.py)
- [test/units/pattern/test_carve_xml.py](test/units/pattern/test_carve_xml.py)
- [test/units/pattern/test_defang.py](test/units/pattern/test_defang.py)
- [test/units/pattern/test_resplit.py](test/units/pattern/test_resplit.py)
- [test/units/pattern/test_rex.py](test/units/pattern/test_rex.py)
- [test/units/pattern/test_struct.py](test/units/pattern/test_struct.py)
- [test/units/pattern/test_xtp.py](test/units/pattern/test_xtp.py)
- [test/units/strings/test_pf.py](test/units/strings/test_pf.py)

</details>



Pattern Operations encompass the units that perform regular expression-based text processing, including extraction, substitution, and splitting. These units provide powerful capabilities for parsing and transforming textual data using pattern matching and heuristic extraction.

## Architecture Overview

The pattern operations system is built around a hierarchy of base classes that provide common functionality for different types of regex-based processing.

### Class Hierarchy

```mermaid
classDiagram
    class Unit {
        <<abstract>>
    }
    class PatternExtractorBase {
        <<abstract>>
        +matches(data, pattern)
        +matchfilter(matches)
        +matches_filtered(data, pattern, transforms)
    }
    class PatternExtractor {
        <<abstract>>
        +ascii: bool
        +utf16: bool
    }
    class SingleRegexTransformUnit {
        <<abstract>>
        +regex: Pattern
    }
    
    Unit <|-- PatternExtractorBase
    PatternExtractorBase <|-- PatternExtractor
    PatternExtractor <|-- rex
    PatternExtractor <|-- xtp
    PatternExtractor <|-- carve
    SingleRegexTransformUnit <|-- rex
    SingleRegexTransformUnit <|-- resub
    Unit <|-- struct
    Unit <|-- defang

    Sources: [refinery/units/pattern/__init__.py:79-223](), [refinery/units/pattern/rex.py:11](), [refinery/units/pattern/xtp.py:57](), [refinery/units/pattern/carve.py:13](), [refinery/units/pattern/struct_parser.py:21]()
```

### Pattern Matching Engine

The core logic for searching patterns resides in `PatternExtractorBase`. It supports searching for patterns in both ASCII and UTF-16 contexts simultaneously.

```mermaid
flowchart TD
    Input["Input Data"] --> Search["PatternExtractorBase.matches"]
    Search --> ASCII["ASCII Search<br/>pattern.finditer(data)"]
    Search --> UTF16["UTF-16 Search<br/>alphabet('.\\0')"]
    
    ASCII --> Filter["_prefilter<br/>(Length, Duplicates)"]
    UTF16 --> Filter
    
    Filter --> Post["_postfilter<br/>(Longest, Take)"]
    Post --> Output["Final Matches"]

    Sources: [refinery/units/pattern/__init__.py:117-189]()
```

## Regular Expression Extractor (rex)

The `rex` unit extracts matches using regular expressions and optionally applies `multibin` transformations to the results.

### Transformation System
The `rex` unit supports advanced transformation syntax that allows processing match groups with arbitrary refinery units using the syntax `{group:pipeline}`.

- **Match Variables**:
    - `{0}`: The entire match. [refinery/units/pattern/rex.py:62]()
    - `{n}`: The n-th capture group. [refinery/units/pattern/rex.py:64]()
    - `{.}`: Represents the entire input data (forwarded). [refinery/units/pattern/rex.py:8-14]()
- **Implementation**: It uses `RefinedMatch` to handle internal groups used by the pattern library that should be hidden from the user. [refinery/units/pattern/__init__.py:24-78]()

Sources: [refinery/units/pattern/rex.py:11-90](), [refinery/units/pattern/__init__.py:24-78]()

## Indicator Extraction (xtp)

The `xtp` unit extracts IOC patterns (URLs, IPs, emails, domains) and applies crude heuristics to reduce false positives.

### Heuristic Filtering
The unit uses `LetterWeight` classes to calculate the "likelihood" of a string being a valid indicator based on character frequency.

- `LetterWeights.IOC`: Weights for general indicators. [refinery/units/pattern/xtp.py:40-46]()
- `LetterWeights.Path`: Weights for file paths. [refinery/units/pattern/xtp.py:47-54]()
- `_LEGITIMATE_HOSTS`: A whitelist of common domains (e.g., `google.com`, `microsoft.com`) to filter out noise. [refinery/units/pattern/xtp.py:105-181]()

Sources: [refinery/units/pattern/xtp.py:19-54](), [refinery/units/pattern/xtp.py:105-202]()

## Format Carving (carve)

The `carve` unit extracts data in specific formats (Base64, Hex, JSON, etc.) and can automatically decode them.

### Supported Formats and Decoders
`carve` maps `refinery.lib.patterns.formats` to specific refinery units for decoding:
- `formats.b64`: Uses `refinery.units.encoding.b64`. [refinery/units/pattern/carve.py:71-73]()
- `formats.hex`: Uses `refinery.units.encoding.hex`. [refinery/units/pattern/carve.py:56-58]()
- `formats.ps1str`: Uses `refinery.units.encoding.escps`. [refinery/units/pattern/carve.py:83-85]()

Sources: [refinery/units/pattern/carve.py:48-109]()

## Structured Data Parsing (struct)

The `struct` unit parses binary data into metadata variables using an extended version of Python's `struct` format.

### Extended Format Syntax
- `a`: Null-terminated ASCII string. [refinery/units/pattern/struct_parser.py:31]()
- `u`/`w`: Encoded/Decoded null-terminated UTF-16 strings. [refinery/units/pattern/struct_parser.py:32-33]()
- `g`: Microsoft GUID. [refinery/units/pattern/struct_parser.py:34]()
- `E`: 7-bit encoded integer. [refinery/units/pattern/struct_parser.py:35]()
- `{name:format}`: Named fields that populate metadata. [refinery/units/pattern/struct_parser.py:42-45]()

### Implementation Logic
The unit uses `refinery.lib.structures.StructReader` to navigate the binary buffer. It supports a `multi` mode to read as many pieces of structured data as possible until EOF or a specific condition (`until`) is met.

Sources: [refinery/units/pattern/struct_parser.py:21-111](), [refinery/units/pattern/struct_parser.py:124-133]()

## Pattern Substitution (resub)

The `resub` unit performs pattern-based substitution. Unlike standard regex replace, it allows using `refinery` transformations in the replacement string.

- **Logic**: It defines a `repl` callback for `re.sub`. Inside this callback, it uses `metavars(data).format_bin` to process the substitution string, allowing match groups to be passed through other units. [refinery/units/pattern/resub.py:40-50]()

Sources: [refinery/units/pattern/resub.py:10-61]()

## Defanging Indicators (defang)

The `defang` unit sanitizes URLs, domains, and IP addresses to prevent accidental execution/clicking.

- **Transformation**: Replaces the last dot in a domain or IP with `[.]`. [refinery/units/pattern/defang.py:15-16]()
- **Protocol Escaping**: Optionally converts `http` to `hxxp`. [refinery/units/pattern/defang.py:27-31]()
- **Reversibility**: The `reverse` method can "refang" indicators by replacing `[.]` back to dots and restoring protocols. [refinery/units/pattern/defang.py:53-61]()

Sources: [refinery/units/pattern/defang.py:13-61](), [refinery/units/pattern/defang.py:83-88]()

## Specialized Carvers

Refinery includes several specialized carvers for complex formats:
- `carve-7z`: Carves 7-Zip archives.
- `carve-pe`: Carves Portable Executable files.
- `carve-json`: Carves JSON objects by tracking brace nesting.
- `carve-lnk`: Carves Windows Shortcut files.
- `carve-rtf`: Carves Rich Text Format documents.

Sources: [refinery/units/pattern/carve_7z.py](), [refinery/units/pattern/carve_json.py](), [refinery/units/pattern/carve_lnk.py]()

---

# Page: Block-wise Operations

# Block-wise Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/chunks.py](refinery/lib/chunks.py)
- [refinery/units/blockwise/__init__.py](refinery/units/blockwise/__init__.py)
- [refinery/units/blockwise/add.py](refinery/units/blockwise/add.py)
- [refinery/units/blockwise/alu.py](refinery/units/blockwise/alu.py)
- [refinery/units/blockwise/bitrev.py](refinery/units/blockwise/bitrev.py)
- [refinery/units/blockwise/bitsnip.py](refinery/units/blockwise/bitsnip.py)
- [refinery/units/blockwise/byteswap.py](refinery/units/blockwise/byteswap.py)
- [refinery/units/blockwise/map.py](refinery/units/blockwise/map.py)
- [refinery/units/blockwise/pack.py](refinery/units/blockwise/pack.py)
- [refinery/units/blockwise/rev.py](refinery/units/blockwise/rev.py)
- [refinery/units/blockwise/rotl.py](refinery/units/blockwise/rotl.py)
- [refinery/units/blockwise/rotr.py](refinery/units/blockwise/rotr.py)
- [refinery/units/blockwise/sub.py](refinery/units/blockwise/sub.py)
- [refinery/units/blockwise/terminate.py](refinery/units/blockwise/terminate.py)
- [refinery/units/blockwise/xor.py](refinery/units/blockwise/xor.py)
- [refinery/units/meta/chop.py](refinery/units/meta/chop.py)
- [refinery/units/meta/transpose.py](refinery/units/meta/transpose.py)
- [test/lib/test_chunks.py](test/lib/test_chunks.py)
- [test/lib/test_multibin.py](test/lib/test_multibin.py)
- [test/units/blockwise/test_add.py](test/units/blockwise/test_add.py)
- [test/units/blockwise/test_alu.py](test/units/blockwise/test_alu.py)
- [test/units/blockwise/test_arithmetic_units.py](test/units/blockwise/test_arithmetic_units.py)
- [test/units/blockwise/test_bitsnip.py](test/units/blockwise/test_bitsnip.py)
- [test/units/blockwise/test_byteswap.py](test/units/blockwise/test_byteswap.py)
- [test/units/blockwise/test_map.py](test/units/blockwise/test_map.py)
- [test/units/blockwise/test_neg.py](test/units/blockwise/test_neg.py)
- [test/units/blockwise/test_pack.py](test/units/blockwise/test_pack.py)
- [test/units/blockwise/test_rev.py](test/units/blockwise/test_rev.py)
- [test/units/blockwise/test_rotl.py](test/units/blockwise/test_rotl.py)
- [test/units/blockwise/test_sub.py](test/units/blockwise/test_sub.py)
- [test/units/blockwise/test_terminate.py](test/units/blockwise/test_terminate.py)
- [test/units/blockwise/test_xor.py](test/units/blockwise/test_xor.py)
- [test/units/meta/test_chop.py](test/units/meta/test_chop.py)
- [test/units/meta/test_transpose.py](test/units/meta/test_transpose.py)

</details>



This document covers the block-wise operations framework in refinery, which provides a foundation for processing data in fixed-size blocks with support for arithmetic operations, different byte orders, and performance optimizations. This framework is used to implement operations like XOR, addition, subtraction, and other block-level transformations.

For cryptographic cipher operations that also work on blocks, see [Cryptographic Operations](#3.4).

## Framework Architecture

The block-wise operations system is built on a hierarchical class architecture that provides increasing levels of specialization:

```mermaid
classDiagram
    class BlockTransformationBase {
        <<abstract>>
        +bigendian: bool
        +blocksize: int
        +precision: int
        +bytestream: bool
        +chunk_into_bytes()
        +chunk()
        +unchunk()
        +rest()
    }
    
    class BlockTransformation {
        <<abstract>>
        +process()
        +process_block()*
    }
    
    class ArithmeticUnit {
        <<abstract>>
        +operate()*
        +inplace()*
        +_fastblock()
        +_infinitize_argument()
    }
    
    class UnaryOperation {
        <<abstract>>
    }
    
    class BinaryOperation {
        <<abstract>>
    }
    
    class BinaryOperationWithAutoBlockAdjustment {
        <<abstract>>
        +_argument_parse_hook()
    }
    
    class xor {
        +operate()
        +inplace()
        +_fastblock()
    }
    
    BlockTransformationBase <|-- BlockTransformation
    BlockTransformation <|-- ArithmeticUnit
    ArithmeticUnit <|-- UnaryOperation
    ArithmeticUnit <|-- BinaryOperation
    BinaryOperation <|-- BinaryOperationWithAutoBlockAdjustment
    BinaryOperationWithAutoBlockAdjustment <|-- xor
```

**Sources:** [refinery/units/blockwise/__init__.py:32-376](), [refinery/units/blockwise/xor.py:8-38]()

## Core Components

### BlockTransformationBase

The `BlockTransformationBase` class provides the foundational functionality for all block-wise operations:

| Property | Description | Default |
|----------|-------------|---------|
| `bigendian` | Byte order for block interpretation | `False` (little endian) |
| `blocksize` | Size of each block in bytes | `1` |
| `precision` | Variable size for computing results. `-1` means equal to blocksize, `0` means arbitrary. | `-1` |
| `bytestream` | Whether operating on individual bytes | `blocksize == 1` |

The class provides several key methods:
- `chunk()`: Converts byte data into integer blocks using `refinery.lib.chunks.unpack` [refinery/units/blockwise/__init__.py:116-123]().
- `unchunk()`: Converts integer blocks back to bytes using `refinery.lib.chunks.pack` [refinery/units/blockwise/__init__.py:125-133]().
- `chunk_into_bytes()`: Returns an iterator over blocks as byte slices [refinery/units/blockwise/__init__.py:99-114]().
- `rest()`: Returns incomplete trailing bytes that do not form a full block [refinery/units/blockwise/__init__.py:89-97]().

**Sources:** [refinery/units/blockwise/__init__.py:32-133]()

### Arithmetic Operations Framework

The `ArithmeticUnit` class extends block transformations to support arithmetic operations with arguments:

```mermaid
flowchart TD
    Input["Input Data"] --> ChunkParse["chunk()"]
    ChunkParse --> ProcessLoop["For each block"]
    ProcessLoop --> Operate["operate(block, *args)"]
    Operate --> Mask["Apply fmask"]
    Mask --> Unchunk["unchunk()"]
    Unchunk --> Output["Output Data"]
    
    Args["Arguments"] --> ArgParse["_argument_parse_hook()"]
    ArgParse --> Infinitize["_infinitize_argument()"]
    Infinitize --> ProcessLoop
    
    FastPath["_fastblock() with numpy"] -.-> |"on success"| Output
    ProcessLoop -.-> |"fallback"| FastPath
```

**Sources:** [refinery/units/blockwise/__init__.py:158-311]()

## Specialized Units

### Arithmetic Logic Unit (alu)
The `alu` unit allows for custom Python expressions to be applied to each block. It supports complex state management through `prologue` and `epilogue` expressions, enabling operations like CBC mode or LCG-based transformations [refinery/units/blockwise/alu.py:25-52]().

Key variables available in `alu` expressions:
- `B`: Current block value.
- `S`: Internal state variable.
- `K`: Current index in the input.
- `A` / `V`: Arguments provided to the unit.
- `R` / `L`: Rotate right/left functions.

**Sources:** [refinery/units/blockwise/alu.py:25-186]()

### Packing and Unpacking (pack)
The `pack` unit scans input text for numeric constants (integers or floats) and converts them into binary format [refinery/units/blockwise/pack.py:21-30](). It supports:
- Multiple bases (hex, octal, binary, decimal).
- Floating point numbers (single and double precision) [refinery/units/blockwise/pack.py:42-45]().
- Reverse mode to convert binary data back into textual number representations [refinery/units/blockwise/pack.py:74-102]().

**Sources:** [refinery/units/blockwise/pack.py:21-154]()

### Termination (terminate)
The `terminate` unit truncates data at the first occurrence of a sentinel value (defaulting to a null byte). It operates block-wise, ensuring the sentinel is found at a block boundary [refinery/units/blockwise/terminate.py:7-17]().

**Sources:** [refinery/units/blockwise/terminate.py:7-46]()

### Mapping (map)
The `map` unit performs simultaneous character replacement. It maps blocks from an `index` sequence to corresponding blocks in an `image` sequence [refinery/units/blockwise/map.py:10-26]().

**Sources:** [refinery/units/blockwise/map.py:10-86]()

## Performance Optimization

The framework includes a sophisticated performance optimization system through the `_fastblock()` method:

### Numpy Integration
When `numpy` is available, the system attempts to:
1. Convert input data to `numpy` arrays with appropriate `dtype`.
2. Perform vectorized operations on entire arrays.
3. Handle byte order conversions automatically.
4. Fall back to slower methods if `numpy` operations fail.

```mermaid
flowchart TD
    Process["process()"] --> TryFast["Try _fastblock()"]
    TryFast --> CheckNumpy["numpy available?"]
    CheckNumpy -->|Yes| CreateArray["Create numpy arrays"]
    CheckNumpy -->|No| FallbackInline["Fallback to inline"]
    
    CreateArray --> VectorOp["Vectorized operation"]
    VectorOp --> Success["Return result"]
    VectorOp -->|Exception| FallbackInline
    
    FallbackInline --> TryInline["Try iterspread inline"]
    TryInline --> InlineSuccess["Return result"]
    TryInline -->|Exception| FallbackSafe["Fallback to safe method"]
    
    FallbackSafe --> BlockByBlock["Process block by block"]
```

**Sources:** [refinery/units/blockwise/__init__.py:213-310]()

## Argument Processing

The framework supports flexible argument handling:

### Argument Types
- **Single integers**: Used as constants.
- **Sequences**: Cycled through for each block.
- **Byte arrays**: Automatically chunked to match block size.

### Auto Block Adjustment
The `BinaryOperationWithAutoBlockAdjustment` class automatically sets the `blocksize` based on the bit length of the provided argument if no explicit block size was given [refinery/units/blockwise/__init__.py:330-376]().

**Sources:** [refinery/units/blockwise/__init__.py:330-376]()

## Example Implementation: XOR

The `xor` unit demonstrates the framework's capabilities:

```mermaid
flowchart TD
    XorProcess["xor.process()"] --> TryFastXor["Try _fastblock()"]
    TryFastXor --> CheckCryptodome["Cryptodome available?"]
    CheckCryptodome -->|Yes| StrXor["Use strxor.strxor()"]
    CheckCryptodome -->|No| NumpyXor["Use numpy XOR"]
    
    StrXor --> XorResult["XOR result"]
    NumpyXor --> XorResult
    NumpyXor -->|Fails| FallbackXor["Fallback to base class"]
    FallbackXor --> XorResult
```

The XOR implementation includes:
- Static `operate(a, b)` method returning `a ^ b` [refinery/units/blockwise/xor.py:13-14]().
- Static `inplace(a, b)` method for `numpy` array operations [refinery/units/blockwise/xor.py:17-18]().
- Optimized `_fastblock()` using `Cryptodome.Util.strxor` when available as a fallback for `numpy` [refinery/units/blockwise/xor.py:20-38]().

**Sources:** [refinery/units/blockwise/xor.py:8-38]()

## Error Handling

The framework uses a cascading fallback system:
1. **FastBlockError**: Raised when `numpy` optimization fails [refinery/units/blockwise/__init__.py:28-29]().
2. **Generic Exception**: Caught during inline processing attempts using `iterspread`.
3. **Final Fallback**: Always falls back to safe block-by-block processing via `process_block` [refinery/units/blockwise/__init__.py:138-147]().

**Sources:** [refinery/units/blockwise/__init__.py:28-30](), [refinery/units/blockwise/__init__.py:277-310]()

## Testing Framework

The blockwise operations include comprehensive tests covering:
- **Argument overflow**: Testing with oversized arguments to ensure proper masking [test/units/blockwise/test_arithmetic_units.py:23-32]().
- **Binary operations**: Round-trip testing (add followed by subtract) [test/units/blockwise/test_arithmetic_units.py:6-9]().
- **Sequence arguments**: Testing cyclic argument behavior [test/units/blockwise/test_arithmetic_units.py:16-18]().
- **Floating Point**: Verifying precision and conversion for single and double floats [test/units/blockwise/test_pack.py:75-105]().

**Sources:** [test/units/blockwise/test_arithmetic_units.py:1-32](), [test/units/blockwise/test_pack.py:1-106]()

---

# Page: Conditional Processing

# Conditional Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/types.py](refinery/lib/types.py)
- [refinery/units/crypto/cipher/gost.py](refinery/units/crypto/cipher/gost.py)
- [refinery/units/crypto/cipher/hc128.py](refinery/units/crypto/cipher/hc128.py)
- [refinery/units/crypto/cipher/rc5.py](refinery/units/crypto/cipher/rc5.py)
- [refinery/units/crypto/cipher/rc6.py](refinery/units/crypto/cipher/rc6.py)
- [refinery/units/encoding/puny.py](refinery/units/encoding/puny.py)
- [refinery/units/meta/__init__.py](refinery/units/meta/__init__.py)
- [refinery/units/meta/eat.py](refinery/units/meta/eat.py)
- [refinery/units/meta/ef.py](refinery/units/meta/ef.py)
- [refinery/units/meta/group.py](refinery/units/meta/group.py)
- [refinery/units/meta/iff.py](refinery/units/meta/iff.py)
- [refinery/units/meta/iffp.py](refinery/units/meta/iffp.py)
- [refinery/units/meta/iffs.py](refinery/units/meta/iffs.py)
- [refinery/units/meta/iffx.py](refinery/units/meta/iffx.py)
- [refinery/units/meta/loop.py](refinery/units/meta/loop.py)
- [refinery/units/meta/mvg.py](refinery/units/meta/mvg.py)
- [refinery/units/meta/pick.py](refinery/units/meta/pick.py)
- [refinery/units/meta/pop.py](refinery/units/meta/pop.py)
- [refinery/units/meta/put.py](refinery/units/meta/put.py)
- [refinery/units/meta/reduce.py](refinery/units/meta/reduce.py)
- [refinery/units/meta/sorted.py](refinery/units/meta/sorted.py)
- [refinery/units/meta/swap.py](refinery/units/meta/swap.py)
- [refinery/units/sinks/hl.py](refinery/units/sinks/hl.py)
- [test/lib/test_types.py](test/lib/test_types.py)
- [test/units/compression/test_lzip.py](test/units/compression/test_lzip.py)
- [test/units/crypto/cipher/test_rc5.py](test/units/crypto/cipher/test_rc5.py)
- [test/units/crypto/cipher/test_rc6.py](test/units/crypto/cipher/test_rc6.py)
- [test/units/crypto/cipher/test_rot.py](test/units/crypto/cipher/test_rot.py)
- [test/units/encoding/test_atbash.py](test/units/encoding/test_atbash.py)
- [test/units/encoding/test_b64.py](test/units/encoding/test_b64.py)
- [test/units/encoding/test_puny.py](test/units/encoding/test_puny.py)
- [test/units/meta/test_cm.py](test/units/meta/test_cm.py)
- [test/units/meta/test_eat.py](test/units/meta/test_eat.py)
- [test/units/meta/test_ef.py](test/units/meta/test_ef.py)
- [test/units/meta/test_group.py](test/units/meta/test_group.py)
- [test/units/meta/test_iff.py](test/units/meta/test_iff.py)
- [test/units/meta/test_iffs.py](test/units/meta/test_iffs.py)
- [test/units/meta/test_iffx.py](test/units/meta/test_iffx.py)
- [test/units/meta/test_loop.py](test/units/meta/test_loop.py)
- [test/units/meta/test_mvg.py](test/units/meta/test_mvg.py)
- [test/units/meta/test_pick.py](test/units/meta/test_pick.py)
- [test/units/meta/test_pop.py](test/units/meta/test_pop.py)
- [test/units/meta/test_reduce.py](test/units/meta/test_reduce.py)
- [test/units/meta/test_scope.py](test/units/meta/test_scope.py)
- [test/units/meta/test_sorted.py](test/units/meta/test_sorted.py)
- [test/units/meta/test_swap.py](test/units/meta/test_swap.py)
- [test/units/meta/test_xfcc.py](test/units/meta/test_xfcc.py)

</details>



## Purpose and Scope

This document covers the conditional processing system in refinery, which provides units for filtering and selectively processing data chunks based on various criteria. Conditional processing units allow you to control data flow through pipelines by evaluating conditions such as Python expressions, pattern matches, regular expressions, and string containment. It also covers the extensive suite of "meta units" used for metadata manipulation, frame control, and data emission.

For information about pattern operations like extraction and transformation, see [Pattern Operations](3.5). For details on the metadata system that powers conditional expressions, see [Data Model and Metadata](2.2).

## ConditionalUnit Architecture

All conditional processing units inherit from the `ConditionalUnit` base class, which provides a standardized framework for filtering chunks based on boolean conditions.

### Base Class Structure

```mermaid
classDiagram
    class Unit {
        +process(chunk)
        +reverse(chunk)
    }
    
    class ConditionalUnit {
        <<abstract>>
        +retain: bool
        +match(chunk) bool*
        +process(chunk)
        +reverse(chunk)
    }
    
    class iff {
        +lhs: str
        +rhs: Any
        +cmp: Callable
        +match(chunk) bool
    }
    
    class iffp {
        +patterns: list
        +partial: bool
        +match(chunk) bool
    }
    
    class iffx {
        +matcher: regex
        +match(chunk) bool
    }
    
    class iffs {
        +needle: bytes
        +match(chunk) bool
    }
    
    Unit <|-- ConditionalUnit
    ConditionalUnit <|-- iff
    ConditionalUnit <|-- iffp
    ConditionalUnit <|-- iffx
    ConditionalUnit <|-- iffs
```

The `ConditionalUnit` class defines the core behavior:

- **Match Method**: Each subclass implements `match(chunk)` to define its filtering condition [refinery/units/meta/__init__.py:34-36]().
- **Retain Mode**: The `-r/--retain` flag moves non-matching chunks out of scope (setting `visible = False`) rather than discarding them [refinery/units/meta/__init__.py:28-30](), [refinery/units/meta/__init__.py:42-42]().
- **Reverse Operation**: When reversed, the logical negation of the condition is applied [refinery/units/meta/__init__.py:45-50]().

Sources: [refinery/units/meta/__init__.py:21-51]()

### Processing Flow

```mermaid
flowchart TD
    input["Input Chunk"]
    match{"match(chunk)"}
    retain{"retain mode?"}
    discard["Discard chunk"]
    visible["Set chunk.visible = False"]
    output["Yield chunk"]
    
    input --> match
    match -->|true| output
    match -->|false| retain
    retain -->|false| discard
    retain -->|true| visible
    visible --> output
```

Sources: [refinery/units/meta/__init__.py:38-50]()

## Expression-Based Filtering (iff)

The `iff` unit provides flexible conditional processing by evaluating Python expressions against chunk metadata and content.

### Expression Evaluation

| Expression Type | Description | Example |
|----------------|-------------|---------|
| Boolean | Direct true/false evaluation | `size > 100` |
| Empty Check | Filters empty chunks when no expression given | `iff` |
| Comparison | Built-in comparison operators | `iff size -ge 50` |
| Complex | Full Python expressions with metadata | `index % 2 == 0` |

### Comparison Operators

The `iff` unit supports both direct Python expression evaluation and simplified comparison syntax. It uses `DelayedNumSeqArgument` to evaluate the operands against the current chunk [refinery/units/meta/iff.py:99-103]().

| Flag | Operator | Description |
|------|----------|-------------|
| `-ge` | `>=` | Greater or equal |
| `-gt` | `>` | Greater than |
| `-le` | `<=` | Less or equal |
| `-lt` | `<` | Less than |
| `-eq` | `==` | Equal to |
| `-ne` | `!=` | Not equal to |
| `-ct` | `contains` | Left hand side contains right hand side |
| `-in` | `in` | Left hand side is contained in right hand side |

Sources: [refinery/units/meta/iff.py:23-38](), [refinery/units/meta/iff.py:55-64](), [refinery/units/meta/iff.py:88-113]()

### String Encoding Handling

The `iff` unit includes special handling for string comparisons across different encodings, automatically testing `latin1` and `utf-16le` when performing containment checks (`-ct` or `-in`) [refinery/units/meta/iff.py:41-53]().

## Metadata and Frame Manipulation

Meta units operate on the structure of the pipeline and the metadata attached to chunks.

### Metadata Storage and Movement (put, pop, mvg, mvc, swap)

- **`put`**: Stores a value in a meta variable on the current chunk. If no value is provided, the entire chunk content is stored [refinery/units/meta/put.py:10-42]().
- **`pop`**: Consumes visible chunks from the frame and stores them as meta variables. It can perform conversions (e.g., `pop k:le:b64`) or merge all metadata from a chunk using the `@` instruction [refinery/units/meta/pop.py:68-184]().
- **`mvg`**: Short for "meta variable grab". It pulls a variable from a parent or child frame into the current scope [refinery/units/meta/mvg.py:1-40]().
- **`swap`**: Swaps the contents of an existing variable with the chunk content or another variable [refinery/units/meta/swap.py:11-62]().

### Frame Control (pick, sorted, group, loop, reduce)

- **`pick`**: Selects specific chunks from a frame using Python slice syntax (e.g., `pick 0 2:`) [refinery/units/meta/pick.py:44-118]().
- **`sorted`**: Reorders chunks in a frame based on a metadata expression [refinery/units/meta/sorted.py:1-45]().
- **`group`**: Groups chunks into new frames based on a common metadata value [refinery/units/meta/group.py:1-40]().
- **`loop`**: Repeatedly processes a frame until a condition is met or a maximum iteration count is reached [refinery/units/meta/loop.py:1-50]().
- **`reduce`**: Aggregates all chunks in a frame into a single chunk using a specified operation (e.g., `reduce add[t]`) [refinery/units/meta/reduce.py:1-40]().

## Data Emission (ef, emit)

### ef (Emit File)

The `ef` unit reads files from disk and emits them as chunks. It supports recursive globbing, size filtering, and chunked reading.

```mermaid
graph TD
    EF["ef(Unit)"]
    Glob["_glob(pattern)"]
    ReadChunks["_read_chunks(fd)"]
    ReadLines["_read_lines(fd)"]
    Output["Yield Chunk"]

    EF --> Glob
    Glob --> ReadChunks
    Glob --> ReadLines
    ReadChunks --> Output
    ReadLines --> Output
```

- **Wildcards**: Supports recursive globbing (`**`) [refinery/units/meta/ef.py:113-115]().
- **Chunking**: Can read files in fixed-size chunks (`-r`) or linewise (`-i`) [refinery/units/meta/ef.py:46-59]().
- **Metadata**: Can attach `atime`, `mtime`, `ctime`, and `size` to emitted chunks [refinery/units/meta/ef.py:41-43]().

Sources: [refinery/units/meta/ef.py:23-182]()

### emit

The `emit` unit is the primary entry point for manual data injection into a pipeline. It converts positional arguments into chunks.

## Specialized Meta Units

- **`eat`**: Consumes the current chunk and stores it in a variable, effectively "eating" it from the stream [refinery/units/meta/eat.py:1-30]().
- **`scope`**: Adjusts the visibility and nesting level of chunks within the frame tree.
- **`cull`**: Discards chunks that are marked as invisible.
- **`chop`**: Splits chunks into smaller pieces based on size or patterns.

Sources: [refinery/units/meta/put.py:10-42](), [refinery/units/meta/pop.py:68-184](), [refinery/units/meta/ef.py:23-182](), [refinery/units/meta/pick.py:44-118]()

---

# Page: Data Visualization and Output

# Data Visualization and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/winclip.py](refinery/lib/winclip.py)
- [refinery/units/blockwise/pack.py](refinery/units/blockwise/pack.py)
- [refinery/units/formats/exe/opc.py](refinery/units/formats/exe/opc.py)
- [refinery/units/formats/macho/__init__.py](refinery/units/formats/macho/__init__.py)
- [refinery/units/formats/macho/machometa.py](refinery/units/formats/macho/machometa.py)
- [refinery/units/formats/office/docmeta.py](refinery/units/formats/office/docmeta.py)
- [refinery/units/meta/emit.py](refinery/units/meta/emit.py)
- [refinery/units/sinks/__init__.py](refinery/units/sinks/__init__.py)
- [refinery/units/sinks/asm.py](refinery/units/sinks/asm.py)
- [refinery/units/sinks/dump.py](refinery/units/sinks/dump.py)
- [refinery/units/sinks/iemap.py](refinery/units/sinks/iemap.py)
- [refinery/units/sinks/peek.py](refinery/units/sinks/peek.py)
- [refinery/units/sinks/ppjson.py](refinery/units/sinks/ppjson.py)
- [test/__init__.py](test/__init__.py)
- [test/lib/test_clipboard.py](test/lib/test_clipboard.py)
- [test/lib/test_multibin.py](test/lib/test_multibin.py)
- [test/units/__init__.py](test/units/__init__.py)
- [test/units/blockwise/test_arithmetic_units.py](test/units/blockwise/test_arithmetic_units.py)
- [test/units/blockwise/test_pack.py](test/units/blockwise/test_pack.py)
- [test/units/formats/macho/__init__.py](test/units/formats/macho/__init__.py)
- [test/units/formats/macho/test_machometa.py](test/units/formats/macho/test_machometa.py)
- [test/units/formats/test_json.py](test/units/formats/test_json.py)
- [test/units/meta/test_emit.py](test/units/meta/test_emit.py)
- [test/units/sinks/__init__.py](test/units/sinks/__init__.py)
- [test/units/sinks/test_asm.py](test/units/sinks/test_asm.py)
- [test/units/sinks/test_dump.py](test/units/sinks/test_dump.py)
- [test/units/sinks/test_iemap.py](test/units/sinks/test_iemap.py)
- [test/units/sinks/test_peek.py](test/units/sinks/test_peek.py)
- [test/units/sinks/test_ppjson.py](test/units/sinks/test_ppjson.py)

</details>



This document covers the sink units in refinery that provide data visualization and output capabilities. These units are primarily designed to sit at the end of processing pipelines where they display, preview, or visualize incoming data without modifying it. The sink units enable users to inspect data in various formats including hexadecimal dumps, decoded text, entropy visualizations, and formatted structured data.

## Sink Units Architecture

The sink units are built around a hierarchical class structure with `HexViewer` serving as the abstract base class for units that need to display binary data in hexadecimal format.

```mermaid
graph TB
    Unit["Unit (refinery.units.Unit)"]
    HexViewer["HexViewer (refinery.units.sinks.HexViewer)"]
    peek["peek (refinery.units.sinks.peek)"]
    iemap["iemap (refinery.units.sinks.iemap)"]
    dump["dump (refinery.units.sinks.dump)"]
    asm["asm (refinery.units.sinks.asm)"]
    
    Unit --> HexViewer
    Unit --> iemap
    Unit --> dump
    HexViewer --> peek
    
    opc["opc (refinery.units.formats.exe.opc)"]
    opc --> asm
    
    HexDumpMetrics["HexDumpMetrics (refinery.units.sinks.HexDumpMetrics)"]
    hexdump_function["hexdump() function"]
    
    HexViewer --> HexDumpMetrics
    HexViewer --> hexdump_function
    
    peek --> "_peeklines()"
    peek --> "_peekmeta()"
    peek --> "_trydecode()"
```

Sources: [refinery/units/sinks/__init__.py:18-187](), [refinery/units/sinks/peek.py:27-35](), [refinery/units/sinks/dump.py:47-75](), [refinery/units/sinks/asm.py:9-16]()

## HexViewer Infrastructure

The `HexViewer` abstract class provides the foundation for hexadecimal data display functionality. It manages formatting parameters and provides the core hexdump generation capability used by `peek`, `asm`, and other visualization units.

### HexDumpMetrics Configuration

The `HexDumpMetrics` dataclass [refinery/units/sinks/__init__.py:19-33]() controls all aspects of hexdump formatting:

| Property | Purpose | Default |
|----------|---------|---------|
| `hex_columns` | Number of hex columns to display | Calculated |
| `address_width` | Width of address column | Based on data size |
| `block_size` | Bytes grouped together (e.g., 4 for dwords) | 1 |
| `big_endian` | Byte order for multi-byte blocks | True |
| `expand` | Show all lines without compression of repetitions | False |
| `txt_separator` | Separator between hex and ASCII | "  " |

The `fit_to_width` method [refinery/units/sinks/__init__.py:53-68]() dynamically adjusts the number of columns based on the terminal size provided by `get_terminal_size` [refinery/lib/tools.py:21]().

### Hexdump Generation Process

The `hexdump` function [refinery/units/sinks/__init__.py:81-181]() generates a human-readable hex dump from a buffer.

```mermaid
flowchart TD
    input_data["Input Data (buf)"]
    metrics["HexDumpMetrics"]
    
    input_data --> lookahead["lookahead(enumerate(range(0, len(data), step)))"]
    metrics --> lookahead
    
    lookahead --> repetition_check{"Repetition? (if not metrics.expand)"}
    repetition_check -->|Yes| count_reps["Increment repetitions"]
    repetition_check -->|No| color_logic["Colorize Logic (if enabled)"]
    
    color_logic --> byte_color["byte_color(value)"]
    byte_color -->|0x00| gray["FG.LIGHTBLACK_EX"]
    byte_color -->|Whitespace| cyan["FG.CYAN"]
    byte_color -->|Unprintable| red["FG.LIGHTRED_EX"]
    
    color_logic --> format_line["Format Hex + ASCII + Address"]
    format_line --> yield_line["yield line"]
```

Sources: [refinery/units/sinks/__init__.py:81-181]()

## Data Preview and Sinks

### peek Unit - Multi-modal Previewer

The `peek` unit [refinery/units/sinks/peek.py:27-35]() is the primary debugging tool. It previews data on `STDERR` while forwarding it to the next unit in the pipeline if the output is not a TTY [refinery/units/sinks/peek.py:116-118]().

*   **Metadata Preview**: Uses `_peekmeta` [refinery/units/sinks/peek.py:120-154]() to display chunk metadata variables.
*   **Auto-Decoding**: The `_trydecode` method [refinery/units/sinks/peek.py:155-197]() attempts to detect and display printable text using common codecs (UTF-8, CP1252, etc.).
*   **Hex Preview**: Defaults to the `HexViewer` infrastructure for binary data.

### dump Unit - File Output

The `dump` unit [refinery/units/sinks/dump.py:47-75]() writes data to disk. It supports advanced features like:
*   **Format Strings**: File names can contain metadata placeholders like `{ext}`, `{md5}`, or `{path}` [refinery/units/sinks/dump.py:52-63]().
*   **Path Correction**: Automatically handles path obstructions and creates parent directories [refinery/units/sinks/dump.py:120-124]().
*   **Clipboard Support**: If no filename is provided, it attempts to copy data to the system clipboard [refinery/units/sinks/dump.py:157-175]().

### iemap Unit - Entropy Visualization

The `iemap` unit [refinery/units/sinks/iemap.py:15-19]() generates a colored "heat map" of data entropy. It divides the input into blocks and calculates the Shannon entropy for each, mapping the result to a color spectrum (e.g., black for low entropy, magenta/red for high entropy) [refinery/units/sinks/iemap.py:38-157]().

## Specialized Visualization Units

### asm (Disassembly)
The `asm` unit [refinery/units/sinks/asm.py:9-16]() inherits from `opc` [refinery/units/formats/exe/opc.py]() and uses Capstone to produce a formatted disassembly listing. It combines instruction mnemonics with an optional side-by-side hex dump of the opcodes [refinery/units/sinks/asm.py:33-68]().

### ppjson & ppxml (Pretty Printing)
*   **ppjson**: Inherits from `JSONTableUnit` [refinery/units/formats/__init__.py](). It parses JSON (including support for trailing commas via regex [refinery/units/sinks/ppjson.py:20-30]()) and outputs formatted, indented text.
*   **ppxml**: Pretty-prints XML data, often used after extraction units like `xtxml`.

### hl (Highlighting)
The `hl` unit provides syntax highlighting for various languages and formats using the Pygments library, improving readability for scripts and configuration files extracted during analysis.

## Implementation Details

### Data Flow and TTY Handling
Sink units often check if `sys.stdout` is a terminal (`isatty`). If it is, units like `peek` discard the data after visualization to prevent binary "garbage" from corrupting the terminal state. If connected to a pipe, they forward the original binary data [refinery/units/sinks/peek.py:116-118]().

### Color Integration
Refinery uses `colorama` for cross-platform terminal coloring. The `colored_text_bleach` and `colored_text_truncate` functions [refinery/lib/colors.py]() are used to manage colored strings without breaking alignment or length calculations.

```mermaid
graph LR
    Unit["Unit"]
    Environment["refinery.lib.environment"]
    Colorama["colorama"]
    
    Unit -->|"gray=True"| NoColor["No Color"]
    Environment -->|"REFINERY_COLORLESS"| NoColor
    Unit -->|"colorize=True"| Colorama
    
    Colorama -->|"os.name == 'nt'"| AnsiToWin32["colorama.AnsiToWin32"]
```

Sources: [refinery/units/sinks/peek.py:91-109](), [refinery/lib/environment.py]()

### Sources:
- `refinery/units/sinks/__init__.py`: Definition of `HexDumpMetrics` (19-79), `hexdump` function (81-186), and `HexViewer` base class (187+).
- `refinery/units/sinks/peek.py`: Implementation of `peek` unit (27-323).
- `refinery/units/sinks/dump.py`: Implementation of `dump` unit (47-188).
- `refinery/units/sinks/iemap.py`: Implementation of `iemap` unit (15-157).
- `refinery/units/sinks/asm.py`: Implementation of `asm` unit (9-68).
- `refinery/units/sinks/ppjson.py`: Implementation of `ppjson` unit (9-31).
- `refinery/lib/colors.py`: Color utility functions.
- `refinery/lib/tools.py`: Terminal size detection (21).

---

# Page: Encoding and String Operations

# Encoding and String Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/explore.py](refinery/explore.py)
- [refinery/units/crypto/cipher/codebook.py](refinery/units/crypto/cipher/codebook.py)
- [refinery/units/encoding/a85.py](refinery/units/encoding/a85.py)
- [refinery/units/encoding/atbash.py](refinery/units/encoding/atbash.py)
- [refinery/units/encoding/b32.py](refinery/units/encoding/b32.py)
- [refinery/units/encoding/b58.py](refinery/units/encoding/b58.py)
- [refinery/units/encoding/b62.py](refinery/units/encoding/b62.py)
- [refinery/units/encoding/b64.py](refinery/units/encoding/b64.py)
- [refinery/units/encoding/b85.py](refinery/units/encoding/b85.py)
- [refinery/units/encoding/b92.py](refinery/units/encoding/b92.py)
- [refinery/units/encoding/base.py](refinery/units/encoding/base.py)
- [refinery/units/encoding/esc.py](refinery/units/encoding/esc.py)
- [refinery/units/encoding/escps.py](refinery/units/encoding/escps.py)
- [refinery/units/encoding/escvb.py](refinery/units/encoding/escvb.py)
- [refinery/units/encoding/hex.py](refinery/units/encoding/hex.py)
- [refinery/units/encoding/z85.py](refinery/units/encoding/z85.py)
- [refinery/units/meta/sep.py](refinery/units/meta/sep.py)
- [refinery/units/pattern/struct_parser.py](refinery/units/pattern/struct_parser.py)
- [refinery/units/strings/bruteforce.py](refinery/units/strings/bruteforce.py)
- [refinery/units/strings/cca.py](refinery/units/strings/cca.py)
- [refinery/units/strings/ccp.py](refinery/units/strings/ccp.py)
- [refinery/units/strings/ngrams.py](refinery/units/strings/ngrams.py)
- [refinery/units/strings/pf.py](refinery/units/strings/pf.py)
- [refinery/units/strings/rep.py](refinery/units/strings/rep.py)
- [refinery/units/strings/snip.py](refinery/units/strings/snip.py)
- [refinery/units/strings/trim.py](refinery/units/strings/trim.py)
- [test/units/crypto/cipher/test_codebook.py](test/units/crypto/cipher/test_codebook.py)
- [test/units/encoding/test_a85.py](test/units/encoding/test_a85.py)
- [test/units/encoding/test_b32.py](test/units/encoding/test_b32.py)
- [test/units/encoding/test_b58.py](test/units/encoding/test_b58.py)
- [test/units/encoding/test_b62.py](test/units/encoding/test_b62.py)
- [test/units/encoding/test_b85.py](test/units/encoding/test_b85.py)
- [test/units/encoding/test_b92.py](test/units/encoding/test_b92.py)
- [test/units/encoding/test_base.py](test/units/encoding/test_base.py)
- [test/units/encoding/test_esc.py](test/units/encoding/test_esc.py)
- [test/units/encoding/test_z85.py](test/units/encoding/test_z85.py)
- [test/units/pattern/test_struct.py](test/units/pattern/test_struct.py)
- [test/units/strings/test_bruteforce.py](test/units/strings/test_bruteforce.py)
- [test/units/strings/test_ngrams.py](test/units/strings/test_ngrams.py)
- [test/units/strings/test_pf.py](test/units/strings/test_pf.py)
- [test/units/strings/test_snip.py](test/units/strings/test_snip.py)
- [test/units/strings/test_trim.py](test/units/strings/test_trim.py)

</details>



This section covers the `refinery` units dedicated to data encoding, decoding, and string manipulation. These units facilitate the transformation of binary data into various text-based representations (and vice versa), as well as structural parsing and modification of string-like data.

## Binary-to-Text Encodings

The `refinery.units.encoding` package contains units for standard and non-standard binary-to-text encodings. These units typically implement both `process` (decoding) and `reverse` (encoding) methods.

### Base Encodings

Refinery provides a unified `base` unit for arbitrary numeric bases and specialized units for common formats.

*   **`base`**: A generic unit for encoding and decoding integers in arbitrary bases using custom alphabets. It supports bases from 2 up to the length of the provided alphabet [refinery/units/encoding/base.py:19-23](). It can handle little-endian or big-endian byte orders [refinery/units/encoding/base.py:31-31]().
*   **`b64`**: Implements Base64 encoding/decoding. It automatically detects and handles URL-safe alphabets (using `-` and `_`) [refinery/units/encoding/b64.py:29-31]().
*   **`b85` / `a85` / `z85`**: Implements various Base85 flavors. The `b85` unit uses the RFC 1924 alphabet [refinery/units/encoding/b85.py:9-14](), while `a85` (Adobe) and `z85` (ZeroMQ) use their respective standards.
*   **`hex`**: Converts between binary and hexadecimal strings.
*   **Other Bases**: Units for `b32`, `b58`, `b62`, and `b92` are available for specialized encoding schemes.

### Escaping and Literals

Units in this category handle string literals and escape sequences commonly found in source code or configuration files.

*   **`esc`**: Converts C-like string literals with backslash escape sequences (e.g., `\n`, `\x41`, `\u0041`) [refinery/units/encoding/esc.py:9-12](). It supports a `greedy` mode to handle malformed sequences [refinery/units/encoding/esc.py:45-46]() and can automatically strip or add quotes [refinery/units/encoding/esc.py:47-50]().
*   **`escps` / `escvb`**: Specialized units for PowerShell and Visual Basic string escaping rules.
*   **`ps1str`**: Specifically designed to handle PowerShell's unique string literal formats, including backtick escapes.

### Natural Language Space to Code Entity Space: Encodings

The following diagram maps common encoding concepts to their implementation classes within the `refinery` codebase.

| Encoding Concept | Refinery Unit Class | Implementation File |
| :--- | :--- | :--- |
| Generic Base-N | `base` | [refinery/units/encoding/base.py:19]() |
| Standard Base64 | `b64` | [refinery/units/encoding/b64.py:9]() |
| Hexadecimal | `hex` | [refinery/units/encoding/hex.py:1]() |
| C-Style Escaping | `esc` | [refinery/units/encoding/esc.py:9]() |
| PowerShell Strings | `ps1str` | [refinery/units/encoding/ps1str.py:1]() |

Sources: [refinery/units/encoding/base.py:1-141](), [refinery/units/encoding/b64.py:1-31](), [refinery/units/encoding/esc.py:1-115]()

---

## Structured Data Parsing

### The `struct` Unit

The `struct` unit is a powerful tool for parsing structured binary data into metadata variables. It uses an extended version of the Python `struct` format [refinery/units/pattern/struct_parser.py:21-24]().

**Extended Format Codes:**
*   `a`: Null-terminated ASCII string [refinery/units/pattern/struct_parser.py:31-31]().
*   `u`: Encoded, null-terminated UTF16 string [refinery/units/pattern/struct_parser.py:32-32]().
*   `w`: Decoded, null-terminated UTF16 string [refinery/units/pattern/struct_parser.py:33-33]().
*   `g`: Microsoft GUID values [refinery/units/pattern/struct_parser.py:34-34]().
*   `E`: 7-bit encoded integers (Varints) [refinery/units/pattern/struct_parser.py:35-35]().

**Advanced Syntax:**
The unit supports named fields using the syntax `{name:format}`. The `format` can be another struct string or a length variable [refinery/units/pattern/struct_parser.py:40-53](). For example, `I{data:{}}` reads a 32-bit integer length prefix followed by that many bytes into a variable named `data`.

### Data Flow in `struct` Parsing

The diagram below illustrates how the `struct` unit processes an input chunk and populates the `LazyMetaOracle`.

"Data Flow: Struct Parsing"
```mermaid
graph TD
    Input["Input Chunk (Data)"] --> Reader["StructReader (refinery.lib.structures)"]
    Spec["Format Spec (e.g., 'L{n:I}{data:{n}}')"] --> Parser["struct.process()"]
    Reader --> Parser
    Parser --> Meta["LazyMetaOracle (refinery.lib.meta)"]
    Parser --> Output["Output Chunk"]
    
    subgraph Parsing_Logic ["struct.process() Loop"]
        P1["Read Prefix (e.g., 'L')"]
        P2["Extract Named Field (e.g., 'n')"]
        P3["Apply Field Format (e.g., 'I')"]
        P4["Update Meta Context"]
    end
    
    Parser --- Parsing_Logic
```
Sources: [refinery/units/pattern/struct_parser.py:101-150](), [refinery/lib/structures.py:1-50]()

---

## String Manipulation Units

Refinery includes several units for surgical modification of binary strings.

### Slicing and Snipping
*   **`snip`**: Extracts data using Python slice syntax (e.g., `start:stop:step`) [refinery/units/strings/snip.py:7-18](). It supports a `stream` mode where subsequent slices are relative to the end of the previous one [refinery/units/strings/snip.py:24-26](). It can also be used to `remove` the specified slices from the data [refinery/units/strings/snip.py:27-28]().

### Cleaning and Padding
*   **`trim`**: Removes specific byte sequences (junk) from the beginning and end of data [refinery/units/strings/trim.py:7-10](). By default, it trims whitespace. It includes a `_trimfast` optimization for repetitive junk strings [refinery/units/strings/trim.py:24-61]().
*   **`rep`**: Repeats the input data a specified number of times.

### Formatting and Concatenation
*   **`cfmt` / `pf`**: Used for formatting strings using metadata variables. `pf` (path format) is often used to rename chunks based on extracted metadata.
*   **`ccp` / `cca`**: "Conditional Concatenate Prefix/Append". These units add data to the beginning or end of a chunk if it doesn't already exist there.

### Analysis and Brute Force
*   **`bruteforce`**: Generates all possible combinations of an alphabet for a given length range, populating a meta variable for each iteration [refinery/units/strings/bruteforce.py:11-17]().
*   **`ngrams`**: Extracts all n-grams of a specified size from the input.

### Code Mapping: String Operations

"Code Entity Mapping: String Operations"
```mermaid
graph LR
    subgraph Units ["refinery.units.strings"]
        SNIP["snip.py: snip"]
        TRIM["trim.py: trim"]
        BRUTE["bruteforce.py: bruteforce"]
        NGRAM["ngrams.py: ngrams"]
    end

    subgraph Logic ["Internal Functions"]
        TFAST["_trimfast()"]
        ALPH["_alphabet()"]
    end

    TRIM --> TFAST
    BRUTE --> ALPH
```
Sources: [refinery/units/strings/snip.py:7-30](), [refinery/units/strings/trim.py:7-22](), [refinery/units/strings/bruteforce.py:11-41]()

---

## Miscellaneous Operations

*   **`atbash`**: Implements the Atbash cipher, a monoalphabetic substitution cipher.
*   **`puny`**: Encodes and decodes Punycode (RFC 3492), used for Internationalized Domain Names (IDN).
*   **`u16`**: A shortcut unit for converting between UTF-8 and UTF-16 encoding, frequently used when analyzing malware that uses wide-character strings.
*   **`wshenc`**: Decodes Windows Script Host (WSH) encoded scripts (`.vbe`, `.jse`).

Sources: [refinery/units/encoding/atbash.py:1-10](), [refinery/units/encoding/b58.py:1-20](), [refinery/units/encoding/b92.py:1-20]()

---

# Page: Obfuscation Deobfuscation

# Obfuscation Deobfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/deobfuscation.py](refinery/lib/deobfuscation.py)
- [refinery/units/obfuscation/ps1/__init__.py](refinery/units/obfuscation/ps1/__init__.py)
- [refinery/units/obfuscation/ps1/all.py](refinery/units/obfuscation/ps1/all.py)
- [refinery/units/obfuscation/ps1/b64convert.py](refinery/units/obfuscation/ps1/b64convert.py)
- [refinery/units/obfuscation/ps1/cases.py](refinery/units/obfuscation/ps1/cases.py)
- [refinery/units/obfuscation/ps1/concat.py](refinery/units/obfuscation/ps1/concat.py)
- [refinery/units/obfuscation/ps1/encodings.py](refinery/units/obfuscation/ps1/encodings.py)
- [refinery/units/obfuscation/ps1/format.py](refinery/units/obfuscation/ps1/format.py)
- [refinery/units/obfuscation/ps1/stringreplace.py](refinery/units/obfuscation/ps1/stringreplace.py)
- [refinery/units/obfuscation/ps1/typecast.py](refinery/units/obfuscation/ps1/typecast.py)
- [refinery/units/obfuscation/ps1/uncurly.py](refinery/units/obfuscation/ps1/uncurly.py)
- [refinery/units/obfuscation/vba/__init__.py](refinery/units/obfuscation/vba/__init__.py)
- [refinery/units/obfuscation/vba/all.py](refinery/units/obfuscation/vba/all.py)
- [refinery/units/obfuscation/vba/arithmetic.py](refinery/units/obfuscation/vba/arithmetic.py)
- [refinery/units/obfuscation/vba/brackets.py](refinery/units/obfuscation/vba/brackets.py)
- [refinery/units/obfuscation/vba/char.py](refinery/units/obfuscation/vba/char.py)
- [refinery/units/obfuscation/vba/concat.py](refinery/units/obfuscation/vba/concat.py)
- [refinery/units/obfuscation/vba/stringreplace.py](refinery/units/obfuscation/vba/stringreplace.py)
- [refinery/units/obfuscation/vba/stringreverse.py](refinery/units/obfuscation/vba/stringreverse.py)
- [test/units/obfuscation/ps1/test_all.py](test/units/obfuscation/ps1/test_all.py)
- [test/units/obfuscation/ps1/test_cases.py](test/units/obfuscation/ps1/test_cases.py)
- [test/units/obfuscation/ps1/test_concat.py](test/units/obfuscation/ps1/test_concat.py)
- [test/units/obfuscation/ps1/test_format.py](test/units/obfuscation/ps1/test_format.py)
- [test/units/obfuscation/ps1/test_stringreplace.py](test/units/obfuscation/ps1/test_stringreplace.py)
- [test/units/obfuscation/vba/test_all.py](test/units/obfuscation/vba/test_all.py)
- [test/units/obfuscation/vba/test_arithmetic.py](test/units/obfuscation/vba/test_arithmetic.py)
- [test/units/obfuscation/vba/test_stringreplace.py](test/units/obfuscation/vba/test_stringreplace.py)
- [test/units/strings/test_concat.py](test/units/strings/test_concat.py)

</details>



The `refinery` framework provides a comprehensive suite of units designed to automate the deobfuscation of scripting languages frequently used in malware, specifically **PowerShell (PS1)** and **Visual Basic for Applications (VBA)**. These units are implemented as specialized `Deobfuscator` classes that apply iterative transformations to script source code to recover the original logic.

## Deobfuscation Library

The core logic for safe evaluation and expression parsing resides in `refinery.lib.deobfuscation`. This library is designed to evaluate expressions (like arithmetic or string manipulations) without executing arbitrary code, using Python's `ast` (Abstract Syntax Tree) module.

### Cautious Evaluation

The `cautious_eval` function is the primary engine for safe deobfuscation. It parses a string into a Python AST and ensures that only a strict subset of node types is present before evaluation [refinery/lib/deobfuscation.py:98-115]().

| Function | Purpose |
| :--- | :--- |
| `cautious_parse` | Validates that an expression only contains allowed AST nodes (e.g., `ast.BinOp`, `ast.Constant`) [refinery/lib/deobfuscation.py:44-95](). |
| `cautious_eval` | Compiles and evaluates a validated AST in a controlled environment [refinery/lib/deobfuscation.py:98-115](). |
| `names_in_expression` | Extracts variable names accessed within an AST for dependency tracking [refinery/lib/deobfuscation.py:140-158](). |

### Logic Flow: Safe Expression Evaluation

This diagram illustrates how the library bridges raw script text to a safe Python result.

```mermaid
graph TD
    subgraph "Natural Language Space (Script Content)"
        RAW["Raw Expression String"]
    end

    subgraph "Code Entity Space (refinery.lib.deobfuscation)"
        CP["cautious_parse()"]
        AST["ast.Expression"]
        WALK["ast.walk()"]
        VAL["_ALLOWED_NODE_TYPES"]
        CE["cautious_eval()"]
    end

    RAW --> CP
    CP --> AST
    AST --> WALK
    WALK --> VAL
    VAL -- "Validation Success" --> CE
    CE -- "Result" --> OUT["Python Literal"]
```

**Sources:** [refinery/lib/deobfuscation.py:16-115]()

---

## PowerShell Deobfuscation

PowerShell deobfuscation is handled by the `deob_ps1` unit, which acts as a container for multiple specialized subunits. It iteratively applies these units until no further changes are detected [refinery/units/obfuscation/ps1/all.py:25-51]().

### Subunits and Techniques

The following units are part of the `deob_ps1` pipeline [refinery/units/obfuscation/ps1/all.py:27-39]():

*   **`deob_ps1_format`**: Resolves format string obfuscation like `"{0}{1}" -f 'a','b'` into `"ab"` [refinery/units/obfuscation/ps1/format.py:11-19]().
*   **`deob_ps1_stringreplace`**: Simulates `.Replace()` and `-replace` operators on string literals [refinery/units/obfuscation/ps1/stringreplace.py:11-18]().
*   **`deob_ps1_typecast`**: Converts typecasts like `[char]0x41` to `'A'` or `[char[]](65,66)` to `"AB"` [refinery/units/obfuscation/ps1/typecast.py:11-15]().
*   **`deob_ps1_cases`**: Normalizes randomized casing (e.g., `sEt-iTeM` to `Set-Item`).
*   **`deob_ps1_concat`**: Joins adjacent string literals or those joined by `+`.
*   **`deob_ps1_uncurly`**: Removes unnecessary curly braces from variable names.
*   **`deob_ps1_b64convert`**: Detects and decodes Base64 strings converted via `[Convert]::FromBase64String`.

### PowerShell String Handling

The `refinery.units.obfuscation.ps1` module provides utilities for handling PowerShell's complex string quoting and escaping rules, including backtick escapes and double-quote doubling [refinery/units/obfuscation/ps1/__init__.py:10-101]().

| Function | Description |
| :--- | :--- |
| `string_unquote` | Strips quotes and handles internal escaping/unescaping [refinery/units/obfuscation/ps1/__init__.py:65-78](). |
| `string_apply` | Higher-order function that applies a transformation to the content of a quoted string while preserving valid PS1 syntax [refinery/units/obfuscation/ps1/__init__.py:104-116](). |
| `dq_unescape` | Handles PowerShell double-quote specific unescaping logic [refinery/units/obfuscation/ps1/__init__.py:10-62](). |

**Sources:** [refinery/units/obfuscation/ps1/all.py:25-51](), [refinery/units/obfuscation/ps1/format.py:11-80](), [refinery/units/obfuscation/ps1/typecast.py:11-70](), [refinery/units/obfuscation/ps1/__init__.py:1-122]()

---

## VBA Deobfuscation

Similar to PowerShell, VBA deobfuscation is orchestrated by `deob_vba`, which runs a loop of specialized subunits [refinery/units/obfuscation/vba/all.py:23-47]().

### Subunits and Techniques

*   **`deob_vba_arithmetic`**: Evaluates complex arithmetic expressions often used to hide character codes. It supports VBA-specific integer literals like `&H` (hex), `&O` (octal), and `&B` (binary) [refinery/units/obfuscation/vba/arithmetic.py:14-36]().
*   **`deob_vba_char_function`**: Resolves `Chr()`, `ChrW()`, and `ChrB()` calls into their character equivalents.
*   **`deob_vba_concat`**: Merges strings joined by `&` or `+`.
*   **`deob_vba_stringreplace`**: Resolves VBA `Replace()` function calls.
*   **`deob_vba_stringreverse`**: Resolves `StrReverse()` calls.
*   **`deob_vba_brackets`**: Removes redundant parentheses.
*   **`deob_vba_comments`**: Strips VBA comments (starting with `'` or `Rem`).

### VBA Arithmetic Resolution

The `deob_vba_arithmetic` unit uses `cautious_eval` but must first normalize VBA syntax to Python syntax (e.g., replacing the exponentiation operator `^` with `**`) [refinery/units/obfuscation/vba/arithmetic.py:10-11](). It also handles the evaluation of expressions nested within brackets [refinery/units/obfuscation/vba/arithmetic.py:37-83]().

### Data Flow: VBA Deobfuscation Pipeline

This diagram shows how the `deob_vba` unit coordinates various subunits to clean a script.

```mermaid
graph LR
    subgraph "Code Entity Space (refinery.units.obfuscation.vba)"
        START["deob_vba.deobfuscate()"]
        C1["deob_vba_comments"]
        C2["deob_vba_char_function"]
        C3["deob_vba_arithmetic"]
        C4["deob_vba_concat"]
        END["Iterative Loop Check"]
    end

    INPUT["Obfuscated VBA"] --> START
    START --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> END
    END -- "Changes Detected" --> START
    END -- "No Changes" --> OUTPUT["Deobfuscated VBA"]
```

**Sources:** [refinery/units/obfuscation/vba/all.py:23-47](), [refinery/units/obfuscation/vba/arithmetic.py:14-88]()

---

## Technical Implementation Details

### The Deobfuscator Base Class

All deobfuscation units inherit from `Deobfuscator` or `IterativeDeobfuscator`. These classes provide a standard interface for string manipulation and logging.

### String Literals Management

The `StringLiterals` class (and its PowerShell-specific subclass `Ps1StringLiterals`) is used to identify and protect string literals during deobfuscation. This prevents units from accidentally "deobfuscating" code that is actually inside a string literal where it shouldn't be touched.

*   **`outside` decorator**: Used to mark functions that should only operate on code *not* contained within string literals [refinery/units/obfuscation/vba/arithmetic.py:30-31](), [refinery/units/obfuscation/ps1/typecast.py:20-21]().

### Arithmetic Expression Matching

The `deob_vba_arithmetic` unit uses a complex regular expression to identify potential arithmetic chains involving integers, floats, and operators:
`R'(?:{i}|{f}|[-+(])(?:[^\S\r\n]{0,20}(?:{i}|{f}|[-%|&~<>()+/*^]))+'` [refinery/units/obfuscation/vba/arithmetic.py:85-86]().

**Sources:** [refinery/units/obfuscation/vba/arithmetic.py:14-88](), [refinery/units/obfuscation/ps1/typecast.py:11-69](), [refinery/units/obfuscation/ps1/__init__.py:119-122]()

---

# Page: Advanced Analysis

# Advanced Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/exceptions.py](refinery/lib/exceptions.py)
- [refinery/lib/executable.py](refinery/lib/executable.py)
- [refinery/lib/inno/__init__.py](refinery/lib/inno/__init__.py)
- [refinery/lib/inno/archive.py](refinery/lib/inno/archive.py)
- [refinery/lib/inno/emulator.py](refinery/lib/inno/emulator.py)
- [refinery/lib/inno/ifps.py](refinery/lib/inno/ifps.py)
- [refinery/lib/inno/symbols.py](refinery/lib/inno/symbols.py)
- [refinery/lib/intervals.py](refinery/lib/intervals.py)
- [refinery/lib/lief.py](refinery/lib/lief.py)
- [refinery/units/formats/archive/innopwd.py](refinery/units/formats/archive/innopwd.py)
- [refinery/units/formats/archive/xtinno.py](refinery/units/formats/archive/xtinno.py)
- [refinery/units/formats/exe/vstack.py](refinery/units/formats/exe/vstack.py)
- [refinery/units/formats/ifps.py](refinery/units/formats/ifps.py)
- [refinery/units/formats/ifpsstr.py](refinery/units/formats/ifpsstr.py)
- [test/lib/test_emulator.py](test/lib/test_emulator.py)
- [test/lib/test_interval.py](test/lib/test_interval.py)
- [test/units/formats/archive/test_innopwd.py](test/units/formats/archive/test_innopwd.py)
- [test/units/formats/archive/test_xtinno.py](test/units/formats/archive/test_xtinno.py)
- [test/units/formats/exe/test_vstack.py](test/units/formats/exe/test_vstack.py)
- [test/units/formats/test_ifps.py](test/units/formats/test_ifps.py)

</details>



Advanced Analysis provides Binary Refinery's sophisticated capabilities for dynamic analysis and specialized format processing. This system combines executable emulation for runtime analysis with specialized analyzers for complex installer and archive formats.

For basic executable format processing, see [Format Processing](#3.1). For cryptographic operations that may complement emulation analysis, see [Cryptographic Operations](#3.4).

## System Architecture

**Advanced Analysis Architecture Overview**

```mermaid
graph TB
    subgraph "AdvancedAnalysis" ["Advanced Analysis Framework"]
        EmuSys["Executable Emulation"]
        SpecSys["Specialized Analyzers"]
        NetSys["Network & System Formats"]
        ScriptSys["Script & Python Analysis"]
    end
    
    subgraph "EmulationCore" ["Emulation Core"]
        vstack["vstack.py"]
        Emulator["Emulator (lib/emulator.py)"]
        VStackEmulatorMixin["VStackEmulator (vstack.py)"]
    end
    
    subgraph "Engines" ["Emulation Engines"]
        UnicornEmulator["UnicornEmulator"]
        SpeakeasyEmulator["SpeakeasyEmulator"] 
        IcicleEmulator["IcicleEmulator"]
    end
    
    subgraph "SpecializedFormats" ["Format Analyzers"]
        InnoSetup["Inno Setup Analysis"]
        NSISAnalysis["NSIS Analysis"]
        BatchPython["Batch & Python Analysis"]
    end
    
    EmuSys --> vstack
    vstack --> VStackEmulatorMixin
    VStackEmulatorMixin --> Emulator
    Emulator --> UnicornEmulator
    Emulator --> SpeakeasyEmulator
    Emulator --> IcicleEmulator
    
    SpecSys --> InnoSetup
    SpecSys --> NSISAnalysis
    ScriptSys --> BatchPython
```

Sources: [refinery/units/formats/exe/vstack.py:129-131](), [refinery/lib/emulator.py:135-138](), [refinery/lib/emulator.py:646-646](), [refinery/lib/emulator.py:752-752](), [refinery/lib/emulator.py:861-861]()

The advanced analysis system provides four main capabilities:
- **Executable Emulation**: Dynamic analysis through CPU emulation with multiple backend engines. For details, see [Executable Emulation](#4.1).
- **Inno Setup and NSIS Analysis**: Specialized analysis of installers including IFPS bytecode emulation. For details, see [Inno Setup and NSIS Analysis](#4.2).
- **Network and System Formats**: Processing of PCAPs, event logs, and system artifacts. For details, see [Network and System Formats](#4.3).
- **Batch and Python Analysis**: Emulation of Windows batch scripts and extraction of Python executables. For details, see [Batch Script and Python Analysis](#4.4).

## Executable Emulation

The executable emulation system provides dynamic analysis capabilities through multiple emulation engines. The `vstack` unit serves as the primary interface, offering CPU emulation with memory tracking and data extraction for various executable formats.

### Emulation Architecture

**Core Emulation Class Hierarchy**

```mermaid
classDiagram
    class Emulator {
        +Executable exe
        +EmuState state
        +Hook hooks
        +reset(state)
        +emulate(start, end)
        +call(function)
        +mem_read(address, size)
        +mem_write(address, data)
    }
    
    class VStackEmulator {
        +stackrange()
        +hook_api_call()
        +hook_mem_read()
        +hook_mem_write()
    }
    
    class EmuState {
        +EmuConfig cfg
        +int expected_address
        +list callstack
        +MemoryIntervalUnion memory
        +dict synthesized
        +dict visits
        +log(msg)
        +write(address, data)
    }
    
    class EmuConfig {
        +bool wait_calls
        +bool skip_calls
        +slice write_range
        +int max_visits
    }
    
    Emulator <|-- UnicornEmulator
    Emulator <|-- SpeakeasyEmulator
    Emulator <|-- IcicleEmulator
    VStackEmulator --|> Emulator
    EmuState --> EmuConfig
    VStackEmulator --> EmuState
```

Sources: [refinery/lib/emulator.py:135-145](), [refinery/units/formats/exe/vstack.py:72-91](), [refinery/units/formats/exe/vstack.py:129-131](), [refinery/units/formats/exe/vstack.py:36-69]()

### Emulation Engines

The system supports multiple backend engines through the `Engine` enumeration:

| Engine | Implementation | Capabilities |
|--------|---------------|-------------|
| `unicorn` | `UnicornEmulator` | General-purpose CPU emulation using the Unicorn engine [refinery/lib/emulator.py:646-750](). |
| `speakeasy` | `SpeakeasyEmulator` | Windows kernel and user-mode API emulation via Speakeasy [refinery/lib/emulator.py:861-1000](). |
| `icicle` | `IcicleEmulator` | High-performance emulation using the Icicle engine [refinery/lib/emulator.py:752-859](). |

Sources: [refinery/units/formats/exe/vstack.py:32-32](), [refinery/lib/emulator.py:646-1000]()

### Hook System and Memory Tracking

The emulation framework uses a `Hook` system to intercept execution events [refinery/lib/emulator.py:115-133](). Memory writes and modifications are tracked using the `MemoryIntervalUnion` class, which manages disjoint memory regions and their contents [refinery/lib/intervals.py:211-233]().

Sources: [refinery/lib/emulator.py:115-133](), [refinery/lib/intervals.py:211-233](), [refinery/units/formats/exe/vstack.py:87-87]()

## Inno Setup Analysis System

Binary Refinery provides comprehensive analysis capabilities for Inno Setup installers through a specialized emulation system that understands the IFPS (Inno Pascal Script) bytecode format.

### Architecture Overview

```mermaid
graph TB
    subgraph "Inno Components"
        ARC["InnoArchive (lib/inno/archive.py)"]
        IFP["IFPSFile (lib/inno/ifps.py)"]
        EMU["InnoSetupEmulator (lib/inno/emulator.py)"]
    end
    
    subgraph "Analysis Units"
        EXT["xtinno"]
        PWD["innopwd"]
        DIS["ifps"]
    end
    
    ARC --> IFP
    IFP --> EMU
    
    ARC --> EXT
    EMU --> PWD
    IFP --> DIS
```

Sources: [refinery/lib/inno/archive.py:29-31](), [refinery/lib/inno/emulator.py:47-68](), [refinery/units/formats/archive/xtinno.py:4-9](), [refinery/units/formats/archive/innopwd.py:3-13]()

### IFPS Emulation Engine

The `InnoSetupEmulator` provides a complete runtime environment for executing Inno Setup scripts. It manages `Variable` instances that represent Pascal script data types [refinery/lib/inno/emulator.py:101-210]().

- **`IFPSFile`**: Handles parsing and disassembly of compiled Pascal scripts [refinery/lib/inno/ifps.py:7-27]().
- **`Variable[T]`**: Represents global or stack variables, handling complex types like `TRecord` and `TArray` [refinery/lib/inno/emulator.py:101-238]().
- **`innopwd`**: Recovers installer passwords by emulating the setup process and monitoring for `NewPassword` events [refinery/units/formats/archive/innopwd.py:16-70]().

Sources: [refinery/lib/inno/emulator.py:6-7](), [refinery/lib/inno/ifps.py:1-4](), [refinery/units/formats/archive/innopwd.py:16-70]()

## Network and System Formats

This subsystem processes various forensic and network artifacts. It includes units for:
- **PCAP Processing**: Extraction of HTTP streams from network captures.
- **System Artifacts**: Parsing of Windows Event Logs (`evtx`), Registry hives (`winreg`), and Shortcut files (`lnk`).
- **Binary Formats**: Handling of ASN.1, Java Class files, and PHP serialization.

For details, see [Network and System Formats](#4.3).

## Batch and Python Analysis

This system focuses on script-based threats and packed Python applications:
- **Batch Emulation**: The `bat` unit implements a full lexer and parser to emulate complex Windows batch scripts.
- **Python Extraction**: The `xtpyi` unit extracts scripts from PyInstaller executables.
- **Bytecode Analysis**: Units like `pym` and `pyc` handle Python marshal data and bytecode disassembly.

For details, see [Batch Script and Python Analysis](#4.4).

## Miscellaneous Analysis Units

Additional specialized units provide capabilities for:
- **Key Detection**: `autoxor` and `xkey` for automated cryptographic key discovery.
- **Format Identification**: Integration with `magic` and MIME detection.
- **Platform Analysis**: Metadata extraction for MachO (`machometa`) and ELF (`elfslice`) files.

For details, see [Miscellaneous Analysis Units](#4.5).

---

# Page: Executable Emulation

# Executable Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/emulator/__init__.py](refinery/lib/emulator/__init__.py)
- [refinery/lib/emulator/abstract.py](refinery/lib/emulator/abstract.py)
- [refinery/lib/emulator/ic.py](refinery/lib/emulator/ic.py)
- [refinery/lib/emulator/se.py](refinery/lib/emulator/se.py)
- [refinery/lib/emulator/uc.py](refinery/lib/emulator/uc.py)
- [refinery/lib/emulator/uc_shared.py](refinery/lib/emulator/uc_shared.py)
- [refinery/lib/exceptions.py](refinery/lib/exceptions.py)
- [refinery/lib/executable.py](refinery/lib/executable.py)
- [refinery/lib/intervals.py](refinery/lib/intervals.py)
- [refinery/lib/lief.py](refinery/lib/lief.py)
- [refinery/lib/shared/capstone.py](refinery/lib/shared/capstone.py)
- [refinery/lib/shared/decompyle3.py](refinery/lib/shared/decompyle3.py)
- [refinery/lib/shared/icicle.py](refinery/lib/shared/icicle.py)
- [refinery/lib/shared/orjson.py](refinery/lib/shared/orjson.py)
- [refinery/lib/shared/pefile.py](refinery/lib/shared/pefile.py)
- [refinery/lib/shared/pyppmd.py](refinery/lib/shared/pyppmd.py)
- [refinery/lib/shared/smda.py](refinery/lib/shared/smda.py)
- [refinery/lib/shared/speakeasy.py](refinery/lib/shared/speakeasy.py)
- [refinery/lib/shared/uncompyle6.py](refinery/lib/shared/uncompyle6.py)
- [refinery/lib/shared/unicorn.py](refinery/lib/shared/unicorn.py)
- [refinery/lib/shared/xdis.py](refinery/lib/shared/xdis.py)
- [refinery/units/formats/archive/xtdmp.py](refinery/units/formats/archive/xtdmp.py)
- [refinery/units/formats/exe/vstack.py](refinery/units/formats/exe/vstack.py)
- [test/lib/test_emulator.py](test/lib/test_emulator.py)
- [test/lib/test_interval.py](test/lib/test_interval.py)
- [test/units/formats/exe/test_vstack.py](test/units/formats/exe/test_vstack.py)

</details>



This document covers the executable emulation system in refinery, which provides dynamic analysis capabilities for PE, ELF, and MachO executables as well as raw shellcode. The system uses multiple emulation engines (Unicorn, Speakeasy, and Icicle) to execute code and extract data patches written to memory during emulation.

For static analysis of executable formats, see [PE File Analysis](#3.1.2). For archive extraction from installer formats, see [Inno Setup and NSIS Analysis](#4.2).

## System Architecture

The executable emulation system is built around a layered architecture with pluggable emulation engines. The `vstack` unit serves as the primary entry point, utilizing an abstraction layer to interface with specific backends.

```mermaid
graph TB
    subgraph "User Interface Layer"
        vstack["vstack (refinery.units.formats.exe.vstack)"]
    end
    
    subgraph "Emulator Abstraction"
        EmulatorBase["Emulator[E,R,T] (refinery.lib.emulator.abstract)"]
        RawMetalEmulator["RawMetalEmulator[E,R,T] (refinery.lib.emulator.abstract)"] 
        EmuFactory["EmuFactory (refinery.units.formats.exe.vstack)"]
    end
    
    subgraph "Engine Implementations"
        UnicornEmulator["UnicornEmulator (refinery.lib.emulator.uc)"]
        SpeakeasyEmulator["SpeakeasyEmulator (refinery.lib.emulator.se)"] 
        IcicleEmulator["IcicleEmulator (refinery.lib.emulator.ic)"]
    end
    
    subgraph "Supporting Systems"
        Executable["Executable (refinery.lib.executable)"]
        MemoryIntervalUnion["MemoryIntervalUnion (refinery.lib.intervals)"]
        EmuState["EmuState (refinery.units.formats.exe.vstack)"]
        EmuConfig["EmuConfig (refinery.units.formats.exe.vstack)"]
    end
    
    vstack --> EmuFactory
    EmuFactory --> EmulatorBase
    EmulatorBase --> RawMetalEmulator
    
    RawMetalEmulator --> UnicornEmulator
    RawMetalEmulator --> IcicleEmulator
    EmulatorBase --> SpeakeasyEmulator
    
    EmulatorBase --> Executable
    EmuFactory --> MemoryIntervalUnion
    EmuFactory --> EmuState
    vstack --> EmuConfig
```

Sources: [refinery/units/formats/exe/vstack.py:111-131](), [refinery/lib/emulator/abstract.py:173-231](), [refinery/lib/executable.py:1-9]()

## Emulation Engines

The system supports three different emulation engines, each with distinct characteristics. The `Engine` enum handles the dynamic loading of these backends.

| Engine | Class | Module | Features |
|--------|-------|--------|----------|
| **Unicorn** | `UnicornEmulator` | `refinery.lib.emulator.uc` | Mature, supports X86, ARM, MIPS, PPC, SPARC. Full hook support. |
| **Speakeasy** | `SpeakeasyEmulator` | `refinery.lib.emulator.se` | Specialized for Windows PE analysis with high-level API emulation. |
| **Icicle** | `IcicleEmulator` | `refinery.lib.emulator.ic` | Rust-based, fast, but currently lacks robust memory write hooks in the interface. |

```mermaid
graph LR
    subgraph "Engine Selection (refinery.lib.emulator.Engine)"
        EngineEnum["Engine Enum"]
        unicorn_flag["unicorn (uc)"]
        speakeasy_flag["speakeasy (se)"]
        icicle_flag["icicle (ic)"]
    end
    
    subgraph "Engine Classes"
        UnicornEmulator["UnicornEmulator"]
        SpeakeasyEmulator["SpeakeasyEmulator"]
        IcicleEmulator["IcicleEmulator"]
    end
    
    subgraph "Dependencies"
        unicorn_lib["unicorn (via refinery.lib.shared.unicorn)"]
        speakeasy_lib["speakeasy (via refinery.lib.shared.speakeasy)"]
        icicle_lib["icicle (via refinery.lib.shared.icicle)"]
    end
    
    EngineEnum --> unicorn_flag
    EngineEnum --> speakeasy_flag
    EngineEnum --> icicle_flag
    
    unicorn_flag --> UnicornEmulator
    speakeasy_flag --> SpeakeasyEmulator
    icicle_flag --> IcicleEmulator
    
    UnicornEmulator --> unicorn_lib
    SpeakeasyEmulator --> speakeasy_lib
    IcicleEmulator --> icicle_lib
```

Sources: [refinery/lib/emulator/__init__.py:31-48](), [refinery/lib/emulator/uc.py:22-51](), [refinery/lib/emulator/se.py:31-74](), [refinery/lib/emulator/ic.py:29-60]()

## The vstack Unit

The `vstack` unit is the primary interface for executable emulation. Its main purpose is to execute code and extract "stack strings" or other memory patches written during runtime. It uses `EmuFactory` to wrap a selected `Emulator` backend with specific logic for refinery's pipeline.

### Execution Flow
1.  **Loading**: Loads the input as an `Executable` or `ExecutableCodeBlob` [refinery/lib/emulator/abstract.py:194-204]().
2.  **Configuration**: Initializes `EmuConfig` and `EmuState` [refinery/units/formats/exe/vstack.py:35-91]().
3.  **Setup**: Maps segments, stack, and heap. Sets up registers and entry point [refinery/lib/emulator/abstract.py:534-575]().
4.  **Hooks**: Installs hooks for memory access, code execution, and API calls [refinery/units/formats/exe/vstack.py:142-267]().
5.  **Emulation**: Runs the emulator until a stop condition (timeout, invalid instruction, or target address) is met.
6.  **Extraction**: Iterates through the `MemoryIntervalUnion` in `EmuState` to yield memory patches as new chunks [refinery/units/formats/exe/vstack.py:100-101]().

Sources: [refinery/units/formats/exe/vstack.py:111-267](), [refinery/lib/emulator/abstract.py:184-231]()

## Emulator Abstraction Layer

The base `Emulator` class [refinery/lib/emulator/abstract.py:173-183]() provides a generic interface for memory and register manipulation. `RawMetalEmulator` extends this for engines that require manual memory mapping and stack management (Unicorn, Icicle).

### Key Components:
- **Registers**: Represented by the `Register` class, mapping common names (e.g., "eax") to internal codes [refinery/lib/emulator/abstract.py:72-100]().
- **Hooks**: Managed via the `Hook` bitmask (CodeExecute, MemoryWrite, ApiCall, etc.) [refinery/lib/emulator/abstract.py:111-128]().
- **Memory Access**: Defined by `MemAccess` flags (Read, Write, Execute, Unmapped) [refinery/lib/emulator/abstract.py:131-139]().

Sources: [refinery/lib/emulator/abstract.py:72-139]()

## Memory Tracking and Patch Extraction

Memory writes are captured using `MemoryIntervalUnion` [refinery/lib/intervals.py:211-233](). This structure automatically fuses adjacent or overlapping memory writes into continuous intervals, which is essential for recovering complete strings or buffers.

```mermaid
graph TB
    subgraph "Memory Event (refinery.lib.emulator.MemAccess)"
        MemWriteHook["hook_mem_write()"]
        WriteData["Address + Data"]
    end
    
    subgraph "State Storage (refinery.units.formats.exe.vstack.EmuState)"
        StateMemory["EmuState.memory"]
        MemoryIntervalUnion["MemoryIntervalUnion"]
    end
    
    subgraph "Interval Logic (refinery.lib.intervals)"
        IntervalMerging["addi() -> Automatic Merging"]
        InternalDict["_values: dict[int, bytearray]"]
    end
    
    MemWriteHook --> WriteData
    WriteData --> StateMemory
    StateMemory --> MemoryIntervalUnion
    MemoryIntervalUnion --> IntervalMerging
    IntervalMerging --> InternalDict
```

Sources: [refinery/lib/intervals.py:31-176](), [refinery/units/formats/exe/vstack.py:100-101]()

## State and Configuration

The emulation process is controlled by `EmuConfig` and tracked by `EmuState`.

- **EmuConfig**: Contains parameters like `stack_size`, `max_visits` (to prevent infinite loops), and logging toggles (`show_apis`, `show_code`) [refinery/units/formats/exe/vstack.py:35-68]().
- **EmuState**: Holds the live state of the emulation, including the `callstack`, `ticks` (instruction count), `visits` (per-address execution count), and the `memory` union [refinery/units/formats/exe/vstack.py:71-91]().

Sources: [refinery/units/formats/exe/vstack.py:35-91]()

## LIEF Integration

The `refinery.lib.executable` module uses **LIEF** to parse and abstract different executable formats. It provides a unified `Executable` interface for PE, ELF, and MachO files, allowing the emulator to be format-agnostic.

- **Range**: A utility class for handling byte ranges [refinery/lib/executable.py:70-118]().
- **Location**: Maps virtual addresses to physical offsets [refinery/lib/executable.py:134-147]().
- **Arch**: An enumeration of supported architectures and their pointer sizes [refinery/lib/executable.py:158-173]().

Sources: [refinery/lib/executable.py:70-173](), [refinery/lib/lief.py:164-177]()

---

# Page: Inno Setup and NSIS Analysis

# Inno Setup and NSIS Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/inno/__init__.py](refinery/lib/inno/__init__.py)
- [refinery/lib/inno/archive.py](refinery/lib/inno/archive.py)
- [refinery/lib/inno/emulator.py](refinery/lib/inno/emulator.py)
- [refinery/lib/inno/ifps.py](refinery/lib/inno/ifps.py)
- [refinery/lib/inno/symbols.py](refinery/lib/inno/symbols.py)
- [refinery/lib/thirdparty/pyflate.py](refinery/lib/thirdparty/pyflate.py)
- [refinery/units/compression/lzg.py](refinery/units/compression/lzg.py)
- [refinery/units/formats/archive/innopwd.py](refinery/units/formats/archive/innopwd.py)
- [refinery/units/formats/archive/xtgz.py](refinery/units/formats/archive/xtgz.py)
- [refinery/units/formats/archive/xtinno.py](refinery/units/formats/archive/xtinno.py)
- [refinery/units/formats/archive/xtnsis.py](refinery/units/formats/archive/xtnsis.py)
- [refinery/units/formats/archive/xtsim.py](refinery/units/formats/archive/xtsim.py)
- [refinery/units/formats/ifps.py](refinery/units/formats/ifps.py)
- [refinery/units/formats/ifpsstr.py](refinery/units/formats/ifpsstr.py)
- [test/units/compression/test_lzg.py](test/units/compression/test_lzg.py)
- [test/units/formats/archive/test_innopwd.py](test/units/formats/archive/test_innopwd.py)
- [test/units/formats/archive/test_xtinno.py](test/units/formats/archive/test_xtinno.py)
- [test/units/formats/archive/test_xtnsis.py](test/units/formats/archive/test_xtnsis.py)
- [test/units/formats/test_ifps.py](test/units/formats/test_ifps.py)

</details>



This document covers refinery's specialized analysis capabilities for Inno Setup installers and NSIS (Nullsoft Scriptable Install System) archives. This includes IFPS (Inno Pascal Script) emulation, archive extraction, password detection, and script disassembly.

## Overview

Refinery provides comprehensive tools for analyzing installer formats frequently used by both legitimate software and malware. The framework includes static parsing of archive structures and dynamic emulation of the embedded scripting engines.

### Analysis Architecture

The following diagram bridges the natural language concepts of installer analysis to the specific code entities in the `refinery.lib.inno` and `refinery.units` packages.

```mermaid
graph TB
    subgraph "Inno Setup Analysis [refinery/lib/inno/]"
        InnoArchive["InnoArchive [archive.py]"]
        IFPSFile["IFPSFile [ifps.py]"] 
        IFPSEmulator["IFPSEmulator [emulator.py]"]
        InnoSetupEmulator["InnoSetupEmulator [emulator.py]"]
    end
    
    subgraph "Processing Units [refinery/units/]"
        xtinno["xtinno [formats/archive/xtinno.py]"]
        xtnsis["xtnsis [formats/archive/xtnsis.py]"]
        innopwd["innopwd [formats/archive/innopwd.py]"]
        ifps["ifps [formats/ifps.py]"]
    end
    
    subgraph "Core Components"
        StreamHeader["StreamHeader [archive.py]"]
        SetupHeader["SetupHeader [archive.py]"]
        Variable["Variable [emulator.py]"]
        Instruction["Instruction [ifps.py]"]
    end
    
    InnoArchive --> xtinno
    InnoArchive --> innopwd
    IFPSFile --> ifps
    IFPSEmulator --> innopwd
    InnoSetupEmulator --> innopwd
    
    StreamHeader --> InnoArchive
    SetupHeader --> InnoArchive
    Variable --> IFPSEmulator
    Instruction --> IFPSEmulator
```

Sources: [refinery/lib/inno/archive.py:1-50](), [refinery/lib/inno/emulator.py:1-100](), [refinery/lib/inno/ifps.py:1-50](), [refinery/units/formats/archive/xtinno.py:1-30](), [refinery/units/formats/archive/xtnsis.py:1-30]()

## IFPS Script Analysis

The IFPS (Inno Pascal Script) system is the backbone of Inno Setup's custom logic. Refinery implements a full virtual machine to analyze these compiled scripts.

### IFPS Type System

The IFPS runtime uses a specialized type system. The `TC` (Type Code) enumeration defines the primitive and complex types available to the script.

| Type Code (`TC`) | Description | Width (bytes) | Code Entity |
|-----------|-------------|---------------|-------------------|
| `TC.U08` | Unsigned 8-bit | 1 | [refinery/lib/inno/ifps.py:158-158]() |
| `TC.S32` | Signed 32-bit | 4 | [refinery/lib/inno/ifps.py:163-163]() |
| `TC.AnsiString` | ANSI string | 4 | [refinery/lib/inno/ifps.py:167-167]() |
| `TC.Record` | Structure | - | [refinery/lib/inno/ifps.py:168-168]() |
| `TC.Pointer` | Pointer | 12 | [refinery/lib/inno/ifps.py:170-170]() |
| `TC.Variant` | Variant Type | 16 | [refinery/lib/inno/ifps.py:173-173]() |

The `Variable` class in `refinery.lib.inno.emulator` handles the runtime representation of these types, including recursive initialization of containers like `TRecord` and `TStaticArray`.

Sources: [refinery/lib/inno/ifps.py:153-215](), [refinery/lib/inno/emulator.py:101-214]()

### Virtual Machine and Instruction Set

The IFPS VM is stack-based. The `Op` enumeration defines the core bytecode instructions.

```mermaid
graph LR
    subgraph "Instruction Mapping"
        Assign["Op.Assign [0x00]"]
        Calculate["Op.Calculate [0x01]"] 
        Push["Op.Push [0x02]"]
        Call["Op.Call [0x05]"]
        Jump["Op.Jump [0x06]"]
        Compare["Op.Compare [0x0C]"]
    end
    
    subgraph "Arithmetic [AOp]"
        Add["AOp.Add"]
        Sub["AOp.Sub"]
        Mul["AOp.Mul"]
        Xor["AOp.Xor"]
    end
    
    subgraph "Comparison [COp]"
        GE["COp.GE [>=]"]
        NE["COp.NE [!=]"]
        EQ["COp.EQ [==]"]
    end

    Calculate --> Add
    Calculate --> Sub
    Calculate --> Mul
    Calculate --> Xor
    Compare --> GE
    Compare --> NE
    Compare --> EQ
```

Sources: [refinery/lib/inno/ifps.py:73-106](), [refinery/lib/inno/ifps.py:115-133](), [refinery/lib/inno/ifps.py:135-150]()

## Inno Setup Archive Analysis

Inno Setup archives consist of a header followed by multiple compressed and potentially encrypted streams.

### Archive Components and Extraction

The `InnoArchive` class parses the installer's internal structure, including the `TSetup` (metadata) and `TData` (file content) streams.

- **Version Detection**: The `InnoVersion` class handles parsing version strings (e.g., `5.5.0 (u)`) and flags like `IVF.UTF_16` or `IVF.InnoSX`.
- **Compression**: Supports `zlib` (Deflate), `bz2`, and `lzma` (both standard and Inno-specific variants).
- **Metadata**: The `xtinno` unit extracts installer metadata into synthetic files: `meta/setup.json` and `meta/files.json`.

Sources: [refinery/lib/inno/archive.py:79-166](), [refinery/lib/inno/archive.py:473-510](), [refinery/units/formats/archive/xtinno.py:55-68]()

### Password Detection (`innopwd`)

Many malware samples use password-protected Inno Setup installers where the password is generated or stored within the IFPS script. The `innopwd` unit automates the discovery of these passwords.

1. It initializes an `InnoSetupEmulator`.
2. It hooks into `NewPassword` events generated during script execution.
3. It validates captured passwords against encrypted files in the archive using `InnoArchive.check_password`.

Sources: [refinery/units/formats/archive/innopwd.py:16-70](), [refinery/lib/inno/emulator.py:593-607]()

## NSIS Analysis (`xtnsis`)

NSIS (Nullsoft Scriptable Install System) archives are handled by the `xtnsis` unit. Unlike Inno Setup, NSIS uses a simpler opcode-based scripting system.

### NSIS Extraction Logic

The `xtnsis` unit parses the NSIS header and entries. It supports several compression methods used by NSIS:
- **Copy**: No compression.
- **Zlib/Deflate**: Handled by the `DeflateFile` wrapper.
- **BZip2**: Uses `refinery.lib.thirdparty.pyflate.BZip2File`.
- **LZMA**: Standard LZMA with properties parsed via `parse_lzma_properties`.

### NSIS Opcodes

The `Op` enumeration in `xtnsis.py` maps NSIS bytecode to functional operations like `ExtractFile`, `WriteReg`, and `Call`.

Sources: [refinery/units/formats/archive/xtnsis.py:69-75](), [refinery/units/formats/archive/xtnsis.py:29-68](), [refinery/units/formats/archive/xtnsis.py:77-162]()

## External Symbol Library

The IFPS emulator relies on a library of known external function signatures to interact with the simulated environment. These are defined in `refinery/lib/inno/symbols.py`.

- **`IFPSAPI`**: Contains signatures for standard Inno Setup functions like `ExpandConstant`, `GetWindowsVersion`, and `CheckForMutexes`.
- **`IFPSClasses`**: Defines object-oriented structures such as `TStringList`, `TFileStream`, and `TWizardForm`.
- **Signature Parsing**: The `parse_decl` function converts Pascal-style declarations into `IFPSSignature` objects used by the emulator to handle arguments and return values.

Sources: [refinery/lib/inno/symbols.py:54-108](), [refinery/lib/inno/symbols.py:122-195](), [refinery/lib/inno/symbols.py:410-450]()

---

# Page: Network and System Formats

# Network and System Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/access.py](refinery/lib/access.py)
- [refinery/lib/asn1/cms.py](refinery/lib/asn1/cms.py)
- [refinery/lib/id.py](refinery/lib/id.py)
- [refinery/lib/json.py](refinery/lib/json.py)
- [refinery/lib/lnk/__init__.py](refinery/lib/lnk/__init__.py)
- [refinery/lib/lnk/extradata.py](refinery/lib/lnk/extradata.py)
- [refinery/lib/lnk/flags.py](refinery/lib/lnk/flags.py)
- [refinery/lib/lnk/header.py](refinery/lib/lnk/header.py)
- [refinery/lib/lnk/idlist.py](refinery/lib/lnk/idlist.py)
- [refinery/lib/lnk/linkinfo.py](refinery/lib/lnk/linkinfo.py)
- [refinery/lib/lnk/stringdata.py](refinery/lib/lnk/stringdata.py)
- [refinery/lib/pcap.py](refinery/lib/pcap.py)
- [refinery/lib/qr/__init__.py](refinery/lib/qr/__init__.py)
- [refinery/lib/qr/correct.py](refinery/lib/qr/correct.py)
- [refinery/lib/qr/decode.py](refinery/lib/qr/decode.py)
- [refinery/lib/qr/locate.py](refinery/lib/qr/locate.py)
- [refinery/lib/qr/tables.py](refinery/lib/qr/tables.py)
- [refinery/lib/vfs.py](refinery/lib/vfs.py)
- [refinery/units/encoding/u16.py](refinery/units/encoding/u16.py)
- [refinery/units/formats/archive/xtsql.py](refinery/units/formats/archive/xtsql.py)
- [refinery/units/formats/deserialize_php.py](refinery/units/formats/deserialize_php.py)
- [refinery/units/formats/evtx.py](refinery/units/formats/evtx.py)
- [refinery/units/formats/httprequest.py](refinery/units/formats/httprequest.py)
- [refinery/units/formats/httpresponse.py](refinery/units/formats/httpresponse.py)
- [refinery/units/formats/imgdb.py](refinery/units/formats/imgdb.py)
- [refinery/units/formats/imgto.py](refinery/units/formats/imgto.py)
- [refinery/units/formats/imgtp.py](refinery/units/formats/imgtp.py)
- [refinery/units/formats/java/__init__.py](refinery/units/formats/java/__init__.py)
- [refinery/units/formats/java/deserialize.py](refinery/units/formats/java/deserialize.py)
- [refinery/units/formats/lnk.py](refinery/units/formats/lnk.py)
- [refinery/units/formats/pcap.py](refinery/units/formats/pcap.py)
- [refinery/units/formats/pcap_http.py](refinery/units/formats/pcap_http.py)
- [refinery/units/formats/qr.py](refinery/units/formats/qr.py)
- [refinery/units/formats/stego.py](refinery/units/formats/stego.py)
- [refinery/units/formats/winreg.py](refinery/units/formats/winreg.py)
- [refinery/units/meta/iffid.py](refinery/units/meta/iffid.py)
- [test/lib/test_id.py](test/lib/test_id.py)
- [test/lib/test_vfs.py](test/lib/test_vfs.py)
- [test/units/formats/java/__init__.py](test/units/formats/java/__init__.py)
- [test/units/formats/java/test_deserialize.py](test/units/formats/java/test_deserialize.py)
- [test/units/formats/office/test_doctxt.py](test/units/formats/office/test_doctxt.py)
- [test/units/formats/pe/dotnet/test_dnds.py](test/units/formats/pe/dotnet/test_dnds.py)
- [test/units/formats/test_deserialize_php.py](test/units/formats/test_deserialize_php.py)
- [test/units/formats/test_httprequest.py](test/units/formats/test_httprequest.py)
- [test/units/formats/test_httpresponse.py](test/units/formats/test_httpresponse.py)
- [test/units/formats/test_imgdb.py](test/units/formats/test_imgdb.py)
- [test/units/formats/test_lnk.py](test/units/formats/test_lnk.py)
- [test/units/formats/test_pcap.py](test/units/formats/test_pcap.py)
- [test/units/formats/test_qr.py](test/units/formats/test_qr.py)
- [test/units/formats/test_stego.py](test/units/formats/test_stego.py)
- [test/units/formats/test_winreg.py](test/units/formats/test_winreg.py)

</details>



This section covers refinery units designed to process network captures, Windows system artifacts, and miscellaneous binary formats such as images and Java/PHP serialization. These units often bridge the gap between raw binary data and structured forensic analysis, allowing for the extraction of payloads from PCAPs, registry hives, and more.

## Network Traffic Analysis

Refinery provides units to reassemble TCP streams from packet captures and parse high-level protocols like HTTP.

### PCAP Reassembly
The `pcap` unit handles TCP stream reassembly from both PCAP and PCAP-NG formats [refinery/units/formats/pcap.py:48-59](). It uses the `reassemble_tcp_streams` function from the `refinery.lib.pcap` library [refinery/units/formats/pcap.py:5-5]().

*   **Behavior**: By default, it emits individual datagrams in exchange order [refinery/units/formats/pcap.py:52-56]().
*   **Merging**: Using the `-m` or `--merge` switch, it collects all bytes in a conversation and emits two chunks: one for the client-to-server direction and one for server-to-client [refinery/units/formats/pcap.py:56-58]().
*   **Filtering**: The `--client` and `--server` switches allow filtering for specific directions [refinery/units/formats/pcap.py:78-83]().

### HTTP Requests and Responses
The `httprequest` and `httpresponse` units extract payloads from raw HTTP traffic.

*   **`httprequest`**: Identifies `GET` and `POST` methods [refinery/units/formats/httprequest.py:113-114](). It can parse `application/x-www-form-urlencoded` and `multipart/form-data`, emitting uploaded files or form values as separate chunks with appropriate metadata labels like `name` and `file` [refinery/units/formats/httprequest.py:41-110]().
*   **`pcap-http`**: A specialized unit that combines PCAP reassembly with HTTP parsing to extract objects transferred over HTTP within a capture [refinery/units/formats/pcap_http.py]().

### Data Flow: PCAP to HTTP Payload
The following diagram illustrates the flow from a raw PCAP file to extracted HTTP objects.

**PCAP Extraction Pipeline**
```mermaid
graph TD
    A["Raw PCAP Data"] --> B["pcap Unit"]
    B --> C{"reassemble_tcp_streams"}
    C --> D["Conversation Object"]
    D --> E["TCP Payload Chunks"]
    E --> F["pcap-http / httprequest"]
    F --> G["Extracted Files/POST Data"]

    subgraph "Code Entities"
    B
    C
    D
    F
    end
```
Sources: [refinery/units/formats/pcap.py:87-132](), [refinery/units/formats/httprequest.py:54-110]()

## Windows System Artifacts

### Registry Analysis (`winreg`)
The `winreg` unit is a `PathExtractorUnit` that supports both raw Windows Registry hives and `.reg` export files [refinery/units/formats/winreg.py:31-34]().

*   **Hive Parsing**: Uses the `python-registry` library to walk the hive structure [refinery/units/formats/winreg.py:35-41]().
*   **Export Parsing**: Implements a custom parser `WinRegFileParser` based on `ConfigParser` to handle the text-based `.reg` format [refinery/units/formats/winreg.py:26-30]().
*   **Type Decoding**: It automatically decodes various registry types including `REG_BINARY`, `REG_SZ`, `REG_EXPAND_SZ`, `REG_DWORD`, and `REG_QWORD` [refinery/units/formats/winreg.py:68-124]().

### Shortcut Files (`lnk`)
The `lnk` unit parses Windows Shell Link files [refinery/units/formats/lnk.py:8-11](). It identifies LNK files by their specific 20-byte header [refinery/units/formats/lnk.py:49-50]().
*   **Implementation**: It utilizes the `LnkFile` class from `refinery.lib.lnk` [refinery/units/formats/lnk.py:3-3]().
*   **Output**: Returns a JSON representation of the link header, link info, and target path [refinery/units/formats/lnk.py:13-18]().

### Event Logs (`evtx`)
The `evtx` unit processes Windows XML Event Log files, converting the binary format into readable XML or JSON chunks for further analysis [refinery/units/formats/evtx.py]().

## Image and Steganography Units

Refinery provides a suite of units for interacting with image data at the pixel level, often used for extracting hidden payloads (steganography).

| Unit | Description |
| :--- | :--- |
| `stego` | Decodes pixel values (RGBA) into raw bytes. Supports splitting by row/column [refinery/units/formats/stego.py:17-24](). |
| `imgdb` | Provides access to the direct bytes of an image, emitting each row as a chunk [refinery/units/formats/imgdb.py:14-18](). |
| `imgto` | Converts an input image to a different format (e.g., PNG to JPG) [refinery/units/formats/imgto.py](). |
| `imgtp` | Performs image transformations like transparency manipulation [refinery/units/formats/imgtp.py](). |
| `qr` | Decodes QR codes from image data using a pure-Python decoder [refinery/units/formats/qr.py:7-14](). |

Sources: [refinery/units/formats/stego.py](), [refinery/units/formats/imgdb.py](), [refinery/units/formats/qr.py]()

## Serialization and Specialized Formats

### Java and PHP Deserialization
Refinery includes units for analyzing serialized objects, which are frequently used in exploit payloads.
*   **`jvdasm` / `jvstr`**: Handle Java class file disassembly and string extraction [refinery/units/formats/java/__init__.py]().
*   **`deserialize-java`**: Parses Java Serialization Protocol streams [refinery/units/formats/java/deserialize.py]().
*   **`deserialize-php`**: Parses PHP serialized data [refinery/units/formats/deserialize_php.py]().

### ASN.1 and CMS
The framework provides support for Abstract Syntax Notation One (ASN.1) and Cryptographic Message Syntax (CMS), useful for analyzing certificates and signed blobs [refinery/lib/asn1/cms.py]().

## Virtual File System (VFS) Library

The `refinery.lib.vfs` module implements a virtual file system to support external libraries that require a file path on disk rather than a stream or buffer [refinery/lib/vfs.py:1-7]().

### VFS Implementation
The VFS works by hooking several standard library functions:
1.  `builtins.open` [refinery/lib/vfs.py:167-175]()
2.  `os.stat` [refinery/lib/vfs.py:176-184]()
3.  `mmap.mmap` [refinery/lib/vfs.py:185-193]()
4.  `os.path.isfile` / `os.path.exists` [refinery/lib/vfs.py:158-166]()

**VFS Architecture**
```mermaid
graph LR
    subgraph "Python Environment"
        U["Refinery Unit"] --> VFS["VirtualFileSystem"]
        VFS --> VF["VirtualFile"]
    end

    subgraph "Hooked Builtins"
        O["builtins.open"] -.-> VFS
        S["os.stat"] -.-> VFS
        M["mmap.mmap"] -.-> VFS
    end

    subgraph "External Logic"
        LIB["External Library"] -- "path: UUID.ext" --> O
    end

    VF -- "provides" --> MF["MemoryFile"]
    MF -- "data" --> LIB
```

*   **`VirtualFile`**: Represents a file in memory. It is assigned a UUID-based name and an optional extension [refinery/lib/vfs.py:23-39]().
*   **`VirtualFileSystem`**: The context manager that manages the hooks. It uses a threading lock (`_VFS_LOCK`) to ensure safety during the hooking process [refinery/lib/vfs.py:118-136]().

Sources: [refinery/lib/vfs.py:23-116](), [refinery/lib/vfs.py:118-204]()

## Format Identification

The `refinery.lib.id` module contains the logic for identifying the various formats discussed on this page [refinery/lib/id.py:1-7]().

*   **`Fmt` Enum**: A comprehensive list of supported formats, including executables (`PE`, `ELF`, `MACHO`), documents, and serialized data [refinery/lib/id.py:219-233]().
*   **`get_structured_data_type`**: The primary function used by units like `decompress` to determine if a blob of data matches a known format [refinery/lib/id.py:4-7]().
*   **`MimeByExtension`**: A mapping of file extensions to MIME types used for metadata [refinery/lib/id.py:58-114]().

Sources: [refinery/lib/id.py:19-37](), [refinery/lib/id.py:117-185](), [refinery/lib/id.py:219-233]()

---

# Page: Batch Script and Python Analysis

# Batch Script and Python Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/batch/__init__.py](refinery/lib/batch/__init__.py)
- [refinery/lib/batch/const.py](refinery/lib/batch/const.py)
- [refinery/lib/batch/emulator.py](refinery/lib/batch/emulator.py)
- [refinery/lib/batch/help.py](refinery/lib/batch/help.py)
- [refinery/lib/batch/lexer.py](refinery/lib/batch/lexer.py)
- [refinery/lib/batch/model.py](refinery/lib/batch/model.py)
- [refinery/lib/batch/parser.py](refinery/lib/batch/parser.py)
- [refinery/lib/batch/state.py](refinery/lib/batch/state.py)
- [refinery/lib/batch/synth.py](refinery/lib/batch/synth.py)
- [refinery/lib/batch/util.py](refinery/lib/batch/util.py)
- [refinery/lib/py.py](refinery/lib/py.py)
- [refinery/units/formats/archive/xtpyi.py](refinery/units/formats/archive/xtpyi.py)
- [refinery/units/formats/bat.py](refinery/units/formats/bat.py)
- [refinery/units/formats/pyc.py](refinery/units/formats/pyc.py)
- [refinery/units/formats/pym.py](refinery/units/formats/pym.py)
- [refinery/units/formats/pymstr.py](refinery/units/formats/pymstr.py)
- [test/lib/test_batch.py](test/lib/test_batch.py)
- [test/units/formats/archive/test_xtpyi.py](test/units/formats/archive/test_xtpyi.py)
- [test/units/formats/test_bat.py](test/units/formats/test_bat.py)
- [test/units/formats/test_pyc.py](test/units/formats/test_pyc.py)
- [test/units/formats/test_pym.py](test/units/formats/test_pym.py)

</details>



This section covers the specialized tools within `refinery` for analyzing and deobfuscating Windows Batch scripts and Python-related executables (PyInstaller, Bytecode, and Marshaled objects).

## Batch Script Analysis

The primary tool for Batch analysis is the `bat` unit, which leverages a custom-built emulator to execute Batch scripts in a controlled environment, resolving environment variables and obfuscated command lines.

### Batch Emulator Architecture

The Batch analysis system is divided into several layers: a lexer, a parser, a semantic model, and the emulator itself.

| Component | Class | Responsibility |
|-----------|-------|----------------|
| **Lexer** | `BatchLexer` | Breaks raw text into tokens, handling Batch-specific escaping (carets) and variable expansions. |
| **Parser** | `BatchParser` | Organizes tokens into an Abstract Syntax Tree (AST) representing commands, loops, and conditions. |
| **State** | `BatchState` | Manages the virtual environment, including environment variables, working directory, and error levels. |
| **Emulator** | `BatchEmulator` | Executes the AST, tracking control flow (GOTO, CALL) and synthesizing deobfuscated commands. |

#### Data Flow in Batch Emulation

The following diagram illustrates how a raw obfuscated script is transformed into clear-text commands:

**Batch Deobfuscation Pipeline**
```mermaid
graph TD
    A["Raw Batch Script"] --> B["BatchLexer"]
    B --> C["BatchParser"]
    C --> D["AST (AstNode)"]
    D --> E["BatchEmulator"]
    E --> F["BatchState (Env Vars)"]
    F -- "Variable Resolution" --> E
    E --> G["SynNode (Synthesizer)"]
    G --> H["Deobfuscated Command Chunks"]
```

Sources: [refinery/lib/batch/lexer.py:113-114](), [refinery/lib/batch/parser.py:144-145](), [refinery/lib/batch/emulator.py:173-174](), [refinery/lib/batch/state.py:79-80]()

### Implementation Details

*   **Variable Expansion**: The `BatchLexer` handles the complex rules of Batch variable expansion, including substring extraction (e.g., `%VAR:~0,1%`) and replacement (e.g., `%VAR:a=b%`) [refinery/lib/batch/lexer.py:169-215]().
*   **Control Flow**: The emulator supports `GOTO` and `CALL` by maintaining a map of labels and a call stack [refinery/lib/batch/emulator.py:218-222]().
*   **Synthesis**: The `SynNode` classes in `synth.py` are responsible for taking an emulated `AstNode` and converting it back into a string representation that reflects the state *after* variable expansion [refinery/lib/batch/synth.py:41-47]().

Sources: [refinery/lib/batch/synth.py:41-62](), [refinery/lib/batch/emulator.py:218-223](), [refinery/units/formats/bat.py:12-18]()

---

## Python Executable and Bytecode Analysis

Refinery provides a suite of units for decomposing Python-based malware and installers, specifically focusing on PyInstaller (`xtpyi`), Python Marshaled objects (`pym`), and compiled bytecode (`pyc`).

### PyInstaller Extraction (`xtpyi`)

The `xtpyi` unit extracts the contents of PyInstaller-generated executables. It identifies the Table of Contents (TOC) and handles both the main executable overlay and `PYZ` archives.

*   **TOC Parsing**: The unit parses `PiTOCEntry` structures to locate embedded scripts and dependencies [refinery/units/formats/archive/xtpyi.py:189-215]().
*   **PYZ Handling**: PYZ archives are parsed using the `PYZ` class, which handles zlib decompression and optional AES decryption if a key is provided [refinery/units/formats/archive/xtpyi.py:92-116]().
*   **Decompilation**: If `uncompyle6` or `decompyle3` are available, `xtpyi` can automatically decompile extracted `.pyc` files back to source code [refinery/units/formats/archive/xtpyi.py:75-89]().

Sources: [refinery/units/formats/archive/xtpyi.py:92-116](), [refinery/units/formats/archive/xtpyi.py:189-215](), [refinery/lib/py.py:84-110]()

### Python Marshal and Bytecode

The `pym` and `pyc` units handle lower-level Python data structures.

#### Python Marshal (`pym`)
The `pym` unit converts Python-marshaled code objects into `.pyc` files or other formats. It uses a custom `Marshal` parser to handle objects across different Python versions without requiring the specific Python interpreter version that created them [refinery/units/formats/pym.py:14-20]().

#### Python Bytecode (`pyc`)
The `pyc` unit focuses on decompilation and disassembly. It interfaces with `xdis` for cross-version disassembly and uses available decompilation engines [refinery/lib/py.py:72-81]().

**Python Analysis Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        A["PyInstaller EXE"]
        B["Marshaled Data"]
        C["Compiled Bytecode"]
    end

    subgraph "Code Entity Space"
        A -- "extracted by" --> D["xtpyi"]
        D -- "uses" --> E["PYZ (Struct)"]
        B -- "parsed by" --> F["pym (Unit)"]
        F -- "calls" --> G["Marshal (Parser)"]
        C -- "processed by" --> H["pyc (Unit)"]
        H -- "disassembles via" --> I["disassemble_code"]
        H -- "decompiles via" --> J["decompile_buffer"]
    end
```

Sources: [refinery/units/formats/archive/xtpyi.py:92-96](), [refinery/units/formats/pym.py:14-20](), [refinery/lib/py.py:60-81](), [refinery/lib/py.py:84-110]()

### Key Functions and Classes

| Entity | Location | Purpose |
|--------|----------|---------|
| `decompile_buffer` | `refinery/lib/py.py` | Orchestrates decompilation using `uncompyle6` or `decompyle3`. Falls back to disassembly if engines are missing. |
| `Marshal` | `refinery/lib/py.py` | Custom implementation of Python's `marshal.loads` for cross-version compatibility. |
| `PYZ` | `refinery/units/formats/archive/xtpyi.py` | Handles the PyInstaller `PYZ` archive format, including decryption and decompression. |
| `extract_code_from_buffer` | `refinery/lib/py.py` | Extracts `CodeType` objects and metadata (version, magic) from a raw buffer. |

Sources: [refinery/lib/py.py:84-93](), [refinery/lib/py.py:60-69](), [refinery/units/formats/archive/xtpyi.py:92-116]()

---

# Page: Miscellaneous Analysis Units

# Miscellaneous Analysis Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [STYLEGUIDE.md](STYLEGUIDE.md)
- [pyproject.toml](pyproject.toml)
- [refinery/lib/colors.py](refinery/lib/colors.py)
- [refinery/lib/dt.py](refinery/lib/dt.py)
- [refinery/lib/fast/a3x.py](refinery/lib/fast/a3x.py)
- [refinery/lib/fast/a3x.pyx](refinery/lib/fast/a3x.pyx)
- [refinery/lib/inline.py](refinery/lib/inline.py)
- [refinery/lib/magic.py](refinery/lib/magic.py)
- [refinery/lib/mime.py](refinery/lib/mime.py)
- [refinery/lib/suffixtree.py](refinery/lib/suffixtree.py)
- [refinery/units/encoding/url.py](refinery/units/encoding/url.py)
- [refinery/units/formats/a3x.py](refinery/units/formats/a3x.py)
- [refinery/units/formats/archive/xt.py](refinery/units/formats/archive/xt.py)
- [refinery/units/formats/archive/xtasar.py](refinery/units/formats/archive/xtasar.py)
- [refinery/units/formats/archive/xtcpio.py](refinery/units/formats/archive/xtcpio.py)
- [refinery/units/formats/csv.py](refinery/units/formats/csv.py)
- [refinery/units/formats/json.py](refinery/units/formats/json.py)
- [refinery/units/formats/macho/__init__.py](refinery/units/formats/macho/__init__.py)
- [refinery/units/formats/macho/machometa.py](refinery/units/formats/macho/machometa.py)
- [refinery/units/formats/msi.py](refinery/units/formats/msi.py)
- [refinery/units/formats/office/docmeta.py](refinery/units/formats/office/docmeta.py)
- [refinery/units/formats/office/xtmdb.py](refinery/units/formats/office/xtmdb.py)
- [refinery/units/malware/kramer.py](refinery/units/malware/kramer.py)
- [refinery/units/meta/scope.py](refinery/units/meta/scope.py)
- [refinery/units/misc/autoxor.py](refinery/units/misc/autoxor.py)
- [refinery/units/misc/datefix.py](refinery/units/misc/datefix.py)
- [refinery/units/misc/drp.py](refinery/units/misc/drp.py)
- [refinery/units/misc/run.py](refinery/units/misc/run.py)
- [refinery/units/misc/xkey.py](refinery/units/misc/xkey.py)
- [refinery/units/sinks/ppjson.py](refinery/units/sinks/ppjson.py)
- [test/lib/test_inline.py](test/lib/test_inline.py)
- [test/lib/test_patterns.py](test/lib/test_patterns.py)
- [test/units/encoding/test_url.py](test/units/encoding/test_url.py)
- [test/units/formats/macho/__init__.py](test/units/formats/macho/__init__.py)
- [test/units/formats/macho/test_machometa.py](test/units/formats/macho/test_machometa.py)
- [test/units/formats/office/test_xtmdb.py](test/units/formats/office/test_xtmdb.py)
- [test/units/formats/test_csv.py](test/units/formats/test_csv.py)
- [test/units/formats/test_json.py](test/units/formats/test_json.py)
- [test/units/misc/test_autoxor.py](test/units/misc/test_autoxor.py)
- [test/units/misc/test_datefix.py](test/units/misc/test_datefix.py)
- [test/units/misc/test_drp.py](test/units/misc/test_drp.py)
- [test/units/misc/test_run.py](test/units/misc/test_run.py)
- [test/units/misc/test_xkey.py](test/units/misc/test_xkey.py)
- [test/units/sinks/test_ppjson.py](test/units/sinks/test_ppjson.py)
- [test/units/strings/test_cca.py](test/units/strings/test_cca.py)
- [test/units/strings/test_ccp.py](test/units/strings/test_ccp.py)

</details>



This section documents specialized analysis units within the `refinery` framework that handle diverse tasks ranging from automated cryptanalysis and subprocess execution to specific file format metadata extraction and malware-specific deobfuscation.

## Automated Key and Cipher Detection

Refinery provides powerful units for recovering keys from polyalphabetic ciphers (like XOR or ADD) commonly used in malware obfuscation.

### The `xkey` Unit
The `xkey` unit is designed to recover keys used for byte-wise polyalphabetic encryption [refinery/units/misc/xkey.py:46-48](). It employs three primary strategies:
1.  **Known Plaintext Cribs**: Uses a library of file signatures (e.g., ZIP, PE, ELF, PDF) expected at specific offsets [refinery/units/misc/xkey.py:71-152]().
2.  **Known Alphabets**: Performs frequency analysis on slices of the input to detect low-entropy alphabets like Base64 [refinery/units/misc/xkey.py:57-60]().
3.  **High Frequency Glyphs**: Assumes a specific byte (like `0x00` in PE files or `0x20` in text) occurs with high frequency [refinery/units/misc/xkey.py:61-64]().

### The `autoxor` Unit
The `autoxor` unit inherits from `xkey` and automates the decryption process [refinery/units/misc/autoxor.py:9-18](). It attempts to recover the key using `xkey._attack` [refinery/units/misc/autoxor.py:23](), then validates the result by checking if the decrypted data matches known executable or structured data types using `get_executable_type` and `get_structured_data_type` [refinery/units/misc/autoxor.py:42-49]().

**Key Detection Data Flow:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Encrypted Binary"]
        Logic["'Is this a PE file?'"]
        Logic2["'Is this Base64 text?'"]
    end

    subgraph "Code Entity Space"
        AX["autoxor.process"]
        XK["xkey._attack"]
        Cribs["xkey._CRIBS"]
        ID["refinery.lib.id"]
        
        AX --> XK
        XK --> Cribs
        AX --> ID
    end

    Input --> AX
    Cribs --> Logic
    ID --> Logic2
```
Sources: [refinery/units/misc/xkey.py:46-152](), [refinery/units/misc/autoxor.py:19-84]()

## System and Subprocess Execution

The `run` unit bridges the gap between the refinery pipeline and external system tools.

### Subprocess Orchestration (`run`)
The `run` unit turns any shell command into a refinery unit [refinery/units/misc/run.py:15-17](). It feeds input data to the `stdin` of a spawned process and captures `stdout` as the unit's output [refinery/units/misc/run.py:19-21]().

*   **Argument Formatting**: Supports meta-variable interpolation in the command line using `metavars(data).format_str` [refinery/units/misc/run.py:57-62]().
*   **Execution Modes**: Can stream output using threads or buffer it into a `MemoryFile` [refinery/units/misc/run.py:71-124]().
*   **Threaded Adapters**: Uses an `adapter` function running in a `Thread` to read from `process.stdout` and `process.stderr` concurrently [refinery/units/misc/run.py:99-115]().

Sources: [refinery/units/misc/run.py:15-124]()

## Format-Specific Analysis

### AutoIt Script Extraction (`a3x`)
The `a3x` unit handles AutoIt v3 compiled scripts. It includes a comprehensive list of AutoIt keywords [refinery/units/formats/a3x.py:17-63]() and API calls [refinery/units/formats/a3x.py:65-331]() used for identifying and parsing script logic. It utilizes specialized decompression and decryption routines defined in `refinery.lib.fast.a3x` [refinery/units/formats/a3x.py:12]().

### Mach-O Metadata (`machometa`)
The `machometa` unit extracts metadata from Apple Mach-O executables [refinery/units/formats/macho/machometa.py:137-141]().
*   **Header Parsing**: Extracts CPU types, subtypes, and file flags [refinery/units/formats/macho/machometa.py:180-197]().
*   **Signature Analysis**: Parses the `SuperBlob` structure [refinery/units/formats/macho/machometa.py:60-70]() and `CodeDirectoryBlob` [refinery/units/formats/macho/machometa.py:72-87]() to extract code signing information and entitlements.
*   **Symhash**: Computes a symbol hash based on undefined symbols [refinery/units/formats/macho/machometa.py:171-178]().

### MSI Analysis (`xtmsi`)
The `xtmsi` unit extracts files and metadata from Microsoft Installer archives [refinery/units/formats/msi.py:138-140](). It parses the internal OLE storage to recover `!_StringData` and `!_StringPool` [refinery/units/formats/msi.py:212](), and reconstructs MSI tables like `CustomAction` to identify embedded scripts or DLLs [refinery/units/formats/msi.py:151-170]().

Sources: [refinery/units/formats/a3x.py:1-331](), [refinery/units/formats/macho/machometa.py:1-197](), [refinery/units/formats/msi.py:138-215]()

## Specialized Utilities

| Unit | Description | Key Implementation Detail |
| :--- | :--- | :--- |
| `drp` | Duplicate Removal | Removes duplicate chunks from a frame. |
| `datefix` | Date Normalization | Attempts to parse and normalize various date formats found in metadata. |
| `lprefix` | Length-Prefix Handling | Handles data prefixed with its own length (e.g., Pascal strings). |
| `mime` | MIME Detection | Uses `refinery.lib.mime` and `magicparse` to identify file types [refinery/lib/mime.py:9-11](). |

### MIME and Magic Identification
The framework uses a centralized `FileTypeMap` to map MIME types to file extensions [refinery/lib/mime.py:11-211](). This is used by the `xt` (extract) unit to automatically select the correct engine for a given input [refinery/units/formats/archive/xt.py:9-13]().

**Archive Extraction Engine Selection:**

```mermaid
graph TD
    subgraph "Unit System"
        XT["xt.unpack"]
        Handlers["xt._handlers"]
    end

    subgraph "Engines"
        PE["dnsfx (DotNet)"]
        ZIP["xtzip"]
        MSI["xtmsi"]
        A3X["a3x"]
    end

    XT --> Handlers
    Handlers --> PE
    Handlers --> ZIP
    Handlers --> MSI
    Handlers --> A3X
```
Sources: [refinery/units/formats/archive/xt.py:26-73](), [refinery/lib/mime.py:11-211]()

## JSON and Structured Data
Refinery provides several units for manipulating JSON data:
*   **`xtjson`**: A `PathExtractorUnit` that crawls a JSON document and yields every path/value pair [refinery/units/formats/json.py:13-31]().
*   **`xj0`**: Extracts a single field from a JSON document at depth 0 and promotes other fields to metadata [refinery/units/formats/json.py:53-72]().
*   **`ppjson`**: A sink unit that pretty-prints JSON, including a `smartfix` routine to handle trailing commas [refinery/units/sinks/ppjson.py:9-29]().

Sources: [refinery/units/formats/json.py:13-120](), [refinery/units/sinks/ppjson.py:9-30]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [codecov.yml](codecov.yml)
- [refinery/lib/decorators.py](refinery/lib/decorators.py)
- [test/lib/test_crypto.py](test/lib/test_crypto.py)
- [test/lib/test_decompression.py](test/lib/test_decompression.py)
- [test/lib/test_decorators.py](test/lib/test_decorators.py)
- [test/lib/test_deobfuscation.py](test/lib/test_deobfuscation.py)
- [test/lib/test_environment.py](test/lib/test_environment.py)

</details>



This document covers the development workflow, testing infrastructure, and continuous integration/continuous deployment (CI/CD) processes for the refinery framework. It provides guidance for contributors on setting up development environments, running tests, and understanding the automated build and release pipelines.

For information about the core framework architecture and unit system, see [Core Framework](#2). For testing-specific implementation details of individual units, see [Testing and CI/CD](#5.1).

## Development Environment Setup

The refinery project uses a standard Python development workflow. Contributors are expected to work within a virtual environment and install the package in editable mode with all optional dependencies to ensure all units and their tests can be executed.

### CI/CD Pipeline Architecture

The refinery project implements a comprehensive CI/CD pipeline using GitHub Actions with multiple workflows for testing, security auditing, documentation generation, and package publishing.

**CI/CD Pipeline Overview**
```mermaid
flowchart TB
    subgraph "Trigger_Events"
        PushMaster["Push to master branch"]
        PullRequest["Pull request events"]
        TagPush["Tag push (release)"]
        Manual["Workflow Dispatch"]
    end
    
    subgraph "Test_Workflow_(.github/workflows/test.yml)"
        TestMatrix["test job<br/>Python 3.8, 3.13<br/>Windows, macOS, Linux"]
        AuditJob["audit job<br/>pip-audit security scan"]
        CoverageJob["coverage job<br/>pytest-cov + Codecov upload"]
    end
    
    subgraph "Documentation_Workflow_(.github/workflows/docs.yml)"
        DocsGen["Generate docs with pdoc3"]
        DocsUpload["Upload to binref.github.io"]
    end
    
    subgraph "Publish_Workflow_(.github/workflows/publish.yml)"
        PublishTest["Run tests on release"]
        BuildPackage["Build sdist"]
        PyPIUpload["Upload to PyPI"]
    end

    subgraph "Preview_Workflow_(.github/workflows/preview.yml)"
        Compatibility["Check forward compatibility"]
    end
    
    PushMaster --> TestMatrix
    PushMaster --> DocsGen
    PullRequest --> TestMatrix
    TagPush --> PublishTest
    Manual --> Compatibility
    
    TestMatrix --> AuditJob
    TestMatrix --> CoverageJob
    DocsGen --> DocsUpload
    PublishTest --> BuildPackage
    BuildPackage --> PyPIUpload
```

Sources: [.github/workflows/test.yml:1-118](), [.github/workflows/publish.yml:1-57](), [.github/workflows/docs.yml:1-40](), [.github/workflows/preview.yml:1-35]()

### Test Workflow Architecture

The main test workflow implements a comprehensive testing strategy across multiple platforms and Python versions. It utilizes a separate repository, `binref/refinery-test-data`, to store binary samples and test vectors, which is cloned during the CI process [.github/workflows/test.yml:36-40]().

**Test Matrix Configuration**
```mermaid
graph LR
    subgraph "Python_Versions"
        Py38["Python 3.8"]
        Py313["Python 3.13"]
    end
    
    subgraph "Operating_Systems"
        Windows["windows-latest"]
        MacOS["macos-15-intel"]
        Ubuntu["ubuntu-latest"]
    end
    
    subgraph "Test_Jobs"
        TestJob["test job<br/>Matrix execution"]
        AuditJob["audit job<br/>Python 3.13 only"]
        CoverageJob["coverage job<br/>Windows, Python 3.13"]
    end
    
    Py38 --> TestJob
    Py313 --> TestJob
    Py313 --> AuditJob
    Py313 --> CoverageJob
    
    Windows --> TestJob
    MacOS --> TestJob
    Ubuntu --> TestJob
    
    Windows --> AuditJob
    MacOS --> AuditJob
    Ubuntu --> AuditJob
    
    Windows --> CoverageJob
```

The test workflow employs a reusable composite action for environment setup:
- **Setup Action**: Handles Python installation, `pip` upgrades, and platform-specific dependencies like `xclip` and `xvfb` for Linux [.github/actions/setup/action.yml:1-37]().

Sources: [.github/workflows/test.yml:12-51](), [.github/actions/setup/action.yml:1-37]()

### Security and Quality Assurance

The pipeline includes automated security auditing using `pypa/gh-action-pip-audit` to scan for known vulnerabilities in dependencies [.github/workflows/test.yml:52-83](). Code coverage is measured using `pytest-cov` and uploaded to Codecov for tracking [.github/workflows/test.yml:84-118](). The coverage configuration in `.coveragerc` explicitly omits third-party libraries and specific obfuscation units to ensure accurate metrics for the core framework [.coveragerc:1-15]().

**Security and Quality Pipeline**
```mermaid
flowchart LR
    Setup["Install .[all]"] --> SecurityAudit["pip-audit scan"]
    TestExecution["pytest -n=8"] --> CoverageCollection["pytest-cov collection"]
    CoverageCollection --> CodecovUpload["codecov-action"]
    SecurityAudit --> QualityGate["Quality gate"]
    CodecovUpload --> QualityGate
```

Sources: [.github/workflows/test.yml:52-118](), [.coveragerc:1-15](), [codecov.yml:1-15]()

## Release Process

The release process is triggered by pushing tags matching the pattern `[0-9]+\.*` [.github/workflows/publish.yml:5](). It ensures that the current state passes tests on all major platforms before building the package.

**Release Pipeline Flow**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant PyPI as PyPI Registry
    
    Dev->>GH: Push version tag
    GH->>GH: Run Test Matrix (Win/Mac/Linux)
    Note over GH: publish.yml [8-38]
    GH->>GH: Build sdist (python -m build)
    Note over GH: publish.yml [50-54]
    GH->>PyPI: Publish (pypa/gh-action-pypi-publish)
    Note over GH: publish.yml [55-56]
```

Sources: [.github/workflows/publish.yml:1-57]()

## Documentation Infrastructure

The documentation system uses `pdoc3` to generate API documentation from docstrings and publishes it to a dedicated GitHub Pages repository (`binref/binref.github.io`) [.github/workflows/docs.yml:36]().

**Documentation Workflow**
```mermaid
flowchart TD
    PushMaster["Push to master"] --> InstallAll["pip install .[all] pdoc3"]
    InstallAll --> GenerateDocs["pdoc3 --html --template-dir pdoc3-template"]
    GenerateDocs --> PushPages["Git push to binref.github.io"]
```

Sources: [.github/workflows/docs.yml:1-40]()

## Development Utilities

The codebase includes internal decorators to simplify unit development:
- `unicoded`: Handles the boilerplate for units that process text patches within binary data [refinery/lib/decorators.py:45-67]().
- `masked`: An AST-based decorator that automatically applies bit-masks to arithmetic operations within a function, useful for implementing cryptographic primitives [refinery/lib/decorators.py:70-128]().

Sources: [refinery/lib/decorators.py:1-174]()

## Further Reading

- [Testing and CI/CD](#5.1) — Detailed guide on the testing framework and test data management.
- [Tutorials and Examples](#5.2) — Practical examples of using refinery for malware analysis.

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/actions/test/action.yml](.github/actions/test/action.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [codecov.yml](codecov.yml)
- [mptest.bat](mptest.bat)
- [mptest.sh](mptest.sh)
- [refinery/lib/decorators.py](refinery/lib/decorators.py)
- [refinery/lib/environment.py](refinery/lib/environment.py)
- [refinery/lib/unrar/unpack.py](refinery/lib/unrar/unpack.py)
- [run-tests.py](run-tests.py)
- [samples/__init__.py](samples/__init__.py)
- [test/lib/test_crypto.py](test/lib/test_crypto.py)
- [test/lib/test_decompression.py](test/lib/test_decompression.py)
- [test/lib/test_decorators.py](test/lib/test_decorators.py)
- [test/lib/test_deobfuscation.py](test/lib/test_deobfuscation.py)
- [test/lib/test_environment.py](test/lib/test_environment.py)

</details>



This document covers Binary Refinery's testing infrastructure and continuous integration/continuous deployment (CI/CD) pipeline. It details the automated testing framework, cross-platform compatibility validation, the specialized test data repository, and the publishing workflow.

This system integrates with the core refinery framework documented in section 2.1 (Unit System and Pipeline) and supports the development workflow described in section 1.1 (Installation and Setup).

## Testing Infrastructure

Binary Refinery implements a comprehensive testing strategy using `pytest` with cross-platform compatibility testing across Windows, macOS, and Ubuntu environments.

### Test Discovery and Execution

The testing framework uses `pytest` with automatic test discovery. The test execution strategy is split into two phases: **Pure Python** validation and **Cythonized Module** validation. This ensures that the framework remains functional even when compiled extensions are unavailable.

| Phase | Command | Purpose |
|----------|------------------|---------------------|
| Pure Python | `python setup.py disable_ext` | Force fallback to pure Python implementations |
| Execution | `pytest -n=8 --dist=loadgroup test` | Run tests in parallel (8 workers) grouped by file |
| Compiled | `python setup.py build_ext --inplace` | Compile Cython extensions for the current environment |
| Execution | `pytest -m cythonized test` | Run tests specifically targeting compiled modules |

The platform-specific test execution is implemented in the reusable test action using conditional steps based on the operating system matrix. On Ubuntu, `xvfb-run` is used to provide a virtual X11 server for units that may interact with the system clipboard via `xclip`.

**Sources**: [.github/actions/test/action.yml:13-43](), [.github/actions/setup/action.yml:17-22]()

### Test Data Management

Binary Refinery utilizes a separate repository, `binref/refinery-test-data`, to store binary samples and test vectors. This keeps the main repository lightweight while providing high-coverage testing against real-world data.

The `SampleStore` class in `samples/__init__.py` manages access to these files. It supports:
1. **Local Access**: Looking for the data in a path specified by the `REFINERY_STOREPATH` environment variable.
2. **On-Demand Download**: Downloading encrypted samples (`.enc`) from GitHub if they are missing locally.
3. **Decryption**: Samples are stored encrypted (AES-CBC) to prevent interference from antivirus software during transit or storage.

```mermaid
graph TD
    subgraph "SampleStore Data Flow"
        ENV["REFINERY_STOREPATH"] --> SS["SampleStore.root"]
        SS -- "get(sha256)" --> DISK{"File on Disk?"}
        DISK -- "No" --> DL["_download(sha256)"]
        DL -- "HTTPS GET" --> GH["binref/refinery-test-data"]
        GH -- "Encrypted Bytes" --> DEC["decode(data, key)"]
        DISK -- "Yes" --> READ["Read .enc file"]
        READ --> DEC
        DEC -- "aes(mode='CBC')" --> OUT["Plaintext Sample"]
    end
    
    subgraph "Code Entities"
        S_INIT["samples/__init__.py"]
        S_CLASS["class SampleStore"]
        S_GET["SampleStore.get"]
        S_DEC["SampleStore.decode"]
    end
    
    S_INIT -.-> S_CLASS
    S_CLASS -.-> S_GET
    S_GET -.-> S_DEC
```

**Sources**: [samples/__init__.py:17-101](), [refinery/lib/environment.py:194-194]()

## CI/CD Pipeline Architecture

The CI/CD infrastructure consists of multiple workflows that handle testing, dependency auditing, coverage reporting, and publishing.

### Main Testing Workflow

The `test.yml` workflow serves as the primary validation pipeline, triggered on pushes to the master branch and pull requests.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PUSH["on.push.branches: master"] --> TESTFLOW["test.yml workflow"]
        PR["on.pull_request"] --> TESTFLOW
    end
    
    subgraph "Jobs in test.yml"
        TESTFLOW --> TEST["jobs.test"]
        TESTFLOW --> AUDIT["jobs.audit"]
        TEST --> COV["jobs.coverage"]
        AUDIT --> COV
    end
    
    subgraph "Test Matrix"
        TEST --> OS["OS: Win, Mac, Ubuntu"]
        TEST --> PY["Python: 3.8, 3.13"]
    end
    
    subgraph "Coverage Job"
        COV --> PYTEST["pytest --cov refinery -n=8 test"]
        PYTEST --> CODECOV["codecov/codecov-action@v5"]
    end
```

The workflow implements conditional repository ownership checks for coverage reporting to ensure metrics are only collected for the main repository.

**Sources**: [.github/workflows/test.yml:1-118]()

### Dependency Security Auditing

The `audit` job runs `pypa/gh-action-pip-audit` to scan for known vulnerabilities. Specific vulnerabilities are ignored if they are independent of refinery or cannot be triggered (e.g., specific `scapy` or `brotli` bugs).

**Sources**: [.github/workflows/test.yml:52-83]()

### Publishing Pipeline

The publishing workflow activates on version tags (e.g., `1.2.3`) and performs final validation before deploying to PyPI.

```mermaid
graph LR
    subgraph "Publishing Jobs"
        TAG["on.push.tags"] --> PUBTEST["jobs.test"]
        PUBTEST --> DEPLOY["jobs.deploy"]
        DEPLOY --> BUILD["python -m build --sdist"]
        BUILD --> PYPI["pypi-publish@release/v1"]
    end
```

**Sources**: [.github/workflows/publish.yml:1-57]()

## Quality Assurance and Tooling

### Code Coverage Configuration

Coverage reporting uses `pytest-cov` with a `.coveragerc` configuration. Certain paths are ignored via `codecov.yml`, such as third-party libraries and specific obfuscation units.

**Sources**: [.github/workflows/test.yml:110-113](), [codecov.yml:1-15]()

### Documentation Generation

The documentation workflow automatically generates API documentation using `pdoc3` and deploys it to the `binref.github.io` repository. It uses a custom template directory `pdoc3-template` to maintain the refinery aesthetic.

**Sources**: [.github/workflows/docs.yml:24-39]()

### Development Environment Setup

The `setup` composite action standardizes the environment across all workflows. It handles:
1. **Git Configuration**: Disabling `AutoCRLF` on Windows to prevent binary corruption in tests.
2. **System Dependencies**: Installing `xclip` and `xvfb` on Linux.
3. **Python Dependencies**: Upgrading `pip` and installing refinery with the `[all]` extra.

```mermaid
flowchart TD
    subgraph "Setup Composite Action"
        START["Action Start"] --> PY_SETUP["actions/setup-python"]
        PY_SETUP --> OS_CHECK{"Is Windows?"}
        OS_CHECK -- "Yes" --> GIT_LF["git config core.eol lf"]
        GIT_LF --> GIT_RESET["git reset --hard"]
        OS_CHECK -- "No" --> LINUX_DEP["apt-get install xclip xvfb"]
        GIT_RESET --> PIP_INST["pip install .[all]"]
        LINUX_DEP --> PIP_INST
        PIP_INST --> QA_TOOLS["pip install pycodestyle pyflakes pytest-xdist"]
    end
    
    subgraph "Files"
        F_SETUP[".github/actions/setup/action.yml"]
    end
    
    F_SETUP -.-> START
```

**Sources**: [.github/actions/setup/action.yml:1-37]()

### Local Test Runners

Developers can use several scripts for local testing:
- `run-tests.py`: A wrapper around `unittest` discovery that allows filtering tests by name pattern.
- `mptest.bat` / `mptest.sh`: Shell scripts that run `pytest` with multi-processing (`-n auto`) and coverage options.

**Sources**: [run-tests.py:1-27](), [mptest.bat:1-5]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [refinery/__init__.py](refinery/__init__.py)
- [refinery/lib/loader.py](refinery/lib/loader.py)
- [refinery/units/pattern/urlguards.py](refinery/units/pattern/urlguards.py)
- [setup.py](setup.py)
- [strip-tutorials.py](strip-tutorials.py)
- [test/units/pattern/test_urlguards.py](test/units/pattern/test_urlguards.py)
- [test/units/test_grabbag.py](test/units/test_grabbag.py)
- [tutorials/README.md](tutorials/README.md)
- [tutorials/boilerplate.py](tutorials/boilerplate.py)
- [tutorials/notebooks/tbr-files.v0x01.netwalker.dropper.ipynb](tutorials/notebooks/tbr-files.v0x01.netwalker.dropper.ipynb)
- [tutorials/notebooks/tbr-files.v0x02.amadey.loader.ipynb](tutorials/notebooks/tbr-files.v0x02.amadey.loader.ipynb)
- [tutorials/notebooks/tbr-files.v0x03.seduploader.ipynb](tutorials/notebooks/tbr-files.v0x03.seduploader.ipynb)
- [tutorials/notebooks/tbr-files.v0x04.run.length.encoding.ipynb](tutorials/notebooks/tbr-files.v0x04.run.length.encoding.ipynb)
- [tutorials/notebooks/tbr-files.v0x05.flare.on.9.ipynb](tutorials/notebooks/tbr-files.v0x05.flare.on.9.ipynb)
- [tutorials/notebooks/tbr-files.v0x06.qakbot.decoder.ipynb](tutorials/notebooks/tbr-files.v0x06.qakbot.decoder.ipynb)
- [tutorials/notebooks/tbr-files.v0x07.dc.rat.ipynb](tutorials/notebooks/tbr-files.v0x07.dc.rat.ipynb)
- [tutorials/notebooks/tbr-files.v0x08.flare.on.10.ipynb](tutorials/notebooks/tbr-files.v0x08.flare.on.10.ipynb)
- [tutorials/notebooks/tbr-files.v0x09.exploit.document.ipynb](tutorials/notebooks/tbr-files.v0x09.exploit.document.ipynb)
- [tutorials/notebooks/tbr-files.v0x0a.flare.on.11.ipynb](tutorials/notebooks/tbr-files.v0x0a.flare.on.11.ipynb)
- [tutorials/notebooks/tbr-files.v0x0b.flare.on.12.ipynb](tutorials/notebooks/tbr-files.v0x0b.flare.on.12.ipynb)
- [update.ps1](update.ps1)
- [update.sh](update.sh)

</details>



The `refinery` framework is designed for complex binary analysis and malware triage. To bridge the gap between individual processing units and real-world workflows, the codebase includes a comprehensive suite of Jupyter notebook tutorials and integration tests that serve as executable documentation.

## Tutorial Notebooks (The Refinery Files)

The project maintains a series of tutorials titled "The Refinery Files," located in the `tutorials/` directory. These notebooks demonstrate how to combine units into pipelines to solve specific malware analysis challenges.

| Volume | Title | Description |
| :--- | :--- | :--- |
| 0x01 | NetWalker Dropper | Extracting configuration from a PowerShell loader using core concepts. |
| 0x02 | Amadey Loader | Extracting C2 strings and configuration. |
| 0x03 | SedUpLoader C2s | Demonstrates `push`/`pop` mechanics for key-dependent decryption. |
| 0x04 | Run Length Encoding | Implementing custom units for non-standard encodings. |
| 0x05 | FlareOn 9 | Solutions for the FlareOn 9 CTF challenges. |
| 0x06 | Qakbot Config | Decoding Qakbot C2 IP addresses from binary samples. |
| 0x07 | DCRat Unpacking | Reproducing .NET packer logic via custom refinery units. |
| 0x08 | FlareOn 10 | Solutions for the FlareOn 10 CTF challenges. |
| 0x09 | Layer Cake | Multi-stage downloader analysis using steganography and path extraction. |
| 0x0A | FlareOn 11 | Solutions for the FlareOn 11 CTF challenges. |
| 0x0B | FlareOn 12 | Solutions for the FlareOn 12 CTF challenges. |

Sources: `tutorials/README.md:1-67`(), `tutorials/notebooks/tbr-files.v0x0a.flare.on.11.ipynb:1-18`(), `tutorials/notebooks/tbr-files.v0x0b.flare.on.12.ipynb:1-16`()

### Notebook Environment: boilerplate.py

To facilitate binary analysis within Jupyter, `tutorials/boilerplate.py` provides a "Virtual File System" (VFS) and IPython magic commands. This allows the notebooks to simulate command-line pipelines while maintaining state in memory.

*   **VFS Implementation**: The script overrides `builtins.open` [tutorials/boilerplate.py:145-145](), `os.stat` [tutorials/boilerplate.py:146-146](), and `subprocess.Popen` [tutorials/boilerplate.py:144-144]() to redirect file operations to an in-memory `cache` dictionary [tutorials/boilerplate.py:57-57]().
*   **IPython Magics**:
    *   `%emit`: Loads a pipeline and executes it, printing output to a `FakeTTY` [tutorials/boilerplate.py:151-157]().
    *   `%ef`: "Emit File" - allows running pipelines against files stored in the VFS cache [tutorials/boilerplate.py:174-183]().
    *   `%ls` / `%rm`: Manage the VFS cache [tutorials/boilerplate.py:186-200]().
*   **Data Flow**: The `FakeTTY` class [tutorials/boilerplate.py:44-55]() ensures that unit output (which is often binary) is correctly decoded and displayed in the notebook cell output.

**VFS Data Flow in Notebooks**

```mermaid
graph TD
    subgraph "IPython Space"
        CELL["Jupyter Cell Code"]
        MAGIC["%emit / %ef Magics"]
    end

    subgraph "Code Entity Space"
        BP["tutorials/boilerplate.py"]
        CACHE["cache: dict[str, bytes]"]
        VFS_OPEN["_virtual_fs_open"]
        VFS_POPEN["_virtual_fs_popen"]
        LOAD_PIPE["refinery.lib.loader.load_pipeline"]
    end

    CELL --> MAGIC
    MAGIC --> LOAD_PIPE
    BP -- "Monkeypatch" --> VFS_OPEN
    BP -- "Monkeypatch" --> VFS_POPEN
    VFS_OPEN -- "Read/Write" --> CACHE
    VFS_POPEN -- "Sync Files" --> CACHE
    LOAD_PIPE -- "Input Data" --> CACHE
```

Sources: `tutorials/boilerplate.py:44-183`()

## Integration Examples (test_grabbag.py)

The `test/units/test_grabbag.py` file contains "real-world" integration tests. These tests use `refinery.lib.loader.load_pipeline` [refinery/lib/loader.py:135-163]() to execute complex command-line strings against known malware samples.

### Notable Pipeline Examples

1.  **Maldoc Analysis**: `test_example_01_maldoc` [test/units/test_grabbag.py:12-39]() uses `xlxtr` to extract Excel data, followed by `chop`, `sorted`, and `alu` to decode a second stage, finally carving base64 and decompressing with `zl`.
2.  **HawkEye Config**: `test_example_02_hawkeye_config` [test/units/test_grabbag.py:41-56]() demonstrates extracting an RCDATA resource, performing `pbkdf2` key derivation, and using the result for `aes` decryption to find C2 credentials.
3.  **Agent Tesla**: `test_agent_tesla_sample` [test/units/test_grabbag.py:73-81]() uses `dnfields` to extract .NET fields, decrypts them with `aes`, and uses `rex` with named capture groups to parse SMTP configuration.
4.  **BlackMatter**: `test_blackmatter_sample` [test/units/test_grabbag.py:63-71]() showcases complex `xor` arithmetic using the `accu` (accumulator) and metadata variables (e.g., `KS` for Key Size).

**Pipeline Loading and Execution**

```mermaid
graph LR
    subgraph "Natural Language Pipeline"
        CMD["'perc SETTINGS | rc4 cut::keylen | xtp socket'"]
    end

    subgraph "Code Entity Space"
        LOADER["refinery.lib.loader.load_pipeline"]
        SHLEX["shlex.split"]
        UNIT_LOAD["refinery.lib.loader.load"]
        PIPE_OP["Unit.__or__"]
    end

    CMD --> LOADER
    LOADER --> SHLEX
    SHLEX --> UNIT_LOAD
    UNIT_LOAD --> PIPE_OP
    PIPE_OP -- "Returns" --> FINAL_UNIT["Combined Pipeline Unit"]
```

Sources: `test/units/test_grabbag.py:12-148`(), `refinery/lib/loader.py:135-163`()

## Helper Scripts and Development Tools

The repository includes scripts to maintain the tutorial and development environment:

*   **`strip-tutorials.py`**: A utility to clean or prepare notebooks for distribution.
*   **`update.sh` / `update.ps1`**: Scripts to refresh the development environment. They clear the unit cache (`units.pkl`), pull latest git changes, and reinstall the package in editable mode with all optional dependencies [update.sh:17-21](), [update.ps1:17-21]().
*   **`refinery.lib.loader`**: This module is the engine for the examples.
    *   `get_entry_point`: Resolves a unit name to its class [refinery/lib/loader.py:73-94]().
    *   `load_pipeline`: Parses a string containing `|` and `[]` framing into a functional `Unit` chain [refinery/lib/loader.py:135-163]().

Sources: `update.sh:1-21`(), `update.ps1:1-21`(), `refinery/lib/loader.py:1-163`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [refinery/__init__.py](refinery/__init__.py)
- [refinery/lib/argformats.py](refinery/lib/argformats.py)
- [refinery/lib/exceptions.py](refinery/lib/exceptions.py)
- [refinery/lib/executable.py](refinery/lib/executable.py)
- [refinery/lib/frame.py](refinery/lib/frame.py)
- [refinery/lib/inno/__init__.py](refinery/lib/inno/__init__.py)
- [refinery/lib/inno/archive.py](refinery/lib/inno/archive.py)
- [refinery/lib/inno/emulator.py](refinery/lib/inno/emulator.py)
- [refinery/lib/inno/ifps.py](refinery/lib/inno/ifps.py)
- [refinery/lib/inno/symbols.py](refinery/lib/inno/symbols.py)
- [refinery/lib/intervals.py](refinery/lib/intervals.py)
- [refinery/lib/lief.py](refinery/lib/lief.py)
- [refinery/lib/loader.py](refinery/lib/loader.py)
- [refinery/lib/meta.py](refinery/lib/meta.py)
- [refinery/lib/patterns/__init__.py](refinery/lib/patterns/__init__.py)
- [refinery/lib/structures.py](refinery/lib/structures.py)
- [refinery/lib/tools.py](refinery/lib/tools.py)
- [refinery/units/__init__.py](refinery/units/__init__.py)
- [refinery/units/compression/blz.py](refinery/units/compression/blz.py)
- [refinery/units/compression/lz4.py](refinery/units/compression/lz4.py)
- [refinery/units/formats/archive/innopwd.py](refinery/units/formats/archive/innopwd.py)
- [refinery/units/formats/archive/xtinno.py](refinery/units/formats/archive/xtinno.py)
- [refinery/units/formats/archive/xtnode.py](refinery/units/formats/archive/xtnode.py)
- [refinery/units/formats/exe/vstack.py](refinery/units/formats/exe/vstack.py)
- [refinery/units/formats/ifps.py](refinery/units/formats/ifps.py)
- [refinery/units/formats/ifpsstr.py](refinery/units/formats/ifpsstr.py)
- [refinery/units/meta/cm.py](refinery/units/meta/cm.py)
- [refinery/units/meta/push.py](refinery/units/meta/push.py)
- [refinery/units/pattern/__init__.py](refinery/units/pattern/__init__.py)
- [refinery/units/pattern/carve.py](refinery/units/pattern/carve.py)
- [refinery/units/pattern/defang.py](refinery/units/pattern/defang.py)
- [refinery/units/pattern/dnsdomain.py](refinery/units/pattern/dnsdomain.py)
- [refinery/units/pattern/resplit.py](refinery/units/pattern/resplit.py)
- [refinery/units/pattern/resub.py](refinery/units/pattern/resub.py)
- [refinery/units/pattern/rex.py](refinery/units/pattern/rex.py)
- [refinery/units/pattern/urlguards.py](refinery/units/pattern/urlguards.py)
- [refinery/units/pattern/xtp.py](refinery/units/pattern/xtp.py)
- [setup.py](setup.py)
- [test/lib/test_argformats.py](test/lib/test_argformats.py)
- [test/lib/test_emulator.py](test/lib/test_emulator.py)
- [test/lib/test_frame.py](test/lib/test_frame.py)
- [test/lib/test_interval.py](test/lib/test_interval.py)
- [test/lib/test_meta.py](test/lib/test_meta.py)
- [test/lib/test_structures.py](test/lib/test_structures.py)
- [test/units/compression/test_blz.py](test/units/compression/test_blz.py)
- [test/units/compression/test_lz4.py](test/units/compression/test_lz4.py)
- [test/units/crypto/hash/test_imphash.py](test/units/crypto/hash/test_imphash.py)
- [test/units/formats/archive/test_innopwd.py](test/units/formats/archive/test_innopwd.py)
- [test/units/formats/archive/test_xtace.py](test/units/formats/archive/test_xtace.py)
- [test/units/formats/archive/test_xtinno.py](test/units/formats/archive/test_xtinno.py)
- [test/units/formats/archive/test_xtnode.py](test/units/formats/archive/test_xtnode.py)
- [test/units/formats/exe/test_vstack.py](test/units/formats/exe/test_vstack.py)
- [test/units/formats/test_ifps.py](test/units/formats/test_ifps.py)
- [test/units/meta/test_push.py](test/units/meta/test_push.py)
- [test/units/meta/test_put.py](test/units/meta/test_put.py)
- [test/units/pattern/test_carve.py](test/units/pattern/test_carve.py)
- [test/units/pattern/test_defang.py](test/units/pattern/test_defang.py)
- [test/units/pattern/test_resplit.py](test/units/pattern/test_resplit.py)
- [test/units/pattern/test_resub.py](test/units/pattern/test_resub.py)
- [test/units/pattern/test_rex.py](test/units/pattern/test_rex.py)
- [test/units/pattern/test_urlguards.py](test/units/pattern/test_urlguards.py)
- [test/units/pattern/test_xtp.py](test/units/pattern/test_xtp.py)
- [test/units/test_grabbag.py](test/units/test_grabbag.py)
- [test/units/test_misc.py](test/units/test_misc.py)
- [update.ps1](update.ps1)
- [update.sh](update.sh)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the `refinery` codebase. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific code entities.

## Core Concepts

### Unit
The fundamental building block of refinery. A **Unit** is a class that performs a specific transformation on binary data.
- **Implementation**: Units inherit from `refinery.units.Unit` [refinery/units/__init__.py:10-15]().
- **Execution**: The core logic resides in the `process` method [refinery/units/__init__.py:11-11](). Reversible units implement a `reverse` method [refinery/units/__init__.py:12-12]().
- **Entry Points**: Units marked as `Entry` are exposed as standalone shell commands [refinery/__init__.py:18-20]().

### Pipeline
A sequence of units connected together where the output of one unit becomes the input of the next.
- **Syntax**: In Python, the bitwise OR operator `|` is overloaded to chain units [refinery/units/__init__.py:85-87]().
- **Data Flow**: Data flows from left to right. A pipeline can be fed by a byte string and terminated by an output sink like `...` (identity) or a file stream [refinery/units/__init__.py:105-116]().

### Framing
A protocol for handling multiple chunks of data simultaneously within a single pipeline execution.
- **Initialization**: Triggered by the `[` argument at the end of a command [refinery/lib/frame.py:8-9]().
- **Serialization**: Frames are serialized using a specific header starting with the `MAGIC` constant `FEED1985C0CAC01AC0DE` [refinery/lib/frame.py:154-155]().
- **Nesting**: Frames can be nested into a "Frame Tree" [refinery/lib/frame.py:35-41]().

### Multibin
A specialized syntax for unit arguments that allows preprocessing data with "handlers" before the unit receives it.
- **Handlers**: Prefixes like `h:` (hex), `b64:` (base64), or `md5:` (hashing) [refinery/lib/argformats.py:12-18]().
- **Delayed Evaluation**: Arguments that depend on the input data (like `copy` or `cut`) use the `DelayedArgument` system [refinery/lib/argformats.py:79-84]().

---

## Data Model Entities

### Chunk
The primary data container used during pipeline execution. It inherits from `bytearray` but includes an attached metadata dictionary.
- **Class**: `refinery.lib.frame.Chunk` [refinery/lib/frame.py:178-182]().
- **Metadata**: Accessible via the `meta` attribute, which is an instance of `LazyMetaOracle` [refinery/lib/frame.py:202-202]().

### LazyMetaOracle
A dictionary-like object attached to every `Chunk` that manages metadata variables.
- **Lazy Evaluation**: Many "magic" variables (like `md5`, `entropy`, or `magic` file type) are only calculated when accessed [refinery/lib/meta.py:68-72]().
- **Implementation**: Defined in `refinery.lib.meta.LazyMetaOracle` [refinery/lib/meta.py:132-132]().

### MemoryFile
A file-like wrapper around byte sequences (bytes, bytearray, or memoryview) to provide `read`, `write`, and `seek` capabilities without copying data.
- **Class**: `refinery.lib.structures.MemoryFile` [refinery/lib/structures.py:122-126]().
- **Stream Detour**: A context manager `StreamDetour` allows temporarily seeking to a different offset and automatically returning to the original position [refinery/lib/structures.py:102-111]().

---

## System Architecture Diagrams

### From Command Line to Unit Execution
This diagram bridges the natural language command concepts to the internal classes that handle them.

Title: Pipeline Initialization and Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        CMD["Shell Command: 'emit data | xor 0xAA'"]
        ARG["Argument: '0xAA'"]
        PIPE["Pipe Operator: '|'"]
    end

    subgraph "Code Entity Space (refinery/units/__init__.py)"
        Entry["Entry Point"]
        Parser["refinery.lib.argparser.ArgumentParserWithKeywordHooks"]
        UnitClass["refinery.units.Unit"]
        RunMethod["Unit.run()"]
        ProcessMethod["Unit.process()"]
    end

    subgraph "Argument Handling (refinery/lib/argformats.py)"
        DBA["DelayedBinaryArgument"]
    end

    CMD --> Entry
    Entry --> Parser
    ARG --> DBA
    DBA --> UnitClass
    PIPE --> RunMethod
    RunMethod --> ProcessMethod
```
**Sources:** [refinery/units/__init__.py:14-15](), [refinery/lib/argformats.py:71-72](), [refinery/lib/argparser.py:177-177]().

### Data Representation and Metadata
This diagram shows how binary data is associated with its metadata during the lifecycle of a `Chunk`.

Title: Chunk and Metadata Association
```mermaid
graph LR
    subgraph "Natural Language Space"
        Data["Binary Content"]
        Meta["File Hashes / Path / Entropy"]
    end

    subgraph "Code Entity Space (refinery/lib/frame.py)"
        Chunk["class Chunk(bytearray)"]
    end

    subgraph "Metadata Engine (refinery/lib/meta.py)"
        Oracle["class LazyMetaOracle"]
        Derivation["_Derivation Protocol"]
    end

    Data -- "is stored in" --> Chunk
    Meta -- "is managed by" --> Oracle
    Chunk -- "has property .meta" --> Oracle
    Oracle -- "computes values via" --> Derivation
```
**Sources:** [refinery/lib/frame.py:178-182](), [refinery/lib/meta.py:132-142](), [refinery/lib/meta.py:68-88]().

---

## Domain-Specific Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Squeezing** | Concatenating all outputs of a unit into a single chunk using `[]` syntax. | [refinery/lib/frame.py:84-91]() |
| **Visibility** | Whether a chunk is processed by the current unit or forwarded as-is. | [refinery/lib/frame.py:96-99]() |
| **Multibin Handler** | A prefix in an argument that transforms the argument string (e.g., `hex:`, `b64:`). | [refinery/lib/argformats.py:4-19]() |
| **Magic Variable** | Metadata keys automatically available on chunks (e.g., `index`, `size`, `crc32`). | [refinery/lib/meta.py:66-89]() |
| **Final Handler** | A multibin handler that stops further recursive processing (e.g., `s:`, `copy:`). | [refinery/lib/argformats.py:24-28]() |
| **Stream Detour** | Temporarily changing the cursor of a `MemoryFile` using a context manager. | [refinery/lib/structures.py:102-121]() |

---

## Specialized Subsystems

### The Pattern System
Refinery uses a wrapper around Python's `re` module to allow combining patterns and handling both string and byte inputs seamlessly.
- **Pattern Wrapper**: `refinery.lib.patterns.pattern` [refinery/lib/patterns/__init__.py:93-102]().
- **Alphabet**: A specialized pattern for matching strings from a specific character set [refinery/lib/patterns/__init__.py:150-154]().

### Emulator Infrastructure
Used for advanced analysis of executables and scripts (like Inno Setup or Batch).
- **VStack**: An emulation unit for extracting patched memory regions [refinery/units/formats/exe/vstack.py:129-131]().
- **EmuState**: Tracks the state of an emulation session, including memory maps and registers [refinery/units/formats/exe/vstack.py:72-88]().

**Sources:** [refinery/lib/patterns/__init__.py:1-223](), [refinery/units/formats/exe/vstack.py:1-206]().