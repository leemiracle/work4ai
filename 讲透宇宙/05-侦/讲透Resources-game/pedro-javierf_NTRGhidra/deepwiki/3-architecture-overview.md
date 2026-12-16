<!-- source: DeepWiki mcp.deepwiki.com · repo pedro-javierf/NTRGhidra · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ntrghidra/NDS.java](src/main/java/ntrghidra/NDS.java)
- [src/main/java/ntrghidra/NTRGhidraLoader.java](src/main/java/ntrghidra/NTRGhidraLoader.java)

</details>



## Purpose and Scope

This document provides a comprehensive architectural overview of NTRGhidra, explaining how its major components work together to enable Nintendo DS ROM analysis within Ghidra. It covers the system's overall structure, the relationship between the loader and plugin components, the dual-processor architecture (ARM7/ARM9), and key data flows.

For detailed information about specific subsystems, see:
- Loader implementation details: [Loader System](#3.1)
- ROM file structure parsing: [NDS ROM Format](#3.2)
- ARM9 binary processing: [ARM9 Processing](#3.3)
- Decompression algorithms: [CRT0 and Decompression](#3.4)
- Plugin functionality: [Plugin System](#3.5)

**Sources:** [README.md:1-78]()

## System Overview

NTRGhidra is structured as a Ghidra extension that integrates into the platform through two primary mechanisms: a **loader** for initial ROM import and a **plugin** for runtime overlay management. The system consists of several architectural layers:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **Ghidra Integration** | `NTRGhidraLoader`, `NTRGhidraPlugin` | Entry points into Ghidra's extension system |
| **ROM Parsing** | `NDS`, `RomHeader`, `RomOVT` | Understanding Nintendo DS ROM file structure |
| **Binary Processing** | `ARM9`, `CRT0`, `ModuleParams` | Decompression and processor-specific handling |
| **Platform Knowledge** | `NDSLabelList`, `NDSMemRegionList`, `DSILabelList`, `DSIMemRegionList` | Hardware register definitions and memory maps |
| **User Interface** | `NTRGhidraComponentProvider`, `OverlaySelectionDialog` | Overlay selection and configuration |
| **Utilities** | `IOUtil` | Common byte manipulation operations |

The architecture separates concerns between **static ROM structure understanding** (parsing headers, overlay tables) and **dynamic program construction** (creating memory blocks, applying labels, managing overlays).

**Sources:** [README.md:1-78](), [src/main/java/ntrghidra/NTRGhidraLoader.java:1-453](), [src/main/java/ntrghidra/NDS.java:1-310]()

## Core Component Architecture

The following diagram illustrates the key classes and their relationships in NTRGhidra's architecture:

```mermaid
graph TB
    subgraph "Ghidra Platform Layer"
        AbstractLibrarySupportLoader["ghidra.app.util.opinion.AbstractLibrarySupportLoader"]
        ProgramPlugin["ghidra.plugins.ProgramPlugin"]
        Program["ghidra.program.model.listing.Program"]
        Memory["ghidra.program.model.mem.Memory"]
    end
    
    subgraph "NTRGhidra Core Components"
        NTRGhidraLoader["NTRGhidraLoader"]
        NTRGhidraPlugin["NTRGhidraPlugin"]
    end
    
    subgraph "ROM Format Parsing"
        NDS["NDS"]
        RomHeader["NDS.RomHeader"]
        RomOVT["NDS.RomOVT"]
        NitroFooter["NDS.NitroFooter"]
    end
    
    subgraph "Binary Processing"
        ARM9["ARM9"]
        CRT0["CRT0"]
        ModuleParams["ModuleParams"]
        AutoLoadEntry["AutoLoadEntry"]
    end
    
    subgraph "Platform Definitions"
        NDSLabelList["NDSLabelList"]
        NDSMemRegionList["NDSMemRegionList"]
        DSILabelList["DSILabelList"]
        DSIMemRegionList["DSIMemRegionList"]
    end
    
    subgraph "UI Components"
        NTRGhidraComponentProvider["NTRGhidraComponentProvider"]
        OverlaySelectionDialog["OverlaySelectionDialog"]
        InitializeOverlayCmd["InitializeOverlayCmd"]
    end
    
    NTRGhidraLoader -->|"extends"| AbstractLibrarySupportLoader
    NTRGhidraPlugin -->|"extends"| ProgramPlugin
    
    NTRGhidraLoader -->|"instantiates"| NDS
    NTRGhidraLoader -->|"uses"| NDSLabelList
    NTRGhidraLoader -->|"uses"| NDSMemRegionList
    NTRGhidraLoader -->|"uses"| DSILabelList
    NTRGhidraLoader -->|"uses"| DSIMemRegionList
    NTRGhidraLoader -->|"creates"| Program
    NTRGhidraLoader -->|"shows"| OverlaySelectionDialog
    
    NTRGhidraPlugin -->|"creates"| NTRGhidraComponentProvider
    NTRGhidraPlugin -->|"validates"| NDS
    
    NTRGhidraComponentProvider -->|"displays"| OverlaySelectionDialog
    NTRGhidraComponentProvider -->|"executes"| InitializeOverlayCmd
    
    NDS -->|"contains"| RomHeader
    NDS -->|"contains"| RomOVT
    NDS -->|"contains"| NitroFooter
    NDS -->|"delegates to"| ARM9
    
    ARM9 -->|"uses"| CRT0
    ARM9 -->|"parses"| ModuleParams
    ARM9 -->|"parses"| AutoLoadEntry
    
    InitializeOverlayCmd -->|"modifies"| Memory
```

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:27-59](), [src/main/java/ntrghidra/NDS.java:11-18]()

## Dual-Phase Operation Model

NTRGhidra operates in two distinct phases, each handled by a different component:

### Phase 1: Initial Loading (NTRGhidraLoader)

The `NTRGhidraLoader` class ([src/main/java/ntrghidra/NTRGhidraLoader.java:59]()) extends `AbstractLibrarySupportLoader` and handles the initial ROM import. This phase occurs when a user first imports an NDS ROM file into Ghidra.

**Key responsibilities:**
- **ROM detection and validation** via `findSupportedLoadSpecs()` ([src/main/java/ntrghidra/NTRGhidraLoader.java:123-150]())
- **Processor selection** (ARM7 vs ARM9) through user prompts ([src/main/java/ntrghidra/NTRGhidraLoader.java:75-101]())
- **SDK detection** for determining if decompression is needed ([src/main/java/ntrghidra/NTRGhidraLoader.java:103-120]())
- **Initial memory block creation** including main executable and initial overlay selection
- **Label and region application** for hardware registers and memory-mapped I/O
- **Entrypoint definition** at `_entry_arm7` or `_entry_arm9`

The loader creates a complete, analyzable Ghidra `Program` object with all necessary memory structures in place.

### Phase 2: Runtime Management (NTRGhidraPlugin)

The `NTRGhidraPlugin` component provides dynamic overlay management after the initial program is loaded. This phase is optional and must be explicitly enabled by the user.

**Key responsibilities:**
- **ROM file validation** ensuring the original ROM is still accessible at the same path
- **Checksum verification** (MD5/SHA256) to prevent ROM version mismatches
- **Dynamic overlay loading/unloading** through the `InitializeOverlayCmd` background command
- **UI presentation** via `NTRGhidraComponentProvider` and `OverlaySelectionDialog`
- **Memory block state transitions** between initialized and uninitialized states

This two-phase architecture allows users to analyze NDS binaries with minimal initial overhead while providing advanced overlay management capabilities when needed.

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:272-413](), [README.md:21-22]()

## Dual-Processor Architecture

Nintendo DS systems contain two ARM processors with distinct roles, and NTRGhidra supports analyzing code for either processor. The user selects the target processor during the initial load via `promptToAskCPU()` ([src/main/java/ntrghidra/NTRGhidraLoader.java:75-101]()):

### ARM9 Execution Path

Selected when user chooses ARM9 in the CPU selection dialog ([src/main/java/ntrghidra/NTRGhidraLoader.java:280-356]()):

```mermaid
flowchart TD
    Start["User selects ARM9"]
    ReadHeader["Read ARM9 header fields<br/>MainRomOffset, MainEntryAddress<br/>MainRamAddress, MainSize"]
    CheckSDK{"usesNintendoSDK?"}
    Decompress["GetDecompressedARM9()<br/>via ARM9.Decompress()"]
    ReadRaw["Read raw bytes<br/>from MainRomOffset"]
    CreateBlock["Create ARM9_Main_Memory block<br/>at MainRamAddress"]
    ApplyMemRegions["Apply uninitialized regions<br/>from NDSMemRegionList.getARM9Regions()"]
    ApplyLabels["Apply labels<br/>from NDSLabelList.getARM9Labels()"]
    LoadOverlays["loadARM9Overlays()<br/>from MainOVT"]
    SetEntry["Set entrypoint<br/>at MainEntryAddress<br/>function: _entry_arm9"]
    
    Start --> ReadHeader
    ReadHeader --> CheckSDK
    CheckSDK -->|Yes| Decompress
    CheckSDK -->|No| ReadRaw
    Decompress --> CreateBlock
    ReadRaw --> CreateBlock
    CreateBlock --> ApplyMemRegions
    ApplyMemRegions --> ApplyLabels
    ApplyLabels --> LoadOverlays
    LoadOverlays --> SetEntry
```

**Key characteristics:**
- **Language ID:** `ARM:LE:32:v5t` ([src/main/java/ntrghidra/NTRGhidraLoader.java:63]())
- **Decompression support:** Optional Nintendo SDK decompression via `ARM9.Decompress()`
- **Memory regions:** Includes I/O registers, VRAM, 3D engine registers
- **Overlay table:** Read from `Header.MainOvtOffset` ([src/main/java/ntrghidra/NDS.java:63-64]())
- **Typical role:** Game logic, graphics, 3D rendering

### ARM7 Execution Path

Selected when user chooses ARM7 in the CPU selection dialog ([src/main/java/ntrghidra/NTRGhidraLoader.java:357-407]()):

```mermaid
flowchart TD
    Start["User selects ARM7"]
    ReadHeader["Read ARM7 header fields<br/>SubRomOffset, SubEntryAddress<br/>SubRamAddress, SubSize"]
    ReadRaw["Read raw bytes<br/>from SubRomOffset<br/>No decompression"]
    CreateBlock["Create ARM7_Main_Memory block<br/>at SubRamAddress"]
    ApplyMemRegions["Apply uninitialized regions<br/>from NDSMemRegionList.getARM7Regions()"]
    ApplyLabels["Apply labels<br/>from NDSLabelList.getARM7Labels()"]
    LoadOverlays["loadARM7Overlays()<br/>from SubOVT"]
    SetEntry["Set entrypoint<br/>at SubEntryAddress<br/>function: _entry_arm7"]
    
    Start --> ReadHeader
    ReadHeader --> ReadRaw
    ReadRaw --> CreateBlock
    CreateBlock --> ApplyMemRegions
    ApplyMemRegions --> ApplyLabels
    ApplyLabels --> LoadOverlays
    LoadOverlays --> SetEntry
```

**Key characteristics:**
- **Language ID:** `ARM:LE:32:v4t` ([src/main/java/ntrghidra/NTRGhidraLoader.java:62]())
- **No decompression:** ARM7 binaries are never compressed
- **Memory regions:** Includes BIOS area, WRAM, wireless communication registers
- **Overlay table:** Read from `Header.SubOvtOffset` ([src/main/java/ntrghidra/NDS.java:65-66]())
- **Typical role:** Audio processing, touchscreen input, real-time clock, wireless communication

The field naming convention reflects Nintendo's documentation: "Main" refers to ARM9, "Sub" refers to ARM7.

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:280-407](), [src/main/java/ntrghidra/NDS.java:44-66]()

## ROM Loading Data Flow

The following diagram traces the complete data flow from user action to analyzed Ghidra program:

```mermaid
sequenceDiagram
    participant User
    participant Ghidra
    participant Loader as NTRGhidraLoader
    participant NDS as NDS parser
    participant ARM9
    participant Program
    participant Dialog as OverlaySelectionDialog
    
    User->>Ghidra: Import NDS ROM file
    Ghidra->>Loader: findSupportedLoadSpecs(ByteProvider)
    Loader->>Loader: Check logo CRC at offset 0x15C
    Loader->>User: promptToAskSDK()
    User->>Loader: YES (commercial) or NO (homebrew)
    Loader->>User: promptToAskCPU()
    User->>Loader: ARM7 or ARM9
    Loader->>Ghidra: Return LoadSpec with language
    
    Ghidra->>Loader: load(Program, ImporterSettings)
    Loader->>NDS: new NDS(ByteProvider)
    NDS->>NDS: Parse RomHeader at offset 0
    NDS->>NDS: Read MainRom at MainRomOffset
    NDS->>NDS: Check for NitroFooter (0xDEC00621)
    NDS->>NDS: Read SubRom at SubRomOffset
    NDS->>NDS: Parse MainOvt at MainOvtOffset
    NDS->>NDS: Parse SubOvt at SubOvtOffset
    NDS-->>Loader: NDS structure complete
    
    alt ARM9 with Nintendo SDK
        Loader->>NDS: GetDecompressedARM9()
        NDS->>ARM9: Decompress(MainRom, ModuleParamsOffset)
        ARM9-->>NDS: Decompressed bytes
        NDS-->>Loader: Decompressed ARM9 binary
    else ARM9 without SDK or ARM7
        Loader->>Loader: Use raw bytes from ROM
    end
    
    Loader->>Program: createInitializedBlock("ARM9_Main_Memory" or "ARM7_Main_Memory")
    Loader->>Program: Apply NDSMemRegionList regions
    Loader->>Program: Apply NDSLabelList labels
    
    Loader->>Dialog: new OverlaySelectionDialog(overlay names)
    Dialog->>User: Display overlay selection UI
    User->>Dialog: Select overlays to load
    Dialog-->>Loader: boolean[] isOverlayEnabled
    
    loop For each overlay
        alt Overlay enabled
            Loader->>Program: createInitializedBlock(overlay name, data)
        else Overlay disabled
            Loader->>Program: createUninitializedBlock(overlay name)
        end
    end
    
    Loader->>Program: addEntryPoint(_entry_arm7 or _entry_arm9)
    Loader->>Program: disassemble(entrypoint)
    Loader->>Program: createFunction(entrypoint)
    Loader-->>Ghidra: Program ready for analysis
```

**Key steps:**

1. **Load spec discovery:** `findSupportedLoadSpecs()` validates the ROM and prompts for processor selection
2. **ROM parsing:** `NDS` constructor parses header, executables, and overlay tables
3. **Decompression (ARM9 only):** If Nintendo SDK is detected, `GetDecompressedARM9()` decompresses the executable
4. **Memory structure creation:** Main executable block, uninitialized regions, and hardware labels
5. **Overlay processing:** User selects which overlays to initialize, others remain uninitialized
6. **Entrypoint setup:** Creates disassembly and function at the processor's entrypoint

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:123-413](), [src/main/java/ntrghidra/NDS.java:203-279]()

## Overlay Management Architecture

Overlays are relocatable code/data segments that can be loaded into the same memory region at different times. NTRGhidra handles overlays through two mechanisms:

### Overlay Table Structure

The `RomOVT` class ([src/main/java/ntrghidra/NDS.java:153-199]()) represents an overlay table entry:

| Field | Type | Purpose |
|-------|------|---------|
| `Id` | `int` | Overlay identifier |
| `RamAddress` | `int` | Load address in RAM |
| `RamSize` | `int` | Size when loaded in memory |
| `BssSize` | `int` | Uninitialized data size |
| `FileId` | `int` | File allocation table index |
| `CompressedOffset` | `int` (24-bit) | Offset within file for compressed data |
| `Flag` | `OVTFlag` (8-bit) | Compression and authentication flags |

The `Flag` field's least significant bit indicates compression status ([src/main/java/ntrghidra/NDS.java:173-174]()).

### Overlay Naming Convention

The `generateOverlayNames()` method ([src/main/java/ntrghidra/NTRGhidraLoader.java:415-450]()) creates standardized overlay names:

- **ARM9 overlays:** `overlay_###` or `overlay_d_###` (if compressed)
- **ARM7 overlays:** `suboverlay_###_<id>`

The index is left-padded with zeros to maintain lexicographic sorting.

### Dynamic Loading Mechanism

During initial load, overlays can be created as either:
- **Initialized blocks:** Full overlay data loaded, ready for analysis
- **Uninitialized blocks:** Placeholder blocks reserving address space

The plugin's `InitializeOverlayCmd` can later convert uninitialized blocks to initialized blocks by:
1. Reading overlay data from the ROM's file allocation table
2. Decompressing if the overlay's `Flag.isCompressed()` returns true
3. Writing bytes to the memory block within a transaction

This approach minimizes initial import time while preserving the ability to load overlays on-demand.

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:153-268](), [src/main/java/ntrghidra/NDS.java:153-199]()

## Key Design Patterns

### Separation of Concerns

NTRGhidra cleanly separates different responsibilities:
- **Format knowledge** (`NDS`, `RomHeader`, `RomOVT`): Understanding the ROM file structure
- **Platform knowledge** (`NDSLabelList`, `NDSMemRegionList`): Hardware register addresses and memory maps
- **Binary processing** (`ARM9`, `CRT0`): Decompression and module analysis
- **Ghidra integration** (`NTRGhidraLoader`, `NTRGhidraPlugin`): Interfacing with Ghidra APIs

This separation allows each component to be understood, tested, and modified independently.

### User-Driven Configuration

Rather than making automatic decisions, NTRGhidra prompts users for critical choices:
- **Processor selection** ([src/main/java/ntrghidra/NTRGhidraLoader.java:75-101]()): ARM7 vs ARM9
- **SDK usage** ([src/main/java/ntrghidra/NTRGhidraLoader.java:103-120]()): Commercial vs homebrew
- **Overlay selection** ([src/main/java/ntrghidra/NTRGhidraLoader.java:158-160]()): Which overlays to load initially

This approach provides flexibility while keeping the loader logic simpler.

### Lazy Resource Loading

The architecture avoids loading unnecessary data:
- Overlays can be left uninitialized until needed
- The plugin only activates if the user enables it
- Decompression only occurs if Nintendo SDK usage is confirmed

This reduces memory usage and import time for large ROMs with many overlays.

### Validation and Safety

The plugin component includes multiple validation checks:
- **ROM file path validation:** Ensures the original ROM is accessible
- **Checksum verification:** Detects ROM version mismatches
- **Transaction-based memory modification:** Ensures atomic operations when loading overlays

These safeguards prevent data corruption and analysis errors.

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:1-453](), [src/main/java/ntrghidra/NDS.java:1-310]()

## Summary

NTRGhidra's architecture is built around these core principles:

1. **Two-phase operation:** Initial loading (loader) followed by optional runtime management (plugin)
2. **Dual-processor support:** Complete ARM7 and ARM9 analysis paths with processor-specific handling
3. **Format-first design:** Deep understanding of NDS ROM structure drives all other functionality
4. **Extensibility:** Clear component boundaries enable future enhancements (DSi support, additional processors)
5. **User control:** Critical decisions are user-driven rather than automatic

The system successfully bridges the gap between Nintendo DS ROM files and Ghidra's analysis capabilities, handling the unique challenges of dual-processor systems, compressed executables, and overlay-based memory management.

For implementation details of each major subsystem, refer to the child pages listed at the beginning of this document.

**Sources:** [README.md:1-78](), [src/main/java/ntrghidra/NTRGhidraLoader.java:1-453](), [src/main/java/ntrghidra/NDS.java:1-310]()

---

