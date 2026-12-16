<!-- source: DeepWiki mcp.deepwiki.com · repo binref/refinery · page 1 Overview · fetched 2026-11-16 -->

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

