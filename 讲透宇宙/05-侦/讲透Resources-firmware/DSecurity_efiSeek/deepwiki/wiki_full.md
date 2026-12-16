# Page: efiSeek Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



This page provides instructions for installing efiSeek, building it from source, and running the analyzer for the first time. It covers prerequisites, build configuration, extension installation into Ghidra, and initial verification steps.

For detailed information about the analysis pipeline and what efiSeek does during execution, see [Analysis Pipeline](#2.1). For information about extending or modifying efiSeek, see [Development Guide](#7).

---

## Prerequisites

efiSeek requires the following components to build and run:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Ghidra** | Version 10.x or later | Host platform for the analyzer extension |
| **Java JDK** | Version matching Ghidra requirements (typically Java 11+) | Required by Ghidra and the build process |
| **Gradle** | Version 7.4.2 (via included wrapper) | Build automation tool |
| **GHIDRA_INSTALL_DIR** | Environment variable or property | Points to Ghidra installation directory |

The Gradle wrapper is included in the repository at [gradle/wrapper/gradle-wrapper.properties:1-6](), which specifies Gradle 7.4.2 as the build version. This ensures consistent builds across different environments.

**Note:** The Gradle version must match the version specified in `<GHIDRA_INSTALL_DIR>/Ghidra/application.properties` under the `application.gradle.version` property. Mismatched versions may cause build failures.

**Sources:** [gradle/wrapper/gradle-wrapper.properties:1-6](), [build.gradle:1-15](), [README.md:46-51]()

---

## Build and Installation Flow

The following diagram illustrates the complete process from source code to an active Ghidra extension:

```mermaid
flowchart TB
    subgraph Source["Source Repository"]
        SourceFiles["Source Files<br/>src/main/java/**"]
        Resources["Resource Files<br/>data/**, ghidra_scripts/**"]
        BuildConfig["build.gradle"]
        GradleWrapper["gradlew / gradlew.bat"]
    end
    
    subgraph Environment["Build Environment"]
        EnvVar["GHIDRA_INSTALL_DIR<br/>Environment Variable"]
        GhidraInstall["Ghidra Installation<br/>&lt;GHIDRA_INSTALL_DIR&gt;/"]
        GhidraBuildScript["buildExtension.gradle<br/>&lt;GHIDRA_INSTALL_DIR&gt;/support/"]
    end
    
    subgraph BuildProcess["Build Process"]
        SetEnv["Set GHIDRA_INSTALL_DIR"]
        RunGradle["Execute gradlew"]
        ProcessDeps["Download Dependencies<br/>org.json:json:20200518"]
        CopyLibs["Copy JARs to lib/"]
        CompileJava["Compile Java Sources"]
        PackageExt["Package Extension"]
    end
    
    subgraph Output["Build Output"]
        DistDir["dist/ directory"]
        ZipFile["efiSeek-&lt;version&gt;.zip"]
    end
    
    subgraph Installation["Ghidra Installation"]
        ExtDir["&lt;GHIDRA_INSTALL_DIR&gt;/Extensions/Ghidra/"]
        UnzipExt["Unzip Extension Archive"]
        ExtFolder["efiSeek/ Extension Folder"]
    end
    
    subgraph Activation["Ghidra Runtime"]
        LaunchGhidra["Launch Ghidra"]
        ExtManager["File → Configure<br/>→ Configure Extensions"]
        EnableExt["Enable efiSeek Checkbox"]
        RestartGhidra["Restart Ghidra"]
        AnalyzerActive["EfiSeekAnalyzer Available"]
    end
    
    BuildConfig --> SetEnv
    EnvVar --> SetEnv
    GhidraInstall --> SetEnv
    SetEnv --> RunGradle
    GradleWrapper --> RunGradle
    
    RunGradle --> GhidraBuildScript
    GhidraBuildScript --> ProcessDeps
    ProcessDeps --> CopyLibs
    CopyLibs --> CompileJava
    SourceFiles --> CompileJava
    Resources --> CompileJava
    CompileJava --> PackageExt
    
    PackageExt --> DistDir
    DistDir --> ZipFile
    
    ZipFile --> UnzipExt
    ExtDir --> UnzipExt
    UnzipExt --> ExtFolder
    
    ExtFolder --> LaunchGhidra
    LaunchGhidra --> ExtManager
    ExtManager --> EnableExt
    EnableExt --> RestartGhidra
    RestartGhidra --> AnalyzerActive
```

**Sources:** [build.gradle:1-55](), [README.md:46-51]()

---

## Building from Source

### Step 1: Configure GHIDRA_INSTALL_DIR

The build system requires a valid Ghidra installation path. This can be provided in two ways:

**Option A: Environment Variable (Recommended)**

```bash
# Linux/macOS
export GHIDRA_INSTALL_DIR=/path/to/ghidra_10.x

# Windows (Command Prompt)
set GHIDRA_INSTALL_DIR=C:\path\to\ghidra_10.x

# Windows (PowerShell)
$env:GHIDRA_INSTALL_DIR="C:\path\to\ghidra_10.x"
```

**Option B: Gradle Property**

```bash
./gradlew -PGHIDRA_INSTALL_DIR=/path/to/ghidra_10.x
```

The build configuration checks for this variable at [build.gradle:18-32]() and throws a `GradleException` if neither is set.

### Step 2: Execute the Build

Run the Gradle wrapper script from the repository root:

```bash
# Linux/macOS
./gradlew

# Windows
gradlew.bat
```

The build process executes the following tasks automatically:

1. **Dependency Resolution:** Downloads `org.json:json:20200518` from Maven Central ([build.gradle:37-48]())
2. **Library Copying:** Copies dependencies to `lib/` directory via the `copyToLib` task ([build.gradle:50-53]())
3. **Compilation:** Compiles Java sources using Ghidra's build infrastructure
4. **Packaging:** Creates a distribution archive in the `dist/` directory

### Build Output Structure

```
dist/
└── efiSeek-<version>.zip
    ├── extension.properties
    ├── lib/
    │   └── json-20200518.jar
    ├── data/
    │   ├── Behemotx32.gdt
    │   ├── Behemotx64.gdt
    │   └── guids-db.ini
    ├── ghidra_scripts/
    │   └── TransferEfiFilesToProject.java
    └── <compiled extension modules>
```

**Sources:** [build.gradle:1-55](), [README.md:48-51]()

---

## Installing the Extension

### Step 1: Copy Distribution Archive

After a successful build, locate the distribution archive:

```bash
dist/efiSeek-<version>.zip
```

Copy or move this file to Ghidra's extension directory:

```
<GHIDRA_INSTALL_DIR>/Extensions/Ghidra/
```

**Note:** Do not extract the archive manually. Ghidra will handle extraction during the installation process.

### Step 2: Enable Extension in Ghidra

The following diagram shows the extension activation workflow:

```mermaid
flowchart LR
    subgraph GhidraUI["Ghidra Interface"]
        Launch["Launch Ghidra"]
        Menu["File Menu"]
        Configure["Configure →<br/>Configure Extensions"]
        Dialog["Extension Manager Dialog"]
    end
    
    subgraph ExtensionList["Extension List"]
        ScanExt["Scan Extensions/ directory"]
        FindEfi["Locate efiSeek.zip"]
        ShowCheckbox["Display 'efiSeek' Checkbox"]
    end
    
    subgraph UserAction["User Action"]
        CheckBox["Check efiSeek Checkbox"]
        ClickOK["Click OK"]
    end
    
    subgraph Restart["Restart Process"]
        Prompt["Restart Required Dialog"]
        Close["Close Ghidra"]
        Reopen["Reopen Ghidra"]
        LoadExt["Load EfiSeekAnalyzer"]
    end
    
    Launch --> Menu
    Menu --> Configure
    Configure --> Dialog
    Dialog --> ScanExt
    ScanExt --> FindEfi
    FindEfi --> ShowCheckbox
    ShowCheckbox --> CheckBox
    CheckBox --> ClickOK
    ClickOK --> Prompt
    Prompt --> Close
    Close --> Reopen
    Reopen --> LoadExt
```

**Manual Steps:**

1. Launch Ghidra
2. Navigate to **File → Configure → Configure Extensions**
3. Locate `efiSeek` in the extension list
4. Check the checkbox next to `efiSeek`
5. Click **OK**
6. Restart Ghidra when prompted

After restart, the `EfiSeekAnalyzer` class will be registered with Ghidra's analysis framework.

**Sources:** [README.md:46-51]()

---

## First Run: Analyzing a UEFI Binary

### Loading a UEFI PE File

efiSeek operates on UEFI firmware binaries in Portable Executable (PE) format. The analyzer validates that files meet specific criteria before executing (see [EfiSeekAnalyzer - Plugin Entry Point](#3.1) for validation details).

**Supported File Characteristics:**

| Property | Requirement |
|----------|-------------|
| **Format** | PE (Portable Executable) |
| **Subsystem** | 10 (EFI Application), 11 (EFI Boot Service Driver), 12 (EFI Runtime Driver), or 13 (EFI ROM) |
| **Architecture** | x86 (I386) or x86-64 (AMD64) |

### Triggering Analysis

```mermaid
flowchart TB
    subgraph Import["Import UEFI Binary"]
        ImportFile["File → Import File"]
        SelectPE["Select .efi or PE file"]
        ImportDialog["Import Options Dialog"]
        ConfirmImport["Click OK"]
    end
    
    subgraph AutoAnalysis["Automatic Analysis"]
        AnalysisPrompt["Auto-Analysis Prompt"]
        PressYes["Click 'Yes'"]
        AnalyzerList["Analyzer Selection Dialog"]
    end
    
    subgraph EfiSeekExecution["efiSeek Execution"]
        CanAnalyze["EfiSeekAnalyzer.canAnalyze()<br/>PE validation"]
        IsSelected{Is efiSeek<br/>Selected?}
        RunAnalysis["EfiSeekAnalyzer.added()<br/>Execute analysis"]
    end
    
    subgraph Results["Analysis Results"]
        Annotations["Function Definitions<br/>Data Types<br/>Labels"]
        MetaBlock["metaBlock<br/>JSON Metadata"]
        CodeBrowser["View in Code Browser"]
    end
    
    ImportFile --> SelectPE
    SelectPE --> ImportDialog
    ImportDialog --> ConfirmImport
    ConfirmImport --> AnalysisPrompt
    
    AnalysisPrompt --> PressYes
    PressYes --> AnalyzerList
    AnalyzerList --> CanAnalyze
    CanAnalyze --> IsSelected
    IsSelected -->|Yes| RunAnalysis
    IsSelected -->|No| Manual["Manually check efiSeek"]
    Manual --> RunAnalysis
    
    RunAnalysis --> Annotations
    RunAnalysis --> MetaBlock
    Annotations --> CodeBrowser
    MetaBlock --> CodeBrowser
```

**Manual Steps:**

1. **Import File:**
   - Go to **File → Import File**
   - Select a UEFI firmware binary (.efi extension or PE format)
   - Confirm import options

2. **Trigger Analysis:**
   - When prompted "Would you like to analyze...", click **Yes**
   - Alternatively, press **A** or navigate to **Analysis → Auto Analyze**

3. **Verify efiSeek Selection:**
   - In the analyzer list, `EfiSeekAnalyzer` should appear automatically selected for valid UEFI PE files
   - If not selected, manually check the `efiSeek` checkbox

4. **Execute:**
   - Click **Analyze**
   - Monitor progress in the status bar

**Sources:** [README.md:54-56]()

---

## Verification and Expected Results

### Confirming Successful Analysis

After analysis completes, verify efiSeek executed correctly by checking for the following indicators:

**1. GUID Labels in Data Section**

Navigate to the `.data` or `.text` sections and look for labels following the pattern:

```
gEfi<ProtocolName>Guid
```

Example: `gEfiSmmSwDispatch2ProtocolGuid`

These labels indicate that efiSeek identified and categorized known UEFI GUIDs from the database ([guids-db.ini]()).

**2. Defined Protocol Functions**

Search for functions with signatures like:

```
EFI_STATUS LOCATE_PROTOCOL(EFI_GUID *,void *,void **)
EFI_STATUS INSTALL_PROTOCOL_INTERFACE(EFI_HANDLE *,EFI_GUID *,EFI_INTERFACE_TYPE,void *)
```

These indicate successful function definition (see [EfiSeek - Analysis Engine](#3.2)).

**3. Metadata Block Presence**

Check for a memory block named `metaBlock`:

- Open **Window → Memory Map**
- Look for an overlay block at address `0x0` named `metaBlock`
- Right-click and select **View** to inspect JSON content

The metadata structure should contain:

```json
{
  "locate protocol": { ... },
  "install protocol": { ... },
  "interrupts": {
    "child": { ... },
    "swSmi": { ... },
    "hwSmi": { ... }
  }
}
```

**4. SMI Handler Identification**

For SMM modules, check if interrupt handlers were identified:

- Look for comments indicating interrupt types (Hardware/Software/Child)
- Search for references to protocols like `SW_DISPATCH2_PROTOCOL` or `IO_TRAP_DISPATCH_PROTOCOL`

### Troubleshooting

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| **efiSeek not visible in analyzer list** | Extension not loaded | Verify extension is enabled in Configure Extensions; restart Ghidra |
| **Analyzer skipped automatically** | File not recognized as UEFI PE | Check PE subsystem value (must be 10-13); verify file is not corrupted |
| **No GUIDs identified** | Database not loaded | Verify `data/guids-db.ini` exists in extension directory |
| **No function signatures defined** | GDT files missing | Verify `data/Behemotx32.gdt` and `Behemotx64.gdt` are present |
| **Build failure** | GHIDRA_INSTALL_DIR not set | Double-check environment variable or Gradle property configuration |

**Sources:** [README.md:9-33](), [README.md:54-56]()

---

## Next Steps

After successfully installing and running efiSeek for the first time:

- **Understand UEFI Concepts:** See [UEFI and Firmware Analysis Concepts](#1.2) for background on GUIDs, protocols, and SMI handlers
- **Explore Analysis Results:** Review [Protocol Analysis](#3.2.2) and [SMI Handler Detection](#3.2.3) to understand what efiSeek discovered
- **Automate Workflows:** Learn about batch processing with [TransferEfiFilesToProject](#5.1) for organizing large firmware collections
- **Extend Functionality:** Consult the [Development Guide](#7) if you want to add custom protocol definitions or modify analysis behavior

**Sources:** [README.md:1-62]()

---

# Page: UEFI and Firmware Analysis Concepts

# UEFI and Firmware Analysis Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)
- [src/main/java/efiSeek/Guid.java](src/main/java/efiSeek/Guid.java)

</details>



This page provides essential background on Unified Extensible Firmware Interface (UEFI) firmware architecture and the specific constructs that efiSeek targets for analysis. Understanding these concepts is prerequisite to comprehending how efiSeek identifies and categorizes firmware components.

For information about how efiSeek implements analysis of these constructs, see [EfiSeek - Analysis Engine](#3.2). For details on the data resources used during analysis, see [GUID Database](#6.2) and [GDT Type Definition Archives](#6.1).

---

## UEFI Firmware Architecture

UEFI firmware consists of modular components stored as Portable Executable (PE) format binaries with specialized subsystem codes that distinguish them from standard Windows executables.

### PE Format and Subsystem Codes

UEFI modules use PE subsystem codes 10-13 to indicate their execution environment:

| Subsystem Code | Description | Purpose |
|----------------|-------------|---------|
| 10 | EFI Application | Bootable applications (e.g., OS loaders) |
| 11 | EFI Boot Service Driver | Drivers available during boot |
| 12 | EFI Runtime Driver | Drivers that persist after OS handoff |
| 13 | EFI ROM Image | Firmware stored in ROM |

The analyzer validates these codes to ensure only genuine UEFI binaries are processed [src/main/java/efiSeek/EfiSeekAnalyzer.java:48-54]().

### Image Base Relocation

UEFI modules are typically compiled to load at address `0x0`, but efiSeek relocates them to base address `0x80000000` during analysis to simplify addressing and avoid conflicts with Ghidra's internal memory structures [src/main/java/efiSeek/EfiSeekAnalyzer.java:66-73]().

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:1-100]()

---

## GUIDs: Protocol Identification

Globally Unique Identifiers (GUIDs) are the fundamental mechanism for identifying protocols, services, and handlers in UEFI firmware. Each GUID is a 128-bit (16-byte) value with a specific byte layout.

### GUID Structure

```mermaid
graph LR
    subgraph "GUID Byte Layout (16 bytes)"
        Data1["data1<br/>(4 bytes)<br/>DWORD"]
        Data2["data2<br/>(2 bytes)<br/>WORD"]
        Data3["data3<br/>(2 bytes)<br/>WORD"]
        Data4["data4<br/>(8 bytes)<br/>BYTE[8]"]
    end
    
    Data1 --> String["String Format:<br/>XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"]
    Data2 --> String
    Data3 --> String
    Data4 --> String
    
    String --> Example["Example:<br/>296B43AA-3A45-4A2D-A019-53F270CE71D6<br/>(EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID)"]
```

### Guid Class Implementation

The `Guid` class handles conversion between byte arrays and human-readable string format:

**Construction from bytes:** [src/main/java/efiSeek/Guid.java:25-33]()
- Reads 4 bytes for `data1` with little-endian byte ordering
- Reads 2 bytes each for `data2` and `data3`
- Reads 8 bytes for `data4` array

**String conversion:** [src/main/java/efiSeek/Guid.java:65-90]()
- Serializes fields to canonical format with hyphens at positions 4, 6, 8, and 10
- Handles byte-order reversal for proper display

### GUID Discovery in Memory

```mermaid
flowchart TB
    Memory["Firmware Memory<br/>(PE Binary)"]
    
    Scanner["Memory Scanner<br/>4-byte aligned scan"]
    
    GuidDB[("GUID Database<br/>guids-db.ini")]
    
    Validation{"GUID != 00000000-<br/>0000-0000-0000-<br/>000000000000?"}
    
    Lookup{"Known GUID<br/>in Database?"}
    
    Categorize["Categorize by Protocol Name"]
    
    Define["Define EFI_GUID Data Type<br/>at Address"]
    
    Memory --> Scanner
    Scanner --> Validation
    Validation -->|Yes| Lookup
    Validation -->|No| Scanner
    Lookup -->|Yes| Categorize
    Lookup -->|No| Scanner
    Categorize --> Define
    
    GuidDB --> Lookup
```

The `findGuids()` method scans memory at 4-byte intervals [src/main/java/efiSeek/EfiSeek.java:134-214](), extracts 16-byte sequences, and compares them against known protocol GUIDs loaded from `guids-db.ini` [src/main/java/efiSeek/EfiSeek.java:108-132]().

**Sources:** [src/main/java/efiSeek/Guid.java:1-102](), [src/main/java/efiSeek/EfiSeek.java:134-214]()

---

## Protocols and Service Tables

Protocols are the primary abstraction for service interfaces in UEFI. Firmware modules interact with protocols through well-defined API calls tracked by efiSeek.

### Protocol Discovery Methods

```mermaid
graph TB
    subgraph "Protocol Access Patterns"
        LocateAPI["LOCATE_PROTOCOL API Call<br/>(EFI_LOCATE_PROTOCOL)"]
        InstallAPI["INSTALL_PROTOCOL_INTERFACE API Call<br/>(EFI_INSTALL_PROTOCOL_INTERFACE)"]
        NotifyAPI["REGISTER_PROTOCOL_NOTIFY API Call<br/>(EFI_SMM_REGISTER_PROTOCOL_NOTIFY)"]
    end
    
    subgraph "Detection via Pcode Analysis"
        Decompile["Decompile Function"]
        MatchCallind["Match CALLIND Pcode<br/>with Function Type"]
        ExtractParams["Extract Parameters:<br/>- GUID pointer<br/>- Interface pointer<br/>- Handler pointer"]
    end
    
    subgraph "Results"
        TypeInterface["Apply Protocol Type<br/>to Interface Variable"]
        DefineHandler["Define Handler Function<br/>Signature"]
        StoreJSON["Store in JSON Metadata:<br/>- Protocol name<br/>- GUID value<br/>- Function offset"]
    end
    
    LocateAPI --> Decompile
    InstallAPI --> Decompile
    NotifyAPI --> Decompile
    
    Decompile --> MatchCallind
    MatchCallind --> ExtractParams
    ExtractParams --> TypeInterface
    ExtractParams --> DefineHandler
    TypeInterface --> StoreJSON
    DefineHandler --> StoreJSON
```

### System Table Hierarchy

UEFI system tables provide access to boot and runtime services:

| Table | Type | Purpose | efiSeek Handling |
|-------|------|---------|------------------|
| `EFI_SYSTEM_TABLE` | Root structure | Entry point for all services | Defined at module entry point [src/main/java/efiSeek/EfiSeek.java:216-221]() |
| `EFI_BOOT_SERVICES` | Service table | Functions available during boot (LocateProtocol, InstallProtocolInterface) | Accessed via SystemTable pointer |
| `EFI_RUNTIME_SERVICES` | Service table | Functions persisting after OS handoff | Accessed via SystemTable pointer |
| `EFI_SMM_SYSTEM_TABLE2` | SMM-specific | System Management Mode services | Tracked via `getSmstLocation2()` [src/main/java/efiSeek/EfiSeek.java:223-240]() |

The `forwardSystemTable()` method [src/main/java/efiSeek/EfiSeek.java:739-747]() uses parameter forwarding to propagate the SystemTable pointer through the call graph, enabling detection of service table usage in called functions.

### Protocol Analysis Examples

**LOCATE_PROTOCOL Detection:** [src/main/java/efiSeek/EfiSeek.java:247-290]()
- Matches `EFI_LOCATE_PROTOCOL` function type in CALLIND operations
- Extracts GUID from input parameter 1
- Applies protocol data type to output parameter 3
- Records protocol name, GUID, and function location in `locateProtocol` JSON object

**INSTALL_PROTOCOL_INTERFACE Detection:** [src/main/java/efiSeek/EfiSeek.java:292-351]()
- Matches `EFI_INSTALL_PROTOCOL_INTERFACE` function type
- Defines handle variable at parameter 1
- Extracts GUID from parameter 2
- Defines protocol structure at parameter 4
- Records installation details in `installProtocol` JSON object

**Sources:** [src/main/java/efiSeek/EfiSeek.java:216-351](), [src/main/java/efiSeek/EfiSeek.java:739-747]()

---

## SMI Handlers and System Management Mode

System Management Interrupts (SMI) trigger transitions to System Management Mode (SMM), a privileged execution environment used for low-level system management tasks like power management and security enforcement. SMI handlers are categorized by their trigger mechanism.

### SMI Handler Taxonomy

```mermaid
graph TB
    SMI["SMI Handlers"]
    
    HW["Hardware SMI<br/>(hwSmi)"]
    SW["Software SMI<br/>(swSmi)"]
    Child["Child SMI<br/>(childSmi)"]
    
    SMI --> HW
    SMI --> SW
    SMI --> Child
    
    subgraph "Hardware Triggers"
        GPI["GPI (General Purpose Input)<br/>EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID"]
        ICHN["ICHN (ICH Northbridge)<br/>EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID"]
        IOTrap["IO Trap<br/>EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID"]
        PerTimer["Periodic Timer<br/>EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID"]
        PwrBtn["Power Button<br/>EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID"]
        SX["S-State Transition<br/>EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID"]
        USB["USB Event<br/>EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID"]
    end
    
    subgraph "Software Trigger"
        SwDisp["Software Dispatch<br/>EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID<br/>(Triggered via OUT instruction)"]
    end
    
    subgraph "Child Registration"
        ChildReg["Child Interrupt Register<br/>EFI_SMM_INTERRUPT_REGISTER<br/>(Nested handler registration)"]
    end
    
    HW --> GPI
    HW --> ICHN
    HW --> IOTrap
    HW --> PerTimer
    HW --> PwrBtn
    HW --> SX
    HW --> USB
    
    SW --> SwDisp
    Child --> ChildReg
```

### Handler Detection Mechanisms

**Pattern Matching via GUID Presence:**

The `findGuids()` method [src/main/java/efiSeek/EfiSeek.java:149-205]() categorizes handlers based on known protocol GUIDs found in memory:

```
EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID → hwSmi.gpiHandler = true
EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID → swSmi.swSmiHandler = true
```

**Function Signature Matching:**

The `Reg2()` method [src/main/java/efiSeek/EfiSeek.java:353-435]() identifies handler registration calls by matching CALLIND operations against register function signatures:

| Register Function Type | Handler Type | Signature Applied |
|------------------------|--------------|-------------------|
| `EFI_SMM_POWER_BUTTON_REGISTER2` | Hardware | `EFI_SMM_HANDLER_ENTRY_POINT2` |
| `EFI_SMM_SW_REGISTER2` | Software | `EFI_SMM_HANDLER_ENTRY_POINT2` |
| `EFI_SMM_IO_TRAP_DISPATCH2_REGISTER` | Hardware | `EFI_SMM_HANDLER_ENTRY_POINT2` |

The handler function pointer (parameter 2 of register call) is extracted, and the appropriate function definition is applied [src/main/java/efiSeek/EfiSeek.java:409-419]().

**Child Handler Registration:**

The `childIterReg()` method [src/main/java/efiSeek/EfiSeek.java:437-483]() specifically handles `EFI_SMM_INTERRUPT_REGISTER` calls, which allow child SMM modules to register nested interrupt handlers with a parent dispatcher.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:149-214](), [src/main/java/efiSeek/EfiSeek.java:353-483]()

---

## Analysis Challenges

UEFI firmware presents unique reverse engineering obstacles that necessitate specialized tooling like efiSeek:

### Indirect Function Calls

UEFI APIs are accessed through function pointers in service tables rather than direct calls. Example call pattern:

```
SystemTable->BootServices->LocateProtocol(guid, NULL, &interface);
```

This manifests in disassembly as indirect calls (CALLIND in Ghidra's Pcode representation) that require type information to interpret correctly. The `defineUefiFunctions()` method [src/main/java/efiSeek/EfiSeek.java:592-691]() decompiles all functions and matches CALLIND operations against known UEFI function signatures from the `uefiFuncList` array [src/main/java/efiSeek/EfiSeek.java:73-74]().

### Parameter Propagation

The SystemTable pointer passed to a module's entry point must be traced through the call graph to identify service table usage in nested functions. The `FuncParamForwarding` class (see [Parameter Tracking](#4.1)) implements this inter-procedural analysis.

### Function Signature Recovery

When indirect calls have incorrect parameter counts due to incomplete decompilation, the `checkFuncParams()` method [src/main/java/efiSeek/EfiSeek.java:508-551]() attempts recovery by:
1. Detecting parameter count mismatches
2. Overriding the call signature using `HighFunctionDBUtil.writeOverride()` [src/main/java/efiSeek/EfiSeek.java:535]()
3. Re-decompiling to obtain corrected Pcode [src/main/java/efiSeek/EfiSeek.java:544]()

### Type System Complexity

UEFI defines hundreds of protocol structures, each with specific semantics. efiSeek loads architecture-specific type archives (Behemotx32.gdt, Behemotx64.gdt) containing these definitions [src/main/java/efiSeek/EfiSeek.java:84-90]() and applies them to discovered protocols, transforming opaque pointers into typed structures that enable meaningful analysis.

### GUID Proliferation

With thousands of vendor-specific GUIDs in use across different firmware implementations, maintaining an up-to-date GUID database is essential. The `guids-db.ini` file contains mappings categorized by vendor (EDK, AMI, Intel, etc.) [src/main/java/efiSeek/EfiSeek.java:120-128](), enabling efiSeek to provide human-readable names for discovered protocols.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:73-132](), [src/main/java/efiSeek/EfiSeek.java:508-691]()

---

## Summary

UEFI firmware analysis requires understanding of:
- **PE format specializations:** Subsystem codes 10-13 identify UEFI binaries
- **GUID structure:** 128-bit identifiers with specific byte layout (data1-data4)
- **Protocol mechanisms:** LOCATE_PROTOCOL and INSTALL_PROTOCOL_INTERFACE API patterns
- **System tables:** Hierarchical service table architecture (SystemTable → BootServices/RuntimeServices)
- **SMI handler types:** Hardware, software, and child interrupt handlers with distinct registration patterns
- **Analysis obstacles:** Indirect calls, parameter propagation, and type recovery challenges

efiSeek automates these analysis tasks through pattern matching, Pcode analysis, and type system integration, transforming raw UEFI binaries into annotated, semantically-rich representations suitable for security research and vulnerability analysis.

**Sources:** [README.md:1-62](), [src/main/java/efiSeek/EfiSeek.java:1-760]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)
- [src/main/java/efiSeek/EfiSeekAnalyzer.java](src/main/java/efiSeek/EfiSeekAnalyzer.java)
- [src/main/java/efiSeek/EfiUtils.java](src/main/java/efiSeek/EfiUtils.java)

</details>



This document describes the high-level architecture of efiSeek, focusing on how its components interact within the Ghidra extension framework. It covers the three-layer system design (Integration Layer, Core Engine, and Support Infrastructure), the relationships between major classes, and how data flows through the analysis pipeline.

For detailed information about the sequential stages of analysis execution, see [Analysis Pipeline](#2.1). For information about how results are persisted and retrieved, see [Metadata Storage System](#2.2).

## System Layers

efiSeek is organized into three architectural layers that separate concerns and enable modularity:

### Integration Layer

The `EfiSeekAnalyzer` class serves as the plugin entry point, extending Ghidra's `AbstractAnalyzer` framework. It validates that the loaded binary is a UEFI firmware module by checking the PE subsystem code (must be 10-13), detects the target architecture (x86 or x64), and orchestrates the analysis sequence.

**Key Responsibilities:**
- PE format validation via `canAnalyze()` method
- Architecture detection from NT header machine type
- Image base relocation to `0x80000000`
- GDT archive selection (`Behemotx32.gdt` or `Behemotx64.gdt`)
- Delegation to core analysis engine

### Core Engine

The `EfiSeek` class, extending `EfiUtils`, contains the primary UEFI-specific analysis logic. It performs GUID discovery, protocol identification, SMI handler detection, and consolidates findings into structured metadata.

**Key Responsibilities:**
- Scanning memory for 16-byte GUID patterns
- Identifying UEFI API calls via Pcode analysis
- Detecting and categorizing SMI handlers (hardware, software, child)
- Tracking system table forwarding
- Creating and persisting JSON metadata in the `metaBlock`

### Support Infrastructure

Specialized helper classes provide reusable analysis primitives:

| Class | Purpose | Location |
|-------|---------|----------|
| `EfiUtils` | Base class providing Ghidra API abstractions | [src/main/java/efiSeek/EfiUtils.java]() |
| `FuncParamForwarding` | Parameter tracking through call graph | See [Parameter Tracking](#4.1) |
| `VarnodeConverter` | Pcode varnode interpretation | See [Pcode Analysis](#4.2) |
| `Guid` | GUID representation and conversion | See [GUID Representation](#4.3) |

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-139](), [src/main/java/efiSeek/EfiSeek.java:54-106](), [src/main/java/efiSeek/EfiUtils.java:46]()

## Component Interaction

The following diagram shows how the major classes interact during analysis, using actual class and method names from the codebase:

```mermaid
graph TB
    subgraph Ghidra["Ghidra Framework"]
        AbstractAnalyzer["AbstractAnalyzer"]
        FlatProgramAPI["FlatProgramAPI"]
        Program["Program"]
        DecompInterface["DecompInterface"]
    end
    
    subgraph IntegrationLayer["Integration Layer"]
        EfiSeekAnalyzer["EfiSeekAnalyzer<br/>canAnalyze()<br/>added()"]
    end
    
    subgraph CoreEngine["Core Engine"]
        EfiUtils["EfiUtils<br/>defineData()<br/>defineVar()<br/>createFunctionFormDifinition()"]
        EfiSeek["EfiSeek<br/>findGuids()<br/>defineUefiFunctions()<br/>forwardSystemTable()<br/>updateMemBlockPermission()"]
    end
    
    subgraph AnalysisComponents["Analysis Components"]
        FuncParamForwarding["FuncParamForwarding<br/>forward()"]
        VarnodeConverter["VarnodeConverter<br/>newVarnode()<br/>isGlobal()<br/>isLocal()"]
        Guid["Guid<br/>toString()<br/>toRaw()"]
    end
    
    subgraph DataResources["Data Resources"]
        GDT["Behemotx32.gdt<br/>Behemotx64.gdt"]
        GuidDB["guids-db.ini"]
        MetaBlock["metaBlock<br/>Memory Block"]
    end
    
    AbstractAnalyzer --> EfiSeekAnalyzer
    FlatProgramAPI --> EfiUtils
    EfiUtils --> EfiSeek
    
    EfiSeekAnalyzer -->|"instantiates"| EfiSeek
    EfiSeekAnalyzer -->|"loads"| GDT
    
    EfiSeek -->|"uses"| VarnodeConverter
    EfiSeek -->|"creates"| FuncParamForwarding
    EfiSeek -->|"identifies"| Guid
    EfiSeek -->|"parses"| GuidDB
    EfiSeek -->|"reads/writes"| MetaBlock
    
    FuncParamForwarding -->|"uses"| DecompInterface
    FuncParamForwarding -->|"uses"| EfiUtils
    
    Program -->|"analyzed by"| EfiSeekAnalyzer
```

**Analysis Flow:**

1. Ghidra invokes `EfiSeekAnalyzer.canAnalyze()` to validate PE format and subsystem code
2. If valid, `EfiSeekAnalyzer.added()` instantiates `EfiSeek` with selected GDT file
3. `EfiSeek` loads UEFI type definitions and GUID database during construction
4. Sequential analysis methods execute: `updateMemBlockPermission()`, `findGuids()`, `forwardSystemTable()`, `defineUefiFunctions()`
5. Analysis results are consolidated into JSON and stored in `metaBlock` memory block

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138](), [src/main/java/efiSeek/EfiSeek.java:76-106]()

## Class Architecture

The inheritance hierarchy and composition relationships define the structural organization:

```mermaid
classDiagram
    class AbstractAnalyzer {
        <<Ghidra Framework>>
        +canAnalyze() boolean
        +added() boolean
    }
    
    class FlatProgramAPI {
        <<Ghidra Framework>>
        +createData()
        +createLabel()
        +getFunctionAt()
    }
    
    class EfiSeekAnalyzer {
        -String gdtFileName
        -NTHeader ntHeader
        +canAnalyze() boolean
        +added() boolean
    }
    
    class EfiUtils {
        <<abstract>>
        +defineData()
        +defineVar()
        +createFunctionFormDifinition()
        +getEntryPoint()
        +readAddr()
    }
    
    class EfiSeek {
        -Memory mem
        -HashMap~String,String~ guids
        -JSONObject meta
        -VarnodeConverter varnodeConverter
        +findGuids()
        +defineUefiFunctions()
        +forwardSystemTable()
        +updateMemBlockPermission()
        -locateProtocol()
        -installProtocol()
        -Reg2()
        -childIterReg()
        -createMeta()
        -saveMeta()
        -getMeta()
    }
    
    class FuncParamForwarding {
        -DecompInterface decomp
        -HashSet~String~ functions
        +forward()
    }
    
    class VarnodeConverter {
        -Address addr
        -Variable finalVar
        -ArrayList~Long~ offset
        +newVarnode()
        +isGlobal()
        +isLocal()
        +isRef()
    }
    
    class Guid {
        -int data1
        -short data2
        -short data3
        -byte[] data4
        +Guid(byte[])
        +Guid(String)
        +toString()
        +toRaw()
    }
    
    AbstractAnalyzer <|-- EfiSeekAnalyzer
    FlatProgramAPI <|-- EfiUtils
    EfiUtils <|-- EfiSeek
    
    EfiSeekAnalyzer --> EfiSeek : creates
    EfiSeek --> VarnodeConverter : uses
    EfiSeek --> FuncParamForwarding : creates
    EfiSeek --> Guid : identifies
    FuncParamForwarding --> EfiUtils : inherits from
```

**Design Patterns:**

- **Template Method**: `EfiSeekAnalyzer.added()` defines the analysis sequence skeleton, delegating specialized operations to `EfiSeek`
- **Strategy**: Analysis components (`VarnodeConverter`, `FuncParamForwarding`) provide interchangeable algorithms for specific tasks
- **Facade**: `EfiUtils` simplifies Ghidra's complex API into domain-specific operations

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-50](), [src/main/java/efiSeek/EfiUtils.java:46](), [src/main/java/efiSeek/EfiSeek.java:54-72]()

## Data Flow and Analysis Pipeline

Data flows through efiSeek in distinct phases, from binary input to annotated Ghidra program and persistent metadata:

```mermaid
flowchart LR
    subgraph Input
        PE["PE Binary"]
        GDT_Files["GDT Archives"]
        GUID_DB["guids-db.ini"]
    end
    
    subgraph Validation
        canAnalyze["EfiSeekAnalyzer<br/>canAnalyze()"]
        PECheck{"PE Subsystem<br/>10-13?"}
    end
    
    subgraph Initialization
        added["EfiSeekAnalyzer<br/>added()"]
        SetImageBase["Set Image Base<br/>0x80000000"]
        LoadGDT["Load UEFI Types"]
        ParseGUIDs["Parse GUID DB"]
    end
    
    subgraph CoreAnalysis["Core Analysis Methods"]
        UpdatePerms["updateMemBlockPermission()"]
        FindGUIDs["findGuids()"]
        ForwardST["forwardSystemTable()"]
        DefineUEFI["defineUefiFunctions()"]
    end
    
    subgraph Output
        Annotations["Ghidra Annotations<br/>Functions, Data, Labels"]
        MetaJSON["JSON Metadata"]
        MetaBlock_Out["metaBlock<br/>Memory Block"]
    end
    
    PE --> canAnalyze
    canAnalyze --> PECheck
    PECheck -->|Valid| added
    PECheck -->|Invalid| Reject[Rejected]
    
    added --> SetImageBase
    SetImageBase --> LoadGDT
    GDT_Files --> LoadGDT
    LoadGDT --> ParseGUIDs
    GUID_DB --> ParseGUIDs
    
    ParseGUIDs --> UpdatePerms
    UpdatePerms --> FindGUIDs
    FindGUIDs --> ForwardST
    ForwardST --> DefineUEFI
    
    DefineUEFI --> Annotations
    DefineUEFI --> MetaJSON
    MetaJSON --> MetaBlock_Out
```

**Phase Descriptions:**

| Phase | Methods | Purpose |
|-------|---------|---------|
| Validation | `canAnalyze()` [EfiSeekAnalyzer.java:58-89]() | Filters non-UEFI binaries |
| Initialization | `added()` [EfiSeekAnalyzer.java:97-138]() | Configures architecture-specific settings |
| Memory Setup | `updateMemBlockPermission()` [EfiSeek.java:749-759]() | Enables write permissions for all blocks |
| GUID Scanning | `findGuids()` [EfiSeek.java:134-214]() | Identifies protocol GUIDs and SMI types |
| Parameter Tracking | `forwardSystemTable()` [EfiSeek.java:739-747]() | Propagates SystemTable pointer |
| Function Analysis | `defineUefiFunctions()` [EfiSeek.java:592-691]() | Decompiles functions, matches API patterns |
| Metadata Storage | `createMeta()`, `saveMeta()` [EfiSeek.java:693-737]() | Persists results to `metaBlock` |

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138](), [src/main/java/efiSeek/EfiSeek.java:134-214](), [src/main/java/efiSeek/EfiSeek.java:592-691]()

## UEFI Construct Detection Strategy

efiSeek employs multiple detection techniques to identify UEFI constructs within firmware binaries:

```mermaid
graph TB
    subgraph MemoryScan["Memory Scanning"]
        FindGUIDs["findGuids()<br/>Scan for 16-byte patterns"]
        GUIDMatch{"Match against<br/>guids-db.ini?"}
    end
    
    subgraph PcodeAnalysis["Pcode Analysis"]
        DefineUEFI["defineUefiFunctions()<br/>Decompile all functions"]
        FindCALLIND["Find CALLIND opcodes"]
        MatchType{"Match function<br/>pointer type?"}
    end
    
    subgraph ConstructHandlers["Construct Handlers"]
        LocateProto["locateProtocol()<br/>LOCATE_PROTOCOL"]
        InstallProto["installProtocol()<br/>INSTALL_PROTOCOL_INTERFACE"]
        Reg2["Reg2()<br/>Hardware/Software SMI"]
        ChildReg["childIterReg()<br/>INTERRUPT_REGISTER"]
        RegNotify["regProtocolNotify()<br/>REGISTER_PROTOCOL_NOTIFY"]
    end
    
    subgraph Results
        SMICategory["SMI Categorization<br/>hwSmi, swSmi, childSmi"]
        ProtocolMeta["Protocol Metadata<br/>locateProtocol, installProtocol"]
        FuncAnnotations["Function Signatures<br/>Data Type Definitions"]
    end
    
    FindGUIDs --> GUIDMatch
    GUIDMatch -->|Yes| SMICategory
    GUIDMatch -->|No| Skip1[Skip]
    
    DefineUEFI --> FindCALLIND
    FindCALLIND --> MatchType
    
    MatchType -->|"EFI_LOCATE_PROTOCOL"| LocateProto
    MatchType -->|"EFI_INSTALL_PROTOCOL_INTERFACE"| InstallProto
    MatchType -->|"*_REGISTER2"| Reg2
    MatchType -->|"EFI_SMM_INTERRUPT_REGISTER"| ChildReg
    MatchType -->|"EFI_REGISTER_PROTOCOL_NOTIFY"| RegNotify
    
    LocateProto --> ProtocolMeta
    InstallProto --> ProtocolMeta
    Reg2 --> SMICategory
    ChildReg --> SMICategory
    RegNotify --> FuncAnnotations
    
    ProtocolMeta --> FuncAnnotations
    SMICategory --> FuncAnnotations
```

**Detection Methods:**

1. **Pattern Matching**: `findGuids()` scans memory in 4-byte increments, reading 16-byte sequences and comparing against the parsed GUID database [EfiSeek.java:134-214]()

2. **Type-Based Matching**: `defineUefiFunctions()` decompiles all functions, iterates through Pcode operations to find `CALLIND` opcodes, and checks if the function pointer's data type name matches known UEFI API patterns [EfiSeek.java:592-691]()

3. **Parameter Analysis**: Once an API call is identified, specialized handlers (`locateProtocol()`, `installProtocol()`, `Reg2()`, etc.) use `VarnodeConverter` to interpret parameters and extract semantic information

Sources: [src/main/java/efiSeek/EfiSeek.java:134-214](), [src/main/java/efiSeek/EfiSeek.java:592-691](), [src/main/java/efiSeek/EfiSeek.java:247-290](), [src/main/java/efiSeek/EfiSeek.java:353-435]()

## Integration with Ghidra Framework

efiSeek integrates tightly with Ghidra's extension points and APIs:

**Extension Points:**

| Ghidra API | efiSeek Usage | Implementation |
|------------|---------------|----------------|
| `AbstractAnalyzer` | Plugin registration and lifecycle | `EfiSeekAnalyzer` extends this class [EfiSeekAnalyzer.java:41]() |
| `FlatProgramAPI` | Program manipulation helpers | `EfiUtils` extends this class [EfiUtils.java:46]() |
| `DecompInterface` | Function decompilation | Used in `defineUefiFunctions()` [EfiSeek.java:594]() |
| `HighFunction` | Pcode IR access | Accessed via `DecompileResults` [EfiSeek.java:606]() |
| `DataTypeManager` | Type definition management | Loads GDT archives [EfiSeek.java:84-90]() |
| `MemoryBlock` | Custom memory regions | `metaBlock` storage [EfiSeek.java:706-737]() |

**Analysis Registration:**

efiSeek registers as a `BYTE_ANALYZER` type analyzer [EfiSeekAnalyzer.java:48-49](), meaning it analyzes raw byte content rather than higher-level constructs. The `getDefaultEnablement()` method returns `true`, making the analyzer run automatically on all applicable programs [EfiSeekAnalyzer.java:53-55]().

**Program Modification:**

All program modifications occur through Ghidra's transaction system. `EfiUtils` provides convenience methods that handle transaction management implicitly:
- `defineData()` creates typed data definitions [EfiUtils.java:48-83]()
- `defineVar()` sets variable names and types [EfiUtils.java:85-90]()
- `createFunctionFormDifinition()` creates or updates function signatures [EfiUtils.java:134-165]()

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-55](), [src/main/java/efiSeek/EfiUtils.java:46-165](), [src/main/java/efiSeek/EfiSeek.java:84-90](), [src/main/java/efiSeek/EfiSeek.java:592-691]()

## Metadata Persistence Architecture

Analysis results are stored in a custom memory block for persistence and automation:

```mermaid
flowchart TB
    subgraph AnalysisPhase["Analysis Phase"]
        LocateProtoJSON["locateProtocol<br/>JSONObject"]
        InstallProtoJSON["installProtocol<br/>JSONObject"]
        InterruptsJSON["interrupts<br/>JSONObject"]
        ChildSmiJSON["childSmi<br/>JSONObject"]
        SwSmiJSON["swSmi<br/>JSONObject"]
        HwSmiJSON["hwSmi<br/>JSONObject"]
    end
    
    subgraph Consolidation["createMeta()"]
        MetaJSON["meta<br/>JSONObject"]
    end
    
    subgraph Persistence["saveMeta()"]
        MetaBlock["metaBlock<br/>Memory Block<br/>Address: 0x0<br/>Overlay"]
    end
    
    subgraph Retrieval["getMeta()"]
        ReadBlock["Read metaBlock bytes"]
        ParseJSON["Parse JSON string"]
        PopulateObjects["Populate member variables"]
    end
    
    LocateProtoJSON --> MetaJSON
    InstallProtoJSON --> MetaJSON
    InterruptsJSON --> MetaJSON
    
    ChildSmiJSON --> InterruptsJSON
    SwSmiJSON --> InterruptsJSON
    HwSmiJSON --> InterruptsJSON
    
    MetaJSON --> MetaBlock
    
    MetaBlock --> ReadBlock
    ReadBlock --> ParseJSON
    ParseJSON --> PopulateObjects
```

**Metadata Lifecycle:**

1. **Accumulation**: During analysis, methods like `locateProtocol()` and `Reg2()` populate individual `JSONObject` instances with discoveries [EfiSeek.java:285-289](), [EfiSeek.java:424-434]()

2. **Consolidation**: `createMeta()` merges all JSON objects into a hierarchical structure [EfiSeek.java:693-703]()

3. **Serialization**: `saveMeta()` converts the JSON to a byte array and creates an overlay memory block named "metaBlock" at address `0x0` [EfiSeek.java:727-737]()

4. **Deserialization**: On subsequent runs, `getMeta()` checks for existing `metaBlock`, reads its bytes, and reconstructs the JSON objects [EfiSeek.java:705-725]()

This design enables incremental analysis (results persist across Ghidra sessions) and headless automation (scripts can read metadata without re-analyzing).

Sources: [src/main/java/efiSeek/EfiSeek.java:63-69](), [src/main/java/efiSeek/EfiSeek.java:693-737]()

---

# Page: Analysis Pipeline

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)
- [src/main/java/efiSeek/EfiSeekAnalyzer.java](src/main/java/efiSeek/EfiSeekAnalyzer.java)

</details>



This document provides a detailed walkthrough of efiSeek's analysis pipeline, from initial PE validation through GUID discovery, function analysis, and metadata storage. The pipeline is orchestrated by the `EfiSeekAnalyzer` class and executed by the `EfiSeek` analysis engine.

For information about the metadata storage format and persistence mechanisms, see [Metadata Storage System](#2.2). For details on individual analysis components like parameter tracking, see [FuncParamForwarding](#4.1) and [VarnodeConverter](#4.2).

## Pipeline Overview

The analysis pipeline consists of four major stages that execute sequentially when a UEFI firmware binary is loaded into Ghidra:

| Stage | Phase | Key Operations | Primary Classes |
|-------|-------|----------------|-----------------|
| 1 | **Validation** | PE format check, UEFI subsystem validation | `EfiSeekAnalyzer.canAnalyze()` |
| 2 | **Setup** | Architecture detection, type loading, image base relocation | `EfiSeekAnalyzer.added()` |
| 3 | **Analysis** | Memory permissions, GUID scanning, system table forwarding, function analysis | `EfiSeek` methods |
| 4 | **Output** | Metadata consolidation, JSON serialization, metaBlock storage | `EfiSeek.createMeta()`, `EfiSeek.saveMeta()` |

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-139](), [src/main/java/efiSeek/EfiSeek.java:54-760]()

## Pipeline Execution Flow

```mermaid
flowchart TD
    Start["Ghidra loads PE binary"]
    
    subgraph Validation["Stage 1: Validation"]
        CheckPE["canAnalyze()<br/>Check PE format"]
        ReadNT["Read NT Header<br/>from memory blocks"]
        CheckSub{"Subsystem<br/>10-13?"}
    end
    
    subgraph Setup["Stage 2: Setup"]
        CheckArch{"Machine type?"}
        LoadGDT32["Load Behemotx32.gdt"]
        LoadGDT64["Load Behemotx64.gdt"]
        SetBase["Set image base<br/>to 0x80000000"]
        LoadTypes["Load UEFI types into<br/>DataTypeManager"]
        InitEfiSeek["Instantiate EfiSeek"]
    end
    
    subgraph Analysis["Stage 3: Analysis"]
        UpdatePerms["updateMemBlockPermission()<br/>Set RWX on memory blocks"]
        FindGuids["findGuids()<br/>Scan for 16-byte GUIDs"]
        ForwardSysTable["forwardSystemTable()<br/>Trace SystemTable parameter"]
        DefineFunc["defineUefiFunctions()<br/>Analyze UEFI API calls"]
    end
    
    subgraph Output["Stage 4: Output"]
        CreateMeta["createMeta()<br/>Consolidate JSON objects"]
        SaveMeta["saveMeta()<br/>Serialize to metaBlock"]
    end
    
    Start --> CheckPE
    CheckPE --> ReadNT
    ReadNT --> CheckSub
    CheckSub -->|"Yes"| CheckArch
    CheckSub -->|"No"| Reject["Analysis rejected"]
    
    CheckArch -->|"AMD64"| LoadGDT64
    CheckArch -->|"I386"| LoadGDT32
    LoadGDT64 --> SetBase
    LoadGDT32 --> SetBase
    SetBase --> LoadTypes
    LoadTypes --> InitEfiSeek
    
    InitEfiSeek --> UpdatePerms
    UpdatePerms --> FindGuids
    FindGuids --> ForwardSysTable
    ForwardSysTable --> DefineFunc
    
    DefineFunc --> CreateMeta
    CreateMeta --> SaveMeta
    SaveMeta --> Complete["Analysis complete"]
```

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:58-138](), [src/main/java/efiSeek/EfiSeek.java:122-137]()

## Stage 1: Validation

The validation stage ensures that only UEFI firmware binaries are analyzed. This occurs in the `canAnalyze()` method before any analysis resources are allocated.

### PE Format Verification

The analyzer first checks that the executable format is PE:

```
program.getExecutableFormat().equals(PeLoader.PE_NAME)
```

If this check fails, analysis is rejected immediately.

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:59-61]()

### UEFI Subsystem Detection

UEFI firmware binaries use specific PE subsystem codes that distinguish them from standard Windows executables:

| Subsystem Code | UEFI Type |
|----------------|-----------|
| 10 | EFI Application |
| 11 | EFI Boot Service Driver |
| 12 | EFI Runtime Driver |
| 13 | EFI ROM |

The analyzer reads the NT header from memory and extracts the subsystem code:

```mermaid
graph LR
    A["Read memory blocks<br/>into byte array"] --> B["Create BinaryReader"]
    B --> C["Read NT header offset<br/>at 0x3C"]
    C --> D["Parse NTHeader"]
    D --> E["Extract OptionalHeader"]
    E --> F["Check subsystem<br/>value"]
    F -->|"10-13"| G["Validation passes"]
    F -->|"Other"| H["Validation fails"]
```

The NT header is preserved in the `ntHeader` field for use in the setup stage.

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:63-89]()

## Stage 2: Setup

Once validation passes, the setup stage prepares the analysis environment. This occurs in the `added()` method of `EfiSeekAnalyzer`.

### Architecture Detection and GDT Selection

The analyzer determines the target architecture from the NT header's machine field and selects the appropriate Ghidra Data Type (GDT) archive:

| Machine Constant | Architecture | GDT File |
|------------------|--------------|----------|
| `IMAGE_FILE_MACHINE_AMD64` | x86-64 | `Behemotx64.gdt` |
| `IMAGE_FILE_MACHINE_I386` | x86-32 | `Behemotx32.gdt` |

Unsupported architectures result in analysis termination.

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:99-111]()

### Image Base Relocation

UEFI firmware modules are position-independent but analyzed at a fixed base address for consistency. The analyzer relocates the image base to `0x80000000`:

```
program.setImageBase(flatProgramAPI.toAddr(0x80000000), true)
```

This operation only executes if the program is unlocked (not currently being analyzed).

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:113-120]()

### Type Definition Loading

The constructor of `EfiSeek` loads UEFI type definitions from the selected GDT archive into the program's `DataTypeManager`:

```mermaid
graph TD
    A["Open GDT archive<br/>FileDataTypeManager"] --> B["Extract all DataTypes"]
    B --> C["Get program's<br/>DataTypeManager"]
    C --> D["Add types with<br/>KEEP_HANDLER strategy"]
    D --> E["Types available for<br/>structure definition"]
```

Types are added with `KEEP_HANDLER` conflict resolution, which preserves existing definitions in case of duplicates.

Sources: [src/main/java/efiSeek/EfiSeek.java:83-96]()

### GUID Database Loading

The GUID database (`guids-db.ini`) is loaded and parsed into a `HashMap<String, String>` mapping GUID strings to protocol names:

```
parseGuidsBase() method:
- Reads guids-db.ini file
- Splits on delimiters: spaces, braces, equals, newlines
- Skips section headers ([EDK], [AMI], etc.)
- Stores key-value pairs: GUID -> Protocol Name
```

Sources: [src/main/java/efiSeek/EfiSeek.java:97-132]()

## Stage 3: Analysis

The analysis stage performs the core UEFI-specific analysis operations. It is orchestrated by three method calls in `EfiSeekAnalyzer.added()` that delegate to the `EfiSeek` instance.

### Analysis Method Call Sequence

```mermaid
sequenceDiagram
    participant ESA as EfiSeekAnalyzer
    participant ES as EfiSeek
    participant FPF as FuncParamForwarding
    participant DI as DecompInterface
    
    ESA->>ES: instantiate(program, gdtFileName)
    ESA->>ES: updateMemBlockPermission()
    ES->>ES: Set all memory blocks to RWX
    
    ESA->>ES: findGuids()
    ES->>ES: Scan memory for 16-byte patterns
    ES->>ES: Match against GUID database
    ES->>ES: Categorize SMI handlers
    
    ESA->>ES: forwardSystemTable()
    ES->>ES: setMain() - Define entry point
    ES->>FPF: forward(entryPoint, param 0)
    ES->>FPF: forward(entryPoint, param 1)
    
    ESA->>ES: defineUefiFunctions()
    ES->>DI: Decompile all functions
    ES->>ES: Find CALLIND Pcode ops
    ES->>ES: Match against uefiFuncList
    ES->>ES: Process each API call type
    ES->>ES: createMeta()
    ES->>ES: saveMeta()
```

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:122-137]()

### 3.1 Memory Block Permissions Update

The `updateMemBlockPermission()` method enables read, write, and execute permissions on all memory blocks to facilitate analysis:

```
for each MemoryBlock in program.getMemory().getBlocks():
    block.setPermissions(true, true, true)
```

This operation is skipped if the `metaBlock` already exists (indicating prior analysis).

Sources: [src/main/java/efiSeek/EfiSeek.java:749-759]()

### 3.2 GUID Discovery and Categorization

The `findGuids()` method scans the entire memory range in 4-byte increments, reading 16-byte sequences and checking them against the GUID database:

```mermaid
flowchart TD
    A["Start at min address"] --> B["Read 16 bytes"]
    B --> C["Convert to GUID string"]
    C --> D{"Zero GUID?"}
    D -->|"Yes"| E["Skip"]
    D -->|"No"| F{"In database?"}
    F -->|"No"| E
    F -->|"Yes"| G["Log protocol name"]
    G --> H{"SMI handler<br/>protocol?"}
    H -->|"Yes"| I["Add to hwSmi/<br/>swSmi/childSmi JSON"]
    H -->|"No"| J["Define EFI_GUID<br/>data at address"]
    I --> J
    J --> E
    E --> K["Advance 4 bytes"]
    K --> L{"More memory?"}
    L -->|"Yes"| B
    L -->|"No"| M["Complete"]
```

#### SMI Handler Categorization

Based on the protocol GUID name, handlers are categorized into three types stored in separate JSON objects:

**Hardware SMI (`hwSmi`):**
- `EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID` → `gpiHandler`
- `EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID` → `ichnHandler`
- `EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID` → `ioTrapHandler`
- `EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID` → `periodicTimerHandler`
- `EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID` → `pwrButtonHandler`
- `EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID` → `sxHandler`
- `EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID` → `usbHandler`
- Additional PCH-specific handlers

**Software SMI (`swSmi`):**
- `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` → `swSmiHandler`

**Child SMI (`childSmi`):**
- Populated later during function analysis via `EFI_SMM_INTERRUPT_REGISTER` calls

Sources: [src/main/java/efiSeek/EfiSeek.java:134-214]()

### 3.3 System Table Forwarding

The `forwardSystemTable()` method traces the `SystemTable` parameter through the call graph:

1. **Define Entry Point:** Calls `setMain()` to define the module entry point with the `_ModuleEntryPoint` function signature
2. **Forward Parameters:** Creates a `FuncParamForwarding` instance and forwards parameters 0 (ImageHandle) and 1 (SystemTable)

This enables the analyzer to identify UEFI Boot Services and Runtime Services table accesses throughout the codebase.

Sources: [src/main/java/efiSeek/EfiSeek.java:739-747](), [src/main/java/efiSeek/EfiSeek.java:216-221]()

### 3.4 Function Definition and API Call Analysis

The `defineUefiFunctions()` method performs the most complex analysis, identifying and processing UEFI API calls:

```mermaid
graph TD
    A["Get all functions"] --> B["Decompile each function"]
    B --> C["Iterate Pcode ops"]
    C --> D{"Op type?"}
    D -->|"CALLIND"| E["Get call target type"]
    D -->|"Other"| C
    E --> F{"Type in<br/>uefiFuncList?"}
    F -->|"No"| C
    F -->|"Yes"| G["Add to callInd set"]
    G --> C
    C --> H{"More pcode?"}
    H -->|"Yes"| C
    H -->|"No"| I{"More functions?"}
    I -->|"Yes"| B
    I -->|"No"| J["Process each CALLIND"]
    J --> K["Route by function type"]
```

#### UEFI Function List

The analyzer searches for calls to these UEFI functions defined in `uefiFuncList`:

```
"EFI_LOCATE_PROTOCOL"
"EFI_SMM_GET_SMST_LOCATION2"
"EFI_SMM_REGISTER_PROTOCOL_NOTIFY"
"REGISTER"  // Matches *REGISTER* patterns
"EFI_INSTALL_PROTOCOL_INTERFACE"
```

Sources: [src/main/java/efiSeek/EfiSeek.java:73-74]()

#### Processing Function Calls

Each identified `CALLIND` Pcode operation is routed to a specialized handler based on its function pointer type:

| Function Type | Handler Method | Purpose |
|---------------|----------------|---------|
| `EFI_LOCATE_PROTOCOL` | `locateProtocol()` | Identify protocol location calls |
| `EFI_INSTALL_PROTOCOL_INTERFACE` | `installProtocol()` | Identify protocol installation |
| `EFI_SMM_GET_SMST_LOCATION2` | `getSmstLocation2()` | Define SMST pointer variables |
| `EFI_SMM_*_REGISTER2` | `Reg2()` | Register HW/SW SMI handlers |
| `EFI_SMM_INTERRUPT_REGISTER` | `childIterReg()` | Register child SMI handlers |
| `EFI_SMM_REGISTER_PROTOCOL_NOTIFY` | `regProtocolNotify()` | Register protocol notifications |

Sources: [src/main/java/efiSeek/EfiSeek.java:592-691]()

#### Parameter Verification and Recovery

Before processing each call, `checkFuncParams()` verifies that the Pcode operation has the correct number of parameters:

```mermaid
flowchart TD
    A["Get function signature<br/>for call type"] --> B["Compare param count"]
    B --> C{"Match?"}
    C -->|"Yes"| D["Process call"]
    C -->|"No"| E["Log warning"]
    E --> F["Start transaction"]
    F --> G["Override signature<br/>at call site"]
    G --> H["End transaction"]
    H --> I["updateCallIndPcode()<br/>Re-decompile"]
    I --> J{"Recovered?"}
    J -->|"Yes"| D
    J -->|"No"| K["Log error<br/>return null"]
```

This recovery mechanism handles cases where Ghidra's initial decompilation produces incorrect parameter counts, typically due to complex control flow or optimization.

Sources: [src/main/java/efiSeek/EfiSeek.java:508-568]()

#### Example: Protocol Location Analysis

The `locateProtocol()` method demonstrates the typical pattern:

1. **Validate parameters:** Call `checkFuncParams()` to ensure 3 parameters
2. **Extract GUID:** Process parameter 1 using `defineGuid()`
3. **Resolve protocol name:** Look up GUID in database
4. **Get protocol type:** Retrieve structure definition from `uefiHeadersArchive`
5. **Define output variable:** Process parameter 3 using `VarnodeConverter`
6. **Create metadata:** Store protocol info in `locateProtocol` JSON object

Sources: [src/main/java/efiSeek/EfiSeek.java:247-290]()

### 3.5 GUID Processing

The `defineGuid()` helper method processes GUID Varnode parameters:

```
defineGuid(Varnode guidVar):
1. Convert Varnode using VarnodeConverter
2. If global variable:
   - Read 16 bytes from global address
   - Create Guid object
   - Define EFI_GUID data type at address
3. If local variable:
   - Define EFI_GUID variable type
4. Return Guid object
```

Sources: [src/main/java/efiSeek/EfiSeek.java:570-590]()

## Stage 4: Output

The output stage consolidates analysis results and persists them for future use.

### Metadata Consolidation

The `createMeta()` method assembles the final JSON structure:

```json
{
  "locate protocol": {
    "<offset>": {
      "name": "protocol name",
      "function name": "containing function",
      "guid": "GUID string"
    }
  },
  "install protocol": { /* same structure */ },
  "interrupts": {
    "child": { /* childSmi entries */ },
    "swSmi": { /* swSmi entries */ },
    "hwSmi": { /* hwSmi entries */ }
  }
}
```

This structure is stored in the `meta` field as a `JSONObject`.

Sources: [src/main/java/efiSeek/EfiSeek.java:693-703]()

### Metadata Persistence

The `saveMeta()` method serializes the JSON to a custom memory block:

```mermaid
flowchart LR
    A["Check for existing<br/>metaBlock"] --> B{"Exists?"}
    B -->|"Yes"| C["Remove old block"]
    B -->|"No"| D["Convert JSON to bytes"]
    C --> D
    D --> E["Create memory block<br/>name='metaBlock'<br/>addr=0x0<br/>overlay=true"]
    E --> F["Write JSON bytes"]
    F --> G["Block persists with<br/>Ghidra project"]
```

The `metaBlock` is created as an overlay at address `0x0`, ensuring it doesn't conflict with program memory. This block is automatically saved with the Ghidra project database.

Sources: [src/main/java/efiSeek/EfiSeek.java:727-737]()

### Metadata Retrieval

On subsequent analysis runs, the `getMeta()` method (called in the constructor) retrieves prior results:

```
getMeta():
1. Check if metaBlock exists
2. If yes:
   - Read all bytes from block
   - Convert to string
   - Parse as JSONObject
   - Populate locateProtocol, installProtocol, interrupts fields
3. If no:
   - Use empty JSON objects
```

This enables incremental analysis and allows scripts to access results without re-running expensive analysis operations.

Sources: [src/main/java/efiSeek/EfiSeek.java:705-725]()

## Pipeline Error Handling

The pipeline implements defensive error handling at multiple levels:

| Location | Error Type | Handling Strategy |
|----------|-----------|-------------------|
| `canAnalyze()` | Invalid PE format | Return `false`, reject analysis |
| `added()` - base setting | Address overflow, lock exception | Log error, continue analysis |
| `added()` - system table forwarding | Generic exception | Log error, continue analysis |
| `added()` - function definition | Generic exception | Log error, continue analysis |
| `checkFuncParams()` | Parameter count mismatch | Attempt signature override recovery |
| `saveMeta()` | Exclusive access required | Log error, skip persistence |

The pipeline uses try-catch blocks to isolate failures, allowing partial analysis results to be useful even if some stages fail.

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:113-138](), [src/main/java/efiSeek/EfiSeek.java:534-550](), [src/main/java/efiSeek/EfiSeek.java:734-736]()

## Performance Characteristics

The pipeline's performance is dominated by two operations:

1. **Decompilation:** The `defineUefiFunctions()` method decompiles every function in the program, with a 120-second timeout per function
2. **Memory scanning:** The `findGuids()` method reads the entire memory space in 4-byte increments

For typical UEFI modules (50-500 KB), analysis completes in seconds to minutes. Larger modules or those with complex control flow may require longer decompilation times.

The pipeline uses caching to avoid redundant decompilation: functions are stored in the `decompileFunction` HashMap after their first decompilation.

Sources: [src/main/java/efiSeek/EfiSeek.java:71-71](), [src/main/java/efiSeek/EfiSeek.java:605-645]()

---

# Page: Metadata Storage System

# Metadata Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_scripts/TransferEfiFilesToProject.java](ghidra_scripts/TransferEfiFilesToProject.java)
- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)

</details>



## Purpose and Scope

The Metadata Storage System provides persistent storage for UEFI analysis results within Ghidra projects. This system serializes discovered protocols, SMI handlers, and interrupt information into a JSON structure stored in a custom memory block called `metaBlock`, enabling analysis results to be preserved across sessions and consumed by automation scripts without requiring full re-analysis.

For details on how analysis results are initially generated, see [Analysis Pipeline](#2.1). For information on how automation scripts consume stored metadata, see [TransferEfiFilesToProject - SMI Module Sorter](#5.1).

---

## Architecture Overview

The metadata storage system consists of three primary components: in-memory JSON objects that accumulate analysis results, a specialized memory block (`metaBlock`) that persists the data, and accessor methods that manage the serialization lifecycle.

### System Components

```mermaid
graph TB
    subgraph AnalysisPhase["Analysis Phase"]
        LocProt["locateProtocol<br/>(JSONObject)"]
        InstProt["installProtocol<br/>(JSONObject)"]
        ChildSmi["childSmi<br/>(JSONObject)"]
        SwSmi["swSmi<br/>(JSONObject)"]
        HwSmi["hwSmi<br/>(JSONObject)"]
    end
    
    subgraph ConsolidationPhase["Consolidation Phase"]
        Interrupts["interrupts<br/>(JSONObject)"]
        Meta["meta<br/>(JSONObject)"]
        CreateMeta["createMeta()"]
    end
    
    subgraph PersistenceLayer["Persistence Layer"]
        MetaBlock["metaBlock<br/>(MemoryBlock)<br/>Overlay @ 0x0"]
        SaveMeta["saveMeta()"]
        GetMeta["getMeta()"]
    end
    
    subgraph GhidraStorage["Ghidra Storage"]
        ProjectDB["Ghidra Project Database"]
    end
    
    LocProt --> CreateMeta
    InstProt --> CreateMeta
    ChildSmi --> Interrupts
    SwSmi --> Interrupts
    HwSmi --> Interrupts
    Interrupts --> CreateMeta
    CreateMeta --> Meta
    
    Meta --> SaveMeta
    SaveMeta --> MetaBlock
    MetaBlock -.->|"Persisted with"| ProjectDB
    
    MetaBlock --> GetMeta
    GetMeta --> Meta
```

Sources: [src/main/java/efiSeek/EfiSeek.java:63-69](), [src/main/java/efiSeek/EfiSeek.java:693-703](), [src/main/java/efiSeek/EfiSeek.java:705-725](), [src/main/java/efiSeek/EfiSeek.java:727-737]()

---

## In-Memory JSON Objects

During analysis, efiSeek maintains separate `JSONObject` instances for each category of discovered UEFI constructs. These objects are declared as instance variables in the `EfiSeek` class and accumulate results throughout the analysis process.

### Object Hierarchy

| Variable Name | Type | Purpose | Populated By |
|---------------|------|---------|--------------|
| `meta` | JSONObject | Root container for all metadata | `createMeta()` |
| `locateProtocol` | JSONObject | Protocols discovered via LOCATE_PROTOCOL calls | `locateProtocol()` |
| `installProtocol` | JSONObject | Protocols installed via INSTALL_PROTOCOL_INTERFACE calls | `installProtocol()` |
| `interrupts` | JSONObject | Container for all SMI handler types | `createMeta()` |
| `childSmi` | JSONObject | Child interrupt handlers via INTERRUPT_REGISTER | `childIterReg()` |
| `swSmi` | JSONObject | Software SMI handlers via SW_REGISTER2 | `Reg2()` |
| `hwSmi` | JSONObject | Hardware SMI handlers via various REGISTER2 functions | `Reg2()` and `findGuids()` |

Sources: [src/main/java/efiSeek/EfiSeek.java:63-69]()

### Data Accumulation Pattern

Each analysis method adds entries to its corresponding JSON object using the Pcode operation offset as the key:

```
{
  "<pcode_offset>": {
    "name": "protocol_name",
    "function name": "containing_function",
    "guid": "00000000-0000-0000-0000-000000000000"
  }
}
```

The offset is calculated as `pCodeAddress.subtract(this.imageBase)` to create a position-independent identifier that remains valid across different load addresses.

Sources: [src/main/java/efiSeek/EfiSeek.java:283-289](), [src/main/java/efiSeek/EfiSeek.java:343-350](), [src/main/java/efiSeek/EfiSeek.java:421-434](), [src/main/java/efiSeek/EfiSeek.java:469-482]()

---

## JSON Structure

The consolidated metadata follows a hierarchical structure organized by construct type. This structure is assembled by the `createMeta()` method after analysis completion.

### Complete Structure Diagram

```mermaid
graph TB
    Root["meta (root)"]
    
    LocProto["'locate protocol'"]
    InstProto["'install protocol'"]
    Inter["'interrupts'"]
    
    ChildObj["'child'"]
    SwObj["'swSmi'"]
    HwObj["'hwSmi'"]
    
    LocEntry["offset: {name, function name, guid}"]
    InstEntry["offset: {name, function name, guid}"]
    ChildEntry["offset: {guid, name, function offset, function name}"]
    SwEntry["offset: {function offset, function name}"]
    HwEntry["offset: {function offset, function name}"]
    
    Root --> LocProto
    Root --> InstProto
    Root --> Inter
    
    Inter --> ChildObj
    Inter --> SwObj
    Inter --> HwObj
    
    LocProto --> LocEntry
    InstProto --> InstEntry
    ChildObj --> ChildEntry
    SwObj --> SwEntry
    HwObj --> HwEntry
```

Sources: [src/main/java/efiSeek/EfiSeek.java:693-703]()

### Example Metadata Content

A typical `metaBlock` contains data structured as follows:

```json
{
  "locate protocol": {
    "0x1234": {
      "name": "EFI_SMM_BASE2_PROTOCOL",
      "function name": "DriverEntryPoint",
      "guid": "f4ccbfb7-f6e0-47fd-9dd4-10a8f150c191"
    }
  },
  "install protocol": {
    "0x5678": {
      "name": "EFI_SMM_SW_DISPATCH2_PROTOCOL",
      "function name": "RegisterSwSmiHandler",
      "guid": "18a3c6dc-5eea-48c8-a1c1-b53389f98999"
    }
  },
  "interrupts": {
    "child": {
      "0xabcd": {
        "guid": "a460897d-68f5-4125-8f78-4a87e5e8e903",
        "name": "EFI_SMM_GPI_DISPATCH2_PROTOCOL",
        "function offset": "0x2340",
        "function name": "ChildSmiHandler0"
      }
    },
    "swSmi": {
      "0x9876": {
        "function offset": "0x3450",
        "function name": "swSmiHandler1"
      }
    },
    "hwSmi": {
      "0x4321": {
        "function offset": "0x4560",
        "function name": "periodicTimerHandler0"
      }
    }
  }
}
```

Sources: [src/main/java/efiSeek/EfiSeek.java:285-289](), [src/main/java/efiSeek/EfiSeek.java:346-350](), [src/main/java/efiSeek/EfiSeek.java:424-434](), [src/main/java/efiSeek/EfiSeek.java:469-482]()

---

## The metaBlock Memory Block

The `metaBlock` is a Ghidra `MemoryBlock` created as an overlay at address `0x0`. This non-standard location ensures it does not conflict with actual program memory while remaining associated with the Ghidra program database.

### Memory Block Characteristics

| Property | Value | Rationale |
|----------|-------|-----------|
| Name | `"metaBlock"` | Identifies the block for retrieval |
| Address | `0x0` | Overlay location, isolated from program memory |
| Type | Overlay | Does not represent actual binary content |
| Content | UTF-8 encoded JSON string | Human-readable, easily parseable |
| Permissions | Overlay default | Read-only after creation |

Sources: [src/main/java/efiSeek/EfiSeek.java:733]()

### Creation and Lifecycle

```mermaid
sequenceDiagram
    participant Analysis as "defineUefiFunctions()"
    participant Create as "createMeta()"
    participant Save as "saveMeta()"
    participant Memory as "Memory Manager"
    participant Block as "metaBlock"
    
    Analysis->>Create: Analysis complete
    Create->>Create: Assemble JSON hierarchy
    Note over Create: meta.put("locate protocol", locateProtocol)<br/>meta.put("install protocol", installProtocol)<br/>interrupts.put("child", childSmi)<br/>interrupts.put("swSmi", swSmi)<br/>interrupts.put("hwSmi", hwSmi)<br/>meta.put("interrupts", interrupts)
    
    Create->>Save: createMeta() complete
    
    Save->>Memory: getMemoryBlock("metaBlock")
    alt Block exists
        Save->>Memory: removeMemoryBlock(metaBlock)
    end
    
    Save->>Memory: createMemoryBlock("metaBlock", 0x0, bytes, overlay=true)
    Memory->>Block: Create overlay block
    Block-->>Save: Block created
    
    Note over Block: Persists with Ghidra project database
```

Sources: [src/main/java/efiSeek/EfiSeek.java:688-690](), [src/main/java/efiSeek/EfiSeek.java:693-703](), [src/main/java/efiSeek/EfiSeek.java:727-737]()

---

## Persistence Methods

Three methods manage the metadata lifecycle within `EfiSeek`:

### createMeta()

Consolidates individual JSON objects into the hierarchical `meta` structure. This method is invoked at the end of `defineUefiFunctions()` after all analysis passes complete.

**Implementation:**
```
Line 693-703: createMeta() method
  - Adds locateProtocol and installProtocol to meta root
  - Nests childSmi, swSmi, hwSmi under interrupts object
  - Adds interrupts to meta root
```

Sources: [src/main/java/efiSeek/EfiSeek.java:693-703]()

### saveMeta()

Serializes the `meta` JSON object to the `metaBlock` memory block. This method performs defensive cleanup by removing any existing `metaBlock` before creating a new one.

**Key Operations:**
1. Check for existing `metaBlock` via `getMemoryBlock("metaBlock")`
2. If present, call `removeMemoryBlock(metaBlock)` to delete it
3. Convert `meta.toString()` to byte array
4. Create new overlay block at address `0x0` with JSON bytes

**Error Handling:** Catches exceptions when the program is locked (e.g., during read-only analysis) and logs an error message.

Sources: [src/main/java/efiSeek/EfiSeek.java:727-737]()

### getMeta()

Deserializes the `metaBlock` content back into working JSON objects. This method is called during `EfiSeek` constructor initialization to restore previous analysis results.

**Deserialization Process:**

```mermaid
graph LR
    GetBlock["getMemoryBlock('metaBlock')"]
    CheckNull{"Block exists?"}
    ReadBytes["metaBlock.getBytes()"]
    Convert["new String(raw)"]
    Parse["new JSONObject(metaStr)"]
    Extract["Extract nested objects"]
    
    GetBlock --> CheckNull
    CheckNull -->|Yes| ReadBytes
    CheckNull -->|No| Return[Return]
    ReadBytes --> Convert
    Convert --> Parse
    Parse --> Extract
    
    Extract --> LocProt["locateProtocol = meta.getJSONObject('locate protocol')"]
    Extract --> InstProt["installProtocol = meta.getJSONObject('install protocol')"]
    Extract --> Inter["interrupts = meta.getJSONObject('interrupts')"]
    Inter --> Child["childSmi = interrupts.getJSONObject('child')"]
    Inter --> Sw["swSmi = interrupts.getJSONObject('swSmi')"]
    Inter --> Hw["hwSmi = interrupts.getJSONObject('hwSmi')"]
```

**Incremental Analysis:** By restoring metadata at construction time, `EfiSeek` supports incremental analysis where previous results are preserved and new findings are added without recomputing existing entries.

Sources: [src/main/java/efiSeek/EfiSeek.java:705-725](), [src/main/java/efiSeek/EfiSeek.java:105]()

---

## Integration with Ghidra Persistence

The `metaBlock` memory block automatically persists with the Ghidra project database through the standard memory management subsystem. No additional serialization infrastructure is required beyond the memory block API.

### Persistence Guarantees

```mermaid
graph TB
    subgraph UserSession["User Analysis Session"]
        Analysis["EfiSeek Analysis"]
        SaveMeta["saveMeta()"]
        MetaBlock["metaBlock in Memory"]
    end
    
    subgraph GhidraCore["Ghidra Core"]
        MemMgr["Memory Manager"]
        ProjectDB["Project Database<br/>.gpr file"]
    end
    
    subgraph NextSession["Subsequent Session"]
        LoadProject["Project Reopened"]
        GetMeta["getMeta()"]
        RestoredMeta["Restored JSON Objects"]
    end
    
    Analysis --> SaveMeta
    SaveMeta --> MetaBlock
    MetaBlock --> MemMgr
    MemMgr -->|"Automatic persistence"| ProjectDB
    
    ProjectDB -->|"Project load"| LoadProject
    LoadProject --> GetMeta
    GetMeta --> RestoredMeta
```

**Transaction Safety:** The `saveMeta()` method checks `currentProgram.isLocked()` before attempting to create the memory block. If the program is locked (read-only mode), metadata is not persisted, preventing transaction conflicts.

Sources: [src/main/java/efiSeek/EfiSeek.java:689-690](), [src/main/java/efiSeek/EfiSeek.java:733-736]()

---

## Consumption by Automation Scripts

The `TransferEfiFilesToProject` headless script demonstrates how external tools consume stored metadata without triggering full analysis.

### Script Workflow

```mermaid
sequenceDiagram
    participant Script as "TransferEfiFilesToProject"
    participant Memory as "Memory Manager"
    participant Parse as "JSON Parser"
    participant Decision as "Categorization Logic"
    participant Import as "Import Directory Setter"
    
    Script->>Memory: getMemoryBlock("metaBlock")
    Memory-->>Script: metaBlock
    
    Script->>Memory: metaBlock.getBytes()
    Memory-->>Script: raw bytes
    
    Script->>Parse: new String(raw)
    Parse-->>Script: metaStr
    
    Script->>Parse: new JSONObject(metaStr)
    Parse-->>Script: meta
    
    Script->>Parse: meta.getJSONObject("interrupts")
    Parse-->>Script: interrupts
    
    Script->>Parse: Extract childSmi, swSmi, hwSmi
    Parse-->>Script: Three JSON objects
    
    Script->>Decision: Check !hwSmi.isEmpty()
    Decision-->>Script: Priority: hwSmi
    
    Script->>Decision: Check !childSmi.isEmpty()
    Decision-->>Script: Priority: childSmi
    
    Script->>Decision: Check !swSmi.isEmpty()
    Decision-->>Script: Priority: swSmi
    
    Script->>Import: setHeadlessImportDirectory(args[0] + "/" + folderName)
```

### Categorization Priority

The script implements a priority-based categorization system where hardware SMI handlers take precedence over child interrupts, which in turn take precedence over software SMI handlers:

| Priority | Interrupt Type | Directory | Checked Last (Highest Priority) |
|----------|----------------|-----------|----------------------------------|
| 3 (Lowest) | Hardware SMI | `HwSmi/` | Lines 40-46 |
| 2 (Middle) | Child Interrupt | `ChildInter/` | Lines 47-52 |
| 1 (Highest) | Software SMI | `SwSmi/` | Lines 53-58 |

This inverted checking order (hardware checked first but overwritten by later checks) results in software SMI taking precedence when a module contains multiple handler types.

Sources: [ghidra_scripts/TransferEfiFilesToProject.java:22-63]()

---

## Error Handling and Edge Cases

The metadata system includes several defensive programming measures:

### Missing metaBlock

Both `getMeta()` and `TransferEfiFilesToProject` check for null before attempting to read the `metaBlock`. If the block does not exist (first analysis run), the system initializes with empty JSON objects.

```
if(metaBlock != null) {
    // Read and parse
} else {
    // Use empty objects (implicit in getMeta)
}
```

Sources: [src/main/java/efiSeek/EfiSeek.java:706](), [ghidra_scripts/TransferEfiFilesToProject.java:22]()

### Read Failures

`MemoryAccessException` is caught during byte reading, logged, and causes early return to prevent corrupted state.

Sources: [src/main/java/efiSeek/EfiSeek.java:711-714](), [ghidra_scripts/TransferEfiFilesToProject.java:27-30]()

### Write Failures (Locked Program)

When `saveMeta()` is called on a locked program, the exception is caught and logged. This occurs during analysis of read-only projects or when multiple threads access the program.

Sources: [src/main/java/efiSeek/EfiSeek.java:735-736]()

### Duplicate Analysis

The memory block update pattern (remove existing, create new) ensures that re-running analysis overwrites previous metadata rather than duplicating or corrupting it.

Sources: [src/main/java/efiSeek/EfiSeek.java:729-732]()

---

## Memory Block Detection for Analysis Skipping

The `updateMemBlockPermission()` method uses the presence of `metaBlock` as an indicator that analysis has already been performed:

```
public void updateMemBlockPermission() {
    if(mem.getBlock("metaBlock") != null) {
        return;  // Skip permission updates if already analyzed
    }
    // ... update memory permissions
}
```

This optimization avoids redundant memory permission modifications on subsequent analysis runs while still allowing the metadata retrieval to occur via `getMeta()`.

Sources: [src/main/java/efiSeek/EfiSeek.java:749-759]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)
- [src/main/java/efiSeek/EfiSeekAnalyzer.java](src/main/java/efiSeek/EfiSeekAnalyzer.java)
- [src/main/java/efiSeek/EfiUtils.java](src/main/java/efiSeek/EfiUtils.java)

</details>



This document provides an overview of the three primary classes that form the foundation of efiSeek's functionality: `EfiSeekAnalyzer`, `EfiSeek`, and `EfiUtils`. These classes work together in a layered architecture to analyze UEFI firmware binaries within Ghidra's analysis framework. For detailed information about specific analysis techniques performed by these components, see [Analysis Components](#4). For information about the overall analysis pipeline, see [Analysis Pipeline](#2.1).

## Component Overview

The core of efiSeek is built around three Java classes that form a clear separation of concerns:

| Component | Type | Primary Responsibility |
|-----------|------|------------------------|
| `EfiSeekAnalyzer` | Ghidra Plugin | Entry point into Ghidra's analysis framework; validates PE files and orchestrates analysis execution |
| `EfiSeek` | Analysis Engine | Implements UEFI-specific analysis logic including GUID discovery, protocol detection, and SMI handler identification |
| `EfiUtils` | Utility Base Class | Provides Ghidra API abstractions for common operations like data definition, function creation, and memory access |

These components form an inheritance hierarchy where `EfiSeekAnalyzer` instantiates `EfiSeek`, which in turn extends `EfiUtils` to inherit all utility functionality.

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-49](), [src/main/java/efiSeek/EfiSeek.java:54](), [src/main/java/efiSeek/EfiUtils.java:46]()

## Class Hierarchy and Relationships

```mermaid
classDiagram
    class AbstractAnalyzer {
        <<Ghidra Framework>>
        +canAnalyze() boolean
        +added() boolean
        +registerOptions()
    }
    
    class FlatProgramAPI {
        <<Ghidra Framework>>
        +createData()
        +createFunction()
        +createLabel()
        +getMemoryBlock()
    }
    
    class EfiSeekAnalyzer {
        -String gdtFileName
        -NTHeader ntHeader
        +canAnalyze() boolean
        +added() boolean
    }
    
    class EfiUtils {
        <<abstract>>
        #Program currentProgram
        #TaskMonitor monitor
        +defineData()
        +defineVar()
        +createFunctionFormDifinition()
        +getEntryPoint()
        +readAddr()
        +getLabel()
    }
    
    class EfiSeek {
        -Memory mem
        -DataTypeManager uefiHeadersArchive
        -HashMap~String,String~ guids
        -VarnodeConverter varnodeConverter
        -JSONObject meta
        +findGuids()
        +defineUefiFunctions()
        +forwardSystemTable()
        +updateMemBlockPermission()
    }
    
    AbstractAnalyzer <|-- EfiSeekAnalyzer
    FlatProgramAPI <|-- EfiUtils
    EfiUtils <|-- EfiSeek
    EfiSeekAnalyzer ..> EfiSeek : instantiates
    
    note for EfiSeekAnalyzer "File: EfiSeekAnalyzer.java\nLines: 41-139"
    note for EfiUtils "File: EfiUtils.java\nLines: 46-166"
    note for EfiSeek "File: EfiSeek.java\nLines: 54-760"
```

The inheritance structure follows a clear pattern:

- **`EfiSeekAnalyzer`** extends Ghidra's `AbstractAnalyzer` to integrate with the analysis framework
- **`EfiUtils`** extends Ghidra's `FlatProgramAPI` to access program manipulation methods
- **`EfiSeek`** extends `EfiUtils`, inheriting all utility methods while adding UEFI-specific logic

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:41](), [src/main/java/efiSeek/EfiUtils.java:46](), [src/main/java/efiSeek/EfiSeek.java:54]()

## Component Responsibilities

### EfiSeekAnalyzer: Plugin Entry Point

The `EfiSeekAnalyzer` class serves as the entry point that connects efiSeek to Ghidra's automatic analysis system.

**Key Responsibilities:**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `canAnalyze()` | Validates that the binary is a UEFI PE file | Checks PE format and subsystem codes 10-13 [EfiSeekAnalyzer.java:58-89]() |
| `added()` | Orchestrates the analysis pipeline | Determines architecture, loads GDT, creates `EfiSeek` instance, runs analysis phases [EfiSeekAnalyzer.java:97-138]() |

**Key Fields:**
- `gdtFileName` (String): Architecture-specific GDT file name (`Behemotx64.gdt` or `Behemotx32.gdt`)
- `ntHeader` (NTHeader): Parsed PE NT Header for architecture and subsystem detection

The analyzer performs subsystem validation by parsing the PE Optional Header and checking if the subsystem value falls in the UEFI range:

```java
int subsystem = optionalHeader.getSubsystem();
if (subsystem >= 10 && subsystem <= 13) {
    return true;
}
```

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-139]()

### EfiSeek: Analysis Engine

The `EfiSeek` class implements all UEFI-specific analysis logic, including GUID discovery, protocol tracking, and SMI handler detection.

**Key Responsibilities:**

| Method | Primary Function | Line Range |
|--------|-----------------|------------|
| `findGuids()` | Scans memory for 16-byte GUID patterns and categorizes SMI types | [EfiSeek.java:134-214]() |
| `defineUefiFunctions()` | Decompiles functions, identifies UEFI API calls via Pcode matching | [EfiSeek.java:592-691]() |
| `forwardSystemTable()` | Traces SystemTable parameter propagation through call graph | [EfiSeek.java:739-747]() |
| `locateProtocol()` | Analyzes `LOCATE_PROTOCOL` calls and defines protocol interfaces | [EfiSeek.java:247-290]() |
| `installProtocol()` | Analyzes `INSTALL_PROTOCOL_INTERFACE` calls | [EfiSeek.java:292-351]() |
| `Reg2()` | Identifies SMI handler registration functions | [EfiSeek.java:353-435]() |
| `childIterReg()` | Detects child SMI interrupt registration | [EfiSeek.java:437-483]() |

**Key Fields:**
- `uefiHeadersArchive` (DataTypeManager): Loaded UEFI type definitions from GDT
- `guids` (HashMap<String, String>): GUID-to-name mappings from `guids-db.ini`
- `varnodeConverter` (VarnodeConverter): Helper for Pcode Varnode analysis
- `meta`, `locateProtocol`, `installProtocol`, `interrupts` (JSONObject): Metadata storage structures
- `uefiFuncList` (String[]): List of UEFI function types to search for: `["EFI_LOCATE_PROTOCOL", "EFI_SMM_GET_SMST_LOCATION2", ...]`

**Sources:** [src/main/java/efiSeek/EfiSeek.java:54-760]()

### EfiUtils: Utility Layer

The `EfiUtils` abstract class provides a simplified interface to Ghidra's program manipulation APIs, encapsulating common patterns used throughout the analysis.

**Key Responsibilities:**

| Method | Purpose | Line Range |
|--------|---------|-----------|
| `defineData()` | Creates data structures at specified addresses with labels and comments | [EfiUtils.java:48-83]() |
| `defineVar()` | Assigns data types and names to function variables | [EfiUtils.java:85-90]() |
| `createFunctionFormDifinition()` | Creates functions from UEFI function signatures | [EfiUtils.java:134-165]() |
| `getEntryPoint()` | Extracts the entry point address from PE header | [EfiUtils.java:101-120]() |
| `readAddr()` | Reads a pointer value from memory (handles endianness) | [EfiUtils.java:122-132]() |
| `getLabel()` | Retrieves the label/symbol name at an address | [EfiUtils.java:92-99]() |

The `defineData()` method handles cleanup of existing data/instructions before creating new data structures:

```java
for (int i = 0; i < dataType.getLength(); i++) {
    Address currentAddress = address.add(i);
    Data existingData = this.getDataAt(currentAddress);
    if (existingData != null) {
        this.removeData(existingData);
    } else {
        Instruction existingInstruction = this.getInstructionAt(currentAddress);
        if (existingInstruction != null) {
            this.removeInstruction(existingInstruction);
        }
    }
}
```

**Sources:** [src/main/java/efiSeek/EfiUtils.java:46-166]()

## Component Interaction Flow

The following diagram shows how the three core components interact during a typical analysis session:

```mermaid
sequenceDiagram
    participant Ghidra as "Ghidra Framework"
    participant Analyzer as "EfiSeekAnalyzer"
    participant Engine as "EfiSeek"
    participant Utils as "EfiUtils (inherited)"
    participant Program as "Program/Memory"
    
    Ghidra->>Analyzer: canAnalyze(Program)
    Analyzer->>Program: Read PE headers
    Analyzer->>Analyzer: Check subsystem 10-13
    Analyzer-->>Ghidra: boolean (true/false)
    
    Ghidra->>Analyzer: added(Program, AddressSetView)
    Analyzer->>Analyzer: Determine architecture
    Analyzer->>Analyzer: Select gdtFileName
    
    Analyzer->>Engine: new EfiSeek(program, gdtFileName)
    Engine->>Engine: Load GDT archive
    Engine->>Engine: Parse guids-db.ini
    Engine->>Engine: Initialize VarnodeConverter
    
    Analyzer->>Engine: updateMemBlockPermission()
    Engine->>Program: Set memory blocks RWX
    
    Analyzer->>Engine: findGuids()
    Engine->>Program: Scan memory for GUIDs
    Engine->>Engine: Categorize SMI types
    Engine->>Utils: defineData(addr, EFI_GUID)
    Utils->>Program: Create data structure
    
    Analyzer->>Engine: forwardSystemTable()
    Engine->>Utils: getEntryPoint()
    Utils->>Program: Parse PE headers
    Utils-->>Engine: Entry point address
    Engine->>Engine: Create FuncParamForwarding
    Engine->>Engine: Trace parameters
    
    Analyzer->>Engine: defineUefiFunctions()
    Engine->>Program: Decompile all functions
    Engine->>Engine: Match Pcode patterns
    Engine->>Engine: locateProtocol(PcodeOpAST)
    Engine->>Utils: defineVar/defineData
    Utils->>Program: Apply types
    Engine->>Engine: Store metadata (JSON)
    Engine->>Program: Save to metaBlock
    
    Analyzer-->>Ghidra: Analysis complete
```

**Execution Sequence:**

1. **Validation Phase**: Ghidra calls `canAnalyze()` on `EfiSeekAnalyzer`, which validates the PE format and UEFI subsystem code [EfiSeekAnalyzer.java:58-89]()

2. **Initialization Phase**: `EfiSeekAnalyzer.added()` creates an `EfiSeek` instance, passing the program and architecture-specific GDT filename [EfiSeekAnalyzer.java:122]()

3. **Setup Phase**: `EfiSeek` constructor loads type definitions, parses the GUID database, and initializes helper objects [EfiSeek.java:76-106]()

4. **Memory Configuration**: `updateMemBlockPermission()` sets all memory blocks to read-write-execute [EfiSeek.java:749-759]()

5. **GUID Discovery**: `findGuids()` scans memory for GUID patterns, using `EfiUtils.defineData()` to annotate found GUIDs [EfiSeek.java:134-214]()

6. **Parameter Forwarding**: `forwardSystemTable()` uses `EfiUtils.getEntryPoint()` to locate the entry function and traces SystemTable parameters [EfiSeek.java:739-747]()

7. **Function Analysis**: `defineUefiFunctions()` decompiles functions and matches UEFI API call patterns, using various `EfiUtils` methods to apply types [EfiSeek.java:592-691]()

8. **Metadata Storage**: Analysis results are consolidated into JSON structures and saved to the `metaBlock` memory block [EfiSeek.java:693-737]()

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138](), [src/main/java/efiSeek/EfiSeek.java:76-106](), [src/main/java/efiSeek/EfiSeek.java:592-691]()

## Key Data Structures

### GUID Mapping

The `guids` HashMap maps 128-bit GUID strings to protocol names loaded from `guids-db.ini`:

```
guids: HashMap<String, String>
  "8F0E5CA4-..." -> "EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID"
  "4CEC368E-..." -> "EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID"
```

This mapping enables semantic identification of protocols during GUID scanning and protocol analysis.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:59](), [src/main/java/efiSeek/EfiSeek.java:108-132]()

### Metadata JSON Structure

Analysis results are accumulated in multiple `JSONObject` instances that are merged into a single `meta` structure:

```json
{
  "locate protocol": {
    "offset": {
      "name": "protocol_name",
      "function name": "containing_function",
      "guid": "XXXXXXXX-XXXX-..."
    }
  },
  "install protocol": { /* similar structure */ },
  "interrupts": {
    "child": { /* child SMI handlers */ },
    "swSmi": { /* software SMI handlers */ },
    "hwSmi": { /* hardware SMI handlers */ }
  }
}
```

This structure is serialized to the `metaBlock` overlay memory block for persistence across Ghidra sessions.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:63-69](), [src/main/java/efiSeek/EfiSeek.java:693-703](), [src/main/java/efiSeek/EfiSeek.java:727-737]()

## Design Patterns

### Template Method Pattern

`EfiSeekAnalyzer.added()` implements the template method pattern, defining the high-level analysis algorithm while delegating specific steps to `EfiSeek`:

```
added() {
  1. Determine architecture
  2. Set image base
  3. Create EfiSeek instance
  4. updateMemBlockPermission()  // Delegated
  5. findGuids()                 // Delegated
  6. forwardSystemTable()        // Delegated
  7. defineUefiFunctions()       // Delegated
}
```

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138]()

### Inheritance for Code Reuse

The inheritance hierarchy (`EfiSeek` → `EfiUtils` → `FlatProgramAPI`) provides progressive specialization:
- `FlatProgramAPI`: Generic Ghidra program operations
- `EfiUtils`: UEFI-specific operation patterns (data definition with cleanup, function creation from definitions)
- `EfiSeek`: Complete UEFI analysis algorithms

This allows `EfiSeek` to call utility methods like `this.defineData()` and `this.getEntryPoint()` as if they were its own methods.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:54](), [src/main/java/efiSeek/EfiUtils.java:46]()

---

# Page: EfiSeekAnalyzer - Plugin Entry Point

# EfiSeekAnalyzer - Plugin Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeekAnalyzer.java](src/main/java/efiSeek/EfiSeekAnalyzer.java)

</details>



## Purpose and Scope

This document describes `EfiSeekAnalyzer`, the Ghidra analyzer plugin that serves as the primary entry point for efiSeek's UEFI firmware analysis capabilities. This class is responsible for validating that a loaded binary is a UEFI PE executable, initializing the analysis environment, and orchestrating the execution of analysis phases.

For details on the core analysis engine that `EfiSeekAnalyzer` invokes, see [EfiSeek - Analysis Engine](#3.2). For information about the underlying utility layer, see [EfiUtils - Utility Layer](#3.3).

---

## Role in the Architecture

`EfiSeekAnalyzer` extends Ghidra's `AbstractAnalyzer` class to integrate efiSeek into the Ghidra analysis framework. When a user opens a PE binary in Ghidra, the analysis framework queries all registered analyzers to determine which should execute. `EfiSeekAnalyzer` implements the required interface methods to participate in this discovery and execution process.

```mermaid
graph TB
    GhidraFramework["Ghidra Analysis Framework"]
    AbstractAnalyzer["AbstractAnalyzer<br/>(Ghidra Base Class)"]
    EfiSeekAnalyzer["EfiSeekAnalyzer<br/>src/main/java/efiSeek/EfiSeekAnalyzer.java"]
    EfiSeek["EfiSeek<br/>(Analysis Engine)"]
    
    GhidraFramework -->|"Queries registered analyzers"| EfiSeekAnalyzer
    AbstractAnalyzer -->|"extends"| EfiSeekAnalyzer
    EfiSeekAnalyzer -->|"Calls canAnalyze()"| ValidationLogic["PE Format &<br/>UEFI Subsystem<br/>Validation"]
    EfiSeekAnalyzer -->|"Calls added() on success"| InitLogic["Architecture Detection<br/>Image Base Relocation<br/>GDT Selection"]
    InitLogic -->|"Instantiates and delegates"| EfiSeek
    
    ValidationLogic -->|"Returns false"| Reject["Analysis skipped"]
    ValidationLogic -->|"Returns true"| InitLogic
```

**Class Declaration and Inheritance**

The class declaration at [src/main/java/efiSeek/EfiSeekAnalyzer.java:41]() establishes the analyzer identity and integration points:

| Aspect | Value | Purpose |
|--------|-------|---------|
| **Name** | `"efiSeek"` | Identifier displayed in Ghidra's analyzer list |
| **Description** | `"Analyze UEFI firmware, find major struct and functions."` | User-facing explanation of capabilities |
| **Type** | `AnalyzerType.BYTE_ANALYZER` | Indicates this analyzer operates on binary content |
| **Default Enablement** | `true` | Automatically runs when applicable (see [src/main/java/efiSeek/EfiSeekAnalyzer.java:53-55]()) |

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-55]()

---

## PE Format and UEFI Subsystem Validation

The `canAnalyze()` method implements a multi-stage validation pipeline to determine if the loaded program is a UEFI firmware module. This validation occurs before any analysis is performed, ensuring efiSeek only processes appropriate binaries.

### Validation Pipeline

```mermaid
flowchart TD
    Start["canAnalyze() invoked"]
    CheckFormat{"program.getExecutableFormat()<br/>equals 'Portable Executable (PE)'?"}
    ReadMemory["Read all initialized<br/>memory blocks into byte array"]
    ParsePE["Parse PE header using<br/>BinaryReader and NTHeader"]
    ExtractSubsystem["Extract subsystem field<br/>from OptionalHeader"]
    CheckSubsystem{"Subsystem >= 10<br/>AND<br/>Subsystem <= 13?"}
    ReturnTrue["return true<br/>(Analysis proceeds)"]
    ReturnFalse["return false<br/>(Analysis skipped)"]
    
    Start --> CheckFormat
    CheckFormat -->|"No"| ReturnFalse
    CheckFormat -->|"Yes (PeLoader.PE_NAME)"| ReadMemory
    ReadMemory --> ParsePE
    ParsePE -->|"Exception thrown"| ReturnFalse
    ParsePE -->|"Success"| ExtractSubsystem
    ExtractSubsystem --> CheckSubsystem
    CheckSubsystem -->|"No"| ReturnFalse
    CheckSubsystem -->|"Yes"| ReturnTrue
```

### Stage 1: PE Format Detection

At [src/main/java/efiSeek/EfiSeekAnalyzer.java:59-61](), the analyzer first verifies the binary is in PE format by comparing against `PeLoader.PE_NAME`. This prevents efiSeek from executing on ELF, Mach-O, or raw binary files.

### Stage 2: NT Header Parsing

If the PE format check passes, the analyzer reconstructs the PE structure from memory at [src/main/java/efiSeek/EfiSeekAnalyzer.java:64-80](). This process:

1. Reads all initialized memory blocks into a byte array
2. Creates a `BinaryReader` configured with the program's endianness
3. Reads the NT header offset from PE signature location (offset 0x3C)
4. Parses the `NTHeader` structure using Ghidra's PE format library

The parsed `NTHeader` is stored in the instance field `ntHeader` at [src/main/java/efiSeek/EfiSeekAnalyzer.java:44]() for later use during architecture detection.

### Stage 3: UEFI Subsystem Validation

The critical UEFI-specific validation occurs at [src/main/java/efiSeek/EfiSeekAnalyzer.java:82-88](). The analyzer extracts the subsystem field from the PE Optional Header and checks if it falls within the UEFI subsystem range:

| Subsystem Code | UEFI Type | Description |
|----------------|-----------|-------------|
| 10 | EFI Application | Standard UEFI application |
| 11 | EFI Boot Service Driver | Driver available during boot services |
| 12 | EFI Runtime Driver | Driver available after OS hand-off |
| 13 | EFI ROM Image | Firmware ROM module |

**UEFI Subsystem Range Check Logic:**
```
if (subsystem >= 10 && subsystem <= 13) {
    return true;  // Valid UEFI binary
}
return false;     // Standard Windows PE or other subsystem
```

This range check distinguishes UEFI firmware modules from standard Windows executables, which typically use subsystem codes 2 (GUI) or 3 (Console).

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:58-89]()

---

## Analysis Initialization and Setup

Once `canAnalyze()` returns `true`, Ghidra invokes the `added()` method at [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138]() to perform the actual analysis. The `added()` method executes a series of initialization steps before delegating to the core analysis engine.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Ghidra as "Ghidra Framework"
    participant Analyzer as "EfiSeekAnalyzer"
    participant Program as "Program Object"
    participant EfiSeek as "EfiSeek Instance"
    
    Ghidra->>Analyzer: added(program, set, monitor, log)
    activate Analyzer
    
    Analyzer->>Analyzer: Detect architecture from<br/>ntHeader.getFileHeader().getMachine()
    
    alt AMD64 (x86-64)
        Analyzer->>Analyzer: gdtFileName = "Behemotx64.gdt"
    else I386 (x86)
        Analyzer->>Analyzer: gdtFileName = "Behemotx32.gdt"
    else Unknown
        Analyzer->>Ghidra: return false (error)
    end
    
    Analyzer->>Program: Check program.isLocked()
    Program-->>Analyzer: false (not locked)
    
    Analyzer->>Program: setImageBase(0x80000000, true)
    Note over Analyzer,Program: Relocates all addresses<br/>to standard UEFI base
    
    Analyzer->>EfiSeek: new EfiSeek(program, gdtFileName)
    activate EfiSeek
    EfiSeek-->>Analyzer: EfiSeek instance
    
    Analyzer->>EfiSeek: updateMemBlockPermission()
    Note over EfiSeek: Sets memory blocks<br/>to RWX for analysis
    
    Analyzer->>EfiSeek: findGuids()
    Note over EfiSeek: Scans for GUID patterns<br/>and categorizes SMI types
    
    Analyzer->>EfiSeek: forwardSystemTable()
    Note over EfiSeek: Traces SystemTable parameter<br/>through call graph
    
    Analyzer->>EfiSeek: defineUefiFunctions()
    Note over EfiSeek: Identifies UEFI API calls<br/>and defines function signatures
    
    deactivate EfiSeek
    
    Analyzer->>Ghidra: return true (success)
    deactivate Analyzer
```

### Architecture Detection and GDT Selection

At [src/main/java/efiSeek/EfiSeekAnalyzer.java:99-111](), the analyzer examines the PE machine type from the previously parsed `NTHeader`:

| Machine Constant | Value | GDT File Selected | Architecture |
|------------------|-------|-------------------|--------------|
| `IMAGE_FILE_MACHINE_AMD64` | 0x8664 | `Behemotx64.gdt` | x86-64 |
| `IMAGE_FILE_MACHINE_I386` | 0x14c | `Behemotx32.gdt` | x86 32-bit |

The selected GDT filename is stored in the instance field `gdtFileName` at [src/main/java/efiSeek/EfiSeekAnalyzer.java:43]() and later passed to the `EfiSeek` constructor. This ensures architecture-appropriate UEFI type definitions are loaded. For details on GDT file contents and structure, see [GDT Type Definition Archives](#6.1).

### Image Base Relocation

UEFI firmware modules are position-independent but conventionally loaded at specific base addresses. At [src/main/java/efiSeek/EfiSeekAnalyzer.java:113-120](), the analyzer relocates the program to `0x80000000`:

**Relocation Logic:**
- **Check**: Only performs relocation if `program.isLocked() == false`
- **Target Address**: `0x80000000` (standard UEFI module base)
- **Update References**: Second parameter `true` instructs Ghidra to update all address references

This standardization simplifies cross-module analysis and aligns with typical UEFI memory maps where drivers are loaded in the upper 2GB of 32-bit address space.

**Error Handling:** If relocation fails due to `AddressOverflowException`, `LockException`, or `IllegalStateException`, an error message is logged but analysis continues with the original base address.

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-120]()

---

## Analysis Orchestration

After initialization completes, `EfiSeekAnalyzer` instantiates the core analysis engine and invokes its methods in a specific sequence. The orchestration logic at [src/main/java/efiSeek/EfiSeekAnalyzer.java:122-136]() follows a phased approach:

### Analysis Phases

```mermaid
graph TD
    Init["EfiSeek EfiTool = new EfiSeek(program, gdtFileName)"]
    Phase1["Phase 1:<br/>EfiTool.updateMemBlockPermission()"]
    Phase2["Phase 2:<br/>EfiTool.findGuids()"]
    Phase3["Phase 3:<br/>EfiTool.forwardSystemTable()"]
    Phase4["Phase 4:<br/>EfiTool.defineUefiFunctions()"]
    Success["return true"]
    
    Init --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 -->|"try-catch:<br/>Exception logged"| Phase4
    Phase4 -->|"try-catch:<br/>Exception logged"| Success
    
    Phase3 -.->|"Error"| ErrorLog1["Msg.error:<br/>'Problems with forwarding System Table'"]
    Phase4 -.->|"Error"| ErrorLog2["Msg.error:<br/>'Problems with defining EFI Functions'"]
    
    ErrorLog1 -.-> Success
    ErrorLog2 -.-> Success
```

### Phase Descriptions

| Phase | Method Invoked | Purpose | Error Handling |
|-------|----------------|---------|----------------|
| **Initialization** | `new EfiSeek(program, gdtFileName)` | Creates analysis engine with program context and GDT path | Constructor exceptions propagate to caller |
| **1. Memory Setup** | `updateMemBlockPermission()` | Modifies memory block permissions to enable analysis operations | No exception handling (must succeed) |
| **2. GUID Discovery** | `findGuids()` | Scans memory for GUID patterns and categorizes SMI handler types | No exception handling (must succeed) |
| **3. SystemTable Forwarding** | `forwardSystemTable()` | Traces the `EFI_SYSTEM_TABLE` pointer through function parameters | Try-catch: logs error but continues |
| **4. Function Definition** | `defineUefiFunctions()` | Identifies UEFI API calls and applies function signatures | Try-catch: logs error but continues |

### Exception Handling Strategy

The orchestration uses a **best-effort** error handling strategy:
- **Phases 1-2**: No exception handling, as memory setup and GUID discovery are foundational
- **Phases 3-4**: Wrapped in try-catch blocks at [src/main/java/efiSeek/EfiSeekAnalyzer.java:125-130]() and [src/main/java/efiSeek/EfiSeekAnalyzer.java:131-136]()
  - Exceptions are logged using `Msg.error()`
  - Stack traces are printed for debugging
  - Analysis continues to subsequent phases
  - Method still returns `true` to indicate partial success

This approach ensures that failures in advanced analysis phases (which may depend on decompilation or complex control flow) don't prevent basic results from being available.

### Delegation to Core Engine

The orchestrator creates exactly one `EfiSeek` instance at [src/main/java/efiSeek/EfiSeekAnalyzer.java:122]() and invokes its methods sequentially. `EfiSeekAnalyzer` does not directly manipulate the program or perform analysis operations; it serves solely as an **orchestration coordinator**.

For detailed information on what each analysis phase does internally, see:
- [GUID Discovery and Categorization](#3.2.1)
- [Protocol Analysis](#3.2.2)
- [SMI Handler Detection](#3.2.3)
- [Parameter Tracking](#4.1)

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:122-138]()

---

## Configuration and Options

### Analyzer Enablement

The `getDefaultEnablement()` method at [src/main/java/efiSeek/EfiSeekAnalyzer.java:53-55]() returns `true`, meaning efiSeek is automatically enabled for all programs. Users can manually disable it in Ghidra's analysis options panel if desired.

### Options Registration

The `registerOptions()` method at [src/main/java/efiSeek/EfiSeekAnalyzer.java:92-94]() is currently empty, indicating that efiSeek does not expose any configurable options to users. All behavior is hardcoded in the implementation.

**Potential Future Configuration:**
- GDT file path override
- Toggle for individual analysis phases
- Verbosity/logging levels
- Custom GUID database path

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:53-55, 92-94]()

---

## Class Members Summary

### Instance Fields

| Field Name | Type | Purpose | Initialized In |
|------------|------|---------|----------------|
| `gdtFileName` | `String` | Path to architecture-specific GDT file (`Behemotx32.gdt` or `Behemotx64.gdt`) | `added()` method based on machine type |
| `ntHeader` | `NTHeader` | Parsed PE NT header containing architecture and subsystem information | `canAnalyze()` method |

Both fields are used to pass information from the validation phase (`canAnalyze()`) to the analysis phase (`added()`), enabling stateful validation without re-parsing the PE header.

### Method Overview

| Method Signature | Return Type | Purpose | Invoked By |
|------------------|-------------|---------|------------|
| `EfiSeekAnalyzer()` | Constructor | Initializes analyzer with name, description, and type | Ghidra on startup |
| `getDefaultEnablement(Program)` | `boolean` | Returns `true` to enable analyzer by default | Ghidra analysis framework |
| `canAnalyze(Program)` | `boolean` | Validates PE format and UEFI subsystem | Ghidra before analysis |
| `registerOptions(Options, Program)` | `void` | Registers configurable options (currently none) | Ghidra options system |
| `added(Program, AddressSetView, TaskMonitor, MessageLog)` | `boolean` | Performs analysis initialization and orchestration | Ghidra analysis framework |

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-139]()

---

## Integration with Ghidra Analysis Framework

### Analyzer Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Registered: Ghidra startup<br/>Plugin discovered via classpath
    Registered --> Queried: User opens program<br/>Analysis begins
    Queried --> Validated: canAnalyze() called
    Validated --> Rejected: return false<br/>(Not UEFI PE)
    Validated --> Enabled: return true<br/>(Valid UEFI PE)
    Enabled --> Executing: added() called
    Executing --> Completed: return true<br/>(Success)
    Executing --> Failed: return false<br/>(Critical error)
    Rejected --> [*]
    Completed --> [*]
    Failed --> [*]
    
    note right of Validated
        Checks:
        1. PE executable format
        2. Subsystem code 10-13
    end note
    
    note right of Executing
        Phases:
        1. Architecture detection
        2. Image base relocation
        3. EfiSeek instantiation
        4. Analysis orchestration
    end note
```

### Return Value Semantics

The `added()` method's return value indicates overall analysis status:
- **`true`**: Analysis succeeded or partially succeeded (standard return at [src/main/java/efiSeek/EfiSeekAnalyzer.java:137]())
- **`false`**: Critical failure preventing any analysis (only returned for unknown architecture at [src/main/java/efiSeek/EfiSeekAnalyzer.java:110]())

Even when later phases (SystemTable forwarding or function definition) encounter exceptions, the method returns `true` because earlier phases (GUID discovery) may have produced useful results.

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138]()

---

# Page: EfiSeek - Analysis Engine

# EfiSeek - Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)

</details>



## Purpose and Scope

The `EfiSeek` class is the core analysis engine responsible for identifying and analyzing UEFI-specific constructs within firmware binaries. This class extends `EfiUtils` [see [3.3](#3.3)] and performs the primary analytical work after `EfiSeekAnalyzer` [see [3.1](#3.1)] completes validation and initialization.

This page covers the `EfiSeek` class architecture, initialization process, main analysis workflow, and result consolidation. For details on specific analysis techniques, see:
- GUID discovery and SMI categorization: [3.2.1](#3.2.1)
- Protocol location and installation: [3.2.2](#3.2.2)  
- SMI handler registration detection: [3.2.3](#3.2.3)

For parameter tracking mechanisms, see [4.1](#4.1). For Pcode interpretation utilities, see [4.2](#4.2).

Sources: [src/main/java/efiSeek/EfiSeek.java:1-760]()

## Class Architecture

The `EfiSeek` class serves as the central orchestrator for UEFI firmware analysis. It inherits Ghidra API abstractions from `EfiUtils` and composes specialized analysis components.

### Class Structure

```mermaid
classDiagram
    class EfiUtils {
        <<base class>>
        +FlatProgramAPI api
        +defineData()
        +defineVar()
        +createFunctionFormDifinition()
    }
    
    class EfiSeek {
        -Memory mem
        -Address imageBase
        -DataTypeManager uefiHeadersArchive
        -HashMap~String,String~ guids
        -VarnodeConverter varnodeConverter
        -HashMap~Function,DecompileResults~ decompileFunction
        -JSONObject meta
        -JSONObject locateProtocol
        -JSONObject installProtocol
        -JSONObject interrupts
        -Integer nameCount
        -String[] uefiFuncList
        
        +EfiSeek(Program, String)
        +findGuids()
        +defineUefiFunctions()
        +forwardSystemTable()
        +updateMemBlockPermission()
        -parseGuidsBase()
        -locateProtocol(PcodeOpAST)
        -installProtocol(PcodeOpAST)
        -Reg2(PcodeOpAST)
        -childIterReg(PcodeOpAST)
        -regProtocolNotify(PcodeOpAST)
        -defineGuid(Varnode)
        -checkFuncParams(PcodeOpAST, String, Integer)
        -createMeta()
        -getMeta()
        -saveMeta()
    }
    
    class VarnodeConverter {
        +newVarnode(Varnode)
        +isGlobal()
        +isLocal()
        +getGlobalAddress()
    }
    
    class FuncParamForwarding {
        +forward(Function, int)
    }
    
    EfiUtils <|-- EfiSeek : extends
    EfiSeek --> VarnodeConverter : uses
    EfiSeek --> FuncParamForwarding : creates
    
    note for EfiSeek "Core engine: coordinates\nGUID discovery, protocol\nanalysis, SMI detection,\nand result storage"
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `mem` | Memory | Reference to program memory for byte scanning |
| `imageBase` | Address | Base address for calculating offsets |
| `uefiHeadersArchive` | DataTypeManager | UEFI structure definitions from GDT |
| `guids` | HashMap<String,String> | GUID-to-name mapping database |
| `varnodeConverter` | VarnodeConverter | Pcode variable analysis utility |
| `decompileFunction` | HashMap<Function,DecompileResults> | Cached decompilation results |
| `meta`, `locateProtocol`, `installProtocol`, `interrupts` | JSONObject | Analysis result storage |
| `uefiFuncList` | String[] | UEFI API function names to search for |
| `nameCount` | Integer | Counter for generating unique symbol names |

Sources: [src/main/java/efiSeek/EfiSeek.java:54-75]()

## Initialization and Setup

The `EfiSeek` constructor performs critical initialization tasks that prepare the analysis environment.

### Initialization Sequence

```mermaid
flowchart TD
    Constructor["EfiSeek(Program prog, String gdtFileName)"]
    
    SetupBasic["Setup Basic Fields:<br/>- currentProgram<br/>- imageBase<br/>- mem<br/>- monitor"]
    
    CreateConverter["Create VarnodeConverter<br/>instance"]
    
    LoadGDT["Load GDT Archive:<br/>FileDataTypeManager.openFileArchive()"]
    ExtractTypes["Extract All Data Types:<br/>getAllDataTypes()"]
    AddTypes["Add to Program DTM:<br/>addDataTypes()"]
    
    LoadGuidDB["Load GUID Database:<br/>guids-db.ini path"]
    ParseGuids["Parse GUID Mappings:<br/>parseGuidsBase()"]
    
    LoadMeta["Load Existing Metadata:<br/>getMeta()"]
    
    Constructor --> SetupBasic
    SetupBasic --> CreateConverter
    CreateConverter --> LoadGDT
    LoadGDT --> ExtractTypes
    ExtractTypes --> AddTypes
    AddTypes --> LoadGuidDB
    LoadGuidDB --> ParseGuids
    ParseGuids --> LoadMeta
```

**Constructor Steps:**

1. **Basic Setup** [src/main/java/efiSeek/EfiSeek.java:77-81](): Initialize program references, image base, memory handle, and task monitor
2. **VarnodeConverter Creation** [src/main/java/efiSeek/EfiSeek.java:81](): Instantiate Pcode analysis helper
3. **GDT Loading** [src/main/java/efiSeek/EfiSeek.java:83-96](): 
   - Open architecture-specific GDT file (`Behemotx32.gdt` or `Behemotx64.gdt`)
   - Extract all UEFI data types
   - Add types to program's DataTypeManager with `KEEP_HANDLER` conflict resolution
4. **GUID Database Loading** [src/main/java/efiSeek/EfiSeek.java:97-104](): Resolve path to `guids-db.ini`
5. **GUID Parsing** [src/main/java/efiSeek/EfiSeek.java:108-132](): Parse INI file into `guids` HashMap
6. **Metadata Retrieval** [src/main/java/efiSeek/EfiSeek.java:105](): Load previously stored analysis results if available

### GUID Database Parsing

The `parseGuidsBase()` method reads the `guids-db.ini` file and constructs the GUID lookup table:

```mermaid
flowchart LR
    ReadFile["Read guids-db.ini<br/>as String"]
    Split["Split by delimiters:<br/>[ {}=\n\r\t]+"]
    Filter["Filter section headers:<br/>[EDK], [AMI], etc."]
    BuildMap["Build HashMap:<br/>GUID → Name"]
    
    ReadFile --> Split
    Split --> Filter
    Filter --> BuildMap
```

The parser handles multiple vendor sections (EDK, AMI, Apple, Intel, Insyde, etc.) and creates mappings like:
- `"290217FC-31F8-4C99-84A3-C38E1DEC8E4A"` → `"EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID"`

Sources: [src/main/java/efiSeek/EfiSeek.java:76-106](), [src/main/java/efiSeek/EfiSeek.java:108-132]()

## Analysis Workflow

The `EfiSeek` class coordinates multiple analysis phases through public methods called by `EfiSeekAnalyzer`.

### Public Analysis Methods

```mermaid
flowchart TB
    Analyzer["EfiSeekAnalyzer<br/>(caller)"]
    
    UpdatePerms["updateMemBlockPermission()<br/>Enable R/W/X on memory blocks"]
    FindGuids["findGuids()<br/>Scan memory for known GUIDs"]
    ForwardSysTable["forwardSystemTable()<br/>Track SystemTable parameter"]
    DefineUEFI["defineUefiFunctions()<br/>Main analysis loop"]
    
    Analyzer -->|1| UpdatePerms
    Analyzer -->|2| FindGuids
    Analyzer -->|3| ForwardSysTable
    Analyzer -->|4| DefineUEFI
    
    DefineUEFI --> DecompLoop["For each function:<br/>Decompile to Pcode"]
    DecompLoop --> MatchCalls["Match CALLIND operations<br/>against uefiFuncList"]
    MatchCalls --> Handlers["Dispatch to handler methods:<br/>- locateProtocol()<br/>- installProtocol()<br/>- Reg2()<br/>- childIterReg()<br/>- regProtocolNotify()"]
    Handlers --> Consolidate["createMeta()<br/>Consolidate results"]
    Consolidate --> Save["saveMeta()<br/>Persist to metaBlock"]
```

Sources: [src/main/java/efiSeek/EfiSeek.java:749-759](), [src/main/java/efiSeek/EfiSeek.java:134-214](), [src/main/java/efiSeek/EfiSeek.java:739-747](), [src/main/java/efiSeek/EfiSeek.java:592-691]()

### Memory Permission Update

The `updateMemBlockPermission()` method ensures all memory blocks are writable for annotation:

```java
// Pseudocode from EfiSeek.java:749-759
for each MemoryBlock in mem.getBlocks():
    block.setPermissions(read=true, write=true, execute=true)
```

This enables subsequent `defineData()` and `defineVar()` operations to modify the program database.

Sources: [src/main/java/efiSeek/EfiSeek.java:749-759]()

### GUID Discovery

The `findGuids()` method scans memory linearly for 16-byte GUID patterns:

```mermaid
flowchart TD
    Start["Start at mem.getMinAddress()"]
    Loop["For each address<br/>(4-byte alignment)"]
    Read["Read 16 bytes"]
    Convert["Convert to Guid object"]
    CheckZero{"Is null GUID<br/>00000000-...?"}
    CheckKnown{"Is in guids<br/>HashMap?"}
    Categorize["Categorize by name:<br/>- Hardware SMI<br/>- Software SMI<br/>- Unknown"]
    DefineData["defineData() as EFI_GUID<br/>with protocol name"]
    Next["Advance 4 bytes"]
    
    Start --> Loop
    Loop --> Read
    Read --> Convert
    Convert --> CheckZero
    CheckZero -->|Yes| Next
    CheckZero -->|No| CheckKnown
    CheckKnown -->|No| Next
    CheckKnown -->|Yes| Categorize
    Categorize --> DefineData
    DefineData --> Next
    Next --> Loop
```

**Categorization Logic** [src/main/java/efiSeek/EfiSeek.java:151-205]():

The method uses a switch statement to categorize SMI handler types based on GUID names:

| GUID Name Pattern | Category | JSON Field |
|-------------------|----------|------------|
| `EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `hwSmi.gpiHandler` |
| `EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `hwSmi.ioTrapHandler` |
| `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` | Software SMI | `swSmi.swSmiHandler` |
| `PCH_*_SMI_DISPATCH_PROTOCOL_GUID` | Hardware SMI | `hwSmi.pch*Handler` |

Sources: [src/main/java/efiSeek/EfiSeek.java:134-214]()

## Core Analysis Methods

The `defineUefiFunctions()` method is the main analysis loop that identifies UEFI API calls through Pcode decompilation.

### Analysis Loop Structure

```mermaid
flowchart TB
    Init["Initialize DecompInterface"]
    CollectFuncs["Collect all Functions<br/>into funcWithCallInd list"]
    
    LoopFuncs["For each UEFI function type<br/>in uefiFuncList"]
    
    DecompFunc["For each Function:<br/>Decompile to HighFunction"]
    
    IterPcode["Iterate Pcode operations"]
    
    CheckCALLIND{"Is CALLIND<br/>operation?"}
    
    CheckType{"Does call target type<br/>match uefiFuncList[i]?"}
    
    AddToSet["Add PcodeOpAST to callInd set"]
    
    RemoveEmpty["Remove functions with<br/>no CALLIND from list"]
    
    CacheDecomp["Cache DecompileResults<br/>in decompileFunction map"]
    
    DispatchHandlers["For each PcodeOpAST in callInd:<br/>Dispatch to handler method<br/>based on type"]
    
    Init --> CollectFuncs
    CollectFuncs --> LoopFuncs
    LoopFuncs --> DecompFunc
    DecompFunc --> IterPcode
    IterPcode --> CheckCALLIND
    CheckCALLIND -->|No| IterPcode
    CheckCALLIND -->|Yes| CheckType
    CheckType -->|No| IterPcode
    CheckType -->|Yes| AddToSet
    AddToSet --> IterPcode
    IterPcode -->|Done| RemoveEmpty
    RemoveEmpty --> CacheDecomp
    CacheDecomp --> DispatchHandlers
    DispatchHandlers --> LoopFuncs
    LoopFuncs -->|All types processed| Finalize["createMeta()<br/>saveMeta()"]
```

**UEFI Function List** [src/main/java/efiSeek/EfiSeek.java:73-74]():

```java
String[] uefiFuncList = {
    "EFI_LOCATE_PROTOCOL",
    "EFI_SMM_GET_SMST_LOCATION2", 
    "EFI_LOCATE_PROTOCOL",
    "EFI_SMM_REGISTER_PROTOCOL_NOTIFY",
    "REGISTER",  // Matches various *REGISTER* function types
    "EFI_INSTALL_PROTOCOL_INTERFACE"
}
```

Sources: [src/main/java/efiSeek/EfiSeek.java:592-691](), [src/main/java/efiSeek/EfiSeek.java:73-74]()

### Handler Dispatch Mechanism

Once CALLIND operations are identified, they are dispatched to specialized handler methods:

```mermaid
graph TD
    PcodeOp["PcodeOpAST<br/>(CALLIND operation)"]
    
    GetType["pCode.getInput(0)<br/>.getHigh()<br/>.getDataType()<br/>.getName()"]
    
    Switch{"Switch on<br/>type name"}
    
    LocateProto["locateProtocol(pCode)<br/>Handle LOCATE_PROTOCOL"]
    InstallProto["installProtocol(pCode)<br/>Handle INSTALL_PROTOCOL"]
    GetSmst["getSmstLocation2(pCode)<br/>Handle GET_SMST_LOCATION2"]
    Reg2Handler["Reg2(pCode)<br/>Handle SMI REGISTER2"]
    ChildHandler["childIterReg(pCode)<br/>Handle INTERRUPT_REGISTER"]
    NotifyHandler["regProtocolNotify(pCode)<br/>Handle REGISTER_NOTIFY"]
    
    PcodeOp --> GetType
    GetType --> Switch
    Switch -->|"EFI_LOCATE_PROTOCOL"| LocateProto
    Switch -->|"EFI_INSTALL_PROTOCOL_INTERFACE"| InstallProto
    Switch -->|"EFI_SMM_GET_SMST_LOCATION2"| GetSmst
    Switch -->|"*_REGISTER2"| Reg2Handler
    Switch -->|"EFI_SMM_INTERRUPT_REGISTER"| ChildHandler
    Switch -->|"EFI_SMM_REGISTER_PROTOCOL_NOTIFY"| NotifyHandler
```

Sources: [src/main/java/efiSeek/EfiSeek.java:647-686]()

### Parameter Validation and Recovery

The `checkFuncParams()` method ensures correct parameter counts for indirect calls:

```mermaid
flowchart TD
    GetSig["Get FunctionSignature<br/>from uefiHeadersArchive or parse"]
    CheckCount{"pCode.getNumInputs() - 1<br/>== expected params?"}
    Warn["Log warning:<br/>Wrong parameter count"]
    Override["Start transaction:<br/>HighFunctionDBUtil.writeOverride()"]
    Redecomp["Redecompile function:<br/>Get updated PcodeOpAST"]
    Verify{"Parameter count<br/>now correct?"}
    Success["Return updated PcodeOpAST"]
    Fail["Log error: Recovery failed<br/>Return null"]
    
    GetSig --> CheckCount
    CheckCount -->|Match| Success
    CheckCount -->|Mismatch| Warn
    Warn --> Override
    Override --> Redecomp
    Redecomp --> Verify
    Verify -->|Yes| Success
    Verify -->|No| Fail
```

This recovery mechanism [src/main/java/efiSeek/EfiSeek.java:508-568]() handles cases where Ghidra's automatic signature inference is incorrect, forcing the correct prototype and re-decompiling.

Sources: [src/main/java/efiSeek/EfiSeek.java:508-568]()

## Handler Methods

Each handler method processes a specific UEFI API call type and populates corresponding JSON result objects.

### locateProtocol Handler

Processes `EFI_LOCATE_PROTOCOL` calls to identify protocol usage:

```mermaid
flowchart TD
    Validate["checkFuncParams(pCode,<br/>'EFI_LOCATE_PROTOCOL', 3)"]
    ExtractGuid["defineGuid(pCode.getInput(1))<br/>Extract GUID parameter"]
    LookupName["Look up protocol name<br/>in guids HashMap"]
    GetType["Get protocol structure type<br/>from uefiHeadersArchive"]
    ConvertOut["varnodeConverter.newVarnode(<br/>pCode.getInput(3))"]
    DefineOutVar["Define output variable:<br/>- defineData() if global<br/>- defineVar() if local"]
    RecordJSON["Create JSONObject:<br/>- name<br/>- function name<br/>- guid"]
    StoreResult["Store in locateProtocol<br/>by pCode offset"]
    
    Validate --> ExtractGuid
    ExtractGuid --> LookupName
    LookupName --> GetType
    GetType --> ConvertOut
    ConvertOut --> DefineOutVar
    DefineOutVar --> RecordJSON
    RecordJSON --> StoreResult
```

**Example JSON Output:**
```json
{
  "12345": {
    "name": "EFI_SMM_BASE2_PROTOCOL",
    "function name": "DxeInitialization",
    "guid": "F4CCBFB7-F6E0-47FD-9DD4-10A8F150C191"
  }
}
```

Sources: [src/main/java/efiSeek/EfiSeek.java:247-290]()

### installProtocol Handler

Processes `EFI_INSTALL_PROTOCOL_INTERFACE` calls:

```mermaid
flowchart TD
    Validate["checkFuncParams(pCode,<br/>'EFI_INSTALL_PROTOCOL_INTERFACE', 4)"]
    HandleParam["varnodeConverter.newVarnode(<br/>pCode.getInput(1))<br/>Define Handle parameter"]
    ExtractGuid["defineGuid(pCode.getInput(2))<br/>Extract GUID parameter"]
    InterfaceParam["varnodeConverter.newVarnode(<br/>pCode.getInput(4))"]
    DefineInterface["Define interface structure:<br/>- Global: defineData()<br/>- Local: defineVar()"]
    RecordJSON["Create JSONObject:<br/>- name<br/>- function name<br/>- guid"]
    Store["Store in installProtocol<br/>by pCode offset"]
    
    Validate --> HandleParam
    HandleParam --> ExtractGuid
    ExtractGuid --> InterfaceParam
    InterfaceParam --> DefineInterface
    DefineInterface --> RecordJSON
    RecordJSON --> Store
```

Sources: [src/main/java/efiSeek/EfiSeek.java:292-351]()

### Reg2 Handler (SMI Registration)

Processes SMI handler registration calls for hardware and software SMI types:

```mermaid
flowchart TD
    GetType["Get call type from<br/>pCode.getInput(0)<br/>.getHigh().getDataType()"]
    Determine["Determine handler type:<br/>- Power Button → pwrButtonHandler<br/>- SX → sxHandler<br/>- SW → swSmiHandler<br/>- Periodic Timer → periodicTimerHandler<br/>- etc."]
    SelectRoot["Select JSON root:<br/>hwSmi or swSmi"]
    Validate["checkFuncParams(pCode,<br/>funcDefName, 3)"]
    ExtractHandler["varnodeConverter.newVarnode(<br/>pCode.getInput(2))<br/>Extract handler function address"]
    CreateFunc["createFunctionFormDifinition(<br/>address,<br/>EFI_SMM_HANDLER_ENTRY_POINT2,<br/>funcName)"]
    Record["Store in JSON:<br/>- function offset<br/>- function name"]
    
    GetType --> Determine
    Determine --> SelectRoot
    SelectRoot --> Validate
    Validate --> ExtractHandler
    ExtractHandler --> CreateFunc
    CreateFunc --> Record
```

**Handler Type Mapping** [src/main/java/efiSeek/EfiSeek.java:363-401]():

| Data Type Name | Handler Name | JSON Root |
|----------------|--------------|-----------|
| `EFI_SMM_POWER_BUTTON_REGISTER2` | `pwrButtonHandler` | `hwSmi` |
| `EFI_SMM_SW_REGISTER2` | `swSmiHandler` | `swSmi` |
| `EFI_SMM_SX_REGISTER2` | `sxHandler` | `hwSmi` |
| `EFI_SMM_PERIODIC_TIMER_REGISTER2` | `periodicTimerHandler` | `hwSmi` |
| `EFI_SMM_IO_TRAP_DISPATCH2_REGISTER` | `ioTrapHandler` | `hwSmi` |

Sources: [src/main/java/efiSeek/EfiSeek.java:353-435]()

### childIterReg Handler

Processes child interrupt registration calls:

```mermaid
flowchart TD
    Validate["checkFuncParams(pCode,<br/>'EFI_SMM_INTERRUPT_REGISTER', 3)"]
    ExtractHandler["varnodeConverter.newVarnode(<br/>pCode.getInput(1))<br/>Extract handler function"]
    DefineFunc["createFunctionFormDifinition(<br/>address,<br/>EFI_SMM_HANDLER_ENTRY_POINT2,<br/>'ChildSmiHandler' + nameCount)"]
    ExtractGuid["defineGuid(pCode.getInput(2))<br/>Extract interrupt GUID"]
    LookupName["Look up protocol name<br/>from guids HashMap"]
    Record["Create JSONObject:<br/>- guid<br/>- name<br/>- function offset<br/>- function name"]
    Store["Store in childSmi<br/>by pCode offset"]
    
    Validate --> ExtractHandler
    ExtractHandler --> DefineFunc
    DefineFunc --> ExtractGuid
    ExtractGuid --> LookupName
    LookupName --> Record
    Record --> Store
```

Sources: [src/main/java/efiSeek/EfiSeek.java:437-483]()

### System Table Forwarding

The `forwardSystemTable()` method tracks the SystemTable parameter through the call graph:

```mermaid
flowchart LR
    SetMain["setMain()<br/>Define ModuleEntryPoint<br/>with _ModuleEntryPoint signature"]
    GetEntry["getFunctionAt(getEntryPoint())<br/>Get entry point Function"]
    CreateForwarder["new FuncParamForwarding(program)"]
    ForwardParam0["forward(entryPoint, 0)<br/>Track ImageHandle"]
    ForwardParam1["forward(entryPoint, 1)<br/>Track SystemTable"]
    
    SetMain --> GetEntry
    GetEntry --> CreateForwarder
    CreateForwarder --> ForwardParam0
    ForwardParam0 --> ForwardParam1
```

This delegates to the `FuncParamForwarding` class [see [4.1](#4.1)] to propagate the SystemTable pointer, enabling identification of Boot Services and Runtime Services table accesses.

Sources: [src/main/java/efiSeek/EfiSeek.java:739-747](), [src/main/java/efiSeek/EfiSeek.java:216-221]()

## Result Consolidation and Persistence

Analysis results are accumulated in separate JSONObject fields during analysis and consolidated before persistence.

### Metadata Structure

```mermaid
graph TB
    meta["meta<br/>(Root JSONObject)"]
    
    locProto["locate protocol<br/>(JSONObject)"]
    instProto["install protocol<br/>(JSONObject)"]
    interrupts["interrupts<br/>(JSONObject)"]
    
    childSmi["child<br/>(JSONObject)"]
    swSmi["swSmi<br/>(JSONObject)"]
    hwSmi["hwSmi<br/>(JSONObject)"]
    
    locEntry["Offset → Protocol Info"]
    instEntry["Offset → Protocol Info"]
    childEntry["Offset → Handler Info"]
    swEntry["Offset → Handler Info"]
    hwEntry["Offset → Handler Info"]
    
    meta --> locProto
    meta --> instProto
    meta --> interrupts
    
    interrupts --> childSmi
    interrupts --> swSmi
    interrupts --> hwSmi
    
    locProto --> locEntry
    instProto --> instEntry
    childSmi --> childEntry
    swSmi --> swEntry
    hwSmi --> hwEntry
```

**Field Mapping:**

| Class Field | JSON Path | Content |
|-------------|-----------|---------|
| `locateProtocol` | `meta["locate protocol"]` | Map of offset → protocol location info |
| `installProtocol` | `meta["install protocol"]` | Map of offset → protocol installation info |
| `childSmi` | `meta["interrupts"]["child"]` | Map of offset → child interrupt handler info |
| `swSmi` | `meta["interrupts"]["swSmi"]` | Map of offset → software SMI handler info |
| `hwSmi` | `meta["interrupts"]["hwSmi"]` | Map of offset → hardware SMI handler info |

Sources: [src/main/java/efiSeek/EfiSeek.java:63-69]()

### Consolidation Process

The `createMeta()` method assembles the final JSON structure:

```mermaid
flowchart LR
    Individual["Individual JSON Objects:<br/>- locateProtocol<br/>- installProtocol<br/>- childSmi<br/>- swSmi<br/>- hwSmi"]
    
    Assemble["createMeta()"]
    
    Nested["Nest SMI types:<br/>interrupts.put('child', childSmi)<br/>interrupts.put('swSmi', swSmi)<br/>interrupts.put('hwSmi', hwSmi)"]
    
    TopLevel["Add to meta:<br/>meta.put('locate protocol', ...)<br/>meta.put('install protocol', ...)<br/>meta.put('interrupts', ...)"]
    
    Individual --> Assemble
    Assemble --> Nested
    Nested --> TopLevel
```

Sources: [src/main/java/efiSeek/EfiSeek.java:693-703]()

### Persistence Mechanism

The `saveMeta()` method stores results in a special memory block:

```mermaid
flowchart TD
    Check["Check for existing metaBlock"]
    Remove["removeMemoryBlock(metaBlock)<br/>if exists"]
    Convert["meta.toString().getBytes()<br/>Convert JSON to byte array"]
    Create["createMemoryBlock(<br/>'metaBlock',<br/>address 0x0,<br/>bytes,<br/>overlay=true)"]
    
    Check --> Remove
    Remove --> Convert
    Convert --> Create
```

**Memory Block Properties:**
- **Name:** `metaBlock`
- **Type:** Overlay block at address `0x0`
- **Content:** Serialized JSON string as UTF-8 bytes
- **Persistence:** Saved with Ghidra project database

The `getMeta()` method reverses this process during initialization:

```mermaid
flowchart LR
    GetBlock["getMemoryBlock('metaBlock')"]
    ReadBytes["metaBlock.getBytes()<br/>Read entire block"]
    Parse["new JSONObject(string)<br/>Parse JSON"]
    Extract["Extract individual objects:<br/>- locateProtocol<br/>- installProtocol<br/>- interrupts subtree"]
    
    GetBlock --> ReadBytes
    ReadBytes --> Parse
    Parse --> Extract
```

Sources: [src/main/java/efiSeek/EfiSeek.java:727-737](), [src/main/java/efiSeek/EfiSeek.java:705-725]()

## Decompilation Caching

To optimize performance, the `defineUefiFunctions()` method caches decompilation results in the `decompileFunction` HashMap.

### Cache Strategy

```mermaid
flowchart TD
    Decompile["DecompileResults res =<br/>decomp.decompileFunction(func, 120, monitor)"]
    CheckCache{"decompileFunction<br/>contains func?"}
    Remove["Remove old entry"]
    Add["Put new entry:<br/>decompileFunction.put(func, res)"]
    
    Decompile --> CheckCache
    CheckCache -->|Yes| Remove
    CheckCache -->|No| Add
    Remove --> Add
```

This prevents redundant decompilation when analyzing multiple UEFI function types within the same function, significantly improving analysis speed for large firmware modules.

Sources: [src/main/java/efiSeek/EfiSeek.java:638-645]()

## Error Handling and Logging

The `EfiSeek` class uses Ghidra's `Msg` logging system for diagnostics:

| Log Level | Usage | Example Location |
|-----------|-------|------------------|
| `Msg.info()` | Protocol/GUID identification | [src/main/java/efiSeek/EfiSeek.java:150]() |
| `Msg.warn()` | Parameter count mismatches | [src/main/java/efiSeek/EfiSeek.java:530-531]() |
| `Msg.error()` | Critical failures (GDT load, signature override) | [src/main/java/efiSeek/EfiSeek.java:93](), [src/main/java/efiSeek/EfiSeek.java:539]() |

**Exception Handling Pattern:**

Most handler methods declare `throws Exception` and propagate errors to the caller (`EfiSeekAnalyzer`), allowing analysis to continue even if individual construct detection fails.

Sources: [src/main/java/efiSeek/EfiSeek.java:50](), [src/main/java/efiSeek/EfiSeek.java:93](), [src/main/java/efiSeek/EfiSeek.java:530-531](), [src/main/java/efiSeek/EfiSeek.java:539]()

---

# Page: GUID Discovery and Categorization

# GUID Discovery and Categorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/guids-db.ini](data/guids-db.ini)
- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)

</details>



## Purpose and Scope

This page describes the GUID discovery and categorization subsystem within the `EfiSeek` analysis engine. This component scans firmware memory for 16-byte GUID patterns, matches them against a known protocol database, and categorizes SMI handler types based on the identified protocols. The categorization results are stored as JSON metadata for use in analysis reporting and batch processing.

For information about how the GUID database is structured and maintained, see [GUID Database](#6.2). For details on how the discovered protocols are analyzed through API call detection, see [Protocol Analysis](#3.2.2). For SMI handler registration detection through function calls, see [SMI Handler Detection](#3.2.3).

## Overview

GUID discovery operates in two phases:

1. **Database Loading**: Parse `guids-db.ini` to build an in-memory mapping of GUID strings to protocol names
2. **Memory Scanning**: Iterate through firmware memory in 4-byte increments, extract 16-byte sequences, compare against the database, and categorize matches

The categorization system identifies three classes of SMI handlers:

| Category | Description | JSON Object |
|----------|-------------|-------------|
| Hardware SMI | Handlers triggered by hardware events (GPIO, USB, power button, etc.) | `hwSmi` |
| Software SMI | Handlers triggered by software interrupt (SW_DISPATCH2) | `swSmi` |
| Child SMI | Handlers registered through INTERRUPT_REGISTER | `childSmi` |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:54-69](), [src/main/java/efiSeek/EfiSeek.java:134-214]()

## GUID Database Structure

The `guids` HashMap stores the mapping from GUID string representations to protocol names. The database is populated from the `guids-db.ini` file during `EfiSeek` constructor execution.

### Database Loading Process

```mermaid
flowchart TD
    Constructor["EfiSeek Constructor"] --> GetPath["guidBasePath = get path to guids-db.ini"]
    GetPath --> Parse["parseGuidsBase()"]
    Parse --> Read["Files.readString(guidBasePath)"]
    Read --> Split["Split by delimiters: spaces, braces, equals, newlines"]
    Split --> Filter["Filter section headers: [EDK], [AMI], [INTEL], etc."]
    Filter --> Populate["Populate guids HashMap<String, String>"]
    Populate --> Store["Key: GUID string<br/>Value: Protocol name"]
    
    Store --> Ready["Database ready for lookup"]
```

**Diagram: GUID Database Loading Pipeline**

The parser uses a delimiter pattern `"[ {}=\n\r\t]+"` to tokenize the file, then iterates in pairs, skipping vendor section headers. Each pair consists of a protocol name followed by its GUID string.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:98-106](), [src/main/java/efiSeek/EfiSeek.java:108-132]()

### In-Memory Storage

| Field | Type | Purpose |
|-------|------|---------|
| `guids` | `HashMap<String, String>` | Maps GUID strings to protocol names |
| `guidBasePath` | `Path` | File path to guids-db.ini |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:58-59]()

## Memory Scanning Algorithm

The `findGuids()` method performs exhaustive memory scanning to identify GUID patterns. The algorithm prioritizes coverage over performance by checking every 4-byte aligned address.

### Scanning Process

```mermaid
flowchart TD
    Start["findGuids() called"] --> GetBounds["start = mem.getMinAddress()<br/>end = mem.getMaxAddress()"]
    GetBounds --> Loop["for Addr in [start, end-4], step=4"]
    
    Loop --> ReadBytes["Read 16 bytes at Addr"]
    ReadBytes --> CatchErr{MemoryAccessException?}
    CatchErr -->|Yes| Continue["continue to next address"]
    CatchErr -->|No| CreateGuid["Convert bytes to Guid object"]
    
    CreateGuid --> CheckNull{"GUID == 00000000-0000-0000-0000-000000000000?"}
    CheckNull -->|Yes| Continue
    CheckNull -->|No| Lookup["Check if GUID in guids HashMap"]
    
    Lookup --> Found{Found in database?}
    Found -->|No| Continue
    Found -->|Yes| Categorize["Categorize by protocol name"]
    
    Categorize --> DefineData["defineData() with EFI_GUID type<br/>Label with protocol name"]
    DefineData --> Continue
    
    Continue --> Loop
```

**Diagram: Memory Scanning and GUID Identification Flow**

**Sources:** [src/main/java/efiSeek/EfiSeek.java:134-214]()

### Key Implementation Details

| Aspect | Implementation | Rationale |
|--------|---------------|-----------|
| Alignment | 4-byte boundaries | GUIDs in UEFI are typically aligned to 4 bytes |
| Step size | `Addr = Addr.add(4)` | Balance between coverage and performance |
| Null filtering | Skip `00000000-0000-0000-0000-000000000000` | Eliminate false positives from zero-filled memory |
| Error handling | Catch `MemoryAccessException`, continue | Handle unmapped or protected memory regions |

The `Guid` class handles byte-to-string conversion following UEFI specification endianness rules.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:138-148]()

## SMI Handler Categorization

When a GUID is found in the database, its protocol name determines the SMI handler category. The categorization uses a switch statement mapping protocol names to JSON boolean flags.

### Hardware SMI Handler Mapping

```mermaid
graph TD
    subgraph "Hardware SMI Categories"
        GPI["EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.gpiHandler"]
        ICHN["EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.ichnHandler"]
        IOTRAP["EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.ioTrapHandler"]
        TIMER["EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.periodicTimerHandler"]
        PWR["EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.pwrButtonHandler"]
        SX["EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.sxHandler"]
        USB["EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.usbHandler"]
        STANDBY["EFI_SMM_STANDBY_BUTTON_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.standbyButtonHandler"]
        TCO["PCH_TCO_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchTcoHandler"]
        PCIE["PCH_PCIE_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchPcieHandler"]
        ACPI["PCH_ACPI_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchAcpiHandler"]
        GPIO["PCH_GPIO_UNLOCK_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchGpioUnlockHandler"]
        PCH["PCH_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchHandler"]
        ESPI["PCH_ESPI_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchEspiHandler"]
        ACPIEN["EFI_ACPI_EN_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.acpiEnHandler"]
        ACPIDIS["EFI_ACPI_DIS_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.acpiDisHandler"]
    end
```

**Diagram: Hardware SMI Protocol GUID to Handler Type Mapping**

**Sources:** [src/main/java/efiSeek/EfiSeek.java:152-199]()

### Software SMI Handler Mapping

| Protocol GUID | JSON Field | Handler Type |
|--------------|------------|--------------|
| `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` | `swSmi.swSmiHandler` | Software interrupt handler |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:200-202]()

### Categorization Implementation

The switch statement in `findGuids()` uses string comparison on protocol names to set boolean flags in the appropriate JSON object:

```
case ("EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID"):
    this.hwSmi.put("gpiHandler", true);
    break;
```

This approach enables:
- Multiple handler types per firmware module
- Boolean presence detection (not counting instances)
- Simple serialization to JSON metadata

**Sources:** [src/main/java/efiSeek/EfiSeek.java:151-205]()

## Ghidra Annotation

After categorization, each discovered GUID is defined as structured data in Ghidra's memory model, enabling proper visualization and cross-referencing.

### Data Definition Process

```mermaid
flowchart LR
    Match["GUID matched in database"] --> GetType["Get EFI_GUID DataType<br/>from uefiHeadersArchive"]
    GetType --> GetName["protocolName = guids.get(strGuid)"]
    GetName --> Define["defineData(Addr, EFI_GUID, protocolName, null)"]
    Define --> Result["Data defined in Ghidra listing"]
```

**Diagram: GUID Data Type Application in Ghidra**

The `defineData()` method (inherited from `EfiUtils`) creates a structured data item at the GUID's memory address, with:
- **Type**: `EFI_GUID` from the behemot.h GDT archive
- **Label**: The protocol name from the database
- **Effect**: Ghidra displays the GUID as a structured type with a meaningful name

**Sources:** [src/main/java/efiSeek/EfiSeek.java:206-211]()

## Output JSON Structure

The categorization results populate three JSON objects that are later merged into the metadata block.

### JSON Object Schema

```mermaid
classDiagram
    class hwSmi {
        +Boolean gpiHandler
        +Boolean ichnHandler
        +Boolean ioTrapHandler
        +Boolean periodicTimerHandler
        +Boolean pwrButtonHandler
        +Boolean sxHandler
        +Boolean usbHandler
        +Boolean standbyButtonHandler
        +Boolean pchTcoHandler
        +Boolean pchPcieHandler
        +Boolean pchAcpiHandler
        +Boolean pchGpioUnlockHandler
        +Boolean pchHandler
        +Boolean pchEspiHandler
        +Boolean acpiEnHandler
        +Boolean acpiDisHandler
    }
    
    class swSmi {
        +Boolean swSmiHandler
    }
    
    class childSmi {
        +Object registered_handlers
    }
    
    class interrupts {
        +hwSmi hwSmi
        +swSmi swSmi
        +childSmi child
    }
    
    class meta {
        +Object locate_protocol
        +Object install_protocol
        +interrupts interrupts
    }
    
    interrupts --> hwSmi
    interrupts --> swSmi
    interrupts --> childSmi
    meta --> interrupts
```

**Diagram: JSON Metadata Structure for SMI Handler Categorization**

The `createMeta()` method consolidates these objects into the hierarchical structure that is serialized to the `metaBlock` memory block.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:66-69](), [src/main/java/efiSeek/EfiSeek.java:693-703]()

## Integration with Analysis Pipeline

GUID discovery executes early in the analysis pipeline, before function-level analysis, to establish foundational knowledge about the firmware module's capabilities.

### Execution Context

```mermaid
sequenceDiagram
    participant Analyzer as EfiSeekAnalyzer
    participant EfiSeek as EfiSeek
    participant Memory as Ghidra Memory
    participant DB as guids HashMap
    
    Analyzer->>EfiSeek: new EfiSeek(program, gdtFileName)
    EfiSeek->>DB: parseGuidsBase()
    activate DB
    DB-->>EfiSeek: Database loaded
    deactivate DB
    
    Analyzer->>EfiSeek: findGuids()
    activate EfiSeek
    
    loop For each 4-byte aligned address
        EfiSeek->>Memory: Read 16 bytes
        Memory-->>EfiSeek: Raw GUID bytes
        EfiSeek->>DB: Lookup GUID string
        alt GUID found
            DB-->>EfiSeek: Protocol name
            EfiSeek->>EfiSeek: Update hwSmi/swSmi/childSmi
            EfiSeek->>Memory: defineData(EFI_GUID, name)
        end
    end
    
    deactivate EfiSeek
    
    Analyzer->>EfiSeek: defineUefiFunctions()
    Note over Analyzer,EfiSeek: Function analysis uses<br/>categorization results
```

**Diagram: GUID Discovery in Analysis Pipeline Sequence**

The categorization metadata guides subsequent analysis phases and enables the `TransferEfiFilesToProject` script to organize modules by SMI type.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:76-106](), [src/main/java/efiSeek/EfiSeek.java:134-214]()

## Data Flow Summary

| Stage | Input | Processing | Output |
|-------|-------|------------|--------|
| Database Load | guids-db.ini file | Parse and populate HashMap | `guids` HashMap |
| Memory Scan | Firmware memory bytes | 16-byte pattern matching | GUID addresses |
| Database Lookup | GUID string | HashMap lookup | Protocol name |
| Categorization | Protocol name | Switch statement logic | JSON boolean flags |
| Annotation | GUID address + protocol name | Ghidra data definition | Structured data in listing |
| Persistence | JSON objects | Serialize to metaBlock | Persistent metadata |

This systematic approach ensures comprehensive coverage of GUID-based protocol references in UEFI firmware, forming the foundation for deeper semantic analysis of SMI handlers and protocol interactions.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:108-214]()

---

# Page: Protocol Analysis

# Protocol Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)

</details>



## Purpose and Scope

This document describes how efiSeek detects and analyzes UEFI protocol-related API calls within firmware binaries. Protocol analysis focuses on identifying three primary UEFI Boot Services operations: `LOCATE_PROTOCOL`, `INSTALL_PROTOCOL_INTERFACE`, and `REGISTER_PROTOCOL_NOTIFY`. These operations are critical for understanding how firmware modules discover, publish, and monitor UEFI protocols.

For information about the overall analysis engine architecture, see [EfiSeek - Analysis Engine](#3.2). For details on how GUIDs are discovered in memory, see [GUID Discovery and Categorization](#3.2.1). For information about SMI handler registration, see [SMI Handler Detection](#3.2.3).

## Overview

Protocol analysis operates by decompiling UEFI firmware functions into Pcode intermediate representation, then matching indirect call (`CALLIND`) operations against known UEFI API function signatures. When a match is found, efiSeek extracts the call parameters, resolves GUIDs to protocol names, applies appropriate data types, and records the findings in JSON metadata.

### Protocol Detection Pipeline

```mermaid
flowchart TB
    FuncList["uefiFuncList array<br/>[EFI_LOCATE_PROTOCOL,<br/>EFI_INSTALL_PROTOCOL_INTERFACE,<br/>EFI_SMM_REGISTER_PROTOCOL_NOTIFY,<br/>...]"]
    Decompile["Decompile Functions<br/>DecompInterface"]
    ExtractPcode["Extract PcodeOpAST<br/>operations"]
    FilterCallInd["Filter CALLIND<br/>operations"]
    MatchSig["Match function signature<br/>against uefiFuncList"]
    RouteHandler{"Route to handler"}
    
    LocateHandler["locateProtocol()"]
    InstallHandler["installProtocol()"]
    NotifyHandler["regProtocolNotify()"]
    
    ExtractParams["Extract parameters<br/>using VarnodeConverter"]
    ResolveGuid["Resolve GUID to<br/>protocol name"]
    ApplyTypes["Apply data types<br/>from GDT archive"]
    StoreMeta["Store in JSON metadata"]
    
    FuncList --> Decompile
    Decompile --> ExtractPcode
    ExtractPcode --> FilterCallInd
    FilterCallInd --> MatchSig
    MatchSig --> RouteHandler
    
    RouteHandler -->|"EFI_LOCATE_PROTOCOL"| LocateHandler
    RouteHandler -->|"EFI_INSTALL_PROTOCOL_INTERFACE"| InstallHandler
    RouteHandler -->|"EFI_SMM_REGISTER_PROTOCOL_NOTIFY"| NotifyHandler
    
    LocateHandler --> ExtractParams
    InstallHandler --> ExtractParams
    NotifyHandler --> ExtractParams
    
    ExtractParams --> ResolveGuid
    ResolveGuid --> ApplyTypes
    ApplyTypes --> StoreMeta
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:592-691]()

The `defineUefiFunctions()` method orchestrates protocol detection by iterating through all functions in the program, decompiling each one, and searching for indirect call operations that match known UEFI API signatures.

### Function Signature Matching

```mermaid
flowchart LR
    PcodeOp["PcodeOpAST<br/>CALLIND operation"]
    Input0["pCode.getInput(0)"]
    HighVar["getHigh()"]
    DataType["getDataType()"]
    TypeName["getName()"]
    Compare{"Compare against<br/>uefiFuncList"}
    Dispatch["Dispatch to<br/>appropriate handler"]
    
    PcodeOp --> Input0
    Input0 --> HighVar
    HighVar --> DataType
    DataType --> TypeName
    TypeName --> Compare
    Compare -->|"Match found"| Dispatch
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:613-630]()

Each indirect call contains a function pointer as its first input (index 0). The high-level data type name of this pointer indicates which UEFI API is being invoked, enabling signature-based dispatch to specialized handler methods.

## LOCATE_PROTOCOL Analysis

The `locateProtocol()` method processes calls to the UEFI Boot Services function `EFI_LOCATE_PROTOCOL`, which firmware uses to discover and obtain interfaces to already-installed protocols.

### Function Signature

```
EFI_STATUS EFIAPI LocateProtocol(
  IN  EFI_GUID  *Protocol,
  IN  VOID      *Registration OPTIONAL,
  OUT VOID      **Interface
);
```

### Analysis Workflow

```mermaid
flowchart TB
    CallInd["CALLIND PcodeOpAST<br/>EFI_LOCATE_PROTOCOL type"]
    ValidateParams["checkFuncParams()<br/>Expects 3 parameters"]
    ExtractGuid["Extract GUID parameter<br/>pCode.getInput(1)"]
    DefineGuid["defineGuid()<br/>Read 16-byte GUID from memory"]
    LookupName["Lookup in guids HashMap<br/>Resolve to protocol name"]
    DetermineType["Determine interface type<br/>from GDT archive"]
    ExtractInterface["Extract interface parameter<br/>pCode.getInput(3)"]
    ConvertVarnode["VarnodeConverter.newVarnode()"]
    CheckLocation{"Global or<br/>Local variable?"}
    DefineGlobal["defineData()<br/>Create global variable"]
    DefineLocal["defineVar()<br/>Create local variable"]
    StoreMeta["Store in locateProtocol<br/>JSONObject"]
    
    CallInd --> ValidateParams
    ValidateParams --> ExtractGuid
    ExtractGuid --> DefineGuid
    DefineGuid --> LookupName
    LookupName --> DetermineType
    DetermineType --> ExtractInterface
    ExtractInterface --> ConvertVarnode
    ConvertVarnode --> CheckLocation
    CheckLocation -->|"isGlobal()"| DefineGlobal
    CheckLocation -->|"isLocal()"| DefineLocal
    DefineGlobal --> StoreMeta
    DefineLocal --> StoreMeta
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:247-290]()

### Parameter Extraction Details

| Parameter Index | Purpose | Processing Method |
|-----------------|---------|-------------------|
| Input 1 | Protocol GUID | Extracted via `defineGuid()`, resolved to protocol name via `guids` HashMap |
| Input 3 | Output interface pointer | Converted to structured representation via `VarnodeConverter`, typed based on protocol |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:254-273]()

### Type Resolution Process

When a GUID is successfully resolved to a known protocol name:

1. **Extract protocol name:** `guidNameToProtocolName()` strips the `_GUID` suffix from the database entry
2. **Lookup type definition:** Search GDT archive for `"/behemot.h/" + protocolName + " *"`
3. **Apply type:** Use resolved type for the output interface parameter
4. **Fallback:** If type lookup fails, default to `INT64 *`

**Sources:** [src/main/java/efiSeek/EfiSeek.java:242-244](), [src/main/java/efiSeek/EfiSeek.java:261-272]()

### Variable Definition

The output interface parameter is analyzed to determine its storage location:

```mermaid
flowchart LR
    Varnode["Varnode from<br/>pCode.getInput(3)"]
    Convert["VarnodeConverter<br/>newVarnode()"]
    CheckGlobal{"isGlobal()"}
    CheckLocal{"isLocal()"}
    GlobalAddr["getGlobalAddress()"]
    LocalVar["getVariable()"]
    DefineData["defineData()<br/>Address, Type, Name"]
    DefineVar["defineVar()<br/>Variable, Type, Name"]
    
    Varnode --> Convert
    Convert --> CheckGlobal
    CheckGlobal -->|"true"| GlobalAddr
    GlobalAddr --> DefineData
    CheckGlobal -->|"false"| CheckLocal
    CheckLocal -->|"true"| LocalVar
    LocalVar --> DefineVar
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:273-281]()

### Metadata Storage

Each detected `LOCATE_PROTOCOL` call is recorded in the `locateProtocol` JSONObject with the following structure:

```json
{
  "<pcode_offset>": {
    "name": "protocol_name",
    "function name": "containing_function_name",
    "guid": "XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"
  }
}
```

The key is the Pcode operation's offset from the image base, enabling precise source location tracking.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:282-289]()

## INSTALL_PROTOCOL_INTERFACE Analysis

The `installProtocol()` method processes calls to `EFI_INSTALL_PROTOCOL_INTERFACE`, which firmware uses to publish protocol interfaces for other modules to discover.

### Function Signature

```
EFI_STATUS EFIAPI InstallProtocolInterface(
  IN OUT EFI_HANDLE     *Handle,
  IN     EFI_GUID       *Protocol,
  IN     EFI_INTERFACE_TYPE  InterfaceType,
  IN     VOID           *Interface
);
```

### Analysis Workflow

```mermaid
flowchart TB
    CallInd["CALLIND PcodeOpAST<br/>EFI_INSTALL_PROTOCOL_INTERFACE"]
    ValidateParams["checkFuncParams()<br/>Expects 4 parameters"]
    
    ExtractHandle["Extract Handle parameter<br/>pCode.getInput(1)"]
    ConvertHandle["VarnodeConverter.newVarnode()"]
    DefineHandle["Define as EFI_HANDLE *"]
    
    ExtractGuid["Extract GUID parameter<br/>pCode.getInput(2)"]
    DefineGuidVar["defineGuid()<br/>Read and label GUID"]
    ResolveProto["Resolve to protocol name"]
    
    ExtractInterface["Extract Interface parameter<br/>pCode.getInput(4)"]
    ConvertInterface["VarnodeConverter.newVarnode()"]
    LookupType["Lookup protocol structure<br/>in GDT archive"]
    DefineInterface["Define interface variable"]
    
    StoreMeta["Store in installProtocol<br/>JSONObject"]
    
    CallInd --> ValidateParams
    ValidateParams --> ExtractHandle
    ExtractHandle --> ConvertHandle
    ConvertHandle --> DefineHandle
    
    ValidateParams --> ExtractGuid
    ExtractGuid --> DefineGuidVar
    DefineGuidVar --> ResolveProto
    
    ValidateParams --> ExtractInterface
    ExtractInterface --> ConvertInterface
    ConvertInterface --> LookupType
    LookupType --> DefineInterface
    
    DefineHandle --> StoreMeta
    ResolveProto --> StoreMeta
    DefineInterface --> StoreMeta
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:292-351]()

### Parameter Processing

| Parameter Index | Purpose | Processing Method |
|-----------------|---------|-------------------|
| Input 1 | Handle pointer (output) | Typed as `EFI_HANDLE *`, named with `Handle` prefix |
| Input 2 | Protocol GUID | Extracted via `defineGuid()`, resolved to protocol name |
| Input 4 | Interface structure | Typed based on protocol, attempts to resolve protocol-specific structure |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:299-341]()

### Interface Type Resolution

For the interface parameter, efiSeek attempts to resolve the protocol-specific structure:

1. **For global variables:** Lookup `"/behemot.h/" + interfaceName` (without pointer modifier)
2. **If type found:** Apply the structure definition
3. **If not found:** Fallback to `INT64 *` for global, `INT64 *` for local
4. **Define variable:** Create appropriately-typed global data or local variable

This differs from `LOCATE_PROTOCOL` because `INSTALL_PROTOCOL_INTERFACE` receives a pointer to the structure itself, not a pointer-to-pointer.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:327-341]()

### Metadata Storage

```json
{
  "<pcode_offset>": {
    "name": "protocol_name",
    "function name": "containing_function_name",
    "guid": "XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"
  }
}
```

Stored in the `installProtocol` JSONObject with the same structure as `locateProtocol`, enabling downstream analysis to distinguish between protocol discovery and publication.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:343-350]()

## REGISTER_PROTOCOL_NOTIFY Analysis

The `regProtocolNotify()` method processes calls to `EFI_REGISTER_PROTOCOL_NOTIFY` and `EFI_SMM_REGISTER_PROTOCOL_NOTIFY`, which register callback functions to be invoked when specific protocols are installed.

### Function Signature

```
EFI_STATUS EFIAPI RegisterProtocolNotify(
  IN  EFI_GUID  *Protocol,
  IN  EFI_EVENT Event,
  OUT VOID      **Registration
);
```

### Analysis Workflow

```mermaid
flowchart TB
    CallInd["CALLIND PcodeOpAST<br/>EFI_REGISTER_PROTOCOL_NOTIFY type"]
    ValidateParams["checkFuncParams()<br/>Expects 3 parameters"]
    ExtractGuid["Extract GUID parameter<br/>pCode.getInput(1)"]
    DefineGuid["defineGuid()<br/>Read and label GUID"]
    ExtractCallback["Extract callback parameter<br/>pCode.getInput(2)"]
    ConvertCallback["VarnodeConverter.newVarnode()"]
    CheckGlobal{"isGlobal()?"}
    CreateFunc["createFunctionFormDifinition()<br/>Type: EFI_SMM_NOTIFY_FN"]
    NameFunc["Name: notify_<guid_prefix>"]
    
    CallInd --> ValidateParams
    ValidateParams --> ExtractGuid
    ExtractGuid --> DefineGuid
    ValidateParams --> ExtractCallback
    ExtractCallback --> ConvertCallback
    ConvertCallback --> CheckGlobal
    CheckGlobal -->|"true"| CreateFunc
    CreateFunc --> NameFunc
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:485-506]()

Unlike `LOCATE_PROTOCOL` and `INSTALL_PROTOCOL_INTERFACE`, notify callbacks do not have associated metadata storage. The analysis focuses on correctly typing the callback function pointer and creating a function definition at the callback address.

### Callback Function Definition

When a global callback address is detected:

1. **Extract address:** Use `VarnodeConverter.getGlobalAddress()`
2. **Apply signature:** Load `EFI_SMM_NOTIFY_FN` from GDT archive
3. **Create function:** Call `createFunctionFormDifinition()` at the callback address
4. **Name function:** Use `"notify_"` prefix followed by first 8 characters of GUID

**Sources:** [src/main/java/efiSeek/EfiSeek.java:500-503]()

## Parameter Validation and Recovery

All protocol analysis methods use `checkFuncParams()` to validate that indirect calls have the correct number of parameters according to their function signatures.

### Validation Process

```mermaid
flowchart TB
    PcodeOp["PcodeOpAST CALLIND"]
    GetFunc["getFunctionBefore()<br/>Find containing function"]
    LoadSig["Load FunctionSignature<br/>from GDT archive"]
    CountExpected["Expected params:<br/>fdef.getArguments().length"]
    CountActual["Actual params:<br/>pCode.getNumInputs() - 1"]
    Compare{"Counts match?"}
    Return["Return pCode"]
    Override["Override function signature<br/>HighFunctionDBUtil.writeOverride()"]
    Redecompile["updateCallIndPcode()<br/>Redecompile function"]
    CheckAgain{"Counts match now?"}
    ReturnNew["Return updated pCode"]
    ReturnNull["Return null"]
    
    PcodeOp --> GetFunc
    GetFunc --> LoadSig
    LoadSig --> CountExpected
    PcodeOp --> CountActual
    CountExpected --> Compare
    CountActual --> Compare
    Compare -->|"Yes"| Return
    Compare -->|"No"| Override
    Override --> Redecompile
    Redecompile --> CheckAgain
    CheckAgain -->|"Yes"| ReturnNew
    CheckAgain -->|"No"| ReturnNull
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:508-551]()

### Recovery Mechanism

When parameter count mismatches occur (typically due to incomplete or incorrect initial decompilation), efiSeek attempts recovery:

1. **Override signature:** Write the correct function signature to the Ghidra database at the call site using `HighFunctionDBUtil.writeOverride()`
2. **Redecompile:** Call `updateCallIndPcode()` to decompile the function again
3. **Extract updated Pcode:** Retrieve the `CALLIND` operation at the same address from the new high function
4. **Revalidate:** Check parameter count again
5. **Result:** Return updated Pcode if successful, null if recovery failed

**Sources:** [src/main/java/efiSeek/EfiSeek.java:532-550](), [src/main/java/efiSeek/EfiSeek.java:553-568]()

This recovery mechanism is critical because indirect calls through protocol function pointers often lack complete type information during initial analysis, leading to incorrect parameter inference.

## VarnodeConverter Integration

All protocol analysis methods rely on `VarnodeConverter` to transform low-level Pcode Varnodes into structured representations that identify variable locations and types.

### Varnode Analysis Pattern

```mermaid
flowchart LR
    Varnode["Pcode Varnode<br/>parameter operand"]
    NewVarnode["varnodeConverter<br/>.newVarnode(varnode)"]
    CheckType{"Variable type?"}
    Global["isGlobal() = true<br/>getGlobalAddress()"]
    Local["isLocal() = true<br/>getVariable()"]
    Ref["isRef() = true<br/>Reference type"]
    ApplyGlobal["defineData() at address"]
    ApplyLocal["defineVar() to variable"]
    
    Varnode --> NewVarnode
    NewVarnode --> CheckType
    CheckType --> Global
    CheckType --> Local
    CheckType --> Ref
    Global --> ApplyGlobal
    Local --> ApplyLocal
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:230-239](), [src/main/java/efiSeek/EfiSeek.java:273-281](), [src/main/java/efiSeek/EfiSeek.java:299-309](), [src/main/java/efiSeek/EfiSeek.java:327-341]()

For detailed information on how `VarnodeConverter` interprets Pcode operands, see [VarnodeConverter - Pcode Analysis](#4.2).

## GUID Definition and Resolution

The `defineGuid()` helper method is used by all protocol analysis functions to extract, label, and type GUID parameters.

### GUID Processing Flow

```mermaid
flowchart TB
    GuidVarnode["Varnode pointing to GUID"]
    Convert["VarnodeConverter.newVarnode()"]
    CheckGlobal{"isGlobal()?"}
    CheckLocal{"isLocal()?"}
    ReadBytes["Read 16 bytes from<br/>global address"]
    CreateGuid["new Guid(rawGuid)"]
    GetLabel["getLabel(guidAddr)<br/>Check existing label"]
    DefineData["defineData()<br/>Type: EFI_GUID<br/>Name: existing or unknown"]
    DefineVar["defineVar()<br/>Type: EFI_GUID<br/>Name: Guid<nameCount>"]
    ReturnGuid["Return Guid object"]
    
    GuidVarnode --> Convert
    Convert --> CheckGlobal
    CheckGlobal -->|"true"| ReadBytes
    ReadBytes --> CreateGuid
    CreateGuid --> GetLabel
    GetLabel --> DefineData
    DefineData --> ReturnGuid
    
    CheckGlobal -->|"false"| CheckLocal
    CheckLocal -->|"true"| DefineVar
    DefineVar --> ReturnGuid
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:570-590]()

The method returns a `Guid` object representing the extracted GUID, which calling methods then use to look up protocol names in the `guids` HashMap. For local variables, the GUID value cannot be determined statically, but the variable is still typed as `EFI_GUID`.

## Metadata Consolidation

All protocol analysis results are stored in separate JSONObjects during analysis, then consolidated by `createMeta()` into a hierarchical structure.

### JSON Metadata Structure

```mermaid
graph TB
    meta["meta<br/>JSONObject"]
    locateProto["locate protocol<br/>JSONObject"]
    installProto["install protocol<br/>JSONObject"]
    interrupts["interrupts<br/>JSONObject"]
    
    locateEntry["&lt;offset&gt;:<br/>{name, function name, guid}"]
    installEntry["&lt;offset&gt;:<br/>{name, function name, guid}"]
    
    meta --> locateProto
    meta --> installProto
    meta --> interrupts
    
    locateProto --> locateEntry
    installProto --> installEntry
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:693-703]()

### Storage Lifecycle

| Phase | Method | Description |
|-------|--------|-------------|
| **Accumulation** | Individual handler methods | Each protocol call adds an entry to `locateProtocol` or `installProtocol` JSONObject |
| **Consolidation** | `createMeta()` | Merges discrete JSONObjects into hierarchical `meta` structure |
| **Persistence** | `saveMeta()` | Serializes `meta.toString()` to `metaBlock` memory block at address 0x0 |
| **Retrieval** | `getMeta()` | Deserializes metaBlock contents back into working JSONObjects |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:688-691](), [src/main/java/efiSeek/EfiSeek.java:705-725](), [src/main/java/efiSeek/EfiSeek.java:727-737]()

For comprehensive information on the metadata storage system, see [Metadata Storage System](#2.2).

## Function Orchestration

The `defineUefiFunctions()` method coordinates all protocol analysis by implementing a two-level iteration strategy.

### Orchestration Architecture

```mermaid
flowchart TB
    Start["defineUefiFunctions()"]
    Init["Initialize DecompInterface<br/>Build function list"]
    OuterLoop["For each UEFI function type<br/>in uefiFuncList"]
    InnerLoop["For each function<br/>in program"]
    Decompile["Decompile function<br/>Get HighFunction"]
    IterPcode["Iterate PcodeOpAST operations"]
    FilterCallInd{"PcodeOp is<br/>CALLIND?"}
    MatchType{"Type matches<br/>current UEFI func?"}
    AddToSet["Add to callInd HashSet"]
    RemoveFunc["Remove function from list<br/>if no CALLINDs remain"]
    ProcessSet["Process callInd HashSet"]
    Dispatch["Dispatch to handler<br/>based on type"]
    Complete["createMeta()<br/>saveMeta()"]
    
    Start --> Init
    Init --> OuterLoop
    OuterLoop --> InnerLoop
    InnerLoop --> Decompile
    Decompile --> IterPcode
    IterPcode --> FilterCallInd
    FilterCallInd -->|"Yes"| MatchType
    FilterCallInd -->|"No"| IterPcode
    MatchType -->|"Yes"| AddToSet
    MatchType -->|"No"| IterPcode
    AddToSet --> IterPcode
    IterPcode -->|"Done"| RemoveFunc
    RemoveFunc --> InnerLoop
    InnerLoop -->|"Done"| ProcessSet
    ProcessSet --> Dispatch
    Dispatch --> ProcessSet
    ProcessSet -->|"Done"| OuterLoop
    OuterLoop -->|"Done"| Complete
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:592-691]()

### Optimization Strategy

The function list (`funcWithCallInd`) is pruned during iteration: functions with zero `CALLIND` operations are removed from the list, reducing redundant decompilation in subsequent iterations. Functions containing at least one `CALLIND` have their `DecompileResults` cached in the `decompileFunction` HashMap.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:632-645]()

### Dispatch Logic

```mermaid
flowchart TB
    PcodeType["pCode.getInput(0)<br/>.getHigh()<br/>.getDataType()<br/>.getName()"]
    Switch{"Switch on type name"}
    
    Locate["EFI_LOCATE_PROTOCOL"]
    Install["EFI_INSTALL_PROTOCOL_INTERFACE"]
    Notify["EFI_SMM_REGISTER_PROTOCOL_NOTIFY"]
    
    LocateHandler["locateProtocol(pCode)"]
    InstallHandler["installProtocol(pCode)"]
    NotifyHandler["regProtocolNotify(pCode)"]
    
    PcodeType --> Switch
    Switch --> Locate
    Switch --> Install
    Switch --> Notify
    
    Locate --> LocateHandler
    Install --> InstallHandler
    Notify --> NotifyHandler
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:647-685]()

The dispatch logic examines the data type name of the function pointer operand and routes to the appropriate handler. Additional cases handle SMI-related registration functions, which are covered in [SMI Handler Detection](#3.2.3).

---

# Page: SMI Handler Detection

# SMI Handler Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)

</details>



## Purpose and Scope

This document describes how efiSeek identifies System Management Interrupt (SMI) handlers within UEFI firmware modules. SMI handlers are critical security-sensitive code paths that execute in System Management Mode (SMM), the most privileged CPU execution mode. efiSeek employs a dual-strategy approach combining memory pattern scanning and Pcode-based call analysis to detect three categories of SMI handlers: hardware SMI, software SMI, and child SMI handlers.

For information about how discovered protocols are analyzed, see [Protocol Analysis](#3.2.2). For details on the metadata storage format used to persist detection results, see [Metadata Storage System](#2.2).

## SMI Handler Categories

efiSeek categorizes SMI handlers into three distinct types based on their triggering mechanism and protocol interfaces:

| Handler Type | Description | Detection Mechanism | Storage Object |
|--------------|-------------|---------------------|----------------|
| **Hardware SMI** | Triggered by hardware events (GPIO, power button, periodic timers, USB, I/O trap, etc.) | GUID pattern matching + REGISTER2 function calls | `hwSmi` JSONObject |
| **Software SMI** | Triggered by software via `SW_DISPATCH2_PROTOCOL` | GUID pattern matching + `EFI_SMM_SW_REGISTER2` calls | `swSmi` JSONObject |
| **Child SMI** | Registered via parent SMI handler using `INTERRUPT_REGISTER` | `EFI_SMM_INTERRUPT_REGISTER` call analysis | `childSmi` JSONObject |

Sources: [src/main/java/efiSeek/EfiSeek.java:67-69]()

## Detection Strategy Overview

```mermaid
flowchart TB
    subgraph "Detection Phase 1: GUID Scanning"
        MemScan["Memory Scan<br/>findGuids()"]
        GuidDB["GUID Database<br/>guids-db.ini"]
        GuidMatch{"Known SMI<br/>Protocol GUID?"}
        
        MemScan --> GuidMatch
        GuidDB --> GuidMatch
        GuidMatch -->|Match| SetFlag["Set Handler Flag<br/>hwSmi.put()<br/>swSmi.put()"]
    end
    
    subgraph "Detection Phase 2: Registration Call Analysis"
        Decompile["Decompile Functions<br/>defineUefiFunctions()"]
        PcodeIter["Iterate Pcode Ops<br/>CALLIND matching"]
        MatchType{"Match Call Type"}
        
        Decompile --> PcodeIter
        PcodeIter --> MatchType
        
        MatchType -->|"REGISTER2 variants"| Reg2["Reg2()<br/>Extract handler address<br/>Define function signature"]
        MatchType -->|"EFI_SMM_INTERRUPT_REGISTER"| ChildReg["childIterReg()<br/>Extract handler + GUID"]
    end
    
    subgraph "Result Storage"
        Reg2 --> Store["Store to JSON<br/>hwSmi/swSmi/childSmi"]
        ChildReg --> Store
        SetFlag --> Store
        Store --> MetaBlock["metaBlock<br/>Persistent Storage"]
    end
    
    style MemScan fill:#f9f9f9
    style Decompile fill:#f9f9f9
    style Store fill:#fff9e6
```

**Diagram: Two-Phase SMI Handler Detection Pipeline**

The detection process operates in two complementary phases:

1. **Phase 1 (GUID Scanning)**: Scans the entire memory image for 16-byte GUID patterns matching known SMI protocol identifiers, setting presence flags for each detected handler type.

2. **Phase 2 (Registration Analysis)**: Decompiles functions to identify calls to SMI handler registration functions, extracting the actual handler entry point addresses and associating them with handler types.

This dual approach ensures comprehensive coverage: GUID scanning identifies which SMI protocols the module uses, while call analysis locates the specific handler functions registered at runtime.

Sources: [src/main/java/efiSeek/EfiSeek.java:134-214](), [src/main/java/efiSeek/EfiSeek.java:592-691]()

## GUID-Based Detection

### findGuids() Method

The `findGuids()` method implements the first detection phase by scanning memory for known GUID patterns:

```mermaid
graph TB
    Start["Start Address<br/>mem.getMinAddress()"]
    End["End Address<br/>mem.getMaxAddress()"]
    
    Start --> Loop["Iterate 4-byte aligned<br/>addresses"]
    Loop --> Read["Read 16 bytes<br/>Construct Guid object"]
    Read --> Check{"GUID in<br/>guids HashMap?"}
    
    Check -->|No| Loop
    Check -->|Yes| Switch{"Identify<br/>Protocol Type"}
    
    Switch -->|"EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID"| HW1["hwSmi.put('gpiHandler', true)"]
    Switch -->|"EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID"| HW2["hwSmi.put('ichnHandler', true)"]
    Switch -->|"EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID"| HW3["hwSmi.put('ioTrapHandler', true)"]
    Switch -->|"EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID"| HW4["hwSmi.put('periodicTimerHandler', true)"]
    Switch -->|"EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID"| HW5["hwSmi.put('pwrButtonHandler', true)"]
    Switch -->|"EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID"| HW6["hwSmi.put('sxHandler', true)"]
    Switch -->|"EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID"| HW7["hwSmi.put('usbHandler', true)"]
    Switch -->|"EFI_SMM_STANDBY_BUTTON_DISPATCH2_PROTOCOL_GUID"| HW8["hwSmi.put('standbyButtonHandler', true)"]
    Switch -->|"EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID"| SW["swSmi.put('swSmiHandler', true)"]
    Switch -->|"PCH_* variants"| HWPCH["hwSmi.put(pchHandler, true)"]
    
    HW1 --> Define["defineData()<br/>Create EFI_GUID structure"]
    HW2 --> Define
    HW3 --> Define
    HW4 --> Define
    HW5 --> Define
    HW6 --> Define
    HW7 --> Define
    HW8 --> Define
    SW --> Define
    HWPCH --> Define
    
    Define --> Loop
    Loop --> Complete["Scan Complete"]
```

**Diagram: GUID Scanning Algorithm Flow**

Sources: [src/main/java/efiSeek/EfiSeek.java:134-214]()

### Supported Hardware SMI Protocol GUIDs

The following table lists all hardware SMI protocols detected through GUID scanning:

| GUID Name | Handler Key | Purpose |
|-----------|-------------|---------|
| `EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID` | `gpiHandler` | General Purpose I/O interrupts |
| `EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID` | `ichnHandler` | ICH (I/O Controller Hub) events |
| `EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID` | `ioTrapHandler` | I/O port access trapping |
| `EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID` | `periodicTimerHandler` | Periodic timer events |
| `EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID` | `pwrButtonHandler` | Power button press events |
| `EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID` | `sxHandler` | ACPI S-state transitions |
| `EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID` | `usbHandler` | USB controller events |
| `EFI_SMM_STANDBY_BUTTON_DISPATCH2_PROTOCOL_GUID` | `standbyButtonHandler` | Standby button events |
| `PCH_TCO_SMI_DISPATCH_PROTOCOL_GUID` | `pchTcoHandler` | Platform Controller Hub TCO |
| `PCH_PCIE_SMI_DISPATCH_PROTOCOL_GUID` | `pchPcieHandler` | PCIe events |
| `PCH_ACPI_SMI_DISPATCH_PROTOCOL_GUID` | `pchAcpiHandler` | ACPI events |
| `PCH_GPIO_UNLOCK_SMI_DISPATCH_PROTOCOL_GUID` | `pchGpioUnlockHandler` | GPIO unlock events |
| `PCH_SMI_DISPATCH_PROTOCOL_GUID` | `pchHandler` | Generic PCH events |
| `PCH_ESPI_SMI_DISPATCH_PROTOCOL_GUID` | `pchEspiHandler` | eSPI interface events |
| `EFI_ACPI_EN_DISPATCH_PROTOCOL_GUID` | `acpiEnHandler` | ACPI enable dispatch |
| `EFI_ACPI_DIS_DISPATCH_PROTOCOL_GUID` | `acpiDisHandler` | ACPI disable dispatch |

Sources: [src/main/java/efiSeek/EfiSeek.java:152-199]()

### Software SMI GUID

Software SMI handlers are identified by the single GUID:

| GUID Name | Handler Key | Purpose |
|-----------|-------------|---------|
| `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` | `swSmiHandler` | Software-triggered SMI via SW SMI port |

Sources: [src/main/java/efiSeek/EfiSeek.java:200-202]()

## Registration Call Detection

### Reg2() - Hardware and Software SMI Registration

The `Reg2()` method analyzes `CALLIND` Pcode operations to identify SMI handler registration calls and extract handler function addresses:

```mermaid
flowchart TB
    Entry["Reg2(PcodeOpAST pCode)"]
    Entry --> GetType["Extract call type<br/>pCode.getInput(0).getHigh()<br/>.getDataType().getName()"]
    
    GetType --> Switch{"Match<br/>Function Type"}
    
    Switch -->|"EFI_SMM_POWER_BUTTON_REGISTER2"| SetPwr["funcName = 'pwrButtonHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_SX_REGISTER2"| SetSx["funcName = 'sxHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_SW_REGISTER2"| SetSw["funcName = 'swSmiHandler'<br/>root = swSmi"]
    Switch -->|"EFI_SMM_PERIODIC_TIMER_REGISTER2"| SetPT["funcName = 'periodicTimerHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_USB_REGISTER2"| SetUsb["funcName = 'usbHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_IO_TRAP_DISPATCH2_REGISTER"| SetIO["funcName = 'ioTrapHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_GPI_REGISTER2"| SetGpi["funcName = 'gpiHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_STANDBY_BUTTON_REGISTER2"| SetStby["funcName = 'standbyButtonHandler'<br/>root = hwSmi"]
    
    SetPwr --> Check["checkFuncParams()<br/>Validate signature"]
    SetSx --> Check
    SetSw --> Check
    SetPT --> Check
    SetUsb --> Check
    SetIO --> Check
    SetGpi --> Check
    SetStby --> Check
    
    Check --> Extract["varnodeConverter.newVarnode()<br/>Extract handler parameter<br/>pCode.getInput(2)"]
    
    Extract --> IsGlobal{"isGlobal()?"}
    IsGlobal -->|Yes| GetAddr["funcAddress = getGlobalAddress()"]
    IsGlobal -->|No| Skip["Skip: cannot resolve"]
    
    GetAddr --> IsRef{"isRef()?"}
    IsRef -->|Yes| Deref["funcAddress = readAddr(address)"]
    IsRef -->|No| Direct["Use address directly"]
    
    Deref --> CreateFunc["createFunctionFormDifinition()<br/>Apply EFI_SMM_HANDLER_ENTRY_POINT2<br/>signature"]
    Direct --> CreateFunc
    
    CreateFunc --> Store["Store to JSON<br/>root.put(pCodeOffset, {<br/>  'function offset': funcOffset,<br/>  'function name': funcName<br/>})"]
    
    Skip --> End["Return"]
    Store --> End
```

**Diagram: Reg2() Handler Registration Analysis**

The `Reg2()` method performs the following steps:

1. **Type Identification**: Examines the data type of the called function pointer to determine which SMI registration function is being invoked (lines 363-401)

2. **Parameter Validation**: Calls `checkFuncParams()` to ensure the call signature matches the expected function definition, attempting signature override recovery if mismatched (line 403)

3. **Handler Extraction**: Uses `VarnodeConverter` to extract the handler function address from the second parameter (line 409)

4. **Function Definition**: Creates a function at the extracted address with the `EFI_SMM_HANDLER_ENTRY_POINT2` signature (line 417)

5. **Metadata Storage**: Records the handler's offset, name, and location in the appropriate JSON object (`hwSmi` or `swSmi`) (lines 424-434)

Sources: [src/main/java/efiSeek/EfiSeek.java:353-435]()

### Registration Function Types

The `Reg2()` method handles the following registration function types:

| Function Type | Handler Category | Target Storage |
|---------------|------------------|----------------|
| `EFI_SMM_POWER_BUTTON_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_SX_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_SW_REGISTER2` | Software SMI | `swSmi` |
| `EFI_SMM_PERIODIC_TIMER_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_USB_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_IO_TRAP_DISPATCH2_REGISTER` | Hardware SMI | `hwSmi` |
| `EFI_SMM_GPI_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_STANDBY_BUTTON_REGISTER2` | Hardware SMI | `hwSmi` |

Sources: [src/main/java/efiSeek/EfiSeek.java:363-401]()

### childIterReg() - Child SMI Registration

Child SMI handlers are registered through a different mechanism using the `EFI_SMM_INTERRUPT_REGISTER` function:

```mermaid
flowchart TB
    Entry["childIterReg(PcodeOpAST pCode)"]
    Entry --> Validate["checkFuncParams()<br/>Validate EFI_SMM_INTERRUPT_REGISTER<br/>signature (3 parameters)"]
    
    Validate --> ExtractHandler["varnodeConverter.newVarnode()<br/>Extract handler from input(1)"]
    
    ExtractHandler --> IsGlobal{"isGlobal()?"}
    
    IsGlobal -->|Yes| GetAddr["funcAddress = getGlobalAddress()"]
    IsGlobal -->|No| NoAddr["funcAddress = null"]
    
    GetAddr --> CreateFunc["createFunctionFormDifinition()<br/>Apply EFI_SMM_HANDLER_ENTRY_POINT2<br/>funcName = 'ChildSmiHandler' + nameCount"]
    
    CreateFunc --> ExtractGuid["defineGuid(pCode.getInput(2))<br/>Extract and define GUID parameter"]
    NoAddr --> ExtractGuid
    
    ExtractGuid --> LookupName{"GUID in<br/>guids DB?"}
    
    LookupName -->|Yes| GetName["name = guidNameToProtocolName()<br/>strGuid = guid.toString()"]
    LookupName -->|No| UnknownName["name = ''<br/>strGuid = 'FFFFFFFF-...'"]
    
    GetName --> BuildJSON["Build JSONObject:<br/>{<br/>  'guid': strGuid,<br/>  'name': name,<br/>  'function offset': funcOffset,<br/>  'function name': funcName<br/>}"]
    UnknownName --> BuildJSON
    
    BuildJSON --> Store["childSmi.put(pCodeOffset, iter)"]
    Store --> End["Return"]
```

**Diagram: Child SMI Handler Detection Flow**

The `childIterReg()` method implements a three-step process:

1. **Handler Extraction**: Retrieves the handler function pointer from the first parameter of the `EFI_SMM_INTERRUPT_REGISTER` call (lines 444-457)

2. **GUID Analysis**: Extracts and analyzes the GUID parameter to identify which parent protocol this child handler is associated with (lines 458-467)

3. **Metadata Construction**: Creates a comprehensive JSON record including the handler address, name, associated GUID, and protocol name if known (lines 469-482)

Unlike hardware and software SMI handlers that are identified through specific protocol GUIDs, child SMI handlers can be associated with arbitrary parent protocols, making GUID extraction critical for understanding handler relationships.

Sources: [src/main/java/efiSeek/EfiSeek.java:437-483]()

## Integration with Analysis Pipeline

The SMI handler detection system is invoked as part of the main analysis pipeline:

```mermaid
sequenceDiagram
    participant Analyzer as EfiSeekAnalyzer
    participant EfiSeek as EfiSeek
    participant findGuids as findGuids()
    participant defineUefi as defineUefiFunctions()
    participant Reg2 as Reg2()
    participant ChildReg as childIterReg()
    participant Meta as createMeta()/saveMeta()
    
    Analyzer->>EfiSeek: Instantiate
    EfiSeek->>EfiSeek: parseGuidsBase()
    EfiSeek->>EfiSeek: getMeta()
    
    Analyzer->>findGuids: Execute GUID scanning
    findGuids->>findGuids: Scan memory for GUIDs
    findGuids->>findGuids: Set hwSmi/swSmi flags
    findGuids-->>EfiSeek: Detection flags set
    
    Analyzer->>defineUefi: Execute function analysis
    defineUefi->>defineUefi: Decompile functions
    defineUefi->>defineUefi: Find CALLIND operations
    
    defineUefi->>Reg2: Process REGISTER2 calls
    Reg2->>Reg2: Extract handler addresses
    Reg2->>Reg2: Define handler functions
    Reg2-->>defineUefi: Store to hwSmi/swSmi
    
    defineUefi->>ChildReg: Process INTERRUPT_REGISTER
    ChildReg->>ChildReg: Extract handler + GUID
    ChildReg->>ChildReg: Define handler functions
    ChildReg-->>defineUefi: Store to childSmi
    
    defineUefi->>Meta: createMeta()
    Meta->>Meta: Consolidate JSON objects
    Meta->>Meta: saveMeta()
    Meta-->>Analyzer: Analysis complete
```

**Diagram: SMI Detection Sequence in Analysis Pipeline**

The detection process follows this sequence:

1. **Initialization**: `EfiSeek` constructor loads the GUID database from `guids-db.ini` and attempts to restore previous metadata from `metaBlock` (lines 76-106)

2. **GUID Scanning**: `findGuids()` is called early in the analysis to identify SMI protocol GUIDs present in the binary (line 134)

3. **Function Analysis**: `defineUefiFunctions()` decompiles all functions and identifies CALLIND operations matching known UEFI function types (line 592)

4. **Handler Registration Detection**: When registration calls are found, either `Reg2()` or `childIterReg()` is invoked based on the function type (lines 660-680)

5. **Metadata Consolidation**: `createMeta()` combines all detection results into a hierarchical JSON structure (lines 693-703)

6. **Persistence**: `saveMeta()` serializes the results to the `metaBlock` memory block for later retrieval (lines 727-737)

Sources: [src/main/java/efiSeek/EfiSeek.java:76-106](), [src/main/java/efiSeek/EfiSeek.java:592-691](), [src/main/java/efiSeek/EfiSeek.java:693-737]()

## Metadata Storage Format

Detection results are stored in three separate JSONObject instances before consolidation:

### JSON Structure

```json
{
  "interrupts": {
    "hwSmi": {
      "<pcode_offset>": {
        "function offset": "<handler_offset>",
        "function name": "<handler_name>"
      }
    },
    "swSmi": {
      "<pcode_offset>": {
        "function offset": "<handler_offset>",
        "function name": "<handler_name>"
      }
    },
    "child": {
      "<pcode_offset>": {
        "guid": "<guid_string>",
        "name": "<protocol_name>",
        "function offset": "<handler_offset>",
        "function name": "<handler_name>"
      }
    }
  }
}
```

### Storage Objects

| Object Name | Type | Purpose | Populated By |
|-------------|------|---------|--------------|
| `hwSmi` | JSONObject | Hardware SMI handler entries | `findGuids()`, `Reg2()` |
| `swSmi` | JSONObject | Software SMI handler entries | `findGuids()`, `Reg2()` |
| `childSmi` | JSONObject | Child SMI handler entries | `childIterReg()` |
| `interrupts` | JSONObject | Container for all three types | `createMeta()` |

The `createMeta()` method consolidates these objects into the `interrupts` hierarchy, which is then added to the top-level `meta` object for serialization to `metaBlock`.

Sources: [src/main/java/efiSeek/EfiSeek.java:67-69](), [src/main/java/efiSeek/EfiSeek.java:693-703]()

## Handler Function Signature

All detected SMI handler functions are assigned the `EFI_SMM_HANDLER_ENTRY_POINT2` function signature:

```c
EFI_STATUS EFI_SMM_HANDLER_ENTRY_POINT2(
    IN EFI_HANDLE DispatchHandle,
    IN CONST VOID *Context OPTIONAL,
    IN OUT VOID *CommBuffer OPTIONAL,
    IN OUT UINTN *CommBufferSize OPTIONAL
);
```

This signature is retrieved from the Behemotx32/64.gdt type archive and applied to handler functions via `createFunctionFormDifinition()`:

- For hardware/software SMI: [src/main/java/efiSeek/EfiSeek.java:355-356]()
- For child SMI: [src/main/java/efiSeek/EfiSeek.java:446-447]()

Applying this signature enables the decompiler to properly interpret handler parameters and improve code readability during subsequent analysis.

Sources: [src/main/java/efiSeek/EfiSeek.java:355-356](), [src/main/java/efiSeek/EfiSeek.java:446-447](), [src/main/java/efiSeek/EfiSeek.java:417](), [src/main/java/efiSeek/EfiSeek.java:454]()

---

# Page: EfiUtils - Utility Layer

# EfiUtils - Utility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiUtils.java](src/main/java/efiSeek/EfiUtils.java)

</details>



## Purpose and Scope

`EfiUtils` is an abstract base class that provides a utility layer of Ghidra API abstractions for efiSeek. It extends Ghidra's `FlatProgramAPI` to offer enhanced operations for data definition, symbol management, PE format parsing, and function creation. These utilities simplify common reverse engineering tasks and ensure consistent handling of Ghidra program objects across the extension.

This class serves as the foundation for the core analysis engine. For the main analysis logic that uses these utilities, see [EfiSeek - Analysis Engine](#3.2). For how parameter tracking utilizes these methods, see [FuncParamForwarding](#4.1).

**Sources:** [src/main/java/efiSeek/EfiUtils.java:1-166]()

## Class Overview

`EfiUtils` is declared as an abstract class, indicating it is designed to be extended rather than instantiated directly. It inherits from Ghidra's `FlatProgramAPI`, gaining access to all base Ghidra operations while adding UEFI-specific conveniences.

```mermaid
graph TB
    GhidraAPI["ghidra.program.flatapi.FlatProgramAPI<br/>(Ghidra Base API)"]
    EfiUtils["efiSeek.EfiUtils<br/>(Abstract Utility Layer)"]
    EfiSeek["efiSeek.EfiSeek<br/>(Analysis Engine)"]
    FuncParamForwarding["efiSeek.FuncParamForwarding<br/>(Parameter Tracking)"]
    
    GhidraAPI -->|"extends"| EfiUtils
    EfiUtils -->|"extends"| EfiSeek
    EfiUtils -.->|"uses utilities"| FuncParamForwarding
    
    EfiUtils -->|"defineData()"| DataOps["Data Definition Operations"]
    EfiUtils -->|"defineVar()"| VarOps["Variable Management"]
    EfiUtils -->|"getLabel(), getEntryPoint()"| SymbolOps["Symbol & PE Operations"]
    EfiUtils -->|"readAddr()"| MemOps["Memory Access"]
    EfiUtils -->|"createFunctionFormDifinition()"| FuncOps["Function Creation"]
```

**Inheritance Structure:**
- **Parent:** `ghidra.program.flatapi.FlatProgramAPI` - Provides base Ghidra operations
- **Child:** `efiSeek.EfiSeek` - Main analysis engine (see [#3.2](#3.2))
- **Consumer:** `efiSeek.FuncParamForwarding` - Uses utilities for parameter tracking (see [#4.1](#4.1))

**Sources:** [src/main/java/efiSeek/EfiUtils.java:46]()

## Core Functionality Areas

### Data Definition and Cleanup

The `defineData()` method provides comprehensive data definition with automatic cleanup of conflicting program elements. This ensures that data structures can be reliably placed at any address, even if instructions or other data already exist there.

#### Method Signature

```java
public final void defineData(Address address, DataType dataType, String name, String comment) throws Exception
```

**Parameters:**
- `address` - Target address for data definition
- `dataType` - Ghidra DataType to create (e.g., structures, primitives)
- `name` - Optional label name for the data (null to skip)
- `comment` - Optional plate comment (null to skip)

#### Cleanup Process

```mermaid
flowchart TD
    Start["defineData() called"]
    IterBytes["Iterate over dataType.getLength() bytes"]
    CheckData{"Data exists<br/>at address+i?"}
    RemoveData["removeData()"]
    CheckInstr{"Instruction<br/>exists?"}
    RemoveInstr["removeInstruction()"]
    CheckSymbols["Check symbols at address"]
    RemoveNonUser["Remove non-USER_DEFINED symbols"]
    SetPrimary["Set primary flag based on<br/>USER_DEFINED presence"]
    CreateData["createData(address, dataType)"]
    CreateLabel["createLabel() if name != null"]
    SetComment["setPlateComment() if comment != null"]
    End["Data defined successfully"]
    
    Start --> IterBytes
    IterBytes --> CheckData
    CheckData -->|"Yes"| RemoveData
    CheckData -->|"No"| CheckInstr
    RemoveData --> CheckInstr
    CheckInstr -->|"Yes"| RemoveInstr
    CheckInstr -->|"No"| CheckSymbols
    RemoveInstr --> CheckSymbols
    CheckSymbols --> RemoveNonUser
    RemoveNonUser --> SetPrimary
    SetPrimary --> CreateData
    CreateData --> CreateLabel
    CreateLabel --> SetComment
    SetComment --> End
```

**Key Features:**
1. **Iterative Cleanup** - Processes each byte in the data type's length [src/main/java/efiSeek/EfiUtils.java:49-60]()
2. **Dual Removal** - Handles both existing data and disassembled instructions [src/main/java/efiSeek/EfiUtils.java:51-59]()
3. **Symbol Management** - Preserves user-defined symbols while removing analysis-generated ones [src/main/java/efiSeek/EfiUtils.java:64-72]()
4. **Primary Label Logic** - Sets primary flag to true only if no user-defined symbols exist [src/main/java/efiSeek/EfiUtils.java:62,70]()

**Sources:** [src/main/java/efiSeek/EfiUtils.java:48-83]()

### Variable Management

The `defineVar()` method provides safe variable renaming and retyping with protection for user-defined variables.

#### Method Signature

```java
public final void defineVar(Variable var, DataType dataType, String name) throws Exception
```

**Behavior:**
- **Conditional Update** - Only modifies variables that are not `USER_DEFINED` [src/main/java/efiSeek/EfiUtils.java:86]()
- **Atomic Operation** - Sets both name and data type together with `ANALYSIS` source [src/main/java/efiSeek/EfiUtils.java:87-88]()
- **User Respect** - Preserves manual user annotations to prevent overwriting deliberate choices

| Condition | Action |
|-----------|--------|
| `var.getSource() == USER_DEFINED` | No changes made |
| `var.getSource() != USER_DEFINED` | Set name and dataType with `SourceType.ANALYSIS` |

**Sources:** [src/main/java/efiSeek/EfiUtils.java:85-90]()

### Symbol and Label Operations

#### Label Retrieval

The `getLabel()` method retrieves the most recent label at an address by examining the label history.

```java
public final String getLabel(Address addr)
```

**Implementation Detail:**
```mermaid
flowchart LR
    GetSymTable["Get SymbolTable<br/>from current program"]
    GetHistory["getLabelHistory(addr)"]
    CheckLength{"historyLabel.length<br/>!= 0?"}
    ReturnLast["Return last element's<br/>getLabelString()"]
    ReturnNull["Return null"]
    
    GetSymTable --> GetHistory
    GetHistory --> CheckLength
    CheckLength -->|"Yes"| ReturnLast
    CheckLength -->|"No"| ReturnNull
```

**Why History?** - Ghidra maintains a history of label changes at each address. Retrieving the last entry ensures the most current label is returned [src/main/java/efiSeek/EfiUtils.java:94-96]().

**Sources:** [src/main/java/efiSeek/EfiUtils.java:92-99]()

### PE Format Utilities

#### Entry Point Extraction

The `getEntryPoint()` method parses the PE header to find the true entry point of the UEFI module, accounting for the image base relocation applied during analysis.

```mermaid
flowchart TD
    Start["getEntryPoint()"]
    AllocateBuffer["Allocate byte array<br/>for entire memory"]
    IterateBlocks["Iterate memory blocks"]
    ReadInit{"Block is<br/>initialized?"}
    ReadBytes["Read block bytes into buffer"]
    Skip["Skip block"]
    CreateReader["Create BinaryReader<br/>with ByteArrayProvider"]
    ReadDosHeader["Read DOS header<br/>e_lfanew at offset 0x3C"]
    ParseNT["Parse NTHeader<br/>at ntHeaderOffset"]
    GetRVA["Get AddressOfEntryPoint<br/>from OptionalHeader"]
    AddBase["Add to ImageBase"]
    Return["Return entry point Address"]
    
    Start --> AllocateBuffer
    AllocateBuffer --> IterateBlocks
    IterateBlocks --> ReadInit
    ReadInit -->|"Yes"| ReadBytes
    ReadInit -->|"No"| Skip
    ReadBytes --> CreateReader
    Skip --> CreateReader
    CreateReader --> ReadDosHeader
    ReadDosHeader --> ParseNT
    ParseNT --> GetRVA
    GetRVA --> AddBase
    AddBase --> Return
```

**Step-by-Step Process:**

1. **Memory Consolidation** - Reads all initialized memory blocks into a single byte array [src/main/java/efiSeek/EfiUtils.java:103-110]()
2. **DOS Header Parsing** - Reads the e_lfanew field at offset 0x3C to locate the NT header [src/main/java/efiSeek/EfiUtils.java:114]()
3. **NT Header Construction** - Creates an `NTHeader` object using Ghidra's PE parsing utilities [src/main/java/efiSeek/EfiUtils.java:115-116]()
4. **RVA Extraction** - Gets the relative virtual address (RVA) of the entry point [src/main/java/efiSeek/EfiUtils.java:118]()
5. **Base Adjustment** - Adds the image base to convert RVA to actual address [src/main/java/efiSeek/EfiUtils.java:119]()

**Why This Matters:** UEFI binaries are often loaded at non-standard base addresses (e.g., 0x80000000 in efiSeek). This method ensures the entry point calculation accounts for Ghidra's current image base, not the PE file's preferred base.

**Sources:** [src/main/java/efiSeek/EfiUtils.java:101-120]()

### Memory Access

#### Address Reading

The `readAddr()` method reads an 8-byte pointer from memory and constructs an Address object, handling endianness correctly.

```java
public final Address readAddr(Address addr) throws MemoryAccessException
```

**Byte Assembly Logic:**

| Byte Offset | Shift Amount | Mask | Purpose |
|-------------|--------------|------|---------|
| +0 | 0 | 0x00000000000000ff | Least significant byte |
| +1 | 8 | 0x000000000000ff00 | Byte 1 |
| +2 | 16 | 0x0000000000ff0000 | Byte 2 |
| +3 | 24 | 0x00000000ff000000 | Byte 3 |
| +4 | 32 | 0x000000ff00000000 | Byte 4 |
| +5 | 40 | 0x0000ff0000000000 | Byte 5 |
| +6 | 48 | 0x00ff000000000000 | Byte 6 |
| +7 | 56 | 0xff00000000000000 | Most significant byte |

**Implementation:** The method reads 8 consecutive bytes, shifts each to its position, applies a mask, and combines them with bitwise OR operations. The final mask `0xfffffffffffffffL` ensures proper 64-bit handling [src/main/java/efiSeek/EfiUtils.java:122-131]().

**Sources:** [src/main/java/efiSeek/EfiUtils.java:122-132]()

### Function Creation

The `createFunctionFormDifinition()` method creates or updates a function with a complete signature derived from a Ghidra `FunctionDefinition`.

#### Method Signature

```java
public final void createFunctionFormDifinition(Address funcAddr, FunctionDefinition defenition, String name)
    throws InvalidInputException, DuplicateNameException
```

**Parameters:**
- `funcAddr` - Address where the function should be created
- `defenition` - `FunctionDefinition` containing return type and parameters
- `name` - Function name (null to use definition's name)

#### Creation Process

```mermaid
flowchart TD
    Start["createFunctionFormDifinition()"]
    CreateList["Create ArrayList<br/>for ParameterImpl"]
    GetParamDefs["Get ParameterDefinition[]<br/>from definition.getArguments()"]
    IterParams["Iterate parameter definitions"]
    BuildParam["Build ParameterImpl from<br/>name and dataType"]
    AddParam["Add to parameters list"]
    CheckName{"name == null?"}
    UseDefName["name = definition.getName()"]
    GetFunc["getFunctionAt(funcAddr)"]
    FuncExists{"func == null?"}
    CreateNew["createFunction(funcAddr, name)"]
    CheckCreated{"func == null?"}
    LogError["Log error and return"]
    SetName["func.setName(name, ANALYSIS)"]
    BuildReturn["Create ReturnParameterImpl<br/>from definition.getReturnType()"]
    UpdateFunc["func.updateFunction()<br/>with return and parameters<br/>DYNAMIC_STORAGE_FORMAL_PARAMS"]
    End["Function created/updated"]
    
    Start --> CreateList
    CreateList --> GetParamDefs
    GetParamDefs --> IterParams
    IterParams --> BuildParam
    BuildParam --> AddParam
    AddParam --> CheckName
    CheckName -->|"Yes"| UseDefName
    CheckName -->|"No"| GetFunc
    UseDefName --> GetFunc
    GetFunc --> FuncExists
    FuncExists -->|"Yes"| CreateNew
    FuncExists -->|"No"| SetName
    CreateNew --> CheckCreated
    CheckCreated -->|"Yes"| LogError
    CheckCreated -->|"No"| BuildReturn
    SetName --> BuildReturn
    BuildReturn --> UpdateFunc
    UpdateFunc --> End
```

**Key Steps:**

1. **Parameter Conversion** - Transforms `ParameterDefinition[]` into `ArrayList<ParameterImpl>` [src/main/java/efiSeek/EfiUtils.java:137-143]()
2. **Name Resolution** - Uses provided name or falls back to definition's name [src/main/java/efiSeek/EfiUtils.java:145-147]()
3. **Function Creation/Retrieval** - Creates new function if none exists, otherwise retrieves existing [src/main/java/efiSeek/EfiUtils.java:149-159]()
4. **Error Handling** - Logs and returns early if function creation fails [src/main/java/efiSeek/EfiUtils.java:153-156]()
5. **Signature Update** - Applies return type and parameters with `DYNAMIC_STORAGE_FORMAL_PARAMS` [src/main/java/efiSeek/EfiUtils.java:161-164]()

**Dynamic Storage:** The `FunctionUpdateType.DYNAMIC_STORAGE_FORMAL_PARAMS` flag tells Ghidra to automatically determine parameter storage locations (registers, stack) based on the calling convention.

**Sources:** [src/main/java/efiSeek/EfiUtils.java:134-165]()

## Usage Patterns

### Method Summary Table

| Method | Return Type | Primary Use Case | Source Type |
|--------|-------------|------------------|-------------|
| `defineData()` | void | Define structures/data with automatic cleanup | `ANALYSIS` |
| `defineVar()` | void | Rename and retype variables safely | `ANALYSIS` |
| `getLabel()` | String | Retrieve current label at address | N/A |
| `getEntryPoint()` | Address | Find PE entry point accounting for image base | N/A |
| `readAddr()` | Address | Read 64-bit pointer from memory | N/A |
| `createFunctionFormDifinition()` | void | Create function with full signature | `ANALYSIS` |

### Common Usage Flow

```mermaid
sequenceDiagram
    participant EfiSeek as "EfiSeek<br/>(extends EfiUtils)"
    participant Utils as "EfiUtils Methods"
    participant Ghidra as "Ghidra API"
    
    Note over EfiSeek: Analysis begins
    
    EfiSeek->>Utils: getEntryPoint()
    Utils->>Ghidra: Read memory, parse PE
    Ghidra-->>Utils: Entry point Address
    Utils-->>EfiSeek: Entry Address
    
    Note over EfiSeek: Found GUID structure
    
    EfiSeek->>Utils: defineData(addr, guidType, "gGuid", comment)
    Utils->>Ghidra: Remove existing data/instructions
    Utils->>Ghidra: createData(), createLabel()
    Ghidra-->>Utils: Success
    Utils-->>EfiSeek: Data defined
    
    Note over EfiSeek: Located protocol call
    
    EfiSeek->>Utils: createFunctionFormDifinition(addr, protocolDef, name)
    Utils->>Ghidra: Create/update function
    Utils->>Ghidra: Apply signature
    Ghidra-->>Utils: Function updated
    Utils-->>EfiSeek: Function created
    
    Note over EfiSeek: Tracing parameters
    
    EfiSeek->>Utils: readAddr(tablePtr)
    Utils->>Ghidra: Read 8 bytes
    Ghidra-->>Utils: Pointer value
    Utils-->>EfiSeek: Address object
```

**Typical Sequence:**
1. `getEntryPoint()` - Called during initialization to find where analysis should begin
2. `defineData()` - Used extensively to mark GUIDs, protocol structures, and service tables
3. `createFunctionFormDifinition()` - Applied when protocol APIs are identified
4. `readAddr()` - Used for pointer following during table traversal
5. `defineVar()` - Called when renaming function parameters during forwarding

**Sources:** [src/main/java/efiSeek/EfiUtils.java:1-166]()

## Implementation Notes

### Design Principles

1. **Safe by Default** - All methods check for existing program elements before modification
2. **User Respect** - User-defined annotations are preserved; only `ANALYSIS`-sourced items are overwritten
3. **Comprehensive Cleanup** - Data definition removes both instructions and conflicting data
4. **Error Tolerance** - Methods log errors rather than throwing exceptions where possible

### Source Type Strategy

All modifications use `SourceType.ANALYSIS` to indicate these are automated findings that can be safely overwritten by subsequent analysis passes or user edits. This prevents "conflict lock" where analysis-generated annotations block future updates.

| Source Type | When Used | Overwritable? |
|-------------|-----------|---------------|
| `ANALYSIS` | All EfiUtils methods | Yes, by analysis or user |
| `USER_DEFINED` | Preserved by EfiUtils | No, protected |
| Default symbols | Removed during cleanup | N/A |

**Sources:** [src/main/java/efiSeek/EfiUtils.java:66-71,86-88,158,164]()

### Limitations

- **Abstract Class** - Cannot be instantiated directly; must be extended by a concrete subclass
- **Exception Handling** - Most methods throw generic `Exception`, requiring callers to handle broadly
- **Memory Assumption** - `readAddr()` assumes 64-bit little-endian addressing
- **PE Dependency** - `getEntryPoint()` requires valid PE format; no validation of NT header structure

**Sources:** [src/main/java/efiSeek/EfiUtils.java:46,48,85,101,122,134]()

---

# Page: Analysis Components

# Analysis Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/FuncParamForwarding.java](src/main/java/efiSeek/FuncParamForwarding.java)
- [src/main/java/efiSeek/Guid.java](src/main/java/efiSeek/Guid.java)
- [src/main/java/efiSeek/VarnodeConverter.java](src/main/java/efiSeek/VarnodeConverter.java)

</details>



This page documents the three specialized helper classes that perform low-level analysis tasks within efiSeek. These components are instantiated and used by the core `EfiSeek` class (see [EfiSeek - Analysis Engine](#3.2)) to perform parameter tracing, Pcode interpretation, and GUID manipulation.

The three analysis components are:
- **`FuncParamForwarding`** - Traces function parameters through call graphs to propagate type information
- **`VarnodeConverter`** - Converts Ghidra's Pcode Varnodes into structured variable representations
- **`Guid`** - Represents and manipulates 128-bit UEFI GUIDs

For information about how these components integrate into the overall analysis pipeline, see [Analysis Pipeline](#2.1). For details on the core analysis engine that uses these components, see [EfiSeek - Analysis Engine](#3.2).

## Component Architecture

The following diagram shows how these analysis components fit within the efiSeek class hierarchy and their dependencies:

```mermaid
graph TB
    subgraph "Ghidra Framework Classes"
        FlatAPI["FlatProgramAPI"]
        DecompInt["DecompInterface"]
        Program["Program"]
        Varnode["Varnode"]
    end
    
    subgraph "efiSeek Core"
        EfiSeek["EfiSeek"]
    end
    
    subgraph "Analysis Components"
        FuncParam["FuncParamForwarding"]
        VarnodeConv["VarnodeConverter"]
        GuidClass["Guid"]
    end
    
    EfiSeek -->|"creates and uses"| FuncParam
    EfiSeek -->|"creates and uses"| VarnodeConv
    EfiSeek -->|"identifies"| GuidClass
    
    FuncParam -->|"uses"| DecompInt
    FuncParam -->|"extends functionality of"| FlatAPI
    
    VarnodeConv -->|"uses"| FlatAPI
    VarnodeConv -->|"interprets"| Varnode
    
    FuncParam -->|"uses"| VarnodeConv
    
    Program -->|"passed to"| FuncParam
    Program -->|"passed to"| VarnodeConv
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:43-52](), [src/main/java/efiSeek/VarnodeConverter.java:31-43](), [src/main/java/efiSeek/Guid.java:19-33]()

## Component Responsibilities

The table below summarizes the primary responsibilities of each analysis component:

| Component | Primary Purpose | Key Methods | Used By |
|-----------|----------------|-------------|---------|
| `FuncParamForwarding` | Traces parameters through call graphs, propagates type information | `forward()`, `forwarding()`, `findGlobalEfiPointers()` | `EfiSeek.forwardSystemTable()` |
| `VarnodeConverter` | Converts Pcode Varnodes to variable representations | `newVarnode()`, `isGlobal()`, `isLocal()`, `isRef()` | `EfiSeek.defineUefiFunctions()`, `FuncParamForwarding` |
| `Guid` | Represents and manipulates 128-bit GUIDs | `toString()`, `toRaw()`, constructors | `EfiSeek.findGuids()` |

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:54-65](), [src/main/java/efiSeek/VarnodeConverter.java:45-54](), [src/main/java/efiSeek/Guid.java:65-101]()

## Analysis Component Data Flow

This diagram illustrates the data flow through the analysis components during UEFI firmware analysis:

```mermaid
flowchart TB
    subgraph "Input Data"
        RawBytes["Raw GUID Bytes<br/>(16 bytes)"]
        PcodeVarnode["Pcode Varnode<br/>(from decompilation)"]
        EntryFunc["Entry Point Function<br/>(with SystemTable param)"]
    end
    
    subgraph "Component Processing"
        GuidConst["Guid Constructor<br/>Guid(byte[])"]
        GuidParse["Parse and Store<br/>data1, data2, data3, data4"]
        
        VarnodeNew["VarnodeConverter.newVarnode()"]
        VarParse["parsingVarnode()"]
        VarClassify["Classify:<br/>TYPE_REGISTER<br/>TYPE_STACK<br/>TYPE_CONSTANT<br/>TYPE_RAM"]
        
        ForwardStart["FuncParamForwarding.forward()"]
        DecompFunc["Decompile Function"]
        TraceParam["Trace Parameter Usage"]
        RecursiveForward["Recursively Forward<br/>to Called Functions"]
    end
    
    subgraph "Output Results"
        GuidString["GUID String<br/>(formatted)"]
        VarResult["Variable Result:<br/>- finalVar<br/>- addr<br/>- offset[]<br/>- deref"]
        UpdatedFuncs["Updated Function<br/>Signatures with<br/>Propagated Types"]
        GlobalLabels["Global Variable Labels<br/>(gST_, gBS_, gRS_)"]
    end
    
    RawBytes --> GuidConst
    GuidConst --> GuidParse
    GuidParse --> GuidString
    
    PcodeVarnode --> VarnodeNew
    VarnodeNew --> VarParse
    VarParse --> VarClassify
    VarClassify --> VarResult
    
    EntryFunc --> ForwardStart
    ForwardStart --> DecompFunc
    DecompFunc --> TraceParam
    TraceParam --> RecursiveForward
    RecursiveForward --> UpdatedFuncs
    RecursiveForward --> GlobalLabels
```

**Sources:** [src/main/java/efiSeek/Guid.java:25-52](), [src/main/java/efiSeek/VarnodeConverter.java:45-98](), [src/main/java/efiSeek/FuncParamForwarding.java:54-262]()

## FuncParamForwarding Class

### Overview

The `FuncParamForwarding` class traces function parameters through the call graph, enabling type information and variable names to propagate from entry points to deeply nested function calls. This is critical for UEFI analysis because the `EFI_SYSTEM_TABLE` pointer passed to the driver entry point must be tracked as it flows through the codebase.

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:43-52]()

### Class Structure

```mermaid
classDiagram
    class FuncParamForwarding {
        -FlatProgramAPI flatProgramAPI
        -DecompInterface decomp
        -HashSet~String~ functions
        -int nameCount
        +FuncParamForwarding(Program prog)
        +forward(Function, int, String, DataType)
        +forward(Function, int)
        -forwarding(Function, int, String, DataType)
        -checkEqualsNames(String, Parameter[])
        -getFunction(Varnode)
        -findVarnode(Varnode[], Varnode)
        -findGlobalEfiPointers(Function)
    }
    
    class FlatProgramAPI {
        <<Ghidra>>
    }
    
    class DecompInterface {
        <<Ghidra>>
        +decompileFunction()
    }
    
    FuncParamForwarding --> FlatProgramAPI
    FuncParamForwarding --> DecompInterface
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:43-262]()

### Key Methods

#### forward() - Public Entry Points

The class provides two public `forward()` methods that initiate parameter tracing:

| Signature | Purpose | Line Reference |
|-----------|---------|----------------|
| `forward(Function startFunc, int paramNumber, String name, DataType type)` | Forward a parameter with explicit name and type | [54-58]() |
| `forward(Function startFunc, int paramNumber)` | Forward a parameter using existing information from the function | [60-65]() |

Both methods initialize the `DecompInterface`, call the private `forwarding()` method, and clean up resources.

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:54-65]()

#### forwarding() - Recursive Parameter Propagation

The core algorithm is implemented in the private `forwarding()` method [76-190]():

```mermaid
flowchart TB
    Start["forwarding(startFunc, paramNumber, name, type)"]
    Decompile["Decompile Function<br/>Get HighFunction"]
    GetParam["Get Parameter at<br/>paramNumber"]
    UpdateSig{{"name != null &&<br/>type != null?"}}
    UseExisting["Use existing<br/>param name/type"]
    UpdateFunc["Update Function<br/>Signature with<br/>new parameter"]
    
    IteratePcode["Iterate Pcode Operations"]
    FindUsage{{"Pcode uses<br/>parameter?"}}
    
    CheckOp{{"Operation Type"}}
    
    CallOp["CALL:<br/>Get called function"]
    FindParam["Find parameter<br/>position in call"]
    RecurseCall["Recursively call<br/>forwarding() on<br/>called function"]
    
    CastOp["CAST:<br/>Follow cast chain<br/>to CALL"]
    
    FindGlobal["findGlobalEfiPointers()<br/>Identify global vars<br/>with UEFI types"]
    
    End["Return"]
    
    Start --> Decompile
    Decompile --> GetParam
    GetParam --> UpdateSig
    UpdateSig -->|Yes| UpdateFunc
    UpdateSig -->|No| UseExisting
    UpdateFunc --> IteratePcode
    UseExisting --> IteratePcode
    
    IteratePcode --> FindUsage
    FindUsage -->|Yes| CheckOp
    FindUsage -->|No| IteratePcode
    
    CheckOp -->|CALL| CallOp
    CheckOp -->|CAST| CastOp
    
    CallOp --> FindParam
    FindParam --> RecurseCall
    RecurseCall --> IteratePcode
    
    CastOp --> RecurseCall
    
    IteratePcode --> FindGlobal
    FindGlobal --> End
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:76-190]()

#### findGlobalEfiPointers() - Global Variable Detection

After tracing parameters, the `findGlobalEfiPointers()` method [208-262]() identifies global variables that store UEFI runtime pointers:

**Detected UEFI Types:**
- `EFI_SYSTEM_TABLE *` → labeled as `gST_N`
- `EFI_BOOT_SERVICES *` → labeled as `gBS_N`
- `EFI_RUNTIME_SERVICES *` → labeled as `gRS_N`
- `EFI_HANDLE` → labeled as `gImageHandle_N`

Where `N` is an incrementing counter (`nameCount`).

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:208-262]()

### Algorithm Details

The parameter forwarding algorithm uses a recursive approach with cycle detection:

1. **Decompilation**: Each function is decompiled to obtain its `HighFunction` representation [77]()
2. **Parameter Extraction**: The target parameter is retrieved from the function prototype [88]()
3. **Signature Update**: If name and type are provided, the function signature is updated [99-114]()
4. **Pcode Iteration**: All Pcode operations are scanned for parameter usage [120-138]()
5. **Call Detection**: When a CALL or CAST operation uses the parameter, the algorithm recurses [146-186]()
6. **Cycle Prevention**: The `functions` HashSet prevents infinite recursion [47, 151-153]()
7. **Global Detection**: After tracing, global UEFI pointers are identified and labeled [189]()

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:76-262]()

## VarnodeConverter Class

### Overview

The `VarnodeConverter` class interprets Ghidra's Pcode Varnodes, which represent intermediate values during program execution. It converts these low-level representations into structured information about variables, memory addresses, and data flow.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:31-43]()

### Class Structure

```mermaid
classDiagram
    class VarnodeConverter {
        -Address addr
        -Variable finalVar
        -Long constVar
        -ArrayList~Long~ offset
        -Boolean deref
        -HashMap~Variable,Long~ mulOffset
        -FlatProgramAPI flatProgramAPI
        +VarnodeConverter(Program prog)
        +newVarnode(Varnode inVar)
        +isGlobal() boolean
        +isLocal() boolean
        +isRef() boolean
        +gettOffset() ArrayList~Long~
        +getVariable() Variable
        +getGlobalAddress() Address
        -parsingVarnode(Varnode inVar)
        -findVar(Varnode inVar) Variable
        -findStackVar(Varnode, int) Variable
        -checkUnique(PcodeOp) boolean
        -cast(PcodeOp)
        -load(PcodeOp)
        -ptrSub(PcodeOp)
        -intAdd(PcodeOp)
        -intMult(PcodeOp)
        -ptrAdd(PcodeOp)
    }
    
    class FlatProgramAPI {
        <<Ghidra>>
    }
    
    class Varnode {
        <<Ghidra>>
    }
    
    class PcodeOp {
        <<Ghidra>>
    }
    
    VarnodeConverter --> FlatProgramAPI
    VarnodeConverter --> Varnode : interprets
    VarnodeConverter --> PcodeOp : processes
```

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:31-290]()

### State Variables

The `VarnodeConverter` maintains several state variables that capture the result of Varnode analysis:

| Variable | Type | Purpose |
|----------|------|---------|
| `addr` | `Address` | Global memory address (if variable is in RAM) |
| `finalVar` | `Variable` | Local or register variable reference |
| `constVar` | `Long` | Constant value (if Varnode is constant) |
| `offset` | `ArrayList<Long>` | Accumulated offsets from base address |
| `deref` | `Boolean` | Whether variable is dereferenced (loaded from memory) |
| `mulOffset` | `HashMap<Variable,Long>` | Variables with multiplication offsets |

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:32-37]()

### Analysis Workflow

```mermaid
flowchart TB
    NewVarnode["newVarnode(Varnode)<br/>Reset state variables"]
    ParsingStart["parsingVarnode(Varnode)"]
    
    CheckSpace{{"Varnode Space Type"}}
    
    Register["TYPE_REGISTER:<br/>Find register variable"]
    Stack["TYPE_STACK:<br/>Find stack variable"]
    Constant["TYPE_CONSTANT:<br/>Store constant value"]
    RAM["TYPE_RAM:<br/>Store address"]
    
    GetPcodeDef["Get Varnode.getDef()<br/>(PcodeOp definition)"]
    
    CheckMnemonic{{"PcodeOp Mnemonic"}}
    
    HandleCast["cast():<br/>Follow through cast"]
    HandleLoad["load():<br/>Dereference memory"]
    HandlePtrSub["ptrSub():<br/>Pointer + offset"]
    HandleIntAdd["intAdd():<br/>Integer addition"]
    HandleIntMult["intMult():<br/>Integer multiplication"]
    HandlePtrAdd["ptrAdd():<br/>Pointer arithmetic"]
    
    Recurse["Recursively process<br/>input Varnodes"]
    
    Result["Result stored in:<br/>addr/finalVar/constVar<br/>+ offset/deref"]
    
    NewVarnode --> ParsingStart
    ParsingStart --> CheckSpace
    
    CheckSpace -->|Register| Register
    CheckSpace -->|Stack| Stack
    CheckSpace -->|Constant| Constant
    CheckSpace -->|RAM| RAM
    CheckSpace -->|Other| GetPcodeDef
    
    Register --> Result
    Stack --> Result
    Constant --> Result
    RAM --> Result
    
    GetPcodeDef --> CheckMnemonic
    
    CheckMnemonic -->|CAST| HandleCast
    CheckMnemonic -->|LOAD| HandleLoad
    CheckMnemonic -->|PTRSUB| HandlePtrSub
    CheckMnemonic -->|INT_ADD| HandleIntAdd
    CheckMnemonic -->|INT_MULT| HandleIntMult
    CheckMnemonic -->|PTRADD| HandlePtrAdd
    
    HandleCast --> Recurse
    HandleLoad --> Recurse
    HandlePtrSub --> Recurse
    HandleIntAdd --> Recurse
    HandleIntMult --> Recurse
    HandlePtrAdd --> Recurse
    
    Recurse --> Result
```

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:45-98]()

### Pcode Operation Handlers

The `VarnodeConverter` implements handlers for different Pcode operations:

#### Address Space Classification

The first step in parsing a Varnode is determining its address space [58-73]():

```mermaid
graph LR
    Varnode["Varnode"]
    
    Register["TYPE_REGISTER<br/>→ findVar()<br/>→ set finalVar"]
    Stack["TYPE_STACK<br/>→ findVar()<br/>→ set finalVar"]
    Constant["TYPE_CONSTANT<br/>→ set constVar"]
    RAM["TYPE_RAM<br/>→ set addr"]
    PcodeDef["Other<br/>→ getDef()<br/>→ process PcodeOp"]
    
    Varnode --> Register
    Varnode --> Stack
    Varnode --> Constant
    Varnode --> RAM
    Varnode --> PcodeDef
```

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:56-73]()

#### CAST Operation

Handles type casts by following through to the underlying Varnode [144-149]():

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:144-149]()

#### LOAD Operation

Handles memory dereferences, setting the `deref` flag [151-163]():
- If the loaded address is in RAM, stores the address and sets `deref = true`
- Otherwise, stores the variable being dereferenced

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:151-163]()

#### PTRSUB Operation

Handles pointer arithmetic with structure offsets [165-191]():
- Special case: Stack pointer (offset 0x20) indicates stack variable lookup
- Register variables: Store variable and offset
- Constant base: Compute absolute address
- RAM base: Store address and offset

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:165-191]()

#### INT_ADD Operation

Handles integer addition for address calculations [193-216]():
- Similar logic to PTRSUB
- Accumulates offsets in the `offset` list

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:193-216]()

#### INT_MULT Operation

Handles integer multiplication for array indexing [218-229]():
- Stores variable multiplication factors in `mulOffset` map

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:218-229]()

#### PTRADD Operation

Handles pointer arithmetic with array indexing [231-258]():
- Takes three inputs: base, index, element size
- Computes offset as `index * element_size`
- Classifies result based on base address space

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:231-258]()

### Query Methods

After processing a Varnode with `newVarnode()`, the following query methods determine the result type:

| Method | Returns | Condition |
|--------|---------|-----------|
| `isGlobal()` | `boolean` | True if `addr != null && finalVar == null` |
| `isLocal()` | `boolean` | True if `finalVar != null && addr == null` |
| `isRef()` | `boolean` | True if `deref == true` |
| `getGlobalAddress()` | `Address` | Returns `addr` (or null) |
| `getVariable()` | `Variable` | Returns `finalVar` (or null) |
| `gettOffset()` | `ArrayList<Long>` | Returns accumulated offsets |

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:260-290]()

## Guid Class

### Overview

The `Guid` class provides a Java representation of 128-bit UEFI GUIDs (Globally Unique Identifiers). It handles conversion between different GUID formats and ensures proper byte ordering for UEFI structures.

**Sources:** [src/main/java/efiSeek/Guid.java:19-102]()

### GUID Structure

UEFI GUIDs follow the RFC 4122 structure with specific byte ordering:

```mermaid
graph TB
    subgraph "GUID Memory Layout (16 bytes)"
        Data1["data1<br/>(4 bytes)<br/>Little-endian int"]
        Data2["data2<br/>(2 bytes)<br/>Little-endian short"]
        Data3["data3<br/>(2 bytes)<br/>Little-endian short"]
        Data4["data4<br/>(8 bytes)<br/>Big-endian byte array"]
    end
    
    subgraph "String Format"
        Format["XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX<br/>(36 characters with dashes)"]
    end
    
    Data1 --> Format
    Data2 --> Format
    Data3 --> Format
    Data4 --> Format
```

**Sources:** [src/main/java/efiSeek/Guid.java:20-23]()

### Class Structure

```mermaid
classDiagram
    class Guid {
        -int data1
        -short data2
        -short data3
        -byte[8] data4
        +Guid(byte[16] raw_guid)
        +Guid(String guid)
        -asBytes(String s) byte[]
        +toString() String
        +toRaw() byte[]
    }
```

**Sources:** [src/main/java/efiSeek/Guid.java:19-102]()

### Constructors

#### Binary Constructor

The `Guid(byte[] raw_guid)` constructor [25-33]() parses a 16-byte array with little-endian encoding:

**Byte Layout:**
- Bytes 0-3: `data1` (little-endian 32-bit integer)
- Bytes 4-5: `data2` (little-endian 16-bit short)
- Bytes 6-7: `data3` (little-endian 16-bit short)
- Bytes 8-15: `data4` (8-byte big-endian array)

**Example:**
```
Input bytes:  [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, ...]
data1:        0x04030201 (little-endian)
data2:        0x0605 (little-endian)
data3:        0x0807 (little-endian)
```

**Sources:** [src/main/java/efiSeek/Guid.java:25-33]()

#### String Constructor

The `Guid(String guid)` constructor [35-52]() parses a hyphenated GUID string:

**Process:**
1. Split string by hyphens into 5 parts
2. Convert each hex string part to bytes using `asBytes()`
3. Reassemble into 16-byte array
4. Parse with reversed byte order (string format uses big-endian)

**Example:**
```
Input:  "12345678-9ABC-DEF0-1234-567890ABCDEF"
Parts:  ["12345678", "9ABC", "DEF0", "1234", "567890ABCDEF"]
```

**Sources:** [src/main/java/efiSeek/Guid.java:35-52]()

### Conversion Methods

#### toString() - GUID to String

The `toString()` method [65-90]() converts the internal representation to a formatted string:

**Algorithm:**
1. Allocate ByteBuffers for each field and convert to big-endian bytes
2. Copy all bytes into a 16-byte array
3. Convert each byte to hex, inserting hyphens at positions 4, 6, 8, and 10
4. Handle zero-padding for bytes with leading zeros

**Output Format:** `XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX`

**Sources:** [src/main/java/efiSeek/Guid.java:65-90]()

#### toRaw() - GUID to Bytes

The `toRaw()` method [92-101]() converts to a 16-byte array suitable for memory writes:

**Algorithm:**
1. Reverse bytes of `data1` using `Integer.reverseBytes()`
2. Reverse bytes of `data2` using `Short.reverseBytes()`
3. Reverse bytes of `data3` using `Short.reverseBytes()`
4. Copy `data4` directly (already in correct order)

This produces little-endian output matching UEFI memory layout.

**Sources:** [src/main/java/efiSeek/Guid.java:92-101]()

### Usage Example

The `Guid` class is used by `EfiSeek` during GUID discovery:

```mermaid
sequenceDiagram
    participant EfiSeek
    participant Memory as "Firmware Memory"
    participant Guid
    participant Database as "GUID Database"
    
    EfiSeek->>Memory: Read 16 bytes at address
    Memory-->>EfiSeek: byte[16] rawGuid
    
    EfiSeek->>Guid: new Guid(rawGuid)
    Guid->>Guid: Parse data1, data2, data3, data4
    Guid-->>EfiSeek: Guid instance
    
    EfiSeek->>Guid: toString()
    Guid-->>EfiSeek: "XXXXXXXX-XXXX-XXXX-..."
    
    EfiSeek->>Database: Lookup GUID string
    Database-->>EfiSeek: Protocol name (or null)
```

**Sources:** [src/main/java/efiSeek/Guid.java:25-90]()

## Component Integration

### How EfiSeek Uses These Components

The following table summarizes how the `EfiSeek` class integrates these analysis components:

| EfiSeek Method | Component Used | Purpose |
|----------------|----------------|---------|
| `forwardSystemTable()` | `FuncParamForwarding` | Propagate SystemTable pointer from entry point through call graph |
| `defineUefiFunctions()` | `VarnodeConverter` | Interpret Pcode operations to identify UEFI API calls and extract parameters |
| `findGuids()` | `Guid` | Parse binary GUIDs from memory, convert to strings for database lookup |

**Sources:** Referenced in core analysis engine documentation (see [EfiSeek - Analysis Engine](#3.2))

### Dependency Relationships

```mermaid
graph TB
    subgraph "External to efiSeek"
        Ghidra["Ghidra APIs:<br/>FlatProgramAPI<br/>DecompInterface<br/>Varnode<br/>PcodeOp"]
    end
    
    subgraph "efiSeek Analysis Components"
        FP["FuncParamForwarding"]
        VC["VarnodeConverter"]
        G["Guid"]
    end
    
    subgraph "efiSeek Core"
        ES["EfiSeek"]
    end
    
    Ghidra -->|"provides APIs"| FP
    Ghidra -->|"provides APIs"| VC
    
    FP -->|"uses for Pcode analysis"| VC
    
    ES -->|"instantiates and uses"| FP
    ES -->|"instantiates and uses"| VC
    ES -->|"instantiates for GUID parsing"| G
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:45-46](), [src/main/java/efiSeek/VarnodeConverter.java:39](), [src/main/java/efiSeek/Guid.java:19-23]()

## Performance Considerations

### Recursive Call Limits

`FuncParamForwarding` implements cycle detection to prevent infinite recursion:
- The `functions` HashSet [47]() tracks visited function names
- Before recursing, the algorithm checks if the function name is already in the set [151-153]()
- This prevents cycles in the call graph from causing stack overflow

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:47, 151-153]()

### Decompilation Caching

Both `FuncParamForwarding` and `VarnodeConverter` rely on Ghidra's `DecompInterface`:
- Decompilation is expensive (120-second timeout specified at [77]())
- Results are cached by Ghidra's decompiler
- The `DecompInterface` is opened once and reused for all function decompilations [55, 62]()

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:46, 55, 62, 77]()

### State Management

`VarnodeConverter` resets all state variables on each `newVarnode()` call [45-52]():
- Prevents state pollution between analyses
- Ensures each Varnode is analyzed independently
- The instance can be reused for multiple Varnode conversions

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:45-52]()

---

# Page: FuncParamForwarding - Parameter Tracking

# FuncParamForwarding - Parameter Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/FuncParamForwarding.java](src/main/java/efiSeek/FuncParamForwarding.java)

</details>



## Purpose and Scope

This document describes the `FuncParamForwarding` class, which implements parameter tracking and propagation through UEFI firmware call graphs. The class traces how function parameters, particularly UEFI service table pointers (such as `EFI_SYSTEM_TABLE`), flow through chains of function calls, automatically naming and typing parameters in called functions based on their origin.

For information about the higher-level analysis engine that uses parameter tracking, see [EfiSeek - Analysis Engine](#3.2). For details on the Pcode analysis infrastructure used by this component, see [VarnodeConverter - Pcode Analysis](#4.2).

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:1-263]()

---

## Overview

The `FuncParamForwarding` class performs two primary analysis tasks:

1. **Parameter Propagation**: Recursively traces a specified parameter through the call graph, updating function signatures in called functions to reflect the parameter's name and type
2. **Global Pointer Identification**: Identifies and labels global memory locations that store UEFI service table pointers

This functionality is critical for understanding UEFI firmware structure because UEFI modules receive service table pointers as entry point parameters, then pass these pointers through multiple layers of function calls. Tracking these pointers enables efiSeek to identify where UEFI Boot Services and Runtime Services are accessed throughout the codebase.

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:43-52](), [src/main/java/efiSeek/FuncParamForwarding.java:54-65]()

---

## Core Components

### Class Structure

```mermaid
classDiagram
    class FuncParamForwarding {
        -FlatProgramAPI flatProgramAPI
        -DecompInterface decomp
        -HashSet~String~ functions
        -int nameCount
        +FuncParamForwarding(Program)
        +forward(Function, int, String, DataType)
        +forward(Function, int)
        -forwarding(Function, int, String, DataType)
        -checkEqualsNames(String, Parameter[])
        -getFunction(Varnode)
        -findVarnode(Varnode[], Varnode)
        -findGlobalEfiPointers(Function)
    }
    
    class DecompInterface {
        <<Ghidra>>
        +openProgram(Program)
        +decompileFunction(Function, int, TaskMonitor)
        +closeProgram()
    }
    
    class FlatProgramAPI {
        <<Ghidra>>
        +getCurrentProgram()
        +getFunctionAt(Address)
        +createData(Address, DataType)
        +createLabel(Address, String, boolean, SourceType)
    }
    
    class HighFunction {
        <<Ghidra Pcode>>
        +getFunctionPrototype()
        +getPcodeOps()
    }
    
    FuncParamForwarding --> FlatProgramAPI : uses
    FuncParamForwarding --> DecompInterface : uses
    DecompInterface --> HighFunction : produces
```

**Key Members:**

| Member | Type | Purpose |
|--------|------|---------|
| `flatProgramAPI` | `FlatProgramAPI` | Provides Ghidra API access for program manipulation |
| `decomp` | `DecompInterface` | Interface for function decompilation and Pcode generation |
| `functions` | `HashSet<String>` | Tracks visited functions to prevent infinite recursion |
| `nameCount` | `int` | Counter for generating unique parameter and label names |

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:43-52]()

---

## Parameter Forwarding Algorithm

### Algorithm Overview

The parameter forwarding algorithm recursively traces a specified parameter through function call chains. When a function passes a parameter to another function, `FuncParamForwarding` updates the called function's signature to reflect the parameter's semantic meaning.

```mermaid
flowchart TD
    Start["forward(startFunc, paramNumber, name, type)"]
    OpenDecomp["Open DecompInterface"]
    DecompFunc["Decompile startFunc"]
    CheckSuccess{"Decompilation<br/>succeeded?"}
    GetHighFunc["Get HighFunction"]
    CheckParamCount{"Has parameter<br/>at paramNumber?"}
    GetParam["Get HighSymbol for parameter"]
    
    UpdateSig["Update function signature<br/>with name and type"]
    GetVarnode["Get parameter's Varnode"]
    IteratePcode["Iterate through PcodeOps"]
    FindUsage{"Pcode uses<br/>parameter?"}
    
    CheckOp{"Pcode opcode?"}
    HandleCall["CALL: Find called function<br/>Recurse with parameter position"]
    HandleCast["CAST: Track through cast<br/>to subsequent CALL"]
    
    GlobalPointers["findGlobalEfiPointers()"]
    CloseDecomp["Close DecompInterface"]
    End["Return"]
    
    Start --> OpenDecomp
    OpenDecomp --> DecompFunc
    DecompFunc --> CheckSuccess
    CheckSuccess -->|No| End
    CheckSuccess -->|Yes| GetHighFunc
    GetHighFunc --> CheckParamCount
    CheckParamCount -->|No| End
    CheckParamCount -->|Yes| GetParam
    
    GetParam --> UpdateSig
    UpdateSig --> GetVarnode
    GetVarnode --> IteratePcode
    IteratePcode --> FindUsage
    FindUsage -->|No| GlobalPointers
    FindUsage -->|Yes| CheckOp
    
    CheckOp -->|"CALL"| HandleCall
    CheckOp -->|"CAST"| HandleCast
    CheckOp -->|Other| IteratePcode
    
    HandleCall --> IteratePcode
    HandleCast --> IteratePcode
    
    GlobalPointers --> CloseDecomp
    CloseDecomp --> End
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:54-65](), [src/main/java/efiSeek/FuncParamForwarding.java:76-190]()

### Detailed Algorithm Steps

#### Step 1: Decompilation and Parameter Extraction

The algorithm begins by decompiling the target function and extracting the parameter at the specified position:

```mermaid
sequenceDiagram
    participant Caller
    participant FPF as FuncParamForwarding
    participant DI as DecompInterface
    participant HF as HighFunction
    
    Caller->>FPF: forward(startFunc, paramNumber, name, type)
    FPF->>DI: decompileFunction(startFunc, 120, monitor)
    DI->>FPF: DecompileResults
    FPF->>FPF: Check decompileCompleted()
    FPF->>HF: getHighFunction()
    FPF->>HF: getFunctionPrototype()
    FPF->>HF: getParam(paramNumber)
    Note over FPF: Extract HighSymbol<br/>for target parameter
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:77-88]()

#### Step 2: Function Signature Update

If a name and type are provided, the function's signature is updated to reflect the semantic meaning of the parameter:

| Operation | Code Location | Description |
|-----------|---------------|-------------|
| Name collision check | [FuncParamForwarding.java:94-97]() | Appends counter if name already exists |
| Parameter list construction | [FuncParamForwarding.java:100-108]() | Rebuilds parameter list with updated parameter |
| Signature update | [FuncParamForwarding.java:113-114]() | Applies new signature using `updateFunction()` |

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:90-118]()

#### Step 3: Pcode Analysis and Call Tracing

The algorithm analyzes Pcode operations to find where the parameter is used:

```mermaid
flowchart LR
    GetVarnode["Get parameter Varnode<br/>from HighSymbol storage"]
    IteratePcode["Iterate PcodeOpAST"]
    CheckMnemonic{"Mnemonic?"}
    
    CallOp["CALL Operation"]
    FindCallFunc["getFunction(input[0])"]
    CheckVisited{"Already<br/>visited?"}
    FindParamPos["findVarnode(inputs, needVar)"]
    RecurseForward["Recursive forward()<br/>to called function"]
    
    CastOp["CAST Operation"]
    GetCastOutput["Get CAST output Varnode"]
    TrackDescendants["Track descendants<br/>to find CALL"]
    
    GetVarnode --> IteratePcode
    IteratePcode --> CheckMnemonic
    CheckMnemonic -->|"CALL"| CallOp
    CheckMnemonic -->|"CAST"| CastOp
    CheckMnemonic -->|Other| IteratePcode
    
    CallOp --> FindCallFunc
    FindCallFunc --> CheckVisited
    CheckVisited -->|No| FindParamPos
    CheckVisited -->|Yes| IteratePcode
    FindParamPos --> RecurseForward
    RecurseForward --> IteratePcode
    
    CastOp --> GetCastOutput
    GetCastOutput --> TrackDescendants
    TrackDescendants --> RecurseForward
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:119-190]()

### Recursion Prevention

The `functions` HashSet tracks visited function names to prevent infinite recursion in circular call graphs:

```mermaid
graph LR
    FuncA["Function A<br/>(SystemTable param)"]
    FuncB["Function B"]
    FuncC["Function C"]
    
    FuncA -->|"pass SystemTable"| FuncB
    FuncB -->|"pass SystemTable"| FuncC
    FuncC -.->|"circular reference"| FuncA
    
    Note["functions HashSet:<br/>tracks visited functions<br/>prevents re-entry"]
    
    style FuncA fill:#f9f9f9
    style FuncB fill:#f9f9f9
    style FuncC fill:#f9f9f9
    style Note fill:#ffffcc
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:47](), [src/main/java/efiSeek/FuncParamForwarding.java:151-153](), [src/main/java/efiSeek/FuncParamForwarding.java:173-175]()

---

## Global Pointer Identification

### Purpose

After parameter forwarding completes, `findGlobalEfiPointers()` identifies global memory locations where UEFI service table pointers are stored. This is common in UEFI firmware where modules cache service table pointers in global variables for later use.

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:189](), [src/main/java/efiSeek/FuncParamForwarding.java:208-262]()

### Identified Pointer Types

The following table shows the UEFI pointer types that are automatically identified and labeled:

| Data Type | Generated Label Pattern | Purpose |
|-----------|------------------------|---------|
| `EFI_SYSTEM_TABLE *` | `gST_<N>` | System table providing access to boot and runtime services |
| `EFI_BOOT_SERVICES *` | `gBS_<N>` | Boot services table for memory allocation, protocol access, etc. |
| `EFI_RUNTIME_SERVICES *` | `gRS_<N>` | Runtime services table for variable access, time functions, etc. |
| `EFI_HANDLE` | `gImageHandle_<N>` | Handle to the current UEFI driver or application image |

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:222-237]()

### Detection Algorithm

```mermaid
flowchart TD
    Start["findGlobalEfiPointers(func)"]
    Decompile["Decompile function"]
    IterateOps["Iterate through PcodeOpAST"]
    GetOutput["Get operation output Varnode"]
    CheckAddr{"Varnode is<br/>address?"}
    CheckType{"Data type?"}
    
    SystemTable["Type: EFI_SYSTEM_TABLE *<br/>Label: gST_N"]
    BootServices["Type: EFI_BOOT_SERVICES *<br/>Label: gBS_N"]
    RuntimeServices["Type: EFI_RUNTIME_SERVICES *<br/>Label: gRS_N"]
    ImageHandle["Type: EFI_HANDLE<br/>Label: gImageHandle_N"]
    
    RemoveExisting["Remove existing data/symbols<br/>at address"]
    CreateData["createData(addr, dataType)"]
    CreateLabel["createLabel(addr, name, true,<br/>SourceType.ANALYSIS)"]
    End["Return"]
    
    Start --> Decompile
    Decompile --> IterateOps
    IterateOps --> GetOutput
    GetOutput --> CheckAddr
    CheckAddr -->|No| IterateOps
    CheckAddr -->|Yes| CheckType
    
    CheckType -->|"EFI_SYSTEM_TABLE *"| SystemTable
    CheckType -->|"EFI_BOOT_SERVICES *"| BootServices
    CheckType -->|"EFI_RUNTIME_SERVICES *"| RuntimeServices
    CheckType -->|"EFI_HANDLE"| ImageHandle
    CheckType -->|Other| IterateOps
    
    SystemTable --> RemoveExisting
    BootServices --> RemoveExisting
    RuntimeServices --> RemoveExisting
    ImageHandle --> RemoveExisting
    
    RemoveExisting --> CreateData
    CreateData --> CreateLabel
    CreateLabel --> IterateOps
    IterateOps --> End
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:208-262]()

### Label Creation Process

The global pointer identification process follows these steps:

1. **Pcode iteration**: Examines all Pcode operations in the function [FuncParamForwarding.java:216-218]()
2. **Output analysis**: Checks each operation's output Varnode [FuncParamForwarding.java:219-220]()
3. **Type matching**: Compares the Varnode's data type against known UEFI types [FuncParamForwarding.java:222-237]()
4. **Cleanup**: Removes existing data and symbols at the address [FuncParamForwarding.java:239-250]()
5. **Data definition**: Creates properly-typed data at the address [FuncParamForwarding.java:252-253]()
6. **Label creation**: Applies a descriptive label with the appropriate naming convention [FuncParamForwarding.java:254]()

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:218-259]()

---

## Usage in efiSeek

### Integration with Analysis Pipeline

`FuncParamForwarding` is instantiated and used by the `EfiSeek` class during the system table forwarding phase:

```mermaid
sequenceDiagram
    participant ES as EfiSeek
    participant FPF as FuncParamForwarding
    participant EP as Entry Point Function
    participant Called as Called Functions
    
    ES->>FPF: new FuncParamForwarding(program)
    Note over ES: During forwardSystemTable()
    ES->>EP: Get entry point function
    ES->>FPF: forward(entryPoint, 1, "SystemTable", type)
    Note over FPF: Parameter 1 is SystemTable
    
    FPF->>EP: Decompile and analyze
    FPF->>EP: Update signature for param 1
    
    loop For each function call in entry point
        FPF->>Called: Identify parameter position
        FPF->>Called: Recursive forward() call
        FPF->>Called: Update signatures
    end
    
    FPF->>EP: findGlobalEfiPointers()
    FPF->>ES: Return (forwarding complete)
```

**Sources:** Referenced from context in Diagram 2

### Typical Call Pattern

The typical usage pattern in efiSeek's analysis pipeline:

| Step | Operation | Parameter | Effect |
|------|-----------|-----------|--------|
| 1 | Instantiate | `new FuncParamForwarding(program)` | Create forwarding instance |
| 2 | Forward SystemTable | `forward(entryPoint, 1, "SystemTable", ST_TYPE)` | Track SystemTable parameter from entry point |
| 3 | Automatic recursion | Internal | Propagates to all called functions |
| 4 | Global detection | Internal via `findGlobalEfiPointers()` | Labels global service table pointers |

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:54-65]()

---

## Implementation Details

### Varnode Tracking

The algorithm tracks parameters through Pcode operations using Varnodes:

```mermaid
graph TB
    ParamStorage["Parameter HighSymbol<br/>getStorage()"]
    FirstVarnode["First Varnode<br/>getFirstVarnode()"]
    
    FindUsage["Find Pcode operation<br/>using Varnode"]
    CheckCALL{"Is CALL<br/>operation?"}
    CheckCAST{"Is CAST<br/>operation?"}
    
    TraceCALL["Find Varnode position<br/>in call inputs"]
    UpdateVarnode["Update needVar reference"]
    GetDescendants["Get Varnode descendants<br/>getDescendants()"]
    
    RecursiveForward["Forward to called function<br/>with parameter position"]
    
    ParamStorage --> FirstVarnode
    FirstVarnode --> FindUsage
    FindUsage --> CheckCALL
    FindUsage --> CheckCAST
    
    CheckCALL -->|Yes| TraceCALL
    CheckCAST -->|Yes| UpdateVarnode
    
    TraceCALL --> RecursiveForward
    UpdateVarnode --> GetDescendants
    GetDescendants --> RecursiveForward
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:119-138](), [src/main/java/efiSeek/FuncParamForwarding.java:140-187]()

### Helper Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `checkEqualsNames()` | Checks if parameter name already exists in function signature | `Boolean` |
| `getFunction()` | Converts a Varnode representing a function address to a `Function` object | `Function` |
| `findVarnode()` | Finds the position of a specific Varnode in a Varnode array | `int` (index) |

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:67-74](), [src/main/java/efiSeek/FuncParamForwarding.java:192-197](), [src/main/java/efiSeek/FuncParamForwarding.java:199-206]()

### Error Handling

The class implements defensive error handling for common failure scenarios:

| Failure Scenario | Handling | Code Location |
|------------------|----------|---------------|
| Decompilation failure | Log error, return early | [FuncParamForwarding.java:78-81](), [FuncParamForwarding.java:210-213]() |
| Parameter count mismatch | Return early without error | [FuncParamForwarding.java:85-87]() |
| Data creation conflict | Log warning, continue | [FuncParamForwarding.java:255-258]() |
| Symbol removal exception | Log stack trace, continue | [FuncParamForwarding.java:242-245]() |

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:78-81](), [src/main/java/efiSeek/FuncParamForwarding.java:85-87](), [src/main/java/efiSeek/FuncParamForwarding.java:210-213](), [src/main/java/efiSeek/FuncParamForwarding.java:242-258]()

---

## Example Workflow

### Complete Parameter Tracking Example

Consider a UEFI driver with the following call structure:

```
DriverEntry(ImageHandle, SystemTable)
  └─> InitializeDriver(SystemTable)
      └─> RegisterProtocol(SystemTable)
          └─> SystemTable->BootServices->InstallProtocolInterface(...)
```

The parameter forwarding process:

```mermaid
sequenceDiagram
    participant A as Analyzer
    participant FPF as FuncParamForwarding
    participant DE as DriverEntry
    participant ID as InitializeDriver
    participant RP as RegisterProtocol
    
    A->>FPF: forward(DriverEntry, 1, "SystemTable", ...)
    
    FPF->>DE: Decompile
    FPF->>DE: Update parameter 1 name to "SystemTable"
    FPF->>DE: Analyze Pcode
    
    Note over FPF,DE: Find CALL to InitializeDriver<br/>passing parameter 1
    
    FPF->>ID: Recursive forward(InitializeDriver, 0, "SystemTable", ...)
    FPF->>ID: Decompile
    FPF->>ID: Update parameter 0 name to "SystemTable"
    FPF->>ID: Analyze Pcode
    
    Note over FPF,ID: Find CALL to RegisterProtocol<br/>passing parameter 0
    
    FPF->>RP: Recursive forward(RegisterProtocol, 0, "SystemTable", ...)
    FPF->>RP: Decompile
    FPF->>RP: Update parameter 0 name to "SystemTable"
    FPF->>RP: Analyze Pcode
    
    Note over RP: Uses SystemTable->BootServices<br/>No further function calls
    
    FPF->>RP: findGlobalEfiPointers()
    FPF->>ID: findGlobalEfiPointers()
    FPF->>DE: findGlobalEfiPointers()
    
    FPF->>A: Complete
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:76-190]()

### Result

After parameter forwarding completes:

- All three functions have parameter 0 or 1 (depending on position) named "SystemTable" with type `EFI_SYSTEM_TABLE *`
- Any global variables storing service table pointers are labeled with `gST_`, `gBS_`, or `gRS_` prefixes
- Subsequent analysis can easily identify UEFI API usage patterns by looking for functions with "SystemTable" parameters

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:99-114](), [src/main/java/efiSeek/FuncParamForwarding.java:222-254]()

---

# Page: VarnodeConverter - Pcode Analysis

# VarnodeConverter - Pcode Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/VarnodeConverter.java](src/main/java/efiSeek/VarnodeConverter.java)

</details>



## Purpose and Scope

The `VarnodeConverter` class provides a critical bridge between Ghidra's low-level Pcode intermediate representation and higher-level semantic analysis needed for UEFI firmware reverse engineering. It converts Ghidra `Varnode` objects (which represent values in Pcode operations) into structured representations that identify whether values are global addresses, local variables, or constants, and tracks accumulated offsets for structure field access.

This component is essential for parameter tracking and data flow analysis in UEFI modules. For parameter propagation through call graphs, see [FuncParamForwarding - Parameter Tracking](#4.1). For broader UEFI analysis context, see [EfiSeek - Analysis Engine](#3.2).

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:1-290]()

---

## Core Concepts

### Varnodes and Pcode Operations

Ghidra's decompiler translates machine code into Pcode, a platform-independent intermediate representation. A `Varnode` represents a storage location or value in this representation, which can be:
- A **register** (e.g., `RCX`, `EAX`)
- A **stack location** (local variables)
- A **memory address** (global data)
- A **constant value**
- A **unique temporary** value (intermediate computation result)

Each Varnode may be produced by a `PcodeOp` (operation like ADD, LOAD, CAST), forming a data flow graph. `VarnodeConverter` traverses this graph to resolve the final storage location and accumulated transformations.

### Why Conversion is Needed

UEFI analysis requires understanding:
- **Function parameters**: Is this the SystemTable pointer passed from the entry point?
- **Structure field access**: Is this accessing `SystemTable->BootServices->LocateProtocol`?
- **Global protocol interfaces**: Is this a pointer to a global protocol structure?

Ghidra's raw Varnodes don't directly provide this semantic information. `VarnodeConverter` resolves the data flow to produce actionable results like "this is a local variable `SystemTable` at offset +0x60".

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:31-43](), [src/main/java/efiSeek/VarnodeConverter.java:56-98]()

---

## Class Architecture

### State Variables

```mermaid
graph TB
    subgraph "VarnodeConverter State"
        addr["addr<br/>Address<br/>(Global memory address)"]
        finalVar["finalVar<br/>Variable<br/>(Function parameter/local)"]
        constVar["constVar<br/>Long<br/>(Constant value)"]
        offset["offset<br/>ArrayList&lt;Long&gt;<br/>(Accumulated offsets)"]
        deref["deref<br/>Boolean<br/>(Dereference occurred)"]
        mulOffset["mulOffset<br/>HashMap&lt;Variable,Long&gt;<br/>(Multiplication factors)"]
    end
    
    subgraph "Analysis Results"
        isGlobal{{"isGlobal()<br/>addr != null && finalVar == null"}}
        isLocal{{"isLocal()<br/>finalVar != null && addr == null"}}
        isRef{{"isRef()<br/>deref == true"}}
    end
    
    addr --> isGlobal
    finalVar --> isGlobal
    finalVar --> isLocal
    addr --> isLocal
    deref --> isRef
```

The class maintains mutually exclusive resolution states:
- If `addr` is set and `finalVar` is null: **global address**
- If `finalVar` is set and `addr` is null: **local variable**
- If `constVar` is set: **constant value**

The `offset` list accumulates structure field offsets as pointer arithmetic operations are processed. The `deref` flag indicates that a LOAD operation (memory dereference) occurred.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:32-37](), [src/main/java/efiSeek/VarnodeConverter.java:260-277]()

### Main Workflow

```mermaid
flowchart TD
    newVarnode["newVarnode(Varnode)<br/>Reset state"]
    parsingVarnode["parsingVarnode(Varnode)<br/>Recursive resolution"]
    checkSpace{"AddressSpace<br/>Type?"}
    checkPcode{"PcodeOp<br/>Mnemonic?"}
    
    newVarnode --> parsingVarnode
    parsingVarnode --> checkSpace
    
    checkSpace -->|"TYPE_REGISTER"| findVar["findVar()<br/>Set finalVar"]
    checkSpace -->|"TYPE_STACK"| findVar
    checkSpace -->|"TYPE_CONSTANT"| setConst["Set constVar"]
    checkSpace -->|"TYPE_RAM"| setAddr["Set addr"]
    checkSpace -->|"UNIQUE"| getPcodeDef["Get PcodeOp definition"]
    
    getPcodeDef --> checkPcode
    checkPcode -->|"CAST"| cast["cast()<br/>Pass through"]
    checkPcode -->|"LOAD"| load["load()<br/>Dereference"]
    checkPcode -->|"PTRSUB"| ptrsub["ptrSub()<br/>Structure offset"]
    checkPcode -->|"INT_ADD"| intadd["intAdd()<br/>Add offset"]
    checkPcode -->|"INT_MULT"| intmult["intMult()<br/>Multiply"]
    checkPcode -->|"PTRADD"| ptradd["ptrAdd()<br/>Array indexing"]
    
    cast --> recurse["Recurse on input"]
    load --> recurse
    ptrsub --> recurse
    intadd --> recurse
    intmult --> recurse
    ptradd --> recurse
    
    recurse --> parsingVarnode
```

The `newVarnode()` method is the public entry point that resets all state and initiates parsing. The recursive `parsingVarnode()` method performs the actual resolution by:
1. Checking if the Varnode is in a concrete address space (register, stack, RAM, constant)
2. If concrete, recording the result and returning
3. If unique (temporary), retrieving its defining PcodeOp and handling based on mnemonic

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:45-54](), [src/main/java/efiSeek/VarnodeConverter.java:56-98]()

---

## Varnode Type Resolution

### Address Space Classification

```mermaid
graph LR
    Varnode["Varnode.getSpace()"]
    TypeMask["& AddressSpace.ID_TYPE_MASK"]
    
    Varnode --> TypeMask
    
    TypeMask -->|"0x0"| TypeReg["TYPE_REGISTER<br/>CPU registers"]
    TypeMask -->|"0x1"| TypeRAM["TYPE_RAM<br/>Global memory"]
    TypeMask -->|"0x2"| TypeStack["TYPE_STACK<br/>Stack variables"]
    TypeMask -->|"0x3"| TypeConst["TYPE_CONSTANT<br/>Immediate values"]
    TypeMask -->|"0xF"| TypeUnique["UNIQUE<br/>Temporary/computed"]
```

The address space type determines how the Varnode is interpreted:

| Type | Handler | Result |
|------|---------|--------|
| `TYPE_REGISTER` | `findVar()` | Resolves to function parameter or register variable |
| `TYPE_STACK` | `findVar()` | Resolves to local stack variable |
| `TYPE_RAM` | Direct conversion | Sets `addr` to global memory address |
| `TYPE_CONSTANT` | Direct storage | Sets `constVar` to immediate value |
| Unique/Temporary | Recursive resolution | Processes defining PcodeOp |

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:58-73]()

### Variable Lookup

The `findVar()` method maps Varnodes to Ghidra `Variable` objects by comparing register offsets or stack offsets against the function's variable table:

```mermaid
flowchart TD
    findVar["findVar(Varnode)"]
    getFunc["Get HighFunction"]
    getAllVars["Get all variables"]
    checkReg{"Is register<br/>Varnode?"}
    checkStack{"Is stack<br/>Varnode?"}
    
    findVar --> getFunc
    getFunc --> getAllVars
    getAllVars --> checkReg
    
    checkReg -->|Yes| iterateRegs["Iterate register variables"]
    checkReg -->|No| checkStack
    
    iterateRegs --> compareRegOff{"Register offset<br/>matches?"}
    compareRegOff -->|Yes| returnVar["Return Variable"]
    compareRegOff -->|No| iterateRegs
    
    checkStack -->|Yes| iterateStack["Iterate stack variables"]
    checkStack -->|No| returnNull["Return null"]
    
    iterateStack --> compareStackOff{"Stack offset<br/>matches?"}
    compareStackOff -->|Yes| returnVar
    compareStackOff -->|No| iterateStack
```

Special handling exists for stack pointer references (register offset `0x20`), which triggers `findStackVar()` to locate the variable at the computed stack offset.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:100-130](), [src/main/java/efiSeek/VarnodeConverter.java:175-180]()

---

## Pcode Operation Handling

### Operation Classification

The class handles seven Pcode operation types that appear in pointer arithmetic and structure access patterns:

```mermaid
graph TD
    PcodeOp["PcodeOp Mnemonic"]
    
    PcodeOp --> CAST["CAST<br/>Type conversion<br/>Pass through to input"]
    PcodeOp --> LOAD["LOAD<br/>Memory dereference<br/>Set deref=true"]
    PcodeOp --> PTRSUB["PTRSUB<br/>Structure field access<br/>base + field_offset"]
    PcodeOp --> INT_ADD["INT_ADD<br/>Integer addition<br/>Accumulate offset"]
    PcodeOp --> INT_MULT["INT_MULT<br/>Integer multiplication<br/>Array stride calculation"]
    PcodeOp --> PTRADD["PTRADD<br/>Pointer array indexing<br/>base + (index * size)"]
```

Each operation has a corresponding handler method that extracts input Varnodes and either:
- Recursively processes unique temporaries via `checkUnique()`
- Accumulates offsets in the `offset` list
- Sets `deref` flag for memory loads
- Resolves to a final `Variable` or `Address`

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:76-97]()

### CAST Operation

```
CAST: output = (type) input
```

Type casting operations are transparent to semantic analysis. The handler passes through to the underlying input Varnode:

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:144-149]()

### LOAD Operation

```
LOAD: output = *input
```

Memory dereference operations set the `deref` flag and either:
- Resolve the input to a `Variable` (e.g., dereferencing a local pointer)
- Set `addr` to a RAM address (e.g., loading from a global pointer)

This is critical for identifying patterns like `SystemTable->BootServices` where the first dereference loads BootServices, and subsequent field accesses are offsets into that structure.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:151-163]()

### PTRSUB Operation

```
PTRSUB: output = input0 + input1
```

Structure field access via pointer subtraction (despite the name, this is actually addition in most cases). Handles three input patterns:

| Input0 Type | Input1 Type | Result |
|-------------|-------------|--------|
| Register | Constant | `finalVar = register variable`, accumulate offset |
| Constant | Constant | `addr = input0 + input1` |
| RAM address | Constant | `addr = input0`, accumulate offset |

Special case: If input0 is the stack pointer (offset `0x20`), uses `findStackVar()` to locate the variable at `input1` offset.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:165-191]()

### INT_ADD Operation

```
INT_ADD: output = input0 + input1
```

Integer addition for pointer arithmetic. Similar logic to PTRSUB, accumulating offsets for structure field access:

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:193-216]()

### INT_MULT Operation

```
INT_MULT: output = input0 * input1
```

Multiplication operations typically appear in array indexing calculations. If both inputs are constants, the result is added to `offset`. If one input is a variable, it's recorded in `mulOffset` for later analysis.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:218-229]()

### PTRADD Operation

```
PTRADD: output = input0 + (input1 * input2)
```

Specialized array indexing operation combining pointer arithmetic with multiplication. Resolves based on input0's address space type:

```mermaid
flowchart LR
    PTRADD["PTRADD<br/>input0, input1, input2"]
    
    PTRADD -->|"input0 = REGISTER"| setVar["finalVar = variable"]
    PTRADD -->|"input0 = STACK"| setVar
    PTRADD -->|"input0 = CONSTANT"| setConstAddr["addr = input0 + (input1 * input2)"]
    PTRADD -->|"input0 = RAM"| setRAMAddr["addr = input0<br/>offset.add(input1 * input2)"]
```

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:231-258]()

---

## Unique Varnode Handling

Unique Varnodes represent temporary intermediate values that don't directly correspond to storage locations. The `checkUnique()` method detects these and recursively processes them:

```mermaid
flowchart TD
    checkUnique["checkUnique(PcodeOp)"]
    getInputs["Get operation inputs"]
    iterate["Iterate through inputs"]
    checkType{"Input is<br/>unique?"}
    recurse["parsingVarnode(input)"]
    returnTrue["Return true<br/>(unique found)"]
    returnFalse["Return false<br/>(no uniques)"]
    
    checkUnique --> getInputs
    getInputs --> iterate
    iterate --> checkType
    checkType -->|Yes| recurse
    recurse --> returnTrue
    checkType -->|No| iterate
    iterate --> returnFalse
```

This recursive resolution continues until reaching a concrete Varnode (register, stack, RAM, or constant). For operations like PTRSUB where unique resolution occurs, offsets are still accumulated from the non-unique input.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:132-142]()

---

## Result Classification and Queries

After calling `newVarnode()` and processing completes, the caller uses query methods to determine the result type:

### Classification Methods

```mermaid
graph TB
    subgraph "Query Methods"
        isGlobal["isGlobal()<br/>Returns true if global address"]
        isLocal["isLocal()<br/>Returns true if local variable"]
        isRef["isRef()<br/>Returns true if dereference"]
    end
    
    subgraph "State Checks"
        globalCheck["addr != null &&<br/>finalVar == null"]
        localCheck["finalVar != null &&<br/>addr == null"]
        refCheck["deref == true"]
    end
    
    subgraph "Accessor Methods"
        getVar["getVariable()<br/>Returns finalVar"]
        getAddr["getGlobalAddress()<br/>Returns addr"]
        getOff["gettOffset()<br/>Returns offset list"]
    end
    
    isGlobal -.-> globalCheck
    isLocal -.-> localCheck
    isRef -.-> refCheck
```

| Method | Returns | Use Case |
|--------|---------|----------|
| `isGlobal()` | True if `addr` set, `finalVar` null | Identifying global protocol structures |
| `isLocal()` | True if `finalVar` set, `addr` null | Tracking function parameters (e.g., SystemTable) |
| `isRef()` | True if `deref` flag set | Detecting pointer dereferences |
| `getVariable()` | The resolved `Variable` object | Accessing variable metadata (name, type) |
| `getGlobalAddress()` | The resolved `Address` object | Accessing global memory location |
| `gettOffset()` | List of accumulated offsets | Calculating structure field offsets |

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:260-290]()

### Offset Accumulation

The `offset` ArrayList accumulates all constant offsets encountered during resolution. For example, analyzing:
```c
SystemTable->BootServices->LocateProtocol
```
Would accumulate:
1. Offset to BootServices field in SystemTable (e.g., `0x60`)
2. Offset to LocateProtocol field in BootServices (e.g., `0x140`)

The sum of these offsets enables precise field identification for structure definition.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:279-281]()

---

## Integration with Analysis Pipeline

### Usage in FuncParamForwarding

`FuncParamForwarding` uses `VarnodeConverter` to trace SystemTable parameters through call graphs:

```mermaid
sequenceDiagram
    participant FPF as FuncParamForwarding
    participant DC as DecompInterface
    participant VC as VarnodeConverter
    participant Ghidra as Ghidra API
    
    FPF->>DC: Decompile function
    DC-->>FPF: High-level Pcode
    
    FPF->>FPF: Iterate CALL operations
    FPF->>VC: newVarnode(parameter)
    VC->>VC: parsingVarnode()
    VC->>Ghidra: findVar() / toAddr()
    VC-->>FPF: Resolution complete
    
    FPF->>VC: isLocal() / isGlobal()
    VC-->>FPF: True/False
    
    alt Local Variable
        FPF->>VC: getVariable()
        VC-->>FPF: Variable object
        FPF->>FPF: Check if SystemTable
        FPF->>Ghidra: Propagate to called function
    end
    
    alt Global Address
        FPF->>VC: getGlobalAddress()
        VC-->>FPF: Address object
        FPF->>Ghidra: Define structure at address
    end
```

For each function call parameter, `VarnodeConverter` determines if it's a SystemTable pointer being forwarded or a global protocol structure reference.

**Sources:** Referenced in context; `FuncParamForwarding` implementation details in [FuncParamForwarding - Parameter Tracking](#4.1)

### Usage in EfiSeek

`EfiSeek` uses `VarnodeConverter` to analyze UEFI API calls like `LocateProtocol`:

```mermaid
flowchart TD
    EfiSeek["EfiSeek.defineUefiFunctions()"]
    Decompile["Decompile function"]
    IterateOps["Iterate Pcode operations"]
    FindCall["Find CALL to LocateProtocol"]
    GetParams["Get parameter Varnodes"]
    
    EfiSeek --> Decompile
    Decompile --> IterateOps
    IterateOps --> FindCall
    FindCall --> GetParams
    
    GetParams --> VC1["VarnodeConverter.newVarnode(param1)"]
    GetParams --> VC2["VarnodeConverter.newVarnode(param2)"]
    GetParams --> VC3["VarnodeConverter.newVarnode(param3)"]
    
    VC1 --> CheckGlobal1{"isGlobal()?"}
    CheckGlobal1 -->|Yes| GetAddr1["getGlobalAddress()"]
    GetAddr1 --> DefineGuid["Define GUID structure"]
    
    VC3 --> CheckGlobal3{"isGlobal()?"}
    CheckGlobal3 -->|Yes| GetAddr3["getGlobalAddress()"]
    GetAddr3 --> DefineProto["Define protocol interface structure"]
```

The analyzer identifies that parameter 1 is a GUID pointer and parameter 3 is the output protocol interface pointer, then uses their resolved addresses to define data structures in the program.

**Sources:** Referenced in context; `EfiSeek` implementation details in [EfiSeek - Analysis Engine](#3.2)

---

## Practical Examples

### Example 1: Register Parameter

**Input Pcode:**
```
(register, RCX, 8) PTRSUB (register, RCX, 8), 0x60
```

**Resolution:**
1. `parsingVarnode()` detects PTRSUB operation
2. `ptrSub()` identifies input0 as TYPE_REGISTER
3. `findVar()` locates the function parameter/variable for RCX
4. `offset` accumulates `0x60`
5. Result: `isLocal()` = true, `getVariable()` returns the RCX parameter, `gettOffset()` = [0x60]

**Interpretation:** Accessing field at offset 0x60 in a local variable (likely `SystemTable->BootServices`)

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:165-191]()

### Example 2: Global Protocol Structure

**Input Pcode:**
```
(unique, 0x1000, 8) LOAD (const, 0x80002000, 8)
```

**Resolution:**
1. `parsingVarnode()` detects LOAD operation
2. `load()` sees input is TYPE_RAM
3. Sets `deref` = true
4. Sets `addr` = 0x80002000
5. Result: `isGlobal()` = true, `isRef()` = true, `getGlobalAddress()` = 0x80002000

**Interpretation:** Dereferencing a global pointer at 0x80002000 (likely a protocol interface pointer)

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:151-163]()

### Example 3: Array Indexing

**Input Pcode:**
```
(unique, 0x2000, 8) PTRADD (ram, 0x80003000, 8), (register, RDI, 8), 0x10
```

**Resolution:**
1. `parsingVarnode()` detects PTRADD operation
2. `ptrAdd()` identifies input0 as TYPE_RAM
3. Sets `addr` = 0x80003000
4. `offset` accumulates `RDI * 0x10` (variable indexing)
5. Result: `isGlobal()` = true, `getGlobalAddress()` = 0x80003000

**Interpretation:** Accessing element `RDI` in an array of 0x10-byte structures at 0x80003000

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:231-258]()

---

## Error Handling

Unknown Pcode mnemonics generate error messages:

```java
default:
    Msg.error(this, "\nUnknow mnemonic: " + pCodeDef.toString() + "\n");
```

This alerts developers to unsupported operations that may require new handler methods. In practice, the implemented operations cover all common pointer arithmetic patterns in UEFI firmware.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:95-97]()

---

## Limitations

1. **Complex Control Flow**: The class assumes deterministic data flow. Conditional assignments or phi nodes in SSA form may not resolve correctly.

2. **Multiple Offset Paths**: The single `offset` list cannot represent branching offset paths (e.g., if-else accessing different structure fields).

3. **Aliasing**: No alias analysis; cannot determine if two different Varnodes refer to the same memory location.

4. **Variable Indexing**: The `mulOffset` HashMap records variable-based indexing but isn't fully integrated with the result classification system.

Despite these limitations, the class handles the vast majority of UEFI analysis patterns where parameters and global structures are accessed through deterministic pointer arithmetic.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:37](), [src/main/java/efiSeek/VarnodeConverter.java:218-229]()

---

# Page: Guid - GUID Representation

# Guid - GUID Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/Guid.java](src/main/java/efiSeek/Guid.java)

</details>



## Purpose and Scope

This document describes the `Guid` class, which provides representation and manipulation of 128-bit Globally Unique Identifiers (GUIDs) used throughout UEFI firmware. The class handles conversion between raw byte arrays, string representations, and an internal structured format, accounting for endianness differences in UEFI GUID encoding.

For information about how GUIDs are discovered in firmware images, see [GUID Discovery and Categorization](#3.2.1). For the database that maps GUIDs to protocol names, see [GUID Database](#6.2).

**Sources:** [src/main/java/efiSeek/Guid.java:1-102]()

---

## GUID Structure and Format

UEFI GUIDs follow the standard 128-bit UUID format defined in RFC 4122, represented as a string in the form:

```
XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX
```

Where each X is a hexadecimal digit. For example:
```
F099D67F-71AE-4C36-B2A3-DCEB0EB2B23E
```

The 128 bits are divided into five groups with specific sizes:

| Group | Bits | Bytes | Field Name |
|-------|------|-------|------------|
| 1     | 32   | 4     | `data1`    |
| 2     | 16   | 2     | `data2`    |
| 3     | 16   | 2     | `data3`    |
| 4     | 64   | 8     | `data4`    |

**Sources:** [src/main/java/efiSeek/Guid.java:19-23]()

---

## Internal Representation

### Data Model

```mermaid
classDiagram
    class Guid {
        -int data1
        -short data2
        -short data3
        -byte[] data4
        +Guid(byte[] raw_guid)
        +Guid(String guid)
        +toString() String
        +toRaw() byte[]
        -asBytes(String s) byte[]
    }
    
    note for Guid "128-bit GUID storage:<br/>data1: 32 bits<br/>data2: 16 bits<br/>data3: 16 bits<br/>data4: 64 bits (8 bytes)"
```

The `Guid` class stores GUID data in four private fields that mirror the UEFI GUID structure:

- **`data1`** (`int`): 32-bit first component
- **`data2`** (`short`): 16-bit second component  
- **`data3`** (`short`): 16-bit third component
- **`data4`** (`byte[8]`): 64-bit fourth component stored as 8 bytes

This structure matches the native UEFI `EFI_GUID` type definition used in firmware code.

**Sources:** [src/main/java/efiSeek/Guid.java:20-23]()

---

## Construction Methods

The `Guid` class provides two constructors for creating GUID instances from different input formats.

### Construction Flow

```mermaid
flowchart TB
    subgraph Input["Input Formats"]
        ByteArray["byte[] raw_guid<br/>(16 bytes)"]
        StringGuid["String guid<br/>(hyphenated format)"]
    end
    
    subgraph ByteConstructor["Guid(byte[] raw_guid)"]
        ExtractB1["Extract data1<br/>bytes[0-3]<br/>little-endian"]
        ExtractB2["Extract data2<br/>bytes[4-5]<br/>little-endian"]
        ExtractB3["Extract data3<br/>bytes[6-7]<br/>little-endian"]
        ExtractB4["Copy data4<br/>bytes[8-15]<br/>big-endian"]
    end
    
    subgraph StringConstructor["Guid(String guid)"]
        Split["Split by '-'<br/>into 5 parts"]
        HexConvert["asBytes()<br/>Convert hex to bytes"]
        Reassemble["Concatenate into<br/>16-byte array"]
        ExtractS1["Extract data1<br/>bytes[0-3]<br/>big-endian"]
        ExtractS2["Extract data2<br/>bytes[4-5]<br/>big-endian"]
        ExtractS3["Extract data3<br/>bytes[6-7]<br/>big-endian"]
        ExtractS4["Copy data4<br/>bytes[8-15]<br/>big-endian"]
    end
    
    ByteArray --> ExtractB1
    ExtractB1 --> ExtractB2
    ExtractB2 --> ExtractB3
    ExtractB3 --> ExtractB4
    
    StringGuid --> Split
    Split --> HexConvert
    HexConvert --> Reassemble
    Reassemble --> ExtractS1
    ExtractS1 --> ExtractS2
    ExtractS2 --> ExtractS3
    ExtractS3 --> ExtractS4
    
    ExtractB4 --> GuidInstance["Guid instance"]
    ExtractS4 --> GuidInstance
```

### Constructor: Guid(byte[] raw_guid)

Creates a `Guid` instance from a 16-byte array representing the raw GUID data as it appears in memory. This constructor assumes the first three fields (`data1`, `data2`, `data3`) are stored in little-endian byte order, while the final field (`data4`) remains in big-endian order.

**Byte Extraction Logic:**

| Field | Source Bytes | Byte Order | Implementation |
|-------|--------------|------------|----------------|
| `data1` | 0-3 | Little-endian | `raw_guid[0-3]` with bit shifting |
| `data2` | 4-5 | Little-endian | `raw_guid[4-5]` with bit shifting |
| `data3` | 6-7 | Little-endian | `raw_guid[6-7]` with bit shifting |
| `data4` | 8-15 | Big-endian | Direct copy of `raw_guid[8-15]` |

**Sources:** [src/main/java/efiSeek/Guid.java:25-33]()

### Constructor: Guid(String guid)

Creates a `Guid` instance from a string in standard GUID format (e.g., `"F099D67F-71AE-4C36-B2A3-DCEB0EB2B23E"`). The constructor:

1. Splits the string on hyphen delimiters using `split("[-]")`
2. Converts each hexadecimal segment to bytes via the private `asBytes()` helper
3. Concatenates segments into a 16-byte array
4. Extracts fields using **big-endian** byte order for all components

**Key Difference:** Unlike the byte array constructor, this constructor treats the first three fields in big-endian order during extraction, reflecting how GUID strings are conventionally written.

**Sources:** [src/main/java/efiSeek/Guid.java:35-52](), [src/main/java/efiSeek/Guid.java:54-63]()

---

## Conversion Methods

### Method: toString()

Converts the internal GUID representation to the standard hyphenated string format.

**Process:**
1. Allocates a 16-byte array
2. Converts each field to bytes using `ByteBuffer`:
   - `data1` (4 bytes) at positions 0-3
   - `data2` (2 bytes) at positions 4-5
   - `data3` (2 bytes) at positions 6-7
   - `data4` (8 bytes) at positions 8-15
3. Iterates through bytes, converting each to two hexadecimal characters
4. Inserts hyphens at positions 4, 6, 8, and 10

**Special Handling:** Lines 82-86 ensure proper zero-padding for byte values less than 0x10 or equal to 0x00.

**Sources:** [src/main/java/efiSeek/Guid.java:65-90]()

### Method: toRaw()

Converts the internal GUID representation back to a 16-byte array suitable for binary comparison or storage. This method produces the byte array in the format expected by the `Guid(byte[] raw_guid)` constructor.

**Critical Detail:** The method applies byte reversal to the first three fields:
- `Integer.reverseBytes(this.data1)` for field 1
- `Short.reverseBytes(this.data2)` for field 2  
- `Short.reverseBytes(this.data3)` for field 3
- `data4` is copied directly without reversal

This reversal compensates for the little-endian encoding used in the byte array constructor.

**Sources:** [src/main/java/efiSeek/Guid.java:92-101]()

---

## Endianness Handling

### Byte Order Differences

```mermaid
flowchart LR
    subgraph RawBytes["Raw Byte Array (Memory Layout)"]
        RB["Bytes 0-15<br/>Little-endian for data1/2/3<br/>Big-endian for data4"]
    end
    
    subgraph Internal["Internal Representation"]
        IR["data1: int<br/>data2: short<br/>data3: short<br/>data4: byte[8]"]
    end
    
    subgraph StringFormat["String Format"]
        SF["XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX<br/>Big-endian presentation"]
    end
    
    RB -->|"Guid(byte[])<br/>little-endian decode"| IR
    SF -->|"Guid(String)<br/>big-endian decode"| IR
    
    IR -->|"toString()<br/>big-endian encode"| SF
    IR -->|"toRaw()<br/>reverse bytes then write"| RB
```

The `Guid` class handles two different byte ordering conventions:

### Memory Representation (toRaw output)

When a GUID appears in UEFI firmware memory, the first three fields are stored in **little-endian** format:
- A GUID `12345678-9ABC-DEF0-1234-56789ABCDEF0` in memory appears as:
  - Bytes 0-3: `78 56 34 12` (reversed `data1`)
  - Bytes 4-5: `BC 9A` (reversed `data2`)
  - Bytes 6-7: `F0 DE` (reversed `data3`)
  - Bytes 8-15: `12 34 56 78 9A BC DE F0` (direct `data4`)

### String Representation (toString output)

The string format presents all fields in **big-endian** order, matching human-readable conventions.

### Conversion Symmetry

The constructors and conversion methods are designed to maintain symmetry:

```
Byte Array → Guid(byte[]) → Internal → toRaw() → Byte Array (identical)
String → Guid(String) → Internal → toString() → String (identical)
```

However, converting between formats requires awareness of the endianness transformations:
```
Byte Array → Guid(byte[]) → toString() → String (applies little-to-big endian conversion)
String → Guid(String) → toRaw() → Byte Array (applies big-to-little endian conversion)
```

**Sources:** [src/main/java/efiSeek/Guid.java:25-33](), [src/main/java/efiSeek/Guid.java:35-52](), [src/main/java/efiSeek/Guid.java:92-101]()

---

## Usage in efiSeek

### Integration with Analysis Components

```mermaid
flowchart TB
    subgraph "EfiSeek Analysis"
        MemoryScan["Memory Scanning<br/>findGuids()"]
        GuidDB["guids-db.ini<br/>String format"]
    end
    
    subgraph "Guid Class Operations"
        CreateFromBytes["new Guid(byte[])<br/>from memory"]
        CreateFromString["new Guid(String)<br/>from database"]
        CompareRaw["toRaw()<br/>for comparison"]
        DisplayString["toString()<br/>for output"]
    end
    
    subgraph "Results"
        Match["Protocol Identification"]
        Annotation["Ghidra Annotations"]
        Metadata["JSON Metadata"]
    end
    
    MemoryScan --> CreateFromBytes
    GuidDB --> CreateFromString
    
    CreateFromBytes --> CompareRaw
    CreateFromString --> CompareRaw
    
    CompareRaw --> Match
    CreateFromBytes --> DisplayString
    CreateFromString --> DisplayString
    
    DisplayString --> Annotation
    DisplayString --> Metadata
```

The `Guid` class serves as a critical bridge between different GUID representations in efiSeek:

### Memory Scanning

When `EfiSeek.findGuids()` scans firmware memory for GUID patterns, it creates `Guid` instances using the byte array constructor to represent discovered 16-byte sequences. These instances are then converted to strings for lookup in the GUID database.

### Database Lookup

The GUID database ([guids-db.ini](#6.2)) stores GUIDs in string format. The `Guid(String)` constructor parses these entries to create comparable representations.

### Comparison Operations

The `toRaw()` method enables binary comparison between discovered GUIDs and database entries by converting both to a canonical byte array format.

### Output Generation

The `toString()` method produces human-readable GUID strings for:
- Ghidra function and data annotations
- JSON metadata serialization in the metaBlock ([Metadata Storage System](#2.2))
- Log messages and diagnostic output

**Sources:** [src/main/java/efiSeek/Guid.java:1-102]()

---

## Implementation Notes

### Bit Masking

The constructors use extensive bit masking to ensure correct unsigned interpretation of bytes. For example, in the byte array constructor [src/main/java/efiSeek/Guid.java:26-27]():

```
this.data1 = 0xffffffff & (raw_guid[0] & 0xff | ((raw_guid[1] << 8) & 0xff00) | ...)
```

The `& 0xff` masks prevent sign extension when bytes are promoted to integers during bit operations.

### Zero Padding in toString()

The `toString()` method includes special logic [src/main/java/efiSeek/Guid.java:82-86]() to handle zero padding:
- If the high nibble is zero: prepend "0"
- If the entire byte is zero: prepend "00"

This ensures consistent output formatting (e.g., `0A` instead of `A`, `00` instead of empty).

### ByteBuffer Usage

Both `toString()` and `toRaw()` use `ByteBuffer` for integer-to-byte conversions, leveraging Java's built-in endianness handling rather than manual bit shifting.

**Sources:** [src/main/java/efiSeek/Guid.java:25-33](), [src/main/java/efiSeek/Guid.java:65-90](), [src/main/java/efiSeek/Guid.java:92-101]()

---

# Page: Automation and Scripts

# Automation and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidra_scripts/TransferEfiFilesToProject.java](ghidra_scripts/TransferEfiFilesToProject.java)

</details>



## Purpose and Scope

This page documents efiSeek's headless analysis capabilities and batch processing automation features. These features enable large-scale firmware analysis workflows by allowing scripts to read persisted metadata and organize modules without requiring full re-analysis. The primary automation mechanism is the `TransferEfiFilesToProject` headless script, which categorizes SMM modules based on SMI handler types identified during interactive analysis.

For details on the metadata storage system that enables automation, see [Metadata Storage System](#2.2). For implementation specifics of the SMI module sorter script, see [TransferEfiFilesToProject - SMI Module Sorter](#5.1).

**Sources:** [README.md:35-44]()

## Headless Mode Overview

efiSeek supports Ghidra's headless mode, allowing analysis and post-processing operations to execute in batch environments without the graphical interface. The headless infrastructure enables two primary use cases:

1. **Batch Analysis**: Running the `EfiSeekAnalyzer` on multiple firmware modules automatically
2. **Post-Processing**: Executing scripts that read stored metadata to organize or export results

The headless mode leverages Ghidra's `HeadlessScript` base class, which provides programmatic access to projects, programs, and memory structures. Scripts execute within the Ghidra analysis environment, inheriting full API access to program databases.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:5-15](), [README.md:35-44]()

## Metadata-Driven Workflow

The automation architecture separates expensive analysis operations from lightweight organizational tasks through a metadata persistence layer. This design enables efficient batch processing of large firmware collections.

### Workflow Stages

```mermaid
flowchart TB
    subgraph Interactive["Interactive Analysis Session"]
        LoadFirmware["Load UEFI PE Binary"]
        RunAnalyzer["Execute EfiSeekAnalyzer"]
        CreateMeta["Generate JSON Metadata"]
        StoreMeta["Persist to metaBlock"]
    end
    
    subgraph Persistence["Ghidra Project Database"]
        ProjectDB[("Ghidra Project<br/>(.gpr)")]
        MetaBlock["metaBlock<br/>Memory Overlay"]
    end
    
    subgraph Headless["Headless Script Execution"]
        LaunchScript["Launch TransferEfiFilesToProject"]
        ReadMeta["Read metaBlock"]
        ParseJSON["Parse JSON Object"]
        ExtractSMI["Extract SMI Categories"]
        DecideFolder["Determine Target Directory"]
        SetImportDir["Configure Import Path"]
    end
    
    subgraph Organization["File System Organization"]
        HwSmiDir["HwSmi/"]
        SwSmiDir["SwSmi/"]
        ChildInterDir["ChildInter/"]
        UnknownDir["UnknownInterrupts/"]
    end
    
    LoadFirmware --> RunAnalyzer
    RunAnalyzer --> CreateMeta
    CreateMeta --> StoreMeta
    StoreMeta --> MetaBlock
    MetaBlock --> ProjectDB
    
    ProjectDB --> LaunchScript
    LaunchScript --> ReadMeta
    ReadMeta --> ParseJSON
    ParseJSON --> ExtractSMI
    ExtractSMI --> DecideFolder
    DecideFolder --> SetImportDir
    
    SetImportDir --> HwSmiDir
    SetImportDir --> SwSmiDir
    SetImportDir --> ChildInterDir
    SetImportDir --> UnknownDir
    
    style MetaBlock fill:#f9f9f9
    style DecideFolder fill:#f0f0f0
```

**Metadata-Driven Workflow Diagram**: Shows how interactive analysis persists results that headless scripts consume without re-executing expensive decompilation and Pcode analysis.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:15-65](), [README.md:35-44]()

### Metadata Structure for Automation

Scripts access analysis results through the JSON structure stored in `metaBlock`. The automation-relevant portions include:

| JSON Path | Content | Automation Use |
|-----------|---------|----------------|
| `interrupts.hwSmi` | Hardware SMI handlers (GPI, ICHN, IO_TRAP, etc.) | Identifies modules for `HwSmi/` directory |
| `interrupts.swSmi` | Software SMI handlers (SW_DISPATCH2) | Identifies modules for `SwSmi/` directory |
| `interrupts.child` | Child SMI handlers (INTERRUPT_REGISTER) | Identifies modules for `ChildInter/` directory |
| `locate protocol` | Located protocols via LOCATE_PROTOCOL | Available for custom filtering logic |
| `install protocol` | Installed protocols via INSTALL_PROTOCOL_INTERFACE | Available for custom filtering logic |

The metadata JSON provides sufficient semantic information for categorization without requiring script authors to implement UEFI-specific analysis logic.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:34-58]()

## HeadlessScript Integration

### Class Hierarchy

```mermaid
classDiagram
    class HeadlessScript {
        <<Ghidra Framework>>
        +run() void
        +isRunningHeadless() boolean
        +getScriptArgs() String[]
        +setHeadlessImportDirectory(String)
        +getMemoryBlock(String) MemoryBlock
        +print(String)
    }
    
    class TransferEfiFilesToProject {
        -String folderName
        +run() void
        -extractMetadata() JSONObject
        -categorizeModule(JSONObject) String
        -configureImportPath(String)
    }
    
    HeadlessScript <|-- TransferEfiFilesToProject : extends
    
    note for HeadlessScript "Ghidra base class providing<br/>project and program access<br/>in headless execution mode"
    
    note for TransferEfiFilesToProject "Reads metaBlock metadata<br/>and sets import directory<br/>based on SMI type"
```

**HeadlessScript Class Hierarchy**: The `TransferEfiFilesToProject` script extends Ghidra's `HeadlessScript` to access program memory and control import behavior.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:5-12]()

### Script Execution Context

The `HeadlessScript` base class provides the execution context for automated operations:

- **Program Access**: Scripts execute with an active program context, providing access to all memory blocks including the custom `metaBlock`
- **Project Scope**: Scripts can query and modify project-level settings such as import directories
- **Argument Passing**: Command-line arguments are available via `getScriptArgs()` for parameterized execution
- **Execution Guards**: The `isRunningHeadless()` method allows scripts to implement different logic for GUI vs. headless modes

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:15-23]()

## Metadata Extraction Process

### Memory Block Access Pattern

```mermaid
sequenceDiagram
    participant Script as TransferEfiFilesToProject
    participant Memory as MemoryBlock API
    participant Parser as JSONObject
    participant Config as Import Configuration
    
    Script->>Script: isRunningHeadless()
    activate Script
    
    Script->>Memory: getMemoryBlock("metaBlock")
    Memory-->>Script: MemoryBlock reference
    
    Script->>Memory: getSize()
    Memory-->>Script: block size
    
    Script->>Memory: getBytes(start, raw[])
    Memory-->>Script: raw byte array
    
    Script->>Script: new String(raw)
    Script->>Parser: new JSONObject(metaStr)
    Parser-->>Script: parsed JSON
    
    Script->>Parser: getJSONObject("interrupts")
    Parser-->>Script: interrupts object
    
    Script->>Parser: getJSONObject("hwSmi")
    Script->>Parser: getJSONObject("swSmi")
    Script->>Parser: getJSONObject("child")
    Parser-->>Script: category objects
    
    Script->>Script: categorization logic
    Script->>Config: setHeadlessImportDirectory(path)
    
    deactivate Script
```

**Metadata Extraction Sequence**: Step-by-step process of reading and parsing the `metaBlock` to extract SMI categorization data.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:22-38]()

### Implementation Details

The metadata extraction follows this pattern:

1. **Validation**: Check headless execution mode via `isRunningHeadless()` [ghidra_scripts/TransferEfiFilesToProject.java:21]()
2. **Block Retrieval**: Obtain `metaBlock` reference using `getMemoryBlock("metaBlock")` [ghidra_scripts/TransferEfiFilesToProject.java:22]()
3. **Size Query**: Allocate buffer based on `metaBlock.getSize()` [ghidra_scripts/TransferEfiFilesToProject.java:24]()
4. **Memory Read**: Extract raw bytes via `getBytes(start, buffer)` [ghidra_scripts/TransferEfiFilesToProject.java:26]()
5. **Deserialization**: Convert bytes to string and parse as JSON [ghidra_scripts/TransferEfiFilesToProject.java:32-33]()
6. **Navigation**: Traverse JSON structure to interrupts categorization [ghidra_scripts/TransferEfiFilesToProject.java:34-37]()

Error handling for `MemoryAccessException` ensures graceful failure if the metadata block is corrupted or missing.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:22-38]()

## SMI Categorization Logic

### Decision Tree

```mermaid
flowchart TD
    Start["Parse Interrupts Object"]
    CheckHw{"hwSmi<br/>!isEmpty()?"}
    CheckChild{"childSmi<br/>!isEmpty()?"}
    CheckSw{"swSmi<br/>!isEmpty()?"}
    
    SetHw["folderName = 'HwSmi'"]
    SetChild["folderName = 'ChildInter'"]
    SetSw["folderName = 'SwSmi'"]
    SetNull["folderName = null"]
    
    ConfigDir["setHeadlessImportDirectory<br/>(args[0] + '/' + folderName)"]
    SkipConfig["Skip directory configuration"]
    
    Start --> CheckHw
    CheckHw -->|Yes| SetHw
    CheckHw -->|No| CheckChild
    
    SetHw --> CheckChild
    CheckChild -->|Yes| SetChild
    CheckChild -->|No| CheckSw
    
    SetChild --> CheckSw
    CheckSw -->|Yes| SetSw
    CheckSw -->|No| SetNull
    
    SetHw --> ConfigDir
    SetChild --> ConfigDir
    SetSw --> ConfigDir
    SetNull --> SkipConfig
```

**SMI Categorization Decision Tree**: Priority-based logic for determining target directory. Hardware SMI has highest priority, followed by child, then software.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:40-63]()

### Priority Order

The categorization implements an overwriting priority system:

| Priority | SMI Type | Directory | JSON Path | Override Behavior |
|----------|----------|-----------|-----------|-------------------|
| 3 (Lowest) | Software | `SwSmi/` | `interrupts.swSmi` | Set if no higher priority |
| 2 (Medium) | Child | `ChildInter/` | `interrupts.child` | Overwrites software |
| 1 (Highest) | Hardware | `HwSmi/` | `interrupts.hwSmi` | Overwrites all others |
| 0 (Default) | Unknown | `null` (no import) | None present | No directory set |

This priority scheme ensures modules with multiple SMI types are categorized by their most security-relevant handler type, as hardware SMI handlers typically have the broadest system access.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:40-58]()

### Code-Level Implementation

The priority logic is implemented through sequential conditional checks with variable overwriting:

```
if (!hwSmi.isEmpty()) {
    folderName = "HwSmi";
}
if (!childSmi.isEmpty()) {
    folderName = "ChildInter";  // Overwrites previous
}
if (!swSmi.isEmpty()) {
    folderName = "SwSmi";  // Overwrites previous
}
```

Each check overwrites the `folderName` variable, resulting in the last (highest priority) non-empty category taking precedence. Note that the conditional order in code is inverted from the priority order, with hardware checked first but software checked last.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:40-58]()

## Command-Line Execution

### Argument Structure

The script requires command-line arguments to specify the target base directory:

```
analyzeHeadless <project_path> <project_name> \
    -import <firmware_file> \
    -postScript TransferEfiFilesToProject.java <base_directory>
```

Where `<base_directory>` is the parent directory containing the categorized subdirectories:

```
<base_directory>/
├── HwSmi/
├── SwSmi/
├── ChildInter/
└── UnknownInterrupts/
```

The script accesses this argument via `getScriptArgs()[0]` and appends the determined folder name to construct the final import path.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:18-20](), [ghidra_scripts/TransferEfiFilesToProject.java:61]()

### Directory Configuration

The `setHeadlessImportDirectory()` method controls where Ghidra's headless analyzer will place the processed firmware file:

```
setHeadlessImportDirectory(args[0] + "/" + folderName);
```

If `folderName` remains `null` (no SMI handlers detected), the method is not called, and Ghidra uses its default import location or skips import entirely depending on configuration.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:60-62]()

## Extension Points

The automation framework supports custom script development for additional use cases:

### Custom Script Template

```mermaid
classDiagram
    class HeadlessScript {
        <<Framework>>
    }
    
    class CustomScript {
        +run() void
    }
    
    class MetadataOperations {
        <<interface>>
        +readMetaBlock() JSONObject
        +parseInterrupts(JSONObject) Map
        +parseProtocols(JSONObject) Map
    }
    
    class FileSystemOperations {
        <<interface>>
        +setImportDirectory(String)
        +exportResults(String, Format)
        +generateReport(JSONObject)
    }
    
    HeadlessScript <|-- CustomScript : extends
    CustomScript ..|> MetadataOperations : implements
    CustomScript ..|> FileSystemOperations : implements
```

**Custom Script Extension Pattern**: Developers can create new headless scripts following the same metadata access pattern.

### Common Automation Patterns

| Use Case | Implementation Approach | Metadata Requirements |
|----------|------------------------|----------------------|
| Protocol filtering | Read `locate protocol` or `install protocol` objects | Protocol GUID and type information |
| Security audit | Extract all SMI handlers across modules | Complete `interrupts` object |
| Dependency mapping | Cross-reference located vs. installed protocols | Both `locate` and `install` objects |
| Bulk export | Serialize metadata to external format (CSV, XML) | Full metadata JSON |
| Statistical analysis | Aggregate handler types across firmware images | `interrupts` categorization |

Custom scripts can access the same `metaBlock` structure and extend the automation capabilities to match specific workflow requirements.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:1-66]()

## Integration with Analysis Pipeline

### Full Workflow Execution

```mermaid
flowchart LR
    subgraph BatchInput["Batch Input"]
        FWCollection["Firmware Collection<br/>(100s of modules)"]
    end
    
    subgraph Interactive["Interactive Phase"]
        ImportFirst["Import Sample Modules"]
        RunEfiSeek["Execute EfiSeekAnalyzer"]
        ValidateMeta["Validate Metadata"]
    end
    
    subgraph HeadlessPhase["Headless Phase"]
        BatchAnalyze["analyzeHeadless<br/>with EfiSeekAnalyzer"]
        PostScript["TransferEfiFilesToProject<br/>-postScript"]
        ReadMeta["Extract metaBlock"]
        Categorize["Categorize by SMI"]
    end
    
    subgraph OrganizedOutput["Organized Output"]
        HwDir["HwSmi/<br/>(32 modules)"]
        SwDir["SwSmi/<br/>(18 modules)"]
        ChildDir["ChildInter/<br/>(7 modules)"]
        UnknownDir["UnknownInterrupts/<br/>(43 modules)"]
    end
    
    FWCollection --> ImportFirst
    ImportFirst --> RunEfiSeek
    RunEfiSeek --> ValidateMeta
    
    ValidateMeta --> BatchAnalyze
    BatchAnalyze --> PostScript
    PostScript --> ReadMeta
    ReadMeta --> Categorize
    
    Categorize --> HwDir
    Categorize --> SwDir
    Categorize --> ChildDir
    Categorize --> UnknownDir
```

**Batch Processing Workflow**: Complete pipeline from raw firmware collection to categorized, analyzed modules using interactive validation followed by headless batch processing.

The automation integrates seamlessly with the analysis pipeline, enabling:

1. **Interactive Validation**: Test analysis on representative samples
2. **Batch Scaling**: Apply validated analysis to full firmware collection
3. **Automatic Organization**: Categorize results without manual intervention
4. **Result Persistence**: Metadata survives project re-opening for future processing

**Sources:** [README.md:35-44](), [ghidra_scripts/TransferEfiFilesToProject.java:1-66]()

---

# Page: TransferEfiFilesToProject - SMI Module Sorter

# TransferEfiFilesToProject - SMI Module Sorter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_scripts/TransferEfiFilesToProject.java](ghidra_scripts/TransferEfiFilesToProject.java)

</details>



## Purpose and Scope

The `TransferEfiFilesToProject` script is a headless automation tool that reads metadata from analyzed UEFI firmware modules and organizes them into categorized directories based on their System Management Interrupt (SMI) handler types. This script enables batch processing workflows where large collections of firmware modules can be automatically sorted after analysis.

This page documents the script's execution flow, categorization logic, and integration with the metadata storage system. For information about the metadata structure that this script reads, see [Metadata Storage System](#2.2). For details on how SMI handlers are detected during analysis, see [SMI Handler Detection](#3.2.3).

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:1-67]()

## Overview

`TransferEfiFilesToProject` is a Ghidra headless script that performs a single, focused task: reading the JSON metadata stored in the `metaBlock` memory block and determining which directory category an analyzed firmware module should be imported into. The script does not perform any new analysis; it simply interprets existing results.

The script categorizes modules into four possible directories:
- **HwSmi**: Modules containing hardware SMI handlers
- **ChildInter**: Modules containing child SMI handlers  
- **SwSmi**: Modules containing software SMI handlers
- **UnknownInterrupts**: Modules without any identified SMI handlers (default when no category matches)

**Key characteristics:**
- Extends `ghidra.app.util.headless.HeadlessScript`
- Operates exclusively in headless mode (non-interactive)
- Requires one command-line argument: base directory path
- Uses priority-based categorization (hardware > child > software)
- Modifies Ghidra's import directory dynamically

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:12-66]()

## Class Structure

```mermaid
classDiagram
    class HeadlessScript {
        <<Ghidra Framework>>
        +run() void
        +isRunningHeadless() boolean
        +getMemoryBlock(String) MemoryBlock
        +setHeadlessImportDirectory(String) void
        +getScriptArgs() String[]
    }
    
    class TransferEfiFilesToProject {
        +run() void
    }
    
    class MemoryBlock {
        <<Ghidra API>>
        +getBytes(Address, byte[]) int
        +getStart() Address
        +getSize() long
    }
    
    class JSONObject {
        <<org.json>>
        +JSONObject(String)
        +getJSONObject(String) JSONObject
        +isEmpty() boolean
    }
    
    HeadlessScript <|-- TransferEfiFilesToProject : extends
    TransferEfiFilesToProject --> MemoryBlock : reads
    TransferEfiFilesToProject --> JSONObject : parses
    
    note for TransferEfiFilesToProject "Entry point: run() method\nOperates only in headless mode\nReads metaBlock, parses JSON,\nsets import directory"
```

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:5-12]()

## Execution Flow

The script follows a linear execution path with explicit validation at each stage. The `run()` method orchestrates the entire process.

```mermaid
flowchart TD
    Start["run() Method Entry"] --> CheckArgs{"Script Args\nLength >= 1?"}
    CheckArgs -->|"No"| EarlyReturn["return\n(No base directory)"]
    CheckArgs -->|"Yes"| InitVars["Initialize:\nfolderName = null\nsetHeadlessImportDirectory(null)"]
    
    InitVars --> CheckHeadless{"isRunningHeadless()\n== true?"}
    CheckHeadless -->|"No"| End["Script Exit"]
    
    CheckHeadless -->|"Yes"| GetBlock["metaBlock = getMemoryBlock('metaBlock')"]
    GetBlock --> CheckBlock{"metaBlock\n!= null?"}
    CheckBlock -->|"No"| End
    
    CheckBlock -->|"Yes"| ReadBytes["Read metaBlock bytes:\nraw = new byte[metaBlock.getSize()]\nmetaBlock.getBytes(metaBlock.getStart(), raw)"]
    
    ReadBytes --> CatchError{"MemoryAccessException?"}
    CatchError -->|"Yes"| LogError["Msg.info: 'Can't read metaBlock'\ne.printStackTrace()"]
    LogError --> ReturnError["return"]
    
    CatchError -->|"No"| ParseJSON["Parse JSON:\nmetaStr = new String(raw)\nmeta = new JSONObject(metaStr)"]
    
    ParseJSON --> ExtractInterrupts["Extract interrupts object:\ninterrupts = meta.getJSONObject('interrupts')\nhwSmi = interrupts.getJSONObject('hwSmi')\nchildSmi = interrupts.getJSONObject('child')\nswSmi = interrupts.getJSONObject('swSmi')"]
    
    ExtractInterrupts --> CheckHw{"!hwSmi.isEmpty()?"}
    CheckHw -->|"Yes"| SetHw["folderName = 'HwSmi'\nprint('HwSmi found')"]
    CheckHw -->|"No"| PrintNoHw["print('HwSmi is missing from the module!')"]
    
    SetHw --> CheckChild
    PrintNoHw --> CheckChild{"!childSmi.isEmpty()?"}
    
    CheckChild -->|"Yes"| SetChild["folderName = 'ChildInter'\nprint('ChildSmi found')"]
    CheckChild -->|"No"| PrintNoChild["print('ChildInter is missing from the module!')"]
    
    SetChild --> CheckSw
    PrintNoChild --> CheckSw{"!swSmi.isEmpty()?"}
    
    CheckSw -->|"Yes"| SetSw["folderName = 'SwSmi'\nprint('SwSmi found')"]
    CheckSw -->|"No"| PrintNoSw["print('SwSmi is missing from the module!')"]
    
    SetSw --> CheckFolder
    PrintNoSw --> CheckFolder{"folderName != null?"}
    
    CheckFolder -->|"Yes"| SetDir["setHeadlessImportDirectory(\nargs[0] + '/' + folderName)"]
    CheckFolder -->|"No"| End
    
    SetDir --> End
```

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:14-65]()

## Metadata Parsing Process

The script extracts structured data from the `metaBlock` memory block through a multi-step process:

### Memory Block Access

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1. Locate block | `getMemoryBlock("metaBlock")` | [line 22]() |
| 2. Allocate buffer | `byte[] raw = new byte[(int) metaBlock.getSize()]` | [line 24]() |
| 3. Read bytes | `metaBlock.getBytes(metaBlock.getStart(), raw)` | [line 26]() |
| 4. Convert to string | `String metaStr = new String(raw)` | [line 32]() |

### JSON Structure Extraction

The script navigates a three-level JSON hierarchy to access SMI handler information:

```mermaid
graph TD
    Root["JSONObject meta\n(Root)"] --> Interrupts["meta.getJSONObject('interrupts')"]
    Root --> LocateProto["'locate protocol' object\n(not accessed)"]
    Root --> InstallProto["'install protocol' object\n(not accessed)"]
    
    Interrupts --> Child["interrupts.getJSONObject('child')"]
    Interrupts --> SwSmi["interrupts.getJSONObject('swSmi')"]
    Interrupts --> HwSmi["interrupts.getJSONObject('hwSmi')"]
    
    Child --> ChildCheck["childSmi.isEmpty() check"]
    SwSmi --> SwCheck["swSmi.isEmpty() check"]
    HwSmi --> HwCheck["hwSmi.isEmpty() check"]
    
    note for Root "Created by EfiSeek.createMeta()\nStored in metaBlock\nSee page 2.2 for structure"
```

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:32-37]()

## SMI Type Categorization Logic

The script implements a **priority-based overwrite** strategy where each SMI type is checked in sequence, and later checks can overwrite earlier assignments. This creates an implicit priority hierarchy.

### Priority Order

```mermaid
flowchart LR
    Check1["1. Check hwSmi"] -->|"Not empty"| SetHw["Set folderName = 'HwSmi'"]
    Check1 -->|"Empty"| Check2
    SetHw --> Check2["2. Check childSmi"]
    
    Check2 -->|"Not empty"| SetChild["OVERWRITE\nfolderName = 'ChildInter'"]
    Check2 -->|"Empty"| Check3
    SetChild --> Check3["3. Check swSmi"]
    
    Check3 -->|"Not empty"| SetSw["OVERWRITE\nfolderName = 'SwSmi'"]
    Check3 -->|"Empty"| Remain["folderName remains\nfrom previous checks\n(or null)"]
    
    SetSw --> Result
    Remain --> Result["Final folderName value"]
    
    note for Result "Priority (last wins):\nSwSmi > ChildInter > HwSmi\nIf all empty: null"
```

### Categorization Decision Table

| hwSmi | childSmi | swSmi | Final Directory | Reasoning |
|-------|----------|-------|----------------|-----------|
| ✓ | ✗ | ✗ | `HwSmi` | Only hardware handlers present |
| ✗ | ✓ | ✗ | `ChildInter` | Only child handlers present |
| ✗ | ✗ | ✓ | `SwSmi` | Only software handlers present |
| ✓ | ✓ | ✗ | `ChildInter` | Child overwrites hardware |
| ✓ | ✗ | ✓ | `SwSmi` | Software overwrites hardware |
| ✗ | ✓ | ✓ | `SwSmi` | Software overwrites child |
| ✓ | ✓ | ✓ | `SwSmi` | Software overwrites all |
| ✗ | ✗ | ✗ | (null) | No import directory set |

**Note:** The actual priority is **Software > Child > Hardware** due to the overwrite pattern, despite hardware being checked first. Modules with multiple SMI types are categorized by their "highest priority" type according to this ordering.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:40-58]()

## Directory Organization

The script modifies Ghidra's headless import behavior by calling `setHeadlessImportDirectory()` with a computed path. This determines where the currently analyzed module will be imported in the project.

### Directory Path Construction

```mermaid
flowchart LR
    Args["Script Argument\nargs[0]"] --> Concat["Path Concatenation"]
    FolderName["Determined folderName\n(HwSmi/ChildInter/SwSmi)"] --> Concat
    
    Concat --> FinalPath["args[0] + '/' + folderName"]
    FinalPath --> SetDir["setHeadlessImportDirectory(finalPath)"]
    
    SetDir --> Import["Subsequent imports\nplace module in\ntarget subdirectory"]
    
    Example1["Example:\nargs[0] = '/home/user/firmware'\nfolderName = 'HwSmi'"] -.->|"Results in"| Path1["/home/user/firmware/HwSmi"]
    Example2["args[0] = 'C:\\Analysis\\UEFI'\nfolderName = 'SwSmi'"] -.->|"Results in"| Path2["C:\\Analysis\\UEFI\\SwSmi"]
```

### Expected Directory Structure

After batch processing multiple modules, the file system will have this organization:

```
<base_directory>/
├── HwSmi/
│   ├── Module_With_GpiSmi.efi
│   ├── Module_With_PowerButtonSmi.efi
│   └── Module_With_IoTrapSmi.efi
├── ChildInter/
│   ├── Module_With_ChildDispatch.efi
│   └── Module_With_InterruptRegister.efi
├── SwSmi/
│   ├── Module_With_SwDispatch.efi
│   └── Module_With_SwDispatch2.efi
└── UnknownInterrupts/
    ├── Module_Without_Smi.efi
    └── Module_Analysis_Failed.efi
```

**Note:** The `UnknownInterrupts` directory is not created by this script. Modules that result in `folderName == null` will use whatever default import directory is configured in the headless environment, which is typically set up separately to point to an "unknown" or "unclassified" directory.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:60-62]()

## Usage in Headless Mode

The script is designed exclusively for Ghidra's headless analysis mode, which allows batch processing of firmware modules without GUI interaction.

### Command-Line Invocation

```bash
analyzeHeadless <project_location> <project_name> \
  -import <firmware_files> \
  -postScript TransferEfiFilesToProject.java <base_directory> \
  -scriptPath <path_to_script>
```

### Parameter Breakdown

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `<project_location>` | Ghidra project directory | `/home/user/ghidra_projects` |
| `<project_name>` | Project name | `UEFI_Firmware_Analysis` |
| `-import` | Firmware modules to analyze | `/path/to/modules/*.efi` |
| `-postScript` | Run after analysis | `TransferEfiFilesToProject.java` |
| `<base_directory>` | Script argument (args[0]) | `/home/user/sorted_modules` |
| `-scriptPath` | Location of script | `/path/to/ghidra_scripts` |

### Execution Context

```mermaid
flowchart TD
    Headless["Ghidra Headless Analyzer"] --> Import["Import Phase:\nLoad .efi module"]
    Import --> Analyze["Analysis Phase:\nEfiSeekAnalyzer runs"]
    Analyze --> CreateMeta["Metadata Storage:\nJSON written to metaBlock"]
    
    CreateMeta --> PostScript["Post-Script Phase:\nTransferEfiFilesToProject.run()"]
    
    PostScript --> ReadMeta["Read metaBlock"]
    ReadMeta --> Categorize["Determine category"]
    Categorize --> SetDir["Set import directory"]
    
    SetDir --> NextModule{"More modules\nto process?"}
    NextModule -->|"Yes"| Import
    NextModule -->|"No"| Complete["Batch processing complete"]
    
    note for PostScript "Script runs AFTER analysis\nof each module"
```

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:21-64]()

## Error Handling

The script includes minimal error handling focused on memory access failures:

### Error Cases

| Condition | Detection | Response | Code Reference |
|-----------|-----------|----------|----------------|
| Insufficient arguments | `args.length < 1` | Early return | [lines 19-20]() |
| Not running headless | `!isRunningHeadless()` | Silent skip (no error) | [line 21]() |
| metaBlock not found | `metaBlock == null` | Silent skip (no error) | [line 23]() |
| Memory read failure | `MemoryAccessException` | Log error, print stack trace, return | [lines 27-30]() |

### Error Message Output

When memory access fails, the script outputs:
```
INFO: Can't read metaBlock
<stack trace follows>
```

The script does not validate:
- JSON structure (assumes correct format from EfiSeek)
- Presence of expected JSON keys (exception will propagate if missing)
- Directory path validity (delegated to Ghidra's `setHeadlessImportDirectory`)

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:23-31]()

## Integration with Analysis Pipeline

The script integrates with efiSeek's metadata storage system, acting as a consumer of analysis results:

```mermaid
flowchart TD
    subgraph "Analysis Phase (Interactive or Headless)"
        EfiSeekAnalyzer["EfiSeekAnalyzer\n(see page 3.1)"]
        EfiSeek["EfiSeek\n(see page 3.2)"]
        Analysis["GUID discovery,\nProtocol analysis,\nSMI detection"]
        CreateMeta["createMeta() method:\nConsolidate JSON objects"]
        WriteBlock["Write JSON to metaBlock\n(see page 2.2)"]
        
        EfiSeekAnalyzer --> EfiSeek
        EfiSeek --> Analysis
        Analysis --> CreateMeta
        CreateMeta --> WriteBlock
    end
    
    subgraph "Post-Processing Phase"
        TransferScript["TransferEfiFilesToProject.run()"]
        ReadBlock["Read metaBlock bytes"]
        ParseMeta["Parse JSON from string"]
        ExtractSmi["Extract interrupts object"]
        Categorize["Determine SMI category"]
        SetDirectory["Set headless import directory"]
        
        TransferScript --> ReadBlock
        ReadBlock --> ParseMeta
        ParseMeta --> ExtractSmi
        ExtractSmi --> Categorize
        Categorize --> SetDirectory
    end
    
    WriteBlock -.->|"Persists in\nGhidra project"| ReadBlock
    
    note for WriteBlock "Data flow:\nAnalysis results → JSON → metaBlock"
    note for ReadBlock "Data flow:\nmetaBlock → JSON → Directory category"
```

### Data Dependency

The script depends on these JSON keys being present in the metaBlock:

```json
{
  "interrupts": {
    "hwSmi": { /* hardware SMI handler data */ },
    "child": { /* child SMI handler data */ },
    "swSmi": { /* software SMI handler data */ }
  }
}
```

If any of these keys are missing, a `JSONException` will be thrown (not caught by the script).

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:34-37]()

## Limitations and Considerations

### Current Limitations

1. **Single Category Assignment**: Modules with multiple SMI types are assigned to only one directory based on priority logic. This may hide the presence of other handler types.

2. **No Mixed Category**: There is no "Mixed" or "Multiple" directory for modules containing multiple SMI handler types.

3. **Overwrite Pattern**: The priority order (Software > Child > Hardware) may not align with security analysis priorities, where hardware SMI handlers are often more critical.

4. **Silent Failures**: Many error conditions (missing metaBlock, wrong mode) fail silently without explicit error messages.

5. **No Validation**: The script assumes the JSON structure is correct and does not validate against a schema.

### Design Considerations

The script's simplicity is intentional:
- **Single Purpose**: Only categorizes; does not perform analysis
- **Stateless**: Each invocation is independent
- **Fast**: Minimal processing (just JSON parsing and string comparison)
- **Non-Destructive**: Does not modify the program or metadata

These characteristics make it suitable for high-volume batch processing where thousands of firmware modules need automated organization.

**Sources:** [ghidra_scripts/TransferEfiFilesToProject.java:1-67]()

---

# Page: Data Resources

# Data Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Behemotx32.gdt](data/Behemotx32.gdt)
- [data/Behemotx64.gdt](data/Behemotx64.gdt)
- [data/guids-db.ini](data/guids-db.ini)

</details>



## Purpose and Scope

This page documents the external data files that provide UEFI domain knowledge to efiSeek's analysis engine. These resources enable the analyzer to interpret raw binary data as meaningful UEFI constructs by supplying:

- **Type definitions**: Structure layouts for UEFI data types
- **Protocol mappings**: GUID-to-name associations for protocol identification

For information about how these resources are consumed during analysis, see [Analysis Pipeline](#2.1). For details on GUID identification and protocol detection algorithms, see [UEFI Construct Identification System](#3.2).

## Overview

efiSeek's semantic analysis capabilities depend on two categories of data resources:

| Resource Type | Files | Purpose |
|---------------|-------|---------|
| **Type Definition Archives** | `Behemotx32.gdt`, `Behemotx64.gdt` | Provide Ghidra Data Type definitions for UEFI structures |
| **GUID Database** | `guids-db.ini` | Map 128-bit protocol GUIDs to human-readable names and categories |

These resources transform generic binary analysis into UEFI-aware reverse engineering by enabling:
- Proper data structure interpretation in memory
- Human-readable protocol names instead of raw GUID bytes
- Automatic SMI handler type categorization
- Typed function parameters and local variables

**Sources**: High-level architecture Diagram 1, [data/Behemotx32.gdt]()

## Resource Loading Pipeline

The following diagram illustrates how data resources are selected and loaded during analyzer initialization:

**Resource Selection and Loading Flow**

```mermaid
flowchart TB
    subgraph Input["Analysis Inputs"]
        Binary["UEFI PE Binary"]
        GDT32["data/Behemotx32.gdt"]
        GDT64["data/Behemotx64.gdt"]
        GuidDB["data/guids-db.ini"]
    end
    
    subgraph Detection["Architecture Detection"]
        ReadPE["Read PE Header"]
        ArchCheck{"Machine Type?"}
    end
    
    subgraph Loading["Resource Loading"]
        SelectGDT["Select Architecture-Specific GDT"]
        LoadGDT["Load GDT into DataTypeManager"]
        ParseGuid["Parse GUID Database into HashMap"]
    end
    
    subgraph Analysis["Analysis Usage"]
        TypeOps["Structure Typing Operations<br/>defineData, defineVar"]
        GuidOps["GUID Matching Operations<br/>findGuids, categorization"]
    end
    
    Binary --> ReadPE
    ReadPE --> ArchCheck
    
    ArchCheck -->|"IMAGE_FILE_MACHINE_AMD64"| GDT64
    ArchCheck -->|"IMAGE_FILE_MACHINE_I386"| GDT32
    
    GDT64 --> SelectGDT
    GDT32 --> SelectGDT
    SelectGDT --> LoadGDT
    
    GuidDB --> ParseGuid
    
    LoadGDT --> TypeOps
    ParseGuid --> GuidOps
```

**Sources**: [EfiSeekAnalyzer](), [EfiSeek](), High-level architecture Diagram 2

## GDT Type Definition Archives

### Purpose and File Locations

Ghidra Data Type (GDT) archives provide pre-compiled UEFI structure definitions that enable semantic memory interpretation. efiSeek includes two architecture-specific archives in the `data/` directory:

| File Path | Architecture | Target Platform | Pointer Size |
|-----------|--------------|-----------------|--------------|
| `data/Behemotx32.gdt` | I386 (x86) | 32-bit UEFI | 4 bytes |
| `data/Behemotx64.gdt` | AMD64 (x86-64) | 64-bit UEFI | 8 bytes |

The analyzer automatically selects the appropriate archive based on the PE binary's machine type field.

**Sources**: [data/Behemotx32.gdt](), [EfiSeekAnalyzer]()

### Architecture Selection Logic

**Architecture-Based GDT Selection**

```mermaid
flowchart LR
    PEFile["UEFI PE Binary"] --> ReadMachine["Read PE Header<br/>Machine Field"]
    
    ReadMachine --> CheckType{"Machine Type?"}
    
    CheckType -->|"0x8664<br/>(AMD64)"| SetAMD64["gdtFileName =<br/>'Behemotx64.gdt'"]
    CheckType -->|"0x14C<br/>(I386)"| SetI386["gdtFileName =<br/>'Behemotx32.gdt'"]
    
    SetAMD64 --> LoadArchive["Load GDT Archive<br/>into DataTypeManager"]
    SetI386 --> LoadArchive
    
    LoadArchive --> Available["Type Definitions<br/>Available for Analysis"]
```

The selection occurs in `EfiSeekAnalyzer.added()` during analyzer initialization, before any analysis operations begin.

**Sources**: [EfiSeekAnalyzer](), High-level architecture Diagram 2

### Type Definition Categories

GDT archives contain comprehensive UEFI structure definitions organized by subsystem:

| Category | Representative Types | Usage in Analysis |
|----------|---------------------|-------------------|
| **System Tables** | `EFI_SYSTEM_TABLE`, `EFI_BOOT_SERVICES`, `EFI_RUNTIME_SERVICES` | Typing SystemTable pointers passed to entry points |
| **Protocol Interfaces** | `EFI_LOADED_IMAGE_PROTOCOL`, `EFI_DEVICE_PATH_PROTOCOL`, `EFI_SMM_SW_DISPATCH2_PROTOCOL` | Typing protocol interface pointers from `LOCATE_PROTOCOL` calls |
| **SMI Handlers** | `EFI_SMM_GPI_DISPATCH2_PROTOCOL`, `EFI_SMM_USB_DISPATCH2_PROTOCOL` | Identifying and categorizing SMI handler registration |
| **Fundamental Types** | `EFI_GUID`, `EFI_STATUS`, `EFI_HANDLE`, `EFI_PHYSICAL_ADDRESS` | Basic UEFI data type interpretation |
| **Service Functions** | Function pointer typedefs for Boot Services and Runtime Services | Typing indirect calls through service tables |

**Sources**: High-level architecture Diagram 4

### Type Application in Analysis

**Type Definition Usage Flow**

```mermaid
flowchart TB
    subgraph Loaded["Loaded Type Definitions"]
        SysTable["EFI_SYSTEM_TABLE"]
        BootSvc["EFI_BOOT_SERVICES"]
        Protocol["Protocol Interface Types"]
        Handler["SMI Handler Types"]
    end
    
    subgraph Operations["EfiUtils Operations"]
        DefineData["defineData<br/>Apply structure to memory address"]
        DefineVar["defineVar<br/>Type function variables"]
        CreateFunc["createFunctionFromDefinition<br/>Apply function signatures"]
    end
    
    subgraph Results["Typed Results"]
        TypedMem["Typed Memory Regions<br/>e.g., EFI_SYSTEM_TABLE @ 0x80001000"]
        TypedVars["Typed Local Variables<br/>e.g., local_10: EFI_HANDLE"]
        TypedParams["Typed Function Parameters<br/>e.g., param_1: EFI_SYSTEM_TABLE*"]
    end
    
    SysTable --> DefineData
    BootSvc --> DefineVar
    Protocol --> CreateFunc
    Handler --> DefineData
    
    DefineData --> TypedMem
    DefineVar --> TypedVars
    CreateFunc --> TypedParams
```

**Sources**: [EfiUtils](), [EfiSeek.defineUefiFunctions]()

### Loading Process

The GDT loading sequence occurs during `EfiSeekAnalyzer.added()`:

1. **PE Validation**: Verify subsystem type is 10-13 (UEFI subsystems)
2. **Architecture Detection**: Read PE header to identify machine type (AMD64 vs I386)
3. **GDT Selection**: Set `gdtFileName` field to `"Behemotx32.gdt"` or `"Behemotx64.gdt"`
4. **Archive Import**: Call Ghidra's `DataTypeManager` to open and import the selected archive
5. **Availability**: All type definitions become queryable and applicable via `DataTypeManager.getDataType()`

**Sources**: [EfiSeekAnalyzer](), High-level architecture Diagram 2

### Type Definition Impact Examples

Concrete examples of how GDT definitions transform analysis output:

| Analysis Scenario | Without GDT Types | With GDT Types |
|-------------------|-------------------|----------------|
| SystemTable parameter | `param_1: undefined8` | `param_1: EFI_SYSTEM_TABLE*` |
| Memory structure | `byte[120] @ 0x80001000` | `EFI_SYSTEM_TABLE SystemTable @ 0x80001000` |
| Protocol interface pointer | `DAT_80002000: undefined8` | `SwDispatch: EFI_SMM_SW_DISPATCH2_PROTOCOL*` |
| Boot Services call | `(*param_1[0x18])()` | `SystemTable->BootServices->LocateProtocol()` |
| Local variable | `local_20: undefined8` | `local_20: EFI_HANDLE` |

These typed representations enable analysts to understand code intent without consulting UEFI specifications.

**Sources**: [EfiUtils.defineData](), [EfiUtils.defineVar](), [EfiUtils.createFunctionFromDefinition]()

## GUID Database

### Purpose and Format

The `guids-db.ini` file maps 128-bit UEFI protocol GUIDs to human-readable metadata. This database enables:

- Protocol identification during binary scanning
- Automatic SMI handler type categorization (Hardware/Software/Child)
- Descriptive labeling of protocol references in disassembly

The file uses INI-style formatting with GUID strings as section headers.

**Sources**: [EfiSeek](), High-level architecture Diagram 1

### File Structure

**INI Format Schema**:

```
[GUID_STRING]
name = PROTOCOL_NAME
description = Protocol description text
type = Category (HwSmi | SwSmi | Child | Protocol)
```

**Illustrative Examples** (structure reference):

```
[290CB0A0-6E54-4B7E-A73A-9935ED0DA842]
name = EFI_SMM_SW_DISPATCH2_PROTOCOL
description = Software SMI dispatch protocol
type = SwSmi

[7300C4A1-43F2-4017-A51B-C81A7F40585B]
name = EFI_SMM_GPI_DISPATCH2_PROTOCOL
description = General Purpose Input SMI dispatch
type = HwSmi

[B65694CC-09E3-4C3B-B5CD-05F4F4D6A4D7]
name = EFI_SMM_SX_DISPATCH2_PROTOCOL
description = Sx sleep state SMI dispatch
type = HwSmi
```

**Sources**: [EfiSeek.findGuids](), High-level architecture Diagram 4

### GUID Representation

**GUID Structure Layout**

```mermaid
graph TB
    subgraph GUID["128-bit GUID Structure (16 bytes)"]
        Data1["data1: 4 bytes<br/>(uint32)"]
        Data2["data2: 2 bytes<br/>(uint16)"]
        Data3["data3: 2 bytes<br/>(uint16)"]
        Data4["data4: 8 bytes<br/>(byte array)"]
    end
    
    subgraph Memory["Memory Representation"]
        Bytes["XX XX XX XX XX XX XX XX<br/>XX XX XX XX XX XX XX XX"]
    end
    
    subgraph String["String Representation"]
        Format["XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"]
    end
    
    Memory --> Data1
    Memory --> Data2
    Memory --> Data3
    Memory --> Data4
    
    Data1 --> Format
    Data2 --> Format
    Data3 --> Format
    Data4 --> Format
```

The `Guid` class handles conversion between byte arrays and string representations for database lookups.

**Sources**: [Guid](), [EfiSeek.findGuids]()

### Scanning and Matching Process

**GUID Discovery and Database Lookup Flow**

```mermaid
flowchart TB
    subgraph Scanning["Memory Scanning"]
        Binary["Firmware Binary<br/>Memory Image"]
        Search["Scan for 16-byte<br/>GUID Patterns"]
    end
    
    subgraph Parsing["GUID Parsing"]
        ExtractBytes["Extract GUID Bytes<br/>from Memory"]
        CreateGuid["Instantiate Guid Object<br/>Parse data1-data4 fields"]
        ToString["Convert to String<br/>Format: XXXXXXXX-XXXX-XXXX..."]
    end
    
    subgraph Database["Database Lookup"]
        HashMap["guids HashMap<br/>&lt;String, String&gt;"]
        Lookup{"GUID String<br/>in HashMap?"}
    end
    
    subgraph Categorization["Result Categorization"]
        GetName["Extract Protocol Name"]
        CheckType{"Analyze Type Field"}
        
        HwSmi["Hardware SMI<br/>interrupts.hwSmi"]
        SwSmi["Software SMI<br/>interrupts.swSmi"]
        Child["Child Interrupt<br/>interrupts.child"]
        Std["Standard Protocol<br/>locateProtocol/installProtocol"]
    end
    
    Binary --> Search
    Search --> ExtractBytes
    ExtractBytes --> CreateGuid
    CreateGuid --> ToString
    
    ToString --> Lookup
    HashMap --> Lookup
    
    Lookup -->|"Match Found"| GetName
    Lookup -->|"No Match"| UnknownGUID["Unknown GUID<br/>Display raw hex"]
    
    GetName --> CheckType
    
    CheckType -->|"GPI_DISPATCH, USB_DISPATCH, etc."| HwSmi
    CheckType -->|"SW_DISPATCH2"| SwSmi
    CheckType -->|"INTERRUPT_REGISTER"| Child
    CheckType -->|"Other"| Std
```

**Sources**: [EfiSeek.findGuids](), [Guid](), High-level architecture Diagram 4

### Database Loading

The GUID database is loaded during `EfiSeek` object construction:

1. **File Reading**: Read `data/guids-db.ini` from extension resources
2. **INI Parsing**: Parse sections and key-value pairs
3. **HashMap Construction**: Build `HashMap<String, String>` where:
   - Key: GUID string (e.g., `"290CB0A0-6E54-4B7E-A73A-9935ED0DA842"`)
   - Value: Protocol name (e.g., `"EFI_SMM_SW_DISPATCH2_PROTOCOL"`)
4. **Analysis Usage**: HashMap queried during `findGuids()` memory scan

**Sources**: [EfiSeek]()

### SMI Handler Type Categorization

The database enables automatic SMI handler categorization based on protocol name patterns:

**SMI Type Classification Rules**

| SMI Category | Protocol Name Contains | Metadata Field | Example Protocols |
|--------------|------------------------|----------------|-------------------|
| **Hardware SMI** | `GPI_DISPATCH`, `ICHN_DISPATCH`, `IO_TRAP_DISPATCH`, `PERIODIC_TIMER_DISPATCH`, `POWER_BUTTON_DISPATCH`, `S5_SLEEP_DISPATCH`, `SX_DISPATCH`, `USB_DISPATCH` | `interrupts.hwSmi` | GPI, USB, Power Button handlers |
| **Software SMI** | `SW_DISPATCH2` | `interrupts.swSmi` | Software-triggered SMIs |
| **Child Interrupt** | `INTERRUPT_REGISTER` | `interrupts.child` | Child SMI registrations |
| **Standard Protocol** | Other patterns | `locateProtocol`, `installProtocol` | Non-SMI protocols |

This categorization feeds the metadata storage system and enables the `TransferEfiFilesToProject` script to sort modules by SMI type.

**Sources**: [EfiSeek.findGuids](), [TransferEfiFilesToProject](), High-level architecture Diagram 4

### Protocol Identification Points

GUID database lookups occur at multiple analysis stages:

**GUID Lookup Integration Points**

```mermaid
flowchart TB
    subgraph Discovery["GUID Discovery Methods"]
        MemScan["Memory Scanning<br/>findGuids method<br/>Scans for 16-byte patterns"]
        LocateAPI["LOCATE_PROTOCOL Analysis<br/>Pcode pattern matching<br/>Extracts GUID parameter"]
        InstallAPI["INSTALL_PROTOCOL Analysis<br/>Pcode pattern matching<br/>Extracts GUID parameter"]
    end
    
    subgraph Database["GUID Database"]
        HashMap["HashMap&lt;String, String&gt;<br/>guids field"]
        Lookup["Lookup Protocol Name<br/>by GUID string"]
    end
    
    subgraph Output["Analysis Output"]
        Labels["Apply Labels<br/>Set protocol names<br/>at memory addresses"]
        
        LocateMeta["locateProtocol JSON<br/>Store GUID-address pairs"]
        InstallMeta["installProtocol JSON<br/>Store GUID-address pairs"]
        InterruptMeta["interrupts JSON<br/>Categorize by SMI type"]
    end
    
    MemScan --> Lookup
    LocateAPI --> Lookup
    InstallAPI --> Lookup
    
    HashMap --> Lookup
    
    Lookup --> Labels
    Lookup --> LocateMeta
    Lookup --> InstallMeta
    Lookup --> InterruptMeta
```

**Sources**: [EfiSeek.findGuids](), [EfiSeek.defineUefiFunctions](), High-level architecture Diagrams 4 and 5

## Resource File Packaging

### Directory Structure

Data resources are packaged within the efiSeek Ghidra extension directory:

```
efiSeek/
├── data/
│   ├── Behemotx32.gdt       # I386 UEFI type definitions
│   ├── Behemotx64.gdt       # AMD64 UEFI type definitions
│   └── guids-db.ini         # GUID-to-protocol mapping database
├── ghidra_scripts/
│   └── TransferEfiFilesToProject.java
└── src/
    └── main/java/efiseek/
        ├── EfiSeekAnalyzer.java
        ├── EfiSeek.java
        ├── EfiUtils.java
        └── ...
```

**Sources**: Project structure

### Resource Access Patterns

| Resource Type | Access Method | Component | Phase |
|---------------|---------------|-----------|-------|
| GDT Archives | `Program.getDataTypeManager().openDataTypeArchive(gdtFileName)` | `EfiSeekAnalyzer` | Initialization (`added()`) |
| GUID Database | Read from extension resources via classpath | `EfiSeek` | Constructor |

**Sources**: [EfiSeekAnalyzer](), [EfiSeek]()

## Integration with Analysis Pipeline

### Type Definition Application Flow

**GDT Types in Analysis Pipeline**

```mermaid
flowchart TB
    subgraph Init["Initialization Phase"]
        LoadGDT["Load GDT Archive<br/>EfiSeekAnalyzer.added"]
        TypesAvailable["DataTypeManager<br/>contains UEFI types"]
    end
    
    subgraph Setup["Setup Phase"]
        SetBase["Set Image Base<br/>0x80000000"]
        UpdatePerms["Update Memory<br/>Block Permissions"]
    end
    
    subgraph Analysis["Analysis Phases"]
        SysTableFwd["System Table Forwarding<br/>Type: EFI_SYSTEM_TABLE*<br/>FuncParamForwarding"]
        
        DefineFunc["Define UEFI Functions<br/>Type protocol parameters<br/>EfiSeek.defineUefiFunctions"]
        
        DefineStruct["Define Structures<br/>Type memory regions<br/>EfiUtils.defineData"]
    end
    
    subgraph Output["Typed Output"]
        TypedProg["Ghidra Program<br/>with UEFI types applied"]
    end
    
    LoadGDT --> TypesAvailable
    TypesAvailable --> SetBase
    SetBase --> UpdatePerms
    UpdatePerms --> SysTableFwd
    SysTableFwd --> DefineFunc
    DefineFunc --> DefineStruct
    DefineStruct --> TypedProg
```

**Sources**: [EfiSeekAnalyzer](), [EfiSeek](), [FuncParamForwarding](), High-level architecture Diagram 2

### GUID Database Application Flow

**GUID Database in Analysis Pipeline**

```mermaid
flowchart TB
    subgraph Init["Initialization Phase"]
        ParseDB["Parse guids-db.ini<br/>EfiSeek constructor"]
        BuildHashMap["Build HashMap<br/>&lt;String, String&gt;"]
    end
    
    subgraph Scanning["GUID Scanning Phase"]
        MemScan["Scan Memory<br/>16-byte patterns<br/>EfiSeek.findGuids"]
        Lookup["Lookup in HashMap<br/>Match GUID strings"]
        Categorize["Categorize by<br/>protocol name pattern"]
    end
    
    subgraph Metadata["Metadata Generation"]
        BuildJSON["Build JSON Objects<br/>locateProtocol, installProtocol<br/>interrupts.hwSmi/swSmi/child"]
        CreateMeta["Consolidate to<br/>meta JSON object<br/>EfiSeek.createMeta"]
    end
    
    subgraph Storage["Persistent Storage"]
        SerializeMeta["Serialize JSON<br/>to metaBlock<br/>Memory block @ 0x0"]
    end
    
    ParseDB --> BuildHashMap
    BuildHashMap --> MemScan
    MemScan --> Lookup
    Lookup --> Categorize
    Categorize --> BuildJSON
    BuildJSON --> CreateMeta
    CreateMeta --> SerializeMeta
```

**Sources**: [EfiSeek.findGuids](), [EfiSeek.createMeta](), High-level architecture Diagrams 4 and 5

## Data Resource Dependencies

### Analysis Capability Matrix

The following table shows which efiSeek analysis capabilities require each data resource:

| Analysis Capability | Requires GDT | Requires GUID DB | Primary Code Reference |
|---------------------|--------------|------------------|------------------------|
| Memory structure typing | ✓ | - | `EfiUtils.defineData()` |
| Function parameter typing | ✓ | - | `EfiUtils.defineVar()` |
| Function signature definition | ✓ | - | `EfiUtils.createFunctionFromDefinition()` |
| GUID pattern identification | - | ✓ | `EfiSeek.findGuids()` |
| Protocol name resolution | - | ✓ | `EfiSeek.findGuids()` via HashMap lookup |
| SMI handler categorization | - | ✓ | `EfiSeek.findGuids()` pattern matching |
| System table forwarding | ✓ | - | `FuncParamForwarding.forward()` |
| Protocol API call detection | ✓ | ✓ | `EfiSeek.defineUefiFunctions()` |
| Module organization by SMI type | - | ✓ | `TransferEfiFilesToProject.run()` |

**Sources**: [EfiUtils](), [EfiSeek](), [FuncParamForwarding](), [TransferEfiFilesToProject]()

### Missing Resource Handling

Impact of missing or corrupted data resources:

| Resource State | Analysis Impact | Fallback Behavior |
|----------------|-----------------|-------------------|
| GDT file missing | **Degraded**: No type information applied | Analysis continues with `undefined` types; memory shown as byte arrays |
| GDT file corrupted | **Failure**: DataTypeManager import fails | Analyzer may abort or proceed without types (implementation-dependent) |
| GUID DB missing | **Degraded**: No protocol name resolution | GUIDs displayed in raw hexadecimal format; SMI categorization fails |
| GUID DB corrupted | **Degraded**: Partial name resolution | Only successfully parsed entries available; unparsed GUIDs shown as hex |

**Sources**: [EfiSeekAnalyzer.canAnalyze](), [EfiSeek]()

## Extending Data Resources

### Adding New Type Definitions

To extend GDT archives with additional UEFI structure definitions:

1. **Open Archive**: Load `data/Behemotx32.gdt` or `data/Behemotx64.gdt` in Ghidra's Data Type Manager window
2. **Add Structures**: Create new structure definitions via Ghidra GUI or import from C header files
3. **Save Archive**: Export modified archive, overwriting original GDT file
4. **Rebuild Extension**: Run Gradle build to package updated GDT into extension
5. **Distribution**: New types automatically available in future analyses using the updated extension

**Important**: Maintain separate 32-bit and 64-bit definitions, as pointer sizes differ.

**Sources**: Ghidra Data Type Manager documentation

### Adding New GUID Mappings

To extend the GUID database with additional protocol definitions:

1. **Locate GUID Value**: Identify the 128-bit GUID from UEFI specification or vendor documentation
2. **Format as String**: Convert to standard format `XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX`
3. **Edit Database**: Add new INI section to `data/guids-db.ini`:
   ```
   [NEW-GUID-VALUE-HERE]
   name = PROTOCOL_NAME
   description = Protocol description
   type = Protocol | HwSmi | SwSmi | Child
   ```
4. **Rebuild Extension**: Package updated database into extension
5. **Verification**: Test with firmware containing the new GUID to verify recognition

**SMI Type Classification**: Set `type` field appropriately:
- Use `HwSmi` for hardware SMI dispatch protocols (GPI, USB, Power Button, etc.)
- Use `SwSmi` for software SMI dispatch protocols (SW_DISPATCH2)
- Use `Child` for child interrupt registration protocols (INTERRUPT_REGISTER)
- Use `Protocol` for standard non-SMI protocols

**Sources**: [EfiSeek.findGuids](), High-level architecture Diagram 4

### Database Schema Extensions

To add additional metadata fields to GUID entries:

1. Modify `data/guids-db.ini` format to include new keys
2. Update `EfiSeek` constructor to parse new fields
3. Extend metadata JSON structure to store new fields
4. Update consumers (e.g., `TransferEfiFilesToProject`) to use new metadata

This requires code modifications beyond simple data file updates.

**Sources**: [EfiSeek](), [TransferEfiFilesToProject]()

## Summary

Data resources form the knowledge layer that enables efiSeek's UEFI-aware analysis capabilities:

- **GDT Type Archives** (`Behemotx32.gdt`, `Behemotx64.gdt`): Provide architecture-specific UEFI structure definitions that enable semantic interpretation of memory and function parameters
- **GUID Database** (`guids-db.ini`): Maps 128-bit protocol GUIDs to human-readable names and enables automatic SMI handler categorization

These resources are automatically loaded during analyzer initialization and permeate all analysis phases. Without them, efiSeek would operate as a generic PE analyzer without UEFI domain knowledge. For details on how these resources enable specific analysis capabilities, see:

- [Analysis Pipeline](#2.1) - Overview of analysis stages
- [UEFI Construct Identification System](#3.2) - GUID discovery and protocol detection
- [System Table Forwarding](#4.1) - Type-based parameter tracing
- [SMI Module Sorting](#5.1) - Metadata-driven firmware organization

**Sources**: High-level architecture Diagrams 1-5, [EfiSeekAnalyzer](), [EfiSeek](), [FuncParamForwarding](), [TransferEfiFilesToProject]()

---

# Page: GDT Type Definition Archives

# GDT Type Definition Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Behemotx32.gdt](data/Behemotx32.gdt)
- [data/Behemotx64.gdt](data/Behemotx64.gdt)
- [src/main/java/efiSeek/EfiSeekAnalyzer.java](src/main/java/efiSeek/EfiSeekAnalyzer.java)

</details>



## Purpose and Scope

This document describes the Ghidra Data Type (GDT) archive files that provide UEFI structure definitions to efiSeek. These archives contain type information for UEFI protocols, system tables, and data structures, enabling semantic interpretation of firmware binaries during analysis.

For information about how these types are applied during analysis, see [EfiSeek - Analysis Engine](#3.2). For details about the GUID database that complements these type definitions, see [GUID Database](#6.2).

---

## Overview

GDT archives are Ghidra's native format for storing and distributing data type definitions. efiSeek includes two architecture-specific GDT files containing UEFI type definitions:

| Filename | Architecture | Machine Type Constant | Purpose |
|----------|-------------|----------------------|---------|
| `Behemotx32.gdt` | x86 (32-bit) | `IMAGE_FILE_MACHINE_I386` | Type definitions for 32-bit UEFI firmware |
| `Behemotx64.gdt` | x64 (64-bit) | `IMAGE_FILE_MACHINE_AMD64` | Type definitions for 64-bit UEFI firmware |

These archives contain structure definitions for UEFI runtime environment components, including system tables, boot services, runtime services, and protocol interfaces.

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:43-111]()

---

## Architecture Detection and Selection

The analyzer automatically selects the appropriate GDT file based on the PE file's machine type field in the NT header:

```mermaid
graph TD
    Start["EfiSeekAnalyzer.added()"]
    GetMachine["Extract machine type<br/>ntHeader.getFileHeader().getMachine()"]
    CheckAMD64{"machine ==<br/>IMAGE_FILE_MACHINE_AMD64?"}
    CheckI386{"machine ==<br/>IMAGE_FILE_MACHINE_I386?"}
    SetX64["gdtFileName = 'Behemotx64.gdt'"]
    SetX32["gdtFileName = 'Behemotx32.gdt'"]
    Error["Log error: Unknown arch<br/>Return false"]
    Pass["Pass gdtFileName to EfiSeek constructor"]
    
    Start --> GetMachine
    GetMachine --> CheckAMD64
    CheckAMD64 -->|Yes| SetX64
    CheckAMD64 -->|No| CheckI386
    CheckI386 -->|Yes| SetX32
    CheckI386 -->|No| Error
    SetX64 --> Pass
    SetX32 --> Pass
```

The selection logic is implemented in `EfiSeekAnalyzer.added()` method:

| Step | Code Location | Action |
|------|---------------|--------|
| 1. Extract machine type | [EfiSeekAnalyzer.java:99]() | Read from NT header file header |
| 2. Match against constants | [EfiSeekAnalyzer.java:101-111]() | Switch statement on `machine` value |
| 3. Set filename | [EfiSeekAnalyzer.java:103,106]() | Assign to `gdtFileName` field |
| 4. Pass to constructor | [EfiSeekAnalyzer.java:122]() | Create `EfiSeek` instance with filename |

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:99-122]()

---

## Type Definition Categories

The GDT archives contain definitions for the following categories of UEFI data types:

```mermaid
graph TB
    subgraph GDT["GDT Archive (Behemotx32.gdt / Behemotx64.gdt)"]
        subgraph SystemTables["System Tables"]
            EFI_SYSTEM_TABLE["EFI_SYSTEM_TABLE"]
            EFI_BOOT_SERVICES["EFI_BOOT_SERVICES"]
            EFI_RUNTIME_SERVICES["EFI_RUNTIME_SERVICES"]
        end
        
        subgraph ProtocolStructs["Protocol Structures"]
            LOADED_IMAGE_PROTOCOL["EFI_LOADED_IMAGE_PROTOCOL"]
            SMM_SYSTEM_TABLE2["EFI_SMM_SYSTEM_TABLE2"]
            SMM_SW_DISPATCH2["EFI_SMM_SW_DISPATCH2_PROTOCOL"]
            SMM_INTERRUPT["EFI_SMM_INTERRUPT_REGISTER"]
        end
        
        subgraph DataTypes["Base Data Types"]
            EFI_GUID["EFI_GUID"]
            EFI_HANDLE["EFI_HANDLE"]
            EFI_STATUS["EFI_STATUS"]
            EFI_PHYSICAL_ADDRESS["EFI_PHYSICAL_ADDRESS"]
        end
        
        subgraph HandlerTypes["SMI Handler Types"]
            DISPATCH_CONTEXT["EFI_SMM_*_DISPATCH_CONTEXT"]
            REGISTER_CONTEXT["EFI_SMM_*_REGISTER_CONTEXT"]
            HANDLER_FUNC["Handler function pointer types"]
        end
    end
```

### System Table Structures

These define the core UEFI runtime environment tables:

- **`EFI_SYSTEM_TABLE`**: Root structure containing pointers to boot services, runtime services, and configuration tables
- **`EFI_BOOT_SERVICES`**: Function pointer table for boot-time services (memory allocation, protocol management, etc.)
- **`EFI_RUNTIME_SERVICES`**: Function pointer table for runtime services (variable access, time services, etc.)

### Protocol Interface Structures

These define the layouts of UEFI protocol interfaces that efiSeek specifically analyzes:

- **SMM Protocols**: System Management Mode protocol structures (`EFI_SMM_SYSTEM_TABLE2`, dispatch protocols)
- **Standard Protocols**: Common UEFI protocols like `EFI_LOADED_IMAGE_PROTOCOL`
- **Handler Registration**: Structures for registering SMI handlers with different contexts

### Primitive Types

Base type definitions used throughout UEFI:

- **`EFI_GUID`**: 16-byte globally unique identifier structure
- **`EFI_HANDLE`**: Opaque handle type for UEFI objects
- **`EFI_STATUS`**: Return status codes for UEFI functions
- **Address types**: Physical and virtual address types with architecture-specific sizes

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:43-111]()

---

## Integration with Analysis Pipeline

The GDT archive is loaded early in the analysis pipeline and used throughout multiple analysis phases:

```mermaid
sequenceDiagram
    participant Analyzer as EfiSeekAnalyzer
    participant EfiSeek as EfiSeek
    participant Ghidra as Ghidra API
    participant GDT as GDT Archive
    
    Note over Analyzer: Architecture Detection Phase
    Analyzer->>Analyzer: Read NT header machine type
    Analyzer->>Analyzer: Set gdtFileName based on arch
    
    Note over Analyzer,EfiSeek: Initialization Phase
    Analyzer->>EfiSeek: new EfiSeek(program, gdtFileName)
    EfiSeek->>Ghidra: Load data types from GDT file
    Ghidra->>GDT: Read type definitions
    GDT-->>Ghidra: Type definitions loaded
    Ghidra-->>EfiSeek: Types available
    
    Note over EfiSeek: Analysis Phase
    EfiSeek->>EfiSeek: findGuids()
    Note right of EfiSeek: Uses EFI_GUID type
    
    EfiSeek->>EfiSeek: defineUefiFunctions()
    Note right of EfiSeek: Applies function signatures<br/>from GDT types
    
    EfiSeek->>EfiSeek: forwardSystemTable()
    Note right of EfiSeek: Uses EFI_SYSTEM_TABLE<br/>structure definition
    
    EfiSeek->>Ghidra: Apply types to program data
    Note right of Ghidra: Creates typed variables,<br/>structures, function parameters
```

### Load Timing

The GDT file is loaded during `EfiSeek` constructor invocation:

1. **Architecture determined** at [EfiSeekAnalyzer.java:99-111]()
2. **Filename passed to constructor** at [EfiSeekAnalyzer.java:122]()
3. **Types loaded** within `EfiSeek` constructor (implementation in `EfiSeek` class)

### Type Application Points

Once loaded, the type definitions are applied at multiple points:

| Analysis Method | Type Usage | Purpose |
|----------------|-----------|---------|
| `findGuids()` | `EFI_GUID` | Structure layout for identifying 16-byte GUID patterns |
| `defineUefiFunctions()` | Function signatures | Apply correct parameter types and return values to UEFI API calls |
| `forwardSystemTable()` | `EFI_SYSTEM_TABLE`, `EFI_BOOT_SERVICES` | Track structure field accesses and dereferences |
| Protocol analysis | Protocol interface structures | Define memory layouts for located/installed protocols |

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:99-138]()

---

## Type Definition Source and Maintenance

### Archive Origins

The GDT archives in efiSeek are derived from the Behemoth project, which provides comprehensive UEFI type definitions based on:

- Official UEFI specification documents
- EDK II (EFI Development Kit) header files
- Vendor-specific UEFI extensions

### Architecture Differences

The separate x86 and x64 archives account for:

| Difference | Impact | Example |
|-----------|--------|---------|
| Pointer size | 4 bytes vs 8 bytes | `EFI_PHYSICAL_ADDRESS` size |
| Structure alignment | Different padding requirements | Structure member offsets |
| Calling conventions | Register usage differences | Function pointer types |
| Address width | 32-bit vs 64-bit addressing | Memory references, handles |

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:101-111]()

---

## Error Handling

If the PE file's machine type doesn't match known architectures, analysis is aborted:

```mermaid
graph LR
    Switch["switch(machine)"]
    AMD64["case IMAGE_FILE_MACHINE_AMD64"]
    I386["case IMAGE_FILE_MACHINE_I386"]
    Default["default"]
    Error["Msg.error()<br/>'Unknown arch'"]
    ReturnFalse["return false"]
    Continue["Continue analysis"]
    
    Switch --> AMD64
    Switch --> I386
    Switch --> Default
    AMD64 --> Continue
    I386 --> Continue
    Default --> Error
    Error --> ReturnFalse
```

The error is logged at [EfiSeekAnalyzer.java:109]() with message "Unknown arch", and the `added()` method returns `false` at [EfiSeekAnalyzer.java:110](), preventing further analysis.

This ensures that efiSeek only processes firmware binaries for which it has appropriate type definitions, avoiding type size mismatches and incorrect structure layouts.

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:108-111]()

---

## Relationship to Other Components

The GDT archives work in conjunction with other efiSeek data resources:

```mermaid
graph TB
    GDT["GDT Archives<br/>Behemotx32.gdt / Behemotx64.gdt"]
    GuidDB["GUID Database<br/>guids-db.ini"]
    
    subgraph "Type Information"
        StructDef["Structure Definitions"]
        FieldLayout["Field Layouts & Offsets"]
        FuncSig["Function Signatures"]
    end
    
    subgraph "GUID Information"
        GuidName["GUID to Name Mapping"]
        GuidDesc["Protocol Descriptions"]
        GuidCat["SMI Handler Categorization"]
    end
    
    GDT --> StructDef
    GDT --> FieldLayout
    GDT --> FuncSig
    
    GuidDB --> GuidName
    GuidDB --> GuidDesc
    GuidDB --> GuidCat
    
    StructDef --> Analysis["Analysis Engine"]
    FieldLayout --> Analysis
    FuncSig --> Analysis
    GuidName --> Analysis
    GuidDesc --> Analysis
    GuidCat --> Analysis
```

**Complementary Roles:**

- **GDT Archives**: Provide *structural* information (field types, sizes, offsets)
- **GUID Database**: Provides *semantic* information (what GUIDs identify which protocols)

Together, they enable efiSeek to both:
1. Correctly parse binary structures (via GDT types)
2. Identify what those structures represent (via GUID database)

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:99-122]()

---

# Page: GUID Database

# GUID Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/guids-db.ini](data/guids-db.ini)
- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)

</details>



The GUID Database (`guids-db.ini`) is a knowledge base that maps 128-bit UEFI protocol GUIDs to human-readable protocol names and enables semantic identification of SMI handlers. This database allows efiSeek to automatically recognize known protocols during memory scanning and categorize firmware modules by their SMI handler types. For information about how GUIDs are represented in code, see [Guid - GUID Representation](#4.3). For details on how this database is used during protocol analysis, see [Protocol Analysis](#3.2.2).

---

## File Format and Structure

The `guids-db.ini` file uses an INI-style format with vendor-specific sections and key-value protocol definitions. The file is located at `data/guids-db.ini` within the efiSeek module directory and is loaded during analyzer initialization.

### Format Specification

```
[VENDOR_SECTION]
PROTOCOL_NAME = {GUID-STRING}
```

| Component | Description | Example |
|-----------|-------------|---------|
| **Vendor Section** | Categorization header for protocol groups | `[EDK]`, `[AMI]`, `[INTEL]` |
| **Protocol Name** | Unique identifier for the UEFI protocol | `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` |
| **GUID String** | 128-bit GUID in canonical format | `{18A3C6DC-5EEA-48C8-A1C1-B53389F98999}` |

### Supported Vendor Sections

The parser recognizes and skips the following vendor category headers:

- `[EDK]` - EDK/EDK2 standard protocols
- `[AMI]` - American Megatrends Inc. protocols
- `[Apple]` - Apple-specific protocols
- `[INTEL]` - Intel-specific protocols
- `[INSYDE]` - Insyde Software protocols
- `[ACER]` - Acer-specific protocols
- `[AMI+]` - Extended AMI protocols
- `[PHOENIX]` - Phoenix Technologies protocols
- `[NEW]` - Newly discovered protocols

**Sources:** [src/main/java/efiSeek/EfiSeek.java:98-132]()

---

## Database Loading and Parsing

### Initialization Sequence

```mermaid
flowchart TB
    Constructor["EfiSeek Constructor<br/>(line 76)"]
    GetPath["Get guids-db.ini Path<br/>(line 98-103)"]
    Parse["parseGuidsBase()<br/>(line 104)"]
    ReadFile["Files.readString()<br/>(line 111)"]
    Split["Split by Delimiters<br/>(line 116-118)"]
    PopulateMap["Populate HashMap<br/>(line 119-131)"]
    
    Constructor --> GetPath
    GetPath --> Parse
    Parse --> ReadFile
    ReadFile --> Split
    Split --> PopulateMap
    
    PopulateMap --> GuidMap["guids HashMap<br/>Key: GUID string<br/>Value: Protocol name"]
```

**Diagram: GUID Database Loading Process**

### Parsing Algorithm

The `parseGuidsBase()` method implements a multi-pass parser that extracts protocol definitions while filtering vendor section headers.

#### Delimiter Configuration

The parser splits the file content using the following delimiter pattern:
```
[ {}=\n\r\t]+
```

This pattern matches:
- Whitespace (spaces, tabs)
- Curly braces `{}`
- Equals signs `=`
- Newlines (`\n`, `\r`)

#### Filtering Logic

```mermaid
flowchart LR
    Token["Token Array<br/>(tempGuids)"]
    Check{"Is Vendor<br/>Section?"}
    Skip["Skip Section<br/>Header (j++)"]
    Store["Store in HashMap<br/>guids.put(guid, name)"]
    
    Token --> Check
    Check -->|Yes| Skip
    Check -->|No| Store
    Skip --> Token
    Store --> Token
```

**Diagram: Token Processing Flow**

The parser iterates through tokens in pairs (protocol name, GUID) and skips vendor section headers by incrementing the loop counter when detected.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:108-132]()

---

## GUID Matching During Memory Scanning

### Scan and Match Process

The `findGuids()` method performs byte-level memory scanning to locate GUID patterns and matches them against the loaded database.

```mermaid
flowchart TB
    Start["Memory Range<br/>min to max address"]
    Scan["4-byte Aligned Scan<br/>(line 138)"]
    Read["Read 16-byte Sequence<br/>(line 139-144)"]
    Convert["Convert to Guid Object<br/>(line 145)"]
    Filter{"Null GUID?<br/>00000000-..."}
    Lookup{"In Database?<br/>guids.containsKey()"}
    Categorize["Categorize by<br/>Protocol Name"]
    Define["Define EFI_GUID Data<br/>(line 207-209)"]
    Next["Next Address<br/>(addr + 4)"]
    
    Start --> Scan
    Scan --> Read
    Read --> Convert
    Convert --> Filter
    Filter -->|Yes| Next
    Filter -->|No| Lookup
    Lookup -->|No| Next
    Lookup -->|Yes| Categorize
    Categorize --> Define
    Define --> Next
    Next --> Scan
```

**Diagram: Memory Scanning and GUID Identification Pipeline**

### Matching Implementation

| Step | Operation | Code Reference |
|------|-----------|----------------|
| **1. Read Bytes** | Extract 16 bytes from memory at 4-byte alignment | [line 139-144]() |
| **2. Convert** | Create `Guid` object from raw bytes | [line 145]() |
| **3. Filter Null** | Skip all-zero GUIDs | [line 146-148]() |
| **4. Database Lookup** | Check `guids.containsKey(strGuid)` | [line 149]() |
| **5. Retrieve Name** | Get protocol name via `guids.get(strGuid)` | [line 150]() |
| **6. Define Data** | Apply `EFI_GUID` type with name label | [line 207-209]() |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:134-214]()

---

## SMI Handler Categorization

### Protocol-to-Handler Mapping

The database enables automatic categorization of SMI handlers through protocol GUID recognition. When a known SMI-related protocol GUID is found, efiSeek records the handler type in JSON metadata.

```mermaid
graph TB
    subgraph "Hardware SMI Protocols"
        GPI["EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID"]
        ICHN["EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID"]
        IOTrap["EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID"]
        Timer["EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID"]
        Power["EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID"]
        SX["EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID"]
        USB["EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID"]
    end
    
    subgraph "Software SMI Protocols"
        SwSmi["EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID"]
    end
    
    subgraph "JSON Metadata Objects"
        HwSmiObj["hwSmi JSONObject"]
        SwSmiObj["swSmi JSONObject"]
    end
    
    GPI --> HwSmiObj
    ICHN --> HwSmiObj
    IOTrap --> HwSmiObj
    Timer --> HwSmiObj
    Power --> HwSmiObj
    SX --> HwSmiObj
    USB --> HwSmiObj
    
    SwSmi --> SwSmiObj
```

**Diagram: SMI Protocol GUID to Metadata Mapping**

### Categorization Switch Statement

The `findGuids()` method contains a switch statement that maps recognized protocol names to handler categories:

| Protocol GUID | Handler Type | JSON Key | Lines |
|---------------|--------------|----------|-------|
| `EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `gpiHandler` | [152-154]() |
| `EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `ichnHandler` | [155-157]() |
| `EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `ioTrapHandler` | [158-160]() |
| `EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `periodicTimerHandler` | [161-163]() |
| `EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `pwrButtonHandler` | [164-166]() |
| `EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `sxHandler` | [167-169]() |
| `EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `usbHandler` | [170-172]() |
| `EFI_SMM_STANDBY_BUTTON_DISPATCH2_PROTOCOL_GUID` | Hardware SMI | `standbyButtonHandler` | [173-175]() |
| `PCH_TCO_SMI_DISPATCH_PROTOCOL_GUID` | Hardware SMI | `pchTcoHandler` | [176-178]() |
| `PCH_PCIE_SMI_DISPATCH_PROTOCOL_GUID` | Hardware SMI | `pchPcieHandler` | [179-181]() |
| `PCH_ACPI_SMI_DISPATCH_PROTOCOL_GUID` | Hardware SMI | `pchAcpiHandler` | [182-184]() |
| `PCH_GPIO_UNLOCK_SMI_DISPATCH_PROTOCOL_GUID` | Hardware SMI | `pchGpioUnlockHandler` | [185-187]() |
| `PCH_SMI_DISPATCH_PROTOCOL_GUID` | Hardware SMI | `pchHandler` | [188-190]() |
| `PCH_ESPI_SMI_DISPATCH_PROTOCOL_GUID` | Hardware SMI | `pchEspiHandler` | [191-193]() |
| `EFI_ACPI_EN_DISPATCH_PROTOCOL_GUID` | Hardware SMI | `acpiEnHandler` | [194-196]() |
| `EFI_ACPI_DIS_DISPATCH_PROTOCOL_GUID` | Hardware SMI | `acpiDisHandler` | [197-199]() |
| `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` | Software SMI | `swSmiHandler` | [200-202]() |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:151-205]()

---

## Usage Throughout Analysis

### Database Access Points

The GUID database is consulted at multiple stages during UEFI analysis to provide semantic context:

```mermaid
flowchart TB
    Database[("guids HashMap<br/>(line 59)")]
    
    FindGuids["findGuids()<br/>Memory Scanning<br/>(line 134)"]
    LocateProto["locateProtocol()<br/>Protocol Location<br/>(line 247)"]
    InstallProto["installProtocol()<br/>Protocol Installation<br/>(line 292)"]
    ChildSmi["childIterReg()<br/>Child SMI Registration<br/>(line 437)"]
    
    Database --> FindGuids
    Database --> LocateProto
    Database --> InstallProto
    Database --> ChildSmi
    
    FindGuids --> DefineData["Define EFI_GUID Data<br/>with Protocol Name"]
    LocateProto --> GetType["Get Protocol Interface Type<br/>(line 261-263)"]
    InstallProto --> GetName["Get Interface Name<br/>(line 316-318)"]
    ChildSmi --> GetProtName["Get Protocol Name<br/>(line 463-465)"]
```

**Diagram: GUID Database Usage Across Analysis Methods**

### Protocol Name Resolution

#### In `locateProtocol()`

When analyzing `EFI_LOCATE_PROTOCOL` calls, the database provides protocol interface types:

1. Extract GUID from Pcode parameter ([line 254]())
2. Check if GUID exists in database ([line 260]())
3. Convert GUID name to protocol name via `guidNameToProtocolName()` ([line 242-245]())
4. Look up protocol structure type: `/behemot.h/{PROTOCOL_NAME} *` ([line 261-263]())

#### In `installProtocol()`

When analyzing `EFI_INSTALL_PROTOCOL_INTERFACE` calls:

1. Extract GUID from Pcode parameter ([line 310]())
2. Check if GUID exists in database ([line 316]())
3. Get interface name for variable naming ([line 317]())
4. Define interface structure with name ([line 329-337]())

#### In `childIterReg()`

When analyzing child SMI registrations:

1. Extract GUID from registration call ([line 459]())
2. Check if GUID exists in database ([line 463]())
3. Get protocol name for metadata ([line 464]())
4. Store name in JSON metadata ([line 471]())

**Sources:** [src/main/java/efiSeek/EfiSeek.java:247-290](), [src/main/java/efiSeek/EfiSeek.java:292-351](), [src/main/java/efiSeek/EfiSeek.java:437-483]()

---

## Protocol Name Transformation

### GUID Name to Protocol Name Conversion

The `guidNameToProtocolName()` helper method strips the `_GUID` suffix from protocol GUID names to derive the corresponding protocol structure name.

**Transformation:**
```
EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID  →  EFI_SMM_SW_DISPATCH2_PROTOCOL
```

**Implementation:**
```java
private String guidNameToProtocolName(String name) {
    String protName = name.substring(0, name.length() - 5);
    return protName;
}
```

This transformation enables automatic lookup of protocol structure definitions in the GDT type archives, where structures are named without the `_GUID` suffix.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:242-245]()

---

## Database Schema

### In-Memory Representation

The parsed database is stored in a `HashMap<String, String>` with the following schema:

```mermaid
classDiagram
    class HashMap_guids {
        +String key: GUID string
        +String value: Protocol name
    }
    
    class Entry {
        +String guid
        +String protocolName
    }
    
    HashMap_guids --> Entry : contains
    
    note for HashMap_guids "Field: guids (line 59)<br/>Initialized: parseGuidsBase()<br/>Accessed: findGuids(), locateProtocol(),<br/>installProtocol(), childIterReg()"
```

**Diagram: GUID Database Schema**

| Field | Type | Key | Value | Example Key | Example Value |
|-------|------|-----|-------|-------------|---------------|
| `guids` | `HashMap<String, String>` | GUID string | Protocol name | `18A3C6DC-5EEA-48C8-A1C1-B53389F98999` | `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:59]()

---

## Extending the Database

### Adding New Protocol Definitions

To add support for additional UEFI protocols:

1. **Identify the GUID:** Obtain the 128-bit GUID for the protocol from UEFI specifications or firmware analysis
2. **Choose a vendor section:** Add the entry under the appropriate vendor category (`[EDK]`, `[AMI]`, etc.) or create `[NEW]`
3. **Format the entry:** Use the syntax `PROTOCOL_NAME = {GUID-STRING}`
4. **Update categorization:** If the protocol represents an SMI handler, add a case to the switch statement in `findGuids()` ([line 151-205]())
5. **Add structure definition:** Ensure the corresponding structure exists in the GDT type archives (see [GDT Type Definition Archives](#6.1))

### Example Addition

```ini
[NEW]
EFI_CUSTOM_SMI_DISPATCH_PROTOCOL_GUID = {12345678-1234-1234-1234-123456789012}
```

Then in `findGuids()` switch statement:
```java
case ("EFI_CUSTOM_SMI_DISPATCH_PROTOCOL_GUID"):
    this.hwSmi.put("customHandler", true);
    break;
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:98-132](), [src/main/java/efiSeek/EfiSeek.java:151-205]()

---

## Error Handling

### Missing Database File

If `guids-db.ini` cannot be located, the analyzer logs an error and continues with an empty GUID database:

- **Exception:** `FileNotFoundException` caught at [line 100-103]()
- **Effect:** No protocol names will be resolved, but analysis continues
- **Logging:** "error open guids-db.ini" via `Msg.error()`

### File Read Errors

If the database file cannot be read:

- **Exception:** `IOException` caught at [line 112-115]()
- **Effect:** Empty GUID database
- **Logging:** "Problem with path to guid-db file" via `Msg.error()`

**Sources:** [src/main/java/efiSeek/EfiSeek.java:97-106](), [src/main/java/efiSeek/EfiSeek.java:108-115]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



This page provides information for developers who want to modify, extend, or contribute to efiSeek. It covers development environment setup, build processes, project organization, development workflows, and contribution guidelines. For detailed build configuration, see [Build System](#7.1). For source code organization, see [Project Structure](#7.2).

This guide assumes familiarity with Java development, Ghidra's extension architecture, and basic UEFI firmware concepts. For an introduction to UEFI analysis, see [UEFI and Firmware Analysis Concepts](#1.2).

---

## Prerequisites

### Required Software

| Component | Version | Purpose |
|-----------|---------|---------|
| **Java Development Kit** | 11 or later | Ghidra's runtime requirement |
| **Ghidra** | 10.0 or later | Target platform for extension |
| **Gradle** | 7.4.2 | Build system (via Gradle Wrapper) |
| **Git** | Any recent version | Version control |

### Environment Configuration

efiSeek requires the `GHIDRA_INSTALL_DIR` environment variable to locate the Ghidra installation during build:

```bash
export GHIDRA_INSTALL_DIR=/path/to/ghidra_10.x
```

Alternatively, this can be specified as a Gradle project property [build.gradle:4-24]().

**Sources:** [build.gradle:1-32]()

---

## Development Environment Setup

### Cloning the Repository

```bash
git clone https://github.com/DSecurity/efiSeek.git
cd efiSeek
```

### IDE Configuration

The project includes Gradle build integration and can be imported into any Java IDE supporting Gradle projects. Common configurations:

**Eclipse:**
- Import as "Existing Gradle Project"
- Gradle integration automatically configures classpath with Ghidra dependencies

**IntelliJ IDEA:**
- Open `build.gradle` as a project
- IDE detects Gradle configuration and resolves dependencies

**Visual Studio Code:**
- Install Java Extension Pack and Gradle for Java
- Open project folder; Gradle tasks appear in sidebar

**Sources:** [.gitignore:1-9]()

---

## Development Workflow

```mermaid
flowchart TB
    subgraph "Development Cycle"
        Clone["Clone Repository"]
        Setup["Set GHIDRA_INSTALL_DIR"]
        ModifyCode["Modify Source Code"]
        Build["gradle buildExtension"]
        Test["Test in Ghidra"]
        Debug["Debug Issues"]
        Commit["Commit Changes"]
    end
    
    subgraph "Build Outputs"
        DistZip["dist/*.zip<br/>Extension Package"]
        BuildDir["build/<br/>Compiled Classes"]
        LibDir["lib/<br/>Dependencies"]
    end
    
    subgraph "Ghidra Integration"
        Install["Install Extension<br/>in Ghidra"]
        Analyze["Run Analysis<br/>on Test Firmware"]
        Verify["Verify Results"]
    end
    
    Clone --> Setup
    Setup --> ModifyCode
    ModifyCode --> Build
    Build --> DistZip
    Build --> BuildDir
    Build --> LibDir
    DistZip --> Install
    Install --> Test
    Test --> Analyze
    Analyze --> Verify
    Verify -->|Issues Found| Debug
    Debug --> ModifyCode
    Verify -->|Success| Commit
    Commit -->|Continue Development| ModifyCode
```

**Title:** Iterative Development and Testing Workflow

### Build and Test Cycle

1. **Make Code Changes:** Edit source files in `src/main/java/efiSeek/`
2. **Build Extension:** Run `gradle buildExtension` to compile and package
3. **Install in Ghidra:** Use Ghidra's "Install Extensions" dialog to install the generated ZIP from `dist/`
4. **Test Analysis:** Open a UEFI PE binary and run the analyzer
5. **Verify Results:** Check function definitions, metadata, and console output
6. **Iterate:** Fix issues and rebuild

**Sources:** [build.gradle:1-55]()

---

## Code Architecture for Developers

### Source File Organization

```mermaid
graph TB
    subgraph "src/main/java/efiSeek/"
        Analyzer["EfiSeekAnalyzer.java<br/>Ghidra Plugin Entry"]
        Engine["EfiSeek.java<br/>Core Analysis Engine"]
        Utils["EfiUtils.java<br/>Ghidra API Wrapper"]
        ParamFwd["FuncParamForwarding.java<br/>Parameter Tracing"]
        Varnode["VarnodeConverter.java<br/>Pcode Analysis"]
        GuidClass["Guid.java<br/>GUID Representation"]
    end
    
    subgraph "ghidra_scripts/"
        Transfer["TransferEfiFilesToProject.java<br/>Headless Automation"]
    end
    
    subgraph "data/"
        GDT32["Behemoth32.gdt<br/>x86 Type Definitions"]
        GDT64["Behemoth64.gdt<br/>x64 Type Definitions"]
        GuidDB["guids-db.ini<br/>Known GUIDs"]
    end
    
    subgraph "build/"
        Classes["classes/<br/>Compiled .class Files"]
        Resources["resources/<br/>Packaged Data Files"]
    end
    
    Analyzer -.->|instantiates| Engine
    Engine -.->|extends| Utils
    Engine -.->|uses| ParamFwd
    Engine -.->|uses| Varnode
    Engine -.->|uses| GuidClass
    Engine -.->|reads| GuidDB
    Engine -.->|loads| GDT32
    Engine -.->|loads| GDT64
    
    Transfer -.->|reads metadata from| Engine
    
    Analyzer -->|compiles to| Classes
    Engine -->|compiles to| Classes
    Utils -->|compiles to| Classes
    ParamFwd -->|compiles to| Classes
    Varnode -->|compiles to| Classes
    GuidClass -->|compiles to| Classes
    Transfer -->|copied to| Resources
    GuidDB -->|copied to| Resources
    GDT32 -->|copied to| Resources
    GDT64 -->|copied to| Resources
```

**Title:** Source Code to Build Artifact Mapping

### Component Development Guidelines

**EfiSeekAnalyzer - Plugin Entry Point**
- **File:** `src/main/java/efiSeek/EfiSeekAnalyzer.java`
- **Extends:** `ghidra.app.services.AbstractAnalyzer`
- **Key Methods:**
  - `canAnalyze(Program program)`: Validates PE format and UEFI subsystem codes
  - `added(Program program, ...)`: Main entry point that orchestrates analysis
- **Development Notes:**
  - Modify PE validation logic in `canAnalyze()` to support additional binary formats
  - Add new analysis passes by calling additional methods from `EfiSeek` in `added()`

**EfiSeek - Core Engine**
- **File:** `src/main/java/efiSeek/EfiSeek.java`
- **Extends:** `EfiUtils`
- **Key Methods:**
  - `findGuids()`: GUID discovery in memory
  - `defineUefiFunctions()`: Function signature application
  - `locateProtocol()`, `installProtocol()`, `smiChildDispatch()`: Protocol analysis
  - `createMeta()`: Metadata consolidation
- **Development Notes:**
  - Add new UEFI API detection by creating methods similar to `locateProtocol()`
  - Extend metadata schema by modifying `createMeta()` and the JSON structure
  - Add new SMI categories by modifying GUID categorization in `findGuids()`

**EfiUtils - Utility Layer**
- **File:** `src/main/java/efiSeek/EfiUtils.java`
- **Extends:** `ghidra.program.flatapi.FlatProgramAPI`
- **Key Methods:**
  - `defineData()`: Create typed data structures
  - `defineVar()`: Define function parameters/locals
  - `createFunctionFormDifinition()`: Apply function signatures
  - `getEntryPoint()`: Locate program entry
- **Development Notes:**
  - Add new Ghidra API abstractions here to simplify repetitive operations
  - Keep methods generic and reusable across different analysis contexts

**FuncParamForwarding - Parameter Tracking**
- **File:** `src/main/java/efiSeek/FuncParamForwarding.java`
- **Purpose:** Traces parameter values through call graphs
- **Development Notes:**
  - Extend tracking logic to handle additional parameter types
  - Modify `forwarding()` to support interprocedural data flow patterns

**VarnodeConverter - Pcode Analysis**
- **File:** `src/main/java/efiSeek/VarnodeConverter.java`
- **Purpose:** Converts Ghidra Varnodes to structured representations
- **Development Notes:**
  - Add support for additional Pcode operation types
  - Enhance offset tracking for complex data structure accesses

**Sources:** Based on system architecture diagrams and component descriptions from pages 3.x

---

## Build System Overview

The project uses Gradle with Ghidra's `buildExtension.gradle` script. The build process:

```mermaid
flowchart LR
    subgraph "Build Inputs"
        JavaSrc["Java Source Files<br/>src/main/java/"]
        DataFiles["Data Resources<br/>data/"]
        Scripts["Ghidra Scripts<br/>ghidra_scripts/"]
        BuildGradle["build.gradle<br/>Build Configuration"]
    end
    
    subgraph "Gradle Tasks"
        CopyDeps["copyToLib<br/>Fetch org.json:json"]
        ProcessRes["processResources<br/>Copy data files"]
        CompileJava["compileJava<br/>Compile source"]
        BuildExt["buildExtension<br/>Package ZIP"]
    end
    
    subgraph "Build Outputs"
        Lib["lib/<br/>json-20200518.jar"]
        Classes["build/classes/<br/>Compiled .class"]
        DistZip["dist/ghidra_*.zip<br/>Extension Package"]
    end
    
    BuildGradle --> CopyDeps
    CopyDeps --> Lib
    
    JavaSrc --> CompileJava
    CompileJava --> Classes
    
    DataFiles --> ProcessRes
    Scripts --> ProcessRes
    ProcessRes -.->|depends on| CopyDeps
    
    Classes --> BuildExt
    Lib --> BuildExt
    ProcessRes --> BuildExt
    BuildExt --> DistZip
```

**Title:** Gradle Build Process Flow

### Key Build Files

| File | Purpose |
|------|---------|
| `build.gradle` | Main build configuration, dependency declaration, custom tasks |
| `gradle.properties` | Project properties (optional) |
| `gradle/wrapper/gradle-wrapper.properties` | Gradle wrapper version specification |
| `gradlew` / `gradlew.bat` | Gradle wrapper executables |

### Common Build Commands

```bash
# Full build (clean + compile + package)
./gradlew buildExtension

# Clean build outputs
./gradlew clean

# Only compile without packaging
./gradlew compileJava

# Copy dependencies to lib/
./gradlew copyToLib
```

For detailed build configuration, see [Build System](#7.1).

**Sources:** [build.gradle:1-55](), [gradle/wrapper/gradle-wrapper.properties:1-6]()

---

## Dependency Management

### External Dependencies

The project has one external dependency managed through Gradle:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `org.json:json` | 20200518 | JSON parsing and generation for metadata storage |

This dependency is declared in [build.gradle:45-48]() and automatically downloaded during the `copyToLib` task.

### Ghidra Dependencies

Ghidra's `buildExtension.gradle` automatically provides classpath access to:
- Ghidra core APIs (`ghidra.program`, `ghidra.app`, etc.)
- Ghidra framework libraries
- Ghidra utility classes

These do not need explicit declaration in `build.gradle`.

**Sources:** [build.gradle:37-53]()

---

## Testing and Debugging

### Manual Testing Workflow

```mermaid
flowchart TB
    subgraph "Test Preparation"
        BuildExt["Build Extension<br/>gradle buildExtension"]
        GetFirmware["Obtain UEFI Firmware<br/>PE Binary"]
        InstallExt["Install Extension<br/>via Ghidra UI"]
    end
    
    subgraph "Test Execution"
        OpenGhidra["Launch Ghidra"]
        CreateProject["Create/Open Project"]
        ImportBinary["Import UEFI Binary"]
        RunAnalyzer["Run Auto-Analysis<br/>Enable efiSeek"]
    end
    
    subgraph "Verification"
        CheckFunctions["Verify Function<br/>Definitions"]
        CheckMeta["Check metaBlock<br/>JSON Contents"]
        CheckConsole["Review Console Output"]
        CheckLabels["Verify GUID Labels"]
    end
    
    subgraph "Debugging"
        EnableDebug["Enable Java Debugger<br/>JDWP in Ghidra"]
        SetBreakpoints["Set Breakpoints<br/>in IDE"]
        StepThrough["Step Through Code"]
    end
    
    BuildExt --> GetFirmware
    GetFirmware --> InstallExt
    InstallExt --> OpenGhidra
    OpenGhidra --> CreateProject
    CreateProject --> ImportBinary
    ImportBinary --> RunAnalyzer
    
    RunAnalyzer --> CheckFunctions
    RunAnalyzer --> CheckMeta
    RunAnalyzer --> CheckConsole
    RunAnalyzer --> CheckLabels
    
    CheckFunctions -->|Issues Found| EnableDebug
    CheckMeta -->|Issues Found| EnableDebug
    CheckConsole -->|Issues Found| EnableDebug
    
    EnableDebug --> SetBreakpoints
    SetBreakpoints --> StepThrough
    StepThrough --> RunAnalyzer
```

**Title:** Testing and Debugging Workflow

### Debugging in Ghidra

To debug efiSeek during analysis:

1. **Enable Debug Mode:** Launch Ghidra with JDWP enabled:
   ```bash
   export VMARGS="-agentlib:jdwp=transport=dt_socket,server=y,suspend=y,address=5005"
   ghidraRun
   ```

2. **Attach Debugger:** Configure IDE to attach to `localhost:5005`

3. **Set Breakpoints:** Place breakpoints in:
   - `EfiSeekAnalyzer.added()`: Main entry point
   - `EfiSeek.findGuids()`: GUID discovery
   - `EfiSeek.locateProtocol()`: Protocol analysis
   - `FuncParamForwarding.forward()`: Parameter tracing

4. **Step Through:** Execute analysis and observe variable states

### Console Output Analysis

efiSeek prints diagnostic information to Ghidra's console during execution. Key messages include:
- GUID discovery: Lists found GUIDs and their categories
- Protocol analysis: Reports LOCATE_PROTOCOL and INSTALL_PROTOCOL calls
- Metadata creation: Confirms JSON serialization to metaBlock

**Sources:** Based on development practices and Ghidra extension debugging patterns

---

## Contributing Guidelines

### Code Style

- **Indentation:** 4 spaces (no tabs)
- **Naming Conventions:**
  - Classes: `PascalCase` (e.g., `EfiSeekAnalyzer`)
  - Methods: `camelCase` (e.g., `findGuids`)
  - Constants: `UPPER_SNAKE_CASE` (e.g., `META_BLOCK_NAME`)
- **Documentation:** JavaDoc comments for public methods and classes

### Adding New Analysis Features

When extending analysis capabilities:

1. **Identify Target Construct:** Determine which UEFI API or pattern to detect
2. **Create Analysis Method:** Add method in `EfiSeek.java` following existing patterns
3. **Update Metadata Schema:** Extend JSON structure in `createMeta()` if storing results
4. **Update GUID Database:** Add relevant GUIDs to `data/guids-db.ini` if needed
5. **Test Thoroughly:** Verify with multiple firmware samples

### Modifying the Build

Changes to build configuration require:
- Testing with clean build: `./gradlew clean buildExtension`
- Verifying extension installation in Ghidra
- Ensuring cross-platform compatibility (Windows, Linux, macOS)

### Version Control Practices

The project uses Git with the following conventions:

**Ignored Paths** ([.gitignore:1-9]()):
- `.gradle/`: Gradle cache
- `build/`: Build outputs
- `dist/`: Distribution packages
- `lib/`: Downloaded dependencies
- IDE configuration files (`.idea/`, `.settings/`, `.project`, `.classpath`)

**Commit Guidelines:**
- Clear, descriptive commit messages
- Atomic commits (one logical change per commit)
- Reference issue numbers when applicable

**Sources:** [.gitignore:1-9]()

---

## Project Structure

The efiSeek project follows Ghidra's extension layout conventions:

```
efiSeek/
├── build.gradle              # Build configuration
├── gradle/                   # Gradle wrapper files
├── gradlew                   # Gradle wrapper (Unix)
├── gradlew.bat              # Gradle wrapper (Windows)
├── src/
│   └── main/
│       └── java/
│           └── efiSeek/      # Java source files
├── data/                     # Data resources (GDT, GUID DB)
├── ghidra_scripts/          # Headless automation scripts
├── build/                    # Build outputs (generated)
├── dist/                     # Extension packages (generated)
└── lib/                      # Dependencies (generated)
```

For detailed organization and file descriptions, see [Project Structure](#7.2).

**Sources:** [build.gradle:1-55](), [.gitignore:1-9]()

---

## Next Steps

- **Build Configuration:** See [Build System](#7.1) for detailed Gradle configuration and custom tasks
- **File Organization:** See [Project Structure](#7.2) for complete source tree documentation
- **Architecture Details:** See [Core Components](#3) for detailed class documentation
- **Analysis Pipeline:** See [Analysis Pipeline](#2.1) for understanding the analysis flow

For installation and usage instructions, see [Getting Started](#1.1).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



## Purpose and Scope

This document describes efiSeek's Gradle-based build system, including configuration files, dependency management, custom tasks, and the build process for creating a Ghidra extension distribution. This covers the technical details of how the extension is compiled, packaged, and integrated with Ghidra's build infrastructure.

For information about the directory organization of source files and resources, see [Project Structure](#7.2). For installation instructions and running the built extension, see [Getting Started](#1.1).

## Build System Overview

efiSeek uses Gradle as its build automation tool, specifically configured to build a Ghidra extension. The build system integrates with Ghidra's extension build infrastructure and manages external dependencies required by the analyzer.

### Build System Components

```mermaid
graph TB
    subgraph "Gradle Build System"
        GradleWrapper["gradle-wrapper.properties<br/>Gradle 7.4.2"]
        BuildScript["build.gradle<br/>Main Build Configuration"]
    end
    
    subgraph "Ghidra Integration"
        GhidraInstallDir["GHIDRA_INSTALL_DIR<br/>Environment Variable/Property"]
        BuildExtension["buildExtension.gradle<br/>From Ghidra Installation"]
    end
    
    subgraph "Dependency Management"
        MavenCentral["mavenCentral()<br/>Repository"]
        JsonDep["org.json:json:20200518<br/>External Dependency"]
        ToCopyConfig["toCopy Configuration<br/>Custom Configuration"]
    end
    
    subgraph "Build Tasks"
        CopyToLib["copyToLib Task<br/>Copy Dependencies"]
        ProcessResources["processResources Task<br/>Standard Gradle Task"]
        BuildExtTask["buildExtension Task<br/>From Ghidra"]
    end
    
    subgraph "Build Outputs"
        LibDir["lib/<br/>Runtime Dependencies"]
        DistZip["dist/<br/>Extension Distribution ZIP"]
    end
    
    GradleWrapper --> BuildScript
    GhidraInstallDir --> BuildExtension
    BuildScript --> BuildExtension
    BuildScript --> MavenCentral
    MavenCentral --> JsonDep
    JsonDep --> ToCopyConfig
    ToCopyConfig --> CopyToLib
    CopyToLib --> LibDir
    ProcessResources --> CopyToLib
    BuildExtension --> BuildExtTask
    BuildExtTask --> DistZip
```

**Sources:** [build.gradle:1-55](), [gradle/wrapper/gradle-wrapper.properties:1-6]()

### Build System Architecture

| Component | File/Location | Purpose |
|-----------|---------------|---------|
| Gradle Wrapper | `gradle/wrapper/gradle-wrapper.properties` | Ensures consistent Gradle version (7.4.2) across environments |
| Build Script | `build.gradle` | Main build configuration defining dependencies, repositories, and custom tasks |
| Ghidra Build Script | `${GHIDRA_INSTALL_DIR}/support/buildExtension.gradle` | Ghidra-provided build logic for extension packaging |
| Dependencies | `lib/` directory | Runtime JAR files copied during build process |
| Distribution | `dist/` directory | Final extension ZIP file for installation |

**Sources:** [build.gradle:1-55](), [gradle/wrapper/gradle-wrapper.properties:1-6]()

## Gradle Wrapper Configuration

The Gradle Wrapper ensures that all developers and CI environments use the same Gradle version, eliminating "works on my machine" issues.

### Wrapper Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `distributionUrl` | `https://services.gradle.org/distributions/gradle-7.4.2-bin.zip` | Specifies Gradle 7.4.2 binary distribution |
| `distributionBase` | `GRADLE_USER_HOME` | Base directory for downloaded distributions |
| `distributionPath` | `wrapper/dists` | Subdirectory under base for distributions |
| `zipStoreBase` | `GRADLE_USER_HOME` | Base directory for distribution storage |
| `zipStorePath` | `wrapper/dists` | Subdirectory under base for storage |

The wrapper downloads and caches Gradle 7.4.2 in the user's Gradle home directory (`~/.gradle/wrapper/dists` on Unix-like systems).

**Sources:** [gradle/wrapper/gradle-wrapper.properties:1-6]()

## Build Configuration

### Ghidra Installation Directory Resolution

The build system requires the `GHIDRA_INSTALL_DIR` variable to locate Ghidra's build infrastructure. The resolution follows this precedence:

```mermaid
flowchart TD
    Start["Build Script Execution"]
    CheckEnv{"Environment Variable<br/>GHIDRA_INSTALL_DIR<br/>exists?"}
    UseEnv["ghidraInstallDir =<br/>System.env.GHIDRA_INSTALL_DIR"]
    CheckProp{"Gradle Property<br/>GHIDRA_INSTALL_DIR<br/>exists?"}
    UseProp["ghidraInstallDir =<br/>project.GHIDRA_INSTALL_DIR"]
    CheckSet{"ghidraInstallDir<br/>defined?"}
    ApplyScript["Apply buildExtension.gradle<br/>from Ghidra installation"]
    ThrowError["Throw GradleException:<br/>GHIDRA_INSTALL_DIR not defined"]
    
    Start --> CheckEnv
    CheckEnv -->|"Yes"| UseEnv
    CheckEnv -->|"No"| CheckProp
    CheckProp -->|"Yes"| UseProp
    CheckProp -->|"No"| CheckSet
    UseEnv --> CheckSet
    UseProp --> CheckSet
    CheckSet -->|"Yes"| ApplyScript
    CheckSet -->|"No"| ThrowError
```

**Sources:** [build.gradle:18-32]()

The build script checks for `GHIDRA_INSTALL_DIR` in two locations:

1. **Environment Variable** [build.gradle:20-22](): Checked first using `System.env.GHIDRA_INSTALL_DIR`
2. **Gradle Project Property** [build.gradle:23-25](): Checked second using `project.getProperty("GHIDRA_INSTALL_DIR")`

If neither is defined, the build fails with a `GradleException` [build.gradle:31]().

Once resolved, the build script applies Ghidra's extension build configuration [build.gradle:28]():
```groovy
apply from: new File(ghidraInstallDir).getCanonicalPath() + "/support/buildExtension.gradle"
```

**Sources:** [build.gradle:17-32]()

## Dependency Management

### Repository Configuration

The build uses Maven Central as the dependency repository [build.gradle:37-39]():

```groovy
repositories {
    mavenCentral()
}
```

**Sources:** [build.gradle:37-39]()

### Dependencies

efiSeek has one external runtime dependency on the JSON library:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `org.json:json` | 20200518 | JSON parsing and generation for metadata storage |

### Custom Configuration

The build defines a custom Gradle configuration named `toCopy` [build.gradle:41-43]() to identify dependencies that must be copied to the `lib/` directory for runtime access:

```groovy
configurations {
    toCopy
}
```

Dependencies are declared in both configurations [build.gradle:45-48]():
- `toCopy`: Marks dependency for copying
- `implementation`: Standard compile/runtime classpath

**Sources:** [build.gradle:41-48]()

### Dependency Copy Process

```mermaid
flowchart LR
    MavenCentral["mavenCentral()<br/>Repository"]
    JsonArtifact["org.json:json:20200518<br/>JAR Artifact"]
    ToCopyConfig["toCopy<br/>Configuration"]
    ImplConfig["implementation<br/>Configuration"]
    CopyTask["copyToLib Task<br/>(Type: Copy)"]
    LibDirectory["lib/ Directory<br/>Runtime JAR Files"]
    ProcessRes["processResources<br/>Task"]
    
    MavenCentral --> JsonArtifact
    JsonArtifact --> ToCopyConfig
    JsonArtifact --> ImplConfig
    ToCopyConfig --> CopyTask
    CopyTask --> LibDirectory
    ProcessRes --> CopyTask
    
    style CopyTask fill:#f9f9f9
    style ProcessRes fill:#f9f9f9
```

**Sources:** [build.gradle:37-55]()

## Custom Tasks

### copyToLib Task

The `copyToLib` task [build.gradle:50-53]() copies dependencies from the `toCopy` configuration to the `lib/` directory:

```groovy
task copyToLib(type: Copy) {
    from configurations.toCopy 
    into 'lib'
}
```

This task:
- Uses Gradle's `Copy` task type
- Sources files from `configurations.toCopy`
- Outputs to the `lib/` directory in the project root

**Sources:** [build.gradle:50-53]()

### Task Dependencies

The `processResources` task depends on `copyToLib` [build.gradle:55](), ensuring dependencies are copied before resources are processed:

```groovy
processResources.dependsOn copyToLib
```

This guarantees that JSON library JAR files are available in `lib/` when the extension is packaged.

**Sources:** [build.gradle:55]()

## Build Execution Flow

```mermaid
flowchart TD
    Start["gradle build"]
    ValidateGhidra["Validate GHIDRA_INSTALL_DIR<br/>(build.gradle:18-32)"]
    ApplyBuildExt["Apply buildExtension.gradle<br/>(build.gradle:28)"]
    ResolveDeps["Resolve Dependencies<br/>from mavenCentral()"]
    CopyToLib["Execute copyToLib Task<br/>(build.gradle:50-53)"]
    ProcessRes["Execute processResources<br/>(Depends on copyToLib)"]
    CompileJava["Compile Java Sources<br/>(From Ghidra build script)"]
    BuildExt["Build Extension ZIP<br/>(From Ghidra build script)"]
    OutputDist["Output to dist/<br/>Extension ZIP File"]
    
    Start --> ValidateGhidra
    ValidateGhidra --> ApplyBuildExt
    ApplyBuildExt --> ResolveDeps
    ResolveDeps --> CopyToLib
    CopyToLib --> ProcessRes
    ProcessRes --> CompileJava
    CompileJava --> BuildExt
    BuildExt --> OutputDist
```

**Sources:** [build.gradle:1-55]()

## Build Commands

### Standard Build

Build the extension with environment variable:
```bash
export GHIDRA_INSTALL_DIR=/path/to/ghidra
gradle build
```

Or with Gradle property:
```bash
gradle build -PGHIDRA_INSTALL_DIR=/path/to/ghidra
```

### Using Gradle Wrapper

The project includes Gradle Wrapper for consistent builds:
```bash
./gradlew build -PGHIDRA_INSTALL_DIR=/path/to/ghidra
```

On Windows:
```bash
gradlew.bat build -PGHIDRA_INSTALL_DIR=C:\path\to\ghidra
```

The wrapper automatically downloads Gradle 7.4.2 if not already cached [gradle/wrapper/gradle-wrapper.properties:3]().

**Sources:** [gradle/wrapper/gradle-wrapper.properties:1-6](), [build.gradle:1-16]()

### Common Tasks

| Command | Description |
|---------|-------------|
| `gradle build` | Full build: compile, copy dependencies, create distribution |
| `gradle clean` | Remove build outputs |
| `gradle copyToLib` | Copy dependencies to `lib/` directory only |
| `gradle buildExtension` | Create extension ZIP distribution |

**Sources:** [build.gradle:1-55]()

## Integration with Ghidra Build System

The build script applies Ghidra's `buildExtension.gradle` [build.gradle:28](), which provides:

- Extension packaging logic
- Proper directory structure for Ghidra extensions
- Manifest generation
- ZIP distribution creation
- Integration with Ghidra's plugin loading mechanism

The extension requires a Gradle version compatible with the Ghidra installation. Check `<GHIDRA_INSTALL_DIR>/Ghidra/application.properties` for the `application.gradle.version` property to ensure compatibility [build.gradle:13-15]().

**Sources:** [build.gradle:1-32]()

## Build Outputs

| Output | Location | Description |
|--------|----------|-------------|
| Compiled Classes | `build/classes/` | Java bytecode from source compilation |
| Dependencies | `lib/` | Runtime JAR files (org.json) |
| Extension ZIP | `dist/` | Installable Ghidra extension package |
| Build Cache | `build/` | Intermediate build artifacts |

The extension ZIP in `dist/` contains:
- Compiled analyzer classes
- Data resources (GDT files, GUID database)
- Runtime dependencies (lib/ directory)
- Extension metadata (extension.properties)

**Sources:** [build.gradle:1-55]()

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



This page documents the physical organization of the efiSeek repository, including directory layout, source code organization, resource files, and build artifacts. For information about the Gradle build configuration and dependency management, see [Build System](#7.1). For details on individual components and their functionality, see [Core Components](#3) and [Analysis Components](#4).

## Overview

The efiSeek project follows standard Ghidra extension conventions, organizing code into source directories, data resources into resource directories, and build outputs into managed artifact locations. The structure is designed to integrate with both Eclipse and IntelliJ IDEA development environments while maintaining compatibility with Ghidra's extension loading mechanism.

```mermaid
graph TB
    Root["efiSeek/<br/>(Repository Root)"]
    
    Root --> Src["src/<br/>(Source Code)"]
    Root --> Data["data/<br/>(Data Resources)"]
    Root --> Build["build/<br/>(Build Outputs)"]
    Root --> Dist["dist/<br/>(Distribution)"]
    Root --> Lib["lib/<br/>(Dependencies)"]
    Root --> Config["Configuration Files"]
    Root --> IDE["IDE Metadata"]
    
    Src --> Java["Java Source Files<br/>*.java"]
    
    Java --> Analyzer["EfiSeekAnalyzer.java<br/>(Plugin Entry)"]
    Java --> Engine["EfiSeek.java<br/>(Analysis Engine)"]
    Java --> Utils["EfiUtils.java<br/>(Utility Base)"]
    Java --> Param["FuncParamForwarding.java<br/>(Parameter Tracing)"]
    Java --> Varnode["VarnodeConverter.java<br/>(Pcode Analysis)"]
    Java --> GuidClass["Guid.java<br/>(GUID Representation)"]
    Java --> Script["TransferEfiFilesToProject.java<br/>(Headless Script)"]
    
    Data --> GDT["GDT Archives<br/>(Type Definitions)"]
    Data --> GuidDB["guids-db.ini<br/>(GUID Database)"]
    
    GDT --> GDT32["Behemotx32.gdt"]
    GDT --> GDT64["Behemotx64.gdt"]
    
    Config --> ExtProp["extension.properties"]
    Config --> Manifest["Module.manifest"]
    Config --> Gitignore[".gitignore"]
    
    IDE --> Eclipse[".settings/, .classpath, .project"]
    IDE --> IntelliJ[".idea/"]
    
    Build --> Classes["Compiled Classes"]
    Build --> Resources["Processed Resources"]
    
    Dist --> Zip["efiSeek.zip<br/>(Extension Package)"]
```

**Sources:** [extension.properties:1-6](), [.gitignore:1-9](), [Module.manifest:1]()

## Repository Root Contents

The repository root contains configuration files that define the extension's identity and build behavior:

| File | Purpose | Description |
|------|---------|-------------|
| `extension.properties` | Extension Metadata | Defines name, description, author, creation date, and version placeholder |
| `Module.manifest` | Ghidra Module Manifest | Empty manifest file required by Ghidra's extension loading system |
| `.gitignore` | Version Control Exclusions | Specifies build artifacts, IDE files, and dependencies to exclude from Git |
| `build.gradle` | Build Configuration | Gradle build script defining compilation, dependencies, and packaging (see [Build System](#7.1)) |
| `gradlew` / `gradlew.bat` | Gradle Wrapper | Platform-specific scripts for bootstrapping Gradle without system installation |

The `extension.properties` file uses a version placeholder `@extversion@` that is replaced during the build process:

```
name=efiSeek
description=Analyze UEFI firmware, find major struct and functions.
author=Jokiv
createdOn=07.04.2020
version=@extversion@
```

**Sources:** [extension.properties:1-6](), [.gitignore:1-9](), [Module.manifest:1]()

## Source Code Organization

The `src/` directory contains all Java source files for the extension. Source files are organized by functional responsibility rather than package structure:

```mermaid
graph LR
    subgraph "src/ Directory"
        subgraph "Core Classes"
            EfiSeekAnalyzer["EfiSeekAnalyzer.java<br/>(extends AbstractAnalyzer)"]
            EfiSeek["EfiSeek.java<br/>(extends EfiUtils)"]
            EfiUtils["EfiUtils.java<br/>(extends FlatProgramAPI)"]
        end
        
        subgraph "Analysis Helpers"
            FuncParamForwarding["FuncParamForwarding.java<br/>(Parameter Tracing)"]
            VarnodeConverter["VarnodeConverter.java<br/>(Pcode Conversion)"]
            Guid["Guid.java<br/>(GUID Utilities)"]
        end
        
        subgraph "Automation"
            TransferEfiFilesToProject["TransferEfiFilesToProject.java<br/>(extends HeadlessScript)"]
        end
    end
    
    EfiSeekAnalyzer --> EfiSeek
    EfiSeek --> EfiUtils
    EfiSeek --> FuncParamForwarding
    EfiSeek --> VarnodeConverter
    EfiSeek --> Guid
    FuncParamForwarding --> VarnodeConverter
```

### Class-to-File Mapping

| Class Name | File Path | Primary Responsibility |
|------------|-----------|------------------------|
| `EfiSeekAnalyzer` | `src/EfiSeekAnalyzer.java` | Ghidra plugin entry point, PE validation, analysis orchestration |
| `EfiSeek` | `src/EfiSeek.java` | Core UEFI analysis logic, GUID discovery, protocol detection |
| `EfiUtils` | `src/EfiUtils.java` | Ghidra API abstractions, utility methods |
| `FuncParamForwarding` | `src/FuncParamForwarding.java` | SystemTable parameter tracking through call graphs |
| `VarnodeConverter` | `src/VarnodeConverter.java` | Pcode Varnode interpretation and variable resolution |
| `Guid` | `src/Guid.java` | 128-bit GUID representation and conversion |
| `TransferEfiFilesToProject` | `src/TransferEfiFilesToProject.java` | Headless script for SMI module organization |

For detailed information on each class's functionality, see:
- [EfiSeekAnalyzer - Plugin Entry Point](#3.1)
- [EfiSeek - Analysis Engine](#3.2)
- [EfiUtils - Utility Layer](#3.3)
- [FuncParamForwarding - Parameter Tracking](#4.1)
- [VarnodeConverter - Pcode Analysis](#4.2)
- [Guid - GUID Representation](#4.3)
- [TransferEfiFilesToProject - SMI Module Sorter](#5.1)

**Sources:** Based on class architecture from high-level system diagrams

## Data Resources

The `data/` directory contains external knowledge bases that enable semantic UEFI analysis. These resources are packaged with the extension and loaded at runtime:

```mermaid
graph TB
    DataDir["data/<br/>(Resource Directory)"]
    
    DataDir --> TypeDefs["Type Definition Archives"]
    DataDir --> GuidDB["GUID Database"]
    
    TypeDefs --> x32["Behemotx32.gdt<br/>(x86 UEFI Structures)"]
    TypeDefs --> x64["Behemotx64.gdt<br/>(x64 UEFI Structures)"]
    
    GuidDB --> IniFile["guids-db.ini<br/>(Protocol GUID Mappings)"]
    
    x32 --> Structs32["EFI_SYSTEM_TABLE<br/>EFI_BOOT_SERVICES<br/>EFI_RUNTIME_SERVICES<br/>(32-bit layouts)"]
    
    x64 --> Structs64["EFI_SYSTEM_TABLE<br/>EFI_BOOT_SERVICES<br/>EFI_RUNTIME_SERVICES<br/>(64-bit layouts)"]
    
    IniFile --> Mappings["GUID -> Protocol Name<br/>GUID -> SMI Type<br/>GUID -> Description"]
```

### GDT Type Archives

| File | Architecture | Purpose |
|------|--------------|---------|
| `data/Behemotx32.gdt` | I386 (32-bit) | UEFI structure definitions for x86 firmware |
| `data/Behemotx64.gdt` | AMD64 (64-bit) | UEFI structure definitions for x64 firmware |

The appropriate GDT file is selected during analysis based on the target binary's architecture. See [GDT Type Definition Archives](#6.1) for detailed structure contents.

### GUID Database

| File | Format | Purpose |
|------|--------|---------|
| `data/guids-db.ini` | INI | Maps 128-bit GUIDs to protocol names and categorizes SMI handler types |

The database uses GUID string representations as keys (e.g., `{E5665C64-47FB-4471-A8C6-6F31A96D6B23}`) with protocol name values. See [GUID Database](#6.2) for database structure and usage.

**Sources:** Based on data resources from high-level system diagrams

## Build Artifacts

Build outputs are generated in the `build/` directory and excluded from version control. The directory structure mirrors standard Gradle conventions:

```mermaid
graph TB
    BuildDir["build/<br/>(Generated Directory)"]
    
    BuildDir --> Classes["classes/<br/>(Compiled Bytecode)"]
    BuildDir --> Resources["resources/<br/>(Processed Resources)"]
    BuildDir --> Libs["libs/<br/>(JAR Archives)"]
    BuildDir --> Tmp["tmp/<br/>(Temporary Files)"]
    
    Classes --> MainClasses["main/<br/>(Production Classes)"]
    
    Resources --> MainRes["main/<br/>(Copied Data Files)"]
    
    MainRes --> GDTCopy["Behemotx32.gdt<br/>Behemotx64.gdt"]
    MainRes --> GuidCopy["guids-db.ini"]
    
    Libs --> JAR["efiSeek.jar<br/>(Extension Archive)"]
```

### Build Directory Contents

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `build/classes/` | Compiled `.class` files | Java bytecode output from compilation |
| `build/resources/` | Copied data files | Processed copies of `data/` resources |
| `build/libs/` | JAR archives | Packaged extension library |
| `build/tmp/` | Intermediate files | Temporary build artifacts |

All `build/` contents are regenerated on each build and should never be committed to version control.

**Sources:** [.gitignore:6]()

## Distribution Directory

The `dist/` directory contains the final packaged extension ready for installation into Ghidra:

```mermaid
graph LR
    DistDir["dist/<br/>(Distribution)"]
    
    DistDir --> ExtZip["efiSeek.zip"]
    
    ExtZip --> Contents["ZIP Contents"]
    
    Contents --> JAR["efiSeek.jar"]
    Contents --> ExtProp["extension.properties"]
    Contents --> Manifest["Module.manifest"]
    Contents --> Data["data/<br/>(GDT + GUID DB)"]
```

The distribution ZIP file contains:
- `efiSeek.jar` - Compiled extension code
- `extension.properties` - Extension metadata (with version resolved)
- `Module.manifest` - Ghidra module manifest
- `data/` - Complete data resource directory

This structure matches Ghidra's expected extension format for installation via **File → Install Extensions**.

**Sources:** [.gitignore:7](), based on Ghidra extension conventions

## Dependencies Directory

The `lib/` directory is designated for external JAR dependencies. For efiSeek, all required dependencies are provided by Ghidra itself, so this directory typically remains empty or is populated only during development for IDE classpath resolution.

**Sources:** [.gitignore:8]()

## IDE Configuration Files

The repository supports both Eclipse and IntelliJ IDEA development environments. IDE-specific metadata is excluded from version control to prevent conflicts between developer environments:

### Eclipse Project Files

| File/Directory | Purpose |
|----------------|---------|
| `.classpath` | Eclipse classpath configuration |
| `.project` | Eclipse project metadata |
| `.settings/` | Eclipse workspace settings |

### IntelliJ IDEA Files

| Directory | Purpose |
|-----------|---------|
| `.idea/` | IntelliJ project configuration, code styles, run configurations |

All IDE files are generated locally and should not be committed. Developers can regenerate them using Gradle:

```bash
./gradlew eclipse  # Generate Eclipse files
./gradlew idea     # Generate IntelliJ files
```

**Sources:** [.gitignore:1-3,9]()

## Version Control Configuration

The `.gitignore` file defines exclusion patterns for build artifacts, IDE metadata, and external dependencies:

```
.settings       # Eclipse workspace settings
.classpath      # Eclipse classpath
.project        # Eclipse project file
bin/            # Alternative build output
.gradle/        # Gradle cache
build/          # Gradle build directory
dist/           # Distribution packages
lib/            # External JAR dependencies
.idea/          # IntelliJ configuration
```

This ensures that only source code, configuration files, and data resources are tracked in version control, while generated artifacts remain local to each developer's workspace.

**Sources:** [.gitignore:1-9]()

## File System Layout Summary

The complete efiSeek directory structure:

```
efiSeek/
├── src/                                # Source code
│   ├── EfiSeekAnalyzer.java           # Plugin entry point
│   ├── EfiSeek.java                   # Analysis engine
│   ├── EfiUtils.java                  # Utility base class
│   ├── FuncParamForwarding.java       # Parameter tracking
│   ├── VarnodeConverter.java          # Pcode analysis
│   ├── Guid.java                      # GUID utilities
│   └── TransferEfiFilesToProject.java # Headless script
├── data/                               # Data resources
│   ├── Behemotx32.gdt                 # x86 type definitions
│   ├── Behemotx64.gdt                 # x64 type definitions
│   └── guids-db.ini                   # GUID database
├── build/                              # Build outputs (generated)
│   ├── classes/
│   ├── resources/
│   └── libs/
├── dist/                               # Distribution packages (generated)
│   └── efiSeek.zip
├── lib/                                # External dependencies
├── .gradle/                            # Gradle cache (generated)
├── extension.properties                # Extension metadata
├── Module.manifest                     # Ghidra manifest
├── build.gradle                        # Build configuration
├── gradlew                             # Gradle wrapper (Unix)
├── gradlew.bat                         # Gradle wrapper (Windows)
└── .gitignore                          # VCS exclusions
```

**Sources:** [extension.properties:1-6](), [.gitignore:1-9](), [Module.manifest:1](), based on Ghidra extension conventions and high-level system architecture