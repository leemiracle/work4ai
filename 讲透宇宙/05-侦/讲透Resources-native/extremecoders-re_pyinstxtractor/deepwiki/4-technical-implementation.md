<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/pyinstxtractor · page 4 Technical Implementation · fetched 2026-11-16 -->

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyinstxtractor.py](pyinstxtractor.py)

</details>



This page documents the internal architecture and technical details of PyInstXtractor, a tool designed to extract files from PyInstaller-generated executables. It provides an in-depth explanation of the core components, data structures, and processes that enable PyInstXtractor to identify, parse, and extract content from PyInstaller archives.

For information about how to use PyInstXtractor, see [Usage Guide](#3). For post-extraction steps including decompilation, see [Post-Extraction Steps](#5).

## Architecture Overview

PyInstXtractor utilizes a straightforward, object-oriented design with two main classes that work together to process PyInstaller executables. The tool follows a sequential extraction workflow and handles different types of entries in the archive based on their compression and content type.

```mermaid
classDiagram
    class "PyInstArchive" {
        +filePath: str
        +pycMagic: bytes
        +barePycList: list
        +fileSize: int
        +cookiePos: int
        +pyinstVer: int
        +pymaj: int
        +pymin: int
        +open()
        +close()
        +checkFile()
        +getCArchiveInfo()
        +parseTOC()
        +extractFiles()
        +_extractPyz()
        +_writePyc()
        +_fixBarePycs()
    }
    
    class "CTOCEntry" {
        +position: int
        +cmprsdDataSize: int
        +uncmprsdDataSize: int
        +cmprsFlag: int
        +typeCmprsData: byte
        +name: str
    }
    
    class "main" {
        +Creates PyInstArchive
        +Calls extraction methods
        +Reports results
    }
    
    "PyInstArchive" --> "CTOCEntry" : "populates tocList with"
    "main" --> "PyInstArchive" : "instantiates and orchestrates"
```

Sources: [pyinstxtractor.py:99-107](), [pyinstxtractor.py:109-445](), [pyinstxtractor.py:447-465]()

## Core Classes

### CTOCEntry Class

The `CTOCEntry` class serves as a data structure to represent entries in the Table of Contents (TOC) of a PyInstaller archive. Each entry contains information about a file or resource embedded in the archive.

For details, see [CTOCEntry Class](#4.2).

```mermaid
classDiagram
    class "CTOCEntry" {
        +position: int
        +cmprsdDataSize: int
        +uncmprsdDataSize: int
        +cmprsFlag: int
        +typeCmprsData: byte
        +name: str
    }
    
    note for "CTOCEntry" "position: offset in the archive\ncmprsdDataSize: size of data in archive\nuncmprsdDataSize: size after decompression\ncmprsFlag: 1 if zlib compressed, 0 otherwise\ntypeCmprsData: type code (e.g., 's', 'm', 'z')\nname: entry identifier/path"
```

Sources: [pyinstxtractor.py:99-107]()

### PyInstArchive Class

The `PyInstArchive` class is the primary workhorse of the tool, responsible for opening and validating PyInstaller executables, locating and parsing PyInstaller-specific structures, and extracting and processing embedded files.

For details, see [PyInstArchive Class](#4.1).

This class contains several constants and instance variables that define how PyInstaller archives are identified and processed:

```python
PYINST20_COOKIE_SIZE = 24           # For pyinstaller 2.0
PYINST21_COOKIE_SIZE = 24 + 64      # For pyinstaller 2.1+
MAGIC = b'MEI\014\013\012\013\016'  # Magic number identifying PyInstaller
```

Sources: [pyinstxtractor.py:109-113]()

## PyInstaller Archive Structure

PyInstaller packages Python applications into a single executable by embedding a virtual filesystem containing Python bytecode, compiled modules, and other resources. PyInstXtractor parses this structure starting from the "Cookie" located near the end of the file.

For details, see [PyInstaller Archive Structure](#4.3).

```mermaid
flowchart TD
    subgraph "PyInstaller Executable File"
        PE["PE/ELF/Mach-O Header"]
        CODE["Native Executable Code"]
        OVERLAY["Overlay Data"]
        
        PE --> CODE --> OVERLAY
        
        subgraph "CArchive Overlay"
            CARCHIVE["CArchive Data"]
            COOKIE["PyInstaller Cookie (Search Target)"]
            
            CARCHIVE --> COOKIE
            
            subgraph "CArchive Components"
                TOC["Table of Contents (TOC)"]
                DATA["Embedded Files Data"]
                
                TOC --> DATA
                
                subgraph "Embedded Items"
                    SCRIPTS["'s': ARCHIVE_ITEM_PYSOURCE"]
                    MODULES["'m': ARCHIVE_ITEM_PYMODULE"]
                    PYZ["'z': ARCHIVE_ITEM_ZIPFILE (Nested)"]
                end
            end
        end
    end
```

Sources: [pyinstxtractor.py:137-182](), [pyinstxtractor.py:185-214]()

## Type Codes in PyInstaller Archives

PyInstaller uses type codes to identify different kinds of content in the archive. PyInstXtractor handles each type differently during the `extractFiles` process.

| Type Code | Meaning | Description | Extraction Method |
|-----------|---------|-------------|-------------------|
| `s` | ARCHIVE_ITEM_PYSOURCE | Python script (entry point) | Extracted as `.pyc` file |
| `m` | ARCHIVE_ITEM_PYMODULE | Python module | Extracted as `.pyc` file |
| `M` | ARCHIVE_ITEM_PYPACKAGE | Python package | Extracted as `.pyc` file |
| `z` or `Z` | ARCHIVE_ITEM_ZIPFILE | PYZ archive | Extracted and further processed via `_extractPyz` |
| `d` | ARCHIVE_ITEM_DEPENDENCY | Runtime dependency | Not extracted |
| `o` | ARCHIVE_ITEM_RUNTIME_OPTION | Runtime option | Not extracted |

Sources: [pyinstxtractor.py:296-343]()

## Extraction Process Flow

The extraction process follows a well-defined sequential flow, beginning with a reverse search for the `MAGIC` cookie.

For details, see [Extraction Process Flow](#4.4).

```mermaid
flowchart TD
    START["main()"] --> INIT["PyInstArchive(path)"]
    INIT --> OPEN["open()"]
    OPEN --> CHECK["checkFile(): Search for MAGIC cookie"]
    CHECK --> GETINFO["getCArchiveInfo(): Read cookie metadata"]
    GETINFO --> PARSE["parseTOC(): Build CTOCEntry list"]
    PARSE --> EXTRACT["extractFiles(): Iterate through TOC"]
    
    subgraph "Extraction Loop"
        READ["Read entry data"]
        DECOMP["zlib.decompress() if cmprsFlag == 1"]
        TYPE{"Check typeCmprsData"}
        TYPE -- "s, m, M" --> WRITE_PYC["_writePyc(): Add header"]
        TYPE -- "z, Z" --> E_PYZ["_extractPyz()"]
        TYPE -- "Others" --> WRITE_RAW["Write raw file"]
    end
    
    EXTRACT --> READ
    WRITE_PYC --> FIX["_fixBarePycs(): Patch entry point headers"]
    E_PYZ --> FIX
    WRITE_RAW --> FIX
    FIX --> CLOSE["close()"]
```

Sources: [pyinstxtractor.py:137-182](), [pyinstxtractor.py:273-346](), [pyinstxtractor.py:447-465]()

## PYZ Archive Handling

PYZ archives are nested archives within PyInstaller executables that contain Python modules and packages in a compressed format. PyInstXtractor extracts these archives using the `marshal` module to load the nested TOC.

For details, see [PYZ Archive Handling](#4.5).

```mermaid
flowchart TD
    PYZ_START["_extractPyz(entry)"] --> PYZ_OPEN["Open extracted PYZ file"]
    PYZ_OPEN --> PYZ_VERIFY["Verify 'PYZ\\0' magic"]
    PYZ_VERIFY --> PYZ_TOC["marshal.load() TOC dictionary"]
    PYZ_TOC --> PYZ_LOOP["For each module in TOC"]
    
    subgraph "Module Extraction"
        PYZ_READ["Read data at position"]
        PYZ_DECOMP["zlib.decompress()"]
        PYZ_WRITE["_writePyc(): Save as .pyc"]
    end
    
    PYZ_LOOP --> PYZ_READ
    PYZ_WRITE --> PYZ_LOOP
```

Sources: [pyinstxtractor.py:372-445]()

## Handling Python Bytecode

PyInstXtractor must handle Python bytecode files correctly, including fixing their headers to make them compatible with Python decompilers. The tool captures the `pycMagic` from the PYZ archive to patch scripts that are stored without headers in the CArchive.

```mermaid
flowchart TD
    START["_writePyc()"] --> MAGIC["Write pycMagic"]
    MAGIC --> VERSION{"Python version?"}
    
    VERSION -- ">= 3.7" --> PEP552["Write 12-byte header (PEP 552)"]
    VERSION -- "3.3 - 3.6" --> PY33["Write 8-byte header (Timestamp + Size)"]
    VERSION -- "< 3.3" --> LEGACY["Write 4-byte header (Timestamp)"]
    
    PEP552 --> DATA["Write bytecode"]
    PY33 --> DATA
    LEGACY --> DATA
```

Sources: [pyinstxtractor.py:349-369](), [pyinstxtractor.py:116-117]()

## Security Considerations

PyInstXtractor implements several security measures to prevent path traversal attacks and handle corrupt data:

1. **Path Traversal Prevention**: Leading slashes are removed and `..` components are replaced with `_` to ensure files remain within the extraction directory. [pyinstxtractor.py:264-270]()
2. **Unnamed Entries**: Entries with empty names are assigned a random UUID using `uniquename()`. [pyinstxtractor.py:96](), [pyinstxtractor.py:242-243]()
3. **Encryption Fallback**: If a PYZ entry cannot be decompressed (often due to encryption), it is dumped with an `.encrypted` extension. [pyinstxtractor.py:432-442]()

Sources: [pyinstxtractor.py:96](), [pyinstxtractor.py:242-243](), [pyinstxtractor.py:264-270](), [pyinstxtractor.py:432-442]()

---

