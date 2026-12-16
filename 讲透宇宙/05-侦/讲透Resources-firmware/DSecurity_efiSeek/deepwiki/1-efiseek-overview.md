<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · page 1 efiSeek Overview · fetched 2026-11-16 -->

# efiSeek Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extension.properties](extension.properties)
- [src/main/java/efiSeek/EfiSeekAnalyzer.java](src/main/java/efiSeek/EfiSeekAnalyzer.java)

</details>



## Purpose and Scope

This document provides an overview of efiSeek, a Ghidra extension for automated analysis of UEFI firmware binaries. It covers the purpose, key features, architectural components, and analysis workflow at a high level. 

For installation and setup instructions, see [Getting Started](#1.1). For background on UEFI firmware concepts, see [UEFI and Firmware Analysis Concepts](#1.2). For detailed component documentation, see [Core Components](#3) and [Analysis Components](#4).

Sources: [README.md:1-62]()

---

## What is efiSeek?

efiSeek is a Ghidra extension that automates the analysis of UEFI firmware modules stored in Portable Executable (PE) format. The extension integrates with Ghidra's analysis framework to identify UEFI-specific constructs that are difficult to recognize with generic reverse engineering tools:

- **UEFI Protocol GUIDs**: 128-bit identifiers for system services
- **Protocol Location and Installation**: Calls to `EFI_BOOT_SERVICES.LocateProtocol()` and `InstallProtocolInterface()`
- **SMI Handlers**: System Management Interrupt handlers categorized as hardware, software, or child interrupts
- **System Table Propagation**: Tracking of `EFI_SYSTEM_TABLE` pointers through the call graph
- **Metadata Persistence**: Analysis results stored in JSON format for batch processing

The extension operates as a Ghidra analyzer plugin that executes automatically when PE files with UEFI subsystem codes (10-13) are loaded.

Sources: [README.md:1-62](), [extension.properties:1-6](), [EfiSeekAnalyzer.java:41-50]()

---

## Key Features

### GUID Discovery and Labeling

efiSeek scans program memory for 16-byte GUID patterns and matches them against a database of known UEFI protocol identifiers. Located GUIDs are automatically labeled with human-readable protocol names.

| Feature | Implementation |
|---------|---------------|
| Memory scanning | Pattern matching against known GUID database |
| Database | `guids-db.ini` with 300+ protocol definitions |
| Result annotation | Creates labels and comments at GUID locations |

### Protocol Location Detection

The analyzer identifies calls to `LocateProtocol()` in the UEFI Boot Services table by decompiling functions and matching Pcode patterns. For each located protocol:

- The target protocol GUID is identified
- The output interface pointer variable is typed
- Function parameters are annotated with protocol type definitions

### Protocol Installation Detection

Similar to location detection, efiSeek identifies calls to `InstallProtocolInterface()` and `InstallMultipleProtocolInterfaces()`. The analyzer:

- Identifies the protocol GUID being registered
- Locates the interface structure being provided
- Applies appropriate UEFI data types from the GDT archive

### SMI Handler Identification

SMI handlers are categorized based on the GUID of the protocol used to register them:

| Category | Protocol Examples | Detection Method |
|----------|------------------|------------------|
| **Hardware SMI** | `EFI_SMM_GPI_DISPATCH2_PROTOCOL`, `EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL`, `EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL` | GUID matching + Register function call |
| **Software SMI** | `EFI_SMM_SW_DISPATCH2_PROTOCOL` | GUID matching + Register function call |
| **Child SMI** | Generic child interrupt register protocols | `SmiHandlerRegister()` call pattern |

### System Table Forwarding

The `EFI_SYSTEM_TABLE` pointer passed to the module's entry point is tracked through the call graph. Functions that receive this pointer are automatically updated with correct parameter types, enabling proper analysis of Boot Services and Runtime Services access patterns.

### Metadata Persistence

Analysis results are serialized to JSON and stored in a special memory block named `metaBlock`. This enables:

- Persistence across Ghidra sessions
- Headless batch processing via scripts
- Automated firmware module organization

Sources: [README.md:8-57](), [EfiSeekAnalyzer.java:97-138]()

---

## High-Level Architecture

### Component Overview

The following diagram shows the main classes and their relationships in the efiSeek codebase:

```mermaid
graph TB
    subgraph "Ghidra Framework"
        AbstractAnalyzer["ghidra.app.services.AbstractAnalyzer"]
        FlatProgramAPI["ghidra.program.flatapi.FlatProgramAPI"]
        HeadlessScript["ghidra.app.script.GhidraScript"]
        DecompInterface["ghidra.app.decompiler.DecompInterface"]
    end
    
    subgraph "Plugin Layer"
        EfiSeekAnalyzer["EfiSeekAnalyzer"]
    end
    
    subgraph "Core Analysis"
        EfiUtils["EfiUtils"]
        EfiSeek["EfiSeek"]
    end
    
    subgraph "Analysis Support"
        FuncParamForwarding["FuncParamForwarding"]
        VarnodeConverter["VarnodeConverter"]
        Guid["Guid"]
    end
    
    subgraph "Automation"
        TransferEfiFilesToProject["TransferEfiFilesToProject"]
    end
    
    subgraph "Data Resources"
        GDT["Behemotx32.gdt<br/>Behemotx64.gdt"]
        GuidDB["guids-db.ini"]
    end
    
    AbstractAnalyzer -.->|extends| EfiSeekAnalyzer
    FlatProgramAPI -.->|extends| EfiUtils
    EfiUtils -.->|extends| EfiSeek
    HeadlessScript -.->|extends| TransferEfiFilesToProject
    
    EfiSeekAnalyzer -->|"instantiates"| EfiSeek
    EfiSeekAnalyzer -->|"selects architecture"| GDT
    
    EfiSeek -->|"creates"| FuncParamForwarding
    EfiSeek -->|"uses"| VarnodeConverter
    EfiSeek -->|"instantiates"| Guid
    EfiSeek -->|"loads"| GuidDB
    EfiSeek -->|"loads types"| GDT
    
    FuncParamForwarding -->|"uses"| DecompInterface
    FuncParamForwarding -->|"uses"| VarnodeConverter
    
    TransferEfiFilesToProject -->|"reads metaBlock"| EfiSeek
```

**Key Components:**

| Component | Type | Responsibility |
|-----------|------|---------------|
| `EfiSeekAnalyzer` | Plugin Entry Point | PE validation, architecture detection, analysis orchestration |
| `EfiSeek` | Analysis Engine | GUID discovery, protocol detection, SMI handler identification |
| `EfiUtils` | Utility Base Class | Ghidra API abstractions for data definition and function creation |
| `FuncParamForwarding` | Analysis Helper | System table pointer propagation through call graph |
| `VarnodeConverter` | Analysis Helper | Pcode varnode interpretation and variable tracking |
| `Guid` | Data Structure | 128-bit GUID representation and manipulation |
| `TransferEfiFilesToProject` | Automation Script | Headless batch processing and module organization |

Sources: [EfiSeekAnalyzer.java:1-140](), High-level diagrams (Diagram 1, Diagram 3)

---

### Analysis Workflow

The following diagram shows the sequence of method calls during a typical analysis run:

```mermaid
sequenceDiagram
    participant Ghidra
    participant EfiSeekAnalyzer
    participant EfiSeek
    participant FuncParamForwarding
    participant MetaBlock
    
    Ghidra->>EfiSeekAnalyzer: canAnalyze(program)
    EfiSeekAnalyzer->>EfiSeekAnalyzer: Parse PE header
    EfiSeekAnalyzer->>EfiSeekAnalyzer: Check subsystem (10-13)
    EfiSeekAnalyzer-->>Ghidra: return true/false
    
    Ghidra->>EfiSeekAnalyzer: added(program, set, monitor, log)
    EfiSeekAnalyzer->>EfiSeekAnalyzer: Detect architecture (AMD64/I386)
    EfiSeekAnalyzer->>EfiSeekAnalyzer: Select GDT file (Behemotx64/x32)
    EfiSeekAnalyzer->>EfiSeekAnalyzer: Set image base to 0x80000000
    
    EfiSeekAnalyzer->>EfiSeek: new EfiSeek(program, gdtFileName)
    EfiSeekAnalyzer->>EfiSeek: updateMemBlockPermission()
    EfiSeek->>EfiSeek: Update memory block flags
    
    EfiSeekAnalyzer->>EfiSeek: findGuids()
    EfiSeek->>EfiSeek: Load guids-db.ini
    EfiSeek->>EfiSeek: Scan memory for GUID patterns
    EfiSeek->>EfiSeek: Categorize SMI handlers by GUID
    EfiSeek->>MetaBlock: Store interrupt metadata
    
    EfiSeekAnalyzer->>EfiSeek: forwardSystemTable()
    EfiSeek->>FuncParamForwarding: new FuncParamForwarding(...)
    EfiSeek->>FuncParamForwarding: forward()
    FuncParamForwarding->>FuncParamForwarding: findGlobalEfiPointers()
    FuncParamForwarding->>FuncParamForwarding: forwarding() recursively
    
    EfiSeekAnalyzer->>EfiSeek: defineUefiFunctions()
    EfiSeek->>EfiSeek: Decompile functions
    EfiSeek->>EfiSeek: Match LOCATE_PROTOCOL patterns
    EfiSeek->>EfiSeek: Match INSTALL_PROTOCOL patterns
    EfiSeek->>EfiSeek: Match REGISTER_NOTIFY patterns
    EfiSeek->>MetaBlock: Store protocol metadata
    
    EfiSeek-->>EfiSeekAnalyzer: Analysis complete
    EfiSeekAnalyzer-->>Ghidra: return true
```

**Workflow Stages:**

1. **Validation** (`canAnalyze()` at [EfiSeekAnalyzer.java:58-89]()):
   - Checks PE format
   - Parses NT header to verify subsystem codes 10-13
   - Rejects non-UEFI binaries

2. **Initialization** (`added()` at [EfiSeekAnalyzer.java:97-112]()):
   - Detects architecture (x86/x64)
   - Selects appropriate GDT file (`Behemotx32.gdt` or `Behemotx64.gdt`)
   - Relocates image base to `0x80000000`

3. **Memory Setup** (`updateMemBlockPermission()`):
   - Updates memory block read/write/execute permissions

4. **GUID Discovery** (`findGuids()`):
   - Scans all memory blocks for 16-byte GUID patterns
   - Matches against `guids-db.ini` database
   - Creates labels and identifies SMI handler types

5. **System Table Forwarding** (`forwardSystemTable()`):
   - Creates `FuncParamForwarding` instance
   - Traces `EFI_SYSTEM_TABLE` pointer from entry point
   - Updates function signatures throughout call graph

6. **Function Analysis** (`defineUefiFunctions()`):
   - Decompiles functions to Pcode
   - Matches UEFI API call patterns
   - Identifies protocol usage
   - Applies data types and creates metadata

Sources: [EfiSeekAnalyzer.java:97-138](), High-level diagrams (Diagram 2)

---

## Core Concepts

### PE Validation and UEFI Detection

efiSeek only operates on PE files with specific subsystem codes that indicate UEFI firmware:

| Subsystem Code | UEFI Type |
|---------------|-----------|
| 10 | EFI Application |
| 11 | EFI Boot Service Driver |
| 12 | EFI Runtime Driver |
| 13 | EFI ROM |

The validation logic at [EfiSeekAnalyzer.java:58-89]() reads the PE header from memory, extracts the subsystem field, and rejects files outside this range.

### Architecture Detection

Based on the PE machine type in the file header, efiSeek selects the appropriate type definition archive:

- `IMAGE_FILE_MACHINE_AMD64` (0x8664) → `Behemotx64.gdt`
- `IMAGE_FILE_MACHINE_I386` (0x14C) → `Behemotx32.gdt`

This logic is implemented at [EfiSeekAnalyzer.java:99-111]().

### Image Base Relocation

UEFI modules are typically position-independent, but for consistent analysis, efiSeek relocates the image base to `0x80000000` at [EfiSeekAnalyzer.java:115]() if the program is not locked. This standardizes address references across different firmware images.

### Metadata Architecture

Analysis results are stored in a custom memory block named `metaBlock` (overlay at address `0x0`). The JSON structure contains three main sections:

```json
{
  "locate protocol": {
    "protocol_guid": {
      "function": "0x80001234",
      "interface": "var_name"
    }
  },
  "install protocol": {
    "protocol_guid": {
      "function": "0x80005678"
    }
  },
  "interrupts": {
    "hwSmi": ["GUID_1", "GUID_2"],
    "swSmi": ["GUID_3"],
    "child": ["GUID_4"]
  }
}
```

This metadata enables the `TransferEfiFilesToProject` headless script to organize analyzed modules without re-running full analysis. See [Metadata Storage System](#2.2) for details.

Sources: [EfiSeekAnalyzer.java:58-120](), High-level diagrams (Diagram 4, Diagram 5)

---

## Extension Structure

### File Organization

```
efiSeek/
├── src/main/java/efiSeek/
│   ├── EfiSeekAnalyzer.java       # Plugin entry point
│   ├── EfiSeek.java                # Core analysis engine
│   ├── EfiUtils.java               # Utility base class
│   ├── FuncParamForwarding.java    # Parameter tracing
│   ├── VarnodeConverter.java       # Pcode analysis
│   └── Guid.java                   # GUID representation
├── ghidra_scripts/
│   └── TransferEfiFilesToProject.java  # Headless sorter
├── data/
│   ├── Behemotx32.gdt              # x86 UEFI types
│   ├── Behemotx64.gdt              # x64 UEFI types
│   └── guids-db.ini                # GUID database
├── extension.properties             # Extension metadata
├── build.gradle                     # Build configuration
└── README.md                        # User documentation
```

### Integration Points

efiSeek integrates with Ghidra at multiple levels:

| Integration Point | Mechanism | Purpose |
|------------------|-----------|---------|
| Analyzer Framework | Extends `AbstractAnalyzer` | Automatic execution on file load |
| Flat Program API | Extends `FlatProgramAPI` | Simplified program manipulation |
| Decompiler Interface | Uses `DecompInterface` | Pcode-based function analysis |
| Data Type Manager | Loads GDT archives | Applies UEFI structure definitions |
| Script Framework | Extends `GhidraScript` | Headless automation support |

Sources: [EfiSeekAnalyzer.java:41-50](), [extension.properties:1-6]()

---

## Quick Start Reference

### For Interactive Analysis

1. Load a UEFI PE file in Ghidra
2. The analyzer automatically detects UEFI subsystem codes
3. Press `A` or select `Analysis > Auto Analyze`
4. Check `efiSeek` analyzer in the list
5. Click `Analyze`

Results appear as:
- Labeled GUIDs in the listing
- Typed protocol interfaces in functions
- Categorized SMI handler functions
- Metadata in the `metaBlock` memory block

See [Getting Started](#1.1) for detailed installation instructions.

### For Batch Processing

1. Analyze modules interactively to populate metadata
2. Run `TransferEfiFilesToProject.java` in headless mode
3. Modules are automatically sorted into:
   - `HwSmi/` - Hardware interrupt handlers
   - `SwSmi/` - Software interrupt handlers  
   - `ChildInter/` - Child interrupt handlers
   - `UnknownInterrupts/` - Unclassified modules

See [TransferEfiFilesToProject - SMI Module Sorter](#5.1) for details.

Sources: [README.md:45-57](), High-level diagrams (Diagram 5)

---

## Next Steps

- **Installation**: See [Getting Started](#1.1) for build and installation instructions
- **UEFI Background**: See [UEFI and Firmware Analysis Concepts](#1.2) to understand UEFI firmware structure
- **Architecture Details**: See [Architecture Overview](#2) for in-depth component descriptions
- **Component Documentation**: See [Core Components](#3) for individual class documentation
- **Extending efiSeek**: See [Development Guide](#7) for contribution guidelines

---

