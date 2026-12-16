<!-- source: DeepWiki mcp.deepwiki.com · repo pedro-javierf/NTRGhidra · page 2 Getting Started · fetched 2026-11-16 -->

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

