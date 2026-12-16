<!-- source: DeepWiki mcp.deepwiki.com · repo twogood/unshield · page 2 User Guide · fetched 2026-11-16 -->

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

