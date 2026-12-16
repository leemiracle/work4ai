# Page: Overview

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

# Page: What is innoextract

# What is innoextract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [VERSION](VERSION)
- [cmake/CXXVersionCheck.cmake](cmake/CXXVersionCheck.cmake)
- [cmake/VersionScript.cmake](cmake/VersionScript.cmake)
- [cmake/VersionString.cmake](cmake/VersionString.cmake)
- [doc/innoextract.1.in](doc/innoextract.1.in)
- [src/release.cpp.in](src/release.cpp.in)
- [src/release.hpp](src/release.hpp)

</details>



This document explains the purpose and capabilities of innoextract, a command-line tool for extracting files from Inno Setup installers. It covers the tool's scope, supported features, and provides an overview of its architecture and main components.

## Purpose and Scope

**innoextract** is a cross-platform command-line tool designed to extract files from installer executables created by Inno Setup without requiring Windows or Wine. It serves as a portable alternative to running Inno Setup installers on non-Windows systems, enabling users to access the contents of `.exe` installers directly.

Sources: [README.md:4-6](), [doc/innoextract.1.in:16-18]()

## Supported Inno Setup Versions

innoextract supports a comprehensive range of Inno Setup versions, making it compatible with installers spanning over two decades of development:

| Version Range | Support Status |
|---------------|----------------|
| **1.2.10 - 6.3.3** | Fully supported |
| **Modified variants** | Martijn Laan's My Inno Setup Extensions 1.3.10 to 3.0.6.1 |  
| **GOG.com installers** | Including GOG Galaxy support |
| **Game-specific** | Wadjet Eye Games, Arx Fatalis patches |

The tool automatically detects the Inno Setup version and adapts its parsing logic accordingly through the version detection system in [src/setup/version.cpp]().

Sources: [README.md:4](), [VERSION:3-4](), [CHANGELOG:3-6]()

## Core Capabilities

### File Extraction Operations

innoextract provides multiple operation modes accessible through its command-line interface:

```mermaid
graph TB
    CLI["CLI Entry Point<br/>main()"] --> Operations["Operation Modes"]
    
    Operations --> Extract["Extract Mode<br/>--extract"]
    Operations --> List["List Mode<br/>--list"]  
    Operations --> Test["Test Mode<br/>--test"]
    Operations --> Info["Info Mode<br/>--info"]
    
    Extract --> ExtractLogic["extract.cpp<br/>File Processing"]
    List --> ListFiles["File enumeration<br/>setup parsing"]
    Test --> Verify["Checksum verification<br/>crypto/checksum.cpp"]
    Info --> ShowInfo["Installer metadata<br/>setup/info structures"]
    
    ExtractLogic --> StreamPipeline["Stream Processing<br/>chunk.cpp, slice.cpp"]
    StreamPipeline --> FileOutput["File System Output<br/>util/time.cpp timestamps"]
```

Sources: [doc/innoextract.1.in:32-44](), [src/cli/main.cpp](), [src/cli/extract.cpp]()

### Advanced Features

**Multi-format Support**: Handles various compression algorithms (ZLIB, BZIP2, LZMA1/2) and encryption methods (ARC4, XChaCha20) through the stream processing pipeline.

**GOG Galaxy Integration**: Specialized support for GOG.com installers including file part reassembly and external `.bin` file processing.

**Language Filtering**: Extracts files for specific languages or language-independent files only.

**File Filtering**: Supports path-based inclusion/exclusion patterns and temporary file handling.

Sources: [CHANGELOG:42-43](), [CHANGELOG:76-82](), [doc/innoextract.1.in:65-69]()

## Architecture Overview

The innoextract system consists of several interconnected components that work together to process Inno Setup installers:

```mermaid
graph TD
    subgraph "User Interface Layer"
        MainCLI["main.cpp<br/>CLI Application"] 
        DebugUtils["debug.cpp<br/>Debug Utilities"]
    end
    
    subgraph "Core Processing"
        SetupParser["setup/version.cpp<br/>Version Detection"]
        LoaderSystem["loader/offsets.cpp<br/>File Loader"]
        ExtractEngine["cli/extract.cpp<br/>Extraction Logic"]
    end
    
    subgraph "Stream Processing"
        ChunkReader["stream/chunk.cpp<br/>Chunk Processing"]
        SliceManager["stream/slice.cpp<br/>Multi-file Support"]
        LZMADecomp["stream/lzma.cpp<br/>LZMA Decompression"]
    end
    
    subgraph "Utilities"
        ConsoleIO["util/console.cpp<br/>Terminal Output"]
        TextEncoding["util/encoding.cpp<br/>Character Conversion"]
        Crypto["crypto/checksum.cpp<br/>File Verification"]
    end
    
    MainCLI --> ExtractEngine
    ExtractEngine --> SetupParser
    ExtractEngine --> LoaderSystem
    LoaderSystem --> ChunkReader
    ChunkReader --> SliceManager
    ChunkReader --> LZMADecomp
    
    MainCLI --> ConsoleIO
    ExtractEngine --> TextEncoding
    ExtractEngine --> Crypto
    
    MainCLI --> DebugUtils
```

Sources: [src/cli/main.cpp](), [src/setup/version.cpp](), [src/stream/chunk.cpp](), [src/util/console.cpp]()

## Command-Line Interface

The tool operates through a comprehensive command-line interface with the following syntax patterns:

```bash
# Basic extraction
innoextract installer.exe

# List contents only  
innoextract --list installer.exe

# Extract with filtering
innoextract --language english --exclude-temp installer.exe

# GOG.com installer with external files
innoextract --gog installer.exe
```

The main entry point processes arguments and delegates to appropriate handlers based on the selected operation mode.

Sources: [doc/innoextract.1.in:7-14](), [README.md:98-103]()

## Data Processing Flow

innoextract follows a systematic approach to process installer files:

```mermaid
flowchart LR
    Input["Inno Setup<br/>Installer File"] --> OffsetExtract["loader/offsets.cpp<br/>Extract Bootstrap Data"]
    OffsetExtract --> VersionDetect["setup/version.cpp<br/>Detect Version"]
    VersionDetect --> HeaderParse["setup/header.cpp<br/>Parse Headers"]
    HeaderParse --> StreamProcess["stream/chunk.cpp<br/>Process Compressed Data"]
    StreamProcess --> FileExtract["cli/extract.cpp<br/>Extract Files"]
    FileExtract --> OutputFiles["File System<br/>Output Files"]
```

Sources: [src/loader/offsets.cpp](), [src/setup/version.cpp](), [src/stream/chunk.cpp]()

## Key Limitations

innoextract has several architectural limitations by design:

- **Component Filtering**: No support for extracting individual installer components
- **Script Execution**: Included scripts and conditional checks are not executed  
- **Variable Mapping**: Hard-coded mapping from Inno Setup variables to subdirectories
- **Naming Schemes**: Multi-file installers must follow standard `.bin` file naming conventions

These limitations reflect the tool's focus on file extraction rather than full installer emulation.

Sources: [README.md:111-118](), [doc/innoextract.1.in:349-356]()

## Version and Release Information

Version information is managed through a build-time configuration system that generates release metadata:

- **Version String**: Defined in [src/release.cpp.in:41]() as `innoextract_version[]`
- **Supported Versions**: Stored in [src/release.cpp.in:43]() as `innosetup_versions[]`  
- **Build System**: Automated through [cmake/VersionString.cmake]() and [cmake/VersionScript.cmake]()

The current development version is `1.10-dev` with support for Inno Setup versions 1.2.10 through 6.3.3.

Sources: [VERSION:1-4](), [src/release.hpp:29-45](), [src/release.cpp.in:39-49]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/debug.hpp](src/cli/debug.hpp)
- [src/cli/extract.cpp](src/cli/extract.cpp)
- [src/cli/extract.hpp](src/cli/extract.hpp)
- [src/cli/main.cpp](src/cli/main.cpp)
- [src/setup/header.cpp](src/setup/header.cpp)
- [src/setup/header.hpp](src/setup/header.hpp)
- [src/setup/version.cpp](src/setup/version.cpp)
- [src/stream/block.cpp](src/stream/block.cpp)
- [src/stream/block.hpp](src/stream/block.hpp)
- [src/stream/chunk.cpp](src/stream/chunk.cpp)
- [src/stream/chunk.hpp](src/stream/chunk.hpp)
- [src/stream/lzma.hpp](src/stream/lzma.hpp)

</details>



This document provides a high-level view of the innoextract system architecture, showing how the main components work together to extract files from Inno Setup installer archives. This covers the overall system design, data flow patterns, and key component relationships.

For specific CLI usage and command-line options, see [CLI Interface](#2). For detailed stream processing mechanisms, see [Stream Processing Pipeline](#5). For build configuration details, see [Build System](#3).

## System Architecture

The innoextract system follows a layered architecture with clear separation between the command-line interface, core processing engine, and utility infrastructure:

```mermaid
graph TB
    subgraph "User Interface Layer"
        main["main()<br/>src/cli/main.cpp"]
        extract_opts["extract_options<br/>src/cli/extract.hpp"]
    end
    
    subgraph "Core Processing Engine"
        process_file["process_file()<br/>src/cli/extract.cpp"]
        loader_offsets["loader::offsets<br/>src/loader/offsets.cpp"]
        setup_info["setup::info<br/>src/setup/info.cpp"]
        setup_version["setup::version<br/>src/setup/version.cpp"]
        setup_header["setup::header<br/>src/setup/header.cpp"]
    end
    
    subgraph "Stream Processing Pipeline"
        slice_reader["slice_reader<br/>src/stream/slice.cpp"]
        chunk_reader["chunk_reader<br/>src/stream/chunk.cpp"]
        block_reader["block_reader<br/>src/stream/block.cpp"]
        file_reader["file_reader<br/>src/stream/file.cpp"]
    end
    
    subgraph "Compression & Encryption"
        lzma_decompressor["inno_lzma1_decompressor<br/>src/stream/lzma.hpp"]
        arc4_crypter["inno_arc4_crypter<br/>src/stream/chunk.cpp"]
        xchacha20_crypter["inno_xchacha20_crypter<br/>src/stream/chunk.cpp"]
    end
    
    subgraph "Utility Infrastructure"
        console["console I/O<br/>src/util/console.cpp"]
        encoding["text encoding<br/>src/util/encoding.cpp"]
        crypto_checksum["crypto::checksum<br/>src/crypto/checksum.cpp"]
    end
    
    main --> extract_opts
    main --> process_file
    process_file --> loader_offsets
    process_file --> setup_info
    setup_info --> setup_version
    setup_info --> setup_header
    
    process_file --> slice_reader
    slice_reader --> chunk_reader
    chunk_reader --> block_reader
    chunk_reader --> file_reader
    
    chunk_reader --> lzma_decompressor
    chunk_reader --> arc4_crypter
    chunk_reader --> xchacha20_crypter
    
    process_file --> console
    setup_info --> encoding
    process_file --> crypto_checksum
```

Sources: [src/cli/main.cpp:1-501](), [src/cli/extract.cpp:1-1544](), [src/cli/extract.hpp:1-123](), [src/setup/version.cpp:1-432](), [src/setup/header.cpp:1-723](), [src/stream/chunk.cpp:1-243](), [src/stream/block.cpp:1-215]()

## Data Processing Pipeline

The system processes Inno Setup installer files through a well-defined pipeline that handles format detection, decompression, and file extraction:

```mermaid
graph LR
    subgraph "Input Phase"
        installer_file["Installer File<br/>.exe/.bin"]
        offsets_load["offsets.load()<br/>loader::offsets"]
        version_detect["version.load()<br/>setup::version"]
    end
    
    subgraph "Header Processing"
        info_load["info.load()<br/>setup::info"]
        header_parse["header.load()<br/>setup::header"]
        entries_parse["parse entries<br/>files, dirs, data"]
    end
    
    subgraph "Stream Processing"
        slice_seek["slice_reader.seek()<br/>multi-file support"]
        chunk_get["chunk_reader::get()<br/>decompression"]
        block_get["block_reader::get()<br/>header blocks"]
        file_extract["file extraction<br/>with filters"]
    end
    
    subgraph "Output Phase"
        file_output["file_output<br/>src/cli/extract.cpp"]
        checksum_verify["checksum verification<br/>crypto::hasher"]
        timestamp_set["timestamp setting<br/>util::time"]
    end
    
    installer_file --> offsets_load
    offsets_load --> version_detect
    version_detect --> info_load
    info_load --> header_parse
    header_parse --> entries_parse
    
    entries_parse --> slice_seek
    slice_seek --> chunk_get
    chunk_get --> block_get
    block_get --> file_extract
    
    file_extract --> file_output
    file_output --> checksum_verify
    checksum_verify --> timestamp_set
```

Sources: [src/cli/extract.cpp:914-957](), [src/setup/version.cpp:215-361](), [src/setup/header.cpp:146-567](), [src/stream/chunk.cpp:159-224](), [src/stream/block.cpp:153-212]()

## Core Component Breakdown

### Command Line Interface Layer

The CLI layer handles user interaction and configuration through the `main()` function and `extract_options` structure:

| Component | File | Key Classes/Functions | Purpose |
|-----------|------|----------------------|---------|
| Main Entry Point | `src/cli/main.cpp` | `main()`, `get_command()` | Argument parsing, option validation |
| Extraction Options | `src/cli/extract.hpp` | `extract_options`, `CollisionAction` | Configuration management |
| Core Processing | `src/cli/extract.cpp` | `process_file()`, `filter_entries()` | File processing orchestration |

Sources: [src/cli/main.cpp:122-501](), [src/cli/extract.hpp:49-118](), [src/cli/extract.cpp:914-1047]()

### Setup Format Engine

The setup format engine handles Inno Setup file format parsing and version detection:

```mermaid
graph TB
    subgraph "Version Detection"
        legacy_versions["legacy_versions[]<br/>known_legacy_version"]
        current_versions["versions[]<br/>known_version"] 
        version_load["version.load()<br/>setup::version"]
    end
    
    subgraph "Header Processing"
        header_load["header.load()<br/>setup::header"]
        load_flags["load_flags()<br/>header::flags"]
        stored_enums["stored_*_map<br/>enum mappings"]
    end
    
    subgraph "Data Structures"
        setup_info["setup::info<br/>master container"]
        file_entries["setup::file_entry<br/>file metadata"]
        data_entries["setup::data_entry<br/>compressed data"]
    end
    
    version_load --> header_load
    legacy_versions --> version_load
    current_versions --> version_load
    header_load --> load_flags
    header_load --> stored_enums
    
    header_load --> setup_info
    setup_info --> file_entries
    setup_info --> data_entries
```

Sources: [src/setup/version.cpp:56-189](), [src/setup/header.cpp:36-144](), [src/setup/header.cpp:569-723](), [src/setup/header.hpp:47-290]()

### Stream Processing Architecture

The stream processing system handles multi-file archives, compression, and encryption through a layered approach:

| Layer | Classes | Compression Support | Encryption Support |
|-------|---------|-------------------|-------------------|
| Slice | `slice_reader` | N/A | N/A |
| Chunk | `chunk_reader` | Zlib, BZip2, LZMA1/2 | ARC4_MD5, ARC4_SHA1, XChaCha20 |
| Block | `block_reader` | Zlib, LZMA1 | N/A |
| File | `file_reader` | EXE filters | N/A |

The `chunk_reader::get()` method demonstrates the layered filtering approach:

```mermaid
graph LR
    subgraph "Chunk Processing Chain"
        input["slice_reader<br/>input source"]
        decrypt["Decryption Filter<br/>inno_arc4_crypter<br/>inno_xchacha20_crypter"]
        decompress["Compression Filter<br/>zlib_decompressor<br/>inno_lzma1_decompressor"]
        restrict["restrict()<br/>size limiting"]
        output["boost::iostreams::chain<br/>filtered output"]
    end
    
    input --> decrypt
    decrypt --> decompress
    decompress --> restrict
    restrict --> output
```

Sources: [src/stream/chunk.cpp:159-224](), [src/stream/chunk.hpp:79-126](), [src/stream/block.cpp:153-212](), [src/stream/lzma.hpp:55-133]()

## Key Abstractions and Interfaces

### Processing Options and Configuration

The `extract_options` structure serves as the central configuration hub, controlling all aspects of the extraction process:

```mermaid
graph TB
    subgraph "extract_options Configuration"
        actions["Action Flags<br/>list, test, extract<br/>list_languages, gog_game_id"]
        filters["Content Filters<br/>extract_temp, language_only<br/>language, include[]"]
        output["Output Control<br/>output_dir, collisions<br/>preserve_file_times"]
        security["Security<br/>password, check_password<br/>extract_unknown"]
    end
    
    subgraph "Processing Flow"
        main_parse["main() parsing<br/>boost::program_options"]
        process_file_call["process_file() call<br/>with options"]
        filter_entries_call["filter_entries() call<br/>applies filters"]
    end
    
    main_parse --> actions
    main_parse --> filters  
    main_parse --> output
    main_parse --> security
    
    actions --> process_file_call
    filters --> filter_entries_call
    output --> process_file_call
    security --> process_file_call
```

Sources: [src/cli/extract.hpp:49-118](), [src/cli/main.cpp:213-446](), [src/cli/extract.cpp:740-898]()

### Error Handling Strategy

The system uses specialized exception types to handle different categories of errors:

| Exception Type | File | Purpose | Thrown By |
|----------------|------|---------|-----------|
| `format_error` | `src/cli/extract.hpp` | Setup file format issues | `process_file()` |
| `version_error` | `src/setup/version.hpp` | Unknown Inno Setup version | `version.load()` |
| `chunk_error` | `src/stream/chunk.hpp` | Chunk decompression/decryption | `chunk_reader::get()` |
| `block_error` | `src/stream/block.hpp` | Header block processing | `block_reader::get()` |

Sources: [src/cli/extract.hpp:38-40](), [src/cli/extract.cpp:458-469](), [src/stream/chunk.hpp:47-52](), [src/stream/block.hpp:42-46]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/debug.hpp](src/cli/debug.hpp)
- [src/cli/extract.cpp](src/cli/extract.cpp)
- [src/cli/extract.hpp](src/cli/extract.hpp)
- [src/cli/main.cpp](src/cli/main.cpp)

</details>



The Command Line Interface system provides the primary user-facing interface for innoextract, handling argument parsing, option validation, and orchestrating the extraction process. This system serves as the entry point and coordination layer between user input and the core processing engine.

For information about the core extraction algorithms and stream processing, see [Core Processing Engine](#4) and [Stream Processing Pipeline](#5). For details about console output and user interface utilities, see [Console I/O and User Interface](#6.1).

## Architecture Overview

The CLI system is organized around a main application flow that parses command-line arguments, validates options, and delegates to the extraction engine. The system supports multiple operation modes (extract, list, test, info) and provides extensive configuration options for customizing behavior.

### CLI System Components

```mermaid
graph TB
    subgraph "Entry Point"
        main["main()"]
        get_command["get_command()"]
        ExitValues["ExitValues enum"]
    end
    
    subgraph "Option Processing"
        po_desc["po::options_description"]
        po_variables["po::variables_map"]
        extract_opts["extract_options struct"]
    end
    
    subgraph "Output Functions"
        print_version["print_version()"]
        print_help["print_help()"] 
        print_license["print_license()"]
    end
    
    subgraph "Core Processing"
        process_file["process_file()"]
        filter_entries["filter_entries()"]
        print_file_info["print_file_info()"]
    end
    
    main --> get_command
    main --> po_desc
    po_desc --> po_variables
    po_variables --> extract_opts
    main --> print_version
    main --> print_help
    main --> print_license
    extract_opts --> process_file
    process_file --> filter_entries
    process_file --> print_file_info
```

Sources: [src/cli/main.cpp:122-501](), [src/cli/extract.hpp:49-118](), [src/cli/extract.cpp:914-1422]()

### Command Line Argument Categories

The CLI system organizes options into logical categories for better user experience and maintainability:

| Category | Purpose | Key Options |
|----------|---------|-------------|
| Generic | Basic help and version info | `--help`, `--version`, `--license` |
| Actions | Operation modes | `--extract`, `--list`, `--test`, `--info` |
| Modifiers | Extraction behavior | `--output-dir`, `--password`, `--collisions` |
| Filters | Content selection | `--language`, `--include`, `--exclude-temp` |
| Display | Output formatting | `--quiet`, `--silent`, `--color`, `--progress` |

Sources: [src/cli/main.cpp:124-194]()

## Main Application Flow

The main application follows a structured initialization and processing pattern:

### Application Initialization Flow

```mermaid
graph TD
    start["main() entry"] --> parse_args["Parse command line arguments"]
    parse_args --> validate["Validate options"]
    validate --> setup_output["Setup color/progress output"]
    setup_output --> check_help["Check for help/version requests"]
    check_help --> init_options["Initialize extract_options"]
    init_options --> process_loop["Process input files"]
    process_loop --> cleanup["Cleanup and exit"]
    
    parse_args --> parse_error["Parse error"]
    parse_error --> exit_user_error["Exit with ExitUserError"]
    
    process_loop --> file_error["File processing error"]
    file_error --> suggest_bug["Suggest bug report"]
    suggest_bug --> exit_data_error["Exit with ExitDataError"]
```

Sources: [src/cli/main.cpp:122-501]()

### Exit Status Handling

The application defines three exit status codes to communicate different types of failures:

```cpp
enum ExitValues {
    ExitSuccess = 0,      // Normal completion
    ExitUserError = 1,    // Invalid command line arguments
    ExitDataError = 2     // File processing errors
};
```

Sources: [src/cli/main.cpp:49-53]()

## Extract Options Structure

The `extract_options` struct serves as the central configuration object that controls all aspects of the extraction process:

### Option Categories and Dependencies

```mermaid
graph LR
    subgraph "Output Control"
        quiet["quiet"]
        silent["silent"] 
        warn_unused["warn_unused"]
    end
    
    subgraph "Operation Modes"
        list["list"]
        test["test"] 
        extract["extract"]
        list_languages["list_languages"]
        gog_game_id["gog_game_id"]
        show_password["show_password"]
    end
    
    subgraph "File Processing"
        preserve_file_times["preserve_file_times"]
        local_timestamps["local_timestamps"]
        extract_temp["extract_temp"]
        extract_unknown["extract_unknown"]
    end
    
    subgraph "Filtering"
        language["language"]
        language_only["language_only"]
        include["include[]"]
        collisions["collisions"]
    end
    
    subgraph "Security"
        password["password"]
        check_password["check_password"]
    end
    
    silent --> quiet
    extract --> preserve_file_times
    preserve_file_times --> local_timestamps
    password --> check_password
```

Sources: [src/cli/extract.hpp:49-118]()

## File Processing Pipeline

The core file processing occurs in the `process_file()` function, which coordinates multiple subsystems:

### Processing Stages

```mermaid
graph TD
    input["Input File"] --> validate_input["Validate file access"]
    validate_input --> load_offsets["Load file offsets"]
    load_offsets --> version_check["Check data version"]
    version_check --> load_info["Load setup info"]
    load_info --> filter_entries["Filter entries"]
    filter_entries --> create_output["Create output directories"]
    create_output --> process_chunks["Process chunks and files"]
    process_chunks --> verify_checksums["Verify checksums"]
    verify_checksums --> set_timestamps["Set file timestamps"]
    set_timestamps --> cleanup["Cleanup"]
    
    version_check --> data_version_only["Data version mode"]
    data_version_only --> exit_early["Exit early"]
    
    load_info --> debug_dump["Debug header dump"]
    debug_dump --> exit_early
```

Sources: [src/cli/extract.cpp:914-1422]()

### Entry Filtering System

The system implements sophisticated filtering to determine which files and directories to process:

```mermaid
graph LR
    subgraph "Input Entries"
        files["setup::file_entry[]"]
        directories["setup::directory_entry[]"]
    end
    
    subgraph "Filters"
        temp_filter["Temporary file filter"]
        lang_filter["Language filter"] 
        path_filter["Path inclusion filter"]
        collision_handler["Collision handler"]
    end
    
    subgraph "Output Collections"
        processed_files["FilesMap"]
        processed_dirs["DirectoriesMap"]
    end
    
    files --> temp_filter
    files --> lang_filter
    directories --> temp_filter
    directories --> lang_filter
    
    temp_filter --> path_filter
    lang_filter --> path_filter
    path_filter --> collision_handler
    
    collision_handler --> processed_files
    collision_handler --> processed_dirs
```

Sources: [src/cli/extract.cpp:740-898]()

## Collision Handling

The system provides multiple strategies for handling filename collisions:

### Collision Resolution Strategies

| Strategy | Enum Value | Behavior |
|----------|------------|----------|
| Overwrite | `OverwriteCollisions` | Replace existing files based on version/timestamp rules |
| Rename | `RenameCollisions` | Rename conflicting files with suffixes |
| Rename All | `RenameAllCollisions` | Rename all conflicting files, including first occurrence |
| Error | `ErrorOnCollisions` | Abort processing on any collision |

The collision handling logic includes version comparison, timestamp checking, and intelligent suffix generation:

```cpp
// Suffix generation uses component, language, and architecture info
if (!common_component && !file.components.empty()) {
    oss << '#' << file.components;
}
if (!common_language && !file.languages.empty()) {
    oss << '@' << file.languages;
}
```

Sources: [src/cli/extract.cpp:533-620](), [src/cli/extract.hpp:42-47]()

## Debug and Information Display

The CLI system provides extensive information display capabilities:

### Information Display Modes

```mermaid
graph TB
    subgraph "Info Display Functions"
        print_file_info["print_file_info()"]
        print_filter_info["print_filter_info()"]
        print_size_info["print_size_info()"]
        print_checksum_info["print_checksum_info()"]
    end
    
    subgraph "Debug Functions"
        print_offsets["print_offsets()"]
        print_info_debug["print_info()"]
        dump_headers["dump_headers()"]
    end
    
    subgraph "Output Formatting"
        color_support["Color output"]
        progress_bars["Progress bars"]
        quiet_modes["Quiet/silent modes"]
    end
    
    print_file_info --> print_filter_info
    print_file_info --> print_size_info
    print_file_info --> print_checksum_info
    print_file_info --> color_support
    print_file_info --> progress_bars
```

Sources: [src/cli/extract.cpp:318-730](), [src/cli/debug.hpp:35-47]()

The information display system supports multiple output formats and verbosity levels, with special handling for silent mode operations and structured data output for scripting use.

---

# Page: Main Application and Argument Parsing

# Main Application and Argument Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/debug.hpp](src/cli/debug.hpp)
- [src/cli/extract.cpp](src/cli/extract.cpp)
- [src/cli/extract.hpp](src/cli/extract.hpp)
- [src/cli/main.cpp](src/cli/main.cpp)

</details>



This document covers the main application entry point, command-line argument parsing, and configuration setup for innoextract. It details how the application processes command line arguments, validates options, and sets up the configuration before handing control to the extraction logic.

For information about the actual file extraction and processing logic, see [File Extraction and Processing Logic](#2.2). For debug utilities and diagnostic tools, see [Debug and Information Tools](#2.3).

## Application Entry Point and Control Flow

The main application entry point is implemented in [src/cli/main.cpp:122-501]() within the `main()` function. The application follows a structured flow from argument parsing through configuration setup to file processing.

```mermaid
flowchart TD
    main["main()"] --> parse_args["Parse Command Line Arguments"]
    parse_args --> validate["Validate and Process Options"]
    validate --> setup_config["Setup extract_options"]
    setup_config --> check_action["Check Primary Action"]
    
    check_action --> help_version{Help/Version/License?}
    help_version -->|Yes| print_info["Print Information & Exit"]
    help_version -->|No| check_files{Input Files Specified?}
    
    check_files -->|No| no_files["Print Error & Exit"]
    check_files -->|Yes| process_loop["Process Each Input File"]
    
    process_loop --> process_file["process_file()"]
    process_file --> done["Print Summary & Exit"]
    
    parse_args --> parse_error["Parse Error"]
    parse_error --> print_help_exit["Print Help & Exit"]
    
    process_file --> file_error["File Processing Error"]
    file_error --> error_handling["Error Handling & Logging"]
    error_handling --> done
```

**Sources:** [src/cli/main.cpp:122-501]()

## Exit Code Management

The application uses a structured exit code system defined by the `ExitValues` enum:

| Exit Code | Constant | Meaning |
|-----------|----------|---------|
| 0 | `ExitSuccess` | Successful completion |
| 1 | `ExitUserError` | User input error (invalid arguments, missing files) |
| 2 | `ExitDataError` | Data processing error (corrupt files, extraction failures) |

**Sources:** [src/cli/main.cpp:49-53]()

## Command Line Option Structure

The application organizes command-line options into logical groups using `boost::program_options`. Each group serves a specific purpose in the application's functionality.

```mermaid
graph TB
    subgraph "Command Line Options"
        generic["Generic Options<br/>--help, --version, --license"]
        action["Action Options<br/>--extract, --list, --test, --info"]
        modifiers["Modifier Options<br/>--output-dir, --password, --gog"]
        filter["Filter Options<br/>--exclude-temp, --language, --include"]
        io["Display Options<br/>--quiet, --silent, --color, --progress"]
        hidden["Hidden Options<br/>setup-files (positional)"]
    end
    
    subgraph "Option Processing"
        parser["boost::program_options Parser"]
        variables_map["po::variables_map"]
        extract_opts["extract_options Structure"]
    end
    
    generic --> parser
    action --> parser
    modifiers --> parser
    filter --> parser
    io --> parser
    hidden --> parser
    
    parser --> variables_map
    variables_map --> extract_opts
```

**Sources:** [src/cli/main.cpp:124-194]()

### Option Group Definitions

The main function defines six distinct option groups:

1. **Generic Options** [src/cli/main.cpp:124-129](): Basic application commands like help and version
2. **Action Options** [src/cli/main.cpp:131-147](): Primary operations (extract, list, test, info)
3. **Modifier Options** [src/cli/main.cpp:149-163](): Behavior modifiers (output directory, password, encoding)
4. **Filter Options** [src/cli/main.cpp:165-171](): File filtering (language, include patterns, temp files)
5. **Display Options** [src/cli/main.cpp:173-183](): Output formatting (quiet, color, progress)
6. **Hidden Options** [src/cli/main.cpp:185-188](): Positional arguments for input files

## Extract Options Configuration Structure

The `extract_options` structure serves as the central configuration container for the application. It consolidates all user preferences and operational parameters.

```mermaid
classDiagram
    class extract_options {
        +bool quiet
        +bool silent
        +bool warn_unused
        +bool list_sizes
        +bool list_checksums
        +bool data_version
        +bool list
        +bool test
        +bool extract
        +bool list_languages
        +bool gog_game_id
        +bool show_password
        +bool check_password
        +bool preserve_file_times
        +bool local_timestamps
        +bool gog
        +bool gog_galaxy
        +bool extract_unknown
        +bool extract_temp
        +bool language_only
        +string language
        +vector~string~ include
        +uint32_t codepage
        +filename_map filenames
        +CollisionAction collisions
        +string default_language
        +string password
        +filesystem_path output_dir
    }
    
    class CollisionAction {
        <<enumeration>>
        OverwriteCollisions
        RenameCollisions
        RenameAllCollisions
        ErrorOnCollisions
    }
    
    extract_options --> CollisionAction
```

**Sources:** [src/cli/extract.hpp:49-118]()

## Option Parsing and Validation Process

The argument parsing process follows a multi-stage approach with error handling and validation at each step.

### Parsing Stage

The application uses `boost::program_options::command_line_parser` to process arguments [src/cli/main.cpp:202-211]():

```cpp
po::store(po::command_line_parser(argc, argv).options(options_desc).positional(p).run(), options);
po::notify(options);
```

Parse errors result in immediate help display and exit with `ExitUserError`.

### Configuration Population

After successful parsing, the application populates the `extract_options` structure through a series of conditional checks and assignments:

1. **Verbosity Settings** [src/cli/main.cpp:215-225](): Silent, quiet, and debug flags
2. **Color and Progress Configuration** [src/cli/main.cpp:227-242](): Terminal output formatting
3. **Action Determination** [src/cli/main.cpp:256-285](): Primary operation mode selection
4. **File Processing Options** [src/cli/main.cpp:287-445](): Timestamps, collisions, passwords, filters

```mermaid
sequenceDiagram
    participant main as "main()"
    participant parser as "boost::program_options"
    participant options as "po::variables_map"
    participant config as "extract_options"
    
    main->>parser: Parse command line
    parser->>options: Store parsed options
    options->>main: Return variables_map
    
    main->>config: Set verbosity flags
    main->>config: Configure color/progress
    main->>config: Determine primary action
    main->>config: Set file processing options
    main->>config: Validate configuration
    
    main->>main: Check for required files
    main->>main: Call process_file() for each
```

**Sources:** [src/cli/main.cpp:213-445]()

## Special Option Handling

Several options require special processing logic:

### Password Handling

Password input supports both direct specification and file input [src/cli/main.cpp:383-421]():
- Validates mutual exclusivity of `--password` and `--password-file`
- Handles stdin input when password file is "-"
- Strips trailing newline characters from file input
- Validates password requirement for `--check-password` option

### Collision Resolution

File collision handling supports multiple strategies through the `CollisionAction` enum [src/cli/main.cpp:320-338]():
- `overwrite`: Replace existing files
- `rename`: Rename duplicates with suffixes
- `rename-all`: Rename all colliding files
- `error`: Abort on collision

### Action Logic

The application implements sophisticated action selection logic [src/cli/main.cpp:256-285]():
- Default action is extraction if no explicit action specified
- `--info` flag enables multiple information actions simultaneously
- Progress reporting disabled for non-extracting operations
- Implicit listing enabled for extract/test operations unless silent

## File Processing Handoff

After configuration setup, the main function iterates through input files and delegates to `process_file()` [src/cli/main.cpp:451-457]():

```cpp
BOOST_FOREACH(const std::string & file, files) {
    process_file(file, o);
}
```

The main function handles various exception types from file processing and provides appropriate error reporting and bug report suggestions for format errors.

**Sources:** [src/cli/main.cpp:447-500](), [src/cli/extract.hpp:120]()

---

# Page: File Extraction and Processing Logic

# File Extraction and Processing Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/debug.hpp](src/cli/debug.hpp)
- [src/cli/extract.cpp](src/cli/extract.cpp)
- [src/cli/extract.hpp](src/cli/extract.hpp)
- [src/cli/main.cpp](src/cli/main.cpp)

</details>



This document covers the core file extraction and processing logic that handles extracting, listing, and testing files from Inno Setup installers. This includes the main extraction pipeline, file filtering, collision handling, and the different extraction modes.

For information about the command-line argument parsing and application entry point, see [Main Application and Argument Parsing](#2.1). For details about the underlying stream processing and decompression, see [Stream Processing Pipeline](#5).

## Core Extraction Pipeline

The file extraction process follows a well-defined pipeline implemented in the `process_file` function. This pipeline handles all extraction modes (list, test, extract) through a unified processing flow.

### Main Processing Flow

```mermaid
flowchart TD
    A["process_file()"] --> B["File Validation"]
    B --> C["Load Offsets"]
    C --> D["Load Setup Info"]
    D --> E["Filter Entries"]
    E --> F["Create Output Dir"]
    F --> G["Process Directories"]
    G --> H["Group Files by Chunks"]
    H --> I["Process Each Chunk"]
    I --> J["Extract/List Files"]
    J --> K["Verify Checksums"]
    K --> L["Set Timestamps"]
    
    subgraph "Chunk Processing Loop"
        I --> M["Initialize Chunk Reader"]
        M --> N["Process Files in Chunk"]
        N --> O["Copy Data to Outputs"]
        O --> P["Update Progress"]
        P --> Q["Verify File Checksums"]
    end
```

**Sources:** [src/cli/extract.cpp:914-1422]()

### Extraction Options Configuration

The `extract_options` structure controls all aspects of the extraction process:

| Option Category | Key Options | Purpose |
|-----------------|-------------|---------|
| **Actions** | `list`, `test`, `extract` | Primary operation mode |
| **Filtering** | `language`, `include`, `extract_temp` | File selection criteria |
| **Output** | `output_dir`, `preserve_file_times` | Output configuration |
| **Collision Handling** | `collisions`, `default_language` | Duplicate file resolution |
| **Passwords** | `password`, `check_password` | Encrypted file access |

**Sources:** [src/cli/extract.hpp:49-118]()

## File Filtering and Selection

The extraction process includes sophisticated filtering to select which files and directories to process based on user criteria and installer constraints.

### Filter Processing Pipeline

```mermaid
flowchart LR
    A["Setup Entries"] --> B["Language Filter"]
    B --> C["Temporary File Filter"]  
    C --> D["Path Include Filter"]
    D --> E["Directory Dependency"]
    E --> F["Collision Detection"]
    F --> G["Processed Entries"]
    
    subgraph "filter_entries()"
        B --> H["expression_match()"]
        D --> I["path_filter.match()"]
        E --> J["insert_dirs()"]
        F --> K["handle_collision()"]
    end
```

**Sources:** [src/cli/extract.cpp:740-898]()

### Path Filtering Implementation

The `path_filter` class implements include pattern matching:

```mermaid
classDiagram
    class path_filter {
        -vector~Filter~ includes
        +path_filter(extract_options)
        +match(string path) bool
    }
    
    class Filter {
        +bool absolute
        +string pattern
    }
    
    path_filter --> Filter : contains
```

The filter supports both absolute paths (starting with `/`) and relative path components, converting patterns to lowercase for case-insensitive matching.

**Sources:** [src/cli/extract.cpp:276-316]()

## Collision Handling

When multiple files would extract to the same path, the system provides several collision resolution strategies implemented through the `CollisionAction` enum.

### Collision Resolution Strategies

```mermaid
flowchart TD
    A["File Collision Detected"] --> B{"Collision Action?"}
    B -->|OverwriteCollisions| C["Version/Timestamp Check"]
    B -->|RenameCollisions| D["Generate Unique Name"]  
    B -->|RenameAllCollisions| E["Always Rename"]
    B -->|ErrorOnCollisions| F["Throw Exception"]
    
    C --> G["handle_collision()"]
    G --> H{"Keep New File?"}
    H -->|Yes| I["Overwrite"]
    H -->|No| J["Skip"]
    
    D --> K["rename_collision()"]
    K --> L["Add Suffix (#component, @lang, $number)"]
    
    E --> K
```

**Sources:** [src/cli/extract.cpp:390-457](), [src/cli/extract.cpp:533-620]()

### Collision Metadata Analysis

The collision handler examines file metadata to make intelligent decisions:

- **Version Information**: Compares `file_version` fields when available
- **Timestamps**: Uses modification time for newer file detection  
- **File Attributes**: Handles read-only file overwrite prompts
- **Checksums**: Detects identical files to avoid redundant operations

**Sources:** [src/cli/extract.cpp:390-457]()

## Extraction Modes

The system supports multiple extraction modes that share the same core pipeline but differ in their output behavior.

### Mode Implementation Matrix

| Mode | File Listing | Data Extraction | Checksum Verification | Output Files |
|------|-------------|-----------------|---------------------|--------------|
| **List** | ✓ | ✗ | ✗ | ✗ |
| **Test** | ✓ | ✓ | ✓ | ✗ |
| **Extract** | ✓ | ✓ | ✓ | ✓ |

### Mode-Specific Processing

```mermaid
flowchart TD
    A["File Processing Loop"] --> B{"Extract Mode?"}
    B -->|List Only| C["Print File Info"]
    B -->|Test| D["Create Memory Output"]
    B -->|Extract| E["Create File Output"]
    
    C --> F["Continue to Next File"]
    D --> G["Read and Verify Data"]
    E --> H["Write to Disk"]
    
    G --> I["Checksum Validation"]
    H --> I
    I --> J["Set File Timestamps"]
```

**Sources:** [src/cli/extract.cpp:1183-1261]()

## Multi-Part File Processing

The system handles multi-part files where a single logical file spans multiple data entries in the installer.

### Multi-Part File Architecture

```mermaid
classDiagram
    class processed_file {
        -setup_file_entry* entry_
        -string path_
        +is_multipart() bool
        +additional_locations vector
    }
    
    class file_output {
        -fs_path path_
        -util_fstream stream_
        -crypto_hasher checksum_
        -uint64_t position_
        +write(data, size) bool
        +seek(position) void
        +is_complete() bool
    }
    
    class multi_part_outputs {
        <<ptr_map>>
        +find(processed_file*) file_output*
        +insert(processed_file*, file_output*)
    }
    
    processed_file --> file_output : creates
    multi_part_outputs --> file_output : manages
```

**Sources:** [src/cli/extract.cpp:100-109](), [src/cli/extract.cpp:126-274]()

### Multi-Part Assembly Process

1. **File Grouping**: Files with `additional_locations` are identified as multi-part
2. **Output Reuse**: The same `file_output` object handles all parts of a file
3. **Offset Management**: Each part writes to its correct offset within the file
4. **Completion Tracking**: Files are finalized only when all parts are written
5. **Checksum Calculation**: Full file checksum computed after assembly

**Sources:** [src/cli/extract.cpp:1094-1120](), [src/cli/extract.cpp:1295-1318]()

## Progress Tracking and Output

The extraction process provides detailed progress feedback and supports various output formatting options.

### Progress and Output Architecture

```mermaid
flowchart LR
    A["extract_progress"] --> B["Progress Bar"]
    A --> C["File Listing"]
    A --> D["Size Information"]
    A --> E["Checksum Display"]
    
    F["Console Output"] --> G["Color Formatting"]
    F --> H["Silent Mode"]
    F --> I["Quiet Mode"]
    
    B --> J["progress::update()"]
    C --> K["print_file_details()"]
```

The progress system tracks bytes processed across all files and provides real-time feedback during extraction operations.

**Sources:** [src/cli/extract.cpp:1154-1260](), [src/cli/extract.cpp:351-384]()

### Output File Management

The `file_output` class handles the complexity of writing to output files with proper error handling, seeking, and checksum calculation:

- **Stream Management**: Handles file opening, writing, and closing
- **Position Tracking**: Supports seeking for multi-part files
- **Checksum Integration**: Calculates checksums during write operations
- **Error Handling**: Provides detailed error messages for I/O failures

**Sources:** [src/cli/extract.cpp:126-274]()

---

# Page: Debug and Information Tools

# Debug and Information Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/debug.cpp](src/cli/debug.cpp)
- [src/setup/info.cpp](src/setup/info.cpp)
- [src/setup/info.hpp](src/setup/info.hpp)

</details>



This document covers the debugging utilities and information display functions used to analyze and troubleshoot Inno Setup installer files. These tools provide detailed insights into installer structure, setup entries, and raw header data for diagnostic purposes.

For information about the core file extraction process, see [File Extraction and Processing Logic](#2.2). For details about setup file parsing and data structures, see [Setup File Parsing and Version Detection](#4.1) and [Setup Data Structures](#4.3).

## Purpose and Functionality

The debug and information tools serve as diagnostic utilities that expose the internal structure of Inno Setup installers. They provide formatted output of parsed setup data, raw header dumps, and detailed analysis of installer components. These tools are essential for troubleshooting extraction issues, understanding installer formats, and developing support for new Inno Setup versions.

The debug system operates in three main modes:
- **Information Display**: Formatted presentation of parsed setup data
- **Header Dumping**: Raw binary dump of setup headers for analysis  
- **Offset Analysis**: Display of file structure and data locations

## Debug Tool Architecture

```mermaid
graph TD
    CLI["CLI Interface"] --> DEBUG["debug.cpp"]
    DEBUG --> PRINT_OFFSETS["print_offsets()"]
    DEBUG --> PRINT_INFO["print_info()"]
    DEBUG --> DUMP_HEADERS["dump_headers()"]
    
    SETUP_INFO["setup::info"] --> PRINT_INFO
    LOADER_OFFSETS["loader::offsets"] --> PRINT_OFFSETS
    LOADER_OFFSETS --> DUMP_HEADERS
    
    PRINT_INFO --> PRINT_HEADER["print_header()"]
    PRINT_INFO --> PRINT_ENTRIES["print_entries()"]
    PRINT_INFO --> PRINT_AUX["print_aux()"]
    
    PRINT_ENTRIES --> PRINT_ENTRY_LANG["print_entry(language_entry)"]
    PRINT_ENTRIES --> PRINT_ENTRY_FILE["print_entry(file_entry)"]
    PRINT_ENTRIES --> PRINT_ENTRY_REG["print_entry(registry_entry)"]
    PRINT_ENTRIES --> PRINT_ENTRY_OTHER["print_entry(other types)"]
    
    DUMP_HEADERS --> BLOCK_READER["stream::block_reader"]
    BLOCK_READER --> OUTPUT_FILES["headers0.bin / headers1.bin"]

classDef primary fill:#e1f5fe
classDef secondary fill:#f3e5f5
classDef output fill:#e8f5e8

class DEBUG,PRINT_INFO,DUMP_HEADERS,PRINT_OFFSETS primary
class PRINT_HEADER,PRINT_ENTRIES,PRINT_AUX secondary
class OUTPUT_FILES output
```

**Debug Tool Flow Diagram**

Sources: [src/cli/debug.cpp:21-662](), [src/cli/debug.hpp]()

## Information Display System

The information display system provides comprehensive formatting of parsed setup data through a hierarchy of print functions. The main entry point `print_info()` orchestrates the display of all setup components in a structured format.

### Core Display Functions

| Function | Purpose | Data Source |
|----------|---------|-------------|
| `print_info()` | Main information display coordinator | `setup::info` |
| `print_header()` | Setup header details and metadata | `setup::header` |
| `print_entries()` | Template function for entry collections | Various entry vectors |
| `print_aux()` | Auxiliary data (images, DLLs) | Wizard images, decompressor DLL |

### Entry Type Formatting

The debug system includes specialized formatters for each setup entry type:

```mermaid
graph LR
    PRINT_ENTRIES["print_entries<T>()"] --> LANG["print_entry(language_entry)"]
    PRINT_ENTRIES --> MSG["print_entry(message_entry)"]
    PRINT_ENTRIES --> PERM["print_entry(permission_entry)"]
    PRINT_ENTRIES --> TYPE["print_entry(type_entry)"]
    PRINT_ENTRIES --> COMP["print_entry(component_entry)"]
    PRINT_ENTRIES --> TASK["print_entry(task_entry)"]
    PRINT_ENTRIES --> DIR["print_entry(directory_entry)"]
    PRINT_ENTRIES --> FILE["print_entry(file_entry)"]
    PRINT_ENTRIES --> ICON["print_entry(icon_entry)"]
    PRINT_ENTRIES --> INI["print_entry(ini_entry)"]
    PRINT_ENTRIES --> REG["print_entry(registry_entry)"]
    PRINT_ENTRIES --> DEL["print_entry(delete_entry)"]
    PRINT_ENTRIES --> RUN["print_entry(run_entry)"]
    PRINT_ENTRIES --> DATA["print_entry(data_entry)"]

classDef entryType fill:#fff3e0
class LANG,MSG,PERM,TYPE,COMP,TASK,DIR,FILE,ICON,INI,REG,DEL,RUN,DATA entryType
```

**Entry Formatter Hierarchy**

Sources: [src/cli/debug.cpp:104-398](), [src/cli/debug.cpp:400-412]()

### Display Output Format

The debug output follows a consistent hierarchical structure:

1. **Header Information** - Basic installer metadata and configuration
2. **Entry Collections** - Organized by entry type (files, registry, etc.)
3. **Auxiliary Data** - Images, DLLs, and other embedded resources

Each entry displays relevant fields with conditional formatting that omits default or empty values using utility functions like `if_not_empty()`, `if_not_zero()`, and `if_not_equal()`.

Sources: [src/cli/debug.cpp:583-610](), [src/cli/debug.cpp:414-530]()

## Header Dumping Utilities

The header dumping system extracts raw binary setup headers for low-level analysis and debugging. This functionality is critical for understanding installer structure and developing support for new formats.

### Dump Process Flow

```mermaid
sequenceDiagram
    participant CLI as "CLI Interface"
    participant DUMP as "dump_headers()"
    participant VERSION as "setup::version"
    participant BLOCK as "block_reader"
    participant FILE as "Output Files"

    CLI->>DUMP: dump_headers(is, offsets, options)
    DUMP->>VERSION: Load version from header_offset
    
    loop For each header (primary, secondary)
        DUMP->>BLOCK: Create block_reader for version
        DUMP->>FILE: Create headers{i}.bin
        BLOCK->>FILE: Stream decompressed header data
    end
    
    Note over DUMP,FILE: Generates headers0.bin and headers1.bin
```

**Header Dumping Sequence**

The `dump_headers()` function performs the following operations:

1. **Version Detection** - Loads setup version from the header offset
2. **Stream Creation** - Creates block readers for decompressed header access  
3. **File Generation** - Outputs `headers0.bin` (primary) and `headers1.bin` (secondary)
4. **Error Handling** - Provides detailed error messages with version context

Sources: [src/cli/debug.cpp:612-661](), [src/cli/debug.cpp:652-660]()

## Offset Analysis and Display

The offset analysis system displays the file structure information parsed by the loader system, showing where different data segments are located within the installer file.

### Offset Information Display

The `print_offsets()` function presents loader offset data in a structured format:

```mermaid
graph TB
    OFFSETS["loader::offsets"] --> EXE_INFO["Executable Info"]
    OFFSETS --> MSG_OFFSET["Message Offset"]
    OFFSETS --> HEADER_OFFSET["Header Offset"]
    OFFSETS --> DATA_OFFSET["Data Offset"]
    
    EXE_INFO --> EXE_OFFSET["exe_offset"]
    EXE_INFO --> EXE_COMPRESSED["exe_compressed_size"]
    EXE_INFO --> EXE_UNCOMPRESSED["exe_uncompressed_size"]
    EXE_INFO --> EXE_CHECKSUM["exe_checksum"]
    
    classDef offset fill:#e3f2fd
    classDef detail fill:#f1f8e9
    
    class OFFSETS offset
    class EXE_OFFSET,EXE_COMPRESSED,EXE_UNCOMPRESSED,EXE_CHECKSUM,MSG_OFFSET,HEADER_OFFSET,DATA_OFFSET detail
```

**Offset Structure Display**

The display includes:
- **Executable Information** - Location, sizes, and checksum of embedded executable
- **Structure Offsets** - Positions of messages, headers, and data sections
- **Size Information** - Both compressed and uncompressed sizes where applicable

Sources: [src/cli/debug.cpp:61-80]()

## File Type Detection and Analysis

The debug system includes basic file type detection for embedded resources using magic number analysis:

### Magic Number Detection

The `guess_extension()` function identifies common file types within installer data:

| Magic Number | File Type | Usage |
|--------------|-----------|-------|
| `GIF89a`, `GIF87a` | GIF | Wizard images |
| `\xFF\xD8` | JPEG | Wizard images |
| `\x89PNG\r\n\x1A\n` | PNG | Wizard images |
| `%PDF` | PDF | Documentation |
| `MZ` | Executable/DLL | Decompressor DLL |
| `BM` | Bitmap | Images |

This detection helps identify the types of auxiliary data embedded in installers, particularly wizard images and helper DLLs.

Sources: [src/cli/debug.cpp:532-554](), [src/cli/debug.cpp:556-581]()

## Integration with Setup Data Structures

The debug tools operate on the parsed data structures from the setup parsing system, providing a bridge between raw installer data and human-readable information:

```mermaid
graph LR
    RAW_DATA["Raw Installer Data"] --> LOADER["Loader System"]
    LOADER --> SETUP_INFO["setup::info"]
    SETUP_INFO --> DEBUG_TOOLS["Debug Tools"]
    
    SETUP_INFO --> HEADER["setup::header"]
    SETUP_INFO --> ENTRIES["Entry Vectors"]
    SETUP_INFO --> AUX_DATA["Auxiliary Data"]
    
    DEBUG_TOOLS --> CONSOLE_OUTPUT["Console Output"]
    DEBUG_TOOLS --> FILE_OUTPUT["Header Dumps"]
    
    classDef data fill:#e1f5fe
    classDef processing fill:#f3e5f5
    classDef output fill:#e8f5e8
    
    class RAW_DATA,HEADER,ENTRIES,AUX_DATA data
    class LOADER,SETUP_INFO,DEBUG_TOOLS processing
    class CONSOLE_OUTPUT,FILE_OUTPUT output
```

**Debug System Integration**

Sources: [src/setup/info.hpp:57-161](), [src/cli/debug.cpp:583-610]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BuildType.cmake](cmake/BuildType.cmake)
- [cmake/CompileCheck.cmake](cmake/CompileCheck.cmake)
- [src/configure.hpp.in](src/configure.hpp.in)
- [src/stream/lzma.cpp](src/stream/lzma.cpp)
- [src/util/endian.hpp](src/util/endian.hpp)

</details>



This document covers the CMake-based build system used by innoextract, including configuration options, dependency management, build targets, and development tools integration. The build system provides cross-platform support and flexible configuration for different use cases from development to production builds.

For information about the core processing components that the build system compiles, see [Core Processing Engine](#4). For details about the command-line interface executable that is produced, see [Command Line Interface](#2).

## Build System Architecture

The innoextract build system is implemented using CMake with a modular architecture that separates concerns into specialized helper modules. The system supports multiple platforms, build configurations, and optional features through a comprehensive configuration system.

```mermaid
graph TB
    subgraph "Main Configuration"
        CMAKE_MAIN[CMakeLists.txt]
        VERSION_FILE[VERSION]
        CONFIGURE_IN[src/configure.hpp.in]
    end
    
    subgraph "CMake Modules"
        BUILD_TYPE[cmake/BuildType.cmake]
        COMPILE_CHECK[cmake/CompileCheck.cmake]
        CXX_VERSION[cmake/CXXVersionCheck.cmake]
        USE_STATIC[cmake/UseStaticLibs.cmake]
        STYLE_CHECK[cmake/StyleCheck.cmake]
        DOXYGEN_MOD[cmake/Doxygen.cmake]
        PRINT_CONFIG[cmake/PrintConfiguration.cmake]
        VERSION_STRING[cmake/VersionString.cmake]
    end
    
    subgraph "Build Outputs"
        INNO_EXE[innoextract executable]
        UNITTEST_EXE[unittest executable]
        MANPAGE[innoextract.1 manpage]
        DOCS[Doxygen documentation]
    end
    
    subgraph "Generated Files"
        CONFIGURE_HPP[configure.hpp]
        RELEASE_CPP[release.cpp]
        VERSION_MAN[innoextract.1]
    end
    
    CMAKE_MAIN --> BUILD_TYPE
    CMAKE_MAIN --> COMPILE_CHECK
    CMAKE_MAIN --> CXX_VERSION
    CMAKE_MAIN --> USE_STATIC
    CMAKE_MAIN --> STYLE_CHECK
    CMAKE_MAIN --> DOXYGEN_MOD
    CMAKE_MAIN --> PRINT_CONFIG
    CMAKE_MAIN --> VERSION_STRING
    
    VERSION_FILE --> CMAKE_MAIN
    CONFIGURE_IN --> CONFIGURE_HPP
    
    CMAKE_MAIN --> INNO_EXE
    CMAKE_MAIN --> UNITTEST_EXE
    CMAKE_MAIN --> MANPAGE
    DOXYGEN_MOD --> DOCS
    
    CMAKE_MAIN --> CONFIGURE_HPP
    VERSION_STRING --> RELEASE_CPP
    VERSION_STRING --> VERSION_MAN
```

Sources: [CMakeLists.txt:1-640](), [cmake/BuildType.cmake:1-443](), [cmake/CompileCheck.cmake:1-194]()

## Configuration Options and Feature Control

The build system provides extensive configuration through CMake options that control features, dependencies, and build behavior. These options are defined using a custom `suboption` macro that provides intelligent defaults based on build context.

### Core Feature Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_TESTS` | `OFF` (ON for CI/dev) | Build unit test executable |
| `BUILD_DECRYPTION` | `ON` | Include decryption support |
| `USE_LZMA` | `ON` | Enable LZMA decompression |
| `DEVELOPER` | `OFF` | Enable developer-friendly settings |
| `CONTINUOUS_INTEGRATION` | `OFF` | Enable CI-specific configurations |

### Static Linking Control

The system provides granular control over static vs dynamic linking:

```mermaid
graph LR
    subgraph "Static Linking Options"
        USE_STATIC[USE_STATIC_LIBS]
        LZMA_STATIC[LZMA_USE_STATIC_LIBS]
        ZLIB_STATIC[ZLIB_USE_STATIC_LIBS]
        BZIP2_STATIC[BZip2_USE_STATIC_LIBS]
        BOOST_STATIC[Boost_USE_STATIC_LIBS]
        ICONV_STATIC[iconv_USE_STATIC_LIBS]
    end
    
    USE_STATIC --> LZMA_STATIC
    USE_STATIC --> ZLIB_STATIC
    USE_STATIC --> BZIP2_STATIC
    USE_STATIC --> BOOST_STATIC
    USE_STATIC --> ICONV_STATIC
```

Sources: [CMakeLists.txt:80-89]()

### Build Configuration Detection

The system automatically detects platform capabilities and configures features accordingly:

```mermaid
graph TD
    subgraph "Platform Detection"
        WIN32_CHECK[WIN32 platform check]
        GLIBC_CHECK[GLIBC feature detection]
        MACOS_CHECK[macOS platform check]
    end
    
    subgraph "Feature Detection"
        SYMBOL_CHECK[CheckSymbolExists]
        BUILTIN_CHECK[check_builtin functions]
        CXX11_CHECK[C++11 feature detection]
    end
    
    subgraph "Generated Config"
        CONFIGURE_HPP_OUT[configure.hpp]
        FEATURE_DEFINES[Feature #defines]
    end
    
    WIN32_CHECK --> SYMBOL_CHECK
    GLIBC_CHECK --> SYMBOL_CHECK
    MACOS_CHECK --> SYMBOL_CHECK
    
    SYMBOL_CHECK --> BUILTIN_CHECK
    BUILTIN_CHECK --> CXX11_CHECK
    
    CXX11_CHECK --> CONFIGURE_HPP_OUT
    CONFIGURE_HPP_OUT --> FEATURE_DEFINES
```

Sources: [CMakeLists.txt:282-344](), [src/configure.hpp.in:1-50]()

## Compiler and Linker Configuration

The build system includes sophisticated compiler and linker configuration through the `BuildType.cmake` module, with support for multiple toolchains and optimization strategies.

### Compiler Flag Management

The system uses helper functions `add_cxxflag` and `add_ldflag` to safely test and apply compiler flags:

```mermaid
graph TB
    subgraph "Flag Testing Pipeline"
        CHECK_COMPILE[check_compile function]
        CHECK_FLAG[check_flag wrapper]
        ADD_CXXFLAG[add_cxxflag macro]
        ADD_LDFLAG[add_ldflag macro]
    end
    
    subgraph "Flag Categories"
        WARNING_FLAGS[Warning flags -Wall -Wextra etc]
        OPTIMIZATION_FLAGS[Optimization flags -O2 -flto etc]
        DEBUG_FLAGS[Debug flags -g3 -fsanitize etc]
        PLATFORM_FLAGS[Platform-specific flags]
    end
    
    CHECK_COMPILE --> CHECK_FLAG
    CHECK_FLAG --> ADD_CXXFLAG
    CHECK_FLAG --> ADD_LDFLAG
    
    ADD_CXXFLAG --> WARNING_FLAGS
    ADD_CXXFLAG --> OPTIMIZATION_FLAGS
    ADD_CXXFLAG --> DEBUG_FLAGS
    ADD_CXXFLAG --> PLATFORM_FLAGS
```

### Linker Selection

The build system includes intelligent linker selection with fallback logic:

| Linker | Conditions | Priority |
|--------|------------|----------|
| `mold` | Available, not ancient version | 1 |
| `lld` | Available, LLVM-compatible for LTO | 2 |
| `gold` | Available | 3 |
| `bfd` | Explicitly requested | 4 |

Sources: [cmake/BuildType.cmake:142-196](), [cmake/CompileCheck.cmake:24-194]()

## Dependency Management System

The build system manages both required and optional dependencies with sophisticated fallback mechanisms and static linking support.

### Required Dependencies

```mermaid
graph LR
    subgraph "Core Dependencies"
        BOOST[Boost Libraries]
        BOOST_COMPONENTS[iostreams filesystem date_time system program_options]
    end
    
    subgraph "Optional Dependencies"
        LZMA_LIB[LZMA Library]
        ZLIB_LIB[ZLIB Library]
        BZIP2_LIB[BZip2 Library]
        ICONV_LIB[iconv Library]
    end
    
    BOOST --> BOOST_COMPONENTS
    BOOST_COMPONENTS --> ZLIB_LIB
    BOOST_COMPONENTS --> BZIP2_LIB
    
    LZMA_LIB -.-> |optional| BOOST
    ICONV_LIB -.-> |optional| BOOST
```

### Dependency Resolution Logic

The system includes complex logic for resolving dependencies, particularly for compression libraries that may be provided by Boost or system packages:

```mermaid
flowchart TD
    START[Dependency Resolution Start]
    
    subgraph "Boost Integration Check"
        HAS_STATIC[Boost_HAS_STATIC_LIBS?]
        TRY_BOOST[Try Boost::zlib Boost::bzip2]
        BOOST_FOUND{Boost lib found?}
    end
    
    subgraph "System Package Check"
        FIND_PKG[find_package ZLIB BZip2]
        PKG_FOUND{System package found?}
    end
    
    subgraph "Static Linking"
        USE_STATIC_CHECK[use_static_libs]
        RESTORE_STATIC[use_static_libs_restore]
    end
    
    START --> HAS_STATIC
    HAS_STATIC --> |yes| USE_STATIC_CHECK
    USE_STATIC_CHECK --> TRY_BOOST
    TRY_BOOST --> BOOST_FOUND
    BOOST_FOUND --> |yes| RESTORE_STATIC
    BOOST_FOUND --> |no| FIND_PKG
    FIND_PKG --> PKG_FOUND
    PKG_FOUND --> |yes| RESTORE_STATIC
    RESTORE_STATIC --> START
```

Sources: [CMakeLists.txt:176-223](), [CMakeLists.txt:164-174]()

## Build Targets and Source Management

The build system defines multiple targets with conditional source inclusion based on feature availability.

### Primary Build Targets

| Target | Description | Conditional Build |
|--------|-------------|-------------------|
| `innoextract` | Main executable | Always built |
| `unittest` | Unit test executable | `BUILD_TESTS=ON` |
| `manpage` | Manual page generation | Always built |
| `style` | Code style checking | Always available |
| `doc` | Doxygen documentation | Always available |

### Conditional Source Compilation

The system uses a sophisticated source filtering mechanism through the `filter_list` function:

```mermaid
graph TB
    subgraph "Source Definitions"
        INNOEXTRACT_SOURCES[INNOEXTRACT_SOURCES list]
        UNITTEST_SOURCES[UNITTEST_SOURCES list]
        CONDITIONS[Conditional flags if DEBUG if INNOEXTRACT_HAVE_LZMA etc]
    end
    
    subgraph "Filtering Process"
        FILTER_LIST[filter_list function]
        ALL_INNO_SOURCES[ALL_INNOEXTRACT_SOURCES]
        ALL_UNIT_SOURCES[ALL_UNITTEST_SOURCES]
    end
    
    subgraph "Build Targets"
        INNO_TARGET[innoextract target]
        UNIT_TARGET[unittest target]
    end
    
    INNOEXTRACT_SOURCES --> FILTER_LIST
    UNITTEST_SOURCES --> FILTER_LIST
    CONDITIONS --> FILTER_LIST
    
    FILTER_LIST --> ALL_INNO_SOURCES
    FILTER_LIST --> ALL_UNIT_SOURCES
    
    ALL_INNO_SOURCES --> INNO_TARGET
    ALL_UNIT_SOURCES --> UNIT_TARGET
```

Sources: [CMakeLists.txt:355-502](), [CMakeLists.txt:525-532](), [CMakeLists.txt:536-574]()

## Development Tools Integration

The build system integrates multiple development tools for code quality, documentation, and testing.

### Code Quality Tools

```mermaid
graph LR
    subgraph "Style Checking"
        STYLE_CHECK_TARGET[style target]
        STYLE_CHECK_CMAKE[StyleCheck.cmake]
        SOURCE_GROUPS[CreateSourceGroups.cmake]
    end
    
    subgraph "Documentation"
        DOXYGEN_TARGET[doc target]
        DOXYGEN_CMAKE[Doxygen.cmake]
        DOXYFILE_IN[doc/Doxyfile.in]
    end
    
    subgraph "Testing"
        TEST_TARGET[check target]
        CTEST_INTEGRATION[enable_testing]
        RUN_TARGET[RUN_TARGET wrapper]
    end
    
    STYLE_CHECK_CMAKE --> STYLE_CHECK_TARGET
    SOURCE_GROUPS --> STYLE_CHECK_TARGET
    
    DOXYGEN_CMAKE --> DOXYGEN_TARGET
    DOXYFILE_IN --> DOXYGEN_TARGET
    
    CTEST_INTEGRATION --> TEST_TARGET
    RUN_TARGET --> TEST_TARGET
```

### Configuration Summary

The build system provides comprehensive configuration reporting through the `PrintConfiguration.cmake` module:

```mermaid
graph TD
    subgraph "Configuration Reporting"
        BUILD_TYPE_MSG[Build type message]
        FEATURE_STATUS[Feature status reporting]
        TIME_PRECISION[File time precision]
        CHARSET_CONV[Charset conversion method]
    end
    
    subgraph "Reported Features"
        DECRYPTION_STATUS[Decryption support status]
        LZMA_STATUS[LZMA decompression status]
        CONV_METHOD[iconv/Win32/builtin conversion]
        TIME_METHOD[nanoseconds/microseconds/seconds]
    end
    
    BUILD_TYPE_MSG --> FEATURE_STATUS
    FEATURE_STATUS --> DECRYPTION_STATUS
    FEATURE_STATUS --> LZMA_STATUS
    DECRYPTION_STATUS --> TIME_PRECISION
    LZMA_STATUS --> CHARSET_CONV
    TIME_PRECISION --> TIME_METHOD
    CHARSET_CONV --> CONV_METHOD
```

Sources: [CMakeLists.txt:579-582](), [CMakeLists.txt:586-618]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/CompileCheck.cmake](cmake/CompileCheck.cmake)
- [src/configure.hpp.in](src/configure.hpp.in)
- [src/util/endian.hpp](src/util/endian.hpp)

</details>



This document covers the CMake build configuration system for innoextract, including build options, feature detection, dependency management, and configuration header generation. The CMake configuration controls how the project is compiled, what features are enabled, and how dependencies are linked.

For information about compiler flags and build types, see [Build Types and Compiler Configuration](#3.2). For dependency discovery and library management, see [Dependencies and Library Management](#3.3).

## Configuration Options and Build Features

The CMake configuration provides extensive control over build features through a comprehensive set of options. The main configuration file defines both required and optional features that can be enabled or disabled based on system capabilities and user preferences.

### Core Build Options

The build system supports several operational modes controlled by high-level options:

```mermaid
graph TD
    subgraph "Build Mode Configuration"
        DEV["DEVELOPER Option"]
        CI["CONTINUOUS_INTEGRATION Option"]
        STRICT["STRICT_USE Option"]
    end
    
    subgraph "Component Selection"
        TESTS["BUILD_TESTS"]
        DECRYPT["BUILD_DECRYPTION"]
        LZMA["USE_LZMA"]
    end
    
    subgraph "Build Type Controls"
        DEBUG["DEBUG Option"]
        WARNINGS["SET_WARNING_FLAGS"]
        OPTIMIZATION["SET_OPTIMIZATION_FLAGS"]
        LTO["USE_LTO"]
        FASTLINK["FASTLINK"]
    end
    
    subgraph "Static Linking Controls"
        STATIC["USE_STATIC_LIBS"]
        LZMA_STATIC["LZMA_USE_STATIC_LIBS"]
        BOOST_STATIC["Boost_USE_STATIC_LIBS"]
        ZLIB_STATIC["ZLIB_USE_STATIC_LIBS"]
    end
    
    DEV --> TESTS
    CI --> TESTS
    CI --> STRICT
    DEV --> FASTLINK
    CI --> FASTLINK
    
    STATIC --> LZMA_STATIC
    STATIC --> BOOST_STATIC
    STATIC --> ZLIB_STATIC
```

**Core Build Options**
- `DEVELOPER`: Enables developer-friendly settings including tests and fast linking
- `CONTINUOUS_INTEGRATION`: Configures build for CI environments with strict dependency checking
- `BUILD_TESTS`: Controls whether unit tests are built and run
- `BUILD_DECRYPTION`: Enables cryptographic decryption support for encrypted installers

**Sources:** [CMakeLists.txt:30-39]()

### Platform Detection and Configuration

The build system automatically detects platform characteristics and adjusts configuration accordingly:

```mermaid
graph LR
    subgraph "Platform Detection"
        PLATFORM["Platform Detection"]
        MACOS["MACOS Variable"]
        WIN32["WIN32 Detection"]
    end
    
    subgraph "Platform-Specific Settings"
        WIN_STATIC["Windows Static Linking"]
        WIN_UNICODE["Windows Unicode Support"]
        WIN_API["Windows API Version"]
        GLIBC["GNU/Linux glibc Features"]
    end
    
    PLATFORM --> MACOS
    PLATFORM --> WIN32
    WIN32 --> WIN_STATIC
    WIN32 --> WIN_UNICODE
    WIN32 --> WIN_API
    PLATFORM --> GLIBC
```

**Sources:** [CMakeLists.txt:16-21](), [CMakeLists.txt:80-84](), [CMakeLists.txt:145-151]()

## Feature Detection System

The build system includes a comprehensive feature detection mechanism that probes for system capabilities and adjusts the build accordingly. This system uses custom CMake functions to test compiler support, library availability, and system functions.

### Compiler Feature Detection

The `CompileCheck.cmake` module provides functions for testing compiler and linker capabilities:

```mermaid
graph TB
    subgraph "Compile Check Functions"
        CHECK_COMPILE["check_compile()"]
        CHECK_FLAG["check_flag()"]
        CHECK_BUILTIN["check_builtin()"]
        ADD_CXXFLAG["add_cxxflag()"]
        ADD_LDFLAG["add_ldflag()"]
    end
    
    subgraph "Test Process"
        TEST_FILE["Generate Test File"]
        TRY_COMPILE["try_compile()"]
        CHECK_OUTPUT["Check Output for Warnings"]
        CACHE_RESULT["Cache Result"]
    end
    
    subgraph "Feature Categories"
        COMPILER_FLAGS["Compiler Flags"]
        LINKER_FLAGS["Linker Flags"]
        BUILTIN_FUNCS["Builtin Functions"]
        SYSTEM_FUNCS["System Functions"]
    end
    
    CHECK_COMPILE --> TEST_FILE
    TEST_FILE --> TRY_COMPILE
    TRY_COMPILE --> CHECK_OUTPUT
    CHECK_OUTPUT --> CACHE_RESULT
    
    CHECK_FLAG --> CHECK_COMPILE
    CHECK_BUILTIN --> CHECK_COMPILE
    ADD_CXXFLAG --> CHECK_FLAG
    ADD_LDFLAG --> CHECK_FLAG
    
    ADD_CXXFLAG --> COMPILER_FLAGS
    ADD_LDFLAG --> LINKER_FLAGS
    CHECK_BUILTIN --> BUILTIN_FUNCS
    CHECK_COMPILE --> SYSTEM_FUNCS
```

The feature detection system tests for various capabilities including:
- Compiler builtin functions like `__builtin_bswap32`
- System functions like `utimensat`, `timegm`, `isatty`
- C++11 features like `std::unique_ptr`, `alignof`
- Platform-specific APIs and libraries

**Sources:** [cmake/CompileCheck.cmake:24-120](), [CMakeLists.txt:324-343]()

### System Function Detection

The configuration probes for system-specific functions and capabilities:

```mermaid
graph TD
    subgraph "System Function Categories"
        CONSOLE["Console Functions"]
        TIME["Time Functions"]
        FILE["File Functions"]
        PROCESS["Process Functions"]
        ENDIAN["Endianness Functions"]
    end
    
    subgraph "Console Detection"
        ISATTY["isatty()"]
        IOCTL["ioctl()"]
    end
    
    subgraph "Time Detection"
        TIMEGM["timegm()"]
        GMTIME_R["gmtime_r()"]
        UTIMENSAT["utimensat()"]
        UTIMES["utimes()"]
    end
    
    subgraph "Process Detection"
        POSIX_SPAWN["posix_spawnp()"]
        FORK["fork()"]
        EXECVP["execvp()"]
        WAITPID["waitpid()"]
    end
    
    CONSOLE --> ISATTY
    CONSOLE --> IOCTL
    TIME --> TIMEGM
    TIME --> GMTIME_R
    TIME --> UTIMENSAT
    TIME --> UTIMES
    PROCESS --> POSIX_SPAWN
    PROCESS --> FORK
    PROCESS --> EXECVP
    PROCESS --> WAITPID
```

**Sources:** [CMakeLists.txt:284-322]()

## Configuration Header Generation

The build system generates a configuration header that makes detected features available to the source code through preprocessor definitions. This bridges the gap between CMake's feature detection and C++ code compilation.

### Configuration Template Processing

```mermaid
graph LR
    subgraph "Configuration Generation"
        TEMPLATE["configure.hpp.in"]
        CMAKE_VARS["CMake Variables"]
        CONFIGURE_FILE["configure_file()"]
        GENERATED["configure.hpp"]
    end
    
    subgraph "Feature Categories in Header"
        CONSOLE_DEFS["Console Function Defines"]
        TIME_DEFS["Time Function Defines"]
        FILE_DEFS["File Function Defines"]
        CXX_DEFS["C++ Feature Defines"]
        DEPENDENCY_DEFS["Dependency Defines"]
    end
    
    TEMPLATE --> CONFIGURE_FILE
    CMAKE_VARS --> CONFIGURE_FILE
    CONFIGURE_FILE --> GENERATED
    
    GENERATED --> CONSOLE_DEFS
    GENERATED --> TIME_DEFS
    GENERATED --> FILE_DEFS
    GENERATED --> CXX_DEFS
    GENERATED --> DEPENDENCY_DEFS
```

The configuration header defines macros using the `cmakedefine01` directive, which creates binary (0/1) definitions:

- `INNOEXTRACT_HAVE_ISATTY`: Console terminal detection capability
- `INNOEXTRACT_HAVE_UTIMENSAT`: High-precision file timestamp support
- `INNOEXTRACT_HAVE_LZMA`: LZMA decompression support
- `INNOEXTRACT_HAVE_DECRYPTION`: Cryptographic decryption support
- `INNOEXTRACT_HAVE_STD_UNIQUE_PTR`: C++11 smart pointer support

**Sources:** [src/configure.hpp.in:1-49](), [CMakeLists.txt:510]()

### Configuration Usage in Code

The generated configuration is used throughout the codebase to conditionally compile features:

```mermaid
graph TB
    subgraph "Configuration Usage Pattern"
        CONFIGURE_H["configure.hpp"]
        FEATURE_CHECK["#if INNOEXTRACT_HAVE_FEATURE"]
        CONDITIONAL_CODE["Conditional Implementation"]
        FALLBACK["Fallback Implementation"]
    end
    
    subgraph "Usage Examples"
        ENDIAN_USE["Endianness Detection"]
        CRYPTO_USE["Cryptography Features"]
        CONSOLE_USE["Console Operations"]
        TIME_USE["Time Functions"]
    end
    
    CONFIGURE_H --> FEATURE_CHECK
    FEATURE_CHECK --> CONDITIONAL_CODE
    FEATURE_CHECK --> FALLBACK
    
    CONFIGURE_H --> ENDIAN_USE
    CONFIGURE_H --> CRYPTO_USE
    CONFIGURE_H --> CONSOLE_USE
    CONFIGURE_H --> TIME_USE
```

**Sources:** [src/util/endian.hpp:32-36](), [src/util/endian.hpp:53-66]()

## Build Targets and Dependencies

The CMake configuration defines multiple build targets and manages their dependencies, including the main executable, tests, and development tools.

### Target Dependencies and Library Linking

```mermaid
graph TD
    subgraph "Main Targets"
        INNOEXTRACT_EXE["innoextract executable"]
        UNITTEST_EXE["unittest executable"]
        MANPAGE["manpage target"]
        STYLE["style target"]
        DOC["doc target"]
    end
    
    subgraph "Required Libraries"
        BOOST["Boost Libraries"]
        BOOST_IOSTREAMS["boost::iostreams"]
        BOOST_FILESYSTEM["boost::filesystem"]
        BOOST_PROGRAM_OPTIONS["boost::program_options"]
        BOOST_DATETIME["boost::date_time"]
        BOOST_SYSTEM["boost::system"]
    end
    
    subgraph "Optional Libraries"
        LZMA_LIB["LZMA Library"]
        ZLIB_LIB["ZLIB Library"]
        BZIP2_LIB["BZip2 Library"]
        ICONV_LIB["iconv Library"]
    end
    
    subgraph "Source Collections"
        INNOEXTRACT_SOURCES["INNOEXTRACT_SOURCES"]
        UNITTEST_SOURCES["UNITTEST_SOURCES"]
        FILTERED_SOURCES["filter_list()"]
    end
    
    INNOEXTRACT_EXE --> BOOST
    UNITTEST_EXE --> BOOST
    BOOST --> BOOST_IOSTREAMS
    BOOST --> BOOST_FILESYSTEM
    BOOST --> BOOST_PROGRAM_OPTIONS
    BOOST --> BOOST_DATETIME
    BOOST --> BOOST_SYSTEM
    
    INNOEXTRACT_EXE --> LZMA_LIB
    INNOEXTRACT_EXE --> ZLIB_LIB
    INNOEXTRACT_EXE --> BZIP2_LIB
    INNOEXTRACT_EXE --> ICONV_LIB
    
    INNOEXTRACT_SOURCES --> FILTERED_SOURCES
    UNITTEST_SOURCES --> FILTERED_SOURCES
    FILTERED_SOURCES --> INNOEXTRACT_EXE
    FILTERED_SOURCES --> UNITTEST_EXE
```

**Sources:** [CMakeLists.txt:176-183](), [CMakeLists.txt:526-527](), [CMakeLists.txt:545-546]()

### Conditional Source Compilation

The build system uses conditional compilation to include only relevant source files based on enabled features:

```mermaid
graph LR
    subgraph "Source Selection Logic"
        SOURCE_LIST["Source File Lists"]
        CONDITIONS["Conditional Flags"]
        FILTER_LIST["filter_list() Function"]
        FINAL_SOURCES["Final Source Collection"]
    end
    
    subgraph "Conditional Examples"
        DEBUG_SOURCES["Debug Sources if DEBUG"]
        CRYPTO_SOURCES["Crypto Sources if DECRYPTION"]
        LZMA_SOURCES["LZMA Sources if USE_LZMA"]
        WIN32_SOURCES["Windows Sources if WIN32"]
    end
    
    SOURCE_LIST --> CONDITIONS
    CONDITIONS --> FILTER_LIST
    FILTER_LIST --> FINAL_SOURCES
    
    CONDITIONS --> DEBUG_SOURCES
    CONDITIONS --> CRYPTO_SOURCES
    CONDITIONS --> LZMA_SOURCES
    CONDITIONS --> WIN32_SOURCES
```

Example conditional source entries:
- `src/cli/debug.cpp if DEBUG`: Debug utilities only in debug builds
- `src/crypto/arc4.cpp if INNOEXTRACT_HAVE_DECRYPTION`: Encryption only if enabled
- `src/stream/lzma.cpp if INNOEXTRACT_HAVE_LZMA`: LZMA support only if available
- `src/util/windows.cpp if WIN32`: Windows-specific code only on Windows

**Sources:** [CMakeLists.txt:355-482](), [CMakeLists.txt:500-501]()

## Version and Configuration Summary

The build system generates version information and provides a comprehensive configuration summary to help developers understand the current build settings.

### Version File Generation

```mermaid
graph TD
    subgraph "Version Generation"
        VERSION_FILE_INPUT["VERSION file"]
        LICENSE_FILE["LICENSE file"]
        GIT_INFO[".git directory"]
        VERSION_TEMPLATE["release.cpp.in"]
        GENERATED_VERSION["release.cpp"]
    end
    
    subgraph "Manual Page Generation"
        MAN_TEMPLATE["innoextract.1.in"]
        CHANGELOG["CHANGELOG file"]
        GENERATED_MAN["innoextract.1"]
    end
    
    VERSION_FILE_INPUT --> GENERATED_VERSION
    LICENSE_FILE --> GENERATED_VERSION
    GIT_INFO --> GENERATED_VERSION
    VERSION_TEMPLATE --> GENERATED_VERSION
    
    MAN_TEMPLATE --> GENERATED_MAN
    VERSION_FILE_INPUT --> GENERATED_MAN
    CHANGELOG --> GENERATED_MAN
```

The `version_file()` function processes template files and replaces placeholders with actual version information, git commit data, and build timestamps.

**Sources:** [CMakeLists.txt:512-521]()

### Build Configuration Summary

The CMake configuration concludes with a detailed summary of enabled features and detected capabilities:

```mermaid
graph TB
    subgraph "Configuration Summary Categories"
        BUILD_TYPE["Build Type Information"]
        FEATURES["Feature Status"]
        DEPENDENCIES["Dependency Status"]
        PRECISION["Time Precision"]
        ENCODING["Character Encoding"]
    end
    
    subgraph "Feature Status Display"
        DECRYPTION_STATUS["Decryption Support Status"]
        LZMA_STATUS["LZMA Decompression Status"]
        TIME_STATUS["File Time Precision"]
        CONV_STATUS["Charset Conversion Method"]
    end
    
    BUILD_TYPE --> FEATURES
    FEATURES --> DECRYPTION_STATUS
    FEATURES --> LZMA_STATUS
    DEPENDENCIES --> TIME_STATUS
    DEPENDENCIES --> CONV_STATUS
```

The summary uses the `print_configuration()` function to display the status of major features:
- **Decryption support**: enabled/disabled based on `BUILD_DECRYPTION`
- **LZMA decompression**: enabled/disabled based on `USE_LZMA` and library availability
- **File time precision**: nanoseconds/microseconds/seconds based on system capabilities
- **Charset conversion**: iconv/Win32/builtin based on available libraries

**Sources:** [CMakeLists.txt:586-618]()

---

# Page: Build Types and Compiler Configuration

# Build Types and Compiler Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [cmake/BuildType.cmake](cmake/BuildType.cmake)
- [src/stream/lzma.cpp](src/stream/lzma.cpp)

</details>



This document covers the compiler flag management, optimization settings, and build type configurations used in the innoextract build system. It focuses on the mechanisms for setting compiler-specific flags, warning levels, optimization modes, and debug configurations across different compilers and platforms.

For information about the main CMake configuration and build targets, see [CMake Configuration](#3.1). For dependency management, see [Dependencies and Library Management](#3.3).

## Build Configuration Overview

The build type and compiler configuration system is primarily implemented in `cmake/BuildType.cmake`, which provides a comprehensive framework for managing compiler flags across different build scenarios and compiler toolchains.

```mermaid
graph TD
    subgraph "Configuration Detection"
        LIBCXX_DETECT["_LIBCPP_VERSION Detection"]
        COMPILER_DETECT["Compiler ID Detection<br/>MSVC vs GCC/Clang"]
        VERSION_CHECK["Compiler Version Check"]
    end
    
    subgraph "Build Options"
        DEBUG_EXTRA["DEBUG_EXTRA Option"]
        SET_WARNING_FLAGS["SET_WARNING_FLAGS Option"]
        SET_NOISY_WARNING_FLAGS["SET_NOISY_WARNING_FLAGS Option"] 
        SET_OPTIMIZATION_FLAGS["SET_OPTIMIZATION_FLAGS Option"]
        WERROR["WERROR Option"]
        FASTLINK["FASTLINK Option"]
        USE_LTO["USE_LTO Option"]
    end
    
    subgraph "Compiler-Specific Configuration"
        MSVC_CONFIG["MSVC Configuration<br/>Visual Studio Flags"]
        GCC_CLANG_CONFIG["GCC/Clang Configuration<br/>GNU-style Flags"]
    end
    
    subgraph "Flag Categories"
        WARNING_FLAGS["Warning Flags"]
        OPTIMIZATION_FLAGS["Optimization Flags"]
        DEBUG_FLAGS["Debug Flags"]
        LINKER_FLAGS["Linker Flags"]
        SANITIZER_FLAGS["Sanitizer Flags"]
    end
    
    LIBCXX_DETECT --> MSVC_CONFIG
    LIBCXX_DETECT --> GCC_CLANG_CONFIG
    COMPILER_DETECT --> MSVC_CONFIG
    COMPILER_DETECT --> GCC_CLANG_CONFIG
    VERSION_CHECK --> MSVC_CONFIG
    VERSION_CHECK --> GCC_CLANG_CONFIG
    
    DEBUG_EXTRA --> DEBUG_FLAGS
    DEBUG_EXTRA --> SANITIZER_FLAGS
    SET_WARNING_FLAGS --> WARNING_FLAGS
    SET_OPTIMIZATION_FLAGS --> OPTIMIZATION_FLAGS
    WERROR --> WARNING_FLAGS
    FASTLINK --> LINKER_FLAGS
    USE_LTO --> OPTIMIZATION_FLAGS
    
    MSVC_CONFIG --> WARNING_FLAGS
    MSVC_CONFIG --> OPTIMIZATION_FLAGS
    MSVC_CONFIG --> DEBUG_FLAGS
    MSVC_CONFIG --> LINKER_FLAGS
    
    GCC_CLANG_CONFIG --> WARNING_FLAGS  
    GCC_CLANG_CONFIG --> OPTIMIZATION_FLAGS
    GCC_CLANG_CONFIG --> DEBUG_FLAGS
    GCC_CLANG_CONFIG --> LINKER_FLAGS
    GCC_CLANG_CONFIG --> SANITIZER_FLAGS
```

Sources: [cmake/BuildType.cmake:1-443]()

## Build Options and Feature Flags

The system provides several boolean options to control build behavior:

| Option | Default | Purpose |
|--------|---------|---------|
| `DEBUG_EXTRA` | OFF | Enable expensive debug options including sanitizers |
| `SET_WARNING_FLAGS` | ON | Adjust compiler warning flags |
| `SET_NOISY_WARNING_FLAGS` | OFF | Enable additional noisy compiler warnings |
| `SET_OPTIMIZATION_FLAGS` | ON | Adjust compiler optimization flags |
| `WERROR` | - | Treat warnings as errors |
| `FASTLINK` | - | Optimize for link speed in developer builds |
| `USE_LTO` | - | Enable Link Time Optimization |

These options control the application of different compiler flag categories and debugging features.

Sources: [cmake/BuildType.cmake:21-25]()

## Library Detection and Hardening

The system detects the C++ standard library implementation and configures appropriate hardening modes:

```mermaid
graph TD
    subgraph "Library Detection"
        CHECK_LIBCXX["check_cxx_symbol_exists<br/>_LIBCPP_VERSION"]
        IS_LIBCXX_VAR["IS_LIBCXX Variable"]
    end
    
    subgraph "Hardening Mode Detection"
        CHECK_HARDENING["_LIBCPP_HARDENING_MODE Check"]
        CHECK_HARDENED["_LIBCPP_ENABLE_HARDENED_MODE Check"] 
        CHECK_ASSERTIONS["_LIBCPP_ENABLE_ASSERTIONS Check"]
    end
    
    subgraph "Debug Configuration"
        DEBUG_EXTRA_MODE["DEBUG_EXTRA Mode<br/>Full Debug Hardening"]
        DEBUG_MODE["DEBUG Mode<br/>Standard Hardening"]
        RELEASE_MODE["Release Mode<br/>No Extra Hardening"]
    end
    
    subgraph "Library-Specific Settings"
        LIBCXX_SETTINGS["libc++ Settings<br/>_LIBCPP_* Defines"]
        LIBSTDCXX_SETTINGS["libstdc++ Settings<br/>_GLIBCXX_* Defines"]
    end
    
    CHECK_LIBCXX --> IS_LIBCXX_VAR
    IS_LIBCXX_VAR --> CHECK_HARDENING
    IS_LIBCXX_VAR --> CHECK_HARDENED
    IS_LIBCXX_VAR --> CHECK_ASSERTIONS
    
    CHECK_HARDENING --> DEBUG_EXTRA_MODE
    CHECK_HARDENED --> DEBUG_EXTRA_MODE  
    CHECK_ASSERTIONS --> DEBUG_EXTRA_MODE
    
    DEBUG_EXTRA_MODE --> LIBCXX_SETTINGS
    DEBUG_EXTRA_MODE --> LIBSTDCXX_SETTINGS
    DEBUG_MODE --> LIBCXX_SETTINGS
    DEBUG_MODE --> LIBSTDCXX_SETTINGS
    
    RELEASE_MODE --> LIBCXX_SETTINGS
```

The system supports different hardening modes based on the libc++ version:
- **libc++ 18+**: Uses `_LIBCPP_HARDENING_MODE` 
- **libc++ 17**: Uses `_LIBCPP_ENABLE_HARDENED_MODE`
- **libc++ 15-16**: Uses `_LIBCPP_ENABLE_ASSERTIONS`
- **Older libc++**: Uses `_LIBCPP_DEBUG`
- **libstdc++**: Uses `_GLIBCXX_DEBUG` and related flags

Sources: [cmake/BuildType.cmake:4-18](), [cmake/BuildType.cmake:358-394]()

## MSVC Compiler Configuration

For Microsoft Visual C++ compiler, the system configures specific optimization and warning settings:

### MSVC Optimization Features

```mermaid
graph LR
    subgraph "MSVC LTO Configuration"
        USE_LTO_CHECK["USE_LTO Check"]
        GL_FLAG["/GL Compile Flag"]
        LTCG_FLAGS["/LTCG Link Flags<br/>EXE, SHARED, STATIC"]
    end
    
    subgraph "MSVC Link Optimization"
        FASTLINK_CHECK["FASTLINK Check"]
        DEBUG_FASTLINK["/DEBUG:FASTLINK"]
        OPT_FLAGS["/OPT:REF /OPT:ICF<br/>Symbol Optimization"]
    end
    
    subgraph "MSVC Optimization Flags"
        EXCEPTION_HANDLING["/EHsc Exception Handling"]
        OPTIMIZATION_FLAGS["/Ox /Oi /Os<br/>Speed Optimization"]
    end
    
    USE_LTO_CHECK --> GL_FLAG
    USE_LTO_CHECK --> LTCG_FLAGS
    
    FASTLINK_CHECK --> DEBUG_FASTLINK
    FASTLINK_CHECK --> OPT_FLAGS
    
    GL_FLAG --> EXCEPTION_HANDLING
    LTCG_FLAGS --> OPTIMIZATION_FLAGS
```

The MSVC configuration includes:
- **Link Time Optimization**: `/GL` for compilation, `/LTCG` for linking
- **Fast Linking**: `/DEBUG:FASTLINK` for developer builds
- **Symbol Optimization**: `/OPT:REF` and `/OPT:ICF` for release builds
- **Exception Handling**: `/EHsc` for standard C++ exceptions

### MSVC Warning Management

The system disables specific noisy warnings while maintaining code quality:

| Warning | Code | Description |
|---------|------|-------------|
| C4244 | `/wd4244` | Conversion with possible loss of data |
| C4245 | `/wd4245` | Signed/unsigned mismatch |
| C4456-4459 | `/wd445[6-9]` | Variable name hiding warnings |
| C4127 | `/wd4127` | Conditional expression is constant |
| C4250 | `/wd4250` | Inheritance via dominance (pre-VS2015) |

Sources: [cmake/BuildType.cmake:26-139]()

## GCC/Clang Compiler Configuration

For GNU GCC and LLVM Clang compilers, the system provides comprehensive linker selection and flag management:

### Linker Selection System

```mermaid
graph TD
    subgraph "Linker Selection Priority"
        USE_LD_OPTION["USE_LD Option<br/>mold, lld, gold, bfd, best"]
    end
    
    subgraph "Mold Linker"
        MOLD_CHECK["Mold Version Check<br/>Avoid versions 0-1.*"]
        MOLD_FLAG["-fuse-ld=mold"]
        MOLD_RESULT["linker_used = mold"]
    end
    
    subgraph "LLD Linker"  
        LLD_CHECK["LLD Version Check<br/>Avoid versions 0-8.*"]
        CLANG_CHECK["Clang Version Check<br/>Avoid versions < 9"]
        LLD_FLAG["-fuse-ld=lld"]
        LLD_RESULT["linker_used = lld"]
    end
    
    subgraph "Gold Linker"
        GOLD_FLAG["-fuse-ld=gold"]
        GOLD_RESULT["linker_used = gold"]
    end
    
    subgraph "BFD Linker"
        BFD_FLAG["-fuse-ld=bfd"]
        BFD_RESULT["linker_used = bfd"]
    end
    
    USE_LD_OPTION --> MOLD_CHECK
    MOLD_CHECK --> MOLD_FLAG
    MOLD_FLAG --> MOLD_RESULT
    
    USE_LD_OPTION --> LLD_CHECK
    LLD_CHECK --> CLANG_CHECK
    CLANG_CHECK --> LLD_FLAG
    LLD_FLAG --> LLD_RESULT
    
    USE_LD_OPTION --> GOLD_FLAG
    GOLD_FLAG --> GOLD_RESULT
    
    USE_LD_OPTION --> BFD_FLAG
    BFD_FLAG --> BFD_RESULT
```

The linker selection prioritizes modern, fast linkers:
1. **mold**: Fastest linker, but avoids unstable versions 0-1.*
2. **lld**: Fast LLVM linker, requires version 9+ and works best with Clang
3. **gold**: Traditional fast linker
4. **bfd**: Default GNU linker fallback

### GCC/Clang Warning Configuration

The system enables comprehensive warning coverage with compiler-specific handling:

```mermaid
graph TD
    subgraph "Base Warning Flags" 
        WALL["-Wall"]
        WEXTRA["-Wextra"]
    end
    
    subgraph "Conversion Warnings"
        WCONVERSION["-Wconversion"]
        WSIGN_CONVERSION["-Wsign-conversion"]
        WLITERAL_CONVERSION["-Wliteral-conversion"]
        WBOOL_CONVERSIONS["-Wbool-conversions"]
    end
    
    subgraph "Code Quality Warnings"
        WCAST_QUAL["-Wcast-qual"]
        WOVERFLOW["-Woverflow"]
        WUNDEF["-Wundef"]
        WVLA["-Wvla"]
        WPOINTER_ARITH["-Wpointer-arith"]
    end
    
    subgraph "Modern C++ Warnings"
        WNOEXCEPT["-Wnoexcept"]
        WOVERLOADED_VIRTUAL["-Woverloaded-virtual"]
        WPESSIMIZING_MOVE["-Wpessimizing-move"]
        WEXTRA_SEMI["-Wextra-semi"]
    end
    
    subgraph "Conditional Warnings"
        WSHADOW["-Wshadow<br/>Version/Compiler Dependent"]
        WOLD_STYLE_CAST["-Wold-style-cast<br/>GCC 4.8+ Only"]
    end
    
    WALL --> WCONVERSION
    WEXTRA --> WSIGN_CONVERSION
    
    WCONVERSION --> WCAST_QUAL
    WSIGN_CONVERSION --> WOVERFLOW
    
    WCAST_QUAL --> WNOEXCEPT
    WOVERFLOW --> WOVERLOADED_VIRTUAL
```

Sources: [cmake/BuildType.cmake:142-443]()

## Debug and Development Features

### Debug Extra Configuration

When `DEBUG_EXTRA` is enabled, the system activates comprehensive debugging and safety features:

| Feature Category | Flags | Purpose |
|------------------|-------|---------|
| **Integer Safety** | `-ftrapv` | Trap on signed integer overflow |
| **Bounds Checking** | `-fbounds-checking`, `-fcatch-undefined-behavior` | Runtime bounds validation |
| **Stack Protection** | `-fstack-protector-all` | Stack smashing protection |
| **Memory Sanitizers** | `-fsanitize=address`, `-fsanitize=leak` | Memory error detection |
| **Undefined Behavior** | `-fsanitize=undefined` | Undefined behavior detection |

### Fast Linking for Development

The `FASTLINK` option optimizes build times for development:

```mermaid
graph LR
    subgraph "Fast Link Configuration"
        FASTLINK_OPTION["FASTLINK Option"]
        LINKER_CHECK["Check linker_used<br/>mold or lld"]
        SPLIT_DWARF["-gsplit-dwarf<br/>-gdwarf-4"]
        FAST_LINKERS["mold/lld<br/>Already Fast"]
    end
    
    FASTLINK_OPTION --> LINKER_CHECK
    LINKER_CHECK --> SPLIT_DWARF
    LINKER_CHECK --> FAST_LINKERS
```

For slower linkers (gold, bfd), it enables `-gsplit-dwarf` to separate debug information, but modern linkers (mold, lld) are already fast enough without this optimization.

Sources: [cmake/BuildType.cmake:207-224](), [cmake/BuildType.cmake:349-394]()

## Optimization Settings

### Build Type-Specific Optimization

The system configures optimization levels based on `CMAKE_BUILD_TYPE`:

| Build Type | Debug Flags | Optimization Flags | Purpose |
|------------|-------------|-------------------|---------|
| **Debug** | `-g3` | `-Og` or `-O0` | Maximum debug info, minimal optimization |
| **Release** | `-g2` | `-ffast-math` | Some debug info, full optimization |

### Link-Time Optimization

```mermaid
graph TD
    subgraph "LTO Configuration"
        USE_LTO_CHECK["USE_LTO Check"]
        AUTO_LTO["-flto=auto<br/>Parallel LTO"]
        FALLBACK_LTO["-flto<br/>Standard LTO"]
        LINKER_PLUGIN["-fuse-linker-plugin<br/>Link-time optimization"]
    end
    
    subgraph "Symbol Optimization"
        GC_SECTIONS["-Wl,--gc-sections<br/>Remove unused sections"]
        ICF_ALL["-Wl,--icf=all<br/>Identical code folding"]
        MERGE_CONSTANTS["-fmerge-all-constants<br/>Merge constant data"]
    end
    
    USE_LTO_CHECK --> AUTO_LTO
    AUTO_LTO --> FALLBACK_LTO
    FALLBACK_LTO --> LINKER_PLUGIN
    
    LINKER_PLUGIN --> GC_SECTIONS
    GC_SECTIONS --> ICF_ALL
    ICF_ALL --> MERGE_CONSTANTS
```

The optimization system includes both compile-time LTO and link-time symbol optimization for maximum performance in release builds.

Sources: [cmake/BuildType.cmake:198-441]()

---

# Page: Dependencies and Library Management

# Dependencies and Library Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/FindLZMA.cmake](cmake/FindLZMA.cmake)
- [cmake/Findiconv.cmake](cmake/Findiconv.cmake)
- [cmake/UseStaticLibs.cmake](cmake/UseStaticLibs.cmake)

</details>



This document covers the CMake-based dependency discovery and library management system used by innoextract. The system provides flexible control over static versus dynamic linking and implements custom find modules for external libraries required by the application.

For information about the main CMake configuration and build targets, see [CMake Configuration](#3.1). For compiler-specific settings and build types, see [Build Types and Compiler Configuration](#3.2).

## Dependency Management Architecture

The innoextract build system employs a modular approach to dependency management, with specialized CMake find modules for each external library and a centralized utility system for controlling linking preferences.

### Dependency Discovery Flow

```mermaid
graph TD
    MainCMake["CMakeLists.txt"] --> FindModules["Find Modules"]
    FindModules --> StaticLibUtil["UseStaticLibs.cmake"]
    
    subgraph "Find Modules"
        FindLZMA["FindLZMA.cmake"]
        FindIconv["Findiconv.cmake"]
    end
    
    subgraph "Discovery Process"
        CheckStatic["Check Static Preference"]
        FindHeaders["Find Include Directories"]
        FindLibs["Find Library Files"]
        SetDefs["Set Compile Definitions"]
    end
    
    subgraph "Platform Handling"
        PkgConfig["pkg-config (Unix)"]
        AppleSpecial["macOS Special Paths"]
        Win32Defs["Windows Static Definitions"]
    end
    
    StaticLibUtil --> CheckStatic
    CheckStatic --> FindHeaders
    FindHeaders --> FindLibs
    FindLibs --> SetDefs
    
    FindLZMA --> PkgConfig
    FindIconv --> AppleSpecial
    SetDefs --> Win32Defs
    
    SetDefs --> CMakeVars["CMAKE Variables"]
    CMakeVars --> BuildTargets["Build Targets"]
```

**Sources:** [cmake/FindLZMA.cmake:1-92](), [cmake/Findiconv.cmake:1-103](), [cmake/UseStaticLibs.cmake:1-69]()

### Core Dependencies

The system manages two primary external dependencies:

| Dependency | Purpose | Find Module | Key Variables |
|------------|---------|-------------|---------------|
| **LZMA** | Data decompression for Inno Setup files | `FindLZMA.cmake` | `LZMA_LIBRARIES`, `LZMA_INCLUDE_DIR` |
| **iconv** | Character encoding conversion | `Findiconv.cmake` | `iconv_LIBRARIES`, `iconv_INCLUDE_DIR` |

## Static vs Dynamic Linking Control

The `UseStaticLibs.cmake` module provides centralized control over library linking preferences through a set of macros that modify CMake's library discovery behavior.

### UseStaticLibs Implementation

```mermaid
graph LR
    UserOption["Library_USE_STATIC_LIBS"] --> UseStaticMacro["use_static_libs(ID)"]
    UseStaticMacro --> ModifySuffixes["Modify CMAKE_FIND_LIBRARY_SUFFIXES"]
    ModifySuffixes --> FindLibrary["find_library() calls"]
    FindLibrary --> RestoreMacro["use_static_libs_restore()"]
    RestoreMacro --> OriginalSuffixes["Restore Original Suffixes"]
    
    subgraph "Platform Suffixes"
        WindowsSuffixes["Windows: _a.lib .lib .a"]
        UnixSuffixes["Unix: .a"]
    end
    
    ModifySuffixes --> WindowsSuffixes
    ModifySuffixes --> UnixSuffixes
```

**Sources:** [cmake/UseStaticLibs.cmake:20-46]()

The `use_static_libs` macro modifies the `CMAKE_FIND_LIBRARY_SUFFIXES` variable to prioritize static library extensions:

- **Windows**: `_a.lib`, `.lib`, `.a`
- **Unix/Linux**: `.a`

The `has_static_libs` macro provides detection of whether static libraries are actually being used, with platform-specific logic for Windows import libraries versus true static libraries [cmake/UseStaticLibs.cmake:48-68]().

## LZMA Dependency Module

The LZMA find module handles discovery of the liblzma library from the xz-utils package, which is essential for decompressing Inno Setup data streams.

### LZMA Discovery Process

```mermaid
graph TD
    PkgCheck["pkg_check_modules(_PC_LZMA liblzma)"] --> StaticLoop["Static/Dynamic Loop"]
    StaticLoop --> UseStatic["use_static_libs(LZMA _PC_LZMA)"]
    UseStatic --> FindHeader["find_path(LZMA_INCLUDE_DIR lzma.h)"]
    FindHeader --> FindLib["find_library(LZMA_LIBRARY lzma liblzma)"]
    FindLib --> Restore["use_static_libs_restore()"]
    Restore --> SetDefs["Set LZMA_DEFINITIONS"]
    SetDefs --> HandleArgs["find_package_handle_standard_args()"]
    
    subgraph "Platform Definitions"
        Win32Static["-DLZMA_API_STATIC"]
    end
    
    SetDefs --> Win32Static
```

**Sources:** [cmake/FindLZMA.cmake:38-91]()

Key features of the LZMA module:
- **pkg-config integration**: Uses `pkg_check_modules` on Unix systems for automatic library detection [cmake/FindLZMA.cmake:38-41]()
- **Static linking support**: Controlled via `LZMA_USE_STATIC_LIBS` variable
- **Windows static definitions**: Sets `-DLZMA_API_STATIC` for static builds [cmake/FindLZMA.cmake:79-82]()

## iconv Dependency Module

The iconv module handles character encoding conversion library discovery, with special handling for macOS installations and optional library requirements.

### iconv Discovery Features

```mermaid
graph TD
    StaticLoop["Static/Dynamic Loop"] --> AppleCheck["Apple Platform Check"]
    AppleCheck --> LocalPath["Search /opt/local/include First"]
    LocalPath --> FindHeader["find_path(iconv_INCLUDE_DIR iconv.h)"]
    FindHeader --> BaseDir["Calculate Base Directory"]
    BaseDir --> FindLib["find_library(iconv_LIBRARY iconv libiconv)"]
    FindLib --> SetDefs["Set iconv_DEFINITIONS"]
    
    subgraph "Apple-specific"
        MacPortsPref["Prefer MacPorts/Homebrew"]
        SystemFallback["Fallback to System"]
    end
    
    subgraph "Windows Static"
        StaticDefs["-DLIBICONV_STATIC -DUSING_STATIC_LIBICONV"]
    end
    
    AppleCheck --> MacPortsPref
    MacPortsPref --> SystemFallback
    SetDefs --> StaticDefs
```

**Sources:** [cmake/Findiconv.cmake:42-102]()

Notable aspects of iconv handling:
- **Optional library**: An empty `iconv_LIBRARIES` is acceptable since iconv is often built into system libc [cmake/Findiconv.cmake:28]()
- **macOS path precedence**: Searches `/opt/local/include` first to ensure consistent library/header pairing [cmake/Findiconv.cmake:48-58]()
- **Windows static definitions**: Sets multiple static linking flags [cmake/Findiconv.cmake:86-89]()

## Integration with Build System

The dependency management system integrates seamlessly with the main CMake configuration through standardized variable naming and the use of `find_package_handle_standard_args` for consistent error reporting.

### Standard Integration Pattern

Each find module follows this pattern:
1. **Option checking**: Test for `LIBRARY_USE_STATIC_LIBS` variable
2. **Static library setup**: Use `UseStaticLibs` macros to modify search behavior
3. **Library discovery**: Find headers and libraries using standard CMake functions
4. **Definition setup**: Set platform-specific compile definitions
5. **Standard argument handling**: Use `find_package_handle_standard_args` for consistent results
6. **Variable export**: Set standardized `LIBRARY_LIBRARIES` and `LIBRARY_INCLUDE_DIR` variables

This pattern ensures that the main build system can depend on consistent variable names and error handling across all external dependencies.

**Sources:** [cmake/FindLZMA.cmake:86-91](), [cmake/Findiconv.cmake:93-102]()

---

# Page: Development and Documentation Tools

# Development and Documentation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [cmake/CXXVersionCheck.cmake](cmake/CXXVersionCheck.cmake)
- [cmake/Doxygen.cmake](cmake/Doxygen.cmake)
- [cmake/StyleCheck.cmake](cmake/StyleCheck.cmake)
- [cmake/VersionScript.cmake](cmake/VersionScript.cmake)
- [cmake/VersionString.cmake](cmake/VersionString.cmake)
- [doc/innoextract.1.in](doc/innoextract.1.in)
- [src/release.cpp.in](src/release.cpp.in)
- [src/release.hpp](src/release.hpp)
- [src/util/log.cpp](src/util/log.cpp)
- [src/util/log.hpp](src/util/log.hpp)

</details>



This page documents the development and documentation infrastructure in the innoextract project, including version management, code quality tools, documentation generation, and debugging utilities. These tools support the development workflow and ensure code quality and maintainability.

For information about the main build system configuration, see the CMake Configuration page [3.1](#3.1). For details about compiler settings and build types, see [3.2](#3.2).

## Version Management System

The project uses a sophisticated version management system that integrates git commit information with version files to generate build-time version strings.

### Version String Generation Architecture

```mermaid
graph TD
    subgraph "Input Sources"
        VERSION_FILE["VERSION File"]
        LICENSE_FILE["LICENSE File"]
        GIT_DIR[".git Directory"]
        GIT_COMMIT["Git HEAD"]
    end
    
    subgraph "Version Processing"
        VERSION_SCRIPT["VersionScript.cmake"]
        VERSION_STRING["VersionString.cmake"]
        PARSE_VERSION["parse_version_file()"]
    end
    
    subgraph "Template Processing"
        RELEASE_TEMPLATE["release.cpp.in"]
        MANPAGE_TEMPLATE["innoextract.1.in"]
        CONFIGURE_FILE["configure_file()"]
    end
    
    subgraph "Generated Outputs"
        RELEASE_CPP["release.cpp"]
        MANPAGE["innoextract.1"]
        VERSION_VARS["Version Variables"]
    end
    
    VERSION_FILE --> VERSION_SCRIPT
    LICENSE_FILE --> VERSION_SCRIPT
    GIT_DIR --> VERSION_SCRIPT
    GIT_COMMIT --> VERSION_SCRIPT
    
    VERSION_SCRIPT --> PARSE_VERSION
    VERSION_STRING --> PARSE_VERSION
    
    PARSE_VERSION --> CONFIGURE_FILE
    RELEASE_TEMPLATE --> CONFIGURE_FILE
    MANPAGE_TEMPLATE --> CONFIGURE_FILE
    
    CONFIGURE_FILE --> RELEASE_CPP
    CONFIGURE_FILE --> MANPAGE
    CONFIGURE_FILE --> VERSION_VARS
```

Sources: [cmake/VersionScript.cmake:1-109](), [cmake/VersionString.cmake:1-325](), [src/release.cpp.in:1-50](), [doc/innoextract.1.in:1-371]()

### Version File Processing

The `parse_version_file()` function processes version files and generates multiple variables for each version component:

| Variable Pattern | Description |
|------------------|-------------|
| `${var}_COUNT` | Number of lines in the file |
| `${var}_${i}` | The i-th line of the file |
| `${var}_${i}_PREFIX` | First component of the line |
| `${var}_${i}_STRING` | Version string component |
| `${var}_${i}_MAJOR` | Major version number |
| `${var}_${i}_MINOR` | Minor version number |
| `${var}_${i}_PATCH` | Patch version number |
| `${var}_${i}_BUILD` | Build version number |

The system supports complex version patterns including prerelease versions (`-dev-YYYY-MM-DD`), release candidates (`-rc1`), and custom suffixes with Git commit integration.

Sources: [cmake/VersionString.cmake:159-324]()

### Git Integration

The version system automatically detects git repositories and extracts commit information:

```mermaid
graph LR
    subgraph "Git Detection"
        GIT_DIR_CHECK["Check .git/HEAD"]
        GIT_COMMAND["git rev-parse HEAD"]
        PACKED_REFS["Check packed-refs"]
    end
    
    subgraph "Commit Processing"
        EXTRACT_COMMIT["Extract Commit Hash"]
        GIT_VARIABLES["Generate GIT_COMMIT_PREFIX_N"]
        GIT_SUFFIX["Generate GIT_SUFFIX_N"]
    end
    
    GIT_DIR_CHECK --> EXTRACT_COMMIT
    GIT_COMMAND --> EXTRACT_COMMIT
    PACKED_REFS --> EXTRACT_COMMIT
    
    EXTRACT_COMMIT --> GIT_VARIABLES
    GIT_VARIABLES --> GIT_SUFFIX
```

Sources: [cmake/VersionScript.cmake:50-106]()

## Code Quality and Style Checking

The project includes comprehensive code style checking using `cpplint.py` with customized rules.

### Style Check Configuration

```mermaid
graph TD
    subgraph "Style Check Components"
        CPPLINT["cpplint.py"]
        STYLE_FILTER["STYLE_FILTER Rules"]
        PYTHON_INTERP["Python Interpreter"]
    end
    
    subgraph "Check Execution"
        TARGET_CREATION["add_style_check_target()"]
        SOURCE_PROCESSING["Process Source Files"]
        STYLE_VALIDATION["Run Style Validation"]
    end
    
    subgraph "Filtered Rules"
        CASTING_FILTER["-readability/casting"]
        INCLUDE_FILTER["-build/include_what_you_use"]
        TAB_FILTER["-whitespace/tab"]
        STREAM_FILTER["-readability/streams"]
    end
    
    CPPLINT --> TARGET_CREATION
    STYLE_FILTER --> TARGET_CREATION
    PYTHON_INTERP --> TARGET_CREATION
    
    TARGET_CREATION --> SOURCE_PROCESSING
    SOURCE_PROCESSING --> STYLE_VALIDATION
    
    CASTING_FILTER --> STYLE_FILTER
    INCLUDE_FILTER --> STYLE_FILTER
    TAB_FILTER --> STYLE_FILTER
    STREAM_FILTER --> STYLE_FILTER
```

Sources: [cmake/StyleCheck.cmake:1-95]()

### Style Filter Rules

The project disables several cpplint rules that are too restrictive or generate false positives:

| Filter Rule | Reason |
|-------------|--------|
| `-readability/casting` | Complains about C-style casts |
| `-build/include_what_you_use` | Too many false positives |
| `-build/include_order` | Not helpful error messages |
| `-readability/streams` | Disabled by preference |
| `-whitespace/tab` | Project uses tabs |
| `-whitespace/blank_line` | Excessive blank line restrictions |
| `-whitespace/labels` | Suggests excessive indentation |

Sources: [cmake/StyleCheck.cmake:28-63]()

## Documentation Generation

The project supports multiple documentation formats including Doxygen API documentation and man pages.

### Doxygen Integration

```mermaid
graph TD
    subgraph "Doxygen Setup"
        FIND_DOXYGEN["Find Doxygen Executable"]
        DOXYFILE_TEMPLATE["Doxyfile Template"]
        VERSION_INTEGRATION["Version Integration"]
    end
    
    subgraph "Documentation Generation"
        ADD_DOXYGEN_TARGET["add_doxygen_target()"]
        CONFIGURE_DOXYFILE["Configure Doxyfile"]
        RUN_DOXYGEN["Execute Doxygen"]
    end
    
    subgraph "Output"
        HTML_DOCS["HTML Documentation"]
        OUTPUT_DIR["Configured Output Directory"]
    end
    
    FIND_DOXYGEN --> ADD_DOXYGEN_TARGET
    DOXYFILE_TEMPLATE --> CONFIGURE_DOXYFILE
    VERSION_INTEGRATION --> CONFIGURE_DOXYFILE
    
    ADD_DOXYGEN_TARGET --> CONFIGURE_DOXYFILE
    CONFIGURE_DOXYFILE --> RUN_DOXYGEN
    
    RUN_DOXYGEN --> HTML_DOCS
    RUN_DOXYGEN --> OUTPUT_DIR
```

Sources: [cmake/Doxygen.cmake:1-61]()

### Man Page Generation

The project generates Unix man pages from templates using the version system:

```mermaid
graph LR
    subgraph "Man Page Components"
        MANPAGE_TEMPLATE["innoextract.1.in"]
        VERSION_VARS["Version Variables"]
        CHANGELOG_VARS["Changelog Variables"]
    end
    
    subgraph "Processing"
        VERSION_FILE_FUNC["version_file()"]
        CONFIGURE_FILE_CMD["configure_file()"]
    end
    
    subgraph "Output"
        MANPAGE_OUTPUT["innoextract.1"]
    end
    
    MANPAGE_TEMPLATE --> VERSION_FILE_FUNC
    VERSION_VARS --> CONFIGURE_FILE_CMD
    CHANGELOG_VARS --> CONFIGURE_FILE_CMD
    
    VERSION_FILE_FUNC --> CONFIGURE_FILE_CMD
    CONFIGURE_FILE_CMD --> MANPAGE_OUTPUT
```

Sources: [doc/innoextract.1.in:1-371]()

## Debugging and Logging Infrastructure

The project includes a comprehensive logging system for debugging and user feedback.

### Logging System Architecture

```mermaid
graph TD
    subgraph "Log Levels"
        DEBUG_LEVEL["Debug"]
        INFO_LEVEL["Info"]
        WARNING_LEVEL["Warning"]
        ERROR_LEVEL["Error"]
    end
    
    subgraph "Logger Components"
        LOGGER_CLASS["logger Class"]
        LOG_MACROS["Log Macros"]
        WARNING_SUPPRESSOR["warning_suppressor"]
    end
    
    subgraph "Output Processing"
        COLOR_OUTPUT["Color Output"]
        PROGRESS_CLEAR["Progress Clear"]
        STREAM_BUFFER["Stream Buffer"]
    end
    
    DEBUG_LEVEL --> LOGGER_CLASS
    INFO_LEVEL --> LOGGER_CLASS
    WARNING_LEVEL --> LOGGER_CLASS
    ERROR_LEVEL --> LOGGER_CLASS
    
    LOGGER_CLASS --> LOG_MACROS
    LOG_MACROS --> COLOR_OUTPUT
    LOG_MACROS --> PROGRESS_CLEAR
    
    WARNING_SUPPRESSOR --> STREAM_BUFFER
```

Sources: [src/util/log.hpp:1-151](), [src/util/log.cpp:1-65]()

### Logging Macros and Usage

The logging system provides several convenience macros:

| Macro | Purpose | Condition |
|-------|---------|-----------|
| `debug(...)` | Debug output | Only in DEBUG builds |
| `log_info` | Informational messages | Unless `logger::quiet` is set |
| `log_warning` | Warning messages | Always enabled |
| `log_error` | Error messages | Always enabled |

Sources: [src/util/log.hpp:34-46]()

### Warning Suppression System

The `warning_suppressor` class allows temporary suppression of warning and error output:

```mermaid
graph LR
    subgraph "Suppression Mechanism"
        SAVE_STREAMBUF["Save Current streambuf"]
        REDIRECT_CERR["Redirect cerr to Buffer"]
        COLLECT_OUTPUT["Collect Suppressed Output"]
    end
    
    subgraph "Restoration"
        RESTORE_STREAMBUF["Restore Original streambuf"]
        UPDATE_COUNTERS["Update Warning/Error Counters"]
        FLUSH_BUFFER["Optional Flush to Output"]
    end
    
    SAVE_STREAMBUF --> REDIRECT_CERR
    REDIRECT_CERR --> COLLECT_OUTPUT
    
    COLLECT_OUTPUT --> RESTORE_STREAMBUF
    RESTORE_STREAMBUF --> UPDATE_COUNTERS
    UPDATE_COUNTERS --> FLUSH_BUFFER
```

Sources: [src/util/log.hpp:103-149](), [src/util/log.cpp:55-65]()

## C++ Version Detection and Compliance

The project includes sophisticated C++ version detection to ensure compatibility across different compilers and standards.

### C++ Version Detection Flow

```mermaid
graph TD
    subgraph "Compiler Detection"
        MSVC_CHECK["MSVC Version Check"]
        GCC_CLANG_CHECK["GCC/Clang Flag Check"]
        FALLBACK_CHECK["Fallback Detection"]
    end
    
    subgraph "Standard Flags"
        STD_CXX17["-std=c++17"]
        STD_CXX14["-std=c++14"]
        STD_CXX11["-std=c++11"]
        MSVC_STD["/std:c++XX"]
    end
    
    subgraph "Feature Testing"
        CHECK_CXX_FUNC["check_cxx()"]
        COMPILE_TEST["Compile Test Files"]
        FEATURE_DETECTION["Feature Detection"]
    end
    
    MSVC_CHECK --> MSVC_STD
    GCC_CLANG_CHECK --> STD_CXX17
    GCC_CLANG_CHECK --> STD_CXX14
    GCC_CLANG_CHECK --> STD_CXX11
    
    MSVC_STD --> CHECK_CXX_FUNC
    STD_CXX17 --> CHECK_CXX_FUNC
    STD_CXX14 --> CHECK_CXX_FUNC
    STD_CXX11 --> CHECK_CXX_FUNC
    
    CHECK_CXX_FUNC --> COMPILE_TEST
    COMPILE_TEST --> FEATURE_DETECTION
```

Sources: [cmake/CXXVersionCheck.cmake:1-147]()

### Feature Detection System

The `check_cxx()` function tests for specific C++ language features:

| Function | Purpose |
|----------|---------|
| `enable_cxx_version(version)` | Enable specific C++ version |
| `check_cxx(version, feature, resultvar)` | Test for specific feature |
| `check_cxx11/14/17(feature, resultvar)` | Version-specific feature checks |

The system uses test files in the `cmake/check/` directory to verify compiler support for specific features.

Sources: [cmake/CXXVersionCheck.cmake:108-147]()

## Release Information Management

The project generates release information at build time using template processing.

### Release Information Flow

```mermaid
graph LR
    subgraph "Input Files"
        VERSION_FILE_INPUT["VERSION File"]
        LICENSE_FILE_INPUT["LICENSE File"]
        GIT_INFO["Git Information"]
    end
    
    subgraph "Template Processing"
        RELEASE_TEMPLATE_INPUT["release.cpp.in"]
        TEMPLATE_VARS["Template Variables"]
        CONFIGURE_PROCESS["configure_file()"]
    end
    
    subgraph "Generated Constants"
        INNOEXTRACT_NAME["innoextract_name"]
        INNOEXTRACT_VERSION["innoextract_version"]
        INNOSETUP_VERSIONS["innosetup_versions"]
        INNOEXTRACT_BUGS["innoextract_bugs"]
        INNOEXTRACT_COPYRIGHT["innoextract_copyright"]
        INNOEXTRACT_LICENSE["innoextract_license"]
    end
    
    VERSION_FILE_INPUT --> TEMPLATE_VARS
    LICENSE_FILE_INPUT --> TEMPLATE_VARS
    GIT_INFO --> TEMPLATE_VARS
    
    RELEASE_TEMPLATE_INPUT --> CONFIGURE_PROCESS
    TEMPLATE_VARS --> CONFIGURE_PROCESS
    
    CONFIGURE_PROCESS --> INNOEXTRACT_NAME
    CONFIGURE_PROCESS --> INNOEXTRACT_VERSION
    CONFIGURE_PROCESS --> INNOSETUP_VERSIONS
    CONFIGURE_PROCESS --> INNOEXTRACT_BUGS
    CONFIGURE_PROCESS --> INNOEXTRACT_COPYRIGHT
    CONFIGURE_PROCESS --> INNOEXTRACT_LICENSE
```

Sources: [src/release.cpp.in:1-50](), [src/release.hpp:1-48]()

The release information system generates C++ constants that are used throughout the application for version display, copyright notices, and help text. The template includes compile-time validation to ensure the VERSION and LICENSE files contain the expected number of lines.

Sources: [src/release.cpp.in:31-37]()

---

# Page: Core Processing Engine

# Core Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/loader/exereader.cpp](src/loader/exereader.cpp)
- [src/loader/exereader.hpp](src/loader/exereader.hpp)
- [src/loader/offsets.cpp](src/loader/offsets.cpp)
- [src/loader/offsets.hpp](src/loader/offsets.hpp)
- [src/setup/header.cpp](src/setup/header.cpp)
- [src/setup/header.hpp](src/setup/header.hpp)
- [src/setup/version.cpp](src/setup/version.cpp)

</details>



The Core Processing Engine is the central component responsible for parsing Inno Setup installer files and extracting their structured data. This engine handles version detection, header parsing, bootstrap data extraction, and the construction of data structures that represent the installer's contents. It serves as the bridge between raw installer files and the structured data needed by the stream processing pipeline.

For information about the command-line interface that drives this engine, see [Command Line Interface](#2). For details about the stream processing that handles the actual file extraction, see [Stream Processing Pipeline](#5).

## Architecture Overview

The Core Processing Engine consists of three main subsystems that work together to parse Inno Setup files:

```mermaid
graph TB
    subgraph "Core Processing Engine"
        VER["Version Detection System<br/>setup::version"]
        HDR["Header Parsing System<br/>setup::header"] 
        LDR["File Loading System<br/>loader::offsets"]
    end

    subgraph "Input Sources"
        EXE["Installer Executable<br/>.exe files"]
        BIN["External Setup Data<br/>setup-0.bin files"]
    end

    subgraph "Output Data Structures"
        INFO["Setup Information<br/>setup::info"]
        ENTRIES["Setup Entries<br/>Files, Registry, etc."]
    end

    EXE --> LDR
    BIN --> LDR
    LDR --> VER
    VER --> HDR
    HDR --> INFO
    INFO --> ENTRIES

    LDR -.-> EXE_READER["exe_reader<br/>PE/NE/LE parser"]
    VER -.-> VERSION_DB["Version Database<br/>Known version strings"]
    HDR -.-> STORED_ENUM["Stored Enum System<br/>Binary format parsing"]
```

**Core Processing Engine Architecture**

The engine processes files in a sequential pipeline where each component depends on the output of the previous one. The `loader::offsets` system first extracts bootstrap information from installer executables, then `setup::version` identifies the specific Inno Setup version, and finally `setup::header` parses the version-specific header format.

Sources: [src/setup/version.cpp:39-431](), [src/setup/header.cpp:32-771](), [src/loader/offsets.cpp:39-239]()

## Version Detection System

The version detection system identifies the specific Inno Setup version used to create an installer. This is critical because different versions use different file formats and data structures.

```mermaid
graph LR
    subgraph "Version Detection Process"
        INPUT["Raw Version Data<br/>64-byte string"]
        LEGACY["Legacy Version Check<br/>stored_legacy_version"]
        KNOWN["Known Version Lookup<br/>known_version array"]
        PARSE["Version String Parsing<br/>Regex-like extraction"]
        OUTPUT["setup::version<br/>Parsed version + flags"]
    end

    INPUT --> LEGACY
    LEGACY -->|"Not legacy"| KNOWN
    KNOWN -->|"Not found"| PARSE
    LEGACY -->|"Found"| OUTPUT
    KNOWN -->|"Found"| OUTPUT  
    PARSE --> OUTPUT

    subgraph "Version Database"
        V_LEGACY["Legacy Versions<br/>1.2.10 (16/32-bit)"]
        V_KNOWN["Known Versions<br/>1.3.3 to 6.4.0.1"]
        V_VARIANTS["Version Variants<br/>Unicode, ISX, BlackBox"]
    end

    LEGACY -.-> V_LEGACY
    KNOWN -.-> V_KNOWN
    OUTPUT -.-> V_VARIANTS
```

**Version Detection Pipeline**

The system maintains a comprehensive database of known Inno Setup versions, including legacy formats and third-party variants. The `version::load()` function first checks for legacy 12-byte version strings, then searches the known versions array, and finally attempts to parse unknown version strings.

Sources: [src/setup/version.cpp:56-189](), [src/setup/version.cpp:215-360]()

## Header Parsing System

The header parsing system reads version-specific binary data and constructs the main `setup::header` structure that contains all installer metadata.

```mermaid
graph TB
    subgraph "Header Parsing Components"
        LOAD["header::load()<br/>Main parsing function"]
        FLAGS["header::load_flags()<br/>Option flags parsing"]
        DECODE["header::decode()<br/>Character encoding"]
    end

    subgraph "Version-Specific Parsing"
        STRINGS["String Fields<br/>app_name, app_version, etc."]
        COUNTS["Entry Counts<br/>file_count, registry_entry_count"]
        COLORS["UI Colors<br/>back_color, image_back_color"]
        WINVER["Windows Version Range<br/>winver.load()"]
        PASSWORD["Password Hash<br/>MD5/SHA1/SHA256/PBKDF2"]
    end

    subgraph "Binary Format Helpers"
        STORED_ENUM["stored_enum<br/>Enum value mapping"]
        STORED_FLAGS["stored_flags<br/>Bitfield parsing"]
        UTIL_LOAD["util::load<br/>Binary data reading"]
    end

    LOAD --> STRINGS
    LOAD --> COUNTS
    LOAD --> COLORS
    LOAD --> WINVER
    LOAD --> PASSWORD
    LOAD --> FLAGS

    FLAGS -.-> STORED_FLAGS
    STRINGS -.-> UTIL_LOAD
    COUNTS -.-> UTIL_LOAD
    COLORS -.-> STORED_ENUM
```

**Header Parsing System Architecture**

The header parsing system uses a version-aware approach where different code paths are taken based on the detected Inno Setup version. The `header::load()` function contains extensive version checking logic to handle format changes across different releases.

Sources: [src/setup/header.cpp:146-567](), [src/setup/header.cpp:569-734]()

## File Loading and Offset Management

The file loading system locates and extracts bootstrap data from Inno Setup executables, handling both embedded and external data storage methods.

```mermaid
graph TB
    subgraph "Bootstrap Data Discovery"
        MAGIC["Magic Number Search<br/>SetupLoaderHeaderMagic"]
        RESOURCE["PE Resource Search<br/>ResourceNameInstaller"]
        EXTERNAL["External File Mode<br/>setup-0.bin"]
    end

    subgraph "Executable Parsing"
        EXE_READER["exe_reader<br/>PE/NE/LE parser"]
        PE_READER["pe_reader<br/>Win32 binaries"]
        NE_READER["ne_reader<br/>OS/2 binaries"]
        LE_READER["le_reader<br/>VXD binaries"]
    end

    subgraph "Offset Structure"
        OFFSETS["loader::offsets<br/>Bootstrap data"]
        EXE_OFFSET["exe_offset<br/>Compressed installer"]
        HEADER_OFFSET["header_offset<br/>Setup headers"]
        DATA_OFFSET["data_offset<br/>File data"]
    end

    MAGIC --> OFFSETS
    RESOURCE --> OFFSETS
    EXTERNAL --> OFFSETS

    EXE_READER --> PE_READER
    EXE_READER --> NE_READER
    EXE_READER --> LE_READER

    RESOURCE -.-> PE_READER
    OFFSETS --> EXE_OFFSET
    OFFSETS --> HEADER_OFFSET
    OFFSETS --> DATA_OFFSET
```

**File Loading and Bootstrap Data Extraction**

The loading system tries multiple methods to find bootstrap data: first looking for a magic number at a fixed offset, then searching PE resources, and finally falling back to external file mode. The `exe_reader` component provides a unified interface for parsing different executable formats.

Sources: [src/loader/offsets.cpp:69-237](), [src/loader/exereader.cpp:481-525]()

## Data Flow Through the Engine

The complete data flow through the Core Processing Engine follows a well-defined sequence:

```mermaid
sequenceDiagram
    participant CLI as "CLI Application"
    participant LOAD as "loader::offsets"
    participant VER as "setup::version"
    participant HDR as "setup::header"
    participant INFO as "setup::info"

    CLI->>LOAD: load(input_stream)
    LOAD->>LOAD: load_from_exe_file()
    LOAD->>LOAD: load_from_exe_resource()
    LOAD-->>CLI: Bootstrap offsets

    CLI->>VER: load(header_stream)
    VER->>VER: Check legacy versions
    VER->>VER: Check known versions
    VER->>VER: Parse version string
    VER-->>CLI: Parsed version + flags

    CLI->>HDR: load(header_stream, version)
    HDR->>HDR: Load version-specific fields
    HDR->>HDR: load_flags(version)
    HDR->>HDR: decode(codepage)
    HDR-->>CLI: Complete header structure

    CLI->>INFO: load(header_stream, version)
    INFO->>INFO: Load all entry types
    INFO-->>CLI: Complete setup information
```

**Core Processing Engine Data Flow**

The engine processes data in a strict sequence where each component builds upon the previous one's output. The `loader::offsets` system provides the foundational bootstrap data, `setup::version` identifies the format version, and `setup::header` parses the complete installer metadata.

Sources: [src/loader/offsets.cpp:205-237](), [src/setup/version.cpp:215-360](), [src/setup/header.cpp:146-567]()

## Key Data Structures

The Core Processing Engine produces several key data structures that represent the parsed installer:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `setup::version` | Version identification | `value`, `variant`, `known` |
| `setup::header` | Main installer metadata | `app_name`, `options`, `compression` |
| `loader::offsets` | Bootstrap information | `header_offset`, `data_offset`, `exe_offset` |
| `setup::header::flags` | Installer options | `Password`, `EncryptionUsed`, `CreateAppDir` |

The `setup::header` structure contains over 50 fields representing every aspect of the installer configuration, from application metadata to UI colors to compression settings. The `flags` bitfield contains boolean options that control installer behavior.

Sources: [src/setup/version.hpp:39-431](), [src/setup/header.hpp:47-290](), [src/loader/offsets.hpp:51-133]()

---

# Page: Setup File Parsing and Version Detection

# Setup File Parsing and Version Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/setup/header.cpp](src/setup/header.cpp)
- [src/setup/header.hpp](src/setup/header.hpp)
- [src/setup/version.cpp](src/setup/version.cpp)

</details>



This document covers the system responsible for detecting Inno Setup file versions and parsing setup headers based on version-specific formats. The system handles Inno Setup installers from version 1.2.10 through 6.4.0, adapting parsing logic to accommodate format changes across versions.

For information about the stream processing that follows header parsing, see [Stream Architecture and Chunk Processing](#5.1). For details about the extracted data structures, see [Setup Data Structures](#4.3).

## Version Detection Process

The version detection system operates through a two-stage process that first attempts to identify legacy formats, then falls back to modern version string parsing. The system maintains comprehensive databases of known versions to ensure accurate detection.

**Version Detection Flow**

```mermaid
flowchart TD
    A[Input Stream] --> B["version::load()"]
    B --> C["Read 12 bytes"]
    C --> D{"Legacy format?<br/>(starts with 'i', ends with 0x1A)"}
    
    D -->|Yes| E["Check legacy_versions[]<br/>array for exact match"]
    E --> F{"Known legacy?"}
    F -->|Yes| G["Set version and variant<br/>known = true"]
    F -->|No| H["Parse legacy format<br/>manually, known = false"]
    
    D -->|No| I["Read remaining 52 bytes<br/>(total 64 bytes)"]
    I --> J["Check versions[] array<br/>for exact match"]
    J --> K{"Known version?"}
    K -->|Yes| L["Set version and variant<br/>known = true"]
    K -->|No| M["Parse version string<br/>extract numbers, known = false"]
    
    G --> N["Return version object"]
    H --> N
    L --> N
    M --> N
```

Sources: [src/setup/version.cpp:215-360]()

**Version Database Structure**

The system maintains two lookup tables for version identification:

| Component | Purpose | Format | Count |
|-----------|---------|--------|-------|
| `legacy_versions[]` | Pre-1.3.0 versions | 12-byte fixed format | 2 entries |
| `versions[]` | Modern versions | 64-byte string format | 115+ entries |

Legacy versions use a compact format like `"i1.2.10--16\x1a"` while modern versions use descriptive strings like `"Inno Setup Setup Data (5.3.9) (u)"`.

Sources: [src/setup/version.cpp:56-189]()

## Header Parsing System

Header parsing varies significantly based on the detected version, with fields being added, removed, or relocated across versions. The `header::load()` method contains extensive version-specific logic to handle these variations.

**Header Parsing Architecture**

```mermaid
flowchart TD
    A["header::load(stream, version)"] --> B["Initialize options = 0"]
    B --> C["Parse version-specific fields"]
    C --> D["Load string fields<br/>(app_name, app_publisher, etc.)"]
    D --> E["Load numeric counts<br/>(file_count, directory_count, etc.)"]
    E --> F["Load winver struct"]
    F --> G["Load UI colors<br/>(back_color, image_back_color)"]
    G --> H["Load password/encryption info"]
    H --> I["Load compression settings"]
    I --> J["header::load_flags()"]
    J --> K["Decode text fields<br/>header::decode()"]
    K --> L["Return populated header"]
    
    subgraph "Version Conditionals"
        M["if (version >= INNO_VERSION(x,y,z))"]
        N["if (version < INNO_VERSION(x,y,z))"]
        O["if (version.is_isx())"]
        P["if (version.is_unicode())"]
    end
    
    C -.-> M
    D -.-> N
    E -.-> O
    F -.-> P
```

Sources: [src/setup/header.cpp:146-567]()

## Version-Specific Field Loading

The header loading process contains numerous version-specific conditionals that determine which fields are present and how they should be interpreted.

**Field Availability Matrix**

```mermaid
gantt
    title Field Availability Across Versions
    dateFormat X
    axisFormat %s
    
    section Core Fields
    app_name           :0, 130
    app_versioned_name :0, 130
    app_id             :13, 130
    app_publisher      :13, 130
    
    section Extended Fields
    app_support_phone  :51, 130
    uninstall_files_dir:13, 130
    app_mutex          :13, 130
    default_serial     :40, 130
    
    section Modern Fields
    close_applications_filter :55, 130
    setup_mutex        :55, 130
    changes_environment :56, 130
    architectures_allowed_expr :63, 130
```

**Critical Version Boundaries**

| Version | Significance | Changes |
|---------|-------------|---------|
| 1.3.0 | Modern format begins | Adds `app_id`, `app_publisher` fields |
| 4.0.0 | Major structure change | Adds language support, 64-bit integers |
| 5.2.5 | Text handling change | Moves license text to end of header |
| 5.3.9 | Compression update | Adds LZMA2 compression support |
| 6.0.0 | Unicode default | All versions are Unicode by default |

Sources: [src/setup/header.cpp:150-283]()

## Flag Loading System

The flag loading system uses a dynamic approach to handle version-specific boolean options, with flags being added or removed based on the installer version.

**Flag Loading Process**

```mermaid
flowchart TD
    A["header::load_flags(stream, version)"] --> B["stored_flag_reader flagreader"]
    B --> C["Add version-specific flags"]
    C --> D["flagreader.add(DisableStartupPrompt)"]
    D --> E["if (version < INNO_VERSION(5,3,10))<br/>flagreader.add(Uninstallable)"]
    E --> F["flagreader.add(CreateAppDir)"]
    F --> G["Continue adding flags..."]
    G --> H["flagreader.finalize()"]
    H --> I["Return flags bitmask"]
    
    subgraph "Version Guards"
        J["Early versions<br/>(< 1.3.x)"]
        K["Middle versions<br/>(2.0.x - 4.x)"]
        L["Modern versions<br/>(5.x - 6.x)"]
    end
    
    C -.-> J
    C -.-> K
    C -.-> L
```

The flag system handles over 50 different boolean options, with availability determined by version ranges. For example:

- `BzipUsed` flag exists only in versions 2.0.17 through 4.1.5
- `EncryptionUsed` flag appears starting from version 4.2.2
- `WizardResizable` flag is available from version 6.0.0 onwards

Sources: [src/setup/header.cpp:569-734]()

## Version Ambiguity Handling

Some Inno Setup versions share identical format signatures, requiring special handling to distinguish between them.

**Ambiguous Version Detection**

```mermaid
flowchart TD
    A["version::is_ambiguous()"] --> B{"Check version value"}
    B --> C["version == INNO_VERSION(1,3,21)"]
    C -->|Yes| D["Could be 1.3.21 or 1.3.24"]
    B --> E["version == INNO_VERSION(5,5,7)"]
    E -->|Yes| F["Could be 5.5.7, variant, or 5.6.0"]
    B --> G["version == INNO_VERSION(5,3,10)"]
    G -->|Yes| H["Could be 5.3.10 or 5.3.10.1"]
    
    D --> I["Return true"]
    F --> I
    H --> I
    B --> J["Other versions"]
    J --> K["Return false"]
```

The system identifies 7 specific version numbers as ambiguous, where the same version string could represent different actual versions with different format layouts.

Sources: [src/setup/version.cpp:362-405]()

## Data Structure Integration

The version and header systems integrate with the broader setup parsing infrastructure through well-defined interfaces.

**Core Data Structures**

```mermaid
classDiagram
    class version {
        +version_constant value
        +flags variant
        +bool known
        +load(istream)
        +is_ambiguous()
        +is_unicode()
        +is_isx()
        +next()
    }
    
    class header {
        +string app_name
        +string app_publisher
        +size_t file_count
        +flags options
        +windows_version_range winver
        +crypto::checksum password
        +load(istream, version)
        +decode(codepage_id)
    }
    
    class windows_version_range {
        +load(istream, version)
    }
    
    class crypto::checksum {
        +checksum_type type
        +union data
    }
    
    version --> header : "guides parsing"
    header --> windows_version_range : "contains"
    header --> crypto::checksum : "contains"
```

The `version` object serves as the parsing configuration for the `header::load()` method, determining which fields to read and how to interpret them. The loaded header then provides the configuration data needed by subsequent parsing stages.

Sources: [src/setup/version.hpp](), [src/setup/header.hpp:47-290]()

---

# Page: File Loading and Offset Management

# File Loading and Offset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/loader/exereader.cpp](src/loader/exereader.cpp)
- [src/loader/exereader.hpp](src/loader/exereader.hpp)
- [src/loader/offsets.cpp](src/loader/offsets.cpp)
- [src/loader/offsets.hpp](src/loader/offsets.hpp)

</details>



This document describes the loader system responsible for locating and extracting bootstrap data from Inno Setup installer executables. The system determines where setup headers, data files, and embedded components are stored within the installer file structure.

For information about parsing the setup data structures once loaded, see [Setup Data Structures](#4.3). For details on stream processing of the located data, see [Stream Processing Pipeline](#5).

## Overview

The file loading system serves as the entry point for processing Inno Setup installers by locating critical offset information that describes the file's internal structure. This system handles three different storage methods used across various Inno Setup versions and provides a unified interface for accessing bootstrap data regardless of the underlying storage format.

The core functionality is implemented through the `offsets` class in [src/loader/offsets.cpp]() and supported by executable format parsing utilities in [src/loader/exereader.cpp]().

```mermaid
graph TB
    subgraph "Input Sources"
        EXE["Installer.exe<br/>Main installer file"]
        BIN["setup-0.bin<br/>External header file"]
    end
    
    subgraph "Loading Strategies"
        MAGIC["load_from_exe_file()<br/>Fixed offset method"]
        RESOURCE["load_from_exe_resource()<br/>PE resource method"] 
        EXTERNAL["External file fallback<br/>No embedded data"]
    end
    
    subgraph "Bootstrap Data"
        OFFSETS["offsets struct<br/>Bootstrap information"]
    end
    
    subgraph "Components Located"
        HEADERS["Header Offset<br/>setup-0.bin data"]
        DATA["Data Offset<br/>setup-1.bin data"]
        MESSAGES["Message Offset<br/>Embedded text"]
        SETUP_EXE["Setup Executable<br/>Compressed setup.e32"]
    end
    
    EXE --> MAGIC
    EXE --> RESOURCE
    BIN --> EXTERNAL
    
    MAGIC --> OFFSETS
    RESOURCE --> OFFSETS
    EXTERNAL --> OFFSETS
    
    OFFSETS --> HEADERS
    OFFSETS --> DATA
    OFFSETS --> MESSAGES
    OFFSETS --> SETUP_EXE
```

**Offset Loading Flow**

Sources: [src/loader/offsets.cpp:69-237](), [src/loader/offsets.hpp:51-133]()

## Bootstrap Data Structure

The `offsets` struct contains all essential information needed to locate and extract components from an Inno Setup installer. This structure adapts to different Inno Setup versions, with some fields only available in specific version ranges.

| Field | Type | Purpose | Version Availability |
|-------|------|---------|---------------------|
| `found_magic` | `bool` | Indicates valid Inno Setup file | All versions |
| `exe_offset` | `uint32_t` | Location of compressed setup.e32 | All versions |
| `exe_compressed_size` | `uint32_t` | Size after compression | < 4.1.6 |
| `exe_uncompressed_size` | `uint32_t` | Size before compression | All versions |
| `exe_checksum` | `checksum` | Integrity verification | All versions |
| `message_offset` | `uint32_t` | Embedded messages location | < 4.0.0 |
| `header_offset` | `uint32_t` | Setup headers location | All versions |
| `data_offset` | `uint32_t` | Setup data location | All versions |

```mermaid
graph LR
    subgraph "Bootstrap Data Fields"
        MAGIC["found_magic<br/>Validation flag"]
        EXE_OFF["exe_offset<br/>setup.e32 location"]
        EXE_SIZE["exe_uncompressed_size<br/>Decompressed size"]
        CHECKSUM["exe_checksum<br/>CRC32/Adler32"]
        HEADER_OFF["header_offset<br/>Headers location"]
        DATA_OFF["data_offset<br/>Data chunks location"]
    end
    
    subgraph "File Components"
        SETUP_EXE["Compressed<br/>setup.e32"]
        HEADERS["Setup Headers<br/>setup-0.bin"]
        DATA["Setup Data<br/>setup-1.bin"]
    end
    
    EXE_OFF --> SETUP_EXE
    HEADER_OFF --> HEADERS
    DATA_OFF --> DATA
```

**Bootstrap Data Structure**

Sources: [src/loader/offsets.hpp:51-113](), [src/loader/offsets.cpp:156-202]()

## Loading Strategies

The loader employs three distinct strategies to locate bootstrap data, attempting each method in sequence until successful. This approach accommodates the evolution of Inno Setup's storage mechanisms across different versions.

### Fixed Offset Method

Used by Inno Setup versions before 5.1.5, this method reads a magic number and offset pointer from a fixed location in the executable file.

```mermaid
graph TD
    subgraph "Fixed Offset Loading"
        START["load_from_exe_file()"]
        SEEK["Seek to 0x30<br/>SetupLoaderHeaderOffset"]
        READ_MAGIC["Read 'Inno' magic<br/>0x6f6e6e49"]
        READ_OFFSET["Read offset_table_offset"]
        VERIFY["Verify ~offset_table_offset"]
        LOAD_AT["load_offsets_at()<br/>Parse bootstrap data"]
    end
    
    START --> SEEK
    SEEK --> READ_MAGIC
    READ_MAGIC --> READ_OFFSET
    READ_OFFSET --> VERIFY
    VERIFY --> LOAD_AT
```

**Fixed Offset Loading Process**

Sources: [src/loader/offsets.cpp:69-95](), [src/loader/offsets.cpp:64-66]()

### PE Resource Method

Introduced in Inno Setup 5.1.5, this method stores bootstrap data in a PE/COFF resource entry, providing better integration with Windows executable standards.

```mermaid
graph TD
    subgraph "Resource Loading"
        START_RES["load_from_exe_resource()"]
        FIND_RES["exe_reader::find_resource()<br/>ResourceNameInstaller=11111"]
        CHECK_RES["Verify resource exists"]
        LOAD_RES["load_offsets_at()<br/>Resource offset"]
    end
    
    subgraph "exe_reader Support"
        DETERMINE["determine_binary_type()<br/>DOS/NE/LE/PE detection"]
        NE_READER["ne_reader<br/>OS/2 NE format"]
        PE_READER["pe_reader<br/>Win32 PE format"]
    end
    
    START_RES --> FIND_RES
    FIND_RES --> DETERMINE
    DETERMINE --> NE_READER
    DETERMINE --> PE_READER
    FIND_RES --> CHECK_RES
    CHECK_RES --> LOAD_RES
```

**PE Resource Loading Process**

Sources: [src/loader/offsets.cpp:97-110](), [src/loader/exereader.cpp:481-496](), [src/loader/offsets.cpp:62]()

### External File Fallback

When no embedded bootstrap data is found, the system assumes this is an external setup-0.bin file containing only headers and version information.

Sources: [src/loader/offsets.cpp:225-237]()

## Version Detection and Magic Numbers

The system identifies Inno Setup versions through magic number sequences embedded in the bootstrap data. Each version range uses a distinct 12-byte magic signature.

```mermaid
graph LR
    subgraph "Version Detection"
        MAGIC_READ["Read 12-byte magic"]
        LOOKUP["Lookup in known_setup_loader_versions"]
        VERSION_SET["Set version constant"]
        CHECKSUM_INIT["Initialize CRC32 checksum"]
    end
    
    subgraph "Known Magic Signatures"
        V1210["rDlPtS02\\x87eVx<br/>INNO_VERSION(1,2,10)"]
        V400["rDlPtS04\\x87eVx<br/>INNO_VERSION(4,0,0)"]
        V515A["rDlPtS\\xcd\\xe6\\xd7{\\x0b*<br/>INNO_VERSION(5,1,5)"]
        V515B["nS5W7dT\\x83\\xaa\\x1b\\x0fj<br/>INNO_VERSION(5,1,5)"]
    end
    
    MAGIC_READ --> LOOKUP
    LOOKUP --> V1210
    LOOKUP --> V400
    LOOKUP --> V515A
    LOOKUP --> V515B
    LOOKUP --> VERSION_SET
    VERSION_SET --> CHECKSUM_INIT
```

**Version Detection Process**

Sources: [src/loader/offsets.cpp:43-60](), [src/loader/offsets.cpp:127-154]()

## Executable Format Support

The `exe_reader` class provides comprehensive support for multiple Windows executable formats, enabling resource extraction across different binary types.

### Supported Formats

| Format | Magic | Description | Reader Class |
|--------|-------|-------------|--------------|
| DOS | MZ (0x5a4d) | Basic DOS executable | Base functionality |
| NE | NE (0x454E) | 16-bit Windows/OS/2 | `ne_reader` |
| LE | LE (0x454C) | VxD/OS/2 32-bit | `le_reader` |
| PE | PE (0x4550) | Win32/Win64 | `pe_reader` |

```mermaid
graph TB
    subgraph "Binary Type Detection"
        INPUT["Input Stream"]
        READ_DOS["Read DOS header<br/>Check MZ magic"]
        READ_NEW["Read new executable offset<br/>Offset 0x3c"]
        READ_NEW_MAGIC["Read new header magic"]
        TYPE_SWITCH["Switch on magic type"]
    end
    
    subgraph "Format Handlers"
        NE_HANDLER["ne_reader<br/>16-bit resource tables"]
        LE_HANDLER["le_reader<br/>VxD resource format"]
        PE_HANDLER["pe_reader<br/>PE/COFF sections"]
    end
    
    INPUT --> READ_DOS
    READ_DOS --> READ_NEW
    READ_NEW --> READ_NEW_MAGIC
    READ_NEW_MAGIC --> TYPE_SWITCH
    TYPE_SWITCH --> NE_HANDLER
    TYPE_SWITCH --> LE_HANDLER
    TYPE_SWITCH --> PE_HANDLER
```

**Executable Format Detection**

Sources: [src/loader/exereader.cpp:48-74](), [src/loader/exereader.cpp:99-283]()

### PE Format Resource Extraction

The PE format handler implements a complete resource directory parser for locating bootstrap data stored as resources.

```mermaid
graph TD
    subgraph "PE Resource Extraction"
        LOAD_HEADER["Load PE header<br/>Parse COFF structure"]
        LOAD_SECTIONS["Load section table<br/>Map virtual to file addresses"]
        FIND_RESOURCE_DIR["Locate resource directory<br/>Data directory entry 2"]
        PARSE_TYPE["Parse resource by type<br/>Find TypeData entries"]
        PARSE_NAME["Parse by name<br/>Find specific resource ID"]
        PARSE_LANG["Parse by language<br/>Get resource leaf"]
        GET_DATA["Extract resource data<br/>Convert address to file offset"]
    end
    
    LOAD_HEADER --> LOAD_SECTIONS
    LOAD_SECTIONS --> FIND_RESOURCE_DIR
    FIND_RESOURCE_DIR --> PARSE_TYPE
    PARSE_TYPE --> PARSE_NAME
    PARSE_NAME --> PARSE_LANG
    PARSE_LANG --> GET_DATA
```

**PE Resource Extraction Process**

Sources: [src/loader/exereader.cpp:409-467](), [src/loader/exereader.cpp:285-357]()

## Integration Points

The offset management system serves as the foundation for higher-level processing components:

- **Setup Version Detection**: Version constants enable format-specific parsing in [Setup File Parsing and Version Detection](#4.1)
- **Stream Processing**: Offset information guides slice and chunk readers in [Stream Processing Pipeline](#5)
- **Header Loading**: Bootstrap data enables setup data structure parsing in [Setup Data Structures](#4.3)

Sources: [src/loader/offsets.hpp:85-112](), [src/loader/offsets.cpp:205-237]()

---

# Page: Setup Data Structures

# Setup Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/setup/data.cpp](src/setup/data.cpp)
- [src/setup/data.hpp](src/setup/data.hpp)
- [src/setup/delete.cpp](src/setup/delete.cpp)
- [src/setup/directory.cpp](src/setup/directory.cpp)
- [src/setup/file.cpp](src/setup/file.cpp)
- [src/setup/ini.cpp](src/setup/ini.cpp)
- [src/setup/registry.cpp](src/setup/registry.cpp)

</details>



This document covers the data structures that represent the various setup components found in Inno Setup installer files. These structures model files, registry entries, directories, and other installation elements after they have been parsed from the binary setup format.

For information about parsing setup files and version detection, see [Setup File Parsing and Version Detection](#4.1). For details on the loading mechanism that extracts these structures from setup files, see [File Loading and Offset Management](#4.2).

## Overview of Setup Data Structures

The setup data structures represent the different types of installation components that can be defined in an Inno Setup installer. Each structure corresponds to a specific section type in the Inno Setup script and contains the necessary information to perform the installation operation.

```mermaid
graph TB
    subgraph "Setup Component Types"
        DATA["data_entry<br/>File Content Data"]
        FILE["file_entry<br/>File Installation"]
        REG["registry_entry<br/>Registry Modifications"]
        DIR["directory_entry<br/>Directory Creation"]
        INI["ini_entry<br/>INI File Modifications"]
        DEL["delete_entry<br/>File/Directory Deletion"]
    end
    
    subgraph "Common Base Functionality"
        COND["load_condition_data()"]
        VER["load_version_data()"]
        FLAGS["stored_flag_reader"]
        ENUM["stored_enum"]
    end
    
    subgraph "Loading Infrastructure"
        INFO["setup::info<br/>Version & Header Info"]
        STREAM["std::istream<br/>Binary Data Stream"]
    end
    
    DATA --> COND
    FILE --> COND
    REG --> COND
    DIR --> COND
    INI --> COND
    DEL --> COND
    
    DATA --> VER
    FILE --> VER
    REG --> VER
    DIR --> VER
    INI --> VER
    DEL --> VER
    
    FILE --> FLAGS
    REG --> FLAGS
    DIR --> FLAGS
    INI --> FLAGS
    
    REG --> ENUM
    FILE --> ENUM
    DEL --> ENUM
    
    INFO --> DATA
    INFO --> FILE
    INFO --> REG
    INFO --> DIR
    INFO --> INI
    INFO --> DEL
    
    STREAM --> DATA
    STREAM --> FILE
    STREAM --> REG
    STREAM --> DIR
    STREAM --> INI
    STREAM --> DEL
```

Sources: [src/setup/data.hpp:44-92](), [src/setup/file.cpp:74-205](), [src/setup/registry.cpp:62-134](), [src/setup/directory.cpp:49-87](), [src/setup/ini.cpp:44-67](), [src/setup/delete.cpp:40-53]()

## Core Data Entry Structure

The `data_entry` structure represents the actual file content data stored within the installer. It contains information about compression, encryption, checksums, and file metadata.

### data_entry Structure Layout

```mermaid
graph TB
    subgraph "data_entry Components"
        CHUNK["stream::chunk<br/>Compression & Encryption Info"]
        FILE_INFO["stream::file<br/>File Processing Info"]
        SIZE["uncompressed_size<br/>boost::uint64_t"]
        TIME["timestamp + timestamp_nsec<br/>File Timestamp"]
        VERSION["file_version<br/>boost::uint64_t"]
        FLAGS["options<br/>flags bitfield"]
        SIGN["sign<br/>sign_mode enum"]
    end
    
    subgraph "Chunk Information"
        SLICE["first_slice, last_slice<br/>Multi-part Archive Support"]
        OFFSET["offset, sort_offset<br/>Position in Archive"]
        CHUNK_SIZE["chunk.size<br/>Compressed Size"]
        COMPRESSION["chunk.compression<br/>Compression Method"]
        ENCRYPTION["chunk.encryption<br/>Encryption Method"]
    end
    
    subgraph "File Information"  
        FILE_OFFSET["file.offset<br/>Position in File"]
        FILE_SIZE["file.size<br/>Uncompressed Size"]
        CHECKSUM["file.checksum<br/>Integrity Verification"]
        FILTER["file.filter<br/>Post-processing Filter"]
    end
    
    CHUNK --> SLICE
    CHUNK --> OFFSET
    CHUNK --> CHUNK_SIZE
    CHUNK --> COMPRESSION
    CHUNK --> ENCRYPTION
    
    FILE_INFO --> FILE_OFFSET
    FILE_INFO --> FILE_SIZE
    FILE_INFO --> CHECKSUM
    FILE_INFO --> FILTER
```

Sources: [src/setup/data.hpp:44-92](), [src/setup/data.cpp:46-217]()

### Data Entry Loading Process

The `data_entry::load()` method handles version-specific loading logic and configures compression, encryption, and filtering based on the installer version and flags.

| Version Range | Checksum Type | Key Changes |
|---------------|---------------|-------------|
| < 4.0.1 | Adler32 | 32-bit sizes, no file offset |
| 4.0.1 - 4.1.x | CRC32 | Added file offset |
| 4.2.0 - 5.3.8 | MD5 | 64-bit sizes, MD5 checksums |
| 5.3.9 - 6.3.x | SHA1 | SHA1 checksums, ARC4_SHA1 encryption |
| ≥ 6.4.0 | SHA256 | SHA256 checksums, XChaCha20 encryption |

Sources: [src/setup/data.cpp:76-91](), [src/setup/data.cpp:194-204]()

## Setup Component Entries

### File Entry Structure

The `file_entry` represents files to be installed, including their source, destination, and installation options.

```mermaid
graph TB
    subgraph "file_entry Core Fields"
        SOURCE["source<br/>Source Path"]
        DEST["destination<br/>Destination Path"]
        FONT["install_font_name<br/>Font Installation"]
        ASSEMBLY["strong_assembly_name<br/>.NET Assembly Info"]
    end
    
    subgraph "File Metadata"
        LOCATION["location<br/>Data Location Index"]
        ATTRIB["attributes<br/>File Attributes"]
        EXT_SIZE["external_size<br/>External File Size"]
        PERM["permission<br/>Unix Permissions"]
        TYPE["type<br/>file_type enum"]
    end
    
    subgraph "Installation Options"
        OVERWRITE["ConfirmOverwrite<br/>Prompt Before Replace"]
        VERSION_CHECK["IgnoreVersion<br/>Skip Version Checking"]
        READONLY["OverwriteReadOnly<br/>Replace Read-only Files"]
        SHARED["SharedFile<br/>Reference Counting"]
        REGISTER["RegisterServer<br/>COM Registration"]
        ARCH["Bits32/Bits64<br/>Architecture Specific"]
    end
    
    SOURCE --> LOCATION
    DEST --> ATTRIB
    FONT --> EXT_SIZE
    ASSEMBLY --> PERM
    
    LOCATION --> TYPE
    ATTRIB --> OVERWRITE
    EXT_SIZE --> VERSION_CHECK
    PERM --> READONLY
    TYPE --> SHARED
    
    OVERWRITE --> REGISTER
    VERSION_CHECK --> ARCH
```

Sources: [src/setup/file.cpp:74-205](), [src/setup/file.hpp]()

### Registry Entry Structure

The `registry_entry` handles Windows registry modifications during installation.

```mermaid
graph TB
    subgraph "registry_entry Fields"
        KEY["key<br/>Registry Key Path"]
        NAME["name<br/>Value Name"]
        VALUE["value<br/>Binary Value Data"]
        HIVE["hive<br/>Registry Hive"]
        TYPE["type<br/>value_type enum"]
        PERM["permission<br/>Security Descriptor"]
    end
    
    subgraph "Registry Hives"
        HKCR["HKCR<br/>Classes Root"]
        HKCU["HKCU<br/>Current User"]
        HKLM["HKLM<br/>Local Machine"]
        HKU["HKU<br/>Users"]
    end
    
    subgraph "Value Types"
        STRING["String<br/>REG_SZ"]
        EXPAND["ExpandString<br/>REG_EXPAND_SZ"]
        DWORD["DWord<br/>REG_DWORD"]
        BINARY["Binary<br/>REG_BINARY"]
        MULTI["MultiString<br/>REG_MULTI_SZ"]
        QWORD["QWord<br/>REG_QWORD"]
    end
    
    KEY --> HIVE
    NAME --> TYPE
    VALUE --> PERM
    
    HIVE --> HKCR
    HIVE --> HKCU
    HIVE --> HKLM
    HIVE --> HKU
    
    TYPE --> STRING
    TYPE --> EXPAND
    TYPE --> DWORD
    TYPE --> BINARY
    TYPE --> MULTI
    TYPE --> QWORD
```

Sources: [src/setup/registry.cpp:62-134](), [src/setup/registry.hpp]()

## Common Loading Patterns

All setup data structures follow consistent patterns for loading from binary streams and handling version-specific features.

### Universal Loading Sequence

```mermaid
sequenceDiagram
    participant Stream as "std::istream"
    participant Entry as "Entry Structure"
    participant Info as "setup::info"
    participant Flags as "stored_flag_reader"
    
    Stream->>Entry: load(is, info)
    Entry->>Stream: Read basic fields
    Entry->>Stream: Read encoded strings
    Entry->>Entry: load_condition_data()
    Entry->>Entry: load_version_data()
    Entry->>Flags: Initialize flag reader
    Entry->>Flags: Add version-specific flags
    Flags->>Stream: Read flag bits
    Flags->>Entry: Return combined flags
    Entry->>Stream: Read enums and final fields
```

Sources: [src/setup/file.cpp:118-193](), [src/setup/registry.cpp:106-133](), [src/setup/directory.cpp:79-85]()

### Version-Specific Loading Logic

The loading process adapts to different Inno Setup versions using conditional logic:

```mermaid
graph TD
    VERSION_CHECK{"Check Version"}
    PRE_130["< 1.3.0<br/>Skip size field"]
    PRE_400["< 4.0.0<br/>32-bit fields"]
    POST_400[">= 4.0.0<br/>64-bit fields"]
    POST_520[">= 5.2.0<br/>Extended options"]
    
    VERSION_CHECK --> PRE_130
    VERSION_CHECK --> PRE_400
    VERSION_CHECK --> POST_400
    VERSION_CHECK --> POST_520
    
    PRE_130 --> LOAD_STRINGS["Load encoded strings"]
    PRE_400 --> LOAD_STRINGS
    POST_400 --> LOAD_STRINGS
    POST_520 --> LOAD_STRINGS
    
    LOAD_STRINGS --> CONDITION_DATA["load_condition_data()"]
    CONDITION_DATA --> VERSION_DATA["load_version_data()"]
    VERSION_DATA --> FLAGS["Process flags"]
    FLAGS --> COMPLETE["Loading complete"]
```

Sources: [src/setup/data.cpp:50-57](), [src/setup/file.cpp:80-82](), [src/setup/registry.cpp:64-66]()

## Flag System and Options

Setup entries use a sophisticated flag system to represent boolean options that control installation behavior.

### Flag Processing Architecture

```mermaid
graph TB
    subgraph "Flag Processing Flow"
        READER["stored_flag_reader<br/>Bit Stream Reader"]
        VERSION_FLAGS["Version-specific<br/>Flag Definitions"]
        COMBINED["Combined Flags<br/>Bitfield Result"]
    end
    
    subgraph "Common Flag Categories"
        INSTALL["Installation Behavior<br/>OverwriteReadOnly, IgnoreVersion"]
        UNINSTALL["Uninstall Behavior<br/>NeverUninstall, DeleteAfterInstall"]
        ARCH["Architecture<br/>Bits32, Bits64"]
        VALIDATION["Validation<br/>DontVerifyChecksum, NoError"]
    end
    
    READER --> VERSION_FLAGS
    VERSION_FLAGS --> COMBINED
    
    COMBINED --> INSTALL
    COMBINED --> UNINSTALL
    COMBINED --> ARCH
    COMBINED --> VALIDATION
```

Sources: [src/setup/file.cpp:118-193](), [src/setup/registry.cpp:106-133](), [src/util/storedenum.hpp]()

The flag system allows for precise control over installation behavior while maintaining backward compatibility across different Inno Setup versions.

# Setup Data Structures

This document covers the data structures that represent the various setup components found in Inno Setup installer files. These structures model files, registry entries, directories, and other installation elements after they have been parsed from the binary setup format.

For information about parsing setup files and version detection, see [Setup File Parsing and Version Detection](#4.1). For details on the loading mechanism that extracts these structures from setup files, see [File Loading and Offset Management](#4.2).

## Overview of Setup Data Structures

The setup data structures represent the different types of installation components that can be defined in an Inno Setup installer. Each structure corresponds to a specific section type in the Inno Setup script and contains the necessary information to perform the installation operation.

```mermaid
graph TB
    subgraph "Setup Component Types"
        DATA["data_entry<br/>File Content Data"]
        FILE["file_entry<br/>File Installation"]
        REG["registry_entry<br/>Registry Modifications"]
        DIR["directory_entry<br/>Directory Creation"]
        INI["ini_entry<br/>INI File Modifications"]
        DEL["delete_entry<br/>File/Directory Deletion"]
    end
    
    subgraph "Common Base Functionality"
        COND["load_condition_data()"]
        VER["load_version_data()"]
        FLAGS["stored_flag_reader"]
        ENUM["stored_enum"]
    end
    
    subgraph "Loading Infrastructure"
        INFO["setup::info<br/>Version & Header Info"]
        STREAM["std::istream<br/>Binary Data Stream"]
    end
    
    DATA --> COND
    FILE --> COND
    REG --> COND
    DIR --> COND
    INI --> COND
    DEL --> COND
    
    DATA --> VER
    FILE --> VER
    REG --> VER
    DIR --> VER
    INI --> VER
    DEL --> VER
    
    FILE --> FLAGS
    REG --> FLAGS
    DIR --> FLAGS
    INI --> FLAGS
    
    REG --> ENUM
    FILE --> ENUM
    DEL --> ENUM
    
    INFO --> DATA
    INFO --> FILE
    INFO --> REG
    INFO --> DIR
    INFO --> INI
    INFO --> DEL
    
    STREAM --> DATA
    STREAM --> FILE
    STREAM --> REG
    STREAM --> DIR
    STREAM --> INI
    STREAM --> DEL
```

Sources: [src/setup/data.hpp:44-92](), [src/setup/file.cpp:74-205](), [src/setup/registry.cpp:62-134](), [src/setup/directory.cpp:49-87](), [src/setup/ini.cpp:44-67](), [src/setup/delete.cpp:40-53]()

## Core Data Entry Structure

The `data_entry` structure represents the actual file content data stored within the installer. It contains information about compression, encryption, checksums, and file metadata.

### data_entry Structure Layout

```mermaid
graph TB
    subgraph "data_entry Components"
        CHUNK["stream::chunk<br/>Compression & Encryption Info"]
        FILE_INFO["stream::file<br/>File Processing Info"]
        SIZE["uncompressed_size<br/>boost::uint64_t"]
        TIME["timestamp + timestamp_nsec<br/>File Timestamp"]
        VERSION["file_version<br/>boost::uint64_t"]
        FLAGS["options<br/>flags bitfield"]
        SIGN["sign<br/>sign_mode enum"]
    end
    
    subgraph "Chunk Information"
        SLICE["first_slice, last_slice<br/>Multi-part Archive Support"]
        OFFSET["offset, sort_offset<br/>Position in Archive"]
        CHUNK_SIZE["chunk.size<br/>Compressed Size"]
        COMPRESSION["chunk.compression<br/>Compression Method"]
        ENCRYPTION["chunk.encryption<br/>Encryption Method"]
    end
    
    subgraph "File Information"  
        FILE_OFFSET["file.offset<br/>Position in File"]
        FILE_SIZE["file.size<br/>Uncompressed Size"]
        CHECKSUM["file.checksum<br/>Integrity Verification"]
        FILTER["file.filter<br/>Post-processing Filter"]
    end
    
    CHUNK --> SLICE
    CHUNK --> OFFSET
    CHUNK --> CHUNK_SIZE
    CHUNK --> COMPRESSION
    CHUNK --> ENCRYPTION
    
    FILE_INFO --> FILE_OFFSET
    FILE_INFO --> FILE_SIZE
    FILE_INFO --> CHECKSUM
    FILE_INFO --> FILTER
```

Sources: [src/setup/data.hpp:44-92](), [src/setup/data.cpp:46-217]()

### Data Entry Loading Process

The `data_entry::load()` method handles version-specific loading logic and configures compression, encryption, and filtering based on the installer version and flags.

| Version Range | Checksum Type | Key Changes |
|---------------|---------------|-------------|
| < 4.0.1 | Adler32 | 32-bit sizes, no file offset |
| 4.0.1 - 4.1.x | CRC32 | Added file offset |
| 4.2.0 - 5.3.8 | MD5 | 64-bit sizes, MD5 checksums |
| 5.3.9 - 6.3.x | SHA1 | SHA1 checksums, ARC4_SHA1 encryption |
| ≥ 6.4.0 | SHA256 | SHA256 checksums, XChaCha20 encryption |

Sources: [src/setup/data.cpp:76-91](), [src/setup/data.cpp:194-204]()

## Setup Component Entries

### File Entry Structure

The `file_entry` represents files to be installed, including their source, destination, and installation options.

```mermaid
graph TB
    subgraph "file_entry Core Fields"
        SOURCE["source<br/>Source Path"]
        DEST["destination<br/>Destination Path"]
        FONT["install_font_name<br/>Font Installation"]
        ASSEMBLY["strong_assembly_name<br/>.NET Assembly Info"]
    end
    
    subgraph "File Metadata"
        LOCATION["location<br/>Data Location Index"]
        ATTRIB["attributes<br/>File Attributes"]
        EXT_SIZE["external_size<br/>External File Size"]
        PERM["permission<br/>Unix Permissions"]
        TYPE["type<br/>file_type enum"]
    end
    
    subgraph "Installation Options"
        OVERWRITE["ConfirmOverwrite<br/>Prompt Before Replace"]
        VERSION_CHECK["IgnoreVersion<br/>Skip Version Checking"]
        READONLY["OverwriteReadOnly<br/>Replace Read-only Files"]
        SHARED["SharedFile<br/>Reference Counting"]
        REGISTER["RegisterServer<br/>COM Registration"]
        ARCH["Bits32/Bits64<br/>Architecture Specific"]
    end
    
    SOURCE --> LOCATION
    DEST --> ATTRIB
    FONT --> EXT_SIZE
    ASSEMBLY --> PERM
    
    LOCATION --> TYPE
    ATTRIB --> OVERWRITE
    EXT_SIZE --> VERSION_CHECK
    PERM --> READONLY
    TYPE --> SHARED
    
    OVERWRITE --> REGISTER
    VERSION_CHECK --> ARCH
```

Sources: [src/setup/file.cpp:74-205]()

### Registry Entry Structure

The `registry_entry` handles Windows registry modifications during installation.

```mermaid
graph TB
    subgraph "registry_entry Fields"
        KEY["key<br/>Registry Key Path"]
        NAME["name<br/>Value Name"]
        VALUE["value<br/>Binary Value Data"]
        HIVE["hive<br/>Registry Hive"]
        TYPE["type<br/>value_type enum"]
        PERM["permission<br/>Security Descriptor"]
    end
    
    subgraph "Registry Hives"
        HKCR["HKCR<br/>Classes Root"]
        HKCU["HKCU<br/>Current User"]
        HKLM["HKLM<br/>Local Machine"]
        HKU["HKU<br/>Users"]
    end
    
    subgraph "Value Types"
        STRING["String<br/>REG_SZ"]
        EXPAND["ExpandString<br/>REG_EXPAND_SZ"]
        DWORD["DWord<br/>REG_DWORD"]
        BINARY["Binary<br/>REG_BINARY"]
        MULTI["MultiString<br/>REG_MULTI_SZ"]
        QWORD["QWord<br/>REG_QWORD"]
    end
    
    KEY --> HIVE
    NAME --> TYPE
    VALUE --> PERM
    
    HIVE --> HKCR
    HIVE --> HKCU
    HIVE --> HKLM
    HIVE --> HKU
    
    TYPE --> STRING
    TYPE --> EXPAND
    TYPE --> DWORD
    TYPE --> BINARY
    TYPE --> MULTI
    TYPE --> QWORD
```

Sources: [src/setup/registry.cpp:62-134]()

## Common Loading Patterns

All setup data structures follow consistent patterns for loading from binary streams and handling version-specific features.

### Universal Loading Sequence

```mermaid
sequenceDiagram
    participant Stream as "std::istream"
    participant Entry as "Entry Structure"
    participant Info as "setup::info"
    participant Flags as "stored_flag_reader"
    
    Stream->>Entry: "load(is, info)"
    Entry->>Stream: "Read basic fields"
    Entry->>Stream: "Read encoded strings"
    Entry->>Entry: "load_condition_data()"
    Entry->>Entry: "load_version_data()"
    Entry->>Flags: "Initialize flag reader"
    Entry->>Flags: "Add version-specific flags"
    Flags->>Stream: "Read flag bits"
    Flags->>Entry: "Return combined flags"
    Entry->>Stream: "Read enums and final fields"
```

Sources: [src/setup/file.cpp:118-193](), [src/setup/registry.cpp:106-133](), [src/setup/directory.cpp:79-85]()

### Version-Specific Loading Logic

The loading process adapts to different Inno Setup versions using conditional logic:

```mermaid
graph TD
    VERSION_CHECK{"Check Version"}
    PRE_130["< 1.3.0<br/>Skip size field"]
    PRE_400["< 4.0.0<br/>32-bit fields"]
    POST_400[">= 4.0.0<br/>64-bit fields"]
    POST_520[">= 5.2.0<br/>Extended options"]
    
    VERSION_CHECK --> PRE_130
    VERSION_CHECK --> PRE_400
    VERSION_CHECK --> POST_400
    VERSION_CHECK --> POST_520
    
    PRE_130 --> LOAD_STRINGS["Load encoded strings"]
    PRE_400 --> LOAD_STRINGS
    POST_400 --> LOAD_STRINGS
    POST_520 --> LOAD_STRINGS
    
    LOAD_STRINGS --> CONDITION_DATA["load_condition_data()"]
    CONDITION_DATA --> VERSION_DATA["load_version_data()"]
    VERSION_DATA --> FLAGS["Process flags"]
    FLAGS --> COMPLETE["Loading complete"]
```

Sources: [src/setup/data.cpp:50-57](), [src/setup/file.cpp:80-82](), [src/setup/registry.cpp:64-66]()

## Flag System and Options

Setup entries use a sophisticated flag system to represent boolean options that control installation behavior.

### Flag Processing Architecture

```mermaid
graph TB
    subgraph "Flag Processing Flow"
        READER["stored_flag_reader<br/>Bit Stream Reader"]
        VERSION_FLAGS["Version-specific<br/>Flag Definitions"]
        COMBINED["Combined Flags<br/>Bitfield Result"]
    end
    
    subgraph "Common Flag Categories"
        INSTALL["Installation Behavior<br/>OverwriteReadOnly, IgnoreVersion"]
        UNINSTALL["Uninstall Behavior<br/>NeverUninstall, DeleteAfterInstall"]
        ARCH["Architecture<br/>Bits32, Bits64"]
        VALIDATION["Validation<br/>DontVerifyChecksum, NoError"]
    end
    
    READER --> VERSION_FLAGS
    VERSION_FLAGS --> COMBINED
    
    COMBINED --> INSTALL
    COMBINED --> UNINSTALL
    COMBINED --> ARCH
    COMBINED --> VALIDATION
```

Sources: [src/setup/file.cpp:118-193](), [src/setup/registry.cpp:106-133](), [src/util/storedenum.hpp]()

The flag system allows for precise control over installation behavior while maintaining backward compatibility across different Inno Setup versions.

---

# Page: Stream Processing Pipeline

# Stream Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stream/block.cpp](src/stream/block.cpp)
- [src/stream/block.hpp](src/stream/block.hpp)
- [src/stream/chunk.cpp](src/stream/chunk.cpp)
- [src/stream/chunk.hpp](src/stream/chunk.hpp)
- [src/stream/lzma.hpp](src/stream/lzma.hpp)
- [src/stream/slice.cpp](src/stream/slice.cpp)
- [src/stream/slice.hpp](src/stream/slice.hpp)
- [src/util/unique_ptr.hpp](src/util/unique_ptr.hpp)

</details>



The Stream Processing Pipeline is the core system responsible for reading, decompressing, and decrypting data from Inno Setup installer files. This pipeline handles both embedded data within setup executables and external multi-part archive files, providing a unified abstraction for accessing compressed and encrypted content.

For information about setup file parsing and version detection that feeds into this pipeline, see [Setup File Parsing and Version Detection](#4.1). For details about file extraction that consumes the output of this pipeline, see [File Extraction and Processing Logic](#2.2).

## Architecture Overview

The stream processing pipeline consists of three main layers that work together to transform raw installer data into accessible file content:

```mermaid
graph TB
    subgraph "Input Sources"
        EMBEDDED["Embedded Data<br/>setup.exe + offset"]
        EXTERNAL["External Slices<br/>setup-1.bin, setup-2.bin"]
    end
    
    subgraph "Slice Layer"
        SLICE_READER["slice_reader<br/>Multi-file abstraction"]
        SLICE_FILENAME["slice_filename()<br/>Naming convention"]
        SLICE_SEEK["seek()<br/>Position management"]
    end
    
    subgraph "Chunk Layer" 
        CHUNK_READER["chunk_reader::get()<br/>Decompression pipeline"]
        COMPRESSION["Compression Filters<br/>Stored, Zlib, BZip2, LZMA1/2"]
        ENCRYPTION["Encryption Filters<br/>ARC4_MD5, ARC4_SHA1, XChaCha20"]
    end
    
    subgraph "Block Layer"
        BLOCK_READER["block_reader::get()<br/>Header processing"]
        BLOCK_FILTER["inno_block_filter<br/>CRC32 validation"]
        BLOCK_COMPRESSION["Block Compression<br/>Stored, Zlib, LZMA1"]
    end
    
    subgraph "Output Streams"
        CHAIN["boost::iostreams::chain<br/>Filter pipeline"]
        FILTERING_STREAM["boost::iostreams::filtering_istream<br/>Header blocks"]
    end
    
    EMBEDDED --> SLICE_READER
    EXTERNAL --> SLICE_READER
    SLICE_READER --> SLICE_FILENAME
    SLICE_READER --> SLICE_SEEK
    
    SLICE_READER --> CHUNK_READER
    CHUNK_READER --> COMPRESSION
    CHUNK_READER --> ENCRYPTION
    COMPRESSION --> CHAIN
    ENCRYPTION --> CHAIN
    
    SLICE_READER --> BLOCK_READER
    BLOCK_READER --> BLOCK_FILTER
    BLOCK_READER --> BLOCK_COMPRESSION
    BLOCK_FILTER --> FILTERING_STREAM
    BLOCK_COMPRESSION --> FILTERING_STREAM
```

**Sources:** [src/stream/slice.hpp:46-156](), [src/stream/chunk.hpp:103-126](), [src/stream/block.hpp:53-83]()

## Slice Management and Multi-file Support

The `slice_reader` class provides a unified interface for reading data from either embedded sources or external multi-part files. It abstracts the complexity of managing multiple files and presents them as a continuous data stream.

### Slice Reader Configuration

| Constructor | Purpose | Key Parameters |
|-------------|---------|----------------|
| `slice_reader(std::istream*, uint32_t)` | Embedded data reading | Stream pointer, data offset |
| `slice_reader(path, basename, basename2, slice_count)` | External slices | Directory, base names, slices per disk |

### File Naming Convention

External slice files follow a specific naming pattern implemented in `slice_filename()`:

```mermaid
graph LR
    subgraph "Single Slice Per Disk"
        BASE1["basename"] --> DASH1["-"] --> NUM1["slice + 1"] --> EXT1[".bin"]
        NUM1 --> RESULT1["setup-1.bin<br/>setup-2.bin"]
    end
    
    subgraph "Multiple Slices Per Disk"
        BASE2["basename"] --> DASH2["-"] --> MAJOR["major = slice/count + 1"] --> MINOR["minor = 'a' + slice%count"] --> EXT2[".bin"]
        MAJOR --> RESULT2["setup-1a.bin<br/>setup-1b.bin<br/>setup-2a.bin"]
    end
```

The system supports case-insensitive file matching through `open_file_case_insensitive()` for cross-platform compatibility.

**Sources:** [src/stream/slice.cpp:143-164](), [src/stream/slice.cpp:166-177](), [src/stream/slice.hpp:85-118]()

### Slice Validation and Magic Numbers

Each external slice file contains validation headers with magic number identification:

| Magic Number | Description |
|--------------|-------------|
| `idska16\x1a` | 16-bit slice identifier |
| `idska32\x1a` | 32-bit slice identifier |

The slice size is stored after the magic number and validated against the actual file size to ensure data integrity.

**Sources:** [src/stream/slice.cpp:46-49](), [src/stream/slice.cpp:107-138]()

## Chunk Processing and Decompression

The `chunk_reader` creates processing pipelines using Boost.Iostreams filter chains to handle decompression and decryption. Each chunk contains metadata specifying its compression and encryption methods.

### Chunk Structure

```mermaid
graph TB
    subgraph "Chunk Metadata"
        CHUNK_STRUCT["struct chunk"]
        FIRST_SLICE["first_slice<br/>uint32_t"]
        LAST_SLICE["last_slice<br/>uint32_t"] 
        OFFSET["offset<br/>uint32_t"]
        SIZE["size<br/>uint64_t"]
        COMPRESSION_METHOD["compression<br/>compression_method"]
        ENCRYPTION_METHOD["encryption<br/>encryption_method"]
    end
    
    CHUNK_STRUCT --> FIRST_SLICE
    CHUNK_STRUCT --> LAST_SLICE
    CHUNK_STRUCT --> OFFSET
    CHUNK_STRUCT --> SIZE
    CHUNK_STRUCT --> COMPRESSION_METHOD
    CHUNK_STRUCT --> ENCRYPTION_METHOD
    
    subgraph "Processing Pipeline"
        MAGIC_CHECK["Magic Number Check<br/>'zlb\\x1a'"]
        DECRYPT_FILTER["Decryption Filter<br/>Optional"]
        DECOMPRESS_FILTER["Decompression Filter<br/>Based on method"]
        RESTRICT_FILTER["Size Restriction<br/>chunk.size bytes"]
    end
    
    CHUNK_STRUCT --> MAGIC_CHECK
    MAGIC_CHECK --> DECRYPT_FILTER
    DECRYPT_FILTER --> DECOMPRESS_FILTER
    DECOMPRESS_FILTER --> RESTRICT_FILTER
```

**Sources:** [src/stream/chunk.hpp:79-95](), [src/stream/chunk.cpp:159-224]()

### Compression Methods

The system supports multiple compression algorithms:

| Method | Enum Value | Implementation |
|--------|------------|----------------|
| Uncompressed | `Stored` | No filter applied |
| Deflate | `Zlib` | `boost::iostreams::zlib_decompressor` |
| Bzip2 | `BZip2` | `boost::iostreams::bzip2_decompressor` |
| LZMA1 | `LZMA1` | `inno_lzma1_decompressor` |
| LZMA2 | `LZMA2` | `inno_lzma2_decompressor` |

**Sources:** [src/stream/chunk.hpp:54-62](), [src/stream/chunk.cpp:172-185]()

### Encryption and Decryption

Encrypted chunks use various methods with key derivation based on user-provided passwords:

```mermaid
graph LR
    subgraph "ARC4 Encryption"
        SALT["8-byte salt<br/>from chunk header"]
        PASSWORD["User password"]
        HASH_FUNC["MD5 or SHA1<br/>hasher"]
        DERIVED_KEY["Derived key<br/>20 or 16 bytes"]
        ARC4_FILTER["inno_arc4_crypter<br/>1000 byte discard"]
    end
    
    subgraph "XChaCha20 Encryption"  
        KEY_NONCE["32-byte key +<br/>24-byte nonce"]
        XOR_OFFSET["XOR with chunk.offset"]
        XOR_SLICE["XOR with chunk.first_slice"] 
        XCHACHA20_FILTER["inno_xchacha20_crypter"]
    end
    
    SALT --> HASH_FUNC
    PASSWORD --> HASH_FUNC
    HASH_FUNC --> DERIVED_KEY
    DERIVED_KEY --> ARC4_FILTER
    
    KEY_NONCE --> XOR_OFFSET
    XOR_OFFSET --> XOR_SLICE
    XOR_SLICE --> XCHACHA20_FILTER
```

**Sources:** [src/stream/chunk.cpp:55-128](), [src/stream/chunk.cpp:187-219]()

## Block Processing for Headers

The `block_reader` handles compressed header blocks that contain setup metadata. These blocks use a different format from regular chunks and include CRC32 validation.

### Block Structure and Validation

```mermaid
graph TB
    subgraph "Block Header"
        EXPECTED_CRC["Expected CRC32<br/>4 bytes"]
        STORED_SIZE["Stored Size<br/>4 bytes"]
        COMPRESSION_FLAG["Compression Flag<br/>1 byte (v4.0.9+)"]
        HEADER_CRC["Header CRC32<br/>Validation"]
    end
    
    subgraph "Block Data"
        SUBBLOCKS["4096-byte Subblocks"]
        SUBBLOCK_CRC["CRC32 per subblock<br/>4 bytes each"]
        BLOCK_FILTER["inno_block_filter<br/>CRC32 validation"]
    end
    
    subgraph "Decompression"
        STORED_METHOD["Stored<br/>No compression"]
        ZLIB_METHOD["Zlib<br/>Pre v4.1.6"]
        LZMA1_METHOD["LZMA1<br/>v4.1.6+"]
    end
    
    EXPECTED_CRC --> HEADER_CRC
    STORED_SIZE --> HEADER_CRC
    COMPRESSION_FLAG --> HEADER_CRC
    
    HEADER_CRC --> BLOCK_FILTER
    SUBBLOCKS --> BLOCK_FILTER
    SUBBLOCK_CRC --> BLOCK_FILTER
    
    BLOCK_FILTER --> STORED_METHOD
    BLOCK_FILTER --> ZLIB_METHOD
    BLOCK_FILTER --> LZMA1_METHOD
```

The `inno_block_filter` reads data in 4096-byte chunks, each preceded by a CRC32 checksum, and validates integrity before passing data to the decompression layer.

**Sources:** [src/stream/block.cpp:153-212](), [src/stream/block.cpp:68-137]()

## LZMA Decompression Support

LZMA support is conditional based on build configuration and provides specialized decompressors for Inno Setup's variant formats.

### LZMA Stream Formats

| Format | Implementation | Header Format |
|--------|----------------|---------------|
| LZMA1 | `inno_lzma1_decompressor_impl` | Properties (5 bytes) + Dictionary size, no uncompressed size |
| LZMA2 | `inno_lzma2_decompressor_impl` | Raw LZMA2 with dictionary size as single byte |

The LZMA1 format differs from standard LZMA Alone files by omitting the uncompressed size field, requiring special handling in the decompressor implementation.

**Sources:** [src/stream/lzma.hpp:77-93](), [src/stream/lzma.hpp:95-102](), [src/stream/lzma.hpp:114-132]()

### Error Handling

The stream processing pipeline uses specific exception types for different error conditions:

| Exception | Usage | Thrown By |
|-----------|-------|-----------|
| `slice_error` | Slice file operations | `slice_reader` methods |
| `chunk_error` | Chunk processing | `chunk_reader::get()` |
| `block_error` | Block validation | `block_reader::get()`, `inno_block_filter` |
| `lzma_error` | LZMA decompression | LZMA filter implementations |

**Sources:** [src/stream/slice.hpp:40-44](), [src/stream/chunk.hpp:47-52](), [src/stream/block.hpp:42-46](), [src/stream/lzma.hpp:42-53]()

---

# Page: Stream Architecture and Chunk Processing

# Stream Architecture and Chunk Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stream/block.cpp](src/stream/block.cpp)
- [src/stream/block.hpp](src/stream/block.hpp)
- [src/stream/chunk.cpp](src/stream/chunk.cpp)
- [src/stream/chunk.hpp](src/stream/chunk.hpp)
- [src/stream/lzma.hpp](src/stream/lzma.hpp)

</details>



This document covers the stream processing pipeline that handles decompression, decryption, and data validation for Inno Setup installer files. The stream architecture operates in layers, with chunk processing handling compressed file data and block processing managing setup headers.

For information about slice management and multi-file support, see [Slice Management and Multi-file Support](#5.2). For file filtering and executable decoding, see [File Filters and Executable Decoding](#5.3).

## Stream Processing Architecture

The stream processing system uses a layered architecture built on top of Boost.Iostreams filter chains. Each layer adds specific functionality for handling Inno Setup's data formats.

```mermaid
graph TB
    subgraph "Input Layer"
        SLICE_READER["slice_reader"]
        INPUT_SOURCE["Input Sources"]
    end
    
    subgraph "Processing Layers"
        CHUNK_READER["chunk_reader"]
        BLOCK_READER["block_reader"]
    end
    
    subgraph "Filter Chain Components"
        COMPRESSION["Compression Filters"]
        ENCRYPTION["Encryption Filters"]
        VALIDATION["CRC32 Validation"]
        RESTRICTION["Stream Restriction"]
    end
    
    subgraph "Output Layer"
        FILTER_CHAIN["boost::iostreams::chain"]
        DECOMPRESSED["Decompressed Data"]
    end
    
    INPUT_SOURCE --> SLICE_READER
    SLICE_READER --> CHUNK_READER
    SLICE_READER --> BLOCK_READER
    
    CHUNK_READER --> COMPRESSION
    CHUNK_READER --> ENCRYPTION
    BLOCK_READER --> VALIDATION
    
    COMPRESSION --> FILTER_CHAIN
    ENCRYPTION --> FILTER_CHAIN
    VALIDATION --> FILTER_CHAIN
    RESTRICTION --> FILTER_CHAIN
    
    FILTER_CHAIN --> DECOMPRESSED
```

**Sources:** [src/stream/chunk.hpp:20-134](), [src/stream/block.hpp:20-87]()

## Chunk Processing System

The chunk processing system handles compressed and encrypted file data stored in Inno Setup installers. The `chunk` struct defines metadata, while `chunk_reader` creates filter chains for decompression and decryption.

### Chunk Data Structure

```mermaid
graph LR
    subgraph "chunk struct"
        FIRST_SLICE["first_slice<br/>uint32_t"]
        LAST_SLICE["last_slice<br/>uint32_t"]
        OFFSET["offset<br/>uint32_t"]
        SIZE["size<br/>uint64_t"]
        COMPRESSION["compression<br/>compression_method"]
        ENCRYPTION["encryption<br/>encryption_method"]
    end
    
    subgraph "Compression Methods"
        STORED["Stored"]
        ZLIB["Zlib"]
        BZIP2["BZip2"]
        LZMA1_C["LZMA1"]
        LZMA2_C["LZMA2"]
    end
    
    subgraph "Encryption Methods"
        PLAINTEXT["Plaintext"]
        ARC4_MD5["ARC4_MD5"]
        ARC4_SHA1["ARC4_SHA1"]
        XCHACHA20["XChaCha20"]
    end
    
    COMPRESSION --> STORED
    COMPRESSION --> ZLIB
    COMPRESSION --> BZIP2
    COMPRESSION --> LZMA1_C
    COMPRESSION --> LZMA2_C
    
    ENCRYPTION --> PLAINTEXT
    ENCRYPTION --> ARC4_MD5
    ENCRYPTION --> ARC4_SHA1
    ENCRYPTION --> XCHACHA20
```

**Sources:** [src/stream/chunk.hpp:79-95](), [src/stream/chunk.hpp:55-70]()

### Chunk Reader Processing Flow

The `chunk_reader::get()` method creates a filter chain by sequentially adding compression and encryption filters based on chunk metadata.

```mermaid
graph TD
    START["chunk_reader::get()"]
    SEEK["base.seek(chunk.first_slice, chunk.offset)"]
    MAGIC["Verify chunk magic 'zlb\\x1a'"]
    
    subgraph "Filter Chain Construction"
        CHAIN["boost::iostreams::chain<input>"]
        
        subgraph "Compression Filter Selection"
            COMP_SWITCH["switch(chunk.compression)"]
            ZLIB_FILTER["push(zlib_decompressor)"]
            BZIP2_FILTER["push(bzip2_decompressor)"]
            LZMA1_FILTER["push(inno_lzma1_decompressor)"]
            LZMA2_FILTER["push(inno_lzma2_decompressor)"]
        end
        
        subgraph "Encryption Filter Selection"
            ENC_SWITCH["switch(chunk.encryption)"]
            ARC4_FILTER["push(inno_arc4_crypter)"]
            XCHACHA20_FILTER["push(inno_xchacha20_crypter)"]
        end
        
        RESTRICT_FILTER["push(restrict(base, chunk.size))"]
    end
    
    RETURN["return filter chain pointer"]
    
    START --> SEEK
    SEEK --> MAGIC
    MAGIC --> CHAIN
    CHAIN --> COMP_SWITCH
    COMP_SWITCH --> ZLIB_FILTER
    COMP_SWITCH --> BZIP2_FILTER
    COMP_SWITCH --> LZMA1_FILTER
    COMP_SWITCH --> LZMA2_FILTER
    
    CHAIN --> ENC_SWITCH
    ENC_SWITCH --> ARC4_FILTER
    ENC_SWITCH --> XCHACHA20_FILTER
    
    CHAIN --> RESTRICT_FILTER
    RESTRICT_FILTER --> RETURN
```

**Sources:** [src/stream/chunk.cpp:159-224]()

### Encryption Filters

The system implements custom encryption filters for ARC4 and XChaCha20 algorithms used by Inno Setup.

| Encryption Method | Filter Class | Key Derivation |
|-------------------|--------------|----------------|
| ARC4_MD5 | `inno_arc4_crypter` | MD5(salt + password) |
| ARC4_SHA1 | `inno_arc4_crypter` | SHA1(salt + password) |
| XChaCha20 | `inno_xchacha20_crypter` | Direct key + nonce manipulation |

**Sources:** [src/stream/chunk.cpp:58-128](), [src/stream/chunk.cpp:189-218]()

## Block Processing System

The block processing system handles setup header data stored in compressed and checksummed blocks. Each block contains 4096-byte chunks with CRC32 validation.

### Block Reader Architecture

```mermaid
graph TD
    START["block_reader::get()"]
    
    subgraph "Header Processing"
        READ_CHECKSUM["Read expected CRC32"]
        INIT_CRC["Initialize actual_checksum"]
        READ_SIZE["Read block size"]
        READ_COMPRESSION["Read compression flag"]
        VERIFY_HEADER["Verify header CRC32"]
    end
    
    subgraph "Filter Chain Setup"
        CREATE_STREAM["Create filtering_istream"]
        
        subgraph "Compression Selection"
            COMP_SWITCH["switch(compression)"]
            ZLIB_DECOMP["push(zlib_decompressor)"]
            LZMA1_DECOMP["push(inno_lzma1_decompressor)"]
            STORED_DECOMP["No compression filter"]
        end
        
        BLOCK_FILTER["push(inno_block_filter)"]
        RESTRICT["push(restrict(base, stored_size))"]
    end
    
    RETURN_STREAM["Return stream pointer"]
    
    START --> READ_CHECKSUM
    READ_CHECKSUM --> INIT_CRC
    INIT_CRC --> READ_SIZE
    READ_SIZE --> READ_COMPRESSION
    READ_COMPRESSION --> VERIFY_HEADER
    
    VERIFY_HEADER --> CREATE_STREAM
    CREATE_STREAM --> COMP_SWITCH
    COMP_SWITCH --> ZLIB_DECOMP
    COMP_SWITCH --> LZMA1_DECOMP  
    COMP_SWITCH --> STORED_DECOMP
    
    CREATE_STREAM --> BLOCK_FILTER
    BLOCK_FILTER --> RESTRICT
    RESTRICT --> RETURN_STREAM
```

**Sources:** [src/stream/block.cpp:153-212]()

### Block Filter Implementation

The `inno_block_filter` class validates CRC32 checksums for each 4096-byte chunk within a block.

```mermaid
graph LR
    subgraph "inno_block_filter Processing"
        READ_CRC["Read 4-byte CRC32"]
        READ_CHUNK["Read up to 4096 bytes"]
        CALC_CRC["Calculate actual CRC32"]
        VERIFY["Verify CRC32 match"]
        BUFFER["Store in internal buffer"]
        SERVE["Serve data on read requests"]
    end
    
    subgraph "Error Conditions"
        CRC_MISMATCH["block_error: CRC32 mismatch"]
        UNEXPECTED_END["block_error: unexpected end"]
    end
    
    READ_CRC --> READ_CHUNK
    READ_CHUNK --> CALC_CRC
    CALC_CRC --> VERIFY
    VERIFY --> BUFFER
    BUFFER --> SERVE
    
    VERIFY --> CRC_MISMATCH
    READ_CHUNK --> UNEXPECTED_END
```

**Sources:** [src/stream/block.cpp:68-137]()

## Compression and Encryption Support

The system supports multiple compression and encryption methods with conditional compilation for optional features.

### Compression Methods

| Method | Implementation | Usage |
|--------|----------------|-------|
| Stored | No compression | Direct data pass-through |
| Zlib | `boost::iostreams::zlib_decompressor` | Standard zlib compression |
| BZip2 | `boost::iostreams::bzip2_decompressor` | BZip2 compression |
| LZMA1 | `inno_lzma1_decompressor` | Custom LZMA1 implementation |
| LZMA2 | `inno_lzma2_decompressor` | Custom LZMA2 implementation |

### LZMA Support

LZMA decompression is conditionally compiled based on the `INNOEXTRACT_HAVE_LZMA` macro. The system uses custom implementations that handle Inno Setup's specific LZMA format variations.

```mermaid
graph TB
    subgraph "LZMA Support"
        LZMA_CHECK["#if INNOEXTRACT_HAVE_LZMA"]
        LZMA1_IMPL["inno_lzma1_decompressor_impl"]
        LZMA2_IMPL["inno_lzma2_decompressor_impl"]
        BASE_IMPL["lzma_decompressor_impl_base"]
        
        LZMA_ERROR["lzma_error exception"]
    end
    
    subgraph "Fallback Behavior"
        LZMA_DISABLED["throw chunk_error<br/>LZMA not supported"]
    end
    
    LZMA_CHECK --> LZMA1_IMPL
    LZMA_CHECK --> LZMA2_IMPL
    LZMA1_IMPL --> BASE_IMPL
    LZMA2_IMPL --> BASE_IMPL
    BASE_IMPL --> LZMA_ERROR
    
    LZMA_CHECK --> LZMA_DISABLED
```

**Sources:** [src/stream/lzma.hpp:31-138](), [src/stream/chunk.cpp:176-183]()

### Encryption Implementation

Encryption support is controlled by the `INNOEXTRACT_HAVE_DECRYPTION` macro and implements ARC4 and XChaCha20 algorithms.

```mermaid
graph TB
    subgraph "ARC4 Encryption"
        ARC4_INIT["arc4.init(key, length)"]
        ARC4_DISCARD["arc4.discard(1000)"]
        ARC4_CRYPT["arc4.crypt(dest, dest, n)"]
    end
    
    subgraph "XChaCha20 Encryption"
        XCHACHA_INIT["xchacha20.init(key, nonce)"]
        NONCE_MANIP["Nonce manipulation with<br/>chunk.offset ^ nonce<br/>chunk.first_slice ^ nonce"]
        XCHACHA_CRYPT["xchacha20.crypt(dest, dest, n)"]
    end
    
    subgraph "Key Derivation"
        SALT_READ["Read 8-byte salt"]
        HASH_CALC["hasher.update(salt + key)"]
        FINAL_KEY["hasher.finalize()"]
    end
    
    SALT_READ --> HASH_CALC
    HASH_CALC --> FINAL_KEY
    FINAL_KEY --> ARC4_INIT
    ARC4_INIT --> ARC4_DISCARD
    ARC4_DISCARD --> ARC4_CRYPT
    
    FINAL_KEY --> XCHACHA_INIT
    XCHACHA_INIT --> NONCE_MANIP
    NONCE_MANIP --> XCHACHA_CRYPT
```

**Sources:** [src/stream/chunk.cpp:69-91](), [src/stream/chunk.cpp:107-127](), [src/stream/chunk.cpp:190-215]()

---

# Page: Slice Management and Multi-file Support

# Slice Management and Multi-file Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stream/slice.cpp](src/stream/slice.cpp)
- [src/stream/slice.hpp](src/stream/slice.hpp)
- [src/util/unique_ptr.hpp](src/util/unique_ptr.hpp)

</details>



This document covers the slice management system in innoextract, which provides a unified interface for reading setup data from either embedded sources within a single installer executable or from multiple external data files (.bin files). The `slice_reader` class abstracts these different data sources and handles automatic slice switching during read operations.

For information about the higher-level stream processing architecture, see [Stream Architecture and Chunk Processing](#5.1). For details about file filtering and executable decoding that operates on the data provided by slice management, see [File Filters and Executable Decoding](#5.3).

## Overview

The slice management system handles two distinct scenarios for accessing Inno Setup installer data:

1. **Single-file mode**: Setup data embedded within the installer executable at a specific offset
2. **Multi-file mode**: Setup data distributed across multiple external `.bin` files with specific naming conventions

The `slice_reader` class provides a unified interface that automatically manages slice boundaries, file opening, and data validation regardless of the underlying storage method.

## Slice Reader Architecture

```mermaid
classDiagram
    class slice_reader {
        -boost::uint32_t data_offset
        -path_type dir
        -string base_file
        -string base_file2
        -size_t slices_per_disk
        -size_t current_slice
        -boost::uint32_t slice_size
        -util::ifstream ifs
        -istream* is
        +slice_reader(istream*, offset)
        +slice_reader(dirname, basename, basename2, disk_slice_count)
        +bool seek(slice, offset)
        +streamsize read(buffer, bytes)
        +slice_filename(basename, slice, slices_per_disk)
        -void seek(slice)
        -bool open_file(path)
        -bool open_file_case_insensitive(dirname, filename)
        -void open(slice)
    }
    
    class slice_error {
        +slice_error(msg)
    }
    
    class boost_iostreams_source {
        <<interface>>
    }
    
    slice_reader --|> boost_iostreams_source
    slice_reader ..> slice_error : throws
    
    note for slice_reader : "Handles both embedded data\n(single file) and external\nslices (multi-file)"
```

Sources: [src/stream/slice.hpp:57-154](), [src/stream/slice.cpp:53-263]()

## Construction Modes

The `slice_reader` supports two construction modes based on the data source:

### Single-file Constructor

```mermaid
graph LR
    A["Setup Executable"] --> B["slice_reader constructor"]
    B --> C["data_offset != 0"]
    C --> D["Read from embedded data"]
    D --> E["Seeking limited to slice 0"]
    
    B --> F["Stream positioned at offset"]
    F --> G["slice_size calculated from file end"]
```

The single-file constructor `slice_reader(std::istream * istream, boost::uint32_t offset)` is used when setup data is embedded within the installer executable. The `data_offset` parameter specifies where the setup data begins within the file.

### Multi-file Constructor

```mermaid
graph LR
    A["Directory Path"] --> B["slice_reader constructor"]
    C["Base Filename"] --> B
    D["Fallback Filename"] --> B
    E["Slices Per Disk"] --> B
    
    B --> F["data_offset = 0"]
    F --> G["File discovery on demand"]
    G --> H["Case-insensitive search"]
    H --> I["Magic number validation"]
```

The multi-file constructor `slice_reader(const path_type & dirname, const std::string & basename, const std::string & basename2, size_t disk_slice_count)` is used for external slice files distributed across multiple `.bin` files.

Sources: [src/stream/slice.hpp:88-118](), [src/stream/slice.cpp:53-73]()

## File Naming Convention

The multi-file mode uses a specific naming convention for slice files:

| Configuration | Naming Pattern | Example |
|---------------|----------------|---------|
| Single slice per disk | `basename-N.bin` | `setup-1.bin`, `setup-2.bin` |
| Multiple slices per disk | `basename-NL.bin` | `setup-1a.bin`, `setup-1b.bin`, `setup-2a.bin` |

Where:
- `N` = disk number = `(slice / slices_per_disk) + 1`
- `L` = slice letter = `'a' + (slice % slices_per_disk)`

The `slice_filename()` static method implements這個這個 naming logic:

```mermaid
flowchart TD
    A["slice_filename(basename, slice, slices_per_disk)"] --> B{"slices_per_disk == 1?"}
    B -->|Yes| C["basename-N.bin"]
    B -->|No| D["basename-NL.bin"]
    
    C --> E["N = slice + 1"]
    D --> F["N = (slice / slices_per_disk) + 1"]
    D --> G["L = 'a' + (slice % slices_per_disk)"]
    
    F --> H["Combine components"]
    G --> H
    E --> H
    H --> I["Return filename string"]
```

Sources: [src/stream/slice.cpp:143-164]()

## Slice Validation and Magic Numbers

Each external slice file begins with a magic number to identify it as a valid Inno Setup slice:

| Magic Number | Purpose |
|-------------|---------|
| `idska16\x1a` | 16-bit slice identifier |
| `idska32\x1a` | 32-bit slice identifier |

The validation process follows this sequence:

```mermaid
sequenceDiagram
    participant SR as slice_reader
    participant FS as File System
    participant File as Slice File
    
    SR->>FS: Open slice file
    FS->>File: Read first 8 bytes
    File->>SR: Magic number bytes
    SR->>SR: Compare against slice_ids[]
    alt Valid magic number
        SR->>File: Read slice_size (uint32)
        File->>SR: Size value
        SR->>SR: Validate size against file length
        alt Size valid
            SR->>SR: File ready for reading
        else Size invalid
            SR->>SR: Throw slice_error
        end
    else Invalid magic number
        SR->>SR: Throw slice_error
    end
```

Sources: [src/stream/slice.cpp:46-49](), [src/stream/slice.cpp:107-138]()

## File Discovery and Case-Insensitive Search

The multi-file mode implements a fallback strategy for locating slice files:

```mermaid
flowchart TD
    A["open(slice)"] --> B["Generate primary filename"]
    B --> C["Try dir/primary_file"]
    C --> D{"File exists?"}
    D -->|Yes| E["open_file(path)"]
    D -->|No| F["Generate fallback filename"]
    
    F --> G["Try dir/fallback_file"]
    G --> H{"File exists?"}
    H -->|Yes| E
    H -->|No| I["Case-insensitive search primary"]
    
    I --> J["open_file_case_insensitive()"]
    J --> K{"Found match?"}
    K -->|Yes| E
    K -->|No| L["Case-insensitive search fallback"]
    
    L --> M["open_file_case_insensitive()"]
    M --> N{"Found match?"}
    N -->|Yes| E
    N -->|No| O["Throw slice_error"]
    
    E --> P["Validate magic & size"]
    P --> Q["File ready"]
```

The case-insensitive search iterates through all files in the directory using `boost::filesystem::directory_iterator` and compares filenames using `boost::iequals()`.

Sources: [src/stream/slice.cpp:179-209](), [src/stream/slice.cpp:166-177]()

## Read Operations and Automatic Slice Switching

The `read()` method handles automatic slice switching when reading across slice boundaries:

```mermaid
stateDiagram-v2
    [*] --> ReadFromCurrentSlice
    ReadFromCurrentSlice --> CheckPosition: read_pos > slice_size?
    CheckPosition --> SwitchToNextSlice: Yes
    CheckPosition --> ReadChunk: No
    
    SwitchToNextSlice --> OpenNextSlice: seek(current_slice + 1)
    OpenNextSlice --> CheckNewPosition: Check new read_pos
    CheckNewPosition --> ReadChunk: Position valid
    CheckNewPosition --> [*]: End of data
    
    ReadChunk --> UpdateCounters: Read min(remaining, bytes)
    UpdateCounters --> ReadFromCurrentSlice: More bytes needed
    UpdateCounters --> [*]: Read complete
```

The read operation calculates the remaining bytes in the current slice and automatically switches to the next slice when necessary, providing a seamless reading experience across multiple files.

Sources: [src/stream/slice.cpp:228-261]()

## Error Handling

The slice management system uses the `slice_error` exception class for error reporting:

| Error Condition | Error Message Pattern |
|-----------------|----------------------|
| Seek failure in single-file mode | "could not seek to data" |
| Cannot change slices in single-file | "cannot change slices in single-file setup" |
| Invalid magic number | "bad slice magic number in \"filename\"" |
| Cannot read slice size | "could not read slice size in \"filename\"" |
| Invalid slice size | "bad slice size in filename: size > file_size" |
| Cannot open slice file | "could not open slice N: filename [or fallback]" |

The error handling ensures that invalid slice files are detected early and provides meaningful error messages for debugging multi-file setup issues.

Sources: [src/stream/slice.hpp:39-44](), [src/stream/slice.cpp:64](), [src/stream/slice.cpp:82](), [src/stream/slice.cpp:110](), [src/stream/slice.cpp:121](), [src/stream/slice.cpp:127](), [src/stream/slice.cpp:203-208]()

---

# Page: File Filters and Executable Decoding

# File Filters and Executable Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stream/exefilter.hpp](src/stream/exefilter.hpp)
- [src/stream/file.cpp](src/stream/file.cpp)
- [src/stream/file.hpp](src/stream/file.hpp)

</details>



This page documents the file filter system used to decode executable files that have been pre-processed by Inno Setup for better compression. The system reverses transformations applied to x86 CALL and JMP instructions to restore original executable functionality.

For information about general stream processing architecture, see [Stream Architecture and Chunk Processing](#5.1). For details about slice management, see [Slice Management and Multi-file Support](#5.2).

## Overview

The file filter system in innoextract handles the decoding of executable files that have been pre-processed by Inno Setup to improve compression ratios. Inno Setup modifies x86 CALL and JMP instructions in executable files by converting relative addresses to absolute addresses, which creates more predictable patterns that compress better. The innoextract filter system reverses this transformation during extraction.

The system supports multiple filter types depending on the Inno Setup version and includes specialized handling for different instruction encoding schemes used across Inno Setup versions.

Sources: [src/stream/exefilter.hpp:21-26](), [src/stream/file.hpp:38-44]()

## Filter Architecture

```mermaid
graph TB
    subgraph "Filter Types"
        NoFilter["NoFilter<br/>No transformation"]
        InstructionFilter4108["InstructionFilter4108<br/>Pre-5.2.0 versions"]
        InstructionFilter5200["InstructionFilter5200<br/>5.2.0+ versions"] 
        InstructionFilter5309["InstructionFilter5309<br/>5.3.9+ versions"]
        ZlibFilter["ZlibFilter<br/>Zlib compression"]
    end
    
    subgraph "Decoder Classes"
        inno_exe_decoder_4108["inno_exe_decoder_4108<br/>Legacy decoder"]
        inno_exe_decoder_5200["inno_exe_decoder_5200<br/>Modern decoder"]
    end
    
    subgraph "Filter Pipeline"
        file_reader_get["file_reader::get()"]
        filtering_istream["boost::iostreams::filtering_istream"]
        checksum_filter["checksum_filter"]
        restrict_filter["restrict filter"]
    end
    
    InstructionFilter4108 --> inno_exe_decoder_4108
    InstructionFilter5200 --> inno_exe_decoder_5200
    InstructionFilter5309 --> inno_exe_decoder_5200
    
    file_reader_get --> filtering_istream
    filtering_istream --> checksum_filter
    filtering_istream --> inno_exe_decoder_4108
    filtering_istream --> inno_exe_decoder_5200
    filtering_istream --> restrict_filter
```

Sources: [src/stream/file.hpp:38-44](), [src/stream/exefilter.hpp:48-84](), [src/stream/file.cpp:54-80]()

## Executable Filter Implementation

### Legacy Decoder (Pre-5.2.0)

The `inno_exe_decoder_4108` class handles executable decoding for Inno Setup versions before 5.2.0. It implements a simpler algorithm that processes CALL and JMP instructions by:

| Component | Purpose |
|-----------|---------|
| `addr` | Accumulates the address being reconstructed |
| `addr_bytes_left` | Tracks remaining bytes to read for current address |
| `addr_offset` | Current position offset for relative address calculation |

The decoder scans the byte stream for CALL (0xe8) and JMP (0xe9) opcodes, then reads the following 4-byte address and converts it from absolute back to relative addressing.

Sources: [src/stream/exefilter.hpp:48-76](), [src/stream/exefilter.hpp:144-172]()

### Modern Decoder (5.2.0+)

The `inno_exe_decoder_5200` class provides enhanced decoding for newer Inno Setup versions with additional optimizations:

```mermaid
stateDiagram-v2
    [*] --> Initial
    Initial --> Address : "CALL/JMP opcode found (0xe8 or 0xe9)"
    Initial --> Initial : "Other byte"
    Address --> Address : "Reading address bytes"
    Address --> Flush : "4 bytes read"
    Address --> Flush : "EOF encountered"
    Flush --> Initial : "Buffer flushed"
    Flush --> Flush : "Partial flush"
```

The modern decoder includes several enhancements:

- **Block boundary handling**: Ignores instructions that span 64KB blocks
- **Address validation**: Verifies high byte is 0x00 or 0xff before processing  
- **High byte optimization**: Optional flipping of high byte when bit 23 is set (5.3.9+)

Sources: [src/stream/exefilter.hpp:84-140](), [src/stream/exefilter.hpp:174-271]()

## Filter Pipeline Integration

### File Reader Integration

The `file_reader::get()` method constructs the filter pipeline by layering filters based on the file specification:

```mermaid
graph LR
    base_stream["Base Stream"] --> restrict["restrict(size)"]
    
    subgraph "Optional Filters"
        exe_filter["Executable Filter"]
        checksum_filter["Checksum Filter"] 
        zlib_filter["Zlib Filter"]
    end
    
    restrict --> exe_filter
    exe_filter --> checksum_filter
    checksum_filter --> zlib_filter
    zlib_filter --> output["Filtered Stream"]
```

The pipeline applies filters in reverse order, with executable filters applied before checksum calculation but after size restriction.

Sources: [src/stream/file.cpp:54-80]()

### Filter Selection Logic

| Filter Type | Decoder Used | Version Range | Features |
|-------------|--------------|---------------|----------|
| `InstructionFilter4108` | `inno_exe_decoder_4108` | Pre-5.2.0 | Basic CALL/JMP processing |
| `InstructionFilter5200` | `inno_exe_decoder_5200(false)` | 5.2.0-5.3.8 | Block boundary handling, address validation |
| `InstructionFilter5309` | `inno_exe_decoder_5200(true)` | 5.3.9+ | High byte optimization enabled |

Sources: [src/stream/file.cpp:67-73]()

## Address Transformation Algorithm

### Instruction Detection

Both decoders scan for x86 CALL and JMP instruction opcodes:

- **CALL instruction**: Opcode 0xe8 followed by 4-byte relative address
- **JMP instruction**: Opcode 0xe9 followed by 4-byte relative address

The decoders read the 4-byte address that follows these opcodes and apply transformation logic to convert from the stored format back to proper relative addressing.

### Address Calculation

For the modern decoder, the transformation process:

1. **Address extraction**: Read 4 bytes following CALL/JMP opcode
2. **Validation**: Verify high byte is 0x00 or 0xff
3. **Relative conversion**: Subtract current offset from address  
4. **High byte optimization** (5.3.9+): Flip high byte bits if bit 23 is set

```
original_relative = stored_address - current_offset
if (flip_high_byte && (original_relative & 0x800000)) {
    high_byte = ~high_byte
}
```

Sources: [src/stream/exefilter.hpp:237-258]()

## Block Size Handling

The modern decoder operates with a 64KB block size (`block_size = 0x10000`) and implements special handling for instructions that span block boundaries. Instructions that would extend beyond the current block are ignored to maintain proper address calculation across block boundaries.

This ensures that relative address calculations remain consistent within each 64KB segment of the executable file.

Sources: [src/stream/exefilter.hpp:132](), [src/stream/exefilter.hpp:216-220]()

---

# Page: Utility Systems

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/PrintConfiguration.cmake](cmake/PrintConfiguration.cmake)
- [cmake/cpplint.py](cmake/cpplint.py)
- [src/setup/message.cpp](src/setup/message.cpp)
- [src/util/console.cpp](src/util/console.cpp)
- [src/util/console.hpp](src/util/console.hpp)
- [src/util/encoding.cpp](src/util/encoding.cpp)
- [src/util/encoding.hpp](src/util/encoding.hpp)
- [src/util/fstream.hpp](src/util/fstream.hpp)
- [src/util/load.cpp](src/util/load.cpp)
- [src/util/load.hpp](src/util/load.hpp)
- [src/util/time.cpp](src/util/time.cpp)
- [src/util/time.hpp](src/util/time.hpp)
- [src/util/windows.cpp](src/util/windows.cpp)
- [src/util/windows.hpp](src/util/windows.hpp)

</details>



The utility systems provide foundational infrastructure for cross-platform compatibility, user interface elements, data conversion, and file system operations. These systems abstract platform-specific functionality and provide consistent interfaces for console I/O, text encoding conversion, time handling, and binary data loading across different operating systems.

For information about the cryptographic utilities, see [Cryptography and Security](#7). For build system utilities, see [Build System](#3).

## Overview

The utility infrastructure is organized into several interconnected subsystems that handle different aspects of platform abstraction and data processing. The main components work together to provide a robust foundation for the extraction engine.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CONSOLE[console.cpp<br/>"Console I/O System"]
        PROGRESS[progress<br/>"Progress Bar Manager"]
        COLOR[color<br/>"Terminal Color System"]
    end
    
    subgraph "Data Processing Layer"
        ENCODING[encoding.cpp<br/>"Text Encoding Converter"]
        LOAD[load.cpp<br/>"Binary Data Loader"]
        UTF8[wtf8_to_utf16le<br/>"UTF Conversion"]
    end
    
    subgraph "System Interface Layer"
        TIME[time.cpp<br/>"File Time Manager"]
        WINDOWS[windows.cpp<br/>"Windows Compatibility"]
        FSTREAM[fstream.hpp<br/>"Unicode File Streams"]
    end
    
    subgraph "Configuration Layer"
        PRINT_CONFIG[PrintConfiguration.cmake<br/>"Build Config Display"]
    end
    
    CONSOLE --> COLOR
    CONSOLE --> PROGRESS
    ENCODING --> UTF8
    ENCODING --> LOAD
    TIME --> FSTREAM
    WINDOWS --> CONSOLE
    WINDOWS --> ENCODING
    WINDOWS --> FSTREAM
    
    classDef core fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef platform fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef config fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    
    class CONSOLE,ENCODING,TIME core
    class WINDOWS,FSTREAM platform
    class PRINT_CONFIG config
```

**Sources:** [src/util/console.cpp:1-425](), [src/util/encoding.cpp:1-899](), [src/util/time.cpp:1-338](), [src/util/windows.cpp:1-534]()

## Console I/O System

The console system provides cross-platform terminal output with color support, progress bars, and proper Unicode handling. The system automatically detects terminal capabilities and adjusts output accordingly.

```mermaid
graph TB
    subgraph "Color Management"
        COLOR_INIT[color::init<br/>"Initialize Terminal Colors"]
        SHELL_CMD[shell_command<br/>"ANSI Escape Sequences"]
        COLOR_DETECT[is_tty<br/>"Terminal Detection"]
    end
    
    subgraph "Progress Display"
        PROGRESS_CLASS[progress<br/>"Progress Bar Controller"]
        PROGRESS_SHOW[progress::show<br/>"Bounded Progress Display"]
        PROGRESS_UNBOUNDED[progress::show_unbounded<br/>"Unbounded Progress Display"]
        PROGRESS_UPDATE[progress::update<br/>"Progress Value Updates"]
    end
    
    subgraph "Platform Abstraction"
        SCREEN_WIDTH[get_screen_width<br/>"Terminal Width Detection"]
        ISATTY[isatty<br/>"Terminal Type Check"]
        CLEAR_MODE[ClearMode<br/>"Line Clearing Strategy"]
    end
    
    COLOR_INIT --> COLOR_DETECT
    COLOR_INIT --> SHELL_CMD
    PROGRESS_CLASS --> PROGRESS_SHOW
    PROGRESS_CLASS --> PROGRESS_UNBOUNDED
    PROGRESS_CLASS --> PROGRESS_UPDATE
    PROGRESS_SHOW --> SCREEN_WIDTH
    PROGRESS_SHOW --> CLEAR_MODE
    SCREEN_WIDTH --> ISATTY
    
    classDef color fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef progress fill:#e8eaf6,stroke:#3f51b5,stroke-width:2px
    classDef platform fill:#f1f8e9,stroke:#33691e,stroke-width:2px
    
    class COLOR_INIT,SHELL_CMD,COLOR_DETECT color
    class PROGRESS_CLASS,PROGRESS_SHOW,PROGRESS_UNBOUNDED,PROGRESS_UPDATE progress
    class SCREEN_WIDTH,ISATTY,CLEAR_MODE platform
```

The console system implements several key components:

| Component | Function | Platform Support |
|-----------|----------|-------------------|
| `color::init()` | Initialize terminal color support | Unix/Windows |
| `progress` class | Manage progress bar display and updates | Cross-platform |
| `shell_command` | ANSI escape sequence wrapper | Terminal-dependent |
| `isatty()` | Detect if output is connected to terminal | Platform-specific |

The progress bar system supports both bounded and unbounded progress indicators with automatic rate limiting and terminal width detection.

**Sources:** [src/util/console.cpp:66-159](), [src/util/console.hpp:37-162](), [src/util/console.cpp:214-424]()

## Text Encoding System

The encoding system handles conversion between various character encodings and UTF-8, with special support for Windows codepages and Unicode formats. The system provides fallback mechanisms and cross-platform compatibility.

```mermaid
graph TB
    subgraph "UTF Conversion Core"
        UTF16_TO_WTF8[utf16le_to_wtf8<br/>"UTF-16 to WTF-8 Converter"]
        WTF8_TO_UTF16[wtf8_to_utf16le<br/>"WTF-8 to UTF-16 Converter"]
        UTF8_FIND_END[wtf8_find_end<br/>"UTF-8 Boundary Detection"]
    end
    
    subgraph "Encoding Detection"
        CODEPAGE_MAP[get_encoding_name<br/>"Codepage Name Mapping"]
        EXTENDED_ASCII[is_extended_ascii<br/>"ASCII Extension Check"]
        UTF8_CHECK[is_utf8<br/>"UTF-8 Validation"]
    end
    
    subgraph "Conversion Backends"
        ICONV_BACKEND[to_utf8_iconv<br/>"iconv Backend"]
        WIN32_BACKEND[to_utf8_win32<br/>"Windows API Backend"]
        FALLBACK_BACKEND[to_utf8_fallback<br/>"Fallback Converter"]
        WINDOWS1252[windows1252_to_utf8<br/>"Windows-1252 Converter"]
    end
    
    subgraph "Binary Data Loading"
        BINARY_STRING[binary_string<br/>"Length-prefixed String Loader"]
        ENCODED_STRING[encoded_string<br/>"Encoded String Loader"]
        ANSI_STRING[ansi_string<br/>"Windows-1252 String Loader"]
    end
    
    UTF16_TO_WTF8 --> UTF8_FIND_END
    WTF8_TO_UTF16 --> UTF8_FIND_END
    CODEPAGE_MAP --> EXTENDED_ASCII
    EXTENDED_ASCII --> UTF8_CHECK
    
    ICONV_BACKEND --> CODEPAGE_MAP
    WIN32_BACKEND --> UTF16_TO_WTF8
    WIN32_BACKEND --> WTF8_TO_UTF16
    FALLBACK_BACKEND --> UTF8_FIND_END
    
    ENCODED_STRING --> BINARY_STRING
    ENCODED_STRING --> ICONV_BACKEND
    ENCODED_STRING --> WIN32_BACKEND
    ENCODED_STRING --> FALLBACK_BACKEND
    ANSI_STRING --> WINDOWS1252
    
    classDef utf fill:#e3f2fd,stroke:#0277bd,stroke-width:2px
    classDef detect fill:#fff8e1,stroke:#f57c00,stroke-width:2px
    classDef backend fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef loading fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    
    class UTF16_TO_WTF8,WTF8_TO_UTF16,UTF8_FIND_END utf
    class CODEPAGE_MAP,EXTENDED_ASCII,UTF8_CHECK detect
    class ICONV_BACKEND,WIN32_BACKEND,FALLBACK_BACKEND,WINDOWS1252 backend
    class BINARY_STRING,ENCODED_STRING,ANSI_STRING loading
```

The encoding system supports multiple conversion backends with automatic fallback:

| Backend | Platform | Codepage Support |
|---------|----------|------------------|
| `iconv` | Unix/Linux | Comprehensive |
| Win32 API | Windows | Windows codepages |
| Built-in | All | UTF-16, Windows-1252, ASCII |
| Fallback | All | ASCII-only with replacement |

**Sources:** [src/util/encoding.cpp:82-896](), [src/util/encoding.hpp:36-194](), [src/util/load.cpp:28-71](), [src/util/load.hpp:41-226]()

## Time Handling System

The time system provides cross-platform file timestamp manipulation and time zone conversion. It handles platform-specific time representations and file system timestamp precision differences.

```mermaid
graph TB
    subgraph "Time Conversion"
        PARSE_TIME[parse_time<br/>"UTC Time to Timestamp"]
        FORMAT_TIME[format_time<br/>"Timestamp to UTC Time"]
        TO_LOCAL[to_local_time<br/>"UTC to Local Conversion"]
        SET_TIMEZONE[set_local_timezone<br/>"Timezone Configuration"]
    end
    
    subgraph "File Operations"
        SET_FILE_TIME[set_file_time<br/>"File Timestamp Setter"]
        UTIMENSAT[utimensat<br/>"Nanosecond Precision (Linux)"]
        FILETIME[to_filetime<br/>"Windows FILETIME Conversion"]
        UTIMES[utimes<br/>"Microsecond Precision (POSIX)"]
    end
    
    subgraph "Platform Backends"
        TIMEGM[timegm<br/>"GNU/BSD Extension"]
        GMTIME_R[gmtime_r<br/>"Thread-safe POSIX"]
        WIN32_TIME[SystemTimeToFileTime<br/>"Windows Time API"]
        BOOST_FALLBACK[boost::filesystem::last_write_time<br/>"Boost Fallback"]
    end
    
    PARSE_TIME --> TIMEGM
    PARSE_TIME --> WIN32_TIME
    FORMAT_TIME --> GMTIME_R
    FORMAT_TIME --> WIN32_TIME
    SET_FILE_TIME --> UTIMENSAT
    SET_FILE_TIME --> FILETIME
    SET_FILE_TIME --> UTIMES
    SET_FILE_TIME --> BOOST_FALLBACK
    TO_LOCAL --> PARSE_TIME
    TO_LOCAL --> FORMAT_TIME
    
    classDef conversion fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    classDef file fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef platform fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px
    
    class PARSE_TIME,FORMAT_TIME,TO_LOCAL,SET_TIMEZONE conversion
    class SET_FILE_TIME,UTIMENSAT,FILETIME,UTIMES file
    class TIMEGM,GMTIME_R,WIN32_TIME,BOOST_FALLBACK platform
```

The time system implements multiple precision levels for file timestamps:

| Precision | Platform | Functions |
|-----------|----------|-----------|
| Nanosecond | Linux | `utimensat()` |
| 100-nanosecond | Windows | `SetFileTime()` |
| Microsecond | POSIX | `utimes()` |
| Second | Fallback | `boost::filesystem` |

**Sources:** [src/util/time.cpp:103-336](), [src/util/time.hpp:37-87]()

## Cross-Platform Compatibility

The Windows compatibility layer handles platform-specific differences in Unicode support, console handling, and file system operations. This system enables consistent UTF-8 handling across all platforms.

```mermaid
graph TB
    subgraph "Windows Console System"
        WINDOWS_CONSOLE[windows_console_sink<br/>"Windows Console Handler"]
        ANSI_PARSER[ansi_console_parser<br/>"ANSI Escape Processor"]
        SGR[select_graphic_rendition<br/>"Color Attribute Setter"]
        EL[erase_in_line<br/>"Line Clearing Handler"]
    end
    
    subgraph "Unicode Argument Processing"
        UTF8_MAIN[utf8_main<br/>"UTF-8 Main Entry Point"]
        COMMAND_LINE[CommandLineToArgvW<br/>"Wide Argument Parser"]
        ARG_CONVERSION[argv_conversion<br/>"UTF-16 to UTF-8 Args"]
    end
    
    subgraph "File System Integration"
        PATH_FSTREAM[path_fstream<br/>"Unicode File Stream"]
        FILESYSTEM_LOCALE[filesystem_locale<br/>"UTF-8 Path Locale"]
        FILE_DESCRIPTOR[file_descriptor<br/>"Boost.Iostreams Integration"]
    end
    
    WINDOWS_CONSOLE --> ANSI_PARSER
    ANSI_PARSER --> SGR
    ANSI_PARSER --> EL
    UTF8_MAIN --> COMMAND_LINE
    COMMAND_LINE --> ARG_CONVERSION
    PATH_FSTREAM --> FILE_DESCRIPTOR
    PATH_FSTREAM --> FILESYSTEM_LOCALE
    
    classDef console fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef unicode fill:#e8eaf6,stroke:#3949ab,stroke-width:2px
    classDef filesystem fill:#f1f8e9,stroke:#558b2f,stroke-width:2px
    
    class WINDOWS_CONSOLE,ANSI_PARSER,SGR,EL console
    class UTF8_MAIN,COMMAND_LINE,ARG_CONVERSION unicode
    class PATH_FSTREAM,FILESYSTEM_LOCALE,FILE_DESCRIPTOR filesystem
```

The Windows compatibility system provides several key abstractions:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `windows_console_sink` | ANSI escape sequence interpretation | Win32 Console API |
| `utf8_main()` | UTF-8 command line arguments | Wide char conversion |
| `path_fstream` | Unicode filename support | Boost.Iostreams wrapper |
| `isatty()` | Terminal detection | Win32 console mode check |

**Sources:** [src/util/windows.cpp:71-534](), [src/util/windows.hpp:38-60](), [src/util/fstream.hpp:54-126]()

---

# Page: Console I/O and User Interface

# Console I/O and User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/console.cpp](src/util/console.cpp)
- [src/util/console.hpp](src/util/console.hpp)
- [src/util/fstream.hpp](src/util/fstream.hpp)
- [src/util/windows.cpp](src/util/windows.cpp)
- [src/util/windows.hpp](src/util/windows.hpp)

</details>



This document covers the console output system in innoextract, including color support, progress bars, and cross-platform terminal handling. The system provides a unified interface for terminal output with automatic capability detection and platform-specific optimizations.

For file system operations and text encoding utilities, see [Text Encoding and Data Loading](#6.2).

## Console System Architecture

The console system is built around a layered architecture that provides cross-platform terminal output capabilities:

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["CLI Application"]
        EXTRACT["Extract Operations"]
    end
    
    subgraph "Console Interface Layer"
        COLOR_NS["color namespace"]
        PROGRESS_CLASS["progress class"]
        CONSOLE_INIT["color::init()"]
    end
    
    subgraph "Platform Abstraction"
        CONSOLE_CPP["console.cpp<br/>Cross-platform logic"]
        WINDOWS_CPP["windows.cpp<br/>Windows-specific"]
        UNIX_IMPL["Unix/Linux<br/>ANSI terminals"]
    end
    
    subgraph "System APIs"
        ANSI_ESC["ANSI Escape<br/>Sequences"]
        WIN_CONSOLE["Windows Console<br/>API"]
        IOCTL["ioctl() TIOCGWINSZ"]
        ISATTY["isatty()"]
    end
    
    CLI --> COLOR_NS
    CLI --> PROGRESS_CLASS
    EXTRACT --> PROGRESS_CLASS
    
    COLOR_NS --> CONSOLE_INIT
    PROGRESS_CLASS --> CONSOLE_CPP
    CONSOLE_INIT --> CONSOLE_CPP
    
    CONSOLE_CPP --> ANSI_ESC
    CONSOLE_CPP --> IOCTL
    CONSOLE_CPP --> ISATTY
    
    WINDOWS_CPP --> WIN_CONSOLE
    CONSOLE_CPP --> WINDOWS_CPP
    
    UNIX_IMPL --> ANSI_ESC
    CONSOLE_CPP --> UNIX_IMPL
```

Sources: [src/util/console.hpp:37-89](), [src/util/console.cpp:66-159](), [src/util/windows.cpp:69-497]()

## Color System Implementation

The color system provides ANSI escape sequence-based terminal coloring with automatic capability detection:

```mermaid
graph LR
    subgraph "Color Commands"
        SHELL_CMD["shell_command struct"]
        COLOR_VARS["color variables<br/>red, green, blue, etc."]
        RESET_CMD["reset command"]
    end
    
    subgraph "Initialization Logic"
        INIT_FUNC["color::init()"]
        TTY_DETECT["Terminal Detection<br/>isatty()"]
        TERM_CHECK["TERM Environment<br/>Variable Check"]
        NO_COLOR["NO_COLOR<br/>Environment Check"]
    end
    
    subgraph "Output Mechanisms"
        ANSI_CODES["ANSI Escape Codes<br/>\\x1b[1;31m"]
        EMPTY_STRINGS["Empty Strings<br/>(disabled)"]
        WIN_CONSOLE_API["Windows Console<br/>Attributes"]
    end
    
    SHELL_CMD --> COLOR_VARS
    COLOR_VARS --> RESET_CMD
    
    INIT_FUNC --> TTY_DETECT
    INIT_FUNC --> TERM_CHECK
    INIT_FUNC --> NO_COLOR
    
    TTY_DETECT --> ANSI_CODES
    TTY_DETECT --> EMPTY_STRINGS
    TERM_CHECK --> EMPTY_STRINGS
    NO_COLOR --> EMPTY_STRINGS
    
    ANSI_CODES --> WIN_CONSOLE_API
```

The color system defines shell commands in the `color` namespace [src/util/console.cpp:66-88]():

| Color Command | ANSI Code | Purpose |
|---------------|-----------|---------|
| `red` | `\x1b[1;31m` | Bright red text |
| `green` | `\x1b[1;32m` | Bright green text |
| `yellow` | `\x1b[1;33m` | Bright yellow text |
| `dim_red` | `\x1b[;31m` | Dim red text |
| `reset` | `\x1b[m` | Reset to default |

Color initialization occurs in `color::init()` [src/util/console.cpp:90-157](), which:
- Detects terminal capabilities using `isatty()`
- Checks `TERM` environment variable for "dumb" terminals
- Respects `NO_COLOR` environment variable
- Disables colors by setting command strings to empty

Sources: [src/util/console.hpp:37-89](), [src/util/console.cpp:66-157]()

## Progress Bar System

The progress bar system provides visual feedback for long-running operations with automatic rate limiting and screen width detection:

```mermaid
graph TB
    subgraph "Progress Bar Components"
        PROGRESS_CLASS["progress class"]
        BOUNDED_BAR["show()<br/>Bounded progress"]
        UNBOUNDED_BAR["show_unbounded()<br/>Unbounded progress"]
        CLEAR_FUNC["clear()<br/>Clear progress"]
    end
    
    subgraph "Screen Management"
        WIDTH_DETECT["get_screen_width()"]
        RESIZE_SIGNAL["SIGWINCH Handler<br/>(Unix)"]
        WIN_WIDTH["console_width()<br/>(Windows)"]
        COLUMNS_ENV["COLUMNS env var"]
    end
    
    subgraph "Rate Limiting"
        UPDATE_INTERVAL["Update Interval<br/>50ms Unix, 100ms Windows"]
        LAST_TIME["last_time tracking"]
        FORCE_UPDATE["force parameter"]
    end
    
    subgraph "Clear Modes"
        FULL_CLEAR["FullClear<br/>\\r\\x1b[K"]
        FAST_CLEAR["FastClear<br/>\\r only"]
        DEFERRED_CLEAR["DeferredClear<br/>Windows special"]
    end
    
    PROGRESS_CLASS --> BOUNDED_BAR
    PROGRESS_CLASS --> UNBOUNDED_BAR
    PROGRESS_CLASS --> CLEAR_FUNC
    
    BOUNDED_BAR --> WIDTH_DETECT
    UNBOUNDED_BAR --> WIDTH_DETECT
    
    WIDTH_DETECT --> RESIZE_SIGNAL
    WIDTH_DETECT --> WIN_WIDTH
    WIDTH_DETECT --> COLUMNS_ENV
    
    PROGRESS_CLASS --> UPDATE_INTERVAL
    UPDATE_INTERVAL --> LAST_TIME
    UPDATE_INTERVAL --> FORCE_UPDATE
    
    CLEAR_FUNC --> FULL_CLEAR
    CLEAR_FUNC --> FAST_CLEAR
    CLEAR_FUNC --> DEFERRED_CLEAR
```

The `progress` class [src/util/console.hpp:99-162]() provides:
- **Bounded progress bars**: Display percentage completion with visual bar
- **Unbounded progress bars**: Animated indicator for indeterminate operations
- **Rate limiting**: Updates limited to 50ms (Unix) or 100ms (Windows) intervals
- **Automatic sizing**: Adjusts to terminal width with minimum 10-character bar

Progress bar rendering [src/util/console.cpp:266-342]():
- Calculates available space: `width - label_length - 6 - 2 - 2 - 1`
- Draws progress bar: `[=====>    ] 45.2% label`
- Handles unbounded animation: `[   <===> ] label`

Sources: [src/util/console.hpp:99-162](), [src/util/console.cpp:266-415]()

## Cross-Platform Terminal Detection

The system implements platform-specific terminal detection and capability querying:

```mermaid
graph TB
    subgraph "Terminal Detection"
        ISATTY_FUNC["isatty() function"]
        UNIX_ISATTY["Unix: unistd.h<br/>isatty()"]
        WIN_ISATTY["Windows: util::isatty()"]
        FD_CHECK["File Descriptor<br/>0, 1, 2 check"]
    end
    
    subgraph "Screen Width Detection"
        QUERY_WIDTH["query_screen_width()"]
        IOCTL_METHOD["ioctl(TIOCGWINSZ)<br/>Unix"]
        CONSOLE_INFO["GetConsoleScreenBufferInfo<br/>Windows"]
        COLUMNS_FALLBACK["COLUMNS env var"]
        DEFAULT_WIDTH["Default: 80 columns"]
    end
    
    subgraph "Window Resize Handling"
        SIGWINCH_HANDLER["sigwinch_handler()"]
        SCREEN_RESIZED["screen_resized flag"]
        WIDTH_CACHE["screen_width cache"]
    end
    
    ISATTY_FUNC --> UNIX_ISATTY
    ISATTY_FUNC --> WIN_ISATTY
    WIN_ISATTY --> FD_CHECK
    
    QUERY_WIDTH --> IOCTL_METHOD
    QUERY_WIDTH --> CONSOLE_INFO
    QUERY_WIDTH --> COLUMNS_FALLBACK
    QUERY_WIDTH --> DEFAULT_WIDTH
    
    SIGWINCH_HANDLER --> SCREEN_RESIZED
    SCREEN_RESIZED --> WIDTH_CACHE
    WIDTH_CACHE --> QUERY_WIDTH
```

Terminal detection logic [src/util/console.cpp:92-108]():
- Uses `isatty(1) && isatty(2)` to detect terminal output
- Checks `TERM` environment variable for "dumb" terminals
- Falls back to non-TTY behavior when detection fails

Screen width detection [src/util/console.cpp:161-210]():
- **Unix**: Uses `ioctl(0, TIOCGWINSZ, &w)` to get window size
- **Windows**: Uses `GetConsoleScreenBufferInfo()` API
- **Fallback**: Reads `COLUMNS` environment variable or defaults to 80

Sources: [src/util/console.cpp:92-210](), [src/util/windows.cpp:474-495]()

## Windows Console Implementation

Windows requires special handling for UTF-8 output and ANSI escape sequence interpretation:

```mermaid
graph TB
    subgraph "Windows Console Pipeline"
        UTF8_INPUT["UTF-8 Input<br/>from application"]
        ANSI_PARSER["ansi_console_parser<br/>CRTP base class"]
        WIN_CONSOLE_SINK["windows_console_sink<br/>Implementation"]
        CONSOLE_API["Windows Console API<br/>WriteConsoleW()"]
    end
    
    subgraph "Text Processing"
        WTF8_CONV["wtf8_to_utf16le()<br/>Character conversion"]
        BUFFER_MGMT["in_buffer/out_buffer<br/>Character buffers"]
        PARTIAL_CHAR["Partial character<br/>handling"]
    end
    
    subgraph "ANSI Escape Processing"
        SGR_CODES["SGR (Select Graphic<br/>Rendition) codes"]
        EL_CODES["EL (Erase Line)<br/>codes"]
        ATTR_MAPPING["Attribute mapping<br/>ANSI to Windows"]
    end
    
    subgraph "Special Features"
        DEFERRED_CLEAR["Deferred clear<br/>mode"]
        SCROLL_BUFFER["Console buffer<br/>scrolling"]
        ATTR_RESTORE["Attribute<br/>restoration"]
    end
    
    UTF8_INPUT --> ANSI_PARSER
    ANSI_PARSER --> WIN_CONSOLE_SINK
    WIN_CONSOLE_SINK --> WTF8_CONV
    WTF8_CONV --> BUFFER_MGMT
    BUFFER_MGMT --> CONSOLE_API
    
    ANSI_PARSER --> SGR_CODES
    ANSI_PARSER --> EL_CODES
    SGR_CODES --> ATTR_MAPPING
    EL_CODES --> ATTR_MAPPING
    
    WIN_CONSOLE_SINK --> DEFERRED_CLEAR
    DEFERRED_CLEAR --> SCROLL_BUFFER
    WIN_CONSOLE_SINK --> ATTR_RESTORE
```

The Windows console implementation [src/util/windows.cpp:71-407]() includes:

**ANSI Escape Sequence Mapping**:
- SGR codes (30-37, 40-47) map to Windows console attributes
- EL codes (0-3) map to console fill operations
- Unsupported sequences are ignored in release builds

**Deferred Clear Mode** [src/util/windows.cpp:241-251]():
- Avoids screen flicker during rapid updates
- Leaves original line intact until next carriage return
- Inserts new content above the "cleared" line

**Character Encoding**:
- Converts UTF-8 to UTF-16LE using `wtf8_to_utf16le()`
- Handles partial character sequences across write boundaries
- Uses `WriteConsoleW()` for proper Unicode output

Sources: [src/util/windows.cpp:71-407](), [src/util/ansi.hpp]()

## Console Integration Points

The console system integrates with the main application through several key interfaces:

| Integration Point | Function | Purpose |
|-------------------|----------|---------|
| Application startup | `color::init()` | Initialize color and progress bar settings |
| File extraction | `progress::update()` | Update progress during extraction |
| Error reporting | Color commands | Highlight errors and warnings |
| Status messages | `progress::clear()` | Clear progress before status output |
| Windows main | `console_wrapper` | Set up Windows console handling |

The system supports three operational modes:
- **Automatic**: Detect terminal capabilities and enable features accordingly
- **Enable**: Force enable colors/progress regardless of detection
- **Disable**: Disable all console enhancements

Sources: [src/util/console.hpp:75-87](), [src/util/console.cpp:90-157](), [src/util/windows.cpp:462-472]()

---

# Page: Text Encoding and Data Loading

# Text Encoding and Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/setup/message.cpp](src/setup/message.cpp)
- [src/util/encoding.cpp](src/util/encoding.cpp)
- [src/util/encoding.hpp](src/util/encoding.hpp)
- [src/util/load.cpp](src/util/load.cpp)
- [src/util/load.hpp](src/util/load.hpp)

</details>



This document covers the utility systems responsible for handling character encoding conversion and binary data loading in innoextract. The text encoding system converts strings between various Windows codepages and UTF-8, while the data loading utilities provide type-safe methods for reading binary data from streams with proper endianness handling.

For console output and user interface concerns, see [Console I/O and User Interface](#6.1). For file system operations and time handling, see [Time Handling and File System Operations](#6.3).

## Text Encoding System

The text encoding system in innoextract handles conversion between numerous character encodings, with UTF-8 as the canonical internal representation. The system supports over 100 different codepages including Windows codepages, ISO encodings, IBM codepages, and Mac-specific encodings.

### Supported Codepages

The encoding system defines extensive codepage constants in the `known_codepages` enum, covering:

| Category | Examples | Usage |
|----------|----------|-------|
| Windows Codepages | `cp_windows1252`, `cp_windows1251` | Primary Windows text encoding |
| UTF Encodings | `cp_utf8`, `cp_utf16le`, `cp_utf32le` | Unicode representations |
| ISO Standards | `cp_iso_8859_1`, `cp_iso_8859_15` | International standards |
| Mac Encodings | `cp_macroman`, `cp_macjapanese` | Apple platform encodings |
| IBM Codepages | `cp_ibm273`, `cp_ibm277` | Legacy IBM encodings |

### Core Conversion Functions

The primary conversion interface consists of two main functions:

- `to_utf8(std::string& data, codepage_id codepage)` - Converts from any supported codepage to UTF-8
- `from_utf8(const std::string& from, std::string& to, codepage_id codepage)` - Converts from UTF-8 to a target codepage

### Conversion Backend Architecture

The encoding system employs a multi-tier conversion strategy:

```mermaid
graph TB
    Input["Input String<br/>(Various Codepages)"]
    
    subgraph "Conversion Backends"
        Native["Native Implementations<br/>windows1252_to_utf8<br/>utf16le_to_wtf8"]
        Iconv["iconv Library<br/>to_utf8_iconv<br/>from_utf8_iconv"]
        Win32["Win32 APIs<br/>to_utf8_win32<br/>from_utf8_win32"]
        Fallback["Fallback Implementation<br/>to_utf8_fallback"]
    end
    
    Output["UTF-8 Output"]
    
    Input --> Native
    Input --> Iconv
    Input --> Win32
    Input --> Fallback
    
    Native --> Output
    Iconv --> Output
    Win32 --> Output
    Fallback --> Output
    
    subgraph "Special Cases"
        WTF8["WTF-8 Support<br/>wtf8_to_utf16le<br/>utf16le_to_wtf8"]
        LeadBytes["Lead Byte Processing<br/>Path separator preservation"]
    end
    
    Input --> WTF8
    Input --> LeadBytes
    WTF8 --> Output
    LeadBytes --> Output
```

Sources: [src/util/encoding.cpp:786-834](), [src/util/encoding.hpp:149-191]()

### WTF-8 Implementation

The system includes specialized support for WTF-8 (Web Transformation Format 8), which preserves unpaired UTF-16 surrogates that would otherwise be invalid in standard UTF-8. This is crucial for handling potentially malformed UTF-16 data from Inno Setup files.

Key WTF-8 functions:
- `utf16le_to_wtf8()` - Converts UTF-16LE to WTF-8, preserving unpaired surrogates
- `wtf8_to_utf16le()` - Converts WTF-8 back to UTF-16LE
- `wtf8_find_end()` - Finds proper WTF-8 character boundaries

## Data Loading Utilities

The data loading system provides type-safe utilities for reading binary data from input streams with automatic endianness conversion and encoding handling.

### Core Loading Structures

The system defines several wrapper structures for stream-based loading:

```mermaid
graph TB
    subgraph "Loading Wrappers"
        BinaryString["binary_string<br/>Length-prefixed string loading"]
        EncodedString["encoded_string<br/>Length-prefixed + encoding conversion"]
        AnsiString["ansi_string<br/>Windows-1252 convenience wrapper"]
    end
    
    subgraph "Template Functions"
        LoadT["load&lt;T&gt;()<br/>Type-safe loading with endianness"]
        LoadBits["load&lt;T&gt;(bits)<br/>Variable-width integer loading"]
        LoadBool["load_bool()<br/>Boolean value loading"]
    end
    
    subgraph "Utility Functions"
        Discard["discard()<br/>Skip bytes in stream"]
        GetBits["get_bits()<br/>Extract bit ranges"]
        ToUnsigned["to_unsigned()<br/>Parse ASCII numbers"]
    end
    
    Stream["std::istream"]
    
    Stream --> BinaryString
    Stream --> EncodedString
    Stream --> AnsiString
    Stream --> LoadT
    Stream --> LoadBits
    Stream --> LoadBool
    Stream --> Discard
    
    BinaryString --> EncodedString
    EncodedString --> AnsiString
```

Sources: [src/util/load.hpp:41-225](), [src/util/load.cpp:27-71]()

### String Loading Architecture

The string loading system provides a layered approach to handle different string storage formats:

1. **Binary String Loading** (`binary_string`) - Reads length-prefixed raw byte strings
2. **Encoded String Loading** (`encoded_string`) - Adds encoding conversion to binary string loading
3. **ANSI String Loading** (`ansi_string`) - Specialized for Windows-1252 encoding

### Template-Based Type Loading

The system provides template functions for loading various data types with proper endianness handling:

```cpp
template <class T, class Endianness>
T load(std::istream & is);

template <class T>
T load(std::istream & is); // Defaults to little_endian
```

The template system supports variable-width integer loading through the `compatible_integer` type trait system, allowing the same interface to work with 8, 16, 32, and 64-bit integers.

## Integration and Usage Patterns

### Setup Data Processing

The encoding and loading systems work together extensively in setup file processing. The `message_entry::load()` function demonstrates this integration:

```mermaid
graph LR
    Stream["Input Stream"]
    
    subgraph "Message Loading Process"
        LoadName["Load message name<br/>encoded_string(name, codepage)"]
        LoadValue["Load message value<br/>binary_string(value)"]
        LoadLang["Load language ID<br/>load&lt;int32_t&gt;()"]
        DetermineCP["Determine final codepage<br/>Based on language"]
        ConvertValue["Convert value to UTF-8<br/>to_utf8(value, codepage)"]
    end
    
    Result["UTF-8 Message Entry"]
    
    Stream --> LoadName
    Stream --> LoadValue
    Stream --> LoadLang
    LoadLang --> DetermineCP
    LoadValue --> ConvertValue
    DetermineCP --> ConvertValue
    
    LoadName --> Result
    ConvertValue --> Result
```

Sources: [src/setup/message.cpp:34-55]()

### Lead Byte Processing

The encoding system includes specialized handling for lead bytes, which is used to preserve path separators (backslashes) in certain contexts. This prevents the `0x5C` byte from being incorrectly interpreted as part of a multi-byte character sequence.

### Error Handling and Fallbacks

The system implements comprehensive error handling:

- **Conversion Failures** - Falls back to simpler conversion methods
- **Invalid Sequences** - Replaces with underscore character (`_`)
- **Missing Backends** - Gracefully degrades to ASCII-only fallback
- **Stream Errors** - Properly handles I/O failures during loading

### Thread Safety Considerations

The encoding conversion functions are explicitly marked as not thread-safe due to their use of static converter caches (particularly for iconv handles). This is documented in the function comments and affects usage in multi-threaded contexts.

## Encoding Conversion Flow

The complete encoding conversion process follows this decision tree:

```mermaid
graph TD
    Input["Input String + Codepage"]
    
    CheckUTF8{"Already UTF-8?"}
    CheckEmpty{"Empty string?"}
    CheckSpecial{"Special codepage?<br/>(UTF-16LE, Windows-1252)"}
    CheckLeadBytes{"Lead bytes specified?"}
    
    NativeConv["Native conversion<br/>windows1252_to_utf8()<br/>utf16le_to_wtf8()"]
    LeadByteProc["Lead byte processing<br/>Preserve path separators"]
    
    CheckIconv{"iconv available?"}
    IconvConv["iconv conversion<br/>to_utf8_iconv()"]
    
    CheckWin32{"Win32 APIs available?"}
    Win32Conv["Win32 conversion<br/>to_utf8_win32()"]
    
    FallbackConv["Fallback conversion<br/>to_utf8_fallback()<br/>ASCII-only with replacements"]
    
    Output["UTF-8 Output"]
    
    Input --> CheckEmpty
    CheckEmpty -->|Yes| Output
    CheckEmpty -->|No| CheckUTF8
    CheckUTF8 -->|Yes| Output
    CheckUTF8 -->|No| CheckSpecial
    
    CheckSpecial -->|Yes| NativeConv
    CheckSpecial -->|No| CheckLeadBytes
    CheckLeadBytes -->|Yes| LeadByteProc
    CheckLeadBytes -->|No| CheckIconv
    
    LeadByteProc --> Output
    NativeConv --> Output
    
    CheckIconv -->|Yes| IconvConv
    CheckIconv -->|No| CheckWin32
    IconvConv -->|Success| Output
    IconvConv -->|Failure| CheckWin32
    
    CheckWin32 -->|Yes| Win32Conv
    CheckWin32 -->|No| FallbackConv
    Win32Conv -->|Success| Output
    Win32Conv -->|Failure| FallbackConv
    
    FallbackConv --> Output
```

Sources: [src/util/encoding.cpp:786-848](), [src/util/encoding.cpp:276-315](), [src/util/encoding.cpp:536-595]()

---

# Page: Time Handling and File System Operations

# Time Handling and File System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/PrintConfiguration.cmake](cmake/PrintConfiguration.cmake)
- [cmake/cpplint.py](cmake/cpplint.py)
- [src/util/time.cpp](src/util/time.cpp)
- [src/util/time.hpp](src/util/time.hpp)

</details>



This page documents the cross-platform time handling utilities and file system timestamp operations used throughout innoextract. The system provides unified interfaces for time parsing, formatting, timezone conversion, and file timestamp management across Windows and POSIX systems.

For text encoding and data loading utilities, see [Text Encoding and Data Loading](#6.2). For console I/O operations, see [Console I/O and User Interface](#6.1).

## Time Representation and Core Functions

The time utilities use a custom 64-bit integer type for representing timestamps, providing a unified interface across different platforms and avoiding standard library limitations.

```mermaid
graph TB
    subgraph "Time Type System"
        TIME_TYPE["util::time<br/>(boost::int64_t)"]
        STD_TM["std::tm<br/>(Standard C time structure)"]
        TIME_T["time_t / std::time_t<br/>(Platform time types)"]
    end
    
    subgraph "Conversion Functions"
        PARSE["parse_time()"]
        FORMAT["format_time()"]
        TO_LOCAL["to_local_time()"]
        SET_TZ["set_local_timezone()"]
    end
    
    subgraph "File Operations"
        SET_FILE_TIME["set_file_time()"]
        FILE_PATH["boost::filesystem::path"]
    end
    
    STD_TM --> PARSE
    PARSE --> TIME_TYPE
    TIME_TYPE --> FORMAT
    FORMAT --> STD_TM
    TIME_TYPE --> TO_LOCAL
    TO_LOCAL --> TIME_TYPE
    SET_TZ --> TO_LOCAL
    
    TIME_TYPE --> SET_FILE_TIME
    FILE_PATH --> SET_FILE_TIME
    SET_FILE_TIME --> |"Success/Failure"| RESULT["bool"]
```

**Sources:** [src/util/time.hpp:37-84](), [src/util/time.cpp:103-148]()

## Cross-Platform Time Parsing and Formatting

The system implements different strategies for time conversion based on platform capabilities, with fallbacks for systems lacking modern time functions.

### Time Parsing Implementation

```mermaid
graph TD
    subgraph "parse_time() Implementation"
        INPUT["std::tm input"]
        
        subgraph "Platform Detection"
            WINDOWS["Windows"]
            TIMEGM["GNU/BSD timegm()"]
            FALLBACK["Standard mktime()"]
        end
        
        subgraph "Windows Path"
            SYSTEMTIME["SYSTEMTIME structure"]
            FILETIME["FILETIME structure"]
            FROM_FILETIME["from_filetime()"]
        end
        
        subgraph "POSIX Paths"
            TIMEGM_CALL["timegm(&tm)"]
            TZ_MANIPULATION["Timezone manipulation<br/>with mktime()"]
        end
        
        OUTPUT["util::time result"]
    end
    
    INPUT --> WINDOWS
    INPUT --> TIMEGM
    INPUT --> FALLBACK
    
    WINDOWS --> SYSTEMTIME
    SYSTEMTIME --> |"SystemTimeToFileTime()"| FILETIME
    FILETIME --> FROM_FILETIME
    FROM_FILETIME --> OUTPUT
    
    TIMEGM --> TIMEGM_CALL
    TIMEGM_CALL --> OUTPUT
    
    FALLBACK --> TZ_MANIPULATION
    TZ_MANIPULATION --> OUTPUT
```

**Sources:** [src/util/time.cpp:103-148](), [src/util/time.cpp:55-77]()

### Time Formatting Implementation

The formatting process reverses the parsing logic, converting timestamps back to broken-down time structures.

| Platform | Function Used | Precision | Thread Safety |
|----------|---------------|-----------|---------------|
| Windows | `FileTimeToSystemTime()` | 100ns | Thread-safe |
| POSIX.1 | `gmtime_r()` | 1s | Thread-safe |
| Standard C++ | `std::gmtime()` | 1s | Not thread-safe |

**Sources:** [src/util/time.cpp:162-211]()

## File Timestamp Management

The file timestamp system provides nanosecond-precision timestamp setting with automatic fallback to lower precision methods based on platform capabilities.

### File Time Setting Architecture

```mermaid
graph TD
    subgraph "set_file_time() Entry Point"
        INPUT_PATH["boost::filesystem::path"]
        INPUT_SEC["time sec"]
        INPUT_NSEC["boost::uint32_t nsec"]
    end
    
    subgraph "Platform-Specific Implementations"
        UTIMENSAT["utimensat()<br/>(Linux/POSIX.1-2008+)"]
        DYNAMIC_UTIMENSAT["Dynamic utimensat<br/>(Runtime detection)"]
        WINDOWS_IMPL["Windows SetFileTime"]
        UTIMES["utimes()<br/>(4.3BSD/POSIX.1-2001)"]
        BOOST_FALLBACK["boost::filesystem<br/>last_write_time()"]
    end
    
    subgraph "Precision Levels"
        NANO["Nanosecond<br/>(1ns)"]
        HUNDRED_NANO["100-Nanosecond<br/>(100ns)"]
        MICRO["Microsecond<br/>(1μs)"]
        SECOND["Second<br/>(1s)"]
    end
    
    subgraph "Platform Structures"
        TIMESPEC["struct timespec[2]"]
        FILETIME_STRUCT["FILETIME"]
        TIMEVAL["struct timeval[2]"]
        TIME_T_VAL["std::time_t"]
    end
    
    INPUT_PATH --> UTIMENSAT
    INPUT_SEC --> UTIMENSAT
    INPUT_NSEC --> UTIMENSAT
    
    UTIMENSAT --> TIMESPEC
    TIMESPEC --> NANO
    
    DYNAMIC_UTIMENSAT --> |"dlsym() check"| UTIMENSAT
    
    WINDOWS_IMPL --> |"to_filetime()"| FILETIME_STRUCT
    FILETIME_STRUCT --> HUNDRED_NANO
    
    UTIMES --> TIMEVAL
    TIMEVAL --> MICRO
    
    BOOST_FALLBACK --> TIME_T_VAL
    TIME_T_VAL --> SECOND
```

**Sources:** [src/util/time.cpp:262-335](), [src/util/time.cpp:69-77]()

### Implementation Priority and Fallback Chain

The system attempts timestamp setting in order of precision and availability:

1. **utimensat()** - Nanosecond precision on Linux and POSIX.1-2008+ systems
2. **Dynamic utimensat()** - Runtime detection using `dlsym()` for compatibility
3. **Windows SetFileTime()** - 100-nanosecond precision on Windows
4. **utimes()** - Microsecond precision on older POSIX systems
5. **Boost filesystem** - Second precision fallback for all platforms

```mermaid
graph LR
    subgraph "Fallback Chain"
        START["set_file_time()"] --> CHECK1{"utimensat available?"}
        CHECK1 --> |"Yes"| UTIMENSAT["Use utimensat<br/>(nanosecond)"]
        CHECK1 --> |"No"| CHECK2{"Dynamic utimensat?"}
        CHECK2 --> |"Yes"| DYN_UTIMENSAT["Use dynamic utimensat<br/>(nanosecond)"]
        CHECK2 --> |"No"| CHECK3{"Windows platform?"}
        CHECK3 --> |"Yes"| WINDOWS["Use SetFileTime<br/>(100-nanosecond)"]
        CHECK3 --> |"No"| CHECK4{"utimes available?"}
        CHECK4 --> |"Yes"| UTIMES["Use utimes<br/>(microsecond)"]
        CHECK4 --> |"No"| BOOST["Use Boost filesystem<br/>(second)"]
        
        UTIMENSAT --> SUCCESS["Return true/false"]
        DYN_UTIMENSAT --> SUCCESS
        WINDOWS --> SUCCESS
        UTIMES --> SUCCESS
        BOOST --> SUCCESS
    end
```

**Sources:** [src/util/time.cpp:264-334]()

## Timezone Handling and Local Time Conversion

The system provides timezone manipulation capabilities for converting between UTC and local time representations.

### Timezone Management Functions

| Function | Purpose | Thread Safety | Platform Differences |
|----------|---------|---------------|---------------------|
| `set_timezone()` | Internal timezone setting | Not thread-safe | Uses `SetEnvironmentVariableA()` on Windows, `setenv()`/`unsetenv()` on POSIX |
| `set_local_timezone()` | Public timezone setting with sign flip | Not thread-safe | Flips +/- signs to match expected behavior |
| `to_local_time()` | Convert UTC to local time | Depends on `mktime()` implementation | Uses `_mktime64()` on Windows |

The timezone string processing includes automatic sign flipping because the TZ environment variable interprets offsets opposite to common usage:

```mermaid
graph LR
    subgraph "Timezone String Processing"
        INPUT_TZ["Input: 'GMT+1'"]
        FLIP["Sign Flip Logic<br/>+ becomes -<br/>- becomes +"]
        OUTPUT_TZ["Output: 'GMT-1'"]
        SET_ENV["Set TZ environment<br/>variable"]
        TZSET["Call tzset() or _tzset()"]
    end
    
    INPUT_TZ --> FLIP
    FLIP --> OUTPUT_TZ
    OUTPUT_TZ --> SET_ENV
    SET_ENV --> TZSET
```

**Sources:** [src/util/time.cpp:227-243](), [src/util/time.cpp:81-101](), [src/util/time.cpp:213-225]()

## Platform-Specific Implementation Details

### Windows FILETIME Conversion

Windows uses FILETIME structures representing 100-nanosecond intervals since January 1, 1601. The conversion functions handle the epoch difference and precision scaling:

- **FiletimeOffset**: `0x19DB1DED53E8000ll` - Offset between Windows and Unix epochs
- **from_filetime()**: Converts FILETIME to Unix timestamp
- **to_filetime()**: Converts Unix timestamp to FILETIME with nanosecond precision

**Sources:** [src/util/time.cpp:55-77]()

### POSIX Implementation Variations

The POSIX implementation uses feature detection to choose the best available method:

- **INNOEXTRACT_HAVE_TIMEGM**: Uses GNU/BSD `timegm()` extension
- **INNOEXTRACT_HAVE_GMTIME_R**: Uses thread-safe `gmtime_r()`
- **INNOEXTRACT_HAVE_UTIMENSAT**: Uses nanosecond-precision file timestamps
- **INNOEXTRACT_HAVE_DYNAMIC_UTIMENSAT**: Runtime detection of `utimensat()`

**Sources:** [src/util/time.cpp:25-49](), [src/util/time.cpp:126-146](), [src/util/time.cpp:276-288]()

### Error Handling and Precision Warnings

The system includes timestamp truncation detection and logging for cases where the target precision cannot represent the full timestamp value:

```cpp
template <typename Time>
static Time to_time_t(time t, const char * file = "conversion") {
    Time ret = Time(t);
    if(time(ret) != t) {
        log_warning << "Truncating timestamp " << t << " to " << ret << " for " << file;
    }
    return ret;
}
```

**Sources:** [src/util/time.cpp:150-160]()

---

# Page: Utility Data Structures and Flags

# Utility Data Structures and Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto/iteratedhash.hpp](src/crypto/iteratedhash.hpp)
- [src/setup/version.hpp](src/setup/version.hpp)
- [src/setup/windows.cpp](src/setup/windows.cpp)
- [src/util/enum.hpp](src/util/enum.hpp)
- [src/util/flags.hpp](src/util/flags.hpp)
- [src/util/output.hpp](src/util/output.hpp)
- [src/util/storedenum.hpp](src/util/storedenum.hpp)
- [src/util/types.hpp](src/util/types.hpp)

</details>



This document covers the utility infrastructure for data structures and flags used throughout the innoextract codebase. These utilities provide typesafe flag operations, serialization/deserialization of enum values and bitfields from binary streams, output formatting helpers, and type manipulation tools.

For console I/O and user interface utilities, see [Console I/O and User Interface](#6.1). For text encoding and data loading utilities, see [Text Encoding and Data Loading](#6.2).

## Purpose and Scope

The utility data structures and flags system provides several key capabilities:

- **Typesafe Flags**: A compile-time safe system for working with bitfield flags using enum types
- **Stored Data Structures**: Templates for loading serialized enum values and bitfields from Inno Setup binary data
- **Output Formatting**: Utilities for nicely formatted display of data structures, hex values, and byte sizes
- **Enum Naming**: Infrastructure to associate human-readable names with enum values for debugging and display
- **Type Utilities**: Helper templates for type manipulation and compatibility

## Utility System Architecture

```mermaid
graph TB
    subgraph "Core Type System"
        FLAGS["flags<Enum>"]
        ENUM_SIZE["enum_size<Enum>"]
        ENUM_NAMES["enum_names<Enum>"]
    end
    
    subgraph "Binary Data Loading"
        STORED_ENUM["stored_enum<Mapping>"]
        STORED_FLAGS["stored_flags<Mapping>"]
        STORED_BITFIELD["stored_bitfield<Bits>"]
        STORED_FLAG_READER["stored_flag_reader<Enum>"]
    end
    
    subgraph "Output Formatting"
        QUOTED["quoted"]
        IF_NOT_EMPTY["if_not_empty"]
        IF_NOT["if_not<T>"]
        PRINT_HEX["print_hex<T>"]
        PRINT_BYTES["print_bytes<T>"]
    end
    
    subgraph "Type Utilities"
        UINT_T["uint_t<Bits>"]
        INT_T["int_t<Bits>"]
        COMPATIBLE_INT["compatible_integer<Base,Bits>"]
        STATIC_POLY["static_polymorphic<Impl>"]
    end
    
    FLAGS --> ENUM_SIZE
    FLAGS --> ENUM_NAMES
    STORED_FLAGS --> FLAGS
    STORED_ENUM --> ENUM_NAMES
    STORED_FLAG_READER --> FLAGS
    
    classDef core fill:#e1f5fe
    classDef loading fill:#f3e5f5
    classDef output fill:#e8f5e8
    classDef types fill:#fff3e0
    
    class FLAGS,ENUM_SIZE,ENUM_NAMES core
    class STORED_ENUM,STORED_FLAGS,STORED_BITFIELD,STORED_FLAG_READER loading
    class QUOTED,IF_NOT_EMPTY,IF_NOT,PRINT_HEX,PRINT_BYTES output
    class UINT_T,INT_T,COMPATIBLE_INT,STATIC_POLY types
```

Sources: [src/util/flags.hpp:1-224](), [src/util/storedenum.hpp:1-261](), [src/util/output.hpp:1-244](), [src/util/enum.hpp:1-119](), [src/util/types.hpp:1-107]()

## Typesafe Flags System

The flags system provides compile-time type safety for bitfield operations using enum values. It prevents common errors like mixing flags from different enum types.

### Core Flags Infrastructure

```mermaid
graph TB
    subgraph "Flag Declaration Macros"
        FLAGS_MACRO["FLAGS()"]
        DECLARE_FLAGS_OPERATORS["DECLARE_FLAGS_OPERATORS()"]
        FLAGS_OVERLOADS["FLAGS_OVERLOADS()"]
    end
    
    subgraph "flags<Enum> Template"
        FLAGS_CLASS["flags<Enum>"]
        ENUM_TYPE["enum_type"]
        BITSET_TYPE["std::bitset<bits>"]
    end
    
    subgraph "Operations"
        HAS["has(enum_type)"]
        HAS_ALL["hasAll(flags)"]
        OPERATORS["| & ^ ~ operators"]
    end
    
    subgraph "Usage Example"
        VERSION_FLAGS["setup::version::flags"]
        BITS16["Bits16"]
        UNICODE["Unicode"]
        ISX["ISX"]
    end
    
    FLAGS_MACRO --> FLAGS_CLASS
    DECLARE_FLAGS_OPERATORS --> FLAGS_CLASS
    FLAGS_OVERLOADS --> FLAGS_CLASS
    
    FLAGS_CLASS --> ENUM_TYPE
    FLAGS_CLASS --> BITSET_TYPE
    FLAGS_CLASS --> HAS
    FLAGS_CLASS --> HAS_ALL
    FLAGS_CLASS --> OPERATORS
    
    FLAGS_CLASS --> VERSION_FLAGS
    VERSION_FLAGS --> BITS16
    VERSION_FLAGS --> UNICODE
    VERSION_FLAGS --> ISX
```

Sources: [src/util/flags.hpp:34-223](), [src/setup/version.hpp:51-55]()

The `flags` template class wraps a `std::bitset` and provides typesafe operations:

| Operation | Purpose | Example |
|-----------|---------|---------|
| `has(flag)` | Test if specific flag is set | `variant.has(Unicode)` |
| `hasAll(flags)` | Test if all flags in set are present | `variant.hasAll(Bits16 \| Unicode)` |
| `operator\|` | Combine flags | `Bits16 \| Unicode` |
| `operator&` | Intersect flags | `variant & Unicode` |
| `operator~` | Invert flags | `~Unicode` |

### Flag Declaration Pattern

The typical pattern for declaring flags uses several macros working together:

```cpp
// From setup/version.hpp:51-55
FLAGS(flags,
    Bits16,
    Unicode, 
    ISX
);
```

This expands to create both the enum and the flags typedef. The `FLAGS_OVERLOADS` macro then provides the necessary operator overloads and size information.

Sources: [src/util/flags.hpp:203-222](), [src/setup/version.hpp:51-55]()

## Stored Data Structures

The stored data structures system handles loading serialized enum values and bitfields from Inno Setup's binary format. These templates automatically handle the conversion from stored integer values to runtime enum types.

### Stored Data Loading Architecture

```mermaid
graph LR
    subgraph "Binary Stream"
        ISTREAM["std::istream"]
    end
    
    subgraph "Mapping Definitions"
        STORED_ENUM_MAP["STORED_ENUM_MAP()"]
        STORED_FLAGS_MAP["STORED_FLAGS_MAP()"]
    end
    
    subgraph "Loading Templates"
        STORED_ENUM["stored_enum<Mapping>"]
        STORED_FLAGS["stored_flags<Mapping>"]
        STORED_BITFIELD["stored_bitfield<Bits>"]
    end
    
    subgraph "Runtime Values"
        ENUM_VALUE["enum_type"]
        FLAGS_VALUE["flags<enum_type>"]
        BITSET_VALUE["std::bitset<Bits>"]
    end
    
    ISTREAM --> STORED_ENUM
    ISTREAM --> STORED_FLAGS
    ISTREAM --> STORED_BITFIELD
    
    STORED_ENUM_MAP --> STORED_ENUM
    STORED_FLAGS_MAP --> STORED_FLAGS
    
    STORED_ENUM --> ENUM_VALUE
    STORED_FLAGS --> FLAGS_VALUE
    STORED_BITFIELD --> BITSET_VALUE
```

Sources: [src/util/storedenum.hpp:44-93](), [src/util/storedenum.hpp:156-188](), [src/util/storedenum.hpp:99-149]()

### Stored Enum Loading

The `stored_enum` template loads a single byte from the stream and maps it to an enum value using a compile-time mapping:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `STORED_ENUM_MAP` | Define integer→enum mapping | [src/util/storedenum.hpp:55-59]() |
| `stored_enum<Mapping>` | Load and convert single byte | [src/util/storedenum.hpp:65-93]() |
| `get()` | Convert to runtime enum value | [src/util/storedenum.hpp:82-91]() |

The system provides bounds checking and logs warnings for unexpected values, falling back to a default value defined in the mapping.

### Stored Flags Loading

The `stored_flags` template handles packed bitfields where each bit corresponds to a flag value:

```mermaid
graph TB
    subgraph "Bitfield Layout"
        BYTE1["Byte 0<br/>Bits 0-7"]
        BYTE2["Byte 1<br/>Bits 8-15"] 
        BYTE3["Byte 2<br/>Bits 16-23"]
        PADDING["Padding<br/>(3→4 bytes)"]
    end
    
    subgraph "Flag Mapping"
        BIT0["Bit 0 → Flag0"]
        BIT1["Bit 1 → Flag1"]
        BITN["Bit N → FlagN"]
    end
    
    subgraph "Result"
        FLAG_SET["flags<enum_type>"]
    end
    
    BYTE1 --> BIT0
    BYTE2 --> BIT1
    BYTE3 --> BITN
    
    BIT0 --> FLAG_SET
    BIT1 --> FLAG_SET
    BITN --> FLAG_SET
```

Sources: [src/util/storedenum.hpp:151-188](), [src/util/storedenum.hpp:117-119]()

The system handles Inno Setup's specific padding rules where 3-byte bitfields are padded to 4 bytes for non-16-bit builds.

### Dynamic Flag Reading

For cases where the flag mapping isn't known at compile time, `stored_flag_reader` provides a dynamic interface:

| Method | Purpose | Usage |
|--------|---------|-------|
| `add(flag)` | Declare next possible flag | Called for each potential flag |  
| `finalize()` | Complete reading and return result | Returns final `flags<enum_type>` |

Sources: [src/util/storedenum.hpp:196-247]()

## Output Formatting Utilities

The output formatting system provides utilities for displaying data structures in human-readable formats with proper styling and conditional output.

### Formatting Helper Architecture

```mermaid
graph TB
    subgraph "String Formatting"
        QUOTED["quoted"]
        QUOTE_OP["operator<<(quoted)"]
    end
    
    subgraph "Conditional Output"
        IF_NOT_EMPTY["if_not_empty"]
        IF_NOT["if_not<T>"]
        IF_NOT_EQUAL["if_not_equal()"]
        IF_NOT_ZERO["if_not_zero()"]
    end
    
    subgraph "Numeric Formatting"
        PRINT_HEX["print_hex<T>"]
        PRINT_BYTES["print_bytes<T>"]
        HEX_STRING["print_hex_string"]
    end
    
    subgraph "Color Support"
        COLOR_GREEN["color::green"]
        COLOR_RED["color::red"]
        COLOR_CYAN["color::cyan"]
    end
    
    QUOTED --> QUOTE_OP
    QUOTE_OP --> COLOR_GREEN
    QUOTE_OP --> COLOR_RED
    
    IF_NOT_EMPTY --> IF_NOT
    IF_NOT_EQUAL --> IF_NOT
    IF_NOT_ZERO --> IF_NOT
    
    PRINT_HEX --> HEX_STRING
    IF_NOT --> COLOR_CYAN
```

Sources: [src/util/output.hpp:37-82](), [src/util/output.hpp:84-119](), [src/util/output.hpp:122-243]()

### String and Value Formatting

The output utilities provide several formatting helpers:

| Utility | Purpose | Behavior |
|---------|---------|----------|
| `quoted(str)` | Quote and escape strings | Shows control chars as `<XX>` in red |
| `if_not_empty(name, value)` | Conditional string output | Shows byte count for long strings |
| `if_not_equal(name, val, excl)` | Conditional value output | Only outputs if value ≠ excluded |
| `print_hex(value)` | Hexadecimal formatting | Prefixes with `0x` |
| `print_bytes(size)` | Human-readable byte sizes | Uses KiB, MiB, etc. units |

The formatting preserves existing console color state and provides appropriate highlighting for different data types.

Sources: [src/util/output.hpp:45-60](), [src/util/output.hpp:72-82](), [src/util/output.hpp:99-106](), [src/util/output.hpp:136-144](), [src/util/output.hpp:213-235]()

## Enum Naming System

The enum naming system associates human-readable names with enum values for debugging output and user display.

### Enum Name Infrastructure

```mermaid
graph TB
    subgraph "Declaration Macros"
        NAMED_ENUM["NAMED_ENUM()"]
        NAMED_FLAGS["NAMED_FLAGS()"]
        NAMES["NAMES()"]
    end
    
    subgraph "Template Infrastructure"
        ENUM_NAMES["enum_names<Enum>"]
        NAME_FIELD["static name"]
        NAMES_ARRAY["static names[]"]
        COUNT_FIELD["static count"]
    end
    
    subgraph "Output Operations"
        ENUM_OUTPUT["operator<<(Enum)"]
        FLAGS_OUTPUT["operator<<(flags<Enum>)"]
    end
    
    NAMED_ENUM --> ENUM_NAMES
    NAMED_FLAGS --> ENUM_NAMES
    NAMES --> NAME_FIELD
    NAMES --> NAMES_ARRAY
    NAMES --> COUNT_FIELD
    
    ENUM_NAMES --> ENUM_OUTPUT
    ENUM_NAMES --> FLAGS_OUTPUT
```

Sources: [src/util/enum.hpp:47-83](), [src/util/enum.hpp:85-116]()

### Name Declaration Pattern

The typical pattern for declaring enum names:

1. Declare the enum type as named with `NAMED_ENUM`
2. Define the actual names with `NAMES` macro
3. Use `USE_ENUM_NAMES` to ensure proper linkage

The system automatically handles bounds checking and provides fallback output for unknown values as `(unknown:N)`.

Sources: [src/util/enum.hpp:58-74](), [src/util/enum.hpp:85-95]()

## Type Utilities

The type utilities provide helper templates for type manipulation and cross-platform compatibility.

### Type System Components

| Utility | Purpose | Usage |
|---------|---------|-------|
| `uint_t<Bits>::exact` | Fixed-size unsigned integers | Platform-independent exact types |
| `int_t<Bits>::exact` | Fixed-size signed integers | Platform-independent exact types |
| `compatible_integer<Base,Bits>` | Size-constrained integer types | Get integer ≤ Base size with specific bits |
| `static_polymorphic<Impl>` | CRTP helper | Hide ugly static casts to derived class |

The compatibility layer handles differences between Boost versions and provides consistent integer type access across platforms.

Sources: [src/util/types.hpp:37-89](), [src/util/types.hpp:91-102]()

### CRTP Helper Usage

The `static_polymorphic` template simplifies the Curiously Recurring Template Pattern:

```cpp
// Instead of static_cast<Derived*>(this) everywhere
class MyClass : public static_polymorphic<MyClass> {
    void method() {
        impl().derived_method(); // Clean access to derived
    }
};
```

This pattern is used throughout the cryptographic hash implementations to provide a clean interface to derived transform classes.

Sources: [src/util/types.hpp:91-102](), [src/crypto/iteratedhash.hpp:44-90]()

---

# Page: Cryptography and Security

# Cryptography and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto/checksum.cpp](src/crypto/checksum.cpp)
- [src/crypto/checksum.hpp](src/crypto/checksum.hpp)
- [src/crypto/hasher.cpp](src/crypto/hasher.cpp)
- [src/crypto/hasher.hpp](src/crypto/hasher.hpp)
- [src/crypto/iteratedhash.hpp](src/crypto/iteratedhash.hpp)
- [src/crypto/sha256.cpp](src/crypto/sha256.cpp)
- [src/crypto/sha256.hpp](src/crypto/sha256.hpp)
- [src/setup/windows.cpp](src/setup/windows.cpp)
- [src/stream/checksum.hpp](src/stream/checksum.hpp)
- [src/util/enum.hpp](src/util/enum.hpp)
- [src/util/math.hpp](src/util/math.hpp)
- [src/util/output.hpp](src/util/output.hpp)
- [src/util/types.hpp](src/util/types.hpp)

</details>



This document covers the cryptographic and security components of innoextract, focusing on checksum calculation, hash functions, and data integrity verification systems. The cryptography system provides support for multiple hash algorithms (MD5, SHA-1, SHA-256, CRC32, Adler32) and integrates with the stream processing pipeline to verify file integrity during extraction.

For information about stream processing and data decompression, see [Stream Processing Pipeline](#5).

## Checksum Types and Data Structures

The cryptography system supports multiple checksum algorithms through a unified type system defined in `crypto::checksum_type` enumeration.

### Supported Checksum Algorithms

| Algorithm | Type | Output Size | Use Case |
|-----------|------|-------------|----------|
| None | `crypto::None` | 0 bytes | No verification |
| Adler32 | `crypto::Adler32` | 4 bytes | Fast checksum |
| CRC32 | `crypto::CRC32` | 4 bytes | Error detection |
| MD5 | `crypto::MD5` | 16 bytes | Legacy hash |
| SHA-1 | `crypto::SHA1` | 20 bytes | Legacy hash |
| SHA-256 | `crypto::SHA256` | 32 bytes | Secure hash |
| PBKDF2+XChaCha20 | `crypto::PBKDF2_SHA256_XChaCha20` | 4 bytes | Encrypted archives |

### Checksum Data Structure

```mermaid
classDiagram
    class checksum {
        +union data
        +checksum_type type
        +operator==(checksum) bool
        +operator!=(checksum) bool
    }
    
    class checksum_data {
        <<union>>
        +uint32_t adler32
        +uint32_t crc32
        +char md5[16]
        +char sha1[20]
        +char sha256[32]
        +char check[4]
    }
    
    class checksum_type {
        <<enumeration>>
        None
        Adler32
        CRC32
        MD5
        SHA1
        SHA256
        PBKDF2_SHA256_XChaCha20
    }
    
    checksum --> checksum_data : contains
    checksum --> checksum_type : uses
```

**Sources:** [src/crypto/checksum.hpp:41-67](), [src/crypto/checksum.cpp:32-47]()

## Hash Calculation System

The hash calculation system provides a unified interface for computing checksums through the `crypto::hasher` class and underlying algorithm implementations.

### Hasher Architecture

```mermaid
graph TD
    subgraph "Unified Interface"
        hasher["crypto::hasher"]
    end
    
    subgraph "Algorithm Implementations"
        adler32_impl["crypto::adler32"]
        crc32_impl["crypto::crc32"]
        md5_impl["crypto::md5"]
        sha1_impl["crypto::sha1"]
        sha256_impl["crypto::sha256"]
    end
    
    subgraph "Template Framework"
        iterated_hash["iterated_hash&lt;T&gt;"]
        checksum_base["checksum_base&lt;Impl&gt;"]
    end
    
    hasher --> adler32_impl
    hasher --> crc32_impl
    hasher --> md5_impl
    hasher --> sha1_impl
    hasher --> sha256_impl
    
    md5_impl --> iterated_hash
    sha1_impl --> iterated_hash
    sha256_impl --> iterated_hash
    
    iterated_hash --> checksum_base
    adler32_impl --> checksum_base
    crc32_impl --> checksum_base
```

**Sources:** [src/crypto/hasher.hpp:41-63](), [src/crypto/iteratedhash.hpp:44-90]()

### Hash Calculation Workflow

```mermaid
sequenceDiagram
    participant Client
    participant hasher as "crypto::hasher"
    participant impl as "Algorithm Implementation"
    
    Client->>hasher: hasher(checksum_type)
    hasher->>impl: init()
    
    loop Data Processing
        Client->>hasher: update(data, size)
        hasher->>impl: update(data, size)
    end
    
    Client->>hasher: finalize()
    hasher->>impl: finalize()
    impl-->>hasher: hash result
    hasher-->>Client: crypto::checksum
```

**Sources:** [src/crypto/hasher.cpp:25-70]()

## Iterated Hash Framework

The system implements a generic framework for Merkle-Damgård construction hash algorithms through the `iterated_hash` template class.

### Template Structure

```mermaid
classDiagram
    class iterated_hash~T~ {
        +typedef transform T
        +typedef hash_word
        +typedef byte_order
        +enum block_size
        +enum hash_size
        +init()
        +update(data, length)
        +finalize(result)
        +prepare_state(data, count, state)
        -hash(state, input, length) size_t
        -pad(last_block_size, pad_first)
        -buffer[block_size]
        -state_t state
        -hash_word count_lo
        -hash_word count_hi
    }
    
    class transform_interface {
        <<interface>>
        +typedef hash_word
        +typedef byte_order
        +enum offset
        +enum block_size
        +enum hash_size
        +init(state) static
        +transform(state, data) static
    }
    
    class sha256_transform {
        +typedef uint32_t hash_word
        +typedef big_endian byte_order
        +enum offset = 1
        +enum block_size = 64
        +enum hash_size = 32
        +init(state) static
        +transform(state, data) static
    }
    
    iterated_hash~T~ --> transform_interface : requires
    sha256_transform ..|> transform_interface : implements
    iterated_hash~sha256_transform~ : "typedef sha256"
```

**Sources:** [src/crypto/iteratedhash.hpp:44-194](), [src/crypto/sha256.hpp:36-53]()

## Stream Processing Integration

The cryptography system integrates with the boost::iostreams framework through the `checksum_filter` class, enabling transparent checksum calculation during data streaming.

### Stream Filter Architecture

```mermaid
graph LR
    subgraph "Stream Pipeline"
        source["Data Source"]
        checksum_filter["stream::checksum_filter"]
        destination["Processed Data"]
    end
    
    subgraph "Checksum Calculation"
        hasher_instance["crypto::hasher"]
        checksum_result["crypto::checksum*"]
    end
    
    source --> checksum_filter
    checksum_filter --> destination
    checksum_filter --> hasher_instance
    hasher_instance --> checksum_result
    
    checksum_filter -.->|"read() calls update()"| hasher_instance
    checksum_filter -.->|"EOF calls finalize()"| checksum_result
```

**Sources:** [src/stream/checksum.hpp:43-84]()

### Checksum Filter Implementation

The `stream::checksum_filter` class implements the boost::iostreams multichar input filter interface:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `checksum_filter(dest, type)` | Constructor | Initializes hasher with specified algorithm |
| `read(src, dest, n)` | Data processing | Updates hasher and forwards data |
| End-of-stream handling | Finalization | Calls `hasher.finalize()` and stores result |

**Sources:** [src/stream/checksum.hpp:58-76]()

## SHA-256 Implementation Details

The SHA-256 implementation follows the FIPS 180-4 standard and uses the iterated hash framework for consistent memory management and data processing.

### SHA-256 Transform Function

```mermaid
graph TD
    subgraph "SHA-256 Processing"
        input_block["64-byte Input Block"]
        message_schedule["Message Schedule W[0..63]"]
        working_variables["Working Variables a-h"]
        round_function["Round Function (64 rounds)"]
        state_update["State Update"]
    end
    
    subgraph "Round Operations"
        maj["Maj(a,b,c)"]
        ch["Ch(e,f,g)"]
        sigma0["Σ0(a)"]
        sigma1["Σ1(e)"]
        k_constant["K[i] Constant"]
    end
    
    input_block --> message_schedule
    message_schedule --> round_function
    working_variables --> round_function
    round_function --> maj
    round_function --> ch
    round_function --> sigma0
    round_function --> sigma1
    round_function --> k_constant
    round_function --> state_update
    state_update --> working_variables
```

**Sources:** [src/crypto/sha256.cpp:53-135]()

### Constants and Mathematical Operations

The SHA-256 implementation includes:
- 64 round constants `sha256_k[]` array
- Bitwise rotation functions (`rotr_fixed`)
- Logical functions (Ch, Maj, Σ0, Σ1, σ0, σ1)
- Message schedule expansion

**Sources:** [src/crypto/sha256.cpp:31-40](), [src/util/math.hpp:99-137]()

## Output and Display Utilities

The system provides comprehensive output formatting for checksums and cryptographic data through specialized stream operators and utility functions.

### Hexadecimal Display Functions

```mermaid
classDiagram
    class print_hex~T~ {
        +T value
        +print_hex(data)
        +operator==(print_hex) bool
        +operator!=(print_hex) bool
    }
    
    class print_hex_string {
        +const char* data
        +size_t size
        +print_hex_string(string, length)
    }
    
    class checksum_output {
        +operator<<(ostream, checksum)
        +format_by_type()
        +hex_formatting()
    }
    
    print_hex~T~ --> checksum_output : used by
    print_hex_string --> checksum_output : used by
```

**Sources:** [src/util/output.hpp:124-183](), [src/crypto/checksum.cpp:61-109]()

---

# Page: Checksum Calculation and Verification

# Checksum Calculation and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto/checksum.cpp](src/crypto/checksum.cpp)
- [src/crypto/checksum.hpp](src/crypto/checksum.hpp)
- [src/crypto/hasher.cpp](src/crypto/hasher.cpp)
- [src/crypto/hasher.hpp](src/crypto/hasher.hpp)
- [src/crypto/sha256.cpp](src/crypto/sha256.cpp)
- [src/crypto/sha256.hpp](src/crypto/sha256.hpp)
- [src/stream/checksum.hpp](src/stream/checksum.hpp)
- [src/util/math.hpp](src/util/math.hpp)

</details>



This document covers the cryptographic checksum system used by innoextract to verify file integrity during extraction. The system supports multiple hash algorithms including MD5, SHA-1, SHA-256, CRC32, and Adler32, providing a unified interface for calculating and verifying checksums of extracted files.

For information about other cryptographic utilities such as hash function implementations, see [Hash Functions and Cryptographic Utilities](#7.2).

## Architecture Overview

The checksum system consists of three main components: the checksum data structure, the unified hasher interface, and stream processing integration.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Data Structures"
        CHECKSUM[checksum<br/>"crypto::checksum"]
        TYPES[checksum_type<br/>"enum crypto::checksum_type"]
    end
    
    subgraph "Calculation Engine"
        HASHER[hasher<br/>"crypto::hasher"]
        BASE[checksum_base<br/>"crypto::checksum_base"]
    end
    
    subgraph "Hash Implementations"
        ADLER32[adler32<br/>"crypto::adler32"]
        CRC32[crc32<br/>"crypto::crc32"]
        MD5[md5<br/>"crypto::md5"]
        SHA1[sha1<br/>"crypto::sha1"]
        SHA256[sha256<br/>"crypto::sha256"]
    end
    
    subgraph "Stream Integration"
        FILTER[checksum_filter<br/>"stream::checksum_filter"]
        IOSTREAMS["Boost.Iostreams<br/>Pipeline"]
    end
    
    TYPES --> CHECKSUM
    CHECKSUM --> HASHER
    BASE --> HASHER
    
    HASHER --> ADLER32
    HASHER --> CRC32
    HASHER --> MD5
    HASHER --> SHA1
    HASHER --> SHA256
    
    HASHER --> FILTER
    FILTER --> IOSTREAMS
```

Sources: [src/crypto/checksum.hpp:41-67](), [src/crypto/hasher.hpp:41-63](), [src/stream/checksum.hpp:43-84]()

### Checksum Calculation Flow

```mermaid
graph LR
    subgraph "Input Processing"
        DATA["Input Data<br/>char* buffer"]
        TYPE["Checksum Type<br/>checksum_type"]
    end
    
    subgraph "Hasher Operations"
        INIT["hasher::hasher()<br/>Constructor"]
        UPDATE["hasher::update()<br/>Process Data"]
        FINAL["hasher::finalize()<br/>Get Result"]
    end
    
    subgraph "Algorithm Selection"
        SWITCH["Switch Statement<br/>active_type"]
        ALG_IMPL["Algorithm Implementation<br/>adler32, crc32, md5, etc."]
    end
    
    subgraph "Output"
        RESULT["checksum Result<br/>crypto::checksum"]
        VERIFY["Verification<br/>operator=="]
    end
    
    TYPE --> INIT
    INIT --> SWITCH
    SWITCH --> ALG_IMPL
    DATA --> UPDATE
    UPDATE --> ALG_IMPL
    ALG_IMPL --> FINAL
    FINAL --> RESULT
    RESULT --> VERIFY
```

Sources: [src/crypto/hasher.cpp:25-37](), [src/crypto/hasher.cpp:39-51](), [src/crypto/hasher.cpp:53-70]()

## Checksum Types and Data Structures

The system supports multiple checksum algorithms through a unified enumeration and data structure.

### Supported Checksum Types

| Type | Size | Purpose |
|------|------|---------|
| `None` | 0 bytes | No checksum verification |
| `Adler32` | 4 bytes | Fast checksum for basic integrity |
| `CRC32` | 4 bytes | Standard cyclic redundancy check |
| `MD5` | 16 bytes | Legacy cryptographic hash |
| `SHA1` | 20 bytes | Legacy cryptographic hash |
| `SHA256` | 32 bytes | Modern cryptographic hash |
| `PBKDF2_SHA256_XChaCha20` | 4 bytes | Encrypted checksum verification |

Sources: [src/crypto/checksum.hpp:41-49]()

### Checksum Data Structure

The `crypto::checksum` structure uses a union to efficiently store different checksum types:

```cpp
struct checksum {
    union {
        boost::uint32_t adler32;
        boost::uint32_t crc32;
        char md5[16];
        char sha1[20];
        char sha256[32];
        char check[4];
    };
    checksum_type type;
    // ...
};
```

The structure provides comparison operators for verification through `operator==` and `operator!=`.

Sources: [src/crypto/checksum.hpp:51-67](), [src/crypto/checksum.cpp:32-47]()

## Hash Calculation Process

The `crypto::hasher` class provides a unified interface for calculating checksums using different algorithms.

### Hasher Implementation

The hasher uses a union to store different algorithm implementations and switches between them based on the selected type:

```cpp
class hasher : checksum_base<hasher> {
private:
    checksum_type active_type;
    union {
        crypto::adler32 adler32;
        crypto::crc32 crc32;
        crypto::md5 md5;
        crypto::sha1 sha1;
        crypto::sha256 sha256;
    };
};
```

### Calculation Workflow

```mermaid
graph TD
    subgraph "Initialization Phase"
        CONSTRUCT["hasher(checksum_type)"]
        INIT_ALG["Algorithm init()"]
    end
    
    subgraph "Update Phase"
        UPDATE_CALL["update(data, size)"]
        SWITCH_UPDATE["Switch on active_type"]
        ALG_UPDATE["Algorithm update()"]
    end
    
    subgraph "Finalization Phase"
        FINALIZE_CALL["finalize()"]
        SWITCH_FINAL["Switch on active_type"]
        ALG_FINAL["Algorithm finalize()"]
        RESULT["Return checksum"]
    end
    
    CONSTRUCT --> INIT_ALG
    INIT_ALG --> UPDATE_CALL
    UPDATE_CALL --> SWITCH_UPDATE
    SWITCH_UPDATE --> ALG_UPDATE
    ALG_UPDATE --> UPDATE_CALL
    UPDATE_CALL --> FINALIZE_CALL
    FINALIZE_CALL --> SWITCH_FINAL
    SWITCH_FINAL --> ALG_FINAL
    ALG_FINAL --> RESULT
```

Sources: [src/crypto/hasher.hpp:55-61](), [src/crypto/hasher.cpp:25-37](), [src/crypto/hasher.cpp:39-51](), [src/crypto/hasher.cpp:53-70]()

## Stream Processing Integration

The checksum system integrates with Boost.Iostreams through the `stream::checksum_filter` class, allowing checksum calculation during stream processing operations.

### Stream Filter Architecture

```mermaid
graph LR
    subgraph "Input Stream"
        SOURCE["Data Source<br/>Compressed/Encrypted"]
    end
    
    subgraph "Filter Chain"
        DECOMP["Decompression<br/>Filter"]
        CHECKSUM_FILTER["checksum_filter<br/>stream::checksum_filter"]
        OTHER["Other Filters"]
    end
    
    subgraph "Checksum Processing"
        HASHER_INTERNAL["Internal hasher<br/>crypto::hasher"]
        OUTPUT_PTR["Output Pointer<br/>crypto::checksum*"]
    end
    
    subgraph "Final Output"
        EXTRACTED["Extracted Data"]
        FINAL_CHECKSUM["Final Checksum<br/>crypto::checksum"]
    end
    
    SOURCE --> DECOMP
    DECOMP --> CHECKSUM_FILTER
    CHECKSUM_FILTER --> OTHER
    
    CHECKSUM_FILTER --> HASHER_INTERNAL
    HASHER_INTERNAL --> OUTPUT_PTR
    
    OTHER --> EXTRACTED
    OUTPUT_PTR --> FINAL_CHECKSUM
```

Sources: [src/stream/checksum.hpp:43-84]()

### Filter Implementation

The `checksum_filter` processes data as it flows through the stream pipeline:

```cpp
template <typename Source>
std::streamsize read(Source & src, char * dest, std::streamsize n) {
    std::streamsize nread = boost::iostreams::read(src, dest, n);
    
    if(nread > 0) {
        hasher.update(dest, size_t(nread));
    } else if(output) {
        *output = hasher.finalize();
        output = NULL;
    }
    
    return nread;
}
```

Sources: [src/stream/checksum.hpp:63-76]()

## Checksum Verification Process

Verification is performed by comparing calculated checksums with expected values using the equality operators.

### Verification Flow

```mermaid
graph TB
    subgraph "Calculated Checksum"
        CALC["Calculated<br/>crypto::checksum"]
        CALC_TYPE["calc.type"]
        CALC_DATA["calc.union_data"]
    end
    
    subgraph "Expected Checksum" 
        EXPECT["Expected<br/>crypto::checksum"]
        EXPECT_TYPE["expect.type"]
        EXPECT_DATA["expect.union_data"]
    end
    
    subgraph "Comparison Process"
        TYPE_CHECK["Type Comparison<br/>calc.type == expect.type"]
        DATA_COMPARE["Data Comparison<br/>Switch on type"]
        MEMCMP["memcmp() for hashes"]
        UINT_CMP["== for integers"]
    end
    
    subgraph "Result"
        MATCH["Checksums Match"]
        NO_MATCH["Checksums Don't Match"]
    end
    
    CALC_TYPE --> TYPE_CHECK
    EXPECT_TYPE --> TYPE_CHECK
    TYPE_CHECK -->|"True"| DATA_COMPARE
    TYPE_CHECK -->|"False"| NO_MATCH
    
    CALC_DATA --> DATA_COMPARE
    EXPECT_DATA --> DATA_COMPARE
    
    DATA_COMPARE -->|"MD5,SHA1,SHA256"| MEMCMP
    DATA_COMPARE -->|"Adler32,CRC32"| UINT_CMP
    
    MEMCMP -->|"0"| MATCH
    MEMCMP -->|"!0"| NO_MATCH
    UINT_CMP -->|"True"| MATCH
    UINT_CMP -->|"False"| NO_MATCH
```

Sources: [src/crypto/checksum.cpp:32-47]()

### Output Formatting

The system provides formatted output for checksums through the stream insertion operator:

```cpp
std::ostream & operator<<(std::ostream & os, const crypto::checksum & checksum);
```

This formats checksums appropriately based on their type:
- 32-bit values (Adler32, CRC32) as hexadecimal with `0x` prefix
- Hash values (MD5, SHA1, SHA256) as lowercase hexadecimal strings  
- No checksum types display `(no checksum)`

Sources: [src/crypto/checksum.cpp:61-109]()

---

# Page: Hash Functions and Cryptographic Utilities

# Hash Functions and Cryptographic Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto/iteratedhash.hpp](src/crypto/iteratedhash.hpp)
- [src/setup/windows.cpp](src/setup/windows.cpp)
- [src/util/enum.hpp](src/util/enum.hpp)
- [src/util/output.hpp](src/util/output.hpp)
- [src/util/types.hpp](src/util/types.hpp)

</details>



This document covers the low-level hash function implementations and cryptographic utilities used throughout the innoextract codebase. These components provide the foundational building blocks for checksum calculation and file integrity verification. For information about the higher-level checksum system that uses these utilities, see [Checksum Calculation and Verification](#7.1).

## Purpose and Scope

The hash functions and cryptographic utilities provide:
- Generic iterated hash algorithm framework
- Block-based hash processing with buffering
- Endian-aware hash computations
- Hex formatting utilities for displaying hash values
- Performance optimizations for aligned memory access

## Iterated Hash Framework Architecture

The core of the hash system is built around the `iterated_hash` template class, which provides a generic framework for implementing block-based hash algorithms like SHA-256, MD5, and others.

### Core Hash Processing Flow

```mermaid
graph TD
    subgraph "Hash Input Processing"
        INPUT["Hash Input Data"]
        BUFFER["Internal Buffer"]
        ALIGNMENT["Alignment Check"]
    end
    
    subgraph "Block Processing Engine"
        TRANSFORM["Transform Function<br/>(Algorithm-Specific)"]
        STATE["Hash State Array"]
        COUNTER["Bit Counter<br/>(count_lo, count_hi)"]
    end
    
    subgraph "Finalization"
        PAD["Padding Logic"]
        FINAL_BLOCK["Final Block Processing"]
        OUTPUT["Hash Output"]
    end
    
    INPUT --> BUFFER
    BUFFER --> ALIGNMENT
    ALIGNMENT --> TRANSFORM
    TRANSFORM --> STATE
    STATE --> COUNTER
    
    COUNTER --> PAD
    PAD --> FINAL_BLOCK
    FINAL_BLOCK --> OUTPUT
    
    STATE -.-> TRANSFORM
    COUNTER -.-> PAD
```

**Hash Processing Components**

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `iterated_hash<T>` | Generic hash framework | `init()`, `update()`, `finalize()` |
| `transform` | Algorithm-specific transform | `transform()`, `init()` |
| `state_t` | Hash state storage | N/A (array type) |
| Buffer | Input data buffering | Internal management |

Sources: [src/crypto/iteratedhash.hpp:44-90]()

### Template-Based Hash Architecture

The `iterated_hash` class uses the Curiously Recurring Template Pattern (CRTP) to provide a flexible framework that can accommodate different hash algorithms:

```mermaid
graph TB
    subgraph "Template Framework"
        ITERATED_HASH["iterated_hash&lt;T&gt;<br/>Generic Framework"]
        CHECKSUM_BASE["checksum_base&lt;iterated_hash&lt;T&gt;&gt;<br/>CRTP Base"]
        TRANSFORM_T["Transform Type T<br/>Algorithm Implementation"]
    end
    
    subgraph "Algorithm Specifics"
        HASH_WORD["hash_word<br/>Word Size"]
        BYTE_ORDER["byte_order<br/>Endianness"]
        BLOCK_SIZE["block_size<br/>Processing Block Size"]
        HASH_SIZE["hash_size<br/>Output Size"]
    end
    
    subgraph "Concrete Implementations"
        SHA256["SHA256 Transform"]
        MD5["MD5 Transform"]
        OTHER["Other Hash Algorithms"]
    end
    
    ITERATED_HASH --> CHECKSUM_BASE
    TRANSFORM_T --> ITERATED_HASH
    
    TRANSFORM_T --> HASH_WORD
    TRANSFORM_T --> BYTE_ORDER
    TRANSFORM_T --> BLOCK_SIZE
    TRANSFORM_T --> HASH_SIZE
    
    SHA256 --> TRANSFORM_T
    MD5 --> TRANSFORM_T
    OTHER --> TRANSFORM_T
```

Sources: [src/crypto/iteratedhash.hpp:44-56]()

## Hash Processing Implementation

### Block-Based Processing with Buffering

The hash framework processes data in fixed-size blocks while maintaining an internal buffer for incomplete blocks:

```mermaid
graph LR
    subgraph "Input Data Stream"
        DATA1["Data Chunk 1"]
        DATA2["Data Chunk 2"]
        DATA3["Data Chunk 3"]
        DATAN["Data Chunk N"]
    end
    
    subgraph "Buffer Management"
        BUFFER["Internal Buffer<br/>(block_size bytes)"]
        LEFTOVER["Leftover Bytes"]
    end
    
    subgraph "Block Processing"
        FULL_BLOCKS["Full Block Processing"]
        HASH_STATE["Hash State Update"]
        ALIGNMENT_OPT["Alignment Optimization"]
    end
    
    DATA1 --> BUFFER
    DATA2 --> BUFFER
    DATA3 --> BUFFER
    DATAN --> BUFFER
    
    BUFFER --> FULL_BLOCKS
    BUFFER --> LEFTOVER
    
    FULL_BLOCKS --> ALIGNMENT_OPT
    ALIGNMENT_OPT --> HASH_STATE
    
    LEFTOVER -.-> BUFFER
```

**Buffer Management Logic**

The `update()` method handles data buffering and block processing:

| Scenario | Action |
|----------|--------|
| Buffer partial + new data < block_size | Store in buffer, return |
| Buffer partial + new data ≥ block_size | Complete block, process, continue |
| Aligned input data | Direct processing without copying |
| Unaligned input data | Copy to aligned buffer, then process |

Sources: [src/crypto/iteratedhash.hpp:92-128]()

### Endianness and Alignment Optimizations

The hash framework includes performance optimizations for different system architectures:

```mermaid
graph TD
    subgraph "Input Data Analysis"
        INPUT_DATA["Input Data Pointer"]
        ENDIAN_CHECK["Native Byte Order?"]
        ALIGN_CHECK["Pointer Aligned?"]
    end
    
    subgraph "Optimization Paths"
        FAST_PATH["Fast Path<br/>Direct Processing"]
        SLOW_PATH["Slow Path<br/>Copy & Convert"]
    end
    
    subgraph "Processing Methods"
        DIRECT_CAST["Direct Cast to hash_word*"]
        ALIGNED_BUFFER["Aligned Buffer Copy"]
        BYTE_ORDER_LOAD["byte_order::load()"]
    end
    
    INPUT_DATA --> ENDIAN_CHECK
    ENDIAN_CHECK -->|"Yes"| ALIGN_CHECK
    ENDIAN_CHECK -->|"No"| SLOW_PATH
    
    ALIGN_CHECK -->|"Yes"| FAST_PATH
    ALIGN_CHECK -->|"No"| SLOW_PATH
    
    FAST_PATH --> DIRECT_CAST
    SLOW_PATH --> ALIGNED_BUFFER
    SLOW_PATH --> BYTE_ORDER_LOAD
```

Sources: [src/crypto/iteratedhash.hpp:131-161]()

## Hash Output and Display Utilities

### Hex Formatting System

The output utilities provide comprehensive hex formatting capabilities for displaying hash values and binary data:

```mermaid
graph TB
    subgraph "Hex Output Types"
        HEX_VALUE["print_hex&lt;T&gt;<br/>Numeric Values"]
        HEX_STRING["print_hex_string<br/>Byte Arrays"]
        HEX_STD_STRING["print_hex(std::string)<br/>String Data"]
    end
    
    subgraph "Formatting Features"
        ZERO_PAD["Zero Padding"]
        UPPERCASE["Hex Uppercase"]
        STREAM_FORMAT["Stream Formatting"]
    end
    
    subgraph "Output Streams"
        CONSOLE_OUT["Console Output"]
        FILE_OUT["File Output"]
        STRING_OUT["String Output"]
    end
    
    HEX_VALUE --> ZERO_PAD
    HEX_STRING --> ZERO_PAD
    HEX_STD_STRING --> ZERO_PAD
    
    ZERO_PAD --> UPPERCASE
    UPPERCASE --> STREAM_FORMAT
    
    STREAM_FORMAT --> CONSOLE_OUT
    STREAM_FORMAT --> FILE_OUT
    STREAM_FORMAT --> STRING_OUT
```

**Hex Formatting Functions**

| Function | Purpose | Usage |
|----------|---------|-------|
| `print_hex<T>(T value)` | Format numeric values as hex | Hash word output |
| `print_hex(const char*, size_t)` | Format byte arrays as hex | Raw hash data |
| `print_hex(const std::string&)` | Format strings as hex | String hash representation |

Sources: [src/util/output.hpp:172-183]()

### Specialized Output Utilities

The output system includes additional utilities for formatted display:

```mermaid
graph LR
    subgraph "Utility Classes"
        QUOTED["quoted<br/>String Quoting"]
        IF_NOT_EMPTY["if_not_empty<br/>Conditional Output"]
        IF_NOT_ZERO["if_not_zero<br/>Non-zero Values"]
        PRINT_BYTES["print_bytes<br/>Size Formatting"]
    end
    
    subgraph "Output Features"
        COLOR_SUPPORT["Color Support"]
        CONDITIONAL_DISPLAY["Conditional Display"]
        SIZE_UNITS["Human-Readable Sizes"]
        ESCAPE_SEQUENCES["Escape Sequences"]
    end
    
    QUOTED --> COLOR_SUPPORT
    QUOTED --> ESCAPE_SEQUENCES
    
    IF_NOT_EMPTY --> CONDITIONAL_DISPLAY
    IF_NOT_ZERO --> CONDITIONAL_DISPLAY
    
    PRINT_BYTES --> SIZE_UNITS
    PRINT_BYTES --> COLOR_SUPPORT
```

Sources: [src/util/output.hpp:37-243]()

## Integration with Checksum System

The iterated hash framework serves as the foundation for the higher-level checksum system, providing the low-level hash computation capabilities that are wrapped by algorithm-specific checksum implementations.

**Hash Framework Usage Pattern**

| Layer | Component | Responsibility |
|-------|-----------|----------------|
| Application | Checksum verification | File integrity checking |
| Checksum | Algorithm wrappers | SHA256, MD5, CRC32 interfaces |
| Hash Framework | `iterated_hash<T>` | Generic block processing |
| Transform | Algorithm-specific | Actual hash computations |

The hash utilities work together to provide a complete cryptographic foundation for file integrity verification in the innoextract tool, supporting multiple hash algorithms through a unified interface while maintaining high performance through architecture-specific optimizations.

Sources: [src/crypto/iteratedhash.hpp:44-195](), [src/util/output.hpp:146-183]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/goggalaxy.cpp](src/cli/goggalaxy.cpp)
- [src/cli/goggalaxy.hpp](src/cli/goggalaxy.hpp)
- [src/setup/expression.cpp](src/setup/expression.cpp)
- [src/setup/expression.hpp](src/setup/expression.hpp)

</details>



This document covers the advanced specialized features of innoextract that handle complex installer scenarios and conditional logic. These features extend the core extraction capabilities to support sophisticated Inno Setup installer formats and evaluation of conditional expressions.

The two primary advanced features are:
- **Expression Evaluation**: A boolean expression parser and evaluator for handling conditional logic in setup files
- **GOG Galaxy Support**: Specialized handling for GOG.com installers that use multi-part file formats with custom compression and assembly logic

For detailed implementation specifics of these features, see [GOG Galaxy Support and Expression Parsing](#8.1).

## Expression Evaluation System

The expression evaluation system provides boolean logic processing for Inno Setup conditional expressions. This enables innoextract to properly handle files and components that should only be installed under specific conditions.

### Expression Parser Architecture

```mermaid
graph TB
    subgraph "Expression Input"
        EXPR_STR["Expression String<br/>\"lang1 and not lang2\""]
        TEST_VAR["Test Variable<br/>\"lang1\""]
    end
    
    subgraph "Tokenization"
        TOKENIZER["Tokenizer<br/>is_identifier_start()<br/>is_identifier()"]
        TOKENS["Token Types<br/>op_and, op_or, op_not<br/>identifier, paren_left/right"]
    end
    
    subgraph "Parsing & Evaluation"
        EVALUATOR["evaluator class<br/>recursive descent parser"]
        EVAL_EXPR["eval_expression()"]
        EVAL_TERM["eval_term()"]
        EVAL_FACTOR["eval_factor()"]
        EVAL_ID["eval_identifier()"]
    end
    
    subgraph "Output"
        RESULT["Boolean Result<br/>true/false match"]
    end
    
    EXPR_STR --> TOKEN_STREAM
    TEST_VAR --> TOKEN_STREAM
    TOKEN_STREAM --> TOKENIZER
    TOKENIZER --> TOKENS
    TOKENS --> EVALUATOR
    EVALUATOR --> EVAL_EXPR
    EVAL_EXPR --> EVAL_TERM
    EVAL_TERM --> EVAL_FACTOR
    EVAL_FACTOR --> EVAL_ID
    EVAL_ID --> RESULT
```

The expression evaluator implements a recursive descent parser with operator precedence handling. The `evaluator` class processes tokens through a hierarchy of parsing methods: `eval_expression()` handles OR operations, `eval_term()` handles AND operations, and `eval_factor()` handles NOT operations and parentheses.

**Sources:** [src/setup/expression.cpp:42-158](), [src/setup/expression.hpp:21-42]()

### Expression API Functions

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `expression_match()` | Evaluate expression against test variable | `test` string, `expression` string | `bool` - true if expression matches |
| `is_simple_expression()` | Check if expression contains only identifier characters | `expression` string | `bool` - true if simple |

The `expression_match()` function serves as the main entry point, creating an `evaluator` instance and handling parsing errors gracefully by logging warnings and returning true as a safe default.

**Sources:** [src/setup/expression.cpp:162-186]()

## GOG Galaxy Multi-Part File Support

The GOG Galaxy support system handles specialized installer formats used by GOG.com that split large files into multiple compressed parts. This system parses embedded script function calls to reconstruct the original file structure and metadata.

### GOG Galaxy Processing Pipeline

```mermaid
graph TB
    subgraph "Detection"
        GOG_CHECK["GOG Detection<br/>check publisher URLs"]
        FORCE_FLAG["Force Flag<br/>--gog-galaxy option"]
    end
    
    subgraph "Script Parsing"
        FUNC_PARSER["parse_function_call()<br/>before_install()<br/>after_install()"]
        START_INFO["Multi-part Start Info<br/>checksum, filename, part_count"]
        PART_INFO["Part Info<br/>part_checksum, compressed_size, uncompressed_size"]
    end
    
    subgraph "Constraint Processing"
        CONSTRAINT_PARSER["parse_constraints()<br/>language/arch/OS parsing"]
        CONSTRAINT_EXPR["create_constraint_expression()<br/>convert to Inno Setup format"]
    end
    
    subgraph "File Reconstruction"
        MULTI_PART["Multi-part Assembly<br/>additional_locations vector"]
        CHECKSUM_RESTORE["parse_checksum()<br/>MD5 reconstruction"]
        FILTER_SETUP["ZlibFilter assignment<br/>deflate decompression"]
    end
    
    GOG_CHECK --> FUNC_PARSER
    FORCE_FLAG --> FUNC_PARSER
    FUNC_PARSER --> START_INFO
    FUNC_PARSER --> PART_INFO
    START_INFO --> MULTI_PART
    PART_INFO --> FILTER_SETUP
    FUNC_PARSER --> CONSTRAINT_PARSER
    CONSTRAINT_PARSER --> CONSTRAINT_EXPR
    MULTI_PART --> CHECKSUM_RESTORE
```

The `parse_galaxy_files()` function orchestrates the entire GOG Galaxy processing pipeline, automatically detecting GOG installers through publisher information or accepting forced processing via command-line options.

**Sources:** [src/cli/goggalaxy.cpp:251-522]()

### Script Function Call Parsing

The system extracts metadata from embedded Pascal-like function calls within setup scripts:

```mermaid
graph LR
    subgraph "Function Call Types"
        BEFORE["before_install()<br/>before_install_dependency()"]
        AFTER["after_install()<br/>after_install_dependency()"]
        CHECK["check_if_install()<br/>check_if_install_dependency()"]
    end
    
    subgraph "Extracted Data"
        FILE_META["File Metadata<br/>checksum, filename, part_count"]
        PART_META["Part Metadata<br/>compressed_size, uncompressed_size"]
        CONSTRAINTS["Constraints<br/>languages, architectures, OS"]
    end
    
    subgraph "Parser Components"
        TOKEN_EXTRACT["Token Extraction<br/>whitespace/separator handling"]
        STRING_PARSE["String Parsing<br/>single quote escaping"]
        ARG_VECTOR["Argument Vector<br/>std::vector<std::string>"]
    end
    
    BEFORE --> FILE_META
    AFTER --> PART_META
    CHECK --> CONSTRAINTS
    FILE_META --> TOKEN_EXTRACT
    PART_META --> STRING_PARSE
    CONSTRAINTS --> ARG_VECTOR
```

The `parse_function_call()` function implements a custom parser for Pascal-style function calls, handling string literals with quote escaping and comma-separated argument lists.

**Sources:** [src/cli/goggalaxy.cpp:45-140]()

## Integration with Core Systems

Both advanced features integrate seamlessly with the core extraction pipeline:

### Expression System Integration

- **Setup Processing**: Expression evaluation occurs during file entry processing to determine which files should be extracted based on user-selected languages, components, and architectures
- **Conditional Logic**: The `expression_match()` function is called with user selections to evaluate setup conditions like `components` and `languages` fields
- **Error Handling**: Parse failures log warnings but don't halt extraction, ensuring robustness

### GOG Galaxy Integration

- **File Entry Modification**: The system modifies `setup::file_entry` objects in-place, updating destinations, checksums, and constraint expressions
- **Stream Processing**: Sets up `ZlibFilter` for automatic decompression during extraction via the stream processing pipeline
- **Data Location Management**: Uses the `additional_locations` vector to link multi-part files to their constituent data entries

**Sources:** [src/cli/goggalaxy.cpp:269-502](), [src/setup/expression.cpp:162-169]()

## Error Handling and Validation

Both systems implement comprehensive error handling:

| Error Type | Expression System | GOG Galaxy System |
|------------|------------------|-------------------|
| Parse Errors | Log warning, return `true` | Log warning, continue processing |
| Invalid Data | Runtime exception with context | Log warning, set safe defaults |
| Missing Parts | N/A | Track `remaining_parts` counter |
| Constraint Conflicts | N/A | Log warning, prefer original constraints |

The systems prioritize extraction success over perfect parsing, ensuring that minor format variations don't prevent file extraction.

**Sources:** [src/setup/expression.cpp:165-168](), [src/cli/goggalaxy.cpp:278-401]()

---

# Page: GOG Galaxy Support and Expression Parsing

# GOG Galaxy Support and Expression Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/goggalaxy.cpp](src/cli/goggalaxy.cpp)
- [src/cli/goggalaxy.hpp](src/cli/goggalaxy.hpp)
- [src/setup/expression.cpp](src/setup/expression.cpp)
- [src/setup/expression.hpp](src/setup/expression.hpp)

</details>



This document covers two specialized parsing systems in innoextract: the boolean expression parser for conditional logic in Inno Setup installers, and the GOG Galaxy file format support for handling multi-part compressed files distributed by GOG.com. These systems enable innoextract to handle complex conditional installation logic and GOG's custom file distribution format.

For information about the core setup file parsing and data structures, see [Setup Data Structures](#4.3). For stream processing and decompression details, see [Stream Processing Pipeline](#5).

## Expression Parsing System

The expression parsing system provides boolean expression evaluation capabilities for Inno Setup conditional logic. This system is implemented in the `setup` namespace and handles expressions containing identifiers, logical operators, and parentheses.

### Parser Architecture

The expression parser is built around an `evaluator` class that implements a recursive descent parser for boolean expressions. The parser tokenizes input expressions and evaluates them against a test variable.

```mermaid
graph TB
    subgraph "Expression Parser Components"
        EVALUATOR["evaluator class"]
        TOKENIZER["next() tokenizer"]
        EXPR_MATCH["expression_match()"]
        IS_SIMPLE["is_simple_expression()"]
    end
    
    subgraph "Token Types"
        END["end"]
        OP_OR["op_or"]
        OP_AND["op_and"]
        OP_NOT["op_not"]
        PAREN_L["paren_left"]
        PAREN_R["paren_right"]
        IDENTIFIER["identifier"]
    end
    
    subgraph "Evaluation Methods"
        EVAL_EXPR["eval_expression()"]
        EVAL_TERM["eval_term()"]
        EVAL_FACTOR["eval_factor()"]
        EVAL_ID["eval_identifier()"]
    end
    
    EXPR_MATCH --> EVALUATOR
    EVALUATOR --> TOKENIZER
    TOKENIZER --> END
    TOKENIZER --> OP_OR
    TOKENIZER --> OP_AND
    TOKENIZER --> OP_NOT
    TOKENIZER --> PAREN_L
    TOKENIZER --> PAREN_R
    TOKENIZER --> IDENTIFIER
    
    EVALUATOR --> EVAL_EXPR
    EVAL_EXPR --> EVAL_TERM
    EVAL_TERM --> EVAL_FACTOR
    EVAL_FACTOR --> EVAL_ID
```

Sources: [src/setup/expression.cpp:42-158](), [src/setup/expression.hpp:33-38]()

### Token Processing and Grammar

The parser recognizes several token types and supports a hierarchical grammar structure. The tokenizer identifies operators, parentheses, and identifiers while handling whitespace appropriately.

| Token Type | Description | Example |
|------------|-------------|---------|
| `identifier` | Variable names, can contain letters, numbers, underscore, hyphen, backslash | `lang_english`, `arch_64` |
| `op_and` | Logical AND operator | `and` |
| `op_or` | Logical OR operator | `or` |
| `op_not` | Logical NOT operator | `not` |
| `paren_left` | Opening parenthesis | `(` |
| `paren_right` | Closing parenthesis | `)` |

The grammar follows this structure:
- **Expression**: `term (or term)*`
- **Term**: `factor (and factor)*`
- **Factor**: `identifier | not factor | (expression)`

```mermaid
graph LR
    subgraph "Expression Evaluation Flow"
        INPUT["Input String"]
        TOKENIZE["next() tokenization"]
        EVAL_EXPR["eval_expression()"]
        EVAL_TERM["eval_term()"]
        EVAL_FACTOR["eval_factor()"]
        EVAL_ID["eval_identifier()"]
        RESULT["Boolean Result"]
    end
    
    INPUT --> TOKENIZE
    TOKENIZE --> EVAL_EXPR
    EVAL_EXPR --> EVAL_TERM
    EVAL_TERM --> EVAL_FACTOR
    EVAL_FACTOR --> EVAL_ID
    EVAL_FACTOR --> EVAL_EXPR
    EVAL_ID --> RESULT
    EVAL_EXPR --> RESULT
```

Sources: [src/setup/expression.cpp:34-40](), [src/setup/expression.cpp:62-100](), [src/setup/expression.cpp:136-151]()

### Expression Evaluation Logic

The `expression_match()` function evaluates expressions using lazy evaluation for performance optimization. When a test variable matches an identifier, the expression evaluation can short-circuit in many cases.

The evaluation process uses three levels of precedence:
1. **Factor level**: Handles identifiers, `not` operators, and parenthesized expressions
2. **Term level**: Handles `and` operations with left-to-right evaluation
3. **Expression level**: Handles `or` operations with lazy evaluation

Sources: [src/setup/expression.cpp:102-157](), [src/setup/expression.cpp:162-169]()

## GOG Galaxy File Processing

The GOG Galaxy support system handles multi-part compressed files used by GOG.com installers. These files are split into multiple parts, individually compressed, and reassembled using script-based logic that innoextract parses and executes.

### Multi-part File Reconstruction Pipeline

GOG Galaxy files use a specific format where large files are split into parts, compressed individually using zlib, and then reassembled during installation. The system parses function calls embedded in Inno Setup scripts to understand the file structure.

```mermaid
graph TB
    subgraph "GOG Galaxy Processing Pipeline"
        DETECT["GOG Detection"]
        PARSE_START["Parse before_install()"]
        PARSE_PARTS["Parse after_install()"]
        RECONSTRUCT["File Reconstruction"]
        CONSTRAINTS["Parse Constraints"]
    end
    
    subgraph "Function Call Types"
        BEFORE_INSTALL["before_install()"]
        AFTER_INSTALL["after_install()"]
        CHECK_INSTALL["check_if_install()"]
        BEFORE_DEP["before_install_dependency()"]
        AFTER_DEP["after_install_dependency()"]
        CHECK_DEP["check_if_install_dependency()"]
    end
    
    subgraph "Data Extraction"
        CHECKSUM["File Checksum"]
        FILENAME["Original Filename"]
        PART_COUNT["Part Count"]
        PART_SIZE["Part Sizes"]
        LANG_CONSTRAINTS["Language Constraints"]
        ARCH_CONSTRAINTS["Architecture Constraints"]
    end
    
    DETECT --> PARSE_START
    PARSE_START --> BEFORE_INSTALL
    PARSE_START --> BEFORE_DEP
    PARSE_START --> CHECKSUM
    PARSE_START --> FILENAME
    PARSE_START --> PART_COUNT
    
    PARSE_PARTS --> AFTER_INSTALL
    PARSE_PARTS --> AFTER_DEP
    PARSE_PARTS --> PART_SIZE
    
    CONSTRAINTS --> CHECK_INSTALL
    CONSTRAINTS --> CHECK_DEP
    CONSTRAINTS --> LANG_CONSTRAINTS
    CONSTRAINTS --> ARCH_CONSTRAINTS
    
    PARSE_PARTS --> RECONSTRUCT
```

Sources: [src/cli/goggalaxy.cpp:251-522](), [src/cli/goggalaxy.hpp:33-47]()

### Function Call Parsing

The `parse_function_call()` function extracts arguments from embedded Pascal-style function calls in Inno Setup scripts. It handles string literals with escape sequences and comma-separated argument lists.

The parser recognizes these function types:

| Function Name | Purpose | Arguments |
|---------------|---------|-----------|
| `before_install()` | Multi-part file header | checksum, filename, part_count |
| `after_install()` | Part information | part_checksum, compressed_size, uncompressed_size |
| `check_if_install()` | Installation constraints | languages, architectures, os_versions |
| `before_install_dependency()` | Dependency file header | checksum, filename, part_count |
| `after_install_dependency()` | Dependency part info | part_checksum, compressed_size, uncompressed_size |
| `check_if_install_dependency()` | Dependency constraints | component_id, additional_params |

```mermaid
graph TD
    subgraph "Function Call Parser Flow"
        INPUT_CODE["Script Code"]
        FIND_NAME["Find Function Name"]
        FIND_PAREN["Find Opening Parenthesis"]
        PARSE_ARGS["Parse Arguments"]
        HANDLE_STRINGS["Handle String Literals"]
        PARSE_TOKENS["Parse Non-string Tokens"]
        VALIDATE["Validate Closing Parenthesis"]
        RESULT_ARGS["Argument Vector"]
    end
    
    INPUT_CODE --> FIND_NAME
    FIND_NAME --> FIND_PAREN
    FIND_PAREN --> PARSE_ARGS
    PARSE_ARGS --> HANDLE_STRINGS
    PARSE_ARGS --> PARSE_TOKENS
    HANDLE_STRINGS --> VALIDATE
    PARSE_TOKENS --> VALIDATE
    VALIDATE --> RESULT_ARGS
```

Sources: [src/cli/goggalaxy.cpp:45-140](), [src/cli/goggalaxy.cpp:272-276]()

### Constraint Processing and Language Detection

The constraint processing system parses language, architecture, and OS version constraints from GOG Galaxy scripts. It converts these constraints into standard Inno Setup expression format for compatibility with the rest of the system.

The `parse_constraints()` function handles constraint strings with hash-separated values and negation operators:

```mermaid
graph LR
    subgraph "Constraint Processing"
        CONSTRAINT_STR["Constraint String"]
        PARSE_CONSTRAINTS["parse_constraints()"]
        CONSTRAINT_VEC["constraint vector"]
        CREATE_EXPR["create_constraint_expression()"]
        INNO_EXPR["Inno Setup Expression"]
    end
    
    subgraph "Constraint Types"
        LANG["Language Constraints"]
        ARCH["Architecture Constraints"]
        OS["OS Version Constraints"]
    end
    
    subgraph "Architecture Flags"
        BITS32["Bits32 flag"]
        BITS64["Bits64 flag"]
    end
    
    CONSTRAINT_STR --> PARSE_CONSTRAINTS
    PARSE_CONSTRAINTS --> CONSTRAINT_VEC
    CONSTRAINT_VEC --> CREATE_EXPR
    CREATE_EXPR --> INNO_EXPR
    
    PARSE_CONSTRAINTS --> LANG
    PARSE_CONSTRAINTS --> ARCH
    PARSE_CONSTRAINTS --> OS
    
    ARCH --> BITS32
    ARCH --> BITS64
```

Sources: [src/cli/goggalaxy.cpp:178-247](), [src/cli/goggalaxy.cpp:386-502]()

### Integration with Setup Data Structures

The GOG Galaxy parser integrates with the main setup data structures by modifying `setup::file_entry` objects to reflect the reconstructed multi-part files. It updates file destinations, checksums, sizes, and constraint expressions.

Key integration points:
- **File reconstruction**: Combines multiple `data_entry` objects into single logical files
- **Checksum validation**: Converts MD5 checksums from hex strings to binary format
- **Filter application**: Applies `ZlibFilter` to compressed parts for decompression
- **Constraint conversion**: Converts GOG constraints to Inno Setup expression format
- **Language detection**: Populates the `setup::info::languages` vector with detected languages

Sources: [src/cli/goggalaxy.cpp:154-176](), [src/cli/goggalaxy.cpp:331-368](), [src/cli/goggalaxy.cpp:504-521]()