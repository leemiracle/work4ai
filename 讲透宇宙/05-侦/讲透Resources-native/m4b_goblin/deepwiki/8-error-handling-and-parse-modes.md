<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 8 Error Handling and Parse Modes · fetched 2026-11-16 -->

# Error Handling and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ar.rs](examples/ar.rs)
- [examples/rdr.rs](examples/rdr.rs)
- [examples/scroll.rs](examples/scroll.rs)
- [src/archive/mod.rs](src/archive/mod.rs)
- [src/elf/mod.rs](src/elf/mod.rs)
- [src/error.rs](src/error.rs)
- [src/pe/header.rs](src/pe/header.rs)
- [src/pe/mod.rs](src/pe/mod.rs)
- [src/pe/options.rs](src/pe/options.rs)

</details>



This document covers the error handling system used throughout the goblin library, including the main error types, common error conditions encountered during binary parsing, and debugging techniques for troubleshooting parsing failures.

The error handling system is designed to provide meaningful diagnostics when binary parsing fails, whether due to malformed files, unsupported formats, or I/O issues. For information about the overall parsing architecture that these errors support, see [Core Architecture](#3).

## Error Type System

The goblin library uses a centralized error handling approach through the `Error` enum defined in [src/error.rs:12-24](). This enum covers all error conditions that can occur during binary parsing operations.

```mermaid
graph TD
    subgraph "Error Hierarchy"
        ErrorEnum["Error enum"]
        
        Malformed["Malformed(String)<br/>Binary structure issues"]
        BadMagic["BadMagic(u64)<br/>Invalid magic numbers"]
        Scroll["Scroll(scroll::Error)<br/>Low-level parsing errors"]
        IO["IO(std::io::Error)<br/>File system errors"]
        BufferTooShort["BufferTooShort(usize, &'static str)<br/>Insufficient buffer size"]
    end
    
    subgraph "External Error Sources"
        ScrollCrate["scroll::Error"]
        StdIO["std::io::Error"] 
        TryFromInt["TryFromIntError"]
    end
    
    ErrorEnum --> Malformed
    ErrorEnum --> BadMagic
    ErrorEnum --> Scroll
    ErrorEnum --> IO
    ErrorEnum --> BufferTooShort
    
    ScrollCrate --> Scroll
    StdIO --> IO
    TryFromInt --> Malformed
    
    subgraph "Format Detection Flow"
        RawBytes["Raw Binary Data"] --> MagicCheck["Magic Number Detection"]
        MagicCheck -->|Invalid| BadMagicError["BadMagic Error"]
        MagicCheck -->|Valid| FormatParsing["Format-Specific Parsing"]
        FormatParsing -->|Structure Issues| MalformedError["Malformed Error"]
        FormatParsing -->|Parse Failures| ScrollError["Scroll Error"]
    end
```

Sources: [src/error.rs:12-24](), [src/error.rs:50-54](), [src/error.rs:38-42](), [src/error.rs:44-48]()

## Error Variants and Use Cases

### Malformed Binary Errors

The `Malformed` variant handles structural issues within binary files where the format is recognized but the content is invalid or corrupted.

| Error Scenario | Common Causes | Example |
|---------------|---------------|---------|
| Invalid header values | Corrupted file headers | Section count exceeds reasonable limits |
| Inconsistent metadata | File truncation | String table offset beyond file size |
| Integer overflow | Malicious or corrupted data | Size fields causing arithmetic overflow |

The `Malformed` error accepts a descriptive string and is often used in conjunction with `TryFromIntError` conversions for integer validation failures [src/error.rs:44-48]().

### Magic Number Detection Errors

The `BadMagic` variant specifically handles binary format detection failures, storing the encountered magic number value for debugging purposes.

```mermaid
graph LR
    subgraph "Magic Number Detection Process"
        FileStart["File Header Bytes"] --> MagicExtract["Extract Magic Number"]
        MagicExtract --> ELFCheck["ELF Magic Check<br/>0x7F454C46"]
        MagicExtract --> PECheck["PE Magic Check<br/>MZ signature"]
        MagicExtract --> MachCheck["Mach-O Magic Check<br/>0xfeedface variants"]
        MagicExtract --> ArchiveCheck["Archive Magic Check<br/>!&lt;arch&gt;"]
        
        ELFCheck -->|Match| ELFParse["ELF Parsing"]
        PECheck -->|Match| PEParse["PE Parsing"] 
        MachCheck -->|Match| MachParse["Mach-O Parsing"]
        ArchiveCheck -->|Match| ArchiveParse["Archive Parsing"]
        
        ELFCheck -->|No Match| BadMagicCheck["BadMagic(magic_value)"]
        PECheck -->|No Match| BadMagicCheck
        MachCheck -->|No Match| BadMagicCheck
        ArchiveCheck -->|No Match| BadMagicCheck
    end
```

Sources: [src/error.rs:15-16](), [src/error.rs:62]()

### Low-Level Parsing Errors

The `Scroll` variant wraps errors from the scroll crate, which handles the low-level byte parsing operations. These errors typically indicate issues with:

- Insufficient buffer data for requested reads
- Endianness conversion problems  
- Type size alignment issues
- Invalid pointer arithmetic during parsing

The scroll error integration provides detailed context about where parsing failed within the binary structure [src/error.rs:17-18](), [src/error.rs:50-54]().

### I/O and Buffer Management Errors

Two variants handle data access issues:

**IO Errors (std feature only)**
- File not found or permission denied
- Disk read failures
- Network I/O issues for remote binaries

**BufferTooShort Errors**
- Explicit buffer size validation failures
- Tracks both required count and item type being parsed
- Provides specific context for debugging buffer allocation issues

Sources: [src/error.rs:19-24](), [src/error.rs:37-42](), [src/error.rs:64]()

## Error Propagation and Conversion

The error system implements automatic conversions from common external error types using the `From` trait:

```mermaid
graph TD
    subgraph "Error Conversion Chain"
        ExtError["External Errors"]
        GoblinError["goblin::Error"]
        
        subgraph "External Error Types"
            IOErr["std::io::Error"]
            ScrollErr["scroll::Error"] 
            IntErr["TryFromIntError"]
        end
        
        subgraph "Goblin Error Variants"
            IOVariant["Error::IO"]
            ScrollVariant["Error::Scroll"]
            MalformedVariant["Error::Malformed"]
        end
        
        IOErr --> IOVariant
        ScrollErr --> ScrollVariant
        IntErr --> MalformedVariant
        
        IOVariant --> GoblinError
        ScrollVariant --> GoblinError
        MalformedVariant --> GoblinError
    end
    
    subgraph "Result Type Usage"
        ParseResult["Result&lt;ParsedBinary&gt;"] --> ErrorOrSuccess{"Success or Error?"}
        ErrorOrSuccess -->|Error| ErrorHandling["Error Handling"]
        ErrorOrSuccess -->|Success| BinaryAnalysis["Binary Analysis"]
    end
```

Sources: [src/error.rs:37-54](), [src/error.rs:69-70]()

## Common Error Patterns by Format

Different binary formats exhibit characteristic error patterns:

### ELF Format Errors
- Section header table corruption leading to `Malformed` errors
- Dynamic symbol resolution failures causing `Scroll` errors
- Invalid program header alignments

### PE Format Errors  
- Import table corruption with invalid RVA values
- Certificate table parsing failures
- Resource directory traversal issues

### Mach-O Format Errors
- Load command size inconsistencies
- Fat binary architecture enumeration failures
- Symbol table offset validation errors

### Archive Format Errors
- Member header parsing failures
- Symbol index corruption
- Long filename handling issues

Sources: Based on error handling patterns throughout the codebase

## Debugging and Diagnostics

### Error Display Implementation

The `Display` trait implementation provides human-readable error messages that include relevant context:

- Magic number values are displayed in hexadecimal format
- Malformed errors include the descriptive message
- Buffer errors specify both the count and item type needed
- Underlying errors from scroll and I/O are preserved

[src/error.rs:56-67]()

### Error Source Chain

The `Error::source()` implementation maintains the error chain for debugging, allowing access to underlying `std::io::Error` and `scroll::Error` instances where applicable [src/error.rs:26-35]().

### Feature-Dependent Error Handling

Error handling behavior varies based on feature flags:

| Feature | Impact | Error Types Available |
|---------|--------|----------------------|
| `std` | Full I/O error support | All variants including `IO` |
| `alloc` | String-based error messages | `Malformed` with full context |
| `no_std` | Minimal error context | Core variants only |

Sources: [src/error.rs:20](), [src/error.rs:37]()

---

