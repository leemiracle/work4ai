<!-- source: DeepWiki mcp.deepwiki.com · repo Shiqan/FortniteReplayDecompressor · page 6 Usage Examples · fetched 2026-11-16 -->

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

