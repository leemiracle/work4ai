<!-- source: DeepWiki mcp.deepwiki.com · repo twogood/unshield · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [win32_msvc/unistd.h](win32_msvc/unistd.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the unshield project, explaining its purpose, architecture, and core components. Unshield is a cross-platform tool and library for extracting files from InstallShield Cabinet Files (ISCF), enabling users on non-Windows systems to access content from InstallShield-based installers.

For detailed installation instructions, see [Installation](#2.1). For comprehensive command-line usage, see [unshield Command](#2.2) and [unshield-deobfuscate Command](#2.3). For programming with the library, see [Library API Reference](#3).

## What is Unshield

Unshield solves the problem of extracting files from InstallShield Cabinet Files on systems other than Microsoft Windows. Many Pocket PC and Windows applications are distributed as InstallShield installers, making their contents inaccessible to users of Linux, FreeBSD, and other Unix-like systems.

The project consists of two main components:
- **libunshield**: A C library providing programmatic access to InstallShield archives
- **CLI tools**: Command-line utilities for end-users to extract and examine archive contents

### Key Features

| Feature | Description |
|---------|-------------|
| **Cross-platform** | Works on little-endian and big-endian systems |
| **InstallShield support** | Supports InstallShield versions 5 and later |
| **Dual interface** | Both library API and command-line tools |
| **File operations** | List contents and extract files from archives |
| **Decompression** | Built-in ZLIB decompression support |
| **Deobfuscation** | Handles obfuscated archive data |

Sources: [README.md:24-75]()

## System Architecture

The unshield system follows a layered architecture with clear separation between user interfaces, core functionality, and platform-specific code:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["unshield CLI Tool<br/>src/unshield.c"]
        DEOBF["unshield-deobfuscate<br/>src/unshield-deobfuscate.c"]
    end
    
    subgraph "Core Library (libunshield)"
        API["Public API<br/>lib/libunshield.h"]
        CORE["Main Library<br/>lib/libunshield.c"]
        FILE["File Extraction<br/>lib/file.c"]
        HELPER["Helper Utils<br/>lib/helper.c"]
    end
    
    subgraph "Format Support"
        CABFILE["CAB Format<br/>lib/cabfile.h"]
        INTERNAL["Internal Structures<br/>lib/internal.h"]
    end
    
    subgraph "Platform Layer"
        DEPS["External Dependencies<br/>ZLIB, OpenSSL, iconv"]
        COMPAT["Windows Compatibility<br/>win32_msvc/unistd.h"]
    end
    
    CLI --> API
    DEOBF --> API
    API --> CORE
    CORE --> FILE
    CORE --> HELPER
    FILE --> CABFILE
    HELPER --> INTERNAL
    CORE --> DEPS
    HELPER --> COMPAT
```

Sources: [README.md:67-75](), [win32_msvc/unistd.h:1-42]()

## Core Components

The unshield codebase is organized into several key functional areas, each with specific responsibilities:

```mermaid
graph LR
    subgraph "Archive Processing Pipeline"
        OPEN["unshield_open()<br/>Archive Opening"]
        PARSE["Header Parsing<br/>CommonHeader, CabDescriptor"]
        EXTRACT["unshield_file_save()<br/>File Extraction"]
        DECOMP["Decompression<br/>ZLIB + Custom"]
        CLOSE["unshield_close()<br/>Cleanup"]
    end
    
    subgraph "Data Organization"
        COMP["Components<br/>component.c"]
        GROUPS["File Groups<br/>file_group.c"]
        DIRS["Directories<br/>directory.c"]
        FILES["Individual Files<br/>file.c"]
    end
    
    subgraph "Support Systems"
        LOG["Logging<br/>log.c"]
        HELPER["I/O Helpers<br/>helper.c"]
        CONFIG["Build Config<br/>unshield_config.h"]
    end
    
    OPEN --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> DECOMP
    DECOMP --> CLOSE
    
    PARSE --> COMP
    PARSE --> GROUPS
    PARSE --> DIRS
    EXTRACT --> FILES
    
    EXTRACT --> LOG
    FILES --> HELPER
    HELPER --> CONFIG
```

### Key Data Structures

| Structure | Purpose | Location |
|-----------|---------|----------|
| `Unshield` | Main archive context | [lib/internal.h]() |
| `CommonHeader` | Archive header information | [lib/cabfile.h]() |
| `CabDescriptor` | Cabinet file descriptor | [lib/cabfile.h]() |
| `FileDescriptor` | Individual file metadata | [lib/cabfile.h]() |
| `UnshieldReader` | I/O abstraction layer | [lib/internal.h]() |

Sources: System architecture diagrams provided, [README.md:67-75]()

## Usage Scenarios

Unshield supports three primary usage scenarios:

### 1. Command-Line File Extraction
```bash
unshield x data1.cab          # Extract all files
unshield l data1.cab          # List archive contents
unshield t data1.cab          # Test archive integrity
```

### 2. Library Integration
Applications can use `libunshield` to programmatically access InstallShield archives through the public API defined in [lib/libunshield.h]().

### 3. Deobfuscation Processing
The `unshield-deobfuscate` tool handles archives with obfuscated content, applying seed-based XOR deobfuscation algorithms.

## InstallShield Cabinet File Processing

Unshield processes InstallShield Cabinet Files through a well-defined pipeline:

```mermaid
sequenceDiagram
    participant USER as "User/Application"
    participant API as "libunshield API"
    participant PARSER as "unshield_read_common_header()"
    participant EXTRACTOR as "unshield_file_save()"
    participant DECOMP as "ZLIB Decompression"
    
    USER->>API: "unshield_open(filename)"
    API->>PARSER: "Read CommonHeader"
    PARSER->>PARSER: "Parse CabDescriptor"
    PARSER->>PARSER: "Build file tables"
    API-->>USER: "Unshield* context"
    
    USER->>API: "unshield_file_save(index, path)"
    API->>EXTRACTOR: "Extract file data"
    EXTRACTOR->>DECOMP: "Decompress if needed"
    DECOMP->>EXTRACTOR: "Raw file data"
    EXTRACTOR-->>API: "Write to filesystem"
    
    USER->>API: "unshield_close()"
```

Sources: System architecture diagrams provided

## Build and Distribution

Unshield uses CMake for cross-platform building and supports multiple operating systems:

| Platform | Status | Notes |
|----------|--------|-------|
| Linux | ✓ Supported | Primary development platform |
| FreeBSD | ✓ Supported | Unix compatibility |
| macOS | ✓ Supported | Available via Homebrew |
| Windows | ✓ Supported | MSVC compatibility layer |

The project includes comprehensive CI/CD through GitHub Actions, ensuring compatibility across all supported platforms.

Sources: [README.md:86-94](), [win32_msvc/unistd.h:1-42]()

## License and Development

Unshield is released under the MIT License, allowing unrestricted use, modification, and distribution. The project welcomes contributions and maintains active development through its GitHub repository.

For build system details, see [Build System](#5.1). For testing information, see [Testing and CI](#5.2). For security considerations, see [Security Considerations](#6.2).

Sources: [LICENSE:1-21](), [README.md:76-83]()

---

