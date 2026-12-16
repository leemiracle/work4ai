<!-- source: DeepWiki mcp.deepwiki.com · repo pyinstxtractor/pyinstxtractor-ng · page 3 Core Functionality · fetched 2026-11-16 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyinstxtractor_ng.py](pyinstxtractor_ng.py)

</details>



This page documents the core functionality of PyInstxtractor-NG, a tool designed to extract content from PyInstaller-generated executable files. The document focuses on the main extraction algorithms, data structures, and processes that power the extraction capability.

For installation and usage instructions, see [Installation and Usage](#2). For specific details on the extraction process, see [Extraction Process](#3.1).

## Overview

PyInstxtractor-NG provides functionality to:

1. Parse and extract PyInstaller archives (both Linux ELFs and Windows PE executables)
2. Automatically detect and handle encrypted archives
3. Process Python bytecode across different Python versions
4. Extract both standalone files and contained PYZ archives

The tool is built around a main `PyInstArchive` class that handles the entire extraction process, from validating the executable to extracting the files.

Sources: [pyinstxtractor_ng.py:51-510](), [README.md:3-9]()

## Key Components

### Main Classes and Data Structures

```mermaid
classDiagram
    class "PyInstArchive" {
        -filePath: string
        -pycMagic: bytes
        -barePycList: list
        -cryptoKey: string
        -overlaySize: int
        -overlayPos: int
        -tableOfContentsPos: int
        -tableOfContentsSize: int
        -tocList: list
        +open(): bool
        +close(): void
        +checkFile(): bool
        +getCArchiveInfo(): bool
        +parseTOC(): void
        +extractFiles(one_dir): void
    }
    
    class "CTOCEntry" {
        +position: int
        +cmprsdDataSize: int
        +uncmprsdDataSize: int
        +cmprsFlag: int
        +typeCmprsData: bytes
        +name: string
    }
    
    PyInstArchive "1" --> "*" CTOCEntry : contains
```

The core functionality revolves around two main classes:

1. **`PyInstArchive`** - The main class that handles the entire extraction process
2. **`CTOCEntry`** - A class that represents an entry in the Table of Contents of a PyInstaller archive

Sources: [pyinstxtractor_ng.py:39-48](), [pyinstxtractor_ng.py:51-191]()

### Archive Format Understanding

PyInstxtractor-NG specifically understands the PyInstaller archive format:

```mermaid
graph TD
    subgraph "PyInstaller Executable Structure"
        A["PE/ELF Header"] --> B["Executable Code"]
        B --> C["Overlay Data"]
        C --> D["CArchive Structure"]
        D --> E["Magic Number"]
        D --> F["Package Length"]
        D --> G["TOC Position"]
        D --> H["TOC Size"]
        D --> I["Python Version"]
        D --> J["Files Data"]
        J --> K["PYZ Archives"]
        J --> L["Python Modules"]
        J --> M["Other Resources"]
    end
```

The tool locates the PyInstaller "cookie" (magic bytes) to identify valid PyInstaller archives and then processes their structure.

Sources: [pyinstxtractor_ng.py:78-125](), [pyinstxtractor_ng.py:127-172]()

## Extraction Process Flow

```mermaid
flowchart TD
    Start["Start"] --> OpenFile["open()
    Opens executable file"]
    OpenFile --> CheckFile["checkFile()
    Validates PyInstaller format"]
    CheckFile --> GetArchiveInfo["getCArchiveInfo()
    Extracts archive metadata"]
    GetArchiveInfo --> ParseTOC["parseTOC()
    Parses Table of Contents"]
    ParseTOC --> ExtractFiles["extractFiles()
    Extracts all files"]
    
    subgraph "extractFiles internal process"
        ExtractFiles --> ProcessEntry["Process each TOC entry"]
        ProcessEntry --> CheckType{"Check entry type"}
        
        CheckType -->|"s (PYSOURCE)"| ExtractPyc["Extract as .pyc file"]
        CheckType -->|"m/M (MODULE/PACKAGE)"| ExtractModule["Extract Python module"]
        CheckType -->|"z/Z (PYZ)"| ExtractPyz["_extractPyz()
        Extract PYZ archive"]
        CheckType -->|"Other"| ExtractRaw["Extract raw file"]
        
        ExtractPyz --> ProcessPyzEntries["Process each PYZ entry"]
        ProcessPyzEntries --> CheckEncryption{"Is entry encrypted?"}
        CheckEncryption -->|"Yes"| TryDecrypt["_tryDecrypt()
        Attempt decryption"]
        CheckEncryption -->|"No"| DecompressData["Decompress data"]
        TryDecrypt --> DecompressData
        DecompressData --> WritePyc["_writePyc()
        Write .pyc file"]
    end
    
    ExtractFiles --> FixBarePycs["_fixBarePycs()
    Fix bare .pyc files"]
    FixBarePycs --> End["End"]
```

The extraction process follows a sequential workflow that handles different types of PyInstaller archive entries appropriately. The workflow is implemented in the `PyInstArchive` class and is initiated in the `main()` function.

Sources: [pyinstxtractor_ng.py:493-523](), [pyinstxtractor_ng.py:245-331]()

## File Type Handling

PyInstxtractor-NG recognizes different types of files in PyInstaller archives and processes them accordingly:

| Type Identifier | Description | Handling Method |
|----------------|-------------|-----------------|
| `s` | Python source code (entry points) | Extracted as `.pyc` files |
| `m` | Python module | Extracted as `.pyc` file |
| `M` | Python package | Extracted as `.pyc` file |
| `z` or `Z` | PYZ archive (compressed Python modules) | Extracted and further processed |
| `d` | Dependency | Runtime option, not extracted |
| `o` | Runtime option | Runtime option, not extracted |
| Other | Regular file | Extracted as is |

The system extracts files while preserving their directory structure and handles special cases like entry points and Python modules appropriately.

Sources: [pyinstxtractor_ng.py:266-328]()

## PYZ Archive Handling

PYZ archives are a special type of archive within PyInstaller executables that contain compressed Python modules. PyInstxtractor-NG provides specific functionality to extract and process these archives:

```mermaid
flowchart LR
    subgraph "PYZ Archive Processing"
        A["_extractPyz()"] --> B["Read PYZ Magic"]
        B --> C["Locate TOC Position"]
        C --> D["Load TOC Code Object"]
        D --> E["Iterate Through Entries"]
        E --> F{"Is Package?"}
        F -->|"Yes"| G["Extract as __init__.pyc"]
        F -->|"No"| H["Extract as normal .pyc"]
        G --> I{"Is Encrypted?"}
        H --> I
        I -->|"Yes"| J["Attempt Decryption"]
        I -->|"No"| K["Decompress Directly"]
        J --> L["_writePyc()"]
        K --> L
    end
```

The `_extractPyz()` method handles the extraction of PYZ archives, which contain compressed Python modules. These files can be stored in the same directory (one-dir mode) or in a separate directory.

Sources: [pyinstxtractor_ng.py:396-490]()

## Encryption Handling

PyInstxtractor-NG can automatically detect and handle encrypted PyInstaller executables:

```mermaid
flowchart TD
    Start["Start"] --> DetectKey["Detect _crypto_key file"]
    DetectKey --> ExtractKey["Extract cryptography key"]
    ExtractKey --> EncounterEncrypted["Encounter encrypted data"]
    EncounterEncrypted --> TryCTR["Try AES CTR mode (PyInstaller >= 4.0)"]
    TryCTR -->|"Success"| Decompress["Decompress data"]
    TryCTR -->|"Failure"| TryCFB["Try AES CFB mode (PyInstaller < 4.0)"]
    TryCFB -->|"Success"| Decompress
    TryCFB -->|"Failure"| SaveEncrypted["Save as .encrypted file"]
    Decompress --> WritePyc["Write .pyc file"]
```

The system detects encryption by looking for a `_crypto_key` file within the archive and uses PyCryptoDome to handle AES decryption in either CTR mode (PyInstaller 4.0+) or CFB mode (older PyInstaller versions).

Sources: [pyinstxtractor_ng.py:365-394](), [pyinstxtractor_ng.py:463-488]()

## Python Bytecode Handling

One of the key features of PyInstxtractor-NG is its ability to handle Python bytecode across different Python versions using the xdis library:

```mermaid
flowchart LR
    subgraph "Python Bytecode Handling"
        A["Extract bytecode data"] --> B["Detect Python version"]
        B --> C["Generate appropriate .pyc header"]
        C --> D["_writePyc()"]
        D --> E["Write magic number"]
        E --> F{"Python version check"}
        F -->|"≥ 3.7"| G["Write bitfield + hash placeholder"]
        F -->|"3.3-3.6"| H["Write timestamp + size placeholder"]
        F -->|"< 3.3"| I["Write timestamp placeholder"]
        G --> J["Write actual bytecode"]
        H --> J
        I --> J
    end
```

The system handles Python bytecode differently based on the Python version that was used to create the executable, accommodating changes in the `.pyc` file format across Python versions.

Sources: [pyinstxtractor_ng.py:350-363](), [pyinstxtractor_ng.py:333-337]()

## Summary

The core functionality of PyInstxtractor-NG revolves around understanding the PyInstaller archive format, extracting its contents, and handling special cases like encrypted files and different Python bytecode formats. The system uses a combination of direct file manipulation, compression/decompression, and cryptography to achieve its goals.

The main processing flow consists of:
1. Validating and parsing the PyInstaller executable
2. Extracting the Table of Contents
3. Extracting individual files based on their types
4. Processing PYZ archives to extract contained Python modules
5. Handling encryption when necessary
6. Ensuring Python bytecode files are correctly formatted

This core functionality allows PyInstxtractor-NG to support a wide range of PyInstaller versions (2.0 through 5.10.1) and handle various special cases that may arise during extraction.

---

