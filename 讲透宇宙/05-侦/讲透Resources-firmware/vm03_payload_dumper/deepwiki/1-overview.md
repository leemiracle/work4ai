<!-- source: DeepWiki mcp.deepwiki.com · repo vm03/payload_dumper · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [payload_dumper.py](payload_dumper.py)

</details>



## Purpose and Scope

The payload_dumper system is a Python-based tool designed to extract partition images from Android and ChromeOS Over-the-Air (OTA) update payloads. It processes `payload.bin` files contained within OTA packages to generate individual partition images such as `system.img`, `boot.img`, and `vendor.img`.

This document provides a high-level overview of the system architecture and core components. For detailed usage instructions and command-line examples, see [User Guide](#2). For technical implementation details of the processing engine, see [Processing Engine](#3.1).

## System Architecture

The payload_dumper system consists of a single-file Python application with modular processing capabilities and flexible deployment options.

### Core System Components

```mermaid
graph TB
    subgraph "Input Layer"
        LocalFile["Local payload.bin"]
        RemoteURL["Remote URLs<br/>(http/https/s3/gs)"]
        ZipArchive["ZIP Archives<br/>(local or remote)"]
    end
    
    subgraph "Processing Engine"
        OpenPayload["open_payload_file()"]
        ParseManifest["DeltaArchiveManifest<br/>Parser"]
        DumpPart["dump_part()"]
        DataForOp["data_for_op()"]
    end
    
    subgraph "Protocol Buffer Layer"
        UpdateMetadata["update_metadata_pb2<br/>Protocol Definitions"]
    end
    
    subgraph "Output Layer"
        PartitionImages["Partition Images<br/>*.img files"]
        OutputDir["output/ directory"]
    end
    
    LocalFile --> OpenPayload
    RemoteURL --> OpenPayload
    ZipArchive --> OpenPayload
    
    OpenPayload --> ParseManifest
    ParseManifest --> DumpPart
    DumpPart --> DataForOp
    
    UpdateMetadata --> ParseManifest
    
    DataForOp --> PartitionImages
    PartitionImages --> OutputDir
```

**Sources:** [payload_dumper.py:85-127](), [payload_dumper.py:195-223](), [payload_dumper.py:225-282](), [update_metadata_pb2.py:1]()

### Data Processing Pipeline

The system processes OTA payloads through a structured pipeline that handles different operation types and compression formats.

```mermaid
flowchart TD
    subgraph "Input Processing"
        PayloadBin["payload.bin"]
        MagicCheck["Magic Header Validation<br/>'CrAU'"]
        ManifestRead["Manifest Reading<br/>DeltaArchiveManifest"]
    end
    
    subgraph "Operation Types"
        ReplaceOps["REPLACE Operations<br/>REPLACE_XZ, REPLACE_BZ, ZSTD"]
        DiffOps["Differential Operations<br/>SOURCE_COPY, SOURCE_BSDIFF"]
        UtilityOps["Utility Operations<br/>ZERO, DISCARD"]
    end
    
    subgraph "Compression Handling"
        LzmaDecomp["lzma.LZMADecompressor"]
        ZstdDecomp["zstandard.ZstdDecompressor"]
        Bz2Decomp["bz2.BZ2Decompressor"]
        BrotliDecomp["brotli.decompress"]
    end
    
    subgraph "Binary Patching"
        BsdiffCore["bsdiff4.core.patch"]
        Bsdf2Read["bsdf2_read_patch()"]
    end
    
    PayloadBin --> MagicCheck
    MagicCheck --> ManifestRead
    ManifestRead --> ReplaceOps
    ManifestRead --> DiffOps
    ManifestRead --> UtilityOps
    
    ReplaceOps --> LzmaDecomp
    ReplaceOps --> ZstdDecomp
    ReplaceOps --> Bz2Decomp
    ReplaceOps --> BrotliDecomp
    
    DiffOps --> BsdiffCore
    BsdiffCore --> Bsdf2Read
```

**Sources:** [payload_dumper.py:129-193](), [payload_dumper.py:244-264](), [payload_dumper.py:34-72]()

## Core Components

### Main Processing Engine

The primary processing logic is contained within [payload_dumper.py]() and consists of several key functions:

| Function | Purpose | Lines |
|----------|---------|--------|
| `main()` | Command-line interface and orchestration | [225-282]() |
| `open_payload_file()` | Unified file access abstraction | [85-127]() |
| `dump_part()` | Partition processing coordinator | [195-223]() |
| `data_for_op()` | Operation execution engine | [129-193]() |

### Protocol Buffer Integration

The system uses Protocol Buffers to parse OTA metadata through the `update_metadata_pb2` module. The main data structure is `DeltaArchiveManifest`, which contains partition definitions and operation sequences.

```mermaid
graph LR
    subgraph "Protocol Buffer Schema"
        DeltaArchiveManifest["DeltaArchiveManifest"]
        PartitionUpdate["PartitionUpdate"]
        InstallOperation["InstallOperation"]
        Extent["Extent"]
    end
    
    subgraph "Python Objects"
        DamInstance["dam = um.DeltaArchiveManifest()"]
        PartLoop["for part in dam.partitions"]
        OpLoop["for op in part.operations"]
        ExtentAccess["op.dst_extents, op.src_extents"]
    end
    
    DeltaArchiveManifest --> DamInstance
    PartitionUpdate --> PartLoop
    InstallOperation --> OpLoop
    Extent --> ExtentAccess
```

**Sources:** [payload_dumper.py:22](), [payload_dumper.py:263-264](), [payload_dumper.py:268-279](), [update_metadata_pb2.py]()

### File System Abstraction

The `open_payload_file()` function provides a unified interface for accessing payload files from multiple sources:

- **Local files:** Direct file system access
- **Remote URLs:** HTTP/HTTPS, S3, Google Cloud Storage via `fsspec`
- **ZIP archives:** Automatic extraction of `payload.bin` from compressed archives
- **Combined sources:** Remote ZIP files containing payload data

**Sources:** [payload_dumper.py:85-127]()

## Supported Operation Types

The system handles multiple OTA operation types, each with specific processing logic:

| Operation Type | Purpose | Implementation |
|----------------|---------|----------------|
| `REPLACE` | Direct data replacement | [payload_dumper.py:151-153]() |
| `REPLACE_XZ` | LZMA-compressed replacement | [payload_dumper.py:136-140]() |
| `REPLACE_BZ` | Bzip2-compressed replacement | [payload_dumper.py:146-150]() |
| `ZSTD` | Zstandard-compressed replacement | [payload_dumper.py:141-145]() |
| `SOURCE_COPY` | Copy data from source partition | [payload_dumper.py:154-162]() |
| `SOURCE_BSDIFF` | Binary diff from source partition | [payload_dumper.py:163-184]() |
| `BROTLI_BSDIFF` | Brotli-compressed binary diff | [payload_dumper.py:163-184]() |
| `ZERO` | Fill blocks with zeros | [payload_dumper.py:185-188]() |

**Sources:** [payload_dumper.py:129-193]()

## Deployment Architecture

The system supports both direct Python execution and containerized deployment:

```mermaid
graph TB
    subgraph "Development Environment"
        PythonScript["payload_dumper.py"]
        Requirements["requirements.txt"]
        ProtoFiles["update_metadata_pb2.py"]
    end
    
    subgraph "Docker Container"
        BaseImage["python:3.9.7-alpine3.14"]
        WorkDir["/app WORKDIR"]
        EntryPoint["payload_dumper.py ENTRYPOINT"]
    end
    
    subgraph "Runtime Dependencies"
        FsSpec["fsspec (remote files)"]
        Compression["brotli, zstandard, lzma, bz2"]
        BinaryDiff["bsdiff4"]
        Protobuf["protobuf"]
    end
    
    PythonScript --> BaseImage
    Requirements --> BaseImage
    ProtoFiles --> BaseImage
    
    BaseImage --> WorkDir
    WorkDir --> EntryPoint
    
    Requirements --> FsSpec
    Requirements --> Compression
    Requirements --> BinaryDiff
    Requirements --> Protobuf
```

**Sources:** [Dockerfile](), [requirements.txt](), [payload_dumper.py:1-23]()

---

