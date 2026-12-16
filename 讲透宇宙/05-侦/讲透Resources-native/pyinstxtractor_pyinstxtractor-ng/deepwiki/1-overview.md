<!-- source: DeepWiki mcp.deepwiki.com · repo pyinstxtractor/pyinstxtractor-ng · page 1 Overview · fetched 2026-11-16 -->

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

