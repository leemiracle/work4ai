# Page: Home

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of how to begin using NTRGhidra to analyze Nintendo DS ROM files. It covers the initial setup workflow, explains the relationship between the loader and plugin components, and guides you to detailed instructions for specific tasks.

For detailed installation steps, see [Installation](#2.1). For instructions on loading ROM files, see [Loading NDS ROMs](#2.2). For information on dynamic overlay management during analysis, see [Dynamic Overlay Loading](#2.3).

## Prerequisites

Before using NTRGhidra, you need:

| Requirement | Details |
|-------------|---------|
| Ghidra Installation | A working Ghidra installation (version 12.0.4 or compatible) |
| NTRGhidra Extension | Downloaded from the [releases page](https://github.com/pedro-javierf/NTRGhidra/releases) or built from source |
| Nintendo DS ROM | A .nds ROM file to analyze |

**Sources:** [README.md:6-6](), [README.md:11-15]()

## User Workflow Overview

Using NTRGhidra involves three main phases: installation, ROM loading, and optional dynamic analysis with overlays. The following diagram shows the complete user workflow:

```mermaid
flowchart TD
    Start["User Starts"] --> Download["Download NTRGhidra.zip<br/>from GitHub Releases"]
    Download --> Place["Place .zip in<br/>GHIDRA_INSTALL_DIR/Extensions/Ghidra"]
    Place --> InstallUI["Use Ghidra UI:<br/>File → Install Extensions"]
    InstallUI --> EnableCheck{"Need Dynamic<br/>Overlay Loading?"}
    
    EnableCheck -->|"Yes"| EnablePlugin["Enable Plugin:<br/>File → Configure → Miscellaneous<br/>→ NTRGhidraPlugin"]
    EnableCheck -->|"No"| Restart["Restart Ghidra"]
    EnablePlugin --> Restart
    
    Restart --> Import["Import NDS ROM:<br/>File → Import File"]
    Import --> SelectCPU["Select Processor:<br/>ARM7 or ARM9"]
    SelectCPU --> SelectOverlays["Select Initial Overlays<br/>to Load"]
    SelectOverlays --> Analyze["Ghidra Performs<br/>Auto-Analysis"]
    
    Analyze --> PluginEnabled{"Plugin<br/>Enabled?"}
    PluginEnabled -->|"Yes"| DynamicLoad["Access Overlay Manager:<br/>Window → NTRGhidra Overlay Manager"]
    PluginEnabled -->|"No"| StaticAnalysis["Perform Static Analysis<br/>with Loaded Overlays"]
    
    DynamicLoad --> ModifyOverlays["Load/Unload Overlays<br/>Dynamically"]
    ModifyOverlays --> Analysis["Continue Analysis"]
    StaticAnalysis --> Analysis
    
    Analysis --> Complete["Analysis Complete"]
```

**User Workflow Phases:**

| Phase | Component | Purpose |
|-------|-----------|---------|
| **Installation** | Extension System | Install NTRGhidra into Ghidra and optionally enable the plugin |
| **ROM Loading** | `NTRGhidraLoader` | Parse NDS ROM structure, create memory blocks, apply labels/regions |
| **Dynamic Analysis** | `NTRGhidraPlugin` | Modify overlay initialization state during analysis (optional) |

**Sources:** [README.md:10-25]()

## Loader vs. Plugin: Two-Phase Architecture

NTRGhidra consists of two main components that operate at different stages of analysis. Understanding their distinct roles is essential for effective use:

```mermaid
flowchart TB
    subgraph "Phase 1: Initial Program Creation"
        ROMFile["NDS ROM File<br/>(.nds)"]
        Loader["NTRGhidraLoader"]
        
        ROMFile --> Loader
        
        Loader --> Parse["Parse ROM Structure:<br/>- RomHeader<br/>- ARM9/ARM7 executables<br/>- Overlay tables (OVT)"]
        Parse --> CreateMem["Create Memory Blocks:<br/>- Main executable<br/>- Selected overlays<br/>- I/O regions"]
        CreateMem --> ApplyDefs["Apply Definitions:<br/>- NDSLabelList labels<br/>- NDSMemRegionList regions"]
        ApplyDefs --> SetEntry["Set Entrypoint:<br/>_entry_arm9 or _entry_arm7"]
        
        SetEntry --> Program["Ghidra Program<br/>(Ready for Analysis)"]
    end
    
    subgraph "Phase 2: Runtime Overlay Management (Optional)"
        Program --> PluginCheck{"NTRGhidraPlugin<br/>Enabled?"}
        PluginCheck -->|"No"| StaticOnly["Static Analysis Only"]
        PluginCheck -->|"Yes"| ValidateROM["Validate ROM:<br/>- File path check<br/>- MD5/SHA256 checksum"]
        
        ValidateROM --> ProviderUI["NTRGhidraComponentProvider<br/>(Overlay Selection Dialog)"]
        
        ProviderUI --> UserAction["User Selects Overlays"]
        UserAction --> ExecuteCmd["Execute Commands:<br/>- InitializeOverlayCmd<br/>- UninitializedBlockCmd"]
        
        ExecuteCmd --> ModifyMem["Modify Memory Blocks:<br/>- Convert to initialized<br/>- Write overlay bytes<br/>- Decompress if needed"]
        
        ModifyMem --> ContinueAnalysis["Continue Analysis with<br/>Modified Overlays"]
    end
```

**Component Comparison:**

| Aspect | NTRGhidraLoader | NTRGhidraPlugin |
|--------|-----------------|-----------------|
| **Activation** | Automatically when importing .nds file | Manually enabled in plugin configuration |
| **Execution Time** | During ROM import | After program is opened |
| **Primary Role** | Create initial Ghidra program structure | Modify overlay state during analysis |
| **User Interaction** | CPU selection, initial overlay selection | Dynamic overlay loading/unloading via UI |
| **Key Classes** | `NTRGhidraLoader`, `NDS`, `ARM9`, `CRT0` | `NTRGhidraPlugin`, `NTRGhidraComponentProvider`, `InitializeOverlayCmd` |
| **Required** | Yes (for loading NDS ROMs) | No (optional enhancement) |

**Sources:** [README.md:1-3](), [README.md:21-22](), [README.md:59-68]()

## Important Concepts

### Processor Selection

Nintendo DS hardware contains two ARM processors that execute different code:

| Processor | Primary Use | Memory Regions | Typical Functions |
|-----------|-------------|----------------|-------------------|
| **ARM9** | Main game logic, graphics, 3D | VRAM, display registers, 3D engine | Game code, rendering, AI |
| **ARM7** | I/O, sound, peripherals | Sound registers, wireless, RTC | Audio processing, touch input, Wi-Fi |

When loading a ROM, you must select which processor's code to analyze. This choice determines the memory map, hardware labels, and overlay table used by `NTRGhidraLoader`.

### Overlays

Overlays are code modules that can be dynamically loaded into memory during game execution. They allow games to exceed the limited RAM by swapping code in and out:

- **At Import Time:** `NTRGhidraLoader` prompts you to select which overlays to load initially
- **During Analysis:** `NTRGhidraPlugin` (if enabled) allows you to change which overlays are initialized
- **Requirement:** Dynamic overlay loading requires the original ROM file to remain at the same file path as when imported

### ROM Validation

When using `NTRGhidraPlugin` for dynamic overlay loading, the plugin validates that:

1. The ROM file path stored in the Ghidra program still exists
2. The ROM file's MD5 and SHA256 checksums match the original

This prevents overlay data corruption from using the wrong ROM file.

**Sources:** [README.md:66-66]()

## Typical Usage Workflow

### Scenario 1: Static Analysis (Loader Only)

```mermaid
sequenceDiagram
    participant User
    participant Ghidra as "Ghidra UI"
    participant Loader as "NTRGhidraLoader"
    participant NDS as "NDS Parser"
    
    User->>Ghidra: Import ROM file
    Ghidra->>Loader: Identify as NDS format
    Loader->>User: Prompt for CPU (ARM7/ARM9)
    User->>Loader: Select ARM9
    Loader->>NDS: Parse ROM structure
    NDS-->>Loader: Header, executables, overlay tables
    Loader->>User: Show overlay selection dialog
    User->>Loader: Select overlays 0, 1, 5
    Loader->>Ghidra: Create program with selected overlays
    Ghidra->>User: Program ready for analysis
```

Use this workflow when:
- You know which overlays are relevant to your analysis
- You don't need to frequently change loaded overlays
- You want a simpler setup without the plugin

### Scenario 2: Dynamic Analysis (Loader + Plugin)

```mermaid
sequenceDiagram
    participant User
    participant Ghidra as "Ghidra UI"
    participant Loader as "NTRGhidraLoader"
    participant Plugin as "NTRGhidraPlugin"
    participant Provider as "ComponentProvider"
    
    User->>Ghidra: Enable NTRGhidraPlugin in configuration
    User->>Ghidra: Import ROM file
    Ghidra->>Loader: Load with initial overlays
    Loader->>Ghidra: Create program
    
    User->>Ghidra: Open program for analysis
    Ghidra->>Plugin: programActivated()
    Plugin->>Plugin: Validate ROM file exists and checksums match
    Plugin->>Provider: Create Overlay Manager window
    
    User->>Provider: Open Overlay Manager
    Provider->>User: Show overlay list with current state
    User->>Provider: Select different overlays
    Provider->>Plugin: Execute InitializeOverlayCmd
    Plugin->>Ghidra: Modify memory blocks
    Ghidra->>User: Overlays updated, continue analysis
```

Use this workflow when:
- You need to explore multiple overlays during analysis
- You want to quickly test which overlay contains specific code
- You're reverse-engineering overlay loading behavior

**Sources:** [README.md:59-68]()

## Next Steps

Now that you understand the overall workflow, proceed to the detailed guides:

| Guide | Purpose | Page |
|-------|---------|------|
| **Installation** | Step-by-step installation instructions with screenshots | [2.1](#2.1) |
| **Loading NDS ROMs** | Detailed guide to importing ROMs and configuring initial load | [2.2](#2.2) |
| **Dynamic Overlay Loading** | Using the plugin for runtime overlay management | [2.3](#2.3) |

For a deeper understanding of how NTRGhidra works internally, see [Architecture Overview](#3).

**Sources:** [README.md:1-78]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [install1.png](install1.png)
- [install2.PNG](install2.PNG)

</details>



## Purpose and Scope

This page provides detailed instructions for installing NTRGhidra into an existing Ghidra installation. The installation process covers obtaining the extension archive, placing it in the correct directory, using Ghidra's extension management UI, and enabling the plugin component for dynamic overlay loading.

This page assumes you have a working Ghidra installation and want to use a pre-built release. For building NTRGhidra from source code, see [Building from Source](#5.1). For instructions on using NTRGhidra after installation, see [Loading NDS ROMs](#2.2) and [Dynamic Overlay Loading](#2.3).

## Prerequisites

Before installing NTRGhidra, ensure you have:

| Requirement | Minimum Version | Notes |
|-------------|----------------|-------|
| Ghidra | 12.0.4 | Latest supported version as of the current release |
| Java Development Kit | Configured with Ghidra | Required by Ghidra itself |
| Operating System | Any Ghidra-supported OS | Windows, Linux, macOS |

**Sources:** [README.md:6]()

## Installation Architecture Overview

The following diagram shows how NTRGhidra integrates into a Ghidra installation and the relationship between installation artifacts and runtime components.

```mermaid
graph TB
    subgraph "User Environment"
        Download["User Downloads<br/>ghidra_*_NTRGhidra.zip"]
        ExtDir["GHIDRA_INSTALL_DIR/<br/>Extensions/Ghidra/"]
    end
    
    subgraph "Ghidra Installation"
        GhidraUI["Ghidra Project Window<br/>File Menu"]
        ExtMgr["Install Extensions Dialog<br/>Extension Manager"]
        ExtRegistry["Extension Registry<br/>Active Extensions"]
    end
    
    subgraph "NTRGhidra Components After Install"
        Loader["NTRGhidraLoader<br/>src/main/java/ntrghidra/NTRGhidraLoader.java"]
        Plugin["NTRGhidraPlugin<br/>src/main/java/ntrghidra/NTRGhidraPlugin.java"]
        Manifest["extension.properties<br/>Module Metadata"]
    end
    
    subgraph "Configuration"
        CodeBrowser["Ghidra Code Browser<br/>Tool Configuration"]
        PluginConfig["Configure Tool<br/>Miscellaneous Plugins"]
        ActivePlugins["Active Plugin List<br/>NTRGhidraPlugin Enabled"]
    end
    
    Download --> ExtDir
    ExtDir --> GhidraUI
    GhidraUI --> ExtMgr
    ExtMgr --> ExtRegistry
    ExtRegistry --> Loader
    ExtRegistry --> Plugin
    ExtRegistry --> Manifest
    
    Plugin -.Optional Step.-> CodeBrowser
    CodeBrowser --> PluginConfig
    PluginConfig --> ActivePlugins
```

**Sources:** [README.md:10-25]()

## Obtaining the Extension

NTRGhidra is distributed as a pre-built ZIP archive. There are two primary methods to obtain it:

### Method 1: GitHub Releases (Recommended)

1. Navigate to the releases page: `https://github.com/pedro-javierf/NTRGhidra/releases`
2. Download the latest `ghidra_*_NTRGhidra.zip` file
3. The archive contains the complete extension with all dependencies

### Method 2: GitHub Actions Artifacts

For development or testing builds:

1. Access the GitHub Actions workflow runs
2. Download artifacts from successful build runs
3. These are temporary and suitable for testing unreleased features

The following diagram shows the distribution pipeline that produces these artifacts:

```mermaid
flowchart LR
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions<br/>.github/workflows/build_ntrghidra.yml"]
        Build["Gradle Build<br/>gradle buildExtension"]
        Artifact["dist/ghidra_*_NTRGhidra.zip"]
    end
    
    subgraph "Distribution Channels"
        GArtifacts["GitHub Actions Artifacts<br/>Temporary Storage"]
        Releases["GitHub Releases<br/>Permanent Assets"]
    end
    
    GHA --> Build
    Build --> Artifact
    Artifact --> GArtifacts
    Artifact -.Release Event.-> Releases
    
    Releases --> User["User Download<br/>Recommended"]
    GArtifacts --> DevUser["Developer Download<br/>For Testing"]
```

**Sources:** [README.md:13]()

## Installing into Ghidra

The installation process uses Ghidra's built-in extension management system. The following workflow diagram shows the complete installation sequence:

```mermaid
sequenceDiagram
    participant User
    participant FileSystem as "File System"
    participant GhidraUI as "Ghidra Project Window"
    participant ExtMgr as "Extension Manager UI"
    participant GhidraCore as "Ghidra Core"
    
    User->>FileSystem: Place ghidra_*_NTRGhidra.zip
    Note over FileSystem: Location: GHIDRA_INSTALL_DIR/<br/>Extensions/Ghidra/
    
    User->>GhidraUI: Open Ghidra Project Window
    User->>GhidraUI: File Menu > Install Extensions
    GhidraUI->>ExtMgr: Open Extension Manager Dialog
    
    User->>ExtMgr: Click '+' icon (Add Extension)
    ExtMgr->>FileSystem: Browse for ZIP file
    User->>ExtMgr: Select ghidra_*_NTRGhidra.zip
    
    ExtMgr->>ExtMgr: Parse extension.properties
    ExtMgr->>ExtMgr: Validate module manifest
    ExtMgr->>ExtMgr: Add to extension list
    
    Note over ExtMgr: Extension appears in list<br/>with checkbox
    
    User->>ExtMgr: Check NTRGhidra checkbox
    User->>ExtMgr: Click OK
    
    ExtMgr->>GhidraCore: Register extension
    ExtMgr->>GhidraCore: Extract and install files
    
    GhidraCore-->>User: Installation complete
    Note over User: Restart Ghidra required
```

**Sources:** [README.md:14-15]()

### Detailed Installation Steps

#### Step 1: Place Extension Archive

Place the downloaded `ghidra_*_NTRGhidra.zip` file in the Ghidra extensions directory:

```
GHIDRA_INSTALL_DIR/
└── Extensions/
    └── Ghidra/
        └── ghidra_*_NTRGhidra.zip
```

The `GHIDRA_INSTALL_DIR` is the root directory of your Ghidra installation (e.g., `C:\ghidra_12.0.4` on Windows or `/opt/ghidra_12.0.4` on Linux).

**Sources:** [README.md:14]()

#### Step 2: Open Extension Manager

1. Launch Ghidra
2. In the Ghidra Project Window (not the Code Browser), navigate to: **File → Install Extensions**
3. The "Install Extensions" dialog will open

**Sources:** [README.md:15]()

#### Step 3: Add Extension

1. In the "Install Extensions" dialog, click the small **'+'** icon in the top-right corner
2. A file browser will open
3. Navigate to and select the `ghidra_*_NTRGhidra.zip` file
4. The extension will be added to the list with an entry labeled "NTRGhidra"

**Sources:** [README.md:15]()

#### Step 4: Enable Extension

1. In the extension list, locate the "NTRGhidra" entry
2. Check the checkbox next to "NTRGhidra" to enable it
3. Click **OK** to apply changes

**Sources:** [README.md:15]()

#### Step 5: Restart Ghidra

Close and restart Ghidra for the extension to take effect. After restart, the `NTRGhidraLoader` will be available for loading Nintendo DS ROM files.

**Sources:** [README.md:25]()

## Extension Components Installed

The following table lists the key components that become available after installation:

| Component | Type | File Path | Purpose |
|-----------|------|-----------|---------|
| `NTRGhidraLoader` | Loader | `src/main/java/ntrghidra/NTRGhidraLoader.java` | Identifies and loads NDS ROMs |
| `NTRGhidraPlugin` | Plugin | `src/main/java/ntrghidra/NTRGhidraPlugin.java` | Manages dynamic overlay loading |
| `NDS` | Parser | `src/main/java/ntrghidra/NDS.java` | Parses ROM structure |
| `ARM9` | Processor | `src/main/java/ntrghidra/ARM9.java` | Processes ARM9 binaries |
| `CRT0` | Decompressor | `src/main/java/ntrghidra/CRT0.java` | Handles Nintendo SDK decompression |
| `extension.properties` | Metadata | `extension.properties` | Module configuration |
| `Module.manifest` | Manifest | `Module.manifest` | Module dependencies |

**Sources:** [README.md:3](), directory structure implied from architecture

## Enabling the Plugin (Optional)

The `NTRGhidraPlugin` component provides dynamic overlay loading functionality. This is an optional feature that must be explicitly enabled.

```mermaid
flowchart TB
    Start["NTRGhidra Installed"]
    
    Decision{"Need Dynamic<br/>Overlay Loading?"}
    
    Skip["Skip Plugin Activation<br/>Loader Still Works"]
    
    OpenCode["Open Code Browser<br/>File > Configure"]
    
    Navigate["Navigate to:<br/>Configure > Miscellaneous"]
    
    Find["Locate NTRGhidraPlugin<br/>in Plugin List"]
    
    Enable["Check NTRGhidraPlugin<br/>Enable Checkbox"]
    
    Apply["Click OK to Apply"]
    
    Restart["Restart Code Browser"]
    
    Ready["Plugin Active<br/>Overlay Dialog Available"]
    
    Start --> Decision
    Decision -->|No| Skip
    Decision -->|Yes| OpenCode
    OpenCode --> Navigate
    Navigate --> Find
    Find --> Enable
    Enable --> Apply
    Apply --> Restart
    Restart --> Ready
```

**Sources:** [README.md:21-22]()

### Plugin Activation Steps

1. Open a Code Browser window (load any program or create a new project)
2. Navigate to: **File → Configure**
3. In the "Configure Tool" dialog, expand **Miscellaneous** category
4. Locate **NTRGhidraPlugin** in the plugin list
5. Check the checkbox next to **NTRGhidraPlugin**
6. Click **OK** to apply changes
7. Close and reopen the Code Browser for changes to take effect

**Note:** The loader (`NTRGhidraLoader`) works without activating the plugin. The plugin is only required for dynamic overlay management during analysis, as described in [Dynamic Overlay Loading](#2.3).

**Sources:** [README.md:21-22]()

## Verification

After installation and restart, verify that NTRGhidra is properly installed:

### Verification Checklist

| Verification Step | Expected Result | How to Check |
|-------------------|-----------------|--------------|
| Extension Listed | NTRGhidra appears in extension list | File → Install Extensions |
| Loader Available | NTRGhidra shows in loader options | Import File → Filter shows NTRGhidra |
| Plugin Available (if enabled) | NTRGhidraPlugin listed | File → Configure → Miscellaneous |
| Version Check | Version matches downloaded release | Extension Manager shows version |

### Testing Installation

To confirm the loader is functional:

1. In Ghidra Project Window, click **File → Import File**
2. Select a Nintendo DS ROM file (`.nds` extension)
3. The "Select Language" dialog should appear
4. **NTRGhidra** should appear in the "Format" dropdown
5. If visible, the installation is successful

For testing plugin functionality (if enabled), see [Dynamic Overlay Loading](#2.3).

**Sources:** [README.md:10-25]()

## Installation File Structure

After successful installation, NTRGhidra integrates into Ghidra's extension system with the following logical structure:

```mermaid
graph TB
    subgraph "Ghidra Extension System"
        ExtRoot["Extensions/Ghidra/"]
        
        subgraph "NTRGhidra Module"
            Archive["ghidra_*_NTRGhidra.zip"]
            ExtProps["extension.properties"]
            ModManifest["Module.manifest"]
            
            subgraph "Java Classes"
                Loader["NTRGhidraLoader.class"]
                Plugin["NTRGhidraPlugin.class"]
                NDS["NDS.class"]
                ARM9["ARM9.class"]
                CRT0["CRT0.class"]
                Others["Other Classes..."]
            end
            
            subgraph "Resources"
                Icons["Icons/Images"]
                FidDb["fidDb/<br/>Function ID Database"]
            end
        end
    end
    
    subgraph "Ghidra Runtime"
        LoaderSvc["Loader Service<br/>Discovers NTRGhidraLoader"]
        PluginSvc["Plugin Service<br/>Manages NTRGhidraPlugin"]
    end
    
    ExtRoot --> Archive
    Archive --> ExtProps
    Archive --> ModManifest
    Archive --> Loader
    Archive --> Plugin
    Archive --> NDS
    Archive --> ARM9
    Archive --> CRT0
    Archive --> Others
    Archive --> Icons
    Archive --> FidDb
    
    ExtProps --> LoaderSvc
    ModManifest --> LoaderSvc
    Loader --> LoaderSvc
    Plugin --> PluginSvc
```

**Sources:** [README.md:10-25]()

## Troubleshooting

### Common Installation Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Extension not appearing | ZIP in wrong directory | Verify file is in `GHIDRA_INSTALL_DIR/Extensions/Ghidra/` |
| Cannot enable checkbox | Incompatible Ghidra version | Check Ghidra version matches supported version (12.0.4) |
| Plugin not visible | Plugin not activated | Follow plugin activation steps in "Enabling the Plugin" section |
| Loader not in import list | Ghidra not restarted | Restart Ghidra completely after installation |
| Version mismatch errors | Old Ghidra version | Update Ghidra to supported version |

### Verifying Installation Integrity

If you encounter issues, verify the ZIP archive integrity:

1. Check the downloaded file size matches the release
2. Verify the ZIP can be extracted manually
3. Confirm `extension.properties` exists in the archive
4. Check Ghidra's application log for extension loading errors

**Sources:** [README.md:10-25]()

## Next Steps

After successful installation:

- To load and analyze Nintendo DS ROMs, see [Loading NDS ROMs](#2.2)
- To use dynamic overlay management during analysis, see [Dynamic Overlay Loading](#2.3)
- For understanding the loader architecture, see [Loader System](#3.1)
- For plugin architecture details, see [Plugin System](#3.5)

**Sources:** [README.md:10-25]()

---

# Page: Loading NDS ROMs

# Loading NDS ROMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ntrghidra/NTRGhidraLoader.java](src/main/java/ntrghidra/NTRGhidraLoader.java)

</details>



This page explains how to load Nintendo DS ROM files into Ghidra using NTRGhidra. It covers the ROM loading workflow, CPU selection, overlay management, and the resulting program structure. For information about installing the NTRGhidra extension, see [Installation](#2.1). For runtime overlay manipulation after loading, see [Dynamic Overlay Loading](#2.3).

## Prerequisites

Before loading NDS ROMs, ensure:
- NTRGhidra extension is installed and enabled in Ghidra (see [Installation](#2.1))
- You have a Nintendo DS ROM file (`.nds` extension)
- Ghidra is running and you have created or opened a project

## Loading Process Overview

Loading an NDS ROM follows a standard Ghidra import workflow with NTRGhidra-specific prompts:

```mermaid
flowchart TD
    Start["User: File → Import File"]
    SelectROM["Select .nds ROM file"]
    Ghidra["Ghidra invokes findSupportedLoadSpecs()"]
    
    SDKPrompt{"promptToAskSDK()<br/>Commercial or Homebrew?"}
    ValidateCRC{"Validate Nintendo Logo CRC<br/>(0xCF56)"}
    
    CPUPrompt{"promptToAskCPU()<br/>ARM7 or ARM9?"}
    
    CreateLoadSpec["Create LoadSpec with<br/>LANGUAGE_ID_ARM7 or<br/>LANGUAGE_ID_ARM9"]
    
    Load["load() method executes"]
    
    ParseNDS["NDS constructor<br/>parses ROM structure"]
    
    CreateMemory["Create memory blocks<br/>(Main, regions)"]
    ApplyLabels["Apply NDSLabelList labels"]
    
    OverlayPrompt["Show OverlaySelectionDialog"]
    LoadOverlays["Load selected overlays<br/>(initialized/uninitialized)"]
    
    SetEntry["Set entrypoint<br/>(_entry_arm7 or _entry_arm9)"]
    
    Complete["Program ready for analysis"]
    
    Start --> SelectROM
    SelectROM --> Ghidra
    Ghidra --> SDKPrompt
    
    SDKPrompt -->|"YES (Commercial)"| ValidateCRC
    SDKPrompt -->|"NO (Homebrew)"| CPUPrompt
    
    ValidateCRC -->|"Valid"| CPUPrompt
    ValidateCRC -->|"Invalid"| Fail["Reject file"]
    
    CPUPrompt -->|"ARM7"| CreateLoadSpec
    CPUPrompt -->|"ARM9"| CreateLoadSpec
    
    CreateLoadSpec --> Load
    Load --> ParseNDS
    ParseNDS --> CreateMemory
    CreateMemory --> ApplyLabels
    ApplyLabels --> OverlayPrompt
    OverlayPrompt --> LoadOverlays
    LoadOverlays --> SetEntry
    SetEntry --> Complete
```

**Sources**: [src/main/java/ntrghidra/NTRGhidraLoader.java:123-150](), [src/main/java/ntrghidra/NTRGhidraLoader.java:272-413]()

## Initial ROM Import

To import an NDS ROM:

1. In Ghidra's Project Window, select **File → Import File**
2. Browse to your `.nds` ROM file and select it
3. Click **Select File To Import**

Ghidra will invoke the `NTRGhidraLoader.findSupportedLoadSpecs()` method to determine if the file is supported.

**Sources**: [README.md:59-69]()

## Commercial ROM Detection

The loader prompts to determine if the ROM uses the official Nintendo SDK:

| Prompt Text | Options | Purpose |
|-------------|---------|---------|
| "Nintendo DS binaries from official games use a known SDK compression algorithm. If you are loading a commercial game, click YES." | NO (Homebrew)<br/>YES (Commercial) | Determines whether to apply CRT0 decompression and validate the Nintendo logo CRC |

- **YES (Commercial)**: Validates that the Nintendo logo CRC at offset `0x15C` equals `0xCF56`. If invalid, the file is rejected. ARM9 binary will be decompressed if compressed.
- **NO (Homebrew)**: Skips CRC validation. Loads ARM9 binary without decompression.

The `usesNintendoSDK` field stores this choice and controls decompression behavior.

**Sources**: [src/main/java/ntrghidra/NTRGhidraLoader.java:103-120](), [src/main/java/ntrghidra/NTRGhidraLoader.java:130-136](), [src/main/java/ntrghidra/NTRGhidraLoader.java:289-333]()

## CPU Selection: ARM7 vs ARM9

Nintendo DS ROMs contain code for two processors. The loader prompts to select which CPU to analyze:

```mermaid
graph TB
    Choice["CPU Selection Prompt"]
    
    ARM7["ARM7 (ARMv4T)<br/>Language: ARM:LE:32:v4t"]
    ARM9["ARM9 (ARMv5T)<br/>Language: ARM:LE:32:v5t"]
    
    ARM7Purpose["Typical Functions:<br/>• Sound/Audio<br/>• Touch Screen<br/>• Cryptography<br/>• Real-Time Clock<br/>• Wireless<br/>• Power Management"]
    
    ARM9Purpose["Typical Functions:<br/>• Game Logic<br/>• Graphics/3D<br/>• Main CPU Tasks<br/>• VRAM Access"]
    
    ARM7Load["loadARM7Overlays()<br/>SubRomOffset, SubSize<br/>No decompression<br/>SubOVT overlays"]
    
    ARM9Load["loadARM9Overlays()<br/>MainRomOffset, MainSize<br/>Optional decompression<br/>MainOVT overlays"]
    
    Choice -->|"ARM7"| ARM7
    Choice -->|"ARM9"| ARM9
    
    ARM7 --> ARM7Purpose
    ARM9 --> ARM9Purpose
    
    ARM7Purpose --> ARM7Load
    ARM9Purpose --> ARM9Load
```

### ARM9 Loading Path

When ARM9 is selected:

1. **Header Parsing**: Read values from `RomHeader`
   - `MainRomOffset`: File offset of ARM9 binary
   - `MainEntryAddress`: ARM9 entrypoint address
   - `MainRamAddress`: Base RAM address for ARM9
   - `MainSize`: Size of ARM9 binary

2. **Decompression** (if `usesNintendoSDK == true`):
   - Call `NDS.GetDecompressedARM9()` to decompress using CRT0 algorithm
   - Decompressed size may exceed `MainSize`

3. **Memory Block Creation**:
   - Create `"ARM9_Main_Memory"` block at `MainRamAddress`
   - Mark as readable, writable, executable
   - Populate with decompressed or raw bytes

4. **Additional Memory Regions**:
   - Create uninitialized blocks from `NDSMemRegionList.getARM9Regions()`
   - Includes I/O, VRAM, cartridge interface, etc.

5. **Labels**: Apply hardware register labels from `NDSLabelList.getARM9Labels()`

6. **Overlays**: Load ARM9 overlays from Main OVT (Overlay Table)

7. **Entrypoint**: Set to `MainEntryAddress`, create function `_entry_arm9`

**Sources**: [src/main/java/ntrghidra/NTRGhidraLoader.java:280-356]()

### ARM7 Loading Path

When ARM7 is selected:

1. **Header Parsing**: Read values from `RomHeader`
   - `SubRomOffset`: File offset of ARM7 binary
   - `SubEntryAddress`: ARM7 entrypoint address
   - `SubRamAddress`: Base RAM address for ARM7
   - `SubSize`: Size of ARM7 binary

2. **No Decompression**: ARM7 binaries are never compressed in commercial games

3. **Memory Block Creation**:
   - Create `"ARM7_Main_Memory"` block at `SubRamAddress`
   - Mark as readable, writable, executable
   - Populate with raw bytes from ROM

4. **Additional Memory Regions**:
   - Create uninitialized blocks from `NDSMemRegionList.getARM7Regions()`
   - Includes BIOS, WRAM, wireless, sound, etc.

5. **Labels**: Apply hardware register labels from `NDSLabelList.getARM7Labels()`

6. **Overlays**: Load ARM7 overlays from Sub OVT (rarely used)

7. **Entrypoint**: Set to `SubEntryAddress`, create function `_entry_arm7`

**Sources**: [src/main/java/ntrghidra/NTRGhidraLoader.java:357-408]()

## Overlay Selection

After creating the main memory block, the loader presents an overlay selection dialog:

```mermaid
sequenceDiagram
    participant Loader as "NTRGhidraLoader"
    participant Dialog as "OverlaySelectionDialog"
    participant User as "User"
    participant Program as "Ghidra Program"
    
    Loader->>Loader: "generateOverlayNames(nds, isARM7)"
    Note over Loader: "Creates names:<br/>overlay_000, overlay_d_001, etc."
    
    Loader->>Dialog: "new OverlaySelectionDialog(title, names, true)"
    Dialog->>User: "Display overlay list with checkboxes"
    
    User->>Dialog: "Select/deselect overlays"
    User->>Dialog: "Click OK"
    
    Dialog->>Loader: "Return boolean[] isOverlayEnabled"
    
    loop "For each overlay in OVT"
        alt "isOverlayEnabled[i] == true"
            Loader->>Program: "MemoryBlockUtils.createInitializedBlock()"
            Note over Loader,Program: "Read overlay data from FAT,<br/>decompress if compressed,<br/>create initialized memory block"
        else "isOverlayEnabled[i] == false"
            Loader->>Program: "MemoryBlockUtils.createUninitializedBlock()"
            Note over Loader,Program: "Create placeholder block<br/>at overlay's RamAddress<br/>(can be initialized later via plugin)"
        end
    end
```

### Overlay Naming Convention

The `generateOverlayNames()` method creates standardized names:

| CPU | Compressed | Example Name | Pattern |
|-----|------------|--------------|---------|
| ARM9 | No | `overlay_000` | `overlay_{index}` |
| ARM9 | Yes | `overlay_d_001` | `overlay_d_{index}` |
| ARM7 | N/A | `suboverlay_0_5` | `suboverlay_{index}_{id}` |

- **Index**: Zero-padded to match overlay count (e.g., 3 digits for 100-999 overlays)
- **`d_` prefix**: Indicates decompressed overlay (ARM9 only)
- **`_{id}` suffix**: Includes overlay ID field (ARM7 only)

**Sources**: [src/main/java/ntrghidra/NTRGhidraLoader.java:415-450]()

### Overlay Loading Details

For each overlay in the Overlay Table (OVT):

1. **Locate in File**: Use File Allocation Table (FAT) entry
   - `fatAddr = Header.FatOffset + (8 * overlay.FileId)`
   - Read file start/end offsets from FAT

2. **Decompression** (ARM9, if `overlay.Flag.isCompressed()`):
   - Read compressed bytes
   - Call `NDS.GetDecompressedOverlay(compressed)` using CRT0 algorithm

3. **Memory Block Creation**:
   - **If selected**: Create initialized block at `overlay.RamAddress` with overlay data
   - **If not selected**: Create uninitialized block as placeholder

The uninitialized blocks serve as placeholders that can be initialized later using the NTRGhidraPlugin (see [Dynamic Overlay Loading](#2.3)).

**Sources**: [src/main/java/ntrghidra/NTRGhidraLoader.java:153-216](), [src/main/java/ntrghidra/NTRGhidraLoader.java:219-268]()

## Post-Load Program Structure

After loading completes, the Ghidra program contains:

```mermaid
graph TB
    subgraph "Ghidra Program"
        subgraph "Memory Blocks"
            Main["ARM9_Main_Memory or<br/>ARM7_Main_Memory<br/>(Initialized, R+W+X)"]
            
            Regions["Hardware Memory Regions<br/>(Uninitialized)<br/>• I/O Ports<br/>• VRAM<br/>• WRAM<br/>• etc."]
            
            Overlays["Overlay Blocks<br/>(Initialized or Uninitialized)<br/>• overlay_000<br/>• overlay_d_001<br/>• ..."]
        end
        
        subgraph "Symbols"
            Entry["Entrypoint:<br/>_entry_arm9 or _entry_arm7"]
            
            Labels["Hardware Register Labels<br/>(from NDSLabelList)<br/>• DISPCNT<br/>• DMA0SAD<br/>• SOUNDCNT<br/>• etc."]
        end
        
        subgraph "Analysis"
            Disasm["Initial Disassembly<br/>at entrypoint"]
        end
    end
    
    Main --> Entry
    Entry --> Disasm
    Labels -.-> Regions
```

### Memory Map Example (ARM9)

| Block Name | Address Range | Type | Purpose |
|------------|---------------|------|---------|
| `ARM9_Main_Memory` | `0x02000000 - 0x023FFFFF` | Initialized | Main executable code and data |
| `IO_Ports` | `0x04000000 - 0x04FFFFFF` | Uninitialized | Memory-mapped hardware registers |
| `VRAM` | `0x06000000 - 0x06FFFFFF` | Uninitialized | Video RAM |
| `overlay_000` | (varies) | Init/Uninit | Overlay 0 code/data |
| `overlay_d_001` | (varies) | Init/Uninit | Overlay 1 code/data (decompressed) |

The specific addresses and sizes are determined by the ROM header and overlay tables. Memory regions are documented in detail in [Memory Regions](#4.1).

**Sources**: [src/main/java/ntrghidra/NTRGhidraLoader.java:336-343](), [src/main/java/ntrghidra/NTRGhidraLoader.java:387-394]()

## Common Loading Scenarios

### Scenario 1: Commercial Game, ARM9

```
User Selections:
├─ Commercial ROM: YES
├─ CPU: ARM9
└─ Overlays: Select 5 out of 50 overlays

Result:
├─ ARM9_Main_Memory: Decompressed using CRT0
├─ Memory regions: ARM9-specific (I/O, VRAM, etc.)
├─ Labels: ARM9 hardware registers
├─ Overlays: 5 initialized, 45 uninitialized placeholders
└─ Entrypoint: _entry_arm9 at MainEntryAddress
```

### Scenario 2: Homebrew, ARM7

```
User Selections:
├─ Commercial ROM: NO
├─ CPU: ARM7
└─ Overlays: None (typically)

Result:
├─ ARM7_Main_Memory: Raw binary, no decompression
├─ Memory regions: ARM7-specific (BIOS, WRAM, Sound, etc.)
├─ Labels: ARM7 hardware registers
├─ Overlays: None or uninitialized placeholders
└─ Entrypoint: _entry_arm7 at SubEntryAddress
```

**Sources**: [README.md:76-84]()

## Key Implementation Classes

The loading process involves these primary classes:

| Class | File | Role |
|-------|------|------|
| `NTRGhidraLoader` | [NTRGhidraLoader.java]() | Main loader, extends `AbstractLibrarySupportLoader`, handles load workflow |
| `NDS` | [NDS.java]() | Parses ROM format, header, overlay tables, FAT |
| `OverlaySelectionDialog` | [OverlaySelectionDialog.java]() | UI dialog for selecting overlays during import |
| `NDSLabelList` | [NDSLabelList.java]() | Provides hardware register labels for ARM7/ARM9 |
| `NDSMemRegionList` | [NDSMemRegionList.java]() | Provides memory region definitions for ARM7/ARM9 |

**Sources**: [src/main/java/ntrghidra/NTRGhidraLoader.java:59-451]()

## Next Steps

After loading an NDS ROM:

1. **Begin Analysis**: Ghidra auto-analysis will process the disassembled code
2. **Load More Overlays**: Use the NTRGhidraPlugin to dynamically load additional overlays (see [Dynamic Overlay Loading](#2.3))
3. **Apply Function IDs**: Use Ghidra's Function ID to identify NitroSDK library functions (see [Function Identification Database](#6.1))
4. **Explore Memory Map**: Examine hardware registers and memory-mapped I/O (see [Hardware Registers and Labels](#4.2))

**Sources**: [README.md:59-69]()

---

# Page: Dynamic Overlay Loading

# Dynamic Overlay Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ntrghidra/OverlaySelectionDialog.java](src/main/java/ntrghidra/OverlaySelectionDialog.java)
- [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java](src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java)
- [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java](src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java)
- [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java](src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java)

</details>



This page explains how to use NTRGhidra's dynamic overlay loading feature during analysis. This feature allows you to selectively load and unload Nintendo DS overlays after the initial ROM import, enabling analysis of different code paths without reloading the entire program.

For information about the initial overlay selection during ROM import, see [Loading NDS ROMs](#2.2). For architectural details about the plugin system, see [Plugin System](#3.5).

## Overview

Nintendo DS games use overlays to swap code modules in and out of memory at runtime. NTRGhidra initially creates uninitialized memory blocks for all overlays, but the dynamic overlay loading feature allows you to selectively initialize these blocks with actual overlay data during your analysis session. This is particularly useful when:

- Analyzing specific game features that use particular overlays
- Conserving memory by only loading overlays you're currently investigating
- Switching between different overlay configurations without reimporting the ROM

**Sources:** [README.md:59-69]()

## Prerequisites

### Enabling the Plugin

The dynamic overlay loading feature is implemented by `NTRGhidraPlugin` and must be explicitly enabled before use.

1. Open Ghidra's main window (not the CodeBrowser)
2. Navigate to **File → Configure → Miscellaneous → NTRGhidraPlugin**
3. Check the box next to **NTRGhidraPlugin** to enable it
4. Restart Ghidra

**Sources:** [README.md:21-25](), [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:57-66]()

### ROM File Requirements

The plugin requires access to the original ROM file used during import. The ROM file must:

| Requirement | Description |
|-------------|-------------|
| **File Path** | Must be at the exact same file path as when the program was imported |
| **File Hash** | MD5 and SHA256 hashes must match the original file |
| **CRC Check** | Nintendo logo CRC must be valid (0xCF56) |
| **Overlay Data** | File must contain valid FAT (File Allocation Table) and overlay data |

If the ROM file has been moved, the plugin will prompt you to manually locate it. If the file's checksums don't match, the plugin will disable itself to prevent loading incorrect overlay data.

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:109-167](), [README.md:66]()

## Using the Overlay Manager

### Accessing the Interface

Once the plugin is enabled and a compatible NDS program is loaded, the overlay manager interface becomes available:

1. The plugin activates automatically when an NTRGhidra program is opened
2. A toolbar button appears with either the ARM7 or ARM9 icon, depending on which processor was selected during import
3. Click the toolbar button to open the **Overlay Selection Dialog**

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:168-187]()

### Overlay Selection Dialog

```mermaid
graph TB
    subgraph Dialog["OverlaySelectionDialog"]
        Title["Title: ARM7/ARM9 Overlays"]
        List["Scrollable Checkbox List"]
        SelectAll["Select All Button"]
        SelectNone["Select None Button"]
        OK["OK Button"]
        Cancel["Cancel Button"]
    end
    
    Title --> List
    List --> SelectAll
    List --> SelectNone
    SelectAll --> OK
    SelectNone --> OK
    OK --> Cancel
    
    List -.displays.-> Overlays["overlay_0000<br/>overlay_0001<br/>overlay_0002<br/>..."]
```

The dialog displays all available overlays for the selected processor (ARM7 or ARM9). Each overlay is represented by a checkbox with its name. Overlays are named using zero-padded indices (e.g., `overlay_0000`, `overlay_0001`).

**Dialog Controls:**

| Control | Function |
|---------|----------|
| **Checkboxes** | Check to initialize an overlay, uncheck to keep it uninitialized |
| **Select All** | Checks all overlay checkboxes |
| **Select None** | Unchecks all overlay checkboxes |
| **OK** | Confirms the selection and applies changes |
| **Cancel** | Closes the dialog without making changes |

The dialog automatically reflects the current state of each overlay—checked if initialized, unchecked if uninitialized.

**Sources:** [src/main/java/ntrghidra/OverlaySelectionDialog.java:49-171](), [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:137-166]()

### Applying Overlay Changes

When you click **OK**, the system performs the following workflow:

```mermaid
sequenceDiagram
    participant User
    participant Dialog as "OverlaySelectionDialog"
    participant Provider as "NTRGhidraComponentProvider"
    participant ROM as "ByteProvider"
    participant Cmd as "InitializeOverlayCmd"
    participant Memory as "Ghidra Memory"
    
    User->>Dialog: Select overlays
    User->>Dialog: Click OK
    Dialog->>Provider: Get selected states
    Provider->>User: Show confirmation dialog
    User->>Provider: Confirm
    
    loop For each overlay
        alt Uninitialized AND selected
            Provider->>ROM: Load ROM file
            Provider->>Cmd: Create InitializeOverlayCmd
            Cmd->>ROM: Read overlay from FAT
            alt Overlay is compressed
                Cmd->>Cmd: Decompress
            end
            Cmd->>Memory: Convert to initialized
            Cmd->>Memory: Write overlay bytes
        else Initialized AND not selected
            Provider->>Memory: UninitializedBlockCmd
        end
    end
    
    Provider->>Dialog: Close
```

1. A confirmation dialog appears asking "Are you really sure?"
2. Upon confirmation, the ROM file is loaded via `ByteProvider`
3. For each overlay that changed state:
   - **Initialize**: If the overlay was uninitialized and is now selected, `InitializeOverlayCmd` is executed
   - **Uninitialize**: If the overlay was initialized and is now deselected, `UninitializedBlockCmd` is executed
4. Each command runs as a background task to avoid blocking the UI

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:189-222]()

## Overlay Memory Block States

Overlay memory blocks exist in one of two states:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: Created during<br/>ROM import
    Uninitialized --> Initialized: InitializeOverlayCmd
    Initialized --> Uninitialized: UninitializedBlockCmd
    
    state Uninitialized {
        [*] --> Allocated
        Allocated: Memory address allocated
        Allocated: No data written
        Allocated: Appears in memory map
    }
    
    state Initialized {
        [*] --> Loaded
        Loaded: Contains overlay data
        Loaded: Data decompressed if needed
        Loaded: Available for analysis
    }
```

| State | Description | Memory Usage | Analysis Capability |
|-------|-------------|--------------|---------------------|
| **Uninitialized** | Memory block exists with address and size, but contains no data | Minimal (metadata only) | Cannot disassemble or analyze code |
| **Initialized** | Memory block contains actual overlay data from ROM | Full overlay size | Can disassemble, analyze, and cross-reference |

**Sources:** [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:98-104]()

## Initialization Process

### InitializeOverlayCmd Workflow

The `InitializeOverlayCmd` class handles the overlay initialization process:

```mermaid
flowchart TD
    Start["InitializeOverlayCmd.applyTo()"]
    ReadFAT["Read FAT entry<br/>fatAddr = FatOffset + 8 * FileId"]
    CheckComp{"Overlay<br/>compressed?"}
    ReadComp["Read compressed data<br/>from fileStart to fileEnd"]
    Decompress["nds.GetDecompressedOverlay()"]
    ReadRaw["Create InputStream<br/>at FAT address"]
    Convert["Convert memory block<br/>to initialized"]
    Write["Write overlay bytes<br/>to memory block"]
    End["Complete"]
    
    Start --> ReadFAT
    ReadFAT --> CheckComp
    CheckComp -->|Yes| ReadComp
    CheckComp -->|No| ReadRaw
    ReadComp --> Decompress
    Decompress --> Convert
    ReadRaw --> Convert
    Convert --> Write
    Write --> End
```

**Key Operations:**

1. **FAT Lookup** [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:69](): Calculates FAT address: `FatOffset + (8 * overlay.FileId)`
2. **Compression Check** [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:76](): Checks `overlay.Flag.isCompressed()`
3. **Data Loading** [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:83-91](): Reads overlay data, decompressing if necessary
4. **Memory Conversion** [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:102](): `program.getMemory().convertToInitialized(memoryBlock, 0x00)`
5. **Data Write** [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:103](): `program.getMemory().setBytes(memoryBlock.getStart(), memBlockData)`

All operations occur within a transaction [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:99-104]() that can be rolled back on failure.

**Sources:** [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:67-119]()

## Plugin Activation and Validation

### Activation Workflow

When a program is activated in Ghidra, `NTRGhidraPlugin` performs extensive validation:

```mermaid
flowchart TD
    Activate["programActivated()"]
    CheckFormat{"Executable format<br/>== 'NDS ROM'?"}
    CheckCPU{"Language ID<br/>ARM7 or ARM9?"}
    CheckFile{"ROM file<br/>exists?"}
    PromptUser["Show file chooser dialog"]
    CheckPath{"Same path<br/>as import?"}
    CalcHash["Calculate MD5/SHA256"]
    CheckHash{"Hashes<br/>match?"}
    LoadNDS["Load NDS structure"]
    MigrateName["Migrate old overlay names"]
    CreateProvider["Create NTRGhidraComponentProvider"]
    Disable["Disable plugin"]
    
    Activate --> CheckFormat
    CheckFormat -->|No| Disable
    CheckFormat -->|Yes| CheckCPU
    CheckCPU -->|No| Disable
    CheckCPU -->|Yes| CheckFile
    CheckFile -->|No| PromptUser
    CheckFile -->|Yes| CheckPath
    PromptUser --> CheckPath
    CheckPath -->|No| CalcHash
    CheckPath -->|Yes| LoadNDS
    CalcHash --> CheckHash
    CheckHash -->|No| Disable
    CheckHash -->|Yes| LoadNDS
    LoadNDS --> MigrateName
    MigrateName --> CreateProvider
```

**Validation Steps:**

| Step | Location | Purpose |
|------|----------|---------|
| **Format Check** | [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:95-98]() | Ensures program was loaded by `NTRGhidraLoader` |
| **CPU Check** | [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:102-107]() | Verifies language is ARM7 or ARM9 |
| **File Existence** | [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:109-147]() | Checks if ROM file exists at original path |
| **Hash Validation** | [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:151-166]() | Compares MD5 and SHA256 against program metadata |
| **CRC Check** | [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:246-252]() | Validates Nintendo logo CRC (0xCF56) |

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:93-223]()

### Overlay Name Migration

The plugin includes compatibility logic to migrate older overlay naming schemes [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:189-219]():

```mermaid
flowchart LR
    Old["overlay_0<br/>overlay_1<br/>overlay_2"]
    Check{"Old name<br/>exists?"}
    Rename["Rename to new name"]
    New["overlay_0000<br/>overlay_0001<br/>overlay_0002"]
    
    Old --> Check
    Check -->|Yes| Rename
    Check -->|No| New
    Rename --> New
```

This ensures programs created with older versions of NTRGhidra continue to work with the current plugin.

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:189-219]()

## Component Architecture

The dynamic overlay loading feature involves four primary classes:

```mermaid
graph TB
    Plugin["NTRGhidraPlugin<br/>Entry point and validation"]
    Provider["NTRGhidraComponentProvider<br/>UI coordination"]
    Dialog["OverlaySelectionDialog<br/>User interface"]
    Command["InitializeOverlayCmd<br/>Memory modification"]
    
    Plugin -->|Creates| Provider
    Provider -->|Contains| Dialog
    Provider -->|Executes| Command
    
    Plugin -.validates.-> ROM["ROM File"]
    Provider -.reads.-> ROM
    Command -.loads.-> ROM
    
    Command -->|Modifies| Memory["MemoryBlock"]
    Dialog -.reflects.-> Memory
```

| Class | Responsibility | Key Methods |
|-------|---------------|-------------|
| `NTRGhidraPlugin` | Plugin lifecycle, ROM validation, component creation | `programActivated()`, `loadNDSFile()` |
| `NTRGhidraComponentProvider` | UI management, command orchestration | `callbackButtonOK()`, `buildMainPanel()` |
| `OverlaySelectionDialog` | Checkbox list presentation, user input | `getSelected()`, `setSelected()`, `show()` |
| `InitializeOverlayCmd` | Overlay data loading, memory block initialization | `applyTo()` |

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:67-270](), [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:57-228](), [src/main/java/ntrghidra/OverlaySelectionDialog.java:49-248](), [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:43-121]()

## Error Handling

The plugin implements multiple error handling mechanisms:

| Error Condition | Detection Location | User Response |
|----------------|-------------------|---------------|
| **ROM file not found** | [NTRGhidraPlugin.java:109-147]() | Dialog prompts to locate file manually |
| **Hash mismatch** | [NTRGhidraPlugin.java:156-161]() | Error dialog shown, plugin disabled |
| **Invalid CRC** | [NTRGhidraPlugin.java:248-251]() | Warning logged, returns null |
| **I/O exception** | [InitializeOverlayCmd.java:92-96]() | Error dialog, overlay not initialized |
| **Memory write failure** | [InitializeOverlayCmd.java:106-117]() | Transaction rolled back, error shown |

All errors are logged with appropriate severity levels (ERROR, WARN, DEBUG) for troubleshooting.

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:109-186](), [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:92-117]()

## Thread Safety Considerations

The `NTRGhidraComponentProvider` includes explicit warnings about thread safety [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:59-82]():

- `program`, `nds`, `fileROM`, and `fsrlROM` fields are not thread-safe
- UI operations run on the Swing event dispatch thread
- Heavy operations execute as `BackgroundCommand` instances [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:214]()
- Memory modifications occur within program transactions

This architecture ensures the UI remains responsive while overlay initialization proceeds in the background.

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:59-82](), [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:52-59]()

---

# Page: Architecture Overview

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

# Page: Loader System

# Loader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/NDS.java](src/main/java/ntrghidra/NDS.java)
- [src/main/java/ntrghidra/NTRGhidraLoader.java](src/main/java/ntrghidra/NTRGhidraLoader.java)

</details>



## Purpose and Scope

The Loader System is responsible for identifying Nintendo DS ROM files, prompting the user for processor selection, and creating the initial Ghidra program with memory blocks, labels, and overlays. This system implements the Ghidra loader interface to integrate NDS ROM support into Ghidra's file import workflow.

This page covers the `NTRGhidraLoader` class and its role in the initial program setup. For details on the NDS ROM format itself, see [NDS ROM Format](#3.2). For ARM9-specific binary processing and decompression, see [ARM9 Processing](#3.3). For runtime overlay management after initial load, see [Plugin System](#3.5).

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:1-452]()

---

## Loader Architecture Overview

The `NTRGhidraLoader` class extends Ghidra's `AbstractLibrarySupportLoader` to provide NDS ROM loading capabilities. It serves as the entry point for importing NDS binaries into Ghidra and orchestrates the entire initial program creation process.

### Class Structure

```mermaid
classDiagram
    class AbstractLibrarySupportLoader {
        <<Ghidra API>>
    }
    
    class NTRGhidraLoader {
        +String EXECUTABLE_FORMAT
        +String LANGUAGE_ID_ARM7
        +String LANGUAGE_ID_ARM9
        -boolean isARM7
        -boolean usesNintendoSDK
        +getName() String
        +findSupportedLoadSpecs() Collection~LoadSpec~
        #load() void
        -promptToAskCPU() boolean
        -promptToAskSDK() boolean
        -loadARM9Overlays() void
        -loadARM7Overlays() void
        +generateOverlayNames() String[]
    }
    
    class NDS {
        +RomHeader Header
        +NitroFooter StaticFooter
        +RomOVT[] MainOvt
        +RomOVT[] SubOvt
        +GetDecompressedARM9() byte[]
        +GetDecompressedOverlay() byte[]
    }
    
    class NDSLabelList {
        +getARM9Labels() List~NDSLabel~
        +getARM7Labels() List~NDSLabel~
    }
    
    class NDSMemRegionList {
        +getARM9Regions() List~NDSMemRegion~
        +getARM7Regions() List~NDSMemRegion~
    }
    
    AbstractLibrarySupportLoader <|-- NTRGhidraLoader
    NTRGhidraLoader --> NDS : "parses ROM"
    NTRGhidraLoader --> NDSLabelList : "applies labels"
    NTRGhidraLoader --> NDSMemRegionList : "creates regions"
```

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:59-452](), [src/main/java/ntrghidra/NDS.java:18-309]()

---

## ROM Identification and Load Specs

### findSupportedLoadSpecs Method

The `findSupportedLoadSpecs()` method is Ghidra's primary mechanism for determining whether a loader can handle a given file. `NTRGhidraLoader` implements this to identify NDS ROMs and return appropriate load specifications.

```mermaid
flowchart TD
    Entry["findSupportedLoadSpecs(ByteProvider)"]
    
    Entry --> CreateReader["BinaryReader(provider, true)"]
    CreateReader --> ReadCRC["reader.readUnsignedShort(0x15C)"]
    
    ReadCRC --> PromptSDK["promptToAskSDK()"]
    PromptSDK --> CheckSDK{"usesNintendoSDK?"}
    
    CheckSDK -->|"YES"| ValidateCRC{"crcLogo == 0xCF56?"}
    CheckSDK -->|"NO"| SkipValidation["Skip CRC validation"]
    
    ValidateCRC -->|"Invalid"| ReturnEmpty["return Lists.newArrayList()"]
    ValidateCRC -->|"Valid"| PromptCPU["promptToAskCPU()"]
    SkipValidation --> PromptCPU
    
    PromptCPU --> SetCPU["Set isARM7 flag"]
    SetCPU --> CheckCPU{"isARM7?"}
    
    CheckCPU -->|"true"| ARM7Spec["LoadSpec(LANGUAGE_ID_ARM7)"]
    CheckCPU -->|"false"| ARM9Spec["LoadSpec(LANGUAGE_ID_ARM9)"]
    
    ARM7Spec --> ReturnSpec["return List.of(LoadSpec)"]
    ARM9Spec --> ReturnSpec
```

**Key Implementation Details:**

| Aspect | Implementation | Location |
|--------|----------------|----------|
| Nintendo Logo CRC | Validates 0xCF56 at offset 0x15C for commercial ROMs | [src/main/java/ntrghidra/NTRGhidraLoader.java:130-136]() |
| SDK Detection | User prompt to determine compression handling | [src/main/java/ntrghidra/NTRGhidraLoader.java:103-120]() |
| CPU Selection | User prompt for ARM7 or ARM9 | [src/main/java/ntrghidra/NTRGhidraLoader.java:75-101]() |
| ARM7 Language | `ARM:LE:32:v4t` | [src/main/java/ntrghidra/NTRGhidraLoader.java:62]() |
| ARM9 Language | `ARM:LE:32:v5t` | [src/main/java/ntrghidra/NTRGhidraLoader.java:63]() |

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:122-150]()

---

## User Interaction and Configuration

The loader presents two critical user dialogs during the load specification phase that configure the entire loading process.

### CPU Selection Dialog

The `promptToAskCPU()` method presents a choice between ARM7 and ARM9 processors. This decision determines which binary is loaded and which processor architecture is used.

```mermaid
graph LR
    User["User"] --> Dialog["OptionDialog.showOptionNoCancelDialog"]
    Dialog --> ARM7Button["ARM7 (red)"]
    Dialog --> ARM9Button["ARM9 (green)"]
    
    ARM7Button --> SetARM7["isARM7 = true"]
    ARM9Button --> SetARM9["isARM7 = false"]
    
    SetARM7 --> ARM7Lang["LANGUAGE_ID_ARM7"]
    SetARM9 --> ARM9Lang["LANGUAGE_ID_ARM9"]
```

**ARM7 vs ARM9 Characteristics:**

| Processor | Typical Usage | Language ID | Entry Point |
|-----------|---------------|-------------|-------------|
| ARM7 | Audio, touch screen, cryptography, wireless | `ARM:LE:32:v4t` | `_entry_arm7` |
| ARM9 | Game code, graphics, 3D engine | `ARM:LE:32:v5t` | `_entry_arm9` |

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:75-101](), [src/main/java/ntrghidra/NTRGhidraLoader.java:139-149]()

### SDK Detection Dialog

The `promptToAskSDK()` method determines whether the ROM uses Nintendo's official SDK, which affects compression handling.

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:103-120]()

---

## Program Loading Process

### Load Method Workflow

The `load()` method is the core of the loader system, responsible for creating the Ghidra `Program` object with all necessary memory structures.

```mermaid
flowchart TD
    LoadStart["load(Program, ImporterSettings)"]
    
    LoadStart --> CreateAPI["FlatProgramAPI api = new FlatProgramAPI()"]
    CreateAPI --> ParseNDS["NDS romParser = new NDS(provider)"]
    
    ParseNDS --> BranchCPU{"isARM7?"}
    
    BranchCPU -->|"false (ARM9)"| ReadARM9["Read ARM9 header values"]
    BranchCPU -->|"true (ARM7)"| ReadARM7["Read ARM7 header values"]
    
    ReadARM9 --> CheckSDK9{"usesNintendoSDK?"}
    CheckSDK9 -->|"YES"| Decompress["romParser.GetDecompressedARM9()"]
    CheckSDK9 -->|"NO"| ReadRaw9["provider.readBytes(offset, size)"]
    
    Decompress --> CreateBlock9["createInitializedBlock('ARM9_Main_Memory')"]
    ReadRaw9 --> CreateBlock9
    
    CreateBlock9 --> SetProps9["Set R/W/X permissions"]
    SetProps9 --> WriteBytes9["memory.setBytes(addr, bytes)"]
    WriteBytes9 --> Regions9["Create ARM9 memory regions"]
    Regions9 --> Labels9["Apply ARM9 labels"]
    Labels9 --> Overlays9["loadARM9Overlays()"]
    Overlays9 --> Entry9["Set ARM9 entrypoint"]
    
    ReadARM7 --> CreateBlock7["createInitializedBlock('ARM7_Main_Memory')"]
    CreateBlock7 --> SetProps7["Set R/W/X permissions"]
    SetProps7 --> WriteBytes7["memory.setBytes(addr, bytes)"]
    WriteBytes7 --> Regions7["Create ARM7 memory regions"]
    Regions7 --> Labels7["Apply ARM7 labels"]
    Labels7 --> Overlays7["loadARM7Overlays()"]
    Overlays7 --> Entry7["Set ARM7 entrypoint"]
    
    Entry9 --> Done["Program ready"]
    Entry7 --> Done
```

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:270-413]()

---

## ARM9 Loading Path

The ARM9 loading path is more complex due to potential compression and larger memory footprint.

### Memory Block Creation

```mermaid
graph TB
    subgraph "ARM9 Header Values"
        Offset["MainRomOffset"]
        Entry["MainEntryAddress"]
        Base["MainRamAddress"]
        Size["MainSize"]
    end
    
    subgraph "Conditional Processing"
        SDK{"usesNintendoSDK?"}
        SDK -->|"YES"| Decomp["GetDecompressedARM9()"]
        SDK -->|"NO"| Raw["readBytes(offset, size)"]
    end
    
    subgraph "Memory Block"
        Block["ARM9_Main_Memory"]
        Addr["Address: MainRamAddress"]
        Perms["Permissions: R/W/X"]
    end
    
    Offset --> SDK
    Size --> SDK
    Base --> Addr
    
    Decomp --> Block
    Raw --> Block
    
    Block --> Perms
```

**ARM9 Memory Block Properties:**

| Property | Source | Notes |
|----------|--------|-------|
| Name | Fixed string `"ARM9_Main_Memory"` | [src/main/java/ntrghidra/NTRGhidraLoader.java:296]() |
| Base Address | `Header.MainRamAddress` | [src/main/java/ntrghidra/NTRGhidraLoader.java:286]() |
| Size | Length of decompressed/raw bytes | Variable based on compression |
| Permissions | Read, Write, Execute | [src/main/java/ntrghidra/NTRGhidraLoader.java:305-307]() |
| Initial Value | 0x00 | [src/main/java/ntrghidra/NTRGhidraLoader.java:299]() |

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:280-333]()

### Uninitialized Memory Regions

After creating the main executable block, the loader creates uninitialized memory regions for I/O registers, VRAM, and other hardware-mapped memory.

```java
// From NTRGhidraLoader.java:336-338
for(NDSMemRegion r : NDSMemRegionList.getInstance().getARM9Regions()) {
    api.createMemoryBlock(r.name(), api.toAddr(r.addr()), null, r.size(), true);
}
```

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:336-338]()

### Label Application

Hardware register labels are applied from the `NDSLabelList` singleton:

```java
// From NTRGhidraLoader.java:341-343
for(NDSLabel l : NDSLabelList.getInstance().getARM9Labels()) {
    api.createLabel(api.toAddr(l.addr()), l.name(), true);
}
```

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:341-343]()

---

## ARM7 Loading Path

The ARM7 loading path is simpler as ARM7 binaries are never compressed.

### Memory Block Creation

```mermaid
graph TB
    subgraph "ARM7 Header Values"
        Offset["SubRomOffset"]
        Entry["SubEntryAddress"]
        Base["SubRamAddress"]
        Size["SubSize"]
    end
    
    subgraph "Direct Read"
        Read["provider.readBytes(offset, size)"]
    end
    
    subgraph "Memory Block"
        Block["ARM7_Main_Memory"]
        Addr["Address: SubRamAddress"]
        Perms["Permissions: R/W/X"]
    end
    
    Offset --> Read
    Size --> Read
    Base --> Addr
    
    Read --> Block
    Block --> Perms
```

**ARM7 Memory Block Properties:**

| Property | Source | Notes |
|----------|--------|-------|
| Name | Fixed string `"ARM7_Main_Memory"` | [src/main/java/ntrghidra/NTRGhidraLoader.java:368]() |
| Base Address | `Header.SubRamAddress` | [src/main/java/ntrghidra/NTRGhidraLoader.java:361]() |
| Size | `Header.SubSize` | [src/main/java/ntrghidra/NTRGhidraLoader.java:362]() |
| Permissions | Read, Write, Execute | [src/main/java/ntrghidra/NTRGhidraLoader.java:377-379]() |

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:357-408]()

---

## Overlay Loading System

Overlays are memory segments that can be dynamically loaded at runtime. The loader creates both initialized (loaded) and uninitialized (placeholder) overlay blocks based on user selection.

### Overlay Loading Workflow

```mermaid
flowchart TD
    Start["loadARM9Overlays() / loadARM7Overlays()"]
    
    Start --> GetOVT["Get overlay table: romParser.getMainOVT() or getSubOVT()"]
    GetOVT --> GenNames["generateOverlayNames(nds, isARM7)"]
    GenNames --> Dialog["OverlaySelectionDialog.show()"]
    
    Dialog --> UserChoice["boolean[] isOverlayEnabled"]
    
    UserChoice --> Loop["for each overlay in OVT"]
    
    Loop --> GetFATAddr["fatAddr = FatOffset + (8 * overlay.FileId)"]
    GetFATAddr --> CheckComp{"overlay.Flag.isCompressed()?"}
    
    CheckComp -->|"YES (ARM9 only)"| ReadComp["Read compressed file"]
    CheckComp -->|"NO"| ReadRaw["Read raw file"]
    
    ReadComp --> Decomp["romParser.GetDecompressedOverlay()"]
    Decomp --> CheckEnabled{"isOverlayEnabled[i]?"}
    ReadRaw --> CheckEnabled
    
    CheckEnabled -->|"true"| CreateInit["createInitializedBlock()"]
    CheckEnabled -->|"false"| CreateUninit["createUninitializedBlock()"]
    
    CreateInit --> NextOverlay["Next overlay"]
    CreateUninit --> NextOverlay
    
    NextOverlay --> Loop
    NextOverlay --> Done["Overlay loading complete"]
```

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:153-216](), [src/main/java/ntrghidra/NTRGhidraLoader.java:219-268]()

### Overlay Naming Convention

The `generateOverlayNames()` static method creates consistent overlay names:

**ARM9 Overlay Naming:**

| Component | Example | Description |
|-----------|---------|-------------|
| Prefix | `overlay_` | Fixed prefix for ARM9 |
| Compression Marker | `d_` | Added if compressed |
| Index | `000` | Left-padded overlay index |

**ARM7 Overlay Naming:**

| Component | Example | Description |
|-----------|---------|-------------|
| Prefix | `suboverlay_` | Fixed prefix for ARM7 |
| Index | `000` | Left-padded overlay index |
| ID Suffix | `_15` | Overlay ID appended |

**Examples:**
- `overlay_000` - ARM9 overlay 0, uncompressed
- `overlay_d_001` - ARM9 overlay 1, compressed
- `suboverlay_000_15` - ARM7 overlay 0, ID 15

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:415-450]()

### Overlay Selection Dialog

The `OverlaySelectionDialog` presents a UI for choosing which overlays to initialize:

```mermaid
graph LR
    Dialog["OverlaySelectionDialog"]
    
    Dialog --> Title["Dialog Title"]
    Dialog --> Names["String[] overlayNames"]
    Dialog --> Default["boolean defaultEnabled"]
    
    Dialog --> Show["show(Component)"]
    Show --> Result["boolean[] selections"]
```

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:158-160](), [src/main/java/ntrghidra/NTRGhidraLoader.java:224-226]()

### Overlay Memory Block Types

Overlays are created as either initialized or uninitialized blocks:

**Initialized Blocks (User selected):**
- Created with `MemoryBlockUtils.createInitializedBlock()`
- Loaded with actual overlay data from ROM
- Supports compression for ARM9 overlays
- Readable, writable, executable

**Uninitialized Blocks (Not selected):**
- Created with `MemoryBlockUtils.createUninitializedBlock()`
- Reserve address space without loading data
- Can be initialized later via plugin
- Maintains correct memory layout

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:184-215](), [src/main/java/ntrghidra/NTRGhidraLoader.java:236-266]()

---

## Entry Point Configuration

After all memory blocks, regions, labels, and overlays are configured, the loader sets the program entry point and creates an initial function.

### ARM9 Entry Point

```java
// From NTRGhidraLoader.java:354-356
api.addEntryPoint(api.toAddr(arm9_entrypoint));
api.disassemble(api.toAddr(arm9_entrypoint));
api.createFunction(api.toAddr(arm9_entrypoint), "_entry_arm9");
```

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:354-356]()

### ARM7 Entry Point

```java
// From NTRGhidraLoader.java:405-407
api.addEntryPoint(api.toAddr(arm7_entrypoint));
api.disassemble(api.toAddr(arm7_entrypoint));
api.createFunction(api.toAddr(arm7_entrypoint), "_entry_arm7");
```

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:405-407]()

---

## Loader Constants

The loader defines several important constants:

| Constant | Value | Purpose |
|----------|-------|---------|
| `EXECUTABLE_FORMAT` | `"Nintendo DS (NTR) and DSi (TWL)"` | Display name in Ghidra UI |
| `LANGUAGE_ID_ARM7` | `"ARM:LE:32:v4t"` | ARM7TDMI processor specification |
| `LANGUAGE_ID_ARM9` | `"ARM:LE:32:v5t"` | ARM946E-S processor specification |
| `versionStr` | `"v1.5.0"` | Loader version displayed in dialogs |

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:61-65]()

---

## Integration with NDS Parser

The loader delegates ROM format parsing to the `NDS` class:

```mermaid
graph TD
    Loader["NTRGhidraLoader"]
    
    Loader --> CreateNDS["new NDS(provider)"]
    CreateNDS --> Parser["NDS instance"]
    
    Parser --> Header["Header.MainRomOffset, MainSize, etc."]
    Parser --> MainOvt["MainOvt[] - ARM9 overlays"]
    Parser --> SubOvt["SubOvt[] - ARM7 overlays"]
    Parser --> StaticFooter["StaticFooter - compression info"]
    
    Loader --> DecompARM9["GetDecompressedARM9()"]
    Loader --> DecompOVT["GetDecompressedOverlay(bytes)"]
```

The `NDS` class handles all ROM structure parsing, including:
- Header extraction
- Overlay table population
- Static footer detection for compression

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:278](), [src/main/java/ntrghidra/NDS.java:203-279]()

---

## Error Handling

The loader wraps the entire loading process in exception handling:

```java
// From NTRGhidraLoader.java:409-412
catch (Exception e) {
    e.printStackTrace();
    importerSettings.log().appendException(e);
}
```

Exceptions are:
1. Printed to standard error
2. Logged to Ghidra's import log for user visibility

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:409-412]()

---

# Page: NDS ROM Format

# NDS ROM Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/NDS.java](src/main/java/ntrghidra/NDS.java)
- [src/main/java/ntrghidra/NTRGhidraLoader.java](src/main/java/ntrghidra/NTRGhidraLoader.java)

</details>



This page documents the Nintendo DS ROM file structure and how NTRGhidra parses it. The NDS ROM format contains headers, ARM7/ARM9 executable binaries, overlay tables, and file system structures. The `NDS` class ([src/main/java/ntrghidra/NDS.java]()) implements the parser that extracts these components during the loading process.

For information about how the loader uses this parsed ROM data to create Ghidra programs, see [Loader System](#3.1). For details on ARM9-specific processing including decompression, see [ARM9 Processing](#3.3).

## ROM File Structure Overview

A Nintendo DS ROM file is organized into several distinct sections that must be parsed sequentially. The `NDS` class constructor reads these sections starting from the ROM header at offset 0x0.

```mermaid
graph TB
    ROM["NDS ROM File"]
    
    subgraph "Fixed Offset Structures"
        Header["RomHeader (0x0-0x17F)<br/>Game metadata, offsets, sizes"]
        Logo["Nintendo Logo (0x0C0-0x15B)<br/>Verified by CRC"]
    end
    
    subgraph "Variable Offset Executables"
        ARM9Bin["ARM9 Binary<br/>MainRomOffset → MainSize bytes<br/>May be compressed"]
        ARM7Bin["ARM7 Binary<br/>SubRomOffset → SubSize bytes<br/>Always uncompressed"]
        Footer["NitroFooter (after ARM9)<br/>0xDEC00621 magic<br/>ModuleParams offset"]
    end
    
    subgraph "Overlay Definitions"
        MainOVT["ARM9 Overlay Table<br/>MainOvtOffset → MainOvtSize bytes<br/>Array of RomOVT entries (32 bytes each)"]
        SubOVT["ARM7 Overlay Table<br/>SubOvtOffset → SubOvtSize bytes<br/>Array of RomOVT entries (32 bytes each)"]
    end
    
    subgraph "File System"
        FNT["File Name Table<br/>FntOffset → FntSize bytes<br/>Directory structure"]
        FAT["File Allocation Table<br/>FatOffset → FatSize bytes<br/>8 bytes per file entry"]
        Files["File Data<br/>Variable offsets<br/>Referenced by FAT"]
    end
    
    ROM --> Header
    ROM --> Logo
    ROM --> ARM9Bin
    ROM --> ARM7Bin
    ROM --> Footer
    ROM --> MainOVT
    ROM --> SubOVT
    ROM --> FNT
    ROM --> FAT
    ROM --> Files
    
    Header -.specifies offsets.-> ARM9Bin
    Header -.specifies offsets.-> ARM7Bin
    Header -.specifies offsets.-> MainOVT
    Header -.specifies offsets.-> SubOVT
    Header -.specifies offsets.-> FNT
    Header -.specifies offsets.-> FAT
    
    FAT -.indexes.-> Files
    MainOVT -.references FileId.-> FAT
    SubOVT -.references FileId.-> FAT
```

**Sources:** [src/main/java/ntrghidra/NDS.java:32-279]()

## NDS Class Structure

The `NDS` class and its inner classes provide a strongly-typed representation of the ROM structure. The parser populates these structures by reading from a `ByteProvider`.

```mermaid
classDiagram
    class NDS {
        +RomHeader Header
        +NitroFooter StaticFooter
        +byte[] MainRom
        +byte[] SubRom
        +RomOVT[] MainOvt
        +RomOVT[] SubOvt
        +byte[][] FileData
        +byte[] RSASignature
        +NDS(ByteProvider)
        +getMainOVT() RomOVT[]
        +getSubOVT() RomOVT[]
        +GetDecompressedARM9() byte[]
        +GetDecompressedOverlay(byte[]) byte[]
    }
    
    class RomHeader {
        +String GameName
        +String GameCode
        +String MakerCode
        +int MainRomOffset
        +int MainEntryAddress
        +int MainRamAddress
        +int MainSize
        +int SubRomOffset
        +int SubEntryAddress
        +int SubRamAddress
        +int SubSize
        +int FntOffset
        +int FntSize
        +int FatOffset
        +int FatSize
        +int MainOvtOffset
        +int MainOvtSize
        +int SubOvtOffset
        +int SubOvtSize
        +int BannerOffset
        +short LogoCRC
        +short HeaderCRC
        +RomHeader(BinaryReader)
    }
    
    class RomOVT {
        +int Id
        +int RamAddress
        +int RamSize
        +int BssSize
        +int SinitInit
        +int SinitInitEnd
        +int FileId
        +int CompressedOffset
        +OVTFlag Flag
        +RomOVT(BinaryReader)
    }
    
    class OVTFlag {
        -boolean Compressed
        -boolean AuthenticationCode
        +isCompressed() boolean
        +getAuthenticationCode() boolean
        +OVTFlag(byte)
    }
    
    class NitroFooter {
        +int NitroCode
        +int _start_ModuleParamsOffset
        +int Unknown
        +NitroFooter(BinaryReader)
    }
    
    NDS *-- RomHeader
    NDS *-- NitroFooter
    NDS *-- "0..*" RomOVT
    RomOVT *-- OVTFlag
```

**Sources:** [src/main/java/ntrghidra/NDS.java:18-309]()

## RomHeader Structure

The `RomHeader` class ([src/main/java/ntrghidra/NDS.java:32-135]()) represents the 0x180-byte header at the start of every NDS ROM. The loader validates the `LogoCRC` field at offset 0x15C to verify the file is a genuine NDS ROM ([src/main/java/ntrghidra/NTRGhidraLoader.java:130-136]()).

### Header Field Layout

| Offset | Size | Field Name | Type | Description |
|--------|------|------------|------|-------------|
| 0x000 | 12 | `GameName` | String | Game title (ASCII) |
| 0x00C | 4 | `GameCode` | String | Game code identifier |
| 0x010 | 2 | `MakerCode` | String | Publisher code |
| 0x012 | 1 | `ProductId` | Byte | Product/region identifier |
| 0x013 | 1 | `DeviceType` | Byte | Device type flags |
| 0x014 | 1 | `DeviceSize` | Byte | Device capacity |
| 0x015 | 9 | `ReservedA` | byte[] | Reserved bytes |
| 0x01E | 1 | `GameVersion` | Byte | ROM version number |
| 0x01F | 1 | `Property` | Byte | Autostart flag |
| 0x020 | 4 | `MainRomOffset` | int | ARM9 binary file offset |
| 0x024 | 4 | `MainEntryAddress` | int | ARM9 entry point address |
| 0x028 | 4 | `MainRamAddress` | int | ARM9 load address in RAM |
| 0x02C | 4 | `MainSize` | int | ARM9 binary size |
| 0x030 | 4 | `SubRomOffset` | int | ARM7 binary file offset |
| 0x034 | 4 | `SubEntryAddress` | int | ARM7 entry point address |
| 0x038 | 4 | `SubRamAddress` | int | ARM7 load address in RAM |
| 0x03C | 4 | `SubSize` | int | ARM7 binary size |
| 0x040 | 4 | `FntOffset` | int | File Name Table offset |
| 0x044 | 4 | `FntSize` | int | File Name Table size |
| 0x048 | 4 | `FatOffset` | int | File Allocation Table offset |
| 0x04C | 4 | `FatSize` | int | File Allocation Table size |
| 0x050 | 4 | `MainOvtOffset` | int | ARM9 overlay table offset |
| 0x054 | 4 | `MainOvtSize` | int | ARM9 overlay table size |
| 0x058 | 4 | `SubOvtOffset` | int | ARM7 overlay table offset |
| 0x05C | 4 | `SubOvtSize` | int | ARM7 overlay table size |
| 0x060 | 8 | `RomParamA` | byte[] | ROM control flags |
| 0x068 | 4 | `BannerOffset` | int | Icon/banner offset |
| 0x06C | 2 | `SecureCRC` | short | Secure area CRC |
| 0x06E | 2 | `RomParamB` | byte[] | ROM parameters |
| 0x070 | 4 | `MainAutoloadDone` | int | ARM9 autoload completion |
| 0x074 | 4 | `SubAutoloadDone` | int | ARM7 autoload completion |
| 0x078 | 8 | `RomParamC` | byte[] | ROM parameters |
| 0x080 | 4 | `RomSize` | int | Total ROM size |
| 0x084 | 4 | `HeaderSize` | int | Header size (usually 0x4000) |
| 0x088 | 0x38 | `ReservedB` | byte[] | Reserved region |
| 0x0C0 | 0x9C | `LogoData` | byte[] | Nintendo logo bitmap |
| 0x15C | 2 | `LogoCRC` | short | Logo CRC16 (must be 0xCF56) |
| 0x15E | 2 | `HeaderCRC` | short | Header CRC16 |

**Sources:** [src/main/java/ntrghidra/NDS.java:32-135]()

## ARM9 and ARM7 Executables

The header specifies two separate executable binaries for the dual-processor architecture.

### ARM9 Main Binary

The ARM9 executable is located at `MainRomOffset` and spans `MainSize` bytes ([src/main/java/ntrghidra/NDS.java:210-217]()). Commercial ROMs using the Nintendo SDK typically compress this binary, requiring decompression before analysis. The `NDS` parser reads the raw bytes and checks for the presence of a `NitroFooter` immediately following the binary.

```mermaid
graph LR
    Read["Read MainRom<br/>at MainRomOffset<br/>(MainSize bytes)"]
    Check{"Next int == 0xDEC00621?"}
    Footer["Parse NitroFooter<br/>StaticFooter"]
    NoFooter["StaticFooter = null"]
    
    Read --> Check
    Check -->|"Yes (Nintendo SDK)"| Footer
    Check -->|"No (Homebrew)"| NoFooter
```

The loader uses `GetDecompressedARM9()` ([src/main/java/ntrghidra/NDS.java:296-302]()) to obtain the decompressed binary when `usesNintendoSDK` is true ([src/main/java/ntrghidra/NTRGhidraLoader.java:289-333]()). See [ARM9 Processing](#3.3) for decompression details.

### ARM7 Sub Binary

The ARM7 executable is located at `SubRomOffset` and spans `SubSize` bytes ([src/main/java/ntrghidra/NDS.java:219-220]()). ARM7 binaries are never compressed and are loaded directly into memory ([src/main/java/ntrghidra/NTRGhidraLoader.java:359-384]()).

**Sources:** [src/main/java/ntrghidra/NDS.java:210-220](), [src/main/java/ntrghidra/NTRGhidraLoader.java:280-408]()

## Overlay Tables (OVT)

Overlay tables define code segments that can be dynamically loaded into the same memory regions. Each table is an array of `RomOVT` entries, each 32 bytes (0x20) in size.

### RomOVT Entry Structure

The `RomOVT` class ([src/main/java/ntrghidra/NDS.java:153-199]()) represents a single overlay definition:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | `Id` | Overlay identifier |
| 0x04 | 4 | `RamAddress` | Load address in RAM |
| 0x08 | 4 | `RamSize` | Size in RAM (code + data) |
| 0x0C | 4 | `BssSize` | Uninitialized data size |
| 0x10 | 4 | `SinitInit` | Static initializer start |
| 0x14 | 4 | `SinitInitEnd` | Static initializer end |
| 0x18 | 4 | `FileId` | Index into FAT |
| 0x1C | 3 | `CompressedOffset` | Offset within compressed data (24 bits) |
| 0x1F | 1 | `Flag` | Compression and auth flags (8 bits) |

The `Flag` field is parsed by the `OVTFlag` inner class ([src/main/java/ntrghidra/NDS.java:167-179]()):
- Bit 0: `Compressed` - overlay file is compressed
- Bit 1: `AuthenticationCode` - has authentication

### Overlay Table Parsing

The parser calculates the number of overlays by dividing the table size by 32:

```mermaid
graph TB
    ParseMain["Parse ARM9 OVT"]
    CalcMain["MainOvt.length = MainOvtSize / 32"]
    LoopMain["for i = 0 to length"]
    ReadMain["MainOvt[i] = new RomOVT(reader)"]
    
    ParseSub["Parse ARM7 OVT"]
    CalcSub["SubOvt.length = SubOvtSize / 32"]
    LoopSub["for i = 0 to length"]
    ReadSub["SubOvt[i] = new RomOVT(reader)"]
    
    ParseMain --> CalcMain
    CalcMain --> LoopMain
    LoopMain --> ReadMain
    
    ParseSub --> CalcSub
    CalcSub --> LoopSub
    LoopSub --> ReadSub
```

The loader retrieves these tables via `getMainOVT()` and `getSubOVT()` ([src/main/java/ntrghidra/NDS.java:286-294]()) and generates overlay names using `NTRGhidraLoader.generateOverlayNames()` ([src/main/java/ntrghidra/NTRGhidraLoader.java:415-450]()).

**Sources:** [src/main/java/ntrghidra/NDS.java:153-199](), [src/main/java/ntrghidra/NDS.java:229-237]()

## File Allocation Table (FAT)

The FAT is located at `FatOffset` and contains `FatSize / 8` entries, each 8 bytes:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x0 | 4 | `fileTop` | File start offset in ROM |
| 0x4 | 4 | `fileBottom` | File end offset in ROM |

Overlays reference the FAT through their `FileId` field. The loader calculates the FAT entry address as `FatOffset + (8 * FileId)` and reads the file bounds to extract overlay data ([src/main/java/ntrghidra/NTRGhidraLoader.java:164-171](), [230-235]()).

```mermaid
graph LR
    OVT["RomOVT entry<br/>FileId = N"]
    FAT["FAT Entry<br/>at FatOffset + (8 * N)"]
    File["Overlay File<br/>at fileTop<br/>(fileBottom - fileTop) bytes"]
    
    OVT -->|"references"| FAT
    FAT -->|"specifies bounds"| File
```

**Sources:** [src/main/java/ntrghidra/NDS.java:59-60](), [src/main/java/ntrghidra/NDS.java:239-240](), [src/main/java/ntrghidra/NTRGhidraLoader.java:164-182]()

## NitroFooter Structure

The `NitroFooter` class ([src/main/java/ntrghidra/NDS.java:137-151]()) appears immediately after the ARM9 binary in commercial ROMs. It is identified by the magic number `0xDEC00621` and provides the offset to `ModuleParams` needed for decompression.

### Footer Fields

| Field | Type | Description |
|-------|------|-------------|
| `NitroCode` | int | Magic number (0xDEC00621) |
| `_start_ModuleParamsOffset` | int | Offset to module parameters structure |
| `Unknown` | int | Reserved/unknown value |

The presence of this footer indicates the ROM uses Nintendo SDK compression. The `_start_ModuleParamsOffset` is passed to `ARM9.Decompress()` ([src/main/java/ntrghidra/NDS.java:299]()) to locate decompression metadata. See [CRT0 and Decompression](#3.4) for details on module parameters.

**Sources:** [src/main/java/ntrghidra/NDS.java:137-151](), [src/main/java/ntrghidra/NDS.java:213-217]()

## Parsing Implementation Flow

The `NDS` constructor ([src/main/java/ntrghidra/NDS.java:204-279]()) orchestrates the complete parsing process using a `BinaryReader` in little-endian mode.

```mermaid
sequenceDiagram
    participant C as "NDS Constructor"
    participant R as "BinaryReader"
    participant H as "RomHeader"
    participant F as "NitroFooter"
    participant O as "RomOVT Arrays"
    
    C->>R: new BinaryReader(provider, true)
    C->>H: new RomHeader(reader)
    H->>R: Read header fields (0x0-0x17F)
    H-->>C: Header populated
    
    C->>R: setPointerIndex(MainRomOffset)
    C->>R: readNextByteArray(MainSize)
    R-->>C: MainRom bytes
    
    C->>R: readNextInt()
    alt Magic == 0xDEC00621
        C->>R: setPointerIndex(index - 4)
        C->>F: new NitroFooter(reader)
        F-->>C: StaticFooter populated
    end
    
    C->>R: setPointerIndex(SubRomOffset)
    C->>R: readNextByteArray(SubSize)
    R-->>C: SubRom bytes
    
    C->>R: setPointerIndex(MainOvtOffset)
    loop MainOvtSize / 32 times
        C->>O: MainOvt[i] = new RomOVT(reader)
    end
    
    C->>R: setPointerIndex(SubOvtOffset)
    loop SubOvtSize / 32 times
        C->>O: SubOvt[i] = new RomOVT(reader)
    end
    
    C->>R: setPointerIndex(FatOffset)
    Note over C,R: FAT parsing (commented out)
```

The loader creates an `NDS` instance by passing the `ByteProvider` ([src/main/java/ntrghidra/NTRGhidraLoader.java:278]()) and then queries the parsed structures to create memory blocks and load overlays.

**Sources:** [src/main/java/ntrghidra/NDS.java:204-279](), [src/main/java/ntrghidra/NTRGhidraLoader.java:272-413]()

---

# Page: ARM9 Processing

# ARM9 Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/ARM9.java](src/main/java/ntrghidra/ARM9.java)
- [src/main/java/ntrghidra/CRT0.java](src/main/java/ntrghidra/CRT0.java)

</details>



This page details how NTRGhidra processes ARM9 binaries, including module parameter discovery, decompression, and AutoLoad entry management. ARM9 processing is a critical step in the loader workflow that transforms raw binary data into a structured representation suitable for analysis.

For information about the CRT0 structures and decompression algorithm details, see [CRT0 and Decompression](#3.4). For the overall NDS ROM structure, see [NDS ROM Format](#3.2). For how the loader integrates ARM9 processing, see [Loader System](#3.1).

## Overview

The `ARM9` class is responsible for parsing and processing ARM9 executable binaries from Nintendo DS ROMs. ARM9 binaries may be compressed using the Nintendo SDK's proprietary compression algorithm and contain metadata structures that describe memory layout, dynamic loading segments, and SDK version information.

The primary responsibilities of ARM9 processing include:

1. **Module Parameter Discovery**: Locating the `ModuleParams` structure within the binary
2. **Static Footer Handling**: Detecting and removing static footer metadata
3. **Decompression**: Automatically decompressing binaries that use Nintendo SDK compression
4. **AutoLoad Entry Parsing**: Extracting and organizing dynamically loaded code segments
5. **Memory Access**: Providing read/write operations that correctly map to static and AutoLoad regions

**Sources**: [src/main/java/ntrghidra/ARM9.java:1-217]()

## ARM9 Class Structure

The `ARM9` class maintains the following key components:

| Field | Type | Purpose |
|-------|------|---------|
| `RamAddress` | `int` | Base RAM address where the ARM9 module loads |
| `StaticData` | `byte[]` | Uncompressed static code/data section |
| `_start_ModuleParamsOffset` | `int` | File offset to the ModuleParams structure |
| `_start_ModuleParams` | `CRT0.ModuleParams` | Parsed module metadata |
| `AutoLoadList` | `List<CRT0.AutoLoadEntry>` | Dynamically loaded code/data segments |

### ARM9 Class Relationships

```mermaid
classDiagram
    class ARM9 {
        -int RamAddress
        -byte[] StaticData
        -int _start_ModuleParamsOffset
        -ModuleParams _start_ModuleParams
        -List~AutoLoadEntry~ AutoLoadList
        +ARM9(byte[] Data, int RamAddress)
        +ARM9(byte[] Data, int RamAddress, int offset)
        +static byte[] Decompress(byte[] Data)
        +static byte[] DecompressOVT(byte[] Data)
        +boolean WriteU16LE(int Address, short Value)
        +int ReadU32LE(int Address)
        +boolean WriteU32LE(int Address, int Value)
        -static int FindModuleParams(byte[] Data)
        -static long IndexOf(byte[] Data, byte[] Search)
    }
    
    class CRT0 {
        +static byte[] MIi_UncompressBackward(byte[] Data)
    }
    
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
    }
    
    class AutoLoadEntry {
        +int Address
        +int Size
        +int BssSize
        +byte[] Data
        +AutoLoadEntry(int Address, byte[] Data)
        +AutoLoadEntry(byte[] Data, int Offset)
    }
    
    class IOUtil {
        +static int ReadU32LE(byte[] data, int offset)
        +static void WriteU32LE(byte[] data, int offset, int value)
        +static void WriteU16LE(byte[] data, int offset, short value)
    }
    
    ARM9 --> ModuleParams : contains
    ARM9 --> AutoLoadEntry : contains list
    ARM9 --> CRT0 : uses for decompression
    ARM9 --> IOUtil : uses for byte operations
    ModuleParams --|> CRT0 : inner class
    AutoLoadEntry --|> CRT0 : inner class
```

**Sources**: [src/main/java/ntrghidra/ARM9.java:20-27](), [src/main/java/ntrghidra/CRT0.java:21-80]()

## Module Parameter Discovery

Module parameters are located by searching for a specific byte signature: `0x21 0x06 0xC0 0xDE 0xDE 0xC0 0x06 0x21`. This signature, known as the "NitroCode" marker, appears in every Nintendo SDK compiled binary and is followed by the module's metadata structure.

### Discovery Process

```mermaid
flowchart TD
    Start["FindModuleParams(byte[] Data)"] --> Search["Search for byte pattern<br/>0x21 0x06 0xC0 0xDE<br/>0xDE 0xC0 0x06 0x21"]
    Search --> Found{Pattern<br/>found?}
    Found -->|No| Return1["Return 0xFFFFFFE3<br/>(not found marker)"]
    Found -->|Yes| Calc["Calculate offset:<br/>pattern_index - 0x1C"]
    Calc --> Return2["Return offset to<br/>ModuleParams structure"]
    
    Return2 --> Parse["ModuleParams constructor<br/>reads 9 fields from offset"]
    Parse --> Fields["AutoLoadListOffset<br/>AutoLoadListEnd<br/>AutoLoadStart<br/>StaticBssStart<br/>StaticBssEnd<br/>CompressedStaticEnd<br/>SDKVersion<br/>NitroCodeBE<br/>NitroCodeLE"]
```

The offset calculation subtracts `0x1C` (28 bytes) from the pattern location because the `ModuleParams` structure begins 28 bytes before the NitroCode signature.

**Sources**: [src/main/java/ntrghidra/ARM9.java:174-177](), [src/main/java/ntrghidra/ARM9.java:179-200](), [src/main/java/ntrghidra/CRT0.java:23-34]()

## Static Footer Handling

Some ARM9 binaries contain a static footer appended to the end of the file. This footer provides an alternative location for the `ModuleParams` offset.

### Footer Structure

The static footer consists of 12 bytes at the end of the binary:

| Offset from end | Size | Description |
|----------------|------|-------------|
| -12 | 4 bytes | Magic value: `0xDEC00621` |
| -8 | 4 bytes | Offset to `ModuleParams` structure |
| -4 | 4 bytes | (unused) |

If the magic value `0xDEC00621` is detected, the loader:
1. Reads the `ModuleParams` offset from position `-8`
2. Removes the 12-byte footer by creating a truncated copy of the data
3. Updates the `_start_ModuleParamsOffset` with the footer-provided value

```mermaid
flowchart LR
    Input["ARM9 Binary with<br/>Static Footer"] --> Check{"Magic at offset<br/>length - 12 == 0xDEC00621?"}
    Check -->|No| Normal["Use FindModuleParams()"]
    Check -->|Yes| ReadOffset["Read offset from<br/>position length - 8"]
    ReadOffset --> Truncate["Create new array<br/>without last 12 bytes"]
    Truncate --> UseOffset["Use footer-provided<br/>ModuleParams offset"]
    Normal --> Continue["Continue processing"]
    UseOffset --> Continue
```

**Sources**: [src/main/java/ntrghidra/ARM9.java:36-45]()

## Decompression Process

ARM9 binaries may be compressed using the Nintendo SDK's proprietary backward decompression algorithm. The `CompressedStaticEnd` field in `ModuleParams` indicates whether decompression is required.

### Decompression Decision Flow

```mermaid
flowchart TD
    Start["ARM9 Constructor"] --> ParseMP1["Parse ModuleParams<br/>(may be on compressed data)"]
    ParseMP1 --> CheckComp{"ModuleParams.<br/>CompressedStaticEnd != 0?"}
    CheckComp -->|No| NotComp["Binary is uncompressed"]
    CheckComp -->|Yes| Decomp["Call Decompress(Data, offset)"]
    
    Decomp --> CheckZero{"Value at offset + 0x14<br/>== 0?"}
    CheckZero -->|Yes| AlreadyUncomp["Already uncompressed,<br/>return original data"]
    CheckZero -->|No| CallCRT0["CRT0.MIi_UncompressBackward(Data)"]
    
    CallCRT0 --> ClearFlag["Write 0x0 to offset + 0x14<br/>in decompressed result"]
    ClearFlag --> ParseMP2["Re-parse ModuleParams<br/>on decompressed data"]
    
    NotComp --> ExtractStatic["Extract StaticData region"]
    AlreadyUncomp --> ExtractStatic
    ParseMP2 --> ExtractStatic
```

The decompression process:
1. Checks if `CompressedStaticEnd` is non-zero
2. If compressed, calls `CRT0.MIi_UncompressBackward()` to decompress
3. Clears the `CompressedStaticEnd` field in the result by writing `0x0`
4. Re-parses `ModuleParams` on the decompressed data

**Sources**: [src/main/java/ntrghidra/ARM9.java:53-57](), [src/main/java/ntrghidra/ARM9.java:163-172](), [src/main/java/ntrghidra/CRT0.java:82-133]()

### Static Decompression Methods

The `ARM9` class provides two static decompression methods for external use:

**`Decompress(byte[] Data)`**: Automatically finds `ModuleParams` and decompresses if necessary. Returns the original data if no module parameters are found or if already uncompressed.

**`DecompressOVT(byte[] Data)`**: Directly decompresses overlay data without checking for module parameters. Used specifically for overlay table entries that are always compressed.

**Sources**: [src/main/java/ntrghidra/ARM9.java:142-172]()

## AutoLoad Entry Processing

AutoLoad entries represent dynamically loaded code segments that exist separately from the main static binary. These segments are loaded at runtime by the CRT0 initialization code.

### AutoLoad Structure

Each `AutoLoadEntry` contains:

| Field | Type | Description |
|-------|------|-------------|
| `Address` | `int` | Target RAM address for this segment |
| `Size` | `int` | Size of initialized data in bytes |
| `BssSize` | `int` | Size of uninitialized BSS region in bytes |
| `Data` | `byte[]` | The actual binary data for this segment |

### AutoLoad Parsing Process

```mermaid
flowchart TD
    Start["After decompression"] --> CalcNum["Calculate number of entries:<br/>(AutoLoadListEnd - AutoLoadListOffset) / 0xC"]
    CalcNum --> InitOffset["Initialize data offset:<br/>AutoLoadStart - RamAddress"]
    InitOffset --> Loop["For each entry i = 0 to nr-1"]
    
    Loop --> ReadEntry["Read AutoLoadEntry at:<br/>AutoLoadListOffset - RamAddress + i * 0xC"]
    ReadEntry --> ParseFields["Parse Address, Size, BssSize<br/>from 12-byte structure"]
    ParseFields --> AllocData["Allocate byte array of Size bytes"]
    AllocData --> CopyData["Copy data from current offset<br/>to entry.Data"]
    CopyData --> AddToList["Add entry to AutoLoadList"]
    AddToList --> IncOffset["Increment offset by Size"]
    IncOffset --> CheckMore{More<br/>entries?}
    CheckMore -->|Yes| Loop
    CheckMore -->|No| Done["AutoLoad processing complete"]
```

The AutoLoad list is stored in memory immediately after the static section. Each entry descriptor is 12 bytes (`0xC` bytes) and contains the three integer fields. The actual data for each segment follows sequentially after the static data region.

**Sources**: [src/main/java/ntrghidra/ARM9.java:63-80](), [src/main/java/ntrghidra/CRT0.java:59-80]()

## Memory Layout

The ARM9 module's memory layout is divided into distinct regions:

```mermaid
flowchart TB
    subgraph "ARM9 Memory Layout"
        direction TB
        
        RamAddr["RamAddress<br/>(Base Address)"]
        StaticStart["Static Section Start"]
        AutoLoadStart["AutoLoad Section Start<br/>(ModuleParams.AutoLoadStart)"]
        StaticBssStart["Static BSS Start<br/>(ModuleParams.StaticBssStart)"]
        StaticBssEnd["Static BSS End<br/>(ModuleParams.StaticBssEnd)"]
        
        RamAddr --> StaticStart
        StaticStart --> |"StaticData byte[]<br/>Size: AutoLoadStart - RamAddress"| AutoLoadStart
        
        AutoLoadStart --> |"AutoLoad Entry 0"| E0["Entry 0 Data<br/>(Size bytes)"]
        E0 --> |"Entry 0 BSS<br/>(BssSize bytes)"| E1Start["AutoLoad Entry 1"]
        E1Start --> |"Entry 1 Data"| E1["..."]
        E1 --> |"Entry N Data"| EN["Entry N"]
        
        EN -.-> StaticBssStart
        StaticBssStart -.-> |"Uninitialized<br/>BSS region"| StaticBssEnd
    end
```

**Sources**: [src/main/java/ntrghidra/ARM9.java:59-61](), [src/main/java/ntrghidra/CRT0.java:21-57]()

## Memory Access Methods

The `ARM9` class provides methods to read and write values at arbitrary RAM addresses, automatically routing to the correct memory region (static or AutoLoad).

### Read/Write Routing Logic

```mermaid
flowchart TD
    Start["ReadU32LE(Address) or<br/>WriteU32LE/WriteU16LE(Address, Value)"] --> CheckStatic{"Address >= RamAddress<br/>AND<br/>Address < AutoLoadStart?"}
    
    CheckStatic -->|Yes| AccessStatic["Access StaticData array<br/>at offset: Address - RamAddress"]
    CheckStatic -->|No| LoopEntries["For each AutoLoadEntry"]
    
    LoopEntries --> CheckEntry{"Address >= entry.Address<br/>AND<br/>Address < entry.Address + entry.Size?"}
    
    CheckEntry -->|No| NextEntry["Try next entry"]
    CheckEntry -->|Yes| AccessEntry["Access entry.Data array<br/>at offset: Address - entry.Address"]
    
    NextEntry --> MoreEntries{More<br/>entries?}
    MoreEntries -->|Yes| LoopEntries
    MoreEntries -->|No| NotFound["Return 0xFFFFFFFF (read)<br/>or false (write)"]
    
    AccessStatic --> Success["Return value (read)<br/>or true (write)"]
    AccessEntry --> Success
```

These methods are particularly useful during binary patching or analysis, as they abstract away the complexity of the memory layout and automatically find the correct buffer to access.

**Operations supported**:
- `ReadU32LE(int Address)`: Read a 32-bit little-endian integer
- `WriteU16LE(int Address, short Value)`: Write a 16-bit little-endian integer
- `WriteU32LE(int Address, int Value)`: Write a 32-bit little-endian integer

**Sources**: [src/main/java/ntrghidra/ARM9.java:90-140]()

## ARM9 Processing Pipeline

The complete ARM9 processing pipeline from raw binary to structured representation:

```mermaid
flowchart TD
    Input["Raw ARM9 Binary<br/>(byte[] Data, int RamAddress)"] --> FindMP["FindModuleParams(Data)<br/>Search for NitroCode signature"]
    
    FindMP --> CheckFooter{"Static footer present?<br/>(magic == 0xDEC00621)"}
    CheckFooter -->|Yes| ReadFooter["Read offset from footer<br/>Remove 12-byte footer"]
    CheckFooter -->|No| UseFound["Use found offset"]
    
    ReadFooter --> ParseMP1["Parse ModuleParams<br/>(may be compressed)"]
    UseFound --> ParseMP1
    
    ParseMP1 --> CheckComp{"CompressedStaticEnd != 0?"}
    CheckComp -->|Yes| Decompress["CRT0.MIi_UncompressBackward(Data)<br/>Clear compression flag<br/>Re-parse ModuleParams"]
    CheckComp -->|No| Direct["Use data as-is"]
    
    Decompress --> ExtractStatic["Extract StaticData:<br/>bytes 0 to (AutoLoadStart - RamAddress)"]
    Direct --> ExtractStatic
    
    ExtractStatic --> CountEntries["Count AutoLoad entries:<br/>(AutoLoadListEnd - AutoLoadListOffset) / 0xC"]
    CountEntries --> ParseEntries["Parse each AutoLoadEntry:<br/>Read Address, Size, BssSize<br/>Extract data segment"]
    
    ParseEntries --> BuildList["Build AutoLoadList<br/>with all entries"]
    BuildList --> Ready["ARM9 object ready<br/>for analysis"]
```

**Sources**: [src/main/java/ntrghidra/ARM9.java:28-81]()

## Integration with Loader

The `ARM9` class is instantiated by the `NTRGhidraLoader` during the ROM loading process. The loader:

1. Reads the ARM9 binary from the ROM at the offset specified in the ROM header
2. Creates an `ARM9` instance with the binary data and RAM address
3. Extracts the decompressed `StaticData` to create the main ARM9 memory block
4. Uses the `ModuleParams` to determine entry points and memory regions
5. Processes AutoLoad entries to create additional memory segments (if needed)

The processed ARM9 data then flows into Ghidra's program structure, where the static section becomes the `ARM9_Main_Memory` block and hardware-specific labels are applied.

**Sources**: [src/main/java/ntrghidra/ARM9.java:1-217]()

---

# Page: CRT0 and Decompression

# CRT0 and Decompression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/ARM9.java](src/main/java/ntrghidra/ARM9.java)
- [src/main/java/ntrghidra/CRT0.java](src/main/java/ntrghidra/CRT0.java)

</details>



## Purpose and Scope

This page documents the CRT0 initialization structures and decompression mechanisms used in Nintendo DS executables. CRT0 refers to the C runtime initialization code that executes before the main program entry point. NTRGhidra implements support for parsing CRT0 module metadata and decompressing binaries that use Nintendo's proprietary backward LZ compression format.

The primary components covered are:
- **ModuleParams**: A metadata structure embedded in ARM9 binaries containing memory layout information
- **AutoLoadEntry**: Dynamically loaded code/data segments referenced by ModuleParams
- **MIi_UncompressBackward**: The decompression algorithm for Nintendo SDK compressed binaries

For information about how these structures are discovered and used during ARM9 binary loading, see [ARM9 Processing](#3.3). For the overall ROM loading workflow, see [Loader System](#3.1).

## ModuleParams Structure

The `ModuleParams` structure is embedded in ARM9 executables at a fixed offset and contains critical memory layout information used by the Nintendo DS runtime. This structure is identified by a magic signature and provides addresses for various memory regions.

### Structure Layout

The `ModuleParams` class defined in [src/main/java/ntrghidra/CRT0.java:21-57]() represents this structure:

| Offset | Field Name | Type | Description |
|--------|------------|------|-------------|
| 0x00 | `AutoLoadListOffset` | uint32 | Address of AutoLoad entry list |
| 0x04 | `AutoLoadListEnd` | Address after last AutoLoad entry |
| 0x08 | `AutoLoadStart` | uint32 | Starting address of AutoLoad data region |
| 0x0C | `StaticBssStart` | uint32 | Starting address of static BSS (uninitialized data) |
| 0x10 | `StaticBssEnd` | uint32 | End address of static BSS |
| 0x14 | `CompressedStaticEnd` | uint32 | Compression flag (0 if uncompressed, non-zero if compressed) |
| 0x18 | `SDKVersion` | uint32 | Nintendo SDK version used to build the binary |
| 0x1C | `NitroCodeBE` | uint32 | Magic identifier (big-endian portion of signature) |
| 0x20 | `NitroCodeLE` | uint32 | Magic identifier (little-endian portion of signature) |

### Identification Signature

ModuleParams is located by searching for the byte pattern `21 06 C0 DE DE C0 06 21` (the combined `NitroCodeBE` and `NitroCodeLE` values at offsets 0x1C and 0x20). The actual structure begins 0x1C bytes before this signature. See [src/main/java/ntrghidra/ARM9.java:174-177]() for the search implementation.

### Memory Region Diagram

```mermaid
flowchart TB
    RamStart["RAM Start Address"]
    StaticCode["Static Code/Data<br/>(from ROM)"]
    AutoLoadData["AutoLoad Data Region<br/>AutoLoadStart"]
    StaticBSS["Static BSS Region<br/>StaticBssStart to StaticBssEnd"]
    ModParams["ModuleParams Structure<br/>(embedded in binary)"]
    AutoLoadList["AutoLoad Entry List<br/>AutoLoadListOffset to AutoLoadListEnd"]
    
    RamStart --> StaticCode
    StaticCode --> ModParams
    StaticCode --> AutoLoadData
    AutoLoadData --> StaticBSS
    
    ModParams -.references.-> AutoLoadList
    ModParams -.references.-> AutoLoadData
    ModParams -.references.-> StaticBSS
```

**Sources**: [src/main/java/ntrghidra/CRT0.java:21-57](), [src/main/java/ntrghidra/ARM9.java:48-81]()

## AutoLoadEntry Structure

AutoLoad entries represent dynamically loaded code or data segments that are loaded at runtime by the CRT0 initialization code. Each entry specifies a memory address, data size, and optional BSS (uninitialized data) size.

### Structure Definition

The `AutoLoadEntry` class defined in [src/main/java/ntrghidra/CRT0.java:59-80]() contains three fields:

| Offset | Field Name | Type | Description |
|--------|------------|------|-------------|
| 0x00 | `Address` | uint32 | Target RAM address where segment will be loaded |
| 0x04 | `Size` | uint32 | Size of initialized data in bytes |
| 0x08 | `BssSize` | uint32 | Size of uninitialized (BSS) data following the segment |

### AutoLoad List Processing

The number of AutoLoad entries is calculated as:
```
entry_count = (AutoLoadListEnd - AutoLoadListOffset) / 0xC
```

Each entry is 12 bytes (0xC), containing the three 32-bit fields shown above. The actual data for each entry follows sequentially in memory starting at `AutoLoadStart`. See [src/main/java/ntrghidra/ARM9.java:63-80]() for the parsing implementation.

### AutoLoad Data Layout

```mermaid
flowchart LR
    subgraph "AutoLoad Entry List (metadata)"
        Entry0["Entry 0<br/>Addr, Size, BssSize"]
        Entry1["Entry 1<br/>Addr, Size, BssSize"]
        EntryN["Entry N<br/>Addr, Size, BssSize"]
    end
    
    subgraph "AutoLoad Data Region"
        Data0["Entry 0 Data<br/>(Size bytes)"]
        Data1["Entry 1 Data<br/>(Size bytes)"]
        DataN["Entry N Data<br/>(Size bytes)"]
    end
    
    Entry0 -.describes.-> Data0
    Entry1 -.describes.-> Data1
    EntryN -.describes.-> DataN
```

**Sources**: [src/main/java/ntrghidra/CRT0.java:59-80](), [src/main/java/ntrghidra/ARM9.java:63-80]()

## MIi_UncompressBackward Decompression Algorithm

The `MIi_UncompressBackward` method implements Nintendo's proprietary backward LZ compression format used in NDS SDK binaries. This is a custom variant of LZ77 compression that processes data from the end of the buffer backwards.

### Compression Format Structure

The compressed data has two metadata fields at the end:

| Position | Field | Description |
|----------|-------|-------------|
| Last 4 bytes (offset -4) | `compressed_length` | Additional bytes needed for decompression |
| Last 8 bytes (offset -8) | `packed_info` | Compressed data offset and flags |

The decompressed size is:
```
decompressed_size = original_size + compressed_length
```

The compressed data starts at:
```
compressed_offset = original_size - (packed_info >> 24)
```

### Decompression Algorithm Flow

```mermaid
flowchart TD
    Start["Start: Read compression metadata"]
    AllocBuf["Allocate output buffer<br/>size = input_size + compressed_length"]
    CopyInput["Copy input data to output buffer"]
    InitPos["Initialize positions:<br/>src = compressed_offset<br/>dst = decompressed_size"]
    
    ReadHeader["Read control byte (header)"]
    LoopBits["Loop through 8 bits"]
    CheckBit{"Bit set?"}
    
    CopyLiteral["Copy literal byte:<br/>dst[--pos] = src[--pos]"]
    
    ReadMatch["Read 2-byte match:<br/>byte a, byte b"]
    CalcOffset["Calculate back-reference:<br/>offset = ((a & 0xF) << 8) | b + 2"]
    CalcLength["Calculate length:<br/>length = (a >> 4) + 2"]
    CopyLoop["Copy from dst[pos+offset]<br/>to dst[pos-1]<br/>length times"]
    
    CheckEnd{"Reached<br/>compressed<br/>start?"}
    NextBit["Next bit"]
    Return["Return decompressed buffer"]
    
    Start --> AllocBuf
    AllocBuf --> CopyInput
    CopyInput --> InitPos
    InitPos --> ReadHeader
    ReadHeader --> LoopBits
    LoopBits --> CheckBit
    
    CheckBit -->|0| CopyLiteral
    CheckBit -->|1| ReadMatch
    
    ReadMatch --> CalcOffset
    CalcOffset --> CalcLength
    CalcLength --> CopyLoop
    
    CopyLiteral --> CheckEnd
    CopyLoop --> CheckEnd
    
    CheckEnd -->|Yes| Return
    CheckEnd -->|No| NextBit
    NextBit --> LoopBits
```

### Implementation Details

The decompression implementation in [src/main/java/ntrghidra/CRT0.java:82-133]() processes data backwards:

1. **Read metadata** from the last 8 bytes of input [src/main/java/ntrghidra/CRT0.java:85-93]()
2. **Allocate output buffer** large enough for decompressed data [src/main/java/ntrghidra/CRT0.java:87]()
3. **Copy input data** to output buffer as initial state [src/main/java/ntrghidra/CRT0.java:90-91]()
4. **Process backwards** from the compressed data offset [src/main/java/ntrghidra/CRT0.java:96-132]()

For each 8-bit control header byte [src/main/java/ntrghidra/CRT0.java:99-131]():
- **Bit 0**: Copy literal byte from source to destination [src/main/java/ntrghidra/CRT0.java:102-105]()
- **Bit 1**: Copy match from earlier in buffer [src/main/java/ntrghidra/CRT0.java:106-125]()
  - Read 2-byte match descriptor [src/main/java/ntrghidra/CRT0.java:108-109]()
  - Extract offset (12 bits) and length (4 bits) [src/main/java/ntrghidra/CRT0.java:115-117]()
  - Copy `length` bytes from `current_position + offset` [src/main/java/ntrghidra/CRT0.java:118-124]()

### Java-Specific Considerations

The implementation handles Java's signed byte arithmetic carefully. Since Java performs sign-extension when casting bytes to integers, the code explicitly masks values with `0x000000FF` to zero-extend rather than sign-extend [src/main/java/ntrghidra/CRT0.java:111-117]().

**Sources**: [src/main/java/ntrghidra/CRT0.java:82-133]()

## Integration with ARM9 Processing

The CRT0 structures and decompression are primarily used during ARM9 binary processing. The `ARM9` class orchestrates the decompression workflow and ModuleParams parsing.

### Compression Detection and Decompression Workflow

```mermaid
flowchart TD
    LoadARM9["Load ARM9 Binary Data"]
    CheckFooter{"Footer has<br/>0xDEC00621<br/>signature?"}
    ExtractOffset["Extract ModuleParams offset<br/>from footer and remove footer"]
    FindParams["Search for ModuleParams<br/>signature in binary"]
    
    ParseParams["Parse ModuleParams structure"]
    CheckCompressed{"CompressedStaticEnd<br/>!= 0?"}
    
    Decompress["Call CRT0.MIi_UncompressBackward"]
    ReParseParams["Re-parse ModuleParams<br/>from decompressed data"]
    ClearFlag["Clear CompressedStaticEnd<br/>field to 0"]
    
    ExtractStatic["Extract static data region"]
    ParseAutoLoad["Parse AutoLoad entries"]
    Done["ARM9 ready for analysis"]
    
    LoadARM9 --> CheckFooter
    CheckFooter -->|Yes| ExtractOffset
    CheckFooter -->|No| FindParams
    ExtractOffset --> ParseParams
    FindParams --> ParseParams
    
    ParseParams --> CheckCompressed
    CheckCompressed -->|Yes| Decompress
    CheckCompressed -->|No| ExtractStatic
    
    Decompress --> ReParseParams
    ReParseParams --> ClearFlag
    ClearFlag --> ExtractStatic
    
    ExtractStatic --> ParseAutoLoad
    ParseAutoLoad --> Done
```

### Class Interaction

The relationship between `ARM9` and `CRT0` classes:

```mermaid
classDiagram
    class ARM9 {
        -int RamAddress
        -byte[] StaticData
        -int _start_ModuleParamsOffset
        -ModuleParams _start_ModuleParams
        -List~AutoLoadEntry~ AutoLoadList
        +ARM9(byte[] Data, int RamAddress)
        +Decompress(byte[] Data, int offset)$ static
        +DecompressOVT(byte[] Data)$ static
        -FindModuleParams(byte[] Data)$ static
    }
    
    class CRT0 {
        +MIi_UncompressBackward(byte[] Data)$ static
    }
    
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
    }
    
    class AutoLoadEntry {
        +int Address
        +int Size
        +int BssSize
        +byte[] Data
        +AutoLoadEntry(byte[] Data, int Offset)
        +AutoLoadEntry(int Address, byte[] Data)
    }
    
    ARM9 --> CRT0 : uses MIi_UncompressBackward
    ARM9 "1" *-- "1" ModuleParams : contains
    ARM9 "1" *-- "*" AutoLoadEntry : contains list
    CRT0 "1" *-- "1" ModuleParams : defines
    CRT0 "1" *-- "1" AutoLoadEntry : defines
```

### Key ARM9 Methods

**FindModuleParams**: Locates the ModuleParams structure by searching for the magic signature `21 06 C0 DE DE C0 06 21` and returns the offset 0x1C bytes before it [src/main/java/ntrghidra/ARM9.java:174-177]().

**Decompress (with offset)**: Checks if `CompressedStaticEnd` is non-zero, calls `CRT0.MIi_UncompressBackward` if compressed, and clears the compression flag in the result [src/main/java/ntrghidra/ARM9.java:163-172]().

**Decompress (without offset)**: Searches for ModuleParams first, then delegates to the offset-based version [src/main/java/ntrghidra/ARM9.java:148-161]().

**DecompressOVT**: Simple wrapper around `MIi_UncompressBackward` specifically for overlay table decompression [src/main/java/ntrghidra/ARM9.java:142-146]().

### Constructor Workflow

The `ARM9` constructor in [src/main/java/ntrghidra/ARM9.java:28-81]() implements the complete initialization sequence:

1. Check for optional static footer (signature `0xDEC00621`) and extract ModuleParams offset if present [src/main/java/ntrghidra/ARM9.java:36-45]()
2. Parse initial ModuleParams structure [src/main/java/ntrghidra/ARM9.java:50-51]()
3. Decompress data if `CompressedStaticEnd` is non-zero [src/main/java/ntrghidra/ARM9.java:53-57]()
4. Extract static data region up to `AutoLoadStart` [src/main/java/ntrghidra/ARM9.java:59-61]()
5. Parse and load all AutoLoad entries [src/main/java/ntrghidra/ARM9.java:63-80]()

**Sources**: [src/main/java/ntrghidra/ARM9.java:28-81](), [src/main/java/ntrghidra/ARM9.java:142-172](), [src/main/java/ntrghidra/CRT0.java:82-133]()

## Usage in Overlay Decompression

Beyond ARM9 main executable decompression, the same `MIi_UncompressBackward` algorithm is used for overlay decompression. The `DecompressOVT` static method [src/main/java/ntrghidra/ARM9.java:142-146]() provides a simplified interface for decompressing individual overlay files that use the same backward LZ format.

Overlays may be compressed individually in the ROM's File Allocation Table (FAT). During dynamic overlay loading (see [Dynamic Overlay Loading](#2.3)), the plugin checks each overlay and decompresses it if necessary before loading into Ghidra memory.

**Sources**: [src/main/java/ntrghidra/ARM9.java:142-146]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/NTRGhidraLoader.java](src/main/java/ntrghidra/NTRGhidraLoader.java)
- [src/main/java/ntrghidra/OverlaySelectionDialog.java](src/main/java/ntrghidra/OverlaySelectionDialog.java)
- [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java](src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java)
- [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java](src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java)
- [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java](src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java)

</details>



This document describes the NTRGhidra plugin architecture, which provides dynamic overlay management capabilities after a Nintendo DS ROM has been loaded into Ghidra. The plugin operates independently from the loader, allowing users to enable or disable overlays during analysis without reloading the entire program.

For information about the initial ROM loading process, see [Loader System](#3.1). For details on the NDS ROM format and overlay structures, see [NDS ROM Format](#3.2).

---

## Overview

The plugin system consists of four primary components that work together to provide runtime overlay management:

| Component | Class | Purpose |
|-----------|-------|---------|
| Plugin Core | `NTRGhidraPlugin` | Validates ROM files, detects program type, manages plugin lifecycle |
| UI Provider | `NTRGhidraComponentProvider` | Creates plugin window, orchestrates user interaction |
| Selection Dialog | `OverlaySelectionDialog` | Displays overlay list with checkboxes for selection |
| Background Command | `InitializeOverlayCmd` | Performs memory block initialization in background thread |

The plugin extends Ghidra's `ProgramPlugin` base class and integrates with the Ghidra platform's event system, background command framework, and transaction management.

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:1-270](), [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:1-228]()

---

## Component Architecture

The following diagram shows the relationships between plugin components and their dependencies on Ghidra platform classes:

```mermaid
graph TB
    subgraph "Ghidra Platform"
        ProgramPlugin["ProgramPlugin<br/>(Base Class)"]
        ComponentProviderAdapter["ComponentProviderAdapter<br/>(UI Base)"]
        DialogComponentProvider["DialogComponentProvider<br/>(Dialog Base)"]
        BackgroundCommand["BackgroundCommand&lt;Program&gt;<br/>(Async Execution)"]
        ProgramActivatedPluginEvent["ProgramActivatedPluginEvent<br/>(Event Type)"]
        UninitializedBlockCmd["UninitializedBlockCmd<br/>(Memory API)"]
    end
    
    subgraph "NTRGhidra Plugin System"
        NTRGhidraPlugin["NTRGhidraPlugin<br/>Main Plugin Class"]
        NTRGhidraComponentProvider["NTRGhidraComponentProvider<br/>Window Provider"]
        OverlaySelectionDialog["OverlaySelectionDialog<br/>Checkbox UI"]
        InitializeOverlayCmd["InitializeOverlayCmd<br/>Overlay Loader"]
    end
    
    subgraph "Data Structures"
        NDS["NDS<br/>ROM Parser"]
        RomOVT["RomOVT<br/>Overlay Table Entry"]
        Program["Program<br/>Ghidra Program"]
        MemoryBlock["MemoryBlock<br/>Memory Region"]
    end
    
    NTRGhidraPlugin -.extends.-> ProgramPlugin
    NTRGhidraComponentProvider -.extends.-> ComponentProviderAdapter
    OverlaySelectionDialog -.extends.-> DialogComponentProvider
    InitializeOverlayCmd -.extends.-> BackgroundCommand
    
    ProgramPlugin -.consumes.-> ProgramActivatedPluginEvent
    
    NTRGhidraPlugin --> NTRGhidraComponentProvider
    NTRGhidraPlugin --> NDS
    
    NTRGhidraComponentProvider --> OverlaySelectionDialog
    NTRGhidraComponentProvider --> InitializeOverlayCmd
    NTRGhidraComponentProvider --> UninitializedBlockCmd
    
    InitializeOverlayCmd --> NDS
    InitializeOverlayCmd --> RomOVT
    InitializeOverlayCmd --> MemoryBlock
    
    NTRGhidraComponentProvider --> Program
    NTRGhidraComponentProvider --> MemoryBlock
```

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:67-90](), [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:56-110](), [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:43-59]()

---

## Plugin Lifecycle

### Plugin Initialization

The `NTRGhidraPlugin` class is instantiated by Ghidra's plugin framework and declares its metadata through the `@PluginInfo` annotation:

[src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:57-66]()

The plugin consumes `ProgramActivatedPluginEvent` to detect when a program is opened in Ghidra.

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:57-90]()

### Program Activation Workflow

When a program is activated in Ghidra, the plugin executes the following validation and initialization sequence:

```mermaid
sequenceDiagram
    participant Ghidra as "Ghidra Framework"
    participant Plugin as "NTRGhidraPlugin"
    participant Validator as "Validation Logic"
    participant FileSystem as "File System"
    participant NDS as "NDS Parser"
    participant Provider as "NTRGhidraComponentProvider"
    
    Ghidra->>Plugin: programActivated(program)
    Plugin->>Plugin: Check executable format
    
    alt Not NTRGhidra format
        Plugin-->>Ghidra: Disable plugin
    end
    
    Plugin->>Plugin: Detect ARM7 vs ARM9
    
    alt Not ARM7 or ARM9
        Plugin-->>Ghidra: Disable plugin
    end
    
    Plugin->>FileSystem: Check ROM file exists
    
    alt File not found
        Plugin->>Ghidra: Show file chooser dialog
        Ghidra-->>Plugin: User selects substitute file
        Plugin->>Validator: Calculate MD5/SHA256
        Validator->>Validator: Compare with program hashes
        
        alt Checksums mismatch
            Plugin-->>Ghidra: Show error, disable
        end
    end
    
    Plugin->>FileSystem: Load ROM file via FSRL
    Plugin->>NDS: new NDS(byteProvider)
    NDS-->>Plugin: Parsed ROM structure
    
    Plugin->>Plugin: Migrate old overlay names
    
    Plugin->>Provider: Create component provider
    Provider-->>Plugin: UI initialized
```

The validation logic at [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:93-223]() performs several critical checks:

1. **Executable Format Validation** [lines 95-98](): Confirms program format is `"Nintendo DS (NTR) and DSi (TWL)"`
2. **Language ID Detection** [lines 102-107](): Determines ARM7 vs ARM9 from `program.getLanguageID()`
3. **ROM File Resolution** [lines 109-147](): Locates original ROM file or prompts for substitute
4. **Checksum Verification** [lines 149-167](): Validates MD5 and SHA256 match program metadata
5. **FSRL Construction** [lines 171-175](): Creates File System Resource Locator for ROM access
6. **Overlay Name Migration** [lines 189-219](): Updates old non-leftpadded overlay names to new format

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:93-223]()

---

## Component Provider

The `NTRGhidraComponentProvider` class creates the plugin's user interface window and manages the interaction lifecycle.

### UI Construction

The component provider builds a window with three main sections:

```mermaid
graph TB
    MainPanel["mainPanel<br/>(BorderLayout)"]
    
    subgraph "CENTER Region"
        OverlayDialog["OverlaySelectionDialog<br/>Checkbox List"]
        ScrollPane["JScrollPane<br/>Scrollable Area"]
    end
    
    subgraph "SOUTH Region"
        ButtonPanel["Button Panel<br/>(GridLayout)"]
        OKButton["OK Button"]
        CancelButton["Cancel Button"]
    end
    
    MainPanel --> OverlayDialog
    OverlayDialog --> ScrollPane
    MainPanel --> ButtonPanel
    ButtonPanel --> OKButton
    ButtonPanel --> CancelButton
```

The UI is constructed in [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:137-166]():

- **Main Panel**: Uses `BorderLayout` to organize content
- **Center Region**: Contains `OverlaySelectionDialog` showing overlay checkboxes
- **South Region**: Contains OK and Cancel buttons in a grid layout

### Overlay State Initialization

When the provider is created, it reads the current state of memory blocks to populate the checkbox selections:

[src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:146-155]()

For each overlay name, the provider:
1. Retrieves the `MemoryBlock` by name from the program
2. Checks `memoryBlock.isInitialized()` to determine if overlay is loaded
3. Sets the corresponding checkbox state

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:93-187]()

---

## Overlay Selection Dialog

The `OverlaySelectionDialog` class provides a checkbox-based interface for selecting which overlays to enable.

### Dialog Structure

```mermaid
graph TB
    DialogRoot["OverlaySelectionDialog<br/>(DialogComponentProvider)"]
    
    WorkPanel["Work Panel<br/>(BorderLayout)"]
    
    MessageLabel["Message Label<br/>Title Text"]
    
    ScrollPane["Scroll Pane<br/>Scrollable Container"]
    CheckboxPanel["Checkbox Panel<br/>(BoxLayout.Y_AXIS)"]
    
    Checkbox1["GCheckBox: overlay_000"]
    Checkbox2["GCheckBox: overlay_001"]
    CheckboxN["GCheckBox: overlay_NNN"]
    
    ButtonsPanel["Buttons Panel<br/>(BorderLayout)"]
    SelectAll["Select All Button"]
    SelectNone["Select None Button"]
    
    DialogRoot --> WorkPanel
    WorkPanel --> MessageLabel
    WorkPanel --> ScrollPane
    ScrollPane --> CheckboxPanel
    CheckboxPanel --> Checkbox1
    CheckboxPanel --> Checkbox2
    CheckboxPanel --> CheckboxN
    WorkPanel --> ButtonsPanel
    ButtonsPanel --> SelectAll
    ButtonsPanel --> SelectNone
```

### Checkbox Management

The dialog maintains a list of `GCheckBox` instances in [src/main/java/ntrghidra/OverlaySelectionDialog.java:52]():

```java
private final List<GCheckBox> checkBoxes = new ArrayList<>();
```

Checkbox creation occurs in [src/main/java/ntrghidra/OverlaySelectionDialog.java:91-105]():

- Each overlay name gets a dedicated `GCheckBox` component
- Checkboxes are added to a vertical `BoxLayout` panel
- Default selection state is controlled by caller via `setSelected()`

The "Select All" and "Select None" buttons at [src/main/java/ntrghidra/OverlaySelectionDialog.java:107-122]() iterate through the checkbox list to toggle all states simultaneously.

### State Retrieval

The `getSelected()` method at [src/main/java/ntrghidra/OverlaySelectionDialog.java:182-190]() returns a boolean array representing the selected state of each overlay. If the dialog was cancelled, all overlays default to enabled.

**Sources:** [src/main/java/ntrghidra/OverlaySelectionDialog.java:49-196]()

---

## Overlay Management Workflow

The complete workflow from user interaction to memory modification follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Provider as "NTRGhidraComponentProvider"
    participant Dialog as "OverlaySelectionDialog"
    participant Confirm as "Confirmation Dialog"
    participant FileLoader as "loadNDSFile()"
    participant Tool as "PluginTool"
    participant InitCmd as "InitializeOverlayCmd"
    participant UninitCmd as "UninitializedBlockCmd"
    participant Memory as "Program Memory"
    
    User->>Provider: Click OK button
    Provider->>Confirm: Show "Are you really sure?"
    User->>Confirm: Confirm YES
    
    Provider->>FileLoader: Load ROM via ByteProvider
    FileLoader-->>Provider: ByteProvider
    
    Provider->>Dialog: Get selected overlays
    Dialog-->>Provider: boolean[] selectedOverlay
    
    loop For each overlay
        Provider->>Memory: Get MemoryBlock by name
        
        alt Uninitialized AND selected
            Provider->>InitCmd: new InitializeOverlayCmd(...)
            Provider->>Tool: executeBackgroundCommand(InitCmd)
            Tool->>InitCmd: applyTo(program, monitor)
            InitCmd->>Memory: Read overlay from ROM
            InitCmd->>Memory: Decompress if needed
            InitCmd->>Memory: convertToInitialized()
            InitCmd->>Memory: setBytes()
        end
        
        alt Initialized AND not selected
            Provider->>UninitCmd: new UninitializedBlockCmd(...)
            Provider->>Tool: executeBackgroundCommand(UninitCmd)
            Tool->>UninitCmd: applyTo(program, monitor)
            UninitCmd->>Memory: Convert to uninitialized
        end
    end
    
    Provider->>Provider: closeComponent()
```

### Confirmation and Preparation

The OK button callback at [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:189-222]() begins by:

1. Showing confirmation dialog at [line 190]()
2. Loading NDS file via `NTRGhidraPlugin.loadNDSFile()` at [line 192]()
3. Retrieving selected overlay states from dialog at [line 197]()

### Command Execution

For each overlay, the provider determines the appropriate command:

[src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:198-215]()

| Current State | Selected | Action |
|---------------|----------|--------|
| Uninitialized | True | Execute `InitializeOverlayCmd` to load overlay data |
| Initialized | False | Execute `UninitializedBlockCmd` to unload overlay |
| Uninitialized | False | No action (already unloaded) |
| Initialized | True | No action (already loaded) |

Commands are executed using `tool.executeBackgroundCommand()` at [line 214](), which runs them on a background thread to prevent UI blocking.

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:189-222]()

---

## Background Command System

### InitializeOverlayCmd

The `InitializeOverlayCmd` class extends `BackgroundCommand<Program>` to perform overlay loading without blocking the UI thread.

#### Command Parameters

Constructor at [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:52-59]() accepts:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `program` | `Program` | Target Ghidra program |
| `memoryBlock` | `MemoryBlock` | Memory block to initialize |
| `nds` | `NDS` | ROM parser for overlay metadata |
| `overlay` | `RomOVT` | Overlay table entry with file ID and flags |
| `byteProvider` | `ByteProvider` | Access to ROM file data |

#### Execution Logic

The `applyTo()` method at [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:67-119]() implements the following algorithm:

```mermaid
flowchart TD
    Start["applyTo(program, monitor)"]
    CalcFAT["Calculate FAT address<br/>fatAddr = FatOffset + 8 * FileId"]
    CheckComp{"Overlay<br/>compressed?"}
    
    ReadCompStart["Read file start/end from FAT"]
    CalcSize["Calculate size = end - start"]
    ReadComp["Read compressed bytes"]
    Decompress["Decompress using<br/>nds.GetDecompressedOverlay()"]
    
    ReadUncomp["Read uncompressed bytes<br/>from FAT start address"]
    
    Transaction["Start program transaction"]
    Convert["Convert memory block<br/>to initialized"]
    WriteBytes["Write overlay bytes<br/>to memory block"]
    CommitTx["Commit transaction"]
    
    Error["Rollback transaction<br/>Return false"]
    Success["Return true"]
    
    Start --> CalcFAT
    CalcFAT --> CheckComp
    CheckComp -->|Yes| ReadCompStart
    ReadCompStart --> CalcSize
    CalcSize --> ReadComp
    ReadComp --> Decompress
    CheckComp -->|No| ReadUncomp
    
    Decompress --> Transaction
    ReadUncomp --> Transaction
    
    Transaction --> Convert
    Convert --> WriteBytes
    WriteBytes --> CommitTx
    CommitTx --> Success
    
    Transaction -.Error.-> Error
    Convert -.Error.-> Error
    WriteBytes -.Error.-> Error
```

**Key implementation details:**

1. **FAT Address Calculation** [line 69](): `fatAddr = nds.Header.FatOffset + (8 * overlay.FileId)` locates the File Allocation Table entry
2. **Compression Detection** [line 76](): `overlay.Flag.isCompressed()` determines if decompression is needed
3. **Decompression** [line 87](): Uses `nds.GetDecompressedOverlay()` which applies the CRT0 algorithm (see [CRT0 and Decompression](#3.4))
4. **Transaction Management** [lines 99-104](): Wraps memory operations in Ghidra transaction for atomicity
5. **Memory Conversion** [line 102](): `convertToInitialized()` changes block type from uninitialized to initialized
6. **Data Writing** [line 103](): `setBytes()` writes overlay bytes starting at block address

**Sources:** [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:43-121]()

---

## ROM Validation and Loading

### File Resolution

The plugin supports two scenarios for locating the ROM file:

```mermaid
flowchart TD
    ProgramPath["Get program.getExecutablePath()"]
    CheckExists{"File exists<br/>at path?"}
    
    PromptUser["Show GhidraFileChooser<br/>with .nds filter"]
    UserSelect{"User selects<br/>file?"}
    SetSubstitute["Set substitute file"]
    
    CheckSamePath{"Same path as<br/>original?"}
    
    CalcChecksums["Calculate MD5 and SHA256<br/>of substitute file"]
    ValidateChecksums{"Checksums<br/>match program?"}
    
    CreateFSRL["Create FSRL with MD5"]
    
    UseProgramFSRL["Use FSRL.fromProgram()"]
    
    Success["ROM file ready"]
    Fail["Disable plugin"]
    
    ProgramPath --> CheckExists
    CheckExists -->|No| PromptUser
    CheckExists -->|Yes| CheckSamePath
    
    PromptUser --> UserSelect
    UserSelect -->|Yes| SetSubstitute
    UserSelect -->|No| Fail
    
    SetSubstitute --> CheckSamePath
    
    CheckSamePath -->|No| CalcChecksums
    CheckSamePath -->|Yes| UseProgramFSRL
    
    CalcChecksums --> ValidateChecksums
    ValidateChecksums -->|Yes| CreateFSRL
    ValidateChecksums -->|No| Fail
    
    CreateFSRL --> Success
    UseProgramFSRL --> Success
```

Implementation at [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:109-175]():

1. **Initial Path Check** [lines 109-147](): Attempts to locate file at `program.getExecutablePath()`
2. **File Chooser Dialog** [lines 112-146](): If not found, shows `GhidraFileChooser` with `.nds` filter
3. **Checksum Validation** [lines 151-165](): For substitute files, calculates and compares MD5/SHA256 hashes
4. **FSRL Creation** [lines 166-175](): Constructs File System Resource Locator for file access

### Checksum Verification

The validation logic at [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:149-167]() prevents mismatched ROM files:

```java
String md5 = MD5Utilities.getMD5Hash(fileROM);
String sha256 = HashUtilities.getHash(HashUtilities.SHA256_ALGORITHM, fileROM);
if (!program.getExecutableMD5().equals(md5) || !program.getExecutableSHA256().equals(sha256)) {
    // Show error and disable
}
```

This ensures the ROM file used for overlay loading matches the original file used during import, preventing data corruption.

### ByteProvider Loading

The `loadNDSFile()` utility method at [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:234-256]() provides a secure way to access ROM data:

1. Opens `FileByteProvider` with read-only access
2. Reads entire file into memory as `ByteArrayProvider`
3. Optionally validates Nintendo logo CRC at offset `0x15C`
4. Returns `ByteArrayProvider` for multi-threaded access

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:109-256]()

---

## Overlay Name Migration

The plugin automatically migrates legacy overlay names to the new leftpadded format.

### Name Format Comparison

| Format | Example ARM9 | Example ARM7 | Pattern |
|--------|--------------|--------------|---------|
| Old (non-leftpadded) | `overlay_0` | `suboverlay_5_0` | No zero padding |
| New (leftpadded) | `overlay_000` | `suboverlay_005_0` | Zero-padded to match overlay count digits |

### Migration Logic

The migration process at [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:189-219]():

```mermaid
flowchart TD
    GenerateOld["Generate old non-leftpadded names<br/>generateOverlayNames(nds, isARM7, false)"]
    GenerateNew["Generate new leftpadded names<br/>generateOverlayNames(nds, isARM7, true)"]
    
    LoopStart{"For each<br/>overlay"}
    
    FindOld["Look for memory block<br/>with old name"]
    CheckExists{"Old block<br/>exists?"}
    
    CheckNew{"New block<br/>exists?"}
    
    StartTx["Start transaction"]
    Rename["memoryBlock.setName(newName)"]
    CommitTx["Commit transaction"]
    
    Skip["Skip (exists in both)"]
    Next["Next overlay"]
    Done["Migration complete"]
    
    GenerateOld --> GenerateNew
    GenerateNew --> LoopStart
    LoopStart -->|Yes| FindOld
    LoopStart -->|No| Done
    
    FindOld --> CheckExists
    CheckExists -->|No| Next
    CheckExists -->|Yes| CheckNew
    
    CheckNew -->|Yes| Skip
    CheckNew -->|No| StartTx
    
    Skip --> Next
    StartTx --> Rename
    Rename --> CommitTx
    CommitTx --> Next
    Next --> LoopStart
```

This migration runs automatically when the plugin activates, ensuring compatibility with programs created by older versions of NTRGhidra.

**Sources:** [src/main/java/ntrghidra/plugin/NTRGhidraPlugin.java:189-219](), [src/main/java/ntrghidra/NTRGhidraLoader.java:415-450]()

---

## Memory Block Operations

### Initialization Process

Converting an uninitialized memory block to initialized involves three steps:

```mermaid
graph LR
    Uninitialized["Uninitialized Block<br/>Name: overlay_000<br/>Size: 0x1000<br/>Data: None"]
    
    Converted["Initialized Block<br/>Name: overlay_000<br/>Size: 0x1000<br/>Data: Zeros"]
    
    Populated["Initialized Block<br/>Name: overlay_000<br/>Size: 0x1000<br/>Data: Overlay bytes"]
    
    Uninitialized -->|"convertToInitialized(0x00)"| Converted
    Converted -->|"setBytes(start, data)"| Populated
```

Implementation in [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:99-104]():

1. **Start Transaction**: Begin atomic operation on program
2. **Convert Block**: `program.getMemory().convertToInitialized(memoryBlock, (byte)0x00)` allocates storage
3. **Write Data**: `program.getMemory().setBytes(memoryBlock.getStart(), memBlockData)` fills block with overlay bytes
4. **Commit Transaction**: Make changes permanent

### Uninitialization Process

The reverse operation uses Ghidra's built-in `UninitializedBlockCmd`:

[src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:211-212]()

This command converts an initialized block back to uninitialized state, freeing the allocated storage while preserving the memory block structure.

### Transaction Safety

All memory operations are wrapped in Ghidra transactions to ensure atomicity:

- **Success Path**: Transaction commits with `program.endTransaction(transactionID, true)`
- **Failure Path**: Transaction rolls back with `program.endTransaction(transactionID, false)`
- **Exception Handling**: `RollbackException` thrown if operation is cancelled

This prevents partial modifications that could corrupt program state.

**Sources:** [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:99-119](), [src/main/java/ntrghidra/plugin/NTRGhidraComponentProvider.java:206-215]()

---

## Integration with Loader System

While the plugin system operates independently, it shares common infrastructure with the loader:

### Shared Utilities

| Utility | Location | Used By |
|---------|----------|---------|
| `NDS` class | ROM parser | Both loader and plugin |
| `RomOVT` structure | Overlay metadata | Both loader and plugin |
| `generateOverlayNames()` | Name generation | Both loader and plugin |
| `GetDecompressedOverlay()` | Decompression | Both loader and plugin |

### Overlay Creation Differences

The loader creates overlay memory blocks during initial program load at [src/main/java/ntrghidra/NTRGhidraLoader.java:152-216](), while the plugin modifies existing blocks created by the loader.

**Loader creates blocks:**
```java
MemoryBlockUtils.createInitializedBlock(program, true, overlayName, address, stream, size, ...);
// OR
MemoryBlockUtils.createUninitializedBlock(program, true, overlayName, address, size, ...);
```

**Plugin modifies blocks:**
```java
program.getMemory().convertToInitialized(memoryBlock, (byte)0x00);
program.getMemory().setBytes(memoryBlock.getStart(), memBlockData);
```

This separation allows users to change overlay selection without reimporting the ROM.

**Sources:** [src/main/java/ntrghidra/NTRGhidraLoader.java:152-268](), [src/main/java/ntrghidra/plugin/InitializeOverlayCmd.java:67-119]()

---

# Page: Hardware Reference

# Hardware Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/NDSLabelList.java](src/main/java/ntrghidra/NDSLabelList.java)
- [src/main/java/ntrghidra/NDSMemRegionList.java](src/main/java/ntrghidra/NDSMemRegionList.java)

</details>



This section provides comprehensive reference documentation for Nintendo DS hardware architecture, including memory maps, I/O registers, and processor-specific peripheral definitions. The hardware reference information is used by NTRGhidra to create accurate memory layouts and apply meaningful labels during ROM analysis.

For information about how these definitions are applied during ROM loading, see [Loader System](#3.1). For DSi-specific hardware extensions, see [DSi Enhancements](#4.3).

## Purpose and Scope

The Nintendo DS hardware reference defines the physical address space, memory-mapped I/O registers, and peripheral configurations for both ARM9 and ARM7 processors. This information is critical for reverse engineering NDS ROMs because:

- **Memory regions** define the layout, size, and access permissions of different address ranges
- **Hardware labels** identify specific I/O registers and their functions
- **Processor-specific mappings** account for the dual-processor architecture where each CPU has different memory visibility

NTRGhidra encodes this hardware knowledge in dedicated classes that provide singleton instances of label and memory region lists. These definitions are based on the authoritative GBATEK documentation (https://problemkaputt.de/gbatek.htm).

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:1-11](), [src/main/java/ntrghidra/NDSMemRegionList.java:1-10]()

## Dual-Processor Architecture

The Nintendo DS employs a heterogeneous dual-processor architecture with distinct responsibilities:

| Processor | Primary Role | Memory Access | Clock Speed |
|-----------|-------------|---------------|-------------|
| **ARM9** | Game logic, 3D graphics, display engines | Main memory, VRAM, shared WRAM | 66.67 MHz |
| **ARM7** | Audio, touchscreen, wireless, peripherals | ARM7 WRAM, shared WRAM, wireless regions | 33.51 MHz |

Each processor has its own memory map, I/O register space, and peripheral access. The loader must know which processor is being analyzed to apply the correct hardware definitions.

```mermaid
graph TB
    subgraph "ARM9 Processor"
        ARM9CPU["ARM9 CPU<br/>66.67 MHz"]
        ARM9Mem["Main Memory<br/>4MB"]
        ARM9IO["I/O Ports<br/>0x04000000"]
        ARM9VRAM["VRAM<br/>656KB"]
        ARM9Display["Display Engines A/B<br/>3D Engine"]
    end
    
    subgraph "ARM7 Processor"
        ARM7CPU["ARM7 CPU<br/>33.51 MHz"]
        ARM7WRAM["ARM7 WRAM<br/>64KB"]
        ARM7IO["I/O Ports<br/>0x04000000"]
        ARM7Sound["Sound System<br/>16 Channels"]
        ARM7Wireless["Wireless<br/>802.11b"]
        ARM7Touch["Touchscreen/RTC"]
    end
    
    subgraph "Shared Resources"
        SharedWRAM["Shared WRAM<br/>32KB"]
        IPCFifo["IPC FIFO"]
        Gamecard["Gamecard Bus"]
    end
    
    ARM9CPU --> ARM9Mem
    ARM9CPU --> ARM9IO
    ARM9CPU --> ARM9VRAM
    ARM9CPU --> ARM9Display
    ARM9CPU --> SharedWRAM
    ARM9CPU --> IPCFifo
    
    ARM7CPU --> ARM7WRAM
    ARM7CPU --> ARM7IO
    ARM7CPU --> ARM7Sound
    ARM7CPU --> ARM7Wireless
    ARM7CPU --> ARM7Touch
    ARM7CPU --> SharedWRAM
    ARM7CPU --> IPCFifo
    
    ARM9CPU --> Gamecard
    ARM7CPU --> Gamecard
```

**Sources**: [src/main/java/ntrghidra/NDSMemRegionList.java:51-70]()

## Hardware Definition System

NTRGhidra organizes hardware definitions into four singleton classes that provide label and region lists for NDS and DSi platforms:

```mermaid
classDiagram
    class NDSLabelList {
        -List~NDSLabel~ _ARM9labels
        -List~NDSLabel~ _ARM7labels
        +getInstance() NDSLabelList
        +getARM9Labels() List~NDSLabel~
        +getARM7Labels() List~NDSLabel~
    }
    
    class NDSLabel {
        -String name
        -int addr
        +name() String
        +addr() int
    }
    
    class NDSMemRegionList {
        -List~NDSMemRegion~ _ARM9regions
        -List~NDSMemRegion~ _ARM7regions
        +getInstance() NDSMemRegionList
        +getARM9Regions() List~NDSMemRegion~
        +getARM7Regions() List~NDSMemRegion~
    }
    
    class NDSMemRegion {
        -String name
        -int addr
        -long size
        -boolean read
        -boolean write
        -boolean execute
        +name() String
        +addr() int
        +size() long
        +read() boolean
        +write() boolean
        +execute() boolean
    }
    
    class DSILabelList {
        +getInstance() DSILabelList
        +getARM9Labels() List~NDSLabel~
        +getARM7Labels() List~NDSLabel~
    }
    
    class DSIMemRegionList {
        +getInstance() DSIMemRegionList
        +getARM9Regions() List~NDSMemRegion~
        +getARM7Regions() List~NDSMemRegion~
    }
    
    NDSLabelList "1" *-- "many" NDSLabel
    NDSMemRegionList "1" *-- "many" NDSMemRegion
    DSILabelList --|> NDSLabelList : extends
    DSIMemRegionList --|> NDSMemRegionList : extends
```

Each class implements the singleton pattern to ensure only one instance exists and uses separate lists for ARM9 and ARM7 definitions. The `NDSLabel` and `NDSMemRegion` inner classes represent individual hardware elements.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:18-32](), [src/main/java/ntrghidra/NDSMemRegionList.java:17-41](), [src/main/java/ntrghidra/NDSLabelList.java:213-229](), [src/main/java/ntrghidra/NDSMemRegionList.java:73-89]()

## Memory Map Overview

The Nintendo DS memory space is organized into distinct regions with different purposes and access characteristics. This high-level view shows the major memory areas for each processor:

### ARM9 Memory Map

```mermaid
graph TD
    subgraph "ARM9 Address Space"
        MainMem["0x02000000-0x023FFFFF<br/>Main Memory (4MB)<br/>RWX"]
        SharedWRAM["0x03000000-0x03007FFF<br/>Shared WRAM (32KB)<br/>RW-"]
        IO["0x04000000-0x04FFFFFF<br/>I/O Ports (16MB)<br/>RW-"]
        Pal["0x05000000-0x05FFFFFF<br/>Palettes (16MB)<br/>RW-"]
        VRAM_BG_A["0x06000000-0x061FFFFF<br/>VRAM Engine A BG (2MB)<br/>RW-"]
        VRAM_BG_B["0x06200000-0x063FFFFF<br/>VRAM Engine B BG (2MB)<br/>RW-"]
        VRAM_OBJ_A["0x06400000-0x065FFFFF<br/>VRAM Engine A OBJ (2MB)<br/>RW-"]
        VRAM_OBJ_B["0x06600000-0x067FFFFF<br/>VRAM Engine B OBJ (2MB)<br/>RW-"]
        VRAM_LCDC["0x06800000-0x069FFFFF<br/>VRAM LCDC (2MB)<br/>RW-"]
    end
```

### ARM7 Memory Map

```mermaid
graph TD
    subgraph "ARM7 Address Space"
        SharedWRAM7["0x03000000-0x03007FFF<br/>Shared WRAM (32KB)<br/>RW-"]
        ARM7WRAM["0x03800000-0x0380FFFF<br/>ARM7 WRAM (64KB)<br/>RW-"]
        IO7["0x04000000-0x047FFFFF<br/>I/O Ports (8MB)<br/>RW-"]
        WiFi0["0x04800000-0x04807FFF<br/>Wireless WS0 (8KB RAM)<br/>RW-"]
        WiFi1["0x04808000-0x04A07FFF<br/>Wireless WS1 (I/O)<br/>RW-"]
        VRAM7["0x06000000-0x0603FFFF<br/>VRAM as ARM7 RAM (256KB)<br/>RW-"]
        GBA_ROM["0x08000000-0x09FFFFFF<br/>GBA Slot ROM (32MB)<br/>RW-"]
        GBA_RAM["0x0A000000-0x0A00FFFF<br/>GBA Slot RAM (64KB)<br/>RW-"]
    end
```

Note that both processors share the same address for Shared WRAM (0x03000000) but have completely different mappings for other regions. The I/O port space at 0x04000000 exists on both processors but contains different registers.

**Sources**: [src/main/java/ntrghidra/NDSMemRegionList.java:51-70]()

## I/O Register Categories

Hardware labels are organized by functional area. Both ARM9 and ARM7 have distinct register sets for their respective peripherals:

### ARM9 Register Groups

| Category | Address Range | Examples |
|----------|---------------|----------|
| **Display Engine A** | 0x04000000-0x0400006F | `REG_A_DISPCNT`, `REG_VCOUNT`, `REG_DISP3DCNT` |
| **DMA/Timers/Keypad** | 0x040000B0-0x04000132 | `DMA_CHANNEL_0_to_3`, `TIMERS`, `REG_KEYINPUT` |
| **IPC/ROM** | 0x04000180-0x040001BA | `REG_IPCSYNC`, `REG_IPCFIFOCNT`, Gamecard encryption |
| **Memory/IRQ Control** | 0x04000204-0x04000249 | `REG_EXMEMCNT`, `REG_IME`, `VRAMCNT_A-I`, `WRAMCNT` |
| **Math Coprocessor** | 0x04000280-0x040002B8 | `REG_DIVCNT`, `REG_DIV_NUMER`, `REG_SQRTCNT` |
| **3D Engine** | 0x04000320-... | `3d_Engine` |
| **Display Engine B** | 0x04001000-0x04001006 | `REG_B_DISPCNT`, `REG_B_MASTER_BRIGHT` |
| **Debug Registers** | 0x04FFF000, 0x04FFFA00 | Ensata/NoSgba emulator registers |

### ARM7 Register Groups

| Category | Address Range | Examples |
|----------|---------------|----------|
| **DMA/Timers** | 0x040000B0-0x04000132 | `DMA_Channels_0_to_3`, `Timers_0_to_3` |
| **Debug/Input** | 0x04000120-0x04000138 | `Debug_SIODATA32`, `REG_keyinput`, `RTC_Realtime_Clock_Bus` |
| **IPC/ROM** | 0x04000180-0x040001C2 | `REG_IPCSYNC`, `IPCFIFOSEND`, `SPI_bus_Control` |
| **Memory/IRQ Control** | 0x04000204-0x04000308 | `REG_EXMEMSTAT`, `REG_IME`, `REG_BIOSPROT` |
| **Sound System** | 0x04000400-0x0400051C | `Sound_Channels_0_to_15`, `REG_SOUNDCNT` |
| **Wireless** | 0x04800000-0x04808000 | `Wifi_WS0_Region`, `Wifi_WS1_Region` |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:43-128](), [src/main/java/ntrghidra/NDSLabelList.java:135-209]()

## Integration with Loader

The loader applies hardware definitions during program creation:

```mermaid
sequenceDiagram
    participant Loader as NTRGhidraLoader
    participant MemAPI as Ghidra Memory API
    participant LabelAPI as Ghidra Symbol API
    participant Labels as NDSLabelList
    participant Regions as NDSMemRegionList
    
    Loader->>Regions: getInstance()
    Regions-->>Loader: NDSMemRegionList instance
    
    alt Loading ARM9
        Loader->>Regions: getARM9Regions()
        Regions-->>Loader: List of ARM9 memory regions
    else Loading ARM7
        Loader->>Regions: getARM7Regions()
        Regions-->>Loader: List of ARM7 memory regions
    end
    
    loop For each memory region
        Loader->>MemAPI: createUninitializedBlock(name, addr, size, permissions)
        MemAPI-->>Loader: Memory block created
    end
    
    Loader->>Labels: getInstance()
    Labels-->>Loader: NDSLabelList instance
    
    alt Loading ARM9
        Loader->>Labels: getARM9Labels()
        Labels-->>Loader: List of ARM9 labels
    else Loading ARM7
        Loader->>Labels: getARM7Labels()
        Labels-->>Loader: List of ARM7 labels
    end
    
    loop For each label
        Loader->>LabelAPI: createLabel(addr, name, namespace)
        LabelAPI-->>Loader: Symbol created
    end
```

This process creates a Ghidra program with accurate memory blocks representing hardware regions and meaningful labels at I/O register addresses, enabling effective reverse engineering.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:213-229](), [src/main/java/ntrghidra/NDSMemRegionList.java:73-89]()

## Hardcoded Exception Vectors

Both processors use hardcoded RAM addresses for interrupt handling and debugging:

### ARM9 Exception Addresses

| Address | Purpose |
|---------|---------|
| 0x027FFD9C | Debug stacktop and debug vector |
| 0x027FFFFE | Main memory control register |

### ARM7 Exception Addresses

| Address | Purpose |
|---------|---------|
| 0x0380FFC0 | DSi7 IRQ IF2 check bits (DSi only) |
| 0x0380FFDC | Debug stacktop and debug vector |
| 0x0380FFF8 | IRQ IF check bits |
| 0x0380FFFC | IRQ handler address |

These addresses are critical for understanding interrupt handling and are automatically labeled by the loader.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:120-127](), [src/main/java/ntrghidra/NDSLabelList.java:205-209]()

## Reference Organization

The hardware reference is divided into the following sub-sections:

- **[Memory Regions](#4.1)** - Detailed documentation of all memory regions for ARM9 and ARM7, including addresses, sizes, and access permissions
- **[Hardware Registers and Labels](#4.2)** - Complete listing of I/O register addresses organized by functional area
- **[DSi Enhancements](#4.3)** - DSi-specific extensions to the base NDS hardware (currently documented in code but planned for future implementation)

Each sub-section provides tables and detailed descriptions of individual hardware elements based on the GBATEK specification.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:40](), [src/main/java/ntrghidra/NDSLabelList.java:110](), [src/main/java/ntrghidra/NDSLabelList.java:190]()

---

# Page: Memory Regions

# Memory Regions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/DSILabelList.java](src/main/java/ntrghidra/DSILabelList.java)
- [src/main/java/ntrghidra/DSIMemRegionList.java](src/main/java/ntrghidra/DSIMemRegionList.java)
- [src/main/java/ntrghidra/NDSMemRegionList.java](src/main/java/ntrghidra/NDSMemRegionList.java)

</details>



This document describes the memory region definitions used by NTRGhidra to establish the Nintendo DS hardware memory map in Ghidra. Memory regions define contiguous areas of the address space with specific attributes (size, access permissions) that correspond to physical hardware components like VRAM, I/O ports, and work RAM.

For information about hardware registers and labels at specific addresses within these regions, see [Hardware Registers and Labels](#4.2). For DSi-specific enhancements and extensions, see [DSi Enhancements](#4.3).

## Overview

NTRGhidra defines memory regions through two singleton classes:
- `NDSMemRegionList` - Base Nintendo DS memory regions
- `DSIMemRegionList` - DSi-specific extended memory regions

Each class maintains separate region lists for ARM9 and ARM7 processors, reflecting the dual-processor architecture of the Nintendo DS hardware.

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:1-91](), [src/main/java/ntrghidra/DSIMemRegionList.java:1-96]()

## Memory Region Class Structure

```mermaid
classDiagram
    class NDSMemRegionList {
        -NDSMemRegionList _instance
        -List~NDSMemRegion~ _ARM9regions
        -List~NDSMemRegion~ _ARM7regions
        +getInstance() NDSMemRegionList
        +getARM9Regions() List~NDSMemRegion~
        +getARM7Regions() List~NDSMemRegion~
    }
    
    class NDSMemRegion {
        -String name
        -int addr
        -long size
        -boolean read
        -boolean write
        -boolean execute
        +name() String
        +addr() int
        +size() long
        +read() boolean
        +write() boolean
        +execute() boolean
    }
    
    class DSIMemRegionList {
        -DSIMemRegionList _instance
        -List~DSIMemRegion~ _ARM9iregions
        -List~DSIMemRegion~ _ARM7iregions
        +getInstance() DSIMemRegionList
        +getARM9iRegions() List~DSIMemRegion~
        +getARM7iRegions() List~DSIMemRegion~
    }
    
    class DSIMemRegion {
        -String name
        -int addr
        -long size
        -boolean read
        -boolean write
        -boolean execute
        +name() String
        +addr() int
        +size() long
        +read() boolean
        +write() boolean
        +execute() boolean
    }
    
    NDSMemRegionList "1" *-- "many" NDSMemRegion
    DSIMemRegionList "1" *-- "many" DSIMemRegion
```

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:19-41](), [src/main/java/ntrghidra/DSIMemRegionList.java:20-42]()

### Memory Region Attributes

Each memory region is defined by six attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `name` | `String` | Human-readable region identifier |
| `addr` | `int` | Starting address in 32-bit address space |
| `size` | `long` | Size in bytes |
| `read` | `boolean` | Read permission flag |
| `write` | `boolean` | Write permission flag |
| `execute` | `boolean` | Execute permission flag |

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:27-34](), [src/main/java/ntrghidra/DSIMemRegionList.java:28-35]()

## NDS Memory Regions

### ARM9 Memory Map

The ARM9 processor (main CPU) has access to the following memory regions:

| Region Name | Address | Size | Permissions |
|-------------|---------|------|-------------|
| Shared_WRAM | `0x03000000` | 32 KB (0x8000) | Read-only |
| ARM9_IO_Ports | `0x04000000` | 16 MB (0x1000000) | Read-only |
| Standard_Palettes | `0x05000000` | 16 MB (0x1000000) | Read-only |
| VRAM_Engine_A_BG_VRAM | `0x06000000` | 2 MB (0x200000) | Read-only |
| VRAM_Engine_B_BG_VRAM | `0x06200000` | 2 MB (0x200000) | Read-only |
| VRAM_Engine_A_OBJ_VRAM | `0x06400000` | 2 MB (0x200000) | Read-only |
| VRAM_Engine_B_OBJ_VRAM | `0x06600000` | 2 MB (0x200000) | Read-only |
| VRAM_LCDC | `0x06800000` | 2 MB (0x200000) | Read-only |

**Note:** Main Memory for ARM9 is created separately in the loader and is not included in this static list (see comment at [src/main/java/ntrghidra/NDSMemRegionList.java:52]()).

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:51-60]()

```mermaid
graph TB
    subgraph ARM9["ARM9 Address Space"]
        direction TB
        A9_03["0x03000000<br/>Shared_WRAM<br/>32 KB"]
        A9_04["0x04000000<br/>ARM9_IO_Ports<br/>16 MB"]
        A9_05["0x05000000<br/>Standard_Palettes<br/>16 MB"]
        A9_06_0["0x06000000<br/>VRAM_Engine_A_BG<br/>2 MB"]
        A9_06_2["0x06200000<br/>VRAM_Engine_B_BG<br/>2 MB"]
        A9_06_4["0x06400000<br/>VRAM_Engine_A_OBJ<br/>2 MB"]
        A9_06_6["0x06600000<br/>VRAM_Engine_B_OBJ<br/>2 MB"]
        A9_06_8["0x06800000<br/>VRAM_LCDC<br/>2 MB"]
    end
    
    A9_03 --> A9_04
    A9_04 --> A9_05
    A9_05 --> A9_06_0
    A9_06_0 --> A9_06_2
    A9_06_2 --> A9_06_4
    A9_06_4 --> A9_06_6
    A9_06_6 --> A9_06_8
```

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:51-60]()

### ARM7 Memory Map

The ARM7 processor (I/O and sound CPU) has access to different memory regions:

| Region Name | Address | Size | Permissions |
|-------------|---------|------|-------------|
| Shared_WRAM | `0x03000000` | 32 KB (0x8000) | Read-only |
| ARM7_WRAM_ | `0x03800000` | 64 KB (0x10000) | Read-only |
| ARM7_IO_Ports | `0x04000000` | 8 MB (0x800000) | Read-only |
| Wireless_Communications_Wait_State_0 | `0x04800000` | 32 KB (0x8000) | Read-only |
| Wireless_Communications_Wait_State_1 | `0x04808000` | 2 MB (0x200000) | Read-only |
| VRAM_allocated_as_Work_RAM_to_ARM7 | `0x06000000` | 256 KB (0x40000) | Read-only |
| GBA_Slot_ROM | `0x06600000` | 32 MB (0x2000000) | Read-only |
| GBA_Slot_RAM | `0x0A000000` | 64 KB (0x10000) | Read-only |

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:62-70]()

```mermaid
graph TB
    subgraph ARM7["ARM7 Address Space"]
        direction TB
        A7_03["0x03000000<br/>Shared_WRAM<br/>32 KB"]
        A7_038["0x03800000<br/>ARM7_WRAM<br/>64 KB"]
        A7_04["0x04000000<br/>ARM7_IO_Ports<br/>8 MB"]
        A7_048["0x04800000<br/>Wireless_WS0<br/>32 KB"]
        A7_0488["0x04808000<br/>Wireless_WS1<br/>2 MB"]
        A7_06["0x06000000<br/>VRAM_as_Work_RAM<br/>256 KB"]
        A7_066["0x06600000<br/>GBA_Slot_ROM<br/>32 MB"]
        A7_0A["0x0A000000<br/>GBA_Slot_RAM<br/>64 KB"]
    end
    
    A7_03 --> A7_038
    A7_038 --> A7_04
    A7_04 --> A7_048
    A7_048 --> A7_0488
    A7_0488 --> A7_06
    A7_06 --> A7_066
    A7_066 --> A7_0A
```

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:62-70]()

## DSi Memory Regions

DSi consoles extend the base NDS memory map with additional regions. These are defined separately in `DSIMemRegionList`.

### ARM9i Extended Memory Map

DSi adds the following regions for ARM9:

| Region Name | Address | Size | Permissions |
|-------------|---------|------|-------------|
| Shared WRAM | `0x03000000` | 800 KB (0xC8000) | Read-only |
| ARM9 I/O Ports | `0x04000000` | 16 MB (0x1000000) | Read-only |
| Standard Palettes | `0x05000000` | 16 MB (0x1000000) | Read-only |
| VRAM - Engine A BG VRAM | `0x06000000` | 2 MB (0x200000) | Read-only |
| VRAM - Engine B BG VRAM | `0x06200000` | 2 MB (0x200000) | Read-only |
| VRAM - Engine A OBJ VRAM | `0x06400000` | 2 MB (0x200000) | Read-only |
| VRAM - Engine B OBJ VRAM | `0x06600000` | 2 MB (0x200000) | Read-only |
| VRAM - LCDC | `0x06800000` | 2 MB (0x200000) | Read-only |
| New DSi I/O Ports | `0x04004000` | 2 MB (0x200000) | Read-only |
| Fake GBA Slot | `0x08000000` | 2 MB (0x200000) | Read-only |

**Note:** Shared WRAM size increased from 32 KB to 800 KB on DSi.

**Sources:** [src/main/java/ntrghidra/DSIMemRegionList.java:51-61]()

### ARM7i Extended Memory Map

DSi adds the following regions for ARM7:

| Region Name | Address | Size | Permissions |
|-------------|---------|------|-------------|
| ARM7 BIOS | `0x00000000` | 64 KB (0x10000) | Read-only |
| Shared WRAM | `0x03000000` | 800 KB (0xC8000) | Read-only |
| ARM7 WRAM (Private memory?) | `0x03800000` | 2 MB (0x200000) | Read-only |
| ARM7 I/O Ports | `0x04000000` | 8 MB (0x800000) | Read-only |
| Wireless Communications Wait State 0 | `0x04800000` | 32 KB (0x8000) | Read-only |
| Wireless Communications Wait State 1 | `0x04808000` | 2 MB (0x200000) | Read-only |
| VRAM allocated as Work RAM to ARM7 | `0x06000000` | 256 KB (0x40000) | Read-only |
| GBA Slot ROM | `0x06600000` | 32 MB (0x2000000) | Read-only |
| GBA Slot RAM | `0x0A000000` | 64 KB (0x10000) | Read-only |
| New DSi I/O Ports | `0x04004000` | 2 MB (0x200000) | Read-only |
| Fake GBA Slot | `0x08000000` | 2 MB (0x200000) | Read-only |

**Sources:** [src/main/java/ntrghidra/DSIMemRegionList.java:63-74]()

## Implementation Details

### Singleton Pattern

Both `NDSMemRegionList` and `DSIMemRegionList` implement the singleton pattern to ensure only one instance exists during runtime.

```mermaid
sequenceDiagram
    participant Client
    participant NDSMemRegionList
    participant DSIMemRegionList
    
    Client->>NDSMemRegionList: getInstance()
    alt _instance == null
        NDSMemRegionList->>NDSMemRegionList: new NDSMemRegionList()
        NDSMemRegionList->>NDSMemRegionList: Initialize _ARM9regions
        NDSMemRegionList->>NDSMemRegionList: Initialize _ARM7regions
    end
    NDSMemRegionList-->>Client: return _instance
    
    Client->>DSIMemRegionList: getInstance()
    alt _instance == null
        DSIMemRegionList->>DSIMemRegionList: new DSIMemRegionList()
        DSIMemRegionList->>DSIMemRegionList: Initialize _ARM9iregions
        DSIMemRegionList->>DSIMemRegionList: Initialize _ARM7iregions
    end
    DSIMemRegionList-->>Client: return _instance
```

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:44-78](), [src/main/java/ntrghidra/DSIMemRegionList.java:44-83]()

### Static Initialization

Region lists are populated in the private constructor, which is called only once when `getInstance()` is first invoked:

- `NDSMemRegionList` constructor: [src/main/java/ntrghidra/NDSMemRegionList.java:49-71]()
- `DSIMemRegionList` constructor: [src/main/java/ntrghidra/DSIMemRegionList.java:49-75]()

### Access Methods

Both classes provide public methods to retrieve region lists:

| Method | Returns | Purpose |
|--------|---------|---------|
| `getInstance()` | Singleton instance | Get or create the singleton instance |
| `getARM9Regions()` / `getARM9iRegions()` | `List<NDSMemRegion>` / `List<DSIMemRegion>` | Get ARM9 region list |
| `getARM7Regions()` / `getARM7iRegions()` | `List<NDSMemRegion>` / `List<DSIMemRegion>` | Get ARM7 region list |

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:73-89](), [src/main/java/ntrghidra/DSIMemRegionList.java:77-93]()

## Memory Access Permissions

All defined regions in both NDS and DSi lists currently use the same permission configuration:

- **Read:** `true`
- **Write:** `false`
- **Execute:** `false`

This conservative permission set marks all regions as read-only, non-executable. The loader may modify these permissions when creating actual Ghidra memory blocks based on the specific region type and hardware capabilities.

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:53-70](), [src/main/java/ntrghidra/DSIMemRegionList.java:52-74]()

## NDS vs DSi Comparison

```mermaid
graph LR
    subgraph NDS["NDS Base Platform"]
        NDS_ARM9["ARM9: 8 regions<br/>WRAM, I/O, VRAM"]
        NDS_ARM7["ARM7: 8 regions<br/>WRAM, I/O, Wireless, GBA"]
    end
    
    subgraph DSi["DSi Extended Platform"]
        DSi_ARM9["ARM9i: 10 regions<br/>+ Larger WRAM<br/>+ DSi I/O<br/>+ Fake GBA"]
        DSi_ARM7["ARM7i: 11 regions<br/>+ BIOS<br/>+ Larger WRAM<br/>+ DSi I/O<br/>+ Fake GBA"]
    end
    
    NDS_ARM9 -.extends.-> DSi_ARM9
    NDS_ARM7 -.extends.-> DSi_ARM7
```

**Key Differences:**

1. **Shared WRAM Size:** 32 KB (NDS) → 800 KB (DSi)
2. **ARM7 Private WRAM:** 64 KB (NDS) → 2 MB (DSi)
3. **Additional Regions:** DSi adds BIOS region, new I/O ports, and fake GBA slot
4. **Region Count:** NDS has 8 regions per processor, DSi has 10-11

**Sources:** [src/main/java/ntrghidra/NDSMemRegionList.java:49-71](), [src/main/java/ntrghidra/DSIMemRegionList.java:49-75]()

---

# Page: Hardware Registers and Labels

# Hardware Registers and Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/DSILabelList.java](src/main/java/ntrghidra/DSILabelList.java)
- [src/main/java/ntrghidra/DSIMemRegionList.java](src/main/java/ntrghidra/DSIMemRegionList.java)
- [src/main/java/ntrghidra/NDSLabelList.java](src/main/java/ntrghidra/NDSLabelList.java)

</details>



This page documents the hardware register definitions and labels that NTRGhidra applies to Nintendo DS programs during the loading process. These predefined labels mark important memory-mapped I/O addresses for both ARM7 and ARM9 processors, enabling easier identification of hardware interactions during reverse engineering.

For information about memory region definitions (address ranges and permissions), see [Memory Regions](#4.1). For DSi-specific extensions beyond the base NDS definitions, see [DSi Enhancements](#4.3).

## Purpose and Scope

When NTRGhidra loads a Nintendo DS ROM, it automatically applies symbolic labels to known hardware register addresses. This eliminates the need for manual annotation of memory-mapped I/O regions and provides immediate context when analyzing code that interacts with the DS hardware. The label system covers both NDS and DSi register definitions, separated by processor (ARM7/ARM9) and organized by functional area.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:1-11]()

## Architecture Overview

The label system consists of two primary classes that follow identical patterns: `NDSLabelList` for base Nintendo DS registers and `DSILabelList` for DSi-enhanced registers. Both classes implement the singleton pattern and maintain separate label lists for ARM9 and ARM7 processors.

### Label System Class Structure

```mermaid
classDiagram
    class NDSLabelList {
        -static NDSLabelList _instance
        -static List~NDSLabel~ _ARM9labels
        -static List~NDSLabel~ _ARM7labels
        +getInstance() NDSLabelList
        +getARM9Labels() List~NDSLabel~
        +getARM7Labels() List~NDSLabel~
    }
    
    class NDSLabel {
        -String name
        -int addr
        +NDSLabel(String name, int addr)
        +name() String
        +addr() int
    }
    
    class DSILabelList {
        -static DSILabelList _instance
        -static List~DSILabel~ _ARM9labels
        -static List~DSILabel~ _ARM7labels
        +getInstance() DSILabelList
        +getARM9Labels() List~DSILabel~
        +getARM7Labels() List~DSILabel~
    }
    
    class DSILabel {
        -String name
        -int addr
        +DSILabel(String name, int addr)
        +name() String
        +addr() int
    }
    
    NDSLabelList "1" *-- "many" NDSLabel : contains
    DSILabelList "1" *-- "many" DSILabel : contains
```

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:18-31](), [src/main/java/ntrghidra/DSILabelList.java:19-32]()

### Label Data Structure

Each label consists of two fields:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `String` | Human-readable register name (e.g., "REG_DISPCNT") |
| `addr` | `int` | Physical memory address in hexadecimal |

The inner classes `NDSLabel` and `DSILabel` are simple data containers with accessor methods.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:21-31](), [src/main/java/ntrghidra/DSILabelList.java:21-32]()

## ARM9 Register Labels

ARM9 register labels cover the main processor's hardware interfaces, including display engines, DMA, mathematical coprocessors, and 3D graphics. These registers are primarily located in the `0x04000000` address range.

### ARM9 Functional Categories

```mermaid
graph TD
    ARM9["ARM9 Register Space"]
    
    ARM9 --> DisplayA["Display Engine A<br/>0x04000000-0x0400006C"]
    ARM9 --> DMA["DMA/Timers/Keypad<br/>0x040000B0-0x04000132"]
    ARM9 --> IPC["IPC/ROM<br/>0x04000180-0x040001BA"]
    ARM9 --> Memory["Memory/IRQ Control<br/>0x04000204-0x04000249"]
    ARM9 --> Math["Math Coprocessors<br/>0x04000280-0x04000304"]
    ARM9 --> Engine3D["3D Display Engine<br/>0x04000320"]
    ARM9 --> DisplayB["Display Engine B<br/>0x04001000-0x04001006"]
    ARM9 --> ROM["IPC/ROM Receive<br/>0x04100000-0x04100010"]
    ARM9 --> Debug["Debug Registers<br/>0x04FFF000-0x04FFFA00"]
    ARM9 --> RAM["Exception Handling<br/>0x27FFD9C-0x27FFFFE"]
```

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:43-128]()

### ARM9 Display Engine A Registers

Display Engine A handles the primary video output, including 2D graphics, 3D rendering output, and display capture.

| Label | Address | Description |
|-------|---------|-------------|
| `REG_A_DISPCNT` | `0x04000000` | Display control register for Engine A |
| `REG_A_DISPSTAT` | `0x04000004` | Display status register |
| `REG_VCOUNT` | `0x04000006` | Vertical scanline counter |
| `2D_ENGINE_A` | `0x04000008` | 2D rendering engine registers |
| `REG_DISP3DCNT` | `0x04000060` | 3D display control |
| `REG_DISPCAPCNT` | `0x04000064` | Display capture control |
| `REG_DISP_MMEM_FIFO` | `0x04000068` | Main memory display FIFO |
| `REG_A_MASTER_BRIGHT` | `0x0400006C` | Master brightness control |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:44-52](), [src/main/java/ntrghidra/DSILabelList.java:45-52]()

### ARM9 DMA, Timers, and Input Registers

| Label | Address | Description |
|-------|---------|-------------|
| `DMA_CHANNEL_0_to_3` | `0x040000B0` | DMA channels 0-3 base address |
| `DMA_FILL` | `0x040000E0` | DMA fill registers |
| `TIMERS` | `0x04000100` | Hardware timers 0-3 |
| `REG_KEYINPUT` | `0x04000130` | Button input register |
| `REG_KEYCNT` | `0x04000132` | Key interrupt control |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:54-59]()

### ARM9 IPC and Gamecard Registers

Inter-processor communication (IPC) and gamecard ROM access registers.

| Label | Address | Description |
|-------|---------|-------------|
| `REG_IPCSYNC` | `0x04000180` | IPC synchronization register |
| `REG_IPCFIFOCNT` | `0x04000184` | IPC FIFO control |
| `REG_IPCFIFOSEND` | `0x04000188` | IPC FIFO send register |
| `REG_AUXSPICNT` | `0x040001A0` | Auxiliary SPI control |
| `REG_AUXSPIDATA` | `0x040001A2` | Auxiliary SPI data |
| `Gamecard_bus_timing_control` | `0x040001A4` | Gamecard timing control |
| `Gamecard_bus_8_byte_command_out` | `0x040001A8` | Gamecard command output |
| `Gamecard_Encryption_Seed_0_Lower_32bit` | `0x040001B0` | Encryption seed 0 (lower) |
| `Gamecard_Encryption_Seed_1_Lower_32bit` | `0x040001B4` | Encryption seed 1 (lower) |
| `Gamecard_Encryption_Seed_0_Upper_7bit` | `0x040001B8` | Encryption seed 0 (upper) |
| `Gamecard_Encryption_Seed_1_Upper_7bit` | `0x040001BA` | Encryption seed 1 (upper) |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:61-72]()

### ARM9 Memory and IRQ Control Registers

| Label | Address | Description |
|-------|---------|-------------|
| `REG_EXMEMCNT` | `0x04000204` | External memory control |
| `REG_IME` | `0x04000208` | Interrupt master enable |
| `REG_IE` | `0x04000210` | Interrupt enable |
| `REG_IF` | `0x04000214` | Interrupt flags |
| `VRAMCNT_A` through `VRAMCNT_I` | `0x04000240-0x04000249` | VRAM bank control registers A-I |
| `WRAMCNT` | `0x04000247` | Work RAM control |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:74-88]()

### ARM9 Math Coprocessor Registers

Hardware division and square root acceleration units.

| Label | Address | Description |
|-------|---------|-------------|
| `REG_DIVCNT` | `0x04000280` | Division control |
| `REG_DIV_NUMER` | `0x04000290` | Division numerator (64-bit) |
| `REG_DIV_DENOM` | `0x04000298` | Division denominator (64-bit) |
| `REG_DIV_RESULT` | `0x040002A0` | Division result (64-bit) |
| `REG_DIVREM_RESULT` | `0x040002A8` | Division remainder (64-bit) |
| `REG_SQRTCNT` | `0x040002B0` | Square root control |
| `SQRT_RESULT` | `0x040002B4` | Square root result (32-bit) |
| `SQRT_PARAM` | `0x040002B8` | Square root parameter (64-bit) |
| `POSTFLG` | `0x04000300` | POST flag register |
| `POWCNT1` | `0x04000304` | Power control register 1 |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:90-100]()

### ARM9 Display Engine B and 3D Registers

| Label | Address | Description |
|-------|---------|-------------|
| `3d_Engine` | `0x04000320` | 3D graphics engine registers |
| `REG_B_DISPCNT` | `0x04001000` | Display control for Engine B |
| `REG_B_DISPSTAT` | `0x04001004` | Display status for Engine B |
| `REG_B_MASTER_BRIGHT` | `0x04001006` | Master brightness for Engine B |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:102-108]()

### ARM9 Special Addresses

Debug, emulator, and exception handling addresses.

| Label | Address | Description |
|-------|---------|-------------|
| `IPCFIFORECV` | `0x04100000` | IPC FIFO receive register |
| `Gamecard_bus_4_byte_data_in,for_manual_or_dma_read` | `0x04100010` | Gamecard data input |
| `Start_of_Ensata_Emulator_Debug_Registers` | `0x04FFF000` | Ensata emulator debug area |
| `Start_of_NoSgba_Emulator_Debug_Registers` | `0x04FFFA00` | No$GBA emulator debug area |
| `NDS9_Debug_Stacktop_Debug_Vector` | `0x27FFD9C` | Debug stack and vector |
| `Main_Memory_Control` | `0x27FFFFE` | Main memory control register |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:113-127]()

## ARM7 Register Labels

ARM7 register labels cover the coprocessor's hardware interfaces, focused on audio, wireless communication, touch input, and peripheral I/O. These complement the ARM9 registers by handling different hardware subsystems.

### ARM7 Functional Categories

```mermaid
graph TD
    ARM7["ARM7 Register Space"]
    
    ARM7 --> IO["I/O and Timing<br/>0x04000004-0x04000138"]
    ARM7 --> IPC["IPC/ROM<br/>0x04000180-0x040001BA"]
    ARM7 --> SPI["SPI Bus<br/>0x040001C0-0x040001C2"]
    ARM7 --> Memory["Memory/IRQ Control<br/>0x04000204-0x04000308"]
    ARM7 --> Sound["Sound System<br/>0x04000400-0x0400051C"]
    ARM7 --> ROM["IPC/ROM Receive<br/>0x04100000-0x04100010"]
    ARM7 --> WLAN["WLAN Registers<br/>0x04800000-0x04808000"]
    ARM7 --> Exception["Exception Handling<br/>0x380FFC0-0x380FFFC"]
```

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:133-210]()

### ARM7 I/O and Timing Registers

| Label | Address | Description |
|-------|---------|-------------|
| `REG_DISPSTAT` | `0x04000004` | Display status (read-only on ARM7) |
| `REG_VCOUNT` | `0x04000006` | Vertical scanline counter |
| `DMA_Channels_0_to_3` | `0x040000B0` | DMA channels base address |
| `Timers_0_to_3` | `0x04000100` | Hardware timers |
| `Debug_SIODATA32` | `0x04000120` | Debug serial I/O data |
| `Debug_SIOCNT` | `0x04000128` | Debug serial I/O control |
| `REG_keyinput` | `0x04000130` | Button input register |
| `REG_keycnt` | `0x04000132` | Key interrupt control |
| `REG_Debug_RCNT` | `0x04000134` | Debug mode control |
| `REG_EXTKEYIN` | `0x04000136` | Extended key input (X, Y, debug) |
| `RTC_Realtime_Clock_Bus` | `0x04000138` | Real-time clock interface |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:136-146]()

### ARM7 IPC and Gamecard Registers

| Label | Address | Description |
|-------|---------|-------------|
| `REG_IPCSYNC` | `0x04000180` | IPC synchronization |
| `REG_IPCFIFOCNT` | `0x04000184` | IPC FIFO control |
| `IPCFIFOSEND` | `0x04000188` | IPC FIFO send |
| `REG_AUXSPICNT` | `0x040001A0` | Auxiliary SPI control |
| `REG_AUXSPIDATA` | `0x040001A2` | Auxiliary SPI data |
| `Gamecard_bus_timing_control` | `0x040001A4` | Gamecard timing |
| `Gamecard_bus_8_byte_command_out` | `0x040001A8` | Gamecard command |
| `Gamecard_Encryption_Seed_0_Lower_32bit` | `0x040001B0` | Encryption seed 0 (lower) |
| `Gamecard_Encryption_Seed_1_Lower_32bit` | `0x040001B4` | Encryption seed 1 (lower) |
| `Gamecard_Encryption_Seed_0_Upper_7bit_(bit7-15_unused)` | `0x040001B8` | Encryption seed 0 (upper) |
| `Gamecard_Encryption_Seed_1_Upper_7bit_(bit7-15_unused)` | `0x040001BA` | Encryption seed 1 (upper) |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:147-157]()

### ARM7 SPI Bus Registers

Serial Peripheral Interface for touchscreen, firmware, and power management.

| Label | Address | Description |
|-------|---------|-------------|
| `SPI_bus_Control` | `0x040001C0` | SPI control register |
| `SPI_bus_Data` | `0x040001C2` | SPI data transfer register |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:158-159]()

### ARM7 Memory and IRQ Control

| Label | Address | Description |
|-------|---------|-------------|
| `REG_EXMEMSTAT` | `0x04000204` | External memory status (read-only) |
| `REG_WIFIWAITCNT` | `0x04000206` | WiFi wait state control |
| `REG_IME` | `0x04000208` | Interrupt master enable |
| `REG_IE` | `0x04000210` | Interrupt enable |
| `REG_IF` | `0x04000214` | Interrupt flags |
| `REG_IE2` | `0x04000218` | Interrupt enable 2 (DSi) |
| `REG_IF2` | `0x0400021C` | Interrupt flags 2 (DSi) |
| `REG_VRAMSTAT` | `0x04000240` | VRAM status |
| `REG_WRAMSTAT` | `0x04000241` | WRAM status |
| `REG_POSTFLG` | `0x04000300` | POST flag |
| `REG_HALTCNT` | `0x04000301` | Halt control |
| `REG_POWCNT2` | `0x04000304` | Power control 2 |
| `REG_BIOSPROT` | `0x04000308` | BIOS protection register |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:161-174]()

### ARM7 Sound System Registers

Audio processing and capture registers for the 16 sound channels.

| Label | Address | Description |
|-------|---------|-------------|
| `Sound_Channels_0_to_15` | `0x04000400` | Sound channel registers base |
| `REG_SOUNDCNT` | `0x04000500` | Sound control register |
| `REG_SOUNDBIAS` | `0x04000504` | Sound bias register |
| `REG_SNDCAP0CNT` | `0x04000508` | Sound capture 0 control |
| `REG_SNDCAP1CNT` | `0x04000509` | Sound capture 1 control |
| `REG_SNDCAP0DAD` | `0x04000510` | Sound capture 0 destination |
| `REG_SNDCAP0LEN` | `0x04000514` | Sound capture 0 length |
| `REG_SNDCAP1DAD` | `0x04000518` | Sound capture 1 destination |
| `REG_SNDCAP1LEN` | `0x0400051C` | Sound capture 1 length |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:177-187]()

### ARM7 Wireless and Special Addresses

| Label | Address | Description |
|-------|---------|-------------|
| `IPCFIFORECV` | `0x04100000` | IPC FIFO receive |
| `Gamecard_bus_4_byte_data_in,for_manual_or_dma_read` | `0x04100010` | Gamecard data input |
| `Wifi_WS0_Region` | `0x04800000` | WiFi wait state 0 region |
| `Wifi_WS1_Region` | `0x04808000` | WiFi wait state 1 region |
| `DSi7_IRQ_IF2_Check_Bits_DSi_only)` | `0x380FFC0` | DSi IRQ check bits |
| `NDS7_Debug_Stacktop_Debug_Vector` | `0x380FFDC` | Debug stack/vector |
| `NDS7_IRQ_IF_Check_Bits` | `0x380FFF8` | IRQ check bits (hardcoded) |
| `NDS7_IRQ_Handler` | `0x380FFFC` | IRQ handler address (hardcoded) |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:194-209]()

## DSi-Specific Labels

The `DSILabelList` class provides an extended set of labels for DSi-enhanced systems. The structure is nearly identical to `NDSLabelList`, but includes additional DSi-specific registers. Most base NDS registers are duplicated in the DSi label set.

Key differences in DSi labels:
- Extended interrupt registers (`REG_IE2`, `REG_IF2`)
- Additional DSi I/O ports at `0x04004000`
- DSi-specific exception handling addresses

For complete DSi-specific details, see [DSi Enhancements](#4.3).

**Sources**: [src/main/java/ntrghidra/DSILabelList.java:1-229]()

## Implementation Pattern

Both label list classes follow the singleton pattern to ensure only one instance exists throughout the application lifecycle.

### Singleton Access Pattern

```mermaid
sequenceDiagram
    participant Loader as NTRGhidraLoader
    participant NDSLabels as NDSLabelList
    participant DSILabels as DSILabelList
    
    Loader->>NDSLabels: getInstance()
    alt First call
        NDSLabels->>NDSLabels: new NDSLabelList()
        NDSLabels->>NDSLabels: Populate _ARM9labels
        NDSLabels->>NDSLabels: Populate _ARM7labels
    end
    NDSLabels-->>Loader: Return _instance
    
    Loader->>NDSLabels: getARM9Labels() or getARM7Labels()
    NDSLabels-->>Loader: Return label list
    
    Note over Loader,DSILabels: Same pattern for DSILabelList
```

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:213-219](), [src/main/java/ntrghidra/DSILabelList.java:211-217]()

### Constructor Initialization

The private constructors populate the label lists during singleton instantiation. Labels are organized by comments indicating functional areas (Display, DMA, IPC, Memory, Math, Sound, etc.).

```mermaid
graph LR
    Constructor["Private Constructor"]
    
    Constructor --> ARM9Init["Initialize _ARM9labels"]
    Constructor --> ARM7Init["Initialize _ARM7labels"]
    
    ARM9Init --> A9Display["Display Engine Labels"]
    ARM9Init --> A9DMA["DMA/Timer Labels"]
    ARM9Init --> A9IPC["IPC/ROM Labels"]
    ARM9Init --> A9Memory["Memory/IRQ Labels"]
    ARM9Init --> A9Math["Math Coprocessor Labels"]
    ARM9Init --> A93D["3D Engine Labels"]
    
    ARM7Init --> A7IO["I/O Labels"]
    ARM7Init --> A7IPC["IPC/ROM Labels"]
    ARM7Init --> A7SPI["SPI Bus Labels"]
    ARM7Init --> A7Memory["Memory/IRQ Labels"]
    ARM7Init --> A7Sound["Sound System Labels"]
    ARM7Init --> A7WLAN["WLAN Labels"]
```

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:41-210](), [src/main/java/ntrghidra/DSILabelList.java:41-208]()

## Reference Documentation

All register definitions are sourced from GBATEK, the authoritative technical reference for Game Boy Advance and Nintendo DS hardware. The specific section referenced is the DSi I/O Maps documentation.

**Reference URL**: https://problemkaputt.de/gbatek.htm#dsiomaps

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:40](), [src/main/java/ntrghidra/DSILabelList.java:40]()

## Usage in NTRGhidra

The loader applies these labels during program creation to annotate the Ghidra address space with meaningful hardware register names. This occurs after memory blocks are created but before analysis begins, providing immediate context for hardware-related code.

The loader determines which label set to apply based on:
1. Processor selection (ARM7 vs ARM9)
2. Console type detection (NDS vs DSi)

For details on how the loader integrates these labels into the Ghidra program, see [Loader System](#3.1).

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:1-231](), [src/main/java/ntrghidra/DSILabelList.java:1-229]()

---

# Page: DSi Enhancements

# DSi Enhancements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/DSILabelList.java](src/main/java/ntrghidra/DSILabelList.java)
- [src/main/java/ntrghidra/DSIMemRegionList.java](src/main/java/ntrghidra/DSIMemRegionList.java)
- [src/main/java/ntrghidra/NDSLabelList.java](src/main/java/ntrghidra/NDSLabelList.java)

</details>



This page documents the DSi-specific (Nintendo DSi) extensions to the base Nintendo DS hardware definitions provided by NTRGhidra. The DSi introduced additional memory regions, expanded WRAM, and new I/O registers while maintaining backwards compatibility with standard NDS software. NTRGhidra includes limited DSi support through the `DSIMemRegionList` and `DSILabelList` classes, which extend the base NDS definitions found in `NDSMemRegionList` and `NDSLabelList`.

For base NDS memory regions, see [Memory Regions](#4.1). For base NDS hardware registers, see [Hardware Registers and Labels](#4.2).

## Class Architecture

The DSi enhancement classes follow the same singleton pattern and structure as their NDS counterparts, providing separate definitions for ARM9i and ARM7i processors.

```mermaid
classDiagram
    class NDSMemRegionList {
        -List~NDSMemRegion~ _ARM9regions
        -List~NDSMemRegion~ _ARM7regions
        +getInstance() NDSMemRegionList
        +getARM9Regions() List~NDSMemRegion~
        +getARM7Regions() List~NDSMemRegion~
    }
    
    class DSIMemRegionList {
        -List~DSIMemRegion~ _ARM9iregions
        -List~DSIMemRegion~ _ARM7iregions
        +getInstance() DSIMemRegionList
        +getARM9iRegions() List~DSIMemRegion~
        +getARM7iRegions() List~DSIMemRegion~
    }
    
    class NDSLabelList {
        -List~NDSLabel~ _ARM9labels
        -List~NDSLabel~ _ARM7labels
        +getInstance() NDSLabelList
        +getARM9Labels() List~NDSLabel~
        +getARM7Labels() List~NDSLabel~
    }
    
    class DSILabelList {
        -List~DSILabel~ _ARM9labels
        -List~DSILabel~ _ARM7labels
        +getInstance() DSILabelList
        +getARM9Labels() List~DSILabel~
        +getARM7Labels() List~DSILabel~
    }
    
    class DSIMemRegion {
        +String name
        +int addr
        +long size
        +boolean read
        +boolean write
        +boolean execute
    }
    
    class DSILabel {
        +String name
        +int addr
    }
    
    DSIMemRegionList "1" *-- "many" DSIMemRegion : contains
    DSILabelList "1" *-- "many" DSILabel : contains
    
    note for DSIMemRegionList "Extends base NDS\nmemory map with\nDSi-specific regions"
    note for DSILabelList "Provides DSi-specific\nhardware register\naddresses"
```

**Sources:** [src/main/java/ntrghidra/DSIMemRegionList.java:1-95](), [src/main/java/ntrghidra/DSILabelList.java:1-230]()

## Memory Region Extensions

The `DSIMemRegionList` class defines DSi-specific memory regions that extend or replace base NDS memory regions. These regions provide access to expanded hardware capabilities introduced by the DSi.

### ARM9i Memory Regions

The DSi ARM9 processor has access to the following additional memory regions:

| Region Name | Start Address | Size | Permissions | Description |
|-------------|---------------|------|-------------|-------------|
| Shared WRAM | 0x03000000 | 0x000C8000 (800 KB) | R | Expanded shared work RAM |
| ARM9 I/O Ports | 0x04000000 | 0x01000000 (16 MB) | R | Extended I/O port range |
| Standard Palettes | 0x05000000 | 0x01000000 (16 MB) | R | Palette memory |
| VRAM - Engine A BG VRAM | 0x06000000 | 0x00200000 (2 MB) | R | Background VRAM for display engine A |
| VRAM - Engine B BG VRAM | 0x06200000 | 0x00200000 (2 MB) | R | Background VRAM for display engine B |
| VRAM - Engine A OBJ VRAM | 0x06400000 | 0x00200000 (2 MB) | R | Object VRAM for display engine A |
| VRAM - Engine B OBJ VRAM | 0x06600000 | 0x00200000 (2 MB) | R | Object VRAM for display engine B |
| VRAM - LCDC | 0x06800000 | 0x00200000 (2 MB) | R | LCD controller VRAM |
| New DSi I/O Ports | 0x04004000 | 0x00200000 (2 MB) | R | DSi-specific I/O registers |
| Fake GBA Slot | 0x08000000 | 0x00200000 (2 MB) | R | Compatibility region |

**Sources:** [src/main/java/ntrghidra/DSIMemRegionList.java:51-61]()

### ARM7i Memory Regions

The DSi ARM7 processor has access to the following additional memory regions:

| Region Name | Start Address | Size | Permissions | Description |
|-------------|---------------|------|-------------|-------------|
| ARM7 BIOS | 0x00000000 | 0x00010000 (64 KB) | R | ARM7 BIOS ROM |
| Shared WRAM | 0x03000000 | 0x000C8000 (800 KB) | R | Expanded shared work RAM |
| ARM7 WRAM (Private memory?) | 0x03800000 | 0x00200000 (2 MB) | R | ARM7-exclusive work RAM |
| ARM7 I/O Ports | 0x04000000 | 0x00800000 (8 MB) | R | Extended I/O port range |
| Wireless Communications Wait State 0 | 0x04800000 | 0x00008000 (32 KB) | R | 8KB RAM at 0x4804000 |
| Wireless Communications Wait State 1 | 0x04808000 | 0x00200000 (2 MB) | R | I/O Ports at 0x4808000 |
| VRAM allocated as Work RAM to ARM7 | 0x06000000 | 0x00040000 (256 KB) | R | VRAM accessible to ARM7 (max 256K) |
| GBA Slot ROM | 0x06600000 | 0x02000000 (32 MB) | R | GBA cartridge ROM space (max 32MB) |
| GBA Slot RAM | 0x0A000000 | 0x00010000 (64 KB) | R | GBA cartridge RAM space (max 64KB) |
| New DSi I/O Ports | 0x04004000 | 0x00200000 (2 MB) | R | DSi-specific I/O registers |
| Fake GBA Slot | 0x08000000 | 0x00200000 (2 MB) | R | Compatibility region |

**Sources:** [src/main/java/ntrghidra/DSIMemRegionList.java:64-74]()

```mermaid
graph TB
    subgraph "DSIMemRegionList Singleton"
        Instance["DSIMemRegionList._instance"]
        ARM9iRegions["_ARM9iregions List&lt;DSIMemRegion&gt;"]
        ARM7iRegions["_ARM7iregions List&lt;DSIMemRegion&gt;"]
    end
    
    subgraph "ARM9i Memory Space"
        SharedWRAM9["0x03000000: Shared WRAM (800KB)"]
        ARM9IO["0x04000000: ARM9 I/O Ports (16MB)"]
        Palettes["0x05000000: Standard Palettes"]
        VRAMA_BG["0x06000000: VRAM Engine A BG"]
        VRAMB_BG["0x06200000: VRAM Engine B BG"]
        DSiIO9["0x04004000: New DSi I/O Ports"]
    end
    
    subgraph "ARM7i Memory Space"
        ARM7BIOS["0x00000000: ARM7 BIOS (64KB)"]
        SharedWRAM7["0x03000000: Shared WRAM (800KB)"]
        ARM7Private["0x03800000: ARM7 Private WRAM (2MB)"]
        ARM7IO["0x04000000: ARM7 I/O Ports (8MB)"]
        Wireless["0x04800000: Wireless Comms"]
        DSiIO7["0x04004000: New DSi I/O Ports"]
    end
    
    Instance --> ARM9iRegions
    Instance --> ARM7iRegions
    
    ARM9iRegions -.defines.-> SharedWRAM9
    ARM9iRegions -.defines.-> ARM9IO
    ARM9iRegions -.defines.-> Palettes
    ARM9iRegions -.defines.-> VRAMA_BG
    ARM9iRegions -.defines.-> VRAMB_BG
    ARM9iRegions -.defines.-> DSiIO9
    
    ARM7iRegions -.defines.-> ARM7BIOS
    ARM7iRegions -.defines.-> SharedWRAM7
    ARM7iRegions -.defines.-> ARM7Private
    ARM7iRegions -.defines.-> ARM7IO
    ARM7iRegions -.defines.-> Wireless
    ARM7iRegions -.defines.-> DSiIO7
```

**Sources:** [src/main/java/ntrghidra/DSIMemRegionList.java:49-75]()

## Hardware Register Extensions

The `DSILabelList` class provides memory-mapped hardware register addresses specific to the DSi. These registers control DSi-specific features while maintaining compatibility with base NDS registers.

### Implementation Structure

Both ARM9 and ARM7 DSi label lists share many common registers with their NDS counterparts, with identical addresses for backwards compatibility:

```mermaid
graph LR
    subgraph "DSILabelList Class"
        Constructor["DSILabelList()"]
        GetARM9["getARM9Labels()"]
        GetARM7["getARM7Labels()"]
    end
    
    subgraph "ARM9 Label Categories"
        A9Display["Display Engine A/B"]
        A9DMA["DMA, Timers, Keypad"]
        A9IPC["IPC/ROM"]
        A9Memory["Memory & IRQ Control"]
        A9Math["Math Coprocessor"]
        A93D["3D Display Engine"]
    end
    
    subgraph "ARM7 Label Categories"
        A7IO["I/O Map"]
        A7Memory["Memory & IRQ Control"]
        A7Sound["Sound Registers"]
        A7IPC["IPC/ROM"]
        A7WLAN["WLAN Registers"]
    end
    
    Constructor --> GetARM9
    Constructor --> GetARM7
    
    GetARM9 --> A9Display
    GetARM9 --> A9DMA
    GetARM9 --> A9IPC
    GetARM9 --> A9Memory
    GetARM9 --> A9Math
    GetARM9 --> A93D
    
    GetARM7 --> A7IO
    GetARM7 --> A7Memory
    GetARM7 --> A7Sound
    GetARM7 --> A7IPC
    GetARM7 --> A7WLAN
```

**Sources:** [src/main/java/ntrghidra/DSILabelList.java:41-208]()

### ARM9i Register Summary

The ARM9i processor has access to the following register categories:

#### Display Engine Registers
- Display control registers at 0x4000000 (Engine A) and 0x4001000 (Engine B)
- 3D engine registers starting at 0x4000320
- VRAM control registers (VRAMCNT_A through VRAMCNT_I) at 0x4000240-0x4000249

#### DMA and Timing Registers
- DMA channels 0-3 at 0x40000B0
- Timer registers at 0x4000100
- Keypad input registers (REG_KEYINPUT, REG_KEYCNT) at 0x4000130

#### IPC and ROM Registers
- Inter-processor communication registers (REG_IPCSYNC, REG_IPCFIFOCNT) at 0x4000180-0x4000188
- Gamecard bus control at 0x40001A4
- Gamecard encryption seeds at 0x40001B0-0x40001BA

#### Math Coprocessor Registers
- Division unit (REG_DIVCNT, REG_DIV_NUMER, REG_DIV_RESULT) at 0x4000280-0x40002A8
- Square root unit (REG_SQRTCNT, SQRT_RESULT) at 0x40002B0-0x40002B8

**Sources:** [src/main/java/ntrghidra/DSILabelList.java:43-127]()

### ARM7i Register Summary

The ARM7i processor has access to the following register categories:

#### I/O and Timing Registers
- Display status (REG_DISPSTAT, REG_VCOUNT) at 0x4000004-0x4000006
- DMA and timer registers at 0x40000B0-0x4000100
- Keypad and debug registers at 0x4000130-0x4000138
- Real-time clock bus at 0x4000138

#### Sound Registers
- Sound channels 0-15 starting at 0x4000400
- Sound control (REG_SOUNDCNT, REG_SOUNDBIAS) at 0x4000500-0x4000504
- Sound capture control (REG_SNDCAP0CNT, REG_SNDCAP1CNT) at 0x4000508-0x4000509
- Sound capture destination/length at 0x4000510-0x400051C

#### Wireless Communication Registers
- WiFi WS0 Region at 0x4800000
- WiFi WS1 Region at 0x4808000

#### Special Function Registers
- IPC FIFO receive at 0x4100000
- Hardcoded exception handling addresses in RAM (0x380FFC0, 0x380FFDC, 0x380FFF8, 0x380FFFC)

**Sources:** [src/main/java/ntrghidra/DSILabelList.java:133-207]()

## Key Differences from Base NDS

The following table highlights the primary differences between NDS and DSi hardware definitions:

| Feature | NDS | DSi |
|---------|-----|-----|
| Shared WRAM Size | 32 KB | 800 KB (25x larger) |
| ARM7 Private WRAM | Not available | 2 MB dedicated region |
| I/O Port Range | Standard NDS ports | Extended with DSi-specific ports at 0x04004000 |
| VRAM Organization | Single pool | Separated by engine and function |
| Backwards Compatibility | N/A | Full NDS compatibility maintained |

**Sources:** [src/main/java/ntrghidra/DSIMemRegionList.java:52-74](), [src/main/java/ntrghidra/NDSLabelList.java:110-111]()

## Current Implementation Status

The DSi enhancement classes in NTRGhidra provide foundational support for DSi-specific memory regions and registers. However, as noted in comments within the codebase, full DSi support is limited:

```java
//DSi extra registers: not included in NTRGhidra (stay tuned for TWLGhidra)
```

This comment appears in both [src/main/java/ntrghidra/NDSLabelList.java:110]() and [src/main/java/ntrghidra/DSILabelList.java:110](), indicating that comprehensive DSi-specific registers may be implemented in a future "TWLGhidra" extension (TWL being the codename for the Nintendo DSi hardware).

### Usage in Loader

The loader system (`NTRGhidraLoader`) can apply DSi memory regions and labels when loading ROMs that target the DSi platform, using the same pattern as NDS definitions:

1. `DSIMemRegionList.getInstance().getARM9iRegions()` or `getARM7iRegions()` returns the list of DSi memory regions
2. `DSILabelList.getInstance().getARM9Labels()` or `getARM7Labels()` returns the list of DSi hardware register labels
3. These are applied to the Ghidra program's memory space and symbol table during the loading process

**Sources:** [src/main/java/ntrghidra/DSIMemRegionList.java:77-93](), [src/main/java/ntrghidra/DSILabelList.java:211-228]()

## Reference Documentation

The DSi hardware definitions are based on the comprehensive documentation available at [GBATEK - DSi I/O Maps](https://problemkaputt.de/gbatek.htm#dsiomaps), which is cited in the source code comments at:
- [src/main/java/ntrghidra/DSIMemRegionList.java:40]()
- [src/main/java/ntrghidra/DSILabelList.java:40]()

This external reference provides detailed technical specifications for all DSi hardware registers, memory regions, and system behavior.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_ntrghidra.yml](.github/workflows/build_ntrghidra.yml)
- [README.md](README.md)

</details>



This page provides an overview of the development process for NTRGhidra, including the tools, environment setup, build workflow, and contribution guidelines. It is intended for developers who want to build NTRGhidra from source, modify the codebase, or contribute improvements.

For specific topics, see:
- [Building from Source](#5.1) - Detailed instructions for setting up Eclipse, GhidraDev, and building the extension
- [Project Structure](#5.2) - File organization, manifest, and configuration details
- [Contributing](#5.3) - Guidelines for submitting pull requests and reporting issues

## Development Environment Overview

NTRGhidra development requires three core tools: Eclipse IDE with the GhidraDev extension, a Ghidra installation, and Gradle for builds. The GhidraDev extension bridges Eclipse and Ghidra, enabling debugging and export of Ghidra Module Extensions.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Developer Workstation"
        Eclipse["Eclipse IDE"]
        GhidraDev["GhidraDev Extension<br/>(Eclipse Plugin)"]
        SourceCode["NTRGhidra Source Code<br/>(Eclipse Project)"]
        LocalGhidra["Local Ghidra Installation"]
    end
    
    subgraph "Build Tools"
        Gradle["Gradle Build System"]
        JDK["JDK (Temurin)"]
    end
    
    subgraph "Development Outputs"
        ClassFiles["Compiled .class Files"]
        DebugSession["Debug Session<br/>(Eclipse Debugger)"]
        ZipArtifact["ghidra_*_NTRGhidra.zip"]
    end
    
    Eclipse --> GhidraDev
    GhidraDev --> SourceCode
    GhidraDev --> LocalGhidra
    
    SourceCode --> Gradle
    Gradle --> JDK
    Gradle --> LocalGhidra
    
    Gradle --> ClassFiles
    GhidraDev --> DebugSession
    Gradle --> ZipArtifact
    
    DebugSession --> LocalGhidra
```

**Sources**: [README.md:27-40]()

The development workflow follows this pattern:

1. **Eclipse Project Setup**: The repository contains an Eclipse project that can be opened directly via `File > Open Projects from File System`
2. **Ghidra Linking**: The GhidraDev extension links the project to a local Ghidra installation, enabling access to Ghidra APIs and runtime debugging
3. **Code Editing**: Source modifications are made in Eclipse with full IDE support (autocomplete, refactoring, etc.)
4. **Build Export**: The GhidraDev extension provides `File > Export > Ghidra > Ghidra Module Extension` to build the distributable ZIP

### Development vs. Production Build Paths

```mermaid
graph LR
    subgraph "Local Development"
        Dev["Developer"]
        Eclipse2["Eclipse IDE<br/>+ GhidraDev"]
        LocalBuild["Gradle Local Build"]
        LocalTest["Test in Local Ghidra"]
    end
    
    subgraph "CI/CD Pipeline"
        GitPush["git push"]
        GHA["GitHub Actions<br/>build_ntrghidra.yml"]
        SetupJDK["setup-java@v4<br/>vars.JDK_VERSION"]
        SetupGradle["gradle/actions/setup-gradle@v4<br/>env.GRADLE_VERSION"]
        SetupGhidra["antoniovazquezblanco/setup-ghidra@v2.0.19<br/>vars.GHIDRA_BUILD_VERSION"]
        GradleBuild["gradle command"]
        Artifact["Upload to GitHub Actions<br/>actions/upload-artifact@v4"]
        Release["Upload to GitHub Release<br/>shogo82148/actions-upload-release-asset@v1"]
    end
    
    Dev --> Eclipse2
    Eclipse2 --> LocalBuild
    LocalBuild --> LocalTest
    LocalTest --> |Iterative Development| Dev
    
    Dev --> GitPush
    GitPush --> GHA
    GHA --> SetupJDK
    SetupJDK --> SetupGradle
    SetupGradle --> SetupGhidra
    SetupGhidra --> GradleBuild
    GradleBuild --> Artifact
    
    GradleBuild --> |On Release Event| Release
```

**Sources**: [README.md:27-40](), [.github/workflows/build_ntrghidra.yml:1-58]()

## Key Development Components

The following table maps development components to their purposes and locations in the codebase:

| Component | Purpose | Location/Configuration |
|-----------|---------|------------------------|
| Eclipse Project Files | IDE configuration for project structure and build settings | `.project`, `.classpath` files |
| GhidraDev Extension | Provides Ghidra-specific Eclipse tooling (export, debug) | Installed via Eclipse Marketplace |
| `Module.manifest` | Defines extension metadata for Ghidra | [Module.manifest]() |
| `extension.properties` | Extension configuration and version info | [extension.properties]() |
| `build.gradle` | Gradle build script (if present) | Root directory |
| CI/CD Workflow | Automated build on push and release events | [.github/workflows/build_ntrghidra.yml]() |

**Sources**: [README.md:27-40](), [.github/workflows/build_ntrghidra.yml:1-58]()

## Build Process Overview

### Local Build Process

The local build process uses Eclipse's GhidraDev extension to export a Ghidra Module Extension:

1. **Compilation**: Eclipse compiles Java source files to `.class` files
2. **Packaging**: GhidraDev packages compiled classes, resources, and metadata into a ZIP structure
3. **Metadata Inclusion**: The `Module.manifest` and `extension.properties` files are included in the ZIP
4. **Output**: A file named `ghidra_*_NTRGhidra.zip` is generated in the `dist/` directory

The developer can use either a local Gradle installation or rely on GhidraDev's built-in export mechanism.

**Sources**: [README.md:39]()

### CI/CD Build Pipeline

```mermaid
flowchart TD
    Trigger{{"Event Trigger"}}
    Push["Push to Any Branch"]
    Release["Release Created"]
    
    Trigger --> Push
    Trigger --> Release
    
    Push --> Job["build job<br/>(ubuntu-latest)"]
    Release --> Job
    
    Job --> Step1["actions/checkout@v4<br/>Clone Repository"]
    Step1 --> Step2["actions/setup-java@v4<br/>JDK: vars.JDK_VERSION<br/>Distribution: temurin"]
    Step2 --> Step3["gradle/actions/setup-gradle@v4<br/>gradle-version: env.GRADLE_VERSION"]
    Step3 --> Step4["antoniovazquezblanco/setup-ghidra@v2.0.19<br/>version: vars.GHIDRA_BUILD_VERSION"]
    Step4 --> Step5["Run: gradle<br/>Build Extension"]
    Step5 --> Step6["actions/upload-artifact@v4<br/>name: NTRGhidra-build<br/>path: dist/ghidra_*_NTRGhidra.zip"]
    
    Step5 --> Condition{{"github.event_name == 'release'"}}
    Condition -->|Yes| Step7["shogo82148/actions-upload-release-asset@v1<br/>asset_name: NTRGhidra.zip<br/>asset_content_type: application/zip"]
    Condition -->|No| End["End"]
    Step6 --> End
    Step7 --> End
```

**Sources**: [.github/workflows/build_ntrghidra.yml:1-58]()

The CI/CD pipeline executes on two triggers:

- **Push Events**: Any push to any branch triggers a build. The artifact is uploaded to GitHub Actions with a 90-day retention period.
- **Release Events**: Creating a GitHub release triggers a build. The artifact is uploaded both to GitHub Actions and attached to the release as a permanent asset.

### Build Environment Configuration

The GitHub Actions workflow uses repository variables to manage versions:

| Variable | Purpose | Action Reference |
|----------|---------|------------------|
| `vars.JDK_VERSION` | Java Development Kit version | [.github/workflows/build_ntrghidra.yml:24]() |
| `env.GRADLE_VERSION` | Gradle build tool version | [.github/workflows/build_ntrghidra.yml:32]() |
| `vars.GHIDRA_BUILD_VERSION` | Target Ghidra version for build compatibility | [.github/workflows/build_ntrghidra.yml:37]() |

This parameterization allows version updates without modifying the workflow file.

**Sources**: [.github/workflows/build_ntrghidra.yml:21-37]()

## Testing and Debugging

### Debugging in Eclipse

The GhidraDev extension enables debugging NTRGhidra within Eclipse:

1. Set breakpoints in the Java source code
2. Right-click the project in Eclipse
3. Select `GhidraDev > Debug As > Ghidra`
4. A new Ghidra instance launches with the debugger attached
5. Load an NDS ROM to trigger loader code or activate the plugin to trigger plugin code
6. Eclipse halts execution at breakpoints for inspection

This workflow allows real-time debugging of `NTRGhidraLoader` and `NTRGhidraPlugin` as they execute within Ghidra.

**Sources**: [README.md:27-40]()

### Exception Reporting

The README instructs developers to create an issue if exceptions occur during Eclipse debugging. This indicates active maintenance and responsiveness to development environment issues.

**Sources**: [README.md:29]()

## Development Workflow

### Typical Development Cycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Eclipse as Eclipse IDE
    participant Git as Git Repository
    participant GHA as GitHub Actions
    participant Ghidra as Local Ghidra
    
    Dev->>Eclipse: Edit source code
    Eclipse->>Eclipse: Auto-compile .java to .class
    
    Dev->>Eclipse: GhidraDev > Debug As > Ghidra
    Eclipse->>Ghidra: Launch with debugger attached
    Ghidra->>Eclipse: Hit breakpoints, inspect state
    
    Dev->>Eclipse: Fix bugs, add features
    
    Dev->>Eclipse: File > Export > Ghidra Module Extension
    Eclipse->>Eclipse: Build ghidra_*_NTRGhidra.zip
    
    Dev->>Ghidra: Install extension, test manually
    
    Dev->>Git: git commit, git push
    Git->>GHA: Trigger build workflow
    GHA->>GHA: Build and upload artifact
    
    Dev->>Git: Create release (when ready)
    Git->>GHA: Trigger release workflow
    GHA->>Git: Upload NTRGhidra.zip to release
```

**Sources**: [README.md:27-40](), [.github/workflows/build_ntrghidra.yml:1-58]()

## Project Maintenance

### Looking for Maintainers

The README includes a notice that the project is seeking maintainers and contributors. Developers interested in joining the maintenance effort are encouraged to open an issue to discuss involvement.

**Sources**: [README.md:51-54]()

### Issue Tracking

Developers can contribute by:

- Opening issues for bug reports, feature suggestions, documentation requests, or changes
- Solving existing problems reported in the GitHub issues tracker
- Forking the repository, making modifications, and submitting pull requests

**Sources**: [README.md:45-49]()

### Feature Tracking

A project board tracks in-progress, to-do, and completed features, providing visibility into development priorities and status.

**Sources**: [README.md:57]()

## Build Artifacts

### Output Structure

The build process generates a ZIP file with the naming pattern `ghidra_*_NTRGhidra.zip` in the `dist/` directory. This ZIP contains:

- Compiled `.class` files
- `Module.manifest` with extension metadata
- `extension.properties` with version information
- Resources (labels, memory regions, etc.)
- Any additional assets required by the extension

**Sources**: [.github/workflows/build_ntrghidra.yml:47](), [.github/workflows/build_ntrghidra.yml:55]()

### Distribution Channels

| Channel | Retention | Trigger | Purpose |
|---------|-----------|---------|---------|
| GitHub Actions Artifacts | 90 days | Every push | Continuous integration testing |
| GitHub Releases | Permanent | Release creation | Public distribution |

**Sources**: [.github/workflows/build_ntrghidra.yml:43-57]()

## Next Steps

For detailed information on specific development topics, see:

- [Building from Source](#5.1) - Complete setup instructions for Eclipse, GhidraDev, and the build environment
- [Project Structure](#5.2) - Detailed file organization and configuration file contents
- [Contributing](#5.3) - Contribution guidelines, PR process, and issue templates

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_ntrghidra.yml](.github/workflows/build_ntrghidra.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)

</details>



This document explains how to build NTRGhidra from source code, covering development environment setup, local builds using Eclipse and Gradle, and the automated CI/CD pipeline. 

For information about project structure and file organization, see [Project Structure](#5.2). For contributing code changes, see [Contributing](#5.3).

---

## Prerequisites

Building NTRGhidra requires the following tools and dependencies:

| Component | Version | Purpose |
|-----------|---------|---------|
| **JDK** | Configured via `vars.JDK_VERSION` | Java Development Kit for compilation |
| **Ghidra** | Configured via `vars.GHIDRA_BUILD_VERSION` | Target Ghidra installation (currently 12.0.4) |
| **Eclipse IDE** | Latest stable | Development environment with GhidraDev support |
| **GhidraDev Extension** | Matches Ghidra version | Eclipse plugin for Ghidra extension development |
| **Gradle** | 9.0.0 (via wrapper) | Build automation tool |
| **Git** | Any recent version | Version control for cloning repository |

The Gradle version is specified in [gradle/wrapper/gradle-wrapper.properties:3]() as `gradle-9.0.0-bin.zip`.

**Sources:** [README.md:27-40](), [.github/workflows/build_ntrghidra.yml:21-37](), [gradle/wrapper/gradle-wrapper.properties:1-8]()

---

## Development Environment Setup

### Installing Eclipse and GhidraDev

```mermaid
flowchart TD
    Start["Developer"] --> InstallEclipse["Install Eclipse IDE"]
    InstallEclipse --> OpenEclipse["Launch Eclipse"]
    OpenEclipse --> HelpMenu["Help > Install New Software"]
    HelpMenu --> AddRepo["Add GhidraDev Update Site"]
    AddRepo --> InstallGhidraDev["Install GhidraDev Extension"]
    InstallGhidraDev --> RestartEclipse["Restart Eclipse"]
    RestartEclipse --> Ready["Eclipse Ready for Ghidra Development"]
    
    style InstallGhidraDev fill:#e1f5ff
    style Ready fill:#c8e6c9
```

**Installing GhidraDev Extension**

1. In Eclipse, navigate to **Help > Install New Software**
2. Click "Add" to add a new software repository
3. Add the GhidraDev update site URL
4. Select the GhidraDev extension from the list
5. Complete the installation wizard
6. Restart Eclipse when prompted

**Sources:** [README.md:35]()

### Cloning the Repository

Clone the NTRGhidra repository from GitHub:

```bash
git clone https://github.com/pedro-javierf/NTRGhidra.git
cd NTRGhidra
```

The repository contains an Eclipse project configuration that can be imported directly.

**Sources:** [README.md:36]()

### Opening the Project in Eclipse

```mermaid
flowchart LR
    Clone["Cloned Repository"] --> FileMenu["File > Open Projects from File System"]
    FileMenu --> SelectDir["Select NTRGhidra Directory"]
    SelectDir --> Import["Import as Eclipse Project"]
    Import --> ProjectLoaded["Project Loaded in Eclipse"]
    ProjectLoaded --> LinkCheck{GhidraDev<br/>Linked?}
    LinkCheck -->|No| ReLink["Right-click Project<br/>GhidraDev > Link Ghidra..."]
    LinkCheck -->|Yes| Ready["Project Ready"]
    ReLink --> SelectGhidra["Select Ghidra Installation Directory"]
    SelectGhidra --> Ready
    
    style ProjectLoaded fill:#e1f5ff
    style Ready fill:#c8e6c9
```

**Import Steps:**

1. In Eclipse, select **File > Open Projects from File System**
2. Click "Directory" and browse to the cloned `NTRGhidra` folder
3. Click "Finish" to import the project

The project includes Eclipse metadata files (`.project`, `.classpath`) which are ignored by Git as specified in [.gitignore:14-16]().

**Sources:** [README.md:37](), [.gitignore:14-16]()

### Linking Ghidra to the Project

After importing, you may need to link your Ghidra installation:

1. Right-click the `NTRGhidra` project in Eclipse
2. Navigate to **GhidraDev > Link Ghidra...**
3. Browse to your Ghidra installation directory
4. Click "OK" to establish the link

This step configures Eclipse to use the correct Ghidra API libraries and enables the GhidraDev export functionality.

**Sources:** [README.md:38]()

---

## Building Locally

NTRGhidra can be built using either Eclipse (via GhidraDev) or Gradle. Both methods produce a `.zip` file containing the extension.

```mermaid
flowchart TB
    subgraph "Eclipse Build Path"
        EclipseStart["Eclipse IDE"] --> FileExport["File > Export"]
        FileExport --> GhidraExport["Ghidra > Ghidra Module Extension"]
        GhidraExport --> SelectOptions["Configure Export Options"]
        SelectOptions --> EclipseBuild["Build via GhidraDev"]
        EclipseBuild --> EclipseOutput["dist/ghidra_*_NTRGhidra.zip"]
    end
    
    subgraph "Gradle Build Path"
        GradleStart["Command Line"] --> GradleWrapper["./gradlew or gradle"]
        GradleWrapper --> GradleBuild["Execute Gradle Tasks"]
        GradleBuild --> GradleOutput["dist/ghidra_*_NTRGhidra.zip"]
    end
    
    EclipseOutput --> Artifact["Extension Artifact"]
    GradleOutput --> Artifact
    Artifact --> Install["Install in Ghidra"]
    
    style EclipseBuild fill:#e1f5ff
    style GradleBuild fill:#e1f5ff
    style Artifact fill:#c8e6c9
```

### Building with Eclipse (GhidraDev)

The Eclipse build method uses the GhidraDev plugin to package the extension:

1. In Eclipse, select **File > Export**
2. Expand "Ghidra" and select **Ghidra Module Extension**
3. Select the `NTRGhidra` project
4. Choose build method:
   - **Local Gradle Installation**: Use system-installed Gradle
   - **Online Build System**: Use Gradle wrapper
5. Click "Finish" to build

The built extension will be placed in the `dist/` directory (which is ignored by Git as specified in [.gitignore:11]()).

**Sources:** [README.md:39](), [.gitignore:11]()

### Building with Gradle

Gradle provides a command-line build alternative. The repository includes the Gradle wrapper for consistent builds:

**On Linux/macOS:**
```bash
./gradlew
```

**On Windows:**
```cmd
gradlew.bat
```

The wrapper scripts ([gradlew:1-252](), [gradlew.bat:1-95]()) automatically download and use the correct Gradle version specified in [gradle/wrapper/gradle-wrapper.properties:3](). The wrapper JAR is included in [gradle/wrapper/gradle-wrapper.jar]().

**Build Output:**
- Extension archive: `dist/ghidra_*_NTRGhidra.zip`
- Temporary build files: `build/` (ignored by [.gitignore:5]())
- Gradle cache: `.gradle/` (ignored by [.gitignore:2]())
- Compiled classes: `bin/` (ignored by [.gitignore:8]())

**Sources:** [README.md:39](), [gradlew:1-252](), [gradlew.bat:1-95](), [gradle/wrapper/gradle-wrapper.properties:1-8](), [.gitignore:2-11]()

---

## CI/CD Pipeline

NTRGhidra uses GitHub Actions for automated building and distribution. The workflow is defined in [.github/workflows/build_ntrghidra.yml]().

### GitHub Actions Workflow Architecture

```mermaid
flowchart TB
    subgraph "Trigger Events"
        PushEvent["Push to Any Branch"] --> Workflow
        ReleaseEvent["Release Created"] --> Workflow
    end
    
    subgraph "Workflow: build_ntrghidra.yml"
        Workflow["GitHub Actions Runner<br/>ubuntu-latest"] --> Checkout["Checkout Repository<br/>actions/checkout@v4"]
        Checkout --> SetupJDK["Setup JDK<br/>actions/setup-java@v4<br/>Version: vars.JDK_VERSION<br/>Distribution: temurin"]
        SetupJDK --> SetupGradle["Setup Gradle<br/>gradle/actions/setup-gradle@v4<br/>Version: env.GRADLE_VERSION"]
        SetupGradle --> SetupGhidra["Setup Ghidra<br/>antoniovazquezblanco/setup-ghidra@v2.0.19<br/>Version: vars.GHIDRA_BUILD_VERSION"]
        SetupGhidra --> Build["Execute: gradle"]
        Build --> BuildOutput["dist/ghidra_*_NTRGhidra.zip"]
        BuildOutput --> UploadArtifact["Upload Build Artifacts<br/>actions/upload-artifact@v4<br/>Name: NTRGhidra-build"]
        
        BuildOutput --> ReleaseCheck{Release Event?}
        ReleaseCheck -->|Yes| UploadRelease["Upload to Release<br/>shogo82148/actions-upload-release-asset@v1<br/>Asset: NTRGhidra.zip"]
        ReleaseCheck -->|No| End["Workflow Complete"]
        UploadRelease --> End
    end
    
    subgraph "Artifact Storage"
        UploadArtifact --> TempArtifacts["GitHub Actions Artifacts<br/>Temporary Storage"]
        UploadRelease --> PermanentRelease["GitHub Releases<br/>Permanent Download"]
    end
    
    style Build fill:#e1f5ff
    style BuildOutput fill:#c8e6c9
    style UploadRelease fill:#ffccbc
```

### Workflow Configuration

The workflow is triggered on two events as defined in [.github/workflows/build_ntrghidra.yml:3-9]():

| Event Type | Trigger Condition | Artifact Destination |
|------------|-------------------|----------------------|
| **Push** | Any commit to any branch | GitHub Actions Artifacts (temporary) |
| **Release** | Release created on GitHub | GitHub Actions Artifacts + GitHub Releases (permanent) |

**Permissions:** The workflow requires `contents: write` and `packages: write` permissions [.github/workflows/build_ntrghidra.yml:14-16]().

**Sources:** [.github/workflows/build_ntrghidra.yml:3-16]()

### Build Steps

The automated build executes the following steps on `ubuntu-latest`:

**1. Checkout Repository** [.github/workflows/build_ntrghidra.yml:18-19]()
```yaml
uses: actions/checkout@v4
```

**2. Setup JDK** [.github/workflows/build_ntrghidra.yml:21-27]()
```yaml
uses: actions/setup-java@v4
with:
  java-version: ${{ vars.JDK_VERSION }}
  distribution: 'temurin'
```
The JDK version is configured via GitHub repository variable `vars.JDK_VERSION`.

**3. Setup Gradle** [.github/workflows/build_ntrghidra.yml:29-32]()
```yaml
uses: gradle/actions/setup-gradle@v4
with:
  gradle-version: ${{ env.GRADLE_VERSION }}
```
The Gradle version is configured via environment variable `env.GRADLE_VERSION`.

**4. Setup Ghidra** [.github/workflows/build_ntrghidra.yml:34-37]()
```yaml
uses: antoniovazquezblanco/setup-ghidra@v2.0.19
with:
  version: ${{ vars.GHIDRA_BUILD_VERSION }}
```
Uses a third-party action to install the target Ghidra version. The version is configured via GitHub repository variable `vars.GHIDRA_BUILD_VERSION` and must match the version specified in [README.md:6]() (currently 12.0.4).

**5. Build** [.github/workflows/build_ntrghidra.yml:39-40]()
```bash
gradle
```
Executes Gradle without arguments, using the default build task.

**Sources:** [.github/workflows/build_ntrghidra.yml:18-40]()

### Artifact Distribution

```mermaid
flowchart LR
    BuildArtifact["dist/ghidra_*_NTRGhidra.zip"] --> AlwaysUpload["Upload to GitHub Actions<br/>actions/upload-artifact@v4<br/>Name: NTRGhidra-build"]
    
    BuildArtifact --> ReleaseCheck{github.event_name<br/>== 'release'?}
    
    ReleaseCheck -->|Yes| UploadRelease["Upload to GitHub Release<br/>shogo82148/actions-upload-release-asset@v1<br/>Asset Name: NTRGhidra.zip"]
    ReleaseCheck -->|No| SkipRelease["Skip Release Upload"]
    
    AlwaysUpload --> TempStorage["GitHub Actions Artifacts<br/>Retention: 90 days<br/>Access: Repository members"]
    UploadRelease --> PermStorage["GitHub Releases<br/>Retention: Permanent<br/>Access: Public"]
    
    style BuildArtifact fill:#e1f5ff
    style TempStorage fill:#fff9c4
    style PermStorage fill:#c8e6c9
```

**Upload to GitHub Actions Artifacts** [.github/workflows/build_ntrghidra.yml:42-47]()

Every build uploads the extension to GitHub Actions Artifacts:
- **Name:** `NTRGhidra-build`
- **Path:** `dist/ghidra_*_NTRGhidra.zip`
- **Retention:** Limited (typically 90 days)
- **Access:** Available to repository collaborators via Actions tab

**Upload to GitHub Releases** [.github/workflows/build_ntrghidra.yml:49-57]()

When a release is created, the workflow additionally uploads the artifact to the release:
- **Condition:** `if: github.event_name == 'release'`
- **Asset Name:** `NTRGhidra.zip` (renamed from build output)
- **Asset Type:** `application/zip`
- **Upload URL:** Obtained from `github.event.release.upload_url`
- **Retention:** Permanent as part of the release
- **Access:** Public download from the Releases page

Users can obtain builds from either source as mentioned in [README.md:13]().

**Sources:** [.github/workflows/build_ntrghidra.yml:42-57](), [README.md:13]()

---

## Build Output Structure

After a successful build (local or CI/CD), the following artifact is produced:

```
dist/
└── ghidra_<version>_<date>_NTRGhidra.zip
```

The ZIP file contains the complete Ghidra extension with:
- Compiled Java classes
- Extension metadata (`extension.properties`, `Module.manifest`)
- Data files (labels, memory regions, etc.)
- Documentation and resources

This ZIP file can be installed in Ghidra by placing it in `GHIDRA_INSTALL_DIR/Extensions/Ghidra/` and using the extension manager as described in [README.md:14-15]().

The `dist/` directory is excluded from version control per [.gitignore:11]().

**Sources:** [README.md:13-15](), [.gitignore:11]()

---

## Version Management

Build versions are managed through GitHub repository variables and environment settings:

| Version Component | Configuration Location | Current Value (Example) |
|-------------------|------------------------|-------------------------|
| **Target Ghidra Version** | `vars.GHIDRA_BUILD_VERSION` | 12.0.4 |
| **JDK Version** | `vars.JDK_VERSION` | Platform-specific |
| **Gradle Version** | `env.GRADLE_VERSION` + [gradle/wrapper/gradle-wrapper.properties:3]() | 9.0.0 |

Repository variables (`vars.*`) must be configured in the GitHub repository settings under Settings > Secrets and variables > Actions > Variables.

The supported Ghidra version is documented in [README.md:6]().

**Sources:** [.github/workflows/build_ntrghidra.yml:24-37](), [README.md:6](), [gradle/wrapper/gradle-wrapper.properties:3]()

---

## Troubleshooting Build Issues

**Common Build Problems:**

1. **Missing GhidraDev Link**
   - Symptom: Eclipse cannot find Ghidra API classes
   - Solution: Right-click project → GhidraDev → Link Ghidra...

2. **Gradle Wrapper Permission Denied (Linux/macOS)**
   - Symptom: `./gradlew: Permission denied`
   - Solution: `chmod +x gradlew`

3. **Version Mismatch**
   - Symptom: Build fails with API compatibility errors
   - Solution: Ensure Ghidra version matches `vars.GHIDRA_BUILD_VERSION`

4. **Debuging with Eclipse**
   - Report issues at the GitHub issue tracker as noted in [README.md:29]()

For reporting build-related issues, see [Contributing](#5.3) or open an issue at the repository's issue tracker as mentioned in [README.md:48]().

**Sources:** [README.md:29](), [README.md:38](), [README.md:48]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Module.manifest](Module.manifest)
- [extension.properties](extension.properties)

</details>



This document explains the file organization, configuration files, and module structure of the NTRGhidra extension project. For information about building the project from source, see [Building from Source](#5.1). For guidelines on contributing code changes, see [Contributing](#5.3).

## Overview

NTRGhidra follows the standard Ghidra extension directory structure, with configuration files at the root level and source code organized by functional area. The project uses Gradle for build automation and includes metadata files required by Ghidra's extension system.

## Directory Structure

The project root contains the following key directories and files:

```
Root Directory Structure
├── Module.manifest          # Ghidra module manifest (required)
├── extension.properties     # Extension metadata
├── build.gradle            # Gradle build configuration
├── .gitignore              # Version control exclusions
├── src/                    # Source code directory
├── build/                  # Gradle build outputs (generated)
├── bin/                    # Compiled class files (generated)
└── dist/                   # Distribution packages (generated)
```

**Sources:** [.gitignore:1-20](), [extension.properties:1-6](), [Module.manifest:1]()

### Generated Directories

The following directories are created during the build process and excluded from version control:

| Directory | Purpose | Cleanup |
|-----------|---------|---------|
| `.gradle/` | Gradle cache and build metadata | Ignored by Git |
| `build/` | Intermediate build artifacts | Ignored by Git |
| `bin/` | Compiled Java class files | Ignored by Git |
| `dist/` | Final distribution ZIP files | Ignored by Git |
| `.settings/`, `.project`, `.classpath` | Eclipse IDE configuration | Ignored by Git |
| `.idea/`, `out/` | IntelliJ IDEA configuration | Ignored by Git |

**Sources:** [.gitignore:1-20]()

## Extension Configuration Files

### extension.properties

This file contains the core metadata for the Ghidra extension. It uses template variables that are populated during the Gradle build process.

| Property | Value | Description |
|----------|-------|-------------|
| `name` | `@extname@` | Extension name (populated by Gradle) |
| `description` | `A Nintendo DS (NTR) loader.` | Human-readable description |
| `author` | `pedro-javierf` | Extension author |
| `createdOn` | `2021` | Year of initial creation |
| `version` | `@extversion@` | Extension version (populated by Gradle) |

The `@extname@` and `@extversion@` tokens are replaced by the Gradle build process with values from the build configuration. This allows version management to be centralized in the build system.

**Sources:** [extension.properties:1-6]()

### Module.manifest

This file is required by Ghidra's module system but is currently empty for NTRGhidra. Ghidra uses this file to identify and load extension modules. While the file contains no explicit declarations, its presence signals to Ghidra that this is a valid extension module.

**Sources:** [Module.manifest:1]()

## Component Organization

The source code is organized into functional subsystems that align with the architectural layers described in [Architecture Overview](#3).

### Component-to-File Mapping

```mermaid
graph TB
    subgraph "Layer 2: Core Extension Components"
        Loader["NTRGhidraLoader<br/>(Loader entry point)"]
        Plugin["NTRGhidraPlugin<br/>(Runtime plugin)"]
    end
    
    subgraph "Layer 3: NDS Format Parsing"
        NDS["NDS<br/>(ROM parser)"]
        RomOVT["RomOVT<br/>(Overlay table entry)"]
        RomHeader["RomHeader<br/>(ROM metadata)"]
    end
    
    subgraph "Layer 4: Processor-Specific"
        ARM9["ARM9<br/>(ARM9 processor)"]
        CRT0["CRT0<br/>(Decompression runtime)"]
        ModuleParams["ModuleParams<br/>(Module metadata)"]
        AutoLoadEntry["AutoLoadEntry<br/>(Dynamic loading)"]
    end
    
    subgraph "Layer 5: Platform Knowledge"
        NDSLabels["NDSLabelList<br/>(NDS register labels)"]
        NDSRegions["NDSMemRegionList<br/>(NDS memory map)"]
        DSILabels["DSILabelList<br/>(DSi register labels)"]
        DSIRegions["DSIMemRegionList<br/>(DSi memory map)"]
    end
    
    subgraph "Layer 6: User Interface"
        Provider["NTRGhidraComponentProvider<br/>(Main UI provider)"]
        InitCmd["InitializeOverlayCmd<br/>(Background command)"]
    end
    
    subgraph "Layer 7: Utilities"
        IOUtil["IOUtil<br/>(Byte operations)"]
    end
    
    Loader --> NDS
    Loader --> NDSLabels
    Loader --> NDSRegions
    Loader --> DSILabels
    Loader --> DSIRegions
    
    Plugin --> Provider
    Plugin --> NDS
    
    Provider --> InitCmd
    
    NDS --> RomOVT
    NDS --> RomHeader
    NDS --> ARM9
    NDS --> IOUtil
    
    ARM9 --> CRT0
    ARM9 --> ModuleParams
    ARM9 --> AutoLoadEntry
    ARM9 --> IOUtil
    
    CRT0 --> ModuleParams
    CRT0 --> AutoLoadEntry
    CRT0 --> IOUtil
    
    InitCmd --> NDS
```

**Sources:** Architecture diagrams (Diagram 1, Diagram 3), extension.properties

### Subsystem Responsibilities

| Subsystem | Primary Classes | Responsibility |
|-----------|----------------|----------------|
| **Core Extension** | `NTRGhidraLoader`, `NTRGhidraPlugin` | Integration with Ghidra's loader and plugin systems |
| **NDS Format** | `NDS`, `RomOVT`, `RomHeader` | Parsing Nintendo DS ROM structure |
| **ARM Processing** | `ARM9`, `CRT0`, `ModuleParams`, `AutoLoadEntry` | ARM9 binary processing and decompression |
| **Hardware Definitions** | `NDSLabelList`, `NDSMemRegionList`, `DSILabelList`, `DSIMemRegionList` | Static definitions of hardware registers and memory maps |
| **User Interface** | `NTRGhidraComponentProvider`, `InitializeOverlayCmd` | Overlay selection dialog and background commands |
| **Utilities** | `IOUtil` | Cross-cutting helper functions |

**Sources:** Architecture diagrams (Diagram 1, Diagram 3)

## Build Configuration Flow

The following diagram shows how configuration files and build artifacts flow through the development and distribution pipeline:

```mermaid
graph LR
    subgraph "Source Files"
        ExtProps["extension.properties<br/>(metadata template)"]
        Manifest["Module.manifest<br/>(module marker)"]
        Source["Java Source Files<br/>(*.java)"]
    end
    
    subgraph "Build System"
        Gradle["Gradle Build<br/>(build.gradle)"]
        Variables["Build Variables<br/>(extname, extversion)"]
    end
    
    subgraph "Build Process"
        Compile["Compile Java<br/>(javac)"]
        ProcessProps["Process Properties<br/>(token replacement)"]
        Package["Create ZIP<br/>(ghidra_*_NTRGhidra.zip)"]
    end
    
    subgraph "Output"
        Build["build/<br/>(intermediate)"]
        Bin["bin/<br/>(classes)"]
        Dist["dist/<br/>(distribution ZIP)"]
    end
    
    ExtProps --> ProcessProps
    Variables --> ProcessProps
    
    Source --> Compile
    Compile --> Bin
    
    Manifest --> Package
    ProcessProps --> Package
    Bin --> Package
    
    Gradle --> Compile
    Gradle --> ProcessProps
    Gradle --> Package
    
    Compile --> Build
    Package --> Dist
```

**Sources:** [extension.properties:1-6](), [.gitignore:1-20](), Architecture diagrams (Diagram 6)

### Build Variable Substitution

During the build process, Gradle performs token replacement in `extension.properties`:

| Token | Replaced By | Example Value |
|-------|-------------|---------------|
| `@extname@` | Project name from build configuration | `NTRGhidra` |
| `@extversion@` | Version from build configuration or Git tag | `1.0.0` |

This substitution creates a processed `extension.properties` file in the distribution package with concrete values instead of template tokens.

**Sources:** [extension.properties:1-6]()

## Version Control Exclusions

The `.gitignore` file ensures that generated artifacts and IDE-specific files are not committed to version control:

```mermaid
graph TB
    Git["Git Version Control"]
    
    subgraph "Tracked Files"
        Source["Source Code<br/>(*.java)"]
        Config["Configuration<br/>(extension.properties, Module.manifest)"]
        Build["Build Scripts<br/>(build.gradle)"]
    end
    
    subgraph "Ignored Files"
        GradleDir["/.gradle<br/>(Gradle cache)"]
        BuildDir["/build<br/>(build artifacts)"]
        BinDir["/bin<br/>(compiled classes)"]
        DistDir["/dist<br/>(distribution ZIPs)"]
        Eclipse[".project, .classpath, .settings/<br/>(Eclipse config)"]
        IntelliJ[".idea/, out/<br/>(IntelliJ config)"]
    end
    
    Source --> Git
    Config --> Git
    Build --> Git
    
    Git -.ignores.-> GradleDir
    Git -.ignores.-> BuildDir
    Git -.ignores.-> BinDir
    Git -.ignores.-> DistDir
    Git -.ignores.-> Eclipse
    Git -.ignores.-> IntelliJ
```

**Sources:** [.gitignore:1-20]()

This exclusion pattern ensures:
- Only source files are version controlled
- Build artifacts are regenerated on each build
- IDE configurations are user-specific
- Distribution packages are created by CI/CD pipeline

## Extension Packaging

The final distribution package (`ghidra_*_NTRGhidra.zip`) contains:

| Component | Source | Purpose |
|-----------|--------|---------|
| `Module.manifest` | Root directory | Identifies the extension to Ghidra |
| `extension.properties` | Root directory (processed) | Provides metadata to Ghidra's extension manager |
| Compiled `.class` files | `bin/` directory | Extension bytecode |
| Supporting resources | `data/` or `lib/` (if present) | Additional resources or libraries |

Users install this ZIP file through Ghidra's extension management interface, which extracts it to the appropriate location and registers the extension.

**Sources:** [extension.properties:1-6](), [Module.manifest:1](), Architecture diagrams (Diagram 6)

## Development Environment Integration

The project supports multiple IDEs through their respective configuration files:

| IDE | Configuration Files | Status |
|-----|-------------------|---------|
| Eclipse | `.project`, `.classpath`, `.settings/` | Generated by GhidraDev plugin |
| IntelliJ IDEA | `.idea/`, `out/` | User-specific |

Both sets of configuration files are excluded from version control [.gitignore:14-19]() to prevent conflicts between developers using different IDE preferences.

**Sources:** [.gitignore:14-19]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/custom.md](.github/ISSUE_TEMPLATE/custom.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [README.md](README.md)

</details>



This page provides guidance for contributing to the NTRGhidra project. It covers the fork-and-pull-request workflow, issue reporting procedures, and issue template usage. For information about building the project from source, see [Building from Source](#5.1). For details on the codebase organization, see [Project Structure](#5.2).

---

## Overview

NTRGhidra accepts contributions in several forms: code improvements via pull requests, issue reports for bugs and feature requests, documentation enhancements, and community support through issue resolution. The project is actively seeking maintainers and contributors to help administer and develop the extension.

**Sources:** [README.md:45-54]()

---

## Contribution Workflow

### Fork and Pull Request Process

The standard GitHub fork-and-pull-request workflow applies to code contributions:

```mermaid
flowchart TD
    Upstream["pedro-javierf/NTRGhidra<br/>(Upstream Repository)"]
    Fork["yourusername/NTRGhidra<br/>(Forked Repository)"]
    Local["Local Clone"]
    
    Upstream -->|"1. Fork"| Fork
    Fork -->|"2. Clone"| Local
    
    Local -->|"3. Create branch"| Branch["feature/bug-fix branch"]
    Branch -->|"4. Commit changes"| Commits["Local commits"]
    Commits -->|"5. Push to fork"| Fork
    
    Fork -->|"6. Create Pull Request"| PR["Pull Request"]
    PR -->|"7. Review"| Review{Review Process}
    
    Review -->|"Changes requested"| Branch
    Review -->|"Approved"| Merge["Merge to main"]
    Merge --> Upstream
```

**Workflow Steps:**

1. **Fork:** Navigate to `https://github.com/pedro-javierf/NTRGhidra` and fork the repository to your account
2. **Clone:** Clone your fork locally: `git clone https://github.com/yourusername/NTRGhidra.git`
3. **Branch:** Create a feature branch: `git checkout -b feature/your-feature-name`
4. **Develop:** Make changes following the project structure documented in [Project Structure](#5.2)
5. **Commit:** Commit changes with descriptive messages
6. **Push:** Push branch to your fork: `git push origin feature/your-feature-name`
7. **Pull Request:** Open a pull request from your fork to `pedro-javierf/NTRGhidra:main`

**Sources:** [README.md:45-46]()

---

## Issue Reporting

### Issue Types and Templates

The repository provides three structured issue templates located in `.github/ISSUE_TEMPLATE/`:

| Template File | Purpose | Use Case |
|--------------|---------|----------|
| `bug_report.md` | Report defects or errors | Code crashes, incorrect behavior, unexpected exceptions |
| `feature_request.md` | Suggest enhancements | New functionality, improvements to existing features |
| `custom.md` | Other issue types | Documentation requests, questions, discussions |

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-34](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21](), [.github/ISSUE_TEMPLATE/custom.md:1-11]()

---

### Issue Creation Workflow

```mermaid
flowchart LR
    Start["Navigate to Issues"]
    Start -->|"Click 'New Issue'"| Template{Select Template}
    
    Template -->|"Bug"| BugTemplate["bug_report.md"]
    Template -->|"Feature"| FeatureTemplate["feature_request.md"]
    Template -->|"Other"| CustomTemplate["custom.md"]
    
    BugTemplate --> BugFill["Fill Bug Report Fields"]
    FeatureTemplate --> FeatureFill["Fill Feature Request Fields"]
    CustomTemplate --> CustomFill["Describe Issue"]
    
    BugFill --> Submit["Submit Issue"]
    FeatureFill --> Submit
    CustomFill --> Submit
    
    Submit --> Triage["Maintainer Triage"]
    Triage --> Labels["Apply Labels"]
    Triage --> Assign["Assign to Milestone/Project"]
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-9](), [.github/ISSUE_TEMPLATE/feature_request.md:1-9](), [.github/ISSUE_TEMPLATE/custom.md:1-9]()

---

## Bug Report Template

The bug report template is structured to gather comprehensive information for debugging:

### Required Fields

| Field | Description | Example |
|-------|-------------|---------|
| **Describe the bug** | Clear, concise description of the issue | "ARM9 decompression fails on compressed ROMs" |
| **To Reproduce** | Step-by-step reproduction instructions | "1. Load ROM X\n2. Select ARM9\n3. See error" |
| **Expected behavior** | What should happen instead | "ARM9 should decompress successfully" |
| **Screenshots** | Visual evidence (if applicable) | Attach exception trace, memory view |

### Environmental Information

| Field | Description | Example Values |
|-------|-------------|----------------|
| **OS** | Operating system | Windows 10, Ubuntu 22.04, macOS Monterey |
| **Ghidra Version** | Ghidra release number | 9.2, 10.3, 11.0, 12.0.4 |
| **File being analysed** | Specific ROM or file type | Pokémon Diamond, Mario Kart, Homebrew demo |

### Optional Context

Additional information not covered by standard fields, such as:
- Related stack traces from [README.md:29](): "If you notice any exception while debugging with Eclipse, please create an issue"
- Overlay loading state (if using `NTRGhidraPlugin`)
- Custom Ghidra configurations

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:10-34]()

---

## Feature Request Template

The feature request template follows a problem-solution format:

### Template Structure

| Section | Purpose | Guidance |
|---------|---------|----------|
| **Is your feature request related to a problem?** | Describe the pain point | "I'm always frustrated when overlays must be selected at import time" |
| **Describe the solution you'd like** | Propose the desired outcome | "Add ability to load/unload overlays dynamically after import" |
| **Describe alternatives you've considered** | Show you've explored options | "Considered re-importing ROM, but this loses analysis state" |
| **Additional context** | Supporting details | Screenshots of desired UI, links to similar features |

### Example Use Cases

Common feature request categories:
- **NDS Format Support:** DSi-specific features, TWL mode handling
- **Loader Enhancements:** Auto-detection improvements, additional processor support
- **Plugin Features:** UI improvements for `NTRGhidraComponentProvider`, batch overlay operations
- **Analysis Tools:** Integration with Function ID database, auto-labeling improvements
- **Documentation:** Wiki page requests, tutorial additions

**Sources:** [.github/ISSUE_TEMPLATE/feature_request.md:10-21]()

---

## Contributing Code

### Development Setup

Before contributing code, complete the development environment setup described in [Building from Source](#5.1):

1. Install Ghidra (version matching `GHIDRA_BUILD_VERSION` from CI/CD)
2. Install Eclipse IDE with GhidraDev extension
3. Clone repository and link to Ghidra installation
4. Verify build completes successfully

**Sources:** [README.md:27-40]()

### Code Contribution Areas

```mermaid
graph TB
    Contributions["Code Contribution Areas"]
    
    Contributions --> Loader["NTRGhidraLoader<br/>src/main/java/.../NTRGhidraLoader.java"]
    Contributions --> Plugin["NTRGhidraPlugin<br/>src/main/java/.../NTRGhidraPlugin.java"]
    Contributions --> Format["NDS Format Parsing<br/>NDS.java, RomOVT.java, RomHeader.java"]
    Contributions --> ARM["ARM Processing<br/>ARM9.java, CRT0.java"]
    Contributions --> Labels["Platform Definitions<br/>NDSLabelList.java, NDSMemRegionList.java"]
    Contributions --> UI["User Interface<br/>NTRGhidraComponentProvider.java"]
    
    Loader --> LoaderTasks["- Load spec detection<br/>- Memory block creation<br/>- FidDb integration"]
    Plugin --> PluginTasks["- Overlay validation<br/>- ROM checksum verification<br/>- Background commands"]
    Format --> FormatTasks["- Header parsing<br/>- FAT/OVT handling<br/>- Binary extraction"]
    ARM --> ARMTasks["- Decompression algorithms<br/>- Module parameter parsing<br/>- AutoLoad entry discovery"]
    Labels --> LabelTasks["- Register addresses<br/>- Memory region definitions<br/>- DSi enhancements"]
    UI --> UITasks["- Dialog improvements<br/>- Component provider features<br/>- User feedback"]
```

**Sources:** [README.md:45-48]()

---

## Solving Existing Issues

The project maintains an issue tracker at `https://github.com/pedro-javierf/NTRGhidra/issues` where community members can find problems to solve:

### Issue Discovery

1. **Browse Issues:** Filter by label (e.g., `bug`, `enhancement`, `documentation`)
2. **Check Project Board:** View organized tasks at `https://github.com/pedro-javierf/NTRGhidra/projects/1`
3. **Claim Issue:** Comment on issue to indicate you're working on it
4. **Reference in PR:** Link pull request to issue using `Fixes #123` or `Closes #123`

### Priority Areas

Issues marked with specific labels indicate priority:
- `bug`: Defects affecting functionality (see [README.md:8]() for bug count badge)
- Critical bugs affecting ARM9 decompression or overlay loading
- Documentation gaps identified by users

**Sources:** [README.md:48](), [README.md:57]()

---

## Becoming a Maintainer

The project actively seeks maintainers and contributors for ongoing development:

### Current Status

As stated in [README.md:51-54]():

> This project is looking for maintainers and contributors --> If you'd like to join this effort
> and contribute or administer the project in any way, please open an issue to get in touch. Thank you!

### Application Process

1. **Demonstrate Contribution:** Make successful pull requests or solve multiple issues
2. **Open Issue:** Create an issue expressing interest in maintainer role
3. **Describe Expertise:** Specify areas where you can contribute:
   - Ghidra extension development
   - Nintendo DS architecture knowledge
   - ARM assembly/reverse engineering
   - Java development
   - Documentation writing
   - Community management

### Maintainer Responsibilities

Potential areas of responsibility include:
- **Code Review:** Review and merge pull requests
- **Issue Triage:** Label, prioritize, and assign issues
- **Release Management:** Coordinate versioning and release artifacts via GitHub Actions
- **Documentation:** Maintain wiki and README
- **Community Support:** Respond to questions and guide contributors

**Sources:** [README.md:51-54]()

---

## Community Support

Non-code contributions are equally valuable:

### Support Activities

| Activity | Description | Impact |
|----------|-------------|--------|
| **Star the Project** | GitHub star for visibility | Increases project discoverability [README.md:49]() |
| **Answer Questions** | Help other users in issues | Reduces maintainer burden |
| **Test Pre-releases** | Validate builds from GitHub Actions | Catch bugs before release |
| **Share Knowledge** | Write tutorials, blog posts | Expand user base |
| **Improve Documentation** | Submit documentation PRs | Lower barrier to entry |

**Sources:** [README.md:49]()

---

## Contribution Checklist

Before submitting a contribution:

- [ ] Code changes build successfully using Gradle (see [Building from Source](#5.1))
- [ ] Changes follow existing code patterns in [Project Structure](#5.2)
- [ ] Issue is referenced in PR description (if applicable)
- [ ] Changes tested with actual NDS ROM files (ARM7 and ARM9 variants)
- [ ] Documentation updated if adding new features
- [ ] No exceptions occur during Eclipse debugging [README.md:29]()
- [ ] Commit messages clearly describe changes

**Sources:** [README.md:27-48]()

---

# Page: Advanced Topics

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

# Page: Function Identification Database

# Function Identification Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fidb/README.md](fidb/README.md)

</details>



## Purpose and Scope

The Function Identification Database (fidDb) system provides fingerprint-based identification of Nintendo DS SDK library functions within analyzed ROM binaries. This feature enables automatic recognition and naming of standard library functions compiled into commercial games, significantly accelerating reverse engineering efforts. The database currently focuses on NitroSDK functions, which were the official Nintendo development libraries used for DS game development.

For information about loading NDS ROMs and initial program setup, see [Loading NDS ROMs](#2.2). For details about the loader architecture that integrates with the Function ID system, see [Loader System](#3.1).

**Sources:** [fidb/README.md:1-7](), [README.md:77]()

---

## Overview

The Function ID database operates by storing cryptographic hashes of known library functions compiled with specific SDK versions and compiler settings. When Ghidra analyzes a program, it can compute hashes of discovered functions and match them against the database to identify standard library routines. This process automatically assigns meaningful names to functions that would otherwise appear as anonymous subroutines.

```mermaid
graph TB
    subgraph "NTRGhidra Distribution"
        FidDB["fidb/ Directory<br/>Function ID Databases"]
        NitroSDK["nitrosdk3.0.0.fidb<br/>NitroSDK 3.0.0 Signatures"]
    end
    
    subgraph "Ghidra Analysis Engine"
        FIDSystem["Ghidra Function ID System<br/>Hash Computation & Matching"]
        Analyzer["Auto Analysis Pipeline"]
    end
    
    subgraph "User Program"
        ROM["Loaded NDS ROM"]
        Functions["Discovered Functions"]
        UnknownFunc["FUN_02000000<br/>Unknown Function"]
        IdentifiedFunc["FS_OpenFile<br/>Identified Function"]
    end
    
    FidDB --> NitroSDK
    NitroSDK --> FIDSystem
    
    Loader["NTRGhidraLoader"] --> ROM
    ROM --> Analyzer
    Analyzer --> Functions
    
    Functions --> UnknownFunc
    FIDSystem --> IdentifiedFunc
    UnknownFunc -.hash match.-> FIDSystem
    
    style NitroSDK fill:#e1f5ff
    style IdentifiedFunc fill:#c8e6c9
```

**Diagram: Function ID Database Integration Flow**

The loader creates the initial program structure, the analysis pipeline discovers functions within the loaded binary, and the Function ID system matches function hashes against the database to provide automatic identification.

**Sources:** [fidb/README.md:1-7](), Diagram 1, Diagram 3

---

## Database Files

NTRGhidra includes Function ID databases in the `fidb/` directory within the extension distribution. These databases use Ghidra's `.fidb` file format, which stores function signatures organized by instruction set architecture.

| Database File | SDK Version | Target Architecture | Status |
|---------------|-------------|---------------------|--------|
| `nitrosdk3.0.0.fidb` | NitroSDK 3.0.0 | ARM (32-bit) | Active |

The databases are automatically discovered by Ghidra when the extension is installed and become available during program analysis.

**Sources:** [fidb/README.md:5-7]()

---

## NitroSDK Support

### NitroSDK 3.0.0 Database

The `nitrosdk3.0.0.fidb` database contains function signatures extracted from commercial Nintendo DS games compiled with **NitroSDK version 3.0.0**. This SDK version was widely used during the DS platform's commercial lifecycle and represents a significant portion of released titles.

#### Version Compatibility

While the database specifically targets NitroSDK 3.0.0, it exhibits partial compatibility with functions from newer SDK versions:

- **Unchanged Functions**: Library functions that remained stable across SDK versions can be identified successfully
- **Modified Functions**: Functions with implementation changes between versions may fail to match
- **New Functions**: Functions introduced in later SDK versions are not present in this database

The cross-version identification capability is particularly useful for identifying stable core functions such as filesystem operations, memory management, and initialization routines that rarely changed between SDK releases.

**Sources:** [fidb/README.md:5-7]()

---

## Supported Functions and Libraries

The NitroSDK 3.0.0 database currently focuses on **ARM instruction set** functions. THUMB mode functions are not yet supported.

### ARM Function Coverage

The database provides comprehensive coverage of the following NitroSDK modules:

| Module Category | Module Name | Description |
|-----------------|-------------|-------------|
| **Runtime** | `crt0` | C runtime initialization and startup code |
| **Filesystem** | `filesystem archive` | Archive file format handling |
| **Filesystem** | `filesystem command` | Filesystem command interface |
| **Filesystem** | `filesystem file` | File I/O operations |
| **Filesystem** | `filesystem memory` | Memory-based filesystem operations |
| **Filesystem** | `filesystem overlay` | Overlay loading and management |
| **Filesystem** | `filesystem rom` | ROM filesystem access |

```mermaid
graph LR
    subgraph "ARM Function Coverage"
        CRT0["crt0<br/>Runtime Init"]
        
        subgraph "Filesystem Subsystem"
            FSArchive["filesystem archive<br/>Archive Handling"]
            FSCommand["filesystem command<br/>Command Interface"]
            FSFile["filesystem file<br/>File I/O"]
            FSMemory["filesystem memory<br/>Memory FS"]
            FSOverlay["filesystem overlay<br/>Overlay Loading"]
            FSRom["filesystem rom<br/>ROM Access"]
        end
    end
    
    subgraph "THUMB Function Coverage"
        ThumbUnsupported["Not Yet Supported"]
    end
    
    style CRT0 fill:#c8e6c9
    style FSArchive fill:#c8e6c9
    style FSCommand fill:#c8e6c9
    style FSFile fill:#c8e6c9
    style FSMemory fill:#c8e6c9
    style FSOverlay fill:#c8e6c9
    style FSRom fill:#c8e6c9
    style ThumbUnsupported fill:#ffccbc
```

**Diagram: Function ID Database Coverage by Module**

The coverage focuses on runtime initialization (`crt0`) and comprehensive filesystem operations, which are fundamental to most DS applications. The `crt0` module is particularly important as it relates to the decompression and initialization logic documented in [CRT0 and Decompression](#3.4).

**Sources:** [fidb/README.md:9-24]()

---

## Integration with Ghidra

### Function ID System Architecture

NTRGhidra's fidDb integrates with Ghidra's built-in Function ID analysis system. The integration occurs automatically during the standard analysis pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Loader as NTRGhidraLoader
    participant Program as Ghidra Program
    participant AutoAnalysis as Auto Analysis Manager
    participant FunctionID as Function ID Analyzer
    participant FidDB as nitrosdk3.0.0.fidb
    
    User->>Loader: Import NDS ROM
    Loader->>Program: Create program structure
    Loader->>Program: Load ARM9/ARM7 executable
    
    User->>AutoAnalysis: Trigger analysis
    AutoAnalysis->>AutoAnalysis: Disassembly
    AutoAnalysis->>AutoAnalysis: Function discovery
    
    AutoAnalysis->>FunctionID: Run Function ID analysis
    
    loop For each discovered function
        FunctionID->>FunctionID: Compute function hash
        FunctionID->>FidDB: Query hash
        
        alt Hash match found
            FidDB-->>FunctionID: Return function name
            FunctionID->>Program: Apply identified name
        else No match
            FunctionID->>Program: Keep default name (FUN_*)
        end
    end
    
    FunctionID-->>AutoAnalysis: Analysis complete
    AutoAnalysis-->>User: Show identified functions
```

**Diagram: Function ID Analysis Sequence**

The Function ID analysis runs as part of Ghidra's automatic analysis after the initial program structure is created by the loader. This is a passive system—the loader does not directly interact with the Function ID database.

**Sources:** Diagram 1, Diagram 3, [fidb/README.md:1-7]()

### Database Location

Ghidra discovers Function ID databases through several search paths:

1. **Extension databases**: `GHIDRA_INSTALL_DIR/Extensions/Ghidra/NTRGhidra/fidb/`
2. **User databases**: `~/.ghidra/.ghidra_<version>/FunctionID/`
3. **Project databases**: `<project_directory>/FunctionID/`

The NTRGhidra extension places its databases in the first location, making them available to all projects automatically.

**Sources:** [fidb/README.md:1-7]()

---

## Using the Function ID Database

### Automatic Analysis

The Function ID database is applied automatically when Ghidra's auto-analysis is enabled:

1. **Import ROM**: Load an NDS ROM using NTRGhidraLoader (see [Loading NDS ROMs](#2.2))
2. **Auto-Analysis**: Ghidra prompts for analysis after import—select **Yes**
3. **Wait for Completion**: The analysis pipeline runs, including Function ID matching
4. **Review Results**: Identified functions appear with SDK-standard names instead of generic `FUN_*` labels

### Manual Analysis

If auto-analysis was skipped or the database was added after initial analysis:

1. Navigate to **Analysis → Auto Analyze** in the Code Browser
2. In the analysis options dialog, ensure **Function ID** is checked
3. Click **Analyze** to run the analysis
4. Function ID matching will process all discovered functions

### Verification

To verify which functions were successfully identified:

1. Open the **Functions** window (**Window → Functions**)
2. Sort by **Function Name**
3. SDK functions will have meaningful names (e.g., `FS_OpenFile`, `FS_CloseFile`)
4. Unidentified functions retain generic names (e.g., `FUN_02000100`)

**Sources:** [fidb/README.md:1-7]()

---

## Limitations and Future Directions

### Current Limitations

| Limitation | Impact | Workaround |
|------------|--------|------------|
| **THUMB mode unsupported** | Functions compiled in THUMB mode cannot be identified | Manual analysis required |
| **Single SDK version** | Only NitroSDK 3.0.0 signatures available | Limited coverage for games using other SDK versions |
| **ARM-only coverage** | Only ARM instruction set supported | THUMB functions require manual naming |
| **Module subset** | Only runtime and filesystem modules included | Other SDK modules (graphics, sound, network) not covered |

### Architecture Considerations

The Function ID system operates on function hashes, which are sensitive to:

- **Compiler optimization levels**: Different optimization settings produce different code patterns
- **Compiler versions**: SDK compiler updates may alter code generation
- **Link-time optimizations**: Function inlining and other transformations affect signatures

Functions that have been modified by game developers (even slightly) will not match database signatures and must be analyzed manually.

### Future Expansion Possibilities

Potential areas for database expansion include:

- **Additional SDK versions**: NitroSDK 3.1.x, 4.x, 5.x
- **THUMB mode signatures**: Support for THUMB-compiled library functions
- **Additional modules**: Graphics (`GX`), sound (`SND`), network (`WM`, `WCM`), math (`MTX`, `VEC`)
- **TWL/DSi SDK**: Function signatures from DSi-enhanced SDK libraries

**Sources:** [fidb/README.md:9-24]()

---

## Relationship to Other Components

The Function ID database complements several other NTRGhidra features:

- **[CRT0 and Decompression](#3.4)**: Many `crt0` module functions are included in the database, helping identify initialization sequences
- **[ARM9 Processing](#3.3)**: Function ID helps identify module parameter structures and auto-load entry handling code
- **[NDS ROM Format](#3.2)**: Filesystem-related functions aid in understanding overlay loading and FAT parsing logic

The database provides names for library functions, while other components provide structural understanding of the ROM format and execution environment. Together, they create a comprehensive analysis foundation for Nintendo DS reverse engineering.

**Sources:** [fidb/README.md:1-24](), Diagram 1, Diagram 3

---

# Page: Utility Classes

# Utility Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/CRT0.java](src/main/java/ntrghidra/CRT0.java)
- [src/main/java/ntrghidra/IOUtil.java](src/main/java/ntrghidra/IOUtil.java)

</details>



This document covers the utility classes in NTRGhidra that provide low-level helper functions and supporting data structures. These classes operate at the foundational layer of the codebase, offering byte manipulation operations and data containers used throughout the ROM parsing and processing pipelines.

For information about higher-level ROM format parsing, see [NDS ROM Format](#3.2). For decompression algorithms that use these utilities, see [CRT0 and Decompression](#3.4).

## Overview

NTRGhidra includes two categories of utility components:

1. **IOUtil**: A static utility class providing byte-level read/write operations for multi-byte integers in both little-endian and big-endian formats
2. **CRT0 Nested Classes**: Data structure classes (`ModuleParams` and `AutoLoadEntry`) that encapsulate Nintendo DS module metadata

These utilities form Layer 7 in the system architecture and are consumed by the NDS parser, ARM9 processor, and CRT0 decompression modules.

**Sources**: [src/main/java/ntrghidra/IOUtil.java:1-53](), [src/main/java/ntrghidra/CRT0.java:1-135]()

## IOUtil: Byte Manipulation Operations

### Purpose and Design

The `IOUtil` class provides static methods for reading and writing multi-byte integer values from byte arrays. Nintendo DS ROM files use little-endian byte ordering throughout their structure, though some fields may be big-endian. `IOUtil` abstracts these operations to ensure correct byte ordering and type conversions.

**Key Design Characteristics**:
- All methods are static (no instantiation required)
- Uses Java's `ByteBuffer` API for reliable endianness handling
- Handles signed/unsigned integer conversions
- Provides both read and write operations

### IOUtil Method Reference

The following table documents all methods provided by `IOUtil`:

| Method | Return Type | Parameters | Purpose | Endianness |
|--------|-------------|------------|---------|------------|
| `ReadU32LE` | `Integer` | `byte[] Data, int Offset` | Read 32-bit unsigned integer | Little-Endian |
| `ReadU32BE` | `int` | `byte[] Data, int Offset` | Read 32-bit unsigned integer | Big-Endian |
| `WriteU32LE` | `void` | `byte[] Data, int Offset, int Value` | Write 32-bit integer | Little-Endian |
| `ReadU16BE` | `short` | `byte[] Data, int Offset` | Read 16-bit unsigned integer | Big-Endian |
| `WriteU16LE` | `void` | `byte[] Data, int Offset, short Value` | Write 16-bit integer | Little-Endian |

**Sources**: [src/main/java/ntrghidra/IOUtil.java:16-52]()

### IOUtil Method Implementation Details

```mermaid
classDiagram
    class IOUtil {
        <<utility>>
        +ReadU32LE(byte[] Data, int Offset) Integer
        +ReadU32BE(byte[] Data, int Offset) int
        +WriteU32LE(byte[] Data, int Offset, int Value) void
        +ReadU16BE(byte[] Data, int Offset) short
        +WriteU16LE(byte[] Data, int Offset, short Value) void
    }
    
    class ByteBuffer {
        <<Java NIO>>
        +wrap(byte[] array) ByteBuffer
        +order(ByteOrder order) ByteBuffer
        +getInt(int index) int
    }
    
    class ByteOrder {
        <<Java NIO>>
        LITTLE_ENDIAN
        BIG_ENDIAN
    }
    
    IOUtil ..> ByteBuffer : uses
    IOUtil ..> ByteOrder : uses
    
    note for IOUtil "Static utility methods only\nNo instance state\nThread-safe operations"
```

**IOUtil Class Diagram**: Shows the static methods of `IOUtil` and its dependency on Java NIO classes for endianness handling.

**Sources**: [src/main/java/ntrghidra/IOUtil.java:13-24](), [src/main/java/ntrghidra/IOUtil.java:28-50]()

#### ReadU32LE Implementation

The `ReadU32LE` method [src/main/java/ntrghidra/IOUtil.java:20-26]() is the most commonly used operation throughout NTRGhidra. It uses `ByteBuffer` to ensure correct little-endian interpretation:

```
1. Wrap the byte array in a ByteBuffer
2. Set byte order to LITTLE_ENDIAN
3. Extract integer at specified offset
4. Return as Integer object
```

The commented-out line at [src/main/java/ntrghidra/IOUtil.java:25]() shows an alternative bit-manipulation implementation, but the `ByteBuffer` approach is preferred for reliability.

**Sources**: [src/main/java/ntrghidra/IOUtil.java:20-26]()

#### WriteU32LE Implementation

The `WriteU32LE` method [src/main/java/ntrghidra/IOUtil.java:33-39]() performs byte-level writes with explicit bit masking:

```
Data[Offset]     = least significant byte (bits 0-7)
Data[Offset + 1] = bits 8-15
Data[Offset + 2] = bits 16-23
Data[Offset + 3] = most significant byte (bits 24-31)
```

Each byte is masked with `0xFF` to ensure only 8 bits are written, with appropriate right-shifts to extract the correct byte from the 32-bit value.

**Sources**: [src/main/java/ntrghidra/IOUtil.java:33-39]()

### IOUtil Usage Patterns Across NTRGhidra

```mermaid
graph TB
    IOUtil["IOUtil<br/>(Static Utility)"]
    
    subgraph "Layer 3: NDS Format"
        NDS["NDS.java"]
        RomHeader["RomHeader"]
        RomOVT["RomOVT"]
    end
    
    subgraph "Layer 4: ARM9 Processing"
        ARM9["ARM9.java"]
        CRT0["CRT0.java"]
        ModuleParams["ModuleParams"]
        AutoLoadEntry["AutoLoadEntry"]
    end
    
    subgraph "Layer 5: Platform Knowledge"
        NDSLabelList["NDSLabelList.java"]
        NDSMemRegionList["NDSMemRegionList.java"]
    end
    
    NDS --> IOUtil
    RomHeader --> IOUtil
    RomOVT --> IOUtil
    ARM9 --> IOUtil
    CRT0 --> IOUtil
    ModuleParams --> IOUtil
    AutoLoadEntry --> IOUtil
    NDSLabelList -.-> IOUtil
    NDSMemRegionList -.-> IOUtil
    
    IOUtil -.provides.-> ReadU32LE["ReadU32LE()"]
    IOUtil -.provides.-> WriteU32LE["WriteU32LE()"]
    IOUtil -.provides.-> ReadU16BE["ReadU16BE()"]
    
    note1["Primary consumers:<br/>ROM parsing and<br/>ARM9 processing"]
    note2["Most common operation:<br/>ReadU32LE for<br/>header fields"]
```

**IOUtil Usage Diagram**: Shows which modules depend on `IOUtil` methods. The NDS parser and ARM9 processor are the primary consumers, using `ReadU32LE` extensively for parsing ROM headers and module structures.

**Sources**: [src/main/java/ntrghidra/IOUtil.java:1-53](), [src/main/java/ntrghidra/CRT0.java:25-33](), [src/main/java/ntrghidra/CRT0.java:70-72]()

### Common Usage Examples

The most frequent usage pattern in the codebase is reading 32-bit fields from ROM headers and structures:

**Reading ROM Header Fields**: NDS ROM headers contain numerous 32-bit little-endian fields for offsets, sizes, and checksums. Each field is read using `IOUtil.ReadU32LE(Data, offset)`.

**Reading Module Parameters**: The `ModuleParams` constructor [src/main/java/ntrghidra/CRT0.java:23-34]() reads nine consecutive 32-bit fields using `ReadU32LE`:
- AutoLoadListOffset at offset+0
- AutoLoadListEnd at offset+4
- AutoLoadStart at offset+8
- StaticBssStart at offset+12
- StaticBssEnd at offset+16
- CompressedStaticEnd at offset+20
- SDKVersion at offset+24
- NitroCodeBE at offset+28
- NitroCodeLE at offset+32

**Reading Overlay Table Entries**: The `RomOVT` structure reads multiple 32-bit fields to describe overlay location and properties.

**Sources**: [src/main/java/ntrghidra/CRT0.java:23-34]()

## CRT0 Nested Classes: Data Structures

The `CRT0` class contains two nested classes that serve as data containers for Nintendo DS module metadata. While `CRT0` itself handles decompression (documented in [CRT0 and Decompression](#3.4)), these nested classes are pure data structures used throughout the ARM9 processing pipeline.

### ModuleParams Class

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
        +Write(DataOutputStream er) void
    }
    
    class IOUtil {
        <<utility>>
        +ReadU32LE(byte[] Data, int Offset) Integer
    }
    
    ModuleParams ..> IOUtil : uses for reading
    
    note for ModuleParams "36-byte structure\n9 consecutive 32-bit fields\nFound at end of ARM9 binary"
```

**ModuleParams Structure Diagram**: Shows the nine 32-bit fields that comprise the Nintendo DS module parameter structure.

**Sources**: [src/main/java/ntrghidra/CRT0.java:21-57]()

#### ModuleParams Fields

| Field | Offset | Type | Purpose |
|-------|--------|------|---------|
| `AutoLoadListOffset` | +0 | int | Offset to auto-load list structure |
| `AutoLoadListEnd` | +4 | int | End address of auto-load list |
| `AutoLoadStart` | +8 | int | Start address for auto-loading |
| `StaticBssStart` | +12 | int | Start of static BSS segment |
| `StaticBssEnd` | +16 | int | End of static BSS segment |
| `CompressedStaticEnd` | +20 | int | End of compressed static data |
| `SDKVersion` | +24 | int | Nintendo SDK version number |
| `NitroCodeBE` | +28 | int | Nitro code identifier (big-endian) |
| `NitroCodeLE` | +32 | int | Nitro code identifier (little-endian) |

**Total Size**: 36 bytes (9 fields × 4 bytes each)

**Sources**: [src/main/java/ntrghidra/CRT0.java:48-56]()

#### ModuleParams Constructor

The constructor [src/main/java/ntrghidra/CRT0.java:23-34]() reads all nine fields from a byte array using `IOUtil.ReadU32LE`:

```
ModuleParams(byte[] Data, int Offset):
    For each field (0 to 8):
        Read 32-bit LE integer at (Offset + field_index * 4)
```

This pattern of reading consecutive 32-bit values is common throughout NDS ROM parsing.

**Sources**: [src/main/java/ntrghidra/CRT0.java:23-34]()

#### ModuleParams Write Method

The `Write` method [src/main/java/ntrghidra/CRT0.java:36-47]() serializes the structure back to a `DataOutputStream`:

```
Write(DataOutputStream er):
    writeInt(AutoLoadListOffset)
    writeInt(AutoLoadListEnd)
    writeInt(AutoLoadStart)
    writeInt(StaticBssStart)
    writeInt(StaticBssEnd)
    writeInt(CompressedStaticEnd)
    writeInt(SDKVersion)
    writeInt(NitroCodeBE)
    writeInt(NitroCodeLE)
```

This method is primarily used for debugging or exporting module metadata.

**Sources**: [src/main/java/ntrghidra/CRT0.java:36-47]()

### AutoLoadEntry Class

```mermaid
classDiagram
    class AutoLoadEntry {
        +int Address
        +int Size
        +int BssSize
        +byte[] Data
        +AutoLoadEntry(int Address, byte[] Data)
        +AutoLoadEntry(byte[] Data, int Offset)
    }
    
    class IOUtil {
        <<utility>>
        +ReadU32LE(byte[] Data, int Offset) Integer
    }
    
    AutoLoadEntry ..> IOUtil : uses for reading
    
    note for AutoLoadEntry "12-byte header structure\nOptionally includes data payload\nDescribes loadable segments"
```

**AutoLoadEntry Structure Diagram**: Shows the structure of auto-load entries, which describe segments to be dynamically loaded at runtime.

**Sources**: [src/main/java/ntrghidra/CRT0.java:59-80]()

#### AutoLoadEntry Fields

| Field | Offset | Type | Purpose |
|-------|--------|------|---------|
| `Address` | +0 | int | Target memory address for loading |
| `Size` | +4 | int | Size of data to load (bytes) |
| `BssSize` | +8 | int | Size of BSS segment (uninitialized) |
| `Data` | - | byte[] | Actual data payload (not in header) |

The header is 12 bytes (3 fields × 4 bytes each). The `Data` field is populated separately and is not part of the ROM structure.

**Sources**: [src/main/java/ntrghidra/CRT0.java:75-77]()

#### AutoLoadEntry Constructors

The class provides two constructors for different use cases:

**Constructor 1: With Data** [src/main/java/ntrghidra/CRT0.java:61-67]()
```
AutoLoadEntry(int Address, byte[] Data):
    this.Address = Address
    this.Data = Data
    Size = Data.length
    BssSize = 0
```
Used when creating an entry with known data payload. The size is computed from the data array length.

**Constructor 2: From ROM** [src/main/java/ntrghidra/CRT0.java:68-73]()
```
AutoLoadEntry(byte[] Data, int Offset):
    Address = ReadU32LE(Data, Offset + 0)
    Size = ReadU32LE(Data, Offset + 4)
    BssSize = ReadU32LE(Data, Offset + 8)
```
Used when parsing auto-load entries from ROM structures. Reads the 12-byte header but does not populate the `Data` field (must be set separately).

**Sources**: [src/main/java/ntrghidra/CRT0.java:61-73]()

## Byte Reading Flow in ROM Parsing

```mermaid
sequenceDiagram
    participant Parser as "NDS/ARM9 Parser"
    participant IOUtil as "IOUtil.ReadU32LE"
    participant ByteBuffer as "Java ByteBuffer"
    participant Structure as "ModuleParams/<br/>AutoLoadEntry"
    
    Parser->>Structure: new ModuleParams(data, offset)
    activate Structure
    
    loop For each field (9 times)
        Structure->>IOUtil: ReadU32LE(Data, Offset+n)
        activate IOUtil
        IOUtil->>ByteBuffer: ByteBuffer.wrap(Data)
        ByteBuffer->>ByteBuffer: order(LITTLE_ENDIAN)
        ByteBuffer->>ByteBuffer: getInt(Offset)
        ByteBuffer-->>IOUtil: int value
        IOUtil-->>Structure: Integer
        deactivate IOUtil
        Structure->>Structure: Store in field
    end
    
    Structure-->>Parser: Initialized object
    deactivate Structure
    
    Note over Parser,Structure: Pattern repeats for:<br/>- ROM headers<br/>- Overlay tables<br/>- Auto-load lists
```

**Byte Reading Sequence**: Shows the typical flow of reading structured data from ROM files. The parser instantiates a data structure class, which uses `IOUtil.ReadU32LE` repeatedly to populate fields from consecutive byte offsets.

**Sources**: [src/main/java/ntrghidra/IOUtil.java:20-26](), [src/main/java/ntrghidra/CRT0.java:23-34](), [src/main/java/ntrghidra/CRT0.java:68-73]()

## Architectural Role and Design Patterns

### Layer 7 Utilities

As shown in the system architecture, utility classes occupy Layer 7, the lowest layer in the NTRGhidra stack. This placement reflects their role as foundation components with no dependencies on higher-level concepts:

- **No Ghidra Dependencies**: `IOUtil` has no imports from Ghidra APIs
- **Pure Java**: Uses only standard Java NIO classes
- **Stateless**: All methods are static with no instance state
- **Thread-Safe**: No mutable shared state means methods can be called from any thread

**Sources**: [src/main/java/ntrghidra/IOUtil.java:13-14]()

### Common Design Patterns

**Static Utility Pattern**: `IOUtil` implements the classic static utility class pattern:
- Private or no constructor (none defined, using default)
- All public static methods
- No instance state
- Used as a namespace for related functions

**Data Transfer Object Pattern**: `ModuleParams` and `AutoLoadEntry` implement the DTO pattern:
- Public fields (no getters/setters)
- Constructor for initialization
- Optional serialization method
- No business logic, just data storage

**Sources**: [src/main/java/ntrghidra/IOUtil.java:16-52](), [src/main/java/ntrghidra/CRT0.java:21-80]()

### Relationship to CRT0 Decompression

While `ModuleParams` and `AutoLoadEntry` are defined within the `CRT0` class, they serve different purposes:

- **CRT0.MIi_UncompressBackward**: Algorithm implementation (see [CRT0 and Decompression](#3.4))
- **CRT0.ModuleParams**: Data structure for module metadata
- **CRT0.AutoLoadEntry**: Data structure for auto-load segments

The nested classes could be extracted to separate files, but are kept within `CRT0` for organizational purposes since they are primarily used during CRT0 initialization processing.

**Sources**: [src/main/java/ntrghidra/CRT0.java:1-135]()

## Usage Guidelines

### When to Use IOUtil

Use `IOUtil` methods when:
- Reading multi-byte integer fields from byte arrays
- The byte array represents binary data from a ROM file
- Correct endianness handling is critical
- You need consistent behavior across different platforms

Do not use `IOUtil` when:
- Working with Ghidra's `BinaryReader` API (which has its own endianness support)
- Processing single bytes or byte sequences
- The data is already in Java primitive types

### When to Use CRT0 Data Structures

Use `ModuleParams` when:
- Parsing ARM9 module parameter blocks from ROM
- Accessing SDK version information
- Determining BSS segment boundaries
- Working with auto-load configurations

Use `AutoLoadEntry` when:
- Parsing auto-load list entries
- Representing dynamically loadable segments
- Managing segment address, size, and BSS information

**Sources**: [src/main/java/ntrghidra/CRT0.java:21-80]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/main/help/help/topics/ntrghidra/help.html](src/main/help/help/topics/ntrghidra/help.html)

</details>



This section provides reference materials for NTRGhidra, including licensing information and help resources. These materials serve as supplementary documentation for users and developers.

For information about building the project and development setup, see [Development Guide](#5). For advanced implementation details, see [Advanced Topics](#6).

## Help System Integration

NTRGhidra integrates with Ghidra's built-in help system to provide contextual documentation. The help content is located in [src/main/help/help/topics/ntrghidra/help.html:1-24]() and is accessible through Ghidra's standard help interface.

### Help File Structure

```mermaid
graph TB
    GhidraHelp["Ghidra Help System"]
    HelpIndex["Help Index<br/>(Built-in)"]
    NTRHelp["NTRGhidra Help Topic<br/>help.html"]
    HelpAnchor["#HelpAnchor<br/>(Named Anchor)"]
    CSS["DefaultStyle.css<br/>(Shared Styles)"]
    
    GhidraHelp --> HelpIndex
    HelpIndex --> NTRHelp
    NTRHelp --> HelpAnchor
    NTRHelp --> CSS
    
    subgraph "help/topics/ntrghidra/"
        NTRHelp
    end
    
    subgraph "help/shared/"
        CSS
    end
```

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24]()

### Help Content Location

The help file follows Ghidra's standard help topic structure:

| Component | Value | Purpose |
|-----------|-------|---------|
| **Directory** | `src/main/help/help/topics/ntrghidra/` | Topic-specific directory |
| **File** | `help.html` | Main help content |
| **Anchor** | `HelpAnchor` | Default navigation target |
| **Stylesheet** | `help/shared/DefaultStyle.css` | Consistent styling with Ghidra |
| **Format** | HTML 4.01 Transitional | Ghidra-compatible markup |

The help file is packaged with the extension and becomes available in Ghidra's help menu after installation. Users can access it by:
- Selecting **Help → Contents** from Ghidra's menu bar
- Navigating to the NTRGhidra section in the help index
- Pressing **F1** when using NTRGhidra features (context-sensitive help)

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24]()

### Current Help Status

The current help file at [src/main/help/help/topics/ntrghidra/help.html:17-21]() is a skeleton template. The file structure is in place, but substantive content has not been added. The template indicates:

> "This is a simple skeleton help topic. For a better description of what should and should not go in here, see the 'sample' Ghidra extension in the Extensions/Ghidra directory"

Future enhancements may expand this help content to include:
- Quick start guide for loading NDS ROMs
- Overlay management instructions
- Hardware register reference tables
- Troubleshooting common issues

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:17-21]()

## License Information

NTRGhidra is distributed under the Apache License 2.0, a permissive open-source license that allows for both commercial and non-commercial use.

```mermaid
graph LR
    License["Apache License 2.0"]
    Terms["Terms & Conditions<br/>Sections 1-9"]
    Grant["Copyright Grant<br/>Section 2"]
    Patent["Patent Grant<br/>Section 3"]
    Redistribution["Redistribution Rules<br/>Section 4"]
    Warranty["Warranty Disclaimer<br/>Section 7"]
    Liability["Liability Limitation<br/>Section 8"]
    
    License --> Terms
    Terms --> Grant
    Terms --> Patent
    Terms --> Redistribution
    Terms --> Warranty
    Terms --> Liability
```

**Sources**: [LICENSE:1-202]()

### Key License Provisions

| Provision | Description |
|-----------|-------------|
| **Copyright Grant** | Grants perpetual, worldwide, non-exclusive, royalty-free rights to use, modify, and distribute |
| **Patent Grant** | Grants patent rights for contributions, with termination clause for patent litigation |
| **Redistribution** | Allows redistribution with modifications, requires license inclusion and change notices |
| **Attribution** | Requires retention of copyright, patent, trademark notices in redistributed source |
| **Warranty** | Software provided "AS IS" without warranties of any kind |
| **Liability** | Contributors not liable for damages arising from use of the software |

**Sources**: [LICENSE:66-174]()

For the complete license text and detailed terms, see [License](#7.1).

## Documentation Structure

NTRGhidra's documentation is organized across multiple formats to serve different user needs:

```mermaid
graph TB
    Docs["NTRGhidra Documentation"]
    
    subgraph "Wiki Documentation"
        Wiki["GitHub Wiki"]
        GettingStarted["Getting Started"]
        Architecture["Architecture"]
        HardwareRef["Hardware Reference"]
        DevGuide["Development Guide"]
        Advanced["Advanced Topics"]
    end
    
    subgraph "In-Extension Resources"
        HelpSystem["Ghidra Help System<br/>help.html"]
    end
    
    subgraph "Repository Files"
        README["README.md"]
        LicenseFile["LICENSE"]
        IssueTemplates[".github/ISSUE_TEMPLATE/"]
    end
    
    subgraph "Source Code Documentation"
        JavaDoc["Inline JavaDoc"]
        Comments["Code Comments"]
    end
    
    Docs --> Wiki
    Docs --> HelpSystem
    Docs --> Repository
    Docs --> JavaDoc
    
    Wiki --> GettingStarted
    Wiki --> Architecture
    Wiki --> HardwareRef
    Wiki --> DevGuide
    Wiki --> Advanced
    
    Repository --> README
    Repository --> LicenseFile
    Repository --> IssueTemplates
    
    SourceCode --> JavaDoc
    SourceCode --> Comments
```

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24](), [LICENSE:1-202]()

### Documentation Access Points

| Documentation Type | Location | Purpose | Audience |
|-------------------|----------|---------|----------|
| **Wiki** | GitHub repository wiki | Comprehensive guides and architecture documentation | All users |
| **Help System** | Ghidra Help menu | Context-sensitive assistance | End users |
| **README** | Repository root | Quick start and installation | New users |
| **LICENSE** | Repository root | Legal terms and conditions | All users |
| **Issue Templates** | `.github/ISSUE_TEMPLATE/` | Structured bug reports and feature requests | Contributors |
| **Source Comments** | Java source files | Implementation details | Developers |

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24](), [LICENSE:1-202]()

## Additional Resources

For further information beyond this reference section:

- **Installation**: See [Installation](#2.1) for setup instructions
- **Usage**: See [Loading NDS ROMs](#2.2) for ROM analysis workflows  
- **Development**: See [Building from Source](#5.1) for development environment setup
- **Contributing**: See [Contributing](#5.3) for contribution guidelines
- **Function Databases**: See [Function Identification Database](#6.1) for library function detection

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24](), [LICENSE:1-202]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms under which NTRGhidra is distributed and the permissions, conditions, and limitations that apply to users, redistributors, and contributors of the software.

For information about contributing code to the project, see [Contributing](#5.3).

**Sources:** [LICENSE:1-202]()

---

## License Overview

NTRGhidra is licensed under the **Apache License, Version 2.0** (January 2004). This is a permissive open-source license that allows users to freely use, modify, and distribute the software under specific conditions.

The full license text is available at: http://www.apache.org/licenses/LICENSE-2.0

### License Classification

| Aspect | Details |
|--------|---------|
| **License Type** | Apache License 2.0 |
| **License Family** | Permissive open-source |
| **OSI Approved** | Yes |
| **GPL Compatible** | Yes (one-way compatibility) |
| **Commercial Use** | Permitted |
| **Patent Grant** | Explicit patent license included |

**Sources:** [LICENSE:1-5]()

---

## Permissions Granted

The Apache License 2.0 grants users comprehensive rights to use and modify NTRGhidra:

```mermaid
graph TB
    License["Apache License 2.0"]
    
    subgraph "Copyright License (Section 2)"
        CopyRight["Copyright Permissions"]
        Reproduce["Reproduce the Work"]
        PrepareDerivative["Prepare Derivative Works"]
        Display["Publicly Display"]
        Perform["Publicly Perform"]
        Sublicense["Sublicense"]
        Distribute["Distribute (Source or Object form)"]
    end
    
    subgraph "Patent License (Section 3)"
        Patent["Patent Permissions"]
        Make["Make"]
        HaveMade["Have Made"]
        Use["Use"]
        Sell["Offer to Sell / Sell"]
        Import["Import"]
        Transfer["Otherwise Transfer"]
    end
    
    subgraph "Scope"
        Perpetual["Perpetual"]
        Worldwide["Worldwide"]
        NonExclusive["Non-exclusive"]
        NoCharge["No-charge"]
        RoyaltyFree["Royalty-free"]
        Irrevocable["Irrevocable*"]
    end
    
    License --> CopyRight
    License --> Patent
    
    CopyRight --> Reproduce
    CopyRight --> PrepareDerivative
    CopyRight --> Display
    CopyRight --> Perform
    CopyRight --> Sublicense
    CopyRight --> Distribute
    
    Patent --> Make
    Patent --> HaveMade
    Patent --> Use
    Patent --> Sell
    Patent --> Import
    Patent --> Transfer
    
    Scope --> Perpetual
    Scope --> Worldwide
    Scope --> NonExclusive
    Scope --> NoCharge
    Scope --> RoyaltyFree
    Scope --> Irrevocable
```

**Diagram: Permissions Granted Under Apache License 2.0**

### Key Permissions

1. **Copyright License (Section 2)**: Users receive a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to:
   - Reproduce NTRGhidra
   - Create derivative works based on NTRGhidra
   - Publicly display and perform the software
   - Sublicense the software
   - Distribute the software in source or compiled form

2. **Patent License (Section 3)**: Contributors grant a patent license covering any patent claims necessarily infringed by their contributions, allowing users to:
   - Make, use, and sell products incorporating NTRGhidra
   - Import and transfer such products
   - **Note**: Patent license terminates if you initiate patent litigation against the Work

**Sources:** [LICENSE:66-87]()

---

## Redistribution Requirements

When redistributing NTRGhidra or derivative works, you must comply with the following conditions:

```mermaid
flowchart TD
    Start["Redistributing NTRGhidra<br/>or Derivative Works"]
    
    Start --> Req1["Include Copy of<br/>Apache License 2.0"]
    Req1 --> Req2["Mark Modified Files<br/>with Prominent Notices"]
    Req2 --> Req3["Retain Original Copyright,<br/>Patent, Trademark Notices"]
    Req3 --> Req4{"Does Work Include<br/>NOTICE File?"}
    
    Req4 -->|Yes| Req4a["Include Readable Copy<br/>of Attribution Notices"]
    Req4 -->|No| Req5
    Req4a --> Req5
    
    Req5["Optional: Add Your Own<br/>Copyright Statement"]
    Req5 --> Choice{"Source or<br/>Object Form?"}
    
    Choice -->|Source| SourceDist["Distribute Source<br/>with License & Notices"]
    Choice -->|Object| ObjectDist["Distribute Binary<br/>with License & Notices"]
    
    SourceDist --> End["Compliant<br/>Distribution"]
    ObjectDist --> End
    
    subgraph "Optional Additions"
        Optional1["Add Attribution Notices"]
        Optional2["Provide Different License<br/>for Your Modifications"]
    end
    
    Optional1 -.->|Permitted| Req5
    Optional2 -.->|Permitted| Req5
```

**Diagram: Redistribution Compliance Workflow**

### Section 4: Redistribution Conditions

The license requires the following when redistributing NTRGhidra (Section 4):

| Requirement | Description | Source |
|-------------|-------------|--------|
| **(a) Include License** | Provide recipients a copy of the Apache License 2.0 | [LICENSE:94-95]() |
| **(b) Mark Modifications** | Modified files must carry prominent notices stating changes | [LICENSE:97-98]() |
| **(c) Retain Notices** | Keep all copyright, patent, trademark, and attribution notices from the original | [LICENSE:100-104]() |
| **(d) Include NOTICE** | If present, redistribute the NOTICE file's attribution notices (in NOTICE file, source documentation, or displayed by the software) | [LICENSE:106-121]() |

### Additional Flexibility

You may:
- Add your own copyright statement to your modifications
- Provide different license terms for your modifications or derivative works as a whole
- Add your own attribution notices alongside (not replacing) the original NOTICE text

These additions must not conflict with the Apache License 2.0 terms.

**Sources:** [LICENSE:89-128]()

---

## Contribution Terms

```mermaid
graph LR
    Contributor["Contributor"]
    Contribution["Contribution<br/>(Modifications/Additions)"]
    Licensor["Licensor<br/>(NTRGhidra Project)"]
    ApacheLicense["Apache License 2.0<br/>Terms Apply"]
    
    Contributor -->|"Intentionally<br/>Submits"| Contribution
    Contribution -->|"For Inclusion<br/>in Work"| Licensor
    Licensor -->|"Incorporated Under"| ApacheLicense
    
    subgraph "Default Terms (Section 5)"
        Default["Unless Explicitly<br/>Stated Otherwise"]
        NoAdditional["No Additional<br/>Terms or Conditions"]
    end
    
    ApacheLicense --> Default
    Default --> NoAdditional
    
    subgraph "Communication Types"
        Electronic["Electronic Mailing Lists"]
        SourceControl["Source Code Control<br/>(e.g., Git)"]
        IssueTracking["Issue Tracking Systems"]
    end
    
    Contribution -.includes.-> Electronic
    Contribution -.includes.-> SourceControl
    Contribution -.includes.-> IssueTracking
```

**Diagram: Contribution Submission and Licensing**

### Section 5: Submission of Contributions

Unless explicitly stated otherwise, any contribution intentionally submitted for inclusion in NTRGhidra is automatically under the Apache License 2.0 terms with no additional conditions (Section 5).

**Types of submissions covered:**
- Pull requests via GitHub
- Patches submitted via email or issue trackers
- Code contributions via source control systems
- Documentation improvements

**Exception:** Separate license agreements executed with the Licensor are not superseded by this default rule.

**Sources:** [LICENSE:130-136]()

---

## Limitations and Disclaimers

The Apache License 2.0 includes important limitations that protect contributors:

### Section 6: Trademarks

The license **does not grant permission** to use:
- Trade names
- Trademarks
- Service marks  
- Product names of the Licensor

Exception: Reasonable and customary use when describing the origin of the Work or reproducing the NOTICE file is permitted.

### Section 7: Disclaimer of Warranty

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  NTRGhidra is provided "AS IS" WITHOUT WARRANTIES OR        │
│  CONDITIONS OF ANY KIND, either express or implied.         │
│                                                             │
│  NO WARRANTY OF:                                            │
│  • Title                                                    │
│  • Non-infringement                                         │
│  • Merchantability                                          │
│  • Fitness for a particular purpose                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

Users are solely responsible for determining the appropriateness of using or redistributing NTRGhidra and assume all risks.

### Section 8: Limitation of Liability

Contributors are **not liable** for damages arising from the use or inability to use NTRGhidra, including:

| Damage Type | Examples |
|-------------|----------|
| **Direct Damages** | Immediate losses from software failure |
| **Indirect Damages** | Consequential losses, lost profits |
| **Special Damages** | Unique circumstances damages |
| **Incidental Damages** | Additional costs incurred |
| **Consequential Damages** | Loss of goodwill, work stoppage, computer failure, commercial losses |

This limitation applies under any legal theory (tort, contract, or otherwise) unless required by applicable law.

### Section 9: Accepting Warranty or Additional Liability

When redistributing NTRGhidra, you may optionally:
- Offer support, warranty, indemnity, or other liability obligations
- Charge a fee for such services

**Important:** If you accept such obligations, you act on your own behalf and sole responsibility. You must indemnify, defend, and hold harmless all other Contributors from any liability incurred due to your warranty or liability acceptance.

**Sources:** [LICENSE:138-174]()

---

## Key Definitions

The Apache License 2.0 defines several terms that are important for understanding your rights and obligations:

| Term | Definition (Section 1) |
|------|------------------------|
| **License** | The terms and conditions defined by Sections 1-9 of the Apache License 2.0 |
| **Licensor** | The copyright owner or entity authorized to grant the License (NTRGhidra project) |
| **Legal Entity** | Union of acting entity and all entities under common control |
| **You** (or **Your**) | An individual or Legal Entity exercising permissions granted by the License |
| **Source** form | Preferred form for making modifications (source code, documentation source, configuration files) |
| **Object** form | Any form resulting from mechanical transformation of Source form (compiled object code, generated documentation, conversions to other media types) |
| **Work** | The work of authorship (NTRGhidra) made available under the License |
| **Derivative Works** | Any work based on or derived from the Work representing original authorship (excludes works that merely link to interfaces) |
| **Contribution** | Any work of authorship intentionally submitted for inclusion by the copyright owner or authorized entity |
| **Contributor** | Licensor and any individual or Legal Entity whose Contribution has been incorporated |

**Sources:** [LICENSE:7-64]()

---

## Applying the License to Derivative Works

If you create derivative works based on NTRGhidra, the license recommends attaching the following boilerplate notice to your work:

```
Copyright [yyyy] [name of copyright owner]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

This notice should be:
- Enclosed in the appropriate comment syntax for the file format
- Include file/class name and description of purpose
- Replace `[yyyy]` with the year and `[name of copyright owner]` with your name

**Sources:** [LICENSE:178-201]()

---

## License Compatibility

The Apache License 2.0 is compatible with many other open-source licenses:

```mermaid
graph TB
    Apache["Apache License 2.0<br/>(NTRGhidra)"]
    
    subgraph "Compatible Licenses"
        MIT["MIT License<br/>(Permissive)"]
        BSD["BSD Licenses<br/>(Permissive)"]
        GPL3["GPL v3<br/>(One-way Compatible)"]
        LGPL["LGPL<br/>(With Restrictions)"]
    end
    
    subgraph "Incompatible Licenses"
        GPL2["GPL v2<br/>(Incompatible)"]
        Proprietary["Proprietary Licenses<br/>(Without Permission)"]
    end
    
    Apache -->|Can Be Combined With| MIT
    Apache -->|Can Be Combined With| BSD
    Apache -->|Can Be Included In| GPL3
    Apache -->|Can Be Combined With| LGPL
    
    Apache -.->|Cannot Be Combined| GPL2
    Apache -.->|Cannot Be Made| Proprietary
    
    subgraph "Ghidra Integration"
        Ghidra["Ghidra Platform<br/>(Apache 2.0)"]
        NTRGhidra["NTRGhidra Extension<br/>(Apache 2.0)"]
    end
    
    Apache --> NTRGhidra
    Ghidra -->|Same License| NTRGhidra
```

**Diagram: License Compatibility Matrix**

### Integration with Ghidra

NTRGhidra's use of Apache License 2.0 is compatible with Ghidra itself, which is also licensed under Apache License 2.0. This ensures seamless integration without license conflicts.

**Sources:** [LICENSE:1-202]()

---

## Summary

### What You Can Do

✅ Use NTRGhidra for commercial purposes  
✅ Modify NTRGhidra for your needs  
✅ Distribute original or modified versions  
✅ Sublicense NTRGhidra  
✅ Use privately without disclosure  
✅ Grant patent rights from contributors  

### What You Must Do

📋 Include a copy of the Apache License 2.0  
📋 State significant changes to the software  
📋 Retain copyright, patent, trademark, and attribution notices  
📋 Include NOTICE file contents if present  

### What You Cannot Do

❌ Use contributor trademarks without permission  
❌ Hold contributors liable for damages  
❌ Expect warranty or guarantees  
❌ Initiate patent litigation (terminates patent license)  

**Sources:** [LICENSE:1-202]()