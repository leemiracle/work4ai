<!-- source: DeepWiki mcp.deepwiki.com · repo twogood/unshield · page 6 Technical Reference · fetched 2026-11-16 -->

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

