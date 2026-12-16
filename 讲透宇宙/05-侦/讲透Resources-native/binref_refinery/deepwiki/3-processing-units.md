<!-- source: DeepWiki mcp.deepwiki.com · repo binref/refinery · page 3 Processing Units · fetched 2026-11-16 -->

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

