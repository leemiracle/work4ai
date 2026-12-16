<!-- source: DeepWiki mcp.deepwiki.com · repo hedge-dev/XenonRecomp · page 5 XEX File Processing · fetched 2026-11-16 -->

# XEX File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonUtils/xex.cpp](XenonUtils/xex.cpp)
- [XenonUtils/xex.h](XenonUtils/xex.h)
- [XenonUtils/xex_patcher.cpp](XenonUtils/xex_patcher.cpp)
- [XenonUtils/xex_patcher.h](XenonUtils/xex_patcher.h)

</details>



## Purpose and Scope

The XEX File Processing system handles loading, parsing, decryption, decompression, and patching of Xbox 360 executable (XEX) files. This system converts XEX files into `Image` objects that can be analyzed and recompiled by the core recompilation engine. The system supports multiple compression formats, AES encryption, and delta patching capabilities.

For detailed information about specific aspects of XEX processing, see [XEX Loading and Parsing](#5.1), [XEX Patching System](#5.2), and [Encryption and Compression Handling](#5.3). For information about how processed XEX files are analyzed and recompiled, see [Core Recompilation Engine](#3).

## XEX File Format Overview

XEX files are the native executable format for Xbox 360 applications. The format includes multiple layers of processing including encryption, compression, and a PE (Portable Executable) structure embedded within. The system handles the complete pipeline from raw XEX bytes to a usable in-memory representation.

### Core XEX Structures

```mermaid
graph TB
    subgraph "XEX File Structure"
        XEX2HDR["Xex2Header<br/>Magic: XEX2<br/>Module Flags<br/>Security Offset"]
        OPTHDR["Xex2OptHeader[]<br/>Key-Value Pairs<br/>File Format Info<br/>Import Libraries"]
        SECINFO["Xex2SecurityInfo<br/>Image Size<br/>Load Address<br/>AES Key<br/>Page Descriptors"]
        ENCDATA["Encrypted/Compressed<br/>Payload Data"]
    end
    
    subgraph "Processed Image Structure"
        IMGOBJ["Image Object<br/>Base Address<br/>Entry Point<br/>Raw Data Buffer"]
        SECTIONS["Image Sections<br/>Code/Data Mapping<br/>Virtual Addresses<br/>Section Flags"]
        SYMBOLS["Symbol Table<br/>Import Thunks<br/>Export Functions<br/>Function Names"]
    end
    
    XEX2HDR --> OPTHDR
    OPTHDR --> SECINFO
    SECINFO --> ENCDATA
    ENCDATA --> IMGOBJ
    IMGOBJ --> SECTIONS
    IMGOBJ --> SYMBOLS
```

**XEX Processing Pipeline**

```mermaid
flowchart TD
    RAW["Raw XEX Bytes"] --> VALIDATE["Header Validation<br/>Xex2Header.magic<br/>Security Info Check"]
    VALIDATE --> PATCH{"Patch File<br/>Available?"}
    
    PATCH -->|Yes| XEXPATCH["XexPatcher::apply<br/>Delta Patch Application<br/>Key Validation"]
    PATCH -->|No| DECRYPT["Decryption Phase"]
    XEXPATCH --> DECRYPT
    
    DECRYPT --> AESCHECK{"AES Encrypted?<br/>XEX_ENCRYPTION_NORMAL"}
    AESCHECK -->|Yes| AESDEC["AES-CBC Decryption<br/>Xex2RetailKey<br/>Session Key Derivation"]
    AESCHECK -->|No| DECOMP["Decompression Phase"]
    AESDEC --> DECOMP
    
    DECOMP --> COMPCHECK{"Compression Type?"}
    COMPCHECK -->|"XEX_COMPRESSION_BASIC"| BASIC["Basic Decompression<br/>Xex2FileBasicCompressionBlock"]
    COMPCHECK -->|"XEX_COMPRESSION_NORMAL"| NORMAL["LZX Decompression<br/>lzxDecompress()<br/>Block Validation"]
    COMPCHECK -->|"XEX_COMPRESSION_NONE"| MAPPING["Section Mapping"]
    
    BASIC --> MAPPING
    NORMAL --> MAPPING
    
    MAPPING --> PESECT["PE Section Processing<br/>IMAGE_SECTION_HEADER<br/>Code/Data Classification"]
    PESECT --> IMPORTS["Import Resolution<br/>Xex2ImportLibrary<br/>Symbol Generation"]
    IMPORTS --> IMGOBJ["Image Object Creation<br/>Memory Layout<br/>Address Mapping"]
```

Sources: [XenonUtils/xex.h:87-95](), [XenonUtils/xex.cpp:127-350](), [XenonUtils/xex_patcher.cpp:225-534]()

## Key Components and Data Structures

### XEX Header Processing

The system uses a hierarchy of structures to parse XEX headers. The `Xex2Header` contains metadata about the file, while optional headers provide specific configuration information.

| Component | Structure | Purpose |
|-----------|-----------|---------|
| Main Header | `Xex2Header` | File identification, security offset, header count |
| Optional Headers | `Xex2OptHeader` | Key-value pairs for file format, imports, base address |
| Security Info | `Xex2SecurityInfo` | Image size, load address, encryption keys, page descriptors |
| File Format | `Xex2OptFileFormatInfo` | Compression and encryption type specification |

### Compression and Encryption Support

```mermaid
graph LR
    subgraph "Encryption Types"
        ENCNONE["XEX_ENCRYPTION_NONE<br/>No processing required"]
        ENCNORMAL["XEX_ENCRYPTION_NORMAL<br/>AES-CBC with retail key"]
    end
    
    subgraph "Compression Types"
        COMPNONE["XEX_COMPRESSION_NONE<br/>Raw data copy"]
        COMPBASIC["XEX_COMPRESSION_BASIC<br/>Block-based with zeros"]
        COMPNORMAL["XEX_COMPRESSION_NORMAL<br/>LZX algorithm"]
        COMPDELTA["XEX_COMPRESSION_DELTA<br/>Delta patch format"]
    end
    
    subgraph "Processing Functions"
        AESCTX["AES_ctx<br/>AES_init_ctx_iv<br/>AES_CBC_decrypt_buffer"]
        LZXDEC["lzxDecompress<br/>mspack_system<br/>lzxd_stream"]
        DELTAPATCH["lzxDeltaApplyPatch<br/>Xex2DeltaPatch"]
    end
    
    ENCNORMAL --> AESCTX
    COMPNORMAL --> LZXDEC
    COMPDELTA --> DELTAPATCH
```

Sources: [XenonUtils/xex.h:49-61](), [XenonUtils/xex.cpp:145-258](), [XenonUtils/xex_patcher.cpp:144-181]()

## Import Resolution and Symbol Generation

The XEX processing system handles import libraries and generates symbol tables for known system functions. This enables the recompilation engine to properly handle external function calls.

### Import Processing Flow

```mermaid
sequenceDiagram
    participant XEX as "Xex2LoadImage"
    participant IMP as "Import Headers"
    participant LIB as "Import Libraries" 
    participant SYM as "Symbol Table"
    participant THUNK as "Thunk Generation"
    
    XEX->>IMP: "getOptHeaderPtr(XEX_HEADER_IMPORT_LIBRARIES)"
    IMP->>LIB: "Parse Xex2ImportLibrary structures"
    LIB->>SYM: "Lookup in XamExports/XboxKernelExports"
    SYM->>THUNK: "Generate function thunks"
    THUNK->>XEX: "Update Image.symbols map"
    
    Note over XEX,THUNK: "Creates 16-byte thunk code:<br/>0x00000060, 0x00000060,<br/>0x00000060, 0x2000804E"
```

The system maintains export tables for known Xbox 360 system libraries:

| Library | Export Table | Function Count |
|---------|--------------|----------------|
| `xam.xex` | `XamExports` | Xbox Application Model functions |
| `xboxkrnl.exe` | `XboxKernelExports` | Xbox kernel functions |

Sources: [XenonUtils/xex.cpp:117-125](), [XenonUtils/xex.cpp:296-347]()

## Integration with Recompilation Pipeline

The XEX processing system integrates with the broader recompilation pipeline by producing `Image` objects that contain all necessary information for analysis and code generation.

```mermaid
graph TD
    subgraph "XEX Processing Output"
        IMGDATA["Image.data<br/>Raw executable bytes"]
        IMGBASE["Image.base<br/>Load address"]
        IMGENTRY["Image.entry_point<br/>Execution start"]
        IMGSECTIONS["Image sections<br/>Code/data mapping"]
        IMGSYMBOLS["Image.symbols<br/>Function addresses"]
    end
    
    subgraph "Recompilation Engine Input"
        LOADCONFIG["LoadConfig Phase<br/>Image::ParseImage"]
        ANALYSE["Analyse Phase<br/>Function discovery"]
        RECOMPILE["Recompile Phase<br/>Code generation"]
    end
    
    IMGDATA --> LOADCONFIG
    IMGBASE --> LOADCONFIG
    IMGENTRY --> LOADCONFIG
    IMGSECTIONS --> ANALYSE
    IMGSYMBOLS --> ANALYSE
    
    LOADCONFIG --> ANALYSE
    ANALYSE --> RECOMPILE
```

Sources: [XenonUtils/xex.cpp:260-294](), [XenonUtils/image.h]()

---

