<!-- source: DeepWiki mcp.deepwiki.com · repo dscharrer/innoextract · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VERSION](VERSION)
- [cmake/CompileCheck.cmake](cmake/CompileCheck.cmake)
- [src/cli/debug.hpp](src/cli/debug.hpp)
- [src/cli/extract.cpp](src/cli/extract.cpp)
- [src/cli/extract.hpp](src/cli/extract.hpp)
- [src/cli/main.cpp](src/cli/main.cpp)
- [src/configure.hpp.in](src/configure.hpp.in)
- [src/util/endian.hpp](src/util/endian.hpp)

</details>



This document provides a comprehensive overview of the **innoextract** codebase, covering its architecture, core components, and processing pipeline. innoextract is a command-line tool designed to extract files from Inno Setup installers on non-Windows systems without requiring the actual installer to be executed.

The scope of this document includes the high-level system architecture, key processing flows, and the relationship between major components. For detailed information about specific subsystems, see the Command Line Interface ([2](#2)), Build System ([3](#3)), Core Processing Engine ([4](#4)), Stream Processing Pipeline ([5](#5)), Utility Systems ([6](#6)), Cryptography and Security ([7](#7)), and Advanced Features ([8](#8)).

## What is innoextract

innoextract is a cross-platform tool that unpacks installers created by Inno Setup versions 1.2.10 through 6.3.3, including modified variants used by GOG.com and other distributors. The tool operates by parsing the installer's binary structure, extracting embedded data streams, and reconstructing the original files without executing any installer logic.

The main executable is built from [src/cli/main.cpp:122-501]() which implements argument parsing and coordinates the extraction process through the `process_file` function defined in [src/cli/extract.cpp:914-1582]().

Sources: [README.md:1-8](), [VERSION:1-8](), [src/cli/main.cpp:1-501]()

## System Architecture

The innoextract codebase is organized into several interconnected subsystems that work together to parse, process, and extract data from Inno Setup installers.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "CLI Layer"
        main["main()<br/>src/cli/main.cpp"]
        extract["process_file()<br/>src/cli/extract.cpp"]
        debug["Debug Tools<br/>src/cli/debug.cpp"]
    end
    
    subgraph "Core Engine"
        offsets["loader::offsets<br/>src/loader/offsets.cpp"]
        version["setup::version<br/>src/setup/version.cpp"]
        info["setup::info<br/>src/setup/info.cpp"]
        header["setup::header<br/>src/setup/header.cpp"]
    end
    
    subgraph "Stream Pipeline"
        slice["stream::slice_reader<br/>src/stream/slice.cpp"]
        chunk["stream::chunk_reader<br/>src/stream/chunk.cpp"]
        block["stream::block_reader<br/>src/stream/block.cpp"]
        file["stream::file_reader<br/>src/stream/file.cpp"]
    end
    
    subgraph "Data Structures"
        fileentry["setup::file_entry<br/>src/setup/file.cpp"]
        direntry["setup::directory_entry<br/>src/setup/directory.cpp"]
        dataentry["setup::data_entry<br/>src/setup/data.cpp"]
    end
    
    subgraph "Utilities"
        console["util::console<br/>src/util/console.cpp"]
        encoding["util::encoding<br/>src/util/encoding.cpp"]
        checksum["crypto::checksum<br/>src/crypto/checksum.cpp"]
    end
    
    main --> extract
    extract --> offsets
    extract --> version
    offsets --> info
    version --> info
    info --> header
    info --> fileentry
    info --> direntry
    info --> dataentry
    
    extract --> slice
    slice --> chunk
    chunk --> block
    chunk --> file
    
    extract --> console
    extract --> encoding
    file --> checksum
```

This architecture separates concerns into distinct layers: the CLI handles user interaction, the Core Engine parses installer metadata, the Stream Pipeline processes compressed data, and utility systems provide cross-cutting functionality.

Sources: [src/cli/main.cpp:122-501](), [src/cli/extract.cpp:914-1582](), [src/loader/offsets.hpp:1-50](), [src/setup/info.hpp:1-100]()

### Processing Flow Pipeline

```mermaid
graph LR
    subgraph "Input Stage"
        installer["Inno Setup<br/>Installer File"]
        ifstream["util::ifstream<br/>File Reader"]
    end
    
    subgraph "Bootstrap Stage"
        loadoffsets["loader::offsets::load()<br/>Extract Header Locations"]
        parseversion["setup::version::load()<br/>Detect Inno Version"]
    end
    
    subgraph "Metadata Stage"
        parseinfo["setup::info::load()<br/>Parse Setup Structure"]
        filterentries["filter_entries()<br/>Apply User Filters"]
    end
    
    subgraph "Extraction Stage"
        slicereader["stream::slice_reader<br/>Multi-file Support"]
        chunkreader["stream::chunk_reader<br/>Decompression"]
        fileoutput["file_output<br/>Write Files"]
    end
    
    subgraph "Verification Stage"
        checksumverify["crypto::checksum<br/>Verify Integrity"]
        settimestamps["Set File Timestamps"]
    end
    
    installer --> ifstream
    ifstream --> loadoffsets
    loadoffsets --> parseversion
    parseversion --> parseinfo
    parseinfo --> filterentries
    filterentries --> slicereader
    slicereader --> chunkreader
    chunkreader --> fileoutput
    fileoutput --> checksumverify
    checksumverify --> settimestamps
```

The processing pipeline follows a linear flow from input validation through metadata extraction to file output. Each stage is implemented by specific classes that handle their respective responsibilities, with error handling and validation occurring at each transition point.

Sources: [src/cli/extract.cpp:937-957](), [src/cli/extract.cpp:988-1014](), [src/cli/extract.cpp:1016-1020](), [src/loader/offsets.cpp:1-200]()

## Key Components Overview

### Command Line Interface
The CLI system centers around `main()` in [src/cli/main.cpp:122-501]() which uses Boost.Program_options for argument parsing and delegates to `process_file()` for core functionality. The `extract_options` structure [src/cli/extract.hpp:49-118]() encapsulates all user preferences and operational parameters.

### Core Processing Engine
The engine begins with `loader::offsets` [src/loader/offsets.cpp:1-200]() to locate installer headers, followed by `setup::version` [src/setup/version.cpp:1-300]() for version detection, and `setup::info` [src/setup/info.cpp:1-500]() to parse the complete installer structure into typed data entries.

### Stream Processing Pipeline
Multi-layered stream processing handles compressed and encrypted data through `stream::slice_reader` for multi-file installers, `stream::chunk_reader` for decompression, and `stream::file_reader` for final file extraction. Each layer implements specific decompression algorithms (LZMA, ZLIB, BZIP2) and encryption schemes (ARC4, XChaCha20).

### Build System
The CMake-based build system [CMakeLists.txt:1-640]() provides extensive configuration options for dependencies, build types, and cross-platform compatibility. It includes automatic feature detection and optional dependency handling for maximum portability.

Sources: [src/cli/main.cpp:122-501](), [src/cli/extract.hpp:49-118](), [src/loader/offsets.cpp:1-200](), [src/stream/slice.cpp:1-300](), [CMakeLists.txt:1-640]()

---

