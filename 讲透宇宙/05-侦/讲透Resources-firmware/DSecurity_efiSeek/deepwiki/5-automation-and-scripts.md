<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · page 5 Automation and Scripts · fetched 2026-11-16 -->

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

