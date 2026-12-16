<!-- source: DeepWiki mcp.deepwiki.com · repo ssut/payload-dumper-go · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)
- [payload.go](payload.go)

</details>



## Purpose and Scope

payload-dumper-go is a high-performance utility designed to extract partition images from Android OTA (Over-The-Air) update files. This document provides a technical overview of the tool's architecture, components, and operational flow. It focuses on explaining how the tool parses and processes payload.bin files to extract partitions in parallel, resulting in significant performance advantages over other solutions.

For detailed information on installation and usage, see [Getting Started](#2).

Sources: [README.md:1-4]()

## System Architecture

The payload-dumper-go system consists of two main components: a command-line interface and a payload processor. These components work together to extract partition images from Android OTA payload files.

### High-Level Architecture Diagram

```mermaid
graph TD
    User(["User"]) -->|"invokes"| CLI["Command Line Interface<br/>main.go"]
    CLI -->|"creates"| Payload["Payload Handler<br/>NewPayload()"]
    CLI -->|"extracts if needed"| ZipHandler["ZIP Handler<br/>extractPayloadBin()"]
    Payload -->|"processes"| PayloadFile[("payload.bin")]
    Payload -->|"extracts"| Partitions[("Extracted Partitions<br/>.img files")]
    
    subgraph "Core Components"
        Payload -->|"reads"| Header["Payload Header<br/>payloadHeader"]
        Payload -->|"parses"| Manifest["DeltaArchiveManifest"]
        Payload -->|"creates"| WorkerPool["Worker Pool<br/>worker()"]
        Payload -->|"handles"| Operations["Install Operations<br/>REPLACE, REPLACE_XZ, etc."]
    end
    
    style CLI fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Payload fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Header fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Manifest fill:#f5f5f5,stroke:#333,stroke-width:1px
    style WorkerPool fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Operations fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [main.go:47-122](), [payload.go:31-45]()

## Core Components

### Command Line Interface

The CLI handles user input, manages command-line flags, and orchestrates the overall extraction workflow. It is responsible for:

1. Processing command-line arguments
2. Detecting and extracting payload.bin from ZIP files if necessary
3. Creating and initializing the Payload object
4. Determining which partitions to extract
5. Creating the output directory for extracted partitions

```mermaid
classDiagram
    class main {
        +main()
        +extractPayloadBin(filename string) string
        +usage()
    }
    
    class Payload {
        +Filename string
        +file *os.File
        +header *payloadHeader
        +deltaArchiveManifest *DeltaArchiveManifest
        +signatures *Signatures
        +concurrency int
        +metadataSize int64
        +dataOffset int64
        +initialized bool
        +requests chan *request
        +workerWG sync.WaitGroup
        +progress *mpb.Progress
        +NewPayload(filename string) *Payload
        +Open() error
        +Init() error
        +Extract(partition, out) error
        +ExtractAll(targetDirectory) error
        +ExtractSelected(targetDirectory, partitions) error
    }
    
    main --> Payload : creates
```

Sources: [main.go:47-128]()

### Payload Processing

The `Payload` struct is the core component responsible for handling the payload.bin file format. It implements methods for:

1. Opening and parsing the payload header
2. Extracting the Delta Archive Manifest (protobuf format)
3. Setting up a worker pool for parallel extraction
4. Processing different partition types and compression formats
5. Verifying data integrity through SHA256 checksums

Key structures and methods include:

| Structure/Method | Purpose |
|------------------|---------|
| `Payload` | Main struct representing a payload file |
| `payloadHeader` | Represents the header of a payload file with magic "CrAU" |
| `NewPayload()` | Factory function to create a new Payload instance |
| `Open()` | Opens the payload.bin file |
| `Init()` | Parses header and manifest data |
| `Extract()` | Extracts a specific partition |
| `ExtractAll()` | Extracts all available partitions |
| `worker()` | Worker function for parallel processing |

Sources: [payload.go:31-48](), [payload.go:108-115](), [payload.go:128-136](), [payload.go:169-209](), [payload.go:224-330]()

## Data Flow and Processing

### Payload Format and Processing Flow

```mermaid
flowchart TD
    A["User Input<br/>payload.bin or .zip"] --> B{"Is ZIP file?"}
    B -->|"Yes"| C["Extract payload.bin<br/>extractPayloadBin()"]
    B -->|"No"| D["Use file directly"]
    C --> E["Create Payload<br/>NewPayload()"]
    D --> E
    
    E --> F["Open payload file<br/>Open()"]
    F --> G["Initialize payload<br/>Init()"]
    G --> H{"List only?<br/>-l flag"}
    H -->|"Yes"| I["Display partition list"]
    H -->|"No"| J["Set concurrency<br/>SetConcurrency()"]
    
    J --> K{"Specific partitions?<br/>-p flag"}
    K -->|"Yes"| L["Extract selected<br/>ExtractSelected()"]
    K -->|"No"| M["Extract all<br/>ExtractAll()"]
    
    subgraph "Worker Pool Processing"
        L & M --> N["Create worker pool<br/>spawnExtractWorkers()"]
        N --> O["Process partitions<br/>in parallel"]
        O --> P["For each partition/operation"]
        P --> Q{"Operation type?"}
        Q -->|"REPLACE"| R["Copy data directly"]
        Q -->|"REPLACE_XZ"| S["Decompress with XZ"]
        Q -->|"REPLACE_BZ"| T["Decompress with Bzip2"]
        Q -->|"ZSTD"| U["Decompress with Zstd"]
        Q -->|"ZERO"| V["Write zeros"]
        R & S & T & U & V --> W["Verify SHA256 checksum"]
    end
```

Sources: [main.go:47-121](), [payload.go:224-330](), [payload.go:332-348](), [payload.go:350-386]()

### Payload File Structure

The payload.bin file has a specific format that the tool parses:

1. **Header** - Contains the magic number "CrAU" and version information
2. **Manifest** - Protobuf-encoded metadata describing partitions and operations
3. **Metadata Signature** - Optional cryptographic signature for verification
4. **Data Blobs** - Actual partition data (possibly compressed)

```mermaid
classDiagram
    class PayloadFile {
        +Header "CrAU"
        +ManifestLength
        +Manifest
        +MetadataSignature
        +DataBlobs
    }
    
    class DeltaArchiveManifest {
        +Partitions[] PartitionUpdate
        +block_size uint32
    }
    
    class PartitionUpdate {
        +partition_name string
        +operations[] InstallOperation
        +new_partition_info PartitionInfo
    }
    
    class InstallOperation {
        +type Type
        +data_offset int64
        +data_length int64
        +dst_extents[] Extent
        +data_sha256_hash bytes
    }
    
    class Type {
        REPLACE
        REPLACE_XZ
        REPLACE_BZ
        ZSTD
        ZERO
    }
    
    PayloadFile --> DeltaArchiveManifest
    DeltaArchiveManifest --> PartitionUpdate
    PartitionUpdate --> InstallOperation
    InstallOperation --> Type
```

Sources: [payload.go:51-55](), [payload.go:57-64](), [payload.go:139-150]()

## Parallelization and Performance

payload-dumper-go achieves high performance through efficient parallel processing. The tool:

1. Creates a worker pool based on the specified concurrency level
2. Distributes partition extraction tasks to workers
3. Each worker processes partitions independently
4. Provides progress bars for visual feedback on extraction progress

### Worker Pool Implementation

```mermaid
graph TD
    A["ExtractAll/ExtractSelected<br/>Creates worker pool"] --> B["requests channel<br/>p.requests"]
    
    B -->|"sends partition tasks"| C["Worker Pool<br/>spawnExtractWorkers()"]
    
    C -->|"spawns"| D["Worker 1<br/>worker()"]
    C -->|"spawns"| E["Worker 2<br/>worker()"]
    C -->|"spawns"| F["Worker 3<br/>worker()"]
    C -->|"spawns"| G["Worker 4<br/>worker()"]
    
    D & E & F & G -->|"process"| H["request<br/>partition + targetDirectory"]
    
    H -->|"extracts to"| I["Partition Image Files<br/>.img"]
    
    J["workerWG<br/>sync.WaitGroup"] -->|"tracks completion"| D & E & F & G
```

Sources: [payload.go:332-348](), [payload.go:350-354](), [payload.go:355-386](), [main.go:110-121]()

## Supported Operation Types

The tool supports various operation types for partition data:

| Operation Type | Description | Implementation |
|----------------|-------------|----------------|
| `REPLACE` | Direct copy of data | [payload.go:259-267]() |
| `REPLACE_XZ` | XZ compressed data | [payload.go:270-280]() |
| `REPLACE_BZ` | BZip2 compressed data | [payload.go:283-292]() |
| `ZSTD` | Zstandard compressed data | [payload.go:294-303]() |
| `ZERO` | Write zeros to partition | [payload.go:305-315]() |

Each operation reads data from the payload file, applies the appropriate decompression if needed, and verifies the SHA256 checksum before writing to the output file.

Sources: [payload.go:258-318]()

## Key Features

### Performance Optimization

payload-dumper-go is designed for high-performance extraction:

- Parallel extraction of multiple partitions simultaneously
- Efficient C implementations of decompression algorithms (especially for XZ)
- Memory-efficient streaming decompression
- Progress bars for monitoring extraction status

### Data Integrity

The tool ensures the integrity of extracted data through:

- SHA256 checksum verification for each operation
- Validation of decompressed data size
- Proper handling of different operation types

### Versatility

The tool supports various input formats and extraction options:

- Direct payload.bin files
- ZIP files containing payload.bin
- Selective extraction of specific partitions
- Configurable concurrency levels
- Custom output directory specification

Sources: [README.md:5-18](), [payload.go:322-326](), [main.go:51-65]()

## Limitations

- Incremental OTA (delta) payloads are not currently supported
- Requires the `xz` library to be installed on the system for XZ decompression
- SSD storage is recommended for optimal performance

Sources: [README.md:20-22](), [README.md:15-18]()

This overview provides a comprehensive introduction to the payload-dumper-go tool, explaining its architecture, components, and operation. For detailed usage instructions and installation guidance, refer to [Getting Started](#2).

---

