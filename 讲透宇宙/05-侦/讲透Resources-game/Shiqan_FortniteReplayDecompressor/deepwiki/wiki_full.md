# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/fortnite.ksy](docs/fortnite.ksy)
- [docs/images/fortnite.png](docs/images/fortnite.png)
- [docs/images/replay-overview.png](docs/images/replay-overview.png)
- [docs/index.md](docs/index.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/overview.md](docs/overview.md)
- [src/Unreal.Core/Models/Enums/ParseMode.cs](src/Unreal.Core/Models/Enums/ParseMode.cs)

</details>



## Purpose and Scope

The **FortniteReplayDecompressor** is a .NET library designed to parse and extract structured data from Fortnite replay files (`.replay`). It provides a comprehensive suite of tools for reading the Unreal Engine replay format, decrypting and decompressing data chunks, parsing network packets (bunches), and converting raw binary information into high-level C# objects representing game state, player statistics, and match events.

This document serves as a high-level entry point to the repository. For detailed information on specific subsystems, refer to the following child pages:
*   **[Project Structure](#1.1)**: Details the modular architecture across the five main projects.
*   **[Package Dependencies](#1.2)**: Covers NuGet relationships, CI/CD pipelines, and versioning.

## Core Architecture

The repository is organized into a modular library architecture. The `FortniteReplayReader` project acts as the primary orchestrator, leveraging specialized infrastructure libraries for decompression, decryption, and core Unreal Engine binary parsing.

### System Component Diagram
This diagram illustrates the relationship between the core projects and the data flow from raw files to structured output.

```mermaid
graph TD
    subgraph "Application Layer"
        CR["ConsoleReader<br/>CLI Tool"] 
        BR["BenchmarkReader<br/>Performance Testing"]
    end
    
    subgraph "Orchestration Layer"
        FRR["FortniteReplayReader.dll<br/>FortniteReplayReader"]
    end
    
    subgraph "Foundation Layer"
        UC["Unreal.Core.dll<br/>NetFieldParser & BitReader"]
        UE["Unreal.Encryption.dll<br/>AES Decryptor"]
        OS["OozSharp.dll<br/>Oodle Decompressor"]
    end
    
    subgraph "Data Input"
        RF[".replay File"]
    end
    
    RF --> FRR
    FRR --> UC
    FRR --> UE
    FRR --> OS
    
    CR --> FRR
    BR --> FRR
    
    FRR --> OUT["FortniteReplay Model<br/>(GameData, PlayerData, KillFeed)"]
```
Sources: [README.md:1-22](), [docs/overview.md:1-29](), [docs/introduction.md:1-17]()

### Component Responsibilities

| Project | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **FortniteReplayReader** | Game-specific logic for Fortnite actors and events. | `ReplayReader`, `FortniteReplayBuilder` |
| **Unreal.Core** | Low-level Unreal Engine replay format and network bitstream parsing. | `BitReader`, `NetBitReader`, `NetFieldParser` |
| **OozSharp** | C# implementation of Oodle decompression (Kraken/Mermaid). | `Oodle` |
| **Unreal.Encryption** | Handling AES-ECB decryption for encrypted replay chunks. | `Decryptor` |

Sources: [src/Unreal.Core/Models/Enums/ParseMode.cs:1-40](), [docs/overview.md:14-19](), [.github/workflows/publish.yml:45-79]()

## Main Capabilities

The library replicates the behavior of the Unreal Engine `DemoNetDriver` to reconstruct game sessions from incremental data chunks.

### Replay Format Handling
A replay file consists of a header followed by multiple **Chunks**. The library identifies and processes these chunks based on their type:
*   **Header**: Contains `network_version`, `engine_version`, and `change_list` [docs/fortnite.ksy:64-89]().
*   **ReplayData**: Incremental network packets containing "bunches" for actor replication [docs/overview.md:17-19]().
*   **Checkpoints**: Snapshots of the world state used to allow seeking within a replay [docs/overview.md:9-11]().
*   **Events**: Custom data such as `PlayerElimination` or match statistics [docs/overview.md:11-11]().

### Parsing Modes
Users can control the depth of parsing using the `ParseMode` enum to balance performance and data detail:
*   `EventsOnly`: Only parses text-based events (e.g., eliminations) [src/Unreal.Core/Models/Enums/ParseMode.cs:12-14]().
*   `Minimal` / `Normal`: Standard match and player data [src/Unreal.Core/Models/Enums/ParseMode.cs:17-24]().
*   `Full`: Comprehensive data including detailed player movement and locations [src/Unreal.Core/Models/Enums/ParseMode.cs:27-29]().

Sources: [docs/overview.md:9-13](), [src/Unreal.Core/Models/Enums/ParseMode.cs:1-40](), [docs/introduction.md:31-51]()

## Replay Processing Pipeline

The following diagram maps the logical processing stages to the specific code components that handle them.

```mermaid
flowchart LR
    subgraph "Binary Layer"
        A[".replay Binary"] --> B["BitReader / NetBitReader<br/>Unreal.Core"]
    end
    
    subgraph "Security & Compression"
        B --> C["AES Decryption<br/>Unreal.Encryption"]
        C --> D["Oodle Decompression<br/>OozSharp"]
    end
    
    subgraph "Semantic Layer"
        D --> E["NetFieldParser<br/>Unreal.Core"]
        E --> F["FortniteReplayBuilder<br/>FortniteReplayReader"]
    end
    
    F --> G["Final Object Model"]
```
Sources: [docs/overview.md:14-19](), [.github/workflows/publish.yml:45-79](), [docs/introduction.md:23-27]()

## Basic Usage

The library is designed for ease of use via a high-level `ReplayReader` class. It requires **.NET 10.0** [README.md:12-12]().

```csharp
// Basic initialization and parsing
var replayFile = "your-amazing-fortnite.replay";
var reader = new ReplayReader();
var replay = reader.ReadReplay(replayFile);
```
Sources: [README.md:18-22](), [docs/introduction.md:23-27]()

## Development and Compatibility

*   **Platform Support**: Built with .NET, supporting Windows and Linux [CHANGELOG.md:127-127]().
*   **Version History**: The project tracks Unreal Engine network version changes (e.g., `HISTORY_GAMESTATE_REPLCIATED_TIME_AS_DOUBLE`) to maintain backward compatibility [CHANGELOG.md:54-54]().
*   **CI/CD**: Uses GitHub Actions for automated testing and NuGet publishing [ .github/workflows/build.yml:1-27](), [.github/workflows/publish.yml:1-89]().

For more information on the internal layout of the code, see **[Project Structure](#1.1)**.
For details on external requirements and the build pipeline, see **[Package Dependencies](#1.2)**.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BenchmarkReader/BenchmarkReader.csproj](src/BenchmarkReader/BenchmarkReader.csproj)
- [src/ConsoleReader/ConsoleReader.csproj](src/ConsoleReader/ConsoleReader.csproj)
- [src/FortniteReplayReader/FortniteReplayReader.csproj](src/FortniteReplayReader/FortniteReplayReader.csproj)
- [src/OozSharp/OozSharp.csproj](src/OozSharp/OozSharp.csproj)
- [src/Unreal.Core/Unreal.Core.csproj](src/Unreal.Core/Unreal.Core.csproj)
- [src/Unreal.Encryption/Unreal.Encryption.csproj](src/Unreal.Encryption/Unreal.Encryption.csproj)

</details>



This page provides a technical overview of the `FortniteReplayDecompressor` solution structure, detailing the five main projects, their internal dependencies, and how they map to the functional layers of the Unreal Engine replay parsing pipeline.

## Solution Overview

The solution is structured as a modular set of libraries designed to separate low-level decompression and decryption from high-level Fortnite-specific game logic.

```mermaid
graph TD
    subgraph "Application Layer"
        ConsoleReader["ConsoleReader (Exe)"]
        BenchmarkReader["BenchmarkReader (Exe)"]
    end

    subgraph "Game Logic Layer"
        FRR["FortniteReplayReader (Lib)"]
    end

    subgraph "Engine Core Layer"
        UC["Unreal.Core (Lib)"]
    end

    subgraph "Infrastructure Layer"
        UE["Unreal.Encryption (Lib)"]
        OOZ["OozSharp (Lib)"]
    end

    ConsoleReader --> FRR
    BenchmarkReader --> FRR
    BenchmarkReader --> UC
    BenchmarkReader --> UE
    BenchmarkReader --> OOZ

    FRR --> UC
    FRR --> UE
    UE --> OOZ
```

**Project Dependency Graph**

Sources: [src/ConsoleReader/ConsoleReader.csproj:7](), [src/FortniteReplayReader/FortniteReplayReader.csproj:16-17](), [src/Unreal.Encryption/Unreal.Encryption.csproj:14](), [src/BenchmarkReader/BenchmarkReader.csproj:10-13]()

## Core Projects

### 1. OozSharp
`OozSharp` is a C# implementation of the Oodle decompression algorithms (Kraken, Mermaid, Selkie, Leviathan). It is a leaf dependency in the solution and provides the raw computational power required to handle compressed replay chunks.

*   **Role**: Low-level bitstream decompression.
*   **Key Feature**: Uses `AllowUnsafeBlocks` for performance-critical memory operations during decompression [src/OozSharp/OozSharp.csproj:3]().
*   **Implementation**: Open-source decompressor for Kraken/Mermaid formats [src/OozSharp/OozSharp.csproj:6]().

Sources: [src/OozSharp/OozSharp.csproj:1-16]()

### 2. Unreal.Encryption
This project handles the security layer of Unreal Engine replays. It sits between the raw data and the core parser, ensuring that encrypted chunks are accessible.

*   **Role**: Decryption of replay data blocks.
*   **Dependency**: Relies on `OozSharp` because encrypted chunks in Unreal Engine are often compressed after (or before) encryption [src/Unreal.Encryption/Unreal.Encryption.csproj:14]().
*   **Scope**: Specifically targets the "Unreal Engine replay encryption layer" [src/Unreal.Encryption/Unreal.Encryption.csproj:3]().

Sources: [src/Unreal.Encryption/Unreal.Encryption.csproj:1-16]()

### 3. Unreal.Core
The foundation of the entire replay parsing engine. It contains the generic logic for reading Unreal Engine's `FArchive` format, bit-level stream manipulation, and the base replay parsing pipeline.

*   **Role**: Base library for all Unreal Engine replay reading [src/Unreal.Core/Unreal.Core.csproj:5]().
*   **Responsibility**: Implements the core `BitReader`, `NetBitReader`, and the base `ReplayReader` logic that is agnostic of the specific game (e.g., Fortnite).
*   **Logging**: Integrates with `Microsoft.Extensions.Logging.Abstractions` for diagnostic output [src/Unreal.Core/Unreal.Core.csproj:16]().

Sources: [src/Unreal.Core/Unreal.Core.csproj:1-18]()

### 4. FortniteReplayReader
The primary consumer-facing library. It extends `Unreal.Core` with Fortnite-specific network field exports, actor parsers, and game-specific events (like eliminations and match stats).

*   **Role**: Specialized Fortnite Replay reader [src/FortniteReplayReader/FortniteReplayReader.csproj:5]().
*   **Dependencies**: Orchestrates `Unreal.Core` for engine logic and `Unreal.Encryption` for data access [src/FortniteReplayReader/FortniteReplayReader.csproj:16-17]().
*   **Package**: This is the main packable library intended for NuGet distribution [src/FortniteReplayReader/FortniteReplayReader.csproj:3-6]().

Sources: [src/FortniteReplayReader/FortniteReplayReader.csproj:1-22]()

## Tooling and Benchmarking

### ConsoleReader
A reference implementation and CLI tool used to verify the parser against real-world data.

*   **Usage**: Demonstrates Dependency Injection (DI) setup using `Microsoft.Extensions.DependencyInjection` [src/ConsoleReader/ConsoleReader.csproj:33]().
*   **Test Assets**: Includes a variety of replay files from different Fortnite eras (Season 11 through Chapter 5) to ensure backward compatibility [src/ConsoleReader/ConsoleReader.csproj:10-30]().

### BenchmarkReader
A performance-focused project used to profile the decompressor and parser.

*   **Tooling**: Utilizes `BenchmarkDotNet` [src/BenchmarkReader/BenchmarkReader.csproj:7]().
*   **Integration**: Directly references all core projects to allow for fine-grained benchmarking of specific components like `OozSharp` decompression vs. `Unreal.Core` bit-reading [src/BenchmarkReader/BenchmarkReader.csproj:10-13]().

Sources: [src/ConsoleReader/ConsoleReader.csproj:1-38](), [src/BenchmarkReader/BenchmarkReader.csproj:1-15]()

## Data Flow and Component Interaction

The following diagram illustrates how a raw `.replay` file flows through the various project entities.

```mermaid
sequenceDiagram
    participant File as ".replay File"
    participant CR as "ConsoleReader"
    participant FRR as "FortniteReplayReader"
    participant UC as "Unreal.Core"
    participant UE as "Unreal.Encryption"
    participant OOZ as "OozSharp"

    CR->>FRR: Initialize Reader
    FRR->>UC: Call ReadReplay()
    UC->>File: Read Header & Chunks
    
    rect rgb(240, 240, 240)
    Note over UC, OOZ: Data Processing Pipeline
    UC->>UE: Decrypt Chunk Data
    UE->>OOZ: Decompress (Kraken/Mermaid)
    OOZ-->>UC: Return Raw Bytes
    end

    UC->>FRR: Dispatch NetFieldExports
    FRR->>FRR: Parse Fortnite Game State
    FRR-->>CR: Return Parsed Replay Object
```

**System Data Flow**

Sources: [src/FortniteReplayReader/FortniteReplayReader.csproj:16-17](), [src/Unreal.Encryption/Unreal.Encryption.csproj:14](), [src/ConsoleReader/ConsoleReader.csproj:7]()

---

# Page: Package Dependencies

# Package Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/FortniteReplayReader/FortniteReplayReader.csproj](src/FortniteReplayReader/FortniteReplayReader.csproj)
- [src/Unreal.Core/Unreal.Core.csproj](src/Unreal.Core/Unreal.Core.csproj)

</details>



This document covers the NuGet package structure, dependency relationships, and CI/CD pipeline for the FortniteReplayDecompressor solution. It details how the core projects are organized, their interdependencies, and the automated build and publishing processes that convert project references into versioned NuGet packages.

## Package Architecture Overview

The FortniteReplayDecompressor solution is organized into distinct projects with a clear separation of concerns. During the release process, these are published as NuGet packages.

```mermaid
graph TB
    subgraph "NuGet Packages (Publish Order)"
        OozSharp["OozSharp<br/>Decompression Engine"]
        UnrealEncryption["Unreal.Encryption<br/>AES & Oodle Wrapper"]
        UnrealCore["Unreal.Core<br/>Base Replay Infrastructure"]
        FortniteReplayReader["FortniteReplayReader<br/>Game-Specific Parser"]
    end
    
    subgraph "Applications & Tools"
        ConsoleReader["ConsoleReader<br/>CLI Tool"]
        BenchmarkReader["BenchmarkReader<br/>Performance Suite"]
    end
    
    subgraph "Test Suite"
        Tests["*.Test Projects<br/>xUnit & Coverlet"]
    end
    
    OozSharp --> UnrealEncryption
    UnrealEncryption --> FortniteReplayReader
    UnrealCore --> FortniteReplayReader
    
    FortniteReplayReader --> ConsoleReader
    FortniteReplayReader --> BenchmarkReader
    
    OozSharp -.-> Tests
    UnrealEncryption -.-> Tests
    UnrealCore -.-> Tests
    FortniteReplayReader -.-> Tests
```

**Sources:** [src/FortniteReplayReader/FortniteReplayReader.csproj:16-17](), [.github/workflows/publish.yml:45-79]()

## Dependency Hierarchy and External Packages

The projects follow a strict hierarchy to enable modular consumption. As of version 3.0.0, the solution targets .NET 10.

| Project | Target Framework | External Dependencies |
| :--- | :--- | :--- |
| `OozSharp` | .NET 10.0 | None |
| `Unreal.Core` | .NET 10.0 | `Microsoft.Extensions.Logging.Abstractions` (10.0.0) |
| `Unreal.Encryption` | .NET 10.0 | `OozSharp` (Internal) |
| `FortniteReplayReader` | .NET 10.0 | `Unreal.Core`, `Unreal.Encryption`, `Microsoft.Extensions.Logging.Abstractions` (10.0.0) |

**Sources:** [src/Unreal.Core/Unreal.Core.csproj:1-17](), [src/FortniteReplayReader/FortniteReplayReader.csproj:1-21](), [CHANGELOG.md:12-14]()

## CI/CD Pipeline: Build and Publish

The repository uses two primary GitHub Action workflows to manage the lifecycle of the packages.

### Build Workflow (`build.yml`)
This workflow triggers on every push and pull request to ensure cross-platform compatibility and code quality.
*   **Matrix Strategy**: Runs on both `ubuntu-latest` and `windows-latest` [[.github/workflows/build.yml:14-17]()]
*   **Execution**: Performs `dotnet restore`, `dotnet build`, and `dotnet test` [[.github/workflows/build.yml:24-26]()]

### Publish Workflow (`publish.yml`)
Triggered only on pushes to the `master` branch [[.github/workflows/publish.yml:4-5]()]. It handles semantic versioning and the transformation of the project structure into a package hierarchy.

```mermaid
sequenceDiagram
    participant GH as GitHub Action
    participant NT as NuGet.org
    
    GH->>GH: github-tag-action (Dry Run) to get next version
    GH->>GH: dotnet pack OozSharp
    GH->>NT: dotnet nuget push OozSharp
    
    GH->>GH: sed -i (Replace OozSharp ProjectRef with PackageRef)
    GH->>GH: dotnet pack Unreal.Encryption
    GH->>NT: dotnet nuget push Unreal.Encryption
    
    GH->>GH: dotnet pack Unreal.Core
    GH->>NT: dotnet nuget push Unreal.Core
    
    GH->>GH: sed -i (Replace Core/Encryption ProjectRef with PackageRefs)
    GH->>GH: dotnet pack FortniteReplayReader
    GH->>NT: dotnet nuget push FortniteReplayReader
    
    GH->>GH: github-tag-action (Actual Bump & Push Tag)
```

**Sources:** [.github/workflows/publish.yml:29-48](), [.github/workflows/publish.yml:50-60](), [.github/workflows/publish.yml:67-79]()

## Project-to-Package Conversion Process

A critical technical detail of the release pipeline is the dynamic modification of `.csproj` files. During local development, projects use `ProjectReference` to allow for IDE features like "Go to Definition" across projects. However, NuGet packages must use `PackageReference` to resolve dependencies from the NuGet feed.

The `publish.yml` workflow uses `sed` to perform this substitution in-flight:

1.  **Unreal.Encryption Substitution**: Replaces the local `OozSharp.csproj` reference with the newly generated version of the `OozSharp` package [[.github/workflows/publish.yml:51-51]()].
2.  **FortniteReplayReader Substitution**: Replaces local references for both `Unreal.Core` and `Unreal.Encryption` with their respective package versions [[.github/workflows/publish.yml:68-70]()].

This ensures that consumers of `FortniteReplayReader` automatically pull in the correct versions of the underlying modular libraries without requiring manual maintenance of version strings in the source code.

**Sources:** [.github/workflows/publish.yml:51-51](), [.github/workflows/publish.yml:68-70]()

## Versioning Policy

The project adheres to **Semantic Versioning (SemVer)** [[CHANGELOG.md:5-5]()].
*   **Major Bumps**: Occur for breaking changes or significant platform updates (e.g., v3.0.0 for .NET 10 support) [[CHANGELOG.md:12-14]()].
*   **Minor Bumps**: Occur for new Fortnite season support or significant features (e.g., v2.4.0 for .NET 9 and `FRepMovement` fixes) [[CHANGELOG.md:16-20]()].
*   **Patch Bumps**: Automated via `github-tag-action` using the `DEFAULT_BUMP: patch` setting for standard commits [[.github/workflows/publish.yml:34-34]()].

**Sources:** [CHANGELOG.md:1-157](), [.github/workflows/publish.yml:29-43]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader.Test/PlayerElimTest.cs](src/FortniteReplayReader.Test/PlayerElimTest.cs)
- [src/FortniteReplayReader/FortniteReplayReader.cs](src/FortniteReplayReader/FortniteReplayReader.cs)
- [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs](src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs)
- [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs](src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs)
- [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs](src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs)
- [src/Unreal.Core/ReplayReader.cs](src/Unreal.Core/ReplayReader.cs)

</details>



This document describes the core architectural patterns and design principles of the FortniteReplayDecompressor system. It covers how the major components interact to process Fortnite replay files from raw binary data into structured C# objects.

For information about specific data models and their properties, see [Data Models](#4). For implementation details of individual components, see [Core Components](#3).

## System Overview

The FortniteReplayDecompressor follows a layered architecture that processes Unreal Engine replay files through a series of specialized components. The system is built around an abstract `ReplayReader<T>` foundation that provides the core replay parsing logic, with `FortniteReplayReader` implementing game-specific functionality.

```mermaid
graph TB
    subgraph "Application Layer"
        CR["ConsoleReader"] --> FRR
        BR["BenchmarkReader"] --> FRR
    end
    
    subgraph "Core Processing Engine"
        FRR["FortniteReplayReader<br/>Game-Specific Parser"]
        RR["ReplayReader&lt;T&gt;<br/>Abstract Base Class"]
        FRB["FortniteReplayBuilder<br/>Data Aggregation"]
        
        FRR --> RR
        FRR --> FRB
    end
    
    subgraph "Network Data Parsing"
        NFP["NetFieldParser<br/>Property Deserialization"]
        NGC["NetGuidCache<br/>Object Reference Resolution"]
        
        RR --> NFP
        RR --> NGC
    end
    
    subgraph "Infrastructure Layer"
        UE["Unreal.Encryption<br/>Decryption Services"]
        OS["OozSharp<br/>Oodle Decompression"]
        
        RR --> UE
        RR --> OS
    end
    
    subgraph "Binary Data Reading"
        BR_BIN["BinaryReader<br/>FArchive Implementation"]
        NBR["NetBitReader<br/>Network Bit Parsing"]
        
        RR --> BR_BIN
        RR --> NBR
    end
    
    subgraph "Data Models"
        FR["FortniteReplay<br/>Final Output"]
        GS["GameState<br/>NetFieldExportGroup"]
        FPS["FortPlayerState<br/>NetFieldExportGroup"]
        PP["PlayerPawn<br/>NetFieldExportGroup"]
        
        FRB --> FR
        NFP --> GS
        NFP --> FPS
        NFP --> PP
    end
```

**High-Level System Architecture**

Sources: [src/Unreal.Core/ReplayReader.cs:17-100](), [src/FortniteReplayReader/FortniteReplayReader.cs:22-44]()

## Core Processing Pipeline

The replay processing follows a well-defined pipeline that transforms raw binary replay files into structured game data through multiple phases of parsing, decryption, decompression, and data modeling.

```mermaid
flowchart TD
    A["Raw .replay File"] --> B["ReadReplayInfo<br/>Metadata Parsing"]
    B --> C["ReadReplayChunks<br/>Chunk Processing Loop"]
    
    C --> D{Chunk Type}
    
    D -->|Header| E["ReadReplayHeader<br/>Version & Engine Info"]
    D -->|ReplayData| F["ReadReplayData<br/>Network Packets"]
    D -->|Checkpoint| G["ReadCheckpoint<br/>Game State Snapshots"]
    D -->|Event| H["ReadEvent<br/>Game Events"]
    
    F --> I["DecryptBuffer<br/>AES Decryption"]
    G --> I
    
    I --> J["Decompress<br/>Oodle Decompression"]
    
    J --> K["ReadDemoFrameIntoPlaybackPackets<br/>Frame Processing"]
    
    K --> L["ReceivedRawPacket<br/>Packet Parsing"]
    
    L --> M["NetBitReader<br/>Binary Data Reading"]
    
    M --> N["NetFieldParser<br/>Property Deserialization"]
    
    N --> O["OnExportRead<br/>Game Object Updates"]
    
    O --> P["FortniteReplayBuilder<br/>Data Aggregation"]
    
    H --> Q["ParseElimination<br/>Player Events"]
    H --> R["ParseMatchStats<br/>Game Statistics"]
    
    P --> S["FortniteReplay<br/>Final Structured Data"]
    Q --> S
    R --> S
```

**Core Data Processing Pipeline**

The pipeline handles four main chunk types from replay files:

- **Header chunks** contain version information and engine compatibility data.
- **ReplayData chunks** contain the actual network packets with game state updates.
- **Checkpoint chunks** provide periodic snapshots for fast-forwarding capabilities.
- **Event chunks** contain discrete game events like player eliminations and statistics.

For details, see [Replay Processing Pipeline](#2.1).

Sources: [src/Unreal.Core/ReplayReader.cs:106-116](), [src/Unreal.Core/ReplayReader.cs:162-180](), [src/FortniteReplayReader/FortniteReplayReader.cs:166-213]()

## Network Data Parsing Architecture

The network data parsing system handles the complex task of deserializing Unreal Engine's network-replicated properties from binary data into strongly-typed C# objects using attribute-driven configuration.

```mermaid
graph TB
    subgraph "Binary Data Layer"
        FA["FArchive<br/>Abstract Interface"]
        BR["BinaryReader<br/>Concrete Implementation"]
        NBR["NetBitReader<br/>Network Bit Reading"]
        
        FA --> BR
        BR --> NBR
    end
    
    subgraph "Network Protocol Layer"
        NFP["NetFieldParser<br/>Property Deserialization"]
        NGC["NetGuidCache<br/>Object Reference Cache"]
        VH["VersionHistory Enums<br/>Backward Compatibility"]
        
        NBR --> NFP
        NFP --> NGC
        NFP --> VH
    end
    
    subgraph "Attribute Configuration"
        NFEG["NetFieldExportGroup<br/>Class-Level Attributes"]
        NFE["NetFieldExport<br/>Property-Level Attributes"]
        NFERPC["NetFieldExportRPC<br/>Function-Level Attributes"]
        
        NFP --> NFEG
        NFEG --> NFE
        NFEG --> NFERPC
    end
    
    subgraph "Game Object Models"
        GS["GameState<br/>Match State & Settings"]
        FPS["FortPlayerState<br/>Player Information"]
        PP["PlayerPawn<br/>Character & Movement"]
        SZI["SafeZoneIndicator<br/>Storm Information"]
        SDL["SupplyDropLlama<br/>Map Objects"]
        
        NFP --> GS
        NFP --> FPS  
        NFP --> PP
        NFP --> SZI
        NFP --> SDL
    end
```

**Network Data Parsing System Architecture**

The parsing system uses a three-tier approach:

1.  **Binary Layer**: `FArchive` and `NetBitReader` handle low-level binary data reading with bit-level precision.
2.  **Protocol Layer**: `NetFieldParser` interprets Unreal's network protocol and manages object references via `NetGuidCache`.
3.  **Model Layer**: Attribute-decorated classes define the structure for parsed data, which are then passed to the `FortniteReplayBuilder`.

For details, see [Network Data Parsing](#2.2).

Sources: [src/Unreal.Core/ReplayReader.cs:60-61](), [src/Unreal.Core/ReplayReader.cs:98-99](), [src/FortniteReplayReader/FortniteReplayReader.cs:100-144]()

## Component Interaction Patterns

The system employs several key patterns for component interaction that maintain separation of concerns while enabling complex data processing workflows.

```mermaid
sequenceDiagram
    participant App as "ConsoleReader"
    participant FRR as "FortniteReplayReader"
    participant RR as "ReplayReader&lt;T&gt;"
    participant NFP as "NetFieldParser"
    participant FRB as "FortniteReplayBuilder"
    participant Models as "NetFieldExport Models"
    
    App->>FRR: ReadReplay(filename)
    FRR->>RR: ReadReplay(archive)
    
    loop For each chunk
        RR->>RR: ReadReplayChunks()
        RR->>RR: DecryptBuffer()
        RR->>RR: Decompress()
        RR->>NFP: Parse network data
        NFP->>Models: Deserialize properties
        Models-->>NFP: Populated objects
        NFP-->>RR: Parsed exports
        RR->>FRR: OnExportRead(channelIndex, exportGroup)
        FRR->>FRB: UpdateGameState() / UpdatePlayerState()
    end
    
    RR-->>FRR: Parsing complete
    FRR->>FRB: Build(replay)
    FRB-->>FRR: FortniteReplay object
    FRR-->>App: Final replay data
```

**Component Interaction Sequence**

Key interaction patterns include:

-   **Template Method Pattern**: `ReplayReader<T>` defines the parsing algorithm with game-specific hooks like `OnExportRead` and `OnNetDeltaRead`.
-   **Observer Pattern**: `OnExportRead()` callbacks allow game-specific processing of parsed data.
-   **Builder Pattern**: `FortniteReplayBuilder` accumulates parsed data and constructs the final object graph.

Sources: [src/Unreal.Core/ReplayReader.cs:106-116](), [src/FortniteReplayReader/FortniteReplayReader.cs:81-144](), [src/FortniteReplayReader/FortniteReplayReader.cs:40-43]()

## Version Compatibility System

The architecture includes a sophisticated version compatibility system that handles the evolution of Unreal Engine's network protocol and Fortnite's game-specific data formats across different game versions.

```mermaid
graph LR
    subgraph "Version Detection"
        RH["ReplayHeader<br/>NetworkVersion"]
        RV["ReplayInfo<br/>FileVersion"]
        ENH["EngineNetworkVersion<br/>Protocol Version"]
    end
    
    subgraph "Compatibility Enums"
        NVH["NetworkVersionHistory<br/>Core Protocol Changes"]
        ENVH["EngineNetworkVersionHistory<br/>Engine-Level Changes"]
        RVH["ReplayVersionHistory<br/>File Format Changes"]
    end
    
    subgraph "Conditional Parsing"
        CP["Conditional Property Reading"]
        CS["Conditional Struct Layouts"]
        CF["Conditional Function Signatures"]
    end
    
    RH --> NVH
    RV --> RVH
    ENH --> ENVH
    
    NVH --> CP
    ENVH --> CS
    RVH --> CF
    
    subgraph "Version-Aware Components"
        NFP_V["NetFieldParser<br/>Version-Aware Parsing"]
        NGC_V["NetGuidCache<br/>Version-Aware Caching"]
        BR_V["Branch Detection<br/>Fortnite Version Parsing"]
    end
    
    CP --> NFP_V
    CS --> NGC_V
    CF --> BR_V
```

**Version Compatibility Architecture**

The system handles version compatibility through:

-   **Multi-level Versioning**: File format (`ReplayVersionHistory`), network protocol (`NetworkVersionHistory`), and engine versions (`EngineNetworkVersionHistory`) are tracked independently.
-   **Branch Detection**: `FortniteReplayReader` extracts major and minor versions from the branch string (e.g., `++Fortnite+Release-11.00`) to gate game-specific parsing logic.
-   **Backward Compatibility**: The reader uses these versions to determine which fields are present in the binary stream.

For details, see [Version Compatibility System](#2.3).

Sources: [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs:6-49](), [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs:6-30](), [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs:8-21](), [src/FortniteReplayReader/FortniteReplayReader.cs:49-63]()

---

# Page: Replay Processing Pipeline

# Replay Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader.Test/PlayerElimTest.cs](src/FortniteReplayReader.Test/PlayerElimTest.cs)
- [src/FortniteReplayReader/FortniteReplayReader.cs](src/FortniteReplayReader/FortniteReplayReader.cs)
- [src/OozSharp.Test/CompressedChunk/mermaid-fortnite2.dump](src/OozSharp.Test/CompressedChunk/mermaid-fortnite2.dump)
- [src/OozSharp.Test/DecompressTest.cs](src/OozSharp.Test/DecompressTest.cs)
- [src/OozSharp/Kraken.cs](src/OozSharp/Kraken.cs)
- [src/OozSharp/KrakenDecoder.cs](src/OozSharp/KrakenDecoder.cs)
- [src/Unreal.Core.Test/ReadReplayDataTest.cs](src/Unreal.Core.Test/ReadReplayDataTest.cs)
- [src/Unreal.Core/Models/ExternalData.cs](src/Unreal.Core/Models/ExternalData.cs)
- [src/Unreal.Core/Models/PlaybackPacket.cs](src/Unreal.Core/Models/PlaybackPacket.cs)
- [src/Unreal.Core/Models/ReplayDataInfo.cs](src/Unreal.Core/Models/ReplayDataInfo.cs)
- [src/Unreal.Core/Models/ReplayHeader.cs](src/Unreal.Core/Models/ReplayHeader.cs)
- [src/Unreal.Core/Models/ReplayInfo.cs](src/Unreal.Core/Models/ReplayInfo.cs)
- [src/Unreal.Core/ReplayReader.cs](src/Unreal.Core/ReplayReader.cs)
- [src/Unreal.Encryption/Oodle.cs](src/Unreal.Encryption/Oodle.cs)

</details>



This document explains the complete pipeline for processing Fortnite replay files from raw binary data to structured game objects. The pipeline handles file format parsing, decryption, decompression, network packet processing, and data aggregation.

For information about network field parsing specifically, see [Network Data Parsing](2.2). For details about the FortniteReplayBuilder aggregation logic, see [FortniteReplayBuilder](3.4).

## Overview

The replay processing pipeline transforms compressed, encrypted `.replay` files into structured `FortniteReplay` objects containing game data, player information, events, and map state. The pipeline is implemented as a multi-stage process that handles Unreal Engine's replay format while providing Fortnite-specific data extraction.

## Pipeline Architecture

The following diagram maps the high-level processing stages to the specific class methods and components responsible for execution.

```mermaid
flowchart TD
    RF["Raw .replay File"] --> RR["ReplayReader.ReadReplay()"]
    RR --> RI["ReadReplayInfo()"]
    RI --> RC["ReadReplayChunks()"]
    
    RC --> CD{Chunk Type?}
    CD -->|Header| RH["ReadReplayHeader()"]
    CD -->|ReplayData| RD["ReadReplayData()"]
    CD -->|Checkpoint| RCP["ReadCheckpoint()"]
    CD -->|Event| RE["ReadEvent()"]
    
    RD --> DB["DecryptBuffer()"]
    RCP --> DB
    DB --> DC["Decompress()"]
    DC --> DF["ReadDemoFrameIntoPlaybackPackets()"]
    
    DF --> RP["ReadPacket()"]
    RP --> RRP["ReceivedRawPacket()"]
    RRP --> NFP["NetFieldParser"]
    NFP --> FRB["FortniteReplayBuilder"]
    
    RE --> PE["ParseElimination()"]
    RE --> PS["ParseMatchStats()"]
    
    FRB --> FR["FortniteReplay Object"]
    PE --> FR
    PS --> FR
```

**Sources:** [src/Unreal.Core/ReplayReader.cs:106-116](), [src/FortniteReplayReader/FortniteReplayReader.cs:30-44]()

## File Structure Processing

The replay file follows Unreal Engine's chunk-based format. The pipeline first reads file metadata, then processes chunks sequentially.

### Replay Info Processing

The `ReadReplayInfo()` method parses the file header containing metadata. This metadata determines if the subsequent chunks require decryption or decompression.

| Field | Type | Description |
|-------|------|-------------|
| `FileMagic` | `uint` | Constant `0x1CA2E27F` identifying the format [src/Unreal.Core/ReplayReader.cs:28](). |
| `FileVersion` | `ReplayVersionHistory` | Version of the replay file format [src/Unreal.Core/Models/ReplayInfo.cs:20](). |
| `IsCompressed` | `bool` | Flag indicating if data chunks are compressed [src/Unreal.Core/Models/ReplayInfo.cs:17](). |
| `IsEncrypted` | `bool` | Flag indicating if data chunks are encrypted [src/Unreal.Core/Models/ReplayInfo.cs:18](). |
| `EncryptionKey` | `ReadOnlyMemory<byte>` | Key used for AES decryption [src/Unreal.Core/Models/ReplayInfo.cs:19](). |

**Sources:** [src/Unreal.Core/ReplayReader.cs:525-590](), [src/Unreal.Core/Models/ReplayInfo.cs:8-21]()

### Chunk Type Processing

The `ReadReplayChunks()` method processes different chunk types found in the archive:

| Chunk Type | Handler Method | Purpose |
|------------|----------------|---------|
| `Header` | `ReadReplayHeader()` | Network version, engine info, and game branch (e.g., `++Fortnite+Release-11.00`) [src/Unreal.Core/Models/ReplayHeader.cs:58](). |
| `ReplayData` | `ReadReplayData()` | Main game data packets containing replicated actor updates. |
| `Checkpoint` | `ReadCheckpoint()` | Game state snapshots for seeking; contains `CheckpointInfo` [src/Unreal.Core/ReplayReader.cs:166-174](). |
| `Event` | `ReadEvent()` | Discrete events like player eliminations or match stats [src/FortniteReplayReader/FortniteReplayReader.cs:166-176](). |

**Sources:** [src/Unreal.Core/ReplayReader.cs:312-355](), [src/FortniteReplayReader/FortniteReplayReader.cs:166-213]()

## Data Processing Pipeline

### Decryption and Decompression

`ReplayData` and `Checkpoint` chunks are often protected. The `FortniteReplayReader` implements specific overrides to handle these layers using `Unreal.Encryption` and `OozSharp`.

1.  **Decryption**: Data is decrypted using `DecryptBuffer()`. For encrypted replays, this typically involves AES-ECB.
2.  **Decompression**: Fortnite replays primarily use the **Oodle Mermaid** algorithm. The `Oodle.DecompressReplayData` method wraps the `Kraken.Decompress` implementation [src/Unreal.Encryption/Oodle.cs:19]().

```mermaid
flowchart LR
    subgraph "Code Entity Space"
    AES["Unreal.Encryption.AES"]
    OOD["Unreal.Encryption.Oodle"]
    KRK["OozSharp.Kraken"]
    DEC["KrakenDecoder"]
    end

    subgraph "Data Flow"
    ED["Encrypted Data"] --> AES
    AES --> CD["Compressed Data"]
    CD --> OOD
    OOD --> KRK
    KRK --> DEC
    DEC --> BD["Binary Data (FArchive)"]
    end
```

**Sources:** [src/Unreal.Encryption/Oodle.cs:9-19](), [src/OozSharp/Kraken.cs:27-67](), [src/OozSharp/KrakenDecoder.cs:6-20]()

### Network Packet Processing

Once data is raw binary, it is treated as a stream of `PlaybackPacket` objects. The `ReadDemoFrameIntoPlaybackPackets()` method parses frames into packets which are then dispatched to `ReceivedRawPacket()`.

*   **DataBunch**: Packets are broken down into bunches. The `ReplayReader` maintains a `_currentBunch` [src/Unreal.Core/ReplayReader.cs:72]() to handle partial data.
*   **Channels**: Data is routed to specific `UChannel` instances based on `channelIndex` [src/Unreal.Core/ReplayReader.cs:86]().

**Sources:** [src/Unreal.Core/ReplayReader.cs:795-873](), [src/Unreal.Core/ReplayReader.cs:68-87]()

### Network Field Export Processing

Network exports are processed through the `NetFieldParser` and converted to typed objects. The `ReplayReader` triggers `OnExportRead` or `OnNetDeltaRead` callbacks which the `FortniteReplayReader` uses to populate the `FortniteReplayBuilder`.

**Sources:** [src/FortniteReplayReader/FortniteReplayReader.cs:100-144](), [src/Unreal.Core/ReplayReader.cs:61]()

## Data Aggregation

### FortniteReplayBuilder Processing

The `FortniteReplayBuilder` is the central aggregator. It receives raw network exports and organizes them into the final `FortniteReplay` model.

| Export Type | Builder Method | Target Model |
|------------|----------------|--------------|
| `GameState` | `UpdateGameState()` | `GameData` |
| `FortPlayerState` | `UpdatePlayerState()` | `PlayerData` |
| `PlayerPawn` | `UpdatePlayerPawn()` | `PlayerData` |
| `SafeZoneIndicator` | `UpdateSafeZones()` | `MapData` |
| `BaseWeapon` | `UpdateWeapon()` | `WeaponData` |

**Sources:** [src/FortniteReplayReader/FortniteReplayReader.cs:100-144](), [src/FortniteReplayReader/FortniteReplayReader.cs:40-43]()

## Event Processing

### Player Elimination Events

The `ReadEvent()` method handles special events. For Fortnite, the `PLAYER_ELIMINATION` event is version-sensitive, requiring the `Branch` and `EngineNetworkVersion` to parse correctly.

```mermaid
flowchart TD
    subgraph "ReplayReader (Base)"
    RE["ReadEvent()"]
    DB["DecryptBuffer()"]
    end

    subgraph "FortniteReplayReader (Implementation)"
    PE["ParseElimination()"]
    PMS["ParseMatchStats()"]
    PTS["ParseTeamStats()"]
    end

    RE --> DB
    DB --> EI{Event Group}
    EI -->|"PLAYER_ELIMINATION"| PE
    EI -->|"MATCH_STATS"| PMS
    EI -->|"TEAM_STATS"| PTS
```

**Sources:** [src/FortniteReplayReader/FortniteReplayReader.cs:166-213](), [src/FortniteReplayReader.Test/PlayerElimTest.cs:12-111]()

## Performance Considerations

### Memory Management
The pipeline uses pre-allocated buffers and bit readers to minimize garbage collection during the high-frequency packet processing loop:
*   `_packetReader`, `_exportReader`, `_cmdReader`: Reused `NetBitReader` instances [src/Unreal.Core/ReplayReader.cs:73-75]().
*   `Scratch`: A rented buffer from `ArrayPool<byte>` used during Oodle decompression [src/OozSharp/KrakenDecoder.cs:16-19]().

### Channel Management
Channel arrays are pre-allocated with `DefaultMaxChannelSize = 32767` to handle the maximum possible network channels without resizing [src/Unreal.Core/ReplayReader.cs:23, 86]().

**Sources:** [src/Unreal.Core/ReplayReader.cs:71-76](), [src/OozSharp/KrakenDecoder.cs:14-20]()

---

# Page: Network Data Parsing

# Network Data Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Unreal.Core.Test/FGameplayTagContainerTest.cs](src/Unreal.Core.Test/FGameplayTagContainerTest.cs)
- [src/Unreal.Core/Models/Actor.cs](src/Unreal.Core/Models/Actor.cs)
- [src/Unreal.Core/Models/Enums/FBitArchiveEndIndex.cs](src/Unreal.Core/Models/Enums/FBitArchiveEndIndex.cs)
- [src/Unreal.Core/Models/FFastArraySerializerHeader.cs](src/Unreal.Core/Models/FFastArraySerializerHeader.cs)
- [src/Unreal.Core/Models/FGameplayTag.cs](src/Unreal.Core/Models/FGameplayTag.cs)
- [src/Unreal.Core/Models/NetDeltaUpdate.cs](src/Unreal.Core/Models/NetDeltaUpdate.cs)
- [src/Unreal.Core/Models/NetGuidCache.cs](src/Unreal.Core/Models/NetGuidCache.cs)
- [src/Unreal.Core/Models/NetworkGUID.cs](src/Unreal.Core/Models/NetworkGUID.cs)
- [src/Unreal.Core/Models/UChannel.cs](src/Unreal.Core/Models/UChannel.cs)
- [src/Unreal.Core/NetFieldParser.cs](src/Unreal.Core/NetFieldParser.cs)
- [src/Unreal.Core/ReplayReader.cs](src/Unreal.Core/ReplayReader.cs)

</details>



This document covers the network data parsing system responsible for deserializing network-replicated properties from Unreal Engine replay files into structured C# objects. The system handles bit-level binary data reading, property type resolution, and automatic object creation using reflection and attributes.

For information about the replay file structure and chunk processing, see [Replay Processing Pipeline](2.1). For details about data models and export attributes, see [Network Export Attributes](4.4).

## System Architecture

The network data parsing system operates in distinct layers, transforming raw binary data into strongly-typed C# objects through a sophisticated attribute-driven mapping system.

```mermaid
graph TB
    subgraph "Binary Data Layer"
        BitReader["BitReader<br/>Bit-level Reading"]
        NetBitReader["NetBitReader<br/>Network Serialization"]
        FArchive["FArchive/FBitArchive<br/>Abstract Interfaces"]
    end
    
    subgraph "Network Protocol Layer"
        NetFieldParser["NetFieldParser<br/>Property Deserialization"]
        NetGuidCache["NetGuidCache<br/>Object Reference Resolution"]
        VersionHistory["VersionHistory Enums<br/>Backward Compatibility"]
        UChannel["UChannel<br/>Channel Management"]
    end
    
    subgraph "Data Models Layer"
        NetFieldExportGroup["NetFieldExportGroup<br/>@NetFieldExportGroup"]
        PropertyAttributes["Property Attributes<br/>@NetFieldExport"]
        RPCAttributes["RPC Attributes<br/>@NetFieldExportRPC"]
    end
    
    subgraph "Game Objects"
        Actor["Actor<br/>Base Replicated Object"]
        FortniteObjects["FortPickup, FortInventory<br/>Game-Specific Classes"]
    end
    
    FArchive --> BitReader
    FArchive --> NetBitReader
    NetBitReader --> NetFieldParser
    NetFieldParser --> NetGuidCache
    NetFieldParser --> VersionHistory
    
    NetFieldParser --> NetFieldExportGroup
    NetFieldExportGroup --> PropertyAttributes
    NetFieldExportGroup --> RPCAttributes
    
    NetFieldExportGroup --> Actor
    Actor --> FortniteObjects
    UChannel --> Actor
```

Sources: [src/Unreal.Core/NetFieldParser.cs:18-127](), [src/Unreal.Core/Models/NetGuidCache.cs:12-69](), [src/Unreal.Core/Models/UChannel.cs:10-33](), [src/Unreal.Core/Models/Actor.cs:9-18]()

## Core Binary Reading Infrastructure

The foundation of network data parsing relies on specialized binary readers that can handle Unreal Engine's bit-packed data formats and network serialization protocols.

### BitReader and NetBitReader Hierarchy

```mermaid
graph TB
    FArchive["FArchive<br/>Abstract Base"]
    FBitArchive["FBitArchive<br/>Bit-level Operations"]
    BitReader["BitReader<br/>Implementation"]
    NetBitReader["NetBitReader<br/>Network Extensions"]
    
    FArchive --> FBitArchive
    FBitArchive --> BitReader
    BitReader --> NetBitReader
    
    subgraph "Key Methods"
        ReadBit["ReadBit()"]
        ReadBitsToInt["ReadBitsToInt(int)"]
        ReadIntPacked["ReadIntPacked()"]
        SerializeRepMovement["SerializeRepMovement()"]
        SerializePropertyFloat["SerializePropertyFloat()"]
        SerializePropertyVector["SerializePropertyVector()"]
    end
    
    BitReader --> ReadBit
    BitReader --> ReadBitsToInt
    BitReader --> ReadIntPacked
    NetBitReader --> SerializeRepMovement
    NetBitReader --> SerializePropertyFloat
    NetBitReader --> SerializePropertyVector
```

The `BitReader` class provides fundamental bit-level reading operations, while `NetBitReader` extends it with network-specific serialization methods like `SerializeRepMovement()` and specialized vector quantization support.

Sources: [src/Unreal.Core/Models/NetworkGUID.cs:18-18](), [src/Unreal.Core/Models/FGameplayTag.cs:45-51](), [src/Unreal.Core.Test/FGameplayTagContainerTest.cs:47-50]()

## NetFieldParser: The Core Processing Engine

The `NetFieldParser` class [src/Unreal.Core/NetFieldParser.cs:18-19]() serves as the central component that orchestrates the conversion of network data into C# objects using reflection and attribute-based configuration.

### NetFieldParser Architecture

```mermaid
graph TB
    subgraph "NetFieldParser Components"
        NetFieldGroups["NetFieldGroups<br/>KeyList<string, NetFieldGroupInfo>"]
        GuidCache["GuidCache<br/>NetGuidCache Instance"]
        ObjectsArray["_objects[]<br/>SingleInstanceExport Array"]
        LinqCache["_linqCache<br/>CompiledLinqCache"]
    end
    
    subgraph "Type Resolution"
        NetFieldGroupInfo["NetFieldGroupInfo<br/>Type Metadata"]
        NetFieldInfo["NetFieldInfo<br/>Property Metadata"]
        ClassNetCacheInfo["ClassNetCacheInfo<br/>RPC Metadata"]
    end
    
    subgraph "Core Methods"
        ReadField["ReadField()<br/>Property Parsing"]
        CreateType["CreateType()<br/>Object Instantiation"]
        SetType["SetType()<br/>Value Assignment"]
        CreateSetter["CreateSetter()<br/>IL Generation"]
    end
    
    NetFieldParser --> NetFieldGroups
    NetFieldParser --> GuidCache
    NetFieldParser --> ObjectsArray
    NetFieldParser --> LinqCache
    
    NetFieldGroups --> NetFieldGroupInfo
    NetFieldGroupInfo --> NetFieldInfo
    NetFieldParser --> ClassNetCacheInfo
    
    NetFieldParser --> ReadField
    NetFieldParser --> CreateType
    NetFieldParser --> SetType
    NetFieldParser --> CreateSetter
    
    ReadField --> SetType
    CreateType --> ObjectsArray
```

The parser maintains a registry of export groups discovered through reflection [src/Unreal.Core/NetFieldParser.cs:40-61]() and uses compiled delegates via `DynamicMethod` and `ILGenerator` for efficient property setting [src/Unreal.Core/NetFieldParser.cs:132-159]().

Sources: [src/Unreal.Core/NetFieldParser.cs:18-127](), [src/Unreal.Core/NetFieldParser.cs:132-159]()

## Attribute-Based Object Mapping

The system uses C# attributes to define how network properties map to object properties, enabling automatic deserialization without manual parsing code.

### Export Group Definition

| Attribute Type | Purpose | File Pointer |
|----------------|---------|--------------|
| `NetFieldExportGroup` | Marks classes for parsing and associates them with Unreal engine paths. | [src/Unreal.Core/NetFieldParser.cs:46-49]() |
| `NetFieldExportSubGroup` | Handles property inheritance or shared components. | [src/Unreal.Core/NetFieldParser.cs:64-67]() |
| `NetFieldExportClassNetCache` | Maps RPC and function cache data. | [src/Unreal.Core/NetFieldParser.cs:76-79]() |
| `PlayerController` | Identifies groups specific to player controller state. | [src/Unreal.Core/NetFieldParser.cs:89-92]() |

Sources: [src/Unreal.Core/NetFieldParser.cs:45-95]()

## Object Reference Resolution

The `NetGuidCache` [src/Unreal.Core/Models/NetGuidCache.cs:12-13]() manages the complex task of resolving network object references and maintaining mappings between network identifiers and object instances.

### NetGuidCache Resolution Flow

```mermaid
graph TB
    subgraph "Input Sources"
        NetGuid["NetGuid<br/>Network Object ID"]
        PathName["PathName<br/>Object Path String"]
        ExportGroupName["ExportGroupName<br/>Class Identifier"]
    end
    
    subgraph "Cache Lookups"
        NetGuidToPathName["NetGuidToPathName<br/>Dictionary<uint, string>"]
        NetFieldExportGroupMap["NetFieldExportGroupMap<br/>Dictionary<string, NetFieldExportGroup>"]
        NetFieldExportGroupMapPathFixed["NetFieldExportGroupMapPathFixed<br/>Dictionary<uint, NetFieldExportGroup>"]
        ExternalData["ExternalData<br/>Dictionary<uint, IExternalData>"]
    end
    
    subgraph "Resolution Methods"
        GetNetFieldExportGroup["GetNetFieldExportGroup(uint)"]
        TryGetPathName["TryGetPathName()"]
        TryGetTagName["TryGetTagName()"]
        TryGetClassNetCache["TryGetClassNetCache()"]
    end
    
    NetGuid --> NetGuidToPathName
    PathName --> NetFieldExportGroupMap
    ExportGroupName --> NetFieldExportGroupMapPathFixed
    NetGuid --> ExternalData
    
    NetGuidToPathName --> GetNetFieldExportGroup
    NetFieldExportGroupMap --> TryGetPathName
    NetFieldExportGroupMapPathFixed --> TryGetTagName
    NetFieldExportGroupMap --> TryGetClassNetCache
```

The cache performs path cleaning operations [src/Unreal.Core/Models/NetGuidCache.cs:163-179]() to handle variations in object path formatting and maintains separate mappings for different object types. It specifically handles gameplay tags via `NetworkGameplayTagNodeIndex` [src/Unreal.Core/Models/NetGuidCache.cs:39-58]().

Sources: [src/Unreal.Core/Models/NetGuidCache.cs:12-83](), [src/Unreal.Core/Models/NetGuidCache.cs:118-185]()

## Network Delta and Fast Array Updates

Unreal Engine uses "Fast Array Serialization" to replicate arrays efficiently. The `NetDeltaUpdate` [src/Unreal.Core/Models/NetDeltaUpdate.cs:8-15]() class tracks changes within these structures.

### Fast Array Header and Elements
When an array replicates, it includes a `FFastArraySerializerHeader` [src/Unreal.Core/Models/FFastArraySerializerHeader.cs:7-28]() containing:
- `ArrayReplicationKey`: Identifies the current state of the array.
- `NumChanged`: Number of modified or new elements.
- `NumDeletes`: Number of removed elements.

The `ReplayReader` processes these updates, populating `NetDeltaUpdate` objects to signal whether an element at a specific `ElementIndex` was updated or `Deleted` [src/Unreal.Core/Models/NetDeltaUpdate.cs:10-12]().

Sources: [src/Unreal.Core/Models/NetDeltaUpdate.cs:8-15](), [src/Unreal.Core/Models/FFastArraySerializerHeader.cs:7-28]()

## Gameplay Tag Replication

Gameplay tags use a specialized replication method that can be "Fast" (indexed) or "Dynamic".

### FGameplayTag Serialization
The `FGameplayTag.Serialize` method [src/Unreal.Core/Models/FGameplayTag.cs:27-73]() handles this logic:
1. **Replication Method**: If the engine version is high enough, it reads bits to determine `bUseFastReplication` or `bUseDynamicReplication` [src/Unreal.Core/Models/FGameplayTag.cs:33-40]().
2. **Index Extraction**: Reads the `TagIndex` using `ReadIntPacked()` [src/Unreal.Core/Models/FGameplayTag.cs:45-51]().
3. **Resolution**: The `Resolve` method [src/Unreal.Core/Models/FGameplayTag.cs:75-81]() uses the `NetGuidCache` to turn the numeric index into a human-readable `TagName`.

Sources: [src/Unreal.Core/Models/FGameplayTag.cs:8-82](), [src/Unreal.Core.Test/FGameplayTagContainerTest.cs:45-57]()

## Channel and Actor Management

Replicated data is organized into `UChannel` instances [src/Unreal.Core/Models/UChannel.cs:10-11]().

- **UChannel**: Tracks the `ChannelName`, `ChannelIndex`, and the associated `Actor` [src/Unreal.Core/Models/UChannel.cs:13-30]().
- **Actor Channel**: Specifically handles `Actor` replication, including `Location`, `Rotation`, and `Velocity` [src/Unreal.Core/Models/Actor.cs:11-17]().
- **ReplayReader State**: The `ReplayReader` maintains an array of `Channels` [src/Unreal.Core/ReplayReader.cs:86-86]() and tracks `IgnoringChannels` [src/Unreal.Core/ReplayReader.cs:91-91]() to skip data for actors that aren't relevant to the current parse mode.

Sources: [src/Unreal.Core/Models/UChannel.cs:10-33](), [src/Unreal.Core/Models/Actor.cs:9-18](), [src/Unreal.Core/ReplayReader.cs:81-91]()

---

# Page: Version Compatibility System

# Version Compatibility System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs](src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs)
- [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs](src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs)
- [src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs](src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs)
- [src/Unreal.Core/Models/Enums/RepLayoutFlags.cs](src/Unreal.Core/Models/Enums/RepLayoutFlags.cs)
- [src/Unreal.Core/Models/Enums/ReplayHeaderFlags.cs](src/Unreal.Core/Models/Enums/ReplayHeaderFlags.cs)
- [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs](src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs)
- [src/Unreal.Core/Models/NetworkReplayVersion.cs](src/Unreal.Core/Models/NetworkReplayVersion.cs)

</details>



The Version Compatibility System enables the `FortniteReplayDecompressor` to process replay files across different Unreal Engine versions by maintaining backward compatibility through versioned serialization logic. This system handles the evolution of network protocols, data structures, and serialization formats across engine updates by gating logic behind specific version enums.

## Version Enum Architecture

The system uses three distinct version enums to track compatibility across different layers of the Unreal Engine replay and networking stack:

Title: Version System Logic Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        L1["Engine-level protocol changes"]
        L2["Replay streaming protocol"]
        L3["Local file format features"]
    end

    subgraph "Code Entity Space"
        ENV["EngineNetworkVersionHistory"]
        NVH["NetworkVersionHistory"]
        RVH["ReplayVersionHistory"]
    end

    L1 -.-> ENV
    L2 -.-> NVH
    L3 -.-> RVH

    subgraph "Implementation Consumers"
        direction LR
        ENV --> FHR["FHitResult.Serialize"]
        ENV --> NBR["NetBitReader"]
        NVH --> RR["ReplayReader.ReadDemoHeader"]
        RVH --> RR
    end
```
**Version Enum System Architecture**

*   **`EngineNetworkVersionHistory`**: Tracks 43 different network protocol changes, including serialization of vectors, enums, and actor channels [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs:6-49]().
*   **`NetworkVersionHistory`**: Handles 26 replay-specific network protocol changes, such as engine version storage and level streaming fixes [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs:6-30]().
*   **`ReplayVersionHistory`**: Uses flags for 7 file format features including compression and encryption [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs:8-21]().

Sources: [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs:1-50](), [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs:1-31](), [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs:1-21]()

## Engine Network Version History

The `EngineNetworkVersionHistory` enum is the primary mechanism for gating network serialization changes. It allows the `NetBitReader` to branch its logic based on the version of the engine that recorded the replay.

| Version Range | Purpose | Key Milestone Enums |
|---------------|---------|-------------|
| 1-10 | Early Protocol | `HISTORY_CHANNEL_NAMES`, `HISTORY_NETEXPORT_SERIALIZATION` |
| 11-20 | Serialization Fixes | `HISTORY_FAST_ARRAY_DELTA_STRUCT`, `HISTORY_ENUM_SERIALIZATION_COMPAT` |
| 21-30 | Type Support | `HISTORY_SERIALIZE_DOUBLE_VECTORS_AS_DOUBLES`, `HISTORY_PACKED_VECTOR_LWC_SUPPORT` |
| 31-43 | Modern Features | `HISTORY_GAMESTATE_REPLCIATED_TIME_AS_DOUBLE`, `CustomExports` |

Title: Serialization Version Gating
```mermaid
flowchart TD
    START["NetBitReader.ReadProperty"] --> CHECK["Check EngineNetworkVersion"]
    
    CHECK --> V17{">= HISTORY_ENUM_SERIALIZATION_COMPAT?"}
    V17 -->|Yes| ENUM_NEW["Serialize enum bits into compat checksums"]
    V17 -->|No| ENUM_OLD["Legacy enum serialization"]
    
    CHECK --> V22{">= HISTORY_SERIALIZE_DOUBLE_VECTORS_AS_DOUBLES?"}
    V22 -->|Yes| VEC_DBL["Read FVector as Doubles"]
    V22 -->|No| VEC_FLT["Read FVector as Floats"]

    CHECK --> V36{">= CustomExports?"}
    V36 -->|Yes| TOKENS["Support NetTokens for GameplayTags"]
    V36 -->|No| LEGACY_TAGS["Standard GameplayTag replication"]
```
**Version Check Flow in Serialization**

Sources: [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs:8-43](), [src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs:7-45]()

## Version-Aware Data Structures

The codebase contains structures that explicitly check these versions during their `Serialize` calls. A primary example is how `FHitResult` handles changes to object references and indices.

Title: FHitResult Serialization Logic
```mermaid
graph TD
    subgraph "FHitResult.Serialize"
        F1["Read Bitfield Flags"]
        F2["Check EngineNetworkVersion"]
        
        F2 -- ">= HISTORY_ENUM_SERIALIZATION_COMPAT" --> F3["Read bInvalidElementIndex bit"]
        F2 -- "< HISTORY_HITRESULT_INSTANCEHANDLE" --> F4["Serialize Actor PropertyObject"]
        F2 -- ">= HISTORY_HITRESULT_INSTANCEHANDLE" --> F5["Serialize HitObjectHandle"]
    end
```
**FHitResult Version-Dependent Serialization**

Sources: [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs:24-26](), [src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs:35-42]()

## Replay and Network Version Systems

While `EngineNetworkVersionHistory` handles the "what" of data serialization, `NetworkVersionHistory` and `ReplayVersionHistory` handle the "how" of the replay container.

*   **`NetworkVersionHistory`**: Controls the metadata stored in the replay header. For example, `HISTORY_SAVE_FULL_ENGINE_VERSION` (11) triggered the storage of the full `FEngineVersion` including branch names [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs:18-18]().
*   **`ReplayVersionHistory`**: Handles low-level file features. `HISTORY_ENCRYPTION` (6) determines if the reader must look for encryption keys, while `HISTORY_COMPRESSION` (2) gates the Oodle decompression logic [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs:12-17]().

Sources: [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs:6-30](), [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs:8-21]()

## Version Check Patterns

The codebase follows consistent patterns for version compatibility:

1.  **Threshold Checks**: Logic is gated using `>=` or `<` comparisons against enum members.
2.  **NetworkReplayVersion**: The `NetworkReplayVersion` class stores the `Major`, `Minor`, `Patch`, and `Changelist` extracted from the replay header to assist in identifying the exact game build [src/Unreal.Core/Models/NetworkReplayVersion.cs:6-13]().
3.  **Enum Flags**: `ReplayVersionHistory` and `ReplayHeaderFlags` use bitwise flags to indicate enabled features like `DeltaCheckpoints` or `HasStreamingFixes` [src/Unreal.Core/Models/Enums/ReplayHeaderFlags.cs:9-20]().

Sources: [src/Unreal.Core/Models/NetworkReplayVersion.cs:6-13](), [src/Unreal.Core/Models/Enums/ReplayHeaderFlags.cs:9-20]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader/FortniteReplayBuilder.cs](src/FortniteReplayReader/FortniteReplayBuilder.cs)
- [src/Unreal.Core.Test/FGameplayTagContainerTest.cs](src/Unreal.Core.Test/FGameplayTagContainerTest.cs)
- [src/Unreal.Core/BinaryReader.cs](src/Unreal.Core/BinaryReader.cs)
- [src/Unreal.Core/BitReader.cs](src/Unreal.Core/BitReader.cs)
- [src/Unreal.Core/FArchive.cs](src/Unreal.Core/FArchive.cs)
- [src/Unreal.Core/FBitArchive.cs](src/Unreal.Core/FBitArchive.cs)
- [src/Unreal.Core/Models/FGameplayTag.cs](src/Unreal.Core/Models/FGameplayTag.cs)
- [src/Unreal.Core/Models/NetGuidCache.cs](src/Unreal.Core/Models/NetGuidCache.cs)
- [src/Unreal.Core/NetBitReader.cs](src/Unreal.Core/NetBitReader.cs)
- [src/Unreal.Core/NetFieldParser.cs](src/Unreal.Core/NetFieldParser.cs)
- [src/Unreal.Core/ReplayReader.cs](src/Unreal.Core/ReplayReader.cs)

</details>



This document provides a comprehensive overview of the main system components that form the foundation of the FortniteReplayDecompressor library. It covers the core architectural elements responsible for parsing, decrypting, decompressing, and deserializing Unreal Engine replay files into structured C# objects.

For information about the overall data processing pipeline, see [Architecture](#2). For details about specific data models and their network export attributes, see [Data Models](#4).

## Component Architecture Overview

The core system is built around several key components that work together to transform binary replay data into structured objects:

**System Architecture Diagram**
```mermaid
graph TB
    subgraph "Entry Points"
        FR["FortniteReplayReader"]
        CR["ConsoleReader"]
    end
    
    subgraph "Core Processing Layer"
        RR["ReplayReader&lt;T&gt;<br/>Abstract Base"]
        FRB["FortniteReplayBuilder<br/>Data Aggregator"]
    end
    
    subgraph "Binary Reading Infrastructure"
        BR["BinaryReader<br/>Standard Archives"]
        BitR["BitReader<br/>Bit-level Operations"]
        NBR["NetBitReader<br/>Network Serialization"]
    end
    
    subgraph "Network Processing"
        NFP["NetFieldParser<br/>Property Deserialization"]
        NGC["NetGuidCache<br/>GUID Resolution"]
    end
    
    subgraph "Infrastructure Services"
        UE["Unreal.Encryption<br/>DecryptBuffer()"]
        OS["OozSharp<br/>Oodle.DecompressReplayData()"]
    end
    
    FR --> RR
    CR --> FR
    RR --> FRB
    RR --> BR
    RR --> BitR
    RR --> NBR
    RR --> NFP
    RR --> NGC
    RR --> UE
    RR --> OS
    
    NFP --> NGC
    NBR --> NFP
    BitR --> NBR
```

Sources: [src/Unreal.Core/ReplayReader.cs:17-100](), [src/FortniteReplayReader/FortniteReplayReader.cs:22-44]()

## ReplayReader System Foundation

The `ReplayReader<T>` abstract class serves as the core orchestrator for all replay processing operations. It implements the complete parsing pipeline from raw binary data to structured objects. For details, see [ReplayReader System](#3.1).

### Key Responsibilities

| Component | Primary Function | Key Methods |
|-----------|------------------|-------------|
| `ReplayReader<T>` | Orchestrates parsing pipeline | `ReadReplay()`, `ReadReplayChunks()`, `ReadReplayData()` |
| `FortniteReplayReader` | Game-specific implementation | `OnExportRead()`, `OnChannelOpened()`, `DecryptBuffer()` |
| `FortniteReplayBuilder` | Aggregates game data | `UpdateGameState()`, `UpdateTeamData()`, `Build()` |

### Core Processing Flow

**Replay Parsing Sequence**
```mermaid
flowchart TD
    RR["ReplayReader&lt;T&gt;.ReadReplay()"]
    RI["ReadReplayInfo()<br/>File Metadata"]
    RC["ReadReplayChunks()<br/>Process Data Chunks"]
    
    RR --> RI
    RR --> RC
    
    RC --> RH["ReadReplayHeader()<br/>Network Versions"]
    RC --> RD["ReadReplayData()<br/>Network Packets"]
    RC --> RE["ReadEvent()<br/>Game Events"]
    RC --> RCP["ReadCheckpoint()<br/>State Snapshots"]
    
    RD --> DB["DecryptBuffer()<br/>AES Decryption"]
    RD --> DC["Decompress()<br/>Oodle Decompression"]
    RD --> RDF["ReadDemoFrameIntoPlaybackPackets()"]
    
    RDF --> RP["ReadPacket()<br/>Individual Network Packets"]
    RP --> RRP["ReceivedRawPacket()<br/>Process Bunches"]
```

Sources: [src/Unreal.Core/ReplayReader.cs:106-116](), [src/Unreal.Core/ReplayReader.cs:162-177](), [src/Unreal.Core/ReplayReader.cs:312-355]()

## Binary Data Reading Infrastructure

The system employs a three-tier approach to binary data reading, each optimized for different use cases and data formats. For details, see [Binary Data Reading](#3.2).

### Archive Hierarchy

The binary reading infrastructure follows a clear inheritance hierarchy designed for different data access patterns:

**FArchive Class Hierarchy**
```mermaid
graph TB
    FA["FArchive<br/>Abstract Base<br/>Position, CanRead(), AtEnd()"]
    FBA["FBitArchive<br/>Bit Operations<br/>ReadBit(), ReadBits(), Mark()/Pop()"]
    BR["BinaryReader<br/>Standard Archives<br/>ReadBytes(), ReadUInt32(), ReadFString()"]
    BitR["BitReader<br/>Bit-level Reading<br/>ReadBitsToInt(), ReadSerializedInt()"]
    NBR["NetBitReader<br/>Network Serialization<br/>SerializeRepMovement(), SerializePropertyXXX()"]
    
    FA --> FBA
    FA --> BR
    FBA --> BitR
    BitR --> NBR
    
    FA -.-> VersionInfo["NetworkVersion<br/>EngineNetworkVersion<br/>ReplayHeaderFlags"]
    BitR -.-> BufferMgmt["Buffer: ReadOnlyMemory&lt;byte&gt;<br/>Position: int<br/>LastBit: int"]
    NBR -.-> NetOps["SerializePropertyFloat()<br/>SerializePropertyVector()<br/>SerializeRepMovement()"]
```

### Specialized Reading Operations

| Reader Type | Specialized For | Key Methods |
|-------------|----------------|-------------|
| `BinaryReader` | Standard data types, strings | `ReadUInt32()`, `ReadFString()`, `ReadIntPacked()` |
| `BitReader` | Bit-precise operations | `ReadBit()`, `ReadBitsToInt()`, `ReadSerializedInt()` |
| `NetBitReader` | Network property serialization | `SerializeRepMovement()`, `SerializePropertyVector()`, `SerializePropertyQuantizedVector()` |

Sources: [src/Unreal.Core/FArchive.cs:12-43](), [src/Unreal.Core/BitReader.cs:14-85](), [src/Unreal.Core/NetBitReader.cs:11-40](), [src/Unreal.Core/BinaryReader.cs:12-45]()

## Network Field Processing Engine

The network field processing system handles the complex task of deserializing network-replicated properties using reflection and attribute-driven configuration. For details, see [Network Field Parsing](#3.3).

### NetFieldParser Architecture

**Property Deserialization Engine**
```mermaid
graph LR
    subgraph "Configuration Phase"
        T["Types with<br/>NetFieldExportGroupAttribute"]
        NFP_INIT["NetFieldParser()<br/>Constructor"]
        NFGI["NetFieldGroupInfo<br/>Properties & Handles"]
    end
    
    subgraph "Runtime Processing"
        NFL["NetFieldExport<br/>Property Metadata"]
        NFP_READ["NetFieldParser.ReadField()"]
        ST["SetType()<br/>Property Assignment"]
    end
    
    subgraph "Data Resolution"
        NGC["NetGuidCache<br/>GUID to PathName"]
        RES["IResolvable.Resolve()"]
    end
    
    T --> NFP_INIT
    NFP_INIT --> NFGI
    NFL --> NFP_READ
    NFP_READ --> ST
    ST --> NGC
    NGC --> RES
    
    NFGI -.-> LOOKUP["Properties: KeyList&lt;string, NetFieldInfo&gt;<br/>Handles: Dictionary&lt;uint, NetFieldInfo&gt;"]
    NGC -.-> CACHE["NetGuidToPathName<br/>NetFieldExportGroupMap<br/>ExternalData"]
```

### Property Type Mapping

The `NetFieldParser` maintains comprehensive mappings between Unreal Engine property types and C# representations:

| RepLayoutCmdType | C# Handler | NetBitReader Method |
|------------------|------------|-------------------|
| `PropertyBool` | `bool` | `SerializePropertyBool()` |
| `PropertyFloat` | `float` | `SerializePropertyFloat()` |
| `PropertyVector` | `FVector` | `SerializePropertyVector()` |
| `RepMovement` | `FRepMovement` | `SerializeRepMovement()` |
| `DynamicArray` | `Array` | `ReadArrayField()` |
| `PropertyObject` | `uint` | `SerializePropertyObject()` |

Sources: [src/Unreal.Core/NetFieldParser.cs:18-127](), [src/Unreal.Core/NetFieldParser.cs:356-445](), [src/Unreal.Core/Models/NetGuidCache.cs:12-71]()

## FortniteReplayBuilder

The `FortniteReplayBuilder` is responsible for aggregating raw network exports into the final `FortniteReplay` structure. It manages the correlation between actor channels, player states, and pawns. For details, see [FortniteReplayBuilder](#3.4).

### Key Logic Patterns
- **Channel Tracking**: Maps network channel indices to actor GUIDs using `_actorToChannel` and `_channelToActor` [src/FortniteReplayReader/FortniteReplayBuilder.cs:19-20]().
- **Late Binding**: Queues `PlayerPawn` updates if the corresponding `PlayerState` has not been received yet via `_queuedPlayerPawns` [src/FortniteReplayReader/FortniteReplayBuilder.cs:26-27]().
- **Data Consolidation**: Merges disparate network updates into `GameData`, `MapData`, and `TeamData` collections [src/FortniteReplayReader/FortniteReplayBuilder.cs:15-17]().

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:13-68]()

## Compression and Encryption

Replay data is typically stored in compressed chunks, and some portions may be encrypted. For details, see [Compression and Encryption](#3.5).

- **Encryption**: Uses `DecryptBuffer` to handle AES-ECB decryption of replay chunks [src/Unreal.Core/ReplayReader.cs:176-176]().
- **Compression**: Implements Oodle (Kraken/Mermaid) decompression via `OozSharp` to expand `FArchive` data [src/Unreal.Core/ReplayReader.cs:177-177]().

Sources: [src/Unreal.Core/ReplayReader.cs:162-180]()

## Component Interaction Flow

The following diagram illustrates how the core components interact during replay processing:

**System Interaction Sequence**
```mermaid
sequenceDiagram
    participant FR as FortniteReplayReader
    participant RR as ReplayReader&lt;T&gt;
    participant BR as BinaryReader
    participant NFP as NetFieldParser
    participant NGC as NetGuidCache
    participant FRB as FortniteReplayBuilder
    
    FR->>RR: ReadReplay(archive)
    RR->>BR: ReadReplayChunks()
    BR->>RR: ReadReplayData(chunk)
    RR->>RR: DecryptBuffer() / Decompress()
    RR->>RR: ReadDemoFrameIntoPlaybackPackets()
    RR->>RR: ReceivedRawPacket()
    RR->>NFP: ReadField(export, handle)
    NFP->>NGC: Resolve(netguid)
    NGC-->>NFP: PathName / TagName
    NFP->>NFP: SetType() / CreateSetter()
    NFP-->>RR: Updated object
    RR->>FR: OnExportRead(exportGroup)
    FR->>FRB: UpdatePlayerPawn() / UpdateGameState()
    FRB-->>FR: Aggregated data
```

Sources: [src/Unreal.Core/ReplayReader.cs:106-116](), [src/Unreal.Core/NetFieldParser.cs:281-354](), [src/FortniteReplayReader/FortniteReplayBuilder.cs:59-68]()

---

# Page: ReplayReader System

# ReplayReader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader.Test/PlayerElimTest.cs](src/FortniteReplayReader.Test/PlayerElimTest.cs)
- [src/FortniteReplayReader/FortniteReplayReader.cs](src/FortniteReplayReader/FortniteReplayReader.cs)
- [src/Unreal.Core/Contracts/IEvent.cs](src/Unreal.Core/Contracts/IEvent.cs)
- [src/Unreal.Core/Contracts/IExternalData.cs](src/Unreal.Core/Contracts/IExternalData.cs)
- [src/Unreal.Core/Models/Replay.cs](src/Unreal.Core/Models/Replay.cs)
- [src/Unreal.Core/ReplayReader.cs](src/Unreal.Core/ReplayReader.cs)

</details>



This document covers the `ReplayReader` system, which provides the core infrastructure for parsing Unreal Engine replay files. This system consists of an abstract base class that handles the fundamental replay parsing logic and concrete implementations for specific games like Fortnite.

## Purpose and Architecture

The `ReplayReader` system implements a two-tier architecture where `Unreal.Core.ReplayReader<T>` [src/Unreal.Core/ReplayReader.cs:17-18]() provides the foundational replay parsing capabilities and game-specific implementations extend it with custom logic. The system handles the complete pipeline from raw replay files through decryption, decompression, network packet parsing, and final data model construction.

**ReplayReader Class Hierarchy**

```mermaid
classDiagram
    class ReplayReader_T["ReplayReader<T>"] {
        <<abstract>>
        #_logger: ILogger
        #Replay: T
        #_parseMode: ParseMode
        #_netGuidCache: NetGuidCache
        #_netFieldParser: NetFieldParser
        #Channels: UChannel[]
        +ReadReplay(archive) T
        +ReadReplayInfo(archive) void
        +ReadReplayChunks(archive) void
        +ReadReplayData(archive, size) void
        +ReadReplayHeader(archive) void
        +ReadCheckpoint(archive) void
        +ReadEvent(archive) void
        #OnExportRead(channelIndex, exportGroup)* void
        #OnExternalDataRead(channelIndex, externalData)* void
        #OnNetDeltaRead(channelIndex, update)* void
        #DecryptBuffer(archive, size)* FArchive
        #Decompress(archive)* FArchive
    }
    
    class FortniteReplayReader["FortniteReplayReader.ReplayReader"] {
        -Builder: FortniteReplayBuilder
        +ReadReplay(fileName) FortniteReplay
        +ReadReplay(stream) FortniteReplay
        +ParseElimination(archive, info) PlayerElimination
        +ParseMatchStats(archive, info) Stats
        #OnExportRead(channelIndex, exportGroup) void
        #OnExternalDataRead(channelIndex, externalData) void
        #OnNetDeltaRead(channelIndex, update) void
        #DecryptBuffer(archive, size) FArchive
        #Decompress(archive) FArchive
    }
    
    ReplayReader_T <|-- FortniteReplayReader
```

Sources: [src/Unreal.Core/ReplayReader.cs:17-100](), [src/FortniteReplayReader/FortniteReplayReader.cs:22-28]()

## Core Constants and Configuration

The `ReplayReader` base class defines several critical constants derived from Unreal Engine source code that govern replay parsing behavior:

| Constant | Value | Purpose |
|----------|-------|---------|
| `DefaultMaxChannelSize` | 32767 | Maximum number of network channels [src/Unreal.Core/ReplayReader.cs:23]() |
| `FileMagic` | 0x1CA2E27F | Replay file format identifier [src/Unreal.Core/ReplayReader.cs:28]() |
| `NetworkMagic` | 0x2CF5A13D | Network demo magic number [src/Unreal.Core/ReplayReader.cs:33]() |
| `MetadataMagic` | 0x3D06B24E | Metadata section identifier [src/Unreal.Core/ReplayReader.cs:38]() |
| `MaxPacketSizeInBits` | 16384 | Maximum network packet size [src/Unreal.Core/ReplayReader.cs:43]() |
| `MAX_GUID_COUNT` | 2048 | Maximum GUIDs in a bunch [src/Unreal.Core/ReplayReader.cs:53]() |

Sources: [src/Unreal.Core/ReplayReader.cs:20-53]()

## Replay Processing Pipeline

The replay processing follows a structured pipeline that transforms raw replay files into structured game data:

**Replay Processing Flow**

```mermaid
flowchart TD
    A["ReadReplay(archive)"] --> B["ReadReplayInfo(archive)"]
    B --> C["ReadReplayChunks(archive)"]
    C --> D{"Chunk Type?"}
    
    D -->|Header| E["ReadReplayHeader(archive)"]
    D -->|ReplayData| F["ReadReplayData(archive, size)"]
    D -->|Checkpoint| G["ReadCheckpoint(archive)"]
    D -->|Event| H["ReadEvent(archive)"]
    
    F --> I["DecryptBuffer(archive, size)"]
    G --> I
    H --> I
    
    I --> J["Decompress(archive)"]
    J --> K["ReadDemoFrameIntoPlaybackPackets(archive)"]
    K --> L["ReadPacket(archive)"]
    L --> M["ReceivedRawPacket(data)"]
    M --> N["ProcessBunch(bunch)"]
    N --> O["ProcessExport(export)"]
    O --> P["OnExportRead(channelIndex, exportGroup)"]
    
    E --> Q["Cleanup()"]
    P --> Q
    Q --> R["Return Replay&lt;T&gt;"]
```

Sources: [src/Unreal.Core/ReplayReader.cs:106-116](), [src/Unreal.Core/ReplayReader.cs:312-355](), [src/Unreal.Core/ReplayReader.cs:361-388]()

### Branch Version Detection

In `FortniteReplayReader`, the system detects the game version by parsing the `Branch` string found in the replay header. This string (e.g., `++Fortnite+Release-11.00`) is used to extract `Major` and `Minor` version numbers via regex, which are crucial for gating version-specific parsing logic [src/FortniteReplayReader/FortniteReplayReader.cs:46-63]().

Sources: [src/FortniteReplayReader/FortniteReplayReader.cs:46-63](), [src/FortniteReplayReader/FortniteReplayReader.cs:155-159]()

## Extension Points and Virtual Methods

The abstract `ReplayReader<T>` provides several virtual methods that concrete implementations must override to handle game-specific logic:

### Required Overrides

- **`DecryptBuffer(archive, size)`**: Handles game-specific encryption schemes.
- **`Decompress(archive)`**: Manages compression format specifics.

### Optional Overrides (Fortnite Implementation)

- **`OnExportRead(channelIndex, exportGroup)`**: Processes parsed network field exports. In Fortnite, this dispatches data to the `FortniteReplayBuilder` for entities like `GameState`, `PlayerPawn`, and `SafeZoneIndicator` [src/FortniteReplayReader/FortniteReplayReader.cs:100-144]().
- **`OnNetDeltaRead(channelIndex, update)`**: Processes network delta updates, such as `ActiveGameplayModifier` or `SpawnMachineRepData` (Reboot Vans) [src/FortniteReplayReader/FortniteReplayReader.cs:81-98]().
- **`OnExternalDataRead(channelIndex, externalData)`**: Handles external data packets, used in Fortnite for `PlayerNameData` [src/FortniteReplayReader/FortniteReplayReader.cs:146-153]().

**FortniteReplayReader Data Flow**

```mermaid
flowchart LR
    subgraph "Abstract ReplayReader"
        A["OnExportRead(channelIndex, exportGroup)"]
        B["OnExternalDataRead(channelIndex, externalData)"]
        C["OnNetDeltaRead(channelIndex, update)"]
    end
    
    subgraph "FortniteReplayBuilder"
        D["UpdateGameState(state)"]
        E["UpdatePlayerState(channelIndex, state)"]
        F["UpdatePlayerPawn(channelIndex, pawn)"]
        G["UpdateSafeZones(safeZone)"]
        H["UpdatePrivateName(channelIndex, nameData)"]
        I["UpdateGameplayModifiers(modifier)"]
    end
    
    A -->|"case GameState"| D
    A -->|"case FortPlayerState"| E
    A -->|"case PlayerPawn"| F
    A -->|"case SafeZoneIndicator"| G
    B -->|"case PlayerNameData"| H
    C -->|"case ActiveGameplayModifier"| I
```

Sources: [src/FortniteReplayReader/FortniteReplayReader.cs:81-153]()

## Event Dispatching

Fortnite-specific events are handled in the `ReadEvent` override. The system identifies events by their `Group` or `Metadata` strings and dispatches them to specialized parsers [src/FortniteReplayReader/FortniteReplayReader.cs:166-210]().

- **`ParseElimination`**: Triggered when `info.Group == ReplayEventTypes.PLAYER_ELIMINATION`. It parses binary elimination data which varies significantly across engine versions [src/FortniteReplayReader/FortniteReplayReader.cs:183-188]().
- **`ParseMatchStats`**: Triggered when `info.Metadata == ReplayEventTypes.MATCH_STATS` [src/FortniteReplayReader/FortniteReplayReader.cs:190-194]().
- **`ParseTeamStats`**: Triggered when `info.Metadata == ReplayEventTypes.TEAM_STATS` [src/FortniteReplayReader/FortniteReplayReader.cs:196-200]().

Sources: [src/FortniteReplayReader/FortniteReplayReader.cs:183-205](), [src/FortniteReplayReader.Test/PlayerElimTest.cs:11-115]()

## State Management and Channel Tracking

The `ReplayReader` maintains several critical state components:

### Channel Management
- **`Channels`**: Array of `UChannel` objects tracking active network channels [src/Unreal.Core/ReplayReader.cs:86]().
- **`IgnoringChannels`**: Tracking for channels to ignore during special demo data [src/Unreal.Core/ReplayReader.cs:91]().
- **Channel lifecycle**: Managed through `OnChannelOpened` [src/FortniteReplayReader/FortniteReplayReader.cs:65-71]() and `OnChannelClosed` [src/FortniteReplayReader/FortniteReplayReader.cs:73-79]() callbacks.

### Network State
- **`_netGuidCache`**: Maps network GUIDs to objects and maintains export group mappings [src/Unreal.Core/ReplayReader.cs:60]().
- **`_netFieldParser`**: Handles deserialization of network properties [src/Unreal.Core/ReplayReader.cs:61]().

### Parsing State
- **Counters**: `replayDataIndex`, `checkpointIndex`, `packetIndex`, `bunchIndex` [src/Unreal.Core/ReplayReader.cs:63-66]().
- **Pre-allocated objects**: Reused `NetBitReader` instances (`_packetReader`, `_exportReader`, `_cmdReader`) and `DataBunch` (`_currentBunch`) for performance [src/Unreal.Core/ReplayReader.cs:72-76]().

Sources: [src/Unreal.Core/ReplayReader.cs:60-91](), [src/FortniteReplayReader/FortniteReplayReader.cs:65-79]()

## Performance Considerations

The `ReplayReader` system includes several performance optimizations:

- **Object reuse**: Pre-allocated `NetBitReader`, `DataBunch`, and `NetDeltaUpdate` instances minimize GC pressure [src/Unreal.Core/ReplayReader.cs:72-76]().
- **Cleanup**: The `Cleanup()` method resets all internal buffers and indices to prepare the reader for a new file without re-allocation [src/Unreal.Core/ReplayReader.cs:122-136]().
- **Parse mode flexibility**: The `_parseMode` (Minimal, Normal, Debug) allows the parser to skip expensive operations like property extraction when only top-level event data is required [src/Unreal.Core/ReplayReader.cs:57-58]().

Sources: [src/Unreal.Core/ReplayReader.cs:57-76](), [src/Unreal.Core/ReplayReader.cs:122-136]()

---

# Page: Binary Data Reading

# Binary Data Reading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BenchmarkReader/BenchmarkBitReader.cs](src/BenchmarkReader/BenchmarkBitReader.cs)
- [src/Unreal.Core.Test/BinaryReaderTest.cs](src/Unreal.Core.Test/BinaryReaderTest.cs)
- [src/Unreal.Core.Test/BitReaderTest.cs](src/Unreal.Core.Test/BitReaderTest.cs)
- [src/Unreal.Core.Test/ExternalDataTest.cs](src/Unreal.Core.Test/ExternalDataTest.cs)
- [src/Unreal.Core.Test/NetBitReaderTest.cs](src/Unreal.Core.Test/NetBitReaderTest.cs)
- [src/Unreal.Core.Test/NetExportGuidsTest.cs](src/Unreal.Core.Test/NetExportGuidsTest.cs)
- [src/Unreal.Core.Test/PacketTest.cs](src/Unreal.Core.Test/PacketTest.cs)
- [src/Unreal.Core.Test/ReadDemoFrameTest.cs](src/Unreal.Core.Test/ReadDemoFrameTest.cs)
- [src/Unreal.Core/BinaryReader.cs](src/Unreal.Core/BinaryReader.cs)
- [src/Unreal.Core/BitReader.cs](src/Unreal.Core/BitReader.cs)
- [src/Unreal.Core/FArchive.cs](src/Unreal.Core/FArchive.cs)
- [src/Unreal.Core/FBitArchive.cs](src/Unreal.Core/FBitArchive.cs)
- [src/Unreal.Core/Models/Enums/BuildTargetType.cs](src/Unreal.Core/Models/Enums/BuildTargetType.cs)
- [src/Unreal.Core/Models/Enums/RotatorQuantization.cs](src/Unreal.Core/Models/Enums/RotatorQuantization.cs)
- [src/Unreal.Core/Models/Enums/VectorQuantization.cs](src/Unreal.Core/Models/Enums/VectorQuantization.cs)
- [src/Unreal.Core/Models/FRepMovement.cs](src/Unreal.Core/Models/FRepMovement.cs)
- [src/Unreal.Core/NetBitReader.cs](src/Unreal.Core/NetBitReader.cs)

</details>



This page covers the binary data reading infrastructure that provides bit-level and byte-level reading capabilities for processing Unreal Engine replay files. This system handles the low-level parsing of compressed and encrypted replay data streams.

For information about network field parsing and property deserialization that builds on this infrastructure, see [3.3 Network Field Parsing](). For details about the replay processing pipeline that uses these readers, see [2.1 Replay Processing Pipeline]().

## Architecture Overview

The binary data reading system is built around a hierarchical set of abstract base classes that provide different levels of functionality, with concrete implementations optimized for specific use cases.

### Class Hierarchy

The following diagram illustrates the relationship between the core archive classes. `FArchive` serves as the base for all serialization, while `FBitArchive` introduces bit-level granularity.

```mermaid
classDiagram
    FArchive <|-- FBitArchive
    FArchive <|-- BinaryReader
    FBitArchive <|-- BitReader
    BitReader <|-- NetBitReader
    
    class FArchive {
        +Position : int
        +IsError : bool
        +EngineNetworkVersion : EngineNetworkVersionHistory
        +ReadInt32() : int
        +ReadUInt32() : uint
        +ReadBytes(int) : ReadOnlySpan~byte~
        +ReadFString() : string
        +Seek(int, SeekOrigin) : void
    }
    
    class FBitArchive {
        +MarkPosition : int
        +ReadBit() : bool
        +ReadBits(int) : ReadOnlySpan~byte~
        +ReadBitsToInt(int) : int
        +ReadSerializedInt(int) : uint
        +Mark() : void
        +Pop() : void
    }
    
    class BitReader {
        +LastBit : int
        +PeekBit() : bool
        +ReadIntPacked() : uint
        +ReadPackedVector(int, int) : FVector
        +AppendDataFromChecked(ReadOnlySpan~byte~, int) : void
    }
    
    class NetBitReader {
        +SerializeRepMovement() : FRepMovement
        +SerializePropertyFloat() : float
        +SerializePropertyVector() : FVector
        +SerializePropertyNetId() : string
    }
    
    class BinaryReader {
        +Bytes : ReadOnlyMemory~byte~
        +ReadArray~T~(Func~T~) : T[]
        +ReadFTransform() : FTransform
    }
```

**Sources:** [src/Unreal.Core/FArchive.cs:12-42](), [src/Unreal.Core/FBitArchive.cs:11-13](), [src/Unreal.Core/BitReader.cs:14-15](), [src/Unreal.Core/NetBitReader.cs:11-12](), [src/Unreal.Core/BinaryReader.cs:12-13]()

## Core BitReader Functionality

The `BitReader` class provides the primary bit-level data reading capabilities. It operates on a `ReadOnlyMemory<byte>` buffer and maintains precise bit-level positioning, enabling efficient parsing of tightly packed binary data.

### Key Features

| Feature | Method | Description |
|---------|--------|-------------|
| Bit Reading | `ReadBit()` | Reads individual bits with automatic position advancement [src/Unreal.Core/BitReader.cs:83-94]() |
| Bit Ranges | `ReadBits(int)` | Reads multiple bits into byte arrays [src/Unreal.Core/BitReader.cs:130-175]() |
| Integer Extraction | `ReadBitsToInt(int)` | Converts bit ranges to integer values [src/Unreal.Core/BitReader.cs:98-114]() |
| Packed Integers | `ReadIntPacked()` | Reads variable-length packed integers [src/Unreal.Core/BitReader.cs:319-335]() |
| Position Control | `Mark()`, `Pop()` | Saves and restores reading positions [src/Unreal.Core/BitReader.cs:570-572]() |
| Data Appending | `AppendDataFromChecked()` | Appends additional data during streaming [src/Unreal.Core/BitReader.cs:574-585]() |

### Data Reading Pipeline

The `BitReader` translates raw bytes into structured types by managing a bit-offset `Position`.

```mermaid
flowchart TD
    A["Input Buffer<br/>(ReadOnlyMemory&lt;byte&gt;)"] --> B["BitReader"]
    B --> C["Position Management<br/>(bit-level)"]
    B --> D["ReadBit()<br/>Individual Bits"]
    B --> E["ReadBits(n)<br/>Bit Ranges"]
    B --> F["ReadByte()<br/>Aligned/Misaligned"]
    B --> G["ReadIntPacked()<br/>Variable Length"]
    
    D --> H["bool values"]
    E --> I["byte[] arrays"]
    F --> J["byte values"]
    G --> K["uint values"]
    
    C --> L["Mark()/Pop()<br/>Position Tracking"]
    L --> M["Error Handling<br/>(IsError flag)"]
```

**Sources:** [src/Unreal.Core/BitReader.cs:16-18](), [src/Unreal.Core/BitReader.cs:83-94](), [src/Unreal.Core/BitReader.cs:130-175](), [src/Unreal.Core/BitReader.cs:190-199](), [src/Unreal.Core/BitReader.cs:319-335](), [src/Unreal.Core/BitReader.cs:570-572]()

### Bit-Level Operations

The `BitReader` handles both aligned and misaligned reading operations. When the current position is not byte-aligned, it performs bit shifting operations to extract the correct values across byte boundaries.

```mermaid
flowchart LR
    A["Current Position<br/>(bit offset)"] --> B{"Byte Aligned?"}
    B -->|Yes| C["Direct Memory Access<br/>Buffer.Span[CurrentByte]"]
    B -->|No| D["Bit Shifting<br/>Combine Adjacent Bytes"]
    
    C --> E["Fast Path<br/>Single Operation"]
    D --> F["Calculated Path<br/>Multiple Operations"]
    
    F --> G["(byte1 >> offset) |<br/>(byte2 << remaining)"]
```

**Sources:** [src/Unreal.Core/BitReader.cs:192-199](), [src/Unreal.Core/BitReader.cs:214-226]()

## Network Data Reading

The `NetBitReader` extends `BitReader` with network-specific serialization methods that handle Unreal Engine's network replication data formats, such as quantized vectors and replicated movement.

### Network Serialization Methods

| Method | Purpose | Data Type |
|--------|---------|-----------|
| `SerializeRepMovement()` | Reads replicated movement data [src/Unreal.Core/NetBitReader.cs:40-91]() | `FRepMovement` |
| `SerializePropertyVector()` | Reads 3D vectors [src/Unreal.Core/NetBitReader.cs:96]() | `FVector` |
| `SerializePropertyVector2D()` | Reads 2D vectors [src/Unreal.Core/NetBitReader.cs:101]() | `FVector2D` |
| `SerializePropertyNetId()` | Reads network player IDs [src/Unreal.Core/NetBitReader.cs:174]() | `string` |
| `ReadFixedCompressedFloat()` | Reads compressed floating-point values [src/Unreal.Core/NetBitReader.cs:123-145]() | `float` |

### RepMovement Serialization

The `SerializeRepMovement()` method handles complex logic for actor movement, including physics flags, quantized locations, and version-gated server frames.

```mermaid
flowchart TD
    A["SerializeRepMovement()"] --> B["Read Physics Flags<br/>(2-4 bits)"]
    B --> C["Read Location<br/>(Quantized Vector)"]
    C --> D["Read Rotation<br/>(Byte or Short Components)"]
    D --> E["Read Linear Velocity<br/>(Quantized Vector)"]
    E --> F{"Physics Enabled?"}
    
    F -->|Yes| G["Read Angular Velocity<br/>(Quantized Vector)"]
    F -->|No| H["Skip Angular Data"]
    
    G --> I{"Version >= ServerFrame?"}
    H --> I
    I -->|Yes| J["Read ServerFrame<br/>(Packed Int)"]
    I -->|No| K["Skip Frame Data"]
    
    J --> L["Read ServerPhysicsHandle<br/>(If Enabled)"]
    K --> L
    L --> M["Check Acceleration Flag<br/>(Optional)"]
    M --> N["Complete FRepMovement"]
```

**Sources:** [src/Unreal.Core/NetBitReader.cs:40-91](), [src/Unreal.Core/Models/FRepMovement.cs:9-59]()

## Usage Patterns

### Basic Reading Operations

The readers are typically used in a sequential pattern where data is consumed from the buffer according to a known format specification.

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant BR as "BitReader"
    participant B as "Buffer"
    
    C->>BR: new BitReader(data)
    C->>BR: ReadBit()
    BR->>B: Check bit at position
    B-->>BR: bit value
    BR-->>C: bool
    
    C->>BR: ReadBits(8)
    BR->>B: Read 8 bits from position
    B-->>BR: byte array
    BR-->>C: ReadOnlySpan<byte>
    
    C->>BR: ReadIntPacked()
    BR->>B: Read variable-length int
    B-->>BR: raw bytes
    BR-->>C: uint
```

**Sources:** [src/Unreal.Core.Test/BitReaderTest.cs:14-19](), [src/Unreal.Core.Test/BitReaderTest.cs:54-59](), [src/Unreal.Core/BitReader.cs:319-335]()

### Error Handling and Position Management

All readers implement error handling through the `IsError` flag and provide position management capabilities via `Mark` and `Pop`.

```mermaid
flowchart TD
    A["Start Reading"] --> B["Check CanRead(count)"]
    B -->|False| C["Set IsError = true"]
    B -->|True| D["Perform Read Operation"]
    
    D --> E["Update Position"]
    E --> F{"AtEnd()?"}
    F -->|Yes| G["Reading Complete"]
    F -->|No| H["Continue Reading"]
    
    C --> I["Return Default Value"]
    
    J["Mark()"] --> K["Save Current Position"]
    L["Pop()"] --> M["Restore Saved Position"]
```

**Sources:** [src/Unreal.Core/BitReader.cs:77-79](), [src/Unreal.Core/BitReader.cs:85-88](), [src/Unreal.Core/BitReader.cs:570-572]()

## Performance Considerations

The binary reading infrastructure is designed for high-performance scenarios where large replay files need to be processed efficiently.

### Optimization Strategies

| Strategy | Implementation | Benefit |
|----------|----------------|---------|
| Memory Efficiency | `ReadOnlySpan<byte>` and `ReadOnlyMemory<byte>` | Zero-copy operations where possible [src/Unreal.Core/BitReader.cs:16-40]() |
| Bit-level Precision | Direct bit manipulation | Minimal memory usage for packed data [src/Unreal.Core/BitReader.cs:91-92]() |
| Branch Prediction | Separate fast/slow paths for aligned/misaligned reads | Better CPU performance [src/Unreal.Core/BitReader.cs:141-160]() |
| Error Handling | Single `IsError` flag vs exceptions | Reduced overhead for error conditions [src/Unreal.Core/FArchive.cs:43-48]() |

### Benchmarking

The `BenchmarkBitReader` class provides performance testing for critical operations, showing the efficiency of the core reading methods for high-throughput scenarios.

**Sources:** [src/BenchmarkReader/BenchmarkBitReader.cs:7-40](), [src/Unreal.Core/BitReader.cs:141-146](), [src/Unreal.Core/BitReader.cs:214-226]()

---

# Page: Network Field Parsing

# Network Field Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader/Models/NetFieldExports/FortPoiManager.cs](src/FortniteReplayReader/Models/NetFieldExports/FortPoiManager.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Vehicles/Boat.cs](src/FortniteReplayReader/Models/NetFieldExports/Vehicles/Boat.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Weapons/BaseProjectile.cs](src/FortniteReplayReader/Models/NetFieldExports/Weapons/BaseProjectile.cs)
- [src/Unreal.Core.Test/CompiledLinqCacheTest.cs](src/Unreal.Core.Test/CompiledLinqCacheTest.cs)
- [src/Unreal.Core.Test/FGameplayTagContainerTest.cs](src/Unreal.Core.Test/FGameplayTagContainerTest.cs)
- [src/Unreal.Core.Test/NetFieldParserTest.cs](src/Unreal.Core.Test/NetFieldParserTest.cs)
- [src/Unreal.Core.Test/ReceiveRPCTest.cs](src/Unreal.Core.Test/ReceiveRPCTest.cs)
- [src/Unreal.Core/Attributes/NetFieldExportAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportAttribute.cs)
- [src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs)
- [src/Unreal.Core/Attributes/NetFieldExportRPCAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportRPCAttribute.cs)
- [src/Unreal.Core/Attributes/NetFieldExportSubGroupAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportSubGroupAttribute.cs)
- [src/Unreal.Core/Attributes/RepMovementAttribute.cs](src/Unreal.Core/Attributes/RepMovementAttribute.cs)
- [src/Unreal.Core/CompiledLinqCache.cs](src/Unreal.Core/CompiledLinqCache.cs)
- [src/Unreal.Core/Contracts/INetFieldExportGroup.cs](src/Unreal.Core/Contracts/INetFieldExportGroup.cs)
- [src/Unreal.Core/Contracts/IProperty.cs](src/Unreal.Core/Contracts/IProperty.cs)
- [src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs](src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs)
- [src/Unreal.Core/Models/Enums/RepLayoutFlags.cs](src/Unreal.Core/Models/Enums/RepLayoutFlags.cs)
- [src/Unreal.Core/Models/Enums/ReplayHeaderFlags.cs](src/Unreal.Core/Models/Enums/ReplayHeaderFlags.cs)
- [src/Unreal.Core/Models/FGameplayTag.cs](src/Unreal.Core/Models/FGameplayTag.cs)
- [src/Unreal.Core/Models/NetFieldExport.cs](src/Unreal.Core/Models/NetFieldExport.cs)
- [src/Unreal.Core/Models/NetFieldExportGroup.cs](src/Unreal.Core/Models/NetFieldExportGroup.cs)
- [src/Unreal.Core/Models/NetGuidCache.cs](src/Unreal.Core/Models/NetGuidCache.cs)
- [src/Unreal.Core/NetFieldParser.cs](src/Unreal.Core/NetFieldParser.cs)
- [src/Unreal.Core/Properties/AssemblyInfo.cs](src/Unreal.Core/Properties/AssemblyInfo.cs)

</details>



The Network Field Parsing system is responsible for deserializing network-replicated properties from binary data streams into strongly-typed C# objects. This system handles the mapping of Unreal Engine's network serialization format to .NET data structures, providing attribute-driven configuration and efficient parsing through reflection optimization and IL-based setter generation.

## System Architecture

The Network Field Parsing system consists of two primary components: `NetFieldParser`, which handles the logic of property extraction and assignment, and `NetGuidCache`, which manages object reference resolution.

```mermaid
graph TB
    subgraph "Binary Input Layer"
        NBR["NetBitReader"]
        FBA["FArchive / FBitArchive"]
    end
    
    subgraph "Network Parsing Core"
        NFP["NetFieldParser"]
        NGC["NetGuidCache"]
    end
    
    subgraph "Configuration Layer"
        NFEG["NetFieldExportGroup"]
        NFE["NetFieldExport"]
        ATTRS["NetFieldExportAttribute"]
    end
    
    subgraph "Output Layer"
        INFE["INetFieldExportGroup"]
        PROPS["Property Values"]
    end
    
    subgraph "Performance Layer"
        CLC["CompiledLinqCache"]
        SETTERS["CreateSetter (DynamicMethod)"]
    end
    
    NBR --> NFP
    FBA --> NBR
    NGC --> NFP
    NFEG --> NFP
    NFE --> NFP
    ATTRS --> NFP
    NFP --> INFE
    NFP --> PROPS
    CLC --> NFP
    NFP -- "IL Generation" --> SETTERS
    
    style NFP fill:#ffffff,stroke:#333,stroke-width:3px
    style NGC fill:#ffffff,stroke:#333,stroke-width:3px
```

**Network Field Parsing Architecture**

Sources: [src/Unreal.Core/NetFieldParser.cs:18-29](), [src/Unreal.Core/Models/NetGuidCache.cs:12-69](), [src/Unreal.Core/CompiledLinqCache.cs:1-10]()

## NetFieldParser Implementation

The `NetFieldParser` class orchestrates the deserialization process. It initializes by scanning assemblies for types decorated with network attributes and caches their metadata for high-performance access during replay playback.

### Initialization and Type Discovery
During construction, the parser filters types based on `ParseMode` and assembly names to build a map of available network fields.

| Component | Role | File Reference |
|-----------|------|----------------|
| `NetFieldExportGroupAttribute` | Identifies classes representing replicated actors/objects. | [src/Unreal.Core/NetFieldParser.cs:46-49]() |
| `NetFieldExportSubGroupAttribute` | Allows splitting property definitions across multiple classes. | [src/Unreal.Core/NetFieldParser.cs:64-67]() |
| `NetFieldExportClassNetCacheAttribute` | Used for RPC (Remote Procedure Call) mapping. | [src/Unreal.Core/NetFieldParser.cs:76-79]() |
| `PlayerControllerAttribute` | Specifically tracks groups related to player input/state. | [src/Unreal.Core/NetFieldParser.cs:89-93]() |

Sources: [src/Unreal.Core/NetFieldParser.cs:36-94]()

### Performance Optimizations
To avoid the overhead of standard reflection during the tight loop of replay parsing, the system uses two main optimizations:
1.  **IL-based Setters**: The `CreateSetter` function uses `DynamicMethod` and `ILGenerator` to emit MSIL that directly sets backing fields, bypassing `PropertyInfo.SetValue`. [src/Unreal.Core/NetFieldParser.cs:132-159]()
2.  **CompiledLinqCache**: Uses expression trees to compile fast object factories for each `INetFieldExportGroup` type. [src/Unreal.Core/NetFieldParser.cs:55-56]()

## NetGuidCache and Path Normalization

`NetGuidCache` manages the relationship between `NetGuid` (numeric IDs) and their corresponding object paths or types. It is essential for resolving which `NetFieldExportGroup` should be used to parse a given bitstream.

```mermaid
flowchart TD
    START["GetNetFieldExportGroup(netguid)"]
    CACHE_CHECK{"In _archTypeToExportGroup?"}
    PATH_CHECK{"Path in NetGuidToPathName?"}
    NORMALIZE["CleanPathSuffix() / RemoveAllPathPrefixes()"]
    MAP_LOOKUP{"Match in NetFieldExportGroupMap?"}
    
    START --> CACHE_CHECK
    CACHE_CHECK -- "No" --> PATH_CHECK
    PATH_CHECK -- "Yes" --> NORMALIZE
    NORMALIZE --> MAP_LOOKUP
    MAP_LOOKUP -- "Match" --> SUCCESS["Cache & Return Group"]
    MAP_LOOKUP -- "No Match" --> FAIL["Add to _failedPaths"]
```

**NetGuid Resolution and Path Normalization**

Sources: [src/Unreal.Core/Models/NetGuidCache.cs:118-185](), [src/Unreal.Core/Extensions/PathExtensions.cs:1-10]() (referenced via logic in NetGuidCache)

## Property Deserialization (RepLayout)

Properties are parsed based on the `RepLayoutCmdType` defined in the attributes. The parser dispatches to specific read methods in `NetBitReader` or custom serialization logic.

| RepLayoutCmdType | Implementation Detail | Source |
|------------------|-----------------------|--------|
| `PropertyBool` | Reads a single bit. | [src/Unreal.Core/NetFieldParser.cs:361-365]() |
| `PropertyVector` | Reads 3 floats (X, Y, Z). | [src/Unreal.Core/NetFieldParser.cs:397-401]() |
| `DynamicArray` | Calls `ReadArrayField` to handle nested elements. | [src/Unreal.Core/NetFieldParser.cs:450-454]() |
| `RepMovement` | Uses `FRepMovement` logic with quantization levels. | [src/FortniteReplayReader/Models/NetFieldExports/Vehicles/Boat.cs:21-26]() |
| `Property` | Used for complex types implementing `IProperty`. | [src/Unreal.Core/NetFieldParser.cs:108-112]() |

Sources: [src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs:7-45](), [src/Unreal.Core/NetFieldParser.cs:356-444]()

### FGameplayTag Replication
`FGameplayTag` handles both "Fast" and "Dynamic" replication methods depending on the `EngineNetworkVersion`.
- **Fast Replication**: Uses a packed integer index. [src/Unreal.Core/Models/FGameplayTag.cs:42-46]()
- **Dynamic Replication**: Used when tags are not in the static dictionary, involving authority bits. [src/Unreal.Core/Models/FGameplayTag.cs:47-66]()
- **Resolution**: Implements `IResolvable` to convert indices back to string tags using the `NetGuidCache`. [src/Unreal.Core/Models/FGameplayTag.cs:75-82]()

## RPC and ClassNetCache
For Remote Procedure Calls, the system uses `NetFieldExportClassNetCache`. This maps function names and checksums to C# methods or properties.

```mermaid
classDiagram
    class NetFieldParser {
        +TryGetClassNetCacheProperty(name, group, info)
    }
    class ClassNetCacheInfo {
        +Dictionary Properties
    }
    class NetFieldExportRPCAttribute {
        +string Name
        +string PathName
        +bool IsFunction
    }
    NetFieldParser --> ClassNetCacheInfo : contains
    ClassNetCacheInfo ..> NetFieldExportRPCAttribute : defined by
```

**RPC Mapping Structure**

Sources: [src/Unreal.Core/NetFieldParser.cs:76-86](), [src/Unreal.Core.Test/NetFieldParserTest.cs:35-49](), [src/Unreal.Core/NetFieldParser.cs:228-251]()

## Interfaces: IProperty and IResolvable
- **IProperty**: Any complex type that requires custom serialization logic from a `NetBitReader`. [src/Unreal.Core/NetFieldParser.cs:108-112]()
- **IResolvable**: Types that contain `NetGuid` or indices which must be converted to actual values (like object paths or gameplay tags) after the initial bit-reading is complete. [src/Unreal.Core/Models/FGameplayTag.cs:8-9]()

Sources: [src/Unreal.Core/Models/FGameplayTag.cs:75-82](), [src/Unreal.Core/NetFieldParser.cs:561-567]()

---

# Page: FortniteReplayBuilder

# FortniteReplayBuilder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader.Test/FortniteReplayBuilderTest.cs](src/FortniteReplayReader.Test/FortniteReplayBuilderTest.cs)
- [src/FortniteReplayReader/FortniteReplayBuilder.cs](src/FortniteReplayReader/FortniteReplayBuilder.cs)
- [src/FortniteReplayReader/Models/Inventory.cs](src/FortniteReplayReader/Models/Inventory.cs)
- [src/FortniteReplayReader/Models/InventoryItem.cs](src/FortniteReplayReader/Models/InventoryItem.cs)
- [src/FortniteReplayReader/Models/Llama.cs](src/FortniteReplayReader/Models/Llama.cs)
- [src/FortniteReplayReader/Models/QueuedPlayerPawn.cs](src/FortniteReplayReader/Models/QueuedPlayerPawn.cs)
- [src/FortniteReplayReader/Models/SupplyDrop.cs](src/FortniteReplayReader/Models/SupplyDrop.cs)
- [src/Unreal.Core/Contracts/ITelemetryEvent.cs](src/Unreal.Core/Contracts/ITelemetryEvent.cs)

</details>



The `FortniteReplayBuilder` class is responsible for aggregating and transforming parsed network field exports into a structured `FortniteReplay` object. It serves as the central state accumulator during replay processing, maintaining intermediate data structures and relationships between game entities before producing the final replay data model.

For information about the network parsing pipeline that feeds data to the builder, see [Network Field Parsing](3.3). For details about the final data models produced by the builder, see [Game Data Models](4.1).

## Architecture Overview

The `FortniteReplayBuilder` operates as a stateful aggregator that receives incremental updates from the network parsing system and maintains internal mappings between actors, channels, and game entities.

### Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Network Parsing Layer"
        NFP["NetFieldParser"]
        NE["Network Exports"]
    end
    
    subgraph "FortniteReplayBuilder State"
        GD["GameData"]
        MD["MapData"] 
        KF["KillFeed List"]
        ACM["Actor/Channel Mappings"]
        PS["Player State Dict"]
        QP["Queued PlayerPawns"]
        TD["Team Data Dict"]
        WD["Weapon Data"]
        ID["Inventory Data"]
    end
    
    subgraph "Update Methods"
        UGS["UpdateGameState()"]
        UPS["UpdatePlayerState()"]
        UPP["UpdatePlayerPawn()"]
        USZ["UpdateSafeZones()"]
        UL["UpdateLlama()"]
        USD["UpdateSupplyDrop()"]
        UI["UpdateInventory()"]
        UW["UpdateWeapon()"]
    end
    
    subgraph "Final Output"
        FR["FortniteReplay"]
        FGD["Final GameData"]
        FMD["Final MapData"]
        FKF["Final KillFeed"]
        FPD["Final PlayerData"]
        FTD["Final TeamData"]
    end
    
    NFP --> NE
    NE --> UGS
    NE --> UPS
    NE --> UPP
    NE --> USZ
    NE --> UL
    NE --> USD
    NE --> UI
    NE --> UW
    
    UGS --> GD
    UPS --> PS
    UPS --> KF
    UPP --> PS
    USZ --> MD
    UL --> MD
    USD --> MD
    UI --> ID
    UW --> WD
    
    PS --> ACM
    UPP --> QP
    
    GD --> FGD
    MD --> FMD
    KF --> FKF
    PS --> FPD
    PS --> FTD
    
    FGD --> FR
    FMD --> FR
    FKF --> FR
    FPD --> FR
    FTD --> FR
```

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:13-68]()

### State Management Architecture

```mermaid
flowchart TB
    subgraph "Channel/Actor Mappings"
        ATC["_actorToChannel<br/>Dictionary&lt;uint, uint&gt;"]
        CTA["_channelToActor<br/>Dictionary&lt;uint, uint&gt;"]
        PCTS["_pawnChannelToStateChannel<br/>Dictionary&lt;uint, uint&gt;"]
    end
    
    subgraph "Player Management"
        PL["_players<br/>Dictionary&lt;uint, PlayerData&gt;"]
        QP["_queuedPlayerPawns<br/>Dictionary&lt;uint, List&lt;QueuedPlayerPawn&gt;&gt;"]
        OSP["_onlySpectatingPlayers<br/>HashSet&lt;uint&gt;"]
    end
    
    subgraph "Game Entity Collections"
        TM["_teams<br/>Dictionary&lt;int?, TeamData&gt;"]
        LL["_llamas<br/>Dictionary&lt;uint, Llama&gt;"]
        RV["_rebootVans<br/>Dictionary&lt;int, RebootVan&gt;"]
        SD["_drops<br/>Dictionary&lt;uint, SupplyDrop&gt;"]
    end
    
    subgraph "Equipment Tracking"
        INV["_inventories<br/>Dictionary&lt;uint, Inventory&gt;"]
        WP["_weapons<br/>Dictionary&lt;uint, WeaponData&gt;"]
        UW["_unknownWeapons<br/>Dictionary&lt;uint, WeaponData&gt;"]
    end
    
    subgraph "Core Data"
        GD["GameData"]
        MD["MapData"]
        KF["KillFeed<br/>List&lt;KillFeedEntry&gt;"]
    end
    
    ATC -.-> CTA
    PCTS --> PL
    PL --> QP
    PL --> TM
    
    style ATC fill:#f9f9f9
    style PL fill:#f9f9f9  
    style GD fill:#e8f5e8
```

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:15-40]()

## Core Update Methods

The builder provides specialized update methods for different types of network field exports, each responsible for maintaining specific aspects of the game state.

### Game State Updates

The `UpdateGameState` method processes global game information and match metadata:

| Property | Source Field | Purpose |
|----------|--------------|---------|
| `GameSessionId` | `state.GameSessionId` | Unique match identifier |
| `WinningTeam` | `state.WinningTeam` | Final match winner |
| `MaxPlayers` | `state.TeamCount` | Match capacity |
| `TeamSize` | `state.TeamSize` | Players per team |
| `AircraftStartTime` | `state.AircraftStartTime` | Battle bus timing |
| `SafeZonesStartTime` | `state.SafeZonesStartTime` | Storm timing |

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:107-144]()

### Player State Management

The `UpdatePlayerState` method handles player lifecycle and statistics:

```mermaid
flowchart TD
    UPS["UpdatePlayerState(channelIndex, state)"]
    
    UPS --> CHK1{"bOnlySpectator?"}
    CHK1 -->|Yes| SKIP["Add to _onlySpectatingPlayers<br/>Return early"]
    CHK1 -->|No| CHK2{"Already spectating?"}
    CHK2 -->|Yes| SKIP
    CHK2 -->|No| CHK3{"New player?"}
    
    CHK3 -->|Yes| CREATE["Create new PlayerData<br/>Add to _players dict"]
    CHK3 -->|No| UPDATE["Update existing PlayerData"]
    
    CREATE --> MARK{"Is recorder?"}
    MARK -->|Yes| OWNER["Set IsReplayOwner = true"]
    MARK -->|No| STATS["Update player stats"]
    OWNER --> STATS
    
    UPDATE --> STATS
    STATS --> KILL["Check for death/DBNO"]
    KILL --> COSMETICS["Update cosmetics"]
    COSMETICS --> QUEUE["HandleQueuedPlayerPawns()"]
```

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:193-260]()

### Player Pawn Processing

The `UpdatePlayerPawn` method manages player cosmetics and movement data, with special handling for out-of-order network packets:

```mermaid
flowchart TD
    UPP["UpdatePlayerPawn(channelIndex, pawn)"]
    
    UPP --> CHK1{"pawn.PlayerState?"}
    CHK1 -->|Has Value| LOOKUP["Lookup state channel<br/>from _actorToChannel"]
    CHK1 -->|No Value| FALLBACK["Try _pawnChannelToStateChannel"]
    
    LOOKUP --> CHK2{"Channel found?"}
    CHK2 -->|Yes| LINK["Update _pawnChannelToStateChannel<br/>Get PlayerData"]
    CHK2 -->|No| QUEUE["Add to _queuedPlayerPawns<br/>Return early"]
    
    FALLBACK --> CHK3{"PlayerData found?"}
    CHK3 -->|Yes| PROCESS["Process pawn data"]
    CHK3 -->|No| RETURN["Return early"]
    
    LINK --> PROCESS
    QUEUE --> END["End"]
    PROCESS --> COSMETIC["Update cosmetics:<br/>Character, Backpack, Glider, etc."]
    COSMETIC --> MOVEMENT["Add movement data:<br/>ReplicatedMovement, states"]
    MOVEMENT --> END
    RETURN --> END
```

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:303-391]()

## Queuing Mechanism

The builder implements a late-binding mechanism to handle out-of-order network packets where `PlayerPawn` data arrives before the corresponding `PlayerState` actor has been mapped to a channel:

### QueuedPlayerPawn Structure

```mermaid
classDiagram
    class QueuedPlayerPawn {
        +uint ChannelId
        +PlayerPawn PlayerPawn
    }
    
    class FortniteReplayBuilder {
        -Dictionary~uint, List~QueuedPlayerPawn~~ _queuedPlayerPawns
        +HandleQueuedPlayerPawns(uint stateChannelIndex)
    }
    
    FortniteReplayBuilder --> QueuedPlayerPawn : manages
```

Sources: [src/FortniteReplayReader/Models/QueuedPlayerPawn.cs:5-9](), [src/FortniteReplayReader/FortniteReplayBuilder.cs:26]()

The queuing process works as follows:

1. When `UpdatePlayerPawn` receives a pawn with a `PlayerState` reference [src/FortniteReplayReader/FortniteReplayBuilder.cs:303-315]().
2. If the referenced state actor ID doesn't exist in `_actorToChannel` [src/FortniteReplayReader/FortniteReplayBuilder.cs:317-319]().
3. The pawn is stored in `_queuedPlayerPawns` keyed by the actor ID [src/FortniteReplayReader/FortniteReplayBuilder.cs:321-330]().
4. When `UpdatePlayerState` processes a new player state, it triggers `HandleQueuedPlayerPawns` [src/FortniteReplayReader/FortniteReplayBuilder.cs:259]().
5. Queued pawns are retrieved using the actor ID and processed via `UpdatePlayerPawn` [src/FortniteReplayReader/FortniteReplayBuilder.cs:93-105]().

## Map Data Management

The builder tracks various map entities and world state information:

### Safe Zone Processing

```mermaid
flowchart LR
    SZI["SafeZoneIndicator"] --> CHK{"SafeZoneStartShrinkTime > 0<br/>OR SafeZoneFinishShrinkTime > 0?"}
    CHK -->|Yes| ADD["Create SafeZone<br/>Add to MapData.SafeZones"]
    CHK -->|No| IGNORE["Ignore (zone not active)"]
```

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:459-473]()

### Supply Drop and Llama Tracking

The builder maintains collections for world interactables, updating their state (such as looting or landing) as the match progresses:

| Entity Type | Key | Tracked States |
|-------------|-----|----------------|
| Llama | Channel Index | Looted, LandingLocation, HasSpawnedPickups [src/FortniteReplayReader/Models/Llama.cs:13-20]() |
| SupplyDrop | Channel Index | Opened, BalloonPopped, LandingLocation [src/FortniteReplayReader/Models/SupplyDrop.cs:12-17]() |
| RebootVan | SpawnMachineRepDataHandle | Location, Status [src/FortniteReplayReader/FortniteReplayBuilder.cs:542-555]() |

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:475-531]()

## Team Data Generation

The `UpdateTeamData` method aggregates player information into team structures during the final build process:

```mermaid
flowchart TD
    UTD["UpdateTeamData()"]
    UTD --> LOOP["Iterate through _players.Values"]
    LOOP --> CHK1{"playerData.TeamIndex != null?"}
    CHK1 -->|No| CONTINUE["Continue to next player"]
    CHK1 -->|Yes| CHK2{"Team exists in _teams?"}
    
    CHK2 -->|No| CREATE["Create new TeamData:<br/>- TeamIndex<br/>- PlayerIds<br/>- PlayerNames<br/>- Placement<br/>- PartyOwnerId"]
    CHK2 -->|Yes| UPDATE["Update existing team:<br/>- Add PlayerIds<br/>- Add PlayerNames<br/>- Update PartyOwnerId if leader"]
    
    CREATE --> CONTINUE
    UPDATE --> CONTINUE
    CONTINUE --> LOOP
```

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:158-191]()

## Final Build Process

The `Build` method produces the final `FortniteReplay` object by copying accumulated data and performing final aggregations:

```mermaid
flowchart LR
    BUILD["Build(FortniteReplay replay)"]
    BUILD --> UTD["UpdateTeamData()"]
    UTD --> COPY["Copy data to replay:<br/>- GameData<br/>- MapData<br/>- KillFeed<br/>- TeamData.Values<br/>- PlayerData.Values"]
    COPY --> RETURN["Return FortniteReplay"]
```

The build process ensures that team data is properly aggregated from player information and all collected game state is transferred to the final replay object.

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:59-68]()

---

# Page: Compression and Encryption

# Compression and Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/ConsoleReader/Replays/chapter5season5.replay](src/ConsoleReader/Replays/chapter5season5.replay)
- [src/FortniteReplayReader.Test/DecryptBufferTest.cs](src/FortniteReplayReader.Test/DecryptBufferTest.cs)
- [src/FortniteReplayReader.Test/UIntExtensionTest.cs](src/FortniteReplayReader.Test/UIntExtensionTest.cs)
- [src/FortniteReplayReader/Extensions/UIntExtensions.cs](src/FortniteReplayReader/Extensions/UIntExtensions.cs)
- [src/OozSharp.Test/CompressedChunk/mermaid-fortnite2.dump](src/OozSharp.Test/CompressedChunk/mermaid-fortnite2.dump)
- [src/OozSharp.Test/DecompressTest.cs](src/OozSharp.Test/DecompressTest.cs)
- [src/OozSharp.Test/OozSharp.Test.csproj](src/OozSharp.Test/OozSharp.Test.csproj)
- [src/OozSharp/DecoderTypes.cs](src/OozSharp/DecoderTypes.cs)
- [src/OozSharp/Exceptions/DecoderException.cs](src/OozSharp/Exceptions/DecoderException.cs)
- [src/OozSharp/Extensions/Util.cs](src/OozSharp/Extensions/Util.cs)
- [src/OozSharp/Kraken.cs](src/OozSharp/Kraken.cs)
- [src/OozSharp/KrakenDecoder.cs](src/OozSharp/KrakenDecoder.cs)
- [src/OozSharp/KrakenQuantumHeader.cs](src/OozSharp/KrakenQuantumHeader.cs)
- [src/OozSharp/MermaidLzTable.cs](src/OozSharp/MermaidLzTable.cs)
- [src/OozSharp/OozSharp.csproj](src/OozSharp/OozSharp.csproj)
- [src/OozSharp/README.md](src/OozSharp/README.md)
- [src/Unreal.Core/Models/DataBunch.cs](src/Unreal.Core/Models/DataBunch.cs)
- [src/Unreal.Core/Models/ExternalData.cs](src/Unreal.Core/Models/ExternalData.cs)
- [src/Unreal.Encryption.Test/CompressedChunk/compressed-chunk-0.dump](src/Unreal.Encryption.Test/CompressedChunk/compressed-chunk-0.dump)
- [src/Unreal.Encryption.Test/CompressedChunk/compressed-chunk-1.dump](src/Unreal.Encryption.Test/CompressedChunk/compressed-chunk-1.dump)
- [src/Unreal.Encryption.Test/OodleDecompressTest.cs](src/Unreal.Encryption.Test/OodleDecompressTest.cs)
- [src/Unreal.Encryption/Oodle.cs](src/Unreal.Encryption/Oodle.cs)
- [src/Unreal.Encryption/Unreal.Encryption.csproj](src/Unreal.Encryption/Unreal.Encryption.csproj)

</details>



This document covers the compression and encryption functionality in the FortniteReplayDecompressor system, specifically focusing on the `OozSharp` decompression library and the `Unreal.Encryption` components. These modules handle the decompression of Oodle-compressed replay data and provide the infrastructure for decrypting AES-encrypted replay chunks.

For information about the broader data processing pipeline, see [Replay Processing Pipeline](). For details about binary data parsing that occurs after decompression, see [Binary Data Reading]().

## Overview

Fortnite replay files contain compressed and potentially encrypted data chunks that must be processed before the network data can be parsed. The system uses a two-stage approach:

1.  **Decryption**: Handled by `ReplayReader.DecryptBuffer` using AES-ECB (when `ReplayInfo.IsEncrypted` is true).
2.  **Decompression**: Handled by `OozSharp` using the Oodle Kraken/Mermaid algorithm via the `Oodle.DecompressReplayData` wrapper.

Title: Compression and Encryption Data Flow
```mermaid
graph TB
    subgraph "Encrypted Replay Chunks"
        RC["Raw Compressed Data"]
    end
    
    subgraph "FortniteReplayReader"
        DB["DecryptBuffer()"]
    end
    
    subgraph "Unreal.Encryption"
        ODR["Oodle.DecompressReplayData()"]
    end
    
    subgraph "OozSharp"
        K["Kraken.Decompress()"]
        MS["MermaidDecodeQuantum()"]
    end
    
    subgraph "Output"
        UD["Uncompressed Data"]
    end
    
    RC --> DB
    DB --> ODR
    ODR --> K
    K --> MS
    MS --> UD
```

Sources: [src/Unreal.Encryption/Oodle.cs:1-21](), [src/OozSharp/Kraken.cs:27-67](), [src/FortniteReplayReader.Test/DecryptBufferTest.cs:30-46]()

## OozSharp Decompression Library

The `OozSharp` library is a C# implementation of the Oodle Kraken decompression algorithm, specifically optimized for the "Mermaid" decoder type used in Fortnite. It utilizes unsafe blocks and pointer arithmetic to achieve high performance.

### Core Components

| Component | Purpose | File Reference |
| :--- | :--- | :--- |
| `Kraken` | Main entry point for decompression logic. | [src/OozSharp/Kraken.cs:27-27]() |
| `KrakenDecoder` | Manages the decoder state and scratch memory. | [src/OozSharp/KrakenDecoder.cs:1-21]() |
| `KrakenHeader` | Parses the initial 2 bytes of a compressed stream. | [src/OozSharp/Kraken.cs:75-78]() |
| `KrakenQuantumHeader` | Parses block-level metadata (size, checksum, flags). | [src/OozSharp/KrakenQuantumHeader.cs:1-10]() |
| `MermaidLzTable` | Handles Lempel-Ziv dictionary tables for Mermaid. | [src/OozSharp/MermaidLzTable.cs:1-10]() |

### Kraken Decompression Process

The `Kraken.Decompress` method processes data in a loop until the requested `uncompressedSize` is reached.

Title: Kraken Decompression Logic (Code Entity Space)
```mermaid
graph TD
    Start["Kraken.Decompress()"] --> Init["Create KrakenDecoder (Scratch: 0x6C000 bytes)"]
    Init --> Loop["While remainingBytes != 0"]
    Loop --> Step["DecodeStep()"]
    
    subgraph "DecodeStep Details"
        Header["Parse KrakenHeader"]
        TypeCheck{"DecoderType == Mermaid?"}
        Uncompressed{"Is Uncompressed?"}
        QHeader["Parse KrakenQuantumHeader"]
        CRC["Verify Checksum (GetCrc)"]
        Mermaid["MermaidDecodeQuantum()"]
    end
    
    Step --> Header
    Header --> TypeCheck
    TypeCheck -- Yes --> Uncompressed
    Uncompressed -- No --> QHeader
    QHeader --> CRC
    CRC --> Mermaid
    Mermaid --> Loop
    Loop -- Done --> End["Return byte[]"]
```

Sources: [src/OozSharp/Kraken.cs:35-67](), [src/OozSharp/Kraken.cs:69-184](), [src/OozSharp/KrakenDecoder.cs:12-15]()

### Key Implementation Details

*   **Decoder Types**: While Oodle supports multiple types (Kraken, Mermaid, Selkie, etc.), Fortnite specifically uses **Mermaid**. `DecodeStep` explicitly checks for `DecoderTypes.Mermaid` [src/OozSharp/Kraken.cs:82-83]().
*   **Memory Management**: The `KrakenDecoder` allocates a scratch buffer of `0x6C000` (442,368) bytes [src/OozSharp/KrakenDecoder.cs:15-15](). Pointer pinning (`fixed` keyword) is used in the main loop to avoid GC overhead [src/OozSharp/Kraken.cs:44-47]().
*   **Checksums**: If the header specifies checksums, the `GetCrc` function validates the compressed data integrity before processing [src/OozSharp/Kraken.cs:156-164]().

## Unreal.Encryption Wrapper

The `Unreal.Encryption` project provides a simplified static interface to `OozSharp` for use within the Unreal Engine replay context.

### Oodle Utility Class

The `Oodle` class maintains a static instance of the `Kraken` decompressor to avoid repeated allocations.

*   **`DecompressReplayData`**: A wrapper that takes a `ReadOnlySpan<byte>` and the expected `uncompressedSize`, returning the decompressed `ReadOnlyMemory<byte>` [src/Unreal.Encryption/Oodle.cs:19-19]().

Sources: [src/Unreal.Encryption/Oodle.cs:9-20]()

## AES Decryption

Encrypted replay chunks are decrypted using the AES-ECB algorithm. The encryption key is provided in the `ReplayInfo` metadata of the replay file.

### Decryption Implementation

In the `FortniteReplayReader`, the `DecryptBuffer` method handles the transformation of encrypted data before it is passed to the Oodle decompressor.

*   **Key Source**: The 32-byte key is stored in `ReplayInfo.EncryptionKey` [src/FortniteReplayReader.Test/DecryptBufferTest.cs:39-44]().
*   **Data Block**: Chunks are typically decrypted in blocks (e.g., 128 bytes) [src/FortniteReplayReader.Test/DecryptBufferTest.cs:46-46]().

Title: Decryption Integration (Natural Language to Code)
```mermaid
graph LR
    subgraph "Input Space"
        RAW["Raw Replay File"]
        KEY["32-byte AES Key"]
    end
    
    subgraph "Code Space (FortniteReplayReader)"
        INFO["ReplayInfo.IsEncrypted == true"]
        DEC["DecryptBuffer(FArchive, size)"]
    end
    
    subgraph "Processing Space"
        OODLE["Oodle.DecompressReplayData()"]
    end
    
    RAW --> INFO
    KEY --> DEC
    INFO --> DEC
    DEC --> OODLE
```

Sources: [src/FortniteReplayReader.Test/DecryptBufferTest.cs:12-54]()

## Error Handling

The system uses specific exceptions to signal failures in the decompression or decryption pipeline:

*   **`DecoderException`**: Thrown when `DecodeStep` fails, or when there is a checksum mismatch [src/OozSharp/Kraken.cs:55-55](), [src/OozSharp/Kraken.cs:162-162]().
*   **`NotImplementedException`**: Thrown if the replay uses an unsupported Oodle feature or a decoder type other than Mermaid [src/OozSharp/Kraken.cs:111-112](), [src/OozSharp/Kraken.cs:142-142]().

Sources: [src/OozSharp/Exceptions/DecoderException.cs:1-10](), [src/OozSharp/Kraken.cs:111-112]()

## Testing and Validation

The decompression logic is verified against known-good data dumps from Fortnite.

*   **`OodleDecompressTest`**: Validates that the `Unreal.Encryption` wrapper correctly decompresses real replay chunks [src/Unreal.Encryption.Test/OodleDecompressTest.cs:9-20]().
*   **`DecompressTest`**: Directly tests the `Kraken` implementation in `OozSharp` using Mermaid-specific data dumps [src/OozSharp.Test/DecompressTest.cs:8-22]().
*   **`DecryptBufferTest`**: Simulates the decryption of a 128-byte buffer using a mock reader and a real Fortnite encryption key [src/FortniteReplayReader.Test/DecryptBufferTest.cs:10-55]().

Sources: [src/OozSharp.Test/DecompressTest.cs:1-22](), [src/Unreal.Encryption.Test/OodleDecompressTest.cs:1-35](), [src/FortniteReplayReader.Test/DecryptBufferTest.cs:7-55]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader/Models/Enums/PlayerTypes.cs](src/FortniteReplayReader/Models/Enums/PlayerTypes.cs)
- [src/FortniteReplayReader/Models/FortniteReplay.cs](src/FortniteReplayReader/Models/FortniteReplay.cs)
- [src/FortniteReplayReader/Models/GameData.cs](src/FortniteReplayReader/Models/GameData.cs)
- [src/FortniteReplayReader/Models/KillFeedEntry.cs](src/FortniteReplayReader/Models/KillFeedEntry.cs)
- [src/FortniteReplayReader/Models/MapData.cs](src/FortniteReplayReader/Models/MapData.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/FortTeamPrivateInfo.cs](src/FortniteReplayReader/Models/NetFieldExports/FortTeamPrivateInfo.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs](src/FortniteReplayReader/Models/NetFieldExports/GameState.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs](src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs)
- [src/FortniteReplayReader/Models/PlayerData.cs](src/FortniteReplayReader/Models/PlayerData.cs)
- [src/FortniteReplayReader/Models/TeamData.cs](src/FortniteReplayReader/Models/TeamData.cs)

</details>



## Purpose and Scope

This page provides an overview of the data structures used to represent parsed Fortnite replay data. These models serve as the final output of the replay processing pipeline, containing structured information about matches, players, events, and map state.

For detailed information about how these models are populated during processing, see [FortniteReplayBuilder](#3.4). For information about network-level data structures and parsing, see [Network Field Parsing](#3.3).

## Data Model Hierarchy

The `FortniteReplayDecompressor` uses a hierarchical data model structure where `FortniteReplay` serves as the root container for all parsed replay information.

### Core Data Structure

```mermaid
classDiagram
    class FortniteReplay {
        +Eliminations: IList~PlayerElimination~
        +Stats: Stats
        +TeamStats: TeamStats
        +GameData: GameData
        +TeamData: IEnumerable~TeamData~
        +PlayerData: IEnumerable~PlayerData~
        +KillFeed: IList~KillFeedEntry~
        +MapData: MapData
    }
    
    class GameData {
        +GameSessionId: string
        +UtcTimeStartedMatch: DateTime?
        +CurrentPlaylist: string
        +WinningTeam: uint?
        +RecorderId: uint?
        +MaxPlayers: int?
        +ActiveGameplayModifiers: IList~string~
    }
    
    class MapData {
        +BattleBusFlightPaths: IEnumerable~BattleBus~
        +SafeZones: IList~SafeZone~
        +Llamas: IList~Llama~
        +SupplyDrops: IList~SupplyDrop~
        +RebootVans: IList~RebootVan~
        +WorldGridStart: FVector2D
        +GridCountX: int?
    }
    
    class KillFeedEntry {
        +PlayerId: int?
        +PlayerName: string?
        +FinisherOrDowner: int?
        +ReplicatedWorldTimeSeconds: float?
        +Distance: float?
        +DeathLocation: FVector
        +IsDowned: bool
    }
    
    FortniteReplay --> GameData
    FortniteReplay --> MapData
    FortniteReplay --> KillFeedEntry
```

**Sources:** [src/FortniteReplayReader/Models/FortniteReplay.cs:7-48](), [src/FortniteReplayReader/Models/GameData.cs:6-36](), [src/FortniteReplayReader/Models/MapData.cs:6-21](), [src/FortniteReplayReader/Models/KillFeedEntry.cs:6-26]()

## Detailed Data Categories

The data models are organized into several child pages based on their role in the replay ecosystem:

### [Game Data Models](#4.1)
Covers the top-level `FortniteReplay` container and the `GameData` model which stores match metadata like `GameSessionId`, `MatchEndTime`, and `ActiveGameplayModifiers`. It also details `MapData` which tracks the world grid and interactable actors like `Llama`, `SupplyDrop`, and `RebootVan`.
**Sources:** [src/FortniteReplayReader/Models/GameData.cs:6-36](), [src/FortniteReplayReader/Models/MapData.cs:6-21]()

### [Player and Team Data](#4.2)
Focuses on the `PlayerData` and `TeamData` structures. `PlayerData` aggregates information from `FortPlayerState` and `PlayerPawn`, including cosmetics, platform info, and a history of `PlayerMovement` snapshots. `TeamData` groups players by `TeamIndex` and tracks collective stats like `TeamKills` and `Placement`.
**Sources:** [src/FortniteReplayReader/Models/PlayerData.cs:7-134](), [src/FortniteReplayReader/Models/TeamData.cs:5-13]()

### [Event Models](#4.3)
Describes data structures derived from replay "events" (binary chunks outside the network stream). This includes `PlayerElimination` (versioned binary parsing), `Stats`, `TeamStats`, and the `KillFeedEntry` which provides a detailed network-based view of downs and finishes.
**Sources:** [src/FortniteReplayReader/Models/KillFeedEntry.cs:6-26](), [src/FortniteReplayReader/Models/FortniteReplay.cs:12-22]()

### [Network Export Attributes](#4.4)
Explains the attribute-driven system used to map Unreal Engine network properties to C# classes. This includes `NetFieldExportGroupAttribute` for class mapping and `NetFieldExportAttribute` for property mapping, used extensively in classes like `GameState` and `SafeZoneIndicator`.
**Sources:** [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs:24-172](), [src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs:8-67]()

## Model Relationships

The following diagram illustrates how raw network exports (like `GameState` or `FortPlayerState`) are transformed into the clean, consumer-facing models (like `GameData` or `PlayerData`).

```mermaid
graph LR
    subgraph "Network Export Space (Raw Data)"
        GE["GameState.cs"]
        PS["FortPlayerState.cs"]
        SZ["SafeZoneIndicator.cs"]
    end

    subgraph "Logic (Builder)"
        RB["FortniteReplayBuilder.cs"]
    end

    subgraph "Code Entity Space (Output Models)"
        GD["GameData.cs"]
        PD["PlayerData.cs"]
        MD["MapData.cs"]
    end

    GE -- "Populates" --> RB
    PS -- "Populates" --> RB
    SZ -- "Populates" --> RB

    RB -- "Produces" --> GD
    RB -- "Produces" --> PD
    RB -- "Produces" --> MD
```

**Sources:** [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs:25-172](), [src/FortniteReplayReader/Models/PlayerData.cs:9-36](), [src/FortniteReplayReader/Models/GameData.cs:6-36]()

## Summary Table of Key Models

| Category | Primary Model | Purpose |
| :--- | :--- | :--- |
| **Root** | `FortniteReplay` | The main container for all parsed data. |
| **Match** | `GameData` | Global match state: playlist, session ID, winner. |
| **Players** | `PlayerData` | Individual stats, movement history, and cosmetics. |
| **Teams** | `TeamData` | Team-wide statistics and member lists. |
| **Environment** | `MapData` | Safe zones, bus paths, and interactable world objects. |
| **Combat** | `KillFeedEntry` | Real-time combat events (downs, revives, elims). |

**Sources:** [src/FortniteReplayReader/Models/FortniteReplay.cs:7-48](), [src/FortniteReplayReader/Models/PlayerData.cs:7-79](), [src/FortniteReplayReader/Models/TeamData.cs:5-13]()

---

# Page: Game Data Models

# Game Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader.Test/FortniteReplayBuilderTest.cs](src/FortniteReplayReader.Test/FortniteReplayBuilderTest.cs)
- [src/FortniteReplayReader/Models/BattleBus.cs](src/FortniteReplayReader/Models/BattleBus.cs)
- [src/FortniteReplayReader/Models/Enums/PlayerTypes.cs](src/FortniteReplayReader/Models/Enums/PlayerTypes.cs)
- [src/FortniteReplayReader/Models/FortniteReplay.cs](src/FortniteReplayReader/Models/FortniteReplay.cs)
- [src/FortniteReplayReader/Models/GameData.cs](src/FortniteReplayReader/Models/GameData.cs)
- [src/FortniteReplayReader/Models/Llama.cs](src/FortniteReplayReader/Models/Llama.cs)
- [src/FortniteReplayReader/Models/MapData.cs](src/FortniteReplayReader/Models/MapData.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Aircraft.cs](src/FortniteReplayReader/Models/NetFieldExports/Aircraft.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs](src/FortniteReplayReader/Models/NetFieldExports/GameState.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Items/AmmoBox.cs](src/FortniteReplayReader/Models/NetFieldExports/Items/AmmoBox.cs)
- [src/FortniteReplayReader/Models/PlayerData.cs](src/FortniteReplayReader/Models/PlayerData.cs)
- [src/FortniteReplayReader/Models/SafeZone.cs](src/FortniteReplayReader/Models/SafeZone.cs)
- [src/FortniteReplayReader/Models/SupplyDrop.cs](src/FortniteReplayReader/Models/SupplyDrop.cs)
- [src/Unreal.Core/Contracts/ITelemetryEvent.cs](src/Unreal.Core/Contracts/ITelemetryEvent.cs)

</details>



This document covers the core data structures used to represent parsed Fortnite replay data, focusing on the primary game state models: `FortniteReplay`, `GameData`, and `MapData`. These models serve as the final output containers for structured replay information after processing raw replay files.

For information about player-specific and team-specific data structures, see [Player and Team Data](4.2). For event-based data models like eliminations and kill feed entries, see [Event Models](4.3). For details on network field export attributes used to define these models, see [Network Export Attributes](4.4).

## Model Hierarchy Overview

The game data models follow a hierarchical structure where `FortniteReplay` serves as the root container for all parsed replay data:

Title: Fortnite Replay Model Hierarchy
```mermaid
graph TD
    FortniteReplay["FortniteReplay"]
    
    FortniteReplay --> GameData["GameData"]
    FortniteReplay --> MapData["MapData"]
    FortniteReplay --> PlayerData["PlayerData[]"]
    FortniteReplay --> TeamData["TeamData[]"]
    FortniteReplay --> KillFeed["KillFeedEntry[]"]
    FortniteReplay --> Eliminations["PlayerElimination[]"]
    FortniteReplay --> Stats["Stats"]
    FortniteReplay --> TeamStats["TeamStats"]
    
    GameData --> SessionInfo["GameSessionId"]
    GameData --> MatchConfig["ActiveGameplayModifiers"]
    GameData --> TimingInfo["UtcTimeStartedMatch"]
    GameData --> Results["WinningTeam"]
    
    MapData --> SafeZones["SafeZone[]"]
    MapData --> Llamas["Llama[]"]
    MapData --> SupplyDrops["SupplyDrop[]"]
    MapData --> BattleBus["BattleBus[]"]
    MapData --> RebootVans["RebootVan[]"]
    MapData --> WorldGrid["WorldGridStart/End"]
```

Sources: [src/FortniteReplayReader/Models/FortniteReplay.cs:7-48](), [src/FortniteReplayReader/Models/GameData.cs:6-36](), [src/FortniteReplayReader/Models/MapData.cs:6-21]()

## FortniteReplay - Main Container

The `FortniteReplay` class extends `Unreal.Core.Models.Replay` and serves as the primary container for all structured replay data. It aggregates information from multiple sources including network chunks and event chunks [src/FortniteReplayReader/Models/FortniteReplay.cs:7-8]().

| Property | Type | Description |
|----------|------|-------------|
| `GameData` | `GameData` | Match metadata and configuration [src/FortniteReplayReader/Models/FortniteReplay.cs:27]() |
| `MapData` | `MapData` | World state and map-related information [src/FortniteReplayReader/Models/FortniteReplay.cs:47]() |
| `PlayerData` | `IEnumerable<PlayerData>` | Collection of player information [src/FortniteReplayReader/Models/FortniteReplay.cs:37]() |
| `TeamData` | `IEnumerable<TeamData>` | Collection of team information [src/FortniteReplayReader/Models/FortniteReplay.cs:32]() |
| `KillFeed` | `IList<KillFeedEntry>` | Network-based elimination events [src/FortniteReplayReader/Models/FortniteReplay.cs:42]() |
| `Eliminations` | `IList<PlayerElimination>` | Event chunk-based eliminations [src/FortniteReplayReader/Models/FortniteReplay.cs:12]() |
| `Stats` | `Stats` | Personal statistics from event chunks [src/FortniteReplayReader/Models/FortniteReplay.cs:17]() |
| `TeamStats` | `TeamStats` | Team statistics from event chunks [src/FortniteReplayReader/Models/FortniteReplay.cs:22]() |

Sources: [src/FortniteReplayReader/Models/FortniteReplay.cs:1-49]()

## GameData - Match Metadata

The `GameData` class contains comprehensive metadata about the match session, configuration, and results [src/FortniteReplayReader/Models/GameData.cs:6-7]():

### Session and Configuration
- `GameSessionId`: Unique identifier for the game session [src/FortniteReplayReader/Models/GameData.cs:8]().
- `MapInfo`: Map information string [src/FortniteReplayReader/Models/GameData.cs:11]().
- `CurrentPlaylist`: Active playlist identifier [src/FortniteReplayReader/Models/GameData.cs:12]().
- `ActiveGameplayModifiers`: List of active gameplay modifiers [src/FortniteReplayReader/Models/GameData.cs:14]().

### Player and Team Setup
- `MaxPlayers`: Maximum number of players [src/FortniteReplayReader/Models/GameData.cs:21]().
- `TotalTeams`: Total number of teams [src/FortniteReplayReader/Models/GameData.cs:22]().
- `TotalBots`: Number of bot players [src/FortniteReplayReader/Models/GameData.cs:23]().
- `TeamSize`: Players per team [src/FortniteReplayReader/Models/GameData.cs:24]().
- `TotalPlayerStructures`: Count of structures built by players [src/FortniteReplayReader/Models/GameData.cs:25]().

### Match Results
- `WinningTeam`: ID of the winning team [src/FortniteReplayReader/Models/GameData.cs:34]().
- `WinningPlayerIds`: Collection of winning player IDs [src/FortniteReplayReader/Models/GameData.cs:35]().

Sources: [src/FortniteReplayReader/Models/GameData.cs:6-36]()

## MapData - World State and Grid

The `MapData` class contains information about the game world state, including dynamic elements and the `FortPoiManager` grid system [src/FortniteReplayReader/Models/MapData.cs:6-7]().

### Dynamic World Elements
- `SafeZones`: Storm circle information and timing [src/FortniteReplayReader/Models/MapData.cs:9]().
- `Llamas`: Supply llama locations and states [src/FortniteReplayReader/Models/MapData.cs:10]().
- `SupplyDrops`: Supply drop locations and timing [src/FortniteReplayReader/Models/MapData.cs:11]().
- `BattleBusFlightPaths`: Battle bus route information [src/FortniteReplayReader/Models/MapData.cs:8]().
- `RebootVans`: Reboot van locations and states [src/FortniteReplayReader/Models/MapData.cs:12]().

### World Grid System
The world grid system, populated from `FortPoiManager`, provides spatial reference information [src/FortniteReplayReader.Test/FortniteReplayBuilderTest.cs:159-179]():

- `WorldGridStart`: Starting coordinate of the world grid [src/FortniteReplayReader/Models/MapData.cs:15]().
- `WorldGridEnd`: Ending coordinate of the world grid [src/FortniteReplayReader/Models/MapData.cs:16]().
- `WorldGridSpacing`: Spacing between grid cells [src/FortniteReplayReader/Models/MapData.cs:17]().
- `GridCountX`/`GridCountY`: Number of grid cells in each dimension [src/FortniteReplayReader/Models/MapData.cs:18-19]().
- `WorldGridTotalSize`: Total size of the world grid [src/FortniteReplayReader/Models/MapData.cs:20]().

Sources: [src/FortniteReplayReader/Models/MapData.cs:6-21](), [src/FortniteReplayReader.Test/FortniteReplayBuilderTest.cs:159-179]()

## Core Game State Structure

The `GameState` NetFieldExport class is the primary source for global match data during network parsing [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs:24-26]().

Title: GameState to GameData Mapping
```mermaid
graph LR
    subgraph "GameState (NetFieldExport)"
        GS_Session["GameSessionId"]
        GS_Winning["WinningTeam"]
        GS_Playlist["CurrentPlaylistInfo"]
        GS_Poi["PoiManager"]
    end

    subgraph "GameData (Output Model)"
        GD_Session["GameSessionId"]
        GD_Winning["WinningTeam"]
        GD_Playlist["CurrentPlaylist"]
    end

    GS_Session -- "FortniteReplayBuilder.UpdateGameState" --> GD_Session
    GS_Winning -- "FortniteReplayBuilder.UpdateGameState" --> GD_Winning
    GS_Playlist -- "FortniteReplayBuilder.UpdatePlaylistInfo" --> GD_Playlist
```

Sources: [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs:117-155](), [src/FortniteReplayReader.Test/FortniteReplayBuilderTest.cs:21-43]()

## World Interactables

Interactables like Llamas and Supply Drops are tracked via their network channels and aggregated into `MapData`.

### SupplyDropLlama
The `Llama` model is initialized from `SupplyDropLlama` exports [src/FortniteReplayReader/Models/Llama.cs:13-20](). It tracks:
- `Looted`: Whether the llama has been opened [src/FortniteReplayReader/Models/Llama.cs:25]().
- `LandingLocation`: The `FinalDestination` vector from the export [src/FortniteReplayReader/Models/Llama.cs:28]().
- `HasSpawnedPickups`: Status of loot generation [src/FortniteReplayReader/Models/Llama.cs:24]().

### SupplyDrop
The `SupplyDrop` model tracks standard crates [src/FortniteReplayReader/Models/SupplyDrop.cs:5-6]():
- `FallSpeed` and `FallHeight`: Physics data from the export [src/FortniteReplayReader/Models/SupplyDrop.cs:27-29]().
- `Looted`: Opening status [src/FortniteReplayReader/Models/SupplyDrop.cs:21]().
- `LandingLocation`: FVector coordinate where the drop landed [src/FortniteReplayReader/Models/SupplyDrop.cs:28]().

Sources: [src/FortniteReplayReader/Models/Llama.cs:6-29](), [src/FortniteReplayReader/Models/SupplyDrop.cs:5-30](), [src/FortniteReplayReader.Test/FortniteReplayBuilderTest.cs:102-157]()

---

# Page: Player and Team Data

# Player and Team Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader/Models/FAthenaPawnReplayData.cs](src/FortniteReplayReader/Models/FAthenaPawnReplayData.cs)
- [src/FortniteReplayReader/Models/Inventory.cs](src/FortniteReplayReader/Models/Inventory.cs)
- [src/FortniteReplayReader/Models/InventoryItem.cs](src/FortniteReplayReader/Models/InventoryItem.cs)
- [src/FortniteReplayReader/Models/KillFeedEntry.cs](src/FortniteReplayReader/Models/KillFeedEntry.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/FortPlayerState.cs](src/FortniteReplayReader/Models/NetFieldExports/FortPlayerState.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/FortTeamPrivateInfo.cs](src/FortniteReplayReader/Models/NetFieldExports/FortTeamPrivateInfo.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs](src/FortniteReplayReader/Models/NetFieldExports/GameState.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/PlayerPawn.cs](src/FortniteReplayReader/Models/NetFieldExports/PlayerPawn.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs](src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Weapons/BaseWeapon.cs](src/FortniteReplayReader/Models/NetFieldExports/Weapons/BaseWeapon.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Weapons/Crossbow.cs](src/FortniteReplayReader/Models/NetFieldExports/Weapons/Crossbow.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Weapons/PDW.cs](src/FortniteReplayReader/Models/NetFieldExports/Weapons/PDW.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Weapons/Pistol.cs](src/FortniteReplayReader/Models/NetFieldExports/Weapons/Pistol.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Weapons/Rifles.cs](src/FortniteReplayReader/Models/NetFieldExports/Weapons/Rifles.cs)
- [src/FortniteReplayReader/Models/PlayerData.cs](src/FortniteReplayReader/Models/PlayerData.cs)
- [src/FortniteReplayReader/Models/TeamData.cs](src/FortniteReplayReader/Models/TeamData.cs)
- [src/FortniteReplayReader/Models/WeaponData.cs](src/FortniteReplayReader/Models/WeaponData.cs)

</details>



This document covers the data structures used to represent player and team information in the final parsed replay output. These models aggregate player statistics, cosmetic information, team composition, and movement snapshots from raw network data streams.

## Overview

The player and team data system provides structured access to participant information through three primary models:

- `PlayerData` - Individual player statistics, cosmetics, metadata, and movement history.
- `TeamData` - Team composition, placement, and aggregate statistics.
- `KillFeedEntry` - Individual elimination, DBNO (Down But Not Out), and revival events.

These models are populated by the `FortniteReplayBuilder` during replay processing, which aggregates data from multiple network field export sources including `FortPlayerState`, `PlayerPawn`, and `FortTeamPrivateInfo`.

**Data Model Hierarchy**

```mermaid
graph TB
    FR["FortniteReplay"] --> PD["PlayerData[]"]
    FR --> TD["TeamData[]"] 
    FR --> KF["KillFeed[]"]
    
    PD --> PDId["Id: int?"]
    PD --> PDPlayerId["PlayerId: string?"]
    PD --> PDBot["IsBot: bool"]
    PD --> PDLocs["Locations: IList<PlayerMovement>"]
    PD --> PDCosmetics["Cosmetics"]
    
    TD --> TDIndex["TeamIndex: int?"]
    TD --> TDPlayerIds["PlayerIds: IList<int?>"]
    TD --> TDTeamKills["TeamKills: uint?"]
    
    KF --> KFPlayerId["PlayerId: int?"]
    KF --> KFFinisher["FinisherOrDowner: int?"]
    KF --> KFIsDowned["IsDowned: bool"]
```

Sources: [src/FortniteReplayReader/Models/PlayerData.cs:7-79](), [src/FortniteReplayReader/Models/TeamData.cs:5-13](), [src/FortniteReplayReader/Models/KillFeedEntry.cs:6-26]()

## PlayerData Model

The `PlayerData` class represents individual player information. It is initialized using a `FortPlayerState` instance and subsequently updated with pawn-specific data like movement and current weapons.

### Core PlayerData Properties

| Property | Type | Description |
|----------|------|-------------|
| `Id` | `int?` | Unique player identifier from `FortPlayerState.PlayerId`. |
| `EpicId` | `string?` | The Unique ID (Account ID) of the player. |
| `IsBot` | `bool` | True if the player is an AI (`bIsABot`). |
| `PlayerName` | `string?` | Resolved name, accounting for Streamer/Anonymous modes. |
| `TeamIndex` | `int?` | The team the player belongs to. |
| `Locations` | `IList<PlayerMovement>` | Chronological list of movement snapshots. |
| `Cosmetics` | `Cosmetics` | Character body type, gender, and hero type. |

### PlayerMovement Snapshots
The `PlayerMovement` class tracks the physical state of a player over time, including spatial coordinates and gameplay flags like sprinting or being DBNO.

```mermaid
classDiagram
    class PlayerMovement {
        +FRepMovement ReplicatedMovement
        +float ReplicatedWorldTimeSeconds
        +bool bIsCrouched
        +bool bIsSprinting
        +bool bIsDBNO
        +bool bIsSkydiving
        +bool bIsInAnyStorm
    }
```

Sources: [src/FortniteReplayReader/Models/PlayerData.cs:7-36](), [src/FortniteReplayReader/Models/PlayerData.cs:103-134]()

## TeamData Model

The `TeamData` class aggregates players into teams. Teams are formed based on the `TeamIndex` property from `FortPlayerState`.

**Team Formation Logic**
The system groups players by `TeamIndex`. It tracks the `PartyOwnerId` to identify squad leaders and aggregates `TeamKills` and `Placement` for the entire group.

| Property | Type | Description |
|----------|------|-------------|
| `TeamIndex` | `int?` | Unique index for the team. |
| `PlayerIds` | `IList<int?>` | List of player IDs belonging to this team. |
| `Placement` | `int?` | Final ranking of the team in the match. |
| `TeamKills` | `uint?` | Sum of kills by all team members. |

Sources: [src/FortniteReplayReader/Models/TeamData.cs:5-13](), [src/FortniteReplayReader/Models/NetFieldExports/FortPlayerState.cs:116-117]()

## Network Field Export Sources

The models above are populated by specific Unreal Engine classes replicated over the network.

### FortPlayerState
The primary source for metadata. It contains the `UniqueId`, `TeamIndex`, and `KillScore`.
- **File**: `[src/FortniteReplayReader/Models/NetFieldExports/FortPlayerState.cs:18-185]()`
- **Key Fields**: `PlayerId` [38](), `TeamIndex` [116](), `KillScore` [176]().

### PlayerPawn
The physical representation of the player in the world. It provides `ReplicatedMovement` and `CurrentWeapon`.
- **File**: `[src/FortniteReplayReader/Models/NetFieldExports/PlayerPawn.cs:26-175]()`
- **Key Fields**: `ReplicatedMovement` [46](), `CurrentWeapon` [145](), `bIsDBNO` [157]().

### Weapons and Inventory
The `PlayerPawn` tracks the `CurrentWeapon` [145](), which is a reference to a weapon actor (e.g., `BaseWeapon`). The library includes definitions for various weapon types like `Pistol`, `Rifles`, and `PDW` to resolve weapon metadata.

Sources: [src/FortniteReplayReader/Models/NetFieldExports/Weapons/BaseWeapon.cs:8-60](), [src/FortniteReplayReader/Models/NetFieldExports/Weapons/Rifles.cs:7-66]()

## Data Flow and Mapping

The following diagram illustrates how raw network exports are mapped into the final `PlayerData` output model.

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "Network Space (NetFieldExports)"
        FPS["FortPlayerState"]
        PP["PlayerPawn"]
        BW["BaseWeapon"]
    end

    subgraph "Builder Logic (FortniteReplayBuilder)"
        Map["Channel Mapping"]
    end

    subgraph "Model Space (Output Models)"
        PD["PlayerData"]
        PM["PlayerMovement"]
        Cos["Cosmetics"]
    end

    FPS -- "UniqueId / TeamIndex" --> PD
    FPS -- "HeroType / Gender" --> Cos
    PP -- "ReplicatedMovement" --> PM
    PM -- "Add to Locations" --> PD
    BW -- "WeaponData" --> PD
    
    PP -- "PlayerState (ActorGuid)" --> Map
    FPS -- "ChannelIndex" --> Map
```

Sources: [src/FortniteReplayReader/Models/PlayerData.cs:9-36](), [src/FortniteReplayReader/Models/NetFieldExports/PlayerPawn.cs:79-80](), [src/FortniteReplayReader/Models/NetFieldExports/FortPlayerState.cs:38-60]()

## KillFeedEntry and DBNO Tracking

The `KillFeedEntry` tracks the lifecycle of an elimination. It distinguishes between a player being "downed" (DBNO) and being fully eliminated.

- **DBNO Tracking**: Detected via `PlayerPawn.bIsDBNO` [157]() and reflected in `KillFeedEntry.IsDowned` [24]().
- **Elimination**: Triggered by `PlayerPawn.bIsDying` [142]() or specific RPCs.
- **Attribution**: The `FinisherOrDowner` [12]() field identifies the attacker responsible for the event.

Sources: [src/FortniteReplayReader/Models/KillFeedEntry.cs:6-26](), [src/FortniteReplayReader/Models/NetFieldExports/PlayerPawn.cs:142-161]()

---

# Page: Event Models

# Event Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader.Test/AthenaMatchStatsTest.cs](src/FortniteReplayReader.Test/AthenaMatchStatsTest.cs)
- [src/FortniteReplayReader.Test/AthenaTeamStatsTest.cs](src/FortniteReplayReader.Test/AthenaTeamStatsTest.cs)
- [src/FortniteReplayReader.Test/BranchTest.cs](src/FortniteReplayReader.Test/BranchTest.cs)
- [src/FortniteReplayReader.Test/EventTest.cs](src/FortniteReplayReader.Test/EventTest.cs)
- [src/FortniteReplayReader.Test/Mocks/MockReplayReader.cs](src/FortniteReplayReader.Test/Mocks/MockReplayReader.cs)
- [src/FortniteReplayReader.Test/PlayerNameDataTest.cs](src/FortniteReplayReader.Test/PlayerNameDataTest.cs)
- [src/FortniteReplayReader/Models/Events/BaseEvent.cs](src/FortniteReplayReader/Models/Events/BaseEvent.cs)
- [src/FortniteReplayReader/Models/Events/EncryptionKey.cs](src/FortniteReplayReader/Models/Events/EncryptionKey.cs)
- [src/FortniteReplayReader/Models/Events/PlayerElimination.cs](src/FortniteReplayReader/Models/Events/PlayerElimination.cs)
- [src/FortniteReplayReader/Models/Events/PlayerEliminationInfo.cs](src/FortniteReplayReader/Models/Events/PlayerEliminationInfo.cs)
- [src/FortniteReplayReader/Models/Events/Stats.cs](src/FortniteReplayReader/Models/Events/Stats.cs)
- [src/FortniteReplayReader/Models/Events/TeamStats.cs](src/FortniteReplayReader/Models/Events/TeamStats.cs)
- [src/FortniteReplayReader/Models/KillFeedEntry.cs](src/FortniteReplayReader/Models/KillFeedEntry.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/ActiveGameplayModifier.cs](src/FortniteReplayReader/Models/NetFieldExports/ActiveGameplayModifier.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/FortBroadcastRemoteClientInfo.cs](src/FortniteReplayReader/Models/NetFieldExports/FortBroadcastRemoteClientInfo.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/FortTeamPrivateInfo.cs](src/FortniteReplayReader/Models/NetFieldExports/FortTeamPrivateInfo.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/PlayerNameData.cs](src/FortniteReplayReader/Models/NetFieldExports/PlayerNameData.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs](src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/SpawnMachineRepData.cs](src/FortniteReplayReader/Models/NetFieldExports/SpawnMachineRepData.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Weapons/FragGrenade.cs](src/FortniteReplayReader/Models/NetFieldExports/Weapons/FragGrenade.cs)
- [src/FortniteReplayReader/Models/TeamData.cs](src/FortniteReplayReader/Models/TeamData.cs)
- [src/Unreal.Core.Test/Mocks/MockReplayReader.cs](src/Unreal.Core.Test/Mocks/MockReplayReader.cs)
- [src/Unreal.Core.Test/ReadEventTest.cs](src/Unreal.Core.Test/ReadEventTest.cs)
- [src/Unreal.Core.Test/ReadReplayChunksTest.cs](src/Unreal.Core.Test/ReadReplayChunksTest.cs)
- [src/Unreal.Core/Models/FGameplayAbilityRepAnimMontage.cs](src/Unreal.Core/Models/FGameplayAbilityRepAnimMontage.cs)

</details>



This page documents the event-based data structures used to represent temporal occurrences during Fortnite gameplay, such as player eliminations, match statistics, and team performance. These models capture discrete events that happen at specific moments or summarize performance metrics within the replay timeline.

For information about static game state data, see [Game Data Models](4.1). For player-specific persistent data, see [Player and Team Data](4.2).

## Event Categories

The `FortniteReplayReader` tracks several categories of events, ranging from binary-encoded replay events to aggregated match statistics.

### Player Elimination Events

Player elimination events represent when players are knocked down, eliminated, or revived. These are sourced from both the replay's internal "Events" chunks and network replication data.

**KillFeedEntry Model**
The `KillFeedEntry` class is a high-level model used to track player status changes in the match. It captures details about the victim, the "finisher" (eliminator), and the circumstances of the death.

```mermaid
classDiagram
    class KillFeedEntry {
        +int? PlayerId
        +string? PlayerName
        +bool PlayerIsBot
        +int? FinisherOrDowner
        +string? FinisherOrDownerName
        +bool FinisherOrDownerIsBot
        +float? ReplicatedWorldTimeSeconds
        +double? ReplicatedWorldTimeSecondsDouble
        +float? Distance
        +int? DeathCause
        +FVector DeathLocation
        +int? DeathCircumstance
        +IEnumerable~string~ DeathTags
        +bool IsDowned
        +bool IsRevived
    }
```

**PlayerElimination Event Model**
The `PlayerElimination` class represents a specific binary event found in the replay file. It inherits from `BaseEvent` and contains detailed `PlayerEliminationInfo` for both parties.

```mermaid
classDiagram
    class PlayerElimination {
        +PlayerEliminationInfo EliminatedInfo
        +PlayerEliminationInfo EliminatorInfo
        +string? Eliminated
        +string? Eliminator
        +byte GunType
        +string Time
        +bool Knocked
        +bool IsSelfElimination
        +bool IsValidLocation
        +double? Distance
        +Equals(PlayerElimination other) bool
    }
    
    class PlayerEliminationInfo {
        +string Id
        +PlayerTypes PlayerType
        +FQuat Rotation
        +FVector Location
        +FVector Scale
        +bool IsBot
    }
    
    class BaseEvent {
        +string Id
        +string Group
        +string Metadata
        +uint Time1
        +uint Time2
    }
    
    PlayerElimination --|> BaseEvent
    PlayerElimination *-- PlayerEliminationInfo : "2"
```

Sources: [src/FortniteReplayReader/Models/KillFeedEntry.cs:6-26](), [src/FortniteReplayReader/Models/Events/PlayerElimination.cs:5-33](), [src/FortniteReplayReader/Models/Events/PlayerEliminationInfo.cs:6-14](), [src/FortniteReplayReader/Models/Events/BaseEvent.cs:5-12]()

### Statistics and Match Results

The reader parses specific event types that summarize player and team performance. These are typically found in the `AthenaMatchStats` and `AthenaTeamStats` event groups.

**Stats (MatchStats) Model**
The `Stats` class (often referred to as `MatchStats`) contains granular performance data for a single player, including combat, building, and movement metrics.

| Property | Description |
|---|---|
| `Eliminations` | Number of players eliminated. |
| `Accuracy` | Shooting accuracy percentage. |
| `Assists` | Number of elimination assists. |
| `DamageToPlayers` | Total damage dealt to enemy players. |
| `DamageToStructures` | Total damage dealt to player-built structures. |
| `MaterialsGathered` | Total building resources collected. |
| `TotalTraveled` | Distance covered (serialized in centimeters). |

**TeamData Model**
Aggregates information about a specific squad or team within the match.

```mermaid
classDiagram
    class TeamData {
        +int? TeamIndex
        +IList~int?~ PlayerIds
        +IList~string?~ PlayerNames
        +int? PartyOwnerId
        +int? Placement
        +uint? TeamKills
    }
```

Sources: [src/FortniteReplayReader/Models/Events/Stats.cs:5-24](), [src/FortniteReplayReader/Models/TeamData.cs:5-13](), [src/FortniteReplayReader.Test/AthenaMatchStatsTest.cs:9-25]()

## Event Parsing Logic

Events are parsed from binary buffers using the `ReplayReader`. The parsing logic often depends on the Fortnite version (Major/Minor) extracted from the `Branch` string.

**Version-Specific Parsing**
The `ReplayReader` uses the `Branch` property (e.g., `++Fortnite+Release-11.11`) to determine the `Major` and `Minor` version, which gates different binary formats for events like eliminations.

```mermaid
flowchart TD
    A["FArchive (Event Buffer)"] --> B["ReplayReader.ParseElimination"]
    B --> C{Major Version?}
    C -->|">= 3"| D["Read Player IDs as Strings"]
    C -->|"< 3"| E["Read Player IDs as Int32"]
    D --> F["Populate PlayerEliminationInfo"]
    E --> F
    F --> G["Calculate Distance/Self-Elimination"]
```

Sources: [src/FortniteReplayReader.Test/BranchTest.cs:8-32](), [src/FortniteReplayReader/Models/Events/PlayerElimination.cs:15-17](), [src/FortniteReplayReader.Test/AthenaMatchStatsTest.cs:38-39]()

## Network-Based Event Data

Some "events" are not stored in the replay's Event Chunks but are instead replicated via Actor properties. These are captured by the `NetFieldParser` and aggregated into the `FortniteReplay` model.

**Example: SafeZoneIndicator**
The storm's movement is tracked through the `SafeZoneIndicator` actor, which replicates timing and radius data.

```mermaid
classDiagram
    class SafeZoneIndicator {
        +float LastRadius
        +float NextRadius
        +FVector LastCenter
        +FVector NextCenter
        +float SafeZoneStartShrinkTime
        +float SafeZoneFinishShrinkTime
    }
```

**Example: SpawnMachine (Reboot Van)**
Reboot van states are tracked via `SpawnMachineRepData`, which includes location and cooldown timers.

Sources: [src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs:8-67](), [src/FortniteReplayReader/Models/NetFieldExports/SpawnMachineRepData.cs:8-25]()

## Telemetry and Precision

Newer replay versions support higher precision for world time. Models like `KillFeedEntry` provide both `float` and `double` representations of `ReplicatedWorldTimeSeconds` to maintain compatibility across engine versions.

| Property | Type | Usage |
|---|---|---|
| `ReplicatedWorldTimeSeconds` | `float?` | Standard UE4 world time. |
| `ReplicatedWorldTimeSecondsDouble` | `double?` | High-precision time for newer versions. |

Sources: [src/FortniteReplayReader/Models/KillFeedEntry.cs:16-17](), [src/Unreal.Core/Models/FGameplayAbilityRepAnimMontage.cs:96-113]()

---

# Page: Network Export Attributes

# Network Export Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fortnite.ksy](docs/fortnite.ksy)
- [docs/introduction.md](docs/introduction.md)
- [docs/overview.md](docs/overview.md)
- [docs/performance.md](docs/performance.md)
- [docs/receiving-properties.md](docs/receiving-properties.md)
- [docs/rpc.md](docs/rpc.md)
- [mkdocs.yml](mkdocs.yml)
- [src/ConsoleReader/Replays/collectPickup.replay](src/ConsoleReader/Replays/collectPickup.replay)
- [src/FortniteReplayReader/Models/NetFieldExports/FortPoiManager.cs](src/FortniteReplayReader/Models/NetFieldExports/FortPoiManager.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Vehicles/Boat.cs](src/FortniteReplayReader/Models/NetFieldExports/Vehicles/Boat.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/Weapons/BaseProjectile.cs](src/FortniteReplayReader/Models/NetFieldExports/Weapons/BaseProjectile.cs)
- [src/Unreal.Core.Test/ReceiveRPCTest.cs](src/Unreal.Core.Test/ReceiveRPCTest.cs)
- [src/Unreal.Core/Attributes/NetFieldExportAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportAttribute.cs)
- [src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs)
- [src/Unreal.Core/Attributes/NetFieldExportRPCAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportRPCAttribute.cs)
- [src/Unreal.Core/Attributes/NetFieldExportSubGroupAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportSubGroupAttribute.cs)
- [src/Unreal.Core/Attributes/PlayerControlerAttribute.cs](src/Unreal.Core/Attributes/PlayerControlerAttribute.cs)
- [src/Unreal.Core/Attributes/RepMovementAttribute.cs](src/Unreal.Core/Attributes/RepMovementAttribute.cs)
- [src/Unreal.Core/Models/ActorGuid.cs](src/Unreal.Core/Models/ActorGuid.cs)

</details>



This page describes the attribute-based system used to map C# classes and properties to Unreal Engine's network replication system. These attributes enable the `NetFieldParser` to deserialize network-replicated data from replay files into strongly-typed C# objects.

## Attribute System Overview

The network export attribute system provides a declarative way to map C# entities to Unreal Engine object paths and property handles. This metadata is used by the `ReplayReader` and `NetFieldParser` to determine how to read bits from the stream and which properties to populate.

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Unreal Engine Concept"
        UE_Path["Object Path/Class"]
        UE_Prop["Replicated Property"]
        UE_RPC["Remote Function (RPC)"]
        UE_Move["Actor Movement"]
    end

    subgraph "Code Entity (Attributes)"
        NFEG["NetFieldExportGroupAttribute"]
        NFE["NetFieldExportAttribute"]
        NFER["NetFieldExportRPCAttribute"]
        RMA["RepMovementAttribute"]
    end

    UE_Path --> NFEG
    UE_Prop --> NFE
    UE_RPC --> NFER
    UE_Move --> RMA

    NFEG -.-> |"Targets"| CSharpClass["C# Class : INetFieldExportGroup"]
    NFE -.-> |"Targets"| CSharpProp["C# Property"]
```

Sources: [src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs:9-12](), [src/Unreal.Core/Attributes/NetFieldExportAttribute.cs:16-19](), [src/Unreal.Core/Attributes/NetFieldExportRPCAttribute.cs:8-11](), [src/Unreal.Core/Attributes/RepMovementAttribute.cs:9-12]()

## Core Attributes

### NetFieldExportGroupAttribute
Applied at the class or struct level, this attribute maps a C# type to a specific Unreal Engine internal path. It is the primary entry point for property replication groups.

*   **Path**: The internal UE path (e.g., `/Game/Athena/PlayerPawn_Athena.PlayerPawn_Athena_C`).
*   **MinimalParseMode**: Controls whether the group is parsed based on the reader's `ParseMode`.

```csharp
[NetFieldExportGroup("/Game/Athena/DrivableVehicles/Meatball/Meatball_Large/MeatballVehicle_L.MeatballVehicle_L_C", minimalParseMode: ParseMode.Debug)]
public class Boat : INetFieldExportGroup
```
Sources: [src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs:10-20](), [src/FortniteReplayReader/Models/NetFieldExports/Vehicles/Boat.cs:9-10]()

### NetFieldExportAttribute & NetFieldExportHandleAttribute
These attributes map individual properties within a group. `NetFieldExportAttribute` uses string names, while `NetFieldExportHandleAttribute` uses numeric handles for cases where names are omitted from the replay.

| Attribute | Key Parameter | Type Parameter |
| :--- | :--- | :--- |
| `NetFieldExportAttribute` | `Name` (string) | `RepLayoutCmdType` |
| `NetFieldExportHandleAttribute` | `Handle` (uint) | `RepLayoutCmdType` |

Sources: [src/Unreal.Core/Attributes/NetFieldExportAttribute.cs:17-56](), [docs/receiving-properties.md:14-26]()

### NetFieldExportRPCAttribute
Used for Remote Procedure Calls (functions). It distinguishes between standard property replication and function calls that sync state.

*   **IsFunction**: If true, the property is treated as a function call.
*   **CustomStruct**: If true, indicates the struct should be parsed directly rather than via standard property receiving logic.

Sources: [src/Unreal.Core/Attributes/NetFieldExportRPCAttribute.cs:9-37](), [docs/rpc.md:15-23]()

## Specialized Attributes

### PlayerControllerAttribute
A specialized class-level attribute for `PlayerController` types. These require an additional byte to be parsed during the `ProcessBunch` phase in the `ReplayReader`.

Sources: [src/Unreal.Core/Attributes/PlayerControlerAttribute.cs:9-18]()

### RepMovementAttribute
Used in conjunction with `NetFieldExportAttribute` when the type is `RepLayoutCmdType.RepMovement`. It defines the quantization levels (precision) for location, rotation, and velocity.

```csharp
[NetFieldExport("ReplicatedMovement", RepLayoutCmdType.RepMovement)]
[RepMovement(
    locationQuantizationLevel: VectorQuantization.RoundWholeNumber,
    rotationQuantizationLevel: RotatorQuantization.ShortComponents,
    velocityQuantizationLevel: VectorQuantization.RoundTwoDecimals)]
public FRepMovement ReplicatedMovement { get; set; }
```
Sources: [src/FortniteReplayReader/Models/NetFieldExports/Vehicles/Boat.cs:21-26](), [src/Unreal.Core/Attributes/RepMovementAttribute.cs:10-36]()

## Data Flow and Implementation

When the `ReplayReader` encounters a `DataBunch`, it uses the `NetFieldParser` to resolve the attributes and populate the model.

**Attribute-Driven Deserialization Flow**

```mermaid
sequenceDiagram
    participant Reader as "ReplayReader"
    participant Parser as "NetFieldParser"
    participant Model as "INetFieldExportGroup Instance"
    participant Attr as "NetFieldExportAttribute"

    Reader->>Parser: "CreateGroupInstance(groupPath)"
    Parser->>Model: "Instantiate Class with NetFieldExportGroup"
    Reader->>Parser: "ReadProperties(BitArchive, group)"
    loop For each property in bunch
        Parser->>Attr: "Lookup mapping by Name/Handle"
        Attr-->>Parser: "Return RepLayoutCmdType"
        Parser->>Parser: "Execute Read logic for Type"
        Parser->>Model: "Set Property Value via Reflection"
    end
    Parser->>Reader: "OnExportRead(channel, group)"
```

Sources: [docs/receiving-properties.md:29-30](), [src/Unreal.Core/Attributes/NetFieldExportAttribute.cs:12-15](), [src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs:6-8]()

## Practical Examples

### Custom Vehicle Definition
Defining a vehicle (like a Boat) requires mapping basic UE properties to C# types using `RepLayoutCmdType`.

```csharp
[NetFieldExportGroup("/Game/Athena/DrivableVehicles/Meatball/Meatball_Large/MeatballVehicle_L.MeatballVehicle_L_C", minimalParseMode: ParseMode.Debug)]
public class Boat : INetFieldExportGroup
{
    [NetFieldExport("Instigator", RepLayoutCmdType.PropertyObject)]
    public uint Instigator { get; set; }

    [NetFieldExport("Location", RepLayoutCmdType.PropertyVector)]
    public FVector Location { get; set; }

    [NetFieldExport("SurfaceTypeVehicleOn", RepLayoutCmdType.Enum)]
    public int SurfaceTypeVehicleOn { get; set; }
}
```
Sources: [src/FortniteReplayReader/Models/NetFieldExports/Vehicles/Boat.cs:9-42]()

### Handling RPCs and ClassNetCache
RPCs are defined by marking a class with `NetFieldExportClassNetCache` and properties with `NetFieldExportRPC`.

```csharp
[NetFieldExportClassNetCache("B_Prj_Meatball_Missile_C_ClassNetCache", minimalParseMode: ParseMode.Debug)]
public class BoatMissleClassNetCache : BaseExplosion
{
    // Properties marked with [NetFieldExportRPC]
}
```
Sources: [src/FortniteReplayReader/Models/NetFieldExports/Vehicles/Boat.cs:44-47](), [docs/rpc.md:8-23]()

---

# Page: Development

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

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BenchmarkReader/BenchmarkBitReader.cs](src/BenchmarkReader/BenchmarkBitReader.cs)
- [src/FortniteReplayReader.Test/EventTest.cs](src/FortniteReplayReader.Test/EventTest.cs)
- [src/FortniteReplayReader.Test/FortniteReplayReader.Test.csproj](src/FortniteReplayReader.Test/FortniteReplayReader.Test.csproj)
- [src/FortniteReplayReader.Test/Mocks/MockReplayReader.cs](src/FortniteReplayReader.Test/Mocks/MockReplayReader.cs)
- [src/FortniteReplayReader/Models/Events/PlayerElimination.cs](src/FortniteReplayReader/Models/Events/PlayerElimination.cs)
- [src/OozSharp.Test/OozSharp.Test.csproj](src/OozSharp.Test/OozSharp.Test.csproj)
- [src/Unreal.Core.Test/BitReaderTest.cs](src/Unreal.Core.Test/BitReaderTest.cs)
- [src/Unreal.Core.Test/CompiledLinqCacheTest.cs](src/Unreal.Core.Test/CompiledLinqCacheTest.cs)
- [src/Unreal.Core.Test/ExternalDataTest.cs](src/Unreal.Core.Test/ExternalDataTest.cs)
- [src/Unreal.Core.Test/FHitResultTest.cs](src/Unreal.Core.Test/FHitResultTest.cs)
- [src/Unreal.Core.Test/Mocks/MockReplayReader.cs](src/Unreal.Core.Test/Mocks/MockReplayReader.cs)
- [src/Unreal.Core.Test/NetBitReaderTest.cs](src/Unreal.Core.Test/NetBitReaderTest.cs)
- [src/Unreal.Core.Test/NetExportGuidsTest.cs](src/Unreal.Core.Test/NetExportGuidsTest.cs)
- [src/Unreal.Core.Test/NetFieldParserTest.cs](src/Unreal.Core.Test/NetFieldParserTest.cs)
- [src/Unreal.Core.Test/PacketTest.cs](src/Unreal.Core.Test/PacketTest.cs)
- [src/Unreal.Core.Test/ReadDemoFrameTest.cs](src/Unreal.Core.Test/ReadDemoFrameTest.cs)
- [src/Unreal.Core.Test/ReplayHeaderTest.cs](src/Unreal.Core.Test/ReplayHeaderTest.cs)
- [src/Unreal.Core.Test/ReplayInfoTest.cs](src/Unreal.Core.Test/ReplayInfoTest.cs)
- [src/Unreal.Core.Test/Unreal.Core.Test.csproj](src/Unreal.Core.Test/Unreal.Core.Test.csproj)
- [src/Unreal.Core/CompiledLinqCache.cs](src/Unreal.Core/CompiledLinqCache.cs)
- [src/Unreal.Core/Models/Enums/BuildTargetType.cs](src/Unreal.Core/Models/Enums/BuildTargetType.cs)
- [src/Unreal.Core/Models/Enums/RotatorQuantization.cs](src/Unreal.Core/Models/Enums/RotatorQuantization.cs)
- [src/Unreal.Core/Models/Enums/VectorQuantization.cs](src/Unreal.Core/Models/Enums/VectorQuantization.cs)
- [src/Unreal.Core/Models/FGameplayAbilityRepAnimMontage.cs](src/Unreal.Core/Models/FGameplayAbilityRepAnimMontage.cs)
- [src/Unreal.Core/Models/FHitResult.cs](src/Unreal.Core/Models/FHitResult.cs)
- [src/Unreal.Core/Models/FRepMovement.cs](src/Unreal.Core/Models/FRepMovement.cs)
- [src/Unreal.Core/Models/FVector.cs](src/Unreal.Core/Models/FVector.cs)
- [src/Unreal.Core/Models/NetFieldExport.cs](src/Unreal.Core/Models/NetFieldExport.cs)
- [src/Unreal.Core/Models/NetFieldExportGroup.cs](src/Unreal.Core/Models/NetFieldExportGroup.cs)
- [src/Unreal.Core/Properties/AssemblyInfo.cs](src/Unreal.Core/Properties/AssemblyInfo.cs)
- [src/Unreal.Encryption.Test/Unreal.Encryption.Test.csproj](src/Unreal.Encryption.Test/Unreal.Encryption.Test.csproj)

</details>



The testing framework provides comprehensive unit tests, integration tests, mock implementations, and performance benchmarking for the FortniteReplayDecompressor codebase. This documentation covers the test infrastructure, mock implementations, test data models, and benchmarking tools used to ensure code quality and performance.

For information about the build and CI/CD pipeline that executes these tests, see [Build and Release Process](#5.3). For performance analysis tools beyond benchmarking, see [Performance Benchmarking](#5.2).

## Testing Architecture

The testing framework is organized into several test projects that mirror the main source projects, plus specialized testing infrastructure including mocks and benchmarks.

```mermaid
graph TB
    subgraph "Source Projects"
        UC["Unreal.Core"]
        UE["Unreal.Encryption"]
        OS["OozSharp"]
        FRR["FortniteReplayReader"]
    end
    
    subgraph "Test Projects"
        UCT["Unreal.Core.Test"]
        UET["Unreal.Encryption.Test"]
        OST["OozSharp.Test"]
        FRRT["FortniteReplayReader.Test"]
    end
    
    subgraph "Test Infrastructure"
        MOCKS["Mock Implementations"]
        TESTDATA["Test Data Models"]
        BENCHMARKS["BenchmarkReader"]
        REPLAY["Test Replay Files"]
    end
    
    subgraph "Testing Framework"
        XUNIT["xUnit Framework"]
        BENCHMARK["BenchmarkDotNet"]
    end
    
    UC --> UCT
    UE --> UET
    OS --> OST
    FRR --> FRRT
    
    UCT --> MOCKS
    FRRT --> MOCKS
    UCT --> TESTDATA
    FRRT --> TESTDATA
    UCT --> REPLAY
    FRRT --> REPLAY
    
    UCT --> XUNIT
    UET --> XUNIT
    OST --> XUNIT
    FRRT --> XUNIT
    
    BENCHMARKS --> BENCHMARK
    BENCHMARKS --> UC
```

**Testing Architecture Overview**
Sources: [src/Unreal.Core.Test/Unreal.Core.Test.csproj:1-19](), [src/FortniteReplayReader.Test/FortniteReplayReader.Test.csproj:1-5](), [src/OozSharp.Test/OozSharp.Test.csproj:1-16](), [src/Unreal.Encryption.Test/Unreal.Encryption.Test.csproj:1-16]()

## Unit Testing Infrastructure

The codebase uses **xUnit** as the primary testing framework, providing parameterized tests, fact-based tests, and theory-based tests with inline data.

### Core Testing Patterns

| Test Type | Usage | Example |
|-----------|--------|---------|
| `[Fact]` | Simple unit tests | Basic functionality verification |
| `[Theory]` + `[InlineData]` | Parameterized tests | Multiple input/output scenarios |
| Mock Implementations | Isolated testing | Testing without external dependencies |

### Key Test Classes

```mermaid
graph LR
    subgraph "Unreal.Core.Test"
        BRT["BitReaderTest"]
        NBRT["NetBitReaderTest"]
        NFPT["NetFieldParserTest"]
        HIRT["FHitResultTest"]
    end
    
    subgraph "FortniteReplayReader.Test"
        ET["EventTest"]
    end
    
    subgraph "Test Coverage"
        BR["BitReader"]
        NBR["NetBitReader"]
        NFP["NetFieldParser"]
        FHR["FHitResult"]
        EVENTS["Event Parsing"]
    end
    
    BRT --> BR
    NBRT --> NBR
    NFPT --> NFP
    HIRT --> FHR
    ET --> EVENTS
```

**Unit Test Coverage Areas**
Sources: [src/Unreal.Core.Test/BitReaderTest.cs:6-106](), [src/Unreal.Core.Test/NetBitReaderTest.cs:7-110](), [src/Unreal.Core.Test/NetFieldParserTest.cs:61-200](), [src/Unreal.Core.Test/FHitResultTest.cs:1-50]()

## Mock Implementations

The testing framework provides mock implementations that simulate real system components for isolated testing.

### MockReplayReader Implementations

```mermaid
graph TB
    subgraph "Abstract Base"
        RR["ReplayReader&lt;T&gt;"]
    end
    
    subgraph "Production Implementations"
        FRR2["FortniteReplayReader"]
    end
    
    subgraph "Mock Implementations"
        MRR1["Unreal.Core.Test.Mocks.MockReplayReader"]
    end
    
    subgraph "Test Control Methods"
        SETREPLAY["SetReplay()"]
        GETREPLAY["GetReplay()"]
        ONEXPORT["OnExportRead()"]
    end
    
    RR --> FRR2
    RR --> MRR1
    
    MRR1 --> SETREPLAY
    MRR1 --> GETREPLAY
    MRR1 --> ONEXPORT
```

**Mock Architecture for Replay Reading**
Sources: [src/Unreal.Core.Test/Mocks/MockReplayReader.cs:8-34]()

The `MockReplayReader` class provides a controlled environment for testing:

- **Unreal.Core Mock**: Inherits from `ReplayReader<MockReplay>` [src/Unreal.Core.Test/Mocks/MockReplayReader.cs:8-9](). It initializes a `NetGuidCache` [src/Unreal.Core.Test/Mocks/MockReplayReader.cs:13-13]() and provides methods to inject or retrieve the replay object [src/Unreal.Core.Test/Mocks/MockReplayReader.cs:16-18]().
- **Extension Points**: Overrides `OnExportRead`, `OnExternalDataRead`, and `OnNetDeltaRead` with empty implementations to allow for focused testing of the base reader logic without side effects [src/Unreal.Core.Test/Mocks/MockReplayReader.cs:20-33]().

## Test Data Models

The testing framework defines custom data models with `NetFieldExport` attributes to test network field parsing functionality.

### NetFieldExport Test Models

```mermaid
graph TB
    subgraph "Test Group Models"
        NFG1["NetFieldGroup1"]
        NFG2["NetFieldGroup2"]
        NFGI["NetFieldGroupIgnore"]
    end
    
    subgraph "ClassNetCache Models"
        CNC1["ClassNetCache1"]
        CNC2["ClassNetCache2"]
        CNCI["ClassNetCacheIgnore"]
    end
    
    subgraph "Parse Modes"
        MINIMAL["ParseMode.Minimal"]
        FULL["ParseMode.Full"]
        IGNORE["ParseMode.Ignore"]
    end
    
    subgraph "Field Types"
        BOOL["PropertyBool"]
        PROP["Property"]
        VEC["PropertyVector"]
        ARR["DynamicArray"]
        RPC["RPC Properties"]
    end
    
    NFG1 --> MINIMAL
    NFG2 --> FULL
    NFGI --> IGNORE
    
    CNC1 --> MINIMAL
    CNC2 --> FULL
    CNCI --> IGNORE
    
    NFG1 --> BOOL
    NFG1 --> PROP
    NFG1 --> VEC
    NFG1 --> ARR
    
    CNC1 --> RPC
```

**Test Data Model Architecture**
Sources: [src/Unreal.Core.Test/NetFieldParserTest.cs:9-59]()

### Example Test Model Definition

The test models demonstrate proper attribute usage and how the `NetFieldParser` maps network names to properties:

```csharp
[NetFieldExportGroup("group1", minimalParseMode: ParseMode.Minimal)]
public class NetFieldGroup1 : INetFieldExportGroup
{
    [NetFieldExport("bField", RepLayoutCmdType.PropertyBool)]
    public bool bField { get; set; }

    [NetFieldExport("VectorField", RepLayoutCmdType.PropertyVector)]
    public FVector VectorField { get; set; }

    [NetFieldExport("ArrayField", RepLayoutCmdType.DynamicArray)]
    public ItemDefinition[] ArrayField { get; set; }
}
```

Sources: [src/Unreal.Core.Test/NetFieldParserTest.cs:9-23]()

## BitReader and NetBitReader Testing

These tests verify the core binary extraction logic, including bit-level offsets and Unreal-specific quantizations.

### BitReader Test Coverage

| Test Category | Methods Tested | Behavior Verified |
|---------------|----------------|-------------------|
| Bit Extraction | `ReadBit()`, `PeekBit()` | Correct extraction of single bits from byte arrays [src/Unreal.Core.Test/BitReaderTest.cs:8-45](). |
| Misaligned Reading | `ReadBits()`, `ReadByte()` | Reading across byte boundaries with bit offsets [src/Unreal.Core.Test/BitReaderTest.cs:82-90](). |
| Seeking | `Seek()` | Navigation via `SeekOrigin.Begin`, `Current`, and `End` [src/Unreal.Core.Test/BitReaderTest.cs:103-111](). |

### NetBitReader Test Coverage

`NetBitReaderTest` focuses on complex Unreal Engine structures:
- **RepMovement**: Tests `SerializeRepMovement` with various `VectorQuantization` and `RotatorQuantization` levels [src/Unreal.Core.Test/NetBitReaderTest.cs:46-60]().
- **Unique IDs**: Verifies `SerializePropertyNetId` for both GUID and string-based player identifiers [src/Unreal.Core.Test/NetBitReaderTest.cs:74-81]().
- **Quantized Vectors**: Tests `SerializePropertyVector2D` and `ReadFixedCompressedFloat` [src/Unreal.Core.Test/NetBitReaderTest.cs:85-109]().

## Integration Testing

### Test Data Dumps

The test projects include binary dumps of real replay chunks to verify end-to-end parsing:
- **Demo Frames**: `demopackets-0.dump` used in `Unreal.Core.Test` [src/Unreal.Core.Test/Unreal.Core.Test.csproj:6-17]().
- **Compressed Chunks**: Oodle-compressed dumps like `mermaid-fortnite.dump` [src/OozSharp.Test/OozSharp.Test.csproj:9-14]().
- **Encrypted Chunks**: AES-encrypted samples for `Unreal.Encryption.Test` [src/Unreal.Encryption.Test/Unreal.Encryption.Test.csproj:6-14]().

### Hit Result Serialization

Testing `FHitResult` serialization ensures that the complex bitfield-driven logic in `FHitResult.Serialize` correctly identifies when to read vectors versus when to reuse previous values [src/Unreal.Core/Models/FHitResult.cs:119-169]().

## Performance Benchmarking

The `BenchmarkReader` project uses **BenchmarkDotNet** to measure performance of critical path operations.

```mermaid
graph LR
    subgraph "BenchmarkBitReader"
        SETUP["GlobalSetup"]
        RB["ReadBit()"]
        RBTI["ReadBitsToInt()"]
        RBYTE["ReadByte()"]
        CTOR["BitReader Constructor"]
    end
    
    subgraph "Metrics"
        MEM["MemoryDiagnoser"]
        TIME["Execution Time"]
    end
    
    SETUP --> RB
    SETUP --> RBTI
    SETUP --> RBYTE
    SETUP --> CTOR
    
    RB --> TIME
    RBTI --> TIME
    RBYTE --> TIME
    CTOR --> MEM
```

**Benchmark Architecture**
Sources: [src/BenchmarkReader/BenchmarkBitReader.cs:7-40]()

The benchmarks focus on the most frequently called operations:
- **Bit-level reading**: `ReadBit` and `ReadBitsToInt` are called millions of times per replay [src/BenchmarkReader/BenchmarkBitReader.cs:19-25]().
- **Byte operations**: `ReadByte` and `ReadBytes` performance [src/BenchmarkReader/BenchmarkBitReader.cs:28-34]().
- **Allocation**: Memory usage of the `BitReader` constructor [src/BenchmarkReader/BenchmarkBitReader.cs:37-39]().

## Error Handling Testing

The framework includes tests for boundary conditions and malformed data:
- **Buffer Overruns**: Verifies `IsError` is set when reading past the end of a `BitReader` [src/Unreal.Core.Test/BitReaderTest.cs:26-32]().
- **Invalid Seeks**: Ensures seeking to negative positions or beyond the buffer length sets the error state [src/Unreal.Core.Test/BitReaderTest.cs:113-123]().
- **Version Compatibility**: Tests that version-gated fields (like `ElementIndex` in `FHitResult`) are only read when the `EngineNetworkVersion` is appropriate [src/Unreal.Core/Models/FHitResult.cs:132-132]().

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/credits.md](docs/credits.md)
- [docs/performance.md](docs/performance.md)
- [docs/receiving-properties.md](docs/receiving-properties.md)
- [docs/rpc.md](docs/rpc.md)
- [mkdocs.yml](mkdocs.yml)
- [src/BenchmarkReader/BenchmarkBinaryReader.cs](src/BenchmarkReader/BenchmarkBinaryReader.cs)
- [src/BenchmarkReader/BenchmarkBitReader.cs](src/BenchmarkReader/BenchmarkBitReader.cs)
- [src/BenchmarkReader/BenchmarkNetGuidCache.cs](src/BenchmarkReader/BenchmarkNetGuidCache.cs)
- [src/BenchmarkReader/BenchmarkReader.cs](src/BenchmarkReader/BenchmarkReader.cs)
- [src/BenchmarkReader/BenchmarkReader.csproj](src/BenchmarkReader/BenchmarkReader.csproj)
- [src/BenchmarkReader/Program.cs](src/BenchmarkReader/Program.cs)
- [src/ConsoleReader/Replays/collectPickup.replay](src/ConsoleReader/Replays/collectPickup.replay)
- [src/Unreal.Core.Test/BitReaderTest.cs](src/Unreal.Core.Test/BitReaderTest.cs)

</details>



## Purpose and Scope

This document covers the performance benchmarking infrastructure and tools available in the `FortniteReplayDecompressor` codebase. The benchmarking system is built using `BenchmarkDotNet` to measure and analyze the performance characteristics of critical system components, from low-level binary and bit-level data reading to complete replay file processing.

The primary goal is to maintain the performance targets established in the documentation, which specify processing times of less than one second per replay, with an average between 300ms and 500ms [docs/performance.md:1-5]().

## Benchmarking Infrastructure Overview

The performance benchmarking system is implemented as a dedicated console application in the `BenchmarkReader` project [src/BenchmarkReader/BenchmarkReader.csproj:1-15](). It leverages `BenchmarkDotNet` for precise measurement of execution time and memory allocations.

### BenchmarkReader Application Architecture

The following diagram associates the benchmarking infrastructure with the core code entities it measures.

```mermaid
graph TB
    subgraph "BenchmarkReader_Project [src/BenchmarkReader/]"
        Program["Program.cs<br/>Entry Point"]
        BDN["BenchmarkDotNet<br/>Framework"]
    end
    
    subgraph "Benchmark_Suites"
        BR["BenchmarkReader.cs<br/>Full Replay Pipeline"]
        BBR["BenchmarkBinaryReader.cs<br/>Binary Stream Ops"]
        BNGC["BenchmarkNetGuidCache.cs<br/>Cache Lookups"]
        BBitR["BenchmarkBitReader.cs<br/>Bit Manipulation"]
    end
    
    subgraph "Core_System_Entities"
        RR["FortniteReplayReader.ReplayReader<br/>ReadReplay()"]
        UCR["Unreal.Core.BinaryReader<br/>ReadByte(), ReadBytes()"]
        NGC["Unreal.Core.Models.NetGuidCache<br/>GetNetFieldExportGroup()"]
        BitR["Unreal.Core.BitReader<br/>ReadBit(), ReadBitsToInt()"]
    end
    
    Program --> BDN
    BDN --> BR
    BDN --> BBR  
    BDN --> BNGC
    BDN --> BBitR
    
    BR --> RR
    BBR --> UCR
    BNGC --> NGC
    BBitR --> BitR
```

**Sources:** [src/BenchmarkReader/Program.cs:1-8](), [src/BenchmarkReader/BenchmarkReader.cs:1-21](), [src/BenchmarkReader/BenchmarkBitReader.cs:1-40](), [src/BenchmarkReader/BenchmarkBinaryReader.cs:1-44]()

### Performance Measurement Configuration

Benchmarks are configured using attributes to ensure statistical accuracy and memory visibility.

| Attribute | File Reference | Purpose |
|-----------|----------------|---------|
| `[MemoryDiagnoser]` | [src/BenchmarkReader/BenchmarkReader.cs:7]() | Tracks GC collections and total bytes allocated. |
| `[SimpleJob]` | [src/BenchmarkReader/BenchmarkReader.cs:8]() | Defines the execution profile for the benchmark runner. |
| `[Benchmark]` | [src/BenchmarkReader/BenchmarkBitReader.cs:20]() | Marks specific methods for performance measurement. |

**Sources:** [src/BenchmarkReader/BenchmarkReader.cs:7-11](), [src/BenchmarkReader/BenchmarkBitReader.cs:7-20]()

## Available Benchmark Suites

### Complete Replay Processing (`BenchmarkReader`)
This suite measures the end-to-end time required to parse a full replay file using `ReplayReader` with `ParseMode.Full` [src/BenchmarkReader/BenchmarkReader.cs:11-19](). It targets the `ReadReplay` method, which handles the entire pipeline from decompression to object reconstruction.

**Sources:** [src/BenchmarkReader/BenchmarkReader.cs:9-20]()

### Bit-Level Operations (`BenchmarkBitReader`)
Since Unreal Engine replays are heavily bit-packed, the efficiency of `BitReader` is critical. This suite benchmarks:
* `ReadBit()`: Single bit extraction [src/BenchmarkReader/BenchmarkBitReader.cs:21]().
* `ReadBitsToInt(int count)`: Extracting multiple bits into an integer [src/BenchmarkReader/BenchmarkBitReader.cs:24]().
* `ReadByte()` and `ReadBytes(int count)`: Aligned and misaligned byte reads [src/BenchmarkReader/BenchmarkBitReader.cs:27-30]().

**Sources:** [src/BenchmarkReader/BenchmarkBitReader.cs:8-39]()

### Object Resolution (`BenchmarkNetGuidCache`)
The `NetGuidCache` is responsible for mapping network IDs to property groups. The benchmark simulates high-load scenarios with 10,000 iterations [src/BenchmarkReader/BenchmarkNetGuidCache.cs:12-24]().
* `GetNetFieldExportGroupFromIndex`: Measures numeric index lookups [src/BenchmarkReader/BenchmarkNetGuidCache.cs:27]().
* `GetNetFieldExportGroup`: Measures string-based path lookups [src/BenchmarkReader/BenchmarkNetGuidCache.cs:30]().
* `TryGetClassNetCache`: Benchmarks RPC and function cache resolution [src/BenchmarkReader/BenchmarkNetGuidCache.cs:33]().

**Sources:** [src/BenchmarkReader/BenchmarkNetGuidCache.cs:8-36]()

### Binary Stream Reading (`BenchmarkBinaryReader`)
Benchmarks the `Unreal.Core.BinaryReader` which wraps a `MemoryStream`. It focuses on the overhead of `Seek` operations and standard byte reads [src/BenchmarkReader/BenchmarkBinaryReader.cs:10-43]().

**Sources:** [src/BenchmarkReader/BenchmarkBinaryReader.cs:8-44]()

## Performance Targets and Analysis

The project maintains specific performance goals documented in `docs/performance.md`.

```mermaid
flowchart LR
    subgraph "Performance_Targets [docs/performance.md]"
        Standard["v2.0.0 Standard<br/>300ms - 500ms"]
        Extreme["High Power Target<br/> < 100ms"]
    end

    subgraph "Code_Implementation"
        Reader["FortniteReplayReader<br/>Current Implementation"]
        Fork["SL-x-TnT Fork<br/>Optimized NetFieldParser"]
    end

    Reader --> Standard
    Fork --> Extreme
```

**Sources:** [docs/performance.md:1-7]()

### Documented Benchmarks
* **Target:** Less than 1 second per replay [docs/performance.md:4]().
* **Average:** 300ms to 500ms for standard replays [docs/performance.md:4]().
* **High-Performance Reference:** For requirements under 100ms, the documentation points to optimizations in the `SL-x-TnT` fork, specifically involving the `NetFieldParser` [docs/performance.md:6-7]().

## Running the Benchmarks

To execute the benchmarks, the `Program.cs` file in the `BenchmarkReader` project must be modified to point to the desired suite, as only one suite is typically run at a time to avoid resource contention.

```csharp
// src/BenchmarkReader/Program.cs
public static void Main(string[] args) => 
    BenchmarkRunner.Run<BenchmarkBitReader>(); // Toggle classes here
```

**Sources:** [src/BenchmarkReader/Program.cs:1-8]()

---

# Page: Build and Release Process

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/FortniteReplayReader/FortniteReplayReader.csproj](src/FortniteReplayReader/FortniteReplayReader.csproj)
- [src/OozSharp/OozSharp.csproj](src/OozSharp/OozSharp.csproj)
- [src/Unreal.Core/Unreal.Core.csproj](src/Unreal.Core/Unreal.Core.csproj)
- [src/Unreal.Encryption/Unreal.Encryption.csproj](src/Unreal.Encryption/Unreal.Encryption.csproj)

</details>



This document covers the automated build and release infrastructure for the FortniteReplayDecompressor repository, including CI/CD pipelines, package publishing workflows, and version management. For information about the testing framework and benchmarking tools, see [Testing Framework]() and [Performance Benchmarking]().

## CI/CD Pipeline Overview

The repository uses GitHub Actions for continuous integration and automated package publishing. The system maintains two primary workflows: a build workflow for quality assurance and a publish workflow for releasing packages to NuGet.

Title: Build and Release Pipeline Flow
```mermaid
flowchart TD
    A["Push to any branch"] --> B["build.yml Workflow"]
    C["PR to master"] --> B
    D["Push to master"] --> E{"Contains '#ignore'?"}
    E -->|No| F["publish.yml Workflow"]
    E -->|Yes| G["Skip Publishing"]
    
    B --> H["Multi-OS Build"]
    H --> I["ubuntu-latest"]
    H --> J["windows-latest"]
    I --> K["dotnet build"]
    J --> K
    K --> L["dotnet test"]
    
    F --> N["check_skip Job"]
    N --> O["build Job"]
    O --> P["dotnet test"]
    P --> Q["Versioning & Publishing"]
```

Sources: [.github/workflows/build.yml:1-27](), [.github/workflows/publish.yml:1-89]()

## Build Workflow

The build workflow ensures code quality across multiple platforms. It executes on every push and pull request, providing early feedback on integration issues.

| Component | Configuration |
|-----------|---------------|
| Trigger Events | Push to any branch, PR to master |
| Operating Systems | `ubuntu-latest`, `windows-latest` |
| .NET Version | 10.x |
| Build Configuration | Release |

The workflow performs the following steps:
1. **Checkout**: Uses `actions/checkout@v6` to retrieve source code [[.github/workflows/build.yml:20-20]]().
2. **Setup .NET**: Configures the .NET 10.x runtime [[.github/workflows/build.yml:21-23]]().
3. **Restore & Build**: Executes `dotnet restore` followed by `dotnet build` in Release configuration [[.github/workflows/build.yml:24-25]]().
4. **Test**: Runs `dotnet test` with coverage reporting [[.github/workflows/build.yml:26-26]]().

Sources: [.github/workflows/build.yml:1-27](), [README.md:12-12]()

## Release Workflow

The publish workflow automates the entire release process, handling package dependencies, version management, and NuGet publishing in a coordinated sequence.

Title: Package Publishing Sequence
```mermaid
flowchart TD
    A["Master Branch Push"] --> B["check_skip Job"]
    B --> C["build Job"]
    
    C --> D["dotnet build & test"]
    D --> E["Get next version (Dry Run)"]
    
    E --> F["Pack & Publish OozSharp"]
    F --> G["Update Unreal.Encryption References"]
    G --> H["Pack & Publish Unreal.Encryption"]
    H --> I["Pack & Publish Unreal.Core"]
    I --> J["Update FortniteReplayReader References"]
    J --> K["Pack & Publish FortniteReplayReader"]
    
    K --> L["Bump version and push tag"]
```

Sources: [.github/workflows/publish.yml:7-89]()

## Package Dependencies and Publishing Order

The system maintains a hierarchical package structure that requires careful ordering during publication to ensure dependency resolution.

### Dependency Hierarchy

| Package | Dependencies | Published Order |
|---------|-------------|-----------------|
| `OozSharp` | None | 1st [[.github/workflows/publish.yml:45-48]]() |
| `Unreal.Encryption` | `OozSharp` | 2nd [[.github/workflows/publish.yml:50-60]]() |
| `Unreal.Core` | None | 3rd [[.github/workflows/publish.yml:62-65]]() |
| `FortniteReplayReader` | `Unreal.Core`, `Unreal.Encryption` | 4th [[.github/workflows/publish.yml:67-79]]() |

### Project Reference Transformation

During publishing, the workflow dynamically converts `ProjectReference` elements to `PackageReference` elements using `sed` commands. This ensures that the generated NuGet packages point to other NuGet packages rather than local project files [[.github/workflows/publish.yml:51-51]](), [[.github/workflows/publish.yml:68-70]]().

Title: Project to Package Reference Substitution
```mermaid
flowchart LR
    subgraph "src/FortniteReplayReader/FortniteReplayReader.csproj"
        PR1["ProjectReference: Unreal.Core.csproj"]
        PR2["ProjectReference: Unreal.Encryption.csproj"]
    end
    
    subgraph "CI Transformation (sed)"
        T1["Replace with PackageReference 'Unreal.Core'"]
        T2["Replace with PackageReference 'Unreal.Encryption'"]
    end
    
    PR1 --> T1
    PR2 --> T2
```

Sources: [.github/workflows/publish.yml:51-51](), [.github/workflows/publish.yml:68-70](), [src/FortniteReplayReader/FortniteReplayReader.csproj:16-17]()

## Version Management

The system uses automated semantic versioning with the `anothrNick/github-tag-action` [[.github/workflows/publish.yml:31-31]]().

### Version Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `DEFAULT_BUMP` | `patch` | Default increment type [[.github/workflows/publish.yml:34-34]]() |
| `WITH_V` | `false` | No 'v' prefix on tags [[.github/workflows/publish.yml:35-35]]() |
| `RELEASE_BRANCHES` | `master` | Only master triggers releases [[.github/workflows/publish.yml:38-38]]() |

### Versioning Process
1. **Dry Run**: The workflow first runs the versioning action in `DRY_RUN: true` mode to determine the next tag based on commit history [[.github/workflows/publish.yml:36-36]]().
2. **Package Versioning**: The output tag is passed to `dotnet pack` via the `-p:PackageVersion` property [[.github/workflows/publish.yml:46-46]]().
3. **Final Tagging**: After all packages are successfully pushed to NuGet, the action is run again without `DRY_RUN` to push the actual Git tag [[.github/workflows/publish.yml:81-89]]().

Sources: [.github/workflows/publish.yml:29-46](), [.github/workflows/publish.yml:81-89](), [CHANGELOG.md:1-5]()

## Publishing Resilience

To mitigate potential timing issues with NuGet's availability immediately after a push, the workflow employs a retry mechanism for downstream packages (`Unreal.Encryption` and `FortniteReplayReader`) [[.github/workflows/publish.yml:53-58]](), [[.github/workflows/publish.yml:72-77]]().

Title: NuGet Pack Retry Logic
```mermaid
flowchart TD
    A["Clear local NuGet cache"] --> B["dotnet pack command"]
    B --> C{"Success?"}
    C -->|No| D["Wait 300s"]
    D --> E{"Max 3 attempts?"}
    E -->|No| A
    E -->|Yes| F["Fail Job"]
    C -->|Yes| G["Proceed to Push"]
```

| Parameter | Value |
|-----------|-------|
| `timeout_minutes` | 15 |
| `max_attempts` | 3 |
| `retry_wait_seconds` | 300 |

Sources: [.github/workflows/publish.yml:53-58](), [.github/workflows/publish.yml:72-77]()

## Project Metadata

All packable projects include standardized metadata in their `.csproj` files for NuGet distribution.

| Project | Description | Tags |
|---------|-------------|------|
| `OozSharp` | Kraken / Mermaid / Selkie / Leviathan / LZNA / Bitknit decompressor | Kraken, Mermaid, Selkie, etc. |
| `Unreal.Core` | Unreal Engine replay reader | Unreal Engine Replay Reader |
| `Unreal.Encryption` | Unreal Engine replay encryption layer | Unreal Engine Replay Reader |
| `FortniteReplayReader` | Fortnite Replay reader | Fortnite, Unreal Engine, Replay Reader |

Sources: [src/OozSharp/OozSharp.csproj:2-8](), [src/Unreal.Core/Unreal.Core.csproj:2-7](), [src/Unreal.Encryption/Unreal.Encryption.csproj:2-5](), [src/FortniteReplayReader/FortniteReplayReader.csproj:2-7]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fortnite.ksy](docs/fortnite.ksy)
- [docs/introduction.md](docs/introduction.md)
- [docs/overview.md](docs/overview.md)
- [docs/performance.md](docs/performance.md)
- [docs/receiving-properties.md](docs/receiving-properties.md)
- [docs/rpc.md](docs/rpc.md)
- [mkdocs.yml](mkdocs.yml)
- [src/ConsoleReader/ConsoleReader.csproj](src/ConsoleReader/ConsoleReader.csproj)
- [src/ConsoleReader/Program.cs](src/ConsoleReader/Program.cs)
- [src/ConsoleReader/Replays/collectPickup.replay](src/ConsoleReader/Replays/collectPickup.replay)
- [src/FortniteReplayReader/Models/NetFieldExports/FortPoiManager.cs](src/FortniteReplayReader/Models/NetFieldExports/FortPoiManager.cs)
- [src/Unreal.Core.Test/ReceiveRPCTest.cs](src/Unreal.Core.Test/ReceiveRPCTest.cs)
- [src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs)
- [src/Unreal.Core/Attributes/NetFieldExportRPCAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportRPCAttribute.cs)
- [src/Unreal.Core/Attributes/NetFieldExportSubGroupAttribute.cs](src/Unreal.Core/Attributes/NetFieldExportSubGroupAttribute.cs)
- [src/Unreal.Core/Models/Enums/ParseMode.cs](src/Unreal.Core/Models/Enums/ParseMode.cs)

</details>



This document provides practical examples of how to use the FortniteReplayDecompressor library for parsing Fortnite replay files and how to extend it for custom data extraction needs. It covers basic usage patterns, configuration options, and advanced customization scenarios including DI integration and Kaitai Struct visualization.

## Basic Usage

### Simple Replay Parsing

The most straightforward way to parse a Fortnite replay file is using the `ReplayReader` class. This high-level entry point handles the decompression and decryption of the replay chunks automatically.

```csharp
var replayFile = "your-amazing-fortnite.replay";
var reader = new ReplayReader();
var replay = reader.ReadReplay(replayFile);
```

**Sources:** [docs/introduction.md:23-27](), [src/ConsoleReader/Program.cs:36-36]()

### Dependency Injection and Logging

For production applications, the library integrates with `Microsoft.Extensions.DependencyInjection` and `Microsoft.Extensions.Logging`. This allows for detailed diagnostic output during the parsing process.

```csharp
var serviceCollection = new ServiceCollection()
    .AddLogging(loggingBuilder => loggingBuilder
        .AddConsole()
        .SetMinimumLevel(LogLevel.Warning));
var provider = serviceCollection.BuildServiceProvider();
var logger = provider.GetService<ILogger<Program>>();

// Pass the logger to the reader
var reader = new ReplayReader(logger, ParseMode.Normal);
```

**Sources:** [src/ConsoleReader/Program.cs:10-15](), [src/ConsoleReader/Program.cs:26-26]()

### Parse Mode Configuration

The `ParseMode` enum determines the depth of the bitstream analysis. Selecting a more restrictive mode can significantly improve performance if only specific data is required.

| Parse Mode | Description | Performance Impact |
| :--- | :--- | :--- |
| `EventsOnly` | Parses only the custom text-based events (Eliminations, Stats). | Lowest |
| `Minimal` | Parses events and partial useful data. | Low |
| `Normal` | Parses events and all standard useful data (Default). | Moderate |
| `Full` | Parses all available data in the bitstream. | High |
| `Debug` | Detailed parsing for troubleshooting bit alignment. | Highest |

**Sources:** [src/Unreal.Core/Models/Enums/ParseMode.cs:9-40](), [docs/introduction.md:31-50]()

## Batch Processing Tool

The `ConsoleReader` project serves as a reference implementation for batch processing. It demonstrates how to iterate through a directory of `.replay` files and measure processing time.

```mermaid
graph TD
    subgraph "ConsoleReader Execution Flow"
        Start["Directory.EnumerateFiles"] --> Loop["foreach replayFile"]
        Loop --> SW["Stopwatch.Restart()"]
        SW --> Read["ReplayReader.ReadReplay()"]
        Read --> Catch["try/catch Exception"]
        Catch --> Stop["Stopwatch.Stop()"]
        Stop --> Log["Console.WriteLine(Elapsed)"]
        Log --> Loop
    end
    
    subgraph "Entities"
        PRG["Program.cs"]
        RR["ReplayReader"]
        PM["ParseMode"]
    end
    
    PRG -- "initializes" --> RR
    RR -- "uses" --> PM
```

**Sources:** [src/ConsoleReader/Program.cs:20-47](), [src/ConsoleReader/ConsoleReader.csproj:7-7]()

## Extending the Library

### Custom NetFieldExport Groups

To support new actors or properties (e.g., from a new Fortnite season or a different Unreal Engine game), you define classes with the `NetFieldExportGroupAttribute`.

```csharp
[NetFieldExportGroup("/Game/Athena/PlayerPawn_Athena.PlayerPawn_Athena_C", minimalParseMode: ParseMode.Normal)]
public class PlayerPawn : INetFieldExportGroup
{
    // Mapping by property name
    [NetFieldExport("Role", RepLayoutCmdType.Ignore)]
    public object Role { get; set; }

    // Mapping by handle (used when names are stripped from the replay)
    [NetFieldExportHandle(1, RepLayoutCmdType.PropertyFloat)]
    public float HealthCurrentValue { get; set; }
}
```

**Sources:** [docs/receiving-properties.md:8-26](), [src/Unreal.Core/Attributes/NetFieldExportGroupAttribute.cs:10-20]()

### RPC and ClassNetCache Handling

Remote Procedure Calls (RPCs) are handled via `NetFieldExportClassNetCache`. These represent functions called on actors rather than just property updates.

```csharp
[NetFieldExportClassNetCache("PlayerPawn_Athena_C_ClassNetCache")]
public class PlayerPawnCache
{
    // RPC mapped as a struct
    [NetFieldExportRPC("ClientObservedStats", "/Script/FortniteGame.FortClientObservedStat")]
    public FortClientObservedStat ClientObservedStats { get; set; }
    
    // RPC mapped as a function call
    [NetFieldExportRPC("NetMulticast_Athena_BatchedDamageCues", "/Script/FortniteGame.FortPawn:NetMulticast_Athena_BatchedDamageCues", isFunction: true)]
    public BatchedDamageCues FastSharedReplication { get; set; }
}
```

**Sources:** [docs/rpc.md:8-23](), [src/Unreal.Core/Attributes/NetFieldExportRPCAttribute.cs:9-37]()

## Visualization and Debugging

### Kaitai Struct WebIDE

For low-level binary visualization, the project provides a `.ksy` (Kaitai Struct) file. This allows developers to see the exact layout of the Unreal Replay format in a Hex viewer.

```mermaid
sequenceDiagram
    participant User
    participant IDE["Kaitai WebIDE"]
    participant KSY["fortnite.ksy"]
    participant RP["Replay File"]

    User->>IDE: Upload fortnite.ksy
    User->>IDE: Drag & Drop .replay file
    IDE->>KSY: Parse Header (Magic 0x1CA2E27F)
    KSY->>RP: Map Chunks (Header, ReplayData, Checkpoint, Event)
    IDE->>User: Display Structured Hex View
```

**Sources:** [docs/overview.md:20-22](), [docs/fortnite.ksy:1-124]()

### Performance Targets

The library is optimized for high throughput. Typical performance metrics for a standard Fortnite replay:
- **Average processing time:** 300ms to 500ms.
- **Target:** Sub-second parsing per file.

**Sources:** [docs/performance.md:1-4]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader.Test/PlayerElimTest.cs](src/FortniteReplayReader.Test/PlayerElimTest.cs)
- [src/FortniteReplayReader/FortniteReplayBuilder.cs](src/FortniteReplayReader/FortniteReplayBuilder.cs)
- [src/FortniteReplayReader/FortniteReplayReader.cs](src/FortniteReplayReader/FortniteReplayReader.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/SupplyDrop.cs](src/FortniteReplayReader/Models/NetFieldExports/SupplyDrop.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/SupplyDropBalloon.cs](src/FortniteReplayReader/Models/NetFieldExports/SupplyDropBalloon.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/SupplyDropDeimosSpawner.cs](src/FortniteReplayReader/Models/NetFieldExports/SupplyDropDeimosSpawner.cs)
- [src/OozSharp.Test/CompressedChunk/mermaid-fortnite2.dump](src/OozSharp.Test/CompressedChunk/mermaid-fortnite2.dump)
- [src/OozSharp.Test/DecompressTest.cs](src/OozSharp.Test/DecompressTest.cs)
- [src/OozSharp/Kraken.cs](src/OozSharp/Kraken.cs)
- [src/OozSharp/KrakenDecoder.cs](src/OozSharp/KrakenDecoder.cs)
- [src/Unreal.Core.Test/FGameplayTagContainerTest.cs](src/Unreal.Core.Test/FGameplayTagContainerTest.cs)
- [src/Unreal.Core/BinaryReader.cs](src/Unreal.Core/BinaryReader.cs)
- [src/Unreal.Core/BitReader.cs](src/Unreal.Core/BitReader.cs)
- [src/Unreal.Core/FArchive.cs](src/Unreal.Core/FArchive.cs)
- [src/Unreal.Core/FBitArchive.cs](src/Unreal.Core/FBitArchive.cs)
- [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs](src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs)
- [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs](src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs)
- [src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs](src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs)
- [src/Unreal.Core/Models/Enums/RepLayoutFlags.cs](src/Unreal.Core/Models/Enums/RepLayoutFlags.cs)
- [src/Unreal.Core/Models/Enums/ReplayHeaderFlags.cs](src/Unreal.Core/Models/Enums/ReplayHeaderFlags.cs)
- [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs](src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs)
- [src/Unreal.Core/Models/ExternalData.cs](src/Unreal.Core/Models/ExternalData.cs)
- [src/Unreal.Core/Models/FGameplayTag.cs](src/Unreal.Core/Models/FGameplayTag.cs)
- [src/Unreal.Core/Models/FGameplayTagContainer.cs](src/Unreal.Core/Models/FGameplayTagContainer.cs)
- [src/Unreal.Core/Models/NetGuidCache.cs](src/Unreal.Core/Models/NetGuidCache.cs)
- [src/Unreal.Core/NetBitReader.cs](src/Unreal.Core/NetBitReader.cs)
- [src/Unreal.Core/NetFieldParser.cs](src/Unreal.Core/NetFieldParser.cs)
- [src/Unreal.Core/ReplayReader.cs](src/Unreal.Core/ReplayReader.cs)
- [src/Unreal.Encryption/Oodle.cs](src/Unreal.Encryption/Oodle.cs)

</details>



This glossary defines technical terms, Unreal Engine networking concepts, and C# implementation patterns used within the `FortniteReplayDecompressor` codebase.

## 1. Unreal Engine Networking Concepts

### Bunch (DataBunch)
A `DataBunch` is a unit of communication within a `UChannel`. It represents a set of data sent over the network, which can be reliable or unreliable. In the replay system, bunches are extracted from packets and contain the actual replicated property updates or RPC calls.
*   **Implementation:** `DataBunch` is managed within `ReplayReader<T>.ReadPacket` [src/Unreal.Core/ReplayReader.cs:72-73]().
*   **Partial Bunches:** If a bunch is too large for a single UDP packet, it is split into partial bunches and reassembled using `PartialBunch` logic [src/Unreal.Core/ReplayReader.cs:69]().

### NetGUID
A `NetworkGUID` is a unique identifier assigned to an object (Actor, Component, etc.) that is replicated over the network. The `NetGuidCache` maintains the mapping between these IDs and their actual object paths or names.
*   **Implementation:** `NetGuidCache` [src/Unreal.Core/Models/NetGuidCache.cs:12-13]().
*   **Role:** Used to resolve which class or property group a specific bunch of data belongs to [src/Unreal.Core/Models/NetGuidCache.cs:118-120]().

### RepLayout
The system Unreal Engine uses to replicate properties of a class. It defines how properties are laid out in memory and how they should be serialized/deserialized based on a "Cmd" (Command) system.
*   **Implementation:** Handled via `RepLayoutCmdType` [src/Unreal.Core/Models/Enums/RepLayoutCmdType.cs:1-10]() and processed in `NetFieldParser` [src/Unreal.Core/NetFieldParser.cs:18-19]().

### UChannel
An abstract communication corridor between the client and server. In replays, the most common is the **Actor Channel**, used to replicate Actor states.
*   **Implementation:** Tracked in the `Channels` array within the reader [src/Unreal.Core/ReplayReader.cs:86]().

---

## 2. Replay Format Terminology

### Archive (FArchive)
The base class for all serialization and deserialization in the codebase. It tracks the current position, bit/byte count, and versioning information.
*   **Hierarchy:** `FArchive` [src/Unreal.Core/FArchive.cs:12]() -> `FBitArchive` [src/Unreal.Core/FBitArchive.cs:11]() -> `BitReader` [src/Unreal.Core/BitReader.cs:14]().

### Checkpoint
A "snapshot" in the replay file that allows the viewer to jump to a specific time without processing every frame from the beginning. It contains the full state of all dynamic actors at that moment.
*   **Implementation:** `ReadCheckpoint` function [src/Unreal.Core/ReplayReader.cs:162-163]().

### Export Group
A collection of properties that are replicated together. In this codebase, these are mapped to C# classes using attributes.
*   **Implementation:** `NetFieldExportGroup` [src/Unreal.Core/Models/NetGuidCache.cs:19-20]().

---

## 3. C# Implementation Patterns

### Bit-Level Reading
Unreal Engine replays are packed at the bit level to save space. The `BitReader` provides methods to read non-byte-aligned data.
*   **Key Functions:** `ReadBit()` [src/Unreal.Core/BitReader.cs:83](), `ReadBitsToInt(int bitCount)` [src/Unreal.Core/BitReader.cs:98](), and `ReadPackedVector` [src/Unreal.Core/FBitArchive.cs:72]().

### NetField Mapping
The process of associating a network string path (e.g., `/Script/FortniteGame.FortPlayerState`) with a C# class and its properties.
*   **Implementation:** `NetFieldParser` uses reflection and IL-emitted setters for performance [src/Unreal.Core/NetFieldParser.cs:132-133]().

### Natural Language to Code Entity Mapping

**System: Data Extraction Pipeline**
The diagram below shows how natural language concepts map to specific classes and methods.

| Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| "Read Bits" | `BitReader.ReadBit` | [src/Unreal.Core/BitReader.cs:83]() |
| "Handle Versioning" | `EngineNetworkVersionHistory` | [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs:6]() |
| "Resolve Object ID" | `NetGuidCache.GetNetFieldExportGroup` | [src/Unreal.Core/Models/NetGuidCache.cs:118]() |
| "Decompress Data" | `Oodle.DecompressReplayData` | [src/Unreal.Encryption/Oodle.cs:1-10]() |

**Data Flow: From Raw Bytes to Fortnite Objects**

```mermaid
graph TD
    subgraph "Raw Data Space"
        A["FArchive (Raw Stream)"]
        B["BinaryReader (Chunks/Events)"]
    end

    subgraph "Decompression & Decryption"
        C["Oodle/Kraken (Decompression)"]
        D["AES-ECB (Decryption)"]
    end

    subgraph "Network Logic Space"
        E["BitReader/NetBitReader"]
        F["NetFieldParser (Reflection/IL)"]
        G["NetGuidCache (Object Mapping)"]
    end

    subgraph "Game Entity Space"
        H["FortniteReplayBuilder"]
        I["FortniteReplay (Final Model)"]
    end

    A --> B
    B --> D
    D --> C
    C --> E
    E --> F
    F --> G
    G --> H
    H --> I
```
**Sources:** [src/Unreal.Core/ReplayReader.cs:106-116](), [src/Unreal.Core/NetFieldParser.cs:18-25](), [src/FortniteReplayReader/FortniteReplayBuilder.cs:13-15]().

---

## 4. Fortnite-Specific Terms

### Branch
The build version string of the Fortnite client (e.g., `++Fortnite+Release-14.10`). This is used to determine which parsing logic to use for version-specific changes.
*   **Implementation:** `ReplayReader.Branch` [src/FortniteReplayReader/FortniteReplayReader.cs:49-50]().

### KillFeed / Eliminations
Events representing a player being "knocked" or "eliminated". These are stored as specialized Events in the replay format.
*   **Implementation:** `ParseElimination` [src/FortniteReplayReader/FortniteReplayReader.cs:185]().

### Replicated Movement (FRepMovement)
A specialized structure used to sync actor position, rotation, and velocity. It supports quantization (compression) of vectors.
*   **Implementation:** `SerializeRepMovement` [src/Unreal.Core/NetBitReader.cs:40-44]().

**Entity Mapping: Game Terms to Code**

```mermaid
graph LR
    subgraph "Fortnite Game Terms"
        Term1["'The Storm'"]
        Term2["'Llama'"]
        Term3["'Reboot Van'"]
        Term4["'Player Stats'"]
    end

    subgraph "Code Entities"
        Entity1["SafeZoneIndicator"]
        Entity2["SupplyDropLlama"]
        Entity3["SpawnMachineRepData"]
        Entity4["MatchStats / TeamStats"]
    end

    Term1 --- Entity1
    Term2 --- Entity2
    Term3 --- Entity3
    Term4 --- Entity4

    Entity1 --> Reader["FortniteReplayReader.OnExportRead"]
    Entity2 --> Reader
    Entity3 --> Reader
    Entity4 --> Reader
```
**Sources:** [src/FortniteReplayReader/FortniteReplayReader.cs:100-144](), [src/FortniteReplayReader/FortniteReplayReader.cs:190-200]().

---

## 5. Abbreviations

| Abbreviation | Full Term | Description |
| :--- | :--- | :--- |
| **RPC** | Remote Procedure Call | A function call executed on a different machine (e.g., server calling a client function). |
| **GUID** | Globally Unique Identifier | In UE, often referred to as `NetworkGUID`. |
| **IL** | Intermediate Language | Used by `NetFieldParser` to generate fast property setters at runtime [src/Unreal.Core/NetFieldParser.cs:132-153](). |
| **LWC** | Large World Coordinates | Support for 64-bit double vectors in newer UE versions [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs:30](). |
| **DBNO** | Down But Not Out | The state when a player is "knocked" but not yet eliminated. |

**Sources:** [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs:1-50](), [src/Unreal.Core/NetFieldParser.cs:1-160]().