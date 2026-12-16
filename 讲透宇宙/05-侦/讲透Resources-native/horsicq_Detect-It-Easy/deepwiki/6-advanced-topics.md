<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/Detect-It-Easy · page 6 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog.txt](changelog.txt)
- [die_version.txt](die_version.txt)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)

</details>



This document provides a high-level overview of advanced features, customization options, and tooling in Detect-It-Easy (DiE). It covers sophisticated analysis methods, performance optimization, custom rule development, scripting APIs, and database build tooling.

For foundational detection concepts, see [Detection Engine](#2.1). For specific file format analysis, see [File Format Analysis](#3). For basic heuristic techniques, see [Heuristic Analysis](#5).

## Advanced Analysis Capabilities

DiE provides several sophisticated analysis methods that go beyond basic signature matching, including overlay analysis, entropy calculation, import hash computation, and deep metadata extraction [README.md:22-25]().

### Multi-Layer File Analysis

DiE's analysis engine operates on multiple abstraction layers, from raw binary data to high-level semantic analysis:

Title: "Analysis Layers and Detection Methods"
```mermaid
graph TB
    subgraph "Analysis_Layers"
        RawBinary["Raw Binary Layer<br/>Binary class"]
        FormatSpecific["Format-Specific Layer<br/>PE, ELF, MACH classes"]  
        Heuristic["Heuristic Analysis Layer<br/>Entropy, patterns, behavior"]
        Semantic["Semantic Analysis Layer<br/>Compiler detection, packer ID"]
    end
    
    subgraph "Detection_Methods"
        SignatureMatch["compare()"]
        PatternSearch["findSignature()"]
        EntropyCalc["calculateEntropy()"]
        HashAnalysis["getImportHash32()"]
        MetadataExtract["getVersionStringInfo()"]
    end
    
    subgraph "Advanced_Features"
        OverlayAnalysis["compareOverlay()"]
        ResourceAnalysis["isResourcesPresent()"]
        RichSignature["isRichSignaturePresent()"]
        NETAnalysis["isNETStringPresent()"]
        TimingProfile["startTiming()"]
    end
    
    RawBinary --> SignatureMatch
    RawBinary --> PatternSearch
    FormatSpecific --> HashAnalysis
    FormatSpecific --> MetadataExtract
    Heuristic --> EntropyCalc
    Semantic --> OverlayAnalysis
    Semantic --> ResourceAnalysis
    Semantic --> RichSignature
    FormatSpecific --> NETAnalysis
    RawBinary --> TimingProfile
```
Sources: [db/Binary/audio.1.sg:15-25](), [db/Binary/formats.1.sg:59-65](), [db/PDF/_PDF.0.sg:7-21]()

### 6.1 Overlay and Resource Analysis

Analysis of data appended to executables (overlays) and internal resource structures is critical for identifying installers and SFX archives. DiE provides specific functions to handle these regions without scanning the entire file. For details, see [Overlay and Resource Analysis](#6.1).

Sources: [db/Binary/audio.1.sg:15-22](), [db/Binary/formats.1.sg:62-65]()

## Extensibility Framework

DiE's plugin architecture allows for custom format analyzers and detection rules through a structured framework of base classes and specialized implementations [README.md:28-33]().

### Detection Rule Architecture

Title: "Script Execution Flow and API Interaction"
```mermaid
graph LR
    subgraph "Script_Components"
        MetaFunction["meta() function"]
        DetectFunction["detect() function"] 
        HelperFunctions["includeScript() helpers"]
        GlobalVars["bDetected, sName, sVersion"]
    end
    
    subgraph "API_Objects"
        BinaryAPI["Binary object"]
        PEAPI["PE object"]
        PDFAPI["PDF object"]
        XAPI["X (FileProxy) object"]
    end
    
    subgraph "Detection_Logic"
        SignatureCheck["compare() / c()"]
        PatternMatch["fSig() / fStr()"]
        MetadataCheck["getFileFormatVersion()"]
        ResultHandling["result() function"]
    end
    
    MetaFunction --> DetectFunction
    DetectFunction --> HelperFunctions
    HelperFunctions --> BinaryAPI
    HelperFunctions --> PEAPI
    DetectFunction --> PDFAPI
    DetectFunction --> XAPI
    BinaryAPI --> SignatureCheck
    PDFAPI --> MetadataCheck
    XAPI --> PatternMatch
    DetectFunction --> ResultHandling
```
Sources: [db/_init:8-14](), [db/_init:38-57](), [db/_init:75-107](), [db/Binary/audio.1.sg:9-13]()

### 6.2 Creating Custom Detection Rules

Users can extend the database by creating `.sg` files in the `db_custom` directory. This allows for organization-specific signatures or experimental rules without modifying the core database. Rules must adhere to strict performance requirements, utilizing cheap structural gates and antipatterns before executing expensive signature scans [CONTRIBUTING.md:26-36](), [CODE-FORMATTING.md:1-6](). For details, see [Creating Custom Detection Rules](#6.2).

Sources: [autotools/dbcompiler/task.js:7-8](), [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg:9-68](), [CONTRIBUTING.md:26-36]()

## 6.3 Scripting API Reference

The DiE scripting environment is powered by a custom JavaScript framework (`DiE-JS`). It provides high-level objects like `PE`, `Binary`, and `X` to perform complex binary operations [README.md:22-25]().

### Core Framework Objects
| Object | Role | Reference |
| :--- | :--- | :--- |
| `Binary` | Generic binary analysis and comparisons | [db/Binary/graphics.1.sg:7-25]() |
| `X` | Advanced file proxy for tracker/audio parsing | [db/Binary/audio.1.sg:17-23]() |
| `PE` | Specialized Windows Executable analysis | [db_extra/PE/protector_Rockey4nd_Enveloper.2.sg:57-65]() |
| `PDF` | Specialized PDF document analysis | [db/PDF/_PDF.0.sg:7-17]() |

For a complete list of methods and constants, see [Scripting API Reference](#6.3).

Sources: [db/_init:8-14](), [db/Binary/audio.1.sg:9-13]()

## Performance and Maintenance

### 6.4 Database Build, Minification and Release Tooling

To improve load times and runtime efficiency, DiE supports a minified database format. The `dbcompiler` tool and associated build tasks process raw scripts into an optimized structure, handling dependencies defined via `includeScript` [autotools/dbcompiler/task.js:126-173](), [db/read:1-6](). For details, see [Database Build, Minification and Release Tooling](#6.4).

Sources: [autotools/dbcompiler/task.js:126-173](), [db/read:1-6]()

### Global Result Management
The `result()` function in `db/_init` manages how detections are reported, including thresholds for duplicate results to prevent UI clutter from multiple generic signatures [db/_init:18-26](), [db/_init:75-87]().

| Setting | Threshold |
| :--- | :--- |
| `linker` | [db/_init:18-26]() |
| `compiler` | [db/_init:18-26]() |
| `packer` | [db/_init:18-26]() |
| `protector` | [db/_init:18-26]() |

Sources: [db/_init:18-26](), [db/_init:75-87]()

---

