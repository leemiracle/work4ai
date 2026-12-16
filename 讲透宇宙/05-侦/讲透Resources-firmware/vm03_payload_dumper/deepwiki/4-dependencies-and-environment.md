<!-- source: DeepWiki mcp.deepwiki.com · repo vm03/payload_dumper · page 4 Dependencies and Environment · fetched 2026-11-16 -->

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [old/.gitkeep](old/.gitkeep)
- [output/.gitkeep](output/.gitkeep)
- [requirements.txt](requirements.txt)

</details>



This document covers the Python dependencies, system requirements, and environment setup needed to run the payload_dumper system. It focuses on the specific libraries required for OTA payload processing and the directory structure expected by the application.

For deployment-specific configuration including Docker setup, see [Docker Configuration](#5.1). For detailed Python library usage within the processing engine, see [Processing Engine](#3.1).

## Dependency Overview

The payload_dumper system relies on a carefully curated set of Python libraries to handle various aspects of OTA payload processing, including compression, binary diffing, network I/O, and protocol buffer serialization.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core Processing Dependencies"
        protobuf["protobuf>=5.27.3<br/>Protocol Buffer Serialization"]
        six["six>=1.16.0<br/>Python 2/3 Compatibility"]
        bsdiff4["bsdiff4>=1.1.5<br/>Binary Diff Operations"]
    end
    
    subgraph "Compression Libraries"
        brotli["brotli>=1.1.0<br/>Brotli Compression"]
        zstandard["zstandard>=0.23.0<br/>Zstandard Compression"]
    end
    
    subgraph "I/O and Storage"
        fsspec["fsspec>=2023.0.0<br/>File System Abstraction"]
        requests["requests>=2.28.0<br/>HTTP Client"]
        aiohttp["aiohttp>=3.8.0<br/>Async HTTP Client"]
    end
    
    subgraph "Application Layer"
        payload_dumper["payload_dumper.py<br/>Main Processing Engine"]
        metadata_pb["update_metadata_pb2.py<br/>Generated Protocol Buffers"]
    end
    
    protobuf --> metadata_pb
    bsdiff4 --> payload_dumper
    brotli --> payload_dumper
    zstandard --> payload_dumper
    fsspec --> payload_dumper
    requests --> payload_dumper
    aiohttp --> payload_dumper
    six --> payload_dumper
```

Sources: [requirements.txt:1-8]()

## Core Dependencies

### Protocol Buffer and Serialization

| Library | Version | Purpose |
|---------|---------|---------|
| `protobuf` | >=5.27.3 | Serialization of `DeltaArchiveManifest` and related OTA metadata structures |
| `six` | >=1.16.0 | Python 2/3 compatibility utilities used throughout the codebase |

The `protobuf` library is essential for parsing the binary metadata format used in Android OTA payloads. The `update_metadata_pb2.py` module contains the generated protocol buffer classes that depend on this library.

### Binary Processing

| Library | Version | Purpose |
|---------|---------|---------|
| `bsdiff4` | >=1.1.5 | Binary diff operations for `SOURCE_BSDIFF` operation type |

The `bsdiff4` library enables differential updates by applying binary patches to existing partition images when processing incremental OTA updates.

### Compression Support

| Library | Version | Purpose |
|---------|---------|---------|
| `brotli` | >=1.1.0 | Brotli decompression for compressed operations |
| `zstandard` | >=0.23.0 | Zstandard decompression for compressed operations |

These compression libraries handle the various compression formats used in OTA payloads. The system also supports additional compression formats through Python's standard library (`lzma`, `bz2`, `gzip`).

### Storage and Network I/O

| Library | Version | Purpose |
|---------|---------|---------|
| `fsspec` | >=2023.0.0 | Abstract file system interface for local and remote sources |
| `requests` | >=2.28.0 | HTTP client for downloading remote payloads |
| `aiohttp` | >=3.8.0 | Asynchronous HTTP client for concurrent operations |

The `fsspec` library provides a unified interface for accessing files from various sources including local filesystem, HTTP URLs, and cloud storage (S3, GCS).

Sources: [requirements.txt:1-8]()

## System Requirements

### Dependency Resolution Flow

```mermaid
flowchart TD
    subgraph "Package Installation"
        pip["pip install -r requirements.txt"]
        pypi["Python Package Index<br/>PyPI Registry"]
    end
    
    subgraph "Core Dependencies"
        proto_dep["protobuf>=5.27.3<br/>update_metadata_pb2.py"]
        binary_dep["bsdiff4>=1.1.5<br/>Binary diff operations"]
        io_dep["fsspec>=2023.0.0<br/>open_payload_file()"]
    end
    
    subgraph "Compression Stack"
        brotli_dep["brotli>=1.1.0<br/>Brotli decompression"]
        zstd_dep["zstandard>=0.23.0<br/>Zstandard decompression"]
        stdlib["Python stdlib<br/>lzma, bz2, gzip"]
    end
    
    subgraph "Network Stack"
        http_sync["requests>=2.28.0<br/>Synchronous HTTP"]
        http_async["aiohttp>=3.8.0<br/>Asynchronous HTTP"]
    end
    
    pip --> pypi
    pypi --> proto_dep
    pypi --> binary_dep
    pypi --> io_dep
    pypi --> brotli_dep
    pypi --> zstd_dep
    pypi --> http_sync
    pypi --> http_async
    
    proto_dep --> stdlib
    binary_dep --> stdlib
    io_dep --> stdlib
```

Sources: [requirements.txt:1-8]()

### Python Version Requirements

The system requires Python 3.9.7 or compatible versions. This is specified in the Docker configuration which uses the `python:3.9.7-alpine3.14` base image.

### Memory and Storage Requirements

- **Memory**: Sufficient RAM to buffer partition images (typically 1-4GB depending on partition sizes)
- **Storage**: Space for input payloads and extracted partition images
- **Network**: Internet connectivity for downloading remote payloads (optional)

## Environment Setup

### Installation Process

```bash
# Install dependencies from requirements file
pip install -r requirements.txt

# Verify installation
python -c "import payload_dumper; print('Dependencies installed successfully')"
```

### Directory Structure Requirements

```mermaid
graph TB
    subgraph "Working Directory Structure"
        root["Project Root"]
        old_dir["old/<br/>Input partition images<br/>for differential updates"]
        output_dir["output/<br/>Generated partition images<br/>extracted from payload"]
        payload_file["payload.bin<br/>OTA update archive<br/>input file"]
    end
    
    subgraph "Directory Placeholders"
        old_keep["old/.gitkeep<br/>Ensures directory exists"]
        output_keep["output/.gitkeep<br/>Ensures directory exists"]
    end
    
    root --> old_dir
    root --> output_dir
    root --> payload_file
    old_dir --> old_keep
    output_dir --> output_keep
```

Sources: [old/.gitkeep:1](), [output/.gitkeep:1]()

### Required Directories

| Directory | Purpose | Required |
|-----------|---------|----------|
| `old/` | Contains original partition images for differential updates | Optional (for incremental OTA) |
| `output/` | Destination for extracted partition images | Yes (created automatically) |

The `.gitkeep` files in both directories ensure they exist in version control while remaining empty.

### Environment Variables

The system does not require specific environment variables but respects standard Python and system configurations:

- `PYTHONPATH`: For module resolution
- `HTTP_PROXY`/`HTTPS_PROXY`: For network requests through proxies
- `TMPDIR`: For temporary file storage during processing

Sources: [old/.gitkeep:1](), [output/.gitkeep:1](), [requirements.txt:1-8]()

---

