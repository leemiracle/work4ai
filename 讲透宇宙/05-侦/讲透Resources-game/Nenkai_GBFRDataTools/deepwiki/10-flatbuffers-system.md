<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 10 FlatBuffers System · fetched 2026-11-16 -->

# FlatBuffers System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Archive/GBFRDataTools.Archive.csproj](GBFRDataTools.Archive/GBFRDataTools.Archive.csproj)
- [GBFRDataTools.Entities/GBFRDataTools.Entities.csproj](GBFRDataTools.Entities/GBFRDataTools.Entities.csproj)
- [GBFRDataTools.Files/GBFRDataTools.Files.csproj](GBFRDataTools.Files/GBFRDataTools.Files.csproj)
- [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj](GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj)
- [GBFRDataTools.Hashing/GBFRDataTools.Hashing.csproj](GBFRDataTools.Hashing/GBFRDataTools.Hashing.csproj)
- [GBFRDataTools.SaveFile/GBFRDataTools.SaveFile.csproj](GBFRDataTools.SaveFile/GBFRDataTools.SaveFile.csproj)
- [GBFRDataTools.SaveFile/SaveFile.cs](GBFRDataTools.SaveFile/SaveFile.cs)
- [GBFRQuestClearChecker/GBFRQuestClearChecker.csproj](GBFRQuestClearChecker/GBFRQuestClearChecker.csproj)
- [GBFRQuestClearChecker/Program.cs](GBFRQuestClearChecker/Program.cs)

</details>



The FlatBuffers System provides binary serialization capabilities for GBFRDataTools using Google's FlatBuffers format. This system defines the binary structure of critical game data files including archive indexes, save files, and game assets. The FlatSharp library compiles `.fbs` schema files into C# classes that enable efficient deserialization with zero-copy access patterns.

For information about how FlatBuffers schemas are used in archives, see [Archive System](#3). For save file parsing using FlatBuffers, see [Save File System](#9).

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj](), [GBFRDataTools.SaveFile/SaveFile.cs:1-14]()

---

## Overview

The `GBFRDataTools.FlatBuffers` project serves as a foundational layer that multiple subsystems depend on. It contains schema definitions (`.fbs` files) that describe the binary format of game data structures. These schemas are compiled at build time by FlatSharp into C# classes with serialization and deserialization capabilities.

### System Dependencies

```mermaid
graph TD
    FBS["GBFRDataTools.FlatBuffers<br/>.fbs schemas → C# classes"]
    Archive["GBFRDataTools.Archive<br/>Uses: IndexFile schema"]
    SaveFile["GBFRDataTools.SaveFile<br/>Uses: SaveDataBinary schema"]
    FlatSharpCompiler["FlatSharp.Compiler 7.9.0<br/>Build-time code generation"]
    FlatSharpRuntime["FlatSharp.Runtime 7.9.0<br/>Serialization/deserialization"]
    
    FlatSharpCompiler -->|"compiles"| FBS
    FBS -->|"depends on"| FlatSharpRuntime
    Archive -->|"references"| FBS
    SaveFile -->|"references"| FBS
    
    FBS -.->|"generates"| IndexFileClass["IndexFile.cs<br/>Archive index structure"]
    FBS -.->|"generates"| SaveDataClass["SaveDataBinary.cs<br/>Save file structure"]
    FBS -.->|"generates"| EventClass["Evtb_*.cs<br/>Cutscene structures"]
```

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj:10-16](), [GBFRDataTools.Archive/GBFRDataTools.Archive.csproj:16-17](), [GBFRDataTools.SaveFile/GBFRDataTools.SaveFile.csproj:11-12]()

---

## FlatSharp Integration

The project uses **FlatSharp** version 7.9.0, a C# implementation of FlatBuffers with compile-time code generation. FlatSharp provides two key NuGet packages:

| Package | Purpose |
|---------|---------|
| `FlatSharp.Compiler` | Build-time tool that compiles `.fbs` schemas to C# classes |
| `FlatSharp.Runtime` | Runtime library providing serialization/deserialization functionality |

The project configuration specifies the `GreedyMutable` deserializer strategy, which prioritizes deserialization speed by creating mutable objects with full property setters.

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj:7-16]()

---

## Schema Files

The project includes 17 FlatBuffers schema files organized into core schemas and the EventCutscene subsystem:

### Core Schemas

```mermaid
graph LR
    subgraph "Core Schema Files"
        BaseStructs["BaseStructs.fbs<br/>Shared data structures"]
        IndexFile["IndexFile.fbs<br/>Archive index format"]
        SaveData["SaveDataBinary.fbs<br/>Save file format"]
        Layout["Layout2_LayoutBin.fbs<br/>UI layout binaries"]
        ModelMat["MMat_ModelMaterial.fbs<br/>3D model materials"]
        ModelInfo["MInfo_ModelInfo.fbs<br/>3D model metadata"]
        EffectTex["EffectTextureImplementationHeader.fbs<br/>Effect texture headers"]
        ObjAppend["ObjReadAppend.fbs<br/>Object read append data"]
        StreamPrefetch["StPr_StreamingPrefetch.fbs<br/>Streaming prefetch data"]
        CameraFade["CfCt_CameraFadeTable.fbs<br/>Camera fade tables"]
    end
```

### EventCutscene Schemas

```mermaid
graph TD
    Shared["EventCutsceneShared.fbs<br/>Common event structures"]
    Binary["Evtb_EventCutsceneBinary.fbs<br/>Main cutscene binary"]
    Actor["Evtb_EventCutsceneActorData.fbs<br/>Actor data"]
    Camera["Evtb_EventCutsceneCameraData.fbs<br/>Camera data"]
    Filter["Evtb_EventCutsceneFilterData.fbs<br/>Filter effects"]
    Preload["Evtb_EventCutscenePreloadData.fbs<br/>Asset preloading"]
    SceneObj["Evtb_EventCutsceneSceneObjectData.fbs<br/>Scene objects"]
    System["Evtb_EventCutsceneSystemData.fbs<br/>System data"]
    
    Shared -.->|"imported by"| Binary
    Shared -.->|"imported by"| Actor
    Shared -.->|"imported by"| Camera
    Shared -.->|"imported by"| Filter
    Shared -.->|"imported by"| Preload
    Shared -.->|"imported by"| SceneObj
    Shared -.->|"imported by"| System
```

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj:18-38]()

---

## Key Schema Definitions

### IndexFile Schema

The `IndexFile.fbs` schema defines the structure of `data.i` archive index files. The generated `IndexFile` class contains file metadata for the entire game archive, including file paths (as hashes), chunk locations, and compression information.

**Key Usage:**
- Archive extraction uses `IndexFile` to locate files within `data.X` chunks
- External file registration modifies `IndexFile` to redirect file lookups
- Hash-to-path resolution depends on `IndexFile` entries

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj:21]()

### SaveDataBinary Schema

The `SaveDataBinary.fbs` schema defines the structure of `SaveDataX.dat` save files. The generated `SaveDataBinary` class provides strongly-typed access to save game data organized into tables by data type.

#### SaveDataBinary Structure

```mermaid
graph TB
    SaveDataBinary["SaveDataBinary<br/>Root save file structure"]
    
    IntTable["IntTable<br/>IntSaveDataUnit[]"]
    UIntTable["UIntTable<br/>UIntSaveDataUnit[]"]
    BoolTable["BoolTable<br/>BoolSaveDataUnit[]"]
    FloatTable["FloatTable<br/>FloatSaveDataUnit[]"]
    ByteTable["ByteTable<br/>ByteSaveDataUnit[]"]
    UByteTable["UByteTable<br/>UByteSaveDataUnit[]"]
    ShortTable["ShortTable<br/>ShortSaveDataUnit[]"]
    UShortTable["UShortTable<br/>UShortSaveDataUnit[]"]
    LongTable["LongTable<br/>LongSaveDataUnit[]"]
    ULongTable["ULongTable<br/>ULongSaveDataUnit[]"]
    
    SaveDataBinary --> IntTable
    SaveDataBinary --> UIntTable
    SaveDataBinary --> BoolTable
    SaveDataBinary --> FloatTable
    SaveDataBinary --> ByteTable
    SaveDataBinary --> UByteTable
    SaveDataBinary --> ShortTable
    SaveDataBinary --> UShortTable
    SaveDataBinary --> LongTable
    SaveDataBinary --> ULongTable
    
    UIntTable -.->|"contains"| QuestUnit["UIntSaveDataUnit<br/>IDType = QUESTSYSTEM_QUEST_IDS<br/>ValueData = uint[]"]
    UIntTable -.->|"contains"| WeaponUnit["UIntSaveDataUnit<br/>IDType = WEAPONMANAGER_WEAPON_ID<br/>ValueData = uint[]"]
```

Each save data unit has:
- `IDType`: Identifies the unit type (enum value from `UnitType`)
- `ValueData`: Array of values appropriate for the data type

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj:27](), [GBFRDataTools.SaveFile/SaveFile.cs:20-21](), [GBFRDataTools.SaveFile/SaveFile.cs:86-170](), [GBFRDataTools.SaveFile/SaveFile.cs:176-231]()

### EventCutscene Schemas

The EventCutscene schema group defines the structure of cutscene data files. These schemas work together to describe:

- **EventCutsceneShared.fbs**: Common structures used across all cutscene schemas
- **Evtb_EventCutsceneBinary.fbs**: Main cutscene container with timeline data
- **Evtb_EventCutsceneActorData.fbs**: Character animation and positioning
- **Evtb_EventCutsceneCameraData.fbs**: Camera movements and transitions
- **Evtb_EventCutsceneFilterData.fbs**: Visual filters and post-processing effects
- **Evtb_EventCutscenePreloadData.fbs**: Asset preloading requirements
- **Evtb_EventCutsceneSceneObjectData.fbs**: Props and environment objects
- **Evtb_EventCutsceneSystemData.fbs**: Cutscene system configuration

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj:30-37]()

---

## Usage Patterns

### Deserializing FlatBuffers Data

FlatSharp generates a static `Serializer` property on each schema class that provides parsing functionality. The typical deserialization pattern:

```csharp
// From SaveFile.cs
byte[] blob = ReadBinaryData();
SaveDataBinary binary = SaveDataBinary.Serializer.Parse(blob);
```

**Sources:** [GBFRDataTools.SaveFile/SaveFile.cs:56-61]()

### Accessing Table Data

The generated classes expose strongly-typed collections. Example accessing save data tables:

```csharp
// From SaveFile.cs - Accessing UInt table entries
UIntSaveDataUnit? questIdUnits = SlotData.UIntTable?
    .FirstOrDefault(e => e.IDType == (uint)UnitType.QUESTSYSTEM_QUEST_IDS);

// From GBFRQuestClearChecker/Program.cs - Reading quest data
uint questId = questIdUnits.ValueData![i];
```

### Type-Based Lookup Pattern

```mermaid
graph LR
    GetUnit["SaveGameFile.GetSlotUnitByType<br/>UnitType type"]
    CheckInt["Check IntTable<br/>IDType == type"]
    CheckUInt["Check UIntTable<br/>IDType == type"]
    CheckBool["Check BoolTable<br/>IDType == type"]
    CheckOther["Check other tables..."]
    Return["Return matching unit<br/>or null"]
    
    GetUnit --> CheckInt
    CheckInt -->|"not found"| CheckUInt
    CheckUInt -->|"not found"| CheckBool
    CheckBool -->|"not found"| CheckOther
    CheckInt -->|"found"| Return
    CheckUInt -->|"found"| Return
    CheckBool -->|"found"| Return
    CheckOther --> Return
```

**Sources:** [GBFRDataTools.SaveFile/SaveFile.cs:140-173](), [GBFRQuestClearChecker/Program.cs:50-53](), [GBFRQuestClearChecker/Program.cs:73-74]()

---

## Build Process

The FlatSharp build process occurs automatically during project compilation:

### Schema Compilation Pipeline

```mermaid
graph LR
    FBS["*.fbs schema files<br/>FlatBuffers IDL"]
    ItemGroup["<FlatSharpSchema><br/>MSBuild ItemGroup"]
    Compiler["FlatSharp.Compiler<br/>Code generator"]
    CSharp["Generated C# classes<br/>obj/FlatSharp/"]
    CompileCS["C# Compiler<br/>csc.exe"]
    Assembly["GBFRDataTools.FlatBuffers.dll"]
    
    FBS --> ItemGroup
    ItemGroup --> Compiler
    Compiler --> CSharp
    CSharp --> CompileCS
    CompileCS --> Assembly
```

### Schema Registration

Schemas are registered in the project file using the `<FlatSharpSchema>` MSBuild item:

```xml
<ItemGroup>
    <FlatSharpSchema Include="IndexFile.fbs" />
    <FlatSharpSchema Include="SaveDataBinary.fbs" />
    <FlatSharpSchema Include="EventCutscene/Evtb_EventCutsceneBinary.fbs" />
    <!-- ... additional schemas ... -->
</ItemGroup>
```

FlatSharp's MSBuild integration automatically:
1. Discovers all `<FlatSharpSchema>` items
2. Invokes `flatc` compiler (FlatBuffers compiler) to validate schemas
3. Generates C# code using FlatSharp's code generator
4. Includes generated files in the compilation

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj:18-38]()

---

## GreedyMutable Deserializer Strategy

The project specifies the `GreedyMutable` deserializer strategy in the project configuration:

```xml
<FlatSharpDeserializers>GreedyMutable</FlatSharpDeserializers>
```

### GreedyMutable Characteristics

| Aspect | Behavior |
|--------|----------|
| **Deserialization Speed** | Fastest available - eagerly reads all data upfront |
| **Memory Usage** | Higher - creates full object graph in memory |
| **Mutability** | Generated classes have full property setters |
| **Access Pattern** | Random access to all properties without penalty |
| **Use Case** | Ideal for data that will be fully traversed or modified |

### Alternative Strategies

FlatSharp supports other deserializer strategies that were not chosen:

- **Lazy**: Zero-copy access, reads data on-demand (slowest random access)
- **Greedy**: Fast deserialization with immutable objects
- **Progressive**: Hybrid approach with configurable eager/lazy fields

The `GreedyMutable` choice prioritizes:
1. Fast initial load times for save files and archive indexes
2. Ability to modify data structures (important for save file hash recalculation)
3. Predictable performance for property access

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj:7](), [GBFRDataTools.SaveFile/SaveFile.cs:110-119]()

---

## Integration with Other Systems

### Archive System Integration

The Archive System uses `IndexFile` schema to parse `data.i` files:

```mermaid
graph LR
    DataI["data.i file<br/>Binary index"]
    Parse["FlatBuffers Parse"]
    IndexFile["IndexFile instance<br/>File entries"]
    Lookup["File hash lookup"]
    ChunkInfo["Chunk location<br/>Compression info"]
    
    DataI --> Parse
    Parse --> IndexFile
    IndexFile --> Lookup
    Lookup --> ChunkInfo
```

**Key Methods:**
- `IndexFile.Serializer.Parse(byte[])` - Deserialize archive index
- Access file entries via generated collection properties
- Query file metadata by hash for extraction

**Sources:** [GBFRDataTools.Archive/GBFRDataTools.Archive.csproj:16-17]()

### Save File System Integration

The Save File System uses `SaveDataBinary` schema to parse `SaveDataX.dat` files and access quest completion data, player inventory, and other save state:

```mermaid
graph TD
    SaveDat["SaveDataX.dat file"]
    ParseBinary["SaveDataBinary.Serializer.Parse"]
    Binary["SaveDataBinary instance"]
    
    GetUnit["GetSlotUnitByType<br/>UnitType enum"]
    
    IntT["IntTable search"]
    UIntT["UIntTable search"]
    BoolT["BoolTable search"]
    Other["Other table searches"]
    
    Binary --> GetUnit
    GetUnit --> IntT
    GetUnit --> UIntT
    GetUnit --> BoolT
    GetUnit --> Other
    
    SaveDat --> ParseBinary
    ParseBinary --> Binary
    
    UIntT -.->|"finds"| QuestUnit["Quest IDs unit<br/>512 quest entries"]
    UIntT -.->|"finds"| CompleteUnit["Complete counts<br/>512 count entries"]
```

**Key Classes:**
- `SaveGameFile` - Wrapper around `SaveDataBinary` with helper methods
- `SaveGameFile.GetSlotUnitByType(UnitType)` - Type-safe unit lookup
- `UnitType` enum - Identifies save data unit types

**Sources:** [GBFRDataTools.SaveFile/SaveFile.cs:16-22](), [GBFRDataTools.SaveFile/SaveFile.cs:39-72](), [GBFRDataTools.SaveFile/SaveFile.cs:140-173]()

---

## Schema File Organization

The schema files follow a clear organizational pattern:

| Schema Category | File Pattern | Purpose |
|----------------|--------------|---------|
| Core game structures | `*.fbs` | Archive indexes, save files, base structures |
| Rendering systems | `MMat_*.fbs`, `MInfo_*.fbs` | 3D models, materials, effects |
| UI systems | `Layout2_*.fbs` | UI layout binaries |
| Event systems | `EventCutscene/*.fbs` | Cutscene data, separated by subsystem |
| Streaming systems | `StPr_*.fbs`, `ObjReadAppend.fbs` | Asset streaming and loading |

The EventCutscene schemas demonstrate modular schema design - a shared base schema (`EventCutsceneShared.fbs`) with specialized schemas for different cutscene subsystems.

**Sources:** [GBFRDataTools.FlatBuffers/GBFRDataTools.FlatBuffers.csproj:18-38]()

---

