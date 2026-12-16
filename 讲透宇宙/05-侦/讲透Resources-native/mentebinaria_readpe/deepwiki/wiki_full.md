# Page: Overview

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

# Page: Core PE Analysis Tools

# Core PE Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/manpages/ofs2rva.1](doc/manpages/ofs2rva.1)
- [doc/manpages/pedis.1](doc/manpages/pedis.1)
- [doc/manpages/pehash.1](doc/manpages/pehash.1)
- [doc/manpages/peldd.1](doc/manpages/peldd.1)
- [doc/manpages/pepack.1](doc/manpages/pepack.1)
- [doc/manpages/peres.1](doc/manpages/peres.1)
- [doc/manpages/pescan.1](doc/manpages/pescan.1)
- [doc/manpages/pesec.1](doc/manpages/pesec.1)
- [doc/manpages/pestr.1](doc/manpages/pestr.1)
- [doc/manpages/readpe.1](doc/manpages/readpe.1)
- [doc/manpages/rva2ofs.1](doc/manpages/rva2ofs.1)
- [src/pedis.c](src/pedis.c)
- [src/pehash.c](src/pehash.c)
- [src/pepack.c](src/pepack.c)
- [src/peres.c](src/peres.c)
- [src/pescan.c](src/pescan.c)
- [src/pesec.c](src/pesec.c)
- [src/pestr.c](src/pestr.c)
- [src/readpe.c](src/readpe.c)

</details>



This document covers the main command-line utilities that form the core analysis capabilities of the readpe PE analysis toolkit. These tools provide specialized analysis functions for different aspects of PE file examination, from basic header parsing to advanced security analysis. For information about the underlying libpe parsing library, see [libpe Library](#3). For details about address conversion utilities, see [Address Conversion Utilities](#2.2).

## Tool Architecture Overview

The core analysis tools follow a unified architectural pattern built around the libpe parsing engine and a common output system. Each tool specializes in a specific aspect of PE analysis while sharing common infrastructure.

```mermaid
graph TB
    subgraph "Analysis Tools Layer"
        readpe["readpe<br/>PE Header Parser"]
        pehash["pehash<br/>Hash Calculator"]
        pescan["pescan<br/>Security Scanner"]
        pesec["pesec<br/>Security Features"]
        pedis["pedis<br/>Disassembler"]
        pestr["pestr<br/>String Extractor"]
        peres["peres<br/>Resource Analyzer"]
        pepack["pepack<br/>Packer Detector"]
    end
    
    subgraph "Common Infrastructure"
        pe_ctx_t["pe_ctx_t<br/>PE Context"]
        options_t["options_t<br/>Tool Options"]
        parse_options["parse_options()<br/>Command Line Parser"]
        output_system["Output System<br/>output_open_document()"]
    end
    
    subgraph "Core Library"
        libpe_api["libpe API<br/>pe_load_file()<br/>pe_parse()<br/>pe_unload()"]
    end
    
    subgraph "External Dependencies"
        openssl["OpenSSL<br/>Cryptography"]
        udis86["libudis86<br/>Disassembly"]
    end
    
    readpe --> pe_ctx_t
    pehash --> pe_ctx_t
    pescan --> pe_ctx_t
    pesec --> pe_ctx_t
    pedis --> pe_ctx_t
    pestr --> pe_ctx_t
    peres --> pe_ctx_t
    pepack --> pe_ctx_t
    
    readpe --> options_t
    pehash --> options_t
    pescan --> options_t
    pesec --> options_t
    pedis --> options_t
    pestr --> options_t
    peres --> options_t
    pepack --> options_t
    
    pe_ctx_t --> libpe_api
    output_system --> libpe_api
    
    pehash --> openssl
    pesec --> openssl
    pedis --> udis86
    
    readpe --> output_system
    pehash --> output_system
    pescan --> output_system
    pesec --> output_system
    pedis --> output_system
    peres --> output_system
    pepack --> output_system
```

**Sources:** [src/readpe.c:42-55](), [src/pehash.c:44-57](), [src/pescan.c:45-47](), [src/pesec.c:53-56](), [src/pedis.c:50-60](), [src/pestr.c:47-51](), [src/peres.c:49-58](), [src/pepack.c:43-45]()

## Common Tool Patterns

All core analysis tools follow standardized patterns for initialization, PE file processing, and output generation:

### Tool Initialization Pattern

```mermaid
graph LR
    A["main()"] --> B["parse_options()"]
    B --> C["pe_load_file()"]
    C --> D["pe_parse()"]
    D --> E["pe_is_pe()"]
    E --> F["output_open_document()"]
    F --> G["Tool-specific Analysis"]
    G --> H["output_close_document()"]
    H --> I["pe_unload()"]
```

Each tool implements this pattern with consistent function signatures:

| Function | Purpose | Common Parameters |
|----------|---------|-------------------|
| `parse_options()` | Command-line argument parsing | `int argc, char *argv[]` returns `options_t*` |
| `pe_load_file()` | Load PE file into memory | `pe_ctx_t *ctx, const char *path` |
| `pe_parse()` | Parse PE structures | `pe_ctx_t *ctx` |
| `pe_is_pe()` | Validate PE format | `pe_ctx_t *ctx` returns `bool` |
| `output_open_document()` | Initialize output system | No parameters |
| `output_close_document()` | Finalize output | No parameters |

**Sources:** [src/readpe.c:98-174](), [src/pehash.c:98-173](), [src/pescan.c:73-117](), [src/pesec.c:120-171]()

### Options Structure Pattern

Each tool defines an `options_t` structure to manage command-line parameters:

```mermaid
graph TB
    subgraph "readpe options_t"
        A1["bool all<br/>bool dos<br/>bool coff<br/>bool opt<br/>bool dirs<br/>bool imports<br/>bool exports"]
    end
    
    subgraph "pehash options_t"
        A2["bool all<br/>bool content<br/>headers struct<br/>sections struct"]
    end
    
    subgraph "pescan options_t"
        A3["bool verbose"]
    end
    
    subgraph "pesec options_t"
        A4["cert_format_e certoutform<br/>BIO *certout"]
    end
```

**Sources:** [src/readpe.c:44-54](), [src/pehash.c:44-57](), [src/pescan.c:45-47](), [src/pesec.c:53-56]()

## Primary Analysis Tools

### readpe - PE Header Parser

The `readpe` tool serves as the primary PE file inspector, providing comprehensive access to all PE headers and structures.

**Core Functions:**
- `print_sections()` - Displays section header information with characteristics flags
- `print_directories()` - Shows data directory entries and their sizes  
- `print_optional_header()` - Handles PE32/PE32+/ROM optional headers
- `print_coff_header()` - Displays COFF file header details

**Key Features:**
- Supports selective header display (`--header dos|coff|optional`)
- Full section analysis with characteristic flag interpretation
- Import/export function enumeration
- Data directory mapping

**Sources:** [src/readpe.c:176-310](), [src/readpe.c:312-367](), [src/readpe.c:369-813](), [src/readpe.c:815-932]()

### pehash - Cryptographic Hash Calculator

The `pehash` tool computes various cryptographic hashes of PE file components using OpenSSL and specialized PE algorithms.

**Hash Algorithms Supported:**
- MD5, SHA1, SHA256 via `print_basic_hash()`
- ssdeep fuzzy hashing
- Import hash (imphash) via `pe_imphash()` with `LIBPE_IMPHASH_FLAVOR_PEFILE`

**Analysis Targets:**
- Complete file content
- Individual PE headers (`IMAGE_DOS_HEADER`, `IMAGE_COFF_HEADER`, `IMAGE_OPTIONAL_HEADER`)
- Section data by name or index
- All sections simultaneously

**Sources:** [src/pehash.c:175-190](), [src/pehash.c:246-267](), [src/pehash.c:278-334]()

### pescan - Security Scanner

The `pescan` tool performs static analysis to identify suspicious characteristics that may indicate malware or packing.

**Detection Capabilities:**
- File entropy calculation via `pe_calculate_entropy_file()`
- Abnormal DOS stub detection through `normal_dos_stub()`
- Fake entrypoint analysis via `pe_check_fake_entrypoint()`
- TLS callback enumeration with `pe_get_tls_callbacks()`
- Section anomaly detection in `print_strange_sections()`
- Anti-disassembly technique detection via `pe_fpu_trick()`

**Suspicious Indicators:**
- High entropy (>7.0) suggesting compression/encryption
- Non-standard DOS stub patterns
- Entrypoint in non-executable sections
- Writable and executable sections
- Unusual section names or characteristics

**Sources:** [src/pescan.c:119-150](), [src/pescan.c:152-166](), [src/pescan.c:188-279](), [src/pescan.c:310-358]()

### pesec - Security Features Analyzer

The `pesec` tool examines modern Windows security mitigations and digital signatures.

**Security Feature Detection:**
- ASLR (Address Space Layout Randomization) - DLL characteristic `0x40`
- DEP/NX (Data Execution Prevention) - DLL characteristic `0x100`  
- SEH (Structured Exception Handling) - DLL characteristic `0x400`
- CFG (Control Flow Guard) - DLL characteristic `0x4000`
- Stack cookies via `stack_cookies()` pattern matching

**Certificate Analysis:**
- PKCS#7 signature parsing through `parse_pkcs7_data()`
- Certificate chain validation
- Signature verification using OpenSSL
- Support for multiple certificate output formats (text/PEM)

**Sources:** [src/pesec.c:178-204](), [src/pesec.c:231-330](), [src/pesec.c:332-433](), [src/pesec.c:490-511]()

### pedis - PE Disassembler

The `pedis` tool provides disassembly capabilities using the libudis86 engine with PE-aware address translation.

**Disassembly Modes:**
- Intel and AT&T syntax via `ud_set_syntax()`
- 16/32/64-bit architecture support
- Entry point function disassembly
- Section-based disassembly
- Offset/RVA-based disassembly

**Address Handling:**
- RVA to file offset conversion via `pe_rva2ofs()`
- ImageBase-relative addressing for calls/jumps
- Automatic architecture detection from PE headers

**Control Flow Analysis:**
- Function boundary detection via `is_ret_instruction()`
- Call/jump target address calculation
- Instruction limit controls

**Sources:** [src/pedis.c:236-250](), [src/pedis.c:252-317](), [src/pedis.c:377-415]()

### pestr - String Extractor

The `pestr` tool extracts ASCII and Unicode strings from PE files with section context.

**String Detection:**
- ASCII string extraction using `isprint()`
- Unicode (UTF-16LE) string extraction using `iswprint()`
- Configurable minimum length filtering
- Dual-buffer approach for odd/even Unicode alignment

**Context Information:**
- File offset reporting via `--offset`
- Section membership via `ofs2section()`
- Support for both 8-bit and 16-bit character encodings

**Sources:** [src/pestr.c:149-182](), [src/pestr.c:184-278](), [src/pestr.c:133-147]()

### peres - Resource Analyzer

The `peres` tool provides comprehensive analysis and extraction of PE resource sections.

**Resource Tree Navigation:**
- Recursive resource directory traversal via `peres_show_nodes()`
- Support for all resource node types: `LIBPE_RDT_RESOURCE_DIRECTORY`, `LIBPE_RDT_DIRECTORY_ENTRY`, `LIBPE_RDT_DATA_STRING`, `LIBPE_RDT_DATA_ENTRY`
- Resource type identification through `pe_resource_entry_info_lookup()`

**Extraction Capabilities:**
- Binary resource extraction with type-specific handling
- Icon format reconstruction via `peres_restore_resource_icon()`
- Named and indexed extraction modes
- Directory structure preservation

**Version Information:**
- `VS_FIXEDFILEINFO` structure parsing
- File and product version extraction

**Sources:** [src/peres.c:161-257](), [src/peres.c:364-433](), [src/peres.c:435-541](), [src/peres.c:551-591]()

### pepack - Packer Detector

The `pepack` tool identifies executable packers using signature databases and heuristic analysis.

**Detection Methods:**
- PEiD signature database matching via `match_peid_signature()`
- Generic packer detection through `generic_packer()`
- Entry point section analysis
- MEW packer-specific detection logic

**Signature Database:**
- External database file support (`userdb.txt`)
- PEiD-compatible signature format
- Wildcard pattern matching with `??` notation
- Named packer identification

**Sources:** [src/pepack.c:120-146](), [src/pepack.c:163-196](), [src/pepack.c:198-242]()

## Tool Integration Workflow

The analysis tools are designed to work together in PE file examination workflows:

```mermaid
graph TD
    A["PE File Input"] --> B["readpe<br/>Basic Structure Analysis"]
    B --> C{"Suspicious<br/>Indicators?"}
    C -->|Yes| D["pescan<br/>Detailed Security Scan"]
    C -->|No| E["Specialized Analysis"]
    D --> F["pepack<br/>Packer Detection"]
    F --> G["pesec<br/>Security Features"]
    E --> H["pehash<br/>Hash Generation"]
    E --> I["peres<br/>Resource Extraction"]
    E --> J["pestr<br/>String Analysis"]
    E --> K["pedis<br/>Disassembly"]
    G --> L["Analysis Complete"]
    H --> L
    I --> L
    J --> L
    K --> L
```

**Sources:** [src/readpe.c:1-35](), [src/pescan.c:1-35](), [src/pepack.c:1-35](), [src/pesec.c:1-35]()

---

# Page: Primary Analysis Tools

# Primary Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/manpages/ofs2rva.1](doc/manpages/ofs2rva.1)
- [doc/manpages/pedis.1](doc/manpages/pedis.1)
- [doc/manpages/pehash.1](doc/manpages/pehash.1)
- [doc/manpages/peldd.1](doc/manpages/peldd.1)
- [doc/manpages/pepack.1](doc/manpages/pepack.1)
- [doc/manpages/peres.1](doc/manpages/peres.1)
- [doc/manpages/pescan.1](doc/manpages/pescan.1)
- [doc/manpages/pesec.1](doc/manpages/pesec.1)
- [doc/manpages/pestr.1](doc/manpages/pestr.1)
- [doc/manpages/readpe.1](doc/manpages/readpe.1)
- [doc/manpages/rva2ofs.1](doc/manpages/rva2ofs.1)
- [src/pedis.c](src/pedis.c)
- [src/pehash.c](src/pehash.c)
- [src/pepack.c](src/pepack.c)
- [src/peres.c](src/peres.c)
- [src/pescan.c](src/pescan.c)
- [src/pesec.c](src/pesec.c)
- [src/pestr.c](src/pestr.c)
- [src/readpe.c](src/readpe.c)

</details>



The primary analysis tools constitute the core command-line utilities for PE file examination and analysis. These eight specialized tools provide comprehensive coverage of PE file structure analysis, security assessment, content extraction, and malware detection capabilities. Each tool operates independently while sharing common infrastructure through the libpe library and output plugin system.

For information about address conversion utilities like `rva2ofs` and `ofs2rva`, see [Address Conversion Utilities](#2.2). For details about the underlying PE parsing library, see [libpe Library](#3).

## Tool Overview and Capabilities

The primary analysis tools are designed around specific analysis domains, each providing focused functionality for different aspects of PE file examination:

| Tool | Primary Purpose | Key Capabilities | Output Types |
|------|-----------------|------------------|--------------|
| `readpe` | Header Analysis | DOS/COFF/Optional headers, sections, imports/exports | Structural information |
| `pehash` | Cryptographic Analysis | MD5, SHA1, SHA256, ssdeep, imphash | Hash values |
| `pescan` | Anomaly Detection | Entropy, suspicious sections, TLS callbacks | Security indicators |
| `pesec` | Security Assessment | ASLR, DEP, CFG, certificates | Protection status |
| `pedis` | Code Analysis | x86/x64 disassembly with Intel/AT&T syntax | Assembly code |
| `pestr` | String Extraction | ASCII/Unicode strings with location data | Text content |
| `peres` | Resource Analysis | Resource extraction and metadata | Resource data |
| `pepack` | Packer Detection | Signature-based and heuristic detection | Packer identification |

## Analysis Workflow Architecture

```mermaid
graph TB
    subgraph "PE File Input"
        PEFILE["PE File"]
    end
    
    subgraph "Core Analysis Tools"
        READPE["readpe<br/>pe_dos(), pe_coff()<br/>print_sections()"]
        PEHASH["pehash<br/>print_basic_hash()<br/>pe_imphash()"]
        PESCAN["pescan<br/>pe_calculate_entropy_file()<br/>normal_dos_stub()"]
        PESEC["pesec<br/>parse_certificates()<br/>stack_cookies()"]
        PEDIS["pedis<br/>disassemble_offset()<br/>ud_disassemble()"]
        PESTR["pestr<br/>printb()<br/>ofs2section()"]
        PERES["peres<br/>peres_show_nodes()<br/>peres_save_resource()"]
        PEPACK["pepack<br/>generic_packer()<br/>compare_signature()"]
    end
    
    subgraph "Analysis Domains"
        STRUCT["Structural Analysis"]
        CRYPTO["Cryptographic Analysis"]
        SECURITY["Security Analysis"]
        CODE["Code Analysis"]
        CONTENT["Content Analysis"]
        MALWARE["Malware Analysis"]
    end
    
    subgraph "Shared Infrastructure"
        LIBPE["libpe<br/>pe_ctx_t<br/>pe_load_file()"]
        OUTPUT["Output System<br/>output()<br/>output_set_format_by_name()"]
    end
    
    PEFILE --> READPE
    PEFILE --> PEHASH
    PEFILE --> PESCAN
    PEFILE --> PESEC
    PEFILE --> PEDIS
    PEFILE --> PESTR
    PEFILE --> PERES
    PEFILE --> PEPACK
    
    READPE --> STRUCT
    PEHASH --> CRYPTO
    PESCAN --> SECURITY
    PESEC --> SECURITY
    PEDIS --> CODE
    PESTR --> CONTENT
    PERES --> CONTENT
    PEPACK --> MALWARE
    
    READPE --> LIBPE
    PEHASH --> LIBPE
    PESCAN --> LIBPE
    PESEC --> LIBPE
    PEDIS --> LIBPE
    PESTR --> LIBPE
    PERES --> LIBPE
    PEPACK --> LIBPE
    
    READPE --> OUTPUT
    PEHASH --> OUTPUT
    PESCAN --> OUTPUT
    PESEC --> OUTPUT
    PEDIS --> OUTPUT
    PERES --> OUTPUT
    PEPACK --> OUTPUT
```

Sources: [src/readpe.c:1-1211](), [src/pehash.c:1-417](), [src/pescan.c:1-606](), [src/pesec.c:1-529]()

## Structural Analysis Tools

### readpe - PE Header Display

The `readpe` tool serves as the primary interface for examining PE file structure and metadata. It provides comprehensive access to all PE headers and can display imports, exports, and section information.

**Core Functions:**
- `print_coff_header()` - Displays COFF header with machine type and characteristics [src/readpe.c:815-909]()
- `print_optional_header()` - Shows Optional header including imagebase, entrypoint, and subsystem [src/readpe.c:369-813]()
- `print_sections()` - Lists section headers with characteristics and flags [src/readpe.c:176-310]()
- `print_directories()` - Displays data directory information [src/readpe.c:312-367]()

**Option Processing:**
The tool uses an `options_t` structure to manage display preferences, supporting selective header display through the `parse_headers()` function [src/readpe.c:77-87]().

### pehash - Cryptographic Hash Calculation

The `pehash` tool computes multiple hash types for PE files, headers, and sections, supporting forensic analysis and file identification.

**Hash Algorithms:**
- MD5, SHA1, SHA256 via `print_basic_hash()` [src/pehash.c:175-190]()
- ssdeep fuzzy hashing for similarity analysis
- Import hash (imphash) via `pe_imphash()` for behavioral grouping [src/pehash.c:257-262]()

**Targeting Options:**
The tool can hash specific PE components through the `options_t` structure, including individual headers [src/pehash.c:278-334]() and sections [src/pehash.c:342-400]().

Sources: [src/readpe.c:44-54](), [src/pehash.c:44-57](), [src/readpe.c:176-367](), [src/pehash.c:175-262]()

## Security Analysis Tools

### pescan - Anomaly Detection

The `pescan` tool identifies suspicious characteristics that may indicate malware or packing, using heuristic analysis techniques.

**Detection Capabilities:**
- File entropy calculation via `pe_calculate_entropy_file()` [src/pescan.c:492-500]()
- DOS stub analysis through `normal_dos_stub()` [src/pescan.c:120-150]()
- Fake entrypoint detection via `pe_check_fake_entrypoint()` [src/pescan.c:152-166]()
- TLS callback enumeration through `pe_get_tls_callbacks()` [src/pescan.c:188-279]()
- Section anomaly detection via `print_strange_sections()` [src/pescan.c:310-358]()

### pesec - Security Feature Assessment

The `pesec` tool evaluates modern security mitigations and certificate validation in PE files.

**Security Features:**
- ASLR, DEP/NX, SEH, and CFG flag analysis [src/pesec.c:490-504]()
- Stack cookie detection through `stack_cookies()` [src/pesec.c:178-204]()
- Certificate chain validation via `parse_certificates()` and `parse_pkcs7_data()` [src/pesec.c:332-433]()

**Certificate Processing:**
The tool supports multiple certificate output formats (text, PEM, DER) through the `cert_format_e` enumeration [src/pesec.c:47-51]().

Sources: [src/pescan.c:120-358](), [src/pesec.c:178-433](), [src/pescan.c:492-504]()

## Code and Content Analysis Tools

### pedis - Assembly Disassembler

The `pedis` tool provides x86/x64 disassembly capabilities using the libudis86 library, supporting multiple addressing modes and syntax formats.

**Disassembly Engine:**
- Core disassembly via `disassemble_offset()` [src/pedis.c:252-317]()
- Intel and AT&T syntax support through `ud_set_syntax()` [src/pedis.c:411]()
- RET instruction detection via `is_ret_instruction()` for function boundary identification [src/pedis.c:236-250]()

**Addressing Support:**
The tool handles both file offsets and RVAs, with automatic address translation and jump target calculation [src/pedis.c:275-296]().

### pestr - String Extraction

The `pestr` tool extracts ASCII and Unicode strings from PE files, providing location information for forensic analysis.

**String Detection:**
- ASCII string processing with `isprint()` validation [src/pestr.c:228-238]()
- Unicode string handling via `iswprint()` [src/pestr.c:240-264]()
- Section mapping through `ofs2section()` [src/pestr.c:133-147]()

### peres - Resource Analysis

The `peres` tool provides comprehensive resource section analysis and extraction capabilities.

**Resource Processing:**
- Node traversal via `peres_show_nodes()` [src/peres.c:259-268]()
- Resource extraction through `peres_save_resource()` [src/peres.c:435-528]()
- Version information display via `peres_show_version()` [src/peres.c:551-591]()
- Statistics generation through `peres_generate_stats()` [src/peres.c:601-629]()

Sources: [src/pedis.c:252-317](), [src/pestr.c:228-264](), [src/peres.c:259-591]()

## Malware Analysis Tools

### pepack - Packer Detection

The `pepack` tool identifies executable packers using both signature-based and heuristic detection methods.

**Detection Methods:**
- Signature matching via `compare_signature()` and `match_peid_signature()` [src/pepack.c:198-242]()
- Generic packer detection through `generic_packer()` heuristics [src/pepack.c:120-146]()
- PEiD signature database support with configurable database files [src/pepack.c:149-161]()

**Signature Processing:**
The tool processes hexadecimal signatures with wildcard support, comparing against entrypoint data for packer identification [src/pepack.c:163-196]().

## Tool Integration Patterns

```mermaid
graph LR
    subgraph "Common Initialization Pattern"
        INIT["PEV_INITIALIZE()"]
        LOAD["pe_load_file()"]
        PARSE["pe_parse()"]
        VALIDATE["pe_is_pe()"]
    end
    
    subgraph "Option Processing Pattern"
        OPTS["parse_options()"]
        GETOPT["getopt_long()"]
        FORMAT["output_set_format_by_name()"]
    end
    
    subgraph "Output Pattern"
        OPEN["output_open_document()"]
        OUTPUT["output() calls"]
        CLOSE["output_close_document()"]
    end
    
    subgraph "Cleanup Pattern"
        FREE["free_options()"]
        UNLOAD["pe_unload()"]
        FINALIZE["PEV_FINALIZE()"]
    end
    
    INIT --> LOAD
    LOAD --> PARSE
    PARSE --> VALIDATE
    
    OPTS --> GETOPT
    GETOPT --> FORMAT
    
    OPEN --> OUTPUT
    OUTPUT --> CLOSE
    
    CLOSE --> FREE
    FREE --> UNLOAD
    UNLOAD --> FINALIZE
```

All primary analysis tools follow consistent patterns for initialization, option processing, output generation, and cleanup. This standardization enables predictable behavior and simplified maintenance across the toolkit.

**Shared Structures:**
- `options_t` structures for tool-specific configuration
- `pe_ctx_t` for PE file context management
- Common error handling via `pe_error_print()` and `EXIT_ERROR()` macros

**Output Standardization:**
All tools support multiple output formats through the plugin system, using `output_set_format_by_name()` for format selection and structured output through `output_open_scope()`/`output_close_scope()` pairs.

Sources: [src/readpe.c:98-174](), [src/pehash.c:98-173](), [src/pescan.c:73-117](), [src/pepack.c:70-113]()

---

# Page: Address Conversion Utilities

# Address Conversion Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/manpages/ofs2rva.1](doc/manpages/ofs2rva.1)
- [doc/manpages/pedis.1](doc/manpages/pedis.1)
- [doc/manpages/pehash.1](doc/manpages/pehash.1)
- [doc/manpages/peldd.1](doc/manpages/peldd.1)
- [doc/manpages/pepack.1](doc/manpages/pepack.1)
- [doc/manpages/peres.1](doc/manpages/peres.1)
- [doc/manpages/pescan.1](doc/manpages/pescan.1)
- [doc/manpages/pesec.1](doc/manpages/pesec.1)
- [doc/manpages/pestr.1](doc/manpages/pestr.1)
- [doc/manpages/readpe.1](doc/manpages/readpe.1)
- [doc/manpages/rva2ofs.1](doc/manpages/rva2ofs.1)
- [src/ofs2rva.c](src/ofs2rva.c)
- [src/rva2ofs.c](src/rva2ofs.c)

</details>



The address conversion utilities provide essential functionality for converting between raw file offsets and Relative Virtual Addresses (RVAs) in PE files. These standalone command-line tools serve as building blocks for PE analysis workflows where precise memory address mapping is required.

For comprehensive PE file analysis capabilities, see [Primary Analysis Tools](#2.1). For the underlying PE parsing infrastructure, see [libpe Library](#3).

## Purpose and Scope

The address conversion utilities consist of two complementary tools that perform bidirectional address translation:

- `ofs2rva` - converts raw file offsets to Relative Virtual Addresses
- `rva2ofs` - converts Relative Virtual Addresses to raw file offsets

These utilities are essential for PE analysis tasks that require mapping between the file's on-disk layout and its in-memory representation. They enable analysts to navigate between debugger addresses, disassembler output, and hex editor positions.

## Core Functionality

### Conversion Workflow

```mermaid
graph LR
    subgraph "Address Conversion Process"
        A["PE File Input"] --> B["pe_load_file()"]
        B --> C["pe_parse()"]
        C --> D["pe_is_pe()"]
        D --> E{Valid PE?}
        E -->|No| F["EXIT_ERROR"]
        E -->|Yes| G["Address Conversion"]
        
        subgraph "Conversion Functions"
            G --> H["pe_ofs2rva()"]
            G --> I["pe_rva2ofs()"]
        end
        
        H --> J["Hexadecimal Output"]
        I --> J
        J --> K["pe_unload()"]
    end
    
    subgraph "Input Processing"
        L["Raw Offset"] --> M["strtoull()"]
        N["RVA Address"] --> O["strtoll()"]
        M --> H
        O --> I
    end
```

Sources: [src/ofs2rva.c:98-131](), [src/rva2ofs.c:96-125]()

### Implementation Architecture

Both utilities follow an identical architectural pattern with minimal differences in their core conversion logic:

```mermaid
graph TD
    subgraph "ofs2rva Implementation"
        A["main()"] --> B["parse_options()"]
        B --> C["pe_load_file()"]
        C --> D["strtoull() parsing"]
        D --> E["pe_parse()"]
        E --> F["pe_ofs2rva()"]
        F --> G["printf() output"]
    end
    
    subgraph "rva2ofs Implementation"
        H["main()"] --> I["parse_options()"]
        I --> J["pe_load_file()"]
        J --> K["strtoll() parsing"]
        K --> L["pe_parse()"]
        L --> M["pe_rva2ofs()"]
        M --> N["printf() output"]
    end
    
    subgraph "Shared Components"
        O["pe_ctx_t context"]
        P["Error handling"]
        Q["libpe functions"]
    end
    
    C --> O
    J --> O
    E --> P
    L --> P
    F --> Q
    M --> Q
```

Sources: [src/ofs2rva.c:87-131](), [src/rva2ofs.c:85-125]()

## Tool Specifications

### ofs2rva Utility

The `ofs2rva` tool converts raw file offsets to Relative Virtual Addresses using the PE file's section mapping information.

| Parameter | Type | Description |
|-----------|------|-------------|
| `offset` | `uint64_t` | Raw file offset (decimal or hex with 0x prefix) |
| `FILE` | `char*` | Path to PE file |
| Output | `uint64_t` | RVA in hexadecimal format |

**Key Implementation Details:**
- Uses `strtoull()` for offset parsing with automatic base detection [src/ofs2rva.c:110]()
- Includes overflow detection with `errno == ERANGE` [src/ofs2rva.c:111]()
- Calls `pe_ofs2rva(&ctx, ofs)` for conversion [src/ofs2rva.c:123]()
- Outputs result using `PRIx64` format specifier [src/ofs2rva.c:123]()

### rva2ofs Utility

The `rva2ofs` tool performs the inverse operation, converting RVAs to raw file offsets.

| Parameter | Type | Description |
|-----------|------|-------------|
| `rva` | `uint64_t` | Relative Virtual Address (decimal or hex with 0x prefix) |
| `FILE` | `char*` | Path to PE file |
| Output | `uint64_t` | File offset in hexadecimal format |

**Key Implementation Details:**
- Uses `strtoll()` for RVA parsing with automatic base detection [src/rva2ofs.c:104]()
- Validates non-zero RVA input [src/rva2ofs.c:106-107]()
- Calls `pe_rva2ofs(&ctx, rva)` for conversion [src/rva2ofs.c:118]()
- Outputs result using `PRIx64` format specifier [src/rva2ofs.c:118]()

Sources: [src/ofs2rva.c:98-131](), [src/rva2ofs.c:96-125]()

## Command-Line Interface

Both utilities implement identical option handling patterns:

### Common Options

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-V` | `--version` | Display version information |
| N/A | `--help` | Display usage information |

### Usage Patterns

```bash
# Convert file offset to RVA
ofs2rva 0x1b9b8 calc.exe

# Convert RVA to file offset  
rva2ofs 0x12db cards.dll

# Support for decimal input
ofs2rva 112568 sample.exe
rva2ofs 4827 sample.exe
```

The tools require exactly two arguments and will display usage information if called incorrectly [src/ofs2rva.c:91-94](), [src/rva2ofs.c:89-92]().

Sources: [src/ofs2rva.c:43-52](), [src/rva2ofs.c:41-50](), [doc/manpages/ofs2rva.1:27-30](), [doc/manpages/rva2ofs.1:28-30]()

## Integration with PE Analysis Workflow

### Relationship to Other Tools

```mermaid
graph TB
    subgraph "PE Analysis Ecosystem"
        A["pedis disassembler"] --> B["Address Conversion"]
        C["readpe header analysis"] --> B
        D["pestr string extraction"] --> B
        E["debugger/hex editor"] --> B
        
        B --> F["ofs2rva"]
        B --> G["rva2ofs"]
        
        F --> H["Memory Analysis"]
        G --> H
        F --> I["Code Analysis"]
        G --> I
        F --> J["Forensic Investigation"]
        G --> J
    end
    
    subgraph "Common Use Cases"
        K["Debugger RVA"] --> G
        G --> L["Hex Editor Offset"]
        M["File Offset"] --> F
        F --> N["Memory Address"]
    end
```

### Workflow Integration

The address conversion utilities serve as bridges between different analysis contexts:

1. **Static Analysis**: Converting between file offsets found in hex editors and RVAs used by disassemblers
2. **Dynamic Analysis**: Mapping debugger addresses back to file positions for patch analysis
3. **Forensic Analysis**: Correlating memory dumps with file artifacts

Common integration patterns include:
- Piping addresses from other pev tools to conversion utilities
- Batch processing multiple addresses through shell scripts
- Integration with disassemblers that require file offset input

Sources: [doc/manpages/pedis.1:42-48](), [doc/manpages/ofs2rva.1:35-36](), [doc/manpages/rva2ofs.1:35-36]()

## Error Handling and Validation

Both utilities implement comprehensive error checking:

### Input Validation
- **Address Parsing**: Invalid addresses trigger `EXIT_ERROR` with descriptive messages [src/ofs2rva.c:112](), [src/rva2ofs.c:107]()
- **File Loading**: PE file loading errors are reported via `pe_error_print()` [src/ofs2rva.c:102](), [src/rva2ofs.c:100]()
- **PE Validation**: Non-PE files are rejected with "not a valid PE file" [src/ofs2rva.c:121](), [src/rva2ofs.c:116]()

### Boundary Conditions
- **Overflow Detection**: `ofs2rva` checks for `ERANGE` during parsing [src/ofs2rva.c:111]()
- **Zero Values**: `rva2ofs` rejects zero RVA inputs as invalid [src/rva2ofs.c:106-107]()
- **Section Mapping**: Conversion functions handle addresses outside section boundaries

The error handling ensures robust operation across diverse PE file formats and edge cases encountered in real-world analysis scenarios.

Sources: [src/ofs2rva.c:100-122](), [src/rva2ofs.c:98-117]()

---

# Page: libpe Library

# libpe Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [doc/manual/en_us/pev.docbook](doc/manual/en_us/pev.docbook)
- [include/common.h](include/common.h)
- [lib/libpe/Makefile](lib/libpe/Makefile)
- [lib/libpe/include/libpe/hdr_coff.h](lib/libpe/include/libpe/hdr_coff.h)
- [lib/libpe/include/libpe/hdr_optional.h](lib/libpe/include/libpe/hdr_optional.h)
- [lib/libpe/include/libpe/pe.h](lib/libpe/include/libpe/pe.h)
- [lib/libpe/include/libpe/sections.h](lib/libpe/include/libpe/sections.h)
- [lib/libpe/pe.c](lib/libpe/pe.c)
- [pev.spec](pev.spec)

</details>



libpe is the foundational PE (Portable Executable) parsing library that provides the core functionality for all analysis tools in the readpe toolkit. It handles file loading, memory mapping, PE structure parsing, and address translation operations. All command-line tools in the toolkit depend on libpe for PE file access and manipulation.

For information about the specific analysis tools that use libpe, see [Core PE Analysis Tools](#2). For build system details, see [Build System](#4).

## Core Library Architecture

libpe employs a context-based architecture centered around the `pe_ctx_t` structure, which maintains all state related to a loaded PE file. The library uses memory mapping for efficient file access and provides a comprehensive API for PE structure navigation.

### Context Management Flow

```mermaid
graph TD
    A["pe_load_file()"] --> B["pe_ctx_t Context"]
    B --> C["Memory Mapping (mmap)"]
    C --> D["pe_parse()"]
    D --> E["PE Structure Population"]
    E --> F["Analysis Operations"]
    F --> G["pe_unload()"]
    
    B --> H["File Metadata"]
    B --> I["Cached Data"]
    
    H --> J["map_addr"]
    H --> K["map_size"]
    H --> L["map_end"]
    
    I --> M["imports"]
    I --> N["exports"] 
    I --> O["hash_headers"]
    I --> P["resources"]
```

**Sources**: [lib/libpe/pe.c:43-128](), [lib/libpe/include/libpe/pe.h:75-80]()

### PE Structure Hierarchy

```mermaid
graph TD
    A["pe_ctx_t"] --> B["pe.dos_hdr (IMAGE_DOS_HEADER*)"]
    A --> C["pe.coff_hdr (IMAGE_COFF_HEADER*)"]
    A --> D["pe.optional_hdr (IMAGE_OPTIONAL_HEADER)"]
    A --> E["pe.directories (IMAGE_DATA_DIRECTORY**)"]
    A --> F["pe.sections (IMAGE_SECTION_HEADER**)"]
    
    D --> G["optional_hdr._32 (PE32)"]
    D --> H["optional_hdr._64 (PE32+)"]
    D --> I["optional_hdr._rom (ROM)"]
    
    E --> J["IMAGE_DIRECTORY_ENTRY_IMPORT"]
    E --> K["IMAGE_DIRECTORY_ENTRY_EXPORT"]
    E --> L["IMAGE_DIRECTORY_ENTRY_RESOURCE"]
    E --> M["IMAGE_DIRECTORY_ENTRY_DEBUG"]
    
    F --> N["Section[0]"]
    F --> O["Section[1]"]
    F --> P["Section[n]"]
```

**Sources**: [lib/libpe/include/libpe/context.h](), [lib/libpe/pe.c:171-331]()

## File Loading and Memory Management

libpe uses memory mapping (`mmap`) for efficient file access, supporting both read-only and read-write modes through the `pe_options_e` configuration. The loading process validates file types and establishes memory-safe access patterns.

### Loading Options and File Types

| Option | Purpose | Memory Protection |
|--------|---------|------------------|
| `LIBPE_OPT_NOCLOSE_FD` | Keep file descriptor open | Maintains `FILE*` stream |
| `LIBPE_OPT_OPEN_RW` | Read-write access | `PROT_READ\|PROT_WRITE` |
| Default | Read-only access | `PROT_READ` |

### File Type Detection

```mermaid
graph LR
    A["File Input"] --> B["pe_load_file_ext()"]
    B --> C{"DOS Header Check"}
    C -->|"e_magic == MAGIC_MZ"| D["PE Executable"]
    C -->|"Machine Type Valid"| E["Object/ROM File"]
    C -->|"Invalid"| F["LIBPE_E_NOT_A_PE_FILE"]
    
    D --> G["Signature Check"]
    G --> H["SIGNATURE_PE"]
    G --> I["SIGNATURE_PL"]
    G --> J["SIGNATURE_PX"]
    
    E --> K["COFF Object"]
    E --> L["ROM Image"]
```

**Sources**: [lib/libpe/pe.c:47-127](), [lib/libpe/pe.c:171-200](), [lib/libpe/include/libpe/pe.h:64-66]()

## PE Structure Parsing

The `pe_parse()` function implements the core PE parsing logic, handling multiple PE variants including PE32, PE32+, ROM images, and COFF object files. It populates the context structure with parsed headers and validates file integrity.

### Header Parsing Sequence

```mermaid
graph TD
    A["pe_parse()"] --> B["DOS Header Validation"]
    B --> C["Signature Detection"]
    C --> D["COFF Header Parsing"]
    D --> E["Optional Header Type"]
    
    E --> F["MAGIC_PE32 (0x10b)"]
    E --> G["MAGIC_PE64 (0x20b)"]
    E --> H["MAGIC_ROM (0x107)"]
    
    F --> I["IMAGE_OPTIONAL_HEADER_32"]
    G --> J["IMAGE_OPTIONAL_HEADER_64"]
    H --> K["IMAGE_ROM_OPTIONAL_HEADER"]
    
    I --> L["Directory Parsing"]
    J --> L
    K --> L
    
    L --> M["Section Headers"]
    M --> N["Symbol Table"]
    N --> O["String Table"]
```

### Address Translation Functions

| Function | Purpose | Direction |
|----------|---------|-----------|
| `pe_rva2ofs()` | Convert RVA to file offset | Virtual → Physical |
| `pe_ofs2rva()` | Convert file offset to RVA | Physical → Virtual |
| `pe_rva2section()` | Find section containing RVA | RVA → Section |

**Sources**: [lib/libpe/pe.c:171-331](), [lib/libpe/pe.c:387-456](), [lib/libpe/include/libpe/hdr_optional.h:132-136]()

## File Format Support Matrix

libpe supports multiple PE-related file formats with comprehensive validation and parsing capabilities for each variant.

### Supported File Types

```mermaid
graph TB
    A["libpe File Support"] --> B["PE Executables"]
    A --> C["COFF Objects"]
    A --> D["ROM Images"]
    
    B --> E["PE32 (32-bit)"]
    B --> F["PE32+ (64-bit)"]
    
    E --> G["Windows EXE"]
    E --> H["Windows DLL"]
    
    F --> I["x64 Executables"]
    F --> J["x64 Libraries"]
    
    C --> K["Object Files (.obj)"]
    C --> L["Static Libraries"]
    
    D --> M["Embedded Systems"]
    D --> N["ROM Firmware"]
```

### Machine Type Support

libpe recognizes over 40 machine types through the `pe_machine_type_name()` function, including modern architectures like ARM64, RISC-V, and LoongArch alongside legacy platforms.

| Architecture Category | Machine Types |
|---------------------|---------------|
| x86 Family | `IMAGE_FILE_MACHINE_I386`, `IMAGE_FILE_MACHINE_AMD64` |
| ARM Family | `IMAGE_FILE_MACHINE_ARM`, `IMAGE_FILE_MACHINE_ARMV7`, `IMAGE_FILE_MACHINE_ARM64` |
| RISC-V | `IMAGE_FILE_MACHINE_RISCV32`, `IMAGE_FILE_MACHINE_RISCV64`, `IMAGE_FILE_MACHINE_RISCV128` |
| Legacy | `IMAGE_FILE_MACHINE_ALPHA`, `IMAGE_FILE_MACHINE_POWERPC`, `IMAGE_FILE_MACHINE_MIPS16` |

**Sources**: [lib/libpe/pe.c:334-381](), [lib/libpe/pe.c:525-586](), [lib/libpe/include/libpe/hdr_coff.h:31-79]()

## Cross-Platform Build System

The libpe library supports multiple Unix-like platforms through a sophisticated Makefile that handles platform-specific linking and installation procedures.

### Platform-Specific Compilation

```mermaid
graph TD
    A["Platform Detection"] --> B["PLATFORM_OS"]
    B --> C["Linux/BSD"]
    B --> D["Darwin (macOS)"]
    B --> E["CYGWIN"]
    
    C --> F["Shared Library (.so)"]
    D --> G["Dynamic Library (.dylib)"]
    E --> H["DLL (.dll)"]
    
    F --> I["-Wl,-soname,libpe.so.1"]
    G --> J["-install_name $(libdir)/libpe.$(VERSION).dylib"]
    H --> K["Direct DLL linking"]
    
    I --> L["libpe.so → libpe.so.1 → libpe.so.$(VERSION)"]
    J --> M["libpe.dylib → libpe.$(VERSION).dylib"]
    K --> N["libpe.dll"]
```

### Dependency Requirements

| Platform | SSL Library | Additional Dependencies |
|----------|-------------|------------------------|
| Linux | `libssl-dev`, `libcrypto-dev` | Standard build tools |
| macOS | OpenSSL (Homebrew/MacPorts) | Xcode Command Line Tools |
| Windows/Cygwin | `libssl-devel` | Cygwin development packages |

**Sources**: [lib/libpe/Makefile:3-114](), [lib/libpe/Makefile:51-58](), [Makefile:1-28]()

## API Function Categories

libpe provides a comprehensive API organized into functional categories for different aspects of PE file analysis.

### Core Management Functions

```mermaid
graph LR
    A["File Operations"] --> B["pe_load_file()"]
    A --> C["pe_load_file_ext()"]
    A --> D["pe_unload()"]
    A --> E["pe_parse()"]
    
    F["Validation"] --> G["pe_is_loaded()"]
    F --> H["pe_is_pe()"]
    F --> I["pe_is_exec()"]
    F --> J["pe_is_dll()"]
    F --> K["pe_is_obj()"]
    
    L["Data Access"] --> M["pe_dos()"]
    L --> N["pe_coff()"]
    L --> O["pe_optional()"]
    L --> P["pe_sections()"]
    L --> Q["pe_directories()"]
```

### Advanced Analysis Functions

| Category | Functions | Purpose |
|----------|-----------|---------|
| Address Translation | `pe_rva2ofs()`, `pe_ofs2rva()`, `pe_rva2section()` | Virtual/physical address mapping |
| Hash Operations | `pe_get_file_hash()`, `pe_get_headers_hashes()`, `pe_imphash()` | Cryptographic fingerprinting |
| Import Analysis | `pe_imports()` | Dynamic linking information |
| Export Analysis | `pe_exports()` | Exported function enumeration |
| Resource Parsing | `pe_resources()` | Resource section analysis |

**Sources**: [lib/libpe/include/libpe/pe.h:75-141](), [lib/libpe/pe.c:334-456]()

---

# Page: Core Library Architecture

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libpe/include/libpe/hdr_coff.h](lib/libpe/include/libpe/hdr_coff.h)
- [lib/libpe/include/libpe/hdr_optional.h](lib/libpe/include/libpe/hdr_optional.h)
- [lib/libpe/include/libpe/pe.h](lib/libpe/include/libpe/pe.h)
- [lib/libpe/include/libpe/sections.h](lib/libpe/include/libpe/sections.h)
- [lib/libpe/pe.c](lib/libpe/pe.c)

</details>



This document explains the fundamental structures and parsing pipeline of libpe, including the central `pe_ctx_t` context and file loading mechanisms. This covers the foundational layer that all PE analysis tools depend on.

For information about specific PE structure parsing details, see [PE Structure Parsing](#3.2). For hash computation and import analysis capabilities, see [Hash and Import Analysis](#3.3). For resource and export analysis, see [Resource and Export Analysis](#3.4).

## Core Context Structure

The `pe_ctx_t` structure serves as the central data container for all PE file operations in libpe. It maintains file metadata, memory mappings, parsed PE structures, and cached analysis results.

```mermaid
graph TB
    subgraph "pe_ctx_t Context Structure"
        ctx["pe_ctx_t"]
        
        subgraph "File Management"
            path["path (char*)"]
            map_addr["map_addr (void*)"]
            map_size["map_size (size_t)"]
            map_end["map_end (uintptr_t)"]
            stream["stream (FILE*)"]
        end
        
        subgraph "PE Structure References"
            pe_file["pe (pe_file_t)"]
            dos_hdr["dos_hdr (IMAGE_DOS_HEADER*)"]
            coff_hdr["coff_hdr (IMAGE_COFF_HEADER*)"]
            optional_hdr["optional_hdr (IMAGE_OPTIONAL_HEADER)"]
            directories["directories (IMAGE_DATA_DIRECTORY**)"]
            sections["sections (IMAGE_SECTION_HEADER**)"]
        end
        
        subgraph "Cached Analysis Data"
            cached_data["cached_data (pe_cached_data_t)"]
            imports["imports"]
            exports["exports"]
            hash_headers["hash_headers"]
            hash_sections["hash_sections"]
            resources["resources"]
        end
        
        ctx --> path
        ctx --> map_addr
        ctx --> map_size
        ctx --> map_end
        ctx --> stream
        ctx --> pe_file
        pe_file --> dos_hdr
        pe_file --> coff_hdr
        pe_file --> optional_hdr
        pe_file --> directories
        pe_file --> sections
        ctx --> cached_data
        cached_data --> imports
        cached_data --> exports
        cached_data --> hash_headers
        cached_data --> hash_sections
        cached_data --> resources
    end
```

Sources: [lib/libpe/pe.c:43-128](), [lib/libpe/include/libpe/pe.h:76-81]()

## File Loading Pipeline

The file loading process creates a memory-mapped view of the PE file and initializes the context structure. This provides efficient random access to file contents while maintaining proper resource management.

```mermaid
graph TD
    start["pe_load_file()"] --> ext["pe_load_file_ext()"]
    ext --> init["memset(ctx, 0, sizeof(pe_ctx_t))"]
    init --> dup["strdup(path)"]
    dup --> open_file["open(path, flags)"]
    
    open_file --> fstat["fstat(fd, &stat)"]
    fstat --> check_reg["S_ISREG(stat.st_mode)"]
    check_reg -->|false| error_not_file["LIBPE_E_NOT_A_FILE"]
    check_reg -->|true| get_size["ctx->map_size = stat.st_size"]
    
    get_size --> mmap["mmap(NULL, size, prot, flags, fd, 0)"]
    mmap --> check_mmap["map_addr == MAP_FAILED?"]
    check_mmap -->|true| error_mmap["LIBPE_E_MMAP_FAILED"]
    check_mmap -->|false| calc_end["ctx->map_end = map_addr + map_size"]
    
    calc_end --> check_noclose["options & LIBPE_OPT_NOCLOSE_FD?"]
    check_noclose -->|true| fdopen["fdopen(fd, mode)"]
    check_noclose -->|false| close_fd["close(fd)"]
    
    fdopen --> madvise["madvise(map_addr, MADV_SEQUENTIAL)"]
    close_fd --> madvise
    madvise --> openssl["OpenSSL_add_all_digests()"]
    openssl --> success["LIBPE_E_OK"]
    
    style init fill:#e8f5e8
    style mmap fill:#e1f5fe
    style openssl fill:#fff3e0
```

Sources: [lib/libpe/pe.c:43-128]()

## PE Parsing Pipeline

The parsing pipeline validates and extracts PE structures from the memory-mapped file. It handles multiple PE variants including PE32, PE32+, and ROM images while performing comprehensive bounds checking.

```mermaid
graph TD
    parse_start["pe_parse()"] --> dos_check["ctx->pe.dos_hdr = ctx->map_addr"]
    dos_check --> magic_check["dos_hdr->e_magic == MAGIC_MZ?"]
    
    magic_check -->|true| get_sig["signature_ptr = dos_hdr + e_lfanew"]
    magic_check -->|false| check_machine["pe_machine_type_name(e_magic)"]
    
    check_machine -->|valid| obj_file["Object file (no DOS header)"]
    check_machine -->|invalid| error_not_pe["LIBPE_E_NOT_A_PE_FILE"]
    
    get_sig --> bounds_sig["pe_can_read(ctx, signature_ptr, 4)"]
    bounds_sig -->|false| error_lfanew["LIBPE_E_INVALID_LFANEW"]
    bounds_sig -->|true| check_sig["ctx->pe.signature = *signature_ptr"]
    
    check_sig --> sig_switch{"signature type"}
    sig_switch -->|SIGNATURE_PE| pe_exec["PE Executable"]
    sig_switch -->|SIGNATURE_PL| pl_exec["PL Executable (Phar Lap)"]
    sig_switch -->|SIGNATURE_PX| px_exec["PX Executable (HX)"]
    sig_switch -->|other| error_sig["LIBPE_E_INVALID_SIGNATURE"]
    
    pe_exec --> coff_ptr["coff_hdr = signature_ptr + 4"]
    pl_exec --> coff_ptr
    px_exec --> coff_ptr
    obj_file --> obj_coff["coff_hdr = dos_hdr"]
    
    coff_ptr --> bounds_coff["pe_can_read(ctx, coff_hdr, sizeof(IMAGE_COFF_HEADER))"]
    obj_coff --> bounds_coff
    bounds_coff -->|false| error_coff["LIBPE_E_MISSING_COFF_HEADER"]
    bounds_coff -->|true| opt_check["coff_hdr->SizeOfOptionalHeader > 0?"]
    
    opt_check -->|false| sections_setup["Setup sections only"]
    opt_check -->|true| opt_ptr["optional_hdr_ptr = coff_hdr + sizeof(IMAGE_COFF_HEADER)"]
    
    opt_ptr --> opt_magic["Read optional header magic"]
    opt_magic --> opt_switch{"Magic Type"}
    opt_switch -->|MAGIC_PE32| pe32["PE32 (32-bit)"]
    opt_switch -->|MAGIC_PE64| pe64["PE32+ (64-bit)"]
    opt_switch -->|MAGIC_ROM| rom["ROM Image"]
    opt_switch -->|other| error_unsupported["LIBPE_E_UNSUPPORTED_IMAGE"]
    
    pe32 --> validate_dirs["Validate directory count <= MAX_DIRECTORIES"]
    pe64 --> validate_dirs
    rom --> validate_dirs
    sections_setup --> validate_sections
    
    validate_dirs --> validate_sections["Validate section count <= MAX_SECTIONS"]
    validate_sections --> setup_dirs["Setup directory pointers array"]
    setup_dirs --> setup_sects["Setup section pointers array"]
    setup_sects --> symbols["Setup symbol table if present"]
    symbols --> parse_done["LIBPE_E_OK"]
    
    style magic_check fill:#e8f5e8
    style bounds_sig fill:#ffe0e0
    style bounds_coff fill:#ffe0e0
    style validate_dirs fill:#fff3e0
    style validate_sections fill:#fff3e0
```

Sources: [lib/libpe/pe.c:171-332]()

## Memory Safety and Bounds Checking

All memory access operations use the `pe_can_read()` function to ensure reads stay within the mapped file boundaries. This prevents buffer overflows and segmentation faults when processing malformed PE files.

| Function | Purpose | Bounds Check |
|----------|---------|--------------|
| `pe_can_read()` | Validates memory access within mapped region | `start >= map_addr && end <= map_end` |
| `pe_load_file_ext()` | Maps file to memory with size tracking | Sets `map_addr`, `map_size`, `map_end` |
| `pe_parse()` | Validates all structure accesses | Calls `pe_can_read()` before dereferencing |

```mermaid
graph LR
    subgraph "Memory Layout"
        map_addr["map_addr"] --> map_space["Mapped File Space"] --> map_end["map_end"]
    end
    
    subgraph "Access Validation"
        request["Memory Access Request"]
        start_check["start >= map_addr"]
        end_check["end <= map_end"]
        safe["Safe Access"]
        unsafe["Access Denied"]
    end
    
    request --> start_check
    start_check -->|true| end_check
    start_check -->|false| unsafe
    end_check -->|true| safe
    end_check -->|false| unsafe
    
    map_space -.-> request
```

Sources: [lib/libpe/pe.c:37-41]()

## Address Translation Functions

The library provides bidirectional address translation between Relative Virtual Addresses (RVA) and file offsets. These functions are essential for navigating between the PE file's on-disk layout and its runtime memory layout.

| Function | Direction | Purpose |
|----------|-----------|---------|
| `pe_rva2ofs()` | RVA → File Offset | Converts virtual addresses to file positions |
| `pe_ofs2rva()` | File Offset → RVA | Converts file positions to virtual addresses |
| `pe_rva2section()` | RVA → Section | Finds the section containing an RVA |

```mermaid
graph TD
    subgraph "Address Translation Pipeline"
        rva_input["RVA Input"] --> find_section["Find containing section"]
        find_section --> check_bounds["Check RVA within section bounds"]
        check_bounds -->|valid| calc_offset["offset = RVA - VirtualAddress + PointerToRawData"]
        check_bounds -->|invalid| next_section["Try next section"]
        next_section --> find_section
        
        calc_offset --> file_offset["File Offset Output"]
        
        subgraph "Section Iteration"
            section_loop["for i=0; i < num_sections; i++"]
            virt_start["VirtualAddress"]
            virt_size["VirtualSize or SizeOfRawData"]
            raw_ptr["PointerToRawData"]
        end
        
        find_section --> section_loop
        section_loop --> virt_start
        virt_start --> virt_size
        virt_size --> raw_ptr
    end
```

Sources: [lib/libpe/pe.c:387-456]()

## Resource Management

The library implements comprehensive resource management to prevent memory leaks and ensure clean shutdown. The cleanup process handles both internal allocations and external dependencies.

```mermaid
graph TD
    unload["pe_unload()"] --> close_stream["fclose(stream)"]
    close_stream --> free_path["free(path)"]
    free_path --> free_dirs["free(directories)"]
    free_dirs --> free_sects["free(sections)"]
    free_sects --> cleanup_cache["cleanup_cached_data()"]
    
    cleanup_cache --> free_imports["pe_imports_dealloc()"]
    free_imports --> free_exports["pe_exports_dealloc()"]
    free_exports --> free_hash_hdrs["pe_hash_headers_dealloc()"]
    free_hash_hdrs --> free_hash_sects["pe_hash_sections_dealloc()"]
    free_hash_sects --> free_hash_file["pe_hash_dealloc()"]
    free_hash_file --> free_resources["pe_resources_dealloc()"]
    
    free_resources --> munmap_file["munmap(map_addr, map_size)"]
    munmap_file --> crypto_cleanup["CRYPTO_cleanup_all_ex_data()"]
    crypto_cleanup --> evp_cleanup["EVP_cleanup()"]
    evp_cleanup --> memset_zero["memset(ctx, 0, sizeof(pe_ctx_t))"]
    memset_zero --> return_ok["LIBPE_E_OK"]
    
    style cleanup_cache fill:#ffe0e0
    style munmap_file fill:#e1f5fe
    style crypto_cleanup fill:#fff3e0
```

Sources: [lib/libpe/pe.c:130-169]()

---

# Page: PE Structure Parsing

# PE Structure Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libpe/include/libpe/hdr_coff.h](lib/libpe/include/libpe/hdr_coff.h)
- [lib/libpe/include/libpe/hdr_optional.h](lib/libpe/include/libpe/hdr_optional.h)
- [lib/libpe/include/libpe/pe.h](lib/libpe/include/libpe/pe.h)
- [lib/libpe/include/libpe/sections.h](lib/libpe/include/libpe/sections.h)
- [lib/libpe/pe.c](lib/libpe/pe.c)

</details>



This document covers the core PE (Portable Executable) structure parsing functionality within libpe. It details how the library parses PE headers, sections, directories, and provides address translation capabilities. For information about the overall library architecture and context management, see [Core Library Architecture](#3.1). For details about specific analysis capabilities built on top of this parsing foundation, see [Hash and Import Analysis](#3.3) and [Resource and Export Analysis](#3.4).

## Purpose and Scope

The PE structure parsing system is responsible for:
- Parsing DOS, COFF, and Optional headers from PE files
- Extracting section headers and data directories
- Providing address translation between RVAs (Relative Virtual Addresses) and file offsets
- Validating PE structure integrity and bounds checking
- Supporting multiple PE variants (PE32, PE64, ROM images, COFF objects)

## PE Structure Hierarchy

The following diagram shows the hierarchical structure of PE components as parsed by libpe:

```mermaid
graph TD
    PE["PE File"] --> DOS["IMAGE_DOS_HEADER"]
    PE --> SIG["PE Signature"]
    PE --> COFF["IMAGE_COFF_HEADER"]
    PE --> OPT["IMAGE_OPTIONAL_HEADER"]
    PE --> DIRS["IMAGE_DATA_DIRECTORY[]"]
    PE --> SECTS["IMAGE_SECTION_HEADER[]"]
    
    DOS --> MZ["e_magic (MZ)"]
    DOS --> LFANEW["e_lfanew"]
    
    COFF --> MACHINE["Machine Type"]
    COFF --> NUMSECTS["NumberOfSections"]
    COFF --> TIMESTAMP["TimeDateStamp"]
    COFF --> CHARS["Characteristics"]
    
    OPT --> TYPE["Magic (PE32/PE64/ROM)"]
    OPT --> ENTRY["AddressOfEntryPoint"]
    OPT --> IMAGEBASE["ImageBase"]
    OPT --> NUMDIRS["NumberOfRvaAndSizes"]
    
    DIRS --> EXPORT["Export Directory"]
    DIRS --> IMPORT["Import Directory"]
    DIRS --> RESOURCE["Resource Directory"]
    DIRS --> SECURITY["Security Directory"]
    
    SECTS --> NAME["Name[8]"]
    SECTS --> RVA["VirtualAddress"]
    SECTS --> SIZE["VirtualSize"]
    SECTS --> RAWPTR["PointerToRawData"]
    SECTS --> RAWSIZE["SizeOfRawData"]
```

Sources: [lib/libpe/include/libpe/hdr_dos.h](), [lib/libpe/include/libpe/hdr_coff.h:156-164](), [lib/libpe/include/libpe/hdr_optional.h:157-223](), [lib/libpe/include/libpe/sections.h:105-119]()

## Parsing Workflow

The PE parsing process follows a sequential workflow implemented in the `pe_parse` function:

```mermaid
graph TD
    START["pe_parse()"] --> CHECKDOS["Check DOS Header"]
    CHECKDOS --> MZCHECK{"e_magic == MAGIC_MZ?"}
    
    MZCHECK -->|Yes| PESIG["Parse PE Signature"]
    MZCHECK -->|No| OBJCHECK["Check if COFF Object"]
    
    PESIG --> SIGVAL{"Valid PE/PL/PX?"}
    SIGVAL -->|Yes| COFF["Parse COFF Header"]
    SIGVAL -->|No| ERROR1["LIBPE_E_INVALID_SIGNATURE"]
    
    OBJCHECK --> MACHINE{"Valid Machine Type?"}
    MACHINE -->|Yes| COFF
    MACHINE -->|No| ERROR2["LIBPE_E_NOT_A_PE_FILE"]
    
    COFF --> BOUNDS1["pe_can_read() validation"]
    BOUNDS1 --> OPTCHECK{"SizeOfOptionalHeader > 0?"}
    
    OPTCHECK -->|Yes| OPTPARSE["Parse Optional Header"]
    OPTCHECK -->|No| SECTIONS["Parse Sections"]
    
    OPTPARSE --> MAGIC{"Check Magic Type"}
    MAGIC --> PE32["MAGIC_PE32: PE32 Parsing"]
    MAGIC --> PE64["MAGIC_PE64: PE64 Parsing"]
    MAGIC --> ROM["MAGIC_ROM: ROM Parsing"]
    
    PE32 --> DIRS["Parse Data Directories"]
    PE64 --> DIRS
    ROM --> DIRS
    
    DIRS --> SECTIONS
    SECTIONS --> SYMBOLS["Parse Symbol Table"]
    SYMBOLS --> SUCCESS["LIBPE_E_OK"]
    
    ERROR1 --> END
    ERROR2 --> END
    SUCCESS --> END
```

Sources: [lib/libpe/pe.c:171-332]()

## Header Parsing Implementation

### DOS Header Processing

The DOS header parsing begins the PE analysis and determines the file type:

```mermaid
graph LR
    MAP["ctx->map_addr"] --> DOSHDR["ctx->pe.dos_hdr"]
    DOSHDR --> MAGIC["Check e_magic"]
    MAGIC --> MZ{"MAGIC_MZ?"}
    
    MZ -->|Yes| LFANEW["Use e_lfanew"]
    MZ -->|No| MACHINE["Check Machine Type"]
    
    LFANEW --> SIGNATURE["Parse PE Signature"]
    MACHINE --> COFF["Direct COFF Object"]
```

The `pe_parse` function handles this logic at [lib/libpe/pe.c:172-200]():

- Sets `ctx->pe.dos_hdr = ctx->map_addr`
- Validates MZ magic number (`MAGIC_MZ`)
- Uses `e_lfanew` to locate PE signature
- Falls back to COFF object detection for non-PE files

Sources: [lib/libpe/pe.c:172-200]()

### COFF Header Parsing

The COFF header extraction process:

```mermaid
graph TD
    SIGNATURE["PE Signature Location"] --> COFF["ctx->pe.coff_hdr"]
    COFF --> VALIDATE["pe_can_read() Check"]
    VALIDATE --> EXTRACT["Extract Fields"]
    
    EXTRACT --> MACHINE["Machine Type"]
    EXTRACT --> NUMSECTS["NumberOfSections"]
    EXTRACT --> TIMESTAMP["TimeDateStamp"] 
    EXTRACT --> SYMTAB["PointerToSymbolTable"]
    EXTRACT --> OPTSIZE["SizeOfOptionalHeader"]
    EXTRACT --> CHARS["Characteristics"]
    
    NUMSECTS --> LIMIT{"<= MAX_SECTIONS?"}
    LIMIT -->|Yes| CONTINUE["Continue Parsing"]
    LIMIT -->|No| ERROR["LIBPE_E_TOO_MANY_SECTIONS"]
```

The COFF header is positioned immediately after the PE signature and provides essential metadata about the PE file structure.

Sources: [lib/libpe/pe.c:192-205](), [lib/libpe/include/libpe/hdr_coff.h:156-164]()

### Optional Header Variants

The optional header parsing handles three distinct formats:

| Header Type | Magic Value | Structure | Size Check |
|-------------|-------------|-----------|------------|
| PE32 | `MAGIC_PE32` (0x10b) | `IMAGE_OPTIONAL_HEADER_32` | `sizeof(IMAGE_OPTIONAL_HEADER_32)` |
| PE64 | `MAGIC_PE64` (0x20b) | `IMAGE_OPTIONAL_HEADER_64` | `sizeof(IMAGE_OPTIONAL_HEADER_64)` |
| ROM | `MAGIC_ROM` (0x107) | `IMAGE_ROM_OPTIONAL_HEADER` | `sizeof(IMAGE_ROM_OPTIONAL_HEADER)` |

Each variant is parsed at [lib/libpe/pe.c:221-264]() with specific field extraction:

- **PE32/PE64**: Extract `NumberOfRvaAndSizes`, `AddressOfEntryPoint`, `ImageBase`
- **ROM**: Extract `AddressOfEntryPoint` only
- All variants: Validate size and perform bounds checking

Sources: [lib/libpe/pe.c:207-266](), [lib/libpe/include/libpe/hdr_optional.h:157-231]()

## Section and Directory Parsing

### Section Header Array Construction

The section parsing creates an array of pointers to section headers:

```mermaid
graph TD
    NUMSECTS["ctx->pe.num_sections"] --> ALLOC["malloc() Section Pointer Array"]
    ALLOC --> SECTPTR["ctx->pe.sections_ptr"]
    SECTPTR --> LOOP["for i = 0 to num_sections"]
    
    LOOP --> CALC["Calculate Section[i] Offset"]
    CALC --> ASSIGN["ctx->pe.sections[i] = ptr"]
    ASSIGN --> NEXT{"i < num_sections?"}
    
    NEXT -->|Yes| LOOP
    NEXT -->|No| SYMBOLS["Parse Symbol Table"]
```

The implementation at [lib/libpe/pe.c:299-310]() calculates section positions using:
- Base pointer: `ctx->pe.sections_ptr` 
- Offset calculation: `i * sizeof(IMAGE_SECTION_HEADER)`
- Bounds validation through `pe_can_read()`

Sources: [lib/libpe/pe.c:282-310]()

### Data Directory Processing

Data directories are parsed similarly to sections at [lib/libpe/pe.c:286-297]():

```mermaid
graph LR
    NUMDIRS["ctx->pe.num_directories"] --> DIRALLOC["Allocate Directory Array"]
    DIRALLOC --> DIRLOOP["Populate Directory Pointers"]
    DIRLOOP --> DIRPTR["ctx->pe.directories[i]"]
    
    DIRPTR --> EXPORT["IMAGE_DIRECTORY_ENTRY_EXPORT"]
    DIRPTR --> IMPORT["IMAGE_DIRECTORY_ENTRY_IMPORT"] 
    DIRPTR --> RESOURCE["IMAGE_DIRECTORY_ENTRY_RESOURCE"]
    DIRPTR --> SECURITY["IMAGE_DIRECTORY_ENTRY_SECURITY"]
```

Each directory entry contains:
- `VirtualAddress`: RVA of the directory data
- `Size`: Size of the directory data in bytes

Sources: [lib/libpe/pe.c:286-297]()

## Address Translation Functions

### RVA to File Offset Translation

The `pe_rva2ofs` function converts Relative Virtual Addresses to file offsets:

```mermaid
graph TD
    RVA["Input RVA"] --> ZERO{"RVA == 0?"}
    ZERO -->|Yes| RETURN0["Return 0"]
    ZERO -->|No| NOSECTS{"No Sections?"}
    
    NOSECTS -->|Yes| RETURNRVA["Return RVA"]
    NOSECTS -->|No| FINDSECT["Find Containing Section"]
    
    FINDSECT --> SECTLOOP["for i = 0 to num_sections"]
    SECTLOOP --> BOUNDS{"RVA in Section Range?"}
    
    BOUNDS -->|Yes| CALC["Calculate File Offset"]
    BOUNDS -->|No| NEXTSECT["Next Section"]
    
    CALC --> FORMULA["rva - VirtualAddress + PointerToRawData"]
    FORMULA --> RETURN["Return Calculated Offset"]
    
    NEXTSECT --> SECTLOOP
```

The algorithm at [lib/libpe/pe.c:401-435]() handles:
- Zero RVA check (returns 0)
- No sections case (returns RVA unchanged)
- Section boundary calculation using `VirtualSize` or `SizeOfRawData`
- Special case for single-section PE files

Sources: [lib/libpe/pe.c:401-435]()

### File Offset to RVA Translation

The `pe_ofs2rva` function provides the inverse translation:

```mermaid
graph TD
    OFFSET["Input File Offset"] --> ZEROCHECK{"offset == 0?"}
    ZEROCHECK -->|Yes| RETURN0["Return 0"]
    ZEROCHECK -->|No| SECTLOOP["for each section"]
    
    SECTLOOP --> RAWBOUNDS{"offset in Raw Data Range?"}
    RAWBOUNDS -->|Yes| CONVERT["offset - PointerToRawData + VirtualAddress"]
    RAWBOUNDS -->|No| NEXTSECT["Next Section"]
    
    CONVERT --> RETURNRVA["Return RVA"]
    NEXTSECT --> SECTLOOP
```

Implementation details at [lib/libpe/pe.c:438-456]():
- Uses `PointerToRawData` and `SizeOfRawData` for range checking
- Calculates RVA using section's `VirtualAddress` as base
- Returns 0 if offset not found in any section

Sources: [lib/libpe/pe.c:438-456]()

### Section Lookup by RVA

The `pe_rva2section` function locates the section containing a given RVA:

```mermaid
graph LR
    INPUTRVA["Input RVA"] --> VALIDATE{"RVA != 0 && sections exist?"}
    VALIDATE -->|No| RETURNNULL["Return NULL"]
    VALIDATE -->|Yes| SEARCH["Search Sections"]
    
    SEARCH --> RANGE["start = VirtualAddress, end = VirtualAddress + VirtualSize"]
    RANGE --> CHECK{"start <= RVA <= end?"}
    
    CHECK -->|Yes| RETURNSECT["Return Section Header"]
    CHECK -->|No| CONTINUE["Continue Search"]
```

This function at [lib/libpe/pe.c:387-398]() enables efficient section-based operations and is used internally by the RVA translation functions.

Sources: [lib/libpe/pe.c:387-398]()

## Validation and Error Handling

### Bounds Checking

The `pe_can_read` function provides comprehensive bounds validation:

```mermaid
graph TD
    PTR["Input Pointer"] --> SIZE["Input Size"] 
    PTR --> START["Calculate Start Address"]
    SIZE --> END["Calculate End Address"]
    
    START --> STARTCHECK{"start >= map_addr?"}
    END --> ENDCHECK{"end <= map_end?"}
    
    STARTCHECK --> AND["Logical AND"]
    ENDCHECK --> AND
    AND --> RESULT["Return Boolean Result"]
```

The implementation at [lib/libpe/pe.c:37-41]() ensures:
- All memory accesses stay within the mapped file region
- Prevents buffer overruns and segmentation faults
- Used extensively throughout the parsing process

Sources: [lib/libpe/pe.c:37-41]()

### Error Codes

The parsing functions return specific error codes defined in the `pe_err_e` enumeration:

| Error Code | Condition | Function Context |
|------------|-----------|------------------|
| `LIBPE_E_INVALID_SIGNATURE` | Invalid PE signature | `pe_parse` |
| `LIBPE_E_NOT_A_PE_FILE` | No recognizable format | `pe_parse` |
| `LIBPE_E_TOO_MANY_SECTIONS` | Sections > `MAX_SECTIONS` | `pe_parse` |
| `LIBPE_E_TOO_MANY_DIRECTORIES` | Directories > `MAX_DIRECTORIES` | `pe_parse` |
| `LIBPE_E_MISSING_COFF_HEADER` | Bounds check failure | `pe_parse` |
| `LIBPE_E_UNSUPPORTED_IMAGE` | Unknown optional header type | `pe_parse` |

These error codes enable robust error handling in applications using libpe.

Sources: [lib/libpe/pe.c:184-276](), [lib/libpe/include/libpe/error.h]()

---

# Page: Hash and Import Analysis

# Hash and Import Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libpe/hashes.c](lib/libpe/hashes.c)
- [lib/libpe/imports.c](lib/libpe/imports.c)
- [lib/libpe/include/libpe/dir_import.h](lib/libpe/include/libpe/dir_import.h)
- [lib/libpe/include/libpe/imports.h](lib/libpe/include/libpe/imports.h)
- [lib/libpe/misc.c](lib/libpe/misc.c)

</details>



This document covers libpe's capabilities for computing cryptographic hashes of PE file components and analyzing imported functions and DLLs. These features enable security analysis, malware identification, and dependency tracking for PE files.

For information about PE structure parsing, see [PE Structure Parsing](#3.2). For resource and export analysis, see [Resource and Export Analysis](#3.4).

## Hash Computation System

libpe provides comprehensive hash computation capabilities for PE files, supporting multiple hash algorithms and different granularities of analysis. The system can compute hashes for entire files, individual headers, sections, and generate specialized import hashes (imphash).

### Hash Algorithm Support

The library supports four primary hash algorithms through the `pe_hash_raw_data()` function:

| Algorithm | Implementation | Use Case |
|-----------|---------------|----------|
| MD5 | OpenSSL EVP | Legacy compatibility, fast computation |
| SHA1 | OpenSSL EVP | Standard cryptographic hashing |
| SHA256 | OpenSSL EVP | Modern cryptographic hashing |
| ssdeep | libfuzzy | Fuzzy hashing for similarity analysis |

### Hash Computation Workflow

```mermaid
graph TB
    subgraph "Hash Computation Pipeline"
        A["pe_hash_raw_data()"] --> B{"Algorithm Type"}
        B -->|"md5, sha1, sha256"| C["OpenSSL EVP"]
        B -->|"ssdeep"| D["libfuzzy"]
        
        C --> E["EVP_MD_CTX"]
        E --> F["EVP_DigestInit_ex()"]
        F --> G["EVP_DigestUpdate()"]
        G --> H["EVP_DigestFinal_ex()"]
        H --> I["to_hex_str()"]
        
        D --> J["fuzzy_hash_buf()"]
        
        I --> K["Hash String Output"]
        J --> K
    end
    
    subgraph "Hash Target Selection"
        L["pe_get_file_hash()"] --> A
        M["pe_get_headers_hashes()"] --> N["get_headers_dos_hash()"]
        M --> O["get_headers_coff_hash()"]
        M --> P["get_headers_optional_hash()"]
        N --> A
        O --> A
        P --> A
        
        Q["pe_get_sections_hash()"] --> R["Section Data Extraction"]
        R --> A
    end
```

Sources: [lib/libpe/hashes.c:191-239](), [lib/libpe/hashes.c:58-123]()

### Hash Data Structures

```mermaid
graph LR
    subgraph "Hash Result Structures"
        A["pe_hash_t"] --> B["name: char*"]
        A --> C["md5: char*"]
        A --> D["sha1: char*"]
        A --> E["sha256: char*"]
        A --> F["ssdeep: char*"]
        
        G["pe_hash_headers_t"] --> H["dos: pe_hash_t*"]
        G --> I["coff: pe_hash_t*"]
        G --> J["optional: pe_hash_t*"]
        G --> K["err: pe_err_e"]
        
        L["pe_hash_sections_t"] --> M["sections: pe_hash_t**"]
        L --> N["count: uint32_t"]
        L --> O["err: pe_err_e"]
    end
```

Sources: [lib/libpe/hashes.c:241-291](), [lib/libpe/hashes.c:293-348]()

## Import Analysis System

The import analysis system parses PE import tables to extract information about DLLs and functions that the PE file depends on. It handles both regular imports and delay-loaded imports, supporting ordinal-based and name-based function imports.

### Import Parsing Workflow

```mermaid
graph TB
    subgraph "Import Analysis Pipeline"
        A["pe_imports()"] --> B["get_dll_count()"]
        A --> C["get_delay_dll_count()"]
        
        B --> D["Parse IMAGE_IMPORT_DESCRIPTOR"]
        C --> E["Parse IMAGE_DELAYLOAD_DESCRIPTOR"]
        
        D --> F["Extract DLL Names"]
        E --> G["Extract Delay DLL Names"]
        
        F --> H["parse_imported_functions()"]
        G --> I["parse_imported_functions()"]
        
        H --> J{"PE Architecture"}
        I --> J
        
        J -->|"PE32"| K["Process IMAGE_THUNK_DATA32"]
        J -->|"PE64"| L["Process IMAGE_THUNK_DATA64"]
        
        K --> M{"Import Type"}
        L --> M
        
        M -->|"Ordinal"| N["Extract Ordinal Number"]
        M -->|"Named"| O["Parse IMAGE_IMPORT_BY_NAME"]
        
        N --> P["Build pe_imported_function_t"]
        O --> P
        
        P --> Q["Populate pe_imports_t"]
    end
```

Sources: [lib/libpe/imports.c:302-480](), [lib/libpe/imports.c:181-300]()

### Import Data Structures

```mermaid
graph LR
    subgraph "Import Analysis Structures"
        A["pe_imported_function_t"] --> B["name: char*"]
        A --> C["hint: uint16_t"]
        A --> D["ordinal: uint16_t"]
        
        E["pe_imported_dll_t"] --> F["name: char*"]
        E --> G["functions_count: uint32_t"]
        E --> H["functions: pe_imported_function_t*"]
        E --> I["err: pe_err_e"]
        
        J["pe_imports_t"] --> K["dll_count: uint32_t"]
        J --> L["dlls: pe_imported_dll_t*"]
        J --> M["delay_dll_count: uint32_t"]
        J --> N["delay_dlls: pe_imported_dll_t*"]
        J --> O["err: pe_err_e"]
    end
```

Sources: [lib/libpe/include/libpe/imports.h:32-51]()

## Import Hash (imphash) Generation

The library implements import hash generation, which creates a hash based on the imported functions and DLLs. This technique is widely used in malware analysis for identifying similar samples.

### Imphash Computation Process

```mermaid
graph TB
    subgraph "Imphash Generation Pipeline"
        A["pe_imphash()"] --> B["Parse Import Directory"]
        B --> C["imphash_load_imported_functions()"]
        
        C --> D{"Flavor Type"}
        D -->|"LIBPE_IMPHASH_FLAVOR_MANDIANT"| E["Mandiant Format"]
        D -->|"LIBPE_IMPHASH_FLAVOR_PEFILE"| F["Pefile Format"]
        
        E --> G["Strip Extension with last_strstr()"]
        F --> H["Handle .dll, .ocx, .sys Extensions"]
        
        G --> I["Build Function List"]
        H --> J["Ordinal Lookup for Known DLLs"]
        J --> I
        
        I --> K["Create Comma-Separated String"]
        K --> L["pe_hash_raw_data() with MD5"]
        L --> M["Return Hash String"]
    end
    
    subgraph "Ordinal Resolution"
        N["oleaut32_arr"] --> O["pe_get_all_ord_lkp_func_name_with_hint()"]
        P["ws2_32_arr"] --> O
        O --> Q["Function Name from Ordinal"]
    end
```

Sources: [lib/libpe/hashes.c:610-727](), [lib/libpe/hashes.c:400-595](), [lib/libpe/hashes.c:386-398]()

### Imphash Flavor Differences

| Flavor | Extension Handling | Ordinal Handling | Use Case |
|--------|-------------------|------------------|----------|
| `LIBPE_IMPHASH_FLAVOR_MANDIANT` | Strip last extension | Use ordinal number as string | FireEye/Mandiant compatibility |
| `LIBPE_IMPHASH_FLAVOR_PEFILE` | Strip .dll/.ocx/.sys extensions | Resolve known DLL ordinals to names | Python pefile library compatibility |

Sources: [lib/libpe/hashes.c:511-590]()

## PE Architecture Support

The hash and import analysis systems handle both PE32 and PE64 architectures through conditional processing:

### Architecture-Specific Processing

```mermaid
graph LR
    subgraph "PE Format Detection"
        A["ctx->pe.optional_hdr.type"] --> B{"Magic Value"}
        B -->|"MAGIC_PE32_0, MAGIC_PE32"| C["IMAGE_THUNK_DATA32"]
        B -->|"MAGIC_PE64"| D["IMAGE_THUNK_DATA64"]
        B -->|"MAGIC_ROM"| E["IMAGE_ROM_OPTIONAL_HEADER"]
        
        C --> F["32-bit Import Processing"]
        D --> G["64-bit Import Processing"]
        E --> H["ROM Header Processing"]
        
        F --> I["IMAGE_ORDINAL_MASK handling"]
        G --> I
    end
```

Sources: [lib/libpe/hashes.c:413-503](), [lib/libpe/imports.c:124-178]()

## Integration with PE Analysis Pipeline

The hash and import analysis components integrate with the broader libpe ecosystem through the `pe_ctx_t` context structure and caching mechanisms:

### Caching and Context Integration

```mermaid
graph TB
    subgraph "Cached Data Management"
        A["pe_ctx_t"] --> B["cached_data.hash_headers"]
        A --> C["cached_data.hash_sections"]
        A --> D["cached_data.hash_file"]
        A --> E["cached_data.imports"]
        
        B --> F["pe_get_headers_hashes()"]
        C --> G["pe_get_sections_hash()"]
        D --> H["pe_get_file_hash()"]
        E --> I["pe_imports()"]
        
        F --> J["Return Cached or Compute"]
        G --> J
        H --> J
        I --> J
    end
```

Sources: [lib/libpe/hashes.c:241-248](), [lib/libpe/imports.c:302-310]()

## Memory Management

Both hash and import analysis systems implement proper memory management with dedicated deallocation functions:

- `pe_hash_dealloc()` - Frees individual hash structures
- `pe_hash_headers_dealloc()` - Frees header hash collections
- `pe_hash_sections_dealloc()` - Frees section hash arrays
- `pe_imports_dealloc()` - Recursively frees import structures

Sources: [lib/libpe/hashes.c:729-761](), [lib/libpe/imports.c:482-507]()

---

# Page: Resource and Export Analysis

# Resource and Export Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libpe/.github/workflows/ccpp.yml](lib/libpe/.github/workflows/ccpp.yml)
- [lib/libpe/README.md](lib/libpe/README.md)
- [lib/libpe/error.c](lib/libpe/error.c)
- [lib/libpe/exports.c](lib/libpe/exports.c)
- [lib/libpe/include/libpe/context.h](lib/libpe/include/libpe/context.h)
- [lib/libpe/include/libpe/dir_resources.h](lib/libpe/include/libpe/dir_resources.h)
- [lib/libpe/include/libpe/dir_security.h](lib/libpe/include/libpe/dir_security.h)
- [lib/libpe/include/libpe/directories.h](lib/libpe/include/libpe/directories.h)
- [lib/libpe/include/libpe/error.h](lib/libpe/include/libpe/error.h)
- [lib/libpe/include/libpe/exports.h](lib/libpe/include/libpe/exports.h)
- [lib/libpe/resources.c](lib/libpe/resources.c)

</details>



This document covers libpe's capabilities for parsing and analyzing PE file resources and exports. These analysis modules provide structured access to the Resource Table (IMAGE_DIRECTORY_ENTRY_RESOURCE) and Export Table (IMAGE_DIRECTORY_ENTRY_EXPORT) data directories, enabling extraction of embedded resources like icons, strings, and version information, as well as enumeration of exported functions and symbols.

For information about import analysis and dependency parsing, see [Hash and Import Analysis](#3.3). For core PE structure parsing, see [PE Structure Parsing](#3.2).

## Export Analysis Architecture

The export analysis subsystem parses the PE Export Table to extract information about functions and symbols exported by a module. The system is centered around the `pe_exports()` function which returns a structured representation of all exported symbols.

```mermaid
graph TB
    subgraph "Export Analysis Pipeline"
        pe_exports["pe_exports()"] --> pe_directory_by_entry["pe_directory_by_entry()"]
        pe_directory_by_entry --> exp_dir["IMAGE_EXPORT_DIRECTORY"]
        exp_dir --> parse_names["Parse AddressOfNames"]
        exp_dir --> parse_ordinals["Parse AddressOfNameOrdinals"] 
        exp_dir --> parse_functions["Parse AddressOfFunctions"]
        
        parse_names --> pe_exports_t["pe_exports_t"]
        parse_ordinals --> pe_exports_t
        parse_functions --> pe_exports_t
        
        pe_exports_t --> functions_array["pe_exported_function_t[]"]
        functions_array --> ordinal["ordinal"]
        functions_array --> hint["hint"]
        functions_array --> name["name"]
        functions_array --> address["address"]
        functions_array --> fwd_name["fwd_name"]
    end
    
    subgraph "Forward Detection"
        address --> va_check{"RVA in exports section?"}
        va_check -->|Yes| forwarded["Forwarded Function"]
        va_check -->|No| normal["Normal Function"]
        forwarded --> fwd_name
    end
```

Sources: [lib/libpe/exports.c:28-217](), [lib/libpe/include/libpe/exports.h:32-45]()

### Export Data Structures

The export analysis uses several key data structures to represent parsed export information:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `pe_exports_t` | Main container for all export data | `name`, `functions_count`, `functions[]` |
| `pe_exported_function_t` | Individual exported function | `ordinal`, `hint`, `name`, `address`, `fwd_name` |
| `IMAGE_EXPORT_DIRECTORY` | Raw PE export directory | `NumberOfFunctions`, `AddressOfFunctions`, `AddressOfNames` |

The parsing process handles both named exports and ordinal-only exports, correctly mapping between the three parallel arrays (`AddressOfFunctions`, `AddressOfNames`, `AddressOfNameOrdinals`) defined in the PE specification.

Sources: [lib/libpe/include/libpe/exports.h:32-45](), [lib/libpe/include/libpe/directories.h:55-67]()

## Resource Analysis Architecture

The resource analysis subsystem parses the PE Resource Table, which uses a hierarchical tree structure to organize embedded resources. The system builds an in-memory tree representation that can be traversed and searched.

```mermaid
graph TB
    subgraph "Resource Tree Structure"
        pe_resources["pe_resources()"] --> resource_base["pe_resource_base_ptr()"]
        resource_base --> root_node["Root pe_resource_node_t"]
        
        root_node --> type_nodes["Resource Type Nodes"]
        type_nodes --> name_nodes["Resource Name Nodes"] 
        name_nodes --> lang_nodes["Language Nodes"]
        lang_nodes --> data_entries["IMAGE_RESOURCE_DATA_ENTRY"]
        
        subgraph "Node Types"
            LIBPE_RDT_RESOURCE_DIRECTORY["LIBPE_RDT_RESOURCE_DIRECTORY"]
            LIBPE_RDT_DIRECTORY_ENTRY["LIBPE_RDT_DIRECTORY_ENTRY"]
            LIBPE_RDT_DATA_STRING["LIBPE_RDT_DATA_STRING"]
            LIBPE_RDT_DATA_ENTRY["LIBPE_RDT_DATA_ENTRY"]
        end
    end
    
    subgraph "Resource Types"
        RT_CURSOR["RT_CURSOR (1)"]
        RT_BITMAP["RT_BITMAP (2)"]
        RT_ICON["RT_ICON (3)"]
        RT_MENU["RT_MENU (4)"]
        RT_DIALOG["RT_DIALOG (5)"]
        RT_STRING["RT_STRING (6)"]
        RT_VERSION["RT_VERSION (16)"]
        RT_MANIFEST["RT_MANIFEST (24)"]
    end
```

Sources: [lib/libpe/resources.c:575-580](), [lib/libpe/resources.c:35-65](), [lib/libpe/include/libpe/dir_resources.h:36-62]()

### Resource Tree Navigation

The resource parsing system provides several functions for navigating and searching the resource tree:

```mermaid
graph LR
    subgraph "Resource Tree Navigation APIs"
        pe_resource_search_nodes["pe_resource_search_nodes()"] --> search_result["pe_resource_node_search_result_t"]
        pe_resource_find_node_by_type_and_level["pe_resource_find_node_by_type_and_level()"] --> specific_node["pe_resource_node_t*"]
        pe_resource_root_node["pe_resource_root_node()"] --> root["Root Node"]
        pe_resource_last_child_node["pe_resource_last_child_node()"] --> last_child["Last Child Node"]
        
        search_result --> items["search_result_item_t[]"]
        items --> node_ptr["pe_resource_node_t*"]
    end
    
    subgraph "Tree Relationships"
        node["pe_resource_node_t"] --> parentNode["parentNode"]
        node --> childNode["childNode"] 
        node --> nextNode["nextNode"]
        node --> depth["depth"]
        node --> dirLevel["dirLevel"]
    end
```

Sources: [lib/libpe/resources.c:93-115](), [lib/libpe/resources.c:153-175](), [lib/libpe/resources.c:117-133]()

### Resource String Handling

Resources can contain Unicode strings, which are parsed and converted to ASCII using the `pe_resource_parse_string_u()` function:

```mermaid
graph LR
    subgraph "String Processing"
        IMAGE_RESOURCE_DATA_STRING_U["IMAGE_RESOURCE_DATA_STRING_U"] --> Length["Length (uint16_t)"]
        IMAGE_RESOURCE_DATA_STRING_U --> String["String[] (uint16_t[])"]
        
        pe_resource_parse_string_u["pe_resource_parse_string_u()"] --> pe_utils_str_widechar2ascii["pe_utils_str_widechar2ascii()"]
        pe_utils_str_widechar2ascii --> ascii_output["ASCII String Output"]
    end
```

Sources: [lib/libpe/resources.c:195-217](), [lib/libpe/include/libpe/dir_resources.h:98-101]()

## Integration with PE Context

Both resource and export analysis integrate with the main PE context structure through cached data storage, ensuring that parsing is performed only once per PE file:

```mermaid
graph TB
    subgraph "PE Context Integration"
        pe_ctx_t["pe_ctx_t"] --> cached_data["pe_cached_data_t"]
        cached_data --> imports["pe_imports_t*"]
        cached_data --> exports["pe_exports_t*"]
        cached_data --> resources["pe_resources_t*"]
        cached_data --> hash_headers["pe_hash_headers_t*"]
        cached_data --> hash_sections["pe_hash_sections_t*"]
        cached_data --> hash_file["pe_hash_t*"]
        
        exports --> pe_exports_dealloc["pe_exports_dealloc()"]
        resources --> pe_resources_dealloc["pe_resources_dealloc()"]
    end
    
    subgraph "Lifecycle Management"
        pe_exports["pe_exports()"] --> cache_check{"cached_data.exports != NULL?"}
        cache_check -->|Yes| return_cached["Return Cached"]
        cache_check -->|No| parse_new["Parse New"]
        parse_new --> store_cache["Store in Cache"]
    end
```

Sources: [lib/libpe/include/libpe/context.h:66-76](), [lib/libpe/exports.c:28-31](), [lib/libpe/resources.c:608-611]()

## Resource Type Classification

The resource analysis system includes a comprehensive lookup table for standard Windows resource types, enabling proper categorization and file extension mapping:

| Resource Type | Constant | Extension | Description |
|---------------|----------|-----------|-------------|
| Cursor | `RT_CURSOR` (1) | `.cur` | Cursor images |
| Bitmap | `RT_BITMAP` (2) | `.bmp` | Bitmap images |
| Icon | `RT_ICON` (3) | `.ico` | Icon images |
| Menu | `RT_MENU` (4) | `.rc` | Menu resources |
| Dialog | `RT_DIALOG` (5) | `.dlg` | Dialog templates |
| String | `RT_STRING` (6) | `.rc` | String tables |
| Version | `RT_VERSION` (16) | `.rc` | Version information |
| Manifest | `RT_MANIFEST` (24) | `.xml` | Application manifests |

The `pe_resource_entry_info_lookup()` function provides runtime lookup of resource type information based on the resource type identifier.

Sources: [lib/libpe/resources.c:35-65](), [lib/libpe/resources.c:67-79]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [doc/manual/en_us/pev.docbook](doc/manual/en_us/pev.docbook)
- [include/common.h](include/common.h)
- [lib/libpe/Makefile](lib/libpe/Makefile)
- [pev.spec](pev.spec)
- [src/Makefile](src/Makefile)
- [src/plugins/Makefile](src/plugins/Makefile)
- [src/windows/Makefile](src/windows/Makefile)

</details>



## Purpose and Scope

This document describes the hierarchical Makefile-based build system used to compile the readpe PE analysis toolkit across multiple platforms. The build system handles compilation of the core `libpe` library, command-line analysis tools, output format plugins, and platform-specific configurations. For information about the plugin architecture and loading mechanisms, see [Plugin System](#5). For details about cross-platform compatibility features, see [Cross-Platform Support](#4.2).

## Build Architecture Overview

The build system follows a hierarchical structure with the top-level `Makefile` coordinating builds of the library, tools, and plugins:

```mermaid
graph TD
    subgraph "Top Level"
        TopMakefile["Makefile"] --> LibPE["lib/libpe/Makefile"]
        TopMakefile --> SrcMakefile["src/Makefile"]
    end
    
    subgraph "Library Build"
        LibPE --> LibPETargets["libpe.so/dylib/dll"]
        LibPETargets --> LibPEObjs["libpe object files"]
        LibPEObjs --> LibPESrcs["lib/libpe/*.c, lib/libpe/libfuzzy/*.c"]
    end
    
    subgraph "Tools Build"
        SrcMakefile --> ToolTargets["readpe, pehash, pescan, etc."]
        SrcMakefile --> PluginMakefile["src/plugins/Makefile"]
        SrcMakefile --> WindowsMakefile["src/windows/Makefile"]
        
        ToolTargets --> CommonDeps["pev_COMMON_DEPS"]
        CommonDeps --> ConfigObj["config.o"]
        CommonDeps --> PluginsObj["plugins.o"]
        CommonDeps --> OutputObj["output.o"]
        CommonDeps --> MallocObj["malloc_s.o"]
        CommonDeps --> StrlcatObj["compat/strlcat.o"]
    end
    
    subgraph "Plugin Build"
        PluginMakefile --> PluginTargets["csv_plugin, html_plugin, etc."]
        PluginTargets --> PluginObjs["plugin object files"]
    end
    
    subgraph "Platform Detection"
        PlatformOS["PLATFORM_OS := $(shell uname | cut -d_ -f1)"]
        PlatformOS --> LinuxConfig["Linux: .so libraries"]
        PlatformOS --> DarwinConfig["Darwin: .dylib libraries"] 
        PlatformOS --> CygwinConfig["CYGWIN: .dll libraries"]
        PlatformOS --> BSDConfig["*BSD: .so libraries"]
    end
```

Sources: [Makefile:1-28](), [src/Makefile:1-181](), [lib/libpe/Makefile:1-170](), [src/plugins/Makefile:1-102]()

## Top-Level Build Coordination

The root `Makefile` implements a simple delegation pattern that ensures proper build order by building the library first, then the tools:

### Build Sequence

| Build Phase | Target | Implementation |
|-------------|--------|----------------|
| 1. Library | `lib/libpe` | Builds `libpe.so`/`libpe.dylib`/`libpe.dll` |
| 2. Tools | `src` | Builds all command-line tools |
| 3. Plugins | `src/plugins` | Builds output format plugins |
| 4. Windows Tools | `src/windows` | Builds Windows-specific utilities |

### Special Packaging Target

The `zip` target creates Windows distribution packages:

```mermaid
graph LR
    ZipTarget["make zip"] --> WindowsBuild["src/windows build"]
    WindowsBuild --> CreateZipDir["mkdir $(ZIPDIR)"]
    CreateZipDir --> CopyPlugins["copy plugins/*.dll"]
    CopyPlugins --> CopyLibPE["copy libpe.dll"]
    CopyLibPE --> CopyCygwin["copy cygwin1.dll, cygcrypto-3.dll"]
    CopyCygwin --> CopyExes["copy *.exe"]
    CopyExes --> CreateZip["zip -r $(ZIPFILE)"]
```

Sources: [Makefile:7-28]()

## Platform Detection and Configuration

The build system uses runtime platform detection to configure compiler and linker options appropriately:

### Platform Variables

The platform detection mechanism uses shell commands to determine the target environment:

- **PLATFORM_OS**: Extracted via `uname | cut -d_ -f1` [src/Makefile:4]()
- **Supported Platforms**: Linux, Darwin, CYGWIN, NetBSD, FreeBSD, OpenBSD, GNU, GNU/kFreeBSD [lib/libpe/Makefile:95-114]()

### Compiler Configuration

| Variable | Purpose | Example Values |
|----------|---------|---------------|
| `CC` | C compiler | `gcc` (default) |
| `CFLAGS` | Compilation flags | `-O2 -ffast-math -W -Wall -Wextra -std=c99` |
| `LDFLAGS` | Linker flags | `-L$(LIBPE) -lpe -lcrypto -lssl -ldl -lm` |
| `CPPFLAGS` | Preprocessor flags | `-D_GNU_SOURCE -DSHAREDIR="..."` |

### Platform-Specific Adaptations

```mermaid
graph TD
    PlatformCheck{"PLATFORM_OS"} --> Darwin["Darwin (macOS)"]
    PlatformCheck --> Linux["Linux"]
    PlatformCheck --> Cygwin["CYGWIN"]
    PlatformCheck --> BSD["*BSD variants"]
    
    Darwin --> DarwinStrip["STRIP = strip -x"]
    Darwin --> DarwinWarn["CFLAGS += -Wno-deprecated-declarations"]
    Darwin --> DarwinLib["libpe.dylib with install_name"]
    
    Linux --> LinuxStrip["STRIP = strip --strip-unneeded"]
    Linux --> LinuxLib["libpe.so with soname"]
    
    Cygwin --> CygwinDefs["CPPFLAGS += -D_XOPEN_SOURCE=600"]
    Cygwin --> CygwinLib["libpe.dll"]
    
    BSD --> BSDLib["libpe.so with soname"]
```

Sources: [src/Makefile:47-71](), [lib/libpe/Makefile:43-114]()

## Build Target Dependencies

The build system defines explicit dependencies between tools, common objects, and external libraries:

### Tool Build Dependencies

```mermaid
graph TD
    subgraph "Tool Executables"
        readpe["readpe"]
        pehash["pehash"] 
        pescan["pescan"]
        pesec["pesec"]
        pedis["pedis"]
        pestr["pestr"]
        peres["peres"]
        pepack["pepack"]
        rva2ofs["rva2ofs"]
        ofs2rva["ofs2rva"]
        peldd["peldd"]
    end
    
    subgraph "Common Dependencies (pev_COMMON_DEPS)"
        config_o["config.o"]
        dylib_o["dylib.o"]
        malloc_s_o["malloc_s.o"]
        plugins_o["plugins.o"]
        output_plugin_o["output_plugin.o"]
        output_o["output.o"]
        pev_api_o["pev_api.o"]
        strlcat_o["compat/strlcat.o"]
    end
    
    subgraph "External Libraries"
        libpe["libpe (L$(LIBPE) -lpe)"]
        openssl["OpenSSL (-lcrypto -lssl)"]
        libudis86["libudis86 (embedded)"]
        systemlibs["-ldl -lm"]
    end
    
    readpe --> config_o
    readpe --> plugins_o
    readpe --> output_o
    readpe --> libpe
    
    pehash --> config_o
    pehash --> openssl
    pehash --> libpe
    
    pesec --> openssl
    pesec --> libpe
    
    pedis --> libudis86
    pedis --> libpe
    
    pescan --> systemlibs
    pescan --> libpe
    
    config_o --> libpe
    plugins_o --> libpe
    output_o --> libpe
```

### Special Build Requirements

| Tool | Additional Dependencies | Notes |
|------|------------------------|-------|
| `pedis` | `libudis86`, `-DHAVE_STRING_H` | Embeds disassembler source |
| `pesec` | `-lcrypto` | Extra OpenSSL crypto functions |
| `pescan` | `-lm` | Math library for calculations |

Sources: [src/Makefile:87-142]()

## Directory Structure and Installation

The build system follows GNU Makefile conventions for installation directories:

### Directory Variables

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `prefix` | `/usr/local` | Installation prefix |
| `bindir` | `$(prefix)/bin` | Executable programs |
| `libdir` | `$(prefix)/lib` | Libraries |
| `pluginsdir` | `$(libdir)/pev/plugins` | Output format plugins |
| `mandir` | `$(prefix)/share/man` | Manual pages |
| `docdir` | `$(prefix)/share/doc/pev` | Documentation |

### Installation Process

```mermaid
graph TD
    InstallTarget["make install"] --> InstallDirs["installdirs"]
    InstallDirs --> InstallProgs["Install executables to bindir"]
    InstallProgs --> InstallMans["Compress and install man pages"]
    InstallMans --> InstallData["Install userdb.txt to SHAREDIR"]
    InstallData --> InstallPlugins["Install plugins to pluginsdir"]
    
    InstallLibPE["libpe install"] --> LibInstall["Install versioned library"]
    LibInstall --> LibSymlinks["Create symlinks (.so/.dylib)"]
    
    subgraph "Platform-Specific Library Installation"
        LinuxInst["Linux: libpe.so.VERSION + symlinks"]
        DarwinInst["Darwin: libpe.VERSION.dylib + symlinks"] 
        CygwinInst["CYGWIN: libpe.dll (TODO)"]
    end
```

Sources: [src/Makefile:149-175](), [lib/libpe/Makefile:120-162]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [doc/manual/en_us/pev.docbook](doc/manual/en_us/pev.docbook)
- [include/common.h](include/common.h)
- [lib/libpe/Makefile](lib/libpe/Makefile)
- [pev.spec](pev.spec)
- [src/Makefile](src/Makefile)
- [src/plugins/Makefile](src/plugins/Makefile)
- [src/windows/Makefile](src/windows/Makefile)

</details>



This document details the main build targets, dependencies, and compilation process for the readpe PE analysis toolkit. It covers the hierarchical Makefile structure, library dependencies, platform-specific configurations, and installation procedures. For information about cross-platform build variations, see [Cross-Platform Support](#4.2).

## Build System Architecture

The readpe toolkit uses a hierarchical GNU make-based build system with three primary levels: the top-level coordinator, the core library builder, and the tools/plugins builders.

### Build Hierarchy

```mermaid
graph TD
    root["Makefile<br/>(root)"] --> libpe_build["lib/libpe/Makefile<br/>(libpe library)"]
    root --> src_build["src/Makefile<br/>(tools & plugins)"]
    
    src_build --> tools["Core Tools Build<br/>PROGS variable"]
    src_build --> plugins_build["src/plugins/Makefile<br/>(output plugins)"]
    src_build --> windows_build["src/windows/Makefile<br/>(Windows tools)"]
    
    tools --> readpe_target["readpe target"]
    tools --> pehash_target["pehash target"] 
    tools --> pescan_target["pescan target"]
    tools --> pesec_target["pesec target"]
    tools --> pedis_target["pedis target"]
    tools --> pestr_target["pestr target"]
    tools --> peres_target["peres target"]
    tools --> pepack_target["pepack target"]
    tools --> rva2ofs_target["rva2ofs target"]
    tools --> ofs2rva_target["ofs2rva target"]
    tools --> peldd_target["peldd target"]
    
    plugins_build --> csv_plugin["csv plugin"]
    plugins_build --> html_plugin["html plugin"]
    plugins_build --> text_plugin["text plugin"]
    plugins_build --> xml_plugin["xml plugin"]
    plugins_build --> json_plugin["json plugin"]
    
    libpe_build --> libpe_so["libpe.so<br/>(Linux)"]
    libpe_build --> libpe_dylib["libpe.dylib<br/>(macOS)"]
    libpe_build --> libpe_dll["libpe.dll<br/>(Windows)"]
```

**Sources:** [Makefile:1-28](), [src/Makefile:75-104](), [lib/libpe/Makefile:94-114](), [src/plugins/Makefile:6-40]()

The root Makefile serves as a coordinator that delegates to subsystem Makefiles. It defines the version number and coordinates builds using a pattern rule that forwards all targets to both the libpe and source directories.

### Build Flow and Dependencies

```mermaid
graph LR
    subgraph "Dependency Chain"
        A["External Libraries<br/>OpenSSL, libudis86"] --> B["libpe Library<br/>LIBPE variable"]
        B --> C["Common Dependencies<br/>pev_COMMON_DEPS"]
        C --> D["Individual Tools<br/>PROGS targets"]
        C --> E["Plugin Binaries<br/>PLUGINS targets"]
    end
    
    subgraph "Build Artifacts"
        F["pev_BUILDDIR/build"] --> G["Tool Executables"]
        F --> H["Plugin Libraries"] 
        F --> I["Object Files<br/>pev_OBJS"]
    end
    
    D --> G
    E --> H
    B --> I
```

**Sources:** [src/Makefile:87-95](), [src/Makefile:55](), [src/Makefile:82-85]()

## Main Build Targets

### Core Analysis Tools

The primary executables are defined in the `PROGS` variable and built as individual targets:

| Tool | Purpose | Special Dependencies |
|------|---------|---------------------|
| `readpe` | PE header parser | None |
| `pehash` | Hash calculator | None |
| `pescan` | Security scanner | libm (`-lm`) |
| `pesec` | Security features | libcrypto (`-lcrypto`) |
| `pedis` | Disassembler | libudis86, string.h |
| `pestr` | String extractor | None |
| `peres` | Resource analyzer | None |
| `pepack` | Packer detector | None |
| `rva2ofs` | Address converter | None |
| `ofs2rva` | Address converter | None |
| `peldd` | Library dependencies | None |

**Sources:** [src/Makefile:75](), [src/Makefile:106-141]()

Each tool follows a consistent build pattern using the `pev_COMMON_DEPS` dependencies and tool-specific source files. For example, the `pesec` tool includes additional cryptography linking: [src/Makefile:127-129]().

### Library Targets

The `libpe` library is built with platform-specific naming and linking:

```mermaid
graph TD
    libpe_sources["libpe_SRCS<br/>Source files"] --> libpe_objs["libpe_OBJS<br/>Object files"]
    libpe_objs --> platform_check{Platform Check<br/>PLATFORM_OS}
    
    platform_check -->|Linux| linux_so["libpe.so<br/>-soname,libpe.so.1"]
    platform_check -->|Darwin| macos_dylib["libpe.dylib<br/>-install_name"]
    platform_check -->|CYGWIN| windows_dll["libpe.dll<br/>shared"]
    platform_check -->|BSD| bsd_so["libpe.so<br/>-soname,libpe.so.1"]
```

**Sources:** [lib/libpe/Makefile:94-114](), [lib/libpe/Makefile:68-73]()

### Plugin Targets

Output format plugins are built as shared libraries with platform-specific extensions:

```mermaid
graph LR
    plugin_sources["Plugin Sources<br/>csv.c, html.c, text.c, xml.c, json.c"] --> plugin_objects["Plugin Objects<br/>plugins_BUILDDIR"]
    plugin_objects --> platform_specific{Platform Specific<br/>Linking}
    
    platform_specific -->|Linux/BSD| so_files[".so files<br/>-soname"]
    platform_specific -->|Darwin| dylib_files[".dylib files<br/>-bundle"]
    platform_specific -->|CYGWIN| dll_files[".dll files<br/>-shared"]
```

**Sources:** [src/plugins/Makefile:6](), [src/plugins/Makefile:57-76]()

## Dependencies and Libraries

### External Dependencies

The build system requires several external libraries configured through `LDFLAGS`:

| Library | Purpose | Makefile Variable |
|---------|---------|------------------|
| OpenSSL (`-lssl -lcrypto`) | Cryptographic functions | `LDFLAGS` |
| libm (`-lm`) | Math functions | Tool-specific |
| libdl (`-ldl`) | Dynamic loading | `LDFLAGS` |
| libudis86 | x86 disassembly | `LIBUDIS86` |

**Sources:** [src/Makefile:55](), [src/Makefile:79]()

### Internal Dependencies

The common dependencies shared across all tools are defined in `pev_COMMON_DEPS`:

```c
pev_COMMON_DEPS = \
    $(pev_BUILDDIR)/compat/strlcat.o \
    $(pev_BUILDDIR)/config.o \
    $(pev_BUILDDIR)/dylib.o \
    $(pev_BUILDDIR)/malloc_s.o \
    $(pev_BUILDDIR)/plugins.o \
    $(pev_BUILDDIR)/output_plugin.o \
    $(pev_BUILDDIR)/output.o \
    $(pev_BUILDDIR)/pev_api.o
```

**Sources:** [src/Makefile:87-95]()

### Compiler Configuration

Standard compiler flags are configured for consistency across the toolkit:

| Flag Category | Configuration | Purpose |
|---------------|---------------|---------|
| `CFLAGS` | `-O2 -ffast-math -W -Wall -Wextra -std=c99 -pedantic` | Optimization and warnings |
| `CPPFLAGS` | `-D_GNU_SOURCE -DSHAREDIR -DPLUGINSDIR` | Feature macros and paths |
| `LDFLAGS` | `-L$(LIBPE) -lpe -lcrypto -lssl -ldl -lm` | Library linking |

**Sources:** [src/Makefile:55-56](), [src/Makefile:59-62]()

## Installation and Directory Structure

### Installation Paths

The build system follows GNU Makefile conventions for installation directories:

```mermaid
graph TD
    prefix["/usr/local<br/>prefix"] --> exec_prefix["exec_prefix"]
    prefix --> datarootdir["datarootdir"]
    
    exec_prefix --> bindir["bindir<br/>/usr/local/bin"]
    exec_prefix --> libdir["libdir<br/>/usr/local/lib"]
    
    datarootdir --> docdir["docdir<br/>/usr/local/share/doc/pev"]
    datarootdir --> mandir["mandir<br/>/usr/local/share/man"]
    
    libdir --> pluginsdir["pluginsdir<br/>/usr/local/lib/pev/plugins"]
    
    bindir --> progs_install["Tool Executables"]
    libdir --> libpe_install["libpe Library"]
    pluginsdir --> plugins_install["Output Plugins"]
    mandir --> man_install["Manual Pages"]
```

**Sources:** [src/Makefile:8-32](), [src/Makefile:149-158]()

### Installation Process

The installation targets create the directory structure and copy files with appropriate permissions:

1. **`installdirs`**: Creates required directories [src/Makefile:163-167]()
2. **`install`**: Installs executables, libraries, and data files [src/Makefile:149-158]()
3. **`install-strip`**: Strips debug symbols during installation [src/Makefile:160-161]()

The installation process handles manual page compression and plugin installation through recursive make calls to the plugins subdirectory.

**Sources:** [src/Makefile:149-175](), [src/plugins/Makefile:87-101]()

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [doc/manual/en_us/pev.docbook](doc/manual/en_us/pev.docbook)
- [include/common.h](include/common.h)
- [lib/libpe/Makefile](lib/libpe/Makefile)
- [pev.spec](pev.spec)
- [src/Makefile](src/Makefile)
- [src/plugins/Makefile](src/plugins/Makefile)
- [src/windows/Makefile](src/windows/Makefile)

</details>



This document covers the cross-platform build system and compatibility layer that enables the readpe PE analysis toolkit to compile and run on multiple operating systems. The build system automatically detects the target platform and applies appropriate compiler flags, linker options, and library formats.

For information about the overall build configuration and dependencies, see [Build Configuration](#4.1). For details about plugin architecture across platforms, see [Plugin Architecture](#5.1).

## Platform Detection System

The readpe toolkit uses a unified platform detection mechanism that identifies the target operating system at build time. Platform detection is performed using the `uname` command with post-processing to handle edge cases.

```mermaid
graph TD
    A["uname command"] --> B["cut -d_ -f1"]
    B --> C{Platform Detection}
    C --> D["Linux"]
    C --> E["Darwin (macOS)"]
    C --> F["CYGWIN (Windows)"]
    C --> G["NetBSD"]
    C --> H["FreeBSD"]
    C --> I["OpenBSD"]
    C --> J["GNU"]
    C --> K["GNU/kFreeBSD"]
    
    D --> L["PLATFORM_OS=Linux"]
    E --> M["PLATFORM_OS=Darwin"]
    F --> N["PLATFORM_OS=CYGWIN"]
    G --> O["PLATFORM_OS=NetBSD"]
    H --> P["PLATFORM_OS=FreeBSD"]
    I --> Q["PLATFORM_OS=OpenBSD"]
    J --> R["PLATFORM_OS=GNU"]
    K --> S["PLATFORM_OS=GNU/kFreeBSD"]
    
    L --> T["Platform-specific configuration"]
    M --> T
    N --> T
    O --> T
    P --> T
    Q --> T
    R --> T
    S --> T
```

The core detection logic uses a shell command that handles Cygwin's extended platform strings by extracting only the base platform name:

| Platform | Detection Output | Build Behavior |
|----------|------------------|----------------|
| Linux | `Linux` | Standard Unix shared libraries (`.so`) |
| macOS | `Darwin` | Dynamic libraries (`.dylib`) with special linking |
| Windows | `CYGWIN` | DLL creation with Windows-specific flags |
| BSD variants | `NetBSD`, `FreeBSD`, `OpenBSD` | Unix shared libraries with BSD-specific options |
| GNU variants | `GNU`, `GNU/kFreeBSD` | Linux-compatible build with GNU-specific handling |

Sources: [src/Makefile:3-4](), [lib/libpe/Makefile:3-4]()

## Supported Platform Matrix

The toolkit provides comprehensive support across Unix-like operating systems and Windows through Cygwin. Each platform receives tailored build configurations optimized for its specific requirements.

### Core Library Platform Support

```mermaid
graph LR
    subgraph "libpe Shared Library"
        A["libpe.c"] --> B{Platform Detection}
        
        B --> C["Linux: libpe.so"]
        B --> D["macOS: libpe.dylib"]
        B --> E["Windows: libpe.dll"]
        B --> F["BSD: libpe.so"]
        
        C --> G["Standard soname versioning"]
        D --> H["Dynamic library versioning"]
        E --> I["DLL without versioning"]
        F --> G
    end
    
    subgraph "Platform-Specific Flags"
        J["Linux"] --> K["Wl,-soname,libpe.so.1"]
        L["Darwin"] --> M["headerpad_max_install_names -dynamiclib"]
        N["CYGWIN"] --> O["shared -o libpe.dll"]
        P["BSD"] --> K
    end
```

### Analysis Tools Cross-Platform Compatibility

All analysis tools (`readpe`, `pehash`, `pescan`, `pesec`, `pedis`, `pestr`, `peres`, `pepack`, `rva2ofs`, `ofs2rva`, `peldd`) inherit platform support through the shared build system and libpe dependency.

Sources: [lib/libpe/Makefile:95-114](), [src/Makefile:75]()

## Platform-Specific Build Configurations

The build system applies different compiler flags, preprocessor definitions, and linker options based on the detected platform to ensure optimal compatibility and performance.

### Compiler and Preprocessor Flags

```mermaid
graph TD
    A["Base CFLAGS"] --> B["Platform Detection"]
    
    B --> C{Darwin}
    B --> D{CYGWIN}
    B --> E{Other Unix}
    
    C --> F["Add: -Wno-deprecated-declarations"]
    D --> G["Add: -D_XOPEN_SOURCE=600"]
    E --> H["Standard Unix flags"]
    
    F --> I["OpenSSL deprecation handling"]
    G --> J["POSIX compatibility"]
    H --> K["Standard compliance"]
    
    subgraph "Common Flags"
        L["-O2 -ffast-math"]
        M["-W -Wall -Wextra"]
        N["-std=c99 -pedantic"]
        O["-D_GNU_SOURCE"]
    end
```

| Platform | Special Flags | Purpose |
|----------|---------------|---------|
| Darwin | `-Wno-deprecated-declarations` | Suppress OpenSSL deprecation warnings on macOS |
| CYGWIN | `-D_XOPEN_SOURCE=600` | Enable POSIX.1-2001 compatibility |
| All Unix | `-D_GNU_SOURCE` | Enable GNU extensions |
| All | `-fPIC` | Position-independent code for shared libraries |

### Strip Utility Platform Differences

The build system handles different strip utility behaviors across platforms:

| Platform | Strip Command | Purpose |
|----------|---------------|---------|
| Darwin | `strip -x` | Preserve local symbols on macOS |
| Other Unix | `strip --strip-unneeded` | Remove unnecessary symbols |

Sources: [src/Makefile:47-51](), [src/Makefile:64-71](), [lib/libpe/Makefile:43-47]()

## Shared Library Handling

Each platform requires different approaches to creating and installing shared libraries, with distinct file extensions, linking flags, and versioning schemes.

### Library Creation Process

```mermaid
graph TD
    A["libpe object files"] --> B{Platform Check}
    
    B --> C["Linux/BSD"]
    B --> D["Darwin"]
    B --> E["CYGWIN"]
    
    C --> F["shared -Wl,-soname,libpe.so.1"]
    D --> G["dynamiclib with install_name"]
    E --> H["shared -o libpe.dll"]
    
    F --> I["libpe.so"]
    G --> J["libpe.dylib"]
    H --> K["libpe.dll"]
    
    subgraph "Installation"
        I --> L["Symlink: libpe.so.1 → libpe.so.VERSION"]
        J --> M["Symlink: libpe.dylib → libpe.VERSION.dylib"]
        K --> N["Direct installation"]
    end
```

### Platform-Specific Library Installation

| Platform | Library File | Version Symlinks | Installation Path |
|----------|--------------|------------------|-------------------|
| Linux/BSD | `libpe.so.VERSION` | `libpe.so`, `libpe.so.1` | `$(libdir)` |
| Darwin | `libpe.VERSION.dylib` | `libpe.dylib`, `libpe.1.dylib` | `$(libdir)` |
| CYGWIN | `libpe.dll` | None | Not implemented |

The Darwin platform requires special handling for dynamic library paths and compatibility versioning:

- Uses `headerpad_max_install_names` for flexible library path modification
- Sets `install_name` to the final installation path
- Includes current and compatibility version information

Sources: [lib/libpe/Makefile:95-114](), [lib/libpe/Makefile:121-151]()

## Plugin System Cross-Platform Support

The plugin system creates platform-appropriate shared objects that can be dynamically loaded by the core applications. Each platform requires different linking approaches for plugin creation.

### Plugin Library Creation

```mermaid
graph TD
    A["Plugin source files"] --> B["Platform-specific compilation"]
    
    B --> C{Platform Detection}
    
    C --> D["Linux/BSD/GNU"]
    C --> E["Darwin"]
    C --> F["CYGWIN"]
    
    D --> G["shared -Wl,-soname,plugin.so.1"]
    E --> H["bundle -undefined dynamic_lookup"]
    F --> I["shared -o plugin.dll"]
    
    G --> J["plugin.so"]
    H --> K["plugin.dylib"]
    I --> L["plugin.dll"]
    
    subgraph "Plugin Types"
        M["csv_plugin"]
        N["html_plugin"]
        O["text_plugin"]
        P["xml_plugin"]
        Q["json_plugin"]
    end
    
    J --> M
    K --> M
    L --> M
```

### Plugin Platform Differences

| Platform | Plugin Extension | Linking Method | Special Flags |
|----------|------------------|----------------|---------------|
| Linux/BSD/GNU | `.so` | Shared library with soname | `-Wl,-soname,plugin.so.1` |
| Darwin | `.dylib` | Bundle with dynamic lookup | `-bundle -undefined dynamic_lookup -fno-common` |
| CYGWIN | `.dll` | Shared library | Standard shared linking |

The Darwin platform uses a bundle approach rather than a traditional shared library, allowing plugins to resolve symbols dynamically from the loading application.

Sources: [src/plugins/Makefile:58-76](), [src/plugins/Makefile:6]()

## Installation and Directory Structure

The cross-platform installation system follows Unix filesystem hierarchy standards with platform-specific adaptations for library installation and plugin directory placement.

### Installation Directory Variables

```mermaid
graph TD
    A["Installation Prefix"] --> B["prefix=/usr/local"]
    B --> C["exec_prefix=$(prefix)"]
    
    C --> D["bindir=$(exec_prefix)/bin"]
    C --> E["libdir=$(exec_prefix)/lib"]
    C --> F["includedir=$(prefix)/include"]
    
    E --> G["pluginsdir=$(libdir)/pev/plugins"]
    
    D --> H["Analysis Tools"]
    E --> I["libpe shared library"]
    G --> J["Output format plugins"]
    
    subgraph "Platform Differences"
        K["Unix: Standard paths"]
        L["CYGWIN: Windows-compatible paths"]
    end
```

### Cross-Platform Installation Process

The installation process handles platform-specific requirements for binary installation, library linking, and manual page compression:

| Component | Installation Method | Platform Variations |
|-----------|-------------------|-------------------|
| Binaries | `INSTALL_PROGRAM` | Optional stripping with platform-specific strip |
| Libraries | `INSTALL_DATA` with symlinks | Different symlink patterns per platform |
| Plugins | `INSTALL_PROGRAM` with execute permissions | Platform-appropriate file extensions |
| Documentation | gzip compression | Conditional installation based on file existence |

Sources: [src/Makefile:149-158](), [src/Makefile:17-32]()

## Windows-Specific Components

The toolkit includes Windows-specific utilities and packaging support through the Cygwin environment, enabling native Windows deployment while maintaining Unix-like build processes.

### Windows Packaging System

```mermaid
graph TD
    A["Cygwin Build Environment"] --> B["Windows-specific targets"]
    
    B --> C["cpload.exe compilation"]
    B --> D["ZIP package creation"]
    
    D --> E["Collect binaries"]
    D --> F["Collect dependencies"]
    D --> G["Create configuration"]
    
    E --> H["*.exe from build/"]
    F --> I["cygwin1.dll, cygcrypto-3.dll, cygz.dll"]
    F --> J["libpe.dll"]
    F --> K["plugin DLLs"]
    G --> L["pev.conf with plugins_dir=plugins"]
    
    H --> M["readpe-VERSION-win.zip"]
    I --> M
    J --> M
    K --> M
    L --> M
```

The Windows packaging process automatically collects all required dependencies and creates a self-contained ZIP archive suitable for Windows deployment.

Sources: [Makefile:12-27](), [src/windows/Makefile:1-8]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/config.h](include/config.h)
- [include/pev_api.h](include/pev_api.h)
- [include/plugin.h](include/plugin.h)
- [include/plugins.h](include/plugins.h)
- [src/config.c](src/config.c)
- [src/dylib.c](src/dylib.c)
- [src/output.c](src/output.c)
- [src/output_plugin.c](src/output_plugin.c)
- [src/pev_api.c](src/pev_api.c)
- [src/plugins.c](src/plugins.c)

</details>



The Plugin System provides an extensible architecture for adding new output formats and extending functionality in the readpe PE analysis toolkit. The system enables dynamic loading of shared libraries that implement specific interfaces, primarily focused on output format plugins that convert analysis results into different formats (text, CSV, XML, HTML, JSON).

For information about the core analysis tools that use this plugin system, see [Core PE Analysis Tools](#2). For details about the build system that compiles plugins, see [Build System](#4).

## Plugin Architecture Overview

The plugin system consists of several interconnected components that handle discovery, loading, initialization, and lifecycle management of plugins.

```mermaid
graph TB
    subgraph "Configuration System"
        config_t["pev_config_t"]
        plugins_path["plugins_path"]
    end
    
    subgraph "Plugin Management"
        plugins_load["plugins_load()"]
        plugins_load_all["plugins_load_all()"]
        plugins_unload_all["plugins_unload_all()"]
        plugin_entry["plugins_entry_t"]
    end
    
    subgraph "Dynamic Library Interface"
        dylib_load["dylib_load()"]
        dylib_get_symbol["dylib_get_symbol()"]
        dylib_unload["dylib_unload()"]
        dylib_t["dylib_t"]
    end
    
    subgraph "Plugin API Contract"
        plugin_loaded["plugin_loaded()"]
        plugin_initialize["plugin_initialize()"]
        plugin_shutdown["plugin_shutdown()"]
        plugin_unloaded["plugin_unloaded()"]
    end
    
    subgraph "Core API Provider"
        pev_api_t["pev_api_t"]
        output_plugin_api["output_plugin_api_t"]
        pev_api_ptr["pev_api_ptr()"]
    end
    
    subgraph "Output Format Registry"
        format_t["format_t"]
        output_plugin_register_format["output_plugin_register_format()"]
        g_registered_formats["g_registered_formats"]
    end
    
    config_t --> plugins_path
    plugins_path --> plugins_load_all
    plugins_load_all --> plugins_load
    plugins_load --> dylib_load
    dylib_load --> dylib_t
    plugins_load --> dylib_get_symbol
    dylib_get_symbol --> plugin_initialize
    dylib_get_symbol --> plugin_shutdown
    plugin_initialize --> pev_api_ptr
    pev_api_ptr --> pev_api_t
    pev_api_t --> output_plugin_api
    output_plugin_api --> output_plugin_register_format
    output_plugin_register_format --> g_registered_formats
    g_registered_formats --> format_t
    plugins_unload_all --> plugin_shutdown
    plugin_shutdown --> dylib_unload
```

**Plugin Discovery and Loading Flow**

Sources: [src/plugins.c:61-117](), [src/config.c:148-178](), [include/plugins.h:45-48]()

## Plugin Loading Mechanism

The plugin loading system discovers and loads dynamic libraries from configured directories, resolving required symbols and managing the plugin lifecycle.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PM as "plugins_load_all()"
    participant PL as "plugins_load()"
    participant DL as "dylib_load()"
    participant Plugin as "Plugin Library"
    participant API as "pev_api_ptr()"
    
    App->>PM: plugins_load_all(config)
    PM->>PM: plugins_load_all_from_directory()
    loop "For each .so/.dylib/.dll file"
        PM->>PL: plugins_load(path)
        PL->>DL: dylib_load(library, path)
        DL-->>PL: Success/Failure
        PL->>DL: dylib_get_symbol("plugin_initialize")
        DL-->>PL: function pointer
        PL->>DL: dylib_get_symbol("plugin_shutdown") 
        DL-->>PL: function pointer
        PL->>Plugin: plugin_loaded() [optional]
        Plugin-->>PL: status
        PL->>API: pev_api_ptr()
        API-->>PL: pev_api_t*
        PL->>Plugin: plugin_initialize(api)
        Plugin-->>PL: status
        Note over PL: Add to g_loaded_plugins
    end
```

**Symbol Resolution and Validation**

The plugin loader performs symbol resolution to ensure plugins implement the required interface:

| Symbol | Required | Purpose |
|--------|----------|---------|
| `plugin_loaded` | No | Called after library loading |
| `plugin_initialize` | Yes | Plugin initialization with API |
| `plugin_shutdown` | Yes | Plugin cleanup |
| `plugin_unloaded` | No | Called before library unloading |

Sources: [src/plugins.c:83-94](), [src/dylib.c:84-95](), [include/plugin.h:47-50]()

## Plugin API Contract

Plugins must implement a standardized interface and receive a `pev_api_t` structure containing function pointers to interact with the core system.

```mermaid
classDiagram
    class pev_api_t {
        +output_plugin_api_t* output
    }
    
    class output_plugin_api_t {
        +output_cmdline()
        +output_plugin_register_format()
        +output_plugin_unregister_format()
        +escape_count_chars_ex()
        +escape_ex()
        +escape_ex_quoted()
        +escape()
        +escape_quoted()
    }
    
    class Plugin_Interface {
        <<interface>>
        +plugin_loaded() int
        +plugin_initialize(pev_api_t*) int
        +plugin_shutdown() void
        +plugin_unloaded() void
    }
    
    class format_t {
        +format_id_t id
        +char* name
        +output_fn_t output_fn
        +entity_table_t entities_table
    }
    
    pev_api_t --> output_plugin_api_t
    Plugin_Interface --> pev_api_t : receives
    output_plugin_api_t --> format_t : registers
```

**API Structure Definition**

The `pev_api_t` structure provides plugins with access to core functionality:

- **Output API**: String escaping, format registration, and output management
- **Command Line Access**: Access to the original command line that invoked the tool

Sources: [include/pev_api.h:45-47](), [src/pev_api.c:42-54](), [src/output_plugin.c:170-182]()

## Output Format Plugin Architecture

Output format plugins register themselves with the output system to handle specific output formats like CSV, XML, HTML, and JSON.

```mermaid
graph TB
    subgraph "Output System Core"
        output_init["output_init()"]
        output_set_format["output_set_format()"]
        output_keyval["output_keyval()"]
        g_format["g_format (current)"]
        g_registered_formats["g_registered_formats (SLIST)"]
    end
    
    subgraph "Format Registry"
        format_entry_t["format_entry_t"]
        format_t["format_t"]
        _lookup_format_by_id["_lookup_format_by_id()"]
        output_plugin_register_format["output_plugin_register_format()"]
    end
    
    subgraph "Plugin Registration Flow"
        plugin_initialize["plugin_initialize()"]
        register_call["Register format_t"]
        output_fn["output_fn callback"]
    end
    
    subgraph "Output Processing"
        output_type_e["output_type_e"]
        output_scope_t["output_scope_t"]
        entities_table["entities_table_t"]
        escape_functions["escape_*() functions"]
    end
    
    plugin_initialize --> register_call
    register_call --> output_plugin_register_format
    output_plugin_register_format --> format_entry_t
    format_entry_t --> g_registered_formats
    format_entry_t --> format_t
    format_t --> output_fn
    format_t --> entities_table
    output_keyval --> g_format
    g_format --> output_fn
    output_fn --> escape_functions
    _lookup_format_by_id --> g_registered_formats
    output_set_format --> _lookup_format_by_id
```

**Format Structure Components**

Each output format plugin registers a `format_t` structure containing:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `format_id_t` | Unique format identifier |
| `name` | `char*` | Format name for CLI selection |
| `output_fn` | `output_fn_t` | Callback for processing output |
| `entities_table` | `entity_table_t` | Character escape mappings |

Sources: [src/output.c:100-111](), [src/output.c:59-64](), [include/output_plugin.h]()

## Plugin Configuration and Discovery

The plugin system uses configuration files and environment settings to determine plugin locations and loading behavior.

```mermaid
graph TB
    subgraph "Configuration Sources"
        default_config["DEFAULT_CONFIG_FILENAME"]
        home_config["~/.config/pev/pev.conf"]
        plugins_dir_config["plugins_dir setting"]
    end
    
    subgraph "Default Paths"
        pluginsdir_macro["PLUGINSDIR macro"]
        platform_defaults["Platform-specific defaults"]
        cygwin_local[".\\plugins (Cygwin)"]
        unix_system["/usr/local/lib/pev/plugins"]
    end
    
    subgraph "Discovery Process"
        pev_load_config["pev_load_config()"]
        plugins_load_all_from_directory["plugins_load_all_from_directory()"]
        readdir["readdir() scanning"]
        file_extension_check["Extension filtering"]
    end
    
    subgraph "Platform Extensions"
        linux_so[".so (Linux/BSD)"]
        macos_dylib[".dylib (macOS)"]
        windows_dll[".dll (Cygwin)"]
    end
    
    default_config --> pev_load_config
    home_config --> pev_load_config
    pev_load_config --> plugins_dir_config
    plugins_dir_config --> plugins_load_all_from_directory
    pluginsdir_macro --> platform_defaults
    platform_defaults --> plugins_load_all_from_directory
    plugins_load_all_from_directory --> readdir
    readdir --> file_extension_check
    file_extension_check --> linux_so
    file_extension_check --> macos_dylib
    file_extension_check --> windows_dll
```

**Configuration Resolution Order**

1. Current directory: `pev.conf`
2. User home: `~/.config/pev/pev.conf`
3. Default fallback: `PLUGINSDIR` compile-time macro

**Platform-Specific Library Extensions**

The plugin discovery process filters files based on platform-specific shared library extensions:

- **Linux/BSD**: `.so` files [src/plugins.c:185]()
- **macOS**: `.dylib` files [src/plugins.c:187]()
- **Windows/Cygwin**: `.dll` files [src/plugins.c:189]()

Sources: [src/config.c:51-58](), [src/config.c:148-178](), [src/plugins.c:142-220]()

## Plugin Lifecycle Management

The plugin system manages the complete lifecycle from loading through unloading, ensuring proper cleanup and resource management.

```mermaid
stateDiagram-v2
    [*] --> Discovered: "File found in plugins directory"
    Discovered --> Loading: "plugins_load()"
    Loading --> SymbolResolution: "dylib_get_symbol()"
    SymbolResolution --> ValidationFailed: "Required symbols missing"
    SymbolResolution --> Loaded: "All symbols found"
    Loaded --> LoadCallback: "plugin_loaded() [optional]"
    LoadCallback --> LoadFailed: "Callback returns < 0"
    LoadCallback --> Initializing: "Callback success"
    Loaded --> Initializing: "No load callback"
    Initializing --> InitCallback: "plugin_initialize(api)"
    InitCallback --> InitFailed: "Callback returns < 0"
    InitCallback --> Active: "Initialization success"
    Active --> Shutting: "plugins_unload_all()"
    Shutting --> ShutdownCallback: "plugin_shutdown()"
    ShutdownCallback --> UnloadCallback: "plugin_unloaded() [optional]"
    UnloadCallback --> LibraryUnload: "dylib_unload()"
    ShutdownCallback --> LibraryUnload: "No unload callback"
    LibraryUnload --> [*]: "Plugin fully unloaded"
    
    ValidationFailed --> [*]: "Plugin rejected"
    LoadFailed --> [*]: "Plugin rejected"
    InitFailed --> [*]: "Plugin rejected"
```

**Error Handling and Cleanup**

The plugin system implements comprehensive error handling at each lifecycle stage:

| Stage | Error Condition | Cleanup Action |
|-------|-----------------|----------------|
| Symbol Resolution | Missing required symbols | `dylib_unload()`, free entry |
| Load Callback | Returns negative value | `dylib_unload()`, free entry |
| Initialization | Returns negative value | `dylib_unload()`, free entry |
| Shutdown | Any stage failure | Continue with remaining plugins |

**Plugin Entry Management**

Each loaded plugin is tracked in a `plugins_entry_t` structure containing:
- Dynamic library handle (`dylib_t`)
- Function pointers to plugin callbacks
- Linked list linkage for the global plugin registry

Sources: [src/plugins.c:50-57](), [src/plugins.c:119-133](), [src/plugins.c:226-233]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/config.h](include/config.h)
- [include/pev_api.h](include/pev_api.h)
- [include/plugin.h](include/plugin.h)
- [include/plugins.h](include/plugins.h)
- [src/config.c](src/config.c)
- [src/dylib.c](src/dylib.c)
- [src/output.c](src/output.c)
- [src/output_plugin.c](src/output_plugin.c)
- [src/pev_api.c](src/pev_api.c)
- [src/plugins.c](src/plugins.c)

</details>



This document covers the plugin system architecture in the readpe PE analysis toolkit, focusing on the dynamic loading mechanism, plugin API design, and integration patterns. The plugin system primarily supports output format extensions but provides a flexible foundation for other plugin types. For information about specific output format implementations, see [Output Format Plugins](#5.2).

## System Overview

The plugin architecture provides a modular extension mechanism that allows runtime loading of shared libraries to extend functionality. The system is built around dynamic library loading with well-defined plugin lifecycle hooks and API contracts.

```mermaid
graph TB
    subgraph "Core Application"
        app["pev Application"]
        config["pev_config_t"]
        pluginmgr["Plugin Manager<br/>(plugins.c)"]
        output["Output System<br/>(output.c)"]
    end
    
    subgraph "Plugin API Layer"
        pevapi["pev_api_t"]
        outputapi["output_plugin_api_t"]
    end
    
    subgraph "Dynamic Loading"
        dylib["dylib_t<br/>(dylib.c)"]
        dlopen["dlopen/dlsym"]
    end
    
    subgraph "Plugin Libraries"
        textplugin["text.so/dylib/dll"]
        csvplugin["csv.so/dylib/dll"] 
        xmlplugin["xml.so/dylib/dll"]
        htmlplugin["html.so/dylib/dll"]
        jsonplugin["json.so/dylib/dll"]
    end
    
    app --> config
    app --> pluginmgr
    app --> output
    
    pluginmgr --> dylib
    dylib --> dlopen
    
    pluginmgr --> pevapi
    pevapi --> outputapi
    
    dylib --> textplugin
    dylib --> csvplugin
    dylib --> xmlplugin
    dylib --> htmlplugin
    dylib --> jsonplugin
    
    textplugin --> outputapi
    csvplugin --> outputapi
    xmlplugin --> outputapi
    htmlplugin --> outputapi
    jsonplugin --> outputapi
    
    outputapi --> output
```

**Sources:** [src/plugins.c:1-234](), [src/output.c:1-341](), [src/pev_api.c:1-55](), [src/output_plugin.c:1-183]()

## Plugin Loading Mechanism

The plugin loading system uses a discovery and dynamic loading approach to find and initialize compatible plugins from configured directories.

### Plugin Discovery Process

```mermaid
graph TD
    start["plugins_load_all()"]
    config["Read plugins_path<br/>from pev_config_t"]
    opendir["opendir()<br/>plugins_load_all_from_directory()"]
    readdir["readdir()<br/>Scan directory entries"]
    filter["Filter by extension<br/>.so/.dylib/.dll"]
    load["plugins_load()<br/>Load individual plugin"]
    
    subgraph "Plugin Loading Steps"
        dylib_load["dylib_load()<br/>dlopen() library"]
        symbol_resolve["dylib_get_symbol()<br/>Resolve plugin functions"]
        validate["Validate required symbols<br/>plugin_initialize_fn<br/>plugin_shutdown_fn"]
        call_loaded["Call plugin_loaded()"]
        call_init["Call plugin_initialize()<br/>Pass pev_api_t"]
        register["Add to g_loaded_plugins"]
    end
    
    start --> config
    config --> opendir
    opendir --> readdir
    readdir --> filter
    filter --> load
    
    load --> dylib_load
    dylib_load --> symbol_resolve
    symbol_resolve --> validate
    validate --> call_loaded
    call_loaded --> call_init
    call_init --> register
    
    filter --> readdir
    register --> readdir
```

**Sources:** [src/plugins.c:61-117](), [src/plugins.c:142-220](), [src/plugins.c:222-224]()

### Plugin Entry Structure

The system maintains a registry of loaded plugins using the `plugins_entry_t` structure:

| Field | Type | Purpose |
|-------|------|---------|
| `library` | `dylib_t` | Dynamic library handle |
| `plugin_loaded_fn` | `plugin_loaded_fn_t` | Optional load callback |
| `plugin_initialize_fn` | `plugin_initialize_fn_t` | Required initialization callback |
| `plugin_shutdown_fn` | `plugin_shutdown_fn_t` | Required shutdown callback |
| `plugin_unloaded_fn` | `plugin_unloaded_fn_t` | Optional unload callback |
| `entries` | `SLIST_ENTRY` | Linked list management |

**Sources:** [src/plugins.c:50-57](), [src/plugins.c:59]()

## Plugin API Architecture

The plugin API provides a structured interface between the core system and loaded plugins, with specialized APIs for different plugin types.

### API Structure Hierarchy

```mermaid
graph TB
    subgraph "Plugin Interface Contract"
        plugin_loaded["plugin_loaded_fn_t<br/>Optional initialization check"]
        plugin_initialize["plugin_initialize_fn_t<br/>Required: Accept pev_api_t"]
        plugin_shutdown["plugin_shutdown_fn_t<br/>Required: Cleanup"]
        plugin_unloaded["plugin_unloaded_fn_t<br/>Optional: Final cleanup"]
    end
    
    subgraph "Core API Structure"
        pev_api["pev_api_t<br/>Main API container"]
        output_api["output_plugin_api_t<br/>Output format API"]
    end
    
    subgraph "Output API Functions"
        register_format["output_plugin_register_format()"]
        unregister_format["output_plugin_unregister_format()"]
        escape_funcs["escape()<br/>escape_quoted()<br/>escape_ex()"]
        cmdline["output_cmdline()"]
    end
    
    plugin_initialize --> pev_api
    pev_api --> output_api
    
    output_api --> register_format
    output_api --> unregister_format
    output_api --> escape_funcs
    output_api --> cmdline
```

**Sources:** [include/plugin.h:47-50](), [include/pev_api.h:45-47](), [src/output_plugin.c:170-182]()

### API Function Mapping

The `output_plugin_api_t` structure exposes the following function pointers to plugins:

```c
typedef struct _output_plugin_api_t {
    const char *(*output_cmdline)(void);
    int (*output_plugin_register_format)(const format_t *format);
    void (*output_plugin_unregister_format)(const format_t *format);
    size_t (*escape_count_chars_ex)(const char *str, size_t len, const entity_table_t entities);
    char *(*escape_ex)(const char *str, const entity_table_t entities);
    char *(*escape_ex_quoted)(const char *str, const entity_table_t entities);
    char *(*escape)(const format_t *format, const char *str);
    char *(*escape_quoted)(const format_t *format, const char *str);
} output_plugin_api_t;
```

**Sources:** [src/output_plugin.c:170-182]()

## Output Format Plugin System

The output system manages multiple format plugins through a registration mechanism that allows runtime format selection and switching.

### Format Registration Flow

```mermaid
sequenceDiagram
    participant Plugin as "Format Plugin"
    participant API as "output_plugin_api_t"
    participant Output as "Output System"
    participant Registry as "g_registered_formats"
    
    Plugin->>API: plugin_initialize(pev_api)
    Plugin->>API: register_format(&format_t)
    API->>Output: output_plugin_register_format()
    Output->>Registry: SLIST_INSERT_HEAD()
    Registry-->>Output: format_entry_t created
    Output-->>API: Registration complete
    API-->>Plugin: Format registered
    
    Note over Plugin,Registry: Plugin can now handle output requests
    
    Plugin->>API: plugin_shutdown()
    Plugin->>API: unregister_format(&format_t)
    API->>Output: output_plugin_unregister_format()
    Output->>Registry: SLIST_REMOVE()
    Registry-->>Output: format_entry_t freed
```

**Sources:** [src/output.c:100-111](), [src/output.c:113-120](), [src/output.c:59-64]()

### Format Lookup and Selection

The output system provides format selection capabilities through name-based lookup:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `output_parse_format()` | Find format by name | `const format_t *` |
| `output_set_format()` | Set active format | `void` |
| `output_set_format_by_name()` | Set format by name | `int` (error code) |
| `output_available_formats()` | List all formats | `size_t` (count) |

**Sources:** [src/output.c:171-184](), [src/output.c:186-188](), [src/output.c:190-198](), [src/output.c:200-235]()

## Plugin Lifecycle Management

The plugin system implements a complete lifecycle with proper resource management and error handling.

### Lifecycle State Transitions

```mermaid
stateDiagram-v2
    [*] --> Discovered: plugins_load_all_from_directory()
    Discovered --> Loading: plugins_load()
    Loading --> LibraryLoaded: dylib_load()
    LibraryLoaded --> SymbolsResolved: dylib_get_symbol()
    SymbolsResolved --> Validated: Check required functions
    Validated --> LoadCallback: plugin_loaded() [optional]
    LoadCallback --> Initialized: plugin_initialize(pev_api)
    Initialized --> Registered: Add to g_loaded_plugins
    Registered --> Active: Plugin ready for use
    
    Active --> ShuttingDown: plugins_unload_all()
    ShuttingDown --> ShutdownCallback: plugin_shutdown()
    ShutdownCallback --> UnloadCallback: plugin_unloaded() [optional]
    UnloadCallback --> LibraryUnloaded: dylib_unload()
    LibraryUnloaded --> [*]
    
    Loading --> Error: dylib_load() fails
    SymbolsResolved --> Error: Missing required symbols
    LoadCallback --> Error: plugin_loaded() returns < 0
    Initialized --> Error: plugin_initialize() returns < 0
    Error --> [*]
```

**Sources:** [src/plugins.c:61-117](), [src/plugins.c:119-133](), [src/plugins.c:226-233]()

## Configuration and Discovery

The plugin system uses configuration-driven discovery to locate and load plugins from specified directories.

### Configuration Integration

The plugin path configuration integrates with the broader pev configuration system:

```mermaid
graph LR
    subgraph "Configuration Sources"
        cmdline["Command Line"]
        localconf["pev.conf<br/>(current dir)"]
        userconf["~/.config/pev/pev.conf"]
        defaults["DEFAULT_PLUGINS_PATH<br/>(compile-time)"]
    end
    
    subgraph "Configuration Processing"
        config_t["pev_config_t"]
        load_config["pev_load_config()"]
        parse_cb["_load_config_cb()"]
    end
    
    subgraph "Plugin Discovery"
        plugins_path["config->plugins_path"]
        directory_scan["plugins_load_all_from_directory()"]
        platform_filter["Filter by platform:<br/>.so (Linux)<br/>.dylib (macOS)<br/>.dll (Cygwin)"]
    end
    
    cmdline --> config_t
    localconf --> load_config
    userconf --> load_config
    defaults --> config_t
    
    load_config --> parse_cb
    parse_cb --> config_t
    config_t --> plugins_path
    plugins_path --> directory_scan
    directory_scan --> platform_filter
```

**Sources:** [src/config.c:60-69](), [src/config.c:148-178](), [src/plugins.c:184-192](), [include/config.h:45-52]()

### Platform-Specific Plugin Loading

The system handles different shared library extensions based on the target platform:

| Platform | Extension | Macro Condition |
|----------|-----------|-----------------|
| Linux | `.so` | `__linux__` |
| FreeBSD/NetBSD/OpenBSD | `.so` | `__FreeBSD__`, `__NetBSD__`, `__OpenBSD__` |
| macOS | `.dylib` | `__APPLE__` |
| Cygwin | `.dll` | `__CYGWIN__` |

**Sources:** [src/plugins.c:184-192]()

---

# Page: Output Format Plugins

# Output Format Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/output.h](include/output.h)
- [include/output_plugin.h](include/output_plugin.h)
- [src/config.c](src/config.c)
- [src/dylib.c](src/dylib.c)
- [src/output.c](src/output.c)
- [src/plugins.c](src/plugins.c)
- [src/plugins/csv.c](src/plugins/csv.c)
- [src/plugins/html.c](src/plugins/html.c)
- [src/plugins/json.c](src/plugins/json.c)
- [src/plugins/text.c](src/plugins/text.c)
- [src/plugins/xml.c](src/plugins/xml.c)

</details>



This document covers the extensible output format plugin system in the readpe PE analysis toolkit. The plugin architecture allows the core analysis tools to output results in multiple formats (text, CSV, XML, HTML, JSON) without requiring recompilation. The system provides dynamic plugin loading, format registration, and a standardized API for output formatting.

For information about the core plugin architecture and loading mechanisms, see [Plugin Architecture](#5.1). For details about the main analysis tools that use these output plugins, see [Core PE Analysis Tools](#2).

## Architecture Overview

The output format plugin system is built on a modular architecture that separates output generation from format-specific rendering. The core output system in `src/output.c` manages format registration and routes output through the selected format plugin.

```mermaid
graph TB
    subgraph "Core Analysis Tools"
        readpe["readpe"]
        pehash["pehash"] 
        pescan["pescan"]
        other["other tools..."]
    end
    
    subgraph "Output System Core"
        output_api["output_*() functions"]
        format_registry["g_registered_formats"]
        scope_stack["g_scope_stack"]
    end
    
    subgraph "Plugin Loading"
        plugin_loader["plugins_load_all()"]
        dylib_loader["dylib_load()"]
        plugin_discovery["plugins_load_all_from_directory()"]
    end
    
    subgraph "Format Plugins"
        text_plugin["text.so/dylib/dll"]
        csv_plugin["csv.so/dylib/dll"] 
        xml_plugin["xml.so/dylib/dll"]
        html_plugin["html.so/dylib/dll"]
        json_plugin["json.so/dylib/dll"]
    end
    
    subgraph "Plugin API"
        format_t["format_t structure"]
        output_fn["output_fn callback"]
        escape_fn["escape_fn callback"]
        entities_table["entities_table"]
    end
    
    readpe --> output_api
    pehash --> output_api
    pescan --> output_api
    other --> output_api
    
    output_api --> format_registry
    output_api --> scope_stack
    
    plugin_loader --> dylib_loader
    plugin_loader --> plugin_discovery
    
    dylib_loader --> text_plugin
    dylib_loader --> csv_plugin
    dylib_loader --> xml_plugin
    dylib_loader --> html_plugin
    dylib_loader --> json_plugin
    
    text_plugin --> format_t
    csv_plugin --> format_t
    xml_plugin --> format_t
    html_plugin --> format_t
    json_plugin --> format_t
    
    format_t --> format_registry
    format_t --> output_fn
    format_t --> escape_fn
    format_t --> entities_table
    
    format_registry --> output_fn
```

Sources: [src/output.c:1-341](), [src/plugins.c:1-234](), [include/output.h:1-113](), [include/output_plugin.h:1-82]()

## Plugin Discovery and Loading

The plugin system automatically discovers and loads output format plugins from a configured directory. The discovery process scans for shared libraries with platform-specific extensions and attempts to load each one.

```mermaid
graph TD
    subgraph "Configuration"
        config["pev_config_t"]
        plugins_path["config->plugins_path"]
        default_path["DEFAULT_PLUGINS_PATH"]
    end
    
    subgraph "Discovery Process"
        scan_dir["plugins_load_all_from_directory()"]
        readdir["readdir() loop"]
        filter_ext["Filter by .so/.dylib/.dll"]
        load_plugin["plugins_load()"]
    end
    
    subgraph "Loading Process"
        dylib_load["dylib_load()"]
        resolve_symbols["dylib_get_symbol()"]
        check_required["Check required symbols"]
        call_loaded["plugin_loaded()"]
        call_init["plugin_initialize()"]
    end
    
    subgraph "Required Symbols"
        plugin_initialize_fn["plugin_initialize_fn_t"]
        plugin_shutdown_fn["plugin_shutdown_fn_t"]
        optional_loaded["plugin_loaded_fn_t (optional)"]
        optional_unloaded["plugin_unloaded_fn_t (optional)"]
    end
    
    config --> plugins_path
    plugins_path --> scan_dir
    default_path --> scan_dir
    
    scan_dir --> readdir
    readdir --> filter_ext
    filter_ext --> load_plugin
    
    load_plugin --> dylib_load
    dylib_load --> resolve_symbols
    resolve_symbols --> plugin_initialize_fn
    resolve_symbols --> plugin_shutdown_fn
    resolve_symbols --> optional_loaded
    resolve_symbols --> optional_unloaded
    
    resolve_symbols --> check_required
    check_required --> call_loaded
    call_loaded --> call_init
```

Sources: [src/plugins.c:142-220](), [src/plugins.c:61-117](), [src/dylib.c:53-65](), [src/config.c:147-178]()

## Format Registration and Selection

Once loaded, each plugin registers its format with the output system using the `output_plugin_register_format()` function. The core system maintains a registry of available formats and allows tools to select formats by name or ID.

| Function | Purpose | Location |
|----------|---------|----------|
| `output_plugin_register_format()` | Register a format with the output system | [src/output.c:100-111]() |
| `output_plugin_unregister_format()` | Remove a format from the registry | [src/output.c:113-120]() |
| `output_parse_format()` | Find format by name | [src/output.c:171-184]() |
| `output_set_format_by_name()` | Set active format by name | [src/output.c:190-198]() |
| `output_available_formats()` | List all registered formats | [src/output.c:200-235]() |

The format registry uses a singly-linked list (`g_registered_formats`) to store `format_entry_t` structures, each containing a pointer to a `format_t` structure that defines the format's capabilities.

Sources: [src/output.c:59-95](), [src/output.c:100-198](), [include/output.h:85-91]()

## Output Processing Pipeline

The output system processes structured data through a hierarchical scope-based model. Tools create documents, objects, arrays, and attributes using the output API, and the selected format plugin renders these elements appropriately.

```mermaid
graph LR
    subgraph "Tool Output Calls"
        open_doc["output_open_document()"]
        open_scope["output_open_scope()"]
        output_kv["output_keyval()"]
        close_scope["output_close_scope()"]
        close_doc["output_close_document()"]
    end
    
    subgraph "Scope Management"
        scope_stack["g_scope_stack (STACK_TYPE)"]
        scope_push["STACK_PUSH()"]
        scope_pop["STACK_POP()"]
        scope_peek["STACK_PEEK()"]
    end
    
    subgraph "Format Processing"
        format_lookup["g_format->output_fn"]
        output_type["output_type_e"]
        scope_info["output_scope_t"]
        key_value["key, value strings"]
    end
    
    subgraph "Plugin Rendering"
        escape_fn["format->escape_fn()"]
        entities_table["format->entities_table"]
        format_output["Plugin-specific formatting"]
        stdout_output["stdout"]
    end
    
    open_doc --> scope_stack
    open_scope --> scope_push
    output_kv --> scope_peek
    close_scope --> scope_pop
    close_doc --> scope_stack
    
    scope_push --> format_lookup
    output_kv --> format_lookup
    scope_pop --> format_lookup
    
    format_lookup --> output_type
    format_lookup --> scope_info
    format_lookup --> key_value
    
    output_type --> escape_fn
    key_value --> escape_fn
    escape_fn --> entities_table
    escape_fn --> format_output
    format_output --> stdout_output
```

Sources: [src/output.c:237-340](), [src/output.c:274-325](), [include/output.h:48-91]()

## Built-in Format Plugins

The toolkit includes five built-in output format plugins, each optimized for different use cases and integration scenarios.

### Text Format Plugin

The text format plugin provides human-readable output with proper indentation and alignment. It uses a simple key-value format with fixed spacing for readability.

| Feature | Implementation |
|---------|----------------|
| Format ID | `3` (also `FORMAT_ID_FOR_TEXT`) |
| Indentation | 4 spaces per level |
| Key spacing | 32 characters with right-aligned values |
| Escaping | Minimal (delegates to core escaping) |

Sources: [src/plugins/text.c:1-147](), [src/output.c:50]()

### CSV Format Plugin

The CSV plugin generates comma-separated values output suitable for spreadsheet applications. It handles proper escaping of commas, quotes, and newlines according to CSV standards.

| Feature | Implementation |
|---------|----------------|
| Format ID | `1` |
| Field escaping | Double quotes for fields containing `,`, `"`, or `\n` |
| Quote escaping | Double quotes escaped as `""` |
| Structure handling | Flattened hierarchy with section headers |

Sources: [src/plugins/csv.c:1-193]()

### XML Format Plugin

The XML plugin produces well-formed XML output with proper entity escaping. It generates a document structure with attributes, objects, and arrays mapped to XML elements.

| Feature | Implementation |
|---------|----------------|
| Format ID | `4` |
| Root element | `<document cmdline="...">` |
| Entity escaping | `&`, `<`, `>`, `"`, `'` |
| Structure mapping | Objects and arrays as named elements |

Sources: [src/plugins/xml.c:1-199]()

### HTML Format Plugin

The HTML plugin creates formatted HTML documents with CSS classes for styling. It produces complete HTML documents with proper DOCTYPE and semantic markup.

| Feature | Implementation |
|---------|----------------|
| Format ID | `2` |
| Document structure | Complete HTML5 document |
| CSS classes | `.object`, `.array`, `.key`, `.value` |
| List handling | Arrays rendered as `<ul>` elements |

Sources: [src/plugins/html.c:1-214]()

### JSON Format Plugin

The JSON plugin generates valid JSON output following RFC 7159 specifications. It handles proper JSON escaping and produces well-formatted, indented JSON documents.

| Feature | Implementation |
|---------|----------------|
| Format ID | `6` |
| JSON compliance | RFC 7159 compatible |
| Unicode escaping | Control characters as `\uXXXX` |
| Structure mapping | Direct mapping to JSON objects/arrays |

Sources: [src/plugins/json.c:1-211]()

## Plugin Lifecycle

Each output format plugin follows a standardized lifecycle managed by the plugin system. The lifecycle ensures proper initialization, resource management, and cleanup.

```mermaid
graph TD
    subgraph "Plugin Loading"
        discover["Plugin Discovery"]
        load_lib["dylib_load()"]
        resolve["Symbol Resolution"]
    end
    
    subgraph "Plugin Initialization"
        plugin_loaded["plugin_loaded() [optional]"]
        plugin_init["plugin_initialize(pev_api)"]
        register_format["output_plugin_register_format()"]
    end
    
    subgraph "Runtime Usage"
        format_selection["Format Selection"]
        output_calls["Output API Calls"]
        format_rendering["Plugin Rendering"]
    end
    
    subgraph "Plugin Shutdown"
        unregister_format["output_plugin_unregister_format()"]
        plugin_shutdown["plugin_shutdown()"]
        plugin_unloaded["plugin_unloaded() [optional]"]
        unload_lib["dylib_unload()"]
    end
    
    discover --> load_lib
    load_lib --> resolve
    resolve --> plugin_loaded
    plugin_loaded --> plugin_init
    plugin_init --> register_format
    
    register_format --> format_selection
    format_selection --> output_calls
    output_calls --> format_rendering
    
    format_rendering --> unregister_format
    unregister_format --> plugin_shutdown
    plugin_shutdown --> plugin_unloaded
    plugin_unloaded --> unload_lib
```

The `pev_api_t` structure passed to `plugin_initialize()` provides access to the output system API, including registration functions and string escaping utilities. Each plugin stores this API pointer globally for use during rendering operations.

Sources: [src/plugins.c:83-116](), [src/plugins.c:119-133](), [src/plugins.c:226-233](), [include/output_plugin.h:66-75]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/run.sh](tests/run.sh)
- [tests/samples/helloworld.exe](tests/samples/helloworld.exe)
- [tests/samples_src/Makefile](tests/samples_src/Makefile)
- [tests/samples_src/helloworld.c](tests/samples_src/helloworld.c)
- [tests/test_build.sh](tests/test_build.sh)
- [tests/valgrind_pedis.sh](tests/valgrind_pedis.sh)
- [tests/valgrind_pepack.sh](tests/valgrind_pepack.sh)
- [tests/valgrind_pesec.sh](tests/valgrind_pesec.sh)
- [tests/valgrind_readpe.sh](tests/valgrind_readpe.sh)

</details>



The testing infrastructure provides comprehensive validation for all PE analysis tools in the readpe toolkit through automated test orchestration, memory leak detection, and regression testing capabilities. This system ensures code quality, validates tool functionality across different output formats, and maintains compatibility across PE file variations.

For information about the build system that supports testing, see [Build System](#4). For details about individual analysis tools being tested, see [Core PE Analysis Tools](#2).

## Test Framework Overview

The testing framework is built around a shell-based orchestration system that coordinates multiple testing methodologies:

```mermaid
graph TB
    subgraph "Test Orchestration"
        TestRunner["test_runner<br/>(run.sh)"]
        BuildTest["build_test<br/>(test_build.sh)"]
        ValgrindSuite["valgrind_suite<br/>(valgrind_*.sh)"]
    end
    
    subgraph "Test Samples"
        SampleSrc["sample_sources<br/>(samples_src/)"]
        HelloWorld["helloworld.c"]
        TestBinaries["test_binaries<br/>(samples/)"]
    end
    
    subgraph "Test Execution"
        BinaryTests["binary_tests<br/>(test_binary)"]
        FormatTests["format_tests<br/>(test_binary_using_all_formats)"]
        RegressionTests["regression_tests<br/>(test_binary_output_against_expected_output)"]
    end
    
    subgraph "Validation Types"
        MemoryValidation["memory_validation<br/>(valgrind)"]
        FunctionalValidation["functional_validation<br/>(output_comparison)"]
        BuildValidation["build_validation<br/>(compilation)"]
    end
    
    subgraph "Test Results"
        Reports["test_reports<br/>(running_report/)"]
        ExpectedOutputs["expected_outputs<br/>(expected_outputs/)"]
        Logs["test_logs<br/>(*.log)"]
    end
    
    TestRunner --> BuildTest
    TestRunner --> BinaryTests
    TestRunner --> FormatTests
    TestRunner --> RegressionTests
    
    BinaryTests --> MemoryValidation
    FormatTests --> FunctionalValidation
    BuildTest --> BuildValidation
    
    SampleSrc --> HelloWorld
    HelloWorld --> TestBinaries
    TestBinaries --> BinaryTests
    
    BinaryTests --> Reports
    RegressionTests --> ExpectedOutputs
    ValgrindSuite --> Logs
    
    style TestRunner fill:#e1f5fe
    style MemoryValidation fill:#fff3e0
    style FunctionalValidation fill:#f3e5f5
```

Sources: [tests/run.sh:1-324](), [tests/test_build.sh:1-47](), [tests/valgrind_pedis.sh:1-22]()

## Test Orchestration System

The main test orchestration is handled by the `run.sh` script which provides multiple test execution modes and coordinates testing across all PE analysis tools.

### Core Test Functions

The test framework implements several key testing functions that handle different aspects of validation:

```mermaid
graph LR
    subgraph "Test Function Hierarchy"
        TestBinary["test_binary<br/>(lines 25-47)"]
        TestAllFormats["test_binary_using_all_formats<br/>(lines 49-73)"]
        TestRegression["test_binary_output_against_expected_output<br/>(lines 75-118)"]
        
        TestBinary --> SingleExecution["single_execution<br/>(basic validation)"]
        TestAllFormats --> TestBinary
        TestAllFormats --> FormatIteration["format_iteration<br/>(csv, html, json, text, xml)"]
        TestRegression --> OutputComparison["output_comparison<br/>(diff validation)"]
    end
    
    subgraph "Tool-Specific Runners"
        RunPepack["run_pepack<br/>(lines 120-126)"]
        RunPehash["run_pehash<br/>(lines 128-138)"]
        RunPescan["run_pescan<br/>(lines 140-147)"]
        RunPestr["run_pestr<br/>(lines 149-158)"]
        RunPeres["run_peres<br/>(lines 171-180)"]
        RunPesec["run_pesec<br/>(lines 193-201)"]
        RunReadpe["run_readpe<br/>(lines 203-215)"]
    end
    
    TestAllFormats --> RunPepack
    TestAllFormats --> RunPehash
    TestAllFormats --> RunPescan
    TestBinary --> RunPestr
    TestAllFormats --> RunPesec
    TestAllFormats --> RunReadpe
    
    style TestAllFormats fill:#e1f5fe
    style TestRegression fill:#f3e5f5
```

Sources: [tests/run.sh:25-47](), [tests/run.sh:49-73](), [tests/run.sh:75-118](), [tests/run.sh:120-215]()

### Test Execution Modes

The framework supports multiple execution modes controlled via command-line arguments:

| Mode | Command | Purpose | Key Functions |
|------|---------|---------|---------------|
| Build Testing | `run.sh build` | Validates compilation | `test_build()` |
| PE32 Testing | `run.sh pe32 <file>` | Tests with 32-bit PE files | `test_pe32()` |
| PE64 Testing | `run.sh pe64 <file>` | Tests with 64-bit PE files | `test_pe64()` |
| Regression Testing | `run.sh regression <file>` | Output validation | `test_regression()` |
| Cleanup | `run.sh clean` | Removes test artifacts | `clean()` |

The system uses the following directory structure for test organization:

```mermaid
graph TD
    subgraph "Test Directory Structure"
        TestsDir["tests/"]
        RunScript["run.sh"]
        BuildScript["test_build.sh"]
        ValgrindScripts["valgrind_*.sh"]
        SamplesDir["samples/"]
        SamplesSrcDir["samples_src/"]
        ReportsDir["running_report/"]
        ExpectedDir["expected_outputs/"]
        
        TestsDir --> RunScript
        TestsDir --> BuildScript
        TestsDir --> ValgrindScripts
        TestsDir --> SamplesDir
        TestsDir --> SamplesSrcDir
        TestsDir --> ReportsDir
        TestsDir --> ExpectedDir
        
        SamplesSrcDir --> HelloWorldC["helloworld.c"]
        SamplesSrcDir --> SampleMakefile["Makefile"]
        SamplesDir --> HelloWorldExe["helloworld.exe"]
        
        ReportsDir --> ToolReports["<tool>/<timestamp>_<tool>_<test>.txt"]
        ExpectedDir --> ExpectedOutputs["<sample>/<tool>_<test>.txt"]
    end
    
    style TestsDir fill:#e1f5fe
    style ReportsDir fill:#f3e5f5
    style ExpectedDir fill:#fff3e0
```

Sources: [tests/run.sh:3-12](), [.gitignore:30-36]()

## Memory Testing with Valgrind

The testing infrastructure includes dedicated memory validation scripts that run each PE analysis tool under Valgrind to detect memory leaks, buffer overflows, and other memory-related issues.

### Valgrind Test Scripts

Each major tool has a corresponding Valgrind test script that validates memory usage patterns:

```mermaid
graph TB
    subgraph "Memory Testing Scripts"
        ValgrindPedis["valgrind_pedis.sh<br/>(pedis memory testing)"]
        ValgrindPepack["valgrind_pepack.sh<br/>(pepack memory testing)"]
        ValgrindPesec["valgrind_pesec.sh<br/>(pesec memory testing)"]
        ValgrindReadpe["valgrind_readpe.sh<br/>(readpe memory testing)"]
    end
    
    subgraph "Valgrind Configuration"
        QuietMode["-q (quiet mode)"]
        SampleIteration["samples iteration"]
        FormatTesting["format testing"]
        ErrorCounting["error counting"]
    end
    
    subgraph "Memory Test Execution"
        ValgrindPedis --> DisassemblyTesting["disassembly_memory_testing<br/>(entry point analysis)"]
        ValgrindPepack --> PackerTesting["packer_detection_testing<br/>(basic analysis)"]
        ValgrindPesec --> SecurityTesting["security_features_testing<br/>(format validation)"]
        ValgrindReadpe --> HeaderTesting["header_parsing_testing<br/>(comprehensive options)"]
    end
    
    QuietMode --> ValgrindPedis
    QuietMode --> ValgrindPepack
    QuietMode --> ValgrindPesec
    QuietMode --> ValgrindReadpe
    
    SampleIteration --> DisassemblyTesting
    SampleIteration --> PackerTesting
    SampleIteration --> SecurityTesting
    SampleIteration --> HeaderTesting
    
    style ValgrindPedis fill:#fff3e0
    style ValgrindReadpe fill:#fff3e0
```

Sources: [tests/valgrind_pedis.sh:1-22](), [tests/valgrind_pepack.sh:1-16](), [tests/valgrind_pesec.sh:1-20](), [tests/valgrind_readpe.sh:1-39]()

### Memory Testing Coverage

The Valgrind scripts provide comprehensive coverage of tool functionality:

| Tool | Script | Test Coverage | Key Validations |
|------|--------|---------------|-----------------|
| `pedis` | `valgrind_pedis.sh` | Disassembly with entry point detection | Memory during disassembly operations |
| `pepack` | `valgrind_pepack.sh` | Basic packer detection | Memory during pattern analysis |
| `pesec` | `valgrind_pesec.sh` | Security features across formats | Memory during certificate parsing |
| `readpe` | `valgrind_readpe.sh` | Header parsing with multiple options | Memory during PE structure analysis |

The memory testing follows this execution pattern:

```mermaid
sequenceDiagram
    participant Script as "Valgrind Script"
    participant Valgrind as "Valgrind Process"
    participant Tool as "PE Analysis Tool"
    participant Sample as "Test Sample"
    
    Script->>Script: "Initialize counters (n=0, err=0)"
    
    loop "For each sample in ../samples/*"
        Script->>Valgrind: "valgrind -q ../src/build/<tool>"
        Valgrind->>Tool: "Execute with sample"
        Tool->>Sample: "Parse PE file"
        Sample-->>Tool: "PE data"
        Tool-->>Valgrind: "Analysis results"
        Valgrind-->>Script: "Memory validation results"
        
        alt "Memory errors detected"
            Script->>Script: "let err++"
        end
        
        Script->>Script: "let n++"
    end
    
    Script->>Script: "echo '$n samples analyzed. $err errors.'"
```

Sources: [tests/valgrind_readpe.sh:10-38](), [tests/valgrind_pesec.sh:8-16]()

## Test Sample Generation

The testing infrastructure includes a sample generation system that creates controlled PE files for testing purposes using cross-compilation.

### Sample Build System

```mermaid
graph LR
    subgraph "Sample Generation"
        HelloWorldC["helloworld.c<br/>(test program source)"]
        SampleMakefile["Makefile<br/>(cross-compilation rules)"]
        MingwCompiler["x86_64-w64-mingw32-gcc<br/>(cross compiler)"]
        
        HelloWorldC --> SampleMakefile
        SampleMakefile --> MingwCompiler
        MingwCompiler --> HelloWorldExe["helloworld.exe<br/>(test PE file)"]
    end
    
    subgraph "Compilation Flags"
        OptimizationFlags["-DNDEBUG -Oz"]
        TargetFlags["-mtune=generic -march=x86-64"]
        LinkingFlags["-s -Wl,-s -Wl,--gc-sections"]
    end
    
    subgraph "Test Sample Properties"
        BasicPE["basic_pe_structure"]
        MinimalDeps["minimal_dependencies"]
        SimpleFlow["simple_execution_flow"]
        KnownBehavior["known_behavior"]
    end
    
    OptimizationFlags --> MingwCompiler
    TargetFlags --> MingwCompiler
    LinkingFlags --> MingwCompiler
    
    HelloWorldExe --> BasicPE
    HelloWorldExe --> MinimalDeps
    HelloWorldExe --> SimpleFlow
    HelloWorldExe --> KnownBehavior
    
    style HelloWorldC fill:#e1f5fe
    style HelloWorldExe fill:#f3e5f5
```

Sources: [tests/samples_src/Makefile:1-14](), [tests/samples_src/helloworld.c:39-42]()

The test sample generation uses specific compilation flags to create predictable PE files:

- **Debug flags**: `-DNDEBUG` removes debug information for consistent output
- **Optimization**: `-Oz` optimizes for size to minimize binary complexity  
- **Target specification**: `-march=x86-64` ensures x64 compatibility
- **Linking optimization**: `--gc-sections` removes unused sections

## Regression Testing and Output Validation

The framework implements comprehensive regression testing through output comparison mechanisms that validate tool behavior against known-good results.

### Output Comparison System

```mermaid
graph TB
    subgraph "Regression Test Flow"
        TestExecution["test_binary_output_against_expected_output<br/>(lines 75-118)"]
        OutputGeneration["tool_execution<br/>(JSON format)"]
        OutputComparison["diff_comparison<br/>(expected vs actual)"]
        ResultValidation["result_validation<br/>(success/failure)"]
    end
    
    subgraph "Output File Management"
        TempOutput["_tmp/<sample>/<tool>_<test>.txt<br/>(actual output)"]
        ExpectedOK["<sample>/<tool>_<test>.txt<br/>(expected success)"]
        ExpectedFail["<sample>/<tool>_<test>_fail.txt<br/>(expected failure)"]
    end
    
    subgraph "Test Result Paths"
        SuccessPath["return_code == 0"]
        FailurePath["return_code != 0"]
        ComparisonResult["diff_result"]
    end
    
    TestExecution --> OutputGeneration
    OutputGeneration --> TempOutput
    OutputGeneration --> SuccessPath
    OutputGeneration --> FailurePath
    
    SuccessPath --> ExpectedOK
    FailurePath --> ExpectedFail
    
    ExpectedOK --> OutputComparison
    ExpectedFail --> OutputComparison
    TempOutput --> OutputComparison
    
    OutputComparison --> ComparisonResult
    ComparisonResult --> ResultValidation
    
    style TestExecution fill:#e1f5fe
    style OutputComparison fill:#f3e5f5
    style ResultValidation fill:#fff3e0
```

Sources: [tests/run.sh:75-118](), [tests/run.sh:83-102]()

### Format Testing Coverage

The testing system validates all supported output formats for tools that support multiple output formats:

| Format | Variable | Tools Tested | Validation Method |
|--------|----------|--------------|-------------------|
| `text` | `SUPPORTED_FORMATS` | All format-capable tools | Default format comparison |
| `csv` | `SUPPORTED_FORMATS` | All format-capable tools | Structured data validation |
| `xml` | `SUPPORTED_FORMATS` | All format-capable tools | XML structure validation |
| `html` | `SUPPORTED_FORMATS` | All format-capable tools | HTML markup validation |
| `json` | `SUPPORTED_FORMATS` | All format-capable tools | JSON structure validation |

The format testing follows this pattern for each tool:

```mermaid
sequenceDiagram
    participant Runner as "Test Runner"
    participant Tool as "PE Analysis Tool"
    participant Validator as "Output Validator"
    
    Runner->>Tool: "Execute with default format"
    Tool-->>Runner: "Default output"
    Runner->>Validator: "Validate default output"
    
    loop "For each format in SUPPORTED_FORMATS"
        Runner->>Tool: "Execute with -f <format>"
        Tool-->>Runner: "Formatted output"
        Runner->>Validator: "Validate <format> output"
        
        alt "Validation successful"
            Validator-->>Runner: "echo OK"
        else "Validation failed"
            Validator-->>Runner: "echo NOK + err=1"
            Runner->>Runner: "break (stop at first error)"
        end
    end
```

Sources: [tests/run.sh:10](), [tests/run.sh:61-72]()

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/run.sh](tests/run.sh)
- [tests/test_build.sh](tests/test_build.sh)

</details>



The Test Framework provides comprehensive testing capabilities for the readpe PE analysis toolkit, including build validation, tool functionality testing, output format verification, and regression testing. The framework is implemented as a shell-based test orchestration system that systematically validates all components and output formats.

For information about the individual analysis tools being tested, see [Primary Analysis Tools](#2.1). For details about the plugin system that provides the output formats being validated, see [Plugin Architecture](#5.1).

## Test Orchestration System

The test framework centers around the main test runner script `tests/run.sh`, which provides multiple testing modes and comprehensive validation capabilities. The system supports various testing scenarios from basic build verification to detailed regression analysis.

### Test Runner Architecture

```mermaid
graph TB
    subgraph "Test Orchestration"
        run_sh["run.sh"] --> test_modes{"Test Mode"}
        test_modes --> clean_mode["clean"]
        test_modes --> build_mode["build"]
        test_modes --> pe32_mode["pe32"]
        test_modes --> pe64_mode["pe64"]
        test_modes --> regression_mode["regression"]
    end

    subgraph "Build Testing"
        build_mode --> test_build_sh["test_build.sh"]
        test_build_sh --> make_clean["make clean"]
        test_build_sh --> make_compile["make"]
        test_build_sh --> build_report["Build Report"]
    end

    subgraph "Tool Testing Functions"
        pe32_mode --> run_pepack["run_pepack()"]
        pe32_mode --> run_pehash["run_pehash()"]
        pe32_mode --> run_pescan["run_pescan()"]
        pe32_mode --> run_pestr["run_pestr()"]
        pe32_mode --> run_peres["run_peres()"]
        pe32_mode --> run_pesec["run_pesec()"]
        pe32_mode --> run_readpe["run_readpe()"]
    end

    subgraph "Test Execution"
        run_pepack --> test_binary_using_all_formats["test_binary_using_all_formats()"]
        run_pehash --> test_binary_using_all_formats
        run_pescan --> test_binary_using_all_formats
        run_pesec --> test_binary_using_all_formats
        run_readpe --> test_binary_using_all_formats
        run_pestr --> test_binary["test_binary()"]
        run_peres --> test_binary
    end

    subgraph "Regression Testing"
        regression_mode --> test_regression["test_regression()"]
        test_regression --> test_binary_output_against_expected_output["test_binary_output_against_expected_output()"]
    end
```

Sources: [tests/run.sh:1-324](), [tests/test_build.sh:1-47]()

The test runner uses a command-line interface that accepts different operation modes. Each mode triggers specific test workflows designed for different validation scenarios.

### Configuration and Environment

The test framework establishes a standardized testing environment through predefined directory structures and configuration variables:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `ROOT_DIR` | Project root directory | `.` |
| `TOOLS_DIR` | Built binary location | `src/build` |
| `TESTS_DIR` | Test scripts and data | `tests` |
| `REPORTS_DIR` | Test execution reports | `tests/running_report` |
| `EXPECTED_OUTPUTS_DIR` | Regression test baselines | `tests/expected_outputs` |
| `SUPPORTED_FORMATS` | Output format validation | `csv html json text xml` |

Sources: [tests/run.sh:3-10]()

The system automatically detects environment characteristics including timestamp (`now`), architecture (`arch`), operating system (`so`), and toolkit version extracted from the source headers.

## Test Execution Modes

### Build Testing

The build testing mode validates the compilation process and generates detailed build reports. This mode is implemented through the `test_build.sh` script which provides comprehensive build validation.

```mermaid
graph LR
    subgraph "Build Test Flow"
        start["test_build"] --> clean["make clean"]
        clean --> compile["make"]
        compile --> capture["Capture Output"]
        capture --> report["Generate Report"]
        report --> status["Report Status"]
    end

    subgraph "Report Generation"
        report --> report_file["${now}_${so}_${arch}_test_build.log"]
        report_file --> metadata["Test Metadata"]
        report_file --> build_output["Build Output"]
        report_file --> success_status["Success/Failure Status"]
    end
```

Sources: [tests/test_build.sh:1-47](), [tests/run.sh:20-23]()

The build test creates timestamped reports containing compilation output, error messages, and build status. Reports include system metadata (date, architecture, version) for comprehensive build tracking.

### Tool Functionality Testing

Tool functionality testing validates individual PE analysis tools with various command-line options and input scenarios. The framework provides specialized test functions for each tool.

#### Tool-Specific Test Functions

Each analysis tool has a dedicated test function that exercises its specific capabilities:

- `run_pepack()`: Tests packer detection with all output formats
- `run_pehash()`: Tests hash calculation with different algorithms, headers, and sections
- `run_pescan()`: Tests anomaly scanning with verbose and standard modes
- `run_pestr()`: Tests string extraction with various length and formatting options
- `run_peres()`: Tests resource analysis and extraction capabilities
- `run_pesec()`: Tests security feature analysis and certificate extraction
- `run_readpe()`: Tests comprehensive PE parsing with multiple header and data options

Sources: [tests/run.sh:120-269]()

#### Output Format Validation

The framework systematically tests all supported output formats for tools that support the plugin system:

```mermaid
graph TB
    subgraph "Format Testing Flow"
        tool_test["Tool Test Function"] --> default_format["Default Format Test"]
        default_format --> format_loop["Format Loop"]
        format_loop --> csv_test["CSV Format Test"]
        format_loop --> html_test["HTML Format Test"]
        format_loop --> json_test["JSON Format Test"]
        format_loop --> text_test["Text Format Test"]
        format_loop --> xml_test["XML Format Test"]
    end

    subgraph "Test Execution"
        csv_test --> test_binary_using_all_formats["test_binary_using_all_formats()"]
        html_test --> test_binary_using_all_formats
        json_test --> test_binary_using_all_formats
        text_test --> test_binary_using_all_formats
        xml_test --> test_binary_using_all_formats
    end

    subgraph "Output Capture"
        test_binary_using_all_formats --> reports_dir["$REPORTS_DIR/${binname}/"]
        reports_dir --> timestamped_files["${now}_${binname}_${logname}_${format}.txt"]
    end
```

Sources: [tests/run.sh:49-73](), [tests/run.sh:10]()

The `test_binary_using_all_formats()` function ensures consistent validation across all output plugins by testing each tool with every supported format.

### Regression Testing

Regression testing compares current tool output against established baselines to detect unexpected changes in behavior. This mode provides the highest level of validation confidence.

#### Regression Test Implementation

```mermaid
graph TB
    subgraph "Regression Test Flow"
        test_regression["test_regression()"] --> generate_output["Generate Current Output"]
        generate_output --> determine_expected["Determine Expected Output"]
        determine_expected --> compare_outputs["Compare Outputs"]
        compare_outputs --> report_result["Report Result"]
    end

    subgraph "Output Comparison Logic"
        determine_expected --> success_case["Exit Code 0"]
        determine_expected --> failure_case["Exit Code ≠ 0"]
        success_case --> expected_ok["*_ok.txt"]
        failure_case --> expected_fail["*_fail.txt"]
    end

    subgraph "File Structure"
        expected_ok --> expected_outputs_dir["$EXPECTED_OUTPUTS_DIR/${sample}/"]
        expected_fail --> expected_outputs_dir
        generate_output --> tmp_dir["$EXPECTED_OUTPUTS_DIR/_tmp/${sample}/"]
    end
```

Sources: [tests/run.sh:75-118](), [tests/run.sh:217-253]()

The regression testing system uses JSON format output for comparison to ensure consistent, structured data validation. It distinguishes between expected successful and expected failing scenarios based on tool exit codes.

## Test Data Management

### Directory Structure

The test framework maintains a hierarchical directory structure for organizing test outputs and expected results:

```
tests/
├── run.sh                           # Main test orchestration script
├── test_build.sh                    # Build testing implementation
├── running_report/                  # Current test execution outputs
│   └── ${tool}/                     # Tool-specific report directories
└── expected_outputs/                # Regression test baselines
    ├── _tmp/                        # Temporary comparison outputs
    └── ${sample}/                   # Sample-specific expected outputs
```

Sources: [tests/run.sh:7-9](), [tests/run.sh:83-90]()

### Report Generation

Test reports are automatically generated with standardized naming conventions that include timestamps, tool names, test scenarios, and output formats. This systematic approach enables comprehensive test tracking and historical analysis.

Report file naming follows the pattern: `${timestamp}_${tool}_${scenario}_${format}.txt`

For build reports: `${timestamp}_${os}_${arch}_test_build.log`

Sources: [tests/run.sh:39](), [tests/run.sh:64](), [tests/test_build.sh:3]()

### Error Handling and Status Reporting

The framework implements comprehensive error handling with immediate failure detection and propagation. Test functions use consistent success/failure callback patterns and maintain global error state through the `err` variable.

The system provides clear status feedback during test execution and stops at the first error to prevent cascading failures in critical test scenarios.

Sources: [tests/run.sh:18](), [tests/run.sh:44-46](), [tests/run.sh:69-71]()

---

# Page: Test Samples and Validation

# Test Samples and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/run.sh](tests/run.sh)
- [tests/samples/helloworld.exe](tests/samples/helloworld.exe)
- [tests/samples_src/Makefile](tests/samples_src/Makefile)
- [tests/samples_src/helloworld.c](tests/samples_src/helloworld.c)
- [tests/test_build.sh](tests/test_build.sh)
- [tests/valgrind_pedis.sh](tests/valgrind_pedis.sh)
- [tests/valgrind_pepack.sh](tests/valgrind_pepack.sh)
- [tests/valgrind_pesec.sh](tests/valgrind_pesec.sh)
- [tests/valgrind_readpe.sh](tests/valgrind_readpe.sh)

</details>



This document covers the testing infrastructure and validation procedures for the readpe PE analysis toolkit. It details the test sample generation process, automated test execution, memory validation, and regression testing methodologies used to ensure the reliability and correctness of all analysis tools.

For information about the core analysis tools being tested, see [Primary Analysis Tools](#2.1). For details about the build system that creates the test environment, see [Build Configuration](#4.1).

## Test Infrastructure Overview

The testing system consists of several interconnected components that validate different aspects of the toolkit's functionality and reliability.

```mermaid
graph TB
    subgraph "Test Infrastructure"
        TestRunner["tests/run.sh<br/>Main Test Orchestration"]
        BuildTest["tests/test_build.sh<br/>Build Validation"]
        MemoryTests["Valgrind Test Scripts<br/>Memory Validation"]
        SampleGen["tests/samples_src/<br/>Test Sample Generation"]
    end
    
    subgraph "Test Execution Modes"
        PE32["PE32 Testing"]
        PE64["PE64 Testing<br/>(Future)"]
        Regression["Regression Testing"]
        FormatTest["Output Format Testing"]
    end
    
    subgraph "Test Samples"
        HelloWorld["tests/samples/helloworld.exe<br/>Basic PE Sample"]
        GeneratedSamples["Generated Test Samples"]
        ExternalSamples["External PE Files"]
    end
    
    subgraph "Validation Tools"
        MemTest1["valgrind_readpe.sh"]
        MemTest2["valgrind_pesec.sh"] 
        MemTest3["valgrind_pepack.sh"]
        MemTest4["valgrind_pedis.sh"]
    end
    
    subgraph "Analysis Tools Under Test"
        Tools["readpe, pehash, pescan<br/>pesec, pestr, peres<br/>pepack, pedis"]
    end
    
    TestRunner --> PE32
    TestRunner --> Regression  
    TestRunner --> FormatTest
    BuildTest --> TestRunner
    
    SampleGen --> HelloWorld
    SampleGen --> GeneratedSamples
    
    PE32 --> Tools
    Regression --> Tools
    FormatTest --> Tools
    
    MemoryTests --> MemTest1
    MemoryTests --> MemTest2
    MemoryTests --> MemTest3
    MemoryTests --> MemTest4
    
    MemTest1 --> Tools
    MemTest2 --> Tools
    MemTest3 --> Tools
    MemTest4 --> Tools
    
    HelloWorld --> Tools
    GeneratedSamples --> Tools
    ExternalSamples --> Tools
```

**Sources:** [tests/run.sh:1-324](), [tests/test_build.sh:1-47](), [tests/valgrind_readpe.sh:1-40](), [tests/samples_src/Makefile:1-15]()

## Test Sample Generation

The toolkit includes a dedicated system for generating consistent test samples that can be used across different testing scenarios.

### Sample Build Process

```mermaid
graph LR
    subgraph "Sample Generation Pipeline"
        Source["tests/samples_src/helloworld.c<br/>Source Code"]
        Compiler["x86_64-w64-mingw32-gcc<br/>Cross Compiler"]
        Binary["tests/samples/helloworld.exe<br/>Test PE Binary"]
        Validation["PE Structure Validation"]
    end
    
    subgraph "Compiler Configuration"
        Flags["-DNDEBUG -Oz -mtune=generic<br/>-march=x86-64 -s<br/>-Wl,-s -Wl,--gc-sections"]
    end
    
    Source --> Compiler
    Flags --> Compiler
    Compiler --> Binary
    Binary --> Validation
```

The test sample generation uses a cross-compilation approach to create consistent PE binaries regardless of the host platform. The `helloworld.c` sample provides a minimal but complete PE structure containing:

- Standard DOS and PE headers
- Multiple sections (`.text`, `.data`, `.rdata`, `.pdata`, `.xdata`, `.bss`, `.idata`, `.CRT`, `.tls`, `.reloc`)
- Import tables referencing `KERNEL32.dll` and `msvcrt.dll`
- Basic executable functionality

**Sources:** [tests/samples_src/Makefile:1-15](), [tests/samples_src/helloworld.c:1-44](), [tests/samples/helloworld.exe:1-179]()

## Test Orchestration System

The main test runner `run.sh` provides comprehensive testing capabilities through a modular function-based architecture.

### Test Execution Framework

| Test Mode | Function | Purpose |
|-----------|----------|---------|
| PE32 Testing | `test_pe32()` | Tests all tools against 32-bit PE files |
| PE64 Testing | `test_pe64()` | Reserved for future 64-bit PE testing |
| Regression Testing | `test_regression()` | Compares output against expected results |
| Build Testing | `test_build()` | Validates compilation process |
| Clean Operations | `clean()` | Removes test artifacts |

### Tool-Specific Test Functions

The test framework includes dedicated testing functions for each analysis tool:

```mermaid
graph TB
    subgraph "Tool Test Functions"
        RunReadpe["run_readpe()<br/>PE Header Analysis"]
        RunPehash["run_pehash()<br/>Cryptographic Hashes"]
        RunPescan["run_pescan()<br/>Anomaly Detection"]
        RunPesec["run_pesec()<br/>Security Features"]
        RunPeres["run_peres()<br/>Resource Analysis"]
        RunPestr["run_pestr()<br/>String Extraction"]
        RunPepack["run_pepack()<br/>Packer Detection"]
    end
    
    subgraph "Test Parameters"
        Formats["csv, html, json, text, xml"]
        Options["Tool-specific command line options"]
        Samples["Test PE files"]
    end
    
    subgraph "Validation Methods"
        OutputCheck["Output Format Validation"]
        ReturnCode["Exit Code Verification"]
        FileCheck["Generated File Validation"]
    end
    
    RunReadpe --> Formats
    RunPehash --> Formats
    RunPescan --> Formats
    RunPesec --> Formats
    RunPeres --> Options
    RunPestr --> Options
    RunPepack --> Formats
    
    Formats --> OutputCheck
    Options --> ReturnCode
    Samples --> FileCheck
```

**Sources:** [tests/run.sh:120-215](), [tests/run.sh:255-324]()

### Output Format Testing

The framework systematically tests all supported output formats for each tool:

```bash
SUPPORTED_FORMATS="csv html json text xml"
```

The `test_binary_using_all_formats()` function ensures each tool can generate output in all supported formats without errors, validating the plugin system's reliability across different output modes.

**Sources:** [tests/run.sh:10](), [tests/run.sh:49-73]()

## Memory Validation Testing

The toolkit includes comprehensive memory testing using Valgrind to detect memory leaks, buffer overflows, and other memory-related issues.

### Valgrind Test Coverage

```mermaid
graph LR
    subgraph "Memory Test Scripts"
        VReadpe["valgrind_readpe.sh<br/>PE Header Parser"]
        VPesec["valgrind_pesec.sh<br/>Security Analyzer"] 
        VPepack["valgrind_pepack.sh<br/>Packer Detector"]
        VPedis["valgrind_pedis.sh<br/>Disassembler"]
    end
    
    subgraph "Test Matrix"
        Samples["Multiple PE Samples"]
        Options["Various Tool Options"]
        Formats["All Output Formats"]
    end
    
    subgraph "Validation Metrics"
        LeakCheck["Memory Leak Detection"]
        ErrorCount["Error Accumulation"]
        ExitCodes["Process Exit Validation"]
    end
    
    VReadpe --> Samples
    VPesec --> Samples
    VPepack --> Samples
    VPedis --> Options
    
    Samples --> LeakCheck
    Options --> ErrorCount
    Formats --> ExitCodes
```

Each Valgrind script follows a similar pattern:
1. Iterate through available PE samples
2. Execute tools with various options and output formats
3. Count errors and memory violations
4. Report aggregated results

The `pedis` memory test includes additional complexity by extracting entry points from PE files and testing disassembly at those specific addresses.

**Sources:** [tests/valgrind_readpe.sh:1-40](), [tests/valgrind_pesec.sh:1-21](), [tests/valgrind_pepack.sh:1-17](), [tests/valgrind_pedis.sh:1-23]()

## Regression Testing System

The regression testing system compares current tool output against previously validated expected results to detect behavioral changes.

### Regression Test Workflow

```mermaid
sequenceDiagram
    participant T as "Test Runner"
    participant Tool as "Analysis Tool"
    participant FS as "File System"
    participant Diff as "Diff Utility"
    
    T->>Tool: Execute with JSON output
    Tool->>FS: Generate output file
    T->>FS: Check exit code
    T->>FS: Select expected output file
    Note over T,FS: _ok.txt for success<br/>_fail.txt for failure
    T->>Diff: Compare expected vs actual
    Diff->>T: Return comparison result
    T->>T: Update error count
```

The `test_binary_output_against_expected_output()` function implements a sophisticated comparison system that:

1. Executes tools with JSON output format for consistency
2. Captures both stdout and stderr
3. Selects appropriate expected output files based on exit codes
4. Uses `diff -u` for detailed comparison reporting
5. Maintains separate expected outputs for success and failure cases

**Sources:** [tests/run.sh:75-118](), [tests/run.sh:217-253]()

## Test Configuration and Environment

### Directory Structure

| Directory | Purpose |
|-----------|---------|
| `tests/` | Main test directory |
| `tests/samples/` | Test PE binaries |
| `tests/samples_src/` | Test sample source code |
| `tests/running_report/` | Test execution reports |
| `tests/expected_outputs/` | Regression test baselines |

### Environment Variables and Settings

The test system extracts version information and system details for reporting:

```bash
now=$(date +"%F_%H-%M")
arch=$(uname -m)
so=$(uname -s)
version=$(sed -n 's/^.*VERSION \"\([0-9]\.[0-9]*\)\"/\1/p' $INC_DIR/common.h)
```

**Sources:** [tests/run.sh:3-18](), [.gitignore:30-35]()

## Test Artifact Management

The `.gitignore` configuration ensures test artifacts don't pollute the repository while preserving essential test samples:

- Excludes generated reports: `tests/running_report`, `tests/*.log`
- Excludes temporary binaries: `tests/*.exe`, `tests/*.bin`
- Preserves reference sample: `!tests/samples/helloworld.exe`
- Excludes build artifacts: `tests/samples/*` (with exceptions)

This approach maintains a clean repository while ensuring reproducible test environments across different systems and developers.

**Sources:** [.gitignore:30-40]()

---

# Page: Documentation and Guides

# Documentation and Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/fdl-1.3.xml](doc/fdl-1.3.xml)
- [doc/manpages/ofs2rva.1](doc/manpages/ofs2rva.1)
- [doc/manpages/pedis.1](doc/manpages/pedis.1)
- [doc/manpages/pehash.1](doc/manpages/pehash.1)
- [doc/manpages/peldd.1](doc/manpages/peldd.1)
- [doc/manpages/pepack.1](doc/manpages/pepack.1)
- [doc/manpages/peres.1](doc/manpages/peres.1)
- [doc/manpages/pescan.1](doc/manpages/pescan.1)
- [doc/manpages/pesec.1](doc/manpages/pesec.1)
- [doc/manpages/pestr.1](doc/manpages/pestr.1)
- [doc/manpages/readpe.1](doc/manpages/readpe.1)
- [doc/manpages/rva2ofs.1](doc/manpages/rva2ofs.1)

</details>



This section provides comprehensive reference documentation for the readpe PE analysis toolkit, including manual pages for all command-line tools, installation procedures, and usage examples. The documentation is organized to support both new users getting started with the toolkit and experienced users seeking detailed reference information.

For detailed information about individual tool manual pages and command-line options, see [Manual Pages](#7.1). For installation procedures, dependencies, and platform-specific setup instructions, see [Installation and Setup](#7.2).

## Documentation Structure

The readpe toolkit provides multiple forms of documentation to support different user needs and workflows. The documentation system is designed around three primary components: manual pages for command-line reference, installation guides for system setup, and inline help for immediate assistance.

```mermaid
graph TB
    subgraph "Documentation Root"
        doc["doc/"]
    end
    
    subgraph "Manual Pages"
        manpages["doc/manpages/"]
        readpe_man["readpe.1"]
        pehash_man["pehash.1"]
        pescan_man["pescan.1"]
        pesec_man["pesec.1"]
        pedis_man["pedis.1"]
        pestr_man["pestr.1"]
        peres_man["peres.1"]
        pepack_man["pepack.1"]
        peldd_man["peldd.1"]
        rva2ofs_man["rva2ofs.1"]
        ofs2rva_man["ofs2rva.1"]
    end
    
    subgraph "License Documentation"
        fdl["fdl-1.3.xml"]
    end
    
    subgraph "Executable Tools"
        src_readpe["src/readpe.c"]
        src_pehash["src/pehash.c"]
        src_pescan["src/pescan.c"]
        src_pesec["src/pesec.c"]
        src_pedis["src/pedis.c"]
        src_pestr["src/pestr.c"]
        src_peres["src/peres.c"]
        src_pepack["src/pepack.c"]
        src_peldd["src/peldd.c"]
        src_rva2ofs["src/rva2ofs.c"]
        src_ofs2rva["src/ofs2rva.c"]
    end
    
    doc --> manpages
    doc --> fdl
    manpages --> readpe_man
    manpages --> pehash_man
    manpages --> pescan_man
    manpages --> pesec_man
    manpages --> pedis_man
    manpages --> pestr_man
    manpages --> peres_man
    manpages --> pepack_man
    manpages --> peldd_man
    manpages --> rva2ofs_man
    manpages --> ofs2rva_man
    
    readpe_man -.-> src_readpe
    pehash_man -.-> src_pehash
    pescan_man -.-> src_pescan
    pesec_man -.-> src_pesec
    pedis_man -.-> src_pedis
    pestr_man -.-> src_pestr
    peres_man -.-> src_peres
    pepack_man -.-> src_pepack
    peldd_man -.-> src_peldd
    rva2ofs_man -.-> src_rva2ofs
    ofs2rva_man -.-> src_ofs2rva
```

Sources: [doc/manpages/readpe.1:1-80](), [doc/manpages/pehash.1:1-62](), [doc/manpages/pescan.1:1-47](), [doc/manpages/pesec.1:1-50](), [doc/manpages/pedis.1:1-85](), [doc/manpages/pestr.1:1-50](), [doc/manpages/peres.1:1-62](), [doc/manpages/pepack.1:1-47](), [doc/manpages/peldd.1:1-46](), [doc/manpages/rva2ofs.1:1-44](), [doc/manpages/ofs2rva.1:1-44](), [doc/fdl-1.3.xml:1-560]()

## Manual Page Organization

The manual pages follow standard Unix manual page conventions and are organized by tool functionality. Each manual page provides comprehensive documentation including synopsis, description, options, examples, and cross-references to related tools.

| Tool | Manual Page | Primary Function | Key Options |
|------|-------------|------------------|-------------|
| `readpe` | [doc/manpages/readpe.1]() | Display PE file information | `-A`, `-H`, `-S`, `-f`, `-d`, `-h`, `-i`, `-e` |
| `pehash` | [doc/manpages/pehash.1]() | Calculate PE file hashes | `-a`, `-c`, `-f`, `-h`, `-s`, `--section-index` |
| `pescan` | [doc/manpages/pescan.1]() | Identify suspicious characteristics | `-f`, `-v` |
| `pesec` | [doc/manpages/pesec.1]() | Check security features | `-f`, `-c`, `-o` |
| `pedis` | [doc/manpages/pedis.1]() | Disassemble PE sections | `--att`, `-e`, `-f`, `-m`, `-i`, `-n`, `-o`, `-r`, `-s` |
| `pestr` | [doc/manpages/pestr.1]() | Extract strings | `-n`, `-o`, `-s` |
| `peres` | [doc/manpages/peres.1]() | Analyze resources | `-a`, `-f`, `-i`, `-x`, `-s`, `-v` |
| `pepack` | [doc/manpages/pepack.1]() | Detect packers | `-d`, `-f` |
| `peldd` | [doc/manpages/peldd.1]() | Show library dependencies | `-f`, `-v` |
| `rva2ofs` | [doc/manpages/rva2ofs.1]() | Convert RVA to offset | None (positional arguments) |
| `ofs2rva` | [doc/manpages/ofs2rva.1]() | Convert offset to RVA | None (positional arguments) |

## Tool Relationships and Cross-References

The manual pages maintain extensive cross-references through their `SEE ALSO` sections, creating a comprehensive reference network for related functionality.

```mermaid
graph LR
    subgraph "Primary Analysis Tools"
        readpe["readpe"]
        pehash["pehash"]
        pescan["pescan"]
        pesec["pesec"]
    end
    
    subgraph "Specialized Analysis"
        pedis["pedis"]
        pestr["pestr"]
        peres["peres"]
        pepack["pepack"]
        peldd["peldd"]
    end
    
    subgraph "Address Utilities"
        rva2ofs["rva2ofs"]
        ofs2rva["ofs2rva"]
    end
    
    subgraph "Common Features"
        format_support["Format Support<br/>text|csv|xml|html"]
        version_info["Version Info<br/>-V, --version"]
        help_system["Help System<br/>--help"]
    end
    
    readpe --> format_support
    pehash --> format_support
    pescan --> format_support
    pesec --> format_support
    pedis --> format_support
    peres --> format_support
    pepack --> format_support
    peldd --> format_support
    
    readpe --> version_info
    pehash --> version_info
    pescan --> version_info
    pesec --> version_info
    pedis --> version_info
    pestr --> version_info
    peres --> version_info
    pepack --> version_info
    peldd --> version_info
    rva2ofs --> version_info
    ofs2rva --> version_info
    
    readpe --> help_system
    pehash --> help_system
    pescan --> help_system
    pesec --> help_system
    pedis --> help_system
    pestr --> help_system
    peres --> help_system
    pepack --> help_system
    peldd --> help_system
    rva2ofs --> help_system
    ofs2rva --> help_system
    
    rva2ofs -.-> ofs2rva
    ofs2rva -.-> rva2ofs
```

Sources: [doc/manpages/readpe.1:75](), [doc/manpages/pehash.1:57](), [doc/manpages/pescan.1:42](), [doc/manpages/pesec.1:45](), [doc/manpages/pedis.1:80](), [doc/manpages/pestr.1:45](), [doc/manpages/peres.1:57](), [doc/manpages/pepack.1:42](), [doc/manpages/peldd.1:41](), [doc/manpages/rva2ofs.1:36](), [doc/manpages/ofs2rva.1:36]()

## Common Documentation Patterns

All manual pages follow consistent formatting and content patterns that enhance usability and maintainability:

### Standard Sections
- **NAME**: Brief tool description
- **SYNOPSIS**: Command-line syntax
- **DESCRIPTION**: Detailed functionality explanation
- **OPTIONS**: Complete option reference with descriptions
- **EXAMPLES**: Practical usage demonstrations
- **REPORTING BUGS**: Bug reporting instructions pointing to GitHub issues
- **SEE ALSO**: Cross-references to related tools
- **COPYRIGHT**: License information (GPLv2+)

### Version and Help Options
Every tool provides standard options for version information (`-V`, `--version`) and help display (`--help`), ensuring consistent user experience across the toolkit.

### Output Format Support
Most analysis tools support multiple output formats through the `-f, --format <text|csv|xml|html>` option, enabling integration with various analysis workflows and automation systems.

### Example Usage Patterns
Manual pages include practical examples using common PE files like `putty.exe`, `calc.exe`, and `cards.dll` to demonstrate typical usage scenarios.

Sources: [doc/manpages/readpe.1:16-80](), [doc/manpages/pehash.1:15-62](), [doc/manpages/pescan.1:16-47](), [doc/manpages/pesec.1:15-50](), [doc/manpages/pedis.1:16-85](), [doc/manpages/pestr.1:15-50](), [doc/manpages/peres.1:15-62](), [doc/manpages/pepack.1:16-47](), [doc/manpages/peldd.1:15-46](), [doc/manpages/rva2ofs.1:18-44](), [doc/manpages/ofs2rva.1:17-44]()

## License Documentation

The toolkit includes comprehensive license documentation through the GNU Free Documentation License (FDL) version 1.3, stored in [doc/fdl-1.3.xml](), which governs the distribution and modification of the documentation itself. The software components are licensed under GPLv2+ as indicated in each manual page's copyright section.

Sources: [doc/fdl-1.3.xml:1-560](), [doc/manpages/readpe.1:78-80](), [doc/manpages/pehash.1:60-62]()

---

# Page: Manual Pages

# Manual Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/manpages/ofs2rva.1](doc/manpages/ofs2rva.1)
- [doc/manpages/pedis.1](doc/manpages/pedis.1)
- [doc/manpages/pehash.1](doc/manpages/pehash.1)
- [doc/manpages/peldd.1](doc/manpages/peldd.1)
- [doc/manpages/pepack.1](doc/manpages/pepack.1)
- [doc/manpages/peres.1](doc/manpages/peres.1)
- [doc/manpages/pescan.1](doc/manpages/pescan.1)
- [doc/manpages/pesec.1](doc/manpages/pesec.1)
- [doc/manpages/pestr.1](doc/manpages/pestr.1)
- [doc/manpages/readpe.1](doc/manpages/readpe.1)
- [doc/manpages/rva2ofs.1](doc/manpages/rva2ofs.1)

</details>



This document provides comprehensive reference information for all command-line tools in the readpe PE analysis toolkit. Each tool includes detailed usage examples, command-line options, and integration patterns. For information about the underlying libpe library API, see [Core Library Architecture](#3.1). For details about output format plugins, see [Output Format Plugins](#5.2).

## Overview

The readpe toolkit provides eleven specialized command-line utilities for PE file analysis, each documented with traditional Unix manual pages. These tools follow a consistent interface pattern with shared output format options and standardized error handling.

```mermaid
graph TB
    subgraph "PE Analysis Tools Manual Pages"
        readpe_man["readpe.1<br/>PE Header Display"]
        pehash_man["pehash.1<br/>Hash Calculation"]
        pescan_man["pescan.1<br/>Suspicious Analysis"]
        pesec_man["pesec.1<br/>Security Features"]
        pedis_man["pedis.1<br/>Disassembly"]
        pestr_man["pestr.1<br/>String Extraction"]
        peres_man["peres.1<br/>Resource Analysis"]
        pepack_man["pepack.1<br/>Packer Detection"]
        peldd_man["peldd.1<br/>Library Dependencies"]
        rva2ofs_man["rva2ofs.1<br/>Address Conversion"]
        ofs2rva_man["ofs2rva.1<br/>Address Conversion"]
    end
    
    subgraph "Common Manual Page Sections"
        synopsis["SYNOPSIS<br/>Command syntax"]
        description["DESCRIPTION<br/>Tool purpose"]
        options["OPTIONS<br/>Command-line flags"]
        examples["EXAMPLES<br/>Usage patterns"]
        see_also["SEE ALSO<br/>Related tools"]
        bugs["REPORTING BUGS<br/>GitHub issues"]
        copyright["COPYRIGHT<br/>GPL license"]
    end
    
    subgraph "Shared Command Patterns"
        format_opt["-f --format<br/>text|csv|xml|html|json"]
        version_opt["-V --version<br/>Show version"]
        help_opt["--help<br/>Show help"]
        verbose_opt["-v --verbose<br/>Detailed output"]
    end
    
    readpe_man --> synopsis
    pehash_man --> synopsis
    pescan_man --> synopsis
    
    synopsis --> format_opt
    options --> format_opt
    options --> version_opt
    options --> help_opt
    options --> verbose_opt
```

**Sources:** [doc/manpages/readpe.1:1-80](), [doc/manpages/pehash.1:1-62](), [doc/manpages/pescan.1:1-47]()

## Core Analysis Tools

### readpe - PE Header Display

The `readpe` tool provides comprehensive PE file header analysis and is documented in [doc/manpages/readpe.1:1-80](). It serves as the primary tool for examining PE file structure.

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-A` | `--all` | Full output (default) |
| `-H` | `--all-headers` | Show all PE headers |
| `-S` | `--all-sections` | Show PE section headers |
| `-f` | `--format` | Output format: text, csv, xml, html |
| `-d` | `--dirs` | Show data directories |
| `-h` | `--header` | Specific header: dos, coff, optional |
| `-i` | `--imports` | Show imported functions |
| `-e` | `--exports` | Show exported functions |

**Common Usage Patterns:**
```bash
# Display optional header only
readpe -h optional putty.exe

# Show data directories and exports
readpe -de cards.dll

# Full analysis with XML output
readpe -f xml svchost.exe
```

**Sources:** [doc/manpages/readpe.1:15-54]()

### pehash - Hash Calculation

The `pehash` tool calculates cryptographic hashes of PE components and is documented in [doc/manpages/pehash.1:1-62](). It supports multiple hash algorithms including imphash for import table fingerprinting.

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-a` | `--all` | Hash file, sections, headers with md5, sha1, sha256, ssdeep, imphash |
| `-c` | `--content` | Hash only file content (default) |
| `-f` | `--format` | Output format: text, csv, xml, html |
| `-h` | `--header` | Hash specific header: dos, coff, optional |
| `-s` | `--section` | Hash section by name |
| `--section-index` | | Hash section by index (1..n) |

**Sources:** [doc/manpages/pehash.1:15-47]()

### pescan - Suspicious Characteristic Analysis

The `pescan` tool performs static analysis to identify suspicious PE characteristics and is documented in [doc/manpages/pescan.1:1-47]().

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-f` | `--format` | Output format: text, csv, xml, html |
| `-v` | `--verbose` | Show detailed information about findings |

**Sources:** [doc/manpages/pescan.1:15-32]()

### pesec - Security Feature Analysis

The `pesec` tool examines PE security features and digital certificates, documented in [doc/manpages/pesec.1:1-50]().

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-f` | `--format` | Output format: text, csv, xml, html |
| `-c` | `--certoutform` | Certificate output format: text, pem |
| `-o` | `--certout` | Certificate output filename |

**Sources:** [doc/manpages/pesec.1:15-35]()

## Specialized Analysis Tools

```mermaid
graph LR
    subgraph "Disassembly and Code Analysis"
        pedis["pedis<br/>Disassembler"]
        pedis_opts["--att (AT&T syntax)<br/>-e --entrypoint<br/>-m --mode 16|32|64<br/>-i instruction_count<br/>-n byte_count<br/>-o --offset<br/>-r --rva<br/>-s --section"]
    end
    
    subgraph "String and Resource Analysis"
        pestr["pestr<br/>String Extractor"]
        pestr_opts["-n --min-length<br/>-o --offset<br/>-s --section"]
        
        peres["peres<br/>Resource Analyzer"]
        peres_opts["-a --all<br/>-i --info<br/>-x --extract<br/>-s --statistics<br/>-v --version"]
    end
    
    subgraph "Security and Packing Analysis"
        pepack["pepack<br/>Packer Detector"]
        pepack_opts["-d --database<br/>userdb.txt"]
        
        peldd["peldd<br/>Library Dependencies"]
        peldd_opts["-v --verbose"]
    end
    
    pedis --> pedis_opts
    pestr --> pestr_opts
    peres --> peres_opts
    pepack --> pepack_opts
    peldd --> peldd_opts
```

**Sources:** [doc/manpages/pedis.1:16-59](), [doc/manpages/pestr.1:16-35](), [doc/manpages/peres.1:16-47]()

### pedis - Disassembly Tool

The `pedis` tool provides PE disassembly capabilities using the udis86 library, documented in [doc/manpages/pedis.1:1-85]().

**Key Disassembly Options:**
- `--att`: AT&T assembly syntax (default: Intel)
- `-e, --entrypoint`: Disassemble entire entrypoint function
- `-m, --mode`: Disassembly mode (16/32/64-bit, default: auto)
- `-o, --offset`: Disassemble at file offset
- `-r, --rva`: Disassemble at RVA
- `-s, --section`: Disassemble entire section

**Example Usage:**
```bash
# Disassemble at specific RVA
pedis -r 0x4c4df putty.exe

# 64-bit entrypoint disassembly
pedis -m 64 --entrypoint wordpad.exe

# Section-based disassembly with byte limit
pedis -m 16 -o 0x40 -n 32 game.exe
```

**Sources:** [doc/manpages/pedis.1:16-75]()

### pestr - String Extraction

The `pestr` tool searches for ASCII and Unicode strings in PE files, documented in [doc/manpages/pestr.1:1-50]().

**String Analysis Options:**
- `-n, --min-length`: Minimum string length (default: 4)
- `-o, --offset`: Show string file offset
- `-s, --section`: Show containing section

**Sources:** [doc/manpages/pestr.1:16-35]()

### peres - Resource Analysis

The `peres` tool analyzes and extracts PE resources, documented in [doc/manpages/peres.1:1-62]().

**Resource Operations:**
- `-a, --all`: Show information, statistics, and extract resources
- `-i, --info`: Show resource information only
- `-x, --extract`: Extract resources to files
- `-s, --statistics`: Show resource section statistics
- `-v, --version`: Show file version from resources

**Sources:** [doc/manpages/peres.1:16-47]()

## Address Conversion Utilities

```mermaid
graph LR
    subgraph "Address Translation Tools"
        rva2ofs["rva2ofs<br/>RVA → File Offset"]
        ofs2rva["ofs2rva<br/>File Offset → RVA"]
    end
    
    subgraph "Input Formats"
        decimal["Decimal Values"]
        hexadecimal["Hexadecimal (0x prefix)"]
    end
    
    subgraph "PE Address Spaces"
        virtual_addr["Virtual Address Space<br/>(RVA)"]
        file_offset["File Offset Space<br/>(Raw)"]
    end
    
    decimal --> rva2ofs
    hexadecimal --> rva2ofs
    decimal --> ofs2rva
    hexadecimal --> ofs2rva
    
    rva2ofs --> file_offset
    ofs2rva --> virtual_addr
    
    virtual_addr -.->|"Address Translation"| file_offset
```

**Sources:** [doc/manpages/rva2ofs.1:1-44](), [doc/manpages/ofs2rva.1:1-44]()

### rva2ofs - RVA to Offset Conversion

Converts Relative Virtual Address (RVA) to raw file offset, documented in [doc/manpages/rva2ofs.1:1-44]().

**Syntax:** `rva2ofs <rva> <pefile>`

**Example:** `rva2ofs 0x12db cards.dll`

### ofs2rva - Offset to RVA Conversion  

Converts raw file offset to Relative Virtual Address (RVA), documented in [doc/manpages/ofs2rva.1:1-44]().

**Syntax:** `ofs2rva <offset> <pefile>`

**Example:** `ofs2rva 0x1b9b8 calc.exe`

**Sources:** [doc/manpages/rva2ofs.1:10-31](), [doc/manpages/ofs2rva.1:10-31]()

## Output Format Integration

All analysis tools support consistent output formatting through the plugin system:

| Format | Option | Use Case |
|--------|--------|----------|
| `text` | `-f text` | Human-readable output (default) |
| `csv` | `-f csv` | Spreadsheet import, batch processing |
| `xml` | `-f xml` | Structured data exchange |
| `html` | `-f html` | Web-based reporting |
| `json` | `-f json` | API integration, programmatic parsing |

**Cross-Reference Pattern:**
Each manual page includes a consistent `SEE ALSO` section referencing all related tools, enabling users to discover the complete toolkit from any entry point.

**Sources:** [doc/manpages/readpe.1:25-30](), [doc/manpages/pehash.1:25-26](), [doc/manpages/pescan.1:17-19]()

## Common Workflow Patterns

```mermaid
graph TD
    subgraph "Typical Analysis Workflows"
        basic_analysis["Basic PE Analysis<br/>readpe -A file.exe"]
        security_check["Security Assessment<br/>pesec → pescan → pepack"]
        detailed_analysis["Detailed Analysis<br/>readpe → pehash → peres"]
        code_analysis["Code Analysis<br/>pedis → pestr"]
        dependency_check["Dependency Analysis<br/>peldd → readpe -i"]
    end
    
    subgraph "Address Translation Workflows"
        debug_workflow["Debugging Workflow<br/>rva2ofs → pedis -o"]
        analysis_workflow["Analysis Workflow<br/>ofs2rva → pedis -r"]
    end
    
    basic_analysis --> security_check
    security_check --> detailed_analysis
    detailed_analysis --> code_analysis
    
    debug_workflow --> analysis_workflow
```

**Bug Reporting:** All tools reference the GitHub issues page at `https://github.com/mentebinaria/readpe/issues` for consistent bug reporting.

**License Information:** All tools are licensed under GPLv2+ as documented in each manual page's COPYRIGHT section.

**Sources:** [doc/manpages/readpe.1:71-79](), [doc/manpages/pehash.1:53-61](), [doc/manpages/pescan.1:38-46]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/fdl-1.3.xml](doc/fdl-1.3.xml)
- [doc/manual/en_us/advanced-features.docbook](doc/manual/en_us/advanced-features.docbook)
- [doc/manual/en_us/basic-usage.docbook](doc/manual/en_us/basic-usage.docbook)
- [doc/manual/en_us/faq.docbook](doc/manual/en_us/faq.docbook)
- [doc/manual/en_us/install.docbook](doc/manual/en_us/install.docbook)
- [doc/manual/en_us/tools.docbook](doc/manual/en_us/tools.docbook)

</details>



This document covers the installation procedures, system requirements, and initial configuration for the readpe PE analysis toolkit. It provides platform-specific instructions for building from source code and installing pre-compiled binaries.

For information about building the toolkit from source and understanding the build system architecture, see [Build System](#4). For details about configuring and using the plugin system after installation, see [Plugin System](#5).

## System Requirements

The readpe toolkit requires specific dependencies and system components to build and operate correctly. The core requirements vary by platform but generally include compilation tools and cryptographic libraries.

### Core Dependencies

| Component | Purpose | Required For |
|-----------|---------|--------------|
| OpenSSL | Cryptographic functions | `pehash`, `pesec` |
| GCC/Clang | Compilation | All tools |
| Make | Build automation | Build process |
| Git | Source retrieval | Development builds |

### Platform-Specific Requirements

**Linux:**
- `libssl-dev` or `openssl-devel` package
- Standard build tools (`gcc-core`, `binutils`, `make`)

**macOS:**
- Homebrew or MacPorts package manager
- OpenSSL via package manager
- Xcode command line tools

**Windows (Cygwin):**
- Cygwin environment with specific packages
- `zip`, `binutils`, `gcc-core`, `git`, `make`, `libssl-devel`

Sources: [README.md:15-18](), [README.md:32-35](), [README.md:43-52](), [doc/manual/en_us/install.docbook:82-90](), [doc/manual/en_us/install.docbook:144-151]()

## Installation Methods

The toolkit can be installed through multiple approaches depending on user needs and platform capabilities.

### Installation Method Decision Tree

```mermaid
flowchart TD
    A["Installation Need"] --> B{"Platform?"}
    
    B -->|Linux| C{"Package Manager Available?"}
    B -->|macOS| D{"Homebrew/MacPorts?"}
    B -->|Windows| E["Cygwin Environment"]
    
    C -->|Yes| F["apt install / yum install"]
    C -->|No| G["Build from Source"]
    
    D -->|Yes| H["brew install pev / port install pev"]
    D -->|No| I["Build from Source"]
    
    E --> J["Install Cygwin Packages"]
    J --> K["Build from Source"]
    
    F --> L["Pre-compiled Binary"]
    H --> L
    G --> M["Source Build"]
    I --> M
    K --> M
    
    L --> N["Verify Installation"]
    M --> O["Configure Environment"]
    O --> N
```

Sources: [doc/manual/en_us/install.docbook:12-57](), [README.md:10-41]()

### Pre-compiled Binaries

Pre-compiled packages are available for major platforms through standard package managers and direct downloads.

**Linux Package Managers:**
```bash
# Debian/Ubuntu
apt install libssl-dev

# Red Hat/CentOS
yum install openssl-devel
```

**macOS Package Managers:**
```bash
# Homebrew
brew install pev

# MacPorts
sudo port install pev
```

**Windows:**
- Download ZIP package from distribution site
- Extract to desired directory
- Use `run.bat` script for environment setup

Sources: [doc/manual/en_us/install.docbook:16-39](), [doc/manual/en_us/install.docbook:47-53]()

## Source Code Installation

Building from source provides the most current version and allows customization of build options.

### Source Retrieval and Build Process

```mermaid
flowchart LR
    A["git clone"] --> B["readpe/"]
    B --> C["make"]
    C --> D["Build Artifacts"]
    D --> E["make install"]
    E --> F["System Installation"]
    
    subgraph "Build Targets"
        G["src/ tools"]
        H["lib/libpe"]
        I["src/plugins/"]
    end
    
    C --> G
    C --> H
    C --> I
    
    subgraph "Installation Paths"
        J["/usr/local/bin/"]
        K["/usr/local/lib/"]
        L["Plugin Directory"]
    end
    
    E --> J
    E --> K
    E --> L
```

### Basic Build Procedure

1. **Clone Repository:**
```bash
git clone https://github.com/mentebinaria/readpe.git
cd readpe
```

2. **Build All Components:**
```bash
make
```

3. **Install System-wide:**
```bash
sudo make install
```

4. **Configure Library Path:**
```bash
echo "/usr/local/lib" | sudo tee /etc/ld.so.conf.d/libpe.conf
sudo ldconfig
```

Sources: [README.md:7-8](), [README.md:12-13](), [README.md:22-25](), [doc/manual/en_us/install.docbook:71](), [doc/manual/en_us/install.docbook:100-103]()

## Platform-Specific Instructions

### Linux Build Configuration

Linux builds require OpenSSL development headers and standard compilation tools.

**Dependency Installation:**
```bash
# Debian/Ubuntu
apt install libssl-dev gcc make git

# Red Hat/CentOS  
yum install openssl-devel gcc make git
```

**Build and Install:**
```bash
cd readpe
make
sudo make install
sudo ldconfig
```

**Library Path Configuration:**
The shared library `libpe.so` must be accessible to the dynamic linker. If installation fails with library loading errors, create the appropriate configuration:

```bash
echo "/usr/local/lib" | sudo tee /etc/ld.so.conf.d/libpe.conf
sudo ldconfig
```

Sources: [README.md:15-18](), [README.md:20-25](), [doc/manual/en_us/install.docbook:106-109]()

### macOS Build Configuration

macOS requires explicit path configuration for OpenSSL libraries installed via package managers.

**Dependency Installation:**
```bash
# Homebrew
brew update
brew install openssl

# MacPorts
sudo port install openssl
```

**Build with Library Paths:**
```bash
# Homebrew paths
CFLAGS="-I/usr/local/opt/openssl/include/" LDFLAGS="-L/usr/local/opt/openssl/lib/" make

# MacPorts paths (alternative)
make CFLAGS="-I/opt/local/include" LDFLAGS="-L/opt/local/lib"
```

Sources: [README.md:29-35](), [doc/manual/en_us/install.docbook:181-194]()

### Windows (Cygwin) Build Configuration

Windows builds require the Cygwin environment with specific development packages.

**Required Cygwin Packages:**

| Category | Package | Purpose |
|----------|---------|---------|
| Archive | zip | Distribution packaging |
| Devel | binutils | Binary utilities |
| Devel | gcc-core | C compiler |
| Devel | git | Source control |
| Devel | make | Build automation |
| Net | libssl-devel | OpenSSL development |

**Build Process:**
```bash
cd readpe
make
make zip  # Creates portable distribution
```

The `make zip` target creates a self-contained package that can be deployed without Cygwin dependencies on target systems.

Sources: [README.md:37-52](), [doc/manual/en_us/install.docbook:140-166]()

## Post-Installation Configuration

### Environment Verification

After installation, verify that all components are properly configured and accessible.

### Component Verification Workflow

```mermaid
flowchart TD
    A["Installation Complete"] --> B["Check Tool Accessibility"]
    B --> C["readpe --help"]
    B --> D["pehash --help"] 
    B --> E["pescan --help"]
    
    C --> F{"Command Found?"}
    D --> F
    E --> F
    
    F -->|No| G["Check PATH Environment"]
    F -->|Yes| H["Test Library Loading"]
    
    G --> I["Add /usr/local/bin to PATH"]
    I --> B
    
    H --> J["readpe sample.exe"]
    J --> K{"Library Error?"}
    
    K -->|Yes| L["Configure LD_LIBRARY_PATH"]
    K -->|No| M["Installation Verified"]
    
    L --> N["sudo ldconfig"]
    N --> H
```

**Basic Verification Commands:**
```bash
# Test tool accessibility
readpe --version
pehash --version
pescan --version

# Test library loading with sample file
readpe --header dos /bin/ls 2>/dev/null || echo "Library path issue"
```

### Plugin System Configuration

The plugin system requires proper path configuration for output format modules.

**Default Plugin Paths:**
- Linux/macOS: `/usr/local/lib/pev/plugins/`
- Windows: `./plugins/` (relative to executable)

**Verify Plugin Loading:**
```bash
# Test available output formats
readpe --format xml --help 2>&1 | grep -i plugin
readpe --format json --help 2>&1 | grep -i plugin
```

Sources: [doc/manual/en_us/install.docbook:113-133](), [README.md:77-79]()

## Troubleshooting Common Issues

### Library Loading Problems

**Error:** `libpe.so.1: cannot open shared object file`

**Solution:**
1. Verify library installation:
```bash
ls -la /usr/local/lib/libpe*
```

2. Update library cache:
```bash
sudo ldconfig
```

3. Add library path if needed:
```bash
echo "/usr/local/lib" | sudo tee /etc/ld.so.conf.d/libpe.conf
sudo ldconfig
```

### OpenSSL Header Issues

**Error:** `fatal error: 'openssl/evp.h' file not found`

**Solutions by Platform:**

**Linux:**
```bash
# Debian/Ubuntu
sudo apt install libssl-dev

# Red Hat/CentOS
sudo yum install openssl-devel
```

**macOS:**
```bash
# Install OpenSSL via Homebrew
brew install openssl

# Build with explicit paths
CFLAGS="-I/usr/local/opt/openssl/include/" LDFLAGS="-L/usr/local/opt/openssl/lib/" make
```

### Windows Cygwin Path Warnings

**Error:** CYGWIN warnings about Windows-style file paths

**Solution:**
```bash
# Set environment variable to suppress warnings
set CYGWIN=nodosfilewarning

# Verify setting
set | findstr CYGWIN
```

For permanent configuration, add `CYGWIN=nodosfilewarning` to system environment variables.

### Build Dependency Issues

**Error:** Missing compilation tools or headers

**Verification:**
```bash
# Check required tools
which gcc make git
gcc --version
make --version

# Check OpenSSL development files
pkg-config --exists openssl && echo "OpenSSL found" || echo "OpenSSL missing"
```

Sources: [README.md:70-79](), [doc/manual/en_us/faq.docbook:22-50](), [doc/manual/en_us/install.docbook:106-109]()