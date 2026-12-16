<!-- source: DeepWiki mcp.deepwiki.com · repo pedro-javierf/NTRGhidra · page 6 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fidb/README.md](fidb/README.md)
- [src/main/java/ntrghidra/CRT0.java](src/main/java/ntrghidra/CRT0.java)

</details>



This section covers advanced features, internal implementation details, and power-user capabilities in NTRGhidra. These topics are intended for experienced reverse engineers and developers who want to understand the deeper mechanics of the extension or leverage advanced functionality.

For basic usage instructions, see [Getting Started](#2). For architectural overviews, see [Architecture Overview](#3). For development and contribution information, see [Development Guide](#5).

---

## Function Identification Database

NTRGhidra includes a Function ID database (`fidDb`) system that enables automatic identification of NitroSDK library functions through fingerprinting. This significantly accelerates reverse engineering by automatically labeling known SDK functions.

### Database Structure

The `fidDb` directory contains Function ID databases compatible with Ghidra's function identification system. Currently, one database is provided:

**NitroSDK 3.0.0 Database** (`nitrosdk3.0.0`)

This database contains function fingerprints extracted from commercial games compiled with NitroSDK 3.0.0. Due to the stable nature of SDK functions, this database may also identify functions from newer SDK versions where function implementations remained unchanged.

### Supported Function Categories

The current database provides coverage for the following NitroSDK modules in ARM mode:

| Category | Description |
|----------|-------------|
| `crt0` | C runtime initialization routines |
| `filesystem archive` | Archive file system operations |
| `filesystem command` | File system command interface |
| `filesystem file` | File manipulation functions |
| `filesystem memory` | Memory-based file system |
| `filesystem overlay` | Overlay loading and management |
| `filesystem rom` | ROM file system access |

**Note**: THUMB mode functions are not currently supported in the database.

### Integration with Ghidra

The Function ID database integrates with Ghidra's native function identification system. After loading an NDS ROM with `NTRGhidraLoader`, users can run Ghidra's Function ID analyzer to automatically identify and label known NitroSDK functions in their program.

**Usage Pattern**:
1. Load NDS ROM using NTRGhidraLoader (see [Loading NDS ROMs](#2.2))
2. Open the Analysis menu in Ghidra
3. Enable "Function ID" analyzer
4. Run analysis
5. Known NitroSDK functions will be automatically labeled with their SDK names

This dramatically reduces the manual effort required to identify standard SDK functions, allowing analysts to focus on game-specific code.

```mermaid
graph TB
    ROM["NDS ROM File"]
    Loader["NTRGhidraLoader"]
    Program["Ghidra Program"]
    FIDAnalyzer["Ghidra Function ID Analyzer"]
    FIDB["fidDb/nitrosdk3.0.0"]
    Functions["Labeled SDK Functions<br/>crt0, filesystem, etc."]
    
    ROM --> Loader
    Loader --> Program
    Program --> FIDAnalyzer
    FIDB --> FIDAnalyzer
    FIDAnalyzer --> Functions
    
    Functions --> |"Examples"| CRT0["_start, _init"]
    Functions --> FS["FS_Init, FS_OpenFile"]
    Functions --> OVL["OVL_Load, OVL_Unload"]
```

**Diagram**: Function ID Database Integration Flow

**Sources**: [fidb/README.md:1-25]()

For detailed information about the Function ID database contents and usage, see [Function Identification Database](#6.1).

---

## Decompression and Runtime Structures

### Module Parameter Discovery

NTRGhidra implements sophisticated runtime structure parsing to understand ARM9 module initialization. The `CRT0.ModuleParams` class represents the module parameter structure embedded in compressed ARM9 binaries.

**Module Parameter Structure**:

```mermaid
classDiagram
    class ModuleParams {
        +int AutoLoadListOffset
        +int AutoLoadListEnd
        +int AutoLoadStart
        +int StaticBssStart
        +int StaticBssEnd
        +int CompressedStaticEnd
        +int SDKVersion
        +int NitroCodeBE
        +int NitroCodeLE
        +ModuleParams(byte[] Data, int Offset)
        +Write(DataOutputStream er)
    }
    
    class AutoLoadEntry {
        +int Address
        +int Size
        +int BssSize
        +byte[] Data
        +AutoLoadEntry(int Address, byte[] Data)
        +AutoLoadEntry(byte[] Data, int Offset)
    }
    
    ModuleParams --> AutoLoadEntry : "references via offsets"
```

**Diagram**: CRT0 Runtime Structures

The `ModuleParams` structure contains critical metadata about the ARM9 executable:

| Field | Purpose |
|-------|---------|
| `AutoLoadListOffset` | Start of autoload segment list |
| `AutoLoadListEnd` | End of autoload segment list |
| `AutoLoadStart` | Start address for autoloaded segments |
| `StaticBssStart` | Beginning of uninitialized static data |
| `StaticBssEnd` | End of uninitialized static data |
| `CompressedStaticEnd` | End of compressed static data |
| `SDKVersion` | NitroSDK version used for compilation |
| `NitroCodeBE` | Magic value (big-endian verification) |
| `NitroCodeLE` | Magic value (little-endian verification) |

**Sources**: [src/main/java/ntrghidra/CRT0.java:21-57]()

### AutoLoad Entries

The `CRT0.AutoLoadEntry` class represents segments that are dynamically loaded during initialization. These segments may contain compressed or uncompressed data that is copied to specific memory addresses during startup.

Each autoload entry specifies:
- **Address**: Target memory location
- **Size**: Size of data segment
- **BssSize**: Size of uninitialized data following the segment
- **Data**: Raw segment bytes

**Sources**: [src/main/java/ntrghidra/CRT0.java:59-80]()

### Decompression Algorithm

The `CRT0.MIi_UncompressBackward` method implements the Nintendo SDK's backward decompression algorithm used for compressed ARM9 executables and overlay data.

**Algorithm Overview**:

```mermaid
flowchart TD
    Input["Input: Compressed byte[] Data"]
    ReadFooter["Read footer:<br/>length from Data[len-4]<br/>offset from Data[len-8]"]
    AllocResult["Allocate Result[originalLen]"]
    CopyCompressed["Copy compressed data to Result"]
    InitOffsets["Initialize read/write offsets"]
    
    LoopStart{"Offs > threshold?"}
    ReadHeader["Read header byte"]
    
    InnerLoop{"For i=0 to 7"}
    CheckBit{"header & 0x80"}
    
    CopyDirect["Copy 1 byte directly<br/>Result[--dstoffs] = Result[--Offs]"]
    ReadLZ["Read 2 bytes (a, b)<br/>Calculate offset and length"]
    CopyLZ["Copy length bytes<br/>from dstoffs+offset to dstoffs"]
    
    ShiftHeader["header <<= 1"]
    Return["Return Result[]"]
    
    Input --> ReadFooter
    ReadFooter --> AllocResult
    AllocResult --> CopyCompressed
    CopyCompressed --> InitOffsets
    InitOffsets --> LoopStart
    
    LoopStart -->|"Yes"| ReadHeader
    LoopStart -->|"No"| Return
    
    ReadHeader --> InnerLoop
    InnerLoop -->|"Next bit"| CheckBit
    InnerLoop -->|"Done"| ShiftHeader
    
    CheckBit -->|"0 (literal)"| CopyDirect
    CheckBit -->|"1 (LZ77)"| ReadLZ
    
    CopyDirect --> InnerLoop
    ReadLZ --> CopyLZ
    CopyLZ --> InnerLoop
    
    ShiftHeader --> LoopStart
```

**Diagram**: MIi_UncompressBackward Algorithm Flow

The algorithm processes compressed data backward (from end to start), using LZ77-style compression with the following characteristics:

- **Header Byte**: Each header byte controls 8 operations via individual bits
- **Bit = 0**: Copy next byte literally
- **Bit = 1**: LZ77 back-reference using 2-byte sequence:
  - Offset: `((a & 0xF) << 8) | b + 2`
  - Length: `(a >>> 4) + 2`

This backward processing allows in-place decompression with minimal memory overhead.

**Sources**: [src/main/java/ntrghidra/CRT0.java:82-133]()

---

## Utility Infrastructure

NTRGhidra provides several utility classes that handle low-level operations. The primary utility class is `IOUtil`, which provides byte-level data manipulation functions.

### IOUtil Class

The `IOUtil` class provides methods for reading multi-byte values from byte arrays in little-endian format, which is the native byte order for ARM processors used in the Nintendo DS.

**Common Operations**:

| Method | Purpose | Usage Context |
|--------|---------|---------------|
| `ReadU32LE()` | Read 32-bit unsigned integer (little-endian) | ROM headers, offsets, sizes |
| `ReadU16LE()` | Read 16-bit unsigned integer (little-endian) | Flags, smaller values |
| `ReadU8()` | Read 8-bit unsigned value | Byte-level data |

These utilities are extensively used throughout the codebase for parsing binary structures:

```mermaid
graph LR
    IOUtil["IOUtil"]
    
    Header["RomHeader parsing"]
    Module["ModuleParams parsing"]
    Auto["AutoLoadEntry parsing"]
    Overlay["RomOVT parsing"]
    
    IOUtil --> Header
    IOUtil --> Module
    IOUtil --> Auto
    IOUtil --> Overlay
    
    Header --> |"ReadU32LE"| Offsets["MainRomOffset<br/>SubRomOffset<br/>Fat/Fnt pointers"]
    Module --> |"ReadU32LE"| Params["AutoLoadListOffset<br/>StaticBssStart<br/>SDKVersion"]
    Auto --> |"ReadU32LE"| Segments["Address<br/>Size<br/>BssSize"]
    Overlay --> |"ReadU32LE"| OvlData["OverlayID<br/>RamAddress<br/>FileID"]
```

**Diagram**: IOUtil Usage Across Binary Parsing Components

The utility design prioritizes correctness in handling little-endian data, which is critical when parsing Nintendo DS binary structures on potentially big-endian host systems.

**Sources**: Referenced throughout CRT0.java and other parsing classes

For detailed documentation of utility classes and their methods, see [Utility Classes](#6.2).

---

## Advanced Analysis Patterns

### Multi-Stage Analysis Workflow

Advanced users typically follow a multi-stage workflow when analyzing NDS ROMs:

**Stage 1: Initial Load**
- Select appropriate CPU (ARM7 vs ARM9) based on analysis goals
- Load with overlay selection (see [Loading NDS ROMs](#2.2))
- Apply memory labels and regions automatically

**Stage 2: Function Identification**
- Run Ghidra's auto-analysis
- Apply Function ID database for SDK function identification
- Mark remaining unidentified functions for manual analysis

**Stage 3: Dynamic Overlay Analysis**
- Use plugin to dynamically load/unload overlays as needed (see [Dynamic Overlay Loading](#2.3))
- Analyze overlay-specific code in context
- Track cross-overlay references

**Stage 4: Cross-Reference Analysis**
- Use Ghidra's cross-reference features to track function calls between main binary and overlays
- Identify callback patterns and event handlers
- Document game-specific APIs

### Working with Compressed Data

When encountering compressed data in overlays or the main ARM9 binary:

1. **Detection**: Check `RomHeader` for compression indicators
2. **Decompression**: `CRT0.MIi_UncompressBackward` handles Nintendo SDK compression
3. **Analysis**: Decompressed data is automatically placed at correct memory addresses
4. **Verification**: Compare decompressed size with expected values from module parameters

### Memory Layout Considerations

Advanced analysis requires understanding the dual-processor memory architecture:

```mermaid
graph TB
    subgraph "ARM9 Memory Space (0x02000000-0x023FFFFF)"
        MainRAM9["Main RAM<br/>4MB shared with ARM7"]
        DTCM["DTCM<br/>Data Tightly Coupled Memory"]
        ITCM["ITCM<br/>Instruction TCM"]
    end
    
    subgraph "ARM7 Memory Space (0x02000000-0x023FFFFF)"
        MainRAM7["Main RAM<br/>4MB shared with ARM9"]
        WRAM["WRAM<br/>64KB ARM7-exclusive"]
    end
    
    subgraph "Shared I/O (0x04000000-0x04FFFFFF)"
        IO["Memory-Mapped Registers"]
    end
    
    subgraph "Overlays (Dynamic)"
        OVL9["ARM9 Overlays<br/>Loaded on demand"]
        OVL7["ARM7 Overlays<br/>Loaded on demand"]
    end
    
    MainRAM9 -.shared.-> MainRAM7
    OVL9 --> MainRAM9
    OVL7 --> MainRAM7
    
    IO --> MainRAM9
    IO --> MainRAM7
```

**Diagram**: Dual-Processor Memory Architecture

**Key Considerations**:
- Main RAM (0x02000000-0x023FFFFF) is physically shared between processors
- Each processor has its own view of I/O registers
- Overlays load into main RAM, potentially overlapping each other
- DTCM/ITCM on ARM9 provide fast local memory for critical code/data

**Sources**: Implied by overall architecture, see [Memory Regions](#4.1)

---

## Internal Implementation Details

### ROM Validation and Checksums

The `NTRGhidraPlugin` performs rigorous ROM validation to ensure consistency between the loaded program and the original ROM file:

1. **Path Verification**: Checks that ROM file path matches the original import location
2. **MD5 Checksum**: Validates ROM integrity using MD5 hash
3. **SHA256 Checksum**: Provides additional verification using SHA256 hash

This validation prevents mismatches that could result from analyzing a program with a different ROM version than was originally imported.

### Overlay Migration

The plugin includes overlay name migration logic to maintain compatibility with programs created by older versions of NTRGhidra. When overlay naming conventions change, migration ensures existing analysis projects remain functional.

### Background Command Pattern

Overlay loading operations use Ghidra's background command pattern (`InitializeOverlayCmd`) to maintain UI responsiveness during potentially lengthy operations:

```mermaid
sequenceDiagram
    participant UI as "ComponentProvider"
    participant Cmd as "InitializeOverlayCmd"
    participant Mem as "Ghidra Memory API"
    participant ROM as "NDS ROM File"
    
    UI->>Cmd: "Create command for overlay"
    UI->>Cmd: "Submit to background"
    
    Note over Cmd: "Command executes asynchronously"
    
    Cmd->>ROM: "Read overlay data via FAT"
    
    alt "Overlay is compressed"
        Cmd->>Cmd: "CRT0.MIi_UncompressBackward"
    end
    
    Cmd->>Mem: "Start transaction"
    Cmd->>Mem: "Convert UNINITIALIZED to INITIALIZED"
    Cmd->>Mem: "Write overlay bytes"
    Cmd->>Mem: "End transaction"
    
    Cmd->>UI: "Command complete"
```

**Diagram**: Background Command Execution Pattern

This pattern ensures:
- **UI Responsiveness**: Long operations don't freeze the interface
- **Transaction Safety**: Memory modifications are atomic
- **Error Handling**: Failures can be reported without crashing Ghidra

**Sources**: Implied by plugin architecture, see [Plugin System](#3.5)

---

## Performance Considerations

### Overlay Loading Performance

Loading many overlays simultaneously can be time-consuming due to:
- File I/O from ROM
- Decompression operations
- Memory block creation in Ghidra
- Transaction overhead

**Recommendations**:
- Load only necessary overlays initially
- Use dynamic loading to add overlays as needed during analysis
- Consider overlay interdependencies when selecting which to load

### Memory Usage

Large NDS ROMs with many overlays can consume significant memory:
- Each loaded overlay creates a Ghidra memory block
- Decompressed overlays may be larger than their compressed size
- Ghidra maintains undo history for all memory modifications

**Best Practices**:
- Unload unused overlays to free memory
- Disable undo history for large batch operations
- Monitor Ghidra memory usage in long analysis sessions

---

## Extending NTRGhidra

While NTRGhidra provides comprehensive NDS support, advanced users may want to extend functionality:

### Adding New Function Signatures

To extend the Function ID database:
1. Extract additional SDK libraries
2. Generate function signatures using Ghidra's FID tools
3. Add signatures to `fidDb` directory
4. Rebuild the database using Ghidra's FID utilities

See [Contributing](#5.3) for information on submitting database improvements.

### Custom Memory Labels

Advanced users can supplement the built-in label definitions:
- `NDSLabelList` and `DSILabelList` provide base register definitions
- Additional labels can be added programmatically using Ghidra's Symbol API
- Custom label sets can be maintained in separate scripts

See [Hardware Registers and Labels](#4.2) for the complete built-in label reference.

---

This page provides an overview of advanced NTRGhidra features and implementation details. For specific topics:
- Function ID database details: see [Function Identification Database](#6.1)
- Utility class API reference: see [Utility Classes](#6.2)
- Development and extension: see [Development Guide](#5)

---

