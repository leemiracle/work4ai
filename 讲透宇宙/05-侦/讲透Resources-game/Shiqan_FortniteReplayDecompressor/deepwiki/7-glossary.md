<!-- source: DeepWiki mcp.deepwiki.com · repo Shiqan/FortniteReplayDecompressor · page 7 Glossary · fetched 2026-11-16 -->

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