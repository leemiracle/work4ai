<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/capa · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/helpers.py](capa/helpers.py)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/main.py](capa/main.py)
- [capa/version.py](capa/version.py)
- [doc/installation.md](doc/installation.md)
- [doc/limitations.md](doc/limitations.md)
- [doc/release.md](doc/release.md)
- [doc/rules.md](doc/rules.md)
- [web/public/index.html](web/public/index.html)

</details>



This document provides an introduction to capa, a powerful tool designed to detect capabilities in executable files. capa analyzes PE, ELF, .NET modules, shellcode, and sandbox reports to identify what a program can do, such as whether it's a backdoor, can install services, or uses HTTP for communication.

For installation instructions, see [Installation](#1.1). For basic usage guidelines, see [Basic Usage](#1.2).

## What is capa?

capa ("capabilities analyzer") is an open-source framework developed by the FLARE team at Mandiant that uses a collection of rules to identify capabilities within programs. Unlike traditional signature-based tools, capa looks for behaviors and patterns at the code level rather than specific byte sequences. This approach makes it more resilient to minor code changes while still effectively identifying malicious behaviors.

capa works by analyzing a binary file, extracting features like API calls, strings, and constants, and then matching these features against a set of rules to determine capabilities. The results provide analysts with insights into program functionality without requiring manual reverse engineering of the entire binary.

```mermaid
flowchart LR
    Input["Input File\n(PE/ELF/.NET/Shellcode/Sandbox Report)"] --> Analysis["capa Analysis"]
    Analysis --> Output["Capability Report"]
    
    subgraph "Capability Examples"
        Cap1["Cryptography"]
        Cap2["Command & Control"]
        Cap3["Persistence"]
        Cap4["Anti-Analysis"]
    end
    
    Output --> Cap1
    Output --> Cap2
    Output --> Cap3
    Output --> Cap4
```

Sources: [README.md:27-29](), [README.md:97-106]()

## Core Architecture

capa's architecture consists of several key components that work together to process input files and generate capability reports.

```mermaid
flowchart TD
    subgraph "Input"
        SampleFile["Sample File\n(PE/ELF/.NET/Shellcode)"]
        SandboxReports["Sandbox Reports\n(CAPE/DRAKVUF/VMRay)"]
    end

    subgraph "Core Analysis Engine"
        FeatureExtraction["Feature Extraction"]
        RuleMatching["Rule Matching"]
        CapabilityDetection["Capability Detection"]
    end
    
    subgraph "Rules System"
        RuleSet["Rule Set (YAML)"]
        RuleParser["Rule Parser"]
        Namespaces["Namespaces"]
    end
    
    subgraph "Output"
        ResultDocument["Result Document"]
        Renderers["Renderers\n(Default/Verbose/JSON/Protobuf)"]
    end
    
    subgraph "Integrations"
        IDA["IDA Pro Plugin"]
        Ghidra["Ghidra Integration"]
        BinaryNinja["Binary Ninja Integration"]
        CLI["Command Line Interface"]
        WebUI["Web UI"]
    end
    
    SampleFile --> FeatureExtraction
    SandboxReports --> FeatureExtraction
    
    RuleSet --> RuleParser
    RuleParser --> RuleMatching
    
    FeatureExtraction --> RuleMatching
    RuleMatching --> CapabilityDetection
    CapabilityDetection --> ResultDocument
    
    ResultDocument --> Renderers
    Renderers --> CLI
    ResultDocument --> IDA
    ResultDocument --> Ghidra
    ResultDocument --> BinaryNinja
    ResultDocument --> WebUI
```

Sources: [capa/main.py:33-60](), [README.md:38-82]()

### Feature Extraction System

The feature extraction system is responsible for extracting various features from the input file based on the file type and analysis method.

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

Sources: [capa/helpers.py:259-272](), [capa/main.py:709-753]()

The feature extraction system supports two primary approaches:

1. **Static Analysis**:
   - Examines the binary file without execution
   - Extracts functions, basic blocks, instructions, API calls, etc.
   - Supported backends include Vivisect, IDA Pro, Binary Ninja, and Ghidra

2. **Dynamic Analysis**:
   - Analyzes sandbox reports from tools like CAPE, DRAKVUF, and VMRay
   - Extracts process behaviors and API calls observed during execution
   - Allows detection of behaviors that might be hidden in packed or obfuscated code

Sources: [README.md:152-157](), [CHANGELOG.md:292-302]()

### Rules System

The rules system is the heart of capa's capability detection. Rules are defined in YAML format and describe logical combinations of features to identify specific capabilities.

```mermaid
graph TD
    subgraph "Rule Structure"
        A["Rule in YAML"] --> B["Rule Object"]
        B --> C["Metadata"]
        B --> D["Scopes"]
        B --> E["Statement Tree"]
        
        E --> F{"Statement Types"}
        F --> G["And"]
        F --> H["Or"]
        F --> I["Not"]
        F --> J["Some"]
        F --> K["Range"]
        F --> L["Feature"]
        
        L --> M{"Feature Types"}
        M --> N["API"]
        M --> O["String"]
        M --> P["Mnemonic"]
        M --> Q["Number"]
        M --> R["Characteristic"]
        M --> S["Others..."]
    end
    
    subgraph "Matching Process"
        T["Extract Features"] --> U["Match Features"]
        U --> V["Evaluate Rules"]
        V --> W["Report Capabilities"]
    end
```

Sources: [README.md:246-251](), [README.md:254-284]()

Each rule contains:
- **Metadata**: Name, namespace, author information, references
- **Scopes**: Where to search for features (file, function, basic block, instruction, process, thread, call)
- **Features**: Logical expressions defining what to match (API calls, strings, constants, etc.)

Rules are organized in a namespace hierarchy (e.g., `communication/http/client`) that helps categorize capabilities and can be mapped to frameworks like MITRE ATT&CK and MBC (Malware Behavior Catalog).

Sources: [README.md:246-284](), [doc/limitations.md:48-52]()

## Analysis Pipeline

When analyzing a file, capa follows a well-defined pipeline to extract features, match rules, and report capabilities.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Loader as "File Loader"
    participant Extractor as "Feature Extractor"
    participant RuleEngine as "Rule Matching Engine"
    participant Renderer as "Result Renderer"
    
    User->>CLI: Execute capa with input file
    CLI->>Loader: Determine file format
    Loader->>Extractor: Select appropriate extractor
    Extractor->>Extractor: Extract features
    Extractor->>RuleEngine: Pass extracted features
    RuleEngine->>RuleEngine: Match against rules
    RuleEngine->>Renderer: Generate result document
    Renderer->>User: Display results
```

Sources: [capa/main.py:538-650](), [capa/main.py:756-952]()

The analysis pipeline includes:

1. **File Format Detection**: Determines the type of input file (PE, ELF, .NET, shellcode, sandbox report)
2. **Backend Selection**: Selects the appropriate analysis backend based on the file format
3. **Feature Extraction**: Extracts features from the input file using the selected backend
4. **Rule Matching**: Matches extracted features against the rule set
5. **Result Generation**: Creates a structured result document containing matched capabilities
6. **Rendering**: Displays results in the requested format (default, verbose, JSON, etc.)

Sources: [capa/main.py:538-564](), [capa/main.py:567-602]()

## Output and Integrations

capa provides multiple ways to view and interact with the analysis results:

### Command Line Interface

The default output shows a summary of identified capabilities organized by namespace, as well as MITRE ATT&CK mappings:

```
+--------------------+------------------------------------------------------------------------+
| ATT&CK Tactic      | ATT&CK Technique                                                       |
|--------------------+------------------------------------------------------------------------|
| DEFENSE EVASION    | Obfuscated Files or Information [T1027]                                |
| DISCOVERY          | Query Registry [T1012]                                                 |
|                    | System Information Discovery [T1082]                                   |
| EXECUTION          | Command and Scripting Interpreter::Windows Command Shell [T1059.003]   |

+-------------------------------------------+-------------------------------------------------+
| CAPABILITY                                | NAMESPACE                                       |
|-------------------------------------------+-------------------------------------------------|
| read and send data from client to server  | c2/file-transfer                               |
| execute shell command and capture output  | c2/shell                                       |
| receive data (2 matches)                  | communication                                   |
```

Sources: [README.md:38-82](), [README.md:113-149]()

### IDE Integrations

capa integrates with popular reverse engineering tools:

```mermaid
graph LR
    subgraph "IDE Integrations"
        A["capa core"] --> B["IDA Pro Plugin"]
        A --> C["Ghidra Integration"]
        A --> D["Binary Ninja Integration"]
        A --> E["capa Explorer Web"]
        
        B --> F["IDA Pro UI"]
        C --> G["Ghidra UI"]
        D --> H["Binary Ninja UI"]
        E --> I["Web Browser UI"]
    end
```

Sources: [README.md:286-303](), [capa/ida/plugin/README.md:1-23](), [CHANGELOG.md:347-350]()

The IDE integrations provide a more interactive way to explore capabilities, showing detailed information about matched rules and allowing analysts to navigate directly to the relevant code.

### capa Explorer Web

capa Explorer Web is a browser-based user interface that allows analysts to interactively explore capa results. It provides:

- Filtering and sorting of identified capabilities
- Detailed view of matched rules and their features
- Support for both online analysis and offline file viewing

Sources: [README.md:90-96](), [CHANGELOG.md:347-350]()

## Supported File Formats and Platforms

capa supports a wide range of file types and platforms:

| File Format | Description |
|-------------|-------------|
| PE | Windows Portable Executable files (32 and 64-bit) |
| ELF | Executable and Linkable Format files (Linux, Android) |
| .NET | .NET PE files |
| Shellcode | Raw shellcode (32 and 64-bit) |
| CAPE | CAPE sandbox reports |
| DRAKVUF | DRAKVUF sandbox reports |
| VMRay | VMRay sandbox reports |
| BinExport2 | BinExport files generated by IDA Pro or Ghidra |
| Binary Ninja DB | Binary Ninja database files |

Sources: [capa/main.py:268-281](), [capa/helpers.py:61-70]()

## Versioning and Updates

capa follows semantic versioning. The current version is `9.1.0` as shown in [capa/version.py:15](). Major version updates typically introduce breaking changes or significant new features, while minor updates add capabilities without breaking compatibility.

Recent significant updates include:

- v9.1.0: Improved dynamic analysis and relaxed validation for CAPE sandbox reports
- v9.0.0: Added "span of calls" scope for dynamic analysis
- v8.0.0: Added support for IDA Pro 9.0 and improved Binary Ninja backend
- v7.4.0: Enhanced VMRay processing and API extraction for dynamic backends
- v7.3.0: Added support for VMRay sandbox and BinExport files from Ghidra

Sources: [CHANGELOG.md:42-47](), [CHANGELOG.md:64-71](), [CHANGELOG.md:118-124](), [CHANGELOG.md:132-139](), [CHANGELOG.md:238-246](), [CHANGELOG.md:292-302]()

## Summary

capa is a versatile tool for identifying capabilities in executable files through both static and dynamic analysis. Its rule-based approach allows for high-level behavior recognition that can guide further analysis. With support for multiple file formats, analysis backends, and integration options, capa provides flexibility for different analysis workflows and environments.

Whether used from the command line, through an IDE plugin, or via its web interface, capa helps analysts quickly understand what a program can do without requiring extensive manual reverse engineering.

Sources: [README.md:27-29](), [README.md:97-106]()

---

