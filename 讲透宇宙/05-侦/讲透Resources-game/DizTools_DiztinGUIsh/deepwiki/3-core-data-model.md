<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 3 Core Data Model · fetched 2026-11-16 -->

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/Diz.Core.csproj](Diz.Core/Diz.Core.csproj)
- [Diz.Core/model/RomBytes.cs](Diz.Core/model/RomBytes.cs)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Core/util/RomUtil.cs](Diz.Core/util/RomUtil.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)
- [Diz.Test/Diz.Test.csproj](Diz.Test/Diz.Test.csproj)

</details>



This page documents the central data structures that represent a DiztinGUIsh disassembly project in memory: the `Data` class, the `RomBytes` collection, and the per-byte annotation system stored in each `RomByte`. These structures are the shared domain model that all other layers—controllers, CPU modules, exporters, and the UI—read from and write to.

For SNES address translation and memory mapping modes, see [SNES Memory Map and Address Conversion](#3.1). For a detailed breakdown of all `FlagType` and `InOutPoint` values and how they affect disassembly output, see [ROM Byte Flags and Metadata](#3.2). For how `Data` is serialized to and from `.diz` project files, see [Project Files](#6).

---

## Overview

A DiztinGUIsh project consists of three categories of information:

1. **ROM content** — the raw bytes loaded from the `.smc`/`.sfc` file.
2. **Per-byte annotations** — metadata attached to every byte (what it is, what CPU state was active).
3. **Global annotations** — comments, labels, and regions keyed to SNES addresses.

All of this is unified in the `Data` class ([Diz.Core/model/snes/Data.cs:13-244]()).

---

## Class Relationship Diagram

**Figure 1 — Core Data Model class relationships**

```mermaid
classDiagram
    class Data {
        +RomMapMode RomMapMode
        +RomSpeed RomSpeed
        +RomBytes RomBytes
        +SortedDictionary~int_string~ Comments
        +ObservableCollection~IRegion~ Regions
        +LabelsServiceWithTemp Labels
        +IDataStoreProvider~IArchitectureApi~ Apis
        +IDataStoreProvider~IDataTag~ Tags
        +ConvertPCtoSnes(offset) int
        +ConvertSnesToPc(address) int
        +GetComment(snesAddress) string
        +GetCommentText(snesAddress) string
        +AddComment(i, v, overwrite)
        +GetRegion(snesAddress) IRegion
        +Mark(markAction, offset, count) int
    }

    class RomBytes {
        +ObservableCollection~RomByte~ Bytes
        +int Count
        +bool SendNotificationChangedEvents
        +Add(RomByte)
        +Create(int size)
        +SetFrom(RomByte[])
        +SetBytesFrom(IReadOnlyList~byte~, int)
    }

    class RomByte {
        +byte Rom
        +FlagType TypeFlag
        +InOutPoint Point
        +bool MFlag
        +bool XFlag
        +byte DataBank
        +int DirectPage
        +Architecture Arch
    }

    class Region {
        +int StartSnesAddress
        +int EndSnesAddress
        +string RegionName
        +string ContextToApply
        +int Priority
        +bool ExportSeparateFile
    }

    class LabelsServiceWithTemp {
    }

    class IData {
        <<interface>>
    }
    class IRomBytesProvider {
        <<interface>>
    }
    class IRegionProvider {
        <<interface>>
    }

    Data ..|> IData
    Data ..|> IRomBytesProvider
    Data ..|> IRegionProvider
    Data "1" --> "1" RomBytes : romBytes
    RomBytes "1" --> "*" RomByte : Bytes
    Data "1" --> "*" Region : regions
    Data "1" --> "1" LabelsServiceWithTemp : Labels
```

Sources: [Diz.Core/model/snes/Data.cs:13-244](), [Diz.Core/model/RomBytes.cs:13-139](), [Diz.Core.Interfaces/OtherInterfaces.cs:1-34]()

---

## The `Data` Class

`Data` ([Diz.Core/model/snes/Data.cs:13-244]()) is the root object of a project. It implements `IData` and several narrower provider interfaces. Its primary fields are:

| Field | Type | Address Space | Description |
|-------|------|--------------|-------------|
| `RomBytes` | `RomBytes` | PC (file offset) | Indexed byte array; each entry is a `RomByte` with raw value + annotations |
| `Comments` | `SortedDictionary<int, string>` | SNES | User-supplied comment strings, keyed by SNES address |
| `Regions` | `ObservableCollection<IRegion>` | SNES | Named ranges used to partition the address space for export |
| `Labels` | `LabelsServiceWithTemp` | SNES | Permanent and transient labels; see [Label Management](#5) |
| `RomMapMode` | `RomMapMode` | — | LoROM, HiROM, ExHiROM, etc. |
| `RomSpeed` | `RomSpeed` | — | SlowROM or FastROM |
| `Apis` | `IDataStoreProvider<IArchitectureApi>` | — | CPU-specific API extensions (e.g. the 65816 API) |
| `Tags` | `IDataStoreProvider<IDataTag>` | — | Extensible per-project tag data |

`RomBytes` is stored using PC (file offset) addresses because ROM data is always addressable as a flat file. `Comments` and `Labels` use SNES addresses because memory constructs such as WRAM cannot be represented as PC offsets.

> **Note:** The comment in `Data.cs` acknowledges that `RomMapMode` and `RomSpeed` are SNES-specific and are candidates for eventual extraction to a subclass. The current design keeps them on `Data` for practical reasons.

Sources: [Diz.Core/model/snes/Data.cs:13-90]()

---

## `RomBytes` Collection

`RomBytes` ([Diz.Core/model/RomBytes.cs:13-139]()) wraps an `ObservableCollection<RomByte>` and implements `IRomBytes<RomByte>`. It provides:

- Integer indexer (`this[int i]`) for direct `RomByte` access
- `Create(int size)` — allocates a fixed-size collection of blank `RomByte` entries
- `SetFrom(RomByte[])` — bulk-replaces the collection and caches each byte's PC offset
- `SendNotificationChangedEvents` — a toggle that suppresses change notifications during bulk operations (e.g., trace log import)

Changes to any `RomByte` property propagate upward through `PropertyChanged` events; collection additions/removals fire `CollectionChanged`. This event chain is what triggers UI refresh in the WinForms layer.

Sources: [Diz.Core/model/RomBytes.cs:13-139]()

---

## Per-Byte Metadata: `RomByte`

Every byte in the ROM has a corresponding `RomByte` object. Its fields record both the raw data and all disassembly annotations accumulated from user edits and trace log import.

**Figure 2 — `RomByte` field mapping to disassembly concepts**

```mermaid
flowchart LR
    subgraph "RomByte fields"
        direction TB
        R["Rom (byte)\nRaw ROM value"]
        F["TypeFlag (FlagType)\nWhat the byte represents"]
        P["Point (InOutPoint)\nControl flow entry/exit"]
        M["MFlag (bool)\n65816 M register bit"]
        X["XFlag (bool)\n65816 X register bit"]
        DB["DataBank (byte)\n65816 DB register"]
        DP["DirectPage (int)\n65816 D register"]
        AR["Arch (Architecture)\nCPU architecture"]
    end

    subgraph "Used by"
        direction TB
        DIS["Disassembler\n(instruction formatting)"]
        EXP["Log exporter\n(LogCreator)"]
        UI["Main grid\n(column display)"]
        STEP["Auto-stepper\n(AutoStepper65816)"]
    end

    F --> DIS
    F --> EXP
    P --> EXP
    M --> DIS
    X --> DIS
    DB --> DIS
    DP --> DIS
    F --> UI
    P --> UI
    F --> STEP
    M --> STEP
    X --> STEP
```

Sources: [Diz.Core/model/snes/Data.cs:88-93](), [Diz.Core/util/RomUtil.cs:203-249](), [Diz.Core/util/RomUtil.cs:324-336]()

---

### `FlagType` — What a Byte Represents

`FlagType` is the primary annotation on each byte. It determines how the disassembler interprets and formats the byte and how many bytes form one logical unit.

| `FlagType` Value | Assembly Label | Byte Width | Meaning |
|-----------------|---------------|-----------|---------|
| `Unreached` | `UNREACH` | 1 | Not yet analyzed |
| `Opcode` | `CODE` | 1 | First byte of a 65816 instruction |
| `Operand` | `LOOSE_OP` | 1 | Continuation byte of an instruction |
| `Data8Bit` | `DATA8` | 1 | 8-bit data |
| `Data16Bit` | `DATA16` | 2 | 16-bit data |
| `Data24Bit` | `DATA24` | 3 | 24-bit data |
| `Data32Bit` | `DATA32` | 4 | 32-bit data |
| `Pointer16Bit` | `PTR16` | 2 | 16-bit pointer |
| `Pointer24Bit` | `PTR24` | 3 | 24-bit pointer |
| `Pointer32Bit` | `PTR32` | 4 | 32-bit pointer |
| `Text` | `TEXT` | 1 | ASCII or Shift-JIS character data |
| `Graphics` | `GFX` | 1 | Tile / sprite data |
| `Music` | `MUSIC` | 1 | Audio data |
| `Empty` | `EMPTY` | 1 | Confirmed padding / filler |

The byte width for a flag determines how many consecutive bytes are grouped in one output line during assembly export. The utility methods `RomUtil.TypeToLabel` and `RomUtil.GetByteLengthForFlag` ([Diz.Core/util/RomUtil.cs:202-249]()) implement these mappings.

Sources: [Diz.Core/util/RomUtil.cs:202-249]()

---

### `InOutPoint` — Control Flow Markers

`InOutPoint` is a bit-flag enum that marks each byte's role as a control flow entry or exit point. Multiple flags may be set simultaneously.

| Flag | Display Char | Meaning |
|------|-------------|---------|
| `InPoint` | `>` | Execution can enter this byte from a branch or call |
| `OutPoint` | `<` | Execution leaves via a branch or call from this byte |
| `EndPoint` | `X` | Execution terminates here (e.g. `RTS`, `RTI`, `BRK`) |
| `ReadPoint` | `*` | This address is read as a data reference |

These flags are set by the CPU module's `MarkInOutPoints` logic during auto-stepping and trace log import. The `RomUtil.PointToString` method ([Diz.Core/util/RomUtil.cs:324-336]()) converts the combination into the three-character string shown in the WinForms grid's flag column.

Sources: [Diz.Core/util/RomUtil.cs:324-336]()

---

### CPU State Fields

Four fields on `RomByte` record the 65816 CPU register state that was active when the byte was last analyzed. This state is required to correctly decode instruction operand widths.

| Field | 65816 Register | Size | Effect on Disassembly |
|-------|---------------|------|----------------------|
| `MFlag` | `P.M` | 1 bit | `true` = 8-bit accumulator; `false` = 16-bit accumulator |
| `XFlag` | `P.X` | 1 bit | `true` = 8-bit index registers; `false` = 16-bit index registers |
| `DataBank` | `DB` | 8 bits | High byte applied to 16-bit data addresses |
| `DirectPage` | `D` | 16 bits | Base address added for direct-page addressing |

`MFlag` and `XFlag` are toggled by `SEP`/`REP` instructions. The disassembler reads these per-byte to determine the effective length of each instruction. `DataBank` and `DirectPage` are used when computing intermediate/effective addresses for display.

Sources: [Diz.Core/model/snes/Data.cs:88-93]()

---

## Comments

Comments are stored in `Data.Comments` ([Diz.Core/model/snes/Data.cs:48-52]()) as a `SortedDictionary<int, string>` keyed by **SNES address**. Sorting by SNES address keeps the collection ordered for serialization.

Two retrieval methods exist on `Data`:

- `GetComment(int snesAddress)` — returns only the explicit comment string, or `null`.
- `GetCommentText(int snesAddress)` — returns the explicit comment if present; otherwise falls back to the comment attached to any label at the same address.

Comments are modified via `AddComment(int i, string v, bool overwrite)` ([Diz.Core/model/snes/Data.cs:111-124]()). Passing `null` for `v` removes the comment.

Sources: [Diz.Core/model/snes/Data.cs:48-52](), [Diz.Core/model/snes/Data.cs:94-124]()

---

## Regions

Regions partition the SNES address space into named sections. They are stored as `ObservableCollection<IRegion>` on `Data.Regions`. The concrete implementation is the `Region` class ([Diz.Core/model/snes/Data.cs:246-292]()).

| `Region` Field | Type | Description |
|---------------|------|-------------|
| `StartSnesAddress` | `int` | Inclusive start of the region (SNES address) |
| `EndSnesAddress` | `int` | Exclusive end of the region (SNES address) |
| `RegionName` | `string` | Human-readable name for the region |
| `ContextToApply` | `string` | Assembler context string injected at region boundaries in export |
| `Priority` | `int` | Higher values win when regions overlap |
| `ExportSeparateFile` | `bool` | If `true`, the exporter outputs this region to a separate `.asm` file |

`Data.GetRegion(int snesAddress)` ([Diz.Core/model/snes/Data.cs:235-241]()) returns the highest-priority `IRegion` that contains a given SNES address, or `null` if none applies.

Sources: [Diz.Core/model/snes/Data.cs:246-292](), [Diz.Core/model/snes/Data.cs:235-241](), [Diz.Core.Interfaces/OtherInterfaces.cs:5-12]()

---

## Address Conversion Utilities

`Data` provides two address-conversion methods that delegate to `RomUtil` ([Diz.Core/util/RomUtil.cs:63-178]()):

- `ConvertPCtoSnes(int offset)` — converts a PC (ROM file) offset to a 24-bit SNES address using the project's `RomMapMode` and `RomSpeed`.
- `ConvertSnesToPc(int address)` — converts a SNES address to a PC offset; returns `-1` for addresses with no ROM backing (WRAM, I/O registers, SRAM).

These are used throughout the codebase whenever a label, comment, or instruction reference needs to cross between the two address spaces.

For the full mapping-mode conversion logic and WRAM mirroring details, see [SNES Memory Map and Address Conversion](#3.1).

Sources: [Diz.Core/model/snes/Data.cs:175-183](), [Diz.Core/util/RomUtil.cs:63-149]()

---

## Data Lifecycle Summary

**Figure 3 — How `Data` is populated across the project lifecycle**

```mermaid
flowchart TD
    subgraph "ROM Import"
        A["SnesProjectFactoryFromRomImportSettings.Read()"]
        B["RomBytes.CreateRomBytesFromRom()"]
        C["RomUtil.GenerateHeaderFlags()"]
        A --> B
        A --> C
    end

    subgraph "Trace Log Import"
        D["BsnesTraceLogImporter"]
        E["Sets TypeFlag, DataBank,\nDirectPage, MFlag, XFlag\nper RomByte"]
        D --> E
    end

    subgraph "User Editing"
        F["WinForms main grid"]
        G["Sets TypeFlag, Comments,\nLabels via IProjectController"]
        F --> G
    end

    subgraph "Data object"
        H["Data\n(IData)"]
        I["RomBytes\n(IRomBytes)"]
        J["Comments\n(SortedDictionary)"]
        K["Labels\n(LabelsServiceWithTemp)"]
        L["Regions\n(ObservableCollection)"]
        H --> I
        H --> J
        H --> K
        H --> L
    end

    B --> I
    C --> I
    E --> I
    G --> I
    G --> J
    G --> K

    subgraph "Consumers"
        M["LogCreator\n(Assembly export)"]
        N["SnesApi\n(CPU disassembly)"]
        O["XML Serializer\n(ProjectXmlSerializer)"]
    end

    H --> M
    H --> N
    H --> O
```

Sources: [Diz.Core/model/snes/Data.cs:81-89](), [Diz.Core/model/RomBytes.cs:143-161](), [Diz.Core/util/RomUtil.cs:385-425]()

---

