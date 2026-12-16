<!-- source: DeepWiki mcp.deepwiki.com · repo pedro-javierf/NTRGhidra · page 1 Home · fetched 2026-11-16 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page introduces NTRGhidra, a Ghidra extension for reverse engineering Nintendo DS software. It provides a high-level overview of the project's purpose, core components, and key capabilities. For installation instructions, see [Getting Started](#2). For detailed architectural information, see [Architecture Overview](#3).

---

## What is NTRGhidra?

NTRGhidra is a Ghidra extension that provides comprehensive support for analyzing Nintendo DS (NDS) ROM files. It consists of two primary components:

1. **Loader** (`NTRGhidraLoader`) - Imports NDS ROM files into Ghidra, creating analyzable programs
2. **Plugin** (`NTRGhidraPlugin`) - Provides runtime overlay management after initial import

The extension handles the complexities of the Nintendo DS dual-processor architecture (ARM7 and ARM9), including compressed executables, overlay tables, and hardware-specific memory layouts.

**Sources**: [README.md:1-3]()

---

## Core Components

NTRGhidra's architecture is built around three major subsystems that work together to transform NDS ROM files into Ghidra programs:

```mermaid
graph TB
    subgraph "Ghidra Extension Entry Points"
        Loader["NTRGhidraLoader"]
        Plugin["NTRGhidraPlugin"]
    end
    
    subgraph "ROM Format Parsing"
        NDS["NDS"]
        RomHeader["RomHeader"]
        RomOVT["RomOVT"]
        ARM9["ARM9"]
        CRT0["CRT0"]
    end
    
    subgraph "Hardware Definitions"
        NDSLabelList["NDSLabelList"]
        NDSMemRegionList["NDSMemRegionList"]
        DSILabelList["DSILabelList"]
        DSIMemRegionList["DSIMemRegionList"]
    end
    
    subgraph "User Interface"
        Provider["NTRGhidraComponentProvider"]
        InitCmd["InitializeOverlayCmd"]
    end
    
    Loader --> NDS
    Loader --> NDSLabelList
    Loader --> NDSMemRegionList
    Loader --> DSILabelList
    Loader --> DSIMemRegionList
    
    Plugin --> Provider
    Plugin --> NDS
    
    Provider --> InitCmd
    
    NDS --> RomHeader
    NDS --> RomOVT
    NDS --> ARM9
    
    ARM9 --> CRT0
```

**Component Overview**

| Component | Class | Purpose |
|-----------|-------|---------|
| **Loader** | `NTRGhidraLoader` | Extends `AbstractLibrarySupportLoader` to identify and import NDS ROMs, create memory blocks, apply labels/regions |
| **Plugin** | `NTRGhidraPlugin` | Extends `ProgramPlugin` to provide dynamic overlay loading/unloading during analysis |
| **ROM Parser** | `NDS` | Parses NDS ROM structure including headers, executable data, overlay tables, and file allocation table |
| **ARM9 Processor** | `ARM9` | Handles ARM9-specific processing including module parameter extraction and auto-load entry parsing |
| **Decompressor** | `CRT0` | Implements Nintendo SDK decompression algorithm `MIi_UncompressBackward` for compressed ARM9 binaries |
| **Hardware Defs** | `NDSLabelList`, `NDSMemRegionList` | Define memory-mapped I/O registers and memory region boundaries for ARM7/ARM9 |
| **DSi Support** | `DSILabelList`, `DSIMemRegionList` | Extend base NDS definitions with DSi-specific hardware features |
| **UI Provider** | `NTRGhidraComponentProvider` | Provides overlay selection dialog and manages user interaction |
| **Command** | `InitializeOverlayCmd` | Background command that loads overlay data into memory blocks |

**Sources**: [README.md:3](), High-level diagrams (Diagram 1, Diagram 3)

---

## Key Capabilities

NTRGhidra provides specialized features for Nintendo DS reverse engineering:

### Dual-Processor Support

The Nintendo DS contains two ARM processors with distinct roles. NTRGhidra allows users to select which processor to analyze during ROM import:

```mermaid
graph LR
    Import["ROM Import"]
    Choice{"Processor Selection"}
    ARM9Path["ARM9 Analysis"]
    ARM7Path["ARM7 Analysis"]
    
    Import --> Choice
    Choice -->|"ARM9 Selected"| ARM9Path
    Choice -->|"ARM7 Selected"| ARM7Path
    
    ARM9Path --> ARM9Mem["ARM9 Memory Layout<br/>VRAM, 3D Engine, Main RAM"]
    ARM7Path --> ARM7Mem["ARM7 Memory Layout<br/>Sound, Touch, Wireless"]
    
    ARM9Path --> ARM9Ovl["ARM9 Overlays<br/>Main OVT"]
    ARM7Path --> ARM7Ovl["ARM7 Overlays<br/>Sub OVT"]
```

**ARM9** typically contains game logic, graphics rendering, and 3D engine code. ARM9 binaries may be compressed using Nintendo SDK compression and require decompression via `CRT0.MIi_UncompressBackward`.

**ARM7** typically contains audio processing, touch input, real-time clock, and wireless communication code. ARM7 binaries are not compressed.

For details on processor-specific handling, see [Loader System](#3.1) and [ARM9 Processing](#3.3).

### Overlay Management

NDS ROMs use an overlay system to swap code modules in and out of memory. NTRGhidra provides two approaches to overlay handling:

| Approach | When | How |
|----------|------|-----|
| **Static** | During import | `NTRGhidraLoader` prompts user to select which overlays to load initially |
| **Dynamic** | During analysis | `NTRGhidraPlugin` allows loading/unloading overlays on-demand without reimporting |

Dynamic overlay loading requires the original ROM file to remain at the same path as during import and validates ROM integrity using MD5/SHA256 checksums. See [Dynamic Overlay Loading](#2.3) for usage instructions.

### Automatic Decompression

ARM9 executables compiled with the Nintendo SDK are often compressed. The loader automatically:

1. Detects compression by examining module parameters at [ARM9.java]()
2. Extracts compressed size and decompressed size from the module header
3. Invokes `CRT0.MIi_UncompressBackward` to decompress the binary
4. Creates memory blocks with the decompressed data

See [CRT0 and Decompression](#3.4) for algorithm details.

### Hardware Register Definitions

NTRGhidra automatically applies comprehensive hardware register labels and memory region definitions:

**ARM9 Hardware** (via `NDSLabelList`):
- Display controllers (LCD_CONTROL, VCOUNT, BG_CONTROL)
- DMA controllers (DMA0SAD, DMA1CNT_H)
- 3D graphics engine (GFX3D_GXSTAT, DISP3DCNT)
- Math coprocessor (DIV_NUMER, SQRT_PARAM)
- IPC (Inter-Processor Communication)

**ARM7 Hardware** (via `NDSLabelList`):
- Sound system (SOUND_CNT, SOUNDCNT_H)
- Real-time clock (RTC)
- Wireless/WiFi registers
- IPC and shared memory

**DSi Extensions** (via `DSILabelList`, `DSIMemRegionList`):
- SCFG (System Configuration) registers
- Extended WRAM
- Camera interface
- SD/MMC controller

See [Hardware Registers and Labels](#4.2) for complete listings.

### NitroSDK Function Identification

NTRGhidra includes a Function ID database (`fidDb`) that can automatically identify common NitroSDK library functions, including:

- Standard C library functions (stdio, stdlib, string)
- Math libraries (mathf, mathfd, mathll)
- Nintendo SDK core functions (os, gx, fs, snd, wm)

The database contains function signatures that Ghidra uses to match against analyzed code. See [Function Identification Database](#6.1) for details.

**Sources**: [README.md:56-69](), High-level diagrams (Diagram 2, Diagram 4, Diagram 5)

---

## System Workflow

The following diagram illustrates the complete workflow from ROM selection to analysis:

```mermaid
sequenceDiagram
    participant User
    participant Ghidra["Ghidra Code Browser"]
    participant Loader["NTRGhidraLoader"]
    participant NDS["NDS Parser"]
    participant ARM9["ARM9 Processor"]
    participant CRT0["CRT0 Decompressor"]
    participant Memory["Ghidra Memory API"]
    participant Plugin["NTRGhidraPlugin"]
    
    User->>Ghidra: Import NDS ROM
    Ghidra->>Loader: findSupportedLoadSpecs()
    Loader->>User: Prompt processor selection
    User->>Loader: Select ARM9 or ARM7
    
    Loader->>NDS: new NDS(romFile)
    NDS->>NDS: Parse RomHeader
    NDS->>NDS: Parse overlay tables
    NDS->>NDS: Parse FAT
    
    alt ARM9 Selected
        Loader->>NDS: getDecompressedARM9()
        NDS->>ARM9: Process module parameters
        ARM9->>ARM9: Extract ModuleParams
        ARM9->>ARM9: Find AutoLoadEntry
        alt Compressed
            ARM9->>CRT0: MIi_UncompressBackward()
            CRT0-->>Loader: Decompressed bytes
        else Not Compressed
            NDS-->>Loader: Raw bytes
        end
    else ARM7 Selected
        Loader->>NDS: Read SubRom bytes
        NDS-->>Loader: ARM7 bytes
    end
    
    Loader->>Memory: Create memory blocks
    Loader->>Memory: Apply NDSLabelList
    Loader->>Memory: Apply NDSMemRegionList
    Loader->>User: Prompt overlay selection
    User->>Loader: Select overlays
    Loader->>Memory: Create overlay blocks
    
    Loader->>Ghidra: Return program
    
    User->>Ghidra: Activate NTRGhidraPlugin
    Ghidra->>Plugin: programActivated()
    Plugin->>Plugin: Validate ROM path
    Plugin->>Plugin: Verify checksums
    Plugin->>User: Show overlay dialog
    
    User->>Plugin: Toggle overlay selection
    Plugin->>Memory: Load/unload overlays
```

**Workflow Stages**:

1. **ROM Identification** - `NTRGhidraLoader.findSupportedLoadSpecs()` checks magic bytes and prompts processor selection
2. **ROM Parsing** - `NDS` constructor reads ROM header, overlay tables, and file allocation table
3. **Executable Processing** - ARM9/ARM7 executables are extracted, decompressed if necessary
4. **Program Creation** - Memory blocks created, labels applied, overlays optionally loaded
5. **Dynamic Management** - `NTRGhidraPlugin` enables on-demand overlay loading during analysis

**Sources**: [README.md:10-26](), High-level diagrams (Diagram 2, Diagram 5)

---

## Installation and Usage

NTRGhidra is distributed as a Ghidra extension ZIP file. The extension requires:

- **Ghidra Version**: 12.0.4 or compatible
- **Java Development Kit**: Version specified in build configuration
- **ROM Requirement**: Original NDS ROM file must remain accessible for dynamic overlay loading

**Installation Summary**:
1. Download extension ZIP from releases
2. Place in `GHIDRA_INSTALL_DIR/Extensions/Ghidra`
3. Install via Ghidra's "Install Extensions" dialog
4. Enable `NTRGhidraPlugin` for overlay features
5. Restart Ghidra

For complete installation steps, see [Installation](#2.1). For usage examples, see [Loading NDS ROMs](#2.2).

**Sources**: [README.md:10-26]()

---

## Build and Development

NTRGhidra is built using Gradle and includes a GitHub Actions CI/CD pipeline:

```mermaid
graph LR
    Source["Source Code<br/>Java, Properties"]
    Eclipse["Eclipse IDE<br/>+ GhidraDev"]
    Gradle["Gradle Build"]
    GHA["GitHub Actions"]
    Artifact["ghidra_*_NTRGhidra.zip"]
    Release["GitHub Release"]
    
    Source --> Eclipse
    Eclipse --> Gradle
    Source --> GHA
    GHA --> Gradle
    Gradle --> Artifact
    Artifact --> Release
```

**Build Outputs**:
- Extension archive: `dist/ghidra_*_NTRGhidra.zip`
- Contains compiled classes, extension metadata, function ID database

**CI/CD Events**:
- **Push events** - Build and upload artifacts to GitHub Actions (temporary)
- **Release events** - Build and attach artifacts to GitHub Releases (permanent)

For build instructions, see [Building from Source](#5.1). For project structure, see [Project Structure](#5.2).

**Sources**: [README.md:27-40](), High-level diagrams (Diagram 6)

---

## License and Contributing

NTRGhidra is released under the **Apache License 2.0**. The project welcomes contributions including:

- Feature development via pull requests
- Bug reports and feature requests via GitHub Issues
- Documentation improvements
- Function ID database expansion

The project provides issue templates for bug reports and feature requests. See [Contributing](#5.3) for guidelines and [License](#7.1) for full license text.

**Sources**: [README.md:42-54]()

---

## Additional Resources

- **gbatek** - Nintendo DS technical reference at https://problemkaputt.de/gbatek.htm
- **Loader Tutorial** - Writing Ghidra loaders: https://pedro-javierf.github.io/devblog/tutorialwritingaghidraloader/
- **Advanced Loader Tutorial** - Labels, overlays, and Function ID: https://pedro-javierf.github.io/devblog/advancedghidraloader/
- **Project Board** - Feature tracking at https://github.com/pedro-javierf/NTRGhidra/projects/1

**Sources**: [README.md:70-77]()

---

