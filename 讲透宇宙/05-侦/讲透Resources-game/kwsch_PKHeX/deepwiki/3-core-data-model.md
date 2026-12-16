<!-- source: DeepWiki mcp.deepwiki.com · repo kwsch/PKHeX · page 3 Core Data Model · fetched 2026-11-16 -->

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKHeX.Core/PKM/BK4.cs](PKHeX.Core/PKM/BK4.cs)
- [PKHeX.Core/PKM/CK3.cs](PKHeX.Core/PKM/CK3.cs)
- [PKHeX.Core/PKM/HOME/PKH.cs](PKHeX.Core/PKM/HOME/PKH.cs)
- [PKHeX.Core/PKM/PA8.cs](PKHeX.Core/PKM/PA8.cs)
- [PKHeX.Core/PKM/PB7.cs](PKHeX.Core/PKM/PB7.cs)
- [PKHeX.Core/PKM/PB8.cs](PKHeX.Core/PKM/PB8.cs)
- [PKHeX.Core/PKM/PK1.cs](PKHeX.Core/PKM/PK1.cs)
- [PKHeX.Core/PKM/PK2.cs](PKHeX.Core/PKM/PK2.cs)
- [PKHeX.Core/PKM/PK3.cs](PKHeX.Core/PKM/PK3.cs)
- [PKHeX.Core/PKM/PK4.cs](PKHeX.Core/PKM/PK4.cs)
- [PKHeX.Core/PKM/PK5.cs](PKHeX.Core/PKM/PK5.cs)
- [PKHeX.Core/PKM/PK6.cs](PKHeX.Core/PKM/PK6.cs)
- [PKHeX.Core/PKM/PK7.cs](PKHeX.Core/PKM/PK7.cs)
- [PKHeX.Core/PKM/PK8.cs](PKHeX.Core/PKM/PK8.cs)
- [PKHeX.Core/PKM/PK9.cs](PKHeX.Core/PKM/PK9.cs)
- [PKHeX.Core/PKM/PKM.cs](PKHeX.Core/PKM/PKM.cs)
- [PKHeX.Core/PKM/Shared/G6PKM.cs](PKHeX.Core/PKM/Shared/G6PKM.cs)
- [PKHeX.Core/PKM/Shared/G8PKM.cs](PKHeX.Core/PKM/Shared/G8PKM.cs)
- [PKHeX.Core/PKM/XK3.cs](PKHeX.Core/PKM/XK3.cs)
- [PKHeX.Core/Saves/SAV1.cs](PKHeX.Core/Saves/SAV1.cs)
- [PKHeX.Core/Saves/SAV2.cs](PKHeX.Core/Saves/SAV2.cs)
- [PKHeX.Core/Saves/SAV3.cs](PKHeX.Core/Saves/SAV3.cs)
- [PKHeX.Core/Saves/SAV3Colosseum.cs](PKHeX.Core/Saves/SAV3Colosseum.cs)
- [PKHeX.Core/Saves/SAV3RSBox.cs](PKHeX.Core/Saves/SAV3RSBox.cs)
- [PKHeX.Core/Saves/SAV3XD.cs](PKHeX.Core/Saves/SAV3XD.cs)
- [PKHeX.Core/Saves/SAV4.cs](PKHeX.Core/Saves/SAV4.cs)
- [PKHeX.Core/Saves/SAV4BR.cs](PKHeX.Core/Saves/SAV4BR.cs)
- [PKHeX.Core/Saves/SAV5.cs](PKHeX.Core/Saves/SAV5.cs)
- [PKHeX.Core/Saves/SAV6.cs](PKHeX.Core/Saves/SAV6.cs)
- [PKHeX.Core/Saves/SAV7.cs](PKHeX.Core/Saves/SAV7.cs)
- [PKHeX.Core/Saves/SAV7b.cs](PKHeX.Core/Saves/SAV7b.cs)
- [PKHeX.Core/Saves/SaveFile.cs](PKHeX.Core/Saves/SaveFile.cs)

</details>



The Core Data Model forms the foundation of PKHeX's save file editing capabilities. It defines the fundamental data structures for representing Pokémon entities (`PKM`) and save files (`SaveFile`) across all nine generations of Pokémon games, along with the binary serialization, encryption, and validation logic that enables reading and writing game data.

**Scope**: This page covers the high-level architecture of the PKM and SaveFile class hierarchies, their binary data representation, and the patterns used for generation-specific implementations. For detailed information on specific aspects:
- PKM class implementations and conversions: see [PKM Class Hierarchy](#3.1)
- Pokémon editing utilities and business logic: see [Pokémon Editing](#3.2)
- SaveFile implementations and storage patterns: see [SaveFile Class Hierarchy](#3.3)

## Architecture Overview

PKHeX's data model consists of two primary class hierarchies that work together to provide a unified interface for handling Pokémon data across all game generations:

```mermaid
graph TB
    subgraph "PKM Entity Hierarchy"
        PKM["PKM<br/>(abstract base)"]
        GBPKML["GBPKML<br/>(Gen 1-2 base)"]
        G3PKM["G3PKM<br/>(Gen 3 base)"]
        G4PKM["G4PKM<br/>(Gen 4 base)"]
        G6PKM["G6PKM<br/>(Gen 6+ base)"]
        G8PKM["G8PKM<br/>(Gen 8 base)"]
        
        PKM --> GBPKML
        PKM --> G3PKM
        PKM --> G4PKM
        PKM --> G6PKM
        PKM --> G8PKM
        
        GBPKML --> PK1["PK1"]
        GBPKML --> PK2["PK2"]
        G3PKM --> PK3["PK3"]
        G3PKM --> XK3["XK3<br/>(XD)"]
        G3PKM --> CK3["CK3<br/>(Colosseum)"]
        G4PKM --> PK4["PK4"]
        G4PKM --> BK4["BK4<br/>(Battle Rev)"]
        G6PKM --> PK5["PK5"]
        G6PKM --> PK6["PK6"]
        G6PKM --> PK7["PK7"]
        G6PKM --> PB7["PB7<br/>(Let's Go)"]
        G8PKM --> PK8["PK8"]
        G8PKM --> PB8["PB8<br/>(BDSP)"]
        G8PKM --> PA8["PA8<br/>(Legends)"]
        G8PKM --> PK9["PK9"]
    end
    
    subgraph "SaveFile Hierarchy"
        SaveFile["SaveFile<br/>(abstract base)"]
        SAV_BEEF["SAV_BEEF<br/>(Block-based saves)"]
        
        SaveFile --> SAV1["SAV1"]
        SaveFile --> SAV2["SAV2"]
        SaveFile --> SAV3["SAV3"]
        SaveFile --> SAV3XD["SAV3XD"]
        SaveFile --> SAV3Colosseum["SAV3Colosseum"]
        SaveFile --> SAV4["SAV4"]
        SaveFile --> SAV4BR["SAV4BR"]
        SaveFile --> SAV5["SAV5"]
        SaveFile --> SAV_BEEF
        
        SAV_BEEF --> SAV6["SAV6"]
        SAV_BEEF --> SAV7["SAV7"]
        SAV_BEEF --> SAV7b["SAV7b"]
    end
    
    subgraph "Relationship"
        SaveFile -.contains.-> PKM
    end
    
    style PKM fill:#f9f9f9
    style SaveFile fill:#f9f9f9
    style SAV_BEEF fill:#f0f0f0
```

**Diagram 1: Core Data Model Class Hierarchies**

The architecture uses abstract base classes (`PKM`, `SaveFile`) to define common interfaces, with generation-specific intermediate classes (e.g., `G3PKM`, `G6PKM`) that share implementation details across related formats, and concrete implementations for each specific game format.

**Sources**: [PKHeX.Core/PKM/PKM.cs:8-14](), [PKHeX.Core/Saves/SaveFile.cs:8-11]()

## Binary Data Foundation

All PKM and SaveFile objects are fundamentally backed by binary data stored in byte arrays or `Memory<byte>` structures. This design reflects the fact that these objects are serialization wrappers around the actual game data formats.

```mermaid
graph LR
    RawFile["Raw File Bytes<br/>(*.sav, *.pk*, etc)"]
    Encrypted["Encrypted Data<br/>(byte[])"]
    Decrypted["Decrypted Memory&lt;byte&gt;<br/>(Data property)"]
    TypedObject["Typed Object<br/>(PKM or SaveFile)"]
    Properties["Strongly-Typed Properties<br/>(Species, TID, etc)"]
    
    RawFile -->|"Load"| Encrypted
    Encrypted -->|"DecryptPKM() or<br/>SaveFile constructor"| Decrypted
    Decrypted -->|"Wraps"| TypedObject
    TypedObject -->|"Accesses via<br/>BinaryPrimitives"| Properties
    
    Properties -->|"Write via<br/>BinaryPrimitives"| Decrypted
    Decrypted -->|"Encrypt()<br/>or Write()"| Encrypted
    Encrypted -->|"Save"| RawFile
```

**Diagram 2: Binary Data Flow**

### Memory Management Pattern

Both `PKM` and `SaveFile` maintain their data in a `Memory<byte>` buffer, with derived classes accessing this buffer through the `Data` property:

| Class | Memory Storage | Access Pattern |
|-------|---------------|----------------|
| `PKM` | `protected readonly Memory<byte> Raw` | `public Span<byte> Data => Raw.Span` |
| `SaveFile` | `public readonly Memory<byte> Buffer` | `public Span<byte> Data => Buffer.Span` |

**Sources**: [PKHeX.Core/PKM/PKM.cs:26-27](), [PKHeX.Core/Saves/SaveFile.cs:13-14]()

### Encryption and Data Sizes

PKM objects exist in two formats with different sizes:

| Format | Purpose | Typical Size | Notes |
|--------|---------|--------------|-------|
| **Stored** | Box storage | 80-136 bytes (gen-specific) | Compact, minimal data |
| **Party** | Party/battle data | 100-344 bytes (gen-specific) | Includes battle stats, status |

```csharp
// From PKM.cs
public abstract int SIZE_PARTY { get; }
public abstract int SIZE_STORED { get; }

public virtual byte[] EncryptedPartyData => Encrypt().AsSpan()[..SIZE_PARTY].ToArray();
public virtual byte[] EncryptedBoxData => Encrypt().AsSpan()[..SIZE_STORED].ToArray();
```

SaveFile objects decrypt/encrypt PKM data using generation-specific methods:

```mermaid
graph LR
    BoxData["Box Slot Data<br/>(Encrypted)"]
    DecryptMethod["DecryptPKM(byte[])<br/>(Generation-specific)"]
    RawPKM["Raw PKM bytes<br/>(Decrypted)"]
    PKMObject["PKM Object<br/>(GetPKM)"]
    
    BoxData --> DecryptMethod
    DecryptMethod --> RawPKM
    RawPKM --> PKMObject
    
    PKMObject -->|"Encrypt()"| BoxData
```

**Diagram 3: PKM Encryption/Decryption Flow**

**Sources**: [PKHeX.Core/PKM/PKM.cs:16-17,32-35](), [PKHeX.Core/Saves/SaveFile.cs:289-304]()

## Generation-Specific Format Handling

The codebase uses a three-tier inheritance pattern to handle format differences:

### Tier 1: Abstract Base Classes

The `PKM` and `SaveFile` abstract classes define the common interface that all formats must implement:

```mermaid
classDiagram
    class PKM {
        <<abstract>>
        +Memory~byte~ Raw
        +Span~byte~ Data
        +abstract ushort Species
        +abstract uint ID32
        +abstract byte Gender
        +abstract int HeldItem
        +abstract GameVersion Version
        +abstract PKM Clone()
        +abstract RefreshChecksum()
        +GetIVs(Span~int~)
        +SetIVs(ReadOnlySpan~int~)
    }
    
    class SaveFile {
        <<abstract>>
        +Memory~byte~ Buffer
        +Span~byte~ Data
        +abstract int BoxCount
        +abstract GameVersion Version
        +abstract string OT
        +abstract SetChecksums()
        +GetBoxSlotAtIndex(int, int)
        +SetBoxSlotAtIndex(PKM, int, int)
        +PartyData : IList~PKM~
        +BoxData : IList~PKM~
    }
```

**Diagram 4: Abstract Base Class Contracts**

**Sources**: [PKHeX.Core/PKM/PKM.cs:14-154](), [PKHeX.Core/Saves/SaveFile.cs:11-96]()

### Tier 2: Intermediate Base Classes

Intermediate classes group related formats that share implementation patterns:

| Intermediate Class | Generations | Purpose |
|-------------------|-------------|---------|
| `GBPKML` | 1-2 | Shared Game Boy format logic (DVs, stat calculations) |
| `G3PKM` | 3 | Gen 3 format (GBA/GameCube) |
| `G4PKM` | 4 | Gen 4 format (DS) |
| `G6PKM` | 5-7 | Modern format base (introduced in Gen 6, used through Gen 7) |
| `G8PKM` | 8-9 | Gen 8+ format (Switch era) |

**Sources**: Files with names matching these patterns in PKHeX.Core/PKM/

### Tier 3: Concrete Implementations

Each game or game family has a concrete implementation (e.g., `PK7`, `SAV7SM`, `SAV7USUM`) that provides:
- Binary data layout specifications
- Encryption/decryption algorithms
- Checksum calculations
- Game-specific features

**Sources**: [PKHeX.Core/PKM/PK7.cs:1-8](), [PKHeX.Core/Saves/SAV7.cs:1-10]()

## Data Access Patterns

### Property Accessors with Binary Primitives

Properties read and write directly to the underlying byte array using `System.Buffers.Binary.BinaryPrimitives`:

```csharp
// Example from PK7.cs
public override ushort Species
{
    get => ReadUInt16LittleEndian(Data[0x08..]);
    set => WriteUInt16LittleEndian(Data[0x08..], value);
}

public override uint ID32
{
    get => ReadUInt32LittleEndian(Data[0x0C..]);
    set => WriteUInt32LittleEndian(Data[0x0C..], value);
}
```

This pattern ensures:
- Zero-copy access to binary data
- Type-safe property interfaces
- Automatic endianness handling
- Direct memory manipulation for performance

**Sources**: [PKHeX.Core/PKM/PK7.cs:57-73]()

### Checksum and Validation

Both PKM and SaveFile implement checksum validation to detect corruption:

```mermaid
graph TB
    subgraph "PKM Validation"
        PKM_Data["PKM.Data<br/>(byte array)"]
        PKM_Calc["CalculateChecksum()"]
        PKM_Stored["Stored Checksum<br/>(in data)"]
        PKM_Valid{"ChecksumValid"}
        
        PKM_Data --> PKM_Calc
        PKM_Calc --> PKM_Valid
        PKM_Stored --> PKM_Valid
    end
    
    subgraph "SaveFile Validation"
        SAV_Blocks["Multiple Data Blocks"]
        SAV_Calc["Block-specific checksum<br/>(CRC16, SHA1, etc)"]
        SAV_Valid{"ChecksumsValid"}
        
        SAV_Blocks --> SAV_Calc
        SAV_Calc --> SAV_Valid
    end
```

**Diagram 5: Checksum Validation Pattern**

| Generation | PKM Checksum | SaveFile Checksum |
|------------|--------------|-------------------|
| Gen 1-2 | None | Simple byte sum |
| Gen 3 | 16-bit checksum | 16-bit per sector |
| Gen 4-5 | 16-bit checksum | CRC16-CCITT |
| Gen 6+ | 16-bit checksum | Block-based with magic values |

**Sources**: [PKHeX.Core/PKM/PKM.cs:609-615](), [PKHeX.Core/Saves/SaveFile.cs:61-62](), [PKHeX.Core/Saves/SAV3.cs:232-254](), [PKHeX.Core/Saves/SAV4.cs:111-178]()

## SaveFile-PKM Relationship

SaveFile objects contain and manage collections of PKM objects:

```mermaid
graph TB
    SaveFile["SaveFile"]
    BoxData["BoxData<br/>IList&lt;PKM&gt;"]
    PartyData["PartyData<br/>IList&lt;PKM&gt;"]
    
    subgraph "Box Storage"
        BoxBuffer["BoxBuffer<br/>(Span&lt;byte&gt;)"]
        BoxSlot1["Box 1 Slot 1<br/>(encrypted bytes)"]
        BoxSlot2["Box 1 Slot 2"]
        BoxSlotN["..."]
        
        BoxBuffer --> BoxSlot1
        BoxBuffer --> BoxSlot2
        BoxBuffer --> BoxSlotN
    end
    
    subgraph "Party Storage"
        PartyBuffer["PartyBuffer<br/>(Span&lt;byte&gt;)"]
        PartySlot1["Party Slot 1<br/>(encrypted bytes)"]
        PartySlot2["Party Slot 2"]
        PartySlotM["..."]
        
        PartyBuffer --> PartySlot1
        PartyBuffer --> PartySlot2
        PartyBuffer --> PartySlotM
    end
    
    SaveFile --> BoxData
    SaveFile --> PartyData
    SaveFile --> BoxBuffer
    SaveFile --> PartyBuffer
    
    BoxData -.GetBoxSlotAtIndex.-> BoxSlot1
    BoxData -.SetBoxSlotAtIndex.-> BoxSlot1
    PartyData -.GetPartySlotAtIndex.-> PartySlot1
    PartyData -.SetPartySlotAtIndex.-> PartySlot1
```

**Diagram 6: SaveFile Storage Organization**

### Key Access Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `GetBoxSlotAtIndex(box, slot)` | Read PKM from box storage | `PKM` |
| `SetBoxSlotAtIndex(pk, box, slot)` | Write PKM to box storage | `void` |
| `GetPartySlotAtIndex(index)` | Read PKM from party | `PKM` |
| `SetPartySlotAtIndex(pk, index)` | Write PKM to party | `void` |
| `GetBoxOffset(box)` | Calculate byte offset for box | `int` |
| `GetPartyOffset(slot)` | Calculate byte offset for party slot | `int` |

**Sources**: [PKHeX.Core/Saves/SaveFile.cs:154-206,213-233,421-584]()

### Slot Import Settings

When setting PKM data into a SaveFile, the `EntityImportSettings` structure controls automatic updates:

```csharp
public readonly record struct EntityImportSettings(
    EntityImportOption UpdateToSaveFile,  // Adapt PKM to save file (handler, form)
    EntityImportOption UpdatePokeDex,     // Mark as seen/caught in Pokédex
    EntityImportOption UpdateRecord       // Update capture records
);
```

**Sources**: [PKHeX.Core/Saves/SaveFile.cs:284-334]()

## Context and Generation Detection

Each PKM and SaveFile exposes its generation and context:

```mermaid
graph LR
    Context["EntityContext enum"]
    Gen1["Gen1"]
    Gen2["Gen2"]
    Gen3["Gen3"]
    Gen4["Gen4"]
    Gen5["Gen5"]
    Gen6["Gen6"]
    Gen7["Gen7"]
    Gen7b["Gen7b (Let's Go)"]
    Gen8["Gen8"]
    Gen8a["Gen8a (Legends)"]
    Gen8b["Gen8b (BDSP)"]
    Gen9["Gen9"]
    
    Context --> Gen1
    Context --> Gen2
    Context --> Gen3
    Context --> Gen4
    Context --> Gen5
    Context --> Gen6
    Context --> Gen7
    Context --> Gen7b
    Context --> Gen8
    Context --> Gen8a
    Context --> Gen8b
    Context --> Gen9
```

**Diagram 7: EntityContext Enumeration**

Both classes provide:

```csharp
public abstract EntityContext Context { get; }
public abstract byte Generation { get; }
public abstract GameVersion Version { get; set; }
```

This enables format-agnostic code that can handle any generation:

```csharp
if (pk.Generation >= 6)
    // Use Gen 6+ features
    
if (sav.Context == EntityContext.Gen3)
    // Use Gen 3-specific logic
```

**Sources**: [PKHeX.Core/PKM/PKM.cs:48-49](), [PKHeX.Core/Saves/SaveFile.cs:64]()

## String Encoding

Different generations use different string encodings, abstracted through the `IStringConverter` interface:

| Generation | Encoding | Max Trainer Name | Max Nickname |
|------------|----------|------------------|--------------|
| 1-2 (JP) | Custom 8-bit | 5 | 5 |
| 1-2 (INT) | Custom 8-bit | 7 | 10 |
| 3 | Custom 8-bit | 7 | 10 |
| 4 | UTF-16LE | 7 | 10 |
| 5+ | UTF-16LE | 7-12 (gen-specific) | 10-12 (gen-specific) |

Both PKM and SaveFile implement:

```csharp
public abstract string GetString(ReadOnlySpan<byte> data);
public abstract int SetString(Span<byte> destBuffer, ReadOnlySpan<char> value, 
                               int maxLength, StringConverterOption option);
```

**Sources**: [PKHeX.Core/PKM/PKM.cs:149-154](), [PKHeX.Core/Saves/SaveFile.cs:76-78]()

## Summary

The Core Data Model provides a robust foundation for PKHeX through:

1. **Binary-first design**: Direct memory manipulation of game data formats
2. **Polymorphic hierarchies**: Abstract base classes with generation-specific implementations
3. **Unified interfaces**: Common property names across all generations where applicable
4. **Type safety**: Strongly-typed properties over raw byte arrays
5. **Validation**: Checksum verification for data integrity
6. **Extensibility**: Easy addition of new game formats through inheritance

This architecture enables PKHeX to handle 20+ years of Pokémon game formats through a consistent API while respecting the unique binary layouts and features of each generation.

**Sources**: [PKHeX.Core/PKM/PKM.cs](), [PKHeX.Core/Saves/SaveFile.cs]()

---

