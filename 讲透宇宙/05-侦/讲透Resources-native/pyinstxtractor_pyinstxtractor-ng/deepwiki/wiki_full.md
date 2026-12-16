# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyinstxtractor_ng.py](pyinstxtractor_ng.py)

</details>



## Purpose and Scope

PyInstxtractor-NG is a tool designed to extract the contents of PyInstaller-generated executable files. It supports both Linux ELF and Windows PE executables and works across different Python versions. This page provides a comprehensive overview of the tool's purpose, features, architecture, and extraction process.

For specific installation and usage instructions, see [Installation and Usage](#2).

Sources: [README.md:3-9]()

## Key Features

PyInstxtractor-NG offers several key features that distinguish it from similar tools:

1. **Cross-platform support**: Works with both Linux and Windows executables
2. **Cross-Python version compatibility**: Can extract executables regardless of the Python version used to build them
3. **Automatic decryption**: Supports automatic decryption of encrypted PyInstaller executables
4. **One-dir mode**: Extracts files in a way that makes them directly runnable
5. **No Python dependency**: Available as precompiled binaries, eliminating the need for a Python installation

The tool provides a standalone solution for reverse engineers, security researchers, and developers who need to inspect or modify PyInstaller-packaged applications.

Sources: [README.md:3-9](), [README.md:11-39](), [pyinstxtractor_ng.py:1-15]()

## System Architecture

### High-Level Architecture

```mermaid
flowchart TD
    A["PyInstxtractor-NG"] --> B["Executable Analysis"]
    A --> C["Archive Extraction"]
    A --> D["Decryption Engine"]
    
    B --> B1["Cookie Detection"]
    B --> B2["TOC Parsing"]
    
    C --> C1["CArchive Extraction"]
    C --> C2["PYZ Archive Extraction"]
    
    D --> D1["Crypto Key Detection"]
    D --> D2["AES Decryption"]
    
    B1 --> E["PyInstArchive.checkFile()"]
    B2 --> F["PyInstArchive.parseTOC()"]
    
    C1 --> G["PyInstArchive.extractFiles()"]
    C2 --> H["PyInstArchive._extractPyz()"]
    
    D1 --> I["PyInstArchive._getCryptoKey()"]
    D2 --> J["PyInstArchive._tryDecrypt()"]
```

The architecture follows a logical flow from executable analysis to content extraction, with specialized components for handling PyInstaller-specific structures and encryption.

Sources: [pyinstxtractor_ng.py:51-491]()

### Core Components

```mermaid
classDiagram
    class PyInstArchive {
        +filePath
        +pycMagic
        +barePycList
        +cryptoKey
        +cryptoKeyFileData
        +open()
        +close()
        +checkFile()
        +getCArchiveInfo()
        +parseTOC()
        +extractFiles()
        -_writeRawData()
        -_writePyc()
        -_extractPyz()
        -_getCryptoKey()
        -_tryDecrypt()
        -_fixBarePycs()
        -_extractCryptoKeyObject()
    }
    
    class CTOCEntry {
        +position
        +cmprsdDataSize
        +uncmprsdDataSize
        +cmprsFlag
        +typeCmprsData
        +name
    }
    
    PyInstArchive --> CTOCEntry : uses
```

The system centers around the `PyInstArchive` class, which manages the entire extraction process, from parsing the executable to extracting and processing its contents. The `CTOCEntry` class represents entries in the PyInstaller Table of Contents.

Sources: [pyinstxtractor_ng.py:39-48](), [pyinstxtractor_ng.py:51-491]()

## Extraction Process

The extraction process follows a systematic approach to identify, parse, and extract the contents of PyInstaller executables:

```mermaid
flowchart TD
    A["Input Executable"] --> B["Open File"]
    B --> C["Locate PyInstaller Cookie"]
    C --> D["Parse CArchive Info"]
    D --> E["Extract Table of Contents"]
    E --> F["Process TOC Entries"]
    
    F --> G["Extract Regular Files"]
    F --> H["Extract Python Modules"]
    F --> I["Extract PYZ Archives"]
    
    I --> J{"Is PYZ Encrypted?"}
    J -->|"Yes"| K["Decrypt with AES"]
    J -->|"No"| L["Extract Directly"]
    
    K --> M["Decompress with zlib"]
    L --> M
    
    M --> N["Write PYC Files"]
    G --> O["Output Extracted Files"]
    H --> O
    N --> O
```

The process can handle both encrypted and unencrypted archives, with automatic detection and processing of different PyInstaller versions and configurations.

Sources: [pyinstxtractor_ng.py:245-331](), [pyinstxtractor_ng.py:396-490]()

## PyInstaller Archive Structure

PyInstxtractor-NG is designed to understand and extract the complex structure of PyInstaller archives:

| Component | Description | Handling in PyInstxtractor-NG |
|-----------|-------------|------------------------------|
| CArchive | Main container archive | Parsed by `getCArchiveInfo()` and `parseTOC()` |
| Table of Contents (TOC) | Metadata about archived files | Parsed into `CTOCEntry` objects |
| PYZ Archives | Compressed Python modules | Extracted by `_extractPyz()` |
| Python Bytecode | Compiled Python code | Written as `.pyc` files with proper headers |
| Encrypted Content | AES-encrypted data | Decrypted using auto-detected keys |

The tool can identify and handle different types of archived content, including Python source files, modules, packages, and dependencies.

Sources: [pyinstxtractor_ng.py:127-170](), [pyinstxtractor_ng.py:174-228]()

## File Type Handling

PyInstxtractor-NG recognizes and handles different types of files within PyInstaller archives:

```mermaid
flowchart LR
    A["TOC Entry"] --> B{"typeCmprsData"}
    
    B -->|"s"| C["ARCHIVE_ITEM_PYSOURCE"]
    B -->|"M"| D["ARCHIVE_ITEM_PYPACKAGE"]
    B -->|"m"| E["ARCHIVE_ITEM_PYMODULE"]
    B -->|"z/Z"| F["PYZ Archive"]
    B -->|"d"| G["ARCHIVE_ITEM_DEPENDENCY"]
    B -->|"o"| H["ARCHIVE_ITEM_RUNTIME_OPTION"]
    
    C --> I["Write as .pyc"]
    D --> I
    E --> I
    F --> J["Extract PYZ contents"]
    G --> K["Skip (runtime option)"]
    H --> K
```

Each file type is processed according to its purpose and structure within the PyInstaller archive.

Sources: [pyinstxtractor_ng.py:256-328]()

## Encryption Handling

PyInstxtractor-NG includes sophisticated capabilities for handling encrypted PyInstaller archives:

```mermaid
flowchart TD
    A["Encrypted Data"] --> B["Detect _crypto_key file"]
    B --> C["Extract Key Object"]
    C --> D["Try AES-CTR Mode"]
    D -->|"Success"| E["Decompress Data"]
    D -->|"Fail"| F["Try AES-CFB Mode"]
    F -->|"Success"| E
    F -->|"Fail"| G["Extract as Encrypted"]
```

The tool supports both AES-CTR (PyInstaller ≥ 4.0) and AES-CFB (PyInstaller < 4.0) encryption modes, with automatic detection and handling.

Sources: [pyinstxtractor_ng.py:365-394](), [pyinstxtractor_ng.py:463-489]()

## Compatibility Matrix

PyInstxtractor-NG is designed to work with a wide range of PyInstaller versions:

| PyInstaller Version | Supported | Features |
|---------------------|-----------|----------|
| 2.0 - 2.1+ | ✅ | Basic extraction |
| 3.0 - 3.6 | ✅ | Enhanced TOC parsing |
| 4.0 - 4.10 | ✅ | AES-CTR encryption support |
| 5.0 - 5.10.1 | ✅ | Latest format support |

The tool automatically adjusts its extraction process based on the detected PyInstaller version.

Sources: [pyinstxtractor_ng.py:2](), [pyinstxtractor_ng.py:116-123]()

## Relationship to Other Tools

PyInstxtractor-NG is part of an ecosystem of PyInstaller extraction tools:

1. **Original pyinstxtractor**: PyInstxtractor-NG is a fork of the original pyinstxtractor tool with enhanced features
2. **pyinstxtractor-web**: A web-based version that runs in browsers using GopherJS

For web-based extraction capabilities, see the related project [pyinstxtractor-web](https://pyinstxtractor-web.netlify.app/).

Sources: [README.md:5](), [README.md:41-43]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing and using PyInstxtractor-NG, a tool designed to extract the contents of PyInstaller-generated executable files. For information about the core extraction process and how the tool handles encrypted executables, see [Core Functionality](#3).

## Installation Methods

PyInstxtractor-NG can be installed through multiple methods, depending on your requirements and environment.

### Precompiled Binaries

The simplest way to use PyInstxtractor-NG is through precompiled binaries available for both Linux and Windows platforms.

1. Download the appropriate binary for your platform from the [GitHub releases page](https://github.com/pyinstxtractor/pyinstxtractor-ng/releases)
2. No additional installation or Python environment is required
3. The binary can be executed directly from your file system

```mermaid
flowchart LR
    A["Download Binary"] --> B["Execute Binary"]
    B --> C["Extract PyInstaller Executables"]
```

Sources: [README.md:12-14]()

### PyPI Package Installation

For users who prefer to install PyInstxtractor-NG as a Python package:

```bash
pip install pyinstxtractor-ng
```

This will install the tool along with its dependencies (xdis and PyCryptoDome).

```mermaid
flowchart LR
    A["pip install pyinstxtractor-ng"] --> B["Install Dependencies"]
    B --> C["xdis v6.1.3"]
    B --> D["PyCryptoDome v3.17"]
    B --> E["Create Command Line Entry Point"]
```

Sources: [pyproject.toml:1-14](), [requirements.txt:1-2]()

## Command-Line Usage

PyInstxtractor-NG operates as a command-line tool with a straightforward interface.

### Basic Usage

```bash
# Linux
./pyinstxtractor-ng <filename>

# Windows
pyinstxtractor-ng <filename>
```

On Windows, you can also drag and drop the PyInstaller executable file onto the PyInstxtractor-NG icon.

Sources: [README.md:26-31]()

### Command-Line Options

PyInstxtractor-NG accepts the following command-line arguments:

| Argument | Description |
|----------|-------------|
| `filename` | Path to the PyInstaller executable to extract (required) |
| `-h, --help` | Show help message and exit |
| `-d, --one-dir` | One directory mode, extracts the PYZ to the same directory |

Sources: [README.md:16-25]()

### Usage Workflow

The general workflow for using PyInstxtractor-NG is illustrated below:

```mermaid
flowchart TD
    A["Input: PyInstaller Executable"] --> B["pyinstxtractor-ng"]
    B --> C{"Extract Files"}
    C -->|Default Mode| D["Create directory: <filename>_extracted"]
    C -->|One-Dir Mode| E["Extract PYZ to same directory"]
    D --> F["Extracted Files"]
    E --> F
```

Sources: [README.md:11-39]()

## One-Dir Mode Feature

The `--one-dir` mode is a useful feature for directly running extracted files without additional configuration.

### Using One-Dir Mode

```bash
# Example of using one-dir mode
pyinstxtractor-ng --one-dir main.exe
cd main.exe_extracted
python main.py
```

This mode extracts the PYZ archive into the same directory as the executable, preserving the original directory structure that the PyInstaller executable expects. This allows you to run the extracted Python files directly.

```mermaid
flowchart LR
    A["PyInstaller Executable"] --> B["pyinstxtractor-ng --one-dir"]
    B --> C["Extract to <filename>_extracted"]
    C --> D["Run Python Files Directly"]
    D --> E["python main.py"]
```

Sources: [README.md:33-39]()

## Installation Options Comparison

The table below compares the different installation methods:

| Method | Python Required | Advantages | Best For |
|--------|----------------|------------|----------|
| Precompiled Binaries | No | No dependencies needed, ready to use | Quick usage without setup |
| PyPI Package | Yes (≥3.8) | Integrated with Python ecosystem | Users already working with Python |

Sources: [README.md:12-14](), [pyproject.toml:10]()

## System Requirements

PyInstxtractor-NG has the following system requirements:

1. When using as a Python package:
   - Python 3.8 or newer
   - Dependencies: xdis 6.1.3 and PyCryptoDome 3.17

2. When using precompiled binaries:
   - No specific requirements (binaries are self-contained)

```mermaid
flowchart TD
    subgraph "Package Dependencies"
        A["pyinstxtractor-ng"] --> B["xdis==6.1.3"]
        A --> C["PyCryptoDome==3.17"]
    end
    
    subgraph "Python Requirements"
        D["Python >= 3.8"]
    end
    
    A -.-> D
```

Sources: [pyproject.toml:9-10](), [requirements.txt:1-2]()

## Supported File Types

PyInstxtractor-NG supports extraction of:

- Linux ELF executables created with PyInstaller
- Windows PE executables created with PyInstaller
- Both encrypted and non-encrypted PyInstaller archives

Sources: [README.md:3-9]()

---

# Page: Core Functionality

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

# Page: Extraction Process

# Extraction Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyinstxtractor_ng.py](pyinstxtractor_ng.py)

</details>



This document details the core extraction process used by PyInstxtractor-NG to extract contents from PyInstaller-generated executable files. It covers the archive validation, parsing, and extraction workflow that enables the recovery of Python bytecode and resources from compiled executables.

For information about handling encrypted PyInstaller executables specifically, see [Handling Encrypted Executables](#3.2).

## Overview of the Extraction Process

PyInstxtractor-NG follows a systematic procedure to extract files from PyInstaller executables, involving several key steps from validation to extraction of Python modules and resources.

```mermaid
flowchart TD
    A["PyInstaller Executable"] --> B["Open and Validate Archive"]
    B --> C["Locate PyInstaller Cookie"]
    C --> D["Extract CArchive Information"]
    D --> E["Parse Table of Contents (TOC)"]
    E --> F["Extract Files from Archive"]
    F --> G1["Extract Regular Files"]
    F --> G2["Extract Python Modules"]
    F --> G3["Extract PYZ Archives"]
    G3 --> H["Process PYZ Contents"]
    H --> I["Extract Python Bytecode"]
    I --> J["Fix pyc Headers"]
```

Sources: [pyinstxtractor_ng.py:51-523]()

## PyInstaller Archive Structure

To properly extract content, PyInstxtractor-NG needs to understand the structure of PyInstaller archives. PyInstaller executables contain an overlay section appended to the end of the PE/ELF file, which includes the CArchive structure.

```mermaid
flowchart TD
    subgraph "PyInstaller Executable"
        A["PE/ELF Executable"]
        B["PyInstaller Overlay"]
        
        A --> B
        
        subgraph "Overlay Structure"
            C["CArchive Structure"]
            D["PyInstaller Cookie"]
            E["Table of Contents (TOC)"]
            F["Python Bytecode and Resources"]
            G["PYZ Archives"]
            
            C --> D
            C --> E
            C --> F
            F --> G
        end
    end
```

Sources: [pyinstxtractor_ng.py:51-173]()

## Validation and Detection

The extraction process begins with validation of the input file and detection of PyInstaller-specific markers.

### Archive Validation

PyInstxtractor-NG first checks if the file is a valid PyInstaller archive by searching for a specific magic number (`MEI\014\013\012\013\016`) from the end of the file. This magic value identifies PyInstaller archives.

```mermaid
flowchart LR
    A["Open Input File"] --> B["Search for Magic Number"]
    B --> C{"Magic Found?"}
    C -->|"Yes"| D["Identify PyInstaller Version"]
    C -->|"No"| E["Exit: Not a PyInstaller Archive"]
    D --> F["Continue to Archive Processing"]
```

Sources: [pyinstxtractor_ng.py:78-125]()

### CArchive Information Extraction

Once validated, the tool extracts metadata about the archive, including:
- Length of the package 
- Position of the table of contents
- Python version used to create the executable

This information is crucial for correctly parsing the archive contents.

Sources: [pyinstxtractor_ng.py:127-172]()

## Table of Contents Parsing

The table of contents (TOC) contains metadata about all files embedded in the PyInstaller executable.

### TOC Structure

Each TOC entry contains the following information:

| Field | Description |
|-------|-------------|
| position | Position of the file data in the archive |
| cmprsdDataSize | Compressed size of the data |
| uncmprsdDataSize | Uncompressed size of the data |
| cmprsFlag | Flag indicating if the data is compressed |
| typeCmprsData | Type of the data (see below) |
| name | Filename or identifier |

### File Types in PyInstaller Archives

| Type Code | Description | Handling |
|-----------|-------------|----------|
| `s` | Python script (source) | Converted to `.pyc` file |
| `m` | Python module | Written as `.pyc` file |
| `M` | Python package | Written as `.pyc` file |
| `z`/`Z` | PYZ archive (bundled modules) | Extracted separately |
| `d` | Dependency | Runtime option, not extracted |
| `o` | Runtime option | Not extracted |

Sources: [pyinstxtractor_ng.py:174-228](), [pyinstxtractor_ng.py:39-48]()

## File Extraction

The extraction process handles different file types according to their type code and structure.

```mermaid
flowchart TD
    A["Begin Extraction"] --> B["Create Extraction Directory"]
    B --> C["Process Each TOC Entry"]
    C --> D{"Determine Entry Type"}
    
    D -->|"Python Source (s)"| E1["Extract as .pyc"]
    D -->|"Python Module (m)"| E2["Extract as .pyc"]
    D -->|"Python Package (M)"| E3["Extract as .pyc"]
    D -->|"PYZ Archive (z/Z)"| E4["Extract PYZ Contents"]
    D -->|"Regular File"| E5["Write Raw Data"]
    D -->|"Runtime Option (d/o)"| E6["Skip"]
    
    E1 --> F["Fix pyc Headers if Needed"]
    E2 --> F
    E3 --> F
    
    E4 --> G["Process PYZ Archive"]
```

Sources: [pyinstxtractor_ng.py:245-331]()

## PYZ Archive Extraction

PYZ archives contain Python modules compressed and potentially encrypted. The extraction of PYZ archives involves:

1. Reading the PYZ header and TOC
2. Extracting each module
3. Handling compression and encryption
4. Writing the extracted pyc files

```mermaid
flowchart TD
    A["Open PYZ Archive"] --> B["Read PYZ Magic Header"]
    B --> C["Load Table of Contents"]
    C --> D["Process Each TOC Entry"]
    D --> E{"Is Package?"}
    
    E -->|"Yes"| F["Extract as __init__.pyc"]
    E -->|"No"| G["Extract as Module.pyc"]
    
    F --> H{"Compressed?"}
    G --> H
    
    H -->|"Yes"| I["Decompress with zlib"]
    H -->|"No"| J["Use Raw Data"]
    
    I --> K{"Decompression Failed?"}
    K -->|"Yes"| L{"Try Decryption"}
    K -->|"No"| M["Write pyc File"]
    
    L -->|"Success"| M
    L -->|"Failure"| N["Write as .encrypted File"]
```

Sources: [pyinstxtractor_ng.py:396-490]()

## PYC File Handling

PyInstxtractor-NG handles Python bytecode files (`.pyc`) carefully, ensuring proper headers are added to make them compatible with Python decompilers.

### PYC File Structure

The structure of a PYC file varies depending on the Python version:

| Python Version | Header Structure |
|----------------|------------------|
| 2.x - 3.2 | Magic (4 bytes) + Timestamp (4 bytes) |
| 3.3 - 3.6 | Magic (4 bytes) + Timestamp (4 bytes) + Size (4 bytes) |
| 3.7+ | Magic (4 bytes) + Bitfield (4 bytes) + Hash/Timestamp+Size (8 bytes) |

### Writing PYC Files

The tool writes proper PYC headers based on the detected Python version, ensuring compatibility with decompilers.

Sources: [pyinstxtractor_ng.py:350-363](), [pyinstxtractor_ng.py:333-338]()

## Full Extraction Workflow

The complete extraction process integrates all these components into a cohesive workflow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant PyInstx as "PyInstxtractor-NG"
    participant Archive as "PyInstArchive"
    participant CArchive as "CArchive Parser"
    participant PYZ as "PYZ Extractor"
    participant FS as "File System"
    
    User->>PyInstx: Execute with target file
    PyInstx->>Archive: Create PyInstArchive object
    Archive->>FS: Open executable file
    Archive->>Archive: checkFile()
    Note over Archive: Locate PyInstaller cookie
    Archive->>CArchive: getCArchiveInfo()
    Note over CArchive: Extract metadata
    Archive->>CArchive: parseTOC()
    Note over CArchive: Parse table of contents
    Archive->>Archive: extractFiles()
    
    loop For each TOC entry
        Archive->>Archive: Process entry by type
        alt Python Source/Module
            Archive->>FS: Write as .pyc file
        else PYZ Archive
            Archive->>PYZ: _extractPyz()
            loop For each module in PYZ
                PYZ->>PYZ: Extract module
                alt Encrypted
                    PYZ->>PYZ: Attempt decryption
                end
                PYZ->>FS: Write module as .pyc
            end
        else Regular File
            Archive->>FS: Write raw file
        end
    end
    
    Archive->>Archive: _fixBarePycs()
    Note over Archive: Fix any pyc files missing headers
    Archive->>User: Report successful extraction
```

Sources: [pyinstxtractor_ng.py:493-523](), [pyinstxtractor_ng.py:245-490]()

## Key Implementation Classes

The extraction process is primarily implemented through these key components:

### CTOCEntry Class

Represents an entry in the Table of Contents, containing metadata about each file in the archive.

Sources: [pyinstxtractor_ng.py:39-48]()

### PyInstArchive Class

The main class that handles the entire extraction process, from validation to file extraction.

#### Primary Methods:

| Method | Purpose |
|--------|---------|
| `open()` | Opens the PyInstaller executable file |
| `checkFile()` | Validates if the file is a PyInstaller archive |
| `getCArchiveInfo()` | Extracts archive metadata |
| `parseTOC()` | Parses the table of contents |
| `extractFiles()` | Extracts all files from the archive |
| `_extractPyz()` | Handles extraction of PYZ archives |
| `_writePyc()` | Writes Python bytecode files with proper headers |
| `_tryDecrypt()` | Attempts to decrypt encrypted content |

Sources: [pyinstxtractor_ng.py:51-490]()

Through this systematic process, PyInstxtractor-NG can effectively extract the contents of PyInstaller executables, recovering Python bytecode and resources for analysis or decompilation.

---

# Page: Handling Encrypted Executables

# Handling Encrypted Executables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyinstxtractor_ng.py](pyinstxtractor_ng.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document explains how pyinstxtractor-ng handles encrypted PyInstaller executables. It covers the automatic detection of encrypted content, extraction of cryptographic keys, and the decryption process for different PyInstaller versions. For information about the general extraction process, see [Extraction Process](#3.1).

## Overview of PyInstaller Encryption

PyInstaller offers an encryption feature that protects the bundled Python bytecode using AES encryption. When a PyInstaller executable is built with encryption enabled, the bundled Python modules and packages within the PYZ archive are encrypted, making it more difficult to extract and reverse engineer the original Python code.

```mermaid
flowchart TD
    A["PyInstaller Executable"] --> B["Archive Structure"]
    B --> C["CArchive"]
    C --> D["TOC Entries"]
    D --> E["PYZ Archive"]
    E --> F["Encrypted Modules"]
    C --> G["_crypto_key Module"]
    G --- H["Contains Encryption Key"]
    F <-.-> H
```

Sources: [pyinstxtractor_ng.py:25-26](), [pyinstxtractor_ng.py:380-394]()

## Encryption Detection and Key Extraction

### Detection Process

pyinstxtractor-ng automatically detects encrypted content during the extraction process. The tool looks for:

1. A `_crypto_key` module in the PyInstaller archive, which contains the encryption key
2. Encrypted data in the PYZ archive that fails standard decompression

```mermaid
flowchart TB
    A["Extract Files"] --> B{"Find Crypto Key Module"}
    B -->|"Found"| C["Extract Key Object"]
    B -->|"Not Found"| D["No Automatic Decryption"]
    
    A --> E["Process PYZ Archive"]
    E --> F{"Try Decompress"}
    F -->|"Success"| G["Standard Extraction"]
    F -->|"Failure"| H{"Crypto Key Available?"}
    H -->|"Yes"| I["Attempt Decryption"]
    H -->|"No"| J["Extract as Encrypted"]
    
    C --> K["Store for Later Use"]
    K --> H
```

Sources: [pyinstxtractor_ng.py:302-307](), [pyinstxtractor_ng.py:318-322](), [pyinstxtractor_ng.py:464-488]()

### Key Extraction Process

When pyinstxtractor-ng detects a `_crypto_key` module, it extracts the encryption key for later use:

1. The tool identifies the module by its name ending with `_crypto_key`
2. It extracts the code object containing the key, accounting for different Python version header sizes
3. The key is then stored in memory for use during the decryption of encrypted modules

```mermaid
flowchart TD
    A["_crypto_key Module Detected"] --> B{"Python Version Check"}
    B -->|"Python ≥ 3.7"| C["Extract with 16 byte header"]
    B -->|"Python 3.3-3.6"| D["Extract with 12 byte header"]
    B -->|"Python < 3.3"| E["Extract with 8 byte header"]
    
    C --> F["Load Code Object"]
    D --> F
    E --> F
    
    F --> G["Extract Key from co_consts[0]"]
    G --> H["Store Key for Decryption"]
```

Sources: [pyinstxtractor_ng.py:339-348](), [pyinstxtractor_ng.py:365-374]()

## Decryption Process

### Supported Encryption Modes

pyinstxtractor-ng supports two AES encryption modes used by different PyInstaller versions:

1. **AES-CFB mode**: Used by PyInstaller versions < 4.0
2. **AES-CTR mode**: Used by PyInstaller versions ≥ 4.0

The tool automatically attempts both modes when decryption is needed.

### Decryption Algorithm

The decryption process follows these steps:

1. Attempt normal decompression of data (in case it's not encrypted)
2. If decompression fails, attempt decryption using AES-CTR mode
3. If that fails, attempt decryption using AES-CFB mode
4. If both decryption attempts fail, save the file with an `.encrypted` extension

```mermaid
flowchart TD
    A["Encrypted Data"] --> B["Extract Initialization Vector"]
    B --> C{"Try AES-CTR Mode"}
    C -->|"Success"| D["Decompress Data"]
    C -->|"Failure"| E{"Try AES-CFB Mode"}
    E -->|"Success"| D
    E -->|"Failure"| F["Save as .encrypted File"]
    D --> G["Write Decrypted Bytecode"]
```

Sources: [pyinstxtractor_ng.py:376-394](), [pyinstxtractor_ng.py:463-490]()

## Technical Implementation Details

### Key Components

The encryption handling functionality is implemented in the following components:

| Component | Purpose |
|-----------|---------|
| `_getCryptoKey()` | Retrieves the cryptographic key from the extracted key file |
| `_extractCryptoKeyObject()` | Extracts the code object containing the key, handling different Python version bytecode headers |
| `_tryDecrypt()` | Attempts to decrypt data using specified AES mode (CTR or CFB) |

### Decryption Method Details

The decryption is performed using the PyCryptoDome library (version 3.17), which provides the AES implementations for both CTR and CFB modes:

1. **Extraction of the 16-byte AES key** from the `_crypto_key` module
2. **Extraction of the initialization vector (IV)** from the first 16 bytes of the encrypted data
3. **Creation of the appropriate AES cipher** based on the encryption mode
4. **Decryption of the data** starting after the IV

```mermaid
flowchart TD
    A["_tryDecrypt Method"] --> B["Get 16-byte Key"]
    B --> C["Extract 16-byte IV"]
    C --> D{"AES Mode Check"}
    
    D -->|"CTR Mode"| E["Create Counter"]
    E --> F["Initialize AES-CTR Cipher"]
    F --> H["Decrypt Data"]
    
    D -->|"CFB Mode"| G["Initialize AES-CFB Cipher"]
    G --> H
```

Sources: [pyinstxtractor_ng.py:376-394](), [requirements.txt:2]()

## Error Handling and Fallback Mechanisms

pyinstxtractor-ng implements a robust fallback strategy for handling encrypted content:

1. First attempts standard decompression (for non-encrypted files)
2. If that fails, tries AES-CTR decryption followed by decompression
3. If still unsuccessful, tries AES-CFB decryption followed by decompression
4. As a last resort, saves the file with an `.encrypted` extension for manual analysis

This approach ensures maximum compatibility with different PyInstaller versions and encryption configurations while providing useful output even when automatic decryption fails.

Sources: [pyinstxtractor_ng.py:463-488]()

## Limitations

- Requires the presence of the `_crypto_key` module in the archive for automatic decryption
- The decryption key must be a 16-byte key (as enforced by the assertion on line 380)
- Custom encryption implementations in modified PyInstaller versions may not be supported

Sources: [pyinstxtractor_ng.py:379-380]()

---

# Page: One-Dir Mode Feature

# One-Dir Mode Feature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyinstxtractor_ng.py](pyinstxtractor_ng.py)

</details>



## Purpose and Overview

The One-Dir Mode feature in PyInstxtractor-NG simplifies the extraction process of PyInstaller-generated executables by altering how Python modules are organized in the extraction output. This document explains how One-Dir Mode works, its implementation, and use cases for when this feature is beneficial. For information about the general extraction process, see [Extraction Process](#3.1).

Sources: [README.md:22-25](), [README.md:33-39]()

## Technical Implementation

One-Dir Mode affects how PyInstxtractor-NG handles PYZ archives during the extraction process. PYZ archives (Python ZIPs) are containers that store compiled Python modules and packages within PyInstaller executables.

By default, PyInstxtractor-NG extracts PYZ archives into separate subdirectories named after the archive with an "_extracted" suffix. When One-Dir Mode is enabled, all Python modules are instead extracted directly into the main extraction directory, eliminating the additional directory layer.

### Implementation Logic

The One-Dir Mode feature is implemented in the `_extractPyz` method of the `PyInstArchive` class:

```mermaid
flowchart TD
    A["_extractPyz method"] --> B{"one_dir == True?"}
    B -->|"Yes"| C["Set dirName = '.'"]
    B -->|"No"| D["Set dirName = name + '_extracted'"]
    D --> E["Create directory if not exists"]
    C --> F["Begin extraction of PYZ contents"]
    E --> F
    F --> G["Extract modules to dirName"]
```

Sources: [pyinstxtractor_ng.py:396-404]()

The main implementation logic works as follows:

1. The `extractFiles` method passes the `one_dir` flag to the `_extractPyz` method
2. Inside `_extractPyz`, if `one_dir` is `True`, the extraction directory is set to the current directory (".")
3. If `one_dir` is `False`, a new directory is created named after the PYZ file with "_extracted" appended
4. All files from the PYZ archive are then extracted to the determined directory

Sources: [pyinstxtractor_ng.py:396-404](), [pyinstxtractor_ng.py:509]()

## Directory Structure Comparison

### Without One-Dir Mode

```mermaid
graph TD
    subgraph "File Structure Without One-Dir Mode"
        A["main.exe_extracted/"] --> B["main.exe files"]
        A --> C["main.pyc"]
        A --> D["pyz-archive.pyz"]
        A --> E["...other files"]
        A --> F["pyz-archive.pyz_extracted/"]
        F --> G["module1.pyc"]
        F --> H["package1/__init__.pyc"]
        F --> I["...other modules"]
    end
```

### With One-Dir Mode

```mermaid
graph TD
    subgraph "File Structure With One-Dir Mode"
        A["main.exe_extracted/"] --> B["main.exe files"]
        A --> C["main.pyc"]
        A --> D["pyz-archive.pyz"]
        A --> E["...other files"]
        A --> G["module1.pyc"]
        A --> H["package1/__init__.pyc"]
        A --> I["...other modules"]
    end
```

Sources: [pyinstxtractor_ng.py:396-404](), [README.md:33-39]()

## Command-Line Usage

The One-Dir Mode is enabled through a command-line option:

```
$ pyinstxtractor-ng --one-dir <filename>
```

The command-line parsing is implemented in the `main` function:

```mermaid
flowchart TD
    A["main() function"] --> B["Parse command-line arguments"]
    B --> C["Create PyInstArchive instance"]
    C --> D["Open archive"]
    D --> E["Check file validity"]
    E --> F["Parse archive information"]
    F --> G["Extract files with args.one_dir flag"]
```

Sources: [pyinstxtractor_ng.py:493-502](), [README.md:22-25]()

## Use Cases and Benefits

The primary benefit of One-Dir Mode is simplicity when working with the extracted files:

1. **Simplified Directory Structure**: Reduces nesting level in the extracted output
2. **Easier Module Access**: All Python modules are directly available in the main directory
3. **Streamlined Execution**: Makes it easier to run the extracted Python scripts without navigating through multiple subdirectories

### Example Use Case

```mermaid
sequenceDiagram
    participant User
    participant PyInstxtractor as "PyInstxtractor-NG"
    participant FileSystem as "File System"
    
    User->>PyInstxtractor: "Run with --one-dir flag"
    PyInstxtractor->>FileSystem: "Extract main executable files"
    PyInstxtractor->>FileSystem: "Extract PYZ directly to main directory"
    User->>FileSystem: "Directly access and run extracted main.py"
    
    Note over User,FileSystem: "Without having to enter the PYZ subdirectory"
```

Sources: [README.md:33-39]()

## Implementation in Code

The One-Dir Mode feature touches several parts of the codebase:

1. **Command-line Argument Definition**: The option is defined in the argument parser
2. **Flag Propagation**: The flag is passed from `main()` to `extractFiles()`
3. **Directory Determination**: The `_extractPyz()` method modifies its behavior based on the flag

### Code Flow

```mermaid
flowchart TD
    A["Command-line Interface"] --> |"--one-dir flag"| B["main() function"]
    B --> |"args.one_dir"| C["PyInstArchive.extractFiles()"]
    C --> |"one_dir parameter"| D["PyInstArchive._extractPyz()"]
    D --> E{"one_dir == True?"}
    E -->|"Yes"| F["Extract to current directory"]
    E -->|"No"| G["Extract to separate subdirectory"]
```

Sources: [pyinstxtractor_ng.py:495-501](), [pyinstxtractor_ng.py:509](), [pyinstxtractor_ng.py:396-404]()

## Example Usage Workflow

The README provides an example of how to use the One-Dir Mode to directly run extracted Python files:

```
X:\> pyinstxtractor-ng --one-dir main.exe
X:\> cd main.exe_extracted
X:\main.exe_extracted\> python main.py
```

With this mode, the PYZ contents are extracted directly into the "main.exe_extracted" directory, allowing immediate access to all Python modules without having to navigate through additional subdirectories.

Sources: [README.md:35-39]()

## Summary

The One-Dir Mode feature in PyInstxtractor-NG provides a simplified extraction structure that facilitates easier access to and execution of Python modules from PyInstaller-packaged executables. By flattening the directory structure during extraction, it improves the user experience when working with extracted files.

Sources: [README.md:33-39](), [pyinstxtractor_ng.py:396-404]()

---

# Page: System Architecture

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

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of the dependencies used by PyInstxtractor-NG. It covers both runtime and development dependencies, explaining their purpose and role within the system. For information about the build system that uses these dependencies, see [Build System](#6).

## Dependency Overview

PyInstxtractor-NG relies on a minimal set of core dependencies to deliver its functionality. These dependencies are carefully selected to provide essential features like bytecode disassembly and cryptographic operations while maintaining simplicity.

```mermaid
flowchart TD
    subgraph "PyInstxtractor-NG Dependencies"
        A["PyInstxtractor-NG"] --> B["Runtime Dependencies"]
        A --> C["Development Dependencies"]
        
        B --> D["xdis v6.1.3"]
        B --> E["PyCryptoDome v3.17"]
        
        D --> F["click"]
        D --> G["six"]
        F --> H["colorama\n(Windows only)"]
        
        C --> I["PyInstaller v5.10.1"]
        C --> D
        C --> E
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [requirements.txt:1-2](), [requirements-dev.txt:1-3](), [pyproject.toml:9](), [poetry.lock:1-106]()

## Runtime Dependencies

PyInstxtractor-NG requires two primary runtime dependencies to function:

| Dependency | Version | Purpose |
|------------|---------|---------|
| xdis | 6.1.3 | Cross-version Python bytecode disassembly |
| PyCryptoDome | 3.17 | Cryptographic operations for handling encrypted PyInstaller archives |

### xdis

The xdis library is a crucial component for PyInstxtractor-NG's ability to work with Python bytecode across different Python versions. It provides:

1. Python cross-version byte-code disassembly
2. Marshal routines for parsing byte-code
3. Support for a wide range of Python versions (from old to current)

xdis itself depends on:
- `click` - A command-line interface toolkit
- `six` - Python 2 and 3 compatibility utilities

The `click` dependency additionally requires `colorama` on Windows platforms for proper terminal color support.

```mermaid
flowchart LR
    subgraph "xdis Usage in PyInstxtractor-NG"
        A["PyInstxtractor-NG"] -->|"uses"| B["xdis"]
        B -->|"disassembles"| C["Python Bytecode\nfrom extracted files"]
        B -->|"provides"| D["Cross-version\ncompatibility"]
        B -->|"helps analyze"| E["PyInstaller-compiled\nPython modules"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [requirements.txt:1](), [poetry.lock:87-106]()

### PyCryptoDome

PyCryptoDome is essential for handling encrypted PyInstaller archives. It provides:

1. Cryptographic primitives required for decryption
2. Support for various encryption algorithms
3. Efficient implementation of cryptographic operations

```mermaid
flowchart LR
    subgraph "PyCryptoDome Usage in PyInstxtractor-NG"
        A["PyInstxtractor-NG"] -->|"uses"| B["PyCryptoDome"]
        B -->|"decrypts"| C["Encrypted PYZ archives"]
        B -->|"handles"| D["PyInstaller's encryption\nmechanisms"]
        B -->|"enables extraction of"| E["Protected Python\nbytecode"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [requirements.txt:2](), [poetry.lock:31-72]()

## Development Dependencies

For development and building purposes, PyInstxtractor-NG utilizes an additional dependency:

| Dependency | Version | Purpose |
|------------|---------|---------|
| PyInstaller | 5.10.1 | Building standalone executables for distribution |

PyInstaller is used specifically for creating standalone executables of PyInstxtractor-NG itself. This is somewhat meta, as PyInstxtractor-NG is a tool for extracting PyInstaller-packaged executables.

```mermaid
flowchart LR
    subgraph "Development Dependency Flow"
        A["PyInstxtractor-NG\nSource Code"] -->|"packaged with"| B["PyInstaller v5.10.1"]
        B -->|"creates"| C["Standalone PyInstxtractor-NG\nExecutables"]
        C -->|"can extract"| D["Other PyInstaller\nExecutables"]
        
        E["GitHub Actions"] -->|"uses"| B
        E -->|"automates building"| C
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [requirements-dev.txt:1]()

## Dependency Management

PyInstxtractor-NG uses two approaches to dependency management:

1. **Simple requirements files** for direct installation:
   - `requirements.txt` for runtime dependencies
   - `requirements-dev.txt` for development dependencies

2. **Poetry** for more sophisticated dependency management:
   - `pyproject.toml` defines the primary project metadata and dependencies
   - `poetry.lock` ensures reproducible installations with exact versions

### Python Version Compatibility

PyInstxtractor-NG is designed to run on Python versions:
- Minimum: Python 3.8
- Maximum: Python 3.12 (< 3.13)

This range ensures compatibility with modern Python features while maintaining broad OS support.

```mermaid
flowchart TD
    subgraph "Dependency Management"
        A["Dependency Management\nApproaches"]
        
        A --> B["Simple Requirements"]
        A --> C["Poetry System"]
        
        B --> D["requirements.txt\n(Runtime)"]
        B --> E["requirements-dev.txt\n(Development)"]
        
        C --> F["pyproject.toml\n(Project definition)"]
        C --> G["poetry.lock\n(Exact versions)"]
        
        F -->|"specifies"| H["Python >=3.8,<3.13"]
        F -->|"declares"| I["xdis==6.1.3\nPyCryptoDome==3.17"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [pyproject.toml:1-22](), [requirements.txt:1-3](), [requirements-dev.txt:1-4](), [poetry.lock:1-111]()

## Impact on System Architecture

The dependencies directly support the core extraction functionality of PyInstxtractor-NG:

1. **xdis** enables cross-version Python bytecode analysis, which is central to the extraction process for Python modules and bytecode inspection.

2. **PyCryptoDome** provides the cryptographic capabilities needed to handle encrypted PyInstaller archives, addressing the security features added in newer PyInstaller versions.

These dependencies allow PyInstxtractor-NG to maintain a focused codebase while leveraging specialized libraries for complex operations, resulting in a more maintainable and reliable tool.

Sources: [requirements.txt:1-2](), [pyproject.toml:9]()

---

# Page: Runtime Dependencies

# Runtime Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document details the external libraries required for PyInstxtractor-NG to function at runtime. These dependencies are essential components that provide specialized functionality for extracting and processing PyInstaller executables. For information about dependencies used during development but not required for runtime operation, see [Development Dependencies](#5.2).

## Overview of Dependencies

PyInstxtractor-NG relies on two primary runtime dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| xdis | 6.1.3 | Python bytecode disassembly and cross-version support |
| PyCryptoDome | 3.17 | Cryptographic operations for handling encrypted PyInstaller executables |

These dependencies are explicitly defined in the project configuration files:

Sources: [requirements.txt:1-2](), [pyproject.toml:9]()

## Primary Dependency Relationship

The following diagram illustrates how PyInstxtractor-NG depends on these external libraries and their primary functions:

```mermaid
graph TB
    pyinstng["pyinstxtractor-ng"]
    xdis["xdis v6.1.3"]
    crypto["PyCryptoDome v3.17"]
    bytecode["Python Bytecode Handling"]
    crypto_ops["Decryption Operations"]
    pyversions["Cross-Python Version Support"]
    
    pyinstng --> xdis
    pyinstng --> crypto
    
    xdis --> bytecode
    xdis --> pyversions
    crypto --> crypto_ops
```

Sources: [requirements.txt:1-2](), [pyproject.toml:9]()

## xdis Library

### Purpose and Functionality

The xdis library (version 6.1.3) provides cross-Python version disassembly capabilities for Python bytecode. In PyInstxtractor-NG, it serves critical functions:

1. Disassembling Python bytecode extracted from PyInstaller executables
2. Supporting bytecode from various Python versions (regardless of the Python version running PyInstxtractor-NG)
3. Handling Python bytecode structures consistently

### Integration with PyInstxtractor-NG

```mermaid
flowchart LR
    pyc["Python Bytecode"]
    extract["PyInstxtractor-NG"]
    xdis["xdis Library"]
    marshal["Bytecode Unmarshalling"]
    disasm["Disassembly"]
    pyver["Version Detection"]
    
    pyc --> extract
    extract --> xdis
    xdis --> marshal
    xdis --> disasm
    xdis --> pyver
```

Sources: [requirements.txt:1](), [pyproject.toml:9]()

### xdis Version Requirement

PyInstxtractor-NG requires xdis version 6.1.3 specifically. This version pinning ensures consistent behavior across all installations and prevents compatibility issues that might arise from using different versions.

## PyCryptoDome Library

### Purpose and Functionality

PyCryptoDome (version 3.17) is a self-contained cryptographic library used by PyInstxtractor-NG to handle encrypted PyInstaller archives. Key capabilities include:

1. Decryption of encrypted PyInstaller archives
2. Support for key derivation functions required to extract encrypted content
3. Handling various cryptographic primitives that PyInstaller might use for protection

### Integration with PyInstxtractor-NG

```mermaid
flowchart LR
    archive["Encrypted Archive"]
    extract["PyInstxtractor-NG"]
    crypto["PyCryptoDome Library"]
    key["Key Derivation"]
    decrypt["Decryption"]
    content["Decrypted Content"]
    
    archive --> extract
    extract --> crypto
    crypto --> key
    crypto --> decrypt
    decrypt --> content
```

Sources: [requirements.txt:2](), [pyproject.toml:9]()

### PyCryptoDome Version Requirement

PyInstxtractor-NG requires PyCryptoDome version 3.17 specifically. This exact version is specified to ensure consistent cryptographic operations across all installations.

## Functional Role Mapping

The following diagram illustrates how the runtime dependencies map to specific functional components within PyInstxtractor-NG:

```mermaid
graph TB
    subgraph "PyInstxtractor-NG"
        extract["Extraction Engine"]
        parse["Archive Parser"]
        decompile["Bytecode Processor"]
        decrypt["Decryption Handler"]
    end
    
    subgraph "Runtime Dependencies"
        xdis["xdis v6.1.3"]
        crypto["PyCryptoDome v3.17"]
    end
    
    extract --> parse
    parse --> decompile
    parse --> decrypt
    
    decompile --> xdis
    decrypt --> crypto
```

Sources: [requirements.txt:1-2](), [pyproject.toml:9]()

## Python Version Compatibility

PyInstxtractor-NG requires Python 3.8 or later for proper operation, as specified in the project configuration:

```
requires-python = ">=3.8"
```

Sources: [pyproject.toml:10]()

## Indirect Dependencies

While not directly specified in the requirements, xdis brings in its own dependencies:

- click - Command-line interface creation toolkit
- six - Python 2 and 3 compatibility library
- colorama (indirectly through click) - Cross-platform colored terminal text

These are automatically installed when xdis is installed and do not need to be specified separately in PyInstxtractor-NG's own dependency list.

Sources: [requirements.txt:1](), [pyproject.toml:9]()

## Installing Dependencies

When installing PyInstxtractor-NG through pip, these dependencies are automatically installed. For manual installation, they can be installed using:

```
pip install -r requirements.txt
```

Sources: [requirements.txt:1-2]()

---

# Page: Development Dependencies

# Development Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



## Purpose and Scope

This page documents the development dependencies of PyInstxtractor-NG - the libraries and tools required for developing, building, and testing the project, but not necessarily needed for running it. Development dependencies are distinct from runtime dependencies which are required for the application to function at runtime (for information about runtime dependencies, see [Runtime Dependencies](#5.1)).

## Development Dependencies Overview

PyInstxtractor-NG uses a minimal set of development dependencies to facilitate the development workflow, testing, and building standalone executables.

```mermaid
graph TD
    subgraph "Development Dependencies"
        A["requirements-dev.txt"]
        B["PyInstaller 5.10.1"]
        C["xdis 6.1.3"]
        D["PyCryptoDome 3.17"]
        E["Poetry"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> F["Creates standalone executables"]
    C --> G["Python bytecode analysis"]
    D --> H["Cryptographic operations"]
    E --> I["Dependency management"]
    E --> J["Build system"]
```

Sources: [requirements-dev.txt:1-3](), [pyproject.toml:19-21]()

## Key Development Dependencies

### PyInstaller

PyInstaller is the primary development dependency that is not required at runtime. It's used exclusively for testing and for building the standalone versions of PyInstxtractor-NG.

| Dependency | Version | Purpose |
|------------|---------|---------|
| PyInstaller | 5.10.1 | Building standalone executables for distribution |

Ironically, PyInstxtractor-NG (which extracts PyInstaller executables) uses PyInstaller itself to create its own standalone distributions. This creates a useful development cycle where the tool can potentially be used to analyze its own packaged versions.

Sources: [requirements-dev.txt:1]()

### Cross-purpose Dependencies

Some dependencies appear in both development and runtime requirements, as they're needed for both contexts:

| Dependency | Version | Runtime Purpose | Development Purpose |
|------------|---------|----------------|---------------------|
| xdis | 6.1.3 | Disassembling Python bytecode | Testing extraction functionality |
| PyCryptoDome | 3.17 | Decrypting encrypted PyInstaller archives | Testing decryption capabilities |

These dependencies are pinned to specific versions to ensure consistent behavior in both development and production environments.

Sources: [requirements-dev.txt:2-3](), [pyproject.toml:9]()

## Dependency Management

PyInstxtractor-NG uses Poetry for dependency management and as a build system. This simplifies the development workflow and ensures consistent builds.

```mermaid
graph LR
    subgraph "Dependency Management"
        A["pyproject.toml"]
        B["Poetry Core"]
        C["Build System"]
    end
    
    A --> B
    B --> C
    C --> D["Python Package"]
    
    E["requirements-dev.txt"] --> F["Development Environment"]
    
    style A stroke-width:2px
    style E stroke-width:2px
```

Sources: [pyproject.toml:19-21]()

## Development Dependencies and Build Process Relationship

The following diagram illustrates how development dependencies integrate with the build process:

```mermaid
flowchart TD
    A["Source Code: pyinstxtractor_ng.py"] --> B["Development Environment"]
    
    subgraph "Development Dependencies"
        C["PyInstaller 5.10.1"]
        D["xdis 6.1.3"]
        E["PyCryptoDome 3.17"]
        F["Poetry Core"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G["Build Process"]
    F --> G
    
    G --> H["Standalone Executables"]
    G --> I["PyPI Package"]
    
    J["GitHub Actions"] --> G
```

Sources: [requirements-dev.txt:1-3](), [pyproject.toml:19-21]()

## File Structure and Dependency Configuration

Development dependencies are primarily defined in two files:

```mermaid
graph LR
    subgraph "Dependency Configuration Files"
        A["requirements-dev.txt"] --> C["Explicit development requirements"]
        B["pyproject.toml"] --> D["Poetry configuration"]
        D --> E["Build system requirements"]
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
```

Sources: [requirements-dev.txt:1-3](), [pyproject.toml:15-21]()

### requirements-dev.txt

This file contains the pinned dependencies needed for development:

```
pyinstaller==5.10.1
xdis==6.1.3
PyCryptoDome==3.17
```

Sources: [requirements-dev.txt:1-3]()

### pyproject.toml

The Poetry configuration in `pyproject.toml` specifies the build system requirements:

```
[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

This configuration ensures that Poetry Core is used as the build backend for the project.

Sources: [pyproject.toml:19-21]()

## Python Version Requirements

```mermaid
graph TD
    A["Python Version Requirements"] --> B["Runtime: >=3.8"]
    A --> C["Development: >=3.8,<3.13"]
    
    B --> D["Specified in pyproject.toml"]
    C --> D
```

The project has specific Python version requirements for development:
- Minimum version: Python 3.8
- Maximum version: Python 3.12 (less than 3.13)

Sources: [pyproject.toml:10](), [pyproject.toml:16]()

## Conclusion

The development dependencies of PyInstxtractor-NG are intentionally kept minimal, focusing on essential tools needed for the development and build processes. The primary development-specific dependency is PyInstaller, which is used to create standalone executables. The project uses Poetry for dependency management and builds, ensuring a consistent and reproducible environment for development.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



This document describes the automated build and release processes for PyInstxtractor-NG. It covers the creation of standalone executables for multiple platforms and the publication of the package to PyPI.

For information about development setup and building from source code, see [Development Guide](#7) and [Building from Source](#7.2).

## Build System Overview

PyInstxtractor-NG uses GitHub Actions to automate the build and release process. The build system consists of two main workflows:

1. A build workflow for creating standalone executables for Linux and Windows
2. A PyPI publishing workflow for packaging and distributing via the Python Package Index

These workflows support multiple distribution channels, providing flexibility for users who may prefer different installation methods.

```mermaid
flowchart TD
    A["Source Code"] --> B["GitHub Actions"]
    B --> C["Build Workflow"]
    B --> D["PyPI Publish Workflow"]
    
    C --> E["Linux Build"]
    C --> F["Windows Build"]
    
    E --> G["Linux Executable"]
    F --> H["Windows Executable"]
    
    G --> I["GitHub Release"]
    H --> I
    
    D --> J["PyPI Package"]
    
    I --> K["Direct Download"]
    J --> L["pip install pyinstxtractor-ng"]
```

Sources: [.github/workflows/build.yaml:1-61](), [.github/workflows/publish.yml:1-37]()

## Executable Build Workflow

The executable build process is implemented as a GitHub Actions workflow that is manually triggered. It creates standalone executables for both Linux and Windows platforms, packages them, and creates a GitHub release.

### Build Process Architecture

```mermaid
flowchart TD
    A["Manual Trigger\nworkflow_dispatch"] --> B["GitHub Actions"]
    
    B --> C["build-linux job"]
    B --> D["build-windows job"]
    
    C --> C1["Setup micromamba\nPython 3.8 environment"]
    C1 --> C2["Install dependencies"]
    C2 --> C3["PyInstaller\nSingle-file build"]
    
    D --> D1["Setup Python 3.8"]
    D1 --> D2["Install dependencies"]
    D2 --> D3["PyInstaller\nSingle-file build"]
    
    C3 --> E1["Linux Executable"]
    D3 --> E2["Windows Executable"]
    
    E1 --> F["Date-tagged Release\n(YYYY.MM.DD)"]
    E2 --> F
```

Sources: [.github/workflows/build.yaml:1-61]()

### Linux Build Process

The Linux build utilizes micromamba to create an isolated Python environment:

1. The workflow runs on Ubuntu latest
2. micromamba is installed and creates a Python 3.8 environment
3. Development dependencies are installed from requirements-dev.txt
4. PyInstaller creates a single-file executable named "pyinstxtractor-ng"
5. A release date is set in YYYY.MM.DD format
6. A GitHub release is created with this date as the tag

The key part of the Linux build process is:

```
./bin/micromamba run -r ~/micromamba -n py38 pyinstaller -F pyinstxtractor_ng.py --name pyinstxtractor-ng
```

Sources: [.github/workflows/build.yaml:5-35]()

### Windows Build Process

The Windows build follows a similar pattern but uses GitHub Actions' built-in Python support:

1. The workflow runs on Windows 2022
2. Python 3.8 is set up using actions/setup-python
3. Development dependencies are installed from requirements-dev.txt
4. PyInstaller creates a single-file executable named "pyinstxtractor-ng.exe"
5. The same release date is used as in the Linux build
6. The Windows executable is added to the same GitHub release

Sources: [.github/workflows/build.yaml:38-61]()

### Release Management

Both build jobs contribute to a single GitHub release with these characteristics:

- Tagged and named with the current date (YYYY.MM.DD format)
- Created initially as a draft release for review
- Contains both Linux and Windows executables
- Uses the `allowUpdates: true` flag to enable both jobs to update the same release

Sources: [.github/workflows/build.yaml:27-35](), [.github/workflows/build.yaml:53-61]()

## PyPI Publishing Workflow

The PyPI publishing workflow is separate from the executable build workflow and uses Poetry for package management.

```mermaid
flowchart TD
    A["Manual Trigger\nworkflow_dispatch"] --> B["pypi-publish job"]
    B --> C["Checkout code"]
    C --> D["Setup Python 3.12"]
    D --> E["Install Poetry 2.0.0"]
    E --> F["Install dependencies"]
    F --> G["Build package with Poetry"]
    G --> H["Publish to PyPI"]
```

Sources: [.github/workflows/publish.yml:1-37]()

The PyPI publication process includes:

1. Checking out the source code
2. Setting up Python 3.12 (note that this differs from the executable build which uses 3.8)
3. Installing Poetry 2.0.0
4. Installing project dependencies
5. Building the package with `poetry build`
6. Publishing to PyPI using the official PyPA GitHub Action

The workflow uses OpenID Connect (OIDC) token-based authentication for secure publication to PyPI.

Sources: [.github/workflows/publish.yml:1-37]()

## Build System Dependencies

The build system relies on several key components:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.8 (executables)<br>3.12 (PyPI) | Runtime environment |
| PyInstaller | from requirements-dev.txt | Creates standalone executables |
| micromamba | latest | Environment manager for Linux build |
| Poetry | 2.0.0 | Package management for PyPI |
| GitHub Actions | N/A | CI/CD platform |

```mermaid
graph TD
    subgraph "Build Dependencies"
        A["requirements-dev.txt"] --> B["PyInstaller"]
        A --> C["Other dev dependencies"]
    end
    
    subgraph "PyPI Publishing"
        D["pyproject.toml"] --> E["Poetry"]
        E --> F["Package dependencies"]
    end
    
    B --> G["Standalone Executables"]
    F --> H["PyPI Package"]
```

Sources: [.github/workflows/build.yaml:21-22](), [.github/workflows/build.yaml:46](), [.github/workflows/publish.yml:25-34]()

## Release Process Workflow

The complete release process typically follows these steps:

1. Code changes are committed and pushed to the repository
2. Maintainers manually trigger the build workflow
3. GitHub Actions builds the Linux and Windows executables
4. A draft release is created with both executables
5. Maintainers review and publish the release when ready
6. The PyPI publishing workflow is triggered separately
7. The package is published to PyPI, making it available via pip

This separation allows for flexibility in release timing and coordination between binary releases and PyPI updates.

Sources: [.github/workflows/build.yaml:2](), [.github/workflows/publish.yml:2]()

---

# Page: Creating Releases

# Creating Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



## Purpose and Scope

This document details the automated process for creating standalone executable releases of PyInstxtractor-NG for both Linux and Windows platforms. It focuses on the GitHub Actions workflow that builds the executables and publishes them as GitHub releases. This document specifically addresses the creation of platform-specific binaries, not the PyPI package distribution.

For information about publishing the package to PyPI, see [PyPI Publishing](#6.2).

Sources: [.github/workflows/build.yaml:1-3]()

## Release Workflow Overview

The release process for PyInstxtractor-NG is implemented as a GitHub Actions workflow that is manually triggered. When activated, the workflow builds standalone executables for both Linux and Windows platforms and packages them into a dated GitHub release.

### Release Creation Process

```mermaid
flowchart TD
    A["Manual Trigger: workflow_dispatch"] --> B["GitHub Actions Workflow"]
    B --> C["Linux Build Job"] & D["Windows Build Job"]
    
    C --> C1["Set up micromamba with Python 3.8"]
    C1 --> C2["Install dependencies"]
    C2 --> C3["Run PyInstaller"]
    C3 --> C4["Generate Linux executable"]
    C4 --> E["Create GitHub Release"]
    
    D --> D1["Set up Python 3.8"]
    D1 --> D2["Install dependencies"]
    D2 --> D3["Run PyInstaller"]
    D3 --> D4["Generate Windows executable"]
    D4 --> E
    
    E --> F["Draft Release with Date Tag"]
```

Sources: [.github/workflows/build.yaml:2-61]()

## Platform-Specific Build Jobs

### Linux Build Process

The Linux build job runs on an Ubuntu environment and performs the following operations:

1. Checks out the repository using `actions/checkout@v3`
2. Sets up a Python 3.8 environment using micromamba
3. Installs the development dependencies from `requirements-dev.txt`
4. Runs PyInstaller to create a single-file executable:
   ```
   pyinstaller -F pyinstxtractor_ng.py --name pyinstxtractor-ng
   ```
5. Sets the release date in the format `YYYY.MM.DD`
6. Creates or updates a GitHub release with the Linux executable

Sources: [.github/workflows/build.yaml:5-36]()

### Windows Build Process

The Windows build job runs on Windows Server 2022 and follows these steps:

1. Checks out the repository using `actions/checkout@v3`
2. Sets up Python 3.8 using `actions/setup-python@v4`
3. Installs the development dependencies from `requirements-dev.txt`
4. Runs PyInstaller to create a single-file executable:
   ```
   python -m PyInstaller -F pyinstxtractor_ng.py --name pyinstxtractor-ng
   ```
5. Sets the release date (using bash shell)
6. Creates or updates the same GitHub release with the Windows executable

Sources: [.github/workflows/build.yaml:38-61]()

## Release Structure and Naming

PyInstxtractor-NG uses date-based versioning for its releases. Each release is tagged with the current date in the format `YYYY.MM.DD`. This approach provides a clear chronological ordering without requiring manual version number management.

The GitHub release is created with the following parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `name` | Current date | Identifies the release by date |
| `tag` | Current date | Provides a consistent tag format |
| `artifacts` | Built executable | Platform-specific binary to include |
| `allowUpdates` | `true` | Allows updating existing releases |
| `draft` | `true` | Creates release in draft state for review |

The release is initially created as a draft to allow for manual review before publishing. Both the Linux and Windows executables are added to the same release through the `allowUpdates: true` parameter.

Sources: [.github/workflows/build.yaml:24-35](), [.github/workflows/build.yaml:49-61]()

## Build System Architecture

The following diagram illustrates the relationship between the codebase, build workflow, and resulting releases:

```mermaid
graph TD
    src["pyinstxtractor_ng.py"] --> pyinst["PyInstaller Build Process"]
    
    reqs["requirements-dev.txt"] --> deps["Development Dependencies"]
    deps --> pyinstReq["PyInstaller v5.10.1"]
    deps --> xdisReq["xdis v6.1.3"]
    deps --> cryptoReq["PyCryptoDome v3.17"]
    
    pyinstReq --> pyinst
    
    pyinst --> linuxExe["Linux Executable: pyinstxtractor-ng"]
    pyinst --> winExe["Windows Executable: pyinstxtractor-ng.exe"]
    
    workflow[".github/workflows/build.yaml"] --> actions["GitHub Actions"]
    actions --> linuxBuild["Linux Build Process"]
    actions --> winBuild["Windows Build Process"]
    
    linuxBuild --> linuxExe
    winBuild --> winExe
    
    linuxExe --> release["GitHub Release: YYYY.MM.DD"]
    winExe --> release
```

Sources: [.github/workflows/build.yaml:1-61](), [requirements-dev.txt:1-3]()

## Dependencies

The build process relies on specific dependencies defined in `requirements-dev.txt`:

| Dependency | Version | Purpose |
|------------|---------|---------|
| PyInstaller | 5.10.1 | Creates standalone executables from Python code |
| xdis | 6.1.3 | Cross-Python version disassembler, required for runtime |
| PyCryptoDome | 3.17 | Cryptographic library for handling encrypted archives |

These dependencies are pinned to specific versions to ensure reproducible builds across different environments.

Sources: [requirements-dev.txt:1-3]()

## Triggering a Release

The release workflow is manually triggered through the GitHub Actions interface:

1. Navigate to the Actions tab in the GitHub repository
2. Select the "Build binaries for Linux & Windows" workflow
3. Click the "Run workflow" button on the main branch
4. Wait for the workflow to complete
5. Review the draft release in the Releases section
6. Publish the release when ready

The manual trigger ensures controlled release creation rather than automatic deployment on code changes.

Sources: [.github/workflows/build.yaml:2]()

## PyInstaller Configuration

PyInstaller is configured to create a single-file executable (`-F` flag) for both platforms. This produces a self-contained executable that includes:

1. The Python interpreter
2. The PyInstxtractor-NG source code
3. All required dependencies (xdis, PyCryptoDome)

The executable is named `pyinstxtractor-ng` on Linux and `pyinstxtractor-ng.exe` on Windows, explicitly set using the `--name` parameter.

Sources: [.github/workflows/build.yaml:22](), [.github/workflows/build.yaml:47]()

---

# Page: PyPI Publishing

# PyPI Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the process of publishing the PyInstxtractor-NG package to the Python Package Index (PyPI). It covers the package configuration, automated publishing workflow, and version management. For information about building standalone executables, see [Creating Releases](#6.1).

## Package Configuration

PyInstxtractor-NG uses Poetry as its build system for PyPI publishing. The package configuration is defined in the `pyproject.toml` file, which specifies metadata, dependencies, and build settings.

### Package Metadata

The package is configured with the following metadata:

| Property | Value | Description |
|----------|-------|-------------|
| Name | pyinstxtractor-ng | Package name on PyPI |
| Version | 2025.01.06 | Date-based versioning (YYYY.MM.DD) |
| Description | PyInstaller Extractor Next Generation | Short project description |
| License | GPL-3.0-only | GNU General Public License v3.0 |
| Python Requirement | >=3.8 | Compatible with Python 3.8 and newer |

Sources: [pyproject.toml:1-10]()

### Entry Point Configuration

The package defines a command-line entry point that allows users to run the tool directly after installation:

```
pyinstxtractor-ng = 'pyinstxtractor_ng:main'
```

This entry point maps the command `pyinstxtractor-ng` to the `main` function in the `pyinstxtractor_ng.py` module.

Sources: [pyproject.toml:12-13]()

### Dependencies

The package has the following runtime dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| xdis | 6.1.3 | Python bytecode disassembly |
| pycryptodome | 3.17 | Handling encrypted PyInstaller archives |

Sources: [pyproject.toml:9]()

## Publishing Workflow

PyInstxtractor-NG uses GitHub Actions to automate the PyPI publishing process. The workflow is defined in the `.github/workflows/publish.yml` file.

```mermaid
flowchart TD
    A["Manual Trigger\n(workflow_dispatch)"] --> B["GitHub Actions Workflow"]
    
    subgraph B["GitHub Actions Workflow"]
        C["Checkout Code"] --> D["Setup Python 3.12"]
        D --> E["Install Poetry"]
        E --> F["Install Dependencies"]
        F --> G["Build Package"]
        G --> H["Publish to PyPI"]
    end
    
    H --> I["PyPI Repository\n(pyinstxtractor-ng)"]
    
    I --> J["Users Install via pip"]
```

Sources: [.github/workflows/publish.yml:1-37]()

### Workflow Details

The GitHub Actions workflow runs on Ubuntu and includes the following steps:

1. **Checkout code**: Fetches the latest code from the repository
2. **Setup Python**: Installs Python 3.12
3. **Install Poetry**: Installs Poetry 2.0.0 for package management
4. **Install dependencies**: Installs project dependencies using Poetry
5. **Build package**: Creates distribution files (wheel and source)
6. **Publish to PyPI**: Uploads the built distributions to PyPI

Sources: [.github/workflows/publish.yml:16-37]()

## Package Structure

The following diagram illustrates how the project files are organized into the PyPI package:

```mermaid
graph TD
    subgraph "Repository Files"
        A["pyinstxtractor_ng.py"]
        B["pyproject.toml"]
        C["README.md"]
    end
    
    subgraph "Build Process"
        D["Poetry Build"]
    end
    
    subgraph "PyPI Package"
        E["pyinstxtractor_ng-2025.01.06-py3-none-any.whl"]
        F["pyinstxtractor_ng-2025.01.06.tar.gz"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    D --> F
    
    subgraph "Installation"
        G["Command Line Entry Point:\npyinstxtractor-ng"]
    end
    
    E --> G
    F --> G
```

Sources: [pyproject.toml:1-21](), [.github/workflows/publish.yml:33-34]()

## Publishing Procedure

The PyPI publishing process for PyInstxtractor-NG is triggered manually through the GitHub Actions workflow:

1. Navigate to the GitHub repository's "Actions" tab
2. Select the "Publish to PyPi" workflow
3. Click "Run workflow" on the main branch
4. The workflow will execute and publish the package to PyPI

This manual trigger provides control over when new versions are published, allowing for proper testing before releases.

Sources: [.github/workflows/publish.yml:2]()

## Version Management

PyInstxtractor-NG uses a date-based versioning scheme in the format `YYYY.MM.DD`. This approach provides a clear indication of when the package was released and ensures version numbers always increase with newer releases.

To update the version for a new release:

1. Modify the version in `pyproject.toml`
2. Commit and push the change
3. Trigger the publishing workflow

This simple versioning approach works well for the project's release cadence and makes it easy for users to identify how recent a version is.

Sources: [pyproject.toml:3]()

## Authentication and Security

The publishing workflow uses PyPI's trusted publishing mechanism with OpenID Connect for secure authentication. The workflow has specific permissions that allow it to publish to PyPI without needing to store API tokens or credentials.

```mermaid
sequenceDiagram
    participant "GitHub Actions" as GH
    participant "GitHub OIDC Provider" as OIDC
    participant "PyPI" as PYPI
    
    GH->>OIDC: "Request OIDC token"
    OIDC-->>GH: "Return OIDC token"
    GH->>PYPI: "Authenticate with OIDC token"
    PYPI-->>GH: "Authentication successful"
    GH->>PYPI: "Upload package distribution"
    PYPI-->>GH: "Package published successfully"
```

The environment configuration in the GitHub workflow connects to PyPI's trusted publisher system, allowing for secure package publishing without exposing credentials.

Sources: [.github/workflows/publish.yml:11-15]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This guide provides instructions for developers who want to contribute to PyInstxtractor-NG. It covers setting up a development environment, understanding the project structure, and building from source. For information about installing and using the tool, see [Installation and Usage](#2), and for details about the build system and release process, see [Build System](#6).

## Prerequisites

Before you begin development on PyInstxtractor-NG, ensure you have the following installed:

- Python 3.8 or newer
- Git
- Poetry (recommended for dependency management)

## Development Environment Setup

Follow these steps to set up your development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/pyinstxtractor/pyinstxtractor-ng.git
   cd pyinstxtractor-ng
   ```

2. Install development dependencies:
   ```bash
   # Using pip
   pip install -r requirements-dev.txt
   
   # Using Poetry (recommended)
   poetry install
   ```

The development environment setup installs all necessary dependencies, including those required for building standalone executables.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Using pip"]
    B --> D["Using Poetry"]
    C --> E["pip install -r requirements-dev.txt"]
    D --> F["poetry install"]
    E --> G["Development Environment Ready"]
    F --> G
```

Sources: [requirements-dev.txt:1-3](), [pyproject.toml:15-16]()

## Project Structure

The project has a relatively simple structure with the main functionality contained in a single file:

```mermaid
graph TD
    A["pyinstxtractor-ng Repository"] --> B["pyinstxtractor_ng.py"]
    A --> C["requirements-dev.txt"]
    A --> D["pyproject.toml"]
    A --> E[".github/workflows/"]
    
    B["pyinstxtractor_ng.py"] --> B1["Main Extraction Logic"]
    C["requirements-dev.txt"] --> C1["Development Dependencies"]
    D["pyproject.toml"] --> D1["Project Configuration"]
    E[".github/workflows/"] --> E1["CI/CD Workflows"]
```

Sources: [pyproject.toml:1-22]()

### Key Files and Their Purpose

| File | Purpose |
|------|---------|
| `pyinstxtractor_ng.py` | Contains the main extraction logic |
| `requirements-dev.txt` | Lists development dependencies |
| `pyproject.toml` | Defines project metadata and build configuration |
| `.github/workflows/` | Contains GitHub Actions workflow files for CI/CD |

Sources: [pyproject.toml:1-22](), [requirements-dev.txt:1-3]()

## Development Dependencies

PyInstxtractor-NG requires specific dependencies for development:

```mermaid
graph LR
    A["Development Dependencies"] --> B["pyinstaller v5.10.1"]
    A --> C["xdis v6.1.3"]
    A --> D["PyCryptoDome v3.17"]
    
    B --> B1["For building standalone executables"]
    C --> C1["For bytecode disassembly/analysis"]
    D --> D1["For encryption/decryption support"]
```

Sources: [requirements-dev.txt:1-3]()

The dependencies are defined in `requirements-dev.txt`:

| Dependency | Version | Purpose |
|------------|---------|---------|
| pyinstaller | 5.10.1 | Used to build standalone executables |
| xdis | 6.1.3 | Provides cross-version Python bytecode disassembly |
| PyCryptoDome | 3.17 | Handles encrypted PyInstaller archives |

Sources: [requirements-dev.txt:1-3]()

## Building from Source

### Local Development Build

For local development and testing, you can run the script directly:

```bash
python pyinstxtractor_ng.py [arguments]
```

### Creating a Package

To build a Python package from source:

```bash
# Using Poetry
poetry build

# Using pip
pip install build
python -m build
```

This creates both wheel and source distribution files in the `dist/` directory.

### Building Standalone Executables

You can create standalone executables using PyInstaller:

```bash
pyinstaller --onefile pyinstxtractor_ng.py
```

The resulting executable will be placed in the `dist/` directory.

```mermaid
flowchart TD
    A["Source Code"] --> B["Build Process"]
    B --> C["Python Package"]
    B --> D["Standalone Executable"]
    
    C --> C1["poetry build"]
    C --> C2["python -m build"]
    
    D --> D1["pyinstaller --onefile pyinstxtractor_ng.py"]
    
    C1 --> E["dist/*.whl, dist/*.tar.gz"]
    C2 --> E
    D1 --> F["dist/pyinstxtractor_ng"]
```

Sources: [requirements-dev.txt:1](), [pyproject.toml:19-21]()

## Testing Your Changes

To test your changes:

1. Create a simple PyInstaller executable for testing:
   ```bash
   # Create a simple Python script
   echo "print('Hello, World!')" > test.py
   
   # Create a PyInstaller executable
   pyinstaller --onefile test.py
   ```

2. Test your version of PyInstxtractor-NG on the executable:
   ```bash
   python pyinstxtractor_ng.py dist/test
   ```

3. Verify that the extraction works correctly by examining the extracted files.

## Dependency Management

PyInstxtractor-NG uses Poetry for dependency management, though pip can also be used.

```mermaid
graph TD
    A["Dependency Management"] --> B["Poetry"]
    A --> C["pip"]
    
    B --> B1["poetry add package"]
    B --> B2["poetry update"]
    B --> B3["poetry install"]
    
    C --> C1["pip install -r requirements-dev.txt"]
    C --> C2["pip install package"]
    C --> C3["pip freeze > requirements-dev.txt"]
```

Sources: [pyproject.toml:15-21]()

### Updating Dependencies

When updating dependencies, follow these steps:

1. Update the version in `requirements-dev.txt`
2. Update the version in `pyproject.toml` under `project.dependencies`
3. Run `poetry update` if using Poetry

## Contribution Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Make Changes"]
    C --> D["Test Changes"]
    D --> E["Create Pull Request"]
    E --> F["Code Review"]
    F --> G["Merge"]
```

1. Fork the repository on GitHub
2. Create a branch for your feature or bugfix
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Development Tools

The project uses several tools to maintain code quality:

1. **Poetry** for dependency management
2. **PyInstaller** for building standalone executables
3. **GitHub Actions** for CI/CD

Sources: [pyproject.toml:19-21](), [requirements-dev.txt:1]()

## Common Issues and Troubleshooting

### Dependency Conflicts

If you encounter dependency conflicts, try using a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
```

### PyInstaller Version Compatibility

PyInstxtractor-NG is designed to work with executables created by various versions of PyInstaller. However, for development, it's recommended to use the specific version listed in the requirements (5.10.1).

Sources: [requirements-dev.txt:1]()

## Version Management

The project uses date-based versioning as seen in the `pyproject.toml` file. When contributing, do not change the version number as this is handled during the release process.

Sources: [pyproject.toml:3]()

---

This development guide provides the essential information to get started with PyInstxtractor-NG development. For more detailed information about specific components, refer to other sections of the documentation.

---

# Page: Project Setup

# Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This document provides comprehensive instructions for setting up a development environment for PyInstxtractor-NG. It covers the prerequisites, environment setup, and dependency management required to contribute to the project. For instructions on building the tool from source, see [Building from Source](#7.2).

## Prerequisites

Before setting up the PyInstxtractor-NG development environment, ensure you have the following prerequisites installed:

- Python 3.8 or higher (but less than 3.13, as specified in pyproject.toml)
- Git (for cloning the repository)
- Poetry (recommended for dependency management)
- Basic understanding of Python development practices

Sources: [pyproject.toml:15-16]()

## Development Environment Setup

The following diagram illustrates the components needed for a complete PyInstxtractor-NG development environment:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Set Up Python Environment"]
    B --> C["Install Dependencies"]
    C --> D1["Development Dependencies"]
    C --> D2["Runtime Dependencies"]
    D1 --> E1["PyInstaller v5.10.1"]
    D2 --> E2["xdis v6.1.3"]
    D2 --> E3["PyCryptoDome v3.17"]
    E1 -.-> F["Testing Executables"]
    E2 -.-> G["Python Bytecode Analysis"]
    E3 -.-> H["Decryption Capabilities"]
```

Sources: [requirements-dev.txt:1-3](), [pyproject.toml:9]()

### Cloning the Repository

To begin development, first clone the repository from GitHub:

```bash
git clone https://github.com/pyinstxtractor/pyinstxtractor-ng.git
cd pyinstxtractor-ng
```

### Setting Up with Poetry

PyInstxtractor-NG uses Poetry for dependency management. This provides consistent development environments and simplifies dependency handling.

1. Install Poetry if you haven't already (instructions at https://python-poetry.org/docs/#installation)

2. Initialize the Poetry environment:

```bash
poetry install
```

This command will:
- Create a virtual environment if one doesn't exist
- Install all dependencies specified in pyproject.toml
- Set up the development environment

Sources: [pyproject.toml:15-21]()

### Alternative: Manual Setup with pip

If you prefer not to use Poetry, you can set up a development environment manually:

1. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

Sources: [requirements-dev.txt:1-3]()

## Dependency Structure

PyInstxtractor-NG relies on several key dependencies. Understanding their roles is essential for development.

```mermaid
graph TD
    subgraph "pyinstxtractor-ng"
        A["pyinstxtractor_ng.py"]
    end
    
    subgraph "Runtime Dependencies"
        B["xdis v6.1.3"]
        C["PyCryptoDome v3.17"]
    end
    
    subgraph "Development Dependencies"
        D["PyInstaller v5.10.1"]
    end
    
    subgraph "Dependency Tree"
        B --> E["click"]
        B --> F["six"]
        E --> G["colorama (Windows)"]
    end
    
    A --> B
    A --> C
    D -.- A
```

Sources: [pyproject.toml:9](), [poetry.lock:3-106](), [requirements-dev.txt:1-3]()

### Core Dependencies

The project has three primary dependencies:

| Dependency | Version | Purpose | Required For |
|------------|---------|---------|-------------|
| xdis | 6.1.3 | Cross-version Python bytecode disassembler | Analyzing extracted bytecode from different Python versions |
| PyCryptoDome | 3.17 | Cryptographic library | Handling encrypted PyInstaller executables |
| PyInstaller | 5.10.1 | Creates Python executables | Development and testing (not required at runtime) |

xdis itself depends on:
- click: Command-line interface toolkit
- six: Python 2 and 3 compatibility utilities

Sources: [requirements-dev.txt:1-3](), [poetry.lock:3-106]()

## Development Workflow

The following diagram outlines a typical development workflow for contributing to PyInstxtractor-NG:

```mermaid
flowchart LR
    A["Setup Environment"] --> B["Make Code Changes"]
    B --> C["Test Changes"]
    C --> D{"Tests Pass?"}
    D -->|"No"| B
    D -->|"Yes"| E["Submit Pull Request"]
    
    subgraph "Testing Process"
        C1["Create Test PyInstaller Executable"]
        C2["Extract with pyinstxtractor-ng"]
        C3["Verify Extracted Files"]
        C1 --> C2 --> C3
    end
    
    C -.-> C1
```

### Testing Your Changes

To test your changes effectively:

1. Create test PyInstaller executables with different configurations (using the PyInstaller development dependency)
2. Use your modified version of PyInstxtractor-NG to extract these executables
3. Verify that the extraction works correctly

For testing encrypted executables, you'll need to create them with a password and verify that your changes can handle the decryption process correctly.

Sources: [requirements-dev.txt:1]()

## Project Configuration

PyInstxtractor-NG uses modern Python project configuration via `pyproject.toml`. This file defines:

- Project metadata (name, version, description)
- Python version requirements
- Dependencies
- Build system configuration

The project structure follows a simple layout:

```
pyinstxtractor-ng/
├── pyinstxtractor_ng.py  # Main script
├── pyproject.toml        # Project configuration
├── poetry.lock           # Dependency lock file
├── requirements-dev.txt  # Development dependencies
└── ...
```

Sources: [pyproject.toml:1-22]()

### Version Configuration

The project follows a date-based versioning scheme (YYYY.MM.DD format) as seen in the pyproject.toml file. When making changes, ensure you don't modify the version number as this is managed by the project maintainers.

Sources: [pyproject.toml:3]()

## Conclusion

Following this setup guide should provide you with a functioning development environment for PyInstxtractor-NG. With the environment properly configured, you can now proceed to make changes, test them, and contribute to the project.

For building executable versions of the tool, see [Building from Source](#7.2).

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This page provides factual instructions for building PyInstxtractor-NG from source code. This is useful for developers who want to modify the codebase, contribute to the project, or build the latest version directly from the repository.

For setting up a complete development environment for contributing to the project, see [Project Setup](#7.1).

## Build Process Overview

The following diagram illustrates the process of building PyInstxtractor-NG from source:

```mermaid
flowchart TD
    SourceRepo["pyinstxtractor_ng.py source"] --> Clone["git clone repository"]
    Clone --> InstallDeps["pip install -r requirements-dev.txt"]
    InstallDeps --> BuildTarget{"Target Platform"}
    BuildTarget -->|"Linux"| LinuxBuild["pyinstaller -F pyinstxtractor_ng.py"]
    BuildTarget -->|"Windows"| WinBuild["pyinstaller -F pyinstxtractor_ng.py"]
    LinuxBuild --> LinuxOutput["dist/pyinstxtractor-ng"]
    WinBuild --> WinOutput["dist/pyinstxtractor-ng.exe"]
```

Sources: [.github/workflows/build.yaml:1-61]()

## Prerequisites

Before building PyInstxtractor-NG from source, you need to have:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python      | 3.8+    | Runtime environment |
| Git         | Any     | For cloning the repository |
| pip         | Any     | For installing dependencies |

## Development Dependencies

The project requires specific development dependencies for building standalone executables:

```mermaid
graph LR
    ReqDev["requirements-dev.txt"] --> PyInstaller["pyinstaller==5.10.1"]
    ReqDev --> Xdis["xdis==6.1.3"]
    ReqDev --> PyCrypto["PyCryptoDome==3.17"]
    
    PyInstaller --> BuildCommand["Used to create standalone executables"]
    Xdis --> DisassembleCode["Required for bytecode operations"]
    PyCrypto --> DecryptionFunctions["Handles encrypted PyInstaller archives"]
```

Sources: [requirements-dev.txt:1-3]()

## Setting up the build environment

1. Clone the repository:
   ```bash
   git clone https://github.com/pyinstxtractor/pyinstxtractor-ng
   cd pyinstxtractor-ng
   ```

2. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

This command installs PyInstaller, xdis, and PyCryptoDome, which are required for building the project.

Sources: [requirements-dev.txt:1-3]()

## Building standalone executables

PyInstxtractor-NG can be built into standalone executables for both Linux and Windows platforms using PyInstaller.

### Building for Linux

To build a standalone executable for Linux:

```bash
pyinstaller -F pyinstxtractor_ng.py --name pyinstxtractor-ng
```

The resulting executable will be located at `dist/pyinstxtractor-ng`.

Sources: [.github/workflows/build.yaml:22]()

### Building for Windows

To build a standalone executable for Windows:

```bash
pyinstaller -F pyinstxtractor_ng.py --name pyinstxtractor-ng
```

The resulting executable will be located at `dist/pyinstxtractor-ng.exe`.

Sources: [.github/workflows/build.yaml:47]()

## Automated Build Workflow

PyInstxtractor-NG uses GitHub Actions for automated builds. The workflow structure is defined in the `.github/workflows/build.yaml` file:

```mermaid
flowchart TD
    WorkflowDispatch["workflow_dispatch trigger"] --> GithubWorkflow[".github/workflows/build.yaml"]
    GithubWorkflow --> LinuxJob["build-linux job"]
    GithubWorkflow --> WindowsJob["build-windows job"]
    
    LinuxJob --> MicromambaSetup["micromamba create -n py38"]
    MicromambaSetup --> LinuxPipInstall["pip install -r requirements-dev.txt"]
    LinuxPipInstall --> LinuxPyInstaller["pyinstaller -F pyinstxtractor_ng.py"]
    LinuxPyInstaller --> LinuxRelease["Release: dist/pyinstxtractor-ng"]
    
    WindowsJob --> WinPythonSetup["setup-python v4 with Python 3.8"]
    WinPythonSetup --> WinPipInstall["pip install -r requirements-dev.txt"]
    WinPipInstall --> WinPyInstaller["pyinstaller -F pyinstxtractor_ng.py"]
    WinPyInstaller --> WinRelease["Release: dist/pyinstxtractor-ng.exe"]
```

Sources: [.github/workflows/build.yaml:4-61]()

The GitHub Actions workflow:
1. Triggers manually via the workflow_dispatch event
2. Runs separate jobs for Linux and Windows builds
3. Uses micromamba for Linux and actions/setup-python for Windows
4. Installs dependencies from requirements-dev.txt
5. Uses PyInstaller to build standalone executables
6. Creates a date-tagged release with the built executables

## Testing the build

After building, verify the executable by extracting a sample PyInstaller executable:

For Linux:
```bash
./dist/pyinstxtractor-ng path/to/sample_pyinstaller_executable
```

For Windows:
```cmd
dist\pyinstxtractor-ng.exe path\to\sample_pyinstaller_executable
```

## Related Pages

- For development environment setup, see [Project Setup](#7.1)
- For understanding the overall build system, see [Build System](#6)
- For publishing to PyPI, see [PyPI Publishing](#6.2)

---

# Page: License Information

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed information about the licensing of PyInstxtractor-NG, explaining the terms under which the software is distributed and the implications for users, contributors, and distributors.

## License Overview

PyInstxtractor-NG is licensed under the GNU General Public License version 3 (GPL-3.0-only) as specified in the project configuration.

```mermaid
graph TD
    A["PyInstxtractor-NG"] -->|"Licensed under"| B["GNU GPL-3.0-only"]
    B --> C["Free Software License"]
    B --> D["Copyleft License"]
    
    C --> E["Freedom to Run"]
    C --> F["Freedom to Study"]
    C --> G["Freedom to Modify"]
    C --> H["Freedom to Distribute"]
    
    D --> I["Derivative Works Must Use<br>Same License"]
```

Sources: [pyproject.toml:6](), [LICENSE:1-4]()

## License Details

The GNU General Public License version 3 (GPL-3.0) is a free, copyleft license for software and other kinds of works. It was published by the Free Software Foundation on June 29, 2007.

Key characteristics of the GPL-3.0 license:

| Aspect | Description |
|--------|-------------|
| Type | Copyleft free software license |
| Permissions | Run, study, modify, and distribute the software |
| Conditions | Source code must be made available when distributing |
| | Modifications must be released under the same license |
| | License and copyright notice must be preserved |
| Limitations | No warranty provided |
| | No liability assumed by copyright holders |

Sources: [LICENSE:10-67]()

## License Application to PyInstxtractor-NG

The license applies to all components of PyInstxtractor-NG, covering both the main extraction functionality and supporting code.

```mermaid
graph TD
    A["PyInstxtractor-NG Repository"] --> B["Source Code"]
    A --> C["Documentation"]
    A --> D["Build Scripts"]
    
    B --> E["pyinstxtractor_ng.py"]
    B --> F["Dependencies"]
    
    G["GPL-3.0 License"] -->|"Covers"| A
    G -->|"Does Not Cover"| F
    
    F --> H["xdis v6.1.3"]
    F --> I["pycryptodome v3.17"]
    
    H -->|"Has Its Own License"| J["Individual Dependency Licenses"]
    I -->|"Has Its Own License"| J
```

Sources: [pyproject.toml:1-13](), [LICENSE:71-102]()

## User Rights and Obligations

### Rights Granted

The GPL-3.0 license grants users of PyInstxtractor-NG several fundamental rights:

1. **Freedom to use**: You can use PyInstxtractor-NG for any purpose, including commercial use.
2. **Freedom to study**: You can examine how PyInstxtractor-NG works and adapt it to your needs.
3. **Freedom to modify**: You can alter the source code of PyInstxtractor-NG.
4. **Freedom to distribute**: You can share the original or your modified versions of PyInstxtractor-NG.

Sources: [LICENSE:154-177]()

### Obligations When Distributing

When distributing PyInstxtractor-NG or modified versions, you must:

1. Provide the complete source code (or information on how to obtain it).
2. Include the full license text.
3. Preserve copyright notices and attributions.
4. License the entire work under GPL-3.0 (no mixing with incompatible licenses).
5. Indicate significant modifications you've made.

```mermaid
flowchart TD
    A["Distribution of PyInstxtractor-NG"] --> B{"Original or Modified?"}
    B -->|"Original"| C["Include Original License and Notices"]
    B -->|"Modified"| D["Include License and Notices"]
    D --> E["Indicate Your Modifications"]
    D --> F["Provide Source Code"]
    C --> F
    F --> G["License Entire Work Under GPL-3.0"]
```

Sources: [LICENSE:194-244](), [LICENSE:245-292]()

## Patent Provisions

The GPL-3.0 license includes provisions regarding software patents to protect users from patent litigation risks:

1. Contributors implicitly grant patent licenses for their contributions.
2. If you sue anyone over patent issues related to the software, your rights under the license may be terminated.

Sources: [LICENSE:471-538]()

## Disclaimer of Warranty and Limitation of Liability

PyInstxtractor-NG is provided "as is" without warranty of any kind. The license explicitly disclaims:

- Implied warranties of merchantability
- Fitness for a particular purpose
- Any guarantee of quality or performance

Additionally, the authors and contributors of PyInstxtractor-NG cannot be held liable for damages arising from the use of the software.

Sources: [LICENSE:589-619]()

## Relationship with Dependencies

PyInstxtractor-NG relies on external libraries that have their own licenses:

| Dependency | Version | Purpose | License Type |
|------------|---------|---------|-------------|
| xdis | 6.1.3 | Python bytecode disassembly | [Individual license] |
| pycryptodome | 3.17 | Cryptographic operations | [Individual license] |

While PyInstxtractor-NG itself is GPL-3.0 licensed, these dependencies maintain their original licenses. When distributing PyInstxtractor-NG, these dependencies' licenses must also be respected.

Sources: [pyproject.toml:9]()

## License Compatibility

When developing additions or extensions to PyInstxtractor-NG:

```mermaid
graph TD
    A["External Code"] --> B{"License Compatible with GPL-3.0?"}
    B -->|"Yes"| C["Can be Combined with PyInstxtractor-NG"]
    B -->|"No"| D["Cannot be Directly Incorporated"]
    
    E["GPL-3.0 Compatible Licenses"] --> F["GPL-2.0 with 'or later' clause"]
    E --> G["Apache 2.0*"]
    E --> H["LGPL-3.0"]
    E --> I["MIT*"]
    E --> J["BSD*"]
    
    K["*With Special Considerations"]
```

Sources: [LICENSE:553-561]()

## Full License Text

The complete text of the GNU General Public License version 3 is included in the repository's LICENSE file. It is recommended that users and contributors review the full license to understand all terms and conditions.

Sources: [LICENSE:1-675]()

## For Further Information

For more information about the GNU GPL-3.0 license and its application, you can visit the Free Software Foundation's website or contact the PyInstxtractor-NG maintainers directly.

For information about installing and using PyInstxtractor-NG, see [Installation and Usage](#2).

For information about contributing to the project, see [Development Guide](#7).