<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · extra page Filesystem Handlers · fetched 2026-11-16 -->

# Filesystem Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/unblob/handlers/archive/qnap/_qnap.py](python/unblob/handlers/archive/qnap/_qnap.py)
- [python/unblob/handlers/archive/qnap/qnap_nas.py](python/unblob/handlers/archive/qnap/qnap_nas.py)
- [python/unblob/handlers/archive/qnap/qnap_networking.py](python/unblob/handlers/archive/qnap/qnap_networking.py)
- [python/unblob/handlers/filesystem/android/erofs.py](python/unblob/handlers/filesystem/android/erofs.py)
- [python/unblob/handlers/filesystem/extfs.py](python/unblob/handlers/filesystem/extfs.py)
- [python/unblob/handlers/filesystem/squashfs.py](python/unblob/handlers/filesystem/squashfs.py)
- [python/unblob/handlers/filesystem/ufs.py](python/unblob/handlers/filesystem/ufs.py)
- [python/unblob/handlers/filesystem/yaffs.py](python/unblob/handlers/filesystem/yaffs.py)
- [tests/handlers/filesystem/test_extfs.py](tests/handlers/filesystem/test_extfs.py)
- [tests/handlers/filesystem/test_romfs.py](tests/handlers/filesystem/test_romfs.py)
- [tests/integration/archive/qnap/qnap_networking/__input__/sample.img](tests/integration/archive/qnap/qnap_networking/__input__/sample.img)
- [tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted](tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted)
- [tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted_extract/gzip.uncompressed](tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted_extract/gzip.uncompressed)
- [tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted_extract/gzip.uncompressed_extract/testfile.txt](tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted_extract/gzip.uncompressed_extract/testfile.txt)
- [tests/integration/filesystem/android/erofs/__input__/foo_zero_build_time_nsec.erofs.img](tests/integration/filesystem/android/erofs/__input__/foo_zero_build_time_nsec.erofs.img)
- [tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs](tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs)
- [tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs_extract/bar.txt](tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs_extract/bar.txt)
- [tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs_extract/notes/apple.pdf](tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs_extract/notes/apple.pdf)
- [tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/5120-6144.padding](tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/5120-6144.padding)
- [tests/integration/filesystem/android/erofs/__output__/foo_zero_build_time_nsec.erofs.img_extract/bar.txt](tests/integration/filesystem/android/erofs/__output__/foo_zero_build_time_nsec.erofs.img_extract/bar.txt)
- [tests/integration/filesystem/android/erofs/__output__/foo_zero_build_time_nsec.erofs.img_extract/notes/apple.pdf](tests/integration/filesystem/android/erofs/__output__/foo_zero_build_time_nsec.erofs.img_extract/notes/apple.pdf)
- [tests/integration/filesystem/extfs/__input__/clusterfuzz-testcase-minimized-search_chunks_fuzzer-5641994765664256](tests/integration/filesystem/extfs/__input__/clusterfuzz-testcase-minimized-search_chunks_fuzzer-5641994765664256)
- [tests/integration/filesystem/ufs/solaris_ufs1/__input__/solaris_ufs1_min.img](tests/integration/filesystem/ufs/solaris_ufs1/__input__/solaris_ufs1_min.img)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/empty_file](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/empty_file)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/foo.txt](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/foo.txt)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/fruits/apple/apple1](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/fruits/apple/apple1)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/fruits/orange/orange1](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/fruits/orange/orange1)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/symlink_foo](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/symlink_foo)

</details>



## Purpose and Overview

Filesystem handlers in unblob are specialized components responsible for identifying and extracting data from filesystem formats encountered within binary blobs. These handlers implement the detection logic for various filesystem formats like SquashFS, JFFS2, ExtFS, and others. They form part of the larger handler system that identifies different types of embedded data structures in firmware images and other binary files.

For information about other types of handlers such as archive formats or compression formats, see 2.3.1 Archive Handlers and 2.3.2 Compression Handlers.

## Architecture

Filesystem handlers fit into the unblob architecture as a specific category of format handlers used by the core processing engine to identify and extract filesystem data.

### Component Relationship Diagram
Title: Filesystem Handler Architecture and Data Flow
```mermaid
graph TD
    subgraph "Core Processing Flow"
        ProcessFile["process_file"]
        Finder["Chunk Finder"]
        ExtractionEngine["Extraction Engine"]
        
        ProcessFile -->|uses| Finder
        ProcessFile -->|uses| ExtractionEngine
    end
    
    subgraph "Handler System"
        Handlers["Handlers"]
        FilesystemHandlers["Filesystem Handlers"]
        
        Handlers -->|includes| FilesystemHandlers
    end
    
    subgraph "Filesystem Handler Entities"
        SquashFS["_SquashFSBase"]
        EXTFS["EXTHandler"]
        YAFFS["YAFFSHandler"]
        EROFS["EROFSHandler"]
        UFS["UFSHandler"]
        
        FilesystemHandlers --> SquashFS
        FilesystemHandlers --> EXTFS
        FilesystemHandlers --> YAFFS
        FilesystemHandlers --> EROFS
        FilesystemHandlers --> UFS
    end
    
    Finder -->|invokes| Handlers
    ExtractionEngine -->|executes| Extractor["Extractor.extract()"]
```
Sources: [python/unblob/handlers/filesystem/squashfs.py:72-75](), [python/unblob/handlers/filesystem/extfs.py:34-35](), [python/unblob/handlers/filesystem/yaffs.py:23-32](), [python/unblob/handlers/filesystem/android/erofs.py:43-44]()

## Handler Implementation Structure

Filesystem handlers typically inherit from the `StructHandler` class, which provides functionality for handling binary structures. Each handler implements specific methods to identify, validate, and extract data from a particular filesystem format.

### Class Hierarchy and Structure
Title: Filesystem Handler Class Structure
```mermaid
classDiagram
    class Handler {
        +NAME: str
        +PATTERNS: List
        +calculate_chunk(file, start_offset)
    }
    
    class StructHandler {
        +HEADER_STRUCT: str
        +C_DEFINITIONS: str
        +parse_header(file, endian)
        +is_valid_header(header)
    }
    
    Handler <|-- StructHandler
    StructHandler <|-- EROFSHandler
    StructHandler <|-- EXTHandler
    StructHandler <|-- UFSHandler
    StructHandler <|-- SquashFSv1Handler
    Handler <|-- YAFFSHandler
    Handler <|-- QnapHandler
```
Sources: [python/unblob/handlers/filesystem/android/erofs.py:43-44](), [python/unblob/handlers/filesystem/extfs.py:34-35](), [python/unblob/handlers/filesystem/ufs.py:341-342](), [python/unblob/handlers/filesystem/yaffs.py:2415-2416](), [python/unblob/handlers/archive/qnap/qnap_nas.py:79-80]()

## Supported Filesystem Formats

Unblob supports a wide range of filesystem formats commonly found in embedded systems.

| Format | Handler Class | Extractor / Implementation | Key Logic |
|--------|--------------|-----------|-----------|
| EROFS | `EROFSHandler` | `fsck.erofs` | Magic at offset 0x400 [python/unblob/handlers/filesystem/android/erofs.py:40-45]() |
| ExtFS | `EXTHandler` | `debugfs` | Validates OS type and block sizes [python/unblob/handlers/filesystem/extfs.py:93-117]() |
| UFS | `UFSHandler` | `UFSFileSystem` | Supports UFS1, UFS2, and Solaris variants [python/unblob/handlers/filesystem/ufs.py:341-350]() |
| YAFFS | `YAFFSHandler` | `YAFFSFileSystem` | Reconstructs tree from OOB/Spare data [python/unblob/handlers/filesystem/yaffs.py:2415-2430]() |
| SquashFS | `SquashFSv1-4` | `sasquatch` | Handles multiple versions and padding [python/unblob/handlers/filesystem/squashfs.py:72-100]() |
| QNAP NAS | `QnapHandler` | `QnapNasExtractor` | Uses Hyperscan to find footer patterns [python/unblob/handlers/archive/qnap/qnap_nas.py:79-109]() |

## Key Implementation Details

### 1. Header Validation and Pattern Matching
Handlers use `PATTERNS` to locate the filesystem start. Some filesystems have the magic bytes at an offset (e.g., EROFS at 0x400). Unblob uses `PATTERN_MATCH_OFFSET` to adjust the chunk start relative to the found pattern.

Example: `EROFSHandler` uses `-0x400` to ensure the chunk starts at the beginning of the image, not at the superblock [python/unblob/handlers/filesystem/android/erofs.py:40-54]().

### 2. Chunk Calculation
Calculating the end of a filesystem is critical for recursive extraction.
- **ExtFS**: Calculates size as `s_blocks_count_lo * (1024 << s_log_block_size)` [python/unblob/handlers/filesystem/extfs.py:125-127]().
- **SquashFS**: Attempts to detect padding (4096 or 1024 bytes) after the `bytes_used` field to include trailing zeros in the chunk [python/unblob/handlers/filesystem/squashfs.py:84-94]().
- **YAFFS**: Iterates through the file to find the last valid object header or data chunk [python/unblob/handlers/filesystem/yaffs.py:2436-2450]().

### 3. Custom FileSystem Abstractions
For formats where external tools are insufficient, unblob implements internal `FileSystem` classes.
- **YAFFS**: Implements `YAFFSFileSystem` which parses `yaffs1_obj_hdr` and `yaffs2_obj_hdr` to reconstruct the directory tree [python/unblob/handlers/filesystem/yaffs.py:51-132]().
- **UFS**: Uses `UFSFileSystem` to handle different superblock locations (e.g., 0x0, 0x2000, 0x4000) across BSD and Solaris variants [python/unblob/handlers/filesystem/ufs.py:25-154]().

## Example: YAFFS Handler Complexity
YAFFS is unique because metadata is often stored in "spare" (Out-of-Band) areas of NAND flash. The `YAFFSHandler` must:
1. Detect page and spare sizes (e.g., 2048/64) [python/unblob/handlers/filesystem/yaffs.py:45-46]().
2. Identify endianness and ECC presence [python/unblob/handlers/filesystem/yaffs.py:36-39]().
3. Parse packed tags (`yaffs2_packed_tags`) to associate data chunks with file IDs [python/unblob/handlers/filesystem/yaffs.py:134-140]().

Sources: [python/unblob/handlers/filesystem/yaffs.py:45-140](), [python/unblob/handlers/filesystem/yaffs.py:2415-2450]()

## Testing
Filesystem handlers are verified using integration tests with known images.
- **RomFS**: Tests validate checksum logic and string extraction [tests/handlers/filesystem/test_romfs.py:7-43]().
- **ExtFS**: Fuzzing tests ensure the handler doesn't crash on malformed superblocks [tests/integration/extfs/__input__/clusterfuzz-testcase-minimized-search_chunks_fuzzer-5641994765664256]().
- **UFS**: Integration tests verify file content and symlink extraction for Solaris UFS1 [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/symlink_foo:1-4]().

Sources: [tests/handlers/filesystem/test_romfs.py:1-43](), [python/unblob/handlers/filesystem/romfs.py:1-10](), [tests/integration/filesystem/ufs/solaris_ufs1/__input__/solaris_ufs1_min.img:1-4]()

---

