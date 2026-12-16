<!-- source: DeepWiki mcp.deepwiki.com · repo ssut/payload-dumper-go · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromeos_update_engine/update_metadata.pb.go](chromeos_update_engine/update_metadata.pb.go)
- [main.go](main.go)
- [payload.go](payload.go)

</details>



This document provides a comprehensive overview of the core components that make up the payload-dumper-go system. It explains the main system modules, how they interact, and the key data structures that enable the extraction of partitions from Android OTA payload files.

For information about installation and usage, refer to [Getting Started](#2). For more details on the parallelization implementation, see [Parallelization and Performance](#4).

## System Architecture

The following diagram illustrates the main components of the payload-dumper-go system and their relationships:

```mermaid
classDiagram
    class "Main" {
        main()
        extractPayloadBin()
        usage()
    }
    
    class "Payload" {
        file *os.File
        header *payloadHeader
        deltaArchiveManifest *DeltaArchiveManifest
        signatures *Signatures
        concurrency int
        requests chan *request
        Open()
        Init()
        readDataBlob()
        Extract()
        ExtractAll()
        worker()
    }
    
    class "payloadHeader" {
        Version uint64
        ManifestLen uint64
        MetadataSignatureLen uint32
        ReadFromPayload()
    }
    
    class "DeltaArchiveManifest" {
        Partitions []*PartitionUpdate
        BlockSize uint32
    }
    
    class "PartitionUpdate" {
        PartitionName string
        Operations []*InstallOperation
    }
    
    class "InstallOperation" {
        Type Type
        DataOffset uint64
        DataLength uint64
        SrcExtents []*Extent
        DstExtents []*Extent
        DataSha256Hash []byte
    }
    
    "Main" --> "Payload" : creates
    "Payload" --> "payloadHeader" : contains
    "Payload" --> "DeltaArchiveManifest" : parses
    "DeltaArchiveManifest" --> "PartitionUpdate" : contains
    "PartitionUpdate" --> "InstallOperation" : contains
```

Sources: [payload.go:31-49](), [main.go:47-122](), [chromeos_update_engine/update_metadata.pb.go:1257-1402]()

## Command Line Interface

The Command Line Interface (CLI) serves as the entry point to the application, handling user input and orchestrating the extraction workflow.

```mermaid
flowchart TD
    A["main()\nmain.go"] --> B["Parse command\nline arguments"]
    B --> C{"Input is ZIP?"}
    C -->|Yes| D["extractPayloadBin()\nExtract payload.bin"]
    C -->|No| E["Use input file directly"]
    D --> F["Create Payload object"]
    E --> F
    F --> G["payload.Open()\nOpen payload file"]
    G --> H["payload.Init()\nParse metadata"]
    H --> I{"List only?"}
    I -->|Yes| J["Display partition list\nExit"]
    I -->|No| K["Set concurrency"]
    K --> L{"Specific partitions?"}
    L -->|Yes| M["payload.ExtractSelected()"]
    L -->|No| N["payload.ExtractAll()"]
```

The CLI handles:

1. Command-line argument parsing with flags for listing partitions, specifying output directory, selecting specific partitions, and setting concurrency level
2. Extraction of payload.bin from ZIP files if needed
3. Creation and initialization of the Payload object
4. Orchestration of the extraction process

Sources: [main.go:47-121]()

## Payload Handler

The Payload Handler is the central component responsible for processing payload.bin files. It's implemented as the `Payload` struct in payload.go.

### Key Data Structures

```mermaid
classDiagram
    class "Payload" {
        Filename string
        file *os.File
        header *payloadHeader
        deltaArchiveManifest *DeltaArchiveManifest
        signatures *Signatures
        concurrency int
        metadataSize int64
        dataOffset int64
        initialized bool
        requests chan *request
        workerWG sync.WaitGroup
        progress *mpb.Progress
    }
    
    class "payloadHeader" {
        Version uint64
        ManifestLen uint64
        MetadataSignatureLen uint32
        Size uint64
        payload *Payload
    }
    
    class "request" {
        partition *PartitionUpdate
        targetDirectory string
    }
    
    "Payload" --> "payloadHeader" : contains
    "Payload" --> "request" : processes
```

Sources: [payload.go:31-49](), [payload.go:57-64](), [payload.go:26-29]()

### Initialization Process

The payload initialization process involves several key steps:

1. **Creating the Payload object** via `NewPayload(filename string)` ([payload.go:108-116]())
2. **Opening the payload file** with `Open()` ([payload.go:128-137]())
3. **Reading the header** and verifying the magic number ("CrAU")
4. **Parsing the manifest** using Protocol Buffers
5. **Reading signatures** for verification
6. **Calculating offsets** for data blobs

```mermaid
sequenceDiagram
    participant Main
    participant Payload
    participant Header
    participant Manifest
    
    Main->>Payload: NewPayload(filename)
    Main->>Payload: Open()
    Main->>Payload: Init()
    Payload->>Header: ReadFromPayload()
    Header-->>Payload: header info
    Payload->>Manifest: readManifest()
    Manifest-->>Payload: DeltaArchiveManifest
    Payload->>Payload: readMetadataSignature()
    Payload->>Payload: Calculate dataOffset
    Payload-->>Main: Initialization complete
```

Sources: [payload.go:169-209](), [payload.go:66-106](), [payload.go:139-167]()

## Extraction Process

The extraction process handles multiple partition updates concurrently using a worker pool pattern.

### Worker Pool Implementation

The Payload Handler implements a worker pool pattern for concurrent extraction:

1. A channel of `request` structs is created to queue partition extraction tasks
2. Worker goroutines are spawned (configurable number via `concurrency`)
3. Each worker processes requests from the channel until it's closed
4. A `sync.WaitGroup` is used to track completion of all tasks

```mermaid
flowchart TD
    A["ExtractAll()/ExtractSelected()"] --> B["Create request channel"]
    B --> C["Spawn worker goroutines"]
    C --> D["Queue partition requests"]
    D --> E["Wait for completion"]
    
    subgraph "Worker Pool"
        F["worker goroutine 1"] --> G["Process request"]
        H["worker goroutine 2"] --> I["Process request"]
        J["worker goroutine N"] --> K["Process request"]
    end
    
    D --> F
    D --> H
    D --> J
    G --> L["Extract partition"]
    I --> L
    K --> L
    L --> M["Signal completion via WaitGroup"]
```

Sources: [payload.go:332-348](), [payload.go:350-354](), [payload.go:355-390]()

### Partition Extraction

For each partition, the extraction process:

1. Opens an output file
2. Processes each operation in the partition's operation list
3. Applies operations based on their type (REPLACE, REPLACE_XZ, REPLACE_BZ, ZSTD, ZERO)
4. Verifies integrity using SHA-256 checksums

Each operation type has specific handling:

| Operation Type | Description | Implementation |
|----------------|-------------|----------------|
| REPLACE | Direct copy of data | [payload.go:259-268]() |
| REPLACE_XZ | XZ decompression | [payload.go:270-281]() |
| REPLACE_BZ | Bzip2 decompression | [payload.go:283-292]() |
| ZSTD | Zstandard decompression | [payload.go:294-303]() |
| ZERO | Write zeros to destination | [payload.go:305-315]() |

Sources: [payload.go:224-330]()

## Protocol Buffer Definitions

The Protocol Buffer definitions define the data structures used to parse the payload manifest:

```mermaid
classDiagram
    class "DeltaArchiveManifest" {
        BlockSize uint32
        MinorVersion uint32
        Partitions []*PartitionUpdate
        SignaturesOffset uint64
        SignaturesSize uint64
    }
    
    class "PartitionUpdate" {
        PartitionName string
        Operations []*InstallOperation
        OldPartitionInfo *PartitionInfo
        NewPartitionInfo *PartitionInfo
    }
    
    class "InstallOperation" {
        Type Type
        DataOffset uint64
        DataLength uint64
        SrcExtents []*Extent
        DstExtents []*Extent
        DataSha256Hash []byte
    }
    
    class "Extent" {
        StartBlock uint64
        NumBlocks uint64
    }
    
    class "PartitionInfo" {
        Size uint64
        Hash []byte
    }
    
    class "InstallOperation_Type" {
        <<enumeration>>
        REPLACE
        REPLACE_BZ
        REPLACE_XZ
        ZERO
        ZSTD
    }
    
    DeltaArchiveManifest --> "PartitionUpdate" : contains multiple
    PartitionUpdate --> "InstallOperation" : contains multiple
    PartitionUpdate --> "PartitionInfo" : references
    InstallOperation --> "InstallOperation_Type" : has type
    InstallOperation --> "Extent" : has extents
```

The Protocol Buffer definitions are generated from `update_metadata.proto` and provide a standardized way to parse the binary payload manifest.

Sources: [chromeos_update_engine/update_metadata.pb.go:114-178](), [chromeos_update_engine/update_metadata.pb.go:277-330](), [chromeos_update_engine/update_metadata.pb.go:434-564](), [chromeos_update_engine/update_metadata.pb.go:651-716](), [chromeos_update_engine/update_metadata.pb.go:1257-1402]()

## Data Flow

The following diagram illustrates how data flows through the system during the extraction process:

```mermaid
flowchart TD
    A["payload.bin file"] --> B["Header (CrAU)"]
    A --> C["DeltaArchiveManifest"]
    A --> D["Metadata Signatures"]
    A --> E["Data Blobs"]
    
    C --> F["List of PartitionUpdate"]
    F --> G["List of InstallOperation"]
    G --> H["Data Offsets"]
    
    H --> I["Read Data Blobs"]
    I --> J{"Operation Type?"}
    J -->|"REPLACE"| K["Direct Copy"]
    J -->|"REPLACE_XZ"| L["XZ Decompression"]
    J -->|"REPLACE_BZ"| M["BZip2 Decompression"]
    J -->|"ZSTD"| N["ZSTD Decompression"]
    J -->|"ZERO"| O["Write Zeros"]
    
    K & L & M & N & O --> P["Write to Partition Image"]
    P --> Q["Verify SHA-256 Checksum"]
```

Sources: [payload.go:211-222](), [payload.go:224-330]()

## Integration Between Components

The system's components integrate with each other through the following interactions:

1. **Main to Payload Handler**: The main CLI creates and initializes the Payload object
2. **Payload Handler to Protocol Buffers**: The Payload uses Protocol Buffers to parse the binary manifest
3. **Payload Handler to Worker Pool**: The extraction process distributes partition operations to worker goroutines
4. **Worker Pool to Decompression Libraries**: Workers use various libraries (XZ, BZip2, ZSTD) to decompress data

This modular design allows for:
- Easy extension to support new compression formats
- Tunable performance through configurable concurrency
- Clear separation of concerns between parsing, extraction, and decompression

Sources: [main.go:88-92](), [payload.go:139-150](), [payload.go:350-354](), [payload.go:270-303]()

## Summary

The core components of payload-dumper-go work together to provide an efficient system for extracting partitions from Android OTA payload files. The modular architecture separates concerns between the CLI, payload processing, and parallel extraction, while leveraging Protocol Buffers for standardized parsing of complex metadata.

The system's performance is enhanced through parallel processing via a worker pool pattern, and its flexibility is demonstrated through support for multiple compression algorithms and verification mechanisms to ensure data integrity.

---

