<!-- source: DeepWiki mcp.deepwiki.com · repo Shiqan/FortniteReplayDecompressor · page 1 Overview · fetched 2026-11-16 -->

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

