# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



This page provides instructions for installing, configuring, and using payload-dumper-go to extract partitions from Android OTA (Over-The-Air) payload files. For information about the core components and internal architecture, see [Core Components](#3).

## Prerequisites

Before using payload-dumper-go, ensure you have the following dependencies installed:

- `xz`: The only external dependency required, used for decompression

Additionally, for optimal performance:
- Using an SSD is highly recommended, as HDD speed can be a bottleneck during extraction

Sources: [README.md:16-18]()

## Installation

There are several ways to install payload-dumper-go depending on your operating system.

### Linux and macOS (From releases)

1. Download the latest binary from the [releases page](https://github.com/ssut/payload-dumper-go/releases)
2. Extract the contents to a directory on your system
3. Make the binary executable:
   ```bash
   chmod +x payload-dumper-go
   ```
4. Add the directory to your PATH environment variable:
   ```bash
   export PATH=$PATH:/path/to/payload-dumper-go
   ```
   
> **Note:** To make the PATH change permanent, add the export command to your shell profile file (e.g., `.bashrc` or `.zshrc`).

### macOS (Homebrew)

For macOS users with Homebrew installed, simply run:

```bash
brew install payload-dumper-go
```

### Windows

1. Download the latest binary from the [releases page](https://github.com/ssut/payload-dumper-go/releases)
2. Extract the contents to a directory on your system
3. Add the directory to your system PATH:
   - Open Start menu and search for "Environment Variables"
   - Click "Edit the system environment variables"
   - Click the "Environment Variables" button
   - Under "System Variables", edit the "Path" variable
   - Add the path to the directory containing the extracted binary
   - Click "OK" on all windows to save changes

Sources: [README.md:24-59]()

## Basic Usage

The general command syntax for payload-dumper-go is:

```bash
payload-dumper-go [options] [inputfile]
```

Where `[inputfile]` can be either:
- A direct `payload.bin` file
- A ZIP archive containing a `payload.bin` file (like an OTA package)

Sources: [main.go:124-128]()

## Command-Line Options

payload-dumper-go supports the following command-line options:

| Option | Shorthand | Description | Default |
|--------|-----------|-------------|---------|
| `--concurrency` | `-c` | Number of worker threads for parallel extraction | 4 |
| `--list` | `-l` | Show list of partitions without extracting | false |
| `--output` | `-o` | Set custom output directory | timestamp-based directory name |
| `--partitions` | `-p` | Extract only specified partitions (comma-separated) | all partitions |

Sources: [main.go:57-65]()

## Usage Workflow

Here's a diagram showing the typical workflow when using payload-dumper-go:

```mermaid
flowchart TD
    A["Input File"] -->|"ZIPfile.zip"| B["Extract payload.bin"]
    A -->|"payload.bin"| C["Process directly"]
    B --> D["Parse Payload"]
    C --> D
    D --> E{"List only mode?"}
    E -->|"Yes (-l flag)"| F["Display partitions list"]
    E -->|"No"| G["Setup extraction"]
    G --> H{"Specific partitions?"}
    H -->|"Yes (-p flag)"| I["Extract selected partitions"]
    H -->|"No"| J["Extract all partitions"]
    I --> K["Output files to directory"]
    J --> K
```

Sources: [main.go:47-121]()

## Command Line Arguments to Program Flow

This diagram shows how command-line arguments map to the internal processing flow:

```mermaid
flowchart TD
    A["payload-dumper-go"] --> B["flag.Parse()"]
    B --> C{"Input is ZIP?"}
    C -->|"Yes"| D["extractPayloadBin()"]
    C -->|"No"| E["Use directly"]
    D & E --> F["NewPayload()"]
    F --> G["payload.Open()"]
    F --> H["payload.Init()"]
    H --> I{"list flag (-l)?"}
    I -->|"Yes"| J["Exit after listing"]
    I -->|"No"| K["Create output directory"]
    K --> L["payload.SetConcurrency(concurrency)"]
    L --> M{"partitions flag (-p)?"}
    M -->|"Yes"| N["payload.ExtractSelected()"]
    M -->|"No"| O["payload.ExtractAll()"]
```

Sources: [main.go:47-121](), [main.go:15-45]()

## Example Usage

### Listing Partitions

To list all partitions in a payload.bin file without extracting:

```bash
payload-dumper-go -l path/to/payload.bin
```

Or for a ZIP file containing payload.bin:

```bash
payload-dumper-go -l path/to/ota.zip
```

### Extracting All Partitions

To extract all partitions from a payload file:

```bash
payload-dumper-go path/to/payload.bin
```

### Extracting Specific Partitions

To extract only the system and vendor partitions:

```bash
payload-dumper-go -p system,vendor path/to/payload.bin
```

### Setting Output Directory

To specify a custom output directory:

```bash
payload-dumper-go -o extracted_partitions path/to/payload.bin
```

### Adjusting Concurrency

To increase extraction speed on systems with more CPU cores:

```bash
payload-dumper-go -c 8 path/to/payload.bin
```

Sources: [main.go:47-121]()

## Extraction Process

When extracting partitions, payload-dumper-go performs the following steps:

1. Opens and parses the input file (extracting from ZIP if necessary)
2. Reads the payload manifest to identify available partitions
3. Creates worker threads according to the concurrency setting
4. Processes each partition with checksum verification
5. Writes extracted files to the output directory

The extraction process displays a progress bar for each partition being extracted.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Payload as "Payload Handler"
    participant Workers as "Worker Pool"
    participant FS as "File System"
    
    User->>CLI: Execute with arguments
    CLI->>Payload: Create new Payload object
    CLI->>Payload: Open payload file
    CLI->>Payload: Initialize payload
    
    alt List only mode
        Payload->>CLI: Return partition list
        CLI->>User: Display partitions
    else Extract mode
        CLI->>FS: Create output directory
        CLI->>Payload: Set concurrency
        
        alt Extract selected partitions
            CLI->>Payload: ExtractSelected()
        else Extract all partitions
            CLI->>Payload: ExtractAll()
        end
        
        Payload->>Workers: Create worker pool
        loop For each partition
            Payload->>Workers: Assign extraction tasks
            Workers->>FS: Write extracted files
        end
        
        Payload->>CLI: Return completion status
        CLI->>User: Display completion
    end
```

Sources: [main.go:47-121]()

## Limitations

- Incremental OTA (delta) payloads are not currently supported

Sources: [README.md:20-22]()

## Performance Considerations

payload-dumper-go achieves high performance through parallel processing of partition extraction. By default, it uses 4 worker threads, but this can be adjusted using the `-c` option.

For optimum performance:
- Use an SSD rather than HDD
- Adjust concurrency based on your system's CPU cores (higher values may improve performance on multi-core systems)
- The tool uses external `xz` instead of pure Go implementation for significantly faster decompression

Sources: [README.md:11-13](), [README.md:112-153]()

---

# Page: Core Components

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

# Page: Payload Processing

# Payload Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromeos_update_engine/update_metadata.pb.go](chromeos_update_engine/update_metadata.pb.go)
- [payload.go](payload.go)

</details>



## Purpose and Scope

This document details how payload-dumper-go processes Android OTA (Over-The-Air) payload files, extracting partitions from these files. It covers the payload file structure, parsing logic, extraction workflow, and operation types. For information about the command-line interface that invokes this processing, see [Command Line Interface](#3.2).

## Payload File Structure

Android OTA updates use a structured binary format for distributing system updates. The payload.bin file follows a specific structure defined in the Chromium OS update engine.

```mermaid
graph TD
    subgraph "payload.bin File Structure"
        header["Header"]
        manifest["Manifest"]
        metaSig["Metadata Signature"]
        data["Data Blobs"]
        paySig["Payload Signatures"]
        
        header --> manifest --> metaSig --> data --> paySig
    end

    subgraph "Header Components"
        magic["Magic ('CrAU')"]
        version["Version (8 bytes)"]
        manifestLen["Manifest Length (8 bytes)"]
        metaSigLen["Metadata Signature Length (4 bytes)"]
        
        magic --> version --> manifestLen --> metaSigLen
    end

    subgraph "Manifest Components (DeltaArchiveManifest)"
        blockSize["BlockSize (usually 4096)"]
        sigOffset["SignaturesOffset"]
        sigSize["SignaturesSize"]
        minorVer["MinorVersion"]
        partitions["Partitions[]"]
    end
```

Sources: [payload.go:51-55](), [chromeos_update_engine/update_metadata.pb.go:17-52](), [payload.go:31-49]()

## Payload Processing Workflow

The payload processing follows a sequential workflow of initialization, verification, and extraction.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Payload as "Payload Struct"
    participant Header as "payloadHeader"
    participant Manifest as "DeltaArchiveManifest"
    participant Workers as "Worker Pool"

    Client->>Payload: NewPayload(filename)
    Client->>Payload: Open()
    Client->>Payload: Init()
    
    Payload->>Header: ReadFromPayload()
    Header-->>Payload: Return header info
    
    Payload->>Manifest: readManifest()
    Manifest-->>Payload: Return manifest data
    
    Payload->>Payload: readMetadataSignature()
    
    Note over Payload: Payload initialized
    
    Client->>Payload: ExtractAll() or ExtractSelected()
    
    Payload->>Workers: Create worker pool
    Payload->>Workers: Send extraction requests
    
    loop For each partition
        Workers->>Payload: Extract(partition, outFile)
        loop For each operation
            Payload->>Payload: Process operation (REPLACE, REPLACE_XZ, etc.)
            Payload->>Payload: Verify checksum
        end
    end
    
    Workers-->>Payload: Extraction complete
    Payload-->>Client: Return result
```

Sources: [payload.go:108-115](), [payload.go:128-136](), [payload.go:169-209](), [payload.go:388-390]()

## Core Components

### Payload Struct

The `Payload` struct is the central component that manages the entire extraction process.

| Field | Type | Description |
|-------|------|-------------|
| Filename | string | Path to the payload.bin file |
| file | *os.File | File handle for the payload |
| header | *payloadHeader | Contains parsed header information |
| deltaArchiveManifest | *DeltaArchiveManifest | Contains partition information |
| signatures | *Signatures | Contains signature information |
| concurrency | int | Number of worker threads for extraction |
| metadataSize | int64 | Size of metadata section |
| dataOffset | int64 | Offset where actual data blobs start |
| initialized | bool | Whether the payload has been initialized |
| requests | chan *request | Channel for worker requests |
| workerWG | sync.WaitGroup | For synchronizing workers |
| progress | *mpb.Progress | For displaying progress bars |

Sources: [payload.go:31-49]()

### payloadHeader Struct

The `payloadHeader` struct represents the binary header of the payload file.

| Field | Type | Description |
|-------|------|-------------|
| Version | uint64 | Payload format version (must be 2) |
| ManifestLen | uint64 | Length of the manifest protobuf |
| MetadataSignatureLen | uint32 | Length of the metadata signature |
| Size | uint64 | Size of the header |
| payload | *Payload | Reference to parent Payload struct |

Sources: [payload.go:57-64]()

## Initialization Process

The payload processing begins with initialization, which includes opening the file, parsing the header, and reading the manifest.

```mermaid
graph TD
    subgraph "Payload Initialization"
        NewPayload["NewPayload(filename)"] --> Open["Open()"]
        Open --> Init["Init()"]
        Init --> ReadHeader["header.ReadFromPayload()"]
        ReadHeader --> ReadManifest["readManifest()"]
        ReadManifest --> ReadSignature["readMetadataSignature()"]
        ReadSignature --> UpdateSizes["Update metadataSize & dataOffset"]
        UpdateSizes --> ListPartitions["List available partitions"]
    end
```

The initialization stages are:

1. **Creation**: `NewPayload` creates a new Payload struct with default settings
2. **Opening**: `Open` opens the payload.bin file for reading
3. **Initialization**: `Init` parses the header, manifest, and signatures
   - Verifies the magic number "CrAU"
   - Checks payload version (must be 2)
   - Reads manifest length and metadata signature length
   - Parses the DeltaArchiveManifest protobuf
   - Calculates offsets for data access

Sources: [payload.go:108-209]()

## Extraction Process

Once initialized, the payload processor can extract partitions either selectively or all at once.

```mermaid
graph TD
    subgraph "Partition Extraction Flow"
        ExtractMethod["ExtractAll() or ExtractSelected()"]
        CreateWorkers["Create worker pool"]
        SendRequests["Send partition extraction requests"]
        WaitCompletion["Wait for workers to complete"]
        
        ExtractMethod --> CreateWorkers
        CreateWorkers --> SendRequests
        SendRequests --> WaitCompletion
        
        subgraph "Worker Pool (Per Partition)"
            Worker["worker()"]
            OpenOutput["Open output file"]
            Extract["Extract(partition, outFile)"]
            
            Worker --> OpenOutput
            OpenOutput --> Extract
        end
        
        subgraph "Extract Method (Per Operation)"
            ReadOperation["Read install operation"]
            DetermineType["Determine operation type"]
            ProcessData["Process data (copy/decompress)"]
            VerifyChecksum["Verify SHA256 checksum"]
            
            ReadOperation --> DetermineType
            DetermineType --> ProcessData
            ProcessData --> VerifyChecksum
        end
    end
```

The extraction process uses a worker pool pattern:

1. `ExtractAll` or `ExtractSelected` methods create a pool of worker goroutines
2. Each worker processes partition extraction requests from a channel
3. For each partition, the `Extract` method:
   - Processes each operation in sequence
   - Reads data from the correct offset
   - Applies the appropriate operation (copy, decompress, etc.)
   - Verifies checksums

Sources: [payload.go:224-330](), [payload.go:349-386]()

## Operation Types

The payload processing supports various operation types for installing partition data:

| Operation Type | Description | Processing Method |
|----------------|-------------|-------------------|
| REPLACE | Direct replacement with raw data | Direct copy from payload to output |
| REPLACE_XZ | Replacement with XZ compressed data | XZ decompression |
| REPLACE_BZ | Replacement with BZip2 compressed data | BZip2 decompression |
| ZSTD | Replacement with Zstandard compressed data | Zstandard decompression |
| ZERO | Write zeros to the destination | Generate zeros |

Each operation type is handled differently during extraction. The system determines the appropriate action based on the operation type and applies the corresponding processing:

```mermaid
flowchart TD
    op["InstallOperation"]
    type{"Operation Type"}
    replace["Handle REPLACE: Copy directly"]
    xz["Handle REPLACE_XZ: XZ decompression"]
    bz["Handle REPLACE_BZ: BZip2 decompression"]
    zstd["Handle ZSTD: Zstandard decompression"]
    zero["Handle ZERO: Write zeros"]
    verify["Verify SHA256 checksum"]
    
    op --> type
    type -->|"REPLACE"| replace
    type -->|"REPLACE_XZ"| xz
    type -->|"REPLACE_BZ"| bz
    type -->|"ZSTD"| zstd
    type -->|"ZERO"| zero
    
    replace --> verify
    xz --> verify
    bz --> verify
    zstd --> verify
    zero --> verify
```

Sources: [payload.go:258-316](), [chromeos_update_engine/update_metadata.pb.go:114-141]()

## Data Integrity Verification

The system ensures data integrity through SHA256 checksum verification for each operation:

1. Data is processed through a TeeReader that simultaneously writes to:
   - The output file
   - A SHA256 hash calculator
2. After processing, the calculated hash is compared with the expected hash from the operation metadata
3. If the hashes don't match, the extraction fails with an error

This verification ensures that extracted data matches the expected content, protecting against corruption.

Sources: [payload.go:255-256](), [payload.go:322-326]()

## Parallel Processing

The system implements parallel processing to improve extraction performance:

```mermaid
graph TD
    subgraph "Parallel Extraction Architecture"
        main["Main Thread"]
        requests["Channel: requests"]
        
        subgraph "Worker Pool"
            worker1["Worker 1"]
            worker2["Worker 2"]
            workerN["Worker N"]
        end
        
        main -->|"Send partition\nrequests"| requests
        requests -->|"partition 1"| worker1
        requests -->|"partition 2"| worker2
        requests -->|"partition N"| workerN
        
        worker1 -->|"Extract()"| p1["output1.img"]
        worker2 -->|"Extract()"| p2["output2.img"]
        workerN -->|"Extract()"| pN["outputN.img"]
    end
```

Key implementation details:

1. The `SetConcurrency` method configures the number of worker threads (default: 4)
2. A channel of `request` structs is used to distribute work
3. Workers are spawned using goroutines
4. A `sync.WaitGroup` coordinates completion of all extraction tasks
5. Each worker processes partitions independently, allowing parallel extraction

Sources: [payload.go:118-126](), [payload.go:332-348](), [payload.go:350-390]()

## Data Blob Reading

The system reads data blobs from specific offsets in the payload file:

1. The `readDataBlob` method reads a slice of data at a specific offset and length
2. Data offsets are relative to the start of the data section (after metadata)
3. For each operation, the data offset is calculated as `dataOffset + operation.DataOffset`
4. The `io.SectionReader` is used to efficiently read specific portions of the file

Sources: [payload.go:211-222](), [payload.go:256]()

This architecture allows for efficient processing of large payload files without loading the entire file into memory at once.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



This document provides a comprehensive guide to the command-line interface of payload-dumper-go, covering all available options, arguments, and usage patterns. For information about the underlying payload processing system, see [Payload Processing](#3.1).

## Overview

The payload-dumper-go tool provides a command-line interface for extracting partitions from Android OTA payload files. The CLI serves as the entry point for the application, handling user input and orchestrating the extraction workflow. The CLI is implemented in the main package and is responsible for parsing command-line arguments, processing input files, and coordinating the extraction process.

Sources: [main.go:1-13]()

## Command-Line Options

The following options are available when running payload-dumper-go:

| Option | Shorthand | Default | Description |
|--------|-----------|---------|-------------|
| `--concurrency` | `-c` | 4 | Number of multiple workers to extract partitions in parallel |
| `--list` | `-l` | false | Show list of partitions in payload.bin without extracting |
| `--output` | `-o` | | Set output directory for extracted partitions (defaults to timestamp-based directory) |
| `--partitions` | `-p` | | Dump only selected partitions (comma-separated list) |

Sources: [main.go:57-64]()

## Basic Usage

The basic syntax for running the tool is:

```
payload-dumper-go [options] <input-file>
```

Where `<input-file>` can be:
- A direct payload.bin file
- A ZIP archive containing a payload.bin file

If no arguments are provided, the tool displays usage information via the `usage()` function and exits.

Sources: [main.go:124-128](), [main.go:67-69]()

## CLI Workflow

### CLI Processing Flow Diagram

```mermaid
flowchart TD
    A["User Input"] --> B["Parse Command-Line Arguments using flag package"]
    B --> C["Check if input file exists: os.Stat()"]
    C --> D{"Is file a ZIP? strings.HasSuffix()"}
    D -->|"Yes"| E["extractPayloadBin() function"]
    D -->|"No"| F["Use direct file path"]
    E & F --> G["NewPayload() - Create Payload object"]
    G --> H["payload.Open() and payload.Init()"]
    H --> I{"list flag enabled?"}
    I -->|"Yes"| J["Display partitions & Exit"]
    I -->|"No"| K["Create output directory"]
    K --> L["payload.SetConcurrency(concurrency)"]
    L --> M{"partitions flag set?"}
    M -->|"Yes"| N["payload.ExtractSelected()"]
    M -->|"No"| O["payload.ExtractAll()"]
```

The CLI workflow follows these steps:

1. Parse command-line arguments using the `flag` package
2. Validate the input file existence using `os.Stat()`
3. Determine if the input is a ZIP file or direct payload.bin
4. If ZIP, extract the payload.bin to a temporary location using `extractPayloadBin()`
5. Create a Payload object with `NewPayload()` and initialize it
6. If `--list` option is set, display partitions and exit
7. Create an output directory if not specified
8. Set the concurrency level for parallel extraction using `payload.SetConcurrency()`
9. Extract selected partitions or all partitions based on options

Sources: [main.go:47-122]()

## Input File Processing

### ZIP File Handling

When a ZIP file is provided as input, the tool automatically:

1. Opens the ZIP archive using `zip.OpenReader()`
2. Searches for payload.bin inside the archive
3. Extracts it to a temporary location using `os.CreateTemp()` in the OS temp directory
4. Uses this temporary file for processing
5. Removes the temporary file with `os.Remove()` when done via `defer`

```mermaid
flowchart TD
    A["extractPayloadBin(filename)"] --> B["zip.OpenReader(filename)"]
    B --> C["Search for 'payload.bin' in zip files"]
    C --> D["Open zipped file"]
    D --> E["Create temporary file with os.CreateTemp()"]
    E --> F["Copy payload.bin to temp file with io.Copy()"]
    F --> G["Return temporary file path"]
    H["main()"] --> I["Call extractPayloadBin()"]
    I --> J["Process payload.bin"]
    J --> K["Schedule temp file cleanup with defer os.Remove()"]
```

Sources: [main.go:15-45](), [main.go:77-85]()

## Component Interaction

### CLI to Core Component Interaction

The CLI interacts with the core components as follows:

```mermaid
classDiagram
    class main {
        +main()
        +extractPayloadBin(zipfile string) string
        +usage()
    }
    
    class Payload {
        +Filename string
        +SetConcurrency(concurrency int)
        +GetConcurrency() int
        +Open() error
        +Init() error
        +ExtractSelected(targetDir string, partitions []string) error
        +ExtractAll(targetDir string) error
    }
    
    main --> Payload : "Creates with NewPayload()"
    main --> Payload : "Configures with SetConcurrency()"
    main --> Payload : "Calls extraction methods"
```

The main function creates a `Payload` object using the `NewPayload()` function, then calls various methods on this object to perform the extraction operations. The main CLI code acts as a coordinator, delegating the actual payload processing to the `Payload` object.

Sources: [main.go:88-92](), [main.go:110-121]()

## Usage Examples

### Extract All Partitions

To extract all partitions from a payload.bin file:

```
payload-dumper-go payload.bin
```

This will create a timestamped directory (e.g., `extracted_20230601_120000`) and extract all partitions in the payload file to this directory.

Sources: [main.go:117-120]()

### List Available Partitions

To see a list of available partitions without extracting:

```
payload-dumper-go -l payload.bin
```

This will display the names and sizes of all partitions in the payload file without extracting them.

Sources: [main.go:94-96]()

### Extract Selected Partitions

To extract only specific partitions:

```
payload-dumper-go -p "system,vendor,boot" payload.bin
```

This will extract only the specified partitions (system, vendor, and boot in this example) to the output directory.

Sources: [main.go:113-116]()

### Custom Output Directory

To specify a custom output directory:

```
payload-dumper-go -o extracted_partitions payload.bin
```

This will extract partitions to the specified directory `extracted_partitions` instead of the default timestamped directory.

Sources: [main.go:100-108]()

### Adjust Worker Count

To adjust the number of parallel workers for improved performance:

```
payload-dumper-go -c 8 payload.bin
```

This sets the concurrency to 8 workers, which can improve extraction speed on systems with more CPU cores.

Sources: [main.go:110-111]()

## Error Handling

The CLI implements error handling for various scenarios:

1. **Missing input file**: If no input file is specified, the tool displays usage information
2. **File not found**: If the specified file does not exist, an error message is displayed
3. **Invalid ZIP archive**: If the input is a ZIP file but is not valid, an error message is shown
4. **Missing payload.bin**: If the ZIP archive does not contain payload.bin, an error is reported
5. **Directory creation failure**: If the output directory cannot be created, an error is displayed

All errors are reported through `log.Fatal()`, which terminates the program with a non-zero exit code after displaying the error message.

Sources: [main.go:72-74](), [main.go:17-19](), [main.go:80-84](), [main.go:105-107]()

## Performance Considerations

The CLI automatically configures the application to use all available CPU cores by calling `runtime.GOMAXPROCS(runtime.NumCPU())`, which ensures optimal performance on multi-core systems. Additionally, the concurrency parameter allows users to fine-tune the number of worker goroutines used for parallel extraction.

Sources: [main.go:48](), [main.go:57-58]()

---

# Page: Metadata Formats

# Metadata Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromeos_update_engine/update_metadata.pb.go](chromeos_update_engine/update_metadata.pb.go)
- [update_metadata.proto](update_metadata.proto)

</details>



This document describes the metadata formats used in payload-dumper-go for processing Android OTA (Over-The-Air) update packages. It covers the structure of payload files, protocol buffer definitions, and the relationships between different metadata components that enable partition extraction.

## Payload File Structure

The payload file (typically named `payload.bin`) follows a specific format defined in the Android update engine. This format contains metadata that describes all operations needed to update a system to a specific version.

```mermaid
graph TD
    A["Payload File Structure"] -->|"Header (Magic = 'CrAU')"| B["File Format Version<br>(Payload Major Version)"]
    B --> C["Manifest Size"]
    C --> D["Metadata Signature Size<br>(if version >= 2)"]
    D --> E["DeltaArchiveManifest<br>(Protobuf, Not Compressed)"]
    E --> F["Metadata Signature"]
    F --> G["Data Blobs"]
    G --> H["Payload Signatures"]
    
    style A stroke-width:2px
    style E stroke-width:2px
```

Sources: [update_metadata.proto:17-51]()

The payload file structure begins with a magic header "CrAU" followed by version information and size fields. The most important part is the `DeltaArchiveManifest` protobuf message which contains all the information needed to process the partitions.

## Protocol Buffer Definitions

payload-dumper-go uses Protocol Buffers (protobuf) to define and parse the metadata structures. The main definitions are in `update_metadata.proto`, which is compiled to Go code in `update_metadata.pb.go`.

### Key Protobuf Messages

| Message Name | Purpose | Key Fields |
|--------------|---------|------------|
| `DeltaArchiveManifest` | Main container for update information | `partitions`, `block_size`, `minor_version` |
| `PartitionUpdate` | Describes update for a single partition | `partition_name`, `operations`, `new_partition_info` |
| `InstallOperation` | Individual operation to perform | `type`, `data_offset`, `data_length`, `dst_extents` |
| `Extent` | Represents block ranges | `start_block`, `num_blocks` |

Sources: [chromeos_update_engine/update_metadata.pb.go:1257-1402](), [update_metadata.proto:400-449]()

## Data Structure Relationships

The following diagram illustrates the relationships between the main metadata structures used in the payload-dumper-go tool:

```mermaid
classDiagram
    class DeltaArchiveManifest {
        +uint32 block_size
        +uint32 minor_version
        +PartitionUpdate[] partitions
    }
    
    class PartitionUpdate {
        +string partition_name
        +PartitionInfo old_partition_info
        +PartitionInfo new_partition_info
        +InstallOperation[] operations
    }
    
    class InstallOperation {
        +Type type
        +uint64 data_offset
        +uint64 data_length
        +Extent[] src_extents
        +Extent[] dst_extents
        +bytes data_sha256_hash
    }
    
    class Extent {
        +uint64 start_block
        +uint64 num_blocks
    }
    
    class PartitionInfo {
        +uint64 size
        +bytes hash
    }
    
    DeltaArchiveManifest "1" --> "*" PartitionUpdate: contains
    PartitionUpdate "1" --> "*" InstallOperation: contains
    PartitionUpdate --> PartitionInfo: old_info
    PartitionUpdate --> PartitionInfo: new_info
    InstallOperation "1" --> "*" Extent: src_extents
    InstallOperation "1" --> "*" Extent: dst_extents
```

Sources: [chromeos_update_engine/update_metadata.pb.go:277-432](), [chromeos_update_engine/update_metadata.pb.go:651-893](), [chromeos_update_engine/update_metadata.pb.go:1257-1402]()

## Operation Types

The `InstallOperation` message defines various operation types that determine how data should be processed during extraction. These operation types are used by payload-dumper-go to handle different kinds of data transformations.

```mermaid
graph LR
    A["InstallOperation Types"] --> B["REPLACE"]
    A --> C["REPLACE_BZ"]
    A --> D["REPLACE_XZ"]
    A --> E["SOURCE_COPY"]
    A --> F["SOURCE_BSDIFF"]
    A --> G["ZERO"]
    A --> H["DISCARD"]
    A --> I["ZSTD"]
    
    style A stroke-width:2px
```

Sources: [chromeos_update_engine/update_metadata.pb.go:114-141](), [update_metadata.proto:151-180]()

### Operation Type Descriptions

| Operation Type | Description | Supported Version |
|----------------|-------------|-------------------|
| `REPLACE` | Replace destination extents with attached data | All versions |
| `REPLACE_BZ` | Replace destination with bzip2-decompressed data | All versions |
| `REPLACE_XZ` | Replace destination with xz-decompressed data | Minor version ≥ 3 or Major version ≥ 2 |
| `SOURCE_COPY` | Copy data from source to target partition | Minor version ≥ 2 |
| `SOURCE_BSDIFF` | Apply binary diff from source to target | Minor version ≥ 2 |
| `ZERO` | Write zeros to the destination | Minor version ≥ 4 |
| `DISCARD` | Discard blocks (data undefined) | Minor version ≥ 4 |
| `ZSTD` | Replace with Zstandard-compressed data | Minor version ≥ 9 |

Sources: [update_metadata.proto:62-87](), [chromeos_update_engine/update_metadata.pb.go:114-141]()

## Metadata Processing Flow

The following diagram illustrates how payload-dumper-go processes the metadata structures:

```mermaid
flowchart TD
    A["Open payload.bin file"] --> B["Parse header (Magic 'CrAU')"]
    B --> C["Read manifest size and format version"]
    C --> D["Parse DeltaArchiveManifest protobuf"]
    D --> E["Iterate through partitions"]
    
    E --> F["For each PartitionUpdate"]
    F --> G["Create output file"]
    G --> H["Process InstallOperations"]
    
    H --> I["For each InstallOperation"]
    I --> J{"Determine operation type"}
    
    J --> K["REPLACE: Copy data directly"]
    J --> L["REPLACE_BZ: Decompress with bzip2"]
    J --> M["REPLACE_XZ: Decompress with xz"]
    J --> N["ZSTD: Decompress with zstd"]
    J --> O["Other operations..."]
    
    K & L & M & N & O --> P["Write data to output file"]
    P --> Q["Verify checksum"]
    
    style D stroke-width:2px
    style F stroke-width:2px
    style I stroke-width:2px
```

Sources: [chromeos_update_engine/update_metadata.pb.go:17-91](), [update_metadata.proto:17-91]()

## Extent Representation

The `Extent` structure is used to efficiently represent block ranges on the storage device. It stores a starting block and the number of blocks in the range, providing a compact way to reference data locations.

```mermaid
graph TD
    A["Extent Structure"] --> B["start_block: uint64"]
    A --> C["num_blocks: uint64"]
    
    D["Example Representation"] --> E["Logical File Blocks: 9, 10, 11, 2, 18, 12"]
    E --> F["Encoded as Extents:"]
    F --> G["{start_block: 9, num_blocks: 3}"]
    F --> H["{start_block: 2, num_blocks: 1}"]
    F --> I["{start_block: 18, num_blocks: 1}"]
    F --> J["{start_block: 12, num_blocks: 1}"]
```

Sources: [update_metadata.proto:98-114](), [chromeos_update_engine/update_metadata.pb.go:277-331]()

## Version Compatibility

The payload format supports different versions, with specific features available in each version:

- **Major version**: Distinguishes between different incompatible format changes
- **Minor version**: Indicates backward-compatible changes and determines which operation types are supported

The minor version (also called "delta version") indicates whether the payload is a full update (version 0) or a delta/incremental update (versions > 0).

Sources: [chromeos_update_engine/update_metadata.pb.go:1260-1273](), [update_metadata.proto:421-423]()

## Using Metadata in payload-dumper-go

In payload-dumper-go, the metadata structures are used to:

1. Parse the payload file header
2. Deserialize the DeltaArchiveManifest protobuf
3. Extract information about available partitions
4. Process each partition's InstallOperations to extract the partition data
5. Verify the integrity of extracted data using checksums

The tool handles different operation types appropriately, decompressing data as needed based on the operation type.

Sources: [chromeos_update_engine/update_metadata.pb.go:1260-1402]()

---

# Page: Parallelization and Performance

# Parallelization and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [payload.go](payload.go)

</details>



## Purpose and Scope

This document explains how payload-dumper-go achieves high-performance partition extraction through parallelization, efficient decompression, and optimized I/O handling. It covers the worker pool implementation, decompression strategies, and performance considerations. For information about the core payload processing system, see [Payload Processing](#3.1). For details on the specific operation types and decompression algorithms, see [Operation Types and Decompression](#4.2).

## Parallelization Architecture

payload-dumper-go uses a worker pool pattern to parallelize the extraction of partitions from OTA payload files. This approach significantly accelerates the extraction process, especially for large payload files containing multiple partitions.

```mermaid
flowchart TD
    subgraph "Main Process"
        A["ExtractAll/ExtractSelected"]
        B["Create worker pool"]
        C["Queue partition requests"]
        D["Wait for completion"]
    end
    
    subgraph "Worker Pool (N workers)"
        W1["Worker 1"]
        W2["Worker 2"]
        WN["Worker N"]
        RC["requests channel"]
    end
    
    subgraph "Per-Partition Processing"
        E["Extract partition"]
        F["Process operations"]
        G["Write to output file"]
    end
    
    A --> B
    B --> |"spawnExtractWorkers(concurrency)"| W1
    B --> |"spawnExtractWorkers(concurrency)"| W2
    B --> |"spawnExtractWorkers(concurrency)"| WN
    A --> C
    C --> RC
    RC --> W1
    RC --> W2
    RC --> WN
    W1 & W2 & WN --> E
    E --> F
    F --> G
    W1 & W2 & WN --> |"workerWG.Done()"| D
```

Sources: [payload.go:332-348](), [payload.go:350-354](), [payload.go:363-388]()

### Worker Pool Implementation

The worker pool is implemented using Go's concurrency primitives:

1. **Worker Goroutines**: Each worker runs in a separate goroutine, processing partition extraction requests from a shared channel.
2. **Request Channel**: A buffered channel stores extraction requests, allowing workers to pull tasks as they become available.
3. **WaitGroup Synchronization**: A WaitGroup ensures all extraction tasks complete before the program exits.

```go
// Worker implementation
func (p *Payload) worker() {
    for req := range p.requests {
        // Process partition extraction request
        partition := req.partition
        targetDirectory := req.targetDirectory
        
        // Extract the partition
        // ...
        
        p.workerWG.Done()
    }
}

// Spawn worker pool
func (p *Payload) spawnExtractWorkers(n int) {
    for i := 0; i < n; i++ {
        go p.worker()
    }
}
```

Sources: [payload.go:332-348](), [payload.go:350-354]()

### Concurrency Configuration

The concurrency level (number of worker goroutines) is configurable:

- Default value is 4 workers, set during payload initialization
- Can be customized using the `SetConcurrency` method
- Higher concurrency can improve performance on multi-core systems, but is limited by I/O capabilities

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Payload as "Payload Object"
    participant Workers as "Worker Pool"
    participant FS as "File System"
    
    Main->>Payload: NewPayload(filename)
    Note over Payload: Sets default concurrency to 4
    Main->>Payload: SetConcurrency(n)
    Note over Payload: Adjusts worker count as needed
    Main->>Payload: ExtractAll/ExtractSelected(...)
    Payload->>Payload: Create request channel
    Payload->>Workers: Spawn n worker goroutines
    loop For each partition
        Payload->>Workers: Queue extraction request
    end
    
    par Parallel Extraction
        Workers->>FS: Extract Partition 1
        Workers->>FS: Extract Partition 2
        Workers->>FS: Extract Partition n
    end
    
    Main->>Payload: Wait for completion
    Payload->>Workers: Close request channel
```

Sources: [payload.go:109-116](), [payload.go:118-126](), [payload.go:363-388]()

## Decompression Strategy

The system supports multiple compression formats commonly used in Android OTA payloads, implementing efficient decompression for each type within the extraction pipeline.

### Operation Type Handling

Each partition is processed through a series of operations, with different operation types requiring different decompression strategies:

```mermaid
flowchart TD
    A["Extract operation"]
    B{"Operation Type?"}
    
    C["REPLACE: Direct copy<br/>No decompression"]
    D["REPLACE_XZ: XZ decompression<br/>via C implementation"]
    E["REPLACE_BZ: Bzip2 decompression<br/>via Go stdlib"]
    F["ZSTD: Zstandard decompression<br/>via gozstd"]
    G["ZERO: Write zeros<br/>No decompression"]
    
    H["Verify checksum"]
    I["Write to output file"]
    
    A --> B
    B -->|"REPLACE"| C
    B -->|"REPLACE_XZ"| D
    B -->|"REPLACE_BZ"| E
    B -->|"ZSTD"| F
    B -->|"ZERO"| G
    
    C & D & E & F & G --> H
    H --> I
```

Sources: [payload.go:258-319]()

### Optimized Decompression

The system uses different decompression libraries for each format, carefully selected for performance:

| Operation Type | Decompression Method | Implementation |
|----------------|----------------------|----------------|
| REPLACE        | Direct copy (no compression) | `io.Copy` |
| REPLACE_XZ     | XZ decompression | C-based implementation via CGO (`go-xz`) |
| REPLACE_BZ     | Bzip2 decompression | Go standard library (`compress/bzip2`) |
| ZSTD           | Zstandard decompression | High-performance Zstandard implementation (`gozstd`) |
| ZERO           | No decompression (writes zeros) | Memory-efficient zero byte writer |

Sources: [payload.go:258-319](), [README.md:112-153]()

## Performance Optimization Techniques

### XZ Decompression Implementation

A critical performance decision is the use of a C-based XZ decompression library instead of a pure Go implementation:

- The C implementation (`go-xz`) is **approximately 6 times faster** than the pure Go implementation
- Performance testing with a 2.31GB payload shows extraction in ~1 minute with C implementation vs. ~20 minutes with Go implementation

This difference is significant enough to warrant the external dependency on the `xz` library.

```mermaid
graph LR
    subgraph "XZ Decompression Comparison"
        A["C Implementation<br/>(via go-xz)"] -->|"1:03 minutes"| C["Complete Extraction"]
        B["Pure Go Implementation<br/>(via ulikunitz/xz)"] -->|"20:12 minutes"| C
    end
```

Sources: [README.md:112-153]()

### I/O Optimization

The system employs several I/O optimization techniques:

1. **Buffered Reading**: Uses buffered readers to reduce system calls
2. **TeeReader Pattern**: Calculates checksums while reading/writing without additional buffers
3. **Efficient Seeking**: Minimizes file seeking operations during extraction
4. **Direct File Access**: Uses direct file I/O where possible instead of buffering entire files in memory

```go
// Efficient I/O with checksum verification
bufSha := sha256.New()
teeReader := io.TeeReader(io.NewSectionReader(p.file, dataOffset, dataLength), bufSha)

// Perform operation-specific decompression
switch operation.GetType() {
    case chromeos_update_engine.InstallOperation_REPLACE:
        n, err := io.Copy(out, teeReader)
        // ...
}

// Verify hash
hash := hex.EncodeToString(bufSha.Sum(nil))
expectedHash := hex.EncodeToString(operation.GetDataSha256Hash())
if expectedHash != "" && hash != expectedHash {
    return fmt.Errorf("Verify failed (Checksum mismatch): %s (%s != %s)", name, hash, expectedHash)
}
```

Sources: [payload.go:255-326]()

### Progress Tracking with Minimal Overhead

The system implements efficient progress tracking that minimizes performance impact:

1. Uses the `mpb` (Multi Progress Bar) library for concurrent-safe progress reporting
2. Progress bars are updated using atomic operations to avoid locking
3. Each partition gets its own progress bar showing extraction progress

Sources: [payload.go:228-238]()

## Performance Considerations

### Hardware Recommendations

Performance of payload-dumper-go is significantly affected by hardware:

- **SSD storage** is highly recommended over HDD for extraction
- Storage I/O is often the limiting factor, not CPU processing power
- Multi-core processors benefit from the parallelized extraction

### Optimal Concurrency Settings

The default concurrency setting (4 workers) is a balanced choice for most systems, but:

- Systems with many CPU cores and fast storage may benefit from higher concurrency
- Systems with slower storage might see diminishing returns or even degraded performance with higher concurrency

Optimal concurrency is typically related to:
- Number of available CPU cores
- Storage I/O capabilities (particularly random access performance)
- Size and number of partitions in the payload

Users can adjust concurrency settings based on their specific hardware using the `-jobs` command-line parameter.

### Memory Usage Considerations

The system is designed to be memory-efficient:

- Partitions are processed as streams rather than loaded entirely into memory
- Decompression is performed on-the-fly
- Memory usage scales primarily with the concurrency level, not with partition size

Sources: [README.md:15-19](), [payload.go:118-126]()

## Benchmark Results

The following benchmark was performed on a MacBook Pro 16-inch 2021 (Apple M1 Max, 64G) with macOS Sonoma 14.5 using Go 1.22.4, processing a 2.31GB payload.bin file:

| Configuration | Total Processing Time | CPU User Time | CPU System Time | CPU Utilization |
|---------------|----------------------|--------------|----------------|-----------------|
| Default (4 workers) | 1:02.99 | 87.93s | 3.51s | 145% |

This represents efficient parallel processing with reasonably high CPU utilization while being primarily I/O bound.

Sources: [README.md:70-110]()

---

# Page: Worker Pool Implementation

# Worker Pool Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [payload.go](payload.go)

</details>



This document provides a technical explanation of the worker pool implementation in payload-dumper-go. The worker pool enables parallel extraction of partitions from Android OTA payload files, improving performance through concurrent processing. For information about specific operation types and decompression algorithms, see [Operation Types and Decompression](#4.2).

## Concurrency Model Overview

The payload-dumper-go tool implements a worker pool pattern using Go's concurrency primitives to parallelize partition extraction. This design allows the tool to efficiently utilize available CPU cores while providing progress feedback to users.

```mermaid
graph TD
    A["Client Code"] -->|"calls"| B["ExtractAll/ExtractSelected"]
    B -->|"1. creates"| C["requests channel"]
    B -->|"2. spawns"| D["Worker Goroutines"]
    B -->|"3. dispatches"| E["Partition Requests"]
    D -->|"consume from"| C
    E -->|"sent to"| C
    D -->|"process"| F["Extract Partitions"]
    F -->|"reports"| G["Progress Bars"]
    B -->|"4. waits for completion via"| H["sync.WaitGroup"]
```

Sources: [payload.go:357-386]()

## Worker Pool Components

### Request Structure

The worker pool is built around a simple `request` struct that encapsulates the work to be done:

```mermaid
classDiagram
    class request {
        +partition *chromeos_update_engine.PartitionUpdate
        +targetDirectory string
    }
```

This structure contains references to:
- The partition to be extracted (from the parsed DeltaArchiveManifest)
- The target directory path where the extracted partition should be saved

Sources: [payload.go:26-29]()

### Payload Struct Concurrency Fields

The `Payload` struct contains several fields related to concurrency management:

| Field | Type | Purpose |
|-------|------|---------|
| `concurrency` | `int` | Number of worker goroutines to spawn |
| `requests` | `chan *request` | Channel for distributing work to workers |
| `workerWG` | `sync.WaitGroup` | Wait group for synchronizing worker completion |
| `progress` | `*mpb.Progress` | Multi progress bar for visualizing extraction progress |

Sources: [payload.go:32-49]()

### Worker Function

The `worker()` method is the core of each worker goroutine:

```mermaid
flowchart TD
    A["worker() goroutine"] -->|"while channel open"| B{"Read from requests channel"}
    B -->|"request received"| C["Create output file"]
    C --> D["Call Extract() on partition"]
    D --> E["Signal completion via WaitGroup.Done()"]
    E --> B
    B -->|"channel closed"| F["Exit goroutine"]
```

Each worker:
1. Continuously reads from the `requests` channel
2. Creates an output file for the partition
3. Calls the `Extract()` method to perform the actual extraction
4. Signals task completion via `WaitGroup.Done()`
5. Continues until the channel is closed

Sources: [payload.go:332-348]()

## Worker Pool Initialization and Management

### Spawning Workers

The `spawnExtractWorkers()` method creates a specified number of worker goroutines:

```mermaid
graph LR
    A["spawnExtractWorkers(n int)"] -->|"for i := 0; i < n; i++"| B["go p.worker()"]
```

This simple function launches `n` concurrent goroutines, each running the `worker()` function.

Sources: [payload.go:350-354]()

### Configuring Concurrency

The concurrency level (number of workers) can be configured:

| Method | Purpose |
|--------|---------|
| `SetConcurrency(concurrency int)` | Sets the number of worker goroutines |
| `GetConcurrency()` | Returns the current concurrency setting |

The default concurrency level is 4, as set in the `NewPayload()` constructor.

Sources: [payload.go:112-113](), [payload.go:119-126]()

## Extraction Workflow

The extraction process follows this sequence:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Payload as "Payload"
    participant Channel as "requests channel"
    participant Worker as "Worker Goroutines (1..n)"
    
    Client->>Payload: "ExtractSelected() or ExtractAll()"
    activate Payload
    
    Payload->>Payload: "Initialize mpb.Progress"
    Payload->>Payload: "Create requests channel"
    Payload->>Worker: "spawnExtractWorkers(concurrency)"
    activate Worker
    
    loop For each selected partition
        Payload->>Payload: "workerWG.Add(1)"
        Payload->>Channel: "Send request"
        Worker->>Channel: "Receive request"
        Worker->>Worker: "Open output file"
        Worker->>Worker: "Extract partition"
        Worker->>Worker: "Update progress bar"
        Worker->>Payload: "workerWG.Done()"
    end
    
    Payload->>Payload: "workerWG.Wait()"
    Payload->>Channel: "close(requests)"
    deactivate Worker
    deactivate Payload
```

1. `ExtractSelected()` or `ExtractAll()` is called
2. A progress tracking object and requests channel are created
3. Worker goroutines are spawned
4. For each partition to extract:
   - The wait group counter is incremented
   - A request is sent to the channel
5. Workers process requests from the channel
6. The main goroutine waits for all workers to complete
7. The request channel is closed

Sources: [payload.go:356-390]()

## Progress Tracking Implementation

Each worker displays extraction progress using the mpb (multi progress bar) library:

```mermaid
graph TD
    A["Extract()"] -->|"creates"| B["Progress Bar for Partition"]
    B -->|"displays"| C["Partition Name and Size"]
    D["Operation Processing"] -->|"increments"| E["Progress Bar Counter"]
    E -->|"updates"| F["Percentage Display"]
```

The progress bar includes:
- Partition name and size in human-readable format
- A counter that tracks operations processed
- Percentage completion indicator

Sources: [payload.go:227-238]()

## Partition Extraction Process

The `Extract()` method processes a partition through these steps:

```mermaid
flowchart TD
    A["Extract(partition, outFile)"] --> B["Create progress bar"]
    B --> C["For each operation in partition"]
    C --> D{"Operation type?"}
    D -->|"REPLACE"| E["Direct copy"]
    D -->|"REPLACE_XZ"| F["XZ decompression"]
    D -->|"REPLACE_BZ"| G["BZip2 decompression"]
    D -->|"ZSTD"| H["Zstandard decompression"]
    D -->|"ZERO"| I["Write zeros"]
    E & F & G & H & I --> J["Verify SHA256 checksum"]
    J --> K["Update progress bar"]
    K --> C
```

This method processes each operation in the partition sequentially, but multiple partitions are processed in parallel by different workers.

Sources: [payload.go:224-330]()

## Technical Performance Considerations

The worker pool implementation balances several performance factors:

1. **CPU Utilization**: The default concurrency of 4 workers balances processing capacity across CPUs.

2. **I/O Bottlenecks**: Since extraction is both CPU-intensive (decompression) and I/O-intensive (reading/writing files), higher concurrency doesn't always yield better performance.

3. **Memory Usage**: Each worker requires memory for buffers during decompression and processing.

4. **Progress Reporting Overhead**: The mpb library adds some overhead for visual progress tracking.

When adjusting concurrency for your system:
- Increase for systems with many cores and fast I/O
- Decrease if experiencing excessive memory usage or disk thrashing

Sources: [payload.go:119-121](), [payload.go:350-354]()

## Integration with Main Extraction Flow

```mermaid
graph TD
    A["main.go: RunPayloadFile()"] -->|"calls"| B["Payload.SetConcurrency()"]
    B --> C["Payload.ExtractAll() or ExtractSelected()"]
    C -->|"initializes"| D["Worker Pool"]
    D -->|"processes"| E["Partitions"]
    E -->|"outputs"| F["Extracted Image Files"]
```

The worker pool implementation integrates with the main extraction flow, providing a balance of simplicity and performance for the payload-dumper-go tool.

Sources: [payload.go:356-390]()

---

# Page: Operation Types and Decompression

# Operation Types and Decompression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromeos_update_engine/update_metadata.pb.go](chromeos_update_engine/update_metadata.pb.go)
- [payload.go](payload.go)
- [update_metadata.proto](update_metadata.proto)

</details>



This document provides a comprehensive overview of the operation types and decompression algorithms supported by `payload-dumper-go`. It explains how different types of operations are processed during partition extraction and how various compression formats are handled. For information about the worker pool implementation used for parallel processing, see [Worker Pool Implementation](#4.1).

## 1. Overview of Operation Types

Android OTA (Over-The-Air) update payloads contain a series of operations that instruct the system how to extract and process data for each partition. These operations define whether data should be directly copied, decompressed using specific algorithms, or handled in other ways.

The `payload-dumper-go` tool processes these operations as defined in the `InstallOperation_Type` enum of the Protocol Buffers definition.

```mermaid
flowchart TD
    OperationType["InstallOperation.Type"]

    subgraph "Direct Operations"
        REPLACE["REPLACE (0)"]
        ZERO["ZERO (6)"]
    end

    subgraph "Compression Operations"
        REPLACE_BZ["REPLACE_BZ (1)"]
        REPLACE_XZ["REPLACE_XZ (8)"]
        ZSTD["ZSTD (14)"]
    end

    OperationType --> Direct Operations
    OperationType --> Compression Operations
```

Sources: [chromeos_update_engine/update_metadata.pb.go:114-141](). [update_metadata.proto:151-181]().

## 2. Supported Operation Types

`payload-dumper-go` implements handlers for five specific operation types out of the many defined in the Protocol Buffers specification. These are the most commonly used operations in modern Android OTA packages.

| Operation Type | Value | Description | Implementation |
|---------------|-------|-------------|----------------|
| REPLACE       | 0     | Replace destination extents with attached data | [payload.go:259-267]() |
| REPLACE_BZ    | 1     | Replace with bzip2-compressed data | [payload.go:283-292]() |
| REPLACE_XZ    | 8     | Replace with XZ-compressed data | [payload.go:270-280]() |
| ZSTD          | 14    | Replace with Zstandard-compressed data | [payload.go:294-303]() |
| ZERO          | 6     | Write zeros to the destination | [payload.go:305-315]() |

Sources: [chromeos_update_engine/update_metadata.pb.go:116-141](). [payload.go:258-316]().

## 3. Operation Processing Flow

When extracting a partition, `payload-dumper-go` iterates through each operation for that partition and processes it according to its type. The following diagram illustrates this flow:

```mermaid
sequenceDiagram
    participant Client as "Extract Method"
    participant Operation as "InstallOperation"
    participant DataBlob as "Data Blob"
    participant Output as "Output File"
    participant Decompressor as "Decompression Module"
    participant Verifier as "SHA256 Verifier"

    Client->>Operation: Get operation type
    Client->>DataBlob: Read data blob from offset
    
    alt REPLACE operation
        Client->>Output: Write data directly
    else REPLACE_XZ operation
        Client->>Decompressor: Create XZ decompressor
        Decompressor->>Output: Decompress and write
    else REPLACE_BZ operation
        Client->>Decompressor: Create BZip2 decompressor
        Decompressor->>Output: Decompress and write
    else ZSTD operation
        Client->>Decompressor: Create Zstandard decompressor
        Decompressor->>Output: Decompress and write
    else ZERO operation
        Client->>Output: Write zeros
    end
    
    Client->>Verifier: Verify data SHA256 hash
    Verifier-->>Client: Validation result
```

Sources: [payload.go:224-329]().

## 4. Operation Type Details

### 4.1 Direct Data Operations

#### REPLACE Operation

The `REPLACE` operation copies data directly from the payload to the destination without any transformation. This is the most straightforward operation type.

```mermaid
flowchart LR
    DataBlob["Data Blob"] --> TeeReader["io.TeeReader"]
    TeeReader --> OutputFile["Output File"]
    TeeReader --> SHA256["SHA256 Checker"]
```

Sources: [payload.go:259-267]().

#### ZERO Operation

The `ZERO` operation writes zeros to the destination extents. No data is read from the payload; instead, a byte array of zeros is generated and written to the output file.

```mermaid
flowchart LR
    ZeroBytes["make([]byte, size)"] --> BytesReader["bytes.NewReader"]
    BytesReader --> OutputFile["Output File"]
```

Sources: [payload.go:305-315]().

### 4.2 Compression Operations

`payload-dumper-go` supports three compression algorithms for efficient storage of partition data in the OTA payload:

#### REPLACE_XZ Operation

XZ is a compression format that offers high compression ratios. The tool uses the `github.com/spencercw/go-xz` library to decompress XZ data.

```mermaid
flowchart LR
    DataBlob["Data Blob"] --> TeeReader["io.TeeReader"]
    TeeReader --> XZDecompressor["xz.NewDecompressionReader"]
    XZDecompressor --> OutputFile["Output File"]
    TeeReader --> SHA256["SHA256 Checker"]
```

Sources: [payload.go:270-280](). [payload.go:17-18]().

#### REPLACE_BZ Operation

BZip2 is another compression algorithm used in OTA payloads. The Go standard library's `compress/bzip2` package is used for decompression.

```mermaid
flowchart LR
    DataBlob["Data Blob"] --> TeeReader["io.TeeReader"]
    TeeReader --> BZip2Decompressor["bzip2.NewReader"]
    BZip2Decompressor --> OutputFile["Output File"]
    TeeReader --> SHA256["SHA256 Checker"]
```

Sources: [payload.go:283-292](). [payload.go:5]().

#### ZSTD Operation

Zstandard (ZSTD) is a more modern compression algorithm that offers good compression ratios with fast decompression speeds. The tool uses the `github.com/valyala/gozstd` library for ZSTD decompression.

```mermaid
flowchart LR
    DataBlob["Data Blob"] --> TeeReader["io.TeeReader"]
    TeeReader --> ZSTDDecompressor["gozstd.NewReader"]
    ZSTDDecompressor --> OutputFile["Output File"]
    TeeReader --> SHA256["SHA256 Checker"]
```

Sources: [payload.go:294-303](). [payload.go:15]().

## 5. Data Validation

All operations, whether they involve decompression or not, include SHA256 hash verification to ensure data integrity. The verification flow is as follows:

```mermaid
flowchart TD
    DataRead["Read Data"] --> TeeReader["io.TeeReader"]
    TeeReader --> ProcessingPath["Data Processing Path"]
    TeeReader --> SHA256["SHA256 Calculator"]
    ProcessingPath --> OutputFile["Write to Output File"]
    SHA256 --> HashCompare["Compare Hash with Expected"]
    HashCompare -- "Match" --> Success["Verification Success"]
    HashCompare -- "Mismatch" --> Error["Return Error"]
```

For each operation, the data is read through a `TeeReader` that simultaneously sends the data to both the processing path (direct copy or decompression) and a SHA256 calculator. After the operation is complete, the calculated hash is compared with the expected hash stored in the operation's `data_sha256_hash` field.

Sources: [payload.go:255-326]().

## 6. Implementation in payload-dumper-go

The processing of operations and decompression is primarily implemented in the `Extract` method of the `Payload` struct. This method:

1. Takes a partition update and an output file as input
2. Iterates through each operation in the partition
3. Processes the operation based on its type
4. Verifies the data using SHA256 hashing
5. Reports any errors encountered during the process

```mermaid
classDiagram
    class Payload {
        +Extract(partition *PartitionUpdate, out *os.File) error
        -readDataBlob(offset int64, length int64) ([]byte, error)
    }
    
    class InstallOperation {
        +Type type
        +data_offset uint64
        +data_length uint64
        +dst_extents []Extent
        +data_sha256_hash []byte
    }
    
    Payload --> InstallOperation : processes
```

For each supported operation type, a specific code path handles the appropriate processing:

- For `REPLACE`, data is directly copied from the source to the destination.
- For `REPLACE_XZ`, data is decompressed using the XZ algorithm.
- For `REPLACE_BZ`, data is decompressed using the BZip2 algorithm.
- For `ZSTD`, data is decompressed using the Zstandard algorithm.
- For `ZERO`, zeros are written to the destination.

After each operation, a hash verification is performed to ensure data integrity.

Sources: [payload.go:224-329]().

## 7. Unsupported Operation Types

While the Android OTA specification defines many operation types, `payload-dumper-go` implements only the most commonly used ones. The following operation types are defined in the Protocol Buffers specification but not implemented in the tool:

- `MOVE` (deprecated)
- `BSDIFF` (deprecated)
- `SOURCE_COPY`
- `SOURCE_BSDIFF`
- `DISCARD`
- `BROTLI_BSDIFF`
- `PUFFDIFF`
- `ZUCCHINI`
- `LZ4DIFF_BSDIFF`
- `LZ4DIFF_PUFFDIFF`

If an unsupported operation type is encountered, the tool will return an error indicating that the operation type is not handled.

Sources: [chromeos_update_engine/update_metadata.pb.go:116-141](). [payload.go:317-318]().

---

# Page: Build and Release

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/goreleaser.yml](.github/workflows/goreleaser.yml)
- [.goreleaser.yml](.goreleaser.yml)

</details>



This page documents the build and release process for payload-dumper-go, covering the automated cross-platform build system, release workflow, and platform support. For information about installing and using the pre-built binaries, see [Getting Started](#2).

## Overview

payload-dumper-go uses GitHub Actions and GoReleaser to automate builds and releases across multiple platforms and architectures. The system creates statically linked binaries for Windows, Linux, and macOS on different architectures, enabling broad platform compatibility.

```mermaid
flowchart TD
    A["Git Tag Push"] --> B["GitHub Actions Workflow"]
    B --> C["MacOS SDK Preparation"]
    B --> D["Cross-Compilation Setup"]
    C --> E["GoReleaser Execution"]
    D --> E
    E --> F["Build Binaries"]
    F --> G["Generate Checksums"]
    G --> H["Create GitHub Release"]

    subgraph "Supported Platforms"
        F --> I["Windows (AMD64)"]
        F --> J["Linux (AMD64)"]
        F --> K["Linux (ARMv7)"]
        F --> L["Linux (ARM64)"]
        F --> M["macOS (AMD64)"]
        F --> N["macOS (ARM64)"]
    end
```

Sources: [.github/workflows/goreleaser.yml:1-146](), [.goreleaser.yml:1-72]()

## Workflow Architecture

The build and release process consists of two main GitHub Actions workflows:

1. **CI Build** - Triggered on every push and pull request
2. **Release** - Triggered when a tag is pushed to the repository

### CI Build Workflow

The CI build workflow is a simple process that builds the project on Ubuntu to verify that changes compile successfully.

```mermaid
flowchart LR
    A["Push/Pull Request"] --> B["Install Dependencies"]
    B --> C["Build Project"]
```

Sources: [.github/workflows/build.yml:1-19]()

### Release Workflow

The release workflow is more complex and is designed to create cross-platform binaries:

```mermaid
flowchart TD
    A["Tag Push"] --> B["GitHub Actions Trigger"]
    
    B --> C["macos-sdk Job"]
    C --> C1["Package MacOSX SDK"]
    C1 --> C2["Upload SDK Artifact"]
    
    C2 --> D["goreleaser Job"]
    D --> D1["Install Dependencies"]
    D --> D2["Setup Cross-Compilation"]
    D2 --> D2a["Linux ARMv7 Environment"]
    D2 --> D2b["Linux ARM64 Environment"]
    D2 --> D2c["Darwin AMD64 Environment"]
    D2 --> D2d["Darwin ARM64 Environment"]
    D --> D3["Run GoReleaser"]
    D3 --> E["Create GitHub Release"]
```

Sources: [.github/workflows/goreleaser.yml:1-146]()

## Supported Platforms

The build system produces binaries for the following platforms and architectures:

| OS | Architecture | Compiler | Static Linking |
|----|--------------|----------|----------------|
| Windows | AMD64 | x86_64-w64-mingw32-gcc | Yes |
| Linux | AMD64 | Native GCC | Yes |
| Linux | ARMv7 | arm-linux-gnueabi-gcc | Yes |
| Linux | ARM64 | aarch64-linux-gnu-gcc | Yes |
| macOS | AMD64 | o64-clang (osxcross) | Partial |
| macOS | ARM64 | oa64-clang (osxcross) | Partial |

Sources: [.goreleaser.yml:6-71]()

## Cross-Compilation Environment

The release workflow uses a Fedora container to set up cross-compilation environments for all target platforms:

```mermaid
graph TD
    subgraph "Fedora Container"
        A["Install Dependencies"]
        B["Setup Linux ARMv7 Toolchain"]
        C["Setup Linux ARM64 Toolchain"]
        D["Setup osxcross (macOS SDK)"]
        E["Build XZ Libraries for All Platforms"]

        A --> B
        A --> C
        A --> D
        B --> E
        C --> E
        D --> E
    end

    E --> F["GoReleaser"]
    F --> G["Platform-Specific Builds"]
```

Sources: [.github/workflows/goreleaser.yml:31-133]()

### Cross-Compilation Setup Details

The build system sets up specialized environments for each target platform:

1. **Linux ARMv7**: Uses Fedora's COPR repository for ARM toolchain and builds XZ library statically
2. **Linux ARM64**: Uses Fedora's COPR repository for AArch64 toolchain and builds XZ library statically
3. **macOS (Darwin)**: Uses osxcross to provide cross-compilation capabilities for macOS targets

For macOS compilation, the workflow has these specific steps:

1. Package MacOSX SDK on a macOS runner
2. Cache the SDK to speed up future builds
3. Download and build osxcross with the SDK
4. Use osxcross to compile XZ libraries for both AMD64 and ARM64 macOS targets

Sources: [.github/workflows/goreleaser.yml:9-133]()

## GoReleaser Configuration

GoReleaser handles the actual build process using the prepared cross-compilation environments. The configuration specifies multiple build targets with platform-specific settings:

```mermaid
classDiagram
    class GoReleaserConfig {
        checksum
        env
        builds
    }
    
    class Build {
        id
        env
        goos
        goarch
        ldflags
    }
    
    GoReleaserConfig "1" -- "6" Build : contains
    
    class WindowsAMD64Build {
        id: "build-windows-amd64"
        env: CC=x86_64-w64-mingw32-gcc
        goos: "windows"
        goarch: "amd64"
    }
    
    class LinuxAMD64Build {
        id: "build-linux-amd64"
        goos: "linux"
        goarch: "amd64"
    }
    
    class LinuxARMv7Build {
        id: "build-linux-armv7"
        env: CC=arm-linux-gnueabi-gcc
        goos: "linux"
        goarch: "arm"
        goarm: "7"
    }
    
    class LinuxARM64Build {
        id: "build-linux-arm64"
        env: CC=aarch64-linux-gnu-gcc
        goos: "linux"
        goarch: "arm64"
    }
    
    class DarwinAMD64Build {
        id: "build-darwin-amd64"
        env: CC=o64-clang
        goos: "darwin"
        goarch: "amd64"
    }
    
    class DarwinARM64Build {
        id: "build-darwin-arm64"
        env: CC=oa64-clang
        goos: "darwin"
        goarch: "arm64"
    }
    
    Build <|-- WindowsAMD64Build
    Build <|-- LinuxAMD64Build
    Build <|-- LinuxARMv7Build
    Build <|-- LinuxARM64Build
    Build <|-- DarwinAMD64Build
    Build <|-- DarwinARM64Build
```

Sources: [.goreleaser.yml:1-72]()

Key aspects of the GoReleaser configuration:

1. **Static Linking**: Windows and Linux builds use static linking to maximize portability
2. **Environment Variables**: Each build target sets environment variables to:
   - Specify the cross-compiler (CC/CXX)
   - Set include and library paths for dependencies
   - Configure PATH for tools like osxcross
3. **Checksum Generation**: SHA256 checksums are generated for all release files

Sources: [.goreleaser.yml:1-72]()

## Release Workflow Trigger

The release process is triggered automatically when a Git tag is pushed to the repository:

```mermaid
sequenceDiagram
    actor Developer
    participant Git
    participant GitHub
    participant Actions
    participant Release

    Developer->>Git: git tag v1.2.3
    Developer->>Git: git push origin v1.2.3
    Git->>GitHub: Push tag
    GitHub->>Actions: Trigger workflow on tag
    Actions->>Actions: Run macos-sdk job
    Actions->>Actions: Run goreleaser job
    Actions->>Release: Create GitHub release
    Release->>Release: Upload binaries
    Release->>Release: Generate checksums
```

Sources: [.github/workflows/goreleaser.yml:3-6]()

## Build Dependencies

The build system requires various development tools and libraries to create cross-platform binaries:

| Dependency Type | Purpose | Examples |
|-----------------|---------|----------|
| Compilers | Cross-compilation | GCC, Clang, mingw |
| Build Tools | Code generation and compilation | Autoconf, Make, CMake |
| Libraries | Dependencies for payload processing | XZ, openssl |
| Packaging | Platform-specific packaging | osxcross |

Sources: [.github/workflows/goreleaser.yml:38-44]()

## Build Artifacts

Each release produces the following artifacts:

1. Platform-specific binaries (Windows .exe, Linux and macOS executables)
2. A checksums file (`payload-dumper-go_sha256checksums.txt`)
3. Source code archives (automatically generated by GitHub)

Sources: [.goreleaser.yml:1-3]()

## Caching Strategy

To optimize build performance, the workflow uses GitHub Actions caching:

1. **MacOS SDK Cache**: Caches the packaged MacOSX SDK used by osxcross
2. **osxcross Target Cache**: Caches the built osxcross toolchain

This approach significantly reduces build times for subsequent releases by reusing previously built components.

Sources: [.github/workflows/goreleaser.yml:12-16](), [.github/workflows/goreleaser.yml:84-88]()

## Conclusion

The build and release system for payload-dumper-go is designed to support a wide range of platforms with minimal manual intervention. Through the combination of GitHub Actions and GoReleaser, the project automatically produces optimized, platform-specific binaries whenever a new tag is pushed to the repository.

---

# Page: Cross-Compilation Setup

# Cross-Compilation Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/goreleaser.yml](.github/workflows/goreleaser.yml)
- [.goreleaser.yml](.goreleaser.yml)

</details>



This page documents the cross-compilation environment used in payload-dumper-go to build binaries for multiple platforms and architectures. The project uses GitHub Actions and GoReleaser to automate the build process, ensuring that consistent and optimized binaries are produced for Windows, Linux, and macOS systems running on different processor architectures.

For information about the automated release process itself, see [Release Automation](#5.2).

## Overview of Cross-Compilation Architecture

The cross-compilation system in payload-dumper-go is designed to build static binaries for various operating systems and architectures from a single build environment. This approach allows the project to provide pre-compiled binaries for users without requiring them to set up a Go development environment.

```mermaid
flowchart TB
    subgraph "Build Environment"
        GitHubActions["GitHub Actions"]
        FedoraContainer["Fedora Container"]
        OSXCross["OSXCross Toolchain"]
        ARM7Toolchain["ARM Linux Toolchain"]
        ARM64Toolchain["AArch64 Linux Toolchain"]
        MinGW["MinGW Toolchain"]
        GoReleaser["GoReleaser"]
    end

    subgraph "Target Platforms"
        Windows64["Windows (AMD64)"]
        LinuxAMD64["Linux (AMD64)"]
        LinuxARMv7["Linux (ARMv7)"]
        LinuxARM64["Linux (ARM64)"]
        MacOSAMD64["macOS (AMD64)"]
        MacOSARM64["macOS (ARM64)"]
    end

    GitHubActions --> FedoraContainer
    FedoraContainer --> |"hosts"| GoReleaser
    FedoraContainer --> |"installs"| OSXCross
    FedoraContainer --> |"installs"| ARM7Toolchain
    FedoraContainer --> |"installs"| ARM64Toolchain
    FedoraContainer --> |"installs"| MinGW
    
    GoReleaser --> |"builds for"| Windows64
    GoReleaser --> |"builds for"| LinuxAMD64
    GoReleaser --> |"builds for"| LinuxARMv7
    GoReleaser --> |"builds for"| LinuxARM64
    GoReleaser --> |"builds for"| MacOSAMD64
    GoReleaser --> |"builds for"| MacOSARM64
    
    MinGW --> Windows64
    ARM7Toolchain --> LinuxARMv7
    ARM64Toolchain --> LinuxARM64
    OSXCross --> MacOSAMD64
    OSXCross --> MacOSARM64
```

Sources: [.github/workflows/goreleaser.yml:33-34](), [.goreleaser.yml:7-71]()

## Build Environment Configuration

The cross-compilation setup runs in a Fedora container within GitHub Actions, providing a consistent environment for all builds. The build process requires CGO to be enabled (`CGO_ENABLED=1`) to leverage native libraries like liblzma for XZ decompression.

### Base Environment Setup

The build process uses a Fedora 41 container with necessary development tools installed:

```mermaid
flowchart TD
    Start["GitHub Actions Workflow Triggered"] --> Container["Start Fedora 41 Container"]
    Container --> InstallDeps["Install Dependencies:
      - Go compiler
      - C/C++ compilers
      - Build tools
      - Cross-compilation toolchains"]
    InstallDeps --> DownloadSources["Download and Extract Source
      for Required Libraries (XZ)"]
    DownloadSources --> CrossCompilePrep["Prepare for Cross-Compilation"]
```

Sources: [.github/workflows/goreleaser.yml:34-44]()

The build environment installs a comprehensive set of dependencies to enable cross-compilation:

```
dnf -y install autoconf bash clang cmake gettext-devel git glibc-{devel,static}.{i686,x86_64} golang libstdc++-static libtool libuuid-devel libxml2-devel llvm-devel make mingw{32,64}-{winpthreads,xz-libs}-static mingw{32,64}-gcc{-c++,} openssl-devel patch po4a xz-{devel,static}.{i686,x86_64}
```

Sources: [.github/workflows/goreleaser.yml:40]()

## Platform-Specific Toolchains

### Windows Cross-Compilation

For Windows builds, the system uses MinGW (Minimalist GNU for Windows) to cross-compile from Linux. This is configured in the GoReleaser configuration:

```yaml
- id: build-windows-amd64
  env:
    - CC=x86_64-w64-mingw32-gcc
    - CXX=x86_64-w64-mingw32-g++
  goos:
    - windows
  goarch:
    - amd64
  ldflags:
    - '-extldflags "-static -s -w"'
```

Sources: [.goreleaser.yml:7-16]()

### Linux ARM/ARM64 Toolchains

For Linux ARM platforms, the workflow sets up dedicated toolchains:

```mermaid
flowchart LR
    subgraph "Linux ARMv7 Setup"
        ARMSetup["Enable ARM Toolchain Repository"]
        ARMInstall["Install ARM Toolchain"]
        ARMBuildLibs["Build XZ Library for ARM"]
    end

    subgraph "Linux AArch64 Setup"
        ARM64Setup["Enable AArch64 Toolchain Repository"]
        ARM64Install["Install AArch64 Toolchain"]
        ARM64BuildLibs["Build XZ Library for AArch64"]
    end

    ARMSetup --> ARMInstall
    ARMInstall --> ARMBuildLibs
    
    ARM64Setup --> ARM64Install
    ARM64Install --> ARM64BuildLibs
```

Sources: [.github/workflows/goreleaser.yml:46-79]()

The ARM toolchains are installed from COPR repositories and the build process compiles XZ libraries specifically for each architecture:

1. For ARMv7:
   ```
   dnf -y copr enable lantw44/arm-linux-gnueabi-toolchain
   dnf -y install arm-linux-gnueabi-{binutils,gcc,glibc}
   ```

2. For AArch64:
   ```
   dnf -y copr enable lantw44/aarch64-linux-gnu-toolchain
   dnf -y install aarch64-linux-gnu-{binutils,gcc,glibc}
   ```

Sources: [.github/workflows/goreleaser.yml:52-53](), [.github/workflows/goreleaser.yml:69-70]()

### macOS Cross-Compilation with OSXCross

macOS cross-compilation uses the OSXCross toolchain, which requires an Apple SDK. The process involves:

1. Packaging the SDK on a macOS runner
2. Transferring it to the Linux build environment
3. Building the OSXCross toolchain
4. Compiling XZ libraries for macOS targets

```mermaid
flowchart TD
    subgraph "macOS SDK Preparation (macOS Runner)"
        MacJob["Run macOS Job"]
        CacheCheck["Check SDK Cache"]
        GenSDK["Generate SDK Package"]
        UploadSDK["Upload SDK Artifact"]
    end

    subgraph "OSXCross Setup (Linux Runner)"
        DownloadSDK["Download SDK Artifact"]
        BuildOSXCross["Build OSXCross Toolchain"]
    end

    subgraph "macOS Library Compilation"
        BuildAMD64["Build XZ Library for macOS AMD64"]
        BuildARM64["Build XZ Library for macOS ARM64"]
    end

    MacJob --> CacheCheck
    CacheCheck -->|"Not in cache"| GenSDK
    GenSDK --> UploadSDK
    CacheCheck -->|"In cache"| UploadSDK
    
    UploadSDK --> DownloadSDK
    DownloadSDK --> BuildOSXCross
    BuildOSXCross --> BuildAMD64
    BuildOSXCross --> BuildARM64
```

Sources: [.github/workflows/goreleaser.yml:9-30](), [.github/workflows/goreleaser.yml:82-133]()

The OSXCross setup is a multi-step process:
1. A macOS GitHub runner generates an SDK package from the installed Xcode
2. This SDK is cached and transferred to the Linux build environment
3. The OSXCross toolchain is built with the SDK
4. XZ libraries are separately compiled for both AMD64 and ARM64 macOS targets

Sources: [.github/workflows/goreleaser.yml:18-25](), [.github/workflows/goreleaser.yml:100-103]()

## GoReleaser Configuration

GoReleaser ties everything together by defining build configurations for each target platform. Each build configuration specifies:

1. Environment variables for the compiler
2. Target OS and architecture
3. Linker flags for producing static binaries
4. Include and library paths for dependencies

The configuration for each target platform is detailed in the `.goreleaser.yml` file:

| Build ID | Target Platform | Compiler | Environment Variables |
|----------|----------------|----------|------------------------|
| build-windows-amd64 | Windows AMD64 | x86_64-w64-mingw32-gcc | Static linking |
| build-linux-amd64 | Linux AMD64 | Default GCC | Static linking |
| build-linux-armv7 | Linux ARMv7 | arm-linux-gnueabi-gcc | Custom include/lib paths |
| build-linux-arm64 | Linux ARM64 | aarch64-linux-gnu-gcc | Custom include/lib paths |
| build-darwin-amd64 | macOS AMD64 | o64-clang | OSXCross paths |
| build-darwin-arm64 | macOS ARM64 | oa64-clang | OSXCross paths |

Sources: [.goreleaser.yml:7-71]()

Example configuration for Linux ARM64:

```yaml
- id: build-linux-arm64
  env:
    - CC=aarch64-linux-gnu-gcc
    - CXX=aarch64-linux-gnu-c++
    - CGO_CFLAGS=-I/linux-aarch64-buildroot/sys-root/include
    - CGO_LDFLAGS=-L/linux-aarch64-buildroot/sys-root/lib
  goos:
    - linux
  goarch:
    - arm64
  ldflags:
    - '-extldflags "-static -s -w"'
```

Sources: [.goreleaser.yml:38-49]()

## Cross-Compilation Build Flow

The complete build flow combines all the elements described above:

```mermaid
flowchart TD
    Start["GitHub Actions Workflow Triggered by Tag"] --> MacSDK["Generate macOS SDK"]
    MacSDK --> BuildEnv["Set Up Fedora Build Environment"]
    BuildEnv --> InstallDeps["Install Dependencies and Toolchains"]
    
    InstallDeps --> SetupARM["Set Up Linux ARM Toolchain"]
    InstallDeps --> SetupARM64["Set Up Linux ARM64 Toolchain"]
    InstallDeps --> SetupOSXCross["Set Up OSXCross Toolchain"]
    
    SetupARM --> BuildARMLibs["Build XZ Library for ARM"]
    SetupARM64 --> BuildARM64Libs["Build XZ Library for ARM64"]
    SetupOSXCross --> BuildDarwinAMD64Libs["Build XZ Library for macOS AMD64"]
    SetupOSXCross --> BuildDarwinARM64Libs["Build XZ Library for macOS ARM64"]
    
    BuildARMLibs & BuildARM64Libs & BuildDarwinAMD64Libs & BuildDarwinARM64Libs --> RunGoReleaser["Run GoReleaser"]
    
    RunGoReleaser --> BuildWindows["Build Windows AMD64 Binary"]
    RunGoReleaser --> BuildLinuxAMD64["Build Linux AMD64 Binary"]
    RunGoReleaser --> BuildLinuxARM["Build Linux ARMv7 Binary"]
    RunGoReleaser --> BuildLinuxARM64["Build Linux ARM64 Binary"]
    RunGoReleaser --> BuildMacAMD64["Build macOS AMD64 Binary"]
    RunGoReleaser --> BuildMacARM64["Build macOS ARM64 Binary"]
    
    BuildWindows & BuildLinuxAMD64 & BuildLinuxARM & BuildLinuxARM64 & BuildMacAMD64 & BuildMacARM64 --> GenerateChecksums["Generate SHA256 Checksums"]
    GenerateChecksums --> CreateRelease["Create GitHub Release"]
```

Sources: [.github/workflows/goreleaser.yml:3-145](), [.goreleaser.yml:1-72]()

## Dependencies and CGO Requirements

The payload-dumper-go project requires CGO to be enabled due to dependencies on native libraries for decompression algorithms, particularly XZ, BZIP2, and ZSTD. This necessitates the cross-compilation setup to ensure these libraries are available for all target platforms.

```mermaid
flowchart LR
    subgraph "Go Code"
        PayloadGo["payload.go"]
    end
    
    subgraph "Native Libraries"
        LZMA["LZMA/XZ Library"]
        BZIP2["BZIP2 Library"]
        ZSTD["ZSTD Library"]
    end
    
    PayloadGo -->|"CGO imports"| LZMA
    PayloadGo -->|"CGO imports"| BZIP2
    PayloadGo -->|"CGO imports"| ZSTD
```

Sources: [.goreleaser.yml:5]()

The complete cross-compilation setup ensures that:
1. All required native libraries are compiled for each target platform
2. The Go compiler is configured to use the appropriate cross-compiler
3. Include and library paths are set correctly for CGO
4. Static linking is used where appropriate to create standalone binaries

## Troubleshooting Cross-Compilation Issues

When working with the cross-compilation setup, you might encounter issues related to:

1. Missing dependencies in the build environment
2. Incompatible library versions
3. Incorrect compiler flags
4. OSXCross SDK generation failures

The workflow includes caching mechanisms to optimize the build process, particularly for the OSXCross toolchain which is time-consuming to build. If you need to clear these caches to resolve issues, you can do so in the GitHub Actions interface.

Sources: [.github/workflows/goreleaser.yml:12-16](), [.github/workflows/goreleaser.yml:84-88]()

---

# Page: Release Automation

# Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/goreleaser.yml](.github/workflows/goreleaser.yml)

</details>



## Purpose and Scope

This page documents the automated release process for payload-dumper-go, focusing on how releases are triggered, built, and published using GitHub Actions and GoReleaser. It covers the cross-compilation setup that enables building binaries for multiple platforms and architectures, and details how the CI/CD pipeline automates the release workflow. For information about the cross-compilation environment setup, see [Cross-Compilation Setup](#5.1).

## Release Process Overview

The payload-dumper-go project employs a tag-based release automation system. When a git tag is pushed to the repository, it automatically triggers a build and release process that creates binaries for multiple operating systems and architectures, generates checksums, and publishes them as a GitHub release.

```mermaid
flowchart TD
    A["Developer pushes tag"] -->|"git push --tags"| B["GitHub Actions triggered"]
    B --> C1["macos-sdk job"]
    C1 -->|"Artifact: osxcross-tarballs"| D["goreleaser job"]
    
    subgraph "macos-sdk job"
        E["Check SDK cache"] -->|"Cache miss"| F["Clone osxcross"]
        F --> G["Package MacOSX SDK"]
        G --> H["Upload SDK artifact"]
        E -->|"Cache hit"| H
    end
    
    subgraph "goreleaser job"
        I["Install dependencies"] --> J["Setup cross-compilation"]
        J --> K1["Linux ARMv7"]
        J --> K2["Linux AArch64"]
        J --> K3["Darwin AMD64"]
        J --> K4["Darwin AArch64"]
        K1 & K2 & K3 & K4 --> L["Run goreleaser"]
        L --> M["Create GitHub Release"]
    end
```

Sources: [.github/workflows/goreleaser.yml:3-7](), [.github/workflows/goreleaser.yml:8-146]()

## Release Workflow Components

The release automation consists of two primary GitHub Actions jobs that work together to create a multi-platform release.

### 1. MacOS SDK Preparation

The first job (`macos-sdk`) runs on a macOS runner and prepares the macOS SDK needed for cross-compilation.

```mermaid
flowchart LR
    A["macos-sdk job"] --> B["actions/cache"]
    B -->|"Cache hit"| D["Upload SDK artifact"]
    B -->|"Cache miss"| C["Package MacOSX SDK"]
    C --> D
    D --> E["osxcross-tarballs artifact"]
```

Sources: [.github/workflows/goreleaser.yml:9-30]()

### 2. GoReleaser Job

The second job (`goreleaser`) runs on Ubuntu in a Fedora 41 container and depends on the completion of the `macos-sdk` job.

```mermaid
flowchart TD
    A["goreleaser job"] --> B["Install dependencies"]
    B --> C["Setup cross-compile environments"]
    
    subgraph "Cross-compilation setup"
        C --> D1["Linux ARMv7"]
        C --> D2["Linux AArch64"]
        C --> D3["Darwin AMD64"]
        C --> D4["Darwin AArch64"]
    end
    
    C --> E["Download osxcross-tarballs"]
    E --> F["Build osxcross"]
    F --> G["Checkout repository"]
    G --> H["Run goreleaser"]
    H --> I["Publish GitHub Release"]
```

Sources: [.github/workflows/goreleaser.yml:32-146]()

## Cross-Compilation Architecture

The project employs a sophisticated cross-compilation setup to build binaries for multiple platforms from a single build job.

```mermaid
flowchart LR
    A["Fedora 41 Container"] --> B["Host Build Environment"]
    
    B --> C1["Linux x86_64"]
    B --> C2["Windows x86_64"]
    
    B --> D1["Linux ARMv7"]
    B --> D2["Linux AArch64"]
    
    B --> E["osxcross"]
    E --> F1["Darwin AMD64"]
    E --> F2["Darwin AArch64"]
    
    subgraph "Target Platforms"
        C1 & C2 & D1 & D2 & F1 & F2
    end
```

Sources: [.github/workflows/goreleaser.yml:38-133]()

## Dependency Installation

The workflow installs a comprehensive set of dependencies needed for the build and cross-compilation process:

| Category | Dependencies |
|----------|--------------|
| Build Tools | autoconf, cmake, git, make, patch |
| Compilers | clang, gcc, mingw32/64 |
| Libraries | glibc-devel, libstdc++-static, libuuid-devel, libxml2-devel, xz-devel |
| Cross-Compilers | arm-linux-gnueabi, aarch64-linux-gnu, osxcross |

Sources: [.github/workflows/goreleaser.yml:38-45]()

## Cross-Compilation Setup Process

Each target architecture requires specific setup steps. Below is a detailed view of this process for each platform:

```mermaid
flowchart TD
    A["Cross-Compilation Setup"] --> B["Linux ARMv7"]
    A --> C["Linux AArch64"]
    A --> D["Darwin AMD64"]
    A --> E["Darwin AArch64"]
    
    subgraph "Linux ARMv7 Setup"
        B --> B1["Install ARM toolchain"]
        B1 --> B2["Build XZ libraries"]
        B2 --> B3["Install to /linux-armv7-buildroot"]
    end
    
    subgraph "Linux AArch64 Setup"
        C --> C1["Install AArch64 toolchain"]
        C1 --> C2["Build XZ libraries"]
        C2 --> C3["Install to /linux-aarch64-buildroot"]
    end
    
    subgraph "Darwin Setup"
        D & E --> F["Download osxcross"]
        F --> G["Build osxcross"]
    end
    
    subgraph "Darwin AMD64 Setup"
        D --> D1["Setup o64-clang compiler"]
        D1 --> D2["Build XZ libraries"]
        D2 --> D3["Install to /darwin-amd64-buildroot"]
    end
    
    subgraph "Darwin AArch64 Setup"
        E --> E1["Setup oa64-clang compiler"]
        E1 --> E2["Build XZ libraries"]
        E2 --> E3["Install to /darwin-aarch64-buildroot"]
    end
```

Sources: [.github/workflows/goreleaser.yml:46-133]()

## Release Trigger Mechanism

The workflow is specifically configured to only run when a git tag is pushed, providing a clean way to differentiate between regular CI builds and release builds.

```mermaid
flowchart TD
    A["Git Push Event"] --> B{"Is it a tag?"}
    B -->|"Yes"| C["Trigger goreleaser workflow"]
    B -->|"No"| D["Trigger regular build workflow"]
    
    C --> E["Build for all platforms"]
    C --> F["Create GitHub Release"]
    
    D --> G["Build on ubuntu-latest"]
    D --> H["Verify compilation only"]
```

Sources: [.github/workflows/goreleaser.yml:3-7](), [.github/workflows/build.yml:3-19]()

## GoReleaser Execution

The final step in the release process is executing GoReleaser, which handles:

1. Building binaries for all configured platforms
2. Generating checksums
3. Creating GitHub releases
4. Uploading artifacts

```mermaid
flowchart LR
    A["goreleaser-action"] --> B["goreleaser release --clean"]
    B --> C["Build binaries"]
    B --> D["Generate checksums"]
    B --> E["Create GitHub Release"]
    B --> F["Upload artifacts"]
```

Sources: [.github/workflows/goreleaser.yml:140-145]()

## Continuous Integration vs Release Builds

The project maintains two separate workflows:

1. **build.yml** - Runs on every push and pull request to verify the code compiles
2. **goreleaser.yml** - Runs only when a tag is pushed to create official releases

This separation allows for efficient CI checks on regular development while reserving the more resource-intensive cross-compilation and release process for actual releases.

| Workflow | Trigger | Purpose | Output |
|----------|---------|---------|--------|
| build.yml | Push, PR | Verify compilation | Build artifact (not published) |
| goreleaser.yml | Tag push | Create release | Multi-platform binaries published as GitHub Release |

Sources: [.github/workflows/build.yml:3-4](), [.github/workflows/goreleaser.yml:3-7]()

## Caching Strategy

The workflow implements caching to optimize build times for repeated executions:

```mermaid
flowchart TD
    A["Cache Strategy"] --> B["osxcross-macos-sdk cache"]
    A --> C["osxcross-target cache"]
    
    B -->|"Cache hit"| D["Skip SDK packaging"]
    B -->|"Cache miss"| E["Package MacOSX SDK"]
    
    C -->|"Cache hit"| F["Skip osxcross build"]
    C -->|"Cache miss"| G["Build osxcross"]
```

Sources: [.github/workflows/goreleaser.yml:12-16](), [.github/workflows/goreleaser.yml:84-88]()

## Artifact Management

The workflow manages artifacts carefully to ensure they're available when needed but cleaned up afterward:

1. The `macos-sdk` job uploads the SDK as an artifact
2. The `goreleaser` job downloads this artifact
3. After consumption, the artifact is deleted to save storage space

Sources: [.github/workflows/goreleaser.yml:27-30](), [.github/workflows/goreleaser.yml:90-94](), [.github/workflows/goreleaser.yml:96-98]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This guide provides technical information for developers who want to contribute to or modify the payload-dumper-go project. It covers development environment setup, project architecture, dependencies, and development workflows. For information about using the tool, see [Getting Started](#2).

## Environment Setup

### Prerequisites

- Go 1.18 or later (as specified in [go.mod:3]())
- Git for version control
- Text editor with Go support (project uses EditorConfig for consistent formatting)

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/ssut/payload-dumper-go.git
cd payload-dumper-go

# Install dependencies
go mod download

# Build the project
go build
```

## Project Structure

### Directory and File Organization

```mermaid
graph TD
    A["Repository Root"] --> B["main.go"]
    A --> C["payload.go"]
    A --> D["update_metadata.pb.go"]
    A --> E[".github/workflows/"]
    A --> F["go.mod/go.sum"]
    
    B["main.go<br>(CLI entry point)"] --> G["Command-line parsing<br>User interaction"]
    C["payload.go<br>(Core functionality)"] --> H["Payload struct<br>Extraction logic"]
    D["update_metadata.pb.go<br>(Generated code)"] --> I["Protocol Buffers<br>Manifest definitions"]
    E[".github/workflows/"] --> J["CI/CD pipelines<br>Automated builds"]
```

Sources: [go.mod](), [.gitignore]()

### Key Components

The project follows a simple structure with two main Go files (`main.go` and `payload.go`) that implement the core functionality:

| File | Purpose |
|------|---------|
| `main.go` | Command-line interface entry point, handles argument parsing |
| `payload.go` | Core payload processing logic, implements extraction functionality |
| `update_metadata.pb.go` | Generated Protocol Buffers code for parsing OTA metadata |
| `go.mod`, `go.sum` | Go module definition and dependency checksums |
| `.github/workflows/` | GitHub Actions workflows for CI/CD |

## Core Modules and Their Relationships

```mermaid
classDiagram
    class main {
        +main()
        +extractPayloadBin(zipfile string) string
        +usage()
    }
    
    class Payload {
        +string Filename
        +*os.File file
        +*DeltaArchiveManifest deltaArchiveManifest
        +int concurrency
        +NewPayload(filename string) *Payload
        +SetConcurrency(concurrency int)
        +Open() error
        +Init() error
        +readDataBlob(offset, length) ([]byte, error)
        +Extract(partition, out) error
        +ExtractAll(targetDir) error
        +ExtractSelected(targetDir, partitions) error
    }
    
    class DeltaArchiveManifest {
        +[]PartitionUpdate Partitions
        +uint32 block_size
    }
    
    class PartitionUpdate {
        +string partition_name
        +[]InstallOperation operations
    }
    
    class InstallOperation {
        +Type type
        +int64 data_offset
        +int64 data_length
        +[]Extent dst_extents
        +bytes data_sha256_hash
    }
    
    main --> Payload : creates and uses
    Payload --> DeltaArchiveManifest : parses and stores
    DeltaArchiveManifest --> PartitionUpdate : contains
    PartitionUpdate --> InstallOperation : contains
```

Sources: [go.mod]()

## Dependencies

### Main Dependencies

payload-dumper-go relies on several external libraries to provide its functionality:

| Dependency | Purpose |
|------------|---------|
| `github.com/dustin/go-humanize` | Formats sizes in human-readable format for UI display |
| `github.com/spencercw/go-xz` | XZ compression/decompression support |
| `github.com/vbauerster/mpb/v5` | Progress bar implementation for CLI |
| `google.golang.org/protobuf` | Protocol Buffers support for metadata parsing |
| `github.com/valyala/gozstd` | Zstandard compression support |

```mermaid
graph TD
    A["payload-dumper-go"] --> B["github.com/dustin/go-humanize"]
    A --> C["github.com/spencercw/go-xz"]
    A --> D["github.com/vbauerster/mpb/v5"]
    A --> E["google.golang.org/protobuf"]
    A --> F["github.com/valyala/gozstd"]
    
    C --> G["XZ decompression<br>(REPLACE_XZ operations)"]
    E --> H["Manifest parsing<br>(DeltaArchiveManifest)"]
    F --> I["ZSTD decompression<br>(ZSTD operations)"]
    D --> J["Progress indicators<br>(Extraction UI)"]
    B --> K["Human-readable sizes<br>(Output formatting)"]
```

Sources: [go.mod:5-9](), [go.mod:12-18]()

### Dependency Management

Add or update dependencies using standard Go module commands:

```bash
# Add a new dependency
go get github.com/example/package

# Update dependencies
go get -u ./...

# Tidy up the module files
go mod tidy
```

## Development Workflow

```mermaid
flowchart TD
    A["Fork repository"] --> B["Clone locally"]
    B --> C["Set up environment"]
    C --> D["Create feature branch"]
    D --> E["Make code changes"]
    E --> F["Build & test locally"]
    F -->|"Failed"| E
    F -->|"Passed"| G["Commit changes"]
    G --> H["Push to fork"]
    H --> I["Open Pull Request"]
    I --> J["Code review"]
    J -->|"Changes requested"| E
    J -->|"Approved"| K["Merge to main"]
```

### Building and Testing

```bash
# Build the project
go build

# Test with a sample payload file
./payload-dumper-go sample_payload.bin

# List partitions without extracting
./payload-dumper-go --list sample_payload.bin

# Extract specific partitions
./payload-dumper-go --partitions system,vendor sample_payload.bin
```

## Code Style and Formatting

The project uses EditorConfig to maintain consistent formatting across different editors:

- Uses tab indentation with equivalent of 2 spaces [.editorconfig:5-6]()
- LF line endings [.editorconfig:7]()
- UTF-8 character encoding [.editorconfig:8]()
- Trailing whitespace trimming [.editorconfig:9]()

Run `go fmt ./...` before committing to ensure code conforms to Go's standard formatting.

## Parallel Processing Implementation

One of the key features of payload-dumper-go is its efficient parallel processing of partition extraction. The diagram below shows how this is implemented:

```mermaid
flowchart TD
    A["Payload.ExtractAll() / ExtractSelected()"] --> B["Set up worker pool"]
    B --> C["Create output directory"]
    C --> D["Extract manifest data"]
    D --> E["Create worker channels"]
    
    subgraph "Worker Pool"
        F["Worker 1"] & G["Worker 2"] & H["Worker N"]
    end
    
    E --> F & G & H
    
    F & G & H --> I["Process InstallOperations"]
    I --> J["Handle by operation type"]
    J --> K["REPLACE: Direct copy"]
    J --> L["REPLACE_XZ: XZ decompression"]
    J --> M["REPLACE_BZ: Bzip2 decompression"]
    J --> N["ZSTD: Zstandard decompression"]
    J --> O["ZERO: Write zeros"]
    
    K & L & M & N & O --> P["Verify SHA256 checksum"]
    P --> Q["Write to output file"]
```

Sources: [go.mod:6-9](), [go.mod:16]()

## Common Development Tasks

### Adding a New Decompression Algorithm

1. Add the required dependency to `go.mod`
2. Implement decompression logic in `payload.go`
3. Add a new operation type in the InstallOperation handling
4. Update the operation type switch statement to support the new algorithm

### Debugging Tips

- Use `--list` flag to examine partition information without extraction
- Set `--concurrency 1` to disable parallel processing for easier debugging
- Check file permissions when extraction fails on specific operating systems

## File Types and Patterns

The project's `.gitignore` file specifies files that should not be tracked by Git:

| Pattern | Description |
|---------|-------------|
| `*.exe`, `*.dll`, `*.so` | Binary executables and libraries |
| `*.test`, `*.out` | Go test binaries and output files |
| `*.zip` | Android OTA update packages |
| `payload.bin` | Extracted payload files |
| `extracted_*/` | Output directories containing extracted partitions |

Sources: [.gitignore:6-10](), [.gitignore:39-42]()

## Contribution Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-new-feature`)
3. Make your changes
4. Ensure code builds and passes manual testing
5. Commit your changes (`git commit -am 'Add some feature'`)
6. Push to the branch (`git push origin feature/my-new-feature`)
7. Create a new Pull Request

Ensure your code follows the project's style guidelines as defined in the `.editorconfig` file before submitting a pull request.

Sources: [.editorconfig]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [go.mod](go.mod)

</details>



## Purpose

This document provides a comprehensive overview of the payload-dumper-go project organization and file structure. It details how the codebase is organized, the purpose of key files and directories, and how they relate to the system's functionality. For information about project dependencies, see [Dependencies](#6.2).

## Repository Overview

payload-dumper-go follows a flat, simple project structure typical of small to medium-sized Go applications. The repository is organized to support the tool's primary function of extracting partitions from Android OTA payload files while maintaining a clean separation of concerns.

```mermaid
graph TD
    subgraph "Root Directory"
        A["main.go"] --- B["payload.go"]
        A --- C["update_metadata.proto"]
        C --- D["update_metadata.pb.go"]
        A --- E["LICENCE"]
        A --- F["README.md"]
        A --- G["go.mod/go.sum"]
        A --- H[".goreleaser.yml"]
        
        subgraph "CI/CD"
            H --- I[".github/workflows"]
            I --- J["goreleaser.yml"]
            I --- K["macos-sdk.yml"]
        end
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style D stroke-width:2px
```

Sources: [go.mod](), [.gitignore]()

## Key Files

The project consists of a small number of core files, each with a specific purpose in the application:

| File | Purpose |
|------|---------|
| `main.go` | Entry point for the application, handles CLI operations |
| `payload.go` | Core payload processing logic |
| `update_metadata.proto` | Protocol Buffer definition for payload structure |
| `update_metadata.pb.go` | Generated code from Protocol Buffer definition |
| `go.mod` | Go module definition and dependencies |
| `go.sum` | Dependency checksums for verification |
| `.goreleaser.yml` | Configuration for the GoReleaser tool |
| `LICENSE` | Apache License 2.0 licensing information |
| `README.md` | Project documentation and usage instructions |

Sources: [go.mod](), [LICENSE]()

## Code Organization

The codebase follows a function-oriented architecture rather than being divided into traditional packages. This design choice reflects the focused purpose of the tool and its relatively compact codebase.

```mermaid
classDiagram
    class main {
        main()
        extractPayloadBin(zipfile string) string
        usage()
    }
    
    class Payload {
        +string Filename
        +*os.File file
        +*payloadHeader header
        +*DeltaArchiveManifest deltaArchiveManifest
        +int concurrency
        +bool initialized
        +NewPayload(filename string) *Payload
        +Open() error
        +Init() error
        +Extract(partition, out) error
        +ExtractAll(targetDir) error
    }
    
    class DeltaArchiveManifest {
        +[]PartitionUpdate Partitions
        +uint32 block_size
    }
    
    class PartitionUpdate {
        +string partition_name
        +[]InstallOperation operations
    }
    
    main --> Payload : creates
    Payload --> DeltaArchiveManifest : contains
    DeltaArchiveManifest --> PartitionUpdate : contains
```

Sources: [go.mod]()

## File Details

### main.go

The `main.go` file serves as the application entry point, providing the command-line interface and handling user input. It coordinates the overall extraction process by:

1. Parsing command-line flags and arguments
2. Handling ZIP files by extracting the payload.bin if needed
3. Creating and initializing a Payload object
4. Directing the extraction process based on user options
5. Providing progress information to the user

### payload.go

This file contains the core `Payload` struct and its methods, which are responsible for:

1. Opening and reading payload.bin files
2. Parsing the payload header and manifest
3. Processing partition updates
4. Handling different operation types (REPLACE, REPLACE_XZ, etc.)
5. Managing parallel extraction through a worker pool
6. Verifying data integrity via checksums

### update_metadata.proto and update_metadata.pb.go

These files define and implement the Protocol Buffer structures used to parse the binary metadata in payload files:

1. `update_metadata.proto` - The Protocol Buffer definition file
2. `update_metadata.pb.go` - The Go code generated from the proto file

The Protocol Buffer definition includes essential structures like:
- `DeltaArchiveManifest`
- `PartitionUpdate`
- `InstallOperation`
- Various enums for operation types

## Data Flow Architecture

The following diagram illustrates how data flows through the project's components during the extraction process:

```mermaid
flowchart TD
    A["User Input\n(Command Line)"] --> B["main.go\nParse Arguments"]
    B --> C{"Is Input ZIP?"}
    C -->|"Yes"| D["Extract payload.bin"]
    C -->|"No"| E["Use Direct File"]
    D & E --> F["payload.go\nCreate Payload Object"]
    F --> G["Parse Manifest\n(update_metadata.pb.go)"]
    G --> H["Process Partitions"]
    H --> I["Worker Pool\nParallel Extraction"]
    I --> J["Decompression\n(XZ/BZ/ZSTD)"]
    J --> K["Write Output Files"]
```

Sources: [go.mod]()

## Build System

The project uses GoReleaser in combination with GitHub Actions for automated building and releasing. This setup is defined in the following files:

1. `.goreleaser.yml` - GoReleaser configuration for building and packaging
2. `.github/workflows/goreleaser.yml` - GitHub Actions workflow for releases
3. `.github/workflows/macos-sdk.yml` - Workflow for macOS SDK preparation

The build system enables cross-platform compilation to support multiple operating systems and architectures:

```mermaid
flowchart TD
    A["Tag Push"] --> B["GitHub Actions Trigger"]
    B --> C["macOS SDK Preparation"]
    B --> D["GoReleaser Execution"]
    D --> E["Cross-Compilation"]
    E --> F["Linux\n(amd64/arm/arm64)"]
    E --> G["macOS\n(amd64/arm64)"]
    E --> H["Windows\n(amd64)"]
    F & G & H --> I["Binary Packaging"]
    I --> J["GitHub Release Creation"]
```

Sources: [go.mod](), [.gitignore]()

## Source Code Organization Patterns

Rather than using a traditional package-based structure with multiple directories, payload-dumper-go uses a flat structure with a small number of files. This approach is well-suited for focused CLI tools with a single primary function.

Key organization patterns in the codebase:

1. **Single Responsibility Files**: Each file has a clear, focused purpose
2. **Function-Oriented Design**: Organized around key functions rather than complex object hierarchies
3. **Clean Separation**: Clear separation between CLI handling, payload processing, and metadata definitions
4. **Minimal Dependencies**: Limited external dependencies focused on essential functionality

Sources: [go.mod](), [.gitignore](), [LICENSE]()

## Development Conventions

The project follows standard Go development conventions:

1. Uses Go modules for dependency management
2. Follows typical Go naming conventions and code style
3. Uses Protocol Buffers for structured data parsing
4. Implements automated cross-platform builds
5. Follows semantic versioning for releases

The `.gitignore` file shows that the project excludes:
- Compiled binaries and object files
- Generated payload.bin files and extracted content
- IDE configuration files
- OS-specific files like .DS_Store

Sources: [.gitignore](), [go.mod]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page documents the external dependencies used in the payload-dumper-go project, explaining their purposes and how they integrate with the system. For information about the overall project structure, see [Project Structure](#6.1).

## Overview of Dependencies

The payload-dumper-go tool relies on several external libraries to handle specific functionalities such as compression/decompression, progress visualization, protocol buffer parsing, and more. Understanding these dependencies is essential for developers who want to contribute to the project or adapt it for specific use cases.

```mermaid
flowchart TD
    subgraph "payload-dumper-go"
        A["main.go"] --> B["payload.go"]
        B --> C["update_metadata.pb.go"]
    end
    
    subgraph "Core Dependencies"
        D["google.golang.org/protobuf"] -.->|"Used for parsing<br/>payload metadata"| C
        E["github.com/spencercw/go-xz"] -.->|"XZ decompression"| B
        F["github.com/valyala/gozstd"] -.->|"ZSTD decompression"| B
    end
    
    subgraph "UI Dependencies"
        G["github.com/vbauerster/mpb/v5"] -.->|"Progress bars"| A
        H["github.com/dustin/go-humanize"] -.->|"Human-readable<br/>file sizes"| A
    end
    
    subgraph "Indirect Dependencies"
        I["github.com/VividCortex/ewma"] -.->|"Used by mpb"| G
        J["github.com/acarl005/stripansi"] -.->|"Used by mpb"| G
        K["github.com/mattn/go-runewidth"] -.->|"Used by mpb"| G
        L["golang.org/x/sys"] -.->|"System calls"| B
    end
```

Sources: [go.mod:1-18](), [go.sum:1-22]()

## Direct Dependencies

These are the libraries that the project directly imports and uses in its codebase:

| Dependency | Version | Purpose |
|------------|---------|---------|
| google.golang.org/protobuf | v1.34.2 | Parsing the protobuf-encoded payload metadata |
| github.com/spencercw/go-xz | v0.0.0-20181128201811-c82a2123b492 | XZ decompression for REPLACE_XZ operations |
| github.com/vbauerster/mpb/v5 | v5.4.0 | Terminal progress bar rendering |
| github.com/dustin/go-humanize | v1.0.1 | Human-readable formatting of file sizes |
| github.com/valyala/gozstd | v1.21.1 | Zstandard decompression for ZSTD operations |

Sources: [go.mod:5-10]()

### Protocol Buffers (protobuf)

Protocol Buffers is Google's language-neutral, platform-neutral, extensible mechanism for serializing structured data. In payload-dumper-go, it's used to parse the metadata in Android OTA payload files.

```mermaid
graph TD
    A["payload.bin file"] --> B["Protocol Buffer Parser"]
    B --> C["DeltaArchiveManifest"]
    C --> D["PartitionUpdates"]
    D --> E["InstallOperations"]
    
    subgraph "protobuf Functionality"
        B -.->|"Unmarshal()"| F["google.golang.org/protobuf"]
        F -.->|"Binary decoding"| G["Structured Go objects"]
    end
```

Sources: [go.mod:9](), [go.sum:20-21]()

### Decompression Libraries

The tool supports multiple compression formats found in Android OTA payload files:

```mermaid
graph TD
    A["InstallOperation"] --> B{Operation Type}
    B -->|"REPLACE_XZ"| C["go-xz Decompression"]
    B -->|"REPLACE_BZ"| D["Built-in bzip2"]
    B -->|"ZSTD"| E["gozstd Decompression"]
    B -->|"REPLACE"| F["No decompression"]
    
    C -.-> G["github.com/spencercw/go-xz"]
    E -.-> H["github.com/valyala/gozstd"]
    
    G & H & D & F --> I["Extracted partition data"]
```

Sources: [go.mod:7](), [go.mod:16](), [go.sum:10-11](), [go.sum:12-13]()

### Progress Visualization

The tool uses the mpb library to display progress information during extraction:

```mermaid
graph LR
    A["Extraction Process"] --> B["Progress Reporting"]
    B --> C["Progress Bar Rendering"]
    
    C -.-> D["github.com/vbauerster/mpb/v5"]
    B -.-> E["github.com/dustin/go-humanize"]
    
    D --> F["Terminal UI with progress bars"]
    E --> G["Human-readable file sizes"]
```

Sources: [go.mod:6](), [go.mod:8](), [go.sum:5-6](), [go.sum:14-15]()

## Indirect Dependencies

These libraries are not directly imported by payload-dumper-go but are required by the direct dependencies:

| Dependency | Version | Used By | Purpose |
|------------|---------|---------|---------|
| github.com/VividCortex/ewma | v1.1.1 | mpb/v5 | Exponentially weighted moving average algorithm for smooth progress bar updates |
| github.com/acarl005/stripansi | v0.0.0-20180116102854-5a71ef0e047d | mpb/v5 | Removing ANSI escape sequences from strings |
| github.com/mattn/go-runewidth | v0.0.9 | mpb/v5 | Calculating string display width for terminal rendering |
| golang.org/x/sys | v0.22.0 | Various | System-level functionality |

Sources: [go.mod:12-18](), [go.sum:1-18]()

## Dependency Usage in the System

The following diagram illustrates how these dependencies are integrated into the payload extraction workflow:

```mermaid
flowchart TD
    A["User Input"] --> B["Command Line Interface<br>main.go"]
    B --> C["Payload Handler<br>payload.go"]
    
    subgraph "Dependency Integration"
        C --> D["Parse Payload Metadata"]
        D -.->|"Uses"| P["google.golang.org/protobuf"]
        
        C --> E["Extract Partitions"]
        E --> F["Create Progress Bars"]
        F -.->|"Uses"| Q["github.com/vbauerster/mpb/v5"]
        
        E --> G["Format Output Sizes"]
        G -.->|"Uses"| R["github.com/dustin/go-humanize"]
        
        E --> H["Decompress Data"]
        H -.->|"XZ"| S["github.com/spencercw/go-xz"]
        H -.->|"ZSTD"| T["github.com/valyala/gozstd"]
    end
    
    C --> I["Extracted Partitions"]
```

Sources: [go.mod:1-18](), [go.sum:1-22]()

## Dependency Management

The project uses Go modules for dependency management. The Go module system, introduced in Go 1.11, provides dependency version control and reproducible builds.

Key files for dependency management:

- **go.mod**: Defines the module path and dependency requirements
- **go.sum**: Contains the expected cryptographic hashes of the content of specific module versions

To update dependencies, the standard Go commands are used:

```
go get -u         # Updates all direct and indirect dependencies
go get -u=patch   # Updates only patch releases
go mod tidy       # Cleans up unused dependencies
```

## Dependency Coupling

The dependency coupling in payload-dumper-go follows a clear separation of concerns:

```mermaid
graph TD
    A["payload-dumper-go"] --> B["Core Processing"]
    A --> C["User Interface"]
    A --> D["Data Parsing"]
    
    B -.->|"Depends on"| E["Decompression Libraries<br>(go-xz, gozstd)"]
    C -.->|"Depends on"| F["UI Libraries<br>(mpb/v5, go-humanize)"]
    D -.->|"Depends on"| G["Parsing Libraries<br>(protobuf)"]
    
    subgraph "Low Coupling Pattern"
        H["Each component isolates<br>its dependencies"]
        I["Dependencies are not<br>shared across components"]
        J["Easy to replace individual<br>dependencies"]
    end
```

Sources: [go.mod:5-10](), [go.mod:12-18]()

## Versioning Strategy

The project specifies exact versions for its dependencies to ensure build reproducibility. For most dependencies, semantic versioning is used (e.g., v1.0.1), while some dependencies use Git commit hashes for pinning to specific commits.

| Versioning Type | Example | Purpose |
|-----------------|---------|---------|
| Semantic Version | `github.com/dustin/go-humanize v1.0.1` | Stable, released versions |
| Commit Hash | `github.com/spencercw/go-xz v0.0.0-20181128201811-c82a2123b492` | Pinning to specific unreleased versions |

Sources: [go.mod:5-18]()

## Dependencies by Functionality

The dependencies can be categorized by the functionality they provide to the system:

### Data Processing

- **google.golang.org/protobuf**: Handles the parsing of structured data from payload.bin files
- **github.com/spencercw/go-xz**: Provides XZ decompression capabilities
- **github.com/valyala/gozstd**: Provides Zstandard decompression capabilities

### User Interface

- **github.com/vbauerster/mpb/v5**: Renders progress bars in the terminal
- **github.com/dustin/go-humanize**: Formats file sizes in human-readable format (KB, MB, GB)
- **github.com/VividCortex/ewma**: Calculates moving averages for smooth progress updates
- **github.com/acarl005/stripansi**: Handles ANSI escape codes in terminal output
- **github.com/mattn/go-runewidth**: Calculates proper string widths for terminal rendering

### System Integration

- **golang.org/x/sys**: Provides low-level operating system functionality

Sources: [go.mod:1-18](), [go.sum:1-22]()