<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/capa · page 4 Analysis Pipeline · fetched 2026-11-16 -->

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/helpers.py](capa/helpers.py)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/main.py](capa/main.py)
- [doc/limitations.md](doc/limitations.md)

</details>



This document describes the end-to-end process that capa uses to analyze files, extract features, match rules, and generate results. For information about specific components like feature extraction see [Feature Extraction](#3) or for rule matching see [Rule System](#2).

## Overview

The capa analysis pipeline is a multi-stage process that transforms an input file (executable, shellcode, or sandbox report) into a structured report of detected capabilities. It supports both static analysis of binaries and dynamic analysis of sandbox reports.

### High-Level Pipeline Flow

```mermaid
flowchart TD
    subgraph "Input Phase"
        Input["Input File"] --> FormatDetection["Format Detection"]
        FormatDetection --> BackendSelection["Backend Selection"]
    end
    
    subgraph "Analysis Phase"
        BackendSelection --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> RuleMatching["Rule Matching"]
        RuleMatching --> CapabilityDetection["Capability Detection"]
    end
    
    subgraph "Output Phase"
        CapabilityDetection --> ResultDocument["Result Document"]
        ResultDocument --> Rendering["Result Rendering"]
        Rendering --> OutputDisplay["Output Display"]
    end

    style Input stroke-width:2
    style OutputDisplay stroke-width:2
```

Sources: [capa/main.py:539-759](), [capa/main.py:964-1087]()

## Input Phase

The first phase involves determining what type of file has been provided and selecting the appropriate backend for analysis.

### Format Detection

capa automatically detects the format of the input file or allows the user to specify it explicitly using the `-f/--format` flag.

```mermaid
flowchart TD
    Input["Input File"] --> UserFormat{"User-specified\nformat?"}
    UserFormat -->|Yes| UseSpecified["Use specified format"]
    UserFormat -->|No| AutoDetect["Auto-detect format"]
    
    AutoDetect --> Taste["Examine file taste\n(first bytes)"]
    Taste --> Extension["Check file extension"]
    Extension --> FormatSelected["Format Selected"]
    
    subgraph "Supported Formats"
        PE["Windows PE"]
        ELF["ELF"]
        DOTNET[".NET"]
        SC32["32-bit Shellcode"]
        SC64["64-bit Shellcode"]
        CAPE["CAPE Sandbox"]
        DRAKVUF["DRAKVUF Sandbox"]
        VMRAY["VMRay Sandbox"]
        FREEZE["Frozen Features"]
        BINEXPORT["BinExport2"]
        BINJA["Binary Ninja DB"]
    end
    
    FormatSelected --> StaticDynamic{"Static or\nDynamic?"}
    StaticDynamic -->|Static| StaticF["Static Format"]
    StaticDynamic -->|Dynamic| DynamicF["Dynamic Format"]
    
    StaticF --> PE & ELF & DOTNET & SC32 & SC64 & FREEZE & BINEXPORT & BINJA
    DynamicF --> CAPE & DRAKVUF & VMRAY
```

Sources: [capa/main.py:539-565](), [capa/helpers.py:232-255]()

### Backend Selection

Based on the detected or specified format, capa selects an appropriate analysis backend:

| Format | Default Backend | Purpose |
|--------|----------------|---------|
| PE/ELF/Shellcode | Vivisect | Static analysis of traditional executables |
| .NET | .NET extractor | Specialized .NET analysis |
| CAPE | CAPE backend | Process CAPE sandbox reports |
| DRAKVUF | DRAKVUF backend | Process DRAKVUF sandbox reports |
| VMRay | VMRay backend | Process VMRay sandbox reports |
| BinExport2 | BinExport2 backend | Process Ghidra exports |
| Binary Ninja DB | Binary Ninja | Use Binary Ninja analysis |

Sources: [capa/main.py:567-601](), [capa/main.py:849-882]()

## Analysis Phase

### Feature Extraction

The feature extraction stage is responsible for mining the binary or sandbox report for interesting characteristics that can be matched against rules.

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +extract()
    }
    
    class StaticFeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +get_functions()
        +extract_function_features()
        +get_basic_blocks()
        +extract_basic_block_features()
        +get_instructions()
        +extract_insn_features()
    }
    
    class DynamicFeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +get_processes()
        +extract_process_features()
        +get_threads()
        +extract_thread_features()
        +get_calls()
        +extract_call_features()
    }
    
    FeatureExtractor <|-- StaticFeatureExtractor
    FeatureExtractor <|-- DynamicFeatureExtractor
    
    StaticFeatureExtractor <|-- VivisectFeatureExtractor
    StaticFeatureExtractor <|-- PefileFeatureExtractor
    StaticFeatureExtractor <|-- IdaFeatureExtractor
    StaticFeatureExtractor <|-- BinjaFeatureExtractor
    StaticFeatureExtractor <|-- DotNetFeatureExtractor
    StaticFeatureExtractor <|-- BinExport2FeatureExtractor
    
    DynamicFeatureExtractor <|-- CapeExtractor
    DynamicFeatureExtractor <|-- DrakvufExtractor
    DynamicFeatureExtractor <|-- VMRayExtractor
```

Sources: [capa/main.py:709-757](), [capa/main.py:849-882]()

The feature extraction process depends on the analysis type:

#### Static Analysis Features
- File metadata (headers, sections, imports, exports)
- Function characteristics (loops, recursion)
- Basic block properties (conditional jumps)
- Instruction semantics (API calls, stack strings)
- Strings (plaintext, encoded)
- Numeric constants

#### Dynamic Analysis Features
- Process information (created processes, modules)
- Thread behaviors (created threads)
- API call sequences
- Network communications
- File system interactions

Sources: [capa/features/extractors/base_extractor.py]()

### Limitation Detection

Before proceeding with full analysis, capa checks for potential limitations that might affect analysis quality:

```mermaid
flowchart TD
    Extract["Extract File Features"] --> StaticLimitations{"Check Static\nLimitations"}
    
    StaticLimitations -->|Not limited| FullAnalysis["Proceed to Full Analysis"]
    StaticLimitations -->|Limited| CheckVerbose{"Verbose Mode?"}
    
    CheckVerbose -->|Yes| FullAnalysis
    CheckVerbose -->|No| ShowWarning["Show Warning & Exit"]
    
    FullAnalysis --> DynamicLimitations{"Check Dynamic\nLimitations"}
    DynamicLimitations -->|Not limited| Continue["Continue Pipeline"]
    DynamicLimitations -->|Limited| DynamicVerbose{"Verbose Mode?"}
    
    DynamicVerbose -->|Yes| Continue
    DynamicVerbose -->|No| DynamicWarning["Show Warning & Exit"]
```

Common limitations detected include:
- Packed executables
- Obfuscated code
- Missing analysis data in sandbox reports
- Unsupported runtime environments (e.g., .NET files in dynamic reports)

Sources: [capa/main.py:756-812](), [CHANGELOG.md:157-174]()

### Rule Matching

After extracting features, capa loads rules (either from default embedded rules or user-specified directories) and matches them against the extracted features.

```mermaid
flowchart TD
    Features["Extracted Features"] --> LoadRules["Load Rules"]
    LoadRules --> Cache{"Use\nCache?"}
    
    Cache -->|Yes| CacheLoad["Load from Cache"]
    Cache -->|No| ParseRules["Parse Rules"]
    
    CacheLoad --> FilterRules["Filter Rules by Tags\n(if specified)"]
    ParseRules --> FilterRules
    
    Features --> FindCapabilities["find_capabilities()"]
    FilterRules --> FindCapabilities
    
    FindCapabilities --> Evaluate["Evaluate Rules\nagainst Features"]
    Evaluate --> Matches["Rule Matches"]
```

The rule matching process uses a logical statement evaluation system to determine matches. For example, a rule statement like `and(api(CreateFile), string(/\.log$/))` would match if both the CreateFile API and a string matching ".log" are found.

Sources: [capa/main.py:653-707](), [capa/capabilities/common.py]()

### Capability Detection

The final stage of analysis is capability detection, where rule matches are converted into capabilities associated with namespaces and frameworks (like MITRE ATT&CK):

```mermaid
flowchart TD
    Matches["Rule Matches"] --> MapToCapabilities["Map to Capabilities"]
    MapToCapabilities --> OrganizeByNamespace["Organize by Namespace"]
    OrganizeByNamespace --> ATTCKMapping["Map to ATT&CK/MBC"]
    ATTCKMapping --> FinalCapabilities["Final Capabilities"]
```

Sources: [capa/capabilities/common.py]()

## Output Phase

### Result Document Generation

The Result Document is a structured representation of the analysis results, serving as an intermediate format between the analysis pipeline and various output renderers.

```mermaid
classDiagram
    class ResultDocument {
        +Metadata metadata
        +List~MatchResult~ rule_matches
    }
    
    class Metadata {
        +String sample
        +String format
        +String arch
        +String os
        +DateTime timestamp
        +String flavor
    }
    
    class MatchResult {
        +Rule rule
        +Dictionary~String, List~ matches
        +List children
    }
    
    class Rule {
        +String name
        +String namespace
        +List scopes
        +List authors
        +List att&ck
        +List mbc
    }
    
    ResultDocument "1" --> "*" MatchResult
    ResultDocument "1" --> "1" Metadata
    MatchResult "*" --> "1" Rule
```

Sources: [capa/render/result_document.py]()

### Rendering Results

The final step is rendering the Result Document into the desired output format:

```mermaid
flowchart TD
    ResultDoc["Result Document"] --> OutputType{"Output\nType?"}
    
    OutputType -->|Default| DefaultRenderer["Default Renderer"]
    OutputType -->|Verbose| VerboseRenderer["Verbose Renderer"]
    OutputType -->|VVerbose| VVerboseRenderer["Very Verbose Renderer"]
    OutputType -->|JSON| JSONRenderer["JSON Renderer"]
    
    DefaultRenderer --> Terminal["Terminal Output"]
    VerboseRenderer --> Terminal
    VVerboseRenderer --> Terminal
    JSONRenderer --> JSONFile["JSON File"]
```

Output types:
- **Default**: Clean, formatted output with capabilities and ATT&CK mappings
- **Verbose**: Adds detailed match information
- **Very Verbose**: Adds specific addresses and feature details
- **JSON**: Machine-readable format for integration with other tools

Sources: [capa/main.py:1002-1087](), [capa/render/default.py](), [capa/render/verbose.py](), [capa/render/vverbose.py](), [capa/render/json.py]()

## Integration into Tools

The analysis pipeline can be integrated into various environments:

```mermaid
flowchart TD
    Pipeline["capa Analysis Pipeline"] --> CLI["Command Line Interface"]
    Pipeline --> IDAPro["IDA Pro Plugin"]
    Pipeline --> Ghidra["Ghidra Integration"]
    Pipeline --> BinaryNinja["Binary Ninja Integration"]
    Pipeline --> Web["Web Explorer"]
    Pipeline --> API["Python API"]
```

Sources: [capa/ida/plugin/README.md](), [README.md:286-297]()

## Command-Line Pipeline Example

When invoked from the command line, the analysis pipeline follows this sequence:

1. Parse command-line arguments
2. Set up logging and environment
3. Load the input file and detect its format
4. Select appropriate backend
5. Extract features from the file
6. Load and cache rules
7. Match features against rules
8. Generate a Result Document
9. Render the results in the requested format

Sources: [capa/main.py:1090-1179]()

---

