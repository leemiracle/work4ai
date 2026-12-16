<!-- source: DeepWiki mcp.deepwiki.com · repo dscharrer/innoextract · page 5 Stream Processing Pipeline · fetched 2026-11-16 -->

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

