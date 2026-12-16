<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 9 Save File System · fetched 2026-11-16 -->

# Save File System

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



## Purpose and Scope

The Save File System provides functionality for parsing and analyzing Granblue Fantasy: Relink save game files. Save files are stored in the binary format `SaveDataX.dat` (where X = 1, 2, or 3 for each save slot) and contain player progress data including quest completion, inventory items, character levels, and game state. The system uses FlatBuffers for binary serialization and implements a hash-based integrity verification mechanism to detect save file corruption.

This document covers the high-level save file parsing API and data access patterns. For detailed information about the binary structure and FlatBuffers schema, see [Save File Structure](#9.1). For usage of the quest completion analysis utility, see [Quest Clear Checker](#9.2). For general FlatBuffers schema information, see [FlatBuffers System](#10).

Sources: [GBFRDataTools.SaveFile/SaveFile.cs:1-232]()

---

## Save File Overview

### File Location and Naming

Save files are located in the Windows local application data directory:

```
%LOCALAPPDATA%\GBFR\Saved\SaveGames\SaveDataX.dat
```

where `X` is the save slot number (1, 2, or 3). The game supports three independent save slots per Steam account.

**Save File Components Diagram**

```mermaid
graph TB
    subgraph "Physical Files"
        SD1["SaveData1.dat"]
        SD2["SaveData2.dat"]
        SD3["SaveData3.dat"]
    end
    
    subgraph "SaveGameFile Class"
        SGF["SaveGameFile"]
        B1["Binary1<br/>(SaveDataBinary)"]
        SlotData["SlotData<br/>(SaveDataBinary)"]
        Hashes["Hashes[10]<br/>(ulong array)"]
    end
    
    subgraph "SaveDataBinary Schema"
        IntTable["IntTable<br/>(IntSaveDataUnit[])"]
        UIntTable["UIntTable<br/>(UIntSaveDataUnit[])"]
        BoolTable["BoolTable<br/>(BoolSaveDataUnit[])"]
        FloatTable["FloatTable<br/>(FloatSaveDataUnit[])"]
        Other["8 more typed tables..."]
    end
    
    SD1 --> SGF
    SD2 --> SGF
    SD3 --> SGF
    
    SGF --> B1
    SGF --> SlotData
    SGF --> Hashes
    
    B1 --> IntTable
    B1 --> UIntTable
    B1 --> BoolTable
    B1 --> FloatTable
    B1 --> Other
    
    SlotData --> IntTable
    SlotData --> UIntTable
    SlotData --> BoolTable
    SlotData --> FloatTable
    SlotData --> Other
```

Sources: [GBFRDataTools.SaveFile/SaveFile.cs:16-72](), [GBFRQuestClearChecker/Program.cs:13-18]()

### SaveGameFile Class

The `SaveGameFile` class is the primary interface for loading and accessing save file data. It parses the binary file format and provides access to structured game data.

| Property | Type | Description |
|----------|------|-------------|
| `Binary1` | `SaveDataBinary` | First data section (purpose not fully documented) |
| `SlotData` | `SaveDataBinary` | Main save slot data containing player progress |
| `Hashes` | `ulong[]` | Array of 10 hash values for integrity verification |

**Key Methods:**

- `FromFile(string fileName)`: Static factory method that loads a save file from disk
- `GetSlotUnitByType(UnitType type)`: Retrieves a specific data unit by its type identifier
- `CheckCurrentHash(Span<byte> slotDataBuffer)`: Verifies save file integrity using stored hashes
- `FixCurrentHash(Span<byte> slotDataBuffer)`: Recalculates and updates hash values

Sources: [GBFRDataTools.SaveFile/SaveFile.cs:16-174]()

---

## Data Organization

### UnitType Enumeration

Save file data is organized into typed units, each identified by a `UnitType` enum value. These units represent different categories of game state, such as quest progress, weapon inventory, character stats, and system flags.

**Common UnitType Values:**

| UnitType | ID | Data Type | Description |
|----------|-----|-----------|-------------|
| `SAVEDATA_HASHSEED` | 1003 | UInt | Random seed for hash verification |
| `QUESTSYSTEM_QUEST_IDS` | 2570 | UInt[512] | Quest identifiers |
| `QUESTSYSTEM_QUEST_COMPLETECOUNT` | 2571 | UInt[512] | Quest completion counts |
| `QUESTSYSTEM_QUEST_FLAGS` | 2574 | UInt[512] | Quest status flags |
| `WEAPONMANAGER_WEAPON_ID` | 2803 | UInt | Weapon ID hashes |

The quest system reserves 512 entries for tracking quest completion and status across multiple parallel arrays indexed by the same slot number.

Sources: [GBFRDataTools.SaveFile/SaveFile.cs:176-231]()

### SaveDataBinary Structure

The `SaveDataBinary` FlatBuffers schema defines multiple typed tables for storing different data types. Each table contains an array of data units specific to that type:

**Data Unit Access Pattern Diagram**

```mermaid
graph LR
    subgraph "SaveGameFile"
        GetUnit["GetSlotUnitByType(UnitType)"]
    end
    
    subgraph "SaveDataBinary.SlotData"
        IntTbl["IntTable"]
        UIntTbl["UIntTable"]
        BoolTbl["BoolTable"]
        FloatTbl["FloatTable"]
        ByteTbl["ByteTable"]
        UByteTbl["UByteTable"]
        ShortTbl["ShortTable"]
        UShortTbl["UShortTable"]
        LongTbl["LongTable"]
        ULongTbl["ULongTable"]
    end
    
    GetUnit --> IntTbl
    GetUnit --> UIntTbl
    GetUnit --> BoolTbl
    GetUnit --> FloatTbl
    GetUnit --> ByteTbl
    GetUnit --> UByteTbl
    GetUnit --> ShortTbl
    GetUnit --> UShortTbl
    GetUnit --> LongTbl
    GetUnit --> ULongTbl
```

The `GetSlotUnitByType` method searches through all typed tables to find the unit matching the requested `UnitType`, returning it as a polymorphic object.

Sources: [GBFRDataTools.SaveFile/SaveFile.cs:140-174]()

---

## Hash Verification System

Save files implement an integrity verification mechanism using XXHash64 to detect corruption or tampering. The system uses a sophisticated multi-section hashing approach.

**Hash Verification Process Diagram**

```mermaid
graph TB
    subgraph "Hash Storage"
        HashArray["Hashes[10]<br/>(stored at end of SlotData)"]
        HashSeed["SAVEDATA_HASHSEED unit<br/>(random uint value)"]
    end
    
    subgraph "Hash Section Info"
        HSI["HashSectionInfos[10]<br/>(StartOffset, SubSize)"]
    end
    
    subgraph "Verification Logic"
        CalcIdx["Calculate index:<br/>hashSeed % 10"]
        GetSection["Get section data using<br/>HashSectionInfos[idx]"]
        CalcHash["XXHash64.Hash(section,<br/>XXHASH64_SAVE_SEED)"]
        Compare["Compare with<br/>Hashes[idx]"]
    end
    
    subgraph "Result"
        Valid["Valid Save"]
        Invalid["Corrupted/Modified"]
    end
    
    HashSeed --> CalcIdx
    CalcIdx --> HSI
    HSI --> GetSection
    GetSection --> CalcHash
    CalcHash --> Compare
    HashArray --> Compare
    
    Compare -->|Match| Valid
    Compare -->|Mismatch| Invalid
```

### Hash Calculation Details

The save file is divided into 10 overlapping sections, each with a specific start offset and sub-size. The hash seed (stored as `SAVEDATA_HASHSEED`) determines which section's hash is validated on load:

```
index = hashSeed % 10
section = slotDataBuffer[startOffset : (hashesOffset - (startOffset + subSize))]
calculatedHash = XXHash64.Hash(section, 0x2F1A43EBCD)
```

This approach prevents simple hash recalculation by an attacker without knowledge of which section is being validated. If verification fails, the `FixCurrentHash` method can recalculate the correct hash value.

Sources: [GBFRDataTools.SaveFile/SaveFile.cs:18-138](), [GBFRDataTools.SaveFile/SaveFile.cs:25-37]()

**Hash Section Configuration Table**

| Index | StartOffset | SubSize |
|-------|-------------|---------|
| 0 | 0x58 | 0x80 |
| 1 | 0x30 | 0xA0 |
| 2 | 0x28 | 0x30 |
| 3 | 0x38 | 0xC0 |
| 4 | 0x40 | 0xB0 |
| 5 | 0x68 | 0x50 |
| 6 | 0x48 | 0x60 |
| 7 | 0x70 | 0x90 |
| 8 | 0x50 | 0x40 |
| 9 | 0x60 | 0x70 |

Sources: [GBFRDataTools.SaveFile/SaveFile.cs:25-37]()

---

## Quest Clear Checker Utility

The `GBFRQuestClearChecker` project provides a command-line utility for analyzing quest completion statistics from save files. It extracts quest completion data and generates human-readable reports.

**Quest Clear Checker Workflow**

```mermaid
graph TB
    Start["Program Start"]
    
    subgraph "Input"
        SaveDir["%LOCALAPPDATA%\GBFR\Saved\SaveGames\"]
        SelectSlot["User selects save slot 1-3"]
        LoadCSV["Load quest_id.csv<br/>(quest hash to name mapping)"]
    end
    
    subgraph "Data Extraction"
        LoadSave["SaveGameFile.FromFile()"]
        GetQuestIds["GetSlotUnitByType(<br/>QUESTSYSTEM_QUEST_IDS)"]
        GetCounts["GetSlotUnitByType(<br/>QUESTSYSTEM_QUEST_COMPLETECOUNT)"]
    end
    
    subgraph "Processing"
        BuildMap["Build dictionary:<br/>questId => completionCount"]
        CalcTotal["Calculate total clears"]
        SortDesc["Sort by completion count DESC"]
    end
    
    subgraph "Output"
        DisplayTotal["Display total quest clears"]
        DisplayBreakdown["Display per-quest breakdown<br/>with percentages"]
    end
    
    Start --> SaveDir
    SaveDir --> SelectSlot
    SelectSlot --> LoadCSV
    LoadCSV --> LoadSave
    LoadSave --> GetQuestIds
    LoadSave --> GetCounts
    GetQuestIds --> BuildMap
    GetCounts --> BuildMap
    BuildMap --> CalcTotal
    CalcTotal --> SortDesc
    SortDesc --> DisplayTotal
    DisplayTotal --> DisplayBreakdown
```

The utility reads quest ID and completion count arrays (512 entries each) from the save file, maps quest IDs to human-readable names using CSV data, and displays statistics including total clears and per-quest percentages.

Sources: [GBFRQuestClearChecker/Program.cs:1-99]()

### Example Output Format

```
Total Quest Clears: 1543
---------------------------
Main Quest 01-01 - 245 (15.88%)
Main Quest 01-02 - 198 (12.83%)
Side Quest A - 89 (5.77%)
...
Uncleared Quest - No Clears
```

The utility calculates each quest's completion percentage relative to the total number of quest clears across all quests.

Sources: [GBFRQuestClearChecker/Program.cs:69-96]()

---

## Project Dependencies

The save file system has minimal dependencies, focusing on binary parsing and FlatBuffers serialization:

**Save File System Dependencies Diagram**

```mermaid
graph TB
    subgraph "Applications"
        Checker["GBFRQuestClearChecker<br/>(Console Application)"]
    end
    
    subgraph "Core Library"
        SaveFile["GBFRDataTools.SaveFile<br/>(Save Parsing Library)"]
    end
    
    subgraph "Dependencies"
        FlatBuffers["GBFRDataTools.FlatBuffers<br/>(SaveDataBinary schema)"]
        Hashing["GBFRDataTools.Hashing<br/>(XXHash64)"]
        BinaryData["Syroot.BinaryData<br/>(Binary I/O)"]
        CsvHelper["CsvHelper<br/>(CSV parsing)"]
    end
    
    Checker --> SaveFile
    Checker --> CsvHelper
    
    SaveFile --> FlatBuffers
    SaveFile --> Hashing
    SaveFile --> BinaryData
```

The `GBFRDataTools.SaveFile` project is self-contained and does not depend on other GBFRDataTools subsystems like the Archive or Database systems, making it suitable for standalone save file analysis tools.

Sources: [GBFRDataTools.SaveFile/GBFRDataTools.SaveFile.csproj:1-16](), [GBFRQuestClearChecker/GBFRQuestClearChecker.csproj:1-27]()

---

## Usage Examples

### Loading a Save File

```csharp
string savePath = Path.Combine(
    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
    "GBFR", "Saved", "SaveGames", "SaveData1.dat"
);

SaveGameFile saveFile = SaveGameFile.FromFile(savePath);
```

Sources: [GBFRDataTools.SaveFile/SaveFile.cs:39-72](), [GBFRQuestClearChecker/Program.cs:13-49]()

### Retrieving Quest Data

```csharp
UIntSaveDataUnit questIds = saveFile.GetSlotUnitByType(UnitType.QUESTSYSTEM_QUEST_IDS) 
    as UIntSaveDataUnit;
    
UIntSaveDataUnit completeCounts = saveFile.GetSlotUnitByType(UnitType.QUESTSYSTEM_QUEST_COMPLETECOUNT) 
    as UIntSaveDataUnit;

for (int i = 0; i < 512; i++)
{
    uint questId = questIds.ValueData[i];
    uint completionCount = completeCounts.ValueData[i];
    // Process quest data
}
```

Sources: [GBFRQuestClearChecker/Program.cs:50-78]()

### Verifying Save Integrity

```csharp
byte[] slotDataBuffer = /* read from file */;
bool isValid = saveFile.CheckCurrentHash(slotDataBuffer);

if (!isValid)
{
    saveFile.FixCurrentHash(slotDataBuffer);
    // Save file was corrupted and has been repaired
}
```

Sources: [GBFRDataTools.SaveFile/SaveFile.cs:68-69](), [GBFRDataTools.SaveFile/SaveFile.cs:80-138]()

---

