<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · extra page PE Module · fetched 2026-11-16 -->

# PE Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/compiler/base64.rs](lib/src/compiler/base64.rs)
- [lib/src/modules/dotnet/parser.rs](lib/src/modules/dotnet/parser.rs)
- [lib/src/modules/dotnet/tests/testdata/types2.dll.in.zip](lib/src/modules/dotnet/tests/testdata/types2.dll.in.zip)
- [lib/src/modules/dotnet/tests/testdata/types2.dll.out](lib/src/modules/dotnet/tests/testdata/types2.dll.out)
- [lib/src/modules/pe/authenticode.rs](lib/src/modules/pe/authenticode.rs)
- [lib/src/modules/pe/parser.rs](lib/src/modules/pe/parser.rs)
- [lib/src/modules/pe/rva2off.rs](lib/src/modules/pe/rva2off.rs)
- [lib/src/modules/pe/tests/testdata/00a1067fc96eb2c1d440bb5b44b32f43b9900fdd3a65c985d65a63b8f1535ef5.out](lib/src/modules/pe/tests/testdata/00a1067fc96eb2c1d440bb5b44b32f43b9900fdd3a65c985d65a63b8f1535ef5.out)
- [lib/src/modules/pe/tests/testdata/111aeddc6a6dbf64b28cb565aa12af9ee3cc0a56ce31e4da0068cf6b474c3288.out](lib/src/modules/pe/tests/testdata/111aeddc6a6dbf64b28cb565aa12af9ee3cc0a56ce31e4da0068cf6b474c3288.out)
- [lib/src/modules/pe/tests/testdata/130f9b2e65bfceae8d9e7cbe205471fc8ee34c3d9996f77baa3c3ab47a3b3068.in.zip](lib/src/modules/pe/tests/testdata/130f9b2e65bfceae8d9e7cbe205471fc8ee34c3d9996f77baa3c3ab47a3b3068.in.zip)
- [lib/src/modules/pe/tests/testdata/130f9b2e65bfceae8d9e7cbe205471fc8ee34c3d9996f77baa3c3ab47a3b3068.out](lib/src/modules/pe/tests/testdata/130f9b2e65bfceae8d9e7cbe205471fc8ee34c3d9996f77baa3c3ab47a3b3068.out)
- [lib/src/modules/pe/tests/testdata/1e435fea9ced78bd31ae8320a894df290cdf8a262ba1b50c9b116caa26983145.in.zip](lib/src/modules/pe/tests/testdata/1e435fea9ced78bd31ae8320a894df290cdf8a262ba1b50c9b116caa26983145.in.zip)
- [lib/src/modules/pe/tests/testdata/1e435fea9ced78bd31ae8320a894df290cdf8a262ba1b50c9b116caa26983145.out](lib/src/modules/pe/tests/testdata/1e435fea9ced78bd31ae8320a894df290cdf8a262ba1b50c9b116caa26983145.out)
- [lib/src/modules/pe/tests/testdata/3df167b04c52b47ae634b8114671ad3b7bf4e8af62a38a3d4bc0903f474ae2d9.in.zip](lib/src/modules/pe/tests/testdata/3df167b04c52b47ae634b8114671ad3b7bf4e8af62a38a3d4bc0903f474ae2d9.in.zip)
- [lib/src/modules/pe/tests/testdata/3df167b04c52b47ae634b8114671ad3b7bf4e8af62a38a3d4bc0903f474ae2d9.out](lib/src/modules/pe/tests/testdata/3df167b04c52b47ae634b8114671ad3b7bf4e8af62a38a3d4bc0903f474ae2d9.out)
- [lib/src/modules/pe/tests/testdata/468052beb89bfb145169920f647472753c45756d672bee7fffed75279ed9c20a.in.zip](lib/src/modules/pe/tests/testdata/468052beb89bfb145169920f647472753c45756d672bee7fffed75279ed9c20a.in.zip)
- [lib/src/modules/pe/tests/testdata/468052beb89bfb145169920f647472753c45756d672bee7fffed75279ed9c20a.out](lib/src/modules/pe/tests/testdata/468052beb89bfb145169920f647472753c45756d672bee7fffed75279ed9c20a.out)
- [lib/src/modules/pe/tests/testdata/6758569a317d95008a9a5641376335c737bc0900393f89f93b8f3c9a265dc790.out](lib/src/modules/pe/tests/testdata/6758569a317d95008a9a5641376335c737bc0900393f89f93b8f3c9a265dc790.out)
- [lib/src/modules/pe/tests/testdata/6d3bbd6f3b6e11d83526c08e3ccdf0663afed2728226ad5ec6707d4dd7d2e64e.out](lib/src/modules/pe/tests/testdata/6d3bbd6f3b6e11d83526c08e3ccdf0663afed2728226ad5ec6707d4dd7d2e64e.out)
- [lib/src/modules/pe/tests/testdata/70211a3f90376bbc61f49c22a63075d1d4ddd53f0aefa976216c46e6ba39a9f4.out](lib/src/modules/pe/tests/testdata/70211a3f90376bbc61f49c22a63075d1d4ddd53f0aefa976216c46e6ba39a9f4.out)
- [lib/src/modules/pe/tests/testdata/7bd1de9bcd32c628d326e7647645c6df8c1ed548b36888e95f8a5b581fc4b35e.out](lib/src/modules/pe/tests/testdata/7bd1de9bcd32c628d326e7647645c6df8c1ed548b36888e95f8a5b581fc4b35e.out)
- [lib/src/modules/pe/tests/testdata/9d8196aa4afce055daa9edb3130efa9e3ddb8b19f6d664e95f8d0e103866ea22.out](lib/src/modules/pe/tests/testdata/9d8196aa4afce055daa9edb3130efa9e3ddb8b19f6d664e95f8d0e103866ea22.out)
- [lib/src/modules/pe/tests/testdata/bd15a7227770d89546e0a16e4c8da45937d970baa810827a7ceb17abd3138fec.in.zip](lib/src/modules/pe/tests/testdata/bd15a7227770d89546e0a16e4c8da45937d970baa810827a7ceb17abd3138fec.in.zip)
- [lib/src/modules/pe/tests/testdata/bd15a7227770d89546e0a16e4c8da45937d970baa810827a7ceb17abd3138fec.out](lib/src/modules/pe/tests/testdata/bd15a7227770d89546e0a16e4c8da45937d970baa810827a7ceb17abd3138fec.out)
- [lib/src/modules/pe/tests/testdata/bf191e20cc1a441e89c3de23abcf05443e0bc168bb78397b041502f4f33361b9.in.zip](lib/src/modules/pe/tests/testdata/bf191e20cc1a441e89c3de23abcf05443e0bc168bb78397b041502f4f33361b9.in.zip)
- [lib/src/modules/pe/tests/testdata/bf191e20cc1a441e89c3de23abcf05443e0bc168bb78397b041502f4f33361b9.out](lib/src/modules/pe/tests/testdata/bf191e20cc1a441e89c3de23abcf05443e0bc168bb78397b041502f4f33361b9.out)
- [lib/src/modules/pe/tests/testdata/c7dce6c950735bfcf2125be8eb1f3dd468eeb56a1c615c34f95bf38cb58b7d3a.in.zip](lib/src/modules/pe/tests/testdata/c7dce6c950735bfcf2125be8eb1f3dd468eeb56a1c615c34f95bf38cb58b7d3a.in.zip)
- [lib/src/modules/pe/tests/testdata/c7dce6c950735bfcf2125be8eb1f3dd468eeb56a1c615c34f95bf38cb58b7d3a.out](lib/src/modules/pe/tests/testdata/c7dce6c950735bfcf2125be8eb1f3dd468eeb56a1c615c34f95bf38cb58b7d3a.out)
- [lib/src/modules/utils/asn1.rs](lib/src/modules/utils/asn1.rs)

</details>



The PE Module is a core component of YARA-X that enables parsing and analysis of Windows Portable Executable (PE) files. It extracts metadata, structures, and content from PE files to make them available for YARA rules. This module provides access to PE-specific features including section information, imports, exports, resources, .NET metadata, and Authenticode signatures.

For information about the PE Module's integration with the overall module system, see [Module System](#1.3).

## Architecture Overview

The PE Module consists of several interrelated components that work together to parse and analyze PE files.

```mermaid
graph TD
    subgraph "PE Module Implementation"
        PE_parse["PE::parse()"]
        PE_struct["PE<'a> struct"]
        AuthenticodeParser["AuthenticodeParser"]
        DotnetParser["Dotnet::parse()"]
        parse_dos_header["parse_dos_header()"]
        parse_pe_header["parse_pe_header()"]
        parse_opt_header["parse_opt_header()"]
        parse_rich_header["parse_rich_header()"]
    end

    PE_parse --> parse_dos_header
    PE_parse --> parse_pe_header  
    PE_parse --> parse_opt_header
    PE_parse --> PE_struct
    
    PE_struct --> get_sections["get_sections()"]
    PE_struct --> get_resources["get_resources()"]
    PE_struct --> get_imports["get_imports()"]
    PE_struct --> get_exports["get_exports()"]
    PE_struct --> get_signatures["get_signatures()"]
    PE_struct --> get_rich_header["get_rich_header()"]
    
    get_rich_header --> parse_rich_header
    get_signatures --> AuthenticodeParser
    
    YARA_Rule --> DotnetParser
    DotnetParser --> PE_parse
```

**PE Module Core Components**

The module's core functionality is implemented in the `PE` struct which represents a Windows Portable Executable file. This struct uses lazy initialization with `OnceCell` for performance, parsing components only when accessed through getter methods. The `.NET` parser builds upon the base PE parser to extract CLI metadata.

Sources: [lib/src/modules/pe/parser.rs:43-105](), [lib/src/modules/pe/authenticode.rs:93-104](), [lib/src/modules/dotnet/parser.rs:52-128]()

## PE Data Structure and Access

The PE module exposes parsed PE file information through both internal Rust structs and protobuf messages for YARA rule integration.

**Internal PE Struct Layout**

```mermaid
classDiagram
    class PE {
        +&'a [u8] data
        +&'a [u8] dos_stub
        +OnceCell~Option~RichHeader~~ rich_header
        +&'a [u8] directory
        +OnceCell~Option~u32~~ entry_point
        +Vec~Section~ sections
        +OnceCell~Option~DllImports~~ imports
        +OnceCell~Option~ExportInfo~~ exports
        +OnceCell~Option~Vec~AuthenticodeSignature~~~ signatures
        +DOSHeader dos_hdr
        +PEHeader pe_hdr
        +OptionalHeader optional_hdr
    }
    
    class Section {
        +&'a BStr name
        +Option~&'a BStr~ full_name
        +u32 virtual_size
        +u32 virtual_address
        +u32 raw_data_size
        +u32 raw_data_offset
        +u32 characteristics
    }
    
    class AuthenticodeSignature {
        +SignerInfo signer_info
        +&'a [u8] signer_info_digest
        +DigestInfo authenticode_digest
        +Vec~Certificate~ certificates
        +Vec~AuthenticodeCountersign~ countersignatures
        +bool verified
    }
    
    class RichHeader {
        +usize offset
        +u32 key
        +&'a [u8] raw_data
        +Vec~u8~ clear_data
        +Vec~(u16, u16, u32)~ tools
    }
    
    PE "1" --> "*" Section : contains
    PE "1" --> "0..1" RichHeader : has
    PE "1" --> "*" AuthenticodeSignature : contains
```

**Key Access Methods**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_sections()` | `&[Section]` | Returns section table entries [lib/src/modules/pe/parser.rs:310-312]() |
| `get_rich_header()` | `Option<&RichHeader>` | Rich header with compiler info [lib/src/modules/pe/parser.rs:326-334]() |
| `get_imports()` | `Option<&DllImports>` | DLL imports with function names [lib/src/modules/pe/parser.rs:458-466]() |
| `get_exports()` | `Option<&ExportInfo>` | Exported functions [lib/src/modules/pe/parser.rs:489-491]() |
| `get_signatures()` | `&[AuthenticodeSignature]` | Code signatures [lib/src/modules/pe/parser.rs:494-500]() |
| `rva_to_offset()` | `Option<u32>` | Converts RVA to file offset [lib/src/modules/pe/parser.rs:268-284]() |

Sources: [lib/src/modules/pe/parser.rs:43-105](), [lib/src/modules/pe/authenticode.rs:468-478]()

## Parsing Process

The PE Module uses a multi-stage parsing process with lazy initialization for optimal performance.

**Initial Parsing Flow**

```mermaid
sequenceDiagram
    participant Client
    participant PE_parse["PE::parse()"]
    participant parse_dos_header
    participant parse_pe_header  
    participant parse_opt_header
    participant parse_section
    
    Client->>PE_parse: "parse(&[u8])"
    PE_parse->>parse_dos_header: "parse_dos_header(data)"
    parse_dos_header-->>PE_parse: "DOSHeader"
    
    PE_parse->>parse_pe_header: "parse_pe_header(pe)"
    parse_pe_header-->>PE_parse: "PEHeader"
    
    PE_parse->>parse_opt_header: "parse_opt_header()"
    parse_opt_header-->>PE_parse: "OptionalHeader"
    
    loop "For each section"
        PE_parse->>parse_section: "parse_section(string_table)"
        parse_section-->>PE_parse: "Section"
    end
    
    PE_parse-->>Client: "PE struct"
```

The main `PE::parse()` method performs initial header parsing, while complex structures like imports, exports, resources, and signatures are parsed on-demand using `OnceCell` for caching.

Sources: [lib/src/modules/pe/parser.rs:200-261](), [lib/src/modules/pe/parser.rs:543-608](), [lib/src/modules/pe/parser.rs:610-643](), [lib/src/modules/pe/parser.rs:494-500]()

## Key Features

### Section Parsing

The PE Module parses PE sections during initial file parsing. Each section contains code, data, or resources with specific memory layout properties.

**Section Structure**

| Field | Type | Description |
|-------|------|-------------|
| `name` | `&BStr` | 8-byte section name (null-trimmed) |
| `full_name` | `Option<&BStr>` | Extended name from string table |
| `virtual_address` | `u32` | RVA where section loads |
| `virtual_size` | `u32` | Size in memory |
| `raw_data_offset` | `u32` | File offset of section data |
| `raw_data_size` | `u32` | Size in file |
| `characteristics` | `u32` | Section attributes (executable, writable, etc.) |

The `get_sections()` method returns sections in their original order. GNU compiler-generated files may use string table references for long section names, which are resolved in `parse_section`.

Sources: [lib/src/modules/pe/parser.rs:310-312](), [lib/src/modules/pe/parser.rs:837-919]()

### Rich Header Parsing

The Rich header is an undocumented Microsoft compiler signature containing toolchain metadata. It appears between the DOS stub and PE header, encrypted with XOR.

**Rich Header Structure**

```mermaid
flowchart TD
    dos_stub["DOS Stub Data"] --> search_rich["Search for 'Rich' tag (backwards)"]
    search_rich --> extract_key["Extract XOR key (4 bytes after 'Rich')"]
    extract_key --> search_dans["Search for encrypted 'DanS' tag"]
    search_dans --> decrypt_data["XOR decrypt with key"]
    decrypt_data --> parse_tools["Parse tool entries (toolid, version, count)"]
    parse_tools --> rich_header["RichHeader struct"]
```

The `parse_rich_header()` method searches for the "Rich" signature using `memmem::rfind()`, extracts the XOR key, and decrypts the tool entries.

Sources: [lib/src/modules/pe/parser.rs:326-334](), [lib/src/modules/pe/parser.rs:767-835]()

### .NET Metadata Parsing

The `Dotnet` parser extracts Common Language Infrastructure (CLI) metadata from PE files. It identifies the CLI header via the `IMAGE_DIRECTORY_ENTRY_COM_DESCRIPTOR` directory entry.

**CLI Metadata Streams**

| Stream Name | Description |
|-------------|-------------|
| `#Strings` | Null-terminated UTF-8 strings [lib/src/modules/dotnet/parser.rs:183-184]() |
| `#US` | User strings (UTF-16) [lib/src/modules/dotnet/parser.rs:185-186]() |
| `#Blob` | Sequences of bytes [lib/src/modules/dotnet/parser.rs:187-188]() |
| `#GUID` | Sequence of 128-bit GUIDs [lib/src/modules/dotnet/parser.rs:189-190]() |
| `#~` or `#-` | Optimized or unoptimized metadata tables [lib/src/modules/dotnet/parser.rs:178-181]() |

Sources: [lib/src/modules/dotnet/parser.rs:133-162](), [lib/src/modules/dotnet/parser.rs:171-193]()

### Authenticode Signature Verification

The PE Module provides comprehensive Authenticode signature parsing and verification through the `AuthenticodeParser`. This validates both file integrity and certificate chains using ASN.1 structures.

**Authenticode Verification Process**

```mermaid
flowchart TD
    pe_file["PE File"] --> compute_hash["PE implements AuthenticodeHasher::hash()"]
    pe_file --> extract_cert["Extract certificate table"]
    
    compute_hash --> our_hash["Computed authenticode hash"]
    extract_cert --> parse_content["AuthenticodeParser::parse()"]
    
    parse_content --> signed_data["Parse SignedData structure"]
    signed_data --> signer_info["Extract SignerInfo"]
    signed_data --> stored_hash["Extract stored hash from SpcIndirectDataContent"]
    
    our_hash --> compare_hashes["Compare hashes"]
    stored_hash --> compare_hashes
    
    signer_info --> verify_signer["verify_signer_info()"]
    verify_signer --> cert_chain["Build certificate chain"]
    cert_chain --> validate_chain["Validate chain to root"]
```

**Key Verification Steps**

1. **Hash Computation**: `AuthenticodeHasher::hash()` computes the digest excluding the checksum, security directory, and the certificate table itself [lib/src/modules/pe/parser.rs:107-195]().
2. **Signature Parsing**: `AuthenticodeParser::parse()` extracts `SignedData`, `SignerInfo`, and certificate chains from the DER-encoded security directory [lib/src/modules/pe/authenticode.rs:91-157]().
3. **ASN.1 Utilities**: Uses custom ASN.1 structures in `lib/src/modules/utils/asn1.rs` to handle `ContentInfo`, `SignedData`, and `SignerInfo` [lib/src/modules/utils/asn1.rs:119-204]().

Sources: [lib/src/modules/pe/authenticode.rs:91-335](), [lib/src/modules/pe/parser.rs:107-195](), [lib/src/modules/utils/asn1.rs:167-194]()

## Implementation Details

### RVA to Offset Conversion

Converting Relative Virtual Addresses (RVAs) to file offsets is handled by `rva_to_offset`. The logic accounts for section alignment and handles edge cases where `file_alignment` is small or non-standard.

**RVA Translation Logic**

```mermaid
flowchart TD
    rva_input["Input RVA"] --> rva2off["rva2off::rva_to_offset()"]
    rva2off --> check_sections["Iterate through sections"]
    check_sections --> in_section{"RVA within section?"}
    in_section -->|"Yes"| align_logic["Round down offset by file_alignment"]
    align_logic --> calc_offset["offset = rva - virtual_address + raw_data_offset"]
    in_section -->|"No"| next_section["Try next section"]
    calc_offset --> return_offset["Return Some(offset)"]
```

Sources: [lib/src/modules/pe/rva2off.rs:19-104](), [lib/src/modules/pe/parser.rs:268-304]()

### Performance Optimization via Lazy Parsing

The PE Module uses lazy initialization with `OnceCell` to parse expensive structures only when accessed.

| Component | Getter Method | Cache Field |
|-----------|---------------|-------------|
| Rich Header | `get_rich_header()` | `rich_header: OnceCell` [lib/src/modules/pe/parser.rs:53]() |
| Imports | `get_imports()` | `imports: OnceCell` [lib/src/modules/pe/parser.rs:89]() |
| Exports | `get_exports()` | `exports: OnceCell` [lib/src/modules/pe/parser.rs:95]() |
| Signatures | `get_signatures()` | `signatures: OnceCell` [lib/src/modules/pe/parser.rs:75]() |
| Resources | `get_resources()` | `resources: OnceCell` [lib/src/modules/pe/parser.rs:72]() |

Sources: [lib/src/modules/pe/parser.rs:43-105](), [lib/src/modules/pe/parser.rs:365-373](), [lib/src/modules/pe/parser.rs:458-466]()

## Error Handling

The module handles malformed files via `nom` parser results and custom error types. The Authenticode parser defines specific `ParseError` variants for invalid signatures [lib/src/modules/pe/authenticode.rs:33-67](). The .NET parser similarly uses a dedicated `Error` enum for CLI-specific failures [lib/src/modules/dotnet/parser.rs:28-36]().

Sources: [lib/src/modules/pe/parser.rs:198-261](), [lib/src/modules/pe/authenticode.rs:33-67](), [lib/src/modules/dotnet/parser.rs:28-36]()

---

