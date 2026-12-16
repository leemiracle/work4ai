<!-- source: DeepWiki mcp.deepwiki.com · repo Shiqan/FortniteReplayDecompressor · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/credits.md](docs/credits.md)
- [src/BenchmarkReader/BenchmarkBinaryReader.cs](src/BenchmarkReader/BenchmarkBinaryReader.cs)
- [src/BenchmarkReader/BenchmarkNetGuidCache.cs](src/BenchmarkReader/BenchmarkNetGuidCache.cs)
- [src/BenchmarkReader/BenchmarkReader.cs](src/BenchmarkReader/BenchmarkReader.cs)
- [src/BenchmarkReader/Program.cs](src/BenchmarkReader/Program.cs)
- [src/FortniteReplayReader.Test/FortniteReplayReader.Test.csproj](src/FortniteReplayReader.Test/FortniteReplayReader.Test.csproj)
- [src/Unreal.Core.Test/Unreal.Core.Test.csproj](src/Unreal.Core.Test/Unreal.Core.Test.csproj)
- [src/Unreal.Encryption.Test/Unreal.Encryption.Test.csproj](src/Unreal.Encryption.Test/Unreal.Encryption.Test.csproj)

</details>



This document covers the development infrastructure, testing frameworks, performance benchmarking tools, and build/release processes for the FortniteReplayDecompressor project. It provides guidance for contributors on testing practices, performance measurement, and understanding the automated CI/CD pipeline.

For information about the core system architecture and data processing pipeline, see [Architecture](#2). For details about specific components and their implementation, see [Core Components](#3).

## Testing Infrastructure

The project employs a comprehensive testing strategy using xUnit as the primary testing framework across multiple test projects. The testing infrastructure validates core functionality including network data parsing, encryption/decryption, and binary data reading.

For details, see [Testing Framework](#5.1).

### Test Project Structure

```mermaid
graph TB
    subgraph "Test_Projects"
        UCT["Unreal.Core.Test<br/>Core Library Tests"]
        UET["Unreal.Encryption.Test<br/>Encryption Tests"]  
        OST["OozSharp.Test<br/>Compression Tests"]
        FRRT["FortniteReplayReader.Test<br/>Integration Tests"]
    end
    
    subgraph "Source_Projects_Under_Test"
        UC["Unreal.Core"]
        UE["Unreal.Encryption"]
        OS["OozSharp"] 
        FRR["FortniteReplayReader"]
    end
    
    subgraph "Test_Infrastructure"
        XU["xUnit Framework"]
        COV["Coverage Collection<br/>Coverlet"]
        MOCK["Mock Implementations"]
    end
    
    UCT --> UC
    UET --> UE
    OST --> OS
    FRRT --> FRR
    
    UCT --> XU
    UET --> XU
    OST --> XU
    FRRT --> XU
    
    FRRT --> MOCK
    UCT --> COV
```

**Sources:** [src/Unreal.Core.Test/Unreal.Core.Test.csproj:1-5](), [src/Unreal.Encryption.Test/Unreal.Encryption.Test.csproj:1-4](), [src/FortniteReplayReader.Test/FortniteReplayReader.Test.csproj:1-5]()

### Core Testing Components

The test projects include specialized data for validating different layers of the replay format. For example, `Unreal.Core.Test` contains dumped demo packets for network layer validation, while `Unreal.Encryption.Test` includes compressed and encrypted chunk dumps.

| Test Project | Key Data Dependencies | Purpose |
|--------------|-----------------------|---------|
| `Unreal.Core.Test` | `demopackets-0.dump` to `demopackets-3.dump` | Validating `NetBitReader` and packet parsing. |
| `Unreal.Encryption.Test` | `compressed-chunk-0.dump`, `compressed.dump` | Validating AES decryption and Oodle decompression. |

**Sources:** [src/Unreal.Core.Test/Unreal.Core.Test.csproj:6-17](), [src/Unreal.Encryption.Test/Unreal.Encryption.Test.csproj:6-14]()

## Performance Benchmarking

The project includes a dedicated `BenchmarkReader` project using `BenchmarkDotNet` for performance analysis and optimization. This infrastructure enables systematic measurement of critical performance paths like bit-level reading and GUID cache lookups.

For details, see [Performance Benchmarking](#5.2).

### Benchmark Categories

```mermaid
graph TB
    subgraph "BenchmarkReader_Project"
        PROG["Program.cs<br/>BenchmarkRunner"]
        BR["BenchmarkReader<br/>End-to-End Performance"]
        BBR["BenchmarkBinaryReader<br/>I/O Performance"]
        BNGC["BenchmarkNetGuidCache<br/>Lookup Performance"]
        BBT["BenchmarkBitReader<br/>Bit-level Operations"]
    end
    
    subgraph "Code_Entities_Measured"
        RR["ReplayReader.ReadReplay"]
        BIO["Unreal.Core.BinaryReader"]
        NGC["Unreal.Core.Models.NetGuidCache"]
        BR_OPS["Unreal.Core.BitReader"]
    end
    
    subgraph "BenchmarkDotNet_Features"
        MD["MemoryDiagnoser"]
        SJ["SimpleJob"]
    end
    
    BR --> RR
    BBR --> BIO
    BNGC --> NGC
    BBT --> BR_OPS
    
    BR --> MD
    BBR --> MD
    BNGC --> MD
    
    PROG --> BR
    PROG --> BBR
    PROG --> BNGC
    PROG --> BBT
```

**Sources:** [src/BenchmarkReader/Program.cs:7](), [src/BenchmarkReader/BenchmarkReader.cs:9-11](), [src/BenchmarkReader/BenchmarkNetGuidCache.cs:8-10](), [src/BenchmarkReader/BenchmarkBinaryReader.cs:8-10]()

### Performance Targets

The `BenchmarkNetGuidCache` specifically targets object lookup performance, simulating high-load scenarios with 10,000 iterations to measure `GetNetFieldExportGroup` and `TryGetClassNetCache` efficiency. End-to-end performance is measured in `BenchmarkReader` using actual replay files.

**Sources:** [src/BenchmarkReader/BenchmarkNetGuidCache.cs:12-33](), [src/BenchmarkReader/BenchmarkReader.cs:19]()

## Build and Release Pipeline

The project maintains a sophisticated CI/CD pipeline that handles multi-OS testing, dependency management, and coordinated package publishing across four NuGet packages.

For details, see [Build and Release Process](#5.3).

### Continuous Integration Workflow

```mermaid
flowchart TD
    subgraph "Trigger_Events"
        PUSH["Push to Branch"]
        PR["Pull Request"]
        MASTER["Push to Master"]
    end
    
    subgraph "Build_Workflow"
        BUILD["Build Solution<br/>Release Config"]
        TEST["Run xUnit Tests"]
    end
    
    subgraph "Publish_Workflow"
        VERSION["Semantic Versioning<br/>github-tag-action"]
        PACK["NuGet Pack & Push"]
        SED["ProjectRef to PackageRef<br/>Substitution"]
    end
    
    PUSH --> BUILD
    PR --> BUILD
    MASTER --> VERSION
    
    BUILD --> TEST
    VERSION --> SED
    SED --> PACK
```

**Sources:** [src/FortniteReplayReader.Test/FortniteReplayReader.Test.csproj:3](), [src/Unreal.Core.Test/Unreal.Core.Test.csproj:3]()

### Package Publishing Strategy

The pipeline handles complex project-to-package reference substitution. During development, projects reference each other locally (e.g., `FortniteReplayReader` references `Unreal.Core`). During the release process, these are converted to versioned NuGet dependencies to ensure consumers receive the correct library versions.

**Sources:** [src/FortniteReplayReader.Test/FortniteReplayReader.Test.csproj:3](), [src/Unreal.Encryption.Test/Unreal.Encryption.Test.csproj:3]()

---

