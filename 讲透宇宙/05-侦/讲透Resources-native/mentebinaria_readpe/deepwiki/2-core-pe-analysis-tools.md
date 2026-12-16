<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/readpe · page 2 Core PE Analysis Tools · fetched 2026-11-16 -->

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

