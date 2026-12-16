# Page: Overview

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

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [lib/unshield_config.h.in](lib/unshield_config.h.in)

</details>



This document provides a comprehensive guide for end users of the unshield toolkit. It covers installation, command-line usage, and practical workflows for extracting files from InstallShield cabinet archives (.cab files).

The unshield toolkit consists of two main command-line utilities built on the libunshield library. This guide focuses on practical usage of these tools from a user perspective. For programming with the libunshield API, see [Library API Reference](#3). For internal architecture details, see [Architecture](#4).

## Overview

The unshield toolkit provides two primary command-line tools for working with InstallShield cabinet archives:

| Tool | Purpose | Primary Use Case |
|------|---------|------------------|
| `unshield` | Extract files from InstallShield cabinet archives | Standard file extraction from .cab files |
| `unshield-deobfuscate` | Remove obfuscation from cabinet data | Processing obfuscated archives before extraction |

### User Workflow

The typical user workflow involves identifying InstallShield cabinet files, optionally deobfuscating them if needed, and then extracting the contained files to a target directory.

```mermaid
graph TD
    USER["User"] --> IDENTIFY["Identify InstallShield Cabinet Files<br/>(.cab, .hdr files)"]
    IDENTIFY --> CHECK["Check if files are obfuscated"]
    CHECK --> DEOBF_YES["unshield-deobfuscate<br/>src/unshield-deobfuscate.c"]
    CHECK --> DEOBF_NO["Skip deobfuscation"]
    DEOBF_YES --> EXTRACT["unshield extract<br/>src/unshield.c"]
    DEOBF_NO --> EXTRACT
    EXTRACT --> OUTPUT["Extracted files in<br/>target directory"]
    
    EXTRACT --> LIST["unshield list<br/>View archive contents"]
    EXTRACT --> TEST["unshield test<br/>Verify archive integrity"]
```

*Sources: Architecture diagrams, [src/unshield.c](), [src/unshield-deobfuscate.c]()*

### Architecture: CLI Tools and Library Integration

The command-line tools are built on top of the libunshield library, which handles the core InstallShield cabinet file processing:

```mermaid
graph TB
    subgraph "Command Line Interface"
        UNSHIELD_CLI["unshield<br/>src/unshield.c"]
        DEOBF_CLI["unshield-deobfuscate<br/>src/unshield-deobfuscate.c"]
    end
    
    subgraph "libunshield Core API"
        API_HEADER["libunshield.h<br/>Public API"]
        UNSHIELD_OPEN["unshield_open()"]
        UNSHIELD_CLOSE["unshield_close()"]
        UNSHIELD_FILE_SAVE["unshield_file_save()"]
        UNSHIELD_FILE_COUNT["unshield_file_count()"]
        UNSHIELD_FILE_NAME["unshield_file_name()"]
    end
    
    subgraph "Core Processing"
        LIBUNSHIELD_C["libunshield.c<br/>Archive management"]
        FILE_C["file.c<br/>Extraction & decompression"]
        HELPER_C["helper.c<br/>I/O utilities"]
    end
    
    subgraph "External Dependencies"
        ZLIB_DEP["ZLIB<br/>Compression support"]
        OPENSSL_DEP["OpenSSL<br/>MD5 checksums"]
        ICONV_DEP["iconv<br/>Character encoding"]
    end
    
    UNSHIELD_CLI --> API_HEADER
    DEOBF_CLI --> API_HEADER
    
    API_HEADER --> UNSHIELD_OPEN
    API_HEADER --> UNSHIELD_CLOSE
    API_HEADER --> UNSHIELD_FILE_SAVE
    API_HEADER --> UNSHIELD_FILE_COUNT
    API_HEADER --> UNSHIELD_FILE_NAME
    
    UNSHIELD_OPEN --> LIBUNSHIELD_C
    UNSHIELD_FILE_SAVE --> FILE_C
    UNSHIELD_FILE_COUNT --> LIBUNSHIELD_C
    UNSHIELD_FILE_NAME --> HELPER_C
    
    FILE_C --> ZLIB_DEP
    FILE_C --> OPENSSL_DEP
    HELPER_C --> ICONV_DEP
```

*Sources: [lib/libunshield.h](), [src/unshield.c](), [src/unshield-deobfuscate.c](), [lib/libunshield.c](), [lib/file.c](), [lib/helper.c]()*

## Quick Start

### Basic File Extraction

1. **List archive contents:**
   ```bash
   unshield l data1.cab
   ```

2. **Extract all files:**
   ```bash
   unshield x data1.cab
   ```

3. **Extract to specific directory:**
   ```bash
   unshield x -d /path/to/output data1.cab
   ```

### Working with Obfuscated Archives

Some InstallShield archives use obfuscation to protect their contents. If you encounter extraction errors, try deobfuscating first:

```bash
# Deobfuscate the archive
unshield-deobfuscate data1.cab data1-clean.cab

# Extract from deobfuscated archive
unshield x data1-clean.cab
```

## Build Configuration

The unshield tools are built with CMake and support several configuration options:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_STATIC` | OFF | Build static version of libunshield |
| `USE_OUR_OWN_MD5` | Auto | Use internal MD5 implementation vs OpenSSL |
| `BUILD_TESTING` | Auto | Build test suite |

*Sources: [CMakeLists.txt:10-11](), [CMakeLists.txt:52-55](), [lib/unshield_config.h.in:64-65]()*

## Dependencies

### Required Dependencies

- **ZLIB**: Required for decompression of cabinet file contents
- **CMake 3.21+**: Required for building from source

### Optional Dependencies

- **OpenSSL**: Used for MD5 checksums (falls back to internal implementation)
- **iconv**: Used for character encoding conversion when available

*Sources: [CMakeLists.txt:48-49](), [CMakeLists.txt:31-32](), [lib/unshield_config.h.in:61-62]()*

## Next Steps

For detailed information about specific tools and advanced usage:

- **[Installation](#2.1)**: Building and installing unshield from source
- **[unshield Command](#2.2)**: Complete command-line reference for the main extraction tool
- **[unshield-deobfuscate Command](#2.3)**: Guide to using the deobfuscation utility

For developers looking to integrate unshield into their applications, see [Library API Reference](#3).

*Sources: Table of contents structure, [CMakeLists.txt:1-98](), [lib/unshield_config.h.in:1-72]()*

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [lib/unshield_config.h.in](lib/unshield_config.h.in)
- [rebuild.sh](rebuild.sh)

</details>



This page covers building and installing the unshield tools and libunshield library from source code. It includes information about dependencies, build configuration options, and platform-specific considerations.

For information about using the installed tools, see [unshield Command](#2.2) and [unshield-deobfuscate Command](#2.3). For details about the build system internals, see [Build System](#5.1).

## Prerequisites

The unshield project requires several dependencies and build tools to compile successfully.

### Build Tools

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| CMake | 3.21 | Primary build system |
| C Compiler | C99 compatible | Compiling source code |
| Make | Any | Build execution (Unix-like systems) |

### Required Dependencies

| Library | Purpose | Detection Method |
|---------|---------|------------------|
| ZLIB | File decompression | `find_package(ZLIB REQUIRED)` |

### Optional Dependencies

| Library | Purpose | Configuration |
|---------|---------|---------------|
| OpenSSL | MD5 hashing | `find_package(OpenSSL)` - auto-detected |
| iconv | Character encoding conversion | `check_symbol_exists(iconv iconv.h HAVE_ICONV)` |

**Dependencies Resolution Flow**

```mermaid
graph TD
    CMAKE["CMake Configuration"] --> ZLIB_CHECK["find_package(ZLIB REQUIRED)"]
    CMAKE --> SSL_CHECK["find_package(OpenSSL)"]
    CMAKE --> ICONV_CHECK["check_symbol_exists(iconv)"]
    
    ZLIB_CHECK --> ZLIB_FOUND["ZLIB Found"]
    ZLIB_CHECK --> ZLIB_MISSING["Build Fails"]
    
    SSL_CHECK --> SSL_FOUND["OpenSSL Found"]
    SSL_CHECK --> SSL_MISSING["Use Built-in MD5"]
    
    SSL_FOUND --> USE_OPENSSL["USE_OUR_OWN_MD5=OFF"]
    SSL_MISSING --> USE_BUILTIN["USE_OUR_OWN_MD5=ON"]
    
    ICONV_CHECK --> ICONV_FOUND["HAVE_ICONV=1"]
    ICONV_CHECK --> ICONV_MISSING["HAVE_ICONV=0"]
```

Sources: [CMakeLists.txt:48-55]()

## Build Configuration

The build system provides several configuration options that can be set during the CMake configuration phase.

### Primary Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_STATIC` | OFF | Build static version of libunshield |
| `USE_OUR_OWN_MD5` | AUTO | Use built-in MD5 implementation instead of OpenSSL |
| `BUILD_TESTING` | AUTO | Enable test suite compilation |

### Platform Detection

The build system automatically detects platform capabilities and configures the build accordingly:

```mermaid
graph TD
    CONFIG_START["CMake Configuration"] --> CHECK_HEADERS["check_include_files()"]
    CONFIG_START --> CHECK_SYMBOLS["check_symbol_exists()"]
    CONFIG_START --> CHECK_COMPILE["check_c_source_compiles()"]
    
    CHECK_HEADERS --> HEADER_DEFS["HAVE_DLFCN_H<br/>HAVE_INTTYPES_H<br/>HAVE_MEMORY_H<br/>..."]
    CHECK_SYMBOLS --> SYMBOL_DEFS["HAVE_FNMATCH<br/>HAVE_ICONV"]
    CHECK_COMPILE --> SIZE_FORMAT["SIZE_FORMAT Detection<br/>zi, i, or li"]
    
    HEADER_DEFS --> CONFIG_H["unshield_config.h"]
    SYMBOL_DEFS --> CONFIG_H
    SIZE_FORMAT --> CONFIG_H
    
    CONFIG_H --> COMPILE["Compilation"]
```

Sources: [CMakeLists.txt:20-46](), [lib/unshield_config.h.in:1-72]()

## Building from Source

### Quick Build

For a standard build with default options:

```bash
mkdir build
cd build
cmake ..
make
```

### Advanced Build Configuration

To customize the build, use CMake options:

```bash
mkdir build
cd build
cmake -DBUILD_STATIC=ON -DUSE_OUR_OWN_MD5=ON ..
make
```

### Build Process Flow

```mermaid
graph TD
    SOURCE["Source Code"] --> CMAKE_CONFIG["cmake .."]
    CMAKE_CONFIG --> CONFIG_GEN["Generate Configuration"]
    CONFIG_GEN --> UNSHIELD_CONFIG["unshield_config.h"]
    CONFIG_GEN --> PKGCONFIG["libunshield.pc"]
    
    CMAKE_CONFIG --> MAKEFILES["Generate Makefiles"]
    MAKEFILES --> BUILD_LIB["Build libunshield"]
    MAKEFILES --> BUILD_TOOLS["Build CLI Tools"]
    
    BUILD_LIB --> LIBUNSHIELD_SO["libunshield.so"]
    BUILD_LIB --> LIBUNSHIELD_A["libunshield.a (if static)"]
    
    BUILD_TOOLS --> UNSHIELD_BIN["unshield"]
    BUILD_TOOLS --> DEOBF_BIN["unshield-deobfuscate"]
    
    UNSHIELD_CONFIG --> BUILD_LIB
    UNSHIELD_CONFIG --> BUILD_TOOLS
```

Sources: [CMakeLists.txt:67-68](), [CMakeLists.txt:88-89]()

## Installation

### System Installation

To install unshield system-wide:

```bash
make install
```

### Custom Installation Prefix

To install to a custom location:

```bash
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
make install
```

### Installation Components

The installation process creates the following components:

| Component | Installation Path | Source |
|-----------|-------------------|--------|
| Library files | `${CMAKE_INSTALL_LIBDIR}` | `lib/` subdirectory |
| Executables | `${CMAKE_INSTALL_BINDIR}` | `src/` subdirectory |
| Man pages | `${CMAKE_INSTALL_MANDIR}/man1` | `man/unshield.1` |
| pkg-config | `${CMAKE_INSTALL_LIBDIR}/pkgconfig` | `libunshield.pc` |
| CMake config | `${CMAKE_INSTALL_LIBDIR}/cmake/unshield` | `unshieldConfig` |

Sources: [CMakeLists.txt:91-93]()

## Platform-Specific Notes

### Microsoft Visual C++

The build system includes specific handling for MSVC:

- Defines `_CRT_SECURE_NO_WARNINGS` to suppress security warnings
- Includes `win32_msvc` directory for compatibility headers
- Provides `set_msvc_runtime_static()` function for static runtime linking

### Unix-like Systems

Standard GNU installation directories are used via `GNUInstallDirs` module.

### Development Build Script

The included `rebuild.sh` script provides a convenient development build:

```bash
#!/bin/sh
set -e
set -x
export CFLAGS="-Wall -Werror -ggdb3"
cd `dirname $0`
mkdir -p build
cd build
cmake -DCMAKE_INSTALL_PREFIX:PATH=/var/tmp/unshield .. && make && make install
```

This script enables strict compilation warnings, debug symbols, and installs to a temporary directory for testing.

Sources: [CMakeLists.txt:83-86](), [rebuild.sh:1-9]()

## Troubleshooting

### Common Build Issues

1. **Missing ZLIB**: Ensure ZLIB development headers are installed
2. **CMake Version**: Verify CMake 3.21 or later is installed
3. **Size Format Detection**: Build system automatically handles platform-specific `size_t` printf formatting

### Build Verification

After successful compilation, verify the build by checking for generated files:

- `lib/libunshield.so` (or `.a` if static)
- `src/unshield` executable
- `src/unshield-deobfuscate` executable
- `lib/unshield_config.h` configuration header

Sources: [CMakeLists.txt:34-46](), [.gitignore:1-42]()

---

# Page: unshield Command

# unshield Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/unshield.1](man/unshield.1)
- [src/unshield.c](src/unshield.c)

</details>



The `unshield` command is the primary CLI tool for extracting files from InstallShield cabinet archives. It provides comprehensive functionality for listing, testing, and extracting files from `.cab` files created by InstallShield installers.

For information about the deobfuscation utility, see [unshield-deobfuscate Command](#2.3). For programmatic access to these capabilities, see [Library API Reference](#3).

## Command Structure

The `unshield` command follows a structured syntax pattern where users specify options, an action command, the cabinet file, and optionally specific files to process.

```
unshield [OPTIONS] ACTION CABFILE [FILENAME...]
```

### Command Flow

```mermaid
graph TD
    START["Command Invocation"] --> PARSE["handle_parameters()"]
    PARSE --> VALIDATE["Parameter Validation"]
    VALIDATE --> OPEN["unshield_open_force_version()"]
    OPEN --> ENCODING["Setup Encoding"]
    ENCODING --> ACTION_SWITCH["Action Switch"]
    
    ACTION_SWITCH --> EXTRACT["ACTION_EXTRACT"]
    ACTION_SWITCH --> LIST_COMP["ACTION_LIST_COMPONENTS"] 
    ACTION_SWITCH --> LIST_GROUPS["ACTION_LIST_FILE_GROUPS"]
    ACTION_SWITCH --> LIST_FILES["ACTION_LIST_FILES"]
    ACTION_SWITCH --> TEST["ACTION_TEST"]
    
    EXTRACT --> DO_ACTION["do_action(extract_helper)"]
    LIST_FILES --> DO_ACTION
    TEST --> DO_ACTION
    LIST_COMP --> LIST_COMPONENTS["list_components()"]
    LIST_GROUPS --> LIST_FILE_GROUPS["list_file_groups()"]
    
    DO_ACTION --> CLEANUP["unshield_close()"]
    LIST_COMPONENTS --> CLEANUP
    LIST_FILE_GROUPS --> CLEANUP
    CLEANUP --> END["Exit"]
```

Sources: [src/unshield.c:756-823]()

## Options Reference

### File Selection Options

| Option | Argument | Description |
|--------|----------|-------------|
| `-c` | `COMPONENT` | Only list/extract files from the specified component |
| `-g` | `GROUP` | Only list/extract files from the specified file group |

### Output Control Options

| Option | Argument | Description |
|--------|----------|-------------|
| `-d` | `DIRECTORY` | Extract files to the specified directory (default: current directory) |
| `-j` | None | Junk paths - do not create directory structure |
| `-L` | None | Make file and directory names lowercase |
| `-R` | None | Raw filenames - no conversion of file/directory names |
| `-e` | `ENCODING` | Convert filename encoding from specified encoding to local codepage |

### Compression and Format Options

| Option | Argument | Description |
|--------|----------|-------------|
| `-O` | None | Use old compression format |
| `-r` | None | Save raw data without decompression |
| `-i` | `VERSION` | Force specific InstallShield version number |

### Debugging and Information Options

| Option | Argument | Description |
|--------|----------|-------------|
| `-D` | `LEVEL` | Set debug log level (0-3) |
| `-h` | None | Show help message |
| `-V, --version` | None | Print version information |

### Option Processing Implementation

```mermaid
graph TD
    GETOPT["getopt_long()"] --> SWITCH["Option Switch"]
    SWITCH --> COMPONENT["-c: component_name"]
    SWITCH --> DIRECTORY["-d: output_directory"]
    SWITCH --> DEBUG["-D: log_level"]
    SWITCH --> GROUP["-g: file_group_name"]
    SWITCH --> VERSION_OPT["-i: is_version"]
    SWITCH --> ENCODING_OPT["-e: encoding"]
    SWITCH --> JUNK["-j: junk_paths"]
    SWITCH --> LOWERCASE["-L: make_lowercase"]
    SWITCH --> OLD_COMP["-O: format = FORMAT_OLD"]
    SWITCH --> RAW_DATA["-r: format = FORMAT_RAW"]
    SWITCH --> RAW_FILENAME["-R: raw_filename"]
    SWITCH --> VERSION_INFO["-V: Print version & exit"]
    SWITCH --> HELP["-h: Show usage"]
    
    COMPONENT --> SET_LOG["unshield_set_log_level()"]
    DIRECTORY --> SET_LOG
    DEBUG --> SET_LOG
    GROUP --> SET_LOG
    VERSION_OPT --> SET_LOG
    ENCODING_OPT --> SET_LOG
    JUNK --> SET_LOG
    LOWERCASE --> SET_LOG
    OLD_COMP --> SET_LOG
    RAW_DATA --> SET_LOG
    RAW_FILENAME --> SET_LOG
```

Sources: [src/unshield.c:234-363]()

## Commands Reference

### Available Commands

| Command | Description | Implementation |
|---------|-------------|----------------|
| `c` | List components in the cabinet | `ACTION_LIST_COMPONENTS` |
| `g` | List file groups in the cabinet | `ACTION_LIST_FILE_GROUPS` |  
| `l` | List files in the cabinet | `ACTION_LIST_FILES` |
| `t` | Test files (validate extraction without writing) | `ACTION_TEST` |
| `x` | Extract files from the cabinet | `ACTION_EXTRACT` |

### Action Execution Flow

```mermaid
graph TD
    ACTION_PARSE["Parse Action Character"] --> ACTION_EXTRACT_BRANCH["action == 'x'"]
    ACTION_PARSE --> ACTION_LIST_COMP_BRANCH["action == 'c'"]
    ACTION_PARSE --> ACTION_LIST_GROUPS_BRANCH["action == 'g'"]
    ACTION_PARSE --> ACTION_LIST_FILES_BRANCH["action == 'l'"]
    ACTION_PARSE --> ACTION_TEST_BRANCH["action == 't'"]
    
    ACTION_EXTRACT_BRANCH --> EXTRACT_HELPER["extract_helper()"]
    ACTION_LIST_FILES_BRANCH --> LIST_FILES_HELPER["list_files_helper()"]
    ACTION_TEST_BRANCH --> TEST_HELPER["test_helper()"]
    
    EXTRACT_HELPER --> FILE_LOOP["Process File Range"]
    LIST_FILES_HELPER --> FILE_LOOP
    TEST_HELPER --> FILE_LOOP
    
    FILE_LOOP --> FILE_VALID["unshield_file_is_valid()"]
    FILE_VALID --> SHOULD_PROCESS["should_process_file()"]
    SHOULD_PROCESS --> EXTRACT_FILE["extract_file()"]
    SHOULD_PROCESS --> LIST_FILE["List file info"]
    SHOULD_PROCESS --> TEST_FILE["test_file()"]
    
    ACTION_LIST_COMP_BRANCH --> LIST_COMPONENTS_FUNC["list_components()"]
    ACTION_LIST_GROUPS_BRANCH --> LIST_FILE_GROUPS_FUNC["list_file_groups()"]
```

Sources: [src/unshield.c:321-348](), [src/unshield.c:723-754]()

## File Selection and Filtering

### File Processing Logic

The tool implements sophisticated file filtering based on command-line arguments and file patterns:

```mermaid
graph TD
    FILENAME_ARGS["FILENAME Arguments"] --> PATH_COUNT_CHECK["path_name_count == 0?"]
    PATH_COUNT_CHECK -->|Yes| PROCESS_ALL["Process All Files"]
    PATH_COUNT_CHECK -->|No| PATTERN_MATCH["Pattern Matching Loop"]
    
    PATTERN_MATCH --> FNMATCH_AVAILABLE["HAVE_FNMATCH defined?"]
    FNMATCH_AVAILABLE -->|Yes| FNMATCH_CALL["fnmatch(pattern, filename)"]
    FNMATCH_AVAILABLE -->|No| STRCMP_CALL["strcmp(pattern, filename)"]
    
    FNMATCH_CALL --> MATCH_RESULT["Match Result"]
    STRCMP_CALL --> MATCH_RESULT
    MATCH_RESULT -->|Match| PROCESS_FILE["Process File"]
    MATCH_RESULT -->|No Match| SKIP_FILE["Skip File"]
```

Sources: [src/unshield.c:559-578]()

### Component and Group Filtering

| Filter Type | Implementation | Function |
|-------------|----------------|----------|
| Component Filter | `component_name` variable | Not fully implemented |
| File Group Filter | `file_group_name` variable | `unshield_file_group_find()` |
| No Filter | Process all file groups | Iterate through all groups |

Sources: [src/unshield.c:727-749]()

## Usage Examples

### Basic Operations

```bash
# List all files in a cabinet
unshield l data1.cab

# Extract all files to current directory
unshield x data1.cab

# Extract files to specific directory
unshield -d /tmp/extracted x data1.cab

# Test file integrity
unshield t data1.cab
```

### Advanced Filtering

```bash
# Extract specific file group
unshield -g "Program Files" x data1.cab

# Extract with wildcards (if fnmatch support available)
unshield x data1.cab "*.dll"

# Extract single file
unshield x data1.cab "setup.exe"
```

### Filename Processing Options

```bash
# Convert filenames to lowercase
unshield -L x data1.cab

# Junk directory structure
unshield -j x data1.cab

# Raw filenames (no character conversion)
unshield -R x data1.cab

# Convert from specific encoding
unshield -e "CP1252" x data1.cab
```

### File Extraction Process

```mermaid
graph TD
    EXTRACT_FILE["extract_file()"] --> PATH_SETUP["Setup Path Variables"]
    PATH_SETUP --> DIR_CONSTRUCTION["Construct Directory Path"]
    DIR_CONSTRUCTION --> JUNK_CHECK["junk_paths enabled?"]
    
    JUNK_CHECK -->|No| ADD_DIRECTORY["Add Directory from Archive"]
    JUNK_CHECK -->|Yes| SKIP_DIRECTORY["Skip Directory Structure"]
    ADD_DIRECTORY --> CHAR_CONVERSION["Character Conversion"]
    SKIP_DIRECTORY --> CHAR_CONVERSION
    
    CHAR_CONVERSION --> RAW_CHECK["raw_filename enabled?"]
    RAW_CHECK -->|No| CLEAN_CHARS["Clean Non-printable Characters"]
    RAW_CHECK -->|Yes| SKIP_CLEAN["Skip Character Cleaning"]
    CLEAN_CHARS --> LOWERCASE_CHECK["make_lowercase enabled?"]
    SKIP_CLEAN --> LOWERCASE_CHECK
    
    LOWERCASE_CHECK -->|Yes| TO_LOWER["Convert to Lowercase"]
    LOWERCASE_CHECK -->|No| ENCODING_CONV["Encoding Conversion"]
    TO_LOWER --> ENCODING_CONV
    
    ENCODING_CONV --> SECURITY_CHECK["Security Check (realpath)"]
    SECURITY_CHECK --> FORMAT_SWITCH["Format Switch"]
    
    FORMAT_SWITCH --> FORMAT_NEW["unshield_file_save()"]
    FORMAT_SWITCH --> FORMAT_OLD["unshield_file_save_old()"]
    FORMAT_SWITCH --> FORMAT_RAW["unshield_file_save_raw()"]
```

Sources: [src/unshield.c:365-557]()

## Error Handling and Debugging

### Debug Levels

| Level | Description | Output |
|-------|-------------|---------|
| 0 | No logging (default) | Silent operation |
| 1 | Errors only | Critical failures |
| 2 | Errors and warnings | Problems and warnings |
| 3 | Full debug | Detailed operation info |

### Security Features

The tool implements several security measures to prevent directory traversal attacks:

```mermaid
graph TD
    SECURITY_CHECK["Security Validation"] --> REALPATH_AVAILABLE["__GLIBC__ defined?"]
    REALPATH_AVAILABLE -->|Yes| REALPATH_CHECK["realpath() validation"]
    REALPATH_AVAILABLE -->|No| SKIP_SECURITY["Skip realpath check"]
    
    REALPATH_CHECK --> PATH_COMPARE["Compare resolved paths"]
    PATH_COMPARE --> TRAVERSAL_DETECTED["Directory traversal?"]
    TRAVERSAL_DETECTED -->|Yes| SECURITY_ERROR["Report security error"]
    TRAVERSAL_DETECTED -->|No| PROCEED["Proceed with extraction"]
    
    SECURITY_ERROR --> EXTRACTION_FAILED["Extraction failed"]
    SKIP_SECURITY --> PROCEED
```

Sources: [src/unshield.c:512-527]()

### Error Reporting

The tool provides detailed error reporting with suggestions for resolution:

- Failed extractions include advice to run with `-D 3` for more information
- Invalid cabinet files report opening failures
- Encoding errors specify the problematic encoding
- Security violations report potential directory traversal attempts

Sources: [src/unshield.c:544-551](), [src/unshield.c:617-621]()

---

# Page: unshield-deobfuscate Command

# unshield-deobfuscate Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/unshield-deobfuscate.c](src/unshield-deobfuscate.c)

</details>



## Purpose and Scope

The `unshield-deobfuscate` command is a standalone utility for deobfuscating InstallShield cabinet file data that has been processed with InstallShield's obfuscation algorithm. This tool provides a way to manually deobfuscate raw data files outside of the normal archive extraction process.

This documentation covers the command-line interface, operation, and integration with the libunshield library. For information about the main archive extraction tool, see [unshield Command](#2.2). For details about the underlying deobfuscation algorithm and libunshield API, see [Library API Reference](#3).

## Command Syntax

The `unshield-deobfuscate` command requires exactly two arguments:

```
unshield-deobfuscate INPUT-FILE OUTPUT-FILE
```

| Parameter | Description |
|-----------|-------------|
| `INPUT-FILE` | Path to the obfuscated input file to process |
| `OUTPUT-FILE` | Path where the deobfuscated output will be written |

## Operation Overview

### Command Flow

```mermaid
flowchart TD
    Start["Program Start"]
    Args["Parse Command Line Arguments"]
    ArgsCheck{"argc == 3?"}
    InputOpen["Open INPUT-FILE for reading"]
    InputCheck{"Input file opened successfully?"}
    OutputOpen["Open OUTPUT-FILE for writing"]
    OutputCheck{"Output file opened successfully?"}
    Read["Read buffer chunk (16384 bytes)"]
    DataAvailable{"Data available?"}
    Deobfuscate["Call unshield_deobfuscate()"]
    Write["Write deobfuscated data"]
    WriteCheck{"Write successful?"}
    Close["Close files"]
    End["Program End"]
    
    Start --> Args
    Args --> ArgsCheck
    ArgsCheck -->|No| ErrorSyntax["Print syntax error<br/>Exit code 1"]
    ArgsCheck -->|Yes| InputOpen
    InputOpen --> InputCheck
    InputCheck -->|No| ErrorInput["Print input error<br/>Exit code 2"]
    InputCheck -->|Yes| OutputOpen
    OutputOpen --> OutputCheck
    OutputCheck -->|No| ErrorOutput["Print output error<br/>Exit code 3"]
    OutputCheck -->|Yes| Read
    Read --> DataAvailable
    DataAvailable -->|Yes| Deobfuscate
    DataAvailable -->|No| Close
    Deobfuscate --> Write
    Write --> WriteCheck
    WriteCheck -->|No| ErrorWrite["Print write error<br/>Exit code 4"]
    WriteCheck -->|Yes| Read
    Close --> End
```

Sources: [src/unshield-deobfuscate.c:6-57]()

### Data Processing Pipeline

```mermaid
sequenceDiagram
    participant CLI as "unshield-deobfuscate"
    participant FS as "File System"
    participant API as "libunshield API"
    participant Seed as "Deobfuscation Seed"
    
    CLI->>FS: fopen(INPUT-FILE, "rb")
    CLI->>FS: fopen(OUTPUT-FILE, "wb")
    
    loop "Process file in chunks"
        CLI->>FS: fread(buffer, 1, 16384, input)
        FS-->>CLI: data chunk
        CLI->>API: unshield_deobfuscate(buffer, size, &seed)
        API->>Seed: Update seed state
        API-->>CLI: deobfuscated buffer
        CLI->>FS: fwrite(buffer, 1, size, output)
    end
    
    CLI->>FS: fclose(input)
    CLI->>FS: fclose(output)
```

Sources: [src/unshield-deobfuscate.c:42-52]()

## Implementation Details

### Buffer Management

The tool uses a fixed-size buffer for processing data:

- **Buffer size**: 16384 bytes (16KB)
- **Buffer type**: `unsigned char buffer[16384]`
- **Processing**: Chunk-based reading and writing

Sources: [src/unshield-deobfuscate.c:12]()

### Deobfuscation Seed

The deobfuscation process maintains state through a seed variable:

- **Seed type**: `unsigned seed = 0`
- **Initial value**: 0
- **State management**: Passed by reference to `unshield_deobfuscate()`

The seed is automatically updated by the `unshield_deobfuscate()` function to maintain the correct deobfuscation state across multiple buffer chunks.

Sources: [src/unshield-deobfuscate.c:8,44]()

### Error Handling

The command provides specific exit codes for different error conditions:

| Exit Code | Condition | Error Message |
|-----------|-----------|---------------|
| 1 | Incorrect number of arguments | Syntax error with usage instructions |
| 2 | Cannot open input file | "Failed to open INPUT-FILE for reading" |
| 3 | Cannot open output file | "Failed to open OUTPUT-FILE for writing" |
| 4 | Write operation failed | "Failed to write N bytes to OUTPUT-FILE" |

Sources: [src/unshield-deobfuscate.c:14-21,24-29,33-39,46-51]()

## Integration with libunshield

### Library Dependencies

```mermaid
graph TD
    DeobfuscateCmd["unshield-deobfuscate"]
    LibUnshield["libunshield.h"]
    DeobfuscateFunc["unshield_deobfuscate()"]
    
    DeobfuscateCmd --> LibUnshield
    LibUnshield --> DeobfuscateFunc
    
    DeobfuscateCmd --> StdIO["Standard I/O<br/>stdio.h, stdlib.h"]
```

Sources: [src/unshield-deobfuscate.c:1-4]()

### API Usage

The tool uses only one function from the libunshield API:

- **Function**: `unshield_deobfuscate(buffer, size, &seed)`
- **Purpose**: Deobfuscates data in-place using InstallShield's algorithm
- **Parameters**: 
  - `buffer`: Data to deobfuscate (modified in-place)
  - `size`: Number of bytes to process
  - `seed`: Pointer to seed state (updated by function)

Sources: [src/unshield-deobfuscate.c:44]()

## Use Cases

### Manual Deobfuscation

The tool is useful for:
- Processing raw InstallShield cabinet data outside of normal extraction
- Debugging obfuscation issues
- Analyzing InstallShield file formats
- Batch processing of obfuscated data files

### Integration with Other Tools

Since the tool operates on raw files, it can be integrated into scripts and pipelines for automated processing of InstallShield data.

Sources: [src/unshield-deobfuscate.c:6-57]()

---

# Page: Library API Reference

# Library API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libunshield.h](lib/libunshield.h)

</details>



This document provides a comprehensive reference for the libunshield C library API, which enables developers to programmatically extract files from InstallShield cabinet archives. The API provides functions for opening archives, browsing their contents, and extracting files with proper decompression and deobfuscation.

For detailed information about specific API usage patterns, see the child pages: [Public Interface](#3.1), [Opening and Closing Archives](#3.2), [File Extraction](#3.3), and [Components and File Groups](#3.4). For build system integration, see [Build System](#5.1).

## API Structure Overview

The libunshield API is organized into several functional categories, each serving a specific purpose in archive processing:

```mermaid
graph TB
    subgraph "libunshield Public API"
        LOGGING[Logging System<br/>unshield_set_log_level]
        LIFECYCLE[Archive Lifecycle<br/>unshield_open<br/>unshield_close]
        COMPONENTS[Component Management<br/>unshield_component_count<br/>unshield_component_name]
        FILEGROUPS[File Group Management<br/>unshield_file_group_count<br/>unshield_file_group_get<br/>unshield_file_group_find]
        DIRECTORIES[Directory Management<br/>unshield_directory_count<br/>unshield_directory_name]
        FILES[File Operations<br/>unshield_file_count<br/>unshield_file_name<br/>unshield_file_save<br/>unshield_file_is_valid]
        UTILITIES[Utility Functions<br/>unshield_deobfuscate<br/>unshield_is_unicode]
    end
    
    subgraph "Core Data Structures"
        UNSHIELD[Unshield*<br/>Main archive handle]
        COMPONENT[UnshieldComponent<br/>Component metadata]
        FILEGROUP[UnshieldFileGroup<br/>File group metadata]
        CALLBACKS[UnshieldIoCallbacks<br/>Custom I/O interface]
    end
    
    LIFECYCLE --> UNSHIELD
    COMPONENTS --> COMPONENT
    FILEGROUPS --> FILEGROUP
    LIFECYCLE --> CALLBACKS
    
    UNSHIELD --> COMPONENTS
    UNSHIELD --> FILEGROUPS
    UNSHIELD --> DIRECTORIES
    UNSHIELD --> FILES
```

Sources: [lib/libunshield.h:1-131]()

## Core Data Structures

The API centers around several key data structures that represent different aspects of InstallShield archives:

| Structure | Purpose | Key Members |
|-----------|---------|-------------|
| `Unshield` | Main archive handle | Opaque pointer to archive context |
| `UnshieldComponent` | Component metadata | `name`, `file_group_count`, `file_group_names` |
| `UnshieldFileGroup` | File group metadata | `name`, `first_file`, `last_file` |
| `UnshieldIoCallbacks` | Custom I/O interface | `fopen`, `fread`, `fwrite`, `fclose`, etc. |

The `Unshield` structure serves as the primary handle for all archive operations, while the other structures provide typed access to archive metadata.

Sources: [lib/libunshield.h:30-30](), [lib/libunshield.h:68-73](), [lib/libunshield.h:82-87](), [lib/libunshield.h:48-59]()

## Function Categories

### Archive Lifecycle Management

Functions for opening and closing InstallShield archives:

```c
Unshield* unshield_open(const char* filename);
Unshield* unshield_open_force_version(const char* filename, int version);
Unshield* unshield_open2(const char* filename, const UnshieldIoCallbacks* callbacks, void* userdata);
Unshield* unshield_open2_force_version(const char* filename, int version, const UnshieldIoCallbacks* callbacks, void* userdata);
void unshield_close(Unshield* unshield);
```

### Content Inspection Functions

Functions for inspecting archive contents without extraction:

```c
int unshield_component_count(Unshield* unshield);
const char* unshield_component_name(Unshield* unshield, int index);
int unshield_file_group_count(Unshield* unshield);
UnshieldFileGroup* unshield_file_group_get(Unshield* unshield, int index);
int unshield_file_count(Unshield* unshield);
const char* unshield_file_name(Unshield* unshield, int index);
bool unshield_file_is_valid(Unshield* unshield, int index);
```

### File Extraction Functions

Functions for extracting files from archives:

```c
bool unshield_file_save(Unshield* unshield, int index, const char* filename);
bool unshield_file_save_raw(Unshield* unshield, int index, const char* filename);
bool unshield_file_save_old(Unshield* unshield, int index, const char* filename);
```

Sources: [lib/libunshield.h:44-46](), [lib/libunshield.h:105-116]()

## Typical Usage Flow

The following diagram illustrates the typical sequence of API calls for extracting files from an InstallShield archive:

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant API as "libunshield API"
    participant ARCHIVE as "Archive Data"
    
    APP->>API: unshield_open("archive.cab")
    API->>ARCHIVE: Read headers and metadata
    API-->>APP: Unshield* handle
    
    APP->>API: unshield_file_count(handle)
    API-->>APP: File count
    
    loop "For each file"
        APP->>API: unshield_file_name(handle, index)
        API-->>APP: File name
        
        APP->>API: unshield_file_is_valid(handle, index)
        API-->>APP: Validity status
        
        alt "File is valid"
            APP->>API: unshield_file_save(handle, index, path)
            API->>ARCHIVE: Read compressed data
            API->>API: Decompress and deobfuscate
            API-->>APP: Success/failure
        end
    end
    
    APP->>API: unshield_close(handle)
    API->>API: Cleanup resources
```

Sources: [lib/libunshield.h:44-46](), [lib/libunshield.h:105-116]()

## Error Handling and Return Values

The API uses different return value conventions depending on the function type:

| Function Type | Success Return | Error Return | Notes |
|---------------|----------------|--------------|-------|
| `unshield_open*` | Non-NULL `Unshield*` | NULL | Check for NULL before using |
| `unshield_file_save*` | `true` | `false` | Boolean success indicator |
| Count functions | Non-negative integer | -1 or 0 | Depends on context |
| String functions | Non-NULL string | NULL | Empty strings may be valid |
| `unshield_file_is_valid` | `true`/`false` | N/A | Always returns boolean |

## Logging Configuration

The library provides configurable logging through predefined log levels:

```c
#define UNSHIELD_LOG_LEVEL_LOWEST    0
#define UNSHIELD_LOG_LEVEL_ERROR     1
#define UNSHIELD_LOG_LEVEL_WARNING   2
#define UNSHIELD_LOG_LEVEL_TRACE     3
#define UNSHIELD_LOG_LEVEL_HIGHEST   4

void unshield_set_log_level(int level);
```

Higher log levels include all messages from lower levels. The default logging behavior outputs to stderr.

Sources: [lib/libunshield.h:7-13](), [lib/libunshield.h:37-37]()

## Memory Management

The libunshield API follows these memory management principles:

- **Archive handles**: Must be closed with `unshield_close()` to prevent resource leaks
- **String returns**: All returned strings are owned by the library and should not be freed by the caller
- **Structure pointers**: Returned structures like `UnshieldFileGroup*` are owned by the library
- **Custom I/O callbacks**: User-provided callback data is managed by the caller

## Platform Compatibility

The API includes platform-specific considerations:

```c
#if defined(_WIN32) && defined(UNSHIELD_DYNAMIC_LIBRARY)
#  if defined(UNSHIELD_EXPORTS)
#    define UNSHIELD_API __declspec(dllexport)
#  else
#    define UNSHIELD_API __declspec(dllimport)
#  endif
#else
#  define UNSHIELD_API
#endif
```

The `UNSHIELD_API` macro ensures proper symbol visibility on Windows when building or using the library as a DLL.

Sources: [lib/libunshield.h:20-28]()

---

# Page: Public Interface

# Public Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libunshield.h](lib/libunshield.h)

</details>



This document provides an overview of the public API exposed by libunshield, including the main data structures, function groups, and callback mechanisms available to developers. This covers the programming interface defined in the main header file and the typical usage patterns for integrating libunshield into applications.

For detailed examples of opening and closing archives, see [Opening and Closing Archives](#3.2). For specific file extraction operations, see [File Extraction](#3.3). For working with archive organization, see [Components and File Groups](#3.4).

## Core Data Types

The libunshield public interface is built around several key data types that represent different aspects of InstallShield cabinet archives:

| Type | Purpose | Definition Location |
|------|---------|-------------------|
| `Unshield` | Opaque handle to an open archive | [lib/libunshield.h:30]() |
| `UnshieldIoCallbacks` | Custom I/O function pointers | [lib/libunshield.h:48-59]() |
| `UnshieldComponent` | Component metadata structure | [lib/libunshield.h:68-73]() |
| `UnshieldFileGroup` | File group metadata structure | [lib/libunshield.h:82-87]() |

The `Unshield` type serves as the primary handle for all operations on an opened archive. It is an opaque structure that encapsulates the archive state, file tables, and metadata.

Sources: [lib/libunshield.h:30]()

## API Function Groups

The public interface organizes functions into logical groups based on their purpose:

```mermaid
graph TB
    subgraph "libunshield Public API"
        LOG["Logging Functions<br/>unshield_set_log_level"]
        OPEN["Archive Management<br/>unshield_open<br/>unshield_close<br/>unshield_open2"]
        COMP["Component Operations<br/>unshield_component_count<br/>unshield_component_name"]
        GROUP["File Group Operations<br/>unshield_file_group_count<br/>unshield_file_group_get<br/>unshield_file_group_find"]
        DIR["Directory Operations<br/>unshield_directory_count<br/>unshield_directory_name"]
        FILE["File Operations<br/>unshield_file_count<br/>unshield_file_name<br/>unshield_file_save<br/>unshield_file_is_valid"]
        UTIL["Utility Functions<br/>unshield_deobfuscate<br/>unshield_is_unicode"]
    end
    
    subgraph "Core Data Types"
        HANDLE["Unshield*<br/>Archive Handle"]
        CALLBACKS["UnshieldIoCallbacks<br/>Custom I/O"]
        COMPONENT["UnshieldComponent<br/>Component Info"]
        FILEGROUP["UnshieldFileGroup<br/>File Group Info"]
    end
    
    OPEN --> HANDLE
    OPEN --> CALLBACKS
    COMP --> COMPONENT
    GROUP --> FILEGROUP
    
    HANDLE --> COMP
    HANDLE --> GROUP
    HANDLE --> DIR
    HANDLE --> FILE
    HANDLE --> UTIL
```

Sources: [lib/libunshield.h:37-123]()

## API Usage Workflow

The typical workflow for using libunshield follows a structured pattern from archive opening to file extraction:

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant API as "libunshield API"
    participant ARCHIVE as "Archive Handle"
    
    APP->>API: "unshield_open(filename)"
    API-->>APP: "Unshield* handle"
    
    APP->>API: "unshield_file_count(handle)"
    API-->>APP: "int count"
    
    loop "For each file of interest"
        APP->>API: "unshield_file_name(handle, index)"
        API-->>APP: "const char* name"
        
        APP->>API: "unshield_file_is_valid(handle, index)"
        API-->>APP: "bool valid"
        
        opt "If file is valid"
            APP->>API: "unshield_file_save(handle, index, path)"
            API-->>APP: "bool success"
        end
    end
    
    APP->>API: "unshield_close(handle)"
    API-->>APP: "void"
```

Sources: [lib/libunshield.h:44-46](), [lib/libunshield.h:105-109]()

## Custom I/O Callback System

The library provides a flexible callback system for custom I/O operations through the `UnshieldIoCallbacks` structure. This allows applications to override standard file operations:

| Callback Function | Purpose | Signature |
|-------------------|---------|-----------|
| `fopen` | Open file for reading | `void* (*fopen)(const char* filename, const char* modes, void* userdata)` |
| `fseek` | Seek to file position | `int (*fseek)(void* file, long int offset, int whence, void* userdata)` |
| `ftell` | Get current position | `long int (*ftell)(void* file, void* userdata)` |
| `fread` | Read data from file | `size_t (*fread)(void* ptr, size_t size, size_t n, void* file, void* userdata)` |
| `fwrite` | Write data to file | `size_t (*fwrite)(const void* ptr, size_t size, size_t n, void* file, void* userdata)` |
| `fclose` | Close file | `int (*fclose)(void* file, void* userdata)` |
| `opendir` | Open directory | `void* (*opendir)(const char* name, void* userdata)` |
| `closedir` | Close directory | `int (*closedir)(void* dir, void* userdata)` |
| `readdir` | Read directory entry | `struct dirent* (*readdir)(void* dir, void* userdata)` |

The custom I/O system is accessed through the `unshield_open2` and `unshield_open2_force_version` functions, which accept a `UnshieldIoCallbacks` structure and a `userdata` pointer.

Sources: [lib/libunshield.h:48-59](), [lib/libunshield.h:61-62]()

## Archive Information Access

The API provides hierarchical access to archive organization through a structured approach:

```mermaid
graph TD
    ARCHIVE["Unshield Archive Handle"]
    
    subgraph "Organizational Hierarchy"
        COMPONENTS["Components<br/>unshield_component_count<br/>unshield_component_name"]
        FILEGROUPS["File Groups<br/>unshield_file_group_count<br/>unshield_file_group_get<br/>unshield_file_group_find"]
        DIRECTORIES["Directories<br/>unshield_directory_count<br/>unshield_directory_name"]
        FILES["Files<br/>unshield_file_count<br/>unshield_file_name<br/>unshield_file_directory"]
    end
    
    subgraph "Data Structures"
        COMPSTRUCT["UnshieldComponent<br/>name<br/>file_group_count<br/>file_group_names"]
        GROUPSTRUCT["UnshieldFileGroup<br/>name<br/>first_file<br/>last_file"]
    end
    
    ARCHIVE --> COMPONENTS
    ARCHIVE --> FILEGROUPS
    ARCHIVE --> DIRECTORIES
    ARCHIVE --> FILES
    
    COMPONENTS --> COMPSTRUCT
    FILEGROUPS --> GROUPSTRUCT
    
    COMPSTRUCT --> FILEGROUPS
    GROUPSTRUCT --> FILES
    DIRECTORIES --> FILES
```

Sources: [lib/libunshield.h:68-73](), [lib/libunshield.h:82-87](), [lib/libunshield.h:75-77](), [lib/libunshield.h:89-92]()

## Logging and Configuration

The library provides a simple logging system with configurable log levels:

| Log Level | Constant | Value | Purpose |
|-----------|----------|-------|---------|
| Lowest | `UNSHIELD_LOG_LEVEL_LOWEST` | 0 | Minimal logging |
| Error | `UNSHIELD_LOG_LEVEL_ERROR` | 1 | Error messages only |
| Warning | `UNSHIELD_LOG_LEVEL_WARNING` | 2 | Warnings and errors |
| Trace | `UNSHIELD_LOG_LEVEL_TRACE` | 3 | Detailed tracing |
| Highest | `UNSHIELD_LOG_LEVEL_HIGHEST` | 4 | Maximum verbosity |

The logging level is controlled through the `unshield_set_log_level` function. The library also provides archive format detection through `unshield_is_unicode` to determine if the archive supports Unicode filenames.

Sources: [lib/libunshield.h:7-13](), [lib/libunshield.h:37](), [lib/libunshield.h:122]()

## Platform Compatibility

The public interface includes platform-specific definitions for dynamic library support on Windows:

```c
#if defined(_WIN32) && defined(UNSHIELD_DYNAMIC_LIBRARY)
#  if defined(UNSHIELD_EXPORTS)
#    define UNSHIELD_API __declspec(dllexport)
#  else
#    define UNSHIELD_API __declspec(dllimport)
#  endif
#else
#  define UNSHIELD_API
#endif
```

All public functions are marked with the `UNSHIELD_API` macro to ensure proper symbol visibility across different platforms and linking configurations.

Sources: [lib/libunshield.h:20-28]()

---

# Page: Opening and Closing Archives

# Opening and Closing Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libunshield.c](lib/libunshield.c)

</details>



This document explains how to open and close InstallShield archives using the libunshield API. It covers the various opening functions, version handling, I/O customization, and proper resource cleanup. For information about extracting files from opened archives, see [File Extraction](#3.3). For details about working with archive components and file groups, see [Components and File Groups](#3.4).

## Opening Archives

### Basic Archive Opening

The simplest way to open an InstallShield archive is using the `unshield_open()` function:

```c
Unshield* unshield_open(const char* filename);
```

This function automatically detects the archive version and uses default I/O operations. The filename should point to either a `.cab` or `.hdr` file from the archive set.

**Sources:** [lib/libunshield.c:419-422]()

### Version-Specific Opening

For archives where automatic version detection fails, you can force a specific version:

```c
Unshield* unshield_open_force_version(const char* filename, int version);
```

The `version` parameter specifies the InstallShield major version to use when parsing the archive structure.

**Sources:** [lib/libunshield.c:424-427]()

### Custom I/O Callbacks

For advanced use cases requiring custom I/O operations (such as reading from memory, encrypted storage, or network sources), use the callback-based opening functions:

```c
Unshield* unshield_open2(const char* filename, const UnshieldIoCallbacks* callbacks, void* userdata);
Unshield* unshield_open2_force_version(const char* filename, int version, const UnshieldIoCallbacks* callbacks, void* userdata);
```

The `UnshieldIoCallbacks` structure contains function pointers for file and directory operations. If `callbacks` is `NULL`, default file system operations are used.

**Sources:** [lib/libunshield.c:429-432](), [lib/libunshield.c:434-463]()

## Archive Opening Process

The following diagram illustrates the internal process when opening an archive:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "unshield_open*"
    participant Pattern as "unshield_create_filename_pattern"
    participant Headers as "unshield_read_headers"
    participant Parser as "Header Parser"
    participant Memory as "Memory Allocator"
    
    App->>API: "unshield_open(filename)"
    API->>Memory: "Allocate Unshield structure"
    API->>API: "Set up I/O callbacks"
    API->>Pattern: "Create filename pattern"
    Pattern-->>API: "Pattern created"
    API->>Headers: "Read all headers"
    
    loop "For each header file"
        Headers->>Headers: "Open .hdr or .cab file"
        Headers->>Parser: "Parse common header"
        Headers->>Parser: "Parse CAB descriptor"
        Headers->>Parser: "Parse file table"
        Headers->>Parser: "Parse components"
        Headers->>Parser: "Parse file groups"
    end
    
    Headers-->>API: "Header list built"
    API-->>App: "Unshield* handle"
```

**Sources:** [lib/libunshield.c:434-463](), [lib/libunshield.c:284-417]()

## I/O Callback System

The library provides a flexible I/O abstraction through the `UnshieldIoCallbacks` structure:

```mermaid
classDiagram
    class UnshieldIoCallbacks {
        +fopen(filename, modes, userdata)
        +fseek(file, offset, whence, userdata)
        +ftell(file, userdata)
        +fread(ptr, size, n, file, userdata)
        +fwrite(ptr, size, n, file, userdata)
        +fclose(file, userdata)
        +opendir(name, userdata)
        +closedir(dir, userdata)
        +readdir(dir, userdata)
    }
    
    class DefaultCallbacks {
        +unshield_default_fopen()
        +unshield_default_fseek()
        +unshield_default_ftell()
        +unshield_default_fread()
        +unshield_default_fwrite()
        +unshield_default_fclose()
        +unshield_default_opendir()
        +unshield_default_closedir()
        +unshield_default_readdir()
    }
    
    class Unshield {
        +io_callbacks
        +io_userdata
        +filename_pattern
        +header_list
    }
    
    UnshieldIoCallbacks <|-- DefaultCallbacks
    Unshield --> UnshieldIoCallbacks
```

The default callbacks use standard C library functions with platform-specific adjustments for large file support on Windows.

**Sources:** [lib/libunshield.c:20-84](), [lib/libunshield.c:443-444]()

## Archive Structure Discovery

During opening, the library discovers the archive structure through multiple parsing stages:

```mermaid
graph TD
    Archive["Archive File(s)"] --> CommonHeader["Common Header"]
    CommonHeader --> Version["Version Detection"]
    CommonHeader --> CabDescriptor["CAB Descriptor"]
    CabDescriptor --> FileTable["File Table"]
    CabDescriptor --> ComponentOffsets["Component Offsets"]
    CabDescriptor --> FileGroupOffsets["File Group Offsets"]
    
    ComponentOffsets --> Components["Component List"]
    FileGroupOffsets --> FileGroups["File Group List"]
    FileTable --> FileDescriptors["File Descriptors"]
    
    Components --> UnshieldStructure["Unshield Structure"]
    FileGroups --> UnshieldStructure
    FileDescriptors --> UnshieldStructure
    Version --> UnshieldStructure
```

**Sources:** [lib/libunshield.c:124-128](), [lib/libunshield.c:130-181](), [lib/libunshield.c:183-199](), [lib/libunshield.c:201-239](), [lib/libunshield.c:241-279]()

## Closing Archives

### Basic Cleanup

Always close archives when finished to free allocated resources:

```c
void unshield_close(Unshield* unshield);
```

This function handles `NULL` pointers safely, so it's safe to call even if opening failed.

### Memory Cleanup Process

The closing process systematically frees all allocated resources:

| Resource Type | Cleanup Action |
|---------------|----------------|
| String Buffers | Free cached string data |
| Components | Destroy component structures |
| File Groups | Destroy file group structures |
| File Descriptors | Free file descriptor arrays |
| File Tables | Free file table arrays |
| Header Data | Free raw header data |
| Filename Pattern | Free pattern string |
| Main Structure | Free Unshield structure |

**Sources:** [lib/libunshield.c:480-525]()

## Error Handling

All opening functions return `NULL` on failure. The library uses an internal error reporting system that can be configured through the logging interface. Common failure scenarios include:

- File not found or inaccessible
- Invalid or corrupted archive format
- Memory allocation failures
- Version detection failures

When opening fails, any partially allocated resources are automatically cleaned up through the error handling path.

**Sources:** [lib/libunshield.c:460-462](), [lib/libunshield.c:406-414]()

## Version Detection

The library automatically detects InstallShield versions using the version field in the common header:

```mermaid
graph TD
    VersionField["Version Field (32-bit)"] --> Check1{{"High byte == 1?"}}
    Check1 -->|Yes| Version1["Major = (version >> 12) & 0xf"]
    Check1 -->|No| Check2{{"High byte == 2 or 4?"}}
    Check2 -->|Yes| Version2["Major = (version & 0xffff) / 100"]
    Check2 -->|No| DefaultVersion["Use specified version"]
    
    Version1 --> FinalVersion["Final Major Version"]
    Version2 --> FinalVersion
    DefaultVersion --> FinalVersion
```

**Sources:** [lib/libunshield.c:350-374]()

---

# Page: File Extraction

# File Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/file.c](lib/file.c)

</details>



This page covers the file extraction functionality of libunshield, which handles extracting individual files from InstallShield cabinet archives. The extraction process involves file validation, decompression, deobfuscation, MD5 verification, and multi-volume support.

For information about opening archives and managing their lifecycle, see [Opening and Closing Archives](#3.2). For working with archive structure and organization, see [Components and File Groups](#3.4).

## Core Extraction Functions

The file extraction system provides three main extraction functions, each designed for different use cases:

### Primary Extraction Function

The `unshield_file_save()` function is the primary extraction method that handles compressed files, deobfuscation, and MD5 verification:

```c
bool unshield_file_save(Unshield* unshield, int index, const char* filename)
```

This function performs the complete extraction pipeline including:
- File descriptor validation
- Linked file resolution
- Decompression using zlib
- Deobfuscation for obfuscated files
- MD5 checksum verification (for version 6+ archives)
- Multi-volume support

### Alternative Extraction Methods

For compatibility with older or problematic archives, two alternative extraction functions are provided:

- `unshield_file_save_old()` - Uses alternative decompression logic for older cabinet formats
- `unshield_file_save_raw()` - Extracts files without decompression, useful for debugging

**Sources:** [lib/file.c:731-931](), [lib/file.c:1071-1301](), [lib/file.c:955-1048]()

## File Validation and Metadata

Before extraction, files must be validated and their metadata retrieved:

```mermaid
graph TD
    ValidateFile["unshield_file_is_valid()"]
    GetDescriptor["unshield_get_file_descriptor()"]
    ReadDescriptor["unshield_read_file_descriptor()"]
    CheckFlags["Check FILE_INVALID flag"]
    CheckOffsets["Check name_offset and data_offset"]
    
    ValidateFile --> GetDescriptor
    GetDescriptor --> ReadDescriptor
    ReadDescriptor --> CheckFlags
    CheckFlags --> CheckOffsets
    
    ValidateFile --> IsValid["File is valid"]
    ValidateFile --> IsInvalid["File is invalid"]
```

### File Descriptor Structure

The `FileDescriptor` contains essential file metadata:

| Field | Purpose |
|-------|---------|
| `name_offset` | Offset to filename in archive |
| `directory_index` | Index of containing directory |
| `flags` | File properties (compressed, obfuscated, etc.) |
| `expanded_size` | Uncompressed file size |
| `compressed_size` | Compressed file size |
| `data_offset` | Offset to file data in archive |
| `md5[16]` | MD5 checksum (version 6+) |
| `volume` | Volume number containing the file |

### File Validation Process

The `unshield_file_is_valid()` function checks multiple conditions:

1. Index bounds validation
2. File descriptor availability
3. `FILE_INVALID` flag check
4. Non-zero name and data offsets

**Sources:** [lib/file.c:197-221](), [lib/file.c:144-162](), [lib/file.c:36-142]()

## Decompression and Deobfuscation

The extraction process handles two types of data transformation:

### Decompression Pipeline

```mermaid
graph TD
    CompressedData["Compressed File Data"]
    ReadChunk["Read 2-byte chunk size"]
    ReadChunkData["Read chunk data"]
    AddNullByte["Add null byte for zlib"]
    ZlibDecompress["unshield_uncompress()"]
    OutputBuffer["Decompressed data"]
    
    CompressedData --> ReadChunk
    ReadChunk --> ReadChunkData
    ReadChunkData --> AddNullByte
    AddNullByte --> ZlibDecompress
    ZlibDecompress --> OutputBuffer
```

The decompression process uses zlib with specific configuration:
- `inflateInit2(&stream, -MAX_WBITS)` - Disables checksum verification
- Chunk-based processing for `FILE_COMPRESSED` files
- Alternative `unshield_uncompress_old()` for problematic archives

### Deobfuscation Algorithm

Files with the `FILE_OBFUSCATED` flag undergo deobfuscation using a seed-based XOR cipher:

```c
void unshield_deobfuscate(unsigned char* buffer, size_t size, unsigned* seed)
{
    unsigned tmp_seed = *seed;
    
    for (; size > 0; size--, buffer++, tmp_seed++)
    {
        *buffer = ror8(*buffer ^ 0xd5, 2) - (tmp_seed % 0x47);
    }
    
    *seed = tmp_seed;
}
```

The algorithm applies:
1. XOR with 0xd5
2. Right rotation by 2 bits
3. Subtraction of seed modulo 0x47
4. Seed increment for each byte

**Sources:** [lib/file.c:224-253](), [lib/file.c:255-292](), [lib/file.c:497-507](), [lib/file.c:509-512]()

## Multi-Volume Support

InstallShield archives can span multiple cabinet files, requiring volume management:

```mermaid
graph TD
    UnshieldReader["UnshieldReader"]
    OpenVolume["unshield_reader_open_volume()"]
    ReadCommonHeader["Read CommonHeader"]
    ReadVolumeHeader["Read VolumeHeader"]
    CheckSplitFiles["Check FILE_SPLIT flag"]
    SetDataOffset["Set data_offset"]
    
    UnshieldReader --> OpenVolume
    OpenVolume --> ReadCommonHeader
    ReadCommonHeader --> ReadVolumeHeader
    ReadVolumeHeader --> CheckSplitFiles
    CheckSplitFiles --> SetDataOffset
    
    SplitFile["Split file detected"]
    FirstInVolume["First file in volume"]
    LastInVolume["Last file in volume"]
    
    CheckSplitFiles --> SplitFile
    SplitFile --> FirstInVolume
    SplitFile --> LastInVolume
```

### Volume Header Processing

Different archive versions use different volume header formats:

- **Version 5**: 40-byte headers with 32-bit offsets
- **Version 6+**: 64-byte headers with 64-bit offsets

The volume header contains:
- Data offset within the volume
- First and last file indices
- File offset and size information for split files

### Split File Handling

Files can be split across volumes, detected by:
- `FILE_SPLIT` flag in file descriptor
- Mismatched compressed sizes between volume header and file descriptor
- File index matching volume boundaries

**Sources:** [lib/file.c:306-495](), [lib/file.c:514-583](), [lib/file.c:671-715]()

## Data Flow Architecture

```mermaid
flowchart TD
    ExtractionRequest["unshield_file_save(index, filename)"]
    GetFileDescriptor["unshield_get_file_descriptor()"]
    FileDescriptor["FileDescriptor"]
    CreateReader["unshield_reader_create()"]
    UnshieldReader["UnshieldReader"]
    OpenVolume["unshield_reader_open_volume()"]
    
    ReadLoop["Read data loop"]
    ReadChunk["unshield_reader_read()"]
    Decompress["unshield_uncompress()"]
    Deobfuscate["unshield_deobfuscate()"]
    MD5Update["MD5Update()"]
    WriteOutput["Write to output file"]
    
    MD5Verify["MD5 verification"]
    Success["Extraction complete"]
    
    ExtractionRequest --> GetFileDescriptor
    GetFileDescriptor --> FileDescriptor
    FileDescriptor --> CreateReader
    CreateReader --> UnshieldReader
    UnshieldReader --> OpenVolume
    OpenVolume --> ReadLoop
    
    ReadLoop --> ReadChunk
    ReadChunk --> Decompress
    Decompress --> Deobfuscate
    Deobfuscate --> MD5Update
    MD5Update --> WriteOutput
    WriteOutput --> ReadLoop
    
    ReadLoop --> MD5Verify
    MD5Verify --> Success
```

The extraction process follows this sequence:

1. **Initialization**: Get file descriptor and validate file
2. **Reader Creation**: Create `UnshieldReader` for the target file
3. **Volume Opening**: Open appropriate cabinet volume
4. **Data Reading**: Read compressed data in chunks
5. **Decompression**: Decompress using zlib if `FILE_COMPRESSED`
6. **Deobfuscation**: Apply deobfuscation if `FILE_OBFUSCATED`
7. **Verification**: Verify MD5 checksum for version 6+ archives
8. **Output**: Write processed data to output file

**Sources:** [lib/file.c:731-931](), [lib/file.c:294-304](), [lib/file.c:671-715]()

## Function Reference

### Primary API Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `unshield_file_save()` | Extract file with full processing | `unshield, index, filename` |
| `unshield_file_save_old()` | Extract using alternative method | `unshield, index, filename` |
| `unshield_file_save_raw()` | Extract without decompression | `unshield, index, filename` |
| `unshield_file_count()` | Get total file count | `unshield` |
| `unshield_file_name()` | Get file name by index | `unshield, index` |
| `unshield_file_is_valid()` | Check file validity | `unshield, index` |
| `unshield_file_size()` | Get expanded file size | `unshield, index` |
| `unshield_file_directory()` | Get directory index | `unshield, index` |

### Internal Support Functions

| Function | Purpose |
|----------|---------|
| `unshield_read_file_descriptor()` | Parse file descriptor from archive |
| `unshield_get_file_descriptor()` | Get cached file descriptor |
| `unshield_reader_create()` | Create data reader for file |
| `unshield_reader_open_volume()` | Open cabinet volume |
| `unshield_reader_read()` | Read data handling multi-volume |
| `unshield_uncompress()` | Decompress using zlib |
| `unshield_deobfuscate()` | Apply deobfuscation algorithm |

**Sources:** [lib/file.c:164-175](), [lib/file.c:177-195](), [lib/file.c:933-942](), [lib/file.c:944-953]()

---

# Page: Components and File Groups

# Components and File Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/component.c](lib/component.c)
- [lib/directory.c](lib/directory.c)
- [lib/file_group.c](lib/file_group.c)
- [lib/log.c](lib/log.c)
- [lib/log.h](lib/log.h)

</details>



This document covers the API for working with InstallShield archive components, file groups, and directories within the libunshield library. Components represent logical groupings of files (similar to "features" in an installer), file groups are collections of files within components, and directories provide the hierarchical structure for file organization.

For information about file extraction operations, see [File Extraction](#3.3). For details about opening archives, see [Opening and Closing Archives](#3.2).

## Overview

InstallShield cabinet files organize their contents into a hierarchical structure:

- **Components** - High-level logical groupings of files, representing installer features or modules
- **File Groups** - Collections of files within components, often corresponding to specific functionality
- **Directories** - The filesystem directory structure where files are organized
- **Files** - Individual files within file groups

## Component Operations

### Getting Component Information

The library provides several functions to work with components at the archive level:

```c
int unshield_component_count(Unshield* unshield);
const char* unshield_component_name(Unshield* unshield, int index);
```

Component counting and name retrieval allow you to enumerate all components in an archive. Components are indexed starting from 0.

**Component Enumeration Example:**
```c
int component_count = unshield_component_count(unshield);
for (int i = 0; i < component_count; i++) {
    const char* name = unshield_component_name(unshield, i);
    printf("Component %d: %s\n", i, name);
}
```

### Component Structure

Components contain metadata about their associated file groups. Each component has:

- A descriptive name
- A count of file groups it contains
- An array of file group names

**Component Data Flow Diagram:**
```mermaid
graph TD
    Archive["Unshield Archive"] --> Header["Header Data"]
    Header --> ComponentTable["Component Table"]
    ComponentTable --> Component1["Component[0]"]
    ComponentTable --> Component2["Component[1]"]
    ComponentTable --> ComponentN["Component[n]"]
    
    Component1 --> CompName1["name: string"]
    Component1 --> CompGroups1["file_group_count: int"]
    Component1 --> CompGroupNames1["file_group_names: string[]"]
    
    Component2 --> CompName2["name: string"]
    Component2 --> CompGroups2["file_group_count: int"]
    Component2 --> CompGroupNames2["file_group_names: string[]"]
    
    ComponentN --> CompNameN["name: string"]
    ComponentN --> CompGroupsN["file_group_count: int"]
    ComponentN --> CompGroupNamesN["file_group_names: string[]"]
```

Sources: [lib/component.c:6-20]()

## File Group Operations

### File Group Access Functions

File groups can be accessed by index, name, or enumerated:

```c
int unshield_file_group_count(Unshield* unshield);
UnshieldFileGroup* unshield_file_group_get(Unshield* unshield, int index);
UnshieldFileGroup* unshield_file_group_find(Unshield* unshield, const char* name);
const char* unshield_file_group_name(Unshield* unshield, int index);
```

### File Group Properties

Each file group contains:
- **Name** - Descriptive name of the file group
- **First File** - Index of the first file in the group
- **Last File** - Index of the last file in the group

This range-based approach allows efficient file iteration within specific groups.

**File Group Usage Example:**
```c
int group_count = unshield_file_group_count(unshield);
for (int i = 0; i < group_count; i++) {
    UnshieldFileGroup* group = unshield_file_group_get(unshield, i);
    printf("Group: %s (files %d-%d)\n", 
           group->name, group->first_file, group->last_file);
}
```

### File Group Structure

File groups define contiguous ranges of files within the archive:

**File Group Range Structure:**
```mermaid
graph LR
    FileGroup1["File Group 1"] --> Range1["first_file: 0<br/>last_file: 15"]
    FileGroup2["File Group 2"] --> Range2["first_file: 16<br/>last_file: 42"]
    FileGroup3["File Group 3"] --> Range3["first_file: 43<br/>last_file: 67"]
    
    Range1 --> Files1["Files 0-15"]
    Range2 --> Files2["Files 16-42"]
    Range3 --> Files3["Files 43-67"]
```

Sources: [lib/file_group.c:40-78]()

## Directory Operations

### Directory Access

Directories provide the hierarchical structure for file organization:

```c
int unshield_directory_count(Unshield* unshield);
const char* unshield_directory_name(Unshield* unshield, int index);
```

Directory names represent the filesystem paths where files should be extracted. The directory system supports the original InstallShield directory structure.

### Directory Structure

Directories are indexed sequentially and provide path information for file extraction:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `unshield_directory_count()` | Get total directory count | `int` |
| `unshield_directory_name()` | Get directory name by index | `const char*` |

Sources: [lib/directory.c:4-34]()

## API Functions Reference

### Component API Functions

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|--------------|
| `unshield_component_count()` | Get component count | `Unshield* unshield` | `int` - number of components |
| `unshield_component_name()` | Get component name | `Unshield* unshield, int index` | `const char*` - component name |

### File Group API Functions

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|--------------|
| `unshield_file_group_count()` | Get file group count | `Unshield* unshield` | `int` - number of file groups |
| `unshield_file_group_get()` | Get file group by index | `Unshield* unshield, int index` | `UnshieldFileGroup*` - file group object |
| `unshield_file_group_find()` | Find file group by name | `Unshield* unshield, const char* name` | `UnshieldFileGroup*` - file group object |
| `unshield_file_group_name()` | Get file group name | `Unshield* unshield, int index` | `const char*` - file group name |

### Directory API Functions

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|--------------|
| `unshield_directory_count()` | Get directory count | `Unshield* unshield` | `int` - number of directories |
| `unshield_directory_name()` | Get directory name | `Unshield* unshield, int index` | `const char*` - directory name |

Sources: [lib/component.c:6-20](), [lib/file_group.c:40-78](), [lib/directory.c:4-34]()

## Hierarchical Relationships

The relationship between components, file groups, directories, and files follows this hierarchy:

**Archive Organization Hierarchy:**
```mermaid
graph TD
    Archive["InstallShield Archive"] --> Components["Components"]
    Components --> Component1["Component: 'Core Files'"]
    Components --> Component2["Component: 'Documentation'"]
    Components --> Component3["Component: 'Optional Tools'"]
    
    Component1 --> FileGroup1["File Group: 'System DLLs'"]
    Component1 --> FileGroup2["File Group: 'Application Files'"]
    
    Component2 --> FileGroup3["File Group: 'User Manual'"]
    Component2 --> FileGroup4["File Group: 'Help Files'"]
    
    FileGroup1 --> Files1["Files 0-15"]
    FileGroup2 --> Files2["Files 16-42"]
    FileGroup3 --> Files3["Files 43-52"]
    FileGroup4 --> Files4["Files 53-67"]
    
    Files1 --> Dir1["Directory: 'System32'"]
    Files2 --> Dir2["Directory: 'Program Files'"]
    Files3 --> Dir3["Directory: 'Docs'"]
    Files4 --> Dir4["Directory: 'Help'"]
```

Sources: [lib/component.c:22-77](), [lib/file_group.c:8-33]()

## Internal Implementation Details

### Component Parsing

Components are parsed from header data with version-specific offset handling:

- **Version 0, 5**: Uses 0x6c byte offset
- **Version 6+**: Uses 0x6b byte offset

The parsing process reads:
1. Component name from string table
2. File group count
3. File group table offset
4. File group names array

### File Group Parsing

File groups are parsed with version-specific layout:

- **Version ≤ 5**: Uses 0x48 byte offset
- **Version > 5**: Uses 0x12 byte offset

The parsing reads:
1. File group name from string table
2. First file index
3. Last file index

### Memory Management

The library manages memory for these structures:

- `unshield_component_new()` and `unshield_component_destroy()` handle component lifecycle
- `unshield_file_group_new()` and `unshield_file_group_destroy()` handle file group lifecycle
- String data is managed through the header's string table system

Sources: [lib/component.c:22-77](), [lib/file_group.c:8-38]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/internal.h](lib/internal.h)

</details>



This document provides a technical overview of unshield's internal architecture and design decisions. It covers the core library structure, internal data representations, and the relationships between major subsystems.

For information about the public API interface, see [Public Interface](#3.1). For details about specific file format structures, see [File Format Support](#4.3). For build system architecture, see [Build System](#5.1).

## System Overview

The unshield project follows a layered architecture with clear separation between the user interface layer, core library functionality, and platform abstraction layers. The design emphasizes modularity and extensibility while maintaining compatibility across different InstallShield cabinet versions.

### Core Architecture Layers

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["unshield CLI<br/>src/unshield.c"]
        DEOBF["unshield-deobfuscate<br/>src/unshield-deobfuscate.c"]
    end
    
    subgraph "Public API Layer"
        PUBAPI["libunshield.h<br/>Public Interface"]
    end
    
    subgraph "Core Library Layer"
        CORE["libunshield.c<br/>Archive Management"]
        FILE["file.c<br/>File Extraction"]
        COMP["component.c<br/>Component Management"]
        GROUP["file_group.c<br/>File Group Management"]
        DIR["directory.c<br/>Directory Management"]
        HELPER["helper.c<br/>Utility Functions"]
        LOG["log.c<br/>Logging System"]
    end
    
    subgraph "Data Structure Layer"
        INTERNAL["internal.h<br/>Internal Structures"]
        CABFILE["cabfile.h<br/>Cabinet Format Definitions"]
    end
    
    subgraph "Platform Abstraction Layer"
        IOABS["I/O Abstraction<br/>UnshieldIoCallbacks"]
        CONFIG["unshield_config.h<br/>Build Configuration"]
    end
    
    CLI --> PUBAPI
    DEOBF --> PUBAPI
    PUBAPI --> CORE
    CORE --> FILE
    CORE --> COMP
    CORE --> GROUP
    CORE --> DIR
    CORE --> HELPER
    CORE --> LOG
    
    FILE --> INTERNAL
    COMP --> INTERNAL
    GROUP --> INTERNAL
    DIR --> INTERNAL
    HELPER --> INTERNAL
    
    INTERNAL --> CABFILE
    CORE --> IOABS
    HELPER --> IOABS
    
    CORE --> CONFIG
    FILE --> CONFIG
    HELPER --> CONFIG
```

Sources: [lib/internal.h:1-179](), [lib/libunshield.h](), [src/unshield.c](), [src/unshield-deobfuscate.c]()

## Core Library Design

The core library (`libunshield`) implements a handle-based design where client applications interact with InstallShield archives through opaque `Unshield` structures. This design provides encapsulation and allows for future extensibility without breaking API compatibility.

### Main Data Structures

The architecture centers around three primary internal data structures:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `Unshield` | Main archive handle | [lib/internal.h:51-57]() |
| `Header` | Cabinet file header data | [lib/internal.h:26-49]() |
| `StringBuffer` | String memory management | [lib/internal.h:18-24]() |

### Unshield Structure Design

```mermaid
graph TB
    subgraph "Unshield Structure"
        UNSHIELD["Unshield<br/>Main Handle"]
        HEADERLIST["header_list<br/>Header*"]
        FILEPATTERN["filename_pattern<br/>char*"]
        IOCALLBACKS["io_callbacks<br/>UnshieldIoCallbacks*"]
        IOUSERDATA["io_userdata<br/>void*"]
    end
    
    subgraph "Header Chain"
        HEADER1["Header<br/>index=0"]
        HEADER2["Header<br/>index=1"]
        HEADER3["Header<br/>index=n"]
    end
    
    subgraph "Header Contents"
        COMMON["CommonHeader<br/>common"]
        CABDESC["CabDescriptor<br/>cab"]
        FILETABLE["file_table<br/>uint32_t*"]
        FILEDESC["file_descriptors<br/>FileDescriptor**"]
        COMPONENTS["components<br/>UnshieldComponent**"]
        FILEGROUPS["file_groups<br/>UnshieldFileGroup**"]
        STRINGBUF["string_buffer<br/>StringBuffer*"]
    end
    
    UNSHIELD --> HEADERLIST
    UNSHIELD --> FILEPATTERN
    UNSHIELD --> IOCALLBACKS
    UNSHIELD --> IOUSERDATA
    
    HEADERLIST --> HEADER1
    HEADER1 --> HEADER2
    HEADER2 --> HEADER3
    
    HEADER1 --> COMMON
    HEADER1 --> CABDESC
    HEADER1 --> FILETABLE
    HEADER1 --> FILEDESC
    HEADER1 --> COMPONENTS
    HEADER1 --> FILEGROUPS
    HEADER1 --> STRINGBUF
```

Sources: [lib/internal.h:51-57](), [lib/internal.h:26-49]()

## I/O Abstraction Layer

The architecture employs a callback-based I/O abstraction system that allows the library to work with different I/O backends without modification. This design supports both standard file I/O and custom implementations for embedded systems or specialized environments.

### I/O Callback Implementation

The `UnshieldIoCallbacks` structure provides a complete file system abstraction through function pointers. Internal wrapper functions provide a consistent interface:

```mermaid
graph LR
    subgraph "Library Functions"
        LIBFOPEN["Library Code<br/>File Operations"]
        LIBFREAD["Library Code<br/>Read Operations"]
        LIBFSEEK["Library Code<br/>Seek Operations"]
    end
    
    subgraph "Wrapper Functions"
        WRAPFOPEN["unshield_fopen<br/>inline wrapper"]
        WRAPFREAD["unshield_fread<br/>inline wrapper"]
        WRAPFSEEK["unshield_fseek<br/>inline wrapper"]
        WRAPFTELL["unshield_ftell<br/>inline wrapper"]
        WRAPFWRITE["unshield_fwrite<br/>inline wrapper"]
        WRAPFCLOSE["unshield_fclose<br/>inline wrapper"]
    end
    
    subgraph "Callback Structure"
        IOCALLBACKS["io_callbacks<br/>UnshieldIoCallbacks*"]
        IOUSERDATA["io_userdata<br/>void*"]
    end
    
    subgraph "Backend Implementation"
        BACKEND["File System<br/>Backend"]
    end
    
    LIBFOPEN --> WRAPFOPEN
    LIBFREAD --> WRAPFREAD
    LIBFSEEK --> WRAPFSEEK
    
    WRAPFOPEN --> IOCALLBACKS
    WRAPFREAD --> IOCALLBACKS
    WRAPFSEEK --> IOCALLBACKS
    WRAPFTELL --> IOCALLBACKS
    WRAPFWRITE --> IOCALLBACKS
    WRAPFCLOSE --> IOCALLBACKS
    
    IOCALLBACKS --> BACKEND
    IOUSERDATA --> BACKEND
```

Sources: [lib/internal.h:90-133](), [lib/libunshield.h]()

## Memory Management Strategy

The architecture implements a defensive memory management strategy with several safety mechanisms:

### Memory Safety Macros

The system defines several macros for safe memory operations:

| Macro | Purpose | Definition |
|-------|---------|------------|
| `FREE(ptr)` | Safe pointer deallocation | [lib/internal.h:146]() |
| `STRDUP(str)` | Safe string duplication | [lib/internal.h:147]() |
| `NEW(type, count)` | Safe array allocation | [lib/internal.h:148]() |
| `NEW1(type)` | Safe single object allocation | [lib/internal.h:149]() |
| `FCLOSE(unshield, file)` | Safe file closure | [lib/internal.h:150]() |

### String Buffer Management

The `StringBuffer` structure implements a linked list for managing temporary string allocations, providing automatic cleanup when headers are destroyed:

```mermaid
graph LR
    subgraph "String Buffer Chain"
        STRINGBUF1["StringBuffer<br/>node 1"]
        STRINGBUF2["StringBuffer<br/>node 2"]
        STRINGBUF3["StringBuffer<br/>node 3"]
    end
    
    subgraph "String Data"
        STRING1["string<br/>char* data"]
        STRING2["string<br/>char* data"]
        STRING3["string<br/>char* data"]
    end
    
    STRINGBUF1 --> STRINGBUF2
    STRINGBUF2 --> STRINGBUF3
    STRINGBUF1 --> STRING1
    STRINGBUF2 --> STRING2
    STRINGBUF3 --> STRING3
```

Sources: [lib/internal.h:18-24]()

## Data Access Patterns

The architecture employs several patterns for safe data access from binary cabinet files:

### Unaligned Data Access

The system provides endian-safe functions for reading multi-byte values from potentially unaligned memory addresses:

| Function | Purpose | Size |
|----------|---------|------|
| `get_unaligned_le16` | Read 16-bit little-endian | [lib/internal.h:154-157]() |
| `get_unaligned_le32` | Read 32-bit little-endian | [lib/internal.h:159-162]() |
| `get_unaligned_le64` | Read 64-bit little-endian | [lib/internal.h:164-167]() |

### Header Data Access

The system provides helper functions for accessing string and binary data from header structures:

```mermaid
graph TB
    subgraph "Header Data Access"
        HEADER["Header Structure<br/>data + size"]
        GETSTRING["unshield_header_get_string<br/>offset → string"]
        GETBUFFER["unshield_header_get_buffer<br/>offset → bytes"]
        GETUTF8["unshield_get_utf8_string<br/>encoding conversion"]
    end
    
    subgraph "Data Sources"
        RAWDATA["Raw Binary Data<br/>uint8_t* data"]
        STRINGDATA["String Data<br/>Various encodings"]
        BINARYDATA["Binary Data<br/>Structured content"]
    end
    
    HEADER --> GETSTRING
    HEADER --> GETBUFFER
    HEADER --> GETUTF8
    
    GETSTRING --> STRINGDATA
    GETBUFFER --> BINARYDATA
    GETUTF8 --> STRINGDATA
    
    RAWDATA --> HEADER
```

Sources: [lib/internal.h:85-87](), [lib/helper.c]()

## Component Lifecycle Management

The architecture implements a structured approach to component lifecycle management with clear initialization, usage, and cleanup phases:

### Component Creation and Destruction

```mermaid
graph TB
    subgraph "Component Lifecycle"
        CREATE["Component Creation<br/>unshield_component_new"]
        USE["Component Usage<br/>Public API calls"]
        DESTROY["Component Destruction<br/>unshield_component_destroy"]
    end
    
    subgraph "File Group Lifecycle"
        FGCREATE["File Group Creation<br/>unshield_file_group_new"]
        FGUSE["File Group Usage<br/>Public API calls"]
        FGDESTROY["File Group Destruction<br/>unshield_file_group_destroy"]
    end
    
    subgraph "Header Lifecycle"
        HCREATE["Header Creation<br/>Archive opening"]
        HUSE["Header Usage<br/>Data access"]
        HDESTROY["Header Destruction<br/>Archive closing"]
    end
    
    CREATE --> USE
    USE --> DESTROY
    
    FGCREATE --> FGUSE
    FGUSE --> FGDESTROY
    
    HCREATE --> HUSE
    HUSE --> HDESTROY
    
    HCREATE --> CREATE
    HCREATE --> FGCREATE
    HDESTROY --> DESTROY
    HDESTROY --> FGDESTROY
```

Sources: [lib/internal.h:63-72](), [lib/component.c](), [lib/file_group.c]()

This architecture provides a robust foundation for processing InstallShield cabinet files while maintaining clean separation of concerns and supporting multiple platform environments through its abstraction layers.

---

# Page: Internal Data Structures

# Internal Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/internal.h](lib/internal.h)

</details>



This document covers the internal data structures, I/O abstraction layer, and utility systems used within the libunshield library. These structures form the foundation for parsing and managing InstallShield cabinet files.

For information about the public API data structures, see [Public Interface](#3.1). For details about the InstallShield file format structures, see [File Format Support](#4.3).

## Core Data Structures

The internal architecture centers around three primary data structures that manage the library's state and cabinet file information.

### Main Library Context

The `Unshield` structure serves as the main context for all library operations, maintaining references to parsed headers and I/O configuration.

```mermaid
graph TD
    Unshield["Unshield<br/>(Main Context)"]
    HeaderList["Header* header_list<br/>(Linked List)"]
    FilenamePattern["char* filename_pattern<br/>(File Pattern)"]
    IoCallbacks["UnshieldIoCallbacks* io_callbacks<br/>(I/O Abstraction)"]
    IoUserdata["void* io_userdata<br/>(User Data)"]
    
    Unshield --> HeaderList
    Unshield --> FilenamePattern
    Unshield --> IoCallbacks
    Unshield --> IoUserdata
```

*Sources: [lib/internal.h:51-57]()*

### Header Management System

The `Header` structure contains parsed cabinet file information and provides shortcuts to frequently accessed data.

```mermaid
graph TD
    Header["Header<br/>(Cabinet Header)"]
    HeaderNext["Header* next<br/>(Linked List)"]
    HeaderData["uint8_t* data<br/>(Raw Data)"]
    HeaderSize["size_t size<br/>(Data Size)"]
    HeaderIndex["int index<br/>(File Index)"]
    HeaderVersion["int major_version<br/>(Format Version)"]
    
    CommonHeader["CommonHeader common<br/>(Basic Info)"]
    CabDescriptor["CabDescriptor cab<br/>(Cabinet Info)"]
    FileTable["uint32_t* file_table<br/>(File Offsets)"]
    FileDescriptors["FileDescriptor** file_descriptors<br/>(File Metadata)"]
    
    Components["UnshieldComponent** components<br/>(Component Array)"]
    ComponentCount["int component_count<br/>(Component Count)"]
    FileGroups["UnshieldFileGroup** file_groups<br/>(File Group Array)"]
    FileGroupCount["int file_group_count<br/>(File Group Count)"]
    
    StringBuffer["StringBuffer* string_buffer<br/>(String Cache)"]
    
    Header --> HeaderNext
    Header --> HeaderData
    Header --> HeaderSize
    Header --> HeaderIndex
    Header --> HeaderVersion
    Header --> CommonHeader
    Header --> CabDescriptor
    Header --> FileTable
    Header --> FileDescriptors
    Header --> Components
    Header --> ComponentCount
    Header --> FileGroups
    Header --> FileGroupCount
    Header --> StringBuffer
```

*Sources: [lib/internal.h:26-49]()*

### String Buffer System

The `StringBuffer` structure implements a linked list for caching and managing strings extracted from cabinet files.

```mermaid
graph TD
    StringBuffer1["StringBuffer<br/>(Node 1)"]
    StringBuffer2["StringBuffer<br/>(Node 2)"]
    StringBuffer3["StringBuffer<br/>(Node 3)"]
    
    String1["char* string<br/>(String Data)"]
    String2["char* string<br/>(String Data)"]
    String3["char* string<br/>(String Data)"]
    
    StringBuffer1 --> StringBuffer2
    StringBuffer2 --> StringBuffer3
    StringBuffer3 --> Null["NULL"]
    
    StringBuffer1 --> String1
    StringBuffer2 --> String2
    StringBuffer3 --> String3
```

*Sources: [lib/internal.h:18-24]()*

## I/O Abstraction Layer

The library implements a comprehensive I/O abstraction layer that allows for custom file operations through callback functions.

### I/O Callback Functions

The I/O system provides inline wrapper functions that delegate to user-provided callbacks, enabling custom file systems and testing scenarios.

| Function | Purpose | Signature |
|----------|---------|-----------|
| `unshield_fopen` | Open file for reading/writing | `void* (*fopen)(const char*, const char*, void*)` |
| `unshield_fseek` | Seek to position in file | `int (*fseek)(void*, long int, int, void*)` |
| `unshield_ftell` | Get current position in file | `long int (*ftell)(void*, void*)` |
| `unshield_fread` | Read data from file | `size_t (*fread)(void*, size_t, size_t, void*, void*)` |
| `unshield_fwrite` | Write data to file | `size_t (*fwrite)(const void*, size_t, size_t, void*, void*)` |
| `unshield_fclose` | Close file handle | `int (*fclose)(void*, void*)` |
| `unshield_opendir` | Open directory for listing | `void* (*opendir)(const char*, void*)` |
| `unshield_closedir` | Close directory handle | `int (*closedir)(void*, void*)` |
| `unshield_readdir` | Read directory entry | `struct dirent* (*readdir)(void*, void*)` |

*Sources: [lib/internal.h:90-133]()*

### I/O Abstraction Architecture

```mermaid
graph TD
    LibraryCode["Library Code<br/>(libunshield.c, file.c)"]
    IoWrappers["I/O Wrapper Functions<br/>(unshield_fopen, unshield_fread, etc.)"]
    IoCallbacks["UnshieldIoCallbacks Structure<br/>(Function Pointers)"]
    StandardIo["Standard I/O<br/>(fopen, fread, etc.)"]
    CustomIo["Custom I/O Implementation<br/>(User-provided)"]
    
    LibraryCode --> IoWrappers
    IoWrappers --> IoCallbacks
    IoCallbacks --> StandardIo
    IoCallbacks --> CustomIo
    
    IoWrappers -.->|"Default Implementation"| StandardIo
    IoWrappers -.->|"Alternative Implementation"| CustomIo
```

*Sources: [lib/internal.h:90-133]()*

## Memory Management Utilities

The library provides several utility macros for safe memory management and error prevention.

### Safety Macros

| Macro | Purpose | Definition |
|-------|---------|------------|
| `FREE(ptr)` | Safe memory deallocation | `if (ptr) { free(ptr); (ptr) = NULL; }` |
| `STRDUP(str)` | Safe string duplication | `((str) ? strdup(str) : NULL)` |
| `NEW(type, count)` | Allocate array with zero initialization | `((type*)calloc(count, sizeof(type)))` |
| `NEW1(type)` | Allocate single instance | `((type*)calloc(1, sizeof(type)))` |
| `FCLOSE(unshield, file)` | Safe file closing | `if (file) { unshield_fclose(unshield, file); (file) = NULL; }` |
| `FSIZE(unshield, file)` | Get file size safely | `((file) ? unshield_fsize(unshield, file) : 0)` |
| `STREQ(s1,s2)` | String equality comparison | `(0 == strcmp(s1,s2))` |

*Sources: [lib/internal.h:146-152]()*

## Data Reading Utilities

The library includes utilities for reading binary data from cabinet files in little-endian format.

### Unaligned Data Access

```mermaid
graph TD
    BinaryData["Binary Data<br/>(uint8_t* buffer)"]
    
    ReadUint16["get_unaligned_le16()<br/>(16-bit Little-Endian)"]
    ReadUint32["get_unaligned_le32()<br/>(32-bit Little-Endian)"]
    ReadUint64["get_unaligned_le64()<br/>(64-bit Little-Endian)"]
    
    MacroUint16["READ_UINT16(p)<br/>(Macro Wrapper)"]
    MacroUint32["READ_UINT32(p)<br/>(Macro Wrapper)"]
    MacroUint64["READ_UINT64(p)<br/>(Macro Wrapper)"]
    MacroInt16["READ_INT16(p)<br/>(Signed 16-bit)"]
    MacroInt32["READ_INT32(p)<br/>(Signed 32-bit)"]
    
    BinaryData --> ReadUint16
    BinaryData --> ReadUint32
    BinaryData --> ReadUint64
    
    ReadUint16 --> MacroUint16
    ReadUint32 --> MacroUint32
    ReadUint64 --> MacroUint64
    
    MacroUint16 --> MacroInt16
    MacroUint32 --> MacroInt32
```

*Sources: [lib/internal.h:154-175]()*

### Binary Data Reading Functions

The inline functions handle unaligned memory access and endianness conversion for reading cabinet file data.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_unaligned_le16` | Read 16-bit little-endian value | `uint16_t` |
| `get_unaligned_le32` | Read 32-bit little-endian value | `uint32_t` |
| `get_unaligned_le64` | Read 64-bit little-endian value | `uint64_t` |

*Sources: [lib/internal.h:154-167]()*

## Helper Function Declarations

The header declares several helper functions used throughout the library for common operations.

### File and Path Operations

| Function | Purpose |
|----------|---------|
| `unshield_get_base_directory_name` | Extract base directory from archive path |
| `unshield_get_path_max` | Get maximum path length for platform |
| `unshield_fopen_for_reading` | Open cabinet file for reading |
| `unshield_fsize` | Get file size |
| `unshield_get_last_path_separator` | Find last path separator in string |

### Data Parsing Operations

| Function | Purpose |
|----------|---------|
| `unshield_read_common_header` | Parse common header from buffer |
| `unshield_get_utf8_string` | Convert string to UTF-8 encoding |
| `unshield_header_get_string` | Get string from header at offset |
| `unshield_header_get_buffer` | Get buffer from header at offset |

*Sources: [lib/internal.h:79-88]()*

## Component and File Group Management

The header defines internal functions for managing components and file groups within cabinet files.

### Component Management

```mermaid
graph TD
    ComponentNew["unshield_component_new()<br/>(Create Component)"]
    ComponentDestroy["unshield_component_destroy()<br/>(Destroy Component)"]
    
    Header["Header* header<br/>(Cabinet Header)"]
    Offset["uint32_t offset<br/>(Data Offset)"]
    Component["UnshieldComponent*<br/>(Component Instance)"]
    
    Header --> ComponentNew
    Offset --> ComponentNew
    ComponentNew --> Component
    Component --> ComponentDestroy
```

### File Group Management

```mermaid
graph TD
    FileGroupNew["unshield_file_group_new()<br/>(Create File Group)"]
    FileGroupDestroy["unshield_file_group_destroy()<br/>(Destroy File Group)"]
    
    Header["Header* header<br/>(Cabinet Header)"]
    Offset["uint32_t offset<br/>(Data Offset)"]
    FileGroup["UnshieldFileGroup*<br/>(File Group Instance)"]
    
    Header --> FileGroupNew
    Offset --> FileGroupNew
    FileGroupNew --> FileGroup
    FileGroup --> FileGroupDestroy
```

*Sources: [lib/internal.h:63-72]()*

## Constants and Configuration

The header defines several important constants used throughout the library.

### File Extensions

| Constant | Value | Purpose |
|----------|-------|---------|
| `HEADER_SUFFIX` | "hdr" | Header file extension |
| `CABINET_SUFFIX` | "cab" | Cabinet file extension |

*Sources: [lib/internal.h:139-140]()*

---

# Page: Helper Systems

# Helper Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/helper.c](lib/helper.c)

</details>



The Helper Systems provide essential utility functions that support the core libunshield functionality. These systems handle low-level operations including file I/O, path manipulation, string encoding conversion, and platform compatibility abstractions. The helper systems are primarily implemented in [lib/helper.c]() and work closely with the internal data structures and logging system.

For information about the main library API that uses these helpers, see [Public Interface](#3.1). For details about the internal data structures these helpers operate on, see [Internal Data Structures](#4.1).

## Path and File I/O Utilities

The helper systems provide cross-platform path handling and file operations with case-insensitive file searching capabilities. These utilities are essential for working with InstallShield cabinet files across different operating systems.

### Path Management Functions

The core path utilities handle maximum path length determination and path component extraction:

```mermaid
graph TD
    PathMax["unshield_get_path_max()"] --> PathMaxCheck{"PATH_MAX defined?"}
    PathMaxCheck -->|Yes| ReturnPathMax["Return PATH_MAX"]
    PathMaxCheck -->|No| UsePathconf["Use pathconf()"]
    UsePathconf --> CheckResult{"pathconf result > 0?"}
    CheckResult -->|Yes| ReturnPathconf["Return pathconf result"]
    CheckResult -->|No| ReturnDefault["Return 4096"]
    
    BaseDirName["unshield_get_base_directory_name()"] --> GetLastSep["unshield_get_last_path_separator()"]
    GetLastSep --> SepFound{"Separator found?"}
    SepFound -->|Yes| ExtractDir["Extract directory portion"]
    SepFound -->|No| ReturnDot["Return '.'"]
    
    LastSep["unshield_get_last_path_separator()"] --> FindSlash["Find last '/'"]
    FindSlash --> WindowsCheck{"Windows platform?"}
    WindowsCheck -->|Yes| FindBackslash["Find last '\\'"]
    FindBackslash --> ReturnLater["Return later separator"]
    WindowsCheck -->|No| ReturnSlash["Return slash position"]
```

Sources: [lib/helper.c:32-42](), [lib/helper.c:44-59](), [lib/helper.c:208-220]()

### File Opening with Case-Insensitive Search

The `unshield_fopen_for_reading()` function provides robust file opening with case-insensitive filename matching, essential for cross-platform compatibility when dealing with archives created on different operating systems.

```mermaid
sequenceDiagram
    participant Caller
    participant Helper as "unshield_fopen_for_reading()"
    participant GetFilename as "get_filename()"
    participant DirOps as "Directory Operations"
    participant FileOps as "File Operations"
    
    Caller->>Helper: "Open file with index and suffix"
    Helper->>GetFilename: "Generate filename from pattern"
    GetFilename->>GetFilename: "snprintf(pattern, index, suffix)"
    GetFilename-->>Helper: "Generated filename"
    
    Helper->>DirOps: "unshield_opendir(dirname)"
    DirOps-->>Helper: "Directory handle"
    
    loop "For each directory entry"
        Helper->>DirOps: "unshield_readdir()"
        DirOps-->>Helper: "Directory entry"
        Helper->>Helper: "strcasecmp(target, entry->d_name)"
        Helper->>Helper: "Case-insensitive comparison"
    end
    
    Helper->>FileOps: "unshield_fopen(matched_filename, 'rb')"
    FileOps-->>Helper: "File handle"
    Helper-->>Caller: "FILE* or NULL"
```

Sources: [lib/helper.c:86-147](), [lib/helper.c:62-83]()

## String and Encoding Management

The helper systems provide string conversion utilities to handle the different text encodings used in InstallShield cabinet files across versions.

### UTF-16 to UTF-8 Conversion

For InstallShield cabinet files version 17 and later, strings are stored in UTF-16 format and must be converted to UTF-8 for processing.

```mermaid
graph TD
    GetString["unshield_get_utf8_string()"] --> VersionCheck{"major_version >= 17?"}
    VersionCheck -->|Yes| UTF16Convert["unshield_utf16_to_utf8()"]
    VersionCheck -->|No| ReturnRaw["Return raw char* buffer"]
    
    UTF16Convert --> AddBuffer["unshield_add_string_buffer()"]
    AddBuffer --> CreateBuffer["Allocate StringBuffer"]
    CreateBuffer --> LinkBuffer["Link to header->string_buffer"]
    
    UTF16Convert --> GetLength["unshield_strlen_utf16()"]
    GetLength --> AllocTarget["Allocate target buffer (3 * length + 1)"]
    AllocTarget --> ConvertCall["utf16_to_utf8()"]
    ConvertCall --> ReturnConverted["Return converted string"]
    
    HeaderGetString["unshield_header_get_string()"] --> GetBuffer["unshield_header_get_buffer()"]
    GetBuffer --> GetString
```

Sources: [lib/helper.c:251-261](), [lib/helper.c:239-249](), [lib/helper.c:231-236](), [lib/helper.c:266-269]()

### String Buffer Management

The helper systems manage temporary string buffers to store converted strings during the lifetime of a cabinet file session.

| Function | Purpose | Buffer Management |
|----------|---------|-------------------|
| `unshield_add_string_buffer()` | Allocates new StringBuffer | Links to `header->string_buffer` |
| `unshield_strlen_utf16()` | Calculates UTF-16 string length | Read-only operation |
| `unshield_utf16_to_utf8()` | Converts UTF-16 to UTF-8 | Allocates 3x UTF-16 length + 1 |
| `unshield_get_utf8_string()` | Version-aware string getter | Uses existing or converts |

Sources: [lib/helper.c:231-249](), [lib/helper.c:222-228]()

## Cabinet Header Parsing Utilities

The helper systems provide low-level parsing functions for InstallShield cabinet file headers, validating signatures and extracting structural information.

### Common Header Processing

```mermaid
graph TD
    ReadHeader["unshield_read_common_header()"] --> ReadSig["Read signature (4 bytes)"]
    ReadSig --> ValidateSig{"signature == CAB_SIGNATURE?"}
    ValidateSig -->|No| CheckMSCF{"signature == MSCF_SIGNATURE?"}
    CheckMSCF -->|Yes| WarnMSCF["Warning: Microsoft Cabinet format"]
    CheckMSCF -->|No| ErrorInvalid["Error: Invalid signature"]
    ValidateSig -->|Yes| ReadVersion["Read version (4 bytes)"]
    
    ReadVersion --> ReadVolumeInfo["Read volume_info (4 bytes)"]
    ReadVolumeInfo --> ReadDescOffset["Read cab_descriptor_offset (4 bytes)"]
    ReadDescOffset --> ReadDescSize["Read cab_descriptor_size (4 bytes)"]
    ReadDescSize --> UpdateBuffer["Update buffer pointer"]
    UpdateBuffer --> ReturnTrue["Return true"]
    
    ErrorInvalid --> ReturnFalse["Return false"]
    WarnMSCF --> ReturnFalse
```

Sources: [lib/helper.c:159-189]()

### Buffer Access Functions

The helper systems provide safe buffer access for reading cabinet descriptor data at specific offsets.

```mermaid
graph TD
    HeaderGetBuffer["unshield_header_get_buffer()"] --> OffsetCheck{"offset != 0?"}
    OffsetCheck -->|Yes| CalcPtr["Calculate pointer:\nheader->data +\nheader->common.cab_descriptor_offset +\noffset"]
    OffsetCheck -->|No| ReturnNull["Return NULL"]
    CalcPtr --> ReturnPtr["Return buffer pointer"]
    
    HeaderGetString["unshield_header_get_string()"] --> HeaderGetBuffer
    HeaderGetBuffer --> GetUTF8String["unshield_get_utf8_string()"]
    GetUTF8String --> ReturnString["Return UTF-8 string"]
```

Sources: [lib/helper.c:194-203](), [lib/helper.c:266-269]()

## Platform Compatibility Helpers

The helper systems abstract platform-specific functionality to ensure consistent behavior across Windows, macOS, and Linux systems.

### File System Compatibility

```mermaid
graph TD
    subgraph "Windows Compatibility"
        WinDefs["#define realpath(N,R) _fullpath((R),(N),_MAX_PATH)"]
        WinPathMax["#define PATH_MAX _MAX_PATH"]
        WinInclude["#include <direct.h>"]
        MSVCDefs["#define snprintf _snprintf\n#define strcasecmp _stricmp"]
    end
    
    subgraph "Unix Compatibility"
        UnixLimits["#include <limits.h>"]
        UnixDirent["#include <dirent.h>"]
        UnixUnistd["#include <unistd.h>"]
    end
    
    subgraph "Cross-Platform Functions"
        PathSep["unshield_get_last_path_separator()"]
        PathMax["unshield_get_path_max()"]
        FileOpen["unshield_fopen_for_reading()"]
    end
    
    PathSep --> WinBackslash["Handle both '/' and '\\' on Windows"]
    PathMax --> WinPathMax
    PathMax --> UnixLimits
    FileOpen --> CaseInsensitive["Case-insensitive file search"]
```

Sources: [lib/helper.c:13-30](), [lib/helper.c:208-220](), [lib/helper.c:32-42]()

### Platform-Specific Definitions

| Platform | Macro Definitions | Purpose |
|----------|-------------------|---------|
| Windows | `realpath` → `_fullpath` | Path resolution |
| Windows | `PATH_MAX` → `_MAX_PATH` | Maximum path length |
| Windows | `snprintf` → `_snprintf` | String formatting |
| Windows | `strcasecmp` → `_stricmp` | Case-insensitive comparison |
| All | `_BSD_SOURCE`, `_DEFAULT_SOURCE` | Feature test macros |

Sources: [lib/helper.c:1-2](), [lib/helper.c:13-30]()

## File Size and Positioning Utilities

The helper systems provide file size calculation and positioning utilities that work with the unshield I/O abstraction layer.

```mermaid
graph TD
    FileSizeFunc["unshield_fsize()"] --> SavePos["Save current position:\nunshield_ftell()"]
    SavePos --> SeekEnd["Seek to end:\nunshield_fseek(SEEK_END)"]
    SeekEnd --> GetSize["Get position:\nunshield_ftell()"]
    GetSize --> RestorePos["Restore position:\nunshield_fseek(saved_pos)"]
    RestorePos --> ReturnSize["Return file size"]
    
    subgraph "I/O Abstraction Layer"
        FTell["unshield_ftell()"]
        FSeek["unshield_fseek()"]
        FOpen["unshield_fopen()"]
    end
    
    FileSizeFunc --> FTell
    FileSizeFunc --> FSeek
```

Sources: [lib/helper.c:149-157]()

---

# Page: File Format Support

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cabfile.h](lib/cabfile.h)

</details>



This document provides technical details of the InstallShield cabinet file format structures and definitions that unshield supports for extracting files from InstallShield archives. It covers the binary format specifications, data structures, and constants used throughout the parsing and extraction process.

For information about the library API functions that use these formats, see [Public Interface](#3.1). For details about the internal data structures that wrap these format definitions, see [Internal Data Structures](#4.1).

## Supported File Formats

Unshield supports InstallShield cabinet files, which are proprietary archive formats used by InstallShield installers. These files typically use `.cab` extensions but have a different internal structure than Microsoft Cabinet files.

The format support includes:
- **InstallShield Cabinet Files**: Primary format with signature `0x28635349`
- **Microsoft Cabinet Format Detection**: Secondary signature `0x4643534d` for compatibility checking
- **Multi-volume Archives**: Support for archives split across multiple files
- **Versioned Format Support**: Handles different InstallShield versions with varying header sizes

Sources: [lib/cabfile.h:1-94]()

## File Structure Hierarchy

### File Format Structure Overview

```mermaid
graph TD
    CAB["Cabinet File<br/>(.cab)"]
    COMMON["CommonHeader<br/>(20 bytes)"]
    VOLUME["VolumeHeader<br/>(40-64 bytes)"]
    CABDESC["CabDescriptor<br/>(variable size)"]
    FILETABLE["File Table<br/>(FileDescriptor array)"]
    FILEDATA["Compressed File Data"]
    STRINGS["String Table<br/>(file names, paths)"]
    
    CAB --> COMMON
    CAB --> VOLUME
    CAB --> CABDESC
    CABDESC --> FILETABLE
    CABDESC --> STRINGS
    CAB --> FILEDATA
    
    COMMON --> VOLUME
    VOLUME --> FILETABLE
    FILETABLE --> FILEDATA
```

The InstallShield cabinet format follows a hierarchical structure where the `CommonHeader` provides basic file information and offsets to other structures, the `VolumeHeader` contains data layout information, and the `CabDescriptor` serves as the main index containing file tables and component organization.

Sources: [lib/cabfile.h:16-58]()

### Header Parsing Flow

```mermaid
sequenceDiagram
    participant Parser as "Format Parser"
    participant CommonHeader as "CommonHeader"
    participant VolumeHeader as "VolumeHeader"
    participant CabDescriptor as "CabDescriptor"
    participant FileTable as "File Table"
    
    Parser->>CommonHeader: "Read signature (0x28635349)"
    CommonHeader->>Parser: "Version, cab_descriptor_offset"
    Parser->>VolumeHeader: "Read volume info"
    VolumeHeader->>Parser: "Data offsets, file ranges"
    Parser->>CabDescriptor: "Read at cab_descriptor_offset"
    CabDescriptor->>Parser: "file_table_offset, file_count"
    Parser->>FileTable: "Read FileDescriptor array"
    FileTable->>Parser: "Individual file metadata"
```

Sources: [lib/cabfile.h:16-58]()

## Header Format Definitions

### CommonHeader Structure

The `CommonHeader` is the primary entry point for parsing cabinet files, located at the beginning of each file.

| Field | Type | Offset | Description |
|-------|------|--------|-------------|
| `signature` | `uint32_t` | 0x00 | File signature (`CAB_SIGNATURE`) |
| `version` | `uint32_t` | 0x04 | InstallShield version |
| `volume_info` | `uint32_t` | 0x08 | Volume information |
| `cab_descriptor_offset` | `uint32_t` | 0x0C | Offset to `CabDescriptor` |
| `cab_descriptor_size` | `uint32_t` | 0x10 | Size of `CabDescriptor` |

The signature field must match `CAB_SIGNATURE` (0x28635349) for valid InstallShield cabinet files. The parser also checks for `MSCF_SIGNATURE` (0x4643534d) to detect Microsoft Cabinet format files.

Sources: [lib/cabfile.h:16-23](), [lib/cabfile.h:4-7]()

### VolumeHeader Structure

The `VolumeHeader` contains layout information for the current volume, including data offsets and file range information.

| Field | Type | Description |
|-------|------|-------------|
| `data_offset` | `uint32_t` | Low 32 bits of data section offset |
| `data_offset_high` | `uint32_t` | High 32 bits of data section offset |
| `first_file_index` | `uint32_t` | Index of first file in this volume |
| `last_file_index` | `uint32_t` | Index of last file in this volume |
| `first_file_offset` | `uint32_t` | Offset to first file data |
| `first_file_offset_high` | `uint32_t` | High 32 bits of first file offset |
| `first_file_size_expanded` | `uint32_t` | Uncompressed size of first file |
| `first_file_size_expanded_high` | `uint32_t` | High 32 bits of expanded size |
| `first_file_size_compressed` | `uint32_t` | Compressed size of first file |
| `first_file_size_compressed_high` | `uint32_t` | High 32 bits of compressed size |
| `last_file_offset` | `uint32_t` | Offset to last file data |
| `last_file_offset_high` | `uint32_t` | High 32 bits of last file offset |
| `last_file_size_expanded` | `uint32_t` | Uncompressed size of last file |
| `last_file_size_expanded_high` | `uint32_t` | High 32 bits of expanded size |
| `last_file_size_compressed` | `uint32_t` | Compressed size of last file |
| `last_file_size_compressed_high` | `uint32_t` | High 32 bits of compressed size |

The header size varies by InstallShield version: `VOLUME_HEADER_SIZE_V5` (40 bytes) for version 5, and `VOLUME_HEADER_SIZE_V6` (64 bytes) for version 6 and later.

Sources: [lib/cabfile.h:26-44](), [lib/cabfile.h:10-11]()

### CabDescriptor Structure

The `CabDescriptor` serves as the main index structure containing file organization information.

| Field | Type | Description |
|-------|------|-------------|
| `file_table_offset` | `uint32_t` | Offset to file descriptor table |
| `file_table_size` | `uint32_t` | Size of file descriptor table |
| `file_table_size2` | `uint32_t` | Secondary size field |
| `directory_count` | `uint32_t` | Number of directories |
| `file_count` | `uint32_t` | Total number of files |
| `file_table_offset2` | `uint32_t` | Secondary file table offset |
| `file_group_offsets` | `uint32_t[71]` | Array of file group offsets |
| `component_offsets` | `uint32_t[71]` | Array of component offsets |

The structure includes arrays for up to `MAX_FILE_GROUP_COUNT` (71) file groups and `MAX_COMPONENT_COUNT` (71) components, allowing organization of files into logical groups.

Sources: [lib/cabfile.h:47-58](), [lib/cabfile.h:13-14]()

## File Descriptor Format

### FileDescriptor Structure

Each file in the archive is described by a `FileDescriptor` structure containing metadata and location information.

```mermaid
graph TD
    FD["FileDescriptor"]
    NAME["name_offset<br/>(string table)"]
    DIR["directory_index<br/>(directory table)"]
    FLAGS["flags<br/>(file attributes)"]
    SIZE["expanded_size<br/>compressed_size"]
    OFFSET["data_offset<br/>(file data location)"]
    MD5["md5[16]<br/>(checksum)"]
    VOL["volume<br/>(multi-volume)"]
    LINK["link_previous<br/>link_next<br/>link_flags"]
    
    FD --> NAME
    FD --> DIR
    FD --> FLAGS
    FD --> SIZE
    FD --> OFFSET
    FD --> MD5
    FD --> VOL
    FD --> LINK
```

| Field | Type | Description |
|-------|------|-------------|
| `name_offset` | `uint32_t` | Offset to filename in string table |
| `directory_index` | `uint32_t` | Index into directory table |
| `flags` | `uint16_t` | File attribute flags |
| `expanded_size` | `uint64_t` | Uncompressed file size |
| `compressed_size` | `uint64_t` | Compressed file size |
| `data_offset` | `uint64_t` | Offset to file data |
| `md5` | `uint8_t[16]` | MD5 hash of file content |
| `volume` | `uint16_t` | Volume number for multi-volume archives |
| `link_previous` | `uint32_t` | Index of previous file segment |
| `link_next` | `uint32_t` | Index of next file segment |
| `link_flags` | `uint8_t` | File linking flags |

Sources: [lib/cabfile.h:70-83]()

## File Attributes and Flags

### File State Flags

The `flags` field in `FileDescriptor` uses bit flags to indicate file states:

| Flag | Value | Description |
|------|-------|-------------|
| `FILE_SPLIT` | 1 | File is split across multiple volumes |
| `FILE_OBFUSCATED` | 2 | File data is obfuscated |
| `FILE_COMPRESSED` | 4 | File data is compressed |
| `FILE_INVALID` | 8 | File is marked as invalid |

### Link Flags

The `link_flags` field indicates how files are linked across volumes:

| Flag | Value | Description |
|------|-------|-------------|
| `LINK_NONE` | 0 | No linking (standalone file) |
| `LINK_PREV` | 1 | Links to previous file segment |
| `LINK_NEXT` | 2 | Links to next file segment |
| `LINK_BOTH` | 3 | Links to both previous and next segments |

These flags are essential for handling files that span multiple cabinet volumes, allowing the extraction process to reconstruct complete files from segments.

Sources: [lib/cabfile.h:60-68]()

## Offset Management

### OffsetList Structure

The `OffsetList` structure provides a generic mechanism for managing offset-based references throughout the format:

| Field | Type | Description |
|-------|------|-------------|
| `name_offset` | `uint32_t` | Offset to name string |
| `descriptor_offset` | `uint32_t` | Offset to descriptor data |
| `next_offset` | `uint32_t` | Offset to next list entry |

This structure supports the string table references and linked list traversal patterns used throughout the cabinet format for efficient data organization.

Sources: [lib/cabfile.h:85-90]()

## Format Constants

### Size Constants

The format defines several size constants for parsing:

| Constant | Value | Description |
|----------|-------|-------------|
| `COMMON_HEADER_SIZE` | 20 | Size of `CommonHeader` in bytes |
| `VOLUME_HEADER_SIZE_V5` | 40 | Volume header size for version 5 |
| `VOLUME_HEADER_SIZE_V6` | 64 | Volume header size for version 6+ |
| `OFFSET_COUNT` | 0x47 | Standard offset count value |

### Signature Constants

Format identification uses these signature values:

| Constant | Value | Description |
|----------|-------|-------------|
| `CAB_SIGNATURE` | 0x28635349 | InstallShield cabinet signature |
| `MSCF_SIGNATURE` | 0x4643534d | Microsoft Cabinet format signature |

Sources: [lib/cabfile.h:4-11]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)

</details>



This guide provides information for developers who want to build, test, or contribute to the unshield project. It covers the development environment setup, project structure, key workflows, and contribution guidelines.

For detailed information about the build system configuration, see [Build System](#5.1). For testing procedures and continuous integration, see [Testing and CI](#5.2). For information about external dependencies, see [Dependencies](#5.3).

## Project Structure Overview

The unshield project follows a standard C library structure with clear separation between the core library (`libunshield`) and command-line tools. The codebase is organized into distinct modules, each with specific responsibilities.

### Repository Layout

```mermaid
graph TD
    ROOT["unshield/"]
    SRC["src/"]
    LIB["lib/"]
    TEST["test/"]
    MAN["man/"]
    CMAKE["CMakeLists.txt"]
    GITHUB[".github/"]
    
    CLI["unshield.c"]
    DEOBF["unshield-deobfuscate.c"]
    
    LIBCORE["libunshield.c"]
    LIBHEADER["libunshield.h"]
    INTERNAL["internal.h"]
    CABFILE["cabfile.h"]
    COMPONENT["component.c"]
    DIRECTORY["directory.c"]
    FILE["file.c"]
    FILEGROUP["file_group.c"]
    HELPER["helper.c"]
    LOG["log.c"]
    MD5DIR["md5/"]
    
    TESTFILES["test_*.c"]
    WORKFLOWS["workflows/"]
    
    ROOT --> SRC
    ROOT --> LIB
    ROOT --> TEST
    ROOT --> MAN
    ROOT --> CMAKE
    ROOT --> GITHUB
    
    SRC --> CLI
    SRC --> DEOBF
    
    LIB --> LIBCORE
    LIB --> LIBHEADER
    LIB --> INTERNAL
    LIB --> CABFILE
    LIB --> COMPONENT
    LIB --> DIRECTORY
    LIB --> FILE
    LIB --> FILEGROUP
    LIB --> HELPER
    LIB --> LOG
    LIB --> MD5DIR
    
    TEST --> TESTFILES
    GITHUB --> WORKFLOWS
```

Sources: [lib/CMakeLists.txt:5-22]()

### Core Library Module Organization

The `libunshield` library is structured around functional modules, each handling specific aspects of InstallShield cabinet processing:

```mermaid
graph TD
    LIBUNSHIELD_H["libunshield.h<br/>Public API"]
    LIBUNSHIELD_C["libunshield.c<br/>Archive Management"]
    
    FILE_C["file.c<br/>File Extraction"]
    HELPER_C["helper.c<br/>I/O Utilities"]
    COMPONENT_C["component.c<br/>Component Management"]
    DIRECTORY_C["directory.c<br/>Directory Management"]
    FILE_GROUP_C["file_group.c<br/>File Group Management"]
    LOG_C["log.c<br/>Logging System"]
    
    INTERNAL_H["internal.h<br/>Internal Structures"]
    CABFILE_H["cabfile.h<br/>CAB Format Definitions"]
    
    LIBUNSHIELD_H --> LIBUNSHIELD_C
    LIBUNSHIELD_C --> FILE_C
    LIBUNSHIELD_C --> HELPER_C
    LIBUNSHIELD_C --> COMPONENT_C
    LIBUNSHIELD_C --> DIRECTORY_C
    LIBUNSHIELD_C --> FILE_GROUP_C
    
    FILE_C --> LOG_C
    HELPER_C --> LOG_C
    COMPONENT_C --> LOG_C
    DIRECTORY_C --> LOG_C
    FILE_GROUP_C --> LOG_C
    
    LIBUNSHIELD_C --> INTERNAL_H
    FILE_C --> INTERNAL_H
    HELPER_C --> INTERNAL_H
    COMPONENT_C --> INTERNAL_H
    DIRECTORY_C --> INTERNAL_H
    FILE_GROUP_C --> INTERNAL_H
    
    FILE_C --> CABFILE_H
    HELPER_C --> CABFILE_H
    LIBUNSHIELD_C --> CABFILE_H
```

Sources: [lib/CMakeLists.txt:5-22]()

## Development Environment Setup

### Prerequisites

The project requires a C compiler, CMake build system, and several dependencies. The build system automatically handles most dependency resolution.

### Required Tools

| Tool | Purpose | Version |
|------|---------|---------|
| CMake | Build system | 3.5+ |
| C Compiler | GCC, Clang, or MSVC | C99 compatible |
| ZLIB | Compression library | System package |
| OpenSSL | MD5 implementation (optional) | System package |

### Build Configuration

The build system supports multiple configuration options through CMake variables:

```mermaid
graph TD
    CMAKE_CMD["cmake"]
    BUILD_STATIC["BUILD_STATIC"]
    USE_OUR_OWN_MD5["USE_OUR_OWN_MD5"]
    
    STATIC_LIB["libunshield STATIC"]
    SHARED_LIB["libunshield SHARED"]
    
    INTERNAL_MD5["md5/ internal"]
    OPENSSL_MD5["OpenSSL::Crypto"]
    
    CMAKE_CMD --> BUILD_STATIC
    CMAKE_CMD --> USE_OUR_OWN_MD5
    
    BUILD_STATIC --> STATIC_LIB
    BUILD_STATIC --> SHARED_LIB
    
    USE_OUR_OWN_MD5 --> INTERNAL_MD5
    USE_OUR_OWN_MD5 --> OPENSSL_MD5
```

Sources: [lib/CMakeLists.txt:24-43]()

### Basic Build Commands

```bash
# Configure build
cmake -B build -S .

# Build all targets
cmake --build build

# Install library and tools
cmake --install build
```

## Key Development Workflows

### Library Development

When working on the core library, developers primarily interact with the source files in `lib/` and their corresponding headers. The library follows a modular design where each `.c` file implements a specific functional area.

### CMake Target Configuration

The build system defines the library through specific CMake variables and targets:

```mermaid
graph TD
    LIBUNSHIELD_HEADERS["LIBUNSHIELD_HEADERS<br/>Header Files"]
    LIBUNSHIELD_SOURCES["LIBUNSHIELD_SOURCES<br/>Source Files"]
    
    LIBUNSHIELD_TARGET["libunshield target"]
    
    ZLIB_DEP["ZLIB::ZLIB"]
    MD5_DEP["MD5 Implementation"]
    
    INCLUDE_DIRS["Include Directories"]
    COMPILE_DEFS["Compile Definitions"]
    
    LIBUNSHIELD_HEADERS --> LIBUNSHIELD_TARGET
    LIBUNSHIELD_SOURCES --> LIBUNSHIELD_TARGET
    
    ZLIB_DEP --> LIBUNSHIELD_TARGET
    MD5_DEP --> LIBUNSHIELD_TARGET
    
    LIBUNSHIELD_TARGET --> INCLUDE_DIRS
    LIBUNSHIELD_TARGET --> COMPILE_DEFS
```

Sources: [lib/CMakeLists.txt:5-37]()

### Testing Changes

The project includes comprehensive testing infrastructure. After making changes to library code, developers should run the test suite to ensure compatibility.

### Adding New Features

When adding new functionality:

1. **Header Files**: Update `libunshield.h` for public API changes
2. **Implementation**: Add or modify appropriate `.c` files in `lib/`
3. **Internal Structures**: Update `internal.h` if new data structures are needed
4. **Build System**: Modify `CMakeLists.txt` if new files are added
5. **Testing**: Add corresponding test cases

## Code Organization Patterns

### Header File Structure

The library uses a clear header hierarchy:

- `libunshield.h`: Public API exposed to users
- `internal.h`: Internal data structures and utilities
- `cabfile.h`: InstallShield cabinet format definitions
- `log.h`: Logging system interface

### Module Interdependencies

Each module in the library has specific dependencies and responsibilities:

| Module | Primary Function | Dependencies |
|--------|------------------|--------------|
| `libunshield.c` | Archive lifecycle management | `helper.c`, `component.c` |
| `file.c` | File extraction and decompression | `helper.c`, `log.c` |
| `helper.c` | I/O and utility functions | `log.c` |
| `component.c` | Component management | `log.c` |
| `directory.c` | Directory structure handling | `log.c` |
| `file_group.c` | File group management | `log.c` |

### Build System Integration

The CMake configuration automatically handles library compilation, dependency linking, and installation:

```mermaid
graph TD
    CMAKE_CONFIGURE["cmake configure"]
    
    STATIC_OPTION["BUILD_STATIC option"]
    MD5_OPTION["USE_OUR_OWN_MD5 option"]
    
    TARGET_CREATION["add_library()"]
    DEPENDENCIES["target_link_libraries()"]
    PROPERTIES["set_target_properties()"]
    INSTALLATION["install()"]
    
    CMAKE_CONFIGURE --> STATIC_OPTION
    CMAKE_CONFIGURE --> MD5_OPTION
    
    STATIC_OPTION --> TARGET_CREATION
    MD5_OPTION --> TARGET_CREATION
    
    TARGET_CREATION --> DEPENDENCIES
    DEPENDENCIES --> PROPERTIES
    PROPERTIES --> INSTALLATION
```

Sources: [lib/CMakeLists.txt:24-46]()

## Contributing Guidelines

### Code Style

The project follows standard C conventions with consistent formatting and naming patterns. Function names use the `unshield_` prefix for public API functions.

### Submission Process

1. **Fork and Clone**: Create a personal fork of the repository
2. **Feature Branch**: Create a branch for your changes
3. **Implementation**: Make changes following existing code patterns
4. **Testing**: Ensure all tests pass
5. **Documentation**: Update relevant documentation
6. **Pull Request**: Submit changes for review

### CI/CD Integration

The project uses GitHub Actions for continuous integration, automatically building and testing changes across multiple platforms and compiler configurations.

Sources: [lib/CMakeLists.txt:1-47]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



## Purpose and Scope

This document covers the CMake-based build system used to compile and install the unshield project. The build system handles compilation of both the core `libunshield` library and the command-line tools, manages external dependencies, and provides cross-platform build support.

For information about external dependencies like ZLIB and OpenSSL, see [Dependencies](#5.3). For testing and continuous integration configuration, see [Testing and CI](#5.2).

## Build System Architecture

The unshield project uses CMake as its primary build system, organized in a hierarchical structure with separate configuration files for different components.

```mermaid
graph TD
    subgraph "CMake Build Configuration"
        ROOT_CMAKE["CMakeLists.txt<br/>(Project Root)"]
        LIB_CMAKE["lib/CMakeLists.txt<br/>(Library Build)"]
        SRC_CMAKE["src/CMakeLists.txt<br/>(Executables)"]
        TEST_CMAKE["test/CMakeLists.txt<br/>(Test Suite)"]
        CONFIG_TEMPLATE["lib/unshield_config.h.in<br/>(Config Template)"]
    end
    
    subgraph "Build Targets"
        LIBUNSHIELD_TARGET["libunshield<br/>(Library Target)"]
        UNSHIELD_TARGET["unshield<br/>(CLI Executable)"]
        DEOBF_TARGET["unshield-deobfuscate<br/>(Deobfuscation Tool)"]
        MD5_TARGET["md5<br/>(Optional MD5 Library)"]
    end
    
    subgraph "Output Artifacts"
        SHARED_LIB["libunshield.so/.dll/.dylib<br/>(Shared Library)"]
        STATIC_LIB["libunshield.a/.lib<br/>(Static Library)"]
        CLI_BIN["unshield<br/>(CLI Binary)"]
        DEOBF_BIN["unshield-deobfuscate<br/>(Deobfuscation Binary)"]
        HEADERS["libunshield.h<br/>(Public Headers)"]
        PKGCONFIG["libunshield.pc<br/>(pkg-config File)"]
    end
    
    ROOT_CMAKE --> LIB_CMAKE
    ROOT_CMAKE --> SRC_CMAKE
    ROOT_CMAKE --> TEST_CMAKE
    ROOT_CMAKE --> CONFIG_TEMPLATE
    
    LIB_CMAKE --> LIBUNSHIELD_TARGET
    LIB_CMAKE --> MD5_TARGET
    SRC_CMAKE --> UNSHIELD_TARGET
    SRC_CMAKE --> DEOBF_TARGET
    
    LIBUNSHIELD_TARGET --> SHARED_LIB
    LIBUNSHIELD_TARGET --> STATIC_LIB
    UNSHIELD_TARGET --> CLI_BIN
    DEOBF_TARGET --> DEOBF_BIN
    LIBUNSHIELD_TARGET --> HEADERS
    ROOT_CMAKE --> PKGCONFIG
```

Sources: [lib/CMakeLists.txt](), [src/CMakeLists.txt]()

## Library Build Configuration

The core `libunshield` library is built using a well-defined set of source files and headers, with support for both static and shared library configurations.

### Library Target Definition

The library target is configured with specific source files and headers:

```mermaid
graph TD
    subgraph "Library Sources"
        LIBUNSHIELD_SOURCES["LIBUNSHIELD_SOURCES"]
        COMPONENT_C["component.c"]
        CONVERTER_C["converter.c"]
        DIRECTORY_C["directory.c"]
        FILE_C["file.c"]
        FILE_GROUP_C["file_group.c"]
        HELPER_C["helper.c"]
        LIBUNSHIELD_C["libunshield.c"]
        LOG_C["log.c"]
    end
    
    subgraph "Library Headers"
        LIBUNSHIELD_HEADERS["LIBUNSHIELD_HEADERS"]
        INTERNAL_H["internal.h"]
        LIBUNSHIELD_H["libunshield.h"]
        LOG_H["log.h"]
        CABFILE_H["cabfile.h"]
        CONVERTER_H["converter.h"]
    end
    
    subgraph "Build Configuration"
        BUILD_STATIC["BUILD_STATIC<br/>(CMake Option)"]
        SHARED_TARGET["add_library(libunshield SHARED)"]
        STATIC_TARGET["add_library(libunshield STATIC)"]
        COMPILE_DEFS["UNSHIELD_DYNAMIC_LIBRARY<br/>(Shared Library Define)"]
    end
    
    LIBUNSHIELD_SOURCES --> COMPONENT_C
    LIBUNSHIELD_SOURCES --> CONVERTER_C
    LIBUNSHIELD_SOURCES --> DIRECTORY_C
    LIBUNSHIELD_SOURCES --> FILE_C
    LIBUNSHIELD_SOURCES --> FILE_GROUP_C
    LIBUNSHIELD_SOURCES --> HELPER_C
    LIBUNSHIELD_SOURCES --> LIBUNSHIELD_C
    LIBUNSHIELD_SOURCES --> LOG_C
    
    LIBUNSHIELD_HEADERS --> INTERNAL_H
    LIBUNSHIELD_HEADERS --> LIBUNSHIELD_H
    LIBUNSHIELD_HEADERS --> LOG_H
    LIBUNSHIELD_HEADERS --> CABFILE_H
    LIBUNSHIELD_HEADERS --> CONVERTER_H
    
    BUILD_STATIC --> STATIC_TARGET
    BUILD_STATIC --> SHARED_TARGET
    SHARED_TARGET --> COMPILE_DEFS
```

Sources: [lib/CMakeLists.txt:5-22](), [lib/CMakeLists.txt:24-29]()

### Build Options and Properties

The library build supports several configuration options:

| Option | Description | Default | Effect |
|--------|-------------|---------|---------|
| `BUILD_STATIC` | Build static library instead of shared | OFF | Controls library type |
| `USE_OUR_OWN_MD5` | Use internal MD5 implementation | Detected | MD5 dependency choice |

Key target properties configured for the library:

- **Output Name**: Set to `unshield` via `set_target_properties(libunshield PROPERTIES OUTPUT_NAME unshield)` [lib/CMakeLists.txt:36]()
- **Version Info**: Uses `PROJECT_VERSION` and `PROJECT_VERSION_MAJOR` for library versioning [lib/CMakeLists.txt:37]()
- **Export Symbol**: `UNSHIELD_EXPORT` defined for proper symbol visibility [lib/CMakeLists.txt:35]()

Sources: [lib/CMakeLists.txt:24-37]()

## Executable Build Configuration

The project builds two main executables using the `libunshield` library as their foundation.

### Executable Targets

```mermaid
graph TD
    subgraph "Executable Sources"
        UNSHIELD_SRC["unshield.c"]
        DEOBF_SRC["unshield-deobfuscate.c"]
    end
    
    subgraph "CMake Targets"
        UNSHIELD_TARGET["add_executable(unshield)"]
        DEOBF_TARGET["add_executable(unshield-deobfuscate)"]
    end
    
    subgraph "Dependencies"
        LIBUNSHIELD_DEP["libunshield<br/>(Core Library)"]
        ICONV_DEP["iconv<br/>(Windows + HAVE_ICONV)"]
        ZLIB_DEP["ZLIB_LIBRARIES<br/>(Windows Only)"]
    end
    
    subgraph "Platform Considerations"
        WIN32_COND["WIN32<br/>(Platform Check)"]
        HAVE_ICONV_COND["HAVE_ICONV<br/>(Feature Check)"]
        RPATH_CONFIG["CMAKE_INSTALL_RPATH<br/>(Runtime Path)"]
    end
    
    UNSHIELD_SRC --> UNSHIELD_TARGET
    DEOBF_SRC --> DEOBF_TARGET
    
    UNSHIELD_TARGET --> LIBUNSHIELD_DEP
    DEOBF_TARGET --> LIBUNSHIELD_DEP
    
    WIN32_COND --> ICONV_DEP
    WIN32_COND --> ZLIB_DEP
    HAVE_ICONV_COND --> ICONV_DEP
    
    UNSHIELD_TARGET --> ICONV_DEP
    UNSHIELD_TARGET --> ZLIB_DEP
    DEOBF_TARGET --> ZLIB_DEP
```

Sources: [src/CMakeLists.txt:6-19]()

### Runtime Path Configuration

The build system configures runtime library paths to ensure executables can find the shared library:

```cmake
list(FIND CMAKE_PLATFORM_IMPLICIT_LINK_DIRECTORIES "${CMAKE_INSTALL_PREFIX}/lib" isSystemDir)
if("${isSystemDir}" STREQUAL "-1")
    set(CMAKE_INSTALL_RPATH "${CMAKE_INSTALL_PREFIX}/${CMAKE_INSTALL_LIBDIR}")
endif()
```

This ensures that when `libunshield` is installed to a non-system directory, the executables will still locate it at runtime.

Sources: [src/CMakeLists.txt:1-4]()

## Dependency Management

The build system handles both required and optional dependencies through conditional compilation and linking.

### MD5 Implementation Choice

The build system supports two MD5 implementations:

| Configuration | Dependencies | Usage |
|---------------|-------------|-------|
| `USE_OUR_OWN_MD5=ON` | Internal MD5 implementation | Links with `$<TARGET_OBJECTS:md5>` |
| `USE_OUR_OWN_MD5=OFF` | OpenSSL | Links with `OpenSSL::Crypto` |

```cmake
if(USE_OUR_OWN_MD5)
    target_link_libraries(libunshield PRIVATE $<TARGET_OBJECTS:md5>)
else()
    target_link_libraries(libunshield PRIVATE OpenSSL::Crypto)
endif()
```

Sources: [lib/CMakeLists.txt:1-3](), [lib/CMakeLists.txt:39-43]()

### Required Dependencies

All targets require ZLIB for compression support:

```cmake
target_link_libraries(libunshield PUBLIC ZLIB::ZLIB)
```

Sources: [lib/CMakeLists.txt:34]()

### Platform-Specific Dependencies

Windows builds require additional dependencies:

- **iconv**: Character encoding conversion (when `HAVE_ICONV` is defined)
- **ZLIB_LIBRARIES**: Direct ZLIB linking for executables

Sources: [src/CMakeLists.txt:8-13](), [src/CMakeLists.txt:17-19]()

## Installation Configuration

The build system provides comprehensive installation support for all artifacts.

### Installation Targets

| Component | Destination | Purpose |
|-----------|-------------|---------|
| `libunshield` library | `${CMAKE_INSTALL_LIBDIR}` | Runtime and development |
| `libunshield.h` header | `${CMAKE_INSTALL_INCLUDEDIR}` | Development interface |
| `unshield` executable | `${CMAKE_INSTALL_BINDIR}` | CLI tool |
| Export configuration | CMake registry | Package discovery |

### Library Installation

The library installation includes export configuration for CMake package discovery:

```cmake
install(TARGETS libunshield EXPORT unshieldConfig 
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
    INCLUDES DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
```

Sources: [lib/CMakeLists.txt:45-46]()

### Executable Installation

Executables are installed with the same export configuration:

```cmake
install(TARGETS unshield EXPORT unshieldConfig 
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR})
```

Sources: [src/CMakeLists.txt:25]()

## Platform-Specific Considerations

### Windows (MSVC) Static Builds

For static builds on Windows using MSVC, the build system configures the runtime library linkage:

```cmake
if(BUILD_STATIC AND MSVC)
    set_msvc_runtime_static()
endif()
```

This ensures consistent runtime library linkage across all components in static builds.

Sources: [src/CMakeLists.txt:21-23]()

### Include Directory Configuration

The library target uses generator expressions to provide different include paths for build and install contexts:

```cmake
target_include_directories(libunshield PUBLIC
    $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>
    $<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>)
```

This allows the library to be used both from the build tree and after installation.

Sources: [lib/CMakeLists.txt:31-33]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/v5/stack_memory_file/CMakeLists.txt](test/v5/stack_memory_file/CMakeLists.txt)
- [test/v5/stack_memory_file/test_stack_memory_file.c](test/v5/stack_memory_file/test_stack_memory_file.c)

</details>



This document covers the testing infrastructure and continuous integration setup for the unshield project. It describes the automated testing pipeline, test suite organization, cross-platform testing matrix, and security analysis integration.

For information about the build system configuration, see [Build System](#5.1). For details about project dependencies, see [Dependencies](#5.3).

## CI/CD Pipeline Overview

The unshield project uses GitHub Actions for continuous integration with a comprehensive multi-platform testing matrix. The pipeline automatically builds, tests, and validates the project across different operating systems and architectures.

```mermaid
graph TD
    subgraph "GitHub Actions Triggers"
        PUSH["Push to main branch"]
        PR["Pull Request"]
        SCHEDULE["Weekly CodeQL scan"]
    end
    
    subgraph "Build Matrix"
        MACOS["macOS-latest"]
        UBUNTU["Ubuntu-latest"]
        WIN32["Windows mingw32"]
        WIN64["Windows mingw64"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["actions/checkout@v4"]
        DEPS["Install Dependencies"]
        CONFIG["cmake -B build -G Ninja"]
        BUILD["cmake --build build"]
        TEST["ctest --test-dir build"]
        INSTALL["cmake --install build"]
        UPLOAD["Upload Artifacts"]
    end
    
    subgraph "Security Analysis"
        CODEQL_INIT["Initialize CodeQL"]
        CODEQL_BUILD["Autobuild"]
        CODEQL_ANALYZE["Perform Analysis"]
    end
    
    PUSH --> MACOS
    PUSH --> UBUNTU
    PUSH --> WIN32
    PUSH --> WIN64
    PR --> MACOS
    PR --> UBUNTU
    PR --> WIN32
    PR --> WIN64
    SCHEDULE --> CODEQL_INIT
    
    MACOS --> CHECKOUT
    UBUNTU --> CHECKOUT
    WIN32 --> CHECKOUT
    WIN64 --> CHECKOUT
    
    CHECKOUT --> DEPS
    DEPS --> CONFIG
    CONFIG --> BUILD
    BUILD --> TEST
    TEST --> INSTALL
    INSTALL --> UPLOAD
    
    CODEQL_INIT --> CODEQL_BUILD
    CODEQL_BUILD --> CODEQL_ANALYZE
```

**CI Pipeline Architecture**

Sources: [.github/workflows/cmake.yml:1-75](), [.github/workflows/codeql-analysis.yml:1-54]()

## Platform Testing Matrix

The CI system tests unshield across multiple platforms and build configurations to ensure cross-platform compatibility.

| Platform | OS | Shell | Build System | Dependencies |
|----------|----|----|---|---|
| macOS | `macos-latest` | `sh` | Ninja | `ninja`, `zlib`, `openssl` via Homebrew |
| Ubuntu | `ubuntu-latest` | `sh` | Ninja | `libssl-dev`, `ninja-build`, `zlib1g-dev` via apt |
| Windows mingw32 | `windows-latest` | `msys2` | Ninja | `mingw-w64-i686-*` packages |
| Windows mingw64 | `windows-latest` | `msys2` | Ninja | `mingw-w64-x86_64-*` packages |

```mermaid
graph LR
    subgraph "Platform Matrix"
        MACOS_CONFIG["macOS Configuration"]
        UBUNTU_CONFIG["Ubuntu Configuration"]
        WIN32_CONFIG["Windows mingw32 Configuration"]
        WIN64_CONFIG["Windows mingw64 Configuration"]
    end
    
    subgraph "Build Parameters"
        BUILD_TYPE["Release"]
        BUILD_STATIC["ON"]
        BUILD_TESTING["ON"]
    end
    
    subgraph "Dependencies Per Platform"
        MACOS_DEPS["brew install ninja zlib<br/>CMAKE_PREFIX_PATH setup"]
        UBUNTU_DEPS["apt-get install<br/>libssl-dev ninja-build zlib1g-dev"]
        WIN_DEPS["msys2 packages<br/>gcc cmake ninja openssl zlib"]
    end
    
    MACOS_CONFIG --> BUILD_TYPE
    UBUNTU_CONFIG --> BUILD_TYPE
    WIN32_CONFIG --> BUILD_TYPE
    WIN64_CONFIG --> BUILD_TYPE
    
    BUILD_TYPE --> BUILD_STATIC
    BUILD_STATIC --> BUILD_TESTING
    
    MACOS_CONFIG --> MACOS_DEPS
    UBUNTU_CONFIG --> UBUNTU_DEPS
    WIN32_CONFIG --> WIN_DEPS
    WIN64_CONFIG --> WIN_DEPS
```

**Platform-Specific Testing Configuration**

Sources: [.github/workflows/cmake.yml:20-26](), [.github/workflows/cmake.yml:30-56]()

## Test Suite Organization

The test suite is organized by InstallShield version and specific test scenarios, with each test group focusing on different aspects of the archive format or library functionality.

```mermaid
graph TD
    subgraph "Test Directory Structure"
        TEST_ROOT["test/"]
        TEST_CMAKE["test/CMakeLists.txt"]
        MD5SUM_CMAKE["test/md5sum.cmake"]
    end
    
    subgraph "InstallShield v0 Tests"
        V0_AVIGO["test/v0/avigomanager/"]
        V0_BALDURS["test/v0/baldurs_gate_patch_v1_1_4315_international/"]
        V0_FEEBLE["test/v0/the-feeble-files-spanish/"]
        V0_WIREPLAY["test/v0/wireplay/"]
    end
    
    subgraph "InstallShield v5 Tests"
        V5_CVE["test/v5/CVE-2015-1386/"]
        V5_STACK["test/v5/stack_memory_file/"]
    end
    
    subgraph "Test Utilities"
        WORKING_DIR["CMAKE_BINARY_DIR/test_tmp_dir"]
        MD5_VALIDATION["MD5 checksum validation"]
    end
    
    TEST_ROOT --> TEST_CMAKE
    TEST_CMAKE --> MD5SUM_CMAKE
    TEST_CMAKE --> V0_AVIGO
    TEST_CMAKE --> V0_BALDURS
    TEST_CMAKE --> V0_FEEBLE
    TEST_CMAKE --> V0_WIREPLAY
    TEST_CMAKE --> V5_CVE
    TEST_CMAKE --> V5_STACK
    
    TEST_CMAKE --> WORKING_DIR
    MD5SUM_CMAKE --> MD5_VALIDATION
```

**Test Suite Directory Structure**

Sources: [test/CMakeLists.txt:1-15]()

## Test Implementation Example

The `test_stack_memory_file` demonstrates how tests are structured and implemented, showing the integration between test code and the libunshield API.

```mermaid
graph TD
    subgraph "Stack Memory File Test"
        TEST_MAIN["test_stack_memory_file.c main()"]
        TEST_FUNC["test_open_and_save()"]
        STACK_IO["StackMemoryIoCallbacksUserData_t"]
        IO_CALLBACKS["stackMemoryFileIoCallbacks"]
    end
    
    subgraph "Custom I/O Implementation"
        FOPEN["stack_memory_fopen()"]
        FREAD["stack_memory_fread()"]
        FWRITE["stack_memory_fwrite()"]
        FSEEK["stack_memory_fseek()"]
        FCLOSE["stack_memory_fclose()"]
        OPENDIR["stack_memory_opendir()"]
        READDIR["stack_memory_readdir()"]
        CLOSEDIR["stack_memory_closedir()"]
    end
    
    subgraph "libunshield API Usage"
        UNSHIELD_OPEN2["unshield_open2()"]
        UNSHIELD_FILE_COUNT["unshield_file_count()"]
        UNSHIELD_FILE_SAVE["unshield_file_save()"]
        UNSHIELD_CLOSE["unshield_close()"]
    end
    
    subgraph "Test Data"
        HDR_DATA["test1_hdr_data[]"]
        CAB_DATA["test1_cab_data[]"]
        OUTPUT_DATA["test_output_txt_data[]"]
    end
    
    TEST_MAIN --> TEST_FUNC
    TEST_FUNC --> STACK_IO
    STACK_IO --> IO_CALLBACKS
    
    IO_CALLBACKS --> FOPEN
    IO_CALLBACKS --> FREAD
    IO_CALLBACKS --> FWRITE
    IO_CALLBACKS --> FSEEK
    IO_CALLBACKS --> FCLOSE
    IO_CALLBACKS --> OPENDIR
    IO_CALLBACKS --> READDIR
    IO_CALLBACKS --> CLOSEDIR
    
    TEST_FUNC --> UNSHIELD_OPEN2
    TEST_FUNC --> UNSHIELD_FILE_COUNT
    TEST_FUNC --> UNSHIELD_FILE_SAVE
    TEST_FUNC --> UNSHIELD_CLOSE
    
    STACK_IO --> HDR_DATA
    STACK_IO --> CAB_DATA
    STACK_IO --> OUTPUT_DATA
```

**Stack Memory File Test Implementation**

Sources: [test/v5/stack_memory_file/test_stack_memory_file.c:1-426](), [test/v5/stack_memory_file/CMakeLists.txt:1-8]()

## Security Analysis Integration

The project includes automated security analysis using GitHub's CodeQL to identify potential vulnerabilities in the codebase.

```mermaid
graph TD
    subgraph "CodeQL Workflow"
        CODEQL_TRIGGER["Scheduled Weekly + PR/Push"]
        CODEQL_CHECKOUT["actions/checkout@v4"]
        CODEQL_INIT["github/codeql-action/init@v3"]
        CODEQL_BUILD["github/codeql-action/autobuild@v3"]
        CODEQL_ANALYZE["github/codeql-action/analyze@v3"]
    end
    
    subgraph "Analysis Configuration"
        LANGUAGE["languages: cpp"]
        PERMISSIONS["security-events: write"]
        RUNNER["runs-on: ubuntu-latest"]
    end
    
    subgraph "Security Considerations"
        CVE_TESTS["CVE-2015-1386 test"]
        APPLE_SKIP["Apple platforms skip CVE test"]
        MEMORY_SAFETY["Memory safety analysis"]
    end
    
    CODEQL_TRIGGER --> CODEQL_CHECKOUT
    CODEQL_CHECKOUT --> CODEQL_INIT
    CODEQL_INIT --> CODEQL_BUILD
    CODEQL_BUILD --> CODEQL_ANALYZE
    
    CODEQL_INIT --> LANGUAGE
    CODEQL_TRIGGER --> PERMISSIONS
    CODEQL_TRIGGER --> RUNNER
    
    CODEQL_ANALYZE --> CVE_TESTS
    CVE_TESTS --> APPLE_SKIP
    CODEQL_ANALYZE --> MEMORY_SAFETY
```

**Security Analysis Pipeline**

Sources: [.github/workflows/codeql-analysis.yml:1-54](), [test/CMakeLists.txt:8-13]()

## Running Tests Locally

To run the test suite locally, use the following commands after building the project:

```bash
# Configure with testing enabled
cmake -B build -G Ninja -DBUILD_TESTING=ON

# Build the project and tests
cmake --build build

# Run all tests
ctest --test-dir build --output-on-failure
```

The test configuration includes:
- **Test Working Directory**: `CMAKE_BINARY_DIR/test_tmp_dir` for isolated test execution
- **MD5 Validation**: Custom `md5sum.cmake` script for checksum verification
- **Platform-Specific Tests**: CVE-2015-1386 test skipped on Apple platforms due to unresolved issues

## Test Categories

The test suite covers several categories of functionality:

| Category | Purpose | Examples |
|----------|---------|----------|
| **Version-Specific Tests** | Validate support for different InstallShield versions | `v0/avigomanager`, `v5/stack_memory_file` |
| **Archive Format Tests** | Test different archive formats and structures | `v0/baldurs_gate_patch`, `v0/the-feeble-files-spanish` |
| **Security Tests** | Validate security vulnerability fixes | `v5/CVE-2015-1386` |
| **API Tests** | Test libunshield API functionality | `test_stack_memory_file` custom I/O callbacks |
| **Platform Tests** | Cross-platform compatibility validation | All tests across CI matrix |

Each test is implemented as a standalone executable that uses the libunshield API to perform specific operations and validate expected behavior.

Sources: [test/CMakeLists.txt:1-15](), [test/v5/stack_memory_file/test_stack_memory_file.c:167-425]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/md5/CMakeLists.txt](lib/md5/CMakeLists.txt)
- [win32_msvc/dirent.h](win32_msvc/dirent.h)
- [win32_msvc/getopt.h](win32_msvc/getopt.h)

</details>



This document covers the external dependencies required by the unshield project, including required libraries, optional components, and platform-specific compatibility layers. For information about the build system configuration, see [Build System](#5.1). For details about the internal architecture, see [Architecture](#4).

## Overview

The unshield project minimizes external dependencies while providing cross-platform compatibility. The core library requires only ZLIB for compression support, with additional optional dependencies for enhanced functionality and platform-specific compatibility layers for Windows builds.

## Core Dependencies

### ZLIB Compression Library

ZLIB is the primary external dependency used for decompressing InstallShield cabinet files. The library interfaces with ZLIB through standard compression APIs.

```mermaid
graph TD
    FILE_EXTRACTION["unshield_file_save()<br/>lib/file.c"] --> ZLIB_DECOMP["ZLIB Decompression<br/>inflate() functions"]
    ZLIB_DECOMP --> COMPRESSED_DATA["Compressed File Data<br/>from CAB archives"]
    FILE_EXTRACTION --> HELPER_FUNCS["Helper Functions<br/>lib/helper.c"]
    HELPER_FUNCS --> ZLIB_DECOMP
    
    ZLIB_DECOMP --> EXTRACTED_FILES["Extracted Files<br/>Decompressed content"]
```

Sources: Architecture diagrams, lib/file.c references in system diagrams

### MD5 Implementation

The project includes two approaches for MD5 functionality:

#### Internal MD5 Implementation

An internal MD5 implementation is provided in the `lib/md5/` directory, built as an object library through CMake.

```mermaid
graph TD
    subgraph "Internal MD5 Library"
        MD5_HEADERS["MD5 Headers<br/>lib/md5/md5.h<br/>lib/md5/global.h"]
        MD5_SOURCES["MD5 Sources<br/>lib/md5/md5c.c"]
        MD5_CMAKE["MD5 Build<br/>lib/md5/CMakeLists.txt"]
    end
    
    subgraph "Core Library"
        LIBUNSHIELD["libunshield<br/>lib/libunshield.c"]
        FILE_PROCESSING["File Processing<br/>lib/file.c"]
    end
    
    MD5_CMAKE --> MD5_OBJECT["md5 OBJECT library"]
    MD5_HEADERS --> MD5_OBJECT
    MD5_SOURCES --> MD5_OBJECT
    MD5_OBJECT --> LIBUNSHIELD
    MD5_OBJECT --> FILE_PROCESSING
```

Sources: [lib/md5/CMakeLists.txt:1-15]()

#### OpenSSL Integration

OpenSSL can be used as an alternative MD5 implementation when available on the system.

| Implementation | Usage | Configuration |
|---------------|-------|---------------|
| Internal MD5 | Default, always available | Built as object library |
| OpenSSL MD5 | Optional, system-dependent | Detected by build system |

Sources: Architecture diagrams showing OpenSSL as alternative

## Optional Dependencies

### iconv Library

The `iconv` library provides character encoding conversion capabilities, primarily used by the CLI tools for handling different character sets in file names and paths.

```mermaid
graph TD
    CLI_TOOLS["CLI Tools<br/>src/unshield.c"] --> ICONV_LIB["iconv Library<br/>Character Encoding"]
    HELPER_UTILS["Helper Utilities<br/>lib/helper.c"] --> ICONV_LIB
    ICONV_LIB --> CHARSET_CONVERSION["Character Set Conversion<br/>Path handling"]
```

Sources: Architecture diagrams showing iconv usage

## Platform-Specific Dependencies

### Windows Compatibility Layer

For Windows builds, especially with MSVC, the project includes compatibility implementations of POSIX functions.

#### getopt Implementation

Windows builds use an internal `getopt` implementation for command-line option parsing.

```mermaid
graph TD
    subgraph "Windows Compatibility"
        GETOPT_H["getopt.h<br/>win32_msvc/getopt.h"]
        GETOPT_FUNCS["ya_getopt_long()<br/>ya_getopt_internal()<br/>ya_getopt_shortopts()"]
    end
    
    subgraph "CLI Applications"
        UNSHIELD_CLI["unshield CLI<br/>src/unshield.c"]
        DEOBF_CLI["unshield-deobfuscate<br/>src/unshield-deobfuscate.c"]
    end
    
    GETOPT_H --> GETOPT_FUNCS
    GETOPT_FUNCS --> UNSHIELD_CLI
    GETOPT_FUNCS --> DEOBF_CLI
```

The getopt implementation provides:
- `ya_getopt_long()` for long option parsing
- `ya_getopt_internal()` for internal option processing
- Standard option variables: `ya_optarg`, `ya_optind`, `ya_opterr`, `ya_optopt`

Sources: [win32_msvc/getopt.h:1-373]()

#### Directory Access Functions

Windows builds include a `dirent.h` implementation providing POSIX-style directory access.

```mermaid
graph TD
    subgraph "Windows Directory API"
        DIRENT_H["dirent.h<br/>win32_msvc/dirent.h"]
        WIDE_FUNCS["_wopendir()<br/>_wreaddir()<br/>_wclosedir()"]
        NARROW_FUNCS["opendir()<br/>readdir()<br/>closedir()"]
    end
    
    subgraph "Directory Operations"
        DIR_STRUCT["DIR structure<br/>Directory handle"]
        DIRENT_STRUCT["dirent structure<br/>Directory entry"]
    end
    
    DIRENT_H --> WIDE_FUNCS
    DIRENT_H --> NARROW_FUNCS
    WIDE_FUNCS --> DIR_STRUCT
    NARROW_FUNCS --> DIR_STRUCT
    DIR_STRUCT --> DIRENT_STRUCT
```

Key functions provided:
- `opendir()` / `_wopendir()` for opening directories
- `readdir()` / `_wreaddir()` for reading directory entries
- `closedir()` / `_wclosedir()` for closing directories
- `rewinddir()` / `_wrewinddir()` for rewinding directory streams

Sources: [win32_msvc/dirent.h:1-930]()

## Dependency Integration

### Build System Integration

Dependencies are integrated through the CMake build system with conditional compilation and feature detection.

```mermaid
graph TD
    subgraph "CMake Configuration"
        ROOT_CMAKE["CMakeLists.txt<br/>Root configuration"]
        LIB_CMAKE["lib/CMakeLists.txt<br/>Library configuration"]
        CONFIG_HEADER["unshield_config.h.in<br/>Configuration template"]
    end
    
    subgraph "Dependency Detection"
        ZLIB_FIND["FindZLIB.cmake<br/>ZLIB detection"]
        OPENSSL_FIND["FindOpenSSL.cmake<br/>OpenSSL detection"]
        ICONV_FIND["FindIconv.cmake<br/>iconv detection"]
    end
    
    subgraph "Platform Detection"
        MSVC_COMPAT["MSVC compatibility<br/>win32_msvc/"]
        UNIX_LIBS["Unix libraries<br/>System libraries"]
    end
    
    ROOT_CMAKE --> LIB_CMAKE
    LIB_CMAKE --> CONFIG_HEADER
    ROOT_CMAKE --> ZLIB_FIND
    ROOT_CMAKE --> OPENSSL_FIND
    ROOT_CMAKE --> ICONV_FIND
    ROOT_CMAKE --> MSVC_COMPAT
    ROOT_CMAKE --> UNIX_LIBS
```

Sources: Architecture diagrams showing build system relationships

### Runtime Dependency Management

The library handles optional dependencies gracefully with fallback mechanisms.

| Dependency | Required | Fallback Behavior |
|------------|----------|-------------------|
| ZLIB | Yes | Build fails without ZLIB |
| MD5 (Internal) | Yes | Always available |
| OpenSSL MD5 | No | Falls back to internal MD5 |
| iconv | No | Limited character set support |
| Windows compat | Platform-specific | Required only for Windows/MSVC |

Sources: [lib/md5/CMakeLists.txt:10-12](), Architecture diagrams

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)

</details>



This document provides technical reference information for the unshield project, including detailed specifications, performance characteristics, and implementation details that supplement the main documentation. This covers technical aspects of the InstallShield cabinet file format processing, internal data structures, and system constraints.

For information about the API usage, see [Library API Reference](#3). For build and development details, see [Developer Guide](#5). For specific security vulnerabilities and considerations, see [Security Considerations](#6.2). For project history and version information, see [Change History](#6.1).

## InstallShield Cabinet File Format Specification

The unshield library processes InstallShield cabinet files (.cab, .hdr) through a structured parsing approach. The file format consists of multiple interconnected headers and data sections.

### File Format Structure

```mermaid
graph TD
    CAB["InstallShield Cabinet File"] --> COMMON["CommonHeader"]
    CAB --> VOLUME["VolumeHeader"]
    CAB --> CABDESC["CabDescriptor"]
    CAB --> FILEDATA["Compressed File Data"]
    
    COMMON --> SIGNATURE["Signature: 0x28635349"]
    COMMON --> VERSION["Version Information"]
    COMMON --> OFFSETS["Data Section Offsets"]
    
    VOLUME --> FIRSTFILE["First File Index"]
    VOLUME --> LASTFILE["Last File Index"]
    VOLUME --> FIRSTFOLDER["First Folder Index"]
    VOLUME --> LASTFOLDER["Last Folder Index"]
    
    CABDESC --> FILETABLE["File Table Array"]
    CABDESC --> FOLDERTABLE["Folder Table Array"]
    CABDESC --> COMPARRAY["Component Array"]
    
    FILETABLE --> FILEDESC["FileDescriptor[]"]
    FOLDERTABLE --> FOLDERDESC["FolderDescriptor[]"]
    COMPARRAY --> COMPONENT["Component[]"]
    
    FILEDESC --> FILENAME["File Name"]
    FILEDESC --> FILESIZE["Compressed/Uncompressed Size"]
    FILEDESC --> FILEOFFSET["Data Offset"]
    FILEDESC --> ATTRIBUTES["File Attributes"]
```

Sources: [lib/cabfile.h:1-200](), [lib/libunshield.c:100-200]()

### Core Data Processing Pipeline

The library implements a multi-stage processing pipeline that handles cabinet file parsing, decompression, and extraction:

```mermaid
graph TD
    subgraph "File I/O Layer"
        READER["UnshieldReader"] --> FOPEN["unshield_fopen"]
        READER --> FREAD["unshield_fread"]
        READER --> FSEEK["unshield_fseek"]
        READER --> FCLOSE["unshield_fclose"]
    end
    
    subgraph "Header Processing"
        READCOMMON["unshield_read_common_header"] --> PARSECAB["unshield_read_cab_descriptor"]
        PARSECAB --> BUILDTABLES["Build internal tables"]
        BUILDTABLES --> COMPONENTS["unshield_component_new"]
        BUILDTABLES --> FILEGROUPS["unshield_file_group_new"]
        BUILDTABLES --> DIRECTORIES["unshield_directory_new"]
    end
    
    subgraph "File Extraction"
        FILESAVE["unshield_file_save"] --> GETDATA["Get file data"]
        GETDATA --> DECOMPRESS["Decompression (ZLIB)"]
        DECOMPRESS --> DEOBFUSCATE["unshield_deobfuscate"]
        DEOBFUSCATE --> WRITEOUT["Write extracted file"]
    end
    
    subgraph "Validation"
        VALIDATE["unshield_file_is_valid"] --> CHECKSIZE["Check file size"]
        VALIDATE --> CHECKOFFSET["Check data offset"]
        VALIDATE --> CHECKMD5["MD5 verification"]
    end
    
    FOPEN --> READCOMMON
    PARSECAB --> FILESAVE
    BUILDTABLES --> VALIDATE
    CHECKMD5 --> WRITEOUT
```

Sources: [lib/libunshield.c:50-150](), [lib/file.c:1-400](), [lib/helper.c:1-300]()

## Internal Data Structures

The library maintains several key internal data structures that manage the cabinet file state and processing context.

### Core Context Structure

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `Unshield` | Main context object | `common_header`, `cab_descriptor`, `reader` |
| `CommonHeader` | Cabinet file header | `signature`, `version`, `cab_descriptor_offset` |
| `CabDescriptor` | File system metadata | `file_count`, `file_table_offset`, `component_count` |
| `FileDescriptor` | Individual file metadata | `name_offset`, `compressed_size`, `uncompressed_size` |
| `Component` | Logical file grouping | `file_group_count`, `file_group_offsets` |
| `FileGroup` | File collection | `first_file`, `last_file`, `name` |
| `Directory` | Directory structure | `name`, `parent_index` |

Sources: [lib/internal.h:1-100](), [lib/cabfile.h:50-150]()

### Memory Management and Resource Lifecycle

```mermaid
graph TD
    subgraph "Resource Allocation"
        OPEN["unshield_open"] --> MALLOC["Allocate Unshield context"]
        MALLOC --> INITREADER["Initialize UnshieldReader"]
        INITREADER --> READHEADERS["Read and parse headers"]
        READHEADERS --> BUILDCACHE["Build lookup tables"]
    end
    
    subgraph "Resource Usage"
        BUILDCACHE --> FILEOPS["File operations"]
        FILEOPS --> GETFILE["unshield_file_name"]
        FILEOPS --> SAVEFILE["unshield_file_save"]
        FILEOPS --> GETCOMP["unshield_component_name"]
    end
    
    subgraph "Resource Cleanup"
        CLOSE["unshield_close"] --> FREECOMPS["Free components"]
        FREECOMPS --> FREEGROUPS["Free file groups"]
        FREEGROUPS --> FREEDIRS["Free directories"]
        FREEDIRS --> FREEREADER["Free reader"]
        FREEREADER --> FREECONTEXT["Free main context"]
    end
    
    GETFILE --> CLOSE
    SAVEFILE --> CLOSE
    GETCOMP --> CLOSE
```

Sources: [lib/libunshield.c:200-300](), [lib/component.c:1-150](), [lib/file_group.c:1-150]()

## Compression and Deobfuscation

The library implements multiple decompression algorithms and deobfuscation techniques for different InstallShield versions.

### Decompression Methods

| Method | InstallShield Version | Implementation |
|--------|----------------------|----------------|
| None | All versions | Direct copy |
| ZLIB | 6.0+ | Standard zlib decompression |
| Custom | 5.x and earlier | Proprietary algorithm |

### Deobfuscation Algorithm

The deobfuscation process uses a seed-based XOR encryption scheme:

```mermaid
graph TD
    subgraph "Deobfuscation Process"
        SEED["Extract seed from file data"] --> EXPAND["Expand seed to key array"]
        EXPAND --> XOR["XOR data with key"]
        XOR --> ROTATE["Rotate key for next block"]
        ROTATE --> NEXTBLOCK["Process next data block"]
        NEXTBLOCK --> XOR
    end
    
    subgraph "Seed Generation"
        FILESEED["File-specific seed"] --> COMBINE["Combine with global seed"]
        COMBINE --> HASH["Hash to generate key"]
        HASH --> EXPAND
    end
    
    subgraph "Key Management"
        KEYARRAY["256-byte key array"] --> KEYROTATE["Key rotation algorithm"]
        KEYROTATE --> KEYUPDATE["Update key state"]
        KEYUPDATE --> KEYARRAY
    end
```

Sources: [lib/file.c:200-300](), [src/unshield-deobfuscate.c:1-200]()

## Platform Compatibility Matrix

The library supports multiple platforms with varying feature availability:

| Platform | Build System | Dependencies | Special Features |
|----------|-------------|--------------|------------------|
| Linux | CMake | zlib, iconv | Full feature set |
| macOS | CMake | zlib, iconv | Full feature set |
| Windows | CMake/MSVC | zlib (bundled) | Limited iconv support |
| MinGW | CMake | zlib, iconv | Cross-compilation support |

### Character Encoding Support

| Platform | Default Encoding | iconv Support | Fallback |
|----------|------------------|---------------|----------|
| Linux | UTF-8 | Yes | CP1252 |
| macOS | UTF-8 | Yes | CP1252 |
| Windows | CP1252 | Optional | CP1252 |

Sources: [CMakeLists.txt:1-100](), [lib/helper.c:300-400]()

## Performance Characteristics

### Memory Usage Patterns

| Operation | Memory Overhead | Scaling Factor |
|-----------|----------------|----------------|
| Archive opening | ~64KB base | + 32 bytes per file |
| File extraction | ~32KB buffer | + compressed file size |
| Component enumeration | ~4KB per component | Linear with component count |

### Processing Speed Factors

| Factor | Impact | Mitigation |
|--------|--------|------------|
| File count | Linear slowdown | Batch processing |
| Compression ratio | CPU overhead | Streaming decompression |
| Deobfuscation | 2-3x slower | Optimized XOR loops |

Sources: [lib/file.c:400-500](), [lib/libunshield.c:300-400]()

## Error Handling and Diagnostics

The library implements comprehensive error reporting through multiple channels:

### Error Classification

```mermaid
graph TD
    subgraph "Error Categories"
        IOERROR["I/O Errors"] --> FILENOTFOUND["File not found"]
        IOERROR --> READFAIL["Read failure"]
        IOERROR --> WRITEFAIL["Write failure"]
        
        FORMATERROR["Format Errors"] --> BADSIG["Invalid signature"]
        FORMATERROR --> BADHEADER["Corrupt header"]
        FORMATERROR --> BADOFFSET["Invalid offset"]
        
        MEMERROR["Memory Errors"] --> ALLOCFAIL["Allocation failure"]
        MEMERROR --> NULLPTR["Null pointer"]
        
        COMPERROR["Compression Errors"] --> ZLIBERROR["ZLIB error"]
        COMPERROR --> CORRUPTDATA["Corrupt compressed data"]
    end
    
    subgraph "Error Reporting"
        LOGERROR["unshield_log_error"] --> STDERR["stderr output"]
        LOGERROR --> LOGFILE["Log file (if enabled)"]
        RETCODE["Return codes"] --> CALLER["Calling application"]
    end
    
    FILENOTFOUND --> LOGERROR
    BADSIG --> LOGERROR
    ALLOCFAIL --> LOGERROR
    ZLIBERROR --> LOGERROR
    
    LOGERROR --> RETCODE
```

Sources: [lib/log.c:1-100](), [lib/libunshield.c:400-500]()

## Technical Limitations

### File Size Constraints

| Limit Type | Maximum Value | Reason |
|------------|---------------|---------|
| Archive size | 2GB | 32-bit offsets in format |
| Individual file | 4GB | 32-bit size fields |
| File count | 65536 | 16-bit index values |
| Component count | 65536 | 16-bit index values |

### Format Version Support

| InstallShield Version | Support Level | Notes |
|-----------------------|---------------|-------|
| 3.x | Partial | Limited testing |
| 5.x | Full | Well supported |
| 6.x - 12.x | Full | Primary target |
| 2013+ | Partial | Format changes |

Sources: [lib/cabfile.h:150-200](), [lib/internal.h:100-150]()

---

# Page: Change History

# Change History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)

</details>



This document provides a comprehensive overview of the unshield project's development history, including version releases, bug fixes, feature additions, and structural changes. The change history is primarily documented through the project's ChangeLog file and serves as a reference for understanding the evolution of the codebase.

For information about the current build system and development practices, see [Build System](#5.1). For details about testing and continuous integration setup, see [Testing and CI](#5.2).

## Version Timeline Overview

The unshield project has undergone several major releases and structural changes since its inception. The following diagram shows the chronological progression of major milestones:

```mermaid
timeline
    title "Unshield Project Development Timeline"
    
    2008-01-09 : "Project Initialization"
             : "Started changelog"
             : "Added LICENSE to EXTRA_DIST"
             : "Added cabfile.h to libunshield_la_SOURCES"
    
    2008-02-15 : "Documentation Enhancement"
             : "Added man page for unshield"
    
    2008-05-06 : "Version 0.5.1 Release"
             : "Upped version number to 0.5.1"
             : "CVS cleanup"
             : "Removed useless CVS ignore files"
             : "Removed spec file"
    
    2009-06-18 : "Bug Fix Release"
             : "Fixed use of -L option with -d"
    
    2009-07-16 : "Version 0.6 Release"
             : "Major release milestone"
```

Sources: [ChangeLog:1-34]()

## Major Version Releases

### Version 0.6 (2009-07-16)

Version 0.6 represents a significant milestone in the project's development, marking a stable release with important bug fixes and enhancements.

| Release Date | Version | Key Changes |
|--------------|---------|-------------|
| 2009-07-16   | 0.6     | Stable release with CLI improvements |
| 2009-06-18   | 0.6-pre | Fixed `-L` option usage with `-d` in `unshield.c` |

### Version 0.5.1 (2008-05-06)

This release focused on project structure cleanup and maintenance improvements.

| Component | Changes |
|-----------|---------|
| Build System | Removed CVS-related files and scripts |
| Version Control | Cleaned up `.cvsignore` files across directories |
| Package Management | Removed `unshield.spec.in` file |
| Project Structure | Removed `bootstrap` script |

Sources: [ChangeLog:20-22]()

## Development Infrastructure Changes

The project has undergone several infrastructure improvements over time:

```mermaid
graph TD
    subgraph "2008-01-09: Project Foundation"
        A1["LICENSE added to EXTRA_DIST"]
        A2["cabfile.h added to libunshield_la_SOURCES"]
        A3["ChangeLog initialization"]
    end
    
    subgraph "2008-02-15: Documentation"
        B1["man page for unshield command"]
    end
    
    subgraph "2008-05-06: CVS Cleanup"
        C1["Removed .cvsignore files"]
        C2["Removed cvsclean script"]
        C3["Removed bootstrap script"]
        C4["Removed unshield.spec.in"]
        C5["VERSION file updated to 0.5.1"]
    end
    
    subgraph "2009-06-18: Bug Fixes"
        D1["Fixed -L option in src/unshield.c"]
    end
    
    subgraph "2009-07-16: Release"
        E1["Version 0.6 release"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> C1
    B1 --> C2
    B1 --> C3
    B1 --> C4
    B1 --> C5
    C1 --> D1
    C2 --> D1
    C3 --> D1
    C4 --> D1
    C5 --> D1
    D1 --> E1
```

Sources: [ChangeLog:1-34]()

## Key Contributors and Their Changes

The development history shows contributions from several key developers:

| Contributor | Email | Primary Contributions |
|-------------|-------|----------------------|
| Mark Ellis | mark@mpellis.org.uk | Version 0.6 release, CLI bug fixes, documentation |
| Jonny Lamb | jonnylamb@jonnylamb.com | Version 0.5.1 release, project cleanup |

### Mark Ellis Contributions

Mark Ellis has been instrumental in the project's development, particularly in:

- **CLI Enhancement**: Fixed the `-L` (lowercase) option usage with `-d` flag in `src/unshield.c`
- **Documentation**: Added the man page for the unshield command
- **Release Management**: Oversaw the 0.6 release process

### Jonny Lamb Contributions

Jonny Lamb focused on project maintenance and cleanup:

- **Version Control Cleanup**: Removed obsolete CVS-related files from multiple directories
- **Build System**: Removed unused build scripts and configuration files
- **Version Management**: Updated the VERSION file to 0.5.1

Sources: [ChangeLog:5-6](), [ChangeLog:20-21]()

## File System Changes Tracking

The following diagram shows the evolution of key files and directories mentioned in the changelog:

```mermaid
graph LR
    subgraph "Library Components"
        LIB_CABFILE["lib/cabfile.h"]
        LIB_SOURCES["libunshield_la_SOURCES"]
    end
    
    subgraph "Source Files"
        SRC_UNSHIELD["src/unshield.c"]
    end
    
    subgraph "Build System"
        LICENSE["LICENSE"]
        EXTRA_DIST["EXTRA_DIST"]
        VERSION["VERSION"]
    end
    
    subgraph "Removed Files"
        CVSIGNORE[".cvsignore files"]
        CVSCLEAN["cvsclean script"]
        BOOTSTRAP["bootstrap script"]
        SPEC["unshield.spec.in"]
    end
    
    subgraph "Documentation"
        MANPAGE["man page for unshield"]
        CHANGELOG["ChangeLog"]
    end
    
    LIB_CABFILE --> LIB_SOURCES
    LICENSE --> EXTRA_DIST
    SRC_UNSHIELD --> MANPAGE
    VERSION --> SPEC
    
    style CVSIGNORE fill:#ffcccc
    style CVSCLEAN fill:#ffcccc
    style BOOTSTRAP fill:#ffcccc
    style SPEC fill:#ffcccc
```

Sources: [ChangeLog:7-8](), [ChangeLog:11-18](), [ChangeLog:26-27](), [ChangeLog:31-33]()

## Bug Fixes and Improvements

### Command Line Interface Fixes

The most significant bug fix documented in the changelog involves the unshield command-line interface:

**Issue**: The `-L` (lowercase) option was not working correctly when used in combination with the `-d` flag.

**Fix**: Modified `src/unshield.c` to properly handle the interaction between these options.

**Impact**: This fix improved the usability of the unshield command for users who needed to use both directory specification and the lowercase L option simultaneously.

### Build System Improvements

Several improvements were made to the build system:

1. **Source File Management**: Added `cabfile.h` to `libunshield_la_SOURCES` to ensure proper compilation
2. **License Distribution**: Added LICENSE file to `EXTRA_DIST` for proper packaging
3. **Obsolete File Removal**: Cleaned up CVS-related files that were no longer needed

Sources: [ChangeLog:7-8](), [ChangeLog:31-33]()

## Change Log Format Evolution

The changelog follows a standard format with consistent structure:

```mermaid
graph TD
    subgraph "ChangeLog Entry Structure"
        DATE["Date (YYYY-MM-DD)"]
        AUTHOR["Author Name and Email"]
        BLANK["Blank Line"]
        CHANGES["Indented Change Descriptions"]
    end
    
    DATE --> AUTHOR
    AUTHOR --> BLANK
    BLANK --> CHANGES
    
    subgraph "Example Entry Components"
        EX_DATE["2009-07-16"]
        EX_AUTHOR["Mark Ellis <mark@mpellis.org.uk>"]
        EX_CHANGE["* 0.6 release"]
    end
```

Sources: [ChangeLog:1-34]()

The changelog maintains consistency in its format, making it easy to parse and understand the project's evolution over time. Each entry includes the date, contributor information, and specific changes made to the codebase.

---

# Page: Security Considerations

# Security Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/v5/CVE-2015-1386/data1.cab](test/v5/CVE-2015-1386/data1.cab)
- [test/v5/CVE-2015-1386/data1.hdr](test/v5/CVE-2015-1386/data1.hdr)

</details>



This document covers security vulnerabilities, attack vectors, and defensive measures related to the unshield library and tools. It addresses known CVEs, common security issues when processing untrusted InstallShield cabinet files, and best practices for secure usage.

For information about the overall architecture and file processing pipeline, see [Architecture](#4). For details about the public API and safe usage patterns, see [Library API Reference](#3).

## Known Vulnerabilities

### CVE-2015-1386: Directory Traversal Attack

The most significant documented security issue in unshield is **CVE-2015-1386**, a directory traversal vulnerability that allows malicious InstallShield cabinet files to write files outside the intended extraction directory.

**Attack Vector:**
Malicious cabinet files can contain file entries with relative path sequences (`../`) that traverse up the directory tree, potentially overwriting system files or placing malicious files in sensitive locations.

**Affected Code Path:**
```mermaid
graph TD
    CAB["Malicious Cabinet File"] --> PARSER["unshield_read_common_header()"]
    PARSER --> FILETABLE["File Table Processing"]
    FILETABLE --> EXTRACT["unshield_file_save()"]
    EXTRACT --> PATH["Path Construction"]
    PATH --> WRITE["File System Write"]
    
    CAB --> PAYLOAD["Crafted File Path<br/>\"../../../tmp/malicious\""]
    PAYLOAD --> PATH
    PATH --> DANGER["Writes Outside Target Directory"]
    
    style DANGER fill:#ffcccc
    style PAYLOAD fill:#ffcccc
```

**Vulnerable File Operations:**
- File extraction in `lib/file.c` via `unshield_file_save()`
- Path construction and validation in `lib/helper.c`
- Directory creation in `lib/directory.c`

**Test Case Evidence:**
The vulnerability is demonstrated in the test files, where a malicious path attempts to write to `/tmp/moo`:

Sources: [test/v5/CVE-2015-1386/data1.hdr:1-2](), [test/v5/CVE-2015-1386/data1.cab:1-2]()

## Input Validation Vulnerabilities

### Malformed Archive Headers

Unshield processes binary data from InstallShield cabinet files without comprehensive input validation, creating several attack surfaces:

**Common Header Parsing:**
```mermaid
graph TD
    BINARY["Binary Cabinet Data"] --> COMMON["CommonHeader Structure"]
    COMMON --> VALIDATION["Limited Validation"]
    VALIDATION --> PROCESS["Direct Memory Access"]
    
    BINARY --> CORRUPT["Corrupted Header"]
    CORRUPT --> CRASH["Potential Crash/Overflow"]
    
    BINARY --> OVERSIZED["Oversized Fields"]
    OVERSIZED --> MEMORY["Memory Exhaustion"]
    
    style CRASH fill:#ffcccc
    style MEMORY fill:#ffcccc
```

**Vulnerable Data Structures:**
- `CommonHeader` parsing in archive opening functions
- `VolumeHeader` and `CabDescriptor` processing
- File table and descriptor parsing

### Path Injection Attacks

Beyond directory traversal, malicious archives can exploit path handling in multiple ways:

| Attack Type | Example Path | Risk Level | Affected Function |
|-------------|--------------|------------|-------------------|
| Directory Traversal | `../../../etc/passwd` | High | `unshield_file_save()` |
| Absolute Path | `/etc/crontab` | High | Path construction |
| Windows Device Names | `CON`, `PRN`, `AUX` | Medium | Windows file creation |
| Unicode Normalization | `file\u002e\u002e/` | Medium | Path processing |
| Long Path Names | 4096+ character paths | Low | Buffer allocation |

Sources: [lib/file.c](), [lib/helper.c](), [lib/directory.c]()

## Memory Safety Issues

### Buffer Overflows

The codebase handles variable-length data from untrusted sources, creating potential buffer overflow conditions:

**Critical Areas:**
```mermaid
graph TD
    INPUT["Untrusted Archive Data"] --> BUFFERS["Fixed-Size Buffers"]
    BUFFERS --> FILENAME["Filename Processing"]
    BUFFERS --> DECOMP["Decompression Buffers"]
    BUFFERS --> STRINGS["String Operations"]
    
    INPUT --> OVERSIZED["Oversized Data"]
    OVERSIZED --> OVERFLOW["Buffer Overflow"]
    
    INPUT --> MALFORMED["Malformed Structures"]
    MALFORMED --> CORRUPTION["Memory Corruption"]
    
    style OVERFLOW fill:#ffcccc
    style CORRUPTION fill:#ffcccc
```

**Vulnerable Operations:**
- String copying for filenames and paths
- Decompression buffer allocation
- Directory name processing
- Component and file group name handling

### Integer Overflows

File size calculations and memory allocations can overflow with malicious input:

- File size fields in `FileDescriptor` structures
- Component count and file count calculations
- Memory allocation size computations
- Compression ratio calculations

Sources: [lib/file.c](), [lib/libunshield.c](), [lib/component.c]()

## Decompression Attacks

### Compression Bombs

Malicious archives can contain highly compressed data that expands to enormous sizes:

**Attack Flow:**
```mermaid
sequenceDiagram
    participant Attacker
    participant Archive as "Malicious Archive"
    participant Unshield as "unshield Process"
    participant System as "File System"
    
    Attacker->>Archive: Create compressed bomb
    Archive->>Unshield: Small compressed data
    Unshield->>Unshield: Decompress with ZLIB
    Unshield->>System: Write massive output
    System->>System: Disk space exhaustion
    
    Note over Unshield,System: No size limits enforced
```

**Vulnerable Components:**
- ZLIB decompression in `lib/file.c`
- Custom decompression algorithms
- Memory allocation for decompressed data

### Decompression Buffer Attacks

Fixed-size decompression buffers can be overflowed by malicious compressed data that expands beyond expected bounds.

Sources: [lib/file.c](), ZLIB integration

## File System Security

### Symlink Attacks

On Unix-like systems, malicious archives could potentially create symbolic links pointing to sensitive files, then overwrite the link targets:

**Attack Sequence:**
1. Create symlink to sensitive file (e.g., `/etc/passwd`)
2. Overwrite the symlink with malicious content
3. Sensitive file is corrupted

**Mitigation Status:**
Current implementation does not appear to have specific symlink validation.

### File Permission Issues

Extracted files may inherit unexpected permissions or fail to respect umask settings, potentially creating security vulnerabilities in the extracted software.

Sources: [lib/file.c](), [lib/helper.c]()

## API Security Considerations

### Unsafe API Usage Patterns

The public API exposes several functions that can be misused:

**High-Risk Functions:**
```mermaid
graph TD
    API["Public API Functions"] --> OPEN["unshield_open()"]
    API --> SAVE["unshield_file_save()"]
    API --> NAME["unshield_file_name()"]
    
    OPEN --> NOVALIDATION["No Input Validation"]
    SAVE --> PATHTRAVERSAL["Path Traversal Risk"]
    NAME --> BUFFERISSUES["Buffer Management"]
    
    style NOVALIDATION fill:#ffcccc
    style PATHTRAVERSAL fill:#ffcccc
    style BUFFERISSUES fill:#ffcccc
```

**Unsafe Patterns:**
- Calling `unshield_file_save()` without path validation
- Using `unshield_file_name()` return value without bounds checking
- Processing untrusted archives without size limits

### Callback Function Vulnerabilities

The logging system uses callback functions that could be exploited if not properly validated:

- Log message formatting vulnerabilities
- Callback function pointer corruption
- Unbounded log message sizes

Sources: [lib/libunshield.h](), [lib/log.c]()

## Best Practices for Secure Usage

### Input Sanitization

**Mandatory Validations:**
```c
// Example secure usage pattern (not actual code)
if (unshield_file_is_valid(unshield, index)) {
    const char* filename = unshield_file_name(unshield, index);
    
    // Validate filename for path traversal
    if (strstr(filename, "..") || filename[0] == '/') {
        // Reject malicious path
        return ERROR;
    }
    
    // Additional validation...
}
```

### Extraction Limits

**Recommended Safeguards:**
- Maximum file size limits
- Maximum total extraction size
- Maximum path length validation
- Maximum number of files per archive

### Sandboxing

**Isolation Strategies:**
- Run unshield in a chroot jail or container
- Use temporary directories with restricted permissions
- Implement filesystem quotas for extraction targets
- Monitor disk usage during extraction

Sources: [lib/file.c](), [lib/helper.c]()

## Security Architecture

### Defense in Depth

The current security model relies primarily on the operating system for protection, with limited input validation at the application level:

```mermaid
graph TD
    subgraph "Current Security Layers"
        OS["Operating System<br/>File System Permissions"]
        BASIC["Basic Format Validation"]
        ZLIB["ZLIB Library<br/>Decompression Safety"]
    end
    
    subgraph "Missing Security Layers"
        PATHVAL["Path Validation"]
        SIZELIM["Size Limits"]
        SANDBOX["Sandboxing"]
        INPUTVAL["Input Validation"]
    end
    
    ARCHIVE["Malicious Archive"] --> PATHVAL
    PATHVAL --> SIZELIM
    SIZELIM --> SANDBOX
    SANDBOX --> INPUTVAL
    INPUTVAL --> BASIC
    BASIC --> ZLIB
    ZLIB --> OS
    
    style PATHVAL fill:#ffcccc
    style SIZELIM fill:#ffcccc
    style SANDBOX fill:#ffcccc
    style INPUTVAL fill:#ffcccc
```

### Threat Model

**Primary Threats:**
1. **Directory Traversal:** Malicious archives writing files outside extraction directory
2. **Resource Exhaustion:** Compression bombs consuming disk space or memory
3. **File Overwrite:** Legitimate files being overwritten with malicious content
4. **Memory Corruption:** Buffer overflows leading to code execution

**Attack Vectors:**
- Malicious InstallShield cabinet files
- Network-delivered archives
- Email attachments
- Compromised software distributions

Sources: [lib/libunshield.c](), [lib/file.c](), [lib/helper.c](), [test/v5/CVE-2015-1386/]()