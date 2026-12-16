<!-- source: DeepWiki mcp.deepwiki.com · repo pyinstxtractor/pyinstxtractor-ng · page 4 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyinstxtractor_ng.py](pyinstxtractor_ng.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the overall architecture of PyInstxtractor-NG, detailing its components, design principles, and how they interact to extract content from PyInstaller executables. It covers the high-level structure of the application, key classes, processing flow, and relationships between system components.

For details on using the extractor, see [Installation and Usage](#2). For information about specific extraction techniques, see [Core Functionality](#3).

## High-Level Architecture Overview

PyInstxtractor-NG follows a modular, single-purpose design that emphasizes portability and compatibility across different Python versions. The architecture is built around a core extraction engine that processes PyInstaller executables regardless of the Python version used to create them.

```mermaid
graph TD
    subgraph "Entry Point"
        A[["main() Function"]]
    end

    subgraph "Core Components"
        B[["PyInstArchive Class"]]
        C[["CTOCEntry Class"]]
        D["Utility Functions"]
    end

    subgraph "External Dependencies"
        E["xdis Library"]
        F["PyCryptoDome Library"]
    end

    A -->|"initializes"| B
    B -->|"creates"| C
    B -->|"uses"| D
    B -->|"uses for unmarshal"| E
    B -->|"uses for decryption"| F
```

Sources: [pyinstxtractor_ng.py:493-527](), [pyinstxtractor_ng.py:51-492](), [pyinstxtractor_ng.py:39-48](), [pyinstxtractor_ng.py:25-36]()

## Component Details

### Core Extraction Engine

The central component is the `PyInstArchive` class, which handles the entire extraction process. This class is responsible for:

1. Opening and validating PyInstaller executables
2. Parsing the archive structure
3. Extracting the table of contents
4. Extracting and processing files within the archive
5. Handling encryption/decryption when needed

```mermaid
classDiagram
    class PyInstArchive {
        +filePath: string
        +pycMagic: bytes
        +barePycList: list
        +cryptoKey: bytes
        +cookiePos: int
        +pyinstVer: int
        +open(): bool
        +close(): void
        +checkFile(): bool
        +getCArchiveInfo(): bool
        +parseTOC(): void
        +extractFiles(): void
        -_extractPyz(): void
        -_writePyc(): void
        -_getCryptoKey(): bytes
        -_tryDecrypt(): bytes
    }
    
    class CTOCEntry {
        +position: int
        +cmprsdDataSize: int
        +uncmprsdDataSize: int
        +cmprsFlag: int
        +typeCmprsData: bytes
        +name: string
    }
    
    PyInstArchive --> CTOCEntry : creates
```

Sources: [pyinstxtractor_ng.py:51-492](), [pyinstxtractor_ng.py:39-48]()

### Extraction Process Flow

The process flow in PyInstxtractor-NG is sequential and follows a clear pipeline approach:

```mermaid
flowchart TD
    A[["main() Entry Point"]] --> B["Create PyInstArchive Object"]
    B --> C["Open Executable File"]
    C --> D{"Check File Validity"}
    D -->|"Valid"| E["Get CArchive Info"]
    D -->|"Invalid"| X["Exit with Error"]
    E --> F["Parse Table of Contents"]
    F --> G["Extract Files"]
    G --> H["Process Regular Files"]
    G --> I["Process Python Modules"]
    G --> J["Process PYZ Archives"]
    J --> K{"Is Entry Encrypted?"}
    K -->|"Yes"| L["Decrypt with AES"]
    K -->|"No"| M["Extract Directly"]
    L --> N["Decompress with zlib"]
    M --> N
    N --> O["Write as pyc File"]
    O --> P["Fix Bare pyc Files if Needed"]
    P --> Q["Complete Extraction"]
```

Sources: [pyinstxtractor_ng.py:493-527](), [pyinstxtractor_ng.py:245-331](), [pyinstxtractor_ng.py:396-491]()

## Data Structures

The application uses several key data structures to manage the extraction process:

### Table of Contents Entry

The `CTOCEntry` class represents an entry in the PyInstaller archive's table of contents. Each entry contains metadata about a file within the archive:

```mermaid
classDiagram
    class CTOCEntry {
        +position: int
        +cmprsdDataSize: int
        +uncmprsdDataSize: int
        +cmprsFlag: int
        +typeCmprsData: bytes
        +name: string
    }
```

Sources: [pyinstxtractor_ng.py:39-48]()

### File Type Classification

PyInstxtractor-NG uses a type classification system based on PyInstaller's internal encoding, represented by the `typeCmprsData` field in `CTOCEntry`:

| Type Code | Description | Handling Method |
|-----------|-------------|----------------|
| `s` | ARCHIVE_ITEM_PYSOURCE | Possible entry points, saved as .pyc |
| `M` | ARCHIVE_ITEM_PYPACKAGE | Python packages with intact headers |
| `m` | ARCHIVE_ITEM_PYMODULE | Python modules with intact headers |
| `z` or `Z` | PYZ Archive | Nested archive requiring extraction |
| `d` | ARCHIVE_ITEM_DEPENDENCY | Runtime dependency (not extracted) |
| `o` | ARCHIVE_ITEM_RUNTIME_OPTION | Runtime option (not extracted) |

Sources: [pyinstxtractor_ng.py:266-328]()

## Encryption Handling

PyInstxtractor-NG has a robust mechanism for handling encrypted PyInstaller archives:

```mermaid
flowchart TD
    A["Encounter Encrypted Data"] --> B{"Detect _crypto_key File?"}
    B -->|"Yes"| C["Extract Crypto Key"]
    B -->|"No"| D["Use Fallback Methods"]
    C --> E{"PyInstaller >= 4.0?"}
    E -->|"Yes"| F["Try AES CTR Mode"]
    E -->|"No"| G["Try AES CFB Mode"]
    F --> H{"Decryption Successful?"}
    G --> H
    H -->|"Yes"| I["Decompress Data"]
    H -->|"No"| J["Save as Encrypted File"]
```

Sources: [pyinstxtractor_ng.py:365-394](), [pyinstxtractor_ng.py:463-490]()

## Cross-Version Compatibility Strategy

A key architectural feature is the ability to handle PyInstaller executables from various Python versions:

```mermaid
flowchart TD
    A["Detect Python Version\nin Executable"] --> B["Extract Magic Number"]
    B --> C["Determine Header Format"]
    C --> D{"Python 3.7+?"}
    D -->|"Yes"| E["Use 16 Byte Header"]
    D -->|"No"| F{"Python 3.3-3.6?"}
    F -->|"Yes"| G["Use 12 Byte Header"]
    F -->|"No"| H["Use 8 Byte Header"]
    E --> I["Write Proper pyc Format"]
    G --> I
    H --> I
```

Sources: [pyinstxtractor_ng.py:350-363](), [pyinstxtractor_ng.py:333-348]()

## Dependency Integration

PyInstxtractor-NG relies on two critical external dependencies:

1. **xdis**: Used for unmarshalling Python code objects, providing cross-version compatibility
2. **PyCryptoDome**: Used for decryption of encrypted PyInstaller archives

```mermaid
graph TD
    A[["PyInstxtractor-NG"]] --> B["xdis Library"]
    A --> C["PyCryptoDome Library"]
    
    B --> D["load_code Function"]
    C --> E["AES Module"]
    C --> F["Counter Module"]
    
    D -->|"Unmarshals"| G["Python Code Objects"]
    E -->|"Provides"| H["AES.MODE_CTR\nAES.MODE_CFB"]
    F -->|"Provides"| I["Counter Generation"]
```

Sources: [pyinstxtractor_ng.py:25-28](), [requirements.txt:1-2]()

## Design Principles

PyInstxtractor-NG follows several key design principles:

1. **Single Responsibility**: Each class and function has a clear, focused purpose
2. **Cross-Version Compatibility**: Works with PyInstaller executables from various Python versions
3. **Progressive Processing**: Files are processed step-by-step, from validation to extraction
4. **Robust Error Handling**: Graceful handling of errors with informative messages
5. **Minimal Dependencies**: Only two external libraries are required

## Error Handling Architecture

The application employs a structured approach to error handling:

```mermaid
flowchart TD
    A["Process Start"] --> B{"File Open Success?"}
    B -->|"No"| C["Log Error\nExit with Code 1"]
    B -->|"Yes"| D{"File Format Valid?"}
    D -->|"No"| E["Log Error\nExit with Code 1"]
    D -->|"Yes"| F{"CArchive Info Valid?"}
    F -->|"No"| G["Log Error\nExit with Code 1"]
    F -->|"Yes"| H["Process Successfully\nExit with Code 0"]
    
    subgraph "Error Messages"
        C
        E
        G
    end
```

Sources: [pyinstxtractor_ng.py:493-527](), [pyinstxtractor_ng.py:30-31]()

## Conclusion

PyInstxtractor-NG's architecture is designed for flexibility, reliability, and cross-version compatibility. The modular design with focused classes and a clear processing flow enables handling of PyInstaller executables from various Python versions. The architecture balances complexity with usability, providing advanced features like encryption handling while maintaining a straightforward interface.

For more detailed information on the extraction process, see [Extraction Process](#3.1). For information about handling encrypted executables, see [Handling Encrypted Executables](#3.2).

---

