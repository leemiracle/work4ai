<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/readpe · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [doc/manual/en_us/advanced-features.docbook](doc/manual/en_us/advanced-features.docbook)
- [doc/manual/en_us/basic-usage.docbook](doc/manual/en_us/basic-usage.docbook)
- [doc/manual/en_us/faq.docbook](doc/manual/en_us/faq.docbook)
- [doc/manual/en_us/install.docbook](doc/manual/en_us/install.docbook)
- [doc/manual/en_us/pev.docbook](doc/manual/en_us/pev.docbook)
- [doc/manual/en_us/tools.docbook](doc/manual/en_us/tools.docbook)
- [doc/pev-icon.png](doc/pev-icon.png)
- [include/common.h](include/common.h)
- [lib/libpe/Makefile](lib/libpe/Makefile)
- [pev.spec](pev.spec)

</details>



This document provides an overview of the readpe PE analysis toolkit, summarizing its purpose, capabilities, and overall architecture. For detailed information about individual analysis tools, see [Core PE Analysis Tools](#2). For build system specifics, see [Build System](#4). For extensibility features, see [Plugin System](#5).

## Purpose and Scope

The readpe toolkit is a comprehensive, multiplatform command-line suite for analyzing PE (Portable Executable) binary files. Originally known as `pev`, the toolkit provides forensic analysts, malware researchers, and security professionals with a complete set of tools to examine PE file structures, extract metadata, detect suspicious characteristics, and perform detailed binary analysis.

**Core Capabilities:**
- PE header and section parsing
- Cryptographic hash calculation (MD5, SHA1, SHA256, ssdeep, imphash)
- Security feature detection (ASLR, DEP, SEH, stack cookies)
- String extraction and analysis
- Resource section examination
- Import/export function analysis
- Disassembly capabilities
- Packer detection
- Anomaly scanning

Sources: [README.md:1-88](), [include/common.h:62-67](), [doc/manual/en_us/pev.docbook:4-7]()

## System Architecture

The readpe toolkit follows a modular architecture centered around the `libpe` core library, with specialized command-line tools and an extensible plugin system for output formatting.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Command-Line Tools"
        readpe["readpe<br/>PE Header Parser"]
        pehash["pehash<br/>Hash Calculator"]
        pescan["pescan<br/>Security Scanner"]
        pesec["pesec<br/>Security Features"]
        pedis["pedis<br/>Disassembler"]
        pestr["pestr<br/>String Extractor"]
        peres["peres<br/>Resource Analyzer"]
        pepack["pepack<br/>Packer Detector"]
        peldd["peldd<br/>Library Dependencies"]
        rva2ofs["rva2ofs<br/>Address Converter"]
        ofs2rva["ofs2rva<br/>Address Converter"]
    end
    
    subgraph "Core Infrastructure"
        libpe["libpe<br/>PE Parsing Engine"]
        output["Output System"]
        plugins["Plugin System"]
        config["Configuration System"]
    end
    
    subgraph "External Dependencies"
        openssl["OpenSSL<br/>Cryptography"]
        udis86["libudis86<br/>Disassembler"]
    end
    
    %% Tool dependencies
    readpe --> libpe
    pehash --> libpe
    pescan --> libpe
    pesec --> libpe
    pedis --> libpe
    pestr --> libpe
    peres --> libpe
    pepack --> libpe
    peldd --> libpe
    rva2ofs --> libpe
    ofs2rva --> libpe
    
    %% Infrastructure
    readpe --> output
    pehash --> output
    pescan --> output
    pesec --> output
    pedis --> output
    pestr --> output
    peres --> output
    pepack --> output
    
    output --> plugins
    readpe --> config
    
    %% External dependencies
    libpe --> openssl
    pesec --> openssl
    pehash --> openssl
    pedis --> udis86
```

Sources: [Makefile:1-28](), [include/common.h:47-50](), [lib/libpe/Makefile:57-58]()

### Build System and Project Layout

```mermaid
graph TD
    subgraph "Project Root"
        makefile["Makefile<br/>VERSION=0.84"]
        readme["README.md"]
        config["pev.conf"]
    end
    
    subgraph "lib/libpe"
        libpe_make["lib/libpe/Makefile<br/>LIBNAME=libpe"]
        libpe_src["libpe Source Files"]
        libpe_build["libpe Build Output<br/>libpe.so/.dylib/.dll"]
    end
    
    subgraph "src/"
        src_make["src/Makefile"]
        tools_src["Tool Source Files"]
        tools_build["Tool Executables"]
    end
    
    subgraph "src/plugins"
        plugin_make["src/plugins/Makefile"]
        plugin_src["Plugin Source Files"]
        plugin_build["Plugin Libraries<br/>.so/.dll files"]
    end
    
    makefile --> libpe_make
    makefile --> src_make
    src_make --> plugin_make
    
    libpe_make --> libpe_src
    libpe_src --> libpe_build
    
    src_make --> tools_src
    tools_src --> tools_build
    tools_build --> libpe_build
    
    plugin_make --> plugin_src
    plugin_src --> plugin_build
```

Sources: [Makefile:1-11](), [lib/libpe/Makefile:65-67](), [Makefile:13-28]()

## Core Library Foundation

The `libpe` library serves as the foundation for all analysis tools, providing consistent PE file parsing, structure validation, and data extraction capabilities. All command-line tools depend on this shared library for core functionality.

**Key Initialize/Finalize Pattern:**
The toolkit uses a standardized initialization pattern defined in `common.h`:

- `PEV_INITIALIZE(config)` - Loads configuration, initializes plugins, sets up output system
- `PEV_FINALIZE(config)` - Cleanup and resource deallocation

This pattern ensures consistent behavior across all tools and proper resource management.

Sources: [include/common.h:72-87](), [lib/libpe/Makefile:66-67]()

## Analysis Workflow

PE file analysis follows a structured pipeline where raw binary data flows through the `libpe` parser into specialized analysis engines, with results formatted through the plugin system.

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "Input Stage"
        pe_file["PE Binary File<br/>.exe/.dll/.sys"]
    end
    
    subgraph "Core Processing"
        libpe_parse["libpe Parser<br/>pe_ctx_t structure"]
        validation["PE Validation<br/>Headers & Sections"]
        extraction["Data Extraction<br/>Headers, Sections, Directories"]
    end
    
    subgraph "Analysis Engines"
        header_analysis["readpe<br/>Header Analysis"]
        hash_calc["pehash<br/>Hash Calculation"]
        security_scan["pescan<br/>Anomaly Detection"]
        string_extract["pestr<br/>String Extraction"]
        resource_parse["peres<br/>Resource Parsing"]
        disasm["pedis<br/>Disassembly"]
    end
    
    subgraph "Output Processing"
        output_mgr["Output Manager"]
        format_plugins["Format Plugins<br/>text/csv/xml/html/json"]
        final_output["Formatted Output"]
    end
    
    pe_file --> libpe_parse
    libpe_parse --> validation
    validation --> extraction
    
    extraction --> header_analysis
    extraction --> hash_calc
    extraction --> security_scan
    extraction --> string_extract
    extraction --> resource_parse
    extraction --> disasm
    
    header_analysis --> output_mgr
    hash_calc --> output_mgr
    security_scan --> output_mgr
    string_extract --> output_mgr
    resource_parse --> output_mgr
    disasm --> output_mgr
    
    output_mgr --> format_plugins
    format_plugins --> final_output
```

Sources: [include/common.h:47-50](), [doc/manual/en_us/basic-usage.docbook:7-10]()

## Version and Platform Support

| Attribute | Details |
|-----------|---------|
| Current Version | 0.84 |
| Supported Platforms | Linux, macOS, Windows (via Cygwin) |
| Build System | GNU Make with platform detection |
| License | GPL v2+ (tools), LGPL v3 (libpe) |
| Repository | `https://github.com/mentebinaria/readpe` |

The toolkit maintains backward compatibility and provides cross-platform binary analysis capabilities through standardized APIs and platform-specific build configurations.

Sources: [include/common.h:62-63](), [README.md:81-87](), [lib/libpe/Makefile:3-4]()

## Dependencies and External Libraries

**Required Dependencies:**
- OpenSSL (cryptographic functions for `pehash` and `pesec`)
- libudis86 (disassembly engine for `pedis`)
- Standard C library and POSIX APIs

**Build Tools:**
- GCC or compatible C compiler
- GNU Make
- Platform-specific development packages (libssl-dev, openssl-devel)

The modular design allows selective compilation of tools based on available dependencies, with graceful degradation when optional components are unavailable.

Sources: [lib/libpe/Makefile:57-58](), [README.md:15-18](), [README.md:32-35]()

---

