<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · extra page Compression Handlers · fetched 2026-11-16 -->

# Compression Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/unblob/handlers/compression/_ucl.py](python/unblob/handlers/compression/_ucl.py)
- [python/unblob/handlers/compression/gzip.py](python/unblob/handlers/compression/gzip.py)
- [python/unblob/handlers/compression/qnx_deflate.py](python/unblob/handlers/compression/qnx_deflate.py)
- [tests/handlers/compression/test_bzip2.py](tests/handlers/compression/test_bzip2.py)
- [tests/handlers/compression/test_compress.py](tests/handlers/compression/test_compress.py)
- [tests/handlers/compression/test_ucl.py](tests/handlers/compression/test_ucl.py)
- [tests/integration/compression/bzip2/__input__/multiblock.bzip2](tests/integration/compression/bzip2/__input__/multiblock.bzip2)
- [tests/integration/compression/qnx_deflate/lzo_compression/__input__/lorem_ipsum.deflated](tests/integration/compression/qnx_deflate/lzo_compression/__input__/lorem_ipsum.deflated)
- [tests/integration/compression/qnx_deflate/lzo_compression/__output__/lorem_ipsum.deflated_extract/lorem_ipsum.uncompressed](tests/integration/compression/qnx_deflate/lzo_compression/__output__/lorem_ipsum.deflated_extract/lorem_ipsum.uncompressed)
- [tests/integration/compression/qnx_deflate/ucl_compression/__input__/lorem_ipsum_ulc.deflated](tests/integration/compression/qnx_deflate/ucl_compression/__input__/lorem_ipsum_ulc.deflated)
- [tests/integration/compression/qnx_deflate/ucl_compression/__output__/lorem_ipsum_ulc.deflated_extract/lorem_ipsum_ulc.uncompressed](tests/integration/compression/qnx_deflate/ucl_compression/__output__/lorem_ipsum_ulc.deflated_extract/lorem_ipsum_ulc.uncompressed)

</details>



This page documents the compression handler subsystem of unblob, which is responsible for identifying and extracting compressed data from binary blobs. Compression handlers are a specific type of format handler that deal with compression-only formats (as opposed to archive formats covered in [Archive Handlers](2.3.1) or filesystem formats covered in [Filesystem Handlers](2.3.3)).

## Overview

Compression handlers identify and extract data compressed with various compression algorithms. They are a critical component of unblob's ability to analyze firmware images, which often contain compressed sections to reduce storage requirements. 

Unlike archive formats that may contain multiple files, compression formats typically represent a single compressed data stream. The primary challenge for compression handlers is accurately determining the boundaries of compressed data, especially for formats that don't have explicit end markers.

```mermaid
graph TD
    subgraph "Handler Hierarchy"
        BaseHandler["Handler (Base Class)"]
        StructHandler["StructHandler"]
        DirectoryHandler["DirectoryHandler"]
        
        BaseHandler -->|extends| StructHandler
        BaseHandler -->|extends| DirectoryHandler
    end
    
    subgraph "Compression Handlers"
        BZip2Handler["BZip2Handler"]
        GZipHandler["GZipHandler"]
        UnixCompressHandler["UnixCompressHandler"]
        QNXDeflateHandler["QNXDeflateHandler"]
        MultiVolumeGzipHandler["MultiVolumeGzipHandler"]
    end
    
    StructHandler -->|implemented by| QNXDeflateHandler
    BaseHandler -->|implemented by| BZip2Handler
    BaseHandler -->|implemented by| GZipHandler
    BaseHandler -->|implemented by| UnixCompressHandler
    DirectoryHandler -->|implemented by| MultiVolumeGzipHandler
```

Sources: [python/unblob/handlers/compression/qnx_deflate.py:67-67](), [python/unblob/handlers/compression/gzip.py:106-106](), [python/unblob/handlers/compression/gzip.py:192-192](), [tests/handlers/compression/test_bzip2.py:4-4](), [tests/handlers/compression/test_compress.py:4-4]()

## Compression Handler Workflow

Compression handlers follow a standard workflow for identifying and extracting compressed data. Most utilize the `calculate_chunk` method to determine the exact end of a stream by either parsing headers or performing a dry-run decompression.

```mermaid
sequenceDiagram
    participant Finder as "ChunkFinder"
    participant Handler as "CompressionHandler"
    participant File as "File"
    participant Extractor as "Extractor"
    
    Finder->>Handler: calculate_chunk(file, offset)
    Handler->>File: read/seek to find boundaries
    Note over Handler, File: Some handlers (GZIP) use SingleMemberGzipReader
    Note over Handler, File: Some handlers (QNX) parse filehdr_t
    Handler-->>Finder: ValidChunk(start, end)
    Finder->>Extractor: extract(inpath, outdir)
    Extractor->>File: Write decompressed content
```

Sources: [python/unblob/handlers/compression/qnx_deflate.py:89-101](), [python/unblob/handlers/compression/gzip.py:169-189](), [tests/handlers/compression/test_bzip2.py:179-185]()

## Supported Compression Formats

The following compression formats are supported by unblob:

| Handler Class | Magic / Pattern | Algorithm | Implementation Detail |
| :--- | :--- | :--- | :--- |
| `BZip2Handler` | `BZ` | BZip2 | Handles bit-shifted end markers [tests/handlers/compression/test_bzip2.py:6-12]() |
| `GZIPHandler` | `1F 8B 08` | DEFLATE | Uses `SingleMemberGzipReader` [python/unblob/handlers/compression/gzip.py:112-156]() |
| `UnixCompressHandler` | `1F 9D` | LZW | Custom `unlzw` implementation [tests/handlers/compression/test_compress.py:4-33]() |
| `QNXDeflateHandler` | `iwlyfmbp` | LZO / UCL | Block-based compression [python/unblob/handlers/compression/qnx_deflate.py:67-84]() |
| `XZHandler` | `FD 37 7A 58 5A 00` | LZMA2 | Container format |

Sources: [python/unblob/handlers/compression/qnx_deflate.py:71-72](), [python/unblob/handlers/compression/gzip.py:112-119](), [tests/handlers/compression/test_bzip2.py:6-7](), [tests/handlers/compression/test_compress.py:11-11]()

## BZip2 Handler

The BZip2 handler is designed to handle the complexity of block-based compression where markers might not be byte-aligned.

### Key Implementation Details
- **Magic**: Starts with `BZ` followed by `h` and a digit (1-9) representing block size [tests/handlers/compression/test_bzip2.py:6-7]().
- **Stream Recovery**: The handler can identify the end of a stream even if followed by garbage or multiple concatenated streams [tests/handlers/compression/test_bzip2.py:78-106]().
- **Bit-Alignment**: It accounts for the `STREAM_END_MAGIC` being bit-shifted (up to 7 bits) within the final byte [tests/handlers/compression/test_bzip2.py:50-65]().

Sources: [tests/handlers/compression/test_bzip2.py:1-211]()

## QNX Deflate Handler

The `QNXDeflateHandler` handles compressed files from Blackberry QNX systems. These files use a block-based format with either LZO or UCL algorithms.

### Data Structures
The handler uses `StructParser` with C-style definitions to navigate the compressed blocks:
- `filehdr_t`: Main file header containing signature, uncompressed size (`usize`), and compression type (`cmptype`) [python/unblob/handlers/compression/qnx_deflate.py:26-32]().
- `cmphdr_t`: Header for each compressed block containing offsets to the `next` block and sizes [python/unblob/handlers/compression/qnx_deflate.py:34-39]().

### Extraction Flow
The `QNXDeflateExtractor` determines the algorithm based on the `cmptype` field:
- `cmptype == 0`: Uses `LZOCompressor` [python/unblob/handlers/compression/qnx_deflate.py:57-57]().
- `cmptype != 0`: Uses `UCLDecompressor` [python/unblob/handlers/compression/qnx_deflate.py:57-57]().

```mermaid
flowchart TD
    A["QNXDeflateExtractor.extract"] --> B["Read filehdr_t"]
    B --> C{"cmptype == 0?"}
    C -- Yes --> D["LZOCompressor"]
    C -- No --> E["UCLDecompressor"]
    D --> F["Loop: Read cmphdr_t"]
    E --> F
    F --> G["Read compressed_part"]
    G --> H["Write decompressed to FileSystem"]
    H --> I{"cmphdr.next == 0?"}
    I -- No --> F
    I -- Yes --> J["Return ExtractResult"]
```

Sources: [python/unblob/handlers/compression/qnx_deflate.py:49-64](), [python/unblob/handlers/compression/qnx_deflate.py:25-45]()

## UCL Decompressor

Unblob includes a pure-Python implementation of the UCL decompression algorithm (NRV2B mode), as it is often used in embedded systems and QNX environments.

### Implementation Details
- **BitReader**: A helper class that manages bit-level access to the compressed byte stream [python/unblob/handlers/compression/_ucl.py:4-30]().
- **Literal Runs**: Processes raw bytes when the control bit is 1 [python/unblob/handlers/compression/_ucl.py:39-42]().
- **Match Decoding**: Decodes match offsets and lengths using variable-length bit sequences [python/unblob/handlers/compression/_ucl.py:44-71]().
- **End Marker**: The stream terminates when the decoded `match_offset` equals `0xFFFFFFFF` [python/unblob/handlers/compression/_ucl.py:105-106]().

Sources: [python/unblob/handlers/compression/_ucl.py:1-114](), [tests/handlers/compression/test_ucl.py:1-98]()

## GZip Handler

The GZip handler provides robust extraction for single and multi-volume GZip streams.

### Single Member Handling
The handler uses `SingleMemberGzipReader` to ensure it stops reading immediately at the end of a single GZip member. This prevents `BadGzipFile` errors when GZip streams are followed by trailing garbage or other non-GZip data [python/unblob/handlers/compression/gzip.py:10-16]().

### Multi-Volume Support
The `MultiVolumeGzipHandler` identifies volumes based on a glob pattern `*.gz.*` [python/unblob/handlers/compression/gzip.py:196-196](). It uses `MultiGZIPExtractor` which leverages `7z` to concatenate and extract the multi-part archive [python/unblob/handlers/compression/gzip.py:94-103]().

### Metadata Extraction
The handler can extract the original filename embedded in the GZip header if the `FLAG_NAME` bit is set [python/unblob/handlers/compression/gzip.py:57-82]().

Sources: [python/unblob/handlers/compression/gzip.py:1-214]()

## Unix Compress Handler

The `UnixCompressHandler` identifies the legacy LZW-based `.Z` format.

### Validation and Chunking
- **Header**: Validates the 3-byte header (`1F 9D`) and the modes/flags byte [tests/handlers/compression/test_compress.py:11-27]().
- **unlzw**: A dry-run decompression function used to calculate the exact size of the compressed stream. It validates code sizes (9-16 bits) and detects corruption [tests/handlers/compression/test_compress.py:30-64]().

Sources: [tests/handlers/compression/test_compress.py:1-65]()

---

