# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [RocketLeagueReplayParser/Replay.cs](RocketLeagueReplayParser/Replay.cs)
- [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj](RocketLeagueReplayParser/RocketLeagueReplayParser.csproj)

</details>



## Purpose and Scope

`RocketLeagueReplayParser` is a cross-platform .NET library and companion command-line interface (CLI) designed to parse binary Rocket League replay files (`.replay`) into structured C# objects [README.md:1-6](). These objects can be inspected programmatically or serialized into JSON format [README.md:1-2](). The solution targets .NET Standard 2.0 and .NET Framework 4.6.2 [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-3]().

This page provides a high-level overview of the library architecture, the replay file structure at a glance, and links to detailed child pages.

For details on NuGet installation, building the solution, and basic code usage like `Replay.Deserialize`, see [Getting Started](#1.1).
For details on the command-line utility execution flow, flag options (`--fileoutput`, `--d`, `--raw`), and publishing scripts, see [Console Application (CLI)](#1.2).

Sources: [README.md:1-6](), [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-3]()

---

## High-Level Architecture

The repository is organized around a core parser library (`RocketLeagueReplayParser`), a front-end CLI application (`RocketLeagueReplayParser.Console`), and a test suite. The orchestration of deserialization starts in `Replay`, which coordinates header parsing, metadata extraction, class hierarchy resolution, and network stream decoding [RocketLeagueReplayParser/Replay.cs:10-160]().

Diagram: System Component Architecture
```mermaid
graph TD
    CLI["RocketLeagueReplayParser.Console"] --> Lib["RocketLeagueReplayParser Library"]
    Tests["Test Suite"] --> Lib
    Lib --> ReplayCls["Replay (Replay.cs)"]
    ReplayCls --> PropDict["PropertyDictionary (Property.cs)"]
    ReplayCls --> NetStream["Network Stream (BitReader.cs)"]
    ReplayCls --> ClassNet["ClassNetCache (ClassNetCache.cs)"]
```
Sources: [RocketLeagueReplayParser/Replay.cs:10-160]()

---

## Replay File Format at a Glance

A Rocket League replay file is split into distinct binary sections processed sequentially by `Replay.Deserialize` [RocketLeagueReplayParser/Replay.cs:63-160](). 

1. **Part 1 (Header & Metadata)**: Contains length descriptors, CRCs, engine and licensee versions, and a `PropertyDictionary` holding game metadata (match time, maps, player names, team sizes) [RocketLeagueReplayParser/Replay.cs:43-61]().
2. **Part 2 (Body & Network Stream)**: Contains levels, keyframes, the compressed network stream payload (`NetworkStream`), debug strings, tick marks, package lists, object strings, name tables, class indexes, and net cache structures [RocketLeagueReplayParser/Replay.cs:67-152]().

Diagram: Replay Deserialization Flow
```mermaid
graph TD
    Stream["Binary Stream"] --> DeserializeHeader["Replay.DeserializeHeader()"]
    DeserializeHeader --> Part1["Part 1: Header & Properties"]
    DeserializeHeader --> Part2["Part 2: Body & Metadata"]
    Part2 --> Levels["Levels & KeyFrames"]
    Part2 --> NetStream["Compressed NetworkStream"]
    Part2 --> NameTables["Objects & Names Arrays"]
    Part2 --> ClassNetCache["ClassNetCache Hierarchies"]
```
Sources: [RocketLeagueReplayParser/Replay.cs:43-152]()

---

## Child Pages

- [Getting Started](#1.1) — Installing the NuGet package, building the solution, and using `Replay.Deserialize` and `JsonSerializer` from code.
- [Console Application (CLI)](#1.2) — `RocketLeagueReplayParser.Console`: `Program.cs` execution flow, `Options.cs` flags (`--fileoutput`, `--d`, `--raw`), and release publishing scripts.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj](RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj)
- [RocketLeagueReplayParser.Console/publish.ps1](RocketLeagueReplayParser.Console/publish.ps1)
- [RocketLeagueReplayParser.sln](RocketLeagueReplayParser.sln)
- [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj](RocketLeagueReplayParser/RocketLeagueReplayParser.csproj)

</details>



## Purpose and Scope

This document details the setup, installation, building, and programmatic usage of the `RocketLeagueReplayParser` library. It covers consuming the library via NuGet, working with the multi-targeted solution structure, building from source, and executing core library workflows such as loading replay files and serializing them to JSON.

Sources: `README.md:1-29`, `RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-27`

---

## Installation and NuGet Package

The core library is distributed as a NuGet package and can be installed into .NET projects via the package manager console [README.md:6]():

```shell
Install-Package RocketLeagueReplayParser
```

The library targets multiple frameworks to ensure compatibility across modern .NET environments and older .NET Framework targets [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:3](). 

### Project Dependencies and Targets

The core library package configuration defines the following properties and package references:

| Dependency / Property | Value / Reference | Purpose |
| :--- | :--- | :--- |
| **Target Frameworks** | `netstandard2.0;net462` | Cross-platform and .NET Framework 4.6.2 support [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:3]() |
| **Package Version** | `3.20.0` | Current assembly and NuGet packaging version [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:10-13]() |
| **CompareNETObjects** | `4.76.0` | Object comparison utility package used in testing [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:16]() |
| **Newtonsoft.Json** | `13.0.1` | JSON serialization engine used for converting replay models [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:17]() |

Sources: `RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-27`, `README.md:6`

---

## Building the Solution

The solution file `RocketLeagueReplayParser.sln` encompasses the primary library, a console front-end application, and a comprehensive test suite [RocketLeagueReplayParser.sln:1-42]().

### Solution Components

```
Solution: RocketLeagueReplayParser.sln
 ├── Core Library: RocketLeagueReplayParser.csproj
 ├── Console App: RocketLeagueReplayParser.Console.csproj
 └── Test Suite: RocketLeagueReplayParser.Tests.csproj
```

Developers can build the solution using the .NET CLI or via automated release scripts. For instance, the publishing script (`publish.ps1`) automates multi-framework builds and compression [RocketLeagueReplayParser.Console/publish.ps1:1-13]():

```powershell
dotnet publish -o ../publish/net462 -c Release -f net462
dotnet publish -o ../publish/netstandard2.0-portable -c Release -f standard2.0
```

Sources: `RocketLeagueReplayParser.sln:1-43`, `RocketLeagueReplayParser.Console/publish.ps1:1-14`

---

## Programmatic Usage

The library parses binary Rocket League replay streams into structured C# object graphs, which can subsequently be serialized into JSON formats [README.md:1-2](). 

### Architecture to Code Entity Mapping

The following diagram maps high-level user actions to the underlying code projects and executable mechanisms within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Install NuGet Package"] --> B["Build Solution"]
        B --> C["Parse Replay File"]
        C --> D["Serialize to JSON"]
    end

    subgraph "Code Entity Space"
        E["RocketLeagueReplayParser.csproj"] --> F["RocketLeagueReplayParser.sln"]
        F --> G["RocketLeagueReplayParser.Console.csproj"]
        G --> H["Program.cs"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Mapping high-level getting started workflows to repository code entities.*

Sources: `README.md:1-23`, `RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-27`, `RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj:1-18`, `RocketLeagueReplayParser.sln:1-43`

---

## Build and Packaging Flow

The lifecycle of building, packaging, and publishing artifacts follows a standard .NET pipeline governed by MSBuild targets and PowerShell helper scripts.

```mermaid
graph TD
    subgraph "Build Pipeline"
        S1["RocketLeagueReplayParser.csproj"] -->|Restores| P1["CompareNETObjects & Newtonsoft.Json"]
        S1 -->|Targets| T1["netstandard2.0 / net462"]
        
        S2["RocketLeagueReplayParser.Console.csproj"] -->|References| S1
        S2 -->|DependsOn| P2["CommandLineParser"]
        
        PS["publish.ps1"] -->|Executes| DP["dotnet publish"]
        DP -->|Generates| AR["Compressed Archives"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Build and packaging workflow across projects and publishing scripts.*

Sources: `RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-27`, `RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj:1-18`, `RocketLeagueReplayParser.Console/publish.ps1:1-14`

---

# Page: Console Application (CLI)

# Console Application (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Console/App.config](RocketLeagueReplayParser.Console/App.config)
- [RocketLeagueReplayParser.Console/Options.cs](RocketLeagueReplayParser.Console/Options.cs)
- [RocketLeagueReplayParser.Console/Program.cs](RocketLeagueReplayParser.Console/Program.cs)
- [RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj](RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj)
- [RocketLeagueReplayParser.Console/publish.ps1](RocketLeagueReplayParser.Console/publish.ps1)
- [RocketLeagueReplayParser.Tests/JsonTests.cs](RocketLeagueReplayParser.Tests/JsonTests.cs)
- [RocketLeagueReplayParser.sln](RocketLeagueReplayParser.sln)
- [RocketLeagueReplayParser/NetworkStream/ActiveActor.cs](RocketLeagueReplayParser/NetworkStream/ActiveActor.cs)

</details>



The `RocketLeagueReplayParser.Console` project provides a command-line interface (CLI) wrapper around the core parsing library. It enables users to parse single `.replay` files or entire directories of replays, converting their binary contents into pretty or raw JSON output either directly to standard output (`stdout`) or written out to disk as `.json` files.

This page covers the program flow in `Program.cs`, the CLI argument options defined in `Options.cs`, and the release publishing automation script (`publish.ps1`).

---

## Program Flow and Execution

The application starts at `Program.Main`, which uses the `CommandLineParser` library (`CommandLine`) to parse incoming command-line arguments into an `Options` instance [RocketLeagueReplayParser.Console/Program.cs:13-26](). If no arguments are supplied, it automatically triggers the `--help` display text [RocketLeagueReplayParser.Console/Program.cs:22-25]().

Once arguments are successfully mapped, `Process(Options o)` is invoked [RocketLeagueReplayParser.Console/Program.cs:28-92](). The execution flow handles file and directory collection, error validation, replay deserialization via `Replay.Deserialize`, JSON serialization using `Serializers.JsonSerializer`, and appropriate output routing.

### Data Flow Diagram

```mermaid
graph TD
    A["Main(args)"] -->|ParseArguments| B["Options.cs"]
    B -->|Process(o)| C{"Options.DirectoryMode"}
    C -->|True| D["Directory.EnumerateFiles(*.replay)"]
    C -->|False| E["Add single file to inputFiles"]
    D --> F["Validate File Existence"]
    E --> F
    F -->|Replay.Deserialize| G["Replay Object"]
    G --> H{"Options.Raw"}
    H -->|True| I["serializer.SerializeRaw(replay)"]
    H -->|False| J["serializer.Serialize(replay)"]
    I --> K{"Options.FileOutput"}
    J --> K
    K -->|True| L["Write .json file to disk"]
    K -->|False| M["Write to Console.Out"]

    subgraph "Code Entities"
        B
        G
        I
        J
    end
```
*Sources: [RocketLeagueReplayParser.Console/Program.cs:13-92](), [RocketLeagueReplayParser.Console/Options.cs:1-25]()*

---

## CLI Options and Flags (`Options.cs`)

Command-line parameters are mapped via the `CommandLine` parser attributes inside `Options.cs` [RocketLeagueReplayParser.Console/Options.cs:10-24]().

| Flag / Parameter | Short Name | Type | Default | Description |
| :--- | :---: | :---: | :---: | :--- |
| `--raw` | `-r` | `bool` | `false` | Outputs "raw" JSON format instead of pretty-printed/structured JSON via `serializer.SerializeRaw(replay)` [RocketLeagueReplayParser.Console/Options.cs:12-13](), [RocketLeagueReplayParser.Console/Program.cs:70-73](). |
| `--fileoutput` | *none* | `bool` | `false` | Enables file output mode. Writes output to a `.json` file named after the input file in the current directory, rather than streaming to `stdout` [RocketLeagueReplayParser.Console/Options.cs:16-17](), [RocketLeagueReplayParser.Console/Program.cs:79-88](). |
| `--directory` | `-d` | `bool` | `false` | Directory mode. Treats the `input` argument as a folder and processes all `*.replay` files found within it [RocketLeagueReplayParser.Console/Options.cs:19-20](), [RocketLeagueReplayParser.Console/Program.cs:33-48](). |
| `input` | *position 0* | `string` | *Required* | The target replay file path or directory path to parse [RocketLeagueReplayParser.Console/Options.cs:22-23](). |

### Options Mapping Architecture

```mermaid
graph TD
    CLI["Command Line Arguments"] -->|Parsed by CommandLineParser| OP["RocketLeagueReplayParser.Console.Options"]
    OP -->|Raw property| PRG_RAW["Program.cs:70 (SerializeRaw)"]
    OP -->|FileOutput property| PRG_FILE["Program.cs:79 (File.WriteAllText)"]
    OP -->|DirectoryMode property| PRG_DIR["Program.cs:33 (Directory.EnumerateFiles)"]
    OP -->|Input property| PRG_IN["Program.cs:51 (File/Folder Target)"]

    subgraph "Code Entities"
        OP["Options.cs"]
        PRG_RAW["Program.cs"]
        PRG_FILE["Program.cs"]
        PRG_DIR["Program.cs"]
        PRG_IN["Program.cs"]
    end
```
*Sources: [RocketLeagueReplayParser.Console/Options.cs:10-24](), [RocketLeagueReplayParser.Console/Program.cs:28-92]*

---

## Publishing and Packaging Script (`publish.ps1`)

The console application targets multiple frameworks (`netstandard2.0` and `net462`) as defined in `RocketLeagueReplayParser.Console.csproj` [RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj:1-3](). 

The `publish.ps1` automation script handles building, publishing, and packaging multi-platform deployment archives:
1. Extracts the assembly version dynamically by reading the XML version property from the core library project file `../RocketLeagueReplayParser/RocketLeagueReplayParser.csproj` [RocketLeagueReplayParser.Console/publish.ps1:2-3]().
2. Cleans out any existing `../publish` directory to prevent stale assembly pollution [RocketLeagueReplayParser.Console/publish.ps1:4]().
3. Executes `dotnet publish` for multiple runtimes and targets:
   - `net462` framework build [RocketLeagueReplayParser.Console/publish.ps1:5]()
   - `netstandard2.0` portable build [RocketLeagueReplayParser.Console/publish.ps1:6]()
   - `linux-x86` self-contained/runtime-specific build [RocketLeagueReplayParser.Console/publish.ps1:7]()
   - `linux-x64` self-contained/runtime-specific build [RocketLeagueReplayParser.Console/publish.ps1:8]()
4. Creates compressed ZIP archives for each publishing target using `Compress-Archive`, appending the extracted version string to the file names [RocketLeagueReplayParser.Console/publish.ps1:10-13]().

### Build & Publish Pipeline

```mermaid
graph TD
    CSPROJ["RocketLeagueReplayParser.csproj"] -->|Read Version| PS["publish.ps1"]
    PS -->|Remove-Item| CLEAN["Clear ../publish Directory"]
    CLEAN -->|dotnet publish -f net462| PUB1["Publish net462"]
    CLEAN -->|dotnet publish -f netstandard2.0| PUB2["Publish netstandard2.0 Portable"]
    CLEAN -->|dotnet publish -r linux-x86| PUB3["Publish linux-x86"]
    CLEAN -->|dotnet publish -r linux-x64| PUB4["Publish linux-x64"]
    PUB1 --> ZIP1["Compress-Archive -> net462.zip"]
    PUB2 --> ZIP2["Compress-Archive -> netstandard2.0.zip"]
    PUB3 --> ZIP3["Compress-Archive -> linux-x86.zip"]
    PUB4 --> ZIP4["Compress-Archive -> linux-x64.zip"]

    subgraph "Code Entities"
        PS["publish.ps1"]
        CSPROJ["RocketLeagueReplayParser.csproj"]
    end
```
*Sources: [RocketLeagueReplayParser.Console/publish.ps1:1-13](), [RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj:1-3]*

---
Sources: [RocketLeagueReplayParser.Console/Program.cs:1-94](), [RocketLeagueReplayParser.Console/Options.cs:1-25](), [RocketLeagueReplayParser.Console/publish.ps1:1-13](), [RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj:1-18]()

---

# Page: Replay File Format and Top-Level Parsing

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

# Page: Replay Header and Metadata Properties

# Replay Header and Metadata Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/ClassIndex.cs](RocketLeagueReplayParser/ClassIndex.cs)
- [RocketLeagueReplayParser/DebugString.cs](RocketLeagueReplayParser/DebugString.cs)
- [RocketLeagueReplayParser/EnumPropertyValue.cs](RocketLeagueReplayParser/EnumPropertyValue.cs)
- [RocketLeagueReplayParser/KeyFrame.cs](RocketLeagueReplayParser/KeyFrame.cs)
- [RocketLeagueReplayParser/Level.cs](RocketLeagueReplayParser/Level.cs)
- [RocketLeagueReplayParser/Property.cs](RocketLeagueReplayParser/Property.cs)
- [RocketLeagueReplayParser/PropertyDictionary.cs](RocketLeagueReplayParser/PropertyDictionary.cs)
- [RocketLeagueReplayParser/Serializers/PropertyListConverter.cs](RocketLeagueReplayParser/Serializers/PropertyListConverter.cs)
- [RocketLeagueReplayParser/TickMark.cs](RocketLeagueReplayParser/TickMark.cs)

</details>



## Purpose and Scope
This page details the implementation of replay header properties and replay-level metadata structures within `RocketLeagueReplayParser`. It covers how binary streams are parsed into strongly-typed `Property` instances, aggregated inside `PropertyDictionary` structures, and how auxiliary metadata collections such as levels, keyframes, tick marks, and debug strings are deserialized from the replay binary layout.

---

## 1. Property Architecture and Deserialization

The replay header contains a dictionary of properties that describe match settings, player configurations, and replay metadata. The core representation of a property is encapsulated in the `Property` class [RocketLeagueReplayParser/Property.cs:9-161]().

### Property Fields and Scalar Types
Each `Property` maintains metadata fields including `Name`, `Type`, `DataLength`, `ArrayIndex`, and a generic `Value` object [RocketLeagueReplayParser/Property.cs:11-18](). 

The `Property.Deserialize(BinaryReader br)` method reads a property name [RocketLeagueReplayParser/Property.cs:43](). If the name is `"None"`, deserialization of the property block terminates [RocketLeagueReplayParser/Property.cs:45-48](). Otherwise, it reads the property `Type` string [RocketLeagueReplayParser/Property.cs:50](), instantiates specialized subclasses (`ArrayProperty` or `StructProperty`) when appropriate [RocketLeagueReplayParser/Property.cs:53-64](), reads `DataLength` and `ArrayIndex` [RocketLeagueReplayParser/Property.cs:66-67](), and invokes `DeserializeValue(BinaryReader br)` [RocketLeagueReplayParser/Property.cs:69]().

```mermaid
graph TD
    A["BinaryReader"] -->|ReadString2| B["Property.Deserialize"]
    B -->|Name == 'None'| C["Return Sentinel Property"]
    B -->|Read Type, Length, Index| D{{"Property Type Dispatch"}}
    D -->|ArrayProperty| E["ArrayProperty.DeserializeValue"]
    D -->|StructProperty| F["StructProperty instantiation"]
    D -->|Scalar Types| G["Property.DeserializeValue"]
    G -->|IntProperty| H["ReadInt32"]
    G -->|StrProperty / NameProperty| I["ReadString2"]
    G -->|FloatProperty| J["ReadSingle"]
    G -->|ByteProperty| K["EnumPropertyValue.Deserialize"]
    G -->|BoolProperty| L["ReadByte"]
    G -->|QWordProperty| M["ReadInt64"]

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
```
*Sources: [RocketLeagueReplayParser/Property.cs:41-105]()*

### EnumPropertyValue for Byte Properties
Byte properties in Unreal Engine replays often represent enumeration states rather than raw numeric bytes. The `EnumPropertyValue` class parses an enumeration type string and value string [RocketLeagueReplayParser/EnumPropertyValue.cs:12-33](). If the type is `"None"`, an extra byte is consumed [RocketLeagueReplayParser/EnumPropertyValue.cs:24-27](); otherwise, the enum value string is read [RocketLeagueReplayParser/EnumPropertyValue.cs:30]().

### PropertyDictionary
Property collections are managed via `PropertyDictionary`, which inherits from `Dictionary<string, Property>` [RocketLeagueReplayParser/PropertyDictionary.cs:10-11](). The `PropertyDictionary.Deserialize(BinaryReader br)` method loops continuously, invoking `Property.Deserialize(br)` until a property with the name `"None"` is encountered [RocketLeagueReplayParser/PropertyDictionary.cs:12-25]().

```mermaid
graph TD
    A["PropertyDictionary.Deserialize"] -->|Call| B["Property.Deserialize"]
    B -->|Returns Property| C{{"prop.Name == 'None'?"}}
    C -->|No| D["Store in Dictionary pd[prop.Name]"]
    D --> A
    C -->|Yes| E["Return PropertyDictionary"]

    style A fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
```
*Sources: [RocketLeagueReplayParser/PropertyDictionary.cs:12-25](), [RocketLeagueReplayParser/Property.cs:41-72]()*

Sources: [RocketLeagueReplayParser/Property.cs:9-105](), [RocketLeagueReplayParser/PropertyDictionary.cs:10-25](), [RocketLeagueReplayParser/EnumPropertyValue.cs:12-33]()

---

## 2. Replay Metadata Collections

Beyond the property dictionary, the replay header and metadata sections include specific typed collections for levels, keyframes, tick marks, and debug strings.

### Levels
The `Level` class represents map names stored in the replay header [RocketLeagueReplayParser/Level.cs:10-12](). Deserialization reads a length-prefixed string via `bs.ReadString2()` [RocketLeagueReplayParser/Level.cs:14-19]().

### KeyFrames
Keyframes define temporal synchronization points within the replay stream, tracking playback time, frame number, and file stream position [RocketLeagueReplayParser/KeyFrame.cs:10-15](). The `KeyFrame.Deserialize(BinaryReader bs)` method reads a 32-bit float for `Time` followed by two 32-bit integers for `Frame` and `FilePosition` [RocketLeagueReplayParser/KeyFrame.cs:16-23]().

### TickMarks
Tick marks capture notable gameplay timeline markers (such as goals or round switches) [RocketLeagueReplayParser/TickMark.cs:10-14](). Deserialization reads a string `Type` and an integer `Frame` [RocketLeagueReplayParser/TickMark.cs:15-21]().

### DebugStrings
Debug strings record chat messages or console debug outputs embedded during recording [RocketLeagueReplayParser/DebugString.cs:10-15](). The `DebugString.Deserialize(BinaryReader br)` reads a `FrameNumber` (Int32), `Username` (string), and `Text` (string) [RocketLeagueReplayParser/DebugString.cs:16-23]().

```mermaid
graph TD
    sub:Metadata["Metadata Deserialization Subsystem"]
    sub:Metadata --> A["Level.Deserialize"] --> A1["bs.ReadString2 -> Name"]
    sub:Metadata --> B["KeyFrame.Deserialize"] --> B1["ReadSingle (Time) -> ReadInt32 (Frame, FilePosition)"]
    sub:Metadata --> C["TickMark.Deserialize"] --> C1["ReadString2 (Type) -> ReadInt32 (Frame)"]
    sub:Metadata --> D["DebugString.Deserialize"] --> D1["ReadInt32 (FrameNumber) -> ReadString2 (Username, Text)"]

    style sub:Metadata fill:none,stroke:#333,stroke-width:2px
    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
```
*Sources: [RocketLeagueReplayParser/Level.cs:14-19](), [RocketLeagueReplayParser/KeyFrame.cs:16-23](), [RocketLeagueReplayParser/TickMark.cs:15-21](), [RocketLeagueReplayParser/DebugString.cs:16-23]()*

Sources: [RocketLeagueReplayParser/Level.cs:10-25](), [RocketLeagueReplayParser/KeyFrame.cs:10-39](), [RocketLeagueReplayParser/TickMark.cs:10-37](), [RocketLeagueReplayParser/DebugString.cs:10-40]()

---

## 3. Serialization and Debug Representation

Each metadata and property class implements round-trip serialization methods (`Serialize()`) and debugging helpers (`ToDebugString()`).

- **Serialization**: `Property.Serialize()` writes out property name, type, data length, array index, and value bytes [RocketLeagueReplayParser/Property.cs:107-123](). `PropertyDictionary.Serialize()` iterates over stored values and serializes each entry consecutively [RocketLeagueReplayParser/PropertyDictionary.cs:27-37]().
- **Debug Formatting**: `Property.ToDebugString()` formats primitive properties and enum values into readable diagnostic strings [RocketLeagueReplayParser/Property.cs:24-39](). Similar `ToDebugString()` implementations exist on `KeyFrame` [RocketLeagueReplayParser/KeyFrame.cs:34-37]() and `TickMark` [RocketLeagueReplayParser/TickMark.cs:33-36]().

Sources: [RocketLeagueReplayParser/Property.cs:24-160](), [RocketLeagueReplayParser/PropertyDictionary.cs:27-37](), [RocketLeagueReplayParser/KeyFrame.cs:25-37](), [RocketLeagueReplayParser/TickMark.cs:23-36]()

---

# Page: Class Hierarchy: ClassIndex and ClassNetCache

# Class Hierarchy: ClassIndex and ClassNetCache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/ClassIndex.cs](RocketLeagueReplayParser/ClassIndex.cs)
- [RocketLeagueReplayParser/ClassNetCache.cs](RocketLeagueReplayParser/ClassNetCache.cs)
- [RocketLeagueReplayParser/ClassNetCacheProperty.cs](RocketLeagueReplayParser/ClassNetCacheProperty.cs)
- [RocketLeagueReplayParser/Level.cs](RocketLeagueReplayParser/Level.cs)
- [RocketLeagueReplayParser/Replay.cs](RocketLeagueReplayParser/Replay.cs)

</details>



The class hierarchy and network cache subsystem bridges the static class definitions stored in a replay file with the dynamic property replication system used during network stream decoding. Rocket League replays store a mapping of class names to integer indices (`ClassIndex`), followed by a hierarchical network cache registry (`ClassNetCache`) that defines which properties belong to which classes and how inheritance affects property ID resolution.

This page documents the data structures, binary layout parsing, parent-child tree construction, property inheritance traversal, and the heuristics used to resolve ambiguities and duplicate class definitions.

---

## Core Data Structures

The subsystem relies on three primary classes, accompanied by interface definitions for abstraction and testability:

* `ClassIndex`: Maps a string class name (e.g., `TAGame.Car_TA`) to a unique object index.
* `ClassNetCacheProperty`: Represents an individual replicated property associated with a class, tracking its name/object index and network property ID.
* `ClassNetCache`: Represents a node in the class inheritance tree, containing metadata (`ObjectIndex`, `ParentId`, `Id`), a collection of local properties, and references to parent and child nodes.

### Class Index Mapping
`ClassIndex` reads a string name and an integer index from the binary stream [RocketLeagueReplayParser/ClassIndex.cs:10-21]().

```csharp
public class ClassIndex
{
    public string Class { get; private set; }
    public Int32 Index { get; private set; }
    // ...
}
```
[RocketLeagueReplayParser/ClassIndex.cs:10-21]()

### Network Cache Property
`ClassNetCacheProperty` implements `IClassNetCacheProperty` and stores the object index (pointing into the global objects array) and the network property `Id` [RocketLeagueReplayParser/ClassNetCacheProperty.cs:10-28]().

```csharp
public class ClassNetCacheProperty : IClassNetCacheProperty
{
    public Int32 Index { get; private set; }
    public Int32 Id { get; private set; }
    // ...
}
```
[RocketLeagueReplayParser/ClassNetCacheProperty.cs:18-28]()

### Class Net Cache Node
`ClassNetCache` implements `IClassNetCache` and maintains the hierarchical relationships necessary to resolve properties inherited from parent classes [RocketLeagueReplayParser/ClassNetCache.cs:21-52]().

```csharp
public class ClassNetCache : IClassNetCache
{
    public Int32 ObjectIndex { get; private set;}
    public Int32 ParentId { get; private set;}
    public Int32 Id { get; private set;}
    public Int32 PropertiesLength { get; private set;}
    public IDictionary<int, IClassNetCacheProperty> Properties { get; private set; }
    public List<ClassNetCache> Children { get; private set; }

    public ClassNetCache Parent { get; set; }
    public bool Root;
    // ...
}
```
[RocketLeagueReplayParser/ClassNetCache.cs:21-32]()

Sources:
- `RocketLeagueReplayParser/ClassIndex.cs:10-21`
- `RocketLeagueReplayParser/ClassNetCache.cs:21-52`
- `RocketLeagueReplayParser/ClassNetCacheProperty.cs:10-28`

---

## Deserialization and Tree Construction

During `Replay.Deserialize`, the parser reads the raw array of `ClassIndex` entries and `ClassNetCache` nodes [RocketLeagueReplayParser/Replay.cs:123-136](). Because the `ClassNetCache` records are written flatly, the parser reconstructs the inheritance tree by iterating backwards through previously parsed nodes to match `ParentId` with `Id` [RocketLeagueReplayParser/Replay.cs:137-152]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ReplayBinaryStream"] --> B["ClassIndexCollection"]
        A --> C["ClassNetCacheFlatArray"]
        C --> D["ParentChildTreeReconstruction"]
        D --> E["InheritanceTreeRootNodes"]
    end

    subgraph "CodeEntitySpace"
        BinaryReader["BinaryReader"] --> ClassIndexDeserialize["ClassIndex.Deserialize()"]
        BinaryReader --> ClassNetCacheDeserialize["ClassNetCache.Deserialize()"]
        ClassNetCacheDeserialize --> WireParents["Replay.Deserialize() Parent Matching Loop"]
        WireParents --> SetRoot["ClassNetCache.Root = true"]
    end

    B -.-> ClassIndexDeserialize
    C -.-> ClassNetCacheDeserialize
    D -.-> WireParents
    E -.-> SetRoot
```
Sources:
- `RocketLeagueReplayParser/Replay.cs:123-152`
- `RocketLeagueReplayParser/ClassNetCache.cs:33-52`

---

## Property Resolution and Inheritance

Class properties are not entirely self-contained within a single `ClassNetCache` node. A child class inherits all replicated properties defined by its parent classes. `ClassNetCache` exposes this behavior via `AllProperties` (which traverses up the parent chain) and `GetProperty(int id)` [RocketLeagueReplayParser/ClassNetCache.cs:71-118]().

```csharp
public IClassNetCacheProperty GetProperty(int id)
{
    IClassNetCacheProperty property;
    if (Properties.TryGetValue(id, out property))
    {
        return property;
    }
    else if (Parent != null)
    {
        return Parent.GetProperty(id);
    }
    else
    {
        return null;
    }
}
```
[RocketLeagueReplayParser/ClassNetCache.cs:103-118]()

Similarly, `AllProperties` yields local properties first, followed by recursive yields from `Parent.AllProperties` [RocketLeagueReplayParser/ClassNetCache.cs:71-88]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Req["PropertyIDLookup"] --> Local["CheckLocalProperties"]
        Local --> Found{Exists?}
        Found -- Yes --> ReturnProp["ReturnProperty"]
        Found -- No --> CheckParent["TraverseToParentCache"]
        CheckParent --> RootReached{ParentNull?}
        RootReached -- No --> LocalParent["CheckParentProperties"]
        RootReached -- Yes --> ReturnNull["ReturnNull"]
    end

    subgraph "CodeEntitySpace"
        ReqCode["ClassNetCache.GetProperty(int id)"] --> TryGet["Properties.TryGetValue(id, out property)"]
        TryGet --> ParentCheck["Parent != null"]
        ParentCheck --> RecursiveCall["Parent.GetProperty(id)"]
    end

    Req -.-> ReqCode
    Local -.-> TryGet
    CheckParent -.-> ParentCheck
    CheckParent -.-> RecursiveCall
```
Sources:
- `RocketLeagueReplayParser/ClassNetCache.cs:71-118`

---

## Heuristics, Duplicate Classes, and Fixups

Replay files frequently contain ambiguous or malformed class hierarchies due to engine changes across game patches. For instance, multiple classes can share the same ID, or certain standard classes (such as `TAGame.PRI_TA`) may lack explicit parent linkages in specific replay versions [RocketLeagueReplayParser/Replay.cs:154-185]().

To combat this, `Replay.Deserialize` invokes duplicate class merging and manual parent fixups immediately after building the network cache tree [RocketLeagueReplayParser/ClassNetCache.cs] [RocketLeagueReplayParser/Replay.cs:159-164]():

```csharp
replay.MergeDuplicateClasses();

// 2016/02/10 patch replays have TAGame.PRI_TA classes with no parent. 
// Deserialization may have failed somehow, but for now manually fix it up.
replay.FixClassParent("ProjectX.PRI_X", "Engine.PlayerReplicationInfo");
replay.FixClassParent("TAGame.PRI_TA", "ProjectX.PRI_X");
```
[RocketLeagueReplayParser/Replay.cs:159-164]()

Common anomalies handled by this phase include:
* **Overlapping IDs**: Classes such as `Engine.TeamInfo`, `TAGame.CarComponent_TA`, and various dodge/jump components occasionally receive conflicting or duplicate IDs in older network stream caches [RocketLeagueReplayParser/Replay.cs:166-185]().
* **Missing Inheritance Links**: Replays generated during specific engine updates omit parent mappings for player replication info (`PRI_X`, `PRI_TA`), requiring explicit programmatic patch-ups.

Sources:
- `RocketLeagueReplayParser/Replay.cs:123-185`
- `RocketLeagueReplayParser/ClassNetCache.cs:1-148`

---

# Page: CRC Validation and Round-Trip Serialization

# CRC Validation and Round-Trip Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Tests/Crc32Tests.cs](RocketLeagueReplayParser.Tests/Crc32Tests.cs)
- [RocketLeagueReplayParser/Crc32.cs](RocketLeagueReplayParser/Crc32.cs)
- [RocketLeagueReplayParser/Replay.cs](RocketLeagueReplayParser/Replay.cs)

</details>



## Purpose and Scope

This page details the mechanisms used by `RocketLeagueReplayParser` to ensure data integrity through Cyclic Redundancy Check (CRC) validation and to reconstruct binary replay files via round-trip serialization. It covers the core `Crc32` lookup table implementation, the seed constants, the validation workflows utilized during parsing and testing, and how `Replay` components are serialized back into a byte stream.

Sources: 
- `RocketLeagueReplayParser/Crc32.cs`
- `RocketLeagueReplayParser/Replay.cs`
- `RocketLeagueReplayParser.Tests/Crc32Tests.cs`

---

## Crc32 Implementation and CRC_SEED

Rocket League replay files split data into discrete sections (specifically Part 1 and Part 2), each protected by a 32-bit CRC checksum. The parser implements a standard IEEE 802.3 CRC-32 algorithm via the static `Crc32` class [RocketLeagueReplayParser/Crc32.cs:9-92]().

The `Crc32` implementation relies on a precomputed 256-entry lookup table (`_crcTables`) containing polynomial values derived from the standard `0x04C11DB7` generator polynomial [RocketLeagueReplayParser/Crc32.cs:11-77]().

```mermaid
graph TD
    sub:CodeEntitySpace["Code Entity Space"]
    Start["Input Byte Array"] -->|Crc32.CalculateCrc| Init["Bitwise NOT Initial CRC"]
    Init --> Loop["Iterate Over Byte Range"]
    Loop --> Lookup["Fetch Polynomial from _crcTables"]
    Lookup --> Update["Shift and XOR Checksum"]
    Update --> Check{"More Bytes?"}
    Check -->|Yes| Loop
    Check -->|No| Final["Bitwise NOT Final Checksum"]
    Final --> End["Return UInt32 CRC"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Data flow of `Crc32.CalculateCrc`.*

Sources: 
- `RocketLeagueReplayParser/Crc32.cs`

---

## CRC Validation Workflow

Replay validation ensures that the file stream matches the declared lengths and checksums for Part 1 (the header and metadata properties) and Part 2 (levels, keyframes, network stream, debug strings, tick marks, and object/name tables). 

The `Crc32Tests` suite exercises this validation against real-world replay sources during NUnit test runs [RocketLeagueReplayParser.Tests/Crc32Tests.cs:14-20]().

```mermaid
graph TD
    sub:CodeEntitySpace["Code Entity Space"]
    Crc32Tests["Crc32Tests.ValidateReplayCrc"] -->|Calls| ReplayValidate["Replay.ValidateCrc"]
    ReplayValidate --> ReadPart1["Read Part 1 Length and CRC"]
    ReadPart1 --> CalcPart1["Crc32.CalculateCrc"]
    CalcPart1 --> CheckPart1{"Match Part 1 CRC?"}
    CheckPart1 -->|Yes| ReadPart2["Read Part 2 Length and CRC"]
    CheckPart1 -->|No| Fail["Return False"]
    ReadPart2 --> CalcPart2["Crc32.CalculateCrc"]
    CalcPart2 --> CheckPart2{"Match Part 2 CRC?"}
    CheckPart2 -->|Yes| Success["Return True"]
    CheckPart2 -->|No| Fail

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Validation workflow bridging test execution to `Replay` and `Crc32` methods.*

Sources: 
- `RocketLeagueReplayParser/Crc32.cs`
- `RocketLeagueReplayParser.Tests/Crc32Tests.cs`

---

## Replay Serialization and Round-Trip Structure

Round-trip serialization involves reversing the deserialization steps defined in `Replay.DeserializeHeader` and `Replay.Deserialize` [RocketLeagueReplayParser/Replay.cs:43-152](). When writing a replay back out to disk or a binary stream, the serializer must reconstruct:

1. **Part 1 Length and CRC**: The byte count and calculated CRC for the header segment (engine/licensee versions, net version, soccar string, and property dictionary).
2. **Header Properties**: Serialized via `PropertyDictionary` [RocketLeagueReplayParser/Replay.cs:58]().
3. **Part 2 Length and CRC**: The byte count and calculated CRC for the payload segment.
4. **Sub-Structures**: Levels, keyframes, the compressed network stream blob, debug strings, tick marks, package lists, object strings, name strings, class indexes, and class net caches.

Sources: 
- `RocketLeagueReplayParser/Replay.cs`

---

# Page: Network Stream Subsystem

# Network Stream Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/NetworkStream/ActorState.cs](RocketLeagueReplayParser/NetworkStream/ActorState.cs)
- [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs](RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs)
- [RocketLeagueReplayParser/NetworkStream/Frame.cs](RocketLeagueReplayParser/NetworkStream/Frame.cs)

</details>



The Network Stream Subsystem is responsible for decoding the compressed, bit-packed network payload found in Part 2 of a Rocket League replay file. This subsystem parses the raw byte stream into sequential game `Frame` structures, tracks individual actor lifecycles via `ActorState`, and resolves replicated property updates through `ActorStateProperty`.

For deeper technical details, explore the following child pages:
- [Bit-Level I/O: BitReader and BitWriter](#3.1) — Bit array manipulation, `ReadUInt32Max`, fixed compressed floats, string reading, and byte/bit extension helpers.
- [Frames and Actor Lifecycle](#3.2) — `Frame.Deserialize` loop, `ActorStateState` (New/Existing/Deleted), actor channels, and initial position/rotation tracking.
- [Actor State Properties](#3.3) — Property ID to name resolution and the dispatch switch for deserializing and serializing replicated properties.
- [Version Compatibility Handling](#3.4) — How `engineVersion`, `licenseeVersion`, `netVersion`, and `changelist` gate parsing branches across game patches.

---

## High-Level Architecture

The network stream architecture transitions data from raw compressed bytes into high-level game entities. The orchestrator reads individual bits through `BitReader`, bundles them into `Frame` objects, manages actor lifecycles using `ActorState`, and populates properties using `ActorStateProperty`.

```mermaid
graph TD
    CompressedStream[""Compressed Byte Stream""] --> BitReader[""BitReader (RocketLeagueReplayParser.NetworkStream.BitReader)""]
    BitReader --> FrameDeserialize[""Frame.Deserialize (RocketLeagueReplayParser.NetworkStream.Frame)""]
    FrameDeserialize --> ActorState[""ActorState (RocketLeagueReplayParser.NetworkStream.ActorState)""]
    ActorState --> ActorStateProperty[""ActorStateProperty (RocketLeagueReplayParser.NetworkStream.ActorStateProperty)""]
    
    subclass ActorStateClass ActorState
    subclass FrameDeserializeClass FrameDeserialize
```
*Sources: [RocketLeagueReplayParser/NetworkStream/Frame.cs:29-100](), [RocketLeagueReplayParser/NetworkStream/ActorState.cs:17-34](), [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-45]()*

---

## 3.1. Bit-Level I/O: BitReader and BitWriter

The foundation of the network stream parser relies on bit-level stream operations. Because Unreal Engine network packets pack data densely without byte-alignment boundaries, standard stream readers are insufficient. 

`BitReader` and `BitWriter` provide precise bit array manipulations, supporting operations such as reading arbitrary bit lengths, extracting variable-length integers via `ReadUInt32Max`, handling fixed-precision compressed floats, and decoding length-prefixed strings.

For detailed implementation specifics, see [Bit-Level I/O: BitReader and BitWriter](#3.1).

*Sources: [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:35-43]()*

---

## 3.2. Frames and Actor Lifecycle

Replays are recorded as a series of chronological snapshots called frames. Each `Frame` contains a timestamp, a delta time from the previous frame, and a collection of actor state modifications. 

The `Frame.Deserialize` method processes these frames by iterating through active actor updates until an end-of-frame marker is encountered [RocketLeagueReplayParser/NetworkStream/Frame.cs:58-85](). Actors move through three distinct lifecycle states represented by `ActorStateState`: `New`, `Existing`, and `Deleted` [RocketLeagueReplayParser/NetworkStream/ActorState.cs:10-15]().

For detailed implementation specifics, see [Frames and Actor Lifecycle](#3.2).

```mermaid
graph TD
    FrameLoop[""Frame.Deserialize""] --> ReadHeader[""Read Time and Delta""]
    ReadHeader --> ReadActors[""While Bit == true""]
    ReadActors --> ParseState[""ActorState.Deserialize""]
    ParseState --> CheckState{""ActorStateState""}
    CheckState -->|New| AddActive[""Add to existingActorStates dictionary""]
    CheckState -->|Existing| UpdateActive[""Update existingActorStates entry""]
    CheckState -->|Deleted| RemoveActive[""Remove from existingActorStates dictionary""]
```
*Sources: [RocketLeagueReplayParser/NetworkStream/Frame.cs:29-100](), [RocketLeagueReplayParser/NetworkStream/ActorState.cs:10-15]()*

---

## 3.3. Actor State Properties

When an actor is updated within a frame, it typically carries a set of replicated properties. `ActorStateProperty` maps numerical property IDs back to their human-readable property names using class network cache maps (`IClassNetCache`) [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:41-45]().

Properties are routed through a comprehensive dispatch switch that handles diverse data domains, including geometry and physics types (`RigidBodyState`), player identities, loadouts, camera settings, and gameplay events (such as demolitions and scoring).

For detailed implementation specifics, see [Actor State Properties](#3.3).

*Sources: [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-141]()*

---

## 3.4. Version Compatibility Handling

Rocket League has evolved across hundreds of game patches, resulting in engine updates, modified network serialization layouts, and changing property mappings. The network stream subsystem inspects metadata parameters—specifically `engineVersion`, `licenseeVersion`, `netVersion`, and `changelist`—to conditionally branch parsing logic where data structures have changed.

For detailed implementation specifics, see [Version Compatibility Handling](#3.4).

*Sources: [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-35](), [RocketLeagueReplayParser/NetworkStream/Frame.cs:29-30]()*

---

# Page: Bit-Level I/O: BitReader and BitWriter

# Bit-Level I/O: BitReader and BitWriter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/BitEnumerableExtensions.cs](RocketLeagueReplayParser/BitEnumerableExtensions.cs)
- [RocketLeagueReplayParser/BitReader.cs](RocketLeagueReplayParser/BitReader.cs)
- [RocketLeagueReplayParser/BitWriter.cs](RocketLeagueReplayParser/BitWriter.cs)
- [RocketLeagueReplayParser/ByteArrayExtensions.cs](RocketLeagueReplayParser/ByteArrayExtensions.cs)
- [RocketLeagueReplayParser/NetworkStream/ProductAttribute.cs](RocketLeagueReplayParser/NetworkStream/ProductAttribute.cs)
- [RocketLeagueReplayParser/StringExtension.cs](RocketLeagueReplayParser/StringExtension.cs)

</details>



## Purpose and Scope

The network stream and property serialization layers of Rocket League replays operate at the bit level rather than byte boundaries to optimize bandwidth and compact payload sizes. The `BitReader` and `BitWriter` classes provide the foundational machinery to navigate, read from, and write to arbitrary bit-offset streams [RocketLeagueReplayParser/BitReader.cs:10-12](), [RocketLeagueReplayParser/BitWriter.cs:10-175](). This section details bit array manipulation, variable-length integer parsing via `ReadUInt32Max`, fixed-range compressed float transformations, string deserialization/serialization, and byte/bit extension helpers.

Sources: [RocketLeagueReplayParser/BitReader.cs:10-12](), [RocketLeagueReplayParser/BitWriter.cs:10-175]()

---

## BitReader Architecture and Core Methods

`BitReader` wraps a `BitArray` instance initialized from raw byte arrays, boolean arrays, or binary string representations [RocketLeagueReplayParser/BitReader.cs:12-36](). It maintains a zero-based tracking property `Position` [RocketLeagueReplayParser/BitReader.cs:13]() which increments as individual bits or bit blocks are consumed.

```
graph TD
    InputData["Input byte[] or bool[]"] --> InitBitReader["BitReader constructor [BitReader.cs:15-23]"]
    InitBitReader --> WrapBitArray["BitArray _bits [BitReader.cs:12]"]
    WrapBitArray --> StreamOps["Stream Operations"]
    
    subgraph StreamOps
        StreamOps --> ReadBit["ReadBit [BitReader.cs:74-77]"]
        StreamOps --> PeekBit["PeekBit [BitReader.cs:69-72]"]
        StreamOps --> ReadBitsAsBytes["ReadBitsAsBytes [BitReader.cs:127-152]"]
        StreamOps --> ReadUInt32["ReadUInt32 [BitReader.cs:104-115]"]
        StreamOps --> ReadFloat["ReadFloat [BitReader.cs:171-175]"]
    end
```
Sources: [RocketLeagueReplayParser/BitReader.cs:12-175]()

Navigation and fundamental primitive reading methods include:
*   `Seek(int position)`: Validates that the target position lies within bounds (`0` to `_bits.Length - 1`) and updates `Position` [RocketLeagueReplayParser/BitReader.cs:38-46]().
*   `ReadBit()`: Returns the boolean value at the current `Position` and advances `Position` by `1` [RocketLeagueReplayParser/BitReader.cs:74-77]().
*   `PeekBit()`: Inspects the boolean value at `Position` without advancing the pointer [RocketLeagueReplayParser/BitReader.cs:69-72]().
*   `ReadBitsAsBytes(int numBits)`: Extracts up to `64` bits into a newly allocated `byte[]` buffer, packing bits from least to most significant per byte, and advances `Position` by `numBits` [RocketLeagueReplayParser/BitReader.cs:127-152]().
*   `ReadUInt32FromBits(int numBits)` / `ReadInt32FromBits(int numBits)`: Reads up to `32` bits into an unsigned or signed 32-bit integer [RocketLeagueReplayParser/BitReader.cs:154-169]().

Sources: [RocketLeagueReplayParser/BitReader.cs:38-169]()

---

## BitWriter Architecture and Core Methods

`BitWriter` provides symmetrical capabilities for serializing primitives and custom structures into a growing bit stream [RocketLeagueReplayParser/BitWriter.cs:10-175](). It dynamically resizes its internal `BitArray` capacity by doubling when bounds are exceeded [RocketLeagueReplayParser/BitWriter.cs:31-42]().

```
graph TD
    WriteCalls["Write Methods"] --> ResizeCheck["Capacity Check & Growth [BitWriter.cs:31-42]"]
    ResizeCheck --> StoreBit["Store in BitArray _bits [BitWriter.cs:44]"]
    StoreBit --> TrackPos["Advance Position [BitWriter.cs:44]"]
    
    subgraph WriteMethods
        WriteCalls --> WriteBool["Write bool [BitWriter.cs:29-45]"]
        WriteCalls --> WriteByte["Write byte [BitWriter.cs:47-54]"]
        WriteCalls --> WriteUInt32Max["Write(UInt32, UInt32) [BitWriter.cs:56-66]"]
        WriteCalls --> WriteFixedBitCount["WriteFixedBitCount [BitWriter.cs:84-97]"]
        WriteCalls --> WriteFloat["Write float [BitWriter.cs:99-102]"]
    end

    StoreBit --> GetBytes["GetBytes [BitWriter.cs:154-174]"]
```
Sources: [RocketLeagueReplayParser/BitWriter.cs:10-174]()

Core writing routines include:
*   `Write(bool value)`: Inserts a single bit and grows the internal `BitArray` if `Position >= _bits.Length` [RocketLeagueReplayParser/BitWriter.cs:29-45]().
*   `Write(byte value)`: Deconstructs a byte into its component bits and writes them sequentially [RocketLeagueReplayParser/BitWriter.cs:47-54]().
*   `WriteFixedBitCount(UInt32 value, int numBits)`: Validates that `value` fits within `numBits` and writes each bit position explicitly [RocketLeagueReplayParser/BitWriter.cs:84-97]().
*   `GetBytes()`: Packs the written bit array back into a standard byte array based on the final `Position` [RocketLeagueReplayParser/BitWriter.cs:154-174]().

Sources: [RocketLeagueReplayParser/BitWriter.cs:29-174]()

---

## Advanced Parsing and Compression Helpers

### ReadUInt32Max and Bounded Integers
When an integer's upper bound is known beforehand (e.g., array lengths or enum maximums), Unreal Engine streams use a variable bit-length encoding. `BitReader.ReadUInt32Max(Int32 maxValue)` calculates the required bit width via base-2 logarithms and reads bits conditionally until the accumulated value matches or approaches `maxValue` [RocketLeagueReplayParser/BitReader.cs:85-102](). `BitWriter.Write(UInt32 value, UInt32 maxValue)` mirrors this logic during serialization [RocketLeagueReplayParser/BitWriter.cs:56-66]().

Sources: [RocketLeagueReplayParser/BitReader.cs:85-102](), [RocketLeagueReplayParser/BitWriter.cs:56-66]()

### Fixed Compressed Floats
To minimize precision overhead for spatial coordinates and rotations, Rocket League employs fixed compressed floats.
*   `BitReader.ReadFixedCompressedFloat(Int32 maxValue, Int32 numBits)`: Unpacks a signed float value given a serialization bit depth and bounding maximum [RocketLeagueReplayParser/BitReader.cs:227-257]().
*   `BitWriter.WriteFixedCompressedFloat(float Value, Int32 MaxValue, Int32 NumBits)`: Scales, biases, and writes a float value into a compressed integer representation [RocketLeagueReplayParser/BitWriter.cs:123-152]().

Sources: [RocketLeagueReplayParser/BitReader.cs:227-257](), [RocketLeagueReplayParser/BitWriter.cs:123-152]()

### String Reading and Extension Helpers
Strings are prefixed with an integer length header. Positive lengths indicate ANSI strings (CodePage 1252), while negative lengths indicate UTF-16 Unicode strings [RocketLeagueReplayParser/BitReader.cs:206-225]().
*   `BitReader.ReadString(int? fixedLength)`: Reads string data based on the length header or an optional fixed size [RocketLeagueReplayParser/BitReader.cs:206-225]().
*   `BinaryReaderExtensions.ReadString2(this BinaryReader br)`: Mirrors `BitReader` string parsing for standard binary stream environments [RocketLeagueReplayParser/ByteArrayExtensions.cs:13-34]().
*   `StringExtension.Serialize(this string s)` / `Serialize(this string s, BitWriter bw)`: Converts strings into encoded byte arrays with proper null termination (single or double byte nulls depending on Unicode presence) [RocketLeagueReplayParser/StringExtension.cs:12-67]().
*   `BitEnumerableExtensions.ToBinaryString(this IEnumerable<bool> bits)`: Converts boolean bit sequences into readable '0' and '1' debug strings [RocketLeagueReplayParser/BitEnumerableExtensions.cs:10-21]().

Sources: [RocketLeagueReplayParser/BitReader.cs:206-225](), [RocketLeagueReplayParser/ByteArrayExtensions.cs:13-34](), [RocketLeagueReplayParser/StringExtension.cs:12-67](), [RocketLeagueReplayParser/BitEnumerableExtensions.cs:10-21]()

---

# Page: Frames and Actor Lifecycle

# Frames and Actor Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Console/App.config](RocketLeagueReplayParser.Console/App.config)
- [RocketLeagueReplayParser.Console/Program.cs](RocketLeagueReplayParser.Console/Program.cs)
- [RocketLeagueReplayParser/NetworkStream/ActiveActor.cs](RocketLeagueReplayParser/NetworkStream/ActiveActor.cs)
- [RocketLeagueReplayParser/NetworkStream/ActorState.cs](RocketLeagueReplayParser/NetworkStream/ActorState.cs)
- [RocketLeagueReplayParser/NetworkStream/Frame.cs](RocketLeagueReplayParser/NetworkStream/Frame.cs)

</details>



## Purpose and Scope

This page documents the network stream processing logic responsible for decoding compressed replay binary data into discrete `Frame` objects and managing the lifecycle of replicated network actors via `ActorState`. This subsystem handles temporal progression (frame timestamps and deltas), channel tracking (`ActorStateState`), class resolution (`ObjectNameToClassNetCache`), and spatial initialization (`Position` and `Rotation`).

Sources: `RocketLeagueReplayParser/NetworkStream/Frame.cs:1-172`(), `RocketLeagueReplayParser/NetworkStream/ActorState.cs:1-125`()

---

## The `Frame.Deserialize` Loop

The core execution loop for parsing individual frames from the network stream is handled by `Frame.Deserialize` [RocketLeagueReplayParser/NetworkStream/Frame.cs:29-100](). It reads frame-level timing data, validates timestamps, and iteratively decodes active actor updates until the stream indicates no further actor states remain for the current frame.

### Execution Steps
1. **Position Tracking**: Records the starting bit stream position via `br.Position` [RocketLeagueReplayParser/NetworkStream/Frame.cs:34]().
2. **Timing Extraction**: Reads the absolute frame time (`Time`) and delta time (`Delta`) using `br.ReadFloat()` [RocketLeagueReplayParser/NetworkStream/Frame.cs:36-37]().
3. **Sanity Validation**: Checks for negative or excessively small suspicious time/delta values, throwing an exception or marking the frame as failed in `DEBUG` mode [RocketLeagueReplayParser/NetworkStream/Frame.cs:40-51]().
4. **Actor Loop**: Evaluates `br.ReadBit()` [RocketLeagueReplayParser/NetworkStream/Frame.cs:58](). While true, it invokes `ActorState.Deserialize` [RocketLeagueReplayParser/NetworkStream/Frame.cs:60]() to read the next actor update.
5. **Channel Dictionary Maintenance**: Updates the `existingActorStates` dictionary based on whether the actor was spawned (`New`), updated (`Existing`), or torn down (`Deleted`) [RocketLeagueReplayParser/NetworkStream/Frame.cs:62-74]().
6. **Active Actor Validation**: Calls `ValidateActorState` to ensure any referenced `ActiveActor` IDs exist within `existingActorStates` [RocketLeagueReplayParser/NetworkStream/Frame.cs:78](), [RocketLeagueReplayParser/NetworkStream/Frame.cs:102-117]().

```mermaid
title "Frame Deserialization Control Flow"
graph TD
    Start["Frame.Deserialize"] --> ReadTime["br.ReadFloat (Time, Delta)"]
    ReadTime --> CheckTime{"Time/Delta Valid?"}
    CheckTime -- "No" --> ThrowError["Throw Exception / Mark Failed"]
    CheckTime -- "Yes" --> LoopCheck{"br.ReadBit() == true?"}
    LoopCheck -- "Yes" --> DeserializeActor["ActorState.Deserialize"]
    DeserializeActor --> UpdateDict["Update existingActorStates Dictionary"]
    UpdateDict --> Validate["ValidateActorState"]
    Validate --> LoopCheck
    LoopCheck -- "No" --> CaptureRaw["Capture Raw Debug Bits"]
    CaptureRaw --> End["Return Frame"]
```
Sources: `RocketLeagueReplayParser/NetworkStream/Frame.cs:29-117`()

---

## Actor Lifecycle States (`ActorStateState`)

Actors in the Rocket League network stream transition through distinct lifecycle states represented by the `ActorStateState` enumeration [RocketLeagueReplayParser/NetworkStream/ActorState.cs:10-15](). These states dictate how the parser and downstream consumers manage actor channels.

```csharp
public enum ActorStateState 
{
    Deleted,
    New,
    Existing
}
```

### State Behaviors
* **`New`**: Indicates that a new actor channel is being opened and initialized. The parser reads class mappings, initial net indices, and spawn parameters. The resulting `ActorState` is added to the `existingActorStates` collection [RocketLeagueReplayParser/NetworkStream/Frame.cs:66-69]().
* **`Existing`**: Represents an update to an already active actor channel. Properties changing in this frame are deserialized and merged into the existing `ActorState`.
* **`Deleted`**: Signals that an actor channel is closing and the entity is being destroyed. The actor ID is removed from `existingActorStates` [RocketLeagueReplayParser/NetworkStream/Frame.cs:71-74]().

```mermaid
title "Actor State Lifecycle"
graph TD
    BitCheck["br.ReadBit()"] --> ReadState["ActorState.Deserialize"]
    ReadState --> StateEval{"ActorState.State"}
    StateEval -- "ActorStateState.New" --> AddDict["Add to existingActorStates"]
    StateEval -- "ActorStateState.Existing" --> KeepDict["Keep/Update in existingActorStates"]
    StateEval -- "ActorStateState.Deleted" --> RemoveDict["Remove from existingActorStates"]
    AddDict --> FrameList["Add to Frame.ActorStates"]
    KeepDict --> FrameList
    RemoveDict --> FrameList
```
Sources: `RocketLeagueReplayParser/NetworkStream/ActorState.cs:10-15](), [RocketLeagueReplayParser/NetworkStream/Frame.cs:58-76`()

---

## Class Resolution and Initial Transforms

When an actor is instantiated or updated, the parser must associate it with the correct network cache definition (`ClassNetCache`) and parse initial spatial data such as coordinates and rotation.

### Class Mapping (`ObjectNameToClassNetCache`)
The method `ActorState.ObjectNameToClassNetCache` inspects object and archetype names (e.g., `Archetypes.Car.Car_Default`, `Archetypes.Ball.Ball_Default`) and maps them to their corresponding network replication classes like `TAGame.Car_TA` or `TAGame.Ball_TA` [RocketLeagueReplayParser/NetworkStream/ActorState.cs:46-125]().

### Spatial Properties
`ActorState` maintains parsed spatial components:
* `Position`: A `Vector3D` representing 3D coordinates in the game world [RocketLeagueReplayParser/NetworkStream/ActorState.cs:31]().
* `Rotation`: A `Rotator` representing pitch, yaw, and roll orientation [RocketLeagueReplayParser/NetworkStream/ActorState.cs:32]().
* `Properties`: A dictionary mapping property IDs (`UInt32`) to `ActorStateProperty` instances containing replicated attribute values [RocketLeagueReplayParser/NetworkStream/ActorState.cs:34]().

Sources: `RocketLeagueReplayParser/NetworkStream/ActorState.cs:31-125`()

---

# Page: Actor State Properties

# Actor State Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/NetworkStream/ActorStateListProperty.cs](RocketLeagueReplayParser/NetworkStream/ActorStateListProperty.cs)
- [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs](RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs)
- [RocketLeagueReplayParser/NetworkStream/AppliedDamage.cs](RocketLeagueReplayParser/NetworkStream/AppliedDamage.cs)
- [RocketLeagueReplayParser/NetworkStream/DamageState.cs](RocketLeagueReplayParser/NetworkStream/DamageState.cs)
- [RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs](RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs)

</details>



The purpose of this page is to document how replicated actor properties are identified, resolved, and dispatched during network stream deserialization and serialization. Within the Rocket League replay parsing architecture, `ActorStateProperty` acts as the primary container and dispatcher for per-frame actor property updates.

---

## Property ID Resolution and Dispatch Mechanism

When processing actor updates within a frame, property values are transmitted compactly using property IDs rather than full string names. The `ActorStateProperty.Deserialize` method resolves these IDs into meaningful property names by querying the class network cache (`IClassNetCache`) and mapping them through the global object index-to-name table [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-45]().

Once the property name is determined, a large switch statement handles the deserialization of the underlying data structure based on the property's specific type (e.g., rigid body states, active actors, strings, numbers, or custom objects) [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:48-141](). When multiple updates for the same property occur within a single context, `ActorStateListProperty` manages collection-based storage [RocketLeagueReplayParser/NetworkStream/ActorStateListProperty.cs:9-41]().

```mermaid
title "Property Resolution and Dispatch Flow"
graph TD
    A["BitReader"] -->|ReadUInt32Max| B["ActorStateProperty.Deserialize"]
    B -->|GetProperty| C["IClassNetCache"]
    C -->|objectIndexToName lookup| D["PropertyName Resolution"]
    D -->|Switch Statement Dispatch| E["Data Deserialization"]
```
Sources: `[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-141]()`, `[RocketLeagueReplayParser/NetworkStream/ActorStateListProperty.cs:9-41]()`

---

## Sub-Topics and Child Pages

Replicated properties span a wide variety of domains, ranging from raw physics vectors to complex player loadouts and gameplay events. The following child pages provide detailed breakdowns of these structures:

- **Geometry and Physics Types** — Covers spatial and physical representations such as `Vector3D`, `FixedPointVector3D`, `Rotator`, `Quaternion`, `RigidBodyState`, `WeldedInfo`, and `ImpulseData`. For details, see [Geometry and Physics Types](#3.3.1).
- **Player Identity, Loadouts and Camera** — Covers user identification (`UniqueId` variants), party leadership, client loadouts, product attributes, camera configurations, titles, club colors, reservations, and private match settings. For details, see [Player Identity, Loadouts and Camera](#3.3.2).
- **Gameplay Event Types** — Covers dynamic occurrences such as demolition variants, explosion parameters, pickups, boosts, stat events, damage states, team paints, music stingers, and logo data. For details, see [Gameplay Event Types](#3.3.3).

```mermaid
title "Replicated Property Subsystem Architecture"
graph TD
    subgraph "Network Stream Namespace"
        ASP["ActorStateProperty.cs"]
        ASLP["ActorStateListProperty.cs"]
        DS["DamageState.cs"]
        AD["AppliedDamage.cs"]
    end
    subgraph "Serializers Namespace"
        ASJC["ActorStateJsonConverter.cs"]
    end
    ASP -->|Inherits / Extends| ASLP
    ASP -->|Deserializes Payload| DS
    ASP -->|Deserializes Payload| AD
    ASP -.->|Converted by| ASJC
```
Sources: `[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:1-141]()`, `[RocketLeagueReplayParser/NetworkStream/ActorStateListProperty.cs:9-41]()`, `[RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs:11-88]()`

---

## JSON Serialization of Actor States

To expose actor state properties through the serialization pipeline, `ActorStateJsonConverter` transforms internal actor state representations into JSON format [RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs:11-88](). It manages raw, minimal, and verbose output flags, translating numeric type IDs and class IDs back into human-readable strings using the replay's object name table.

Sources: `[RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs:11-88]()`

---

# Page: Geometry and Physics Types

# Geometry and Physics Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs](RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs)
- [RocketLeagueReplayParser/NetworkStream/ImpulseData.cs](RocketLeagueReplayParser/NetworkStream/ImpulseData.cs)
- [RocketLeagueReplayParser/NetworkStream/Quaternion.cs](RocketLeagueReplayParser/NetworkStream/Quaternion.cs)
- [RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs](RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs)
- [RocketLeagueReplayParser/NetworkStream/Rotator.cs](RocketLeagueReplayParser/NetworkStream/Rotator.cs)
- [RocketLeagueReplayParser/NetworkStream/Vector3D.cs](RocketLeagueReplayParser/NetworkStream/Vector3D.cs)
- [RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs](RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs)

</details>



## Purpose and Scope
This page details the implementation of geometry and physics data structures used within the network stream subsystem of `RocketLeagueReplayParser`. These classes decode and encode spatial data, object orientations, and rigid-body physical states replicated across network frames. Specifically, this covers `IVector3D`, `Vector3D`, `FixedPointVector3D`, `Rotator`, `Quaternion`, `RigidBodyState`, `WeldedInfo`, and `ImpulseData`.

---

## Vector Representations (`IVector3D`, `Vector3D`, `FixedPointVector3D`)

Spatial positions and velocities are represented via vector structures that support Unreal Engine's compressed integer bit-packing schemes depending on the replay's network version (`netVersion`).

- **`IVector3D` Interface**: Defines the contract for 3D coordinates (`X`, `Y`, `Z`) and bit stream serialization [`RocketLeagueReplayParser/NetworkStream/Vector3D.cs:9-16`]().
- **`Vector3D`**: Implements compressed vector serialization. Depending on whether `netVersion` is greater than or equal to 7, it reads up to 22 or 20 bits for the magnitude exponent (`NumBits`), followed by signed bit offsets (`DX`, `DY`, `DZ`) [`RocketLeagueReplayParser/NetworkStream/Vector3D.cs:29-70`](). It also supports fixed-point compressed float deserialization via `DeserializeFixed` [`RocketLeagueReplayParser/NetworkStream/Vector3D.cs:111-120`]().
- **`FixedPointVector3D`**: Wraps `Vector3D` and scales down the deserialized integer vector components by a factor of 100 for network versions $\ge 5$ [`RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs:10-28`]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    IVec["IVector3D"]
    Vec["Vector3D"]
    FPVec["FixedPointVector3D"]
    
    IVec -->|implemented by| Vec
    IVec -->|implemented by| FPVec
    FPVec -->|wraps| Vec
    
    subsources["Sources"]
    S1["RocketLeagueReplayParser/NetworkStream/Vector3D.cs:9-137"]
    S2["RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs:10-40"]
```
Sources: `RocketLeagueReplayParser/NetworkStream/Vector3D.cs:9-137`, `RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs:10-40`

---

## Rotations and Orientations (`Rotator`, `Quaternion`)

Actor orientations in Rocket League replays use either traditional Euler angles (`Rotator`) or compressed quaternions (`Quaternion`), depending on engine version and data requirements.

- **`Rotator`**: Represents `Pitch`, `Yaw`, and `Roll` as angles. Each axis is conditionally serialized based on a flag bit (`br.ReadBit()`) and compressed into a single byte (`AxisToByte` / `ByteToAxis`) representing a fraction of 360 degrees [`RocketLeagueReplayParser/NetworkStream/Rotator.cs:9-48`]().
- **`Quaternion`**: Represents higher-precision 3D rotations using four components (`X`, `Y`, `Z`, `W`) compressed into 18 bits (`NUM_BITS`) per component [RocketLeagueReplayParser/NetworkStream/Quaternion.cs:10-17](). The largest component index is stored in 2 bits, and the missing component is mathematically reconstructed using $\sqrt{1.0 - X^2 - Y^2 - Z^2}$ [`RocketLeagueReplayParser/NetworkStream/Quaternion.cs:54-75`]().

```mermaid
graph TD
    Rot["Rotator (Pitch, Yaw, Roll)"] -->|Byte Conversion| ByteRep["Byte Axis Representation"]
    Quat["Quaternion (X, Y, Z, W)"] -->|2-bit Component Index| CompSelect["Largest Component Selection"]
    CompSelect -->|18-bit Compression| BitPacking["BitReader / BitWriter"]
    Quat -->|Square Root Reconstruction| MissingComp["Reconstructed Missing Component"]
```
Sources: `RocketLeagueReplayParser/NetworkStream/Rotator.cs:9-78`, `RocketLeagueReplayParser/NetworkStream/Quaternion.cs:10-133`

---

## Composite Physics Structures (`RigidBodyState`, `WeldedInfo`, `ImpulseData`)

Composite physics types aggregate positions, rotations, velocities, and auxiliary impulse metrics for actors experiencing physics simulation (such as the ball or cars).

- **`RigidBodyState`**: Encapsulates physical properties of an actor. Contains a `Sleeping` boolean flag, a `Position` (`FixedPointVector3D` if `netVersion >= 5`, otherwise `Vector3D`) [RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:25-32](), a `Rotation` (`Quaternion` if `netVersion >= 7`, otherwise fixed `Vector3D`) [RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:34-41](), and optional `LinearVelocity` and `AngularVelocity` vectors if the actor is active (`!Sleeping`) [RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:43-47]().
- **`WeldedInfo`**: Tracks attachment or welding data between parent and child actors, holding an `Active` flag, `ActorId`, positional `Offset` (`Vector3D`), `Mass`, and `Rotation` (`Rotator`) [RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs:9-27]().
- **`ImpulseData`**: Records instantaneous physical impulse events via a `CompressedRotation` integer and an `ImpulseSpeed` float [RocketLeagueReplayParser/NetworkStream/ImpulseData.cs:7-18]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    RBS["RigidBodyState"]
    WI["WeldedInfo"]
    ID["ImpulseData"]
    
    RBS -->|contains| Pos["IVector3D Position"]
    RBS -->|contains| Rot["object Rotation (Quaternion or Vector3D)"]
    RBS -->|contains| Vel["Vector3D Linear/Angular Velocity"]
    
    WI -->|contains| Off["Vector3D Offset"]
    WI -->|contains| WRot["Rotator Rotation"]
    
    subsources["Sources"]
    S1["RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:9-81"]
    S2["RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs:9-38"]
    S3["RocketLeagueReplayParser/NetworkStream/ImpulseData.cs:7-31"]
```
Sources: `RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:9-81`, `RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs:9-38`, `RocketLeagueReplayParser/NetworkStream/ImpulseData.cs:7-31`

---

## Natural Language to Code Entity Mapping

The following diagram bridges domain-level physics concepts to their concrete C# class implementations within the codebase.

```mermaid
graph LR
    subdomain["Natural Language Concepts"]
    code["Code Entity Space"]
    
    subdomain -->| "3D Position Vector" | V["Vector3D / FixedPointVector3D"]
    subdomain -->| "Euler Orientation" | R["Rotator"]
    subdomain -->| "Compressed Quaternion" | Q["Quaternion"]
    subdomain -->| "Actor Physics State" | RBS["RigidBodyState"]
    subdomain -->| "Attached Actor Joint" | WI["WeldedInfo"]
    subdomain -->| "Impact Force Data" | ID["ImpulseData"]
    
    V --> VFile["RocketLeagueReplayParser/NetworkStream/Vector3D.cs"]
    R --> RFile["RocketLeagueReplayParser/NetworkStream/Rotator.cs"]
    Q --> QFile["RocketLeagueReplayParser/NetworkStream/Quaternion.cs"]
    RBS --> RBSFile["RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs"]
    WI --> WIFile["RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs"]
    ID --> IDFile["RocketLeagueReplayParser/NetworkStream/ImpulseData.cs"]
```
Sources: `RocketLeagueReplayParser/NetworkStream/Vector3D.cs:9-137`, `RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs:10-40`, `RocketLeagueReplayParser/NetworkStream/Rotator.cs:9-78`, `RocketLeagueReplayParser/NetworkStream/Quaternion.cs:10-133`, `RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:9-81`, `RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs:9-38`, `RocketLeagueReplayParser/NetworkStream/ImpulseData.cs:7-31`

---

# Page: Player Identity, Loadouts and Camera

# Player Identity, Loadouts and Camera

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs](RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs)
- [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs](RocketLeagueReplayParser/NetworkStream/CameraSettings.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs)
- [RocketLeagueReplayParser/NetworkStream/ClubColors.cs](RocketLeagueReplayParser/NetworkStream/ClubColors.cs)
- [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs](RocketLeagueReplayParser/NetworkStream/PartyLeader.cs)
- [RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs](RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs)
- [RocketLeagueReplayParser/NetworkStream/Reservation.cs](RocketLeagueReplayParser/NetworkStream/Reservation.cs)
- [RocketLeagueReplayParser/NetworkStream/Title.cs](RocketLeagueReplayParser/NetworkStream/Title.cs)
- [RocketLeagueReplayParser/NetworkStream/UniqueId.cs](RocketLeagueReplayParser/NetworkStream/UniqueId.cs)

</details>



## Purpose and Scope
This page documents the technical implementation of player identity tracking, platform variants, party leadership, lobby reservations, camera configuration profiles, client cosmetic loadouts (both offline and online product attributes), and descriptive player elements (titles and club colors) within the `RocketLeagueReplayParser.NetworkStream` namespace. These components represent replicated actor property payloads transmitted across the network stream and unpacked during replay frame analysis.

Sources:
- `RocketLeagueReplayParser/NetworkStream/UniqueId.cs` [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:1-203]()
- `RocketLeagueReplayParser/NetworkStream/CameraSettings.cs` [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:1-89]()
- `RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:1-127]()

---

## Player Identity and Platform Variants

Player identity across cross-play platforms is handled by the base class `UniqueId` and platform-specific subclasses such as `SteamId` and `Ps4Id`. The parser evaluates the platform type byte and parses the underlying byte array according to platform specifications and network protocol version flags (`licenseeVersion`, `netVersion`).

### UniqueId and Subclasses
`UniqueId` defines a `UniqueIdType` enumeration supporting Steam, PS4, PS3, Xbox, Switch, Psynet, and Epic platforms [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:10-12]:

| Platform Enum | Byte Value | ID Length / Format |
| :--- | :--- | :--- |
| `Steam` | `1` | 8 bytes (`Int64` representation) [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,40-43]() |
| `PS4` | `2` | 32 or 40 bytes depending on `netVersion >= 1` [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,44-54]() |
| `Xbox` | `4` | 8 bytes [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,70-73]() |
| `Switch` | `6` | 32 bytes [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,74-77]() |
| `Psynet` | `7` | 8 bytes (`netVersion >= 10`) or 32 bytes (`netVersion < 10`) [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,78-88]() |
| `Epic` | `11` | 4-byte length prefix followed by variable length payload [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,89-99]() |

The `PartyLeader` class inherits from `UniqueId` and customizes serialization when the party leader type is present or unassigned (`UniqueIdType.Unknown`) [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs:10-36]().

### Lobby Reservation (`Reservation`)
The `Reservation` struct manages match slot reservations for joining players. It deserializes a 3-bit unknown value, a `UniqueId`, an optional `PlayerName` string (omitted if `UniqueIdType.Unknown`), and a reservation status byte which shifts bit width based on `engineVersion` and `licenseeVersion` thresholds [RocketLeagueReplayParser/NetworkStream/Reservation.cs:9-47]().

```mermaid
graph TD
    BitReader["BitReader"] -->|ReadByte| UniqueId_Deserialize["UniqueId.Deserialize"]
    UniqueId_Deserialize -->|Branch on Type| PlatformMatch{{"Platform Type"}}
    PlatformMatch -->|Steam| SteamRead["ReadBytes(8) -> SteamId"]
    PlatformMatch -->|PS4| Ps4Read["ReadBytes(32/40) -> Ps4Id"]
    PlatformMatch -->|Epic| EpicRead["ReadLength + ReadBytes(33)"]
    PlatformMatch -->|Other| StandardRead["Read Platform Specific Bytes"]
    
    UniqueId_Deserialize --> ReadPlayerNumber["ReadPlayerNumber (byte)"]
    ReadPlayerNumber --> PartyLeaderCheck["PartyLeader.Deserialize"]
    PartyLeaderCheck --> ReservationParse["Reservation.Deserialize"]
```
*Figure 1: Natural Language to Code Space mapping for Player Identity and Reservation parsing.*

Sources:
- `RocketLeagueReplayParser/NetworkStream/UniqueId.cs` [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:1-203]()
- `RocketLeagueReplayParser/NetworkStream/PartyLeader.cs` [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs:1-37]()
- `RocketLeagueReplayParser/NetworkStream/Reservation.cs` [RocketLeagueReplayParser/NetworkStream/Reservation.cs:1-76]()

---

## Camera Configuration (`CameraSettings`)

Replicated camera properties (`TAGame.PRI_TA:CameraSettings`) capture player-specific camera adjustments. The `CameraSettings` class decodes standard floating-point properties and engine-version-gated fields [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:9-30]().

### Properties and Version Gates
* **Base Floats**: `FieldOfView`, `Height`, `Pitch`, `Distance`, `Stiffness`, `SwivelSpeed` (always read) [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:35-40]().
* **Transition Speed**: Read if `engineVersion >= 868 && licenseeVersion >= 20` [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:42-45]().
* **Extended Settings**: `AccelerationRate`, `DecelerationRate`, `FreeLookSpeed`, `UnconstrainRotation` (bool), and `FreeLookSmoothing` (bool) are read when `HasExtendedSettings` evaluates true (`engineVersion >= 868 && licenseeVersion >= 34`) [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:26-29,47-54]().

Unit tests validate these properties against plausible range boundaries (e.g., FOV between 60 and 110, Stiffness between 0 and 1) [RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs:17-45]().

Sources:
- `RocketLeagueReplayParser/NetworkStream/CameraSettings.cs` [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:1-89]()
- `RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs` [RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs:1-72]()

---

## Customization and Loadouts

Loadout information describes the cosmetic items equipped on a vehicle. The parser maintains distinctions between offline client loadouts (`ClientLoadout` / `ClientLoadouts`) and server-transmitted online loadouts containing product attribute lists (`ClientLoadoutOnline` / `ClientLoadoutsOnline`) [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:9](), [RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs:9](), [RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs:9](), [RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs:9]().

### `ClientLoadout` Version Evolution
The loadout deserializer reads a version byte (`Version`) which controls the presence of product ID fields [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:11,37-41]():
* **Base IDs**: `BodyProductId`, `SkinProductId`, `WheelProductId`, `BoostProductId`, `AntennaProductId`, `HatProductId`, `Unknown2` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:15-22,42-48]().
* **Version > 10**: Reads `Unknown3` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:50-53]().
* **Version >= 16**: Reads `EngineAudioProductId`, `TrailProductId`, `GoalExplosionProductId` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:55-60]().
* **Version >= 17**: Reads `BannerProductId` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:62-65]().
* **Version >= 19**: Reads `Unknown4` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:67-70]().
* **Version >= 22**: Reads `Unknown5`, `Unknown6`, `Unknown7` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:72-77]().

`ClientLoadouts` wraps two instances of `ClientLoadout` corresponding to team assignments (Loadout1 and Loadout2) [RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs:9-20](). Similarly, `ClientLoadoutsOnline` wraps two `ClientLoadoutOnline` objects accompanied by two terminating bits (`Unknown1` and `Unknown2`) [RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs:9-30]().

```mermaid
graph TD
    ActorStateProp["ActorState Property Payload"] -->|Match PropertyName| LoadoutBranch{{"Property Type"}}
    LoadoutBranch -->|ClientLoadouts| ClientLoadouts_Deser["ClientLoadouts.Deserialize"]
    ClientLoadouts_Deser --> Loadout1["ClientLoadout.Deserialize (Team 1)"]
    ClientLoadouts_Deser --> Loadout2["ClientLoadout.Deserialize (Team 2)"]
    
    Loadout1 --> CheckVersion{{"Version Byte"}}
    CheckVersion -->|V >= 16| ReadAudioTrailExplosion["Read EngineAudio, Trail, GoalExplosion IDs"]
    CheckVersion -->|V >= 17| ReadBanner["Read BannerProductId"]
    CheckVersion -->|V >= 22| ReadExtended["Read Unknown5, 6, 7"]

    LoadoutBranch -->|ClientLoadoutsOnline| CloDeser["ClientLoadoutsOnline.Deserialize"]
    CloDeser --> Clo1["ClientLoadoutOnline (List of Lists)"]
    Clo1 --> ProdAttr["ProductAttribute.Deserialize"]
```
*Figure 2: Natural Language to Code Space mapping for Loadouts and Product Attribute decoding.*

Sources:
- `RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:1-127]()
- `RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs:1-28]()
- `RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs:1-47]()
- `RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs:1-41]()

---

## Cosmetics, Titles, and Club Information

Additional replicated structures define display titles, statistic titles, and club color pairings.

### `Title` and `RepStatTitle`
* **`Title`**: Parses an alignment of indicator bits and 32-bit integer fields representing player titles earned or equipped in competitive modes [RocketLeagueReplayParser/NetworkStream/Title.cs:9-34]().
* **`RepStatTitle`**: Combines a boolean flag, a `Name` string, an `ObjectTarget` reference, and a 32-bit metric value (`Value`) [RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs:7-23]().

### `ClubColors`
The `ClubColors` class parses club-associated primary and secondary paint settings when club matches are active:
```csharp
cc.Unknown1 = br.ReadBit();
cc.Unknown2 = br.ReadByte();
cc.Unknown3 = br.ReadBit();
cc.Unknown4 = br.ReadByte();
```
[RocketLeagueReplayParser/NetworkStream/ClubColors.cs:16-24]()

Sources:
- `RocketLeagueReplayParser/NetworkStream/Title.cs` [RocketLeagueReplayParser/NetworkStream/Title.cs:1-48]()
- `RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs` [RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs:1-33]()
- `RocketLeagueReplayParser/NetworkStream/ClubColors.cs` [RocketLeagueReplayParser/NetworkStream/ClubColors.cs:1-34]()

---

# Page: Gameplay Event Types

# Gameplay Event Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/NetworkStream/LogoData.cs](RocketLeagueReplayParser/NetworkStream/LogoData.cs)
- [RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs](RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs)
- [RocketLeagueReplayParser/NetworkStream/ObjectTarget.cs](RocketLeagueReplayParser/NetworkStream/ObjectTarget.cs)
- [RocketLeagueReplayParser/NetworkStream/PickupInfo.cs](RocketLeagueReplayParser/NetworkStream/PickupInfo.cs)
- [RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs](RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedBoost.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedBoost.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishExtended.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishExtended.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs)
- [RocketLeagueReplayParser/NetworkStream/TeamPaint.cs](RocketLeagueReplayParser/NetworkStream/TeamPaint.cs)

</details>



## Overview

The gameplay event subsystem handles the deserialization and serialization of structured data payloads transmitted across the Rocket League network stream for distinct in-game occurrences. These include car demolitions, explosion details, boost pickups, item collections, stat events, team paint configurations, and private match settings. Each gameplay event type provides dedicated static `Deserialize` and instance `Serialize` methods operating on a `BitReader` or `BitWriter` stream, frequently incorporating version-dependent positional vectors and actor references.

---

## 1. Demolish Variants

Car demolitions in Rocket League involve complex interactions between an attacker and a victim, along with velocity vectors and custom visual effects. The parser models these through several classes sharing a common inheritance and composition structure.

`ReplicatedDemolish` manages the core attacker and victim entities alongside their respective velocities. It is deserialized using `ReplicatedDemolish.Deserialize` [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs:16-23]() and serialized via `ReplicatedDemolish.Serialize` [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs:33-39](). 

Variants extend or wrap this base payload:
- `ReplicatedDemolishCustomFx` appends custom FX flags and an integer identifier before invoking base demolition deserialization [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs:15-24]().
- `ReplicatedDemolishGoalExplosion` handles specialized goal explosion demolitions, tracking goal explosion owner flags, attacker/victim actor IDs, and velocities [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs:18-32]().
- `ReplicatedDemolishExtended` builds upon standard demolition telemetry for extended patch variations.

```mermaid
graph TD
    A["ReplicatedDemolish"] --> B["Attacker (ObjectTarget)"]
    A --> C["Victim (ObjectTarget)"]
    A --> D["AttackerVelocity (Vector3D)"]
    A --> E["VictimVelocity (Vector3D)"]
    
    F["ReplicatedDemolishCustomFx"] --> G["Unknown1 (bool)"]
    F --> H["Unknown2 (Int32)"]
    F --> A
    
    I["ReplicatedDemolishGoalExplosion"] --> J["GoalExplosionOwner (Int32)"]
    I --> K["AttackerActorId (Int32)"]
    I --> L["VictimActorId (UInt32)"]
    I --> D
    I --> E
```
Sources: 
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs`

---

## 2. Explosion Data

Explosion events (such as goals or dynamic impacts) are represented by `ReplicatedExplosionData` and its extended variant, capturing the primary active actor and spatial coordinates.

`ReplicatedExplosionData` exposes an `ActiveActor` and a net-version-aware `Vector3D` position [RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs:9-27](). `ReplicatedExplosionDataExtended` inherits from `ReplicatedExplosionData` and introduces a `SecondaryActor` property to support multi-actor explosion sequences [RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs:9-26]().

```mermaid
graph TD
    ED["ReplicatedExplosionData"] --> EA["Actor (ActiveActor)"]
    ED --> EP["Position (Vector3D)"]
    
    EDE["ReplicatedExplosionDataExtended"] --> ED
    EDE --> ESA["SecondaryActor (ActiveActor)"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs`

---

## 3. Pickups and Boost

Boost pads and in-game item pickups are tracked via specialized data structures that record actor associations and collection amounts.

- `ReplicatedPickupData`: Deserializes a boolean flag, an actor identifier (`ActorId`), and a secondary boolean flag [RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs:15-24]().
- `NewReplicatedPickupData`: A newer variant replacing trailing flags with a byte property (`Unknown2`) [RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs:13-22]().
- `PickupInfo`: Captures granular telemetry flags and actor IDs [RocketLeagueReplayParser/NetworkStream/PickupInfo.cs:18-30]().
- `ReplicatedBoost`: Tracks boost consumption and grants through four byte properties (`GrantCount`, `BoostAmount`, `Unused1`, `Unused2`) [RocketLeagueReplayParser/NetworkStream/ReplicatedBoost.cs:16-26]().

```mermaid
graph TD
    RPD["ReplicatedPickupData"] --> RPD1["Unknown1 (bool)"]
    RPD --> RPD2["ActorId (Int32)"]
    RPD --> RPD3["Unknown2 (bool)"]
    
    NRPD["NewReplicatedPickupData"] --> NRPD1["Unknown1 (bool)"]
    NRPD --> NRPD2["ActorId (Int32)"]
    NRPD --> NRPD3["Unknown2 (byte)"]
    
    RB["ReplicatedBoost"] --> RB1["GrantCount (byte)"]
    RB --> RB2["BoostAmount (byte)"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs`
- `RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs`
- `RocketLeagueReplayParser/NetworkStream/PickupInfo.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedBoost`

---

## 4. Stat Events, Team Paint, and Match Settings

Non-spatial gameplay events communicate player achievements, team customisation, and server parameters.

- `ReplicatedStatEvent`: Maps stat events (such as "Epic Save") using an `ObjectId` integer reference tied to the game's object cache [RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs:17-23]().
- `TeamPaint`: Deserializes team numbers, primary color IDs, custom color IDs, team finish IDs, and custom finish IDs referencing assets in `TAGame.upk` [RocketLeagueReplayParser/NetworkStream/TeamPaint.cs:23-34]().
- `PrivateMatchSettings`: Parses mutator string lists (comma-delimited), game names, passwords, and visibility flags [RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs:18-29]().

```mermaid
graph TD
    RSE["ReplicatedStatEvent"] --> RSE1["Unknown1 (bool)"]
    RSE --> RSE2["ObjectId (Int32)"]
    
    TP["TeamPaint"] --> TP1["TeamNumber (byte)"]
    TP --> TP2["TeamColorId (byte)"]
    TP --> TP3["TeamFinishId (UInt32)"]
    
    PMS["PrivateMatchSettings"] --> PMS1["Mutators (IEnumerable<string>)"]
    PMS --> PMS2["GameName (string)"]
    PMS --> PMS3["Password (string)"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs`
- `RocketLeagueReplayParser/NetworkStream/TeamPaint.cs`
- `RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs`

---

## 5. System-to-Code Mappings

The following diagrams bridge natural language domain concepts to their exact implementations in the codebase.

### Demolish and Explosion Domain Mapping

```mermaid
graph TD
    NL_DEMOLISH["Car Demolition Event"] --> C_DEMOLISH["ReplicatedDemolish"]
    NL_DEMOLISH_FX["Custom FX Demolition"] --> C_DEMOLISH_FX["ReplicatedDemolishCustomFx"]
    NL_GOAL_DEMO["Goal Explosion Demolition"] --> C_GOAL_DEMO["ReplicatedDemolishGoalExplosion"]
    NL_EXPLOSION["Explosion Data"] --> C_EXPLOSION["ReplicatedExplosionData"]
    NL_EXT_EXPLOSION["Extended Explosion Data"] --> C_EXT_EXPLOSION["ReplicatedExplosionDataExtended"]

    C_DEMOLISH -->|Method| M_DEMO_DESER["ReplicatedDemolish.Deserialize"]
    C_DEMOLISH_FX -->|Method| M_FX_DESER["ReplicatedDemolishCustomFx.Deserialize"]
    C_GOAL_DEMO -->|Method| M_GOAL_DESER["ReplicatedDemolishGoalExplosion.Deserialize"]
    C_EXPLOSION -->|Method| M_EXP_DESER["ReplicatedExplosionData.Deserialize"]
    C_EXT_EXPLOSION -->|Method| M_EXT_DESER["ReplicatedExplosionDataExtended.Deserialize"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs`

### Pickups, Boost, and Match Settings Domain Mapping

```mermaid
graph TD
    NL_PICKUP["Pickup Event Data"] --> C_PICKUP["ReplicatedPickupData"]
    NL_NEW_PICKUP["Modern Pickup Data"] --> C_NEW_PICKUP["NewReplicatedPickupData"]
    NL_BOOST["Boost Grant Data"] --> C_BOOST["ReplicatedBoost"]
    NL_STAT["Stat Event Data"] --> C_STAT["ReplicatedStatEvent"]
    NL_PAINT["Team Customization"] --> C_PAINT["TeamPaint"]
    NL_MUTATORS["Private Match Rules"] --> C_MUTATORS["PrivateMatchSettings"]

    C_PICKUP -->|Method| M_P_DESER["ReplicatedPickupData.Deserialize"]
    C_NEW_PICKUP -->|Method| M_NP_DESER["NewReplicatedPickupData.Deserialize"]
    C_BOOST -->|Method| M_B_DESER["ReplicatedBoost.Deserialize"]
    C_STAT -->|Method| M_S_DESER["ReplicatedStatEvent.Deserialize"]
    C_PAINT -->|Method| M_TP_DESER["TeamPaint.Deserialize"]
    C_MUTATORS -->|Method| M_M_DESER["PrivateMatchSettings.Deserialize"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs`
- `RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedBoost.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs`
- `RocketLeagueReplayParser/NetworkStream/TeamPaint.cs`
- `RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs`

---

# Page: Version Compatibility Handling

# Version Compatibility Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs](RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs)
- [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs](RocketLeagueReplayParser/NetworkStream/CameraSettings.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs)
- [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs](RocketLeagueReplayParser/NetworkStream/PartyLeader.cs)
- [RocketLeagueReplayParser/NetworkStream/UniqueId.cs](RocketLeagueReplayParser/NetworkStream/UniqueId.cs)
- [RocketLeagueReplayParser/Replay.cs](RocketLeagueReplayParser/Replay.cs)

</details>



## Purpose and Scope
Rocket League has undergone numerous game patches, engine upgrades (from Unreal Engine 3 iterations), and network protocol changes since its initial release. To ensure backward compatibility and prevent parser crashes when reading older or newer replay files, `RocketLeagueReplayParser` uses conditional parsing branches driven by replay header metadata (`EngineVersion`, `LicenseeVersion`, and `NetVersion`) as well as internal version fields embedded within specific stream properties. This section documents how these version gates govern data layout variations across different patches.

Sources:
- `RocketLeagueReplayParser/Replay.cs:43-61`
- `RocketLeagueReplayParser/NetworkStream/UniqueId.cs:18-36`
- `RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:31-57`

---

## Header-Level Version Fields

The replay header acts as the primary version switchboard. During the initial pass in `Replay.DeserializeHeader`, three core version integers are extracted immediately after the magic length and CRC values [RocketLeagueReplayParser/Replay.cs:43-51]():
1. `EngineVersion`: The underlying Unreal Engine build version.
2. `LicenseeVersion`: Psyonix's custom licensee-specific version number.
3. `NetVersion`: The networking protocol version used for actor replication and stream encoding.

Depending on the combination of these versions, subsequent header fields and network stream footers are conditionally read:
- **NetVersion presence**: `NetVersion` is only read if `EngineVersion >= 868` and `LicenseeVersion >= 18` [RocketLeagueReplayParser/Replay.cs:52-55]().
- **Post-Stream Unknown Field**: At the conclusion of the network stream deserialization, an additional `Unknown` 32-bit unsigned integer is read if `NetVersion >= 10` [RocketLeagueReplayParser/Replay.cs:154-157]().

Sources:
- `RocketLeagueReplayParser/Replay.cs:43-61`
- `RocketLeagueReplayParser/Replay.cs:154-157`

---

## Component-Level Version Conditional Logic

Beyond the global replay header, specific network stream properties and actor state components check version parameters passed down from the replay context to handle variable-length byte arrays and added struct fields.

### Camera Settings Versioning
The `CameraSettings` structure evaluates both `engineVersion` and `licenseeVersion` to determine whether transition speeds, acceleration rates, or free-look smoothing flags are present [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:19-57]():
- **Transition Speed**: Read if `engineVersion >= 868` and `licenseeVersion >= 20` [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:42-45]().
- **Extended Settings (Acceleration/Deceleration/FreeLook/UnconstrainRotation)**: Evaluated via `HasExtendedSettings`, which requires `engineVersion >= 868` and `licenseeVersion >= 34` [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:26-30, 47-54]().

### UniqueId and Platform Variant Versioning
Platform-specific player identifiers handled by `UniqueId.DeserializeId` adapt their byte length requirements based on `netVersion` and `licenseeVersion` [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:38-105]():
- **PlayStation 4 (`UniqueIdType.PS4`)**: Reads 40 bytes if `netVersion >= 1`, but falls back to 32 bytes for legacy replays where `netVersion < 1` [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:44-54]().
- **Psynet (`UniqueIdType.Psynet`)**: Reads 8 bytes if `netVersion >= 10`, versus 32 bytes for older net versions [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:78-88]().
- **Unknown ID Types**: Validates zero-fill constraints depending on `licenseeVersion >= 18` and `netVersion == 0` [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:55-69]().
- **PartyLeader Delegation**: `PartyLeader.Deserialize` forwards `licenseeVersion` and `netVersion` down to `UniqueId.DeserializeId` while handling unknown type gating [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs:13-26]().

### Client Loadout Internal Versioning
Unlike components governed by global header versions, `ClientLoadout` embeds its own internal `Version` byte at the start of its data stream (`cl.Version`) [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:37-80]():
- If `cl.Version > 10`, an extra `Unknown3` field is read [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:50-53]().
- If `cl.Version >= 16`, product IDs for engine audio, trails, and goal explosions are parsed [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:55-60]().
- If `cl.Version >= 17`, banner product IDs are parsed [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:62-65]().
- Subsequent additions appear at version thresholds `>= 19` and `>= 22` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:67-77]().

Sources:
- `RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:19-57`
- `RocketLeagueReplayParser/NetworkStream/UniqueId.cs:38-105`
- `RocketLeagueReplayParser/NetworkStream/PartyLeader.cs:13-26`
- `RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:37-80`

---

## Architectural Version Flow

```mermaid
graph TD
    A["Replay.DeserializeHeader"] --> B{"EngineVersion >= 868 && LicenseeVersion >= 18"}
    B -- Yes --> C["Read NetVersion"]
    B -- No --> D["Skip NetVersion"]
    C --> E["Deserialize Properties"]
    D --> E
    E --> F["Deserialize Network Stream"]
    F --> G{"NetVersion >= 10"}
    G -- Yes --> H["Read Replay.Unknown"]
    G -- No --> I["Complete Replay Deserialize"]
    H --> I

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```
*Figure 3.4.1: Top-level version gating flow during `Replay` header and stream extraction.*

Sources:
- `RocketLeagueReplayParser/Replay.cs:43-61`
- `RocketLeagueReplayParser/Replay.cs:154-157`

---

## Component-Level Branching Architecture

```mermaid
graph TD
    J["UniqueId.DeserializeId"] --> K{"UniqueIdType"}
    K -- PS4 --> L{"NetVersion >= 1"}
    L -- Yes --> M["Read 40 Bytes"]
    L -- No --> N["Read 32 Bytes"]
    
    K -- Psynet --> O{"NetVersion >= 10"}
    O -- Yes --> P["Read 8 Bytes"]
    O -- No --> Q["Read 32 Bytes"]

    R["CameraSettings.Deserialize"] --> S{"EngineVersion >= 868 && LicenseeVersion >= 34"}
    S -- Yes --> T["Read Extended Acceleration/Deceleration/FreeLook"]
    S -- No --> U["Skip Extended Settings"]

    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
    style L fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style N fill:none,stroke:#000,stroke-width:2px
    style O fill:none,stroke:#000,stroke-width:2px
    style P fill:none,stroke:#000,stroke-width:2px
    style Q fill:none,stroke:#000,stroke-width:2px
    style R fill:none,stroke:#000,stroke-width:2px
    style S fill:none,stroke:#000,stroke-width:2px
    style T fill:none,stroke:#000,stroke-width:2px
    style U fill:none,stroke:#000,stroke-width:2px
```
*Figure 3.4.2: Conditional branching inside `UniqueId` and `CameraSettings` based on patch version flags.*

Sources:
- `RocketLeagueReplayParser/NetworkStream/UniqueId.cs:38-105`
- `RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:31-57`

---

# Page: JSON Serialization Layer

# JSON Serialization Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/Serializers/JsonSerializer.cs](RocketLeagueReplayParser/Serializers/JsonSerializer.cs)
- [RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs](RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs)

</details>



The JSON Serialization Layer is responsible for transforming fully parsed and decoded `Replay` object graphs into structured JSON output. Located within the `RocketLeagueReplayParser.Serializers` namespace, this subsystem provides mechanisms for both human-readable "pretty" serialization—which post-processes data to remove redundancy and convert frame indices to absolute times—and "raw" serialization that preserves the exact internal structures of the parsed replay file [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-78]().

```mermaid
graph TD
    ReplayObject["Replay"] -->|"Passes instance to"| JsonSerializer["JsonSerializer"]
    JsonSerializer -->|"Executes"| PrettyPath["Serialize"]
    JsonSerializer -->|"Executes"| RawPath["SerializeRaw"]
    PrettyPath -->|"Applies filters & transforms"| CleanJson["Pretty JSON Output"]
    RawPath -->|"Preserves raw data structures"| RawJson["Raw JSON Output"]
```
Sources: `RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-78`

---

## 4.1 JsonSerializer Pipeline

The `JsonSerializer` class acts as the primary entry point for turning a `Replay` into a JSON string [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-77](). It exposes two main methods: `Serialize` and `SerializeRaw` [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:35,60](). 

The `Serialize` method provides a cleaned-up, post-processed representation where duplicate data is pruned, keyframes are filtered, and frame numbers are translated into relative timestamps using callback functions [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:28-51](). Conversely, `SerializeRaw` bypasses these cleanup steps, outputting an exhaustive representation of every recorded element without joining new and updated state transitions [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:53-76](). Both methods accept `minimal` and `indent` configuration flags to toggle compact ID-based lookups and pretty-printing formatting via `Newtonsoft.Json` [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:35-76]().

For details on configuration flags, converter registration order, and frame-to-time callback implementations, see [JsonSerializer Pipeline](#4.1).

Sources: `RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-78`

---

## 4.2 Custom JsonConverters

To handle complex domain objects that `Newtonsoft.Json` cannot serialize natively, the serialization pipeline registers an array of custom `JsonConverter` implementations [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:39-50,64-75](). 

These converters map specialized types—such as `Replay`, `Frame`, `Property`, `PropertyDictionary`, `ActorState`, and `ClassIndex`—into custom JSON schemas. For instance, `MetadataPropertyConverter` dynamically swaps raw frame counter integers for floating-point timestamps depending on whether raw mode is active [RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs:12-49](), while `MetadataPropertyDictionaryConverter` strips out empty properties and handles nested structures [RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs:51-90]().

```mermaid
graph TD
    Serializer["Newtonsoft.Json.JsonSerializer"] -->|"Dispatches types to"| MetadataConv["MetadataPropertyConverter"]
    Serializer -->|"Dispatches types to"| DictConv["MetadataPropertyDictionaryConverter"]
    Serializer -->|"Dispatches types to"| ActorConv["ActorStateJsonConverter"]
    Serializer -->|"Dispatches types to"| ClassConv["ClassIndexJsonConverter"]
    MetadataConv -->|"Formats Property"| JsonStream["JSON Output Stream"]
    DictConv -->|"Formats PropertyDictionary"| JsonStream
    ActorConv -->|"Formats ActorState"| JsonStream
    ClassConv -->|"Formats ClassIndex"| JsonStream
```
Sources: `RocketLeagueReplayParser/Serializers/JsonSerializer.cs:39-50`, `RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs:12-90`

For details on individual converter implementations, serialization logic for actor states, class net caches, and float handling, see [Custom JsonConverters](#4.2).

Sources: `RocketLeagueReplayParser/Serializers/JsonSerializer.cs:39-75`, `RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs:12-90`

---

# Page: JsonSerializer Pipeline

# JsonSerializer Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/Serializers/JsonSerializer.cs](RocketLeagueReplayParser/Serializers/JsonSerializer.cs)
- [RocketLeagueReplayParser/Serializers/JsonWriterExtensions.cs](RocketLeagueReplayParser/Serializers/JsonWriterExtensions.cs)
- [RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs](RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs)

</details>



## Purpose and Scope

The `JsonSerializer` pipeline provides mechanisms to convert a fully parsed `Replay` object model into a JSON string representation. This layer supports two primary modes: "pretty" serialization (`Serialize`), which performs post-processing to eliminate redundant data and optionally translates frame numbers into timestamps, and "raw" serialization (`SerializeRaw`), which preserves all low-level telemetry structures. Configuration options allow callers to control formatting indentation and select minimal payload sizes by utilizing ID references instead of verbose string keys.

Sources: `[RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-77]()`

---

## Serialization Entry Points: `Serialize` vs `SerializeRaw`

The `JsonSerializer` class exposes two primary public methods for object graph conversion: `Serialize` and `SerializeRaw`. Both methods rely on `JsonConvert.SerializeObject` from the `Newtonsoft.Json` library, supplying a specialized array of `JsonConverter` instances to control how complex game telemetry objects are written.

- **`Serialize`**: Intended for readable, optimized output. It disables keyframe storage in `ReplayJsonConverter`, omits redundant data via `FrameJsonConverter`, and utilizes `MetadataPropertyConverter` to translate frame indices into absolute float times using a callback function.
- **`SerializeRaw`**: Preserves the complete structure of the replay file without removing duplicate entries or normalizing structures.

```csharp
public string Serialize(Replay replay, bool minimal = false, bool indent = false)
public string SerializeRaw(Replay replay, bool minimal = false, bool indent = false)
```

### Serialization Pipeline Data Flow

```mermaid
graph TD
    ReplayObj["Replay"] --> SerializerClass["JsonSerializer.Serialize() / SerializeRaw()"]
    SerializerClass --> JsonConvert["JsonConvert.SerializeObject()"]
    JsonConvert --> Converters["JsonConverter[] Pipeline"]
    
    subclass CodeSpace
    Converters --> ReplayConv["ReplayJsonConverter"]
    Converters --> FrameConv["FrameJsonConverter"]
    Converters --> MetaPropConv["MetadataPropertyConverter"]
    Converters --> MetaDictConv["MetadataPropertyDictionaryConverter"]
    Converters --> ActorConv["ActorStateJsonConverter"]
    Converters --> ClassIdxConv["ClassIndexJsonConverter"]
    Converters --> FloatConv["FloatJsonConverter"]
    Converters --> NetCacheConv["ClassNetCacheJsonConverter"]
    Converters --> ActorPropConv["ActorStatePropertyJsonConverter"]
    Converters --> PropListConv["PropertyListConverter"]
    end
```

Sources: `[RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-77]()`

---

## Converter List and Configuration Options

The serialization pipeline instantiates different sets of converters depending on whether `Serialize` or `SerializeRaw` is invoked. The converters operate on specific types within the `RocketLeagueReplayParser` namespace.

### Converter Configuration Matrix

| Converter Class | `Serialize` (Pretty) Parameters | `SerializeRaw` Parameters | Role |
| :--- | :--- | :--- | :--- |
| `ReplayJsonConverter` | `raw = false`, `includeKeyFrames = false` | `raw = true` | Controls top-level replay property structure and keyframe inclusion. |
| `FrameJsonConverter` | `raw = false` | `raw = true` | Serializes replay frame telemetry and actor states. |
| `MetadataPropertyConverter` | `raw = false`, `frameToTimeCallback` | `raw = true`, `frameToTimeCallback` | Serializes header metadata properties, mapping frames to times in pretty mode. |
| `MetadataPropertyDictionaryConverter` | `raw = false` | `raw = true` | Manages collections of header properties, filtering out `None` entries in pretty mode. |
| `ActorStateJsonConverter` | `raw = false`, `minimal`, `replay.Objects` | `raw = true`, `minimal`, `replay.Objects` | Converts actor state objects, optionally using numeric IDs instead of strings (`minimal`). |
| `ClassIndexJsonConverter` | `raw = false` | `raw = true` | Serializes class index mappings. |
| `FloatJsonConverter` | Default | Default | Formats floating-point values. |
| `ClassNetCacheJsonConverter` | Default | Default | Serializes network cache mappings. |
| `ActorStatePropertyJsonConverter` | `raw = false`, `minimal`, `replay.Objects` | `raw = true`, `minimal`, `replay.Objects` | Serializes individual actor properties with minimal ID optimization support. |
| `PropertyListConverter` | Default | Default | Handles lists of replicated properties. |

Sources: `[RocketLeagueReplayParser/Serializers/JsonSerializer.cs:35-76]()`

---

## Metadata Property Conversion and Frame-to-Time Callback

Header metadata properties and dictionaries are processed by `MetadataPropertyConverter` and `MetadataPropertyDictionaryConverter`. 

When `Serialize` runs, `MetadataPropertyConverter` intercepts `Property` instances where the property name is `"frame"`. Because frame indices lack absolute temporal context without replay header metadata, the converter replaces the property name with `"Time"` and invokes `_frameToTimeCallback` to translate the integer frame index into a floating-point timestamp (`float`).

```csharp
if (!_raw && name == "frame")
{
    name = "Time";
    propertyValue = _frameToTimeCallback((int)propertyValue); 
}
```

`MetadataPropertyDictionaryConverter` iterates over `PropertyDictionary` values. In non-raw mode, properties named `"None"` are filtered out. Struct properties and enumerables are written directly via key-value extension methods, while other properties trigger recursive serialization through the active serializer instance.

### Property Transformation Flow

```mermaid
graph TD
    PropInput["PropertyDictionary"] --> CheckRaw{"Is Raw Mode?"}
    CheckRaw -->|Yes| RawValues["Expose All Values including 'None'"]
    CheckRaw -->|No| FilterValues["Filter out v.Name == 'None'"]
    
    RawValues --> Iterate["Iterate Properties"]
    FilterValues --> Iterate
    
    Iterate --> IsEnumOrStruct{"Is IEnumerable or StructProperty?"}
    IsEnumOrStruct -->|Yes| WriteKV["JsonWriterExtensions.WriteKeyValue"]
    IsEnumOrStruct -->|No| SerializerSerialize["serializer.Serialize(writer, p)"]
    
    subclass CodeSpace
    MetadataPropertyConverter --> MapFrame["_frameToTimeCallback(frameIndex) -> float Time"]
    end
```

Sources: `[RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs:12-90()`, `[RocketLeagueReplayParser/Serializers/JsonWriterExtensions.cs:8-15]()`

---

# Page: Custom JsonConverters

# Custom JsonConverters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/NetworkStream/ActorStateListProperty.cs](RocketLeagueReplayParser/NetworkStream/ActorStateListProperty.cs)
- [RocketLeagueReplayParser/NetworkStream/AppliedDamage.cs](RocketLeagueReplayParser/NetworkStream/AppliedDamage.cs)
- [RocketLeagueReplayParser/NetworkStream/DamageState.cs](RocketLeagueReplayParser/NetworkStream/DamageState.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedMusicStinger.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedMusicStinger.cs)
- [RocketLeagueReplayParser/NugetPackagePublish.bat](RocketLeagueReplayParser/NugetPackagePublish.bat)
- [RocketLeagueReplayParser/RocketLeagueReplayParser.nuspec](RocketLeagueReplayParser/RocketLeagueReplayParser.nuspec)
- [RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs](RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs)
- [RocketLeagueReplayParser/Serializers/ActorStatePropertyJsonConverter.cs](RocketLeagueReplayParser/Serializers/ActorStatePropertyJsonConverter.cs)
- [RocketLeagueReplayParser/Serializers/ClassIndexConverter.cs](RocketLeagueReplayParser/Serializers/ClassIndexConverter.cs)
- [RocketLeagueReplayParser/Serializers/ClassNetCacheJsonConverter.cs](RocketLeagueReplayParser/Serializers/ClassNetCacheJsonConverter.cs)
- [RocketLeagueReplayParser/Serializers/FloatJsonConverter.cs](RocketLeagueReplayParser/Serializers/FloatJsonConverter.cs)
- [RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs](RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs)
- [RocketLeagueReplayParser/Serializers/ReplayJsonConverter.cs](RocketLeagueReplayParser/Serializers/ReplayJsonConverter.cs)

</details>



This leaf page details the custom JSON converters found in the `RocketLeagueReplayParser.Serializers` namespace. These converters hook into Newtonsoft.Json (`JsonConverter`) to customize how complex domain models—such as the `Replay` root structure, network `Frame` objects, actor states, properties, and class networking mappings—are rendered into JSON representations (supporting raw, pretty, and minimal output modes).

---

## 4.2.1 Overview of Custom Converters

The library avoids default serialization behavior for certain domain types because standard reflection would expose excessive internal plumbing, unoptimized fields, or fail to apply human-readable transformations (e.g., mapping integer object IDs to string names). 

The following table summarizes the custom `JsonConverter` implementations in `RocketLeagueReplayParser/Serializers/`:

| Converter Class | Target Type | Role and Behavior | Source File |
| :--- | :--- | :--- | :--- |
| `ReplayJsonConverter` | `Replay` | Orchestrates top-level replay serialization, selectively including metadata, header properties, levels, keyframes, frames, debug strings, tick marks, and object tables. | `RocketLeagueReplayParser/Serializers/ReplayJsonConverter.cs:11-165` |
| `FrameJsonConverter` | `Frame` | Handles frame-by-frame serialization in either raw mode or pretty mode. Pretty mode diffs actor states across frames using `CompareNetObjects` to suppress redundant payloads. | `RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs:13-198` |
| `ActorStateJsonConverter` | `ActorStateJson` | Serializes individual actor states, substituting raw `TypeId` and `ClassId` integers with resolved string names (`TypeName`, `ClassName`) when not in raw/minimal modes. | `RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs:11-89` |
| `ActorStatePropertyJsonConverter` | `ActorStateProperty` | Serializes network properties, supporting indexing by property ID or property name, and handles custom tweaks (such as normalizing `TAGame.CarComponent_TA:ReplicatedActive`). | `RocketLeagueReplayParser/Serializers/ActorStatePropertyJsonConverter.cs:12-59` |
| `ClassIndexJsonConverter` | `IEnumerable<ClassIndex>` | Flattens a collection of class-to-index mappings into a key-value dictionary object. | `RocketLeagueReplayParser/Serializers/ClassIndexConverter.cs:11-43` |
| `ClassNetCacheJsonConverter` | `ClassNetCache` | Serializes class network cache definitions, exposing `ObjectIndex`, `ParentId`, `Id`, and nested properties. | `RocketLeagueReplayParser/Serializers/ClassNetCacheJsonConverter.cs:9-35` |
| `FloatJsonConverter` | Floating-point types | (Implied) Controls floating-point serialization precision in JSON exports. | `RocketLeagueReplayParser/Serializers/FloatJsonConverter.cs` |

> [!NOTE]
> All custom converters implement `ReadJson` by throwing `NotImplementedException`, as the library only supports writing replays out to JSON, not parsing JSON back into binary replays.

Sources:
- `RocketLeagueReplayParser/Serializers/ReplayJsonConverter.cs:11-165`
- `RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs:13-198`
- `RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs:11-89`
- `RocketLeagueReplayParser/Serializers/ActorStatePropertyJsonConverter.cs:12-59`
- `RocketLeagueReplayParser/Serializers/ClassIndexConverter.cs:11-43`
- `RocketLeagueReplayParser/Serializers/ClassNetCacheJsonConverter.cs:9-35`

---

## 4.2.2 Architecture and Code-Entity Mapping

The diagram below maps the natural language subsystems of JSON export modes to the concrete classes and converters responsible for writing them.

```mermaid
graph TD
    Root[("Replay Root Object")] -->|Uses| RJC[ReplayJsonConverter]
    RJC -->|Serializes Headers| Meta["Metadata & Properties"]
    RJC -->|Serializes Frames| FJC[FrameJsonConverter]
    
    subgraph FrameSerialization ["Frame Pipeline"]
        FJC -->|Raw Mode| RawF["SerializeRaw()"]
        FJC -->|Pretty Mode| PrettyF["SerializePretty()"]
        PrettyF -->|Diffs via CompareNetObjects| AS[ActorStateJson]
    end

    AS -->|Uses| ASJC[ActorStateJsonConverter]
    ASJC -->|Resolves Names| ON["Object Names Array"]
    ASJC -->|Serializes Properties| ASP[ActorStateProperty]
    ASP -->|Uses| ASPJC[ActorStatePropertyJsonConverter]

    style RJC fill:#f9f,stroke:#333,stroke-width:2px
    style FJC fill:#f9f,stroke:#333,stroke-width:2px
    style ASJC fill:#f9f,stroke:#333,stroke-width:2px
    style ASPJC fill:#f9f,stroke:#333,stroke-width:2px
```

Sources:
- `RocketLeagueReplayParser/Serializers/ReplayJsonConverter.cs:11-165`
- `RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs:13-48`
- `RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs:11-89`
- `RocketLeagueReplayParser/Serializers/ActorStatePropertyJsonConverter.cs:12-59`

---

## 4.2.3 Detailed Converter Breakdown

### ReplayJsonConverter (`ReplayJsonConverter.cs`)
`ReplayJsonConverter` governs the top-level structure of exported JSON replays [RocketLeagueReplayParser/Serializers/ReplayJsonConverter.cs:11-165](). It accepts a rich set of boolean flags in its constructor to conditionally include or omit sections such as `Part1Length`, CRCs, engine/licensee/net versions, header properties, levels, keyframes, frames, debug strings, tick marks, package/object/name tables, class indexes, and class net caches.

When operating in pretty mode, tick mark frame indices are mapped to actual replay timeline timestamps using `replay.Frames[Math.Max(0, x.Frame)].Time` [RocketLeagueReplayParser/Serializers/ReplayJsonConverter.cs:127-134] rather than raw frame offsets.

### FrameJsonConverter (`FrameJsonConverter.cs`)
`FrameJsonConverter` handles `Frame` entities [RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs:13-48](). 
* **Raw Mode (`_raw = true`)**: Dumps all actor states and properties directly as encountered in the binary stream without filtering or delta compression.
* **Pretty Mode (`_raw = false`)**: Maintains an internal state dictionary (`_existingActorStates`) tracking actor lifecycles (`New`, `Existing`, `Deleted`) [RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs:16-24]. It utilizes `KellermanSoftware.CompareNetObjects.CompareLogic` (`DeepCompare`) to inspect property mutations [RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs:18, 121]. Properties that have not changed since the last frame are omitted, significantly reducing JSON file sizes. Frames with no net changes or deletions are suppressed entirely [RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs:139-148].

```mermaid
sequenceDiagram
    participant Writer as JsonWriter
    participant FJC as FrameJsonConverter
    participant DeepC as CompareLogic
    participant StateCache as ExistingActorStates

    Note over FJC: Processing Frame
    FJC->>StateCache: Remove deleted actor IDs
    FJC->>StateCache: Register new actors
    loop For each existing actor property
        FJC->>StateCache: Lookup previous property state
        FJC->>DeepC: Compare(existingProperty, currentProperty)
        alt Properties are different
            FJC->>Writer: Output property update
            FJC->>StateCache: Update cached property
        end
    end
```

Sources:
- `RocketLeagueReplayParser/Serializers/ReplayJsonConverter.cs:11-165`
- `RocketLeagueReplayParser/Serializers/FrameJsonConverter.cs:13-149`

### ActorStateJsonConverter & ActorStatePropertyJsonConverter
* **`ActorStateJsonConverter`**: Serializes `ActorStateJson` structures [RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs:11-89](). Depending on the `_raw` and `_minimal` flags, it translates numeric `TypeId` and `ClassId` references into human-readable strings (`TypeName`, `ClassName`) by querying the replay's global `_objectNames` array [RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs:52-74].
* **`ActorStatePropertyJsonConverter`**: Formats individual `ActorStateProperty` entries [RocketLeagueReplayParser/Serializers/ActorStatePropertyJsonConverter.cs:12-59](). It allows indexing properties either by their numeric `PropertyId` or their full string `PropertyName` [RocketLeagueReplayParser/Serializers/ActorStatePropertyJsonConverter.cs:49-56]. It also handles specific data normalization, such as converting `TAGame.CarComponent_TA:ReplicatedActive` into a clean boolean flag [RocketLeagueReplayParser/Serializers/ActorStatePropertyJsonConverter.cs:41-47].

Sources:
- `RocketLeagueReplayParser/Serializers/ActorStateJsonConverter.cs:11-89`
- `RocketLeagueReplayParser/Serializers/ActorStatePropertyJsonConverter.cs:12-59`

---

## 4.2.4 Class and Index Converters

* **`ClassIndexJsonConverter`**: Converts `IEnumerable<ClassIndex>` into a dictionary mapping class name strings directly to their integer index values (`{ "TAGame.Car_TA": 14 }`) [RocketLeagueReplayParser/Serializers/ClassIndexConverter.cs:11-43].
* **`ClassNetCacheJsonConverter`**: Serializes `ClassNetCache` instances by outputting `ObjectIndex`, `ParentId`, `Id`, and a collection of mapped property definitions (`Properties.Values`) [RocketLeagueReplayParser/Serializers/ClassNetCacheJsonConverter.cs:9-35].

Sources:
- `RocketLeagueReplayParser/Serializers/ClassIndexConverter.cs:11-43`
- `RocketLeagueReplayParser/Serializers/ClassNetCacheJsonConverter.cs:9-35`

---

# Page: Testing and Release Engineering

# Testing and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Tests/GlobalUsings.cs](RocketLeagueReplayParser.Tests/GlobalUsings.cs)
- [RocketLeagueReplayParser.Tests/ReplayFileSource.cs](RocketLeagueReplayParser.Tests/ReplayFileSource.cs)
- [RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj](RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj)

</details>



## Purpose and Scope

This section provides a high-level overview of the testing infrastructure, build pipelines, packaging scripts, and debugging mechanisms used within the `RocketLeagueReplayParser` codebase. The test project validates parsing and serialization correctness across real-world replay files, while the release engineering setup handles multi-framework compilation and NuGet packaging.

For deep technical details, see the respective child pages:
- [Test Suite](#5.1)
- [Build, Packaging and Publishing](#5.2)
- [Debugging Parser Failures](#5.3)

```mermaid
graph TD
    A["Testing Infrastructure"] --> B["RocketLeagueReplayParser.Tests.csproj"]
    B --> C["ReplayFileSource.cs"]
    C --> D["NUnit Test Suite"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:1-20`, `RocketLeagueReplayParser.Tests/ReplayFileSource.cs:11-25`

---

## 5.1 Test Suite

The test framework is implemented in `RocketLeagueReplayParser.Tests.csproj` using NUnit and the .NET Test SDK [`RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:12-16`](). It relies heavily on local replay files discovered dynamically via `ReplayFileSource` [`RocketLeagueReplayParser.Tests/ReplayFileSource.cs:11-23`] to run integration, deserialization, serialization round-trip, and property-level assertions.

For details, see [Test Suite](#5.1).

Sources: `RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:1-20`, `RocketLeagueReplayParser.Tests/ReplayFileSource.cs:11-25`

---

## 5.2 Build, Packaging and Publishing

The solution targets multiple runtime frameworks (`net8.0` and `net462`) to support modern .NET environments as well as legacy .NET Framework consumers [`RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:3`] (and matching library configurations). Release assets are bundled via custom scripts and configuration files for publishing to NuGet.

For details, see [Build, Packaging and Publishing](#5.2).

Sources: `RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:1-10`

---

## 5.3 Debugging Parser Failures

When encountering malformed or unhandled replay versions, the parser uses conditional compilation flags (`DEBUG`), detailed exception messages, and state inspection helpers (`ToDebugString`) to trace failures, track stream offsets, and expose incomplete parsing operations.

For details, see [Debugging Parser Failures](#5.3).

Sources: `RocketLeagueReplayParser.Tests/GlobalUsings.cs:1-5`

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs](RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs)
- [RocketLeagueReplayParser.Tests/Crc32Tests.cs](RocketLeagueReplayParser.Tests/Crc32Tests.cs)
- [RocketLeagueReplayParser.Tests/DeserializeTests.cs](RocketLeagueReplayParser.Tests/DeserializeTests.cs)
- [RocketLeagueReplayParser.Tests/GlobalUsings.cs](RocketLeagueReplayParser.Tests/GlobalUsings.cs)
- [RocketLeagueReplayParser.Tests/ReplayFileSource.cs](RocketLeagueReplayParser.Tests/ReplayFileSource.cs)
- [RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj](RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj)
- [RocketLeagueReplayParser.Tests/SerializeTests.cs](RocketLeagueReplayParser.Tests/SerializeTests.cs)
- [RocketLeagueReplayParser/Crc32.cs](RocketLeagueReplayParser/Crc32.cs)
- [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs](RocketLeagueReplayParser/NetworkStream/CameraSettings.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs)

</details>



## Purpose and Scope

The `RocketLeagueReplayParser.Tests` project provides a comprehensive NUnit test suite designed to validate binary file deserialization, network stream bit manipulation, actor property integrity, CRC calculation, and JSON serialization. The suite relies on a dynamic file provider (`ReplayFileSource`) to test against local `.replay` files, ensuring robustness across various game patch versions.

Sources: `[RocketLeagueReplayParser.Tests/RocketLeagueReplayParser.Tests.csproj:1-20]()`

---

## 1. Test Discovery and Data Provider (`ReplayFileSource`)

The test suite relies on `ReplayFileSource.ReplayFiles` to discover and supply replay files for test methods configured with `[TestCaseSource]`. 

```mermaid
graph TD
    A["LocalReplayDirectory"] -->|"Directory.EnumerateFiles"| B["ReplayFileSource.ReplayFiles"]
    B -->|"Filter & Sort"| C["TestCaseDataStream"]
    C -->|"Provide FilePath"| D["DeserializeTests"]
    C -->|"Provide FilePath"| E["SerializeTests"]
    C -->|"Provide FilePath"| F["ActorStatePropertyTests"]
    C -->|"Provide FilePath"| G["Crc32Tests"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Data flow from local disk replays to NUnit test fixtures via `ReplayFileSource`.*

Sources: `[RocketLeagueReplayParser.Tests/ReplayFileSource.cs:11-24]()`

The data provider locates the user's local Rocket League replay directory (`My Games\Rocket League\TAGame\Demos\`), sorts files by creation time descending, filters out known problematic replays, and wraps each path in an NUnit `TestCaseData` object with a custom test name format `[RocketLeagueReplayParser.Tests/ReplayFileSource.cs:13-23]()`.

Sources: `[RocketLeagueReplayParser.Tests/ReplayFileSource.cs:11-24]()`

---

## 2. Deserialization Tests (`DeserializeTests`)

The `DeserializeTests` class validates full-file parsing, header-only parsing, and JSON generation workflows.

```mermaid
graph TD
    A["TestDeserialization"] -->|Calls| B["Replay.Deserialize"]
    B -->|Evaluates| C["FrameCollectionValidation"]
    D["TestHeaderDeserialization"] -->|Calls| E["Replay.DeserializeHeader"]
    F["CreatePrettyJson"] -->|Calls| G["JsonSerializer.Serialize"]
    H["CreateRawJson"] -->|Calls| I["JsonSerializer.SerializeRaw"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Deserialization test execution pathways linking test cases to library methods.*

Sources: `[RocketLeagueReplayParser.Tests/DeserializeTests.cs:12-64]()`

### Key Test Methods
- `TestDeserialization(string filePath)`: Deserializes the full replay and runs `DEBUG`-only checks to ensure no frames have `Failed` flags, incomplete states, or forced complete actor states (`[RocketLeagueReplayParser.Tests/DeserializeTests.cs:16-40]()`).
- `TestHeaderDeserialization(string filePath)`: Invokes `Replay.DeserializeHeader(filePath)` to verify metadata property dictionaries populate successfully (`[RocketLeagueReplayParser.Tests/DeserializeTests.cs:42-47]()`).
- `CreatePrettyJson` / `CreateRawJson`: Verifies that the serializer outputs valid JSON structures for both formatted and raw representations (`[RocketLeagueReplayParser.Tests/DeserializeTests.cs:50-63]`).

Sources: `[RocketLeagueReplayParser.Tests/DeserializeTests.cs:12-64]()`

---

## 3. Serialization and Bit-Level Round-Trip Tests (`SerializeTests`)

The `SerializeTests` class ensures byte-for-byte and logical round-trip consistency, alongside bit-level primitive reading and writing accuracy (`[RocketLeagueReplayParser.Tests/SerializeTests.cs:12-185]()`).

```mermaid
graph TD
    A["TestRoundTripSerialization"] -->|Deserialize| B["Replay.Deserialize"]
    B -->|Serialize| C["Replay.Serialize"]
    C -->|Re-Deserialize| D["Replay.Deserialize"]
    D -->|Assert Equal| E["ByteStreamLengthAndValues"]
    
    F["Bit-Level Tests"] -->|BitWriter.Write| G["BitWriter"]
    G -->|GetBytes| H["BitReader"]
    H -->|Read Methods| I["Assert Bitwise Equality"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Bit-level and replay-level round-trip verification workflow.*

Sources: `[RocketLeagueReplayParser.Tests/SerializeTests.cs:12-185]()`

### Key Test Methods
- `TestRoundTripJsonSerialization(string filePath)`: Confirms that serializing a deserialized replay back to raw JSON yields identical outputs to the original parse (`[RocketLeagueReplayParser.Tests/SerializeTests.cs:16-40]()`).
- `TestRoundTripSerialization(string filePath)`: Serializes an in-memory `Replay` object back to a `MemoryStream`, re-deserializes it, and asserts exact byte-length and byte-array equivalence against the original file buffer (`[RocketLeagueReplayParser.Tests/SerializeTests.cs:43-75]()`).
- `TestUIntMaxRoundTripSerialization`: Validates `BitWriter.Write(UInt32, UInt32)` and `BitReader.ReadUInt32Max(int)` across randomized and edge-case maximum boundaries (`[RocketLeagueReplayParser.Tests/SerializeTests.cs:93-109]()`).
- `TestRandomFixedFloatRoundTripSerialization`: Tests floating-point compression and precision recovery via `WriteFixedCompressedFloat` and `ReadFixedCompressedFloat` (`[RocketLeagueReplayParser.Tests/SerializeTests.cs:129-159]()`).

Sources: `[RocketLeagueReplayParser.Tests/SerializeTests.cs:12-185]()`

---

## 4. Actor State Property and Invariant Tests (`ActorStatePropertyTests`)

`ActorStatePropertyTests` inspects specific replicated actor properties across all frames to ensure domain invariants hold true (`[RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs:13-71]`).

### Key Test Methods
- `CameraSettingsTest(string filePath)`: Extracts all instances of `TAGame.PRI_TA:CameraSettings` and asserts that FOV, height, pitch, distance, stiffness, and swivel speed fall within valid game boundary ranges (`[RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs:17-46]()`).
- `RigidBodyStatePositionIsValid(string filePath)`: Iterates over every actor state in every frame containing a `RigidBodyState` property and validates that absolute X, Y, and Z coordinates do not exceed expected physics simulation limits (`< 10,000`) (`[RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs:48-70]()`).

Sources: `[RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs:13-71]()`

---

## 5. CRC Validation Tests (`Crc32Tests`)

The `Crc32Tests` class verifies the integrity of replay files by validating their embedded checksums (`[RocketLeagueReplayParser.Tests/Crc32Tests.cs:10-21]`).

```mermaid
graph TD
    A["ValidateReplayCrc"] -->|Calls| B["Replay.ValidateCrc"]
    B -->|Invokes| C["Crc32.CalculateCrc"]
    C -->|Computes Hash| D["Assert.IsTrue"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4: CRC validation execution flow utilizing `Crc32.CalculateCrc`.*

Sources: `[RocketLeagueReplayParser.Tests/Crc32Tests.cs:10-21]`, `[RocketLeagueReplayParser/Crc32.cs:79-91]()`

### Key Test Methods
- `ValidateReplayCrc(string file)`: Invokes `Replay.ValidateCrc(file, false)` to ensure that the header and body checksums match the calculated CRC table values defined in `Crc32._crcTables` (`[RocketLeagueReplayParser.Tests/Crc32Tests.cs:16-19]`, `[RocketLeagueReplayParser/Crc32.cs:11-77]()`).

Sources: `[RocketLeagueReplayParser.Tests/Crc32Tests.cs:10-21]`, `[RocketLeagueReplayParser/Crc32.cs:11-77]()`

---

# Page: Build, Packaging and Publishing

# Build, Packaging and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj](RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj)
- [RocketLeagueReplayParser.Console/publish.ps1](RocketLeagueReplayParser.Console/publish.ps1)
- [RocketLeagueReplayParser.sln](RocketLeagueReplayParser.sln)
- [RocketLeagueReplayParser/App.config](RocketLeagueReplayParser/App.config)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedMusicStinger.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedMusicStinger.cs)
- [RocketLeagueReplayParser/NugetPackagePublish.bat](RocketLeagueReplayParser/NugetPackagePublish.bat)
- [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj](RocketLeagueReplayParser/RocketLeagueReplayParser.csproj)
- [RocketLeagueReplayParser/RocketLeagueReplayParser.nuspec](RocketLeagueReplayParser/RocketLeagueReplayParser.nuspec)
- [RocketLeagueReplayParser/Serializers/ClassNetCacheJsonConverter.cs](RocketLeagueReplayParser/Serializers/ClassNetCacheJsonConverter.cs)

</details>



## Purpose and Scope
This section covers the build configuration, multi-targeting strategy, packaging metadata, solution layout, and automated deployment/publishing scripts for the `RocketLeagueReplayParser` solution. It outlines how the core library, console application, and test suite are structured, compiled across multiple .NET runtimes, packaged into NuGet distributions, and deployed as cross-platform release binaries.

Sources: `RocketLeagueReplayParser.sln:1-42`, `RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-27`

---

## Solution Layout and Project Structure
The repository is organized around a primary Visual Studio solution file (`RocketLeagueReplayParser.sln`), which orchestrates three main projects and solution-level metadata items. 

The project hierarchy separates the core domain parsing logic, the executable command-line interface, and the verification test suite:
- **`RocketLeagueReplayParser`**: The core library handling binary deserialization, network streams, and serialization.
- **`RocketLeagueReplayParser.Console`**: A command-line utility for inspecting and converting replays.
- **`RocketLeagueReplayParser.Tests`**: NUnit-based test suite verifying parsing correctness against fixture files.
- **Solution Items**: Global assets like `README.md` and licensing configurations.

```mermaid
graph TD
    S["RocketLeagueReplayParser.sln"] --> Lib["RocketLeagueReplayParser"]
    S --> Console["RocketLeagueReplayParser.Console"]
    S --> Tests["RocketLeagueReplayParser.Tests"]
    S --> Items["Solution Items (README.md)"]
    
    Lib --> LibProj["RocketLeagueReplayParser.csproj"]
    Console --> ConsoleProj["RocketLeagueReplayParser.Console.csproj"]
    Tests --> TestsProj["RocketLeagueReplayParser.Tests.csproj"]
```
*Figure 1: Solution layout mapping project references and solution-level configurations.*

Sources: `RocketLeagueReplayParser.sln:1-42`

---

## Multi-Targeting and Dependencies
To ensure broad compatibility with modern .NET environments as well as legacy .NET Framework applications, both the core library and the console application target multiple frameworks.

### Core Library Multi-Targeting
`RocketLeagueReplayParser.csproj` multi-targets `netstandard2.0` and `net462`. It defines central assembly version properties (`Version`, `FileVersion`, `PackageVersion`, `AssemblyVersion`) set to `3.20.0` [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-14]().

It includes external package dependencies like `CompareNETObjects` (version `4.76.0`) and `Newtonsoft.Json` (version `13.0.1`) [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:15-18](). Conditional package references are applied specifically for `netstandard2.0` to pull in compatibility primitives such as `System.Diagnostics.TraceSource` and `System.Text.Encoding.CodePages` [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:19-26]().

### Console Application Multi-Targeting
`RocketLeagueReplayParser.Console.csproj` similarly targets `netstandard2.0` and `net462`, acts as an executable output (`<OutputType>Exe</OutputType>`), and references the core library via a project reference alongside the `CommandLineParser` package [RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj:1-18]().

Sources: `RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-27`, `RocketLeagueReplayParser.Console/RocketLeagueReplayParser.Console.csproj:1-18`

---

## NuGet Packaging (`.nuspec`)
Packaging metadata for distribution on NuGet is controlled via `RocketLeagueReplayParser.nuspec` [RocketLeagueReplayParser/RocketLeagueReplayParser.nuspec:1-15](). It leverages MSBuild property substitution tokens (`$id$`, `$version$`, `$title$`, `$copyright$`) defined in the project file:
- **`id`**: Resolved from project identity.
- **`authors` / `owners`**: Set to `Joe Bott`.
- **`projectUrl`**: Points to the GitHub repository (`https://github.com/jjbott/RocketLeagueReplayParser`).
- **`description`**: `"Parsing library for Rocket League replay files"`.
- **`tags`**: `RocketLeague`.

Sources: `RocketLeagueReplayParser/RocketLeagueReplayParser.nuspec:1-15`

---

## Publishing and Release Scripts
Automated scripts handle packing NuGet artifacts and publishing console binaries across multiple platforms.

```mermaid
graph TD
    Start["Release Trigger"] --> PackScript["NugetPackagePublish.bat"]
    Start --> PublishScript["publish.ps1"]
    
    PackScript --> Clean["dotnet clean"]
    Clean --> Pack["dotnet pack -c Release"]
    Pack --> Push["nuget push *.nupkg"]
    
    PublishScript --> ReadVer["Read Version from csproj"]
    ReadVer --> PubNet["dotnet publish (net462 & netstandard2.0)"]
    PublishScript --> PubLinux["dotnet publish (linux-x86 & linux-x64)"]
    PubNet --> Compress["Compress-Archive to .zip"]
    PubLinux --> Compress
```
*Figure 2: Build, packaging, and publishing pipeline workflows.*

### NuGet Package Publishing Script (`NugetPackagePublish.bat`)
The batch script automates local cleanup, package generation, and pushing to `nuget.org`:
1. Calls an external script to load API keys (`SetNugetApiKey.bat`) [RocketLeagueReplayParser/NugetPackagePublish.bat:1-2]().
2. Deletes existing local `.nupkg` files and runs `dotnet clean` [RocketLeagueReplayParser/NugetPackagePublish.bat:3-4]().
3. Packs the project in `Release` configuration (`dotnet pack -c Release -o .`) [RocketLeagueReplayParser/NugetPackagePublish.bat:5]().
4. Configures the NuGet API key and pushes the package to `nuget.org` [RocketLeagueReplayParser/NugetPackagePublish.bat:6-7]().

### Console Application Publishing Script (`publish.ps1`)
The PowerShell release script compiles and archives multi-platform builds of the CLI utility:
1. Dynamically parses the current project version from `RocketLeagueReplayParser.csproj` [RocketLeagueReplayParser.Console/publish.ps1:1-3]().
2. Clears out any existing `../publish` directories [RocketLeagueReplayParser.Console/publish.ps1:4]().
3. Executes `dotnet publish` for multiple targets and runtimes:
   - `net462` framework build [RocketLeagueReplayParser.Console/publish.ps1:5]()
   - `netstandard2.0` portable build [RocketLeagueReplayParser.Console/publish.ps1:6]()
   - `linux-x86` runtime deployment (`-r linux-x86`) [RocketLeagueReplayParser.Console/publish.ps1:7]()
   - `linux-x64` runtime deployment (`-r linux-x64`) [RocketLeagueReplayParser.Console/publish.ps1:8]()
4. Bundles the published outputs into timestamped/versioned zip archives using `Compress-Archive` [RocketLeagueReplayParser.Console/publish.ps1:10-13]().

Sources: `RocketLeagueReplayParser/NugetPackagePublish.bat:1-8`, `RocketLeagueReplayParser.Console/publish.ps1:1-14`

---

## Licensing and Runtime Configuration
Additional solution files define runtime parameters and legal distribution rights:
- **`LICENSE`**: Governed under the **MIT License (MIT)**, granting free use, modification, and distribution rights under copyright holder `jjbott` [LICENSE:1-21]().
- **`App.config`**: Provides legacy .NET Framework runtime startup configurations specifying support for version `v4.5` (`<supportedRuntime version="v4.0" sku=".NETFramework,Version=v4.5" />`) [RocketLeagueReplayParser/App.config:1-6]().

Sources: `LICENSE:1-21`, `RocketLeagueReplayParser/App.config:1-6`

---

# Page: Debugging Parser Failures

# Debugging Parser Failures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/DebugString.cs](RocketLeagueReplayParser/DebugString.cs)
- [RocketLeagueReplayParser/NetworkStream/ActorState.cs](RocketLeagueReplayParser/NetworkStream/ActorState.cs)
- [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs](RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs)

</details>



This page details the diagnostic infrastructure, conditional debugging mechanisms, status flags, and error-handling routines used when `RocketLeagueReplayParser` encounters unexpected data, unknown properties, or malformed network streams during replay deserialization.

---

## DEBUG-Only Diagnostics in `ActorState`

To assist with tracking down stream synchronization errors and parsing discrepancies during development, `RocketLeagueReplayParser` conditionally compiles specialized diagnostic fields inside `ActorState` when the `DEBUG` constant is defined. 

These fields track whether an actor state block was parsed completely, whether bits remain unconsumed, or if parsing was forcibly bypassed.

```mermaid
graph TD
    A["BitReader"] --> B["ActorState.Deserialize"]
    B --> C{DebuggerFlags}
    C -->|Success| D["ActorState.Complete = true"]
    C -->|Manual Bypass| E["ActorState.ForcedComplete = true"]
    C -->|Unresolved Error| F["ActorState.Failed = true"]

    sub: ActorState Flags
    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Flow of diagnostic flags during `ActorState` parsing under conditional compilation.*

Sources: `[RocketLeagueReplayParser/NetworkStream/ActorState.cs:36-44]()`

The conditional compilation block within `ActorState` exposes the following diagnostic properties:
* `KnownBits`: Tracks bit indices successfully interpreted during property deserialization `[RocketLeagueReplayParser/NetworkStream/ActorState.cs:37]()`.
* `UnknownBits`: Tracks unmapped bit positions encountered in the stream `[RocketLeagueReplayParser/NetworkStream/ActorState.cs:38]()`.
* `Complete`: Set to `true` when parser assertions confirm the entire actor block has been precisely read `[RocketLeagueReplayParser/NetworkStream/ActorState.cs:41]()`.
* `ForcedComplete`: Set externally when parsing routines implement a recovery skip to the subsequent `ActorState` block `[RocketLeagueReplayParser/NetworkStream/ActorState.cs:42]()`.
* `Failed`: Indicates an unrecoverable mismatch or parsing exception within the actor state boundary `[RocketLeagueReplayParser/NetworkStream/ActorState.cs:43]()`.

Sources: `[RocketLeagueReplayParser/NetworkStream/ActorState.cs:36-44]()`

---

## Property Resolution and Unsupported Properties

When parsing individual actor properties via `ActorStateProperty.Deserialize`, the parser maps incoming property IDs against the active `ClassNetCache` definition (`[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-45]`). If an unrecognized property ID or an unhandled property name is encountered, the parser throws or defaults depending on strictness settings and version thresholds.

```mermaid
graph TD
    A["BitReader.ReadUInt32Max"] --> B["ActorStateProperty.Deserialize"]
    B --> C["ClassNetCache.GetProperty"]
    C --> D["objectIndexToName lookup"]
    D --> E{Switch PropertyName}
    E -->|Supported Type| F["Deserialize Specific Type"]
    E -->|Unknown Type| G["Default / Unhandled Exception"]

    sub: Property Dispatch
    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Property ID resolution and type dispatch in `ActorStateProperty`.*

Sources: `[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-48]()`

Property deserialization relies heavily on matching strings against known Unreal Engine class properties (such as `TAGame.RBActor_TA:ReplicatedRBState` or `Engine.PlayerReplicationInfo:PlayerName`). When a new game update introduces properties that lack explicit deserialization branches, the parser relies on fallback paths or raises exceptions detailing the missing property mapping.

Sources: `[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:1-141]()`

---

## Replay-Embedded Debug Strings vs Parser Diagnostics

It is important to distinguish between internal parser diagnostics (such as `ActorState` flags) and `DebugString` instances [RocketLeagueReplayParser/DebugString.cs:10-23] stored directly within the binary replay file format.

`DebugString` captures chat messages, server logs, or debugging markers emitted during the recorded match at specific frame numbers:
* `FrameNumber`: The tick at which the debug string was recorded [RocketLeagueReplayParser/DebugString.cs:12()].
* `Username`: The user associated with the log or message [RocketLeagueReplayParser/DebugString.cs:13()].
* `Text`: The payload string content [RocketLeagueReplayParser/DebugString.cs:14()].

These structures are deserialized via `DebugString.Deserialize(BinaryReader br)` [RocketLeagueReplayParser/DebugString.cs:16-23] and round-tripped during serialization, but they do not affect the execution flow of the network stream parser.

Sources: `[RocketLeagueReplayParser/DebugString.cs:10-40]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/BitReader.cs](RocketLeagueReplayParser/BitReader.cs)
- [RocketLeagueReplayParser/BitWriter.cs](RocketLeagueReplayParser/BitWriter.cs)
- [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs](RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs)
- [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs](RocketLeagueReplayParser/NetworkStream/PartyLeader.cs)
- [RocketLeagueReplayParser/NetworkStream/ProductAttribute.cs](RocketLeagueReplayParser/NetworkStream/ProductAttribute.cs)
- [RocketLeagueReplayParser/NetworkStream/UniqueId.cs](RocketLeagueReplayParser/NetworkStream/UniqueId.cs)
- [RocketLeagueReplayParser/Replay.cs](RocketLeagueReplayParser/Replay.cs)

</details>



## Purpose and Scope
This wiki page provides formal definitions of core domain concepts, game architecture terminology, serialization constructs, and network streaming types used across the `RocketLeagueReplayParser` codebase. Each entry details its conceptual role, parsing context, and code pointer references to assist developers navigating the underlying Unreal Engine architecture and Rocket League replay format.

---

## Domain Terms and Technical Definitions

### Actor
- **Definition**: An instance of a simulation entity in the Unreal Engine network game world (e.g., cars, the ball, goals, game events, or player replication info). Actors receive network updates, spawn/despawn over time, and hold replicated properties.
- **Code Pointers**: Handled during network stream playback in `Frame.Deserialize` and represented via state structures like `ActorStateState` and `ActiveActor` (`[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:82]()`).

### Channel
- **Definition**: The logical communication stream over which an actor's creation, updates, and destruction are synchronized across the network between server and client.
- **Code Pointers**: Referenced in replay network frames where actor channel IDs dictate routing of properties and lifecycle events.

### ClassNetCache
- **Definition**: A cached mapping structure containing properties and configuration associated with a specific network class index (`ClassIndex`). It defines property IDs (`MaxPropertyId`) and forms inheritance hierarchies via `Parent` and `Children` links.
- **Code Pointers**: Defined and populated during top-level parsing in `Replay.cs` (`[RocketLeagueReplayParser/Replay.cs:130-152]()`).

### Changelist
- **Definition**: The Unreal Engine build changelist number extracted from replay headers, used along with engine and network versions to handle conditional network parsing branches across game updates.
- **Code Pointers**: Passed into network deserialization routines such as `ActorStateProperty.Deserialize` (`[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-36]()`).

### Licensee Version
- **Definition**: A custom version identifier specific to Psyonix's modifications of the Unreal Engine backend, stored in the replay header. It governs structural variations in platform IDs, product attributes, and binary offsets.
- **Code Pointers**: Read in `Replay.DeserializeHeader` (`[RocketLeagueReplayParser/Replay.cs:50]()`) and evaluated throughout `UniqueId.cs` and `ProductAttribute.cs`.

### Psynet
- **Definition**: Psyonix's cross-platform backend services identifier network layer, representing players across different platforms or acting as a platform type (`UniqueIdType.Psynet`) within `UniqueId`.
- **Code Pointers**: Defined in `UniqueId.UniqueIdType` (`[RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12]()`) and deserialized depending on `netVersion` thresholds (`[RocketLeagueReplayParser/NetworkStream/UniqueId.cs:78-88]()`).

### TAGame
- **Definition**: The primary UnrealScript package/namespace root prefix used for Rocket League-specific gameplay classes, actors, and components (e.g., `TAGame.Ball_TA`, `TAGame.PRI_TA`).
- **Code Pointers**: Widely referenced as property name strings in the switch dispatcher inside `ActorStateProperty.Deserialize` (`[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:50-141]()`).

### Fixed Compressed Float
- **Definition**: A specialized bit-level compression technique used by Unreal Engine to transmit floating-point vectors and rotation values using a specified bit-width (`numBits`) and maximum value (`maxValue`), applying a bias to support signed values.
- **Code Pointers**: Implemented for reading and writing via `BitReader.ReadFixedCompressedFloat` and `BitWriter.WriteFixedCompressedFloat` (`[RocketLeagueReplayParser/BitWriter.cs:123-152]()`).

### RBState (Rigid Body State)
- **Definition**: The packed physics state structure representing an actor's rigid body kinematics, which includes position, linear velocity, rotation, and angular velocity vectors.
- **Code Pointers**: Deserialized via `RigidBodyState.Deserialize` when matching the property name `TAGame.RBActor_TA:ReplicatedRBState` (`[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:53-55]()`).

---

## Conceptual Architecture Mapping

The following diagram illustrates how abstract game concepts map to concrete parsing and data-holder entities in the codebase:

```mermaid
graph TD
    A["Game Concept: Actor / Entity"] --> B["Code: ActiveActor & ActorStateProperty"]
    C["Game Concept: Network Class Hierarchy"] --> D["Code: ClassNetCache & ClassIndex"]
    E["Game Concept: Physics & Kinematics"] --> F["Code: RigidBodyState (RBState)"]
    G["Game Concept: Player Identity"] --> H["Code: UniqueId (SteamId, Ps4Id, Epic, Psynet)"]
    I["Game Concept: Bit-Level Serialization"] --> J["Code: BitReader & BitWriter"]
    
    subnames1["Source Mapping"]
    B -->|"[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs]"| K1["ActorStateProperty.Deserialize"]
    D -->|"[RocketLeagueReplayParser/Replay.cs]"| K2["ClassNetCache.Deserialize"]
    F -->|"[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs]"| K3["RigidBodyState.Deserialize"]
    H -->|"[RocketLeagueReplayParser/NetworkStream/UniqueId.cs]"| K4["UniqueId.Deserialize"]
    J -->|"[RocketLeagueReplayParser/BitReader.cs]"| K5["ReadFixedCompressedFloat"]
```
*Sources: [`RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-83](), [`RocketLeagueReplayParser/Replay.cs:123-152](), [`RocketLeagueReplayParser/NetworkStream/UniqueId.cs:18-36](), [`RocketLeagueReplayParser/BitReader.cs:227-232]()`

---

## Serialization & Version Gate Glossary

```mermaid
graph TD
    ReplayHeader["Replay Header"] --> EngineVer["EngineVersion"]
    ReplayHeader --> LicenseeVer["LicenseeVersion"]
    ReplayHeader --> NetVer["NetVersion"]
    ReplayHeader --> Changelist["Changelist"]
    
    EngineVer --> Gate["Version Compatibility Gate"]
    LicenseeVer --> Gate
    NetVer --> Gate
    Changelist --> Gate
    
    Gate -->|"Determines Bit Layout"| UniqueIdParser["UniqueId.Deserialize"]
    Gate -->|"Determines Property IDs"| ActorPropParser["ActorStateProperty.Deserialize"]
    Gate -->|"Determines Product Flags"| ProdAttrParser["ProductAttribute.Deserialize"]
```
*Sources: [`RocketLeagueReplayParser/Replay.cs:43-61](), [`RocketLeagueReplayParser/NetworkStream/UniqueId.cs:18-36](), [`RocketLeagueReplayParser/NetworkStream/ProductAttribute.cs:20-78]()`