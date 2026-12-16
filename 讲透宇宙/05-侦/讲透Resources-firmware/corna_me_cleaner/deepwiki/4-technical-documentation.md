<!-- source: DeepWiki mcp.deepwiki.com · repo corna/me_cleaner · page 4 Technical Documentation · fetched 2026-11-16 -->

# Technical Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [me_cleaner.py](me_cleaner.py)

</details>



This document provides in-depth technical information about Intel ME/TXE firmware structure and how me_cleaner modifies it. It covers the internal architecture of firmware images, generation-specific differences, and the technical mechanisms used for deblobbing. For installation instructions, see [Installation](#2), and for usage guidance, see [Usage Guide](#3).

## Intel ME/TXE Firmware Overview

Intel Management Engine (ME) and Trusted Execution Engine (TXE) firmware are proprietary components present in post-2006 Intel platforms. This firmware exists at a privileged level with access to system memory, network, and other critical resources. Different generations of ME/TXE firmware require different deblobbing approaches.

### Firmware Generations and Characteristics

| Generation | ME/TXE Version | Platform Era | Deblobbing Result | Final Size |
|------------|----------------|--------------|-------------------|------------|
| Gen 1 | ME ≤ 5.x.x.x | Pre-Nehalem | Complete removal possible | 0 bytes |
| Gen 2 | ME 6.x.x.x - 10.x.x.x | Nehalem to Broadwell | Partial removal, keep ROMP/BUP | ~90 KB |
| Gen 3 | ME ≥ 11.x.x.x | Skylake onwards | Partial removal, keep multiple modules | ~300 KB |
| TXE | TXE 1.x.x.x - 3.x.x.x | Various low-power platforms | Similar to Gen 2 approach | Varies |

Sources: [me_cleaner.py:30-32](), [me_cleaner.py:34-53](), [README.md:59-71]()

### Basic ME/TXE Firmware Structure

The following diagram illustrates the general structure of an Intel ME/TXE firmware:

```mermaid
graph TD
    subgraph "Full Firmware Image"
        FD["Flash Descriptor"]
        ME["ME/TXE Region"]
        BIOS["BIOS Region"]
        GBE["GbE Region"]
    end
    
    subgraph "ME/TXE Region"
        FPT["Flash Partition Table (FPT)"]
        FTPR["FTPR Partition"]
        MFS["MFS Partition"]
        OTHP["Other Partitions (EFFS, etc.)"]
    end
    
    subgraph "FTPR Partition"
        MAN["Manifest (MN2/FTPR.man)"]
        MOD["Modules"]
        ESSEN["Essential Modules"]
        NONESSEN["Non-Essential Modules"]
    end
    
    FD --> ME
    FD --> BIOS
    FD --> GBE
    ME --> FPT
    FPT --> FTPR
    FPT --> MFS
    FPT --> OTHP
    FTPR --> MAN
    FTPR --> MOD
    MOD --> ESSEN
    MOD --> NONESSEN
```

Sources: [me_cleaner.py:598-614](), [me_cleaner.py:618-632](), [me_cleaner.py:634-645]()

## ME/TXE Firmware Detection and Analysis

me_cleaner first analyzes the firmware image to determine its type and structure before applying modifications.

### Firmware Type Detection

```mermaid
flowchart TD
    Input["Input File"] --> MagicCheck{"Check Magic Numbers"}
    MagicCheck -- "$FPT at 0x0/0x10" --> MEImage["ME/TXE Image"]
    MagicCheck -- "0x5A 0xA5 0xF0 0x0F" --> FullDump["Full Firmware Dump"]
    
    FullDump --> ReadFD["Read Flash Descriptor"]
    ReadFD --> ExtractRegions["Extract Region Information"]
    ExtractRegions --> LocateME["Locate ME/TXE Region"]
    
    MEImage --> FindFPT["Find FPT Header"]
    LocateME --> FindFPT
    
    FindFPT --> LocateFTPR["Locate FTPR Partition"]
    LocateFTPR --> ReadManifest["Read FTPR Manifest"]
    ReadManifest --> GetVersion["Extract Version Information"]
    GetVersion --> DetectGen["Determine Firmware Generation"]
```

Sources: [me_cleaner.py:547-597](), [me_cleaner.py:598-680]()

### Firmware Version Identification

me_cleaner extracts and verifies firmware version and type using two main techniques:

1. **Version Extraction**: Directly reading version numbers from the FTPR manifest header
2. **Public Key Identification**: Using MD5 hashes of public keys to identify specific firmware variants

```mermaid
flowchart TD
    subgraph "Version Identification"
        Read["Read FTPR Manifest"] --> Extract["Extract Version Numbers"]
        Extract --> FormVer["Format as Major.Minor.Hotfix.Build"]
    end
    
    subgraph "Public Key Verification"
        ReadKey["Read Public Key"] --> Hash["Calculate MD5 Hash"]
        Hash --> Lookup["Lookup in Known Keys Database"]
        Lookup --> Identify["Identify ME/TXE Type and Version Range"]
    end
```

Sources: [me_cleaner.py:34-53](), [me_cleaner.py:676-697]()

## Firmware Modification Process

### Module Removal Strategy

me_cleaner's primary function is to remove non-essential modules while preserving system bootability. The strategy differs by generation:

```mermaid
flowchart TD
    subgraph "Module Removal Process"
        Parse["Parse Module Headers"] --> Identify["Identify Module Attributes"]
        Identify --> IsEssential{"Is Module Essential?"}
        IsEssential -- "Yes" --> Keep["Keep Module"]
        IsEssential -- "No" --> Remove["Remove Module (Fill with 0xFF)"]
        
        Identify --> CheckComp{"Compression Type?"}
        CheckComp -- "Uncompressed/LZMA" --> DirectRemove["Direct Removal"]
        CheckComp -- "Huffman" --> CheckChunks["Process Huffman Chunks"]
        CheckChunks --> ChunkProcess{"For Each Chunk"}
        ChunkProcess -- "Used by essential module" --> KeepChunk["Keep Chunk"]
        ChunkProcess -- "Not used by essential" --> RemoveChunk["Remove Chunk"]
    end
```

Sources: [me_cleaner.py:156-244](), [me_cleaner.py:348-390](), [me_cleaner.py:393-455]()

### Generation-Specific Cleaning Details

#### Generation 1 (ME ≤ 5.x.x.x)

For these older systems, me_cleaner completely removes the ME firmware and disables the ME region:

```mermaid
flowchart TD
    G1Start["Gen 1 Detection"] --> DisableME["Set meDisable Bit in ICHSTRP0/MCHSTRP0"]
    DisableME --> DisableRegion["Disable ME Region in Flash Descriptor"]
    DisableRegion --> WipeFirmware["Wipe ME Region (Fill with 0xFF)"]
```

Sources: [me_cleaner.py:710-732](), [me_cleaner.py:734-741]()

#### Generation 2 (ME 6.x.x.x - 10.x.x.x)

For these systems, me_cleaner keeps only the essential modules:

```mermaid
flowchart TD
    G2Start["Gen 2 Detection"] --> ReadModules["Read Module List"]
    ReadModules --> FilterModules["Keep Only ROMP and BUP Modules"]
    FilterModules --> ProcessHuffman["Process Huffman-Compressed Data"]
    ProcessHuffman --> UpdateFPT["Update FPT Entries"]
    UpdateFPT --> FixChecksum["Fix FPT Checksum"]
```

Sources: [me_cleaner.py:30](), [me_cleaner.py:348-390](), [me_cleaner.py:757-845]()

#### Generation 3 (ME ≥ 11.x.x.x)

For Skylake and newer platforms:

```mermaid
flowchart TD
    G3Start["Gen 3 Detection"] --> ReadCPD["Read CPD Header"]
    ReadCPD --> ProcessMetadata["Process Module Metadata"]
    ProcessMetadata --> FilterModules["Keep Only rbe, kernel, syslib, bup Modules"]
    FilterModules --> UpdateFPT["Update FPT Entries"]
    UpdateFPT --> FixChecksum["Fix FPT Checksum"]
```

Sources: [me_cleaner.py:31](), [me_cleaner.py:393-455](), [me_cleaner.py:757-859]()

## Implementation Details

### RegionFile Class

The `RegionFile` class is a critical safety component that ensures firmware modifications remain within proper boundaries:

```mermaid
classDiagram
    class RegionFile {
        +f: file object
        +region_start: int
        +region_end: int
        +read(n): bytes
        +readinto(b): int
        +seek(offset): int
        +write_to(offset, data): int
        +fill_range(start, end, fill): void
        +fill_all(fill): void
        +move_range(offset_from, size, offset_to, fill): void
        +save(filename, size): file
    }
    class OutOfRegionException {
        <<exception>>
    }
```

All operations in this class enforce strict boundaries to prevent accidental corruption of firmware regions outside the intended target area. If an operation would exceed the defined region, an `OutOfRegionException` is raised.

Sources: [me_cleaner.py:57-127]()

### Huffman-Compressed Data Handling

ME/TXE firmware often uses Huffman compression for modules. me_cleaner includes specialized handling for these compressed regions:

```mermaid
flowchart TD
    subgraph "Huffman Data Processing"
        FindLLUT["Locate LLUT Header"] --> ReadChunks["Read Chunk Offsets"]
        ReadChunks --> SortOffsets["Sort Non-Zero Offsets"]
        SortOffsets --> MapChunks["Map Chunks to Modules"]
        MapChunks --> ClassifyChunks["Classify Essential vs. Non-Essential"]
        ClassifyChunks --> RemoveNonEssential["Remove Non-Essential Chunks"]
    end
```

Sources: [me_cleaner.py:130-153](), [me_cleaner.py:187-239]()

### Partition Relocation

me_cleaner can optionally relocate the FTPR partition to optimize space usage:

```mermaid
flowchart TD
    subgraph "Partition Relocation"
        CalcNew["Calculate New Offset"] --> AdjustFPT["Adjust FPT Entry"]
        AdjustFPT --> HuffCheck{"Contains Huffman Data?"}
        HuffCheck -- "Yes" --> FixLLUT["Adjust LLUT Start Offset"]
        FixLLUT --> FixHuffman["Adjust Huffman Data Offset"]
        FixHuffman --> UpdateChunks["Update Chunk Offsets"]
        HuffCheck -- "No" --> SkipFix["Skip LLUT Adjustments"]
        UpdateChunks --> MoveData["Move Partition Data"]
        SkipFix --> MoveData
    end
```

Sources: [me_cleaner.py:276-345]()

## Advanced Features

### Soft-Disable Capability

ME/TXE firmware can be instructed to disable itself after hardware initialization:

| Generation | Soft-Disable Method | Location | Implementation |
|------------|---------------------|----------|----------------|
| Gen 1 | meDisable bit | ICHSTRP0/MCHSTRP0 | Direct hardware disable |
| Gen 2 | AltMeDisable bit | PCHSTRP10 | Firmware-based disable after init |
| Gen 3 | HAP bit | PCHSTRP0 | High Assurance Platform mode |

Sources: [me_cleaner.py:710-732](), [me_cleaner.py:877-886]()

### Flash Descriptor Modification

me_cleaner can modify the Intel Flash Descriptor to restrict ME/TXE access to other flash regions:

```mermaid
flowchart TD
    subgraph "Flash Descriptor Modification"
        FindFD["Locate Flash Management Base Address"] --> CheckGen{"Check Generation"}
        CheckGen -- "Gen 3" --> SetDirect["Set flmstr2 = 0x00400500"]
        CheckGen -- "Gen 1/2" --> ReadFlmstr["Read Current flmstr2"]
        ReadFlmstr --> ModifyBits["Set ME R/W Restriction Bits"]
        SetDirect --> WriteBack["Write Modified Value"]
        ModifyBits --> WriteBack
    end
```

Sources: [me_cleaner.py:888-896]()

### Image Truncation

For standalone ME/TXE images, me_cleaner can truncate unused space:

```mermaid
flowchart TD
    subgraph "Image Truncation"
        CalcMin["Calculate Minimum Size"] --> AddSpare["Add Spare Blocks"]
        AddSpare --> TruncType{"Image Type?"}
        TruncType -- "Standalone ME/TXE" --> Truncate["Truncate File"]
        TruncType -- "Full Dump" --> AdjustDesc["Adjust Regions in Descriptor"]
    end
```

Sources: [me_cleaner.py:866-876](), [me_cleaner.py:902-927]()

## Signature Verification

me_cleaner verifies the RSA signature of the FTPR partition to ensure firmware integrity:

```mermaid
flowchart TD
    subgraph "Signature Verification"
        ReadHeader["Read Partition Header"] --> ReadModulus["Read RSA Modulus"]
        ReadModulus --> ReadExponent["Read Public Exponent"]
        ReadExponent --> ReadSignature["Read Signature"]
        ReadSignature --> CalcHash["Calculate SHA-256 Hash"]
        CalcHash --> VerifySig["Verify Signature"]
        VerifySig --> IsValid{"Valid?"}
        IsValid -- "Yes" --> Continue["Continue Processing"]
        IsValid -- "No" --> Abort["Abort: Invalid Image"]
    end
```

Sources: [me_cleaner.py:247-273](), [me_cleaner.py:945-955]()

This technical documentation provides detailed insights into how me_cleaner works with different generations of Intel ME/TXE firmware. For specific usage examples, please see [Usage Examples](#3.2).

---

