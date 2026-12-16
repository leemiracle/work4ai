<!-- source: DeepWiki mcp.deepwiki.com · repo jjbott/RocketLeagueReplayParser · page 2 Replay File Format and Top-Level Parsing · fetched 2026-11-16 -->

# Replay File Format and Top-Level Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Tests/Crc32Tests.cs](RocketLeagueReplayParser.Tests/Crc32Tests.cs)
- [RocketLeagueReplayParser/Crc32.cs](RocketLeagueReplayParser/Crc32.cs)
- [RocketLeagueReplayParser/Replay.cs](RocketLeagueReplayParser/Replay.cs)

</details>



## Purpose and Scope

This page provides an overview of the Rocket League `.replay` binary file layout and the top-level orchestration performed by the `Replay` class. A Rocket League replay file is split into two major sections—Part 1 (header properties and metadata) and Part 2 (network stream, frames, class definitions, and debugging info)—protected by CRC32 checksums.

This is a parent page. For deep technical details on specific subsystems, refer to the child pages:
- **2.1 Replay Header and Metadata Properties**: See [Replay Header and Metadata Properties](#2.1) (covers `DeserializeHeader`, `PropertyDictionary`, keyframes, tick marks, and levels).
- **2.2 Class Hierarchy: ClassIndex and ClassNetCache**: See [Class Hierarchy: ClassIndex and ClassNetCache](#2.2) (covers `ClassNetCache`, parent fixups, and duplicate class merging).
- **2.3 CRC Validation and Round-Trip Serialization**: See [CRC Validation and Round-Trip Serialization](#2.3) (covers `Crc32`, `ValidateCrc`, and `Replay.Serialize`).

---

## Replay Binary Layout Overview

A `.replay` file is parsed sequentially from a binary stream. The file structure is governed by the `Replay` class orchestrator [RocketLeagueReplayParser/Replay.cs:10-185](). 

### Part 1: Header and Metadata
- **Part 1 Length & CRC**: Specifies the byte length and integrity check value for the header section [RocketLeagueReplayParser/Replay.cs:47-48]().
- **Engine & Licensee Versions**: Integer identifiers indicating the Unreal Engine build and Rocket League licensee version [RocketLeagueReplayParser/Replay.cs:49-50]().
- **Net Version**: Optional network version flag read if engine and licensee versions exceed specific thresholds [RocketLeagueReplayParser/Replay.cs:52-55]().
- **Game Type**: String identifier (e.g., `TAGame.Replay_Soccar_TA`) [RocketLeagueReplayParser/Replay.cs:56]().
- **Properties**: A collection of game metadata properties [RocketLeagueReplayParser/Replay.cs:58]().

### Part 2: Network Stream and Context
- **Part 2 Length & CRC**: Length and integrity check for the remainder of the file [RocketLeagueReplayParser/Replay.cs:67-68]().
- **Levels, KeyFrames, and Tick Marks**: Scene configuration, spatial/temporal index markers [RocketLeagueReplayParser/Replay.cs:72-100]().
- **Network Stream**: Compressed binary payload containing actor replication data [RocketLeagueReplayParser/Replay.cs:85-86]().
- **Lookup Tables**: Arrays of packages, objects, and names used to resolve network references [RocketLeagueReplayParser/Replay.cs:102-121]().
- **Class Indexes & ClassNetCaches**: Network class definitions and property replication trees [RocketLeagueReplayParser/Replay.cs:123-152]().

Diagram: Replay Binary Structure and Orchestration

```mermaid
graph TD
    File[""FileStream / Stream""] -->|BinaryReader| ParseHead[""Replay.DeserializeHeader()""]
    ParseHead -->|Part 1 Read| Part1Data[""EngineVersion, LicenseeVersion, Properties""]
    ParseHead -->|Stream Position| ParseBody[""Replay.Deserialize()""]
    ParseBody -->|Part 2 Read| Part2Data[""Levels, KeyFrames, NetworkStream""]
    ParseBody -->|Lookup Tables| Lookups[""Packages, Objects, Names""]
    ParseBody -->|Class Caches| Caches[""ClassIndexes, ClassNetCaches""]
    Caches -->|Parent Fixups| Hierarchy[""MergeDuplicateClasses & FixClassParent""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [RocketLeagueReplayParser/Replay.cs:18-164]()

---

## The Replay Orchestrator

The entry point for parsing is the `Replay` class, which exposes static deserialization methods for file paths and raw streams [RocketLeagueReplayParser/Replay.cs:18-41](). 

When `Replay.Deserialize(BinaryReader br)` runs, it delegates first to `DeserializeHeader(br)` to extract Part 1 [RocketLeagueReplayParser/Replay.cs:43-61](), then proceeds to read Part 2 collections, network byte arrays, and class net caches [RocketLeagueReplayParser/Replay.cs:63-152](). 

Due to historical variations across Rocket League patches, the orchestrator performs post-processing on the class hierarchy:
1. **Merge Duplicate Classes**: Resolves redundant entries in `ClassNetCaches` [RocketLeagueReplayParser/Replay.cs:159]().
2. **Class Parent Fixups**: Manually assigns parent links for classes like `ProjectX.PRI_X` and `TAGame.PRI_TA` where standard inheritance parsing may be ambiguous or missing [RocketLeagueReplayParser/Replay.cs:161-164]().

Diagram: Natural Language to Code Entity Space: Top-Level Parsing

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Header Parser"]
        B["Network Payload"]
        C["Class Inheritance Resolver"]
    end

    subgraph "Code Entity Space"
        D["Replay.DeserializeHeader()"]
        E["Replay.Deserialize()"]
        F["Replay.FixClassParent()"]
    end

    A --> D
    B --> E
    C --> F

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [RocketLeagueReplayParser/Replay.cs:18-165]()

---

## Child Page Links

For further implementation details, see the following pages:
- **Replay Header and Metadata Properties**: [Replay Header and Metadata Properties](#2.1)
- **Class Hierarchy: ClassIndex and ClassNetCache**: [Class Hierarchy: ClassIndex and ClassNetCache](#2.2)
- **CRC Validation and Round-Trip Serialization**: [CRC Validation and Round-Trip Serialization](#2.3)

---

