<!-- source: DeepWiki mcp.deepwiki.com · repo ssut/payload-dumper-go · page 6 Development Guide · fetched 2026-11-16 -->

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

