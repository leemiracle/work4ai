<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/capa · page 3 Feature Extraction · fetched 2026-11-16 -->

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/features/address.py](capa/features/address.py)
- [capa/features/extractors/base_extractor.py](capa/features/extractors/base_extractor.py)
- [capa/features/extractors/null.py](capa/features/extractors/null.py)
- [capa/features/freeze/__init__.py](capa/features/freeze/__init__.py)
- [capa/helpers.py](capa/helpers.py)
- [capa/main.py](capa/main.py)

</details>



## Purpose and Scope

Feature extraction is a core component of capa's capability detection system. It's responsible for analyzing binary files or sandbox reports to identify characteristic elements (features) that can be matched against rules to determine the file's capabilities. 

This document describes the feature extraction architecture, including both static and dynamic feature extractors, and how they interact with the larger capa system. For information about how these features are matched against rules, see [Rule Matching Engine](#2.2).

```mermaid
flowchart TB
    subgraph "Feature Extraction System"
        Input["Input File/Report"] --> Extractor["Feature Extractor"]
        Extractor --> Features["Extracted Features"]
        Features --> RuleMatching["Rule Matching"]
    end
    
    subgraph "Feature Types"
        Features --> StaticFeatures["Static Features"]
        Features --> DynamicFeatures["Dynamic Features"]
        
        StaticFeatures --> SF1["Strings"]
        StaticFeatures --> SF2["API Calls"]
        StaticFeatures --> SF3["Instructions"]
        StaticFeatures --> SF4["Section Names"]
        
        DynamicFeatures --> DF1["API Sequences"]
        DynamicFeatures --> DF2["OS Interactions"]
        DynamicFeatures --> DF3["Network Activities"]
    end
```

Sources: [capa/main.py:34-48](). [capa/features/extractors/base_extractor.py:94-302]()

## Feature Extractor Architecture

The feature extraction system in capa is designed around a clear class hierarchy to support both static analysis (examining the structure of a binary without running it) and dynamic analysis (examining sandbox execution reports). This architecture enables capa to analyze a wide range of file formats and behavior records.

```mermaid
classDiagram
    class FeatureExtractor {
        <<interface>>
        +get_sample_hashes()
        +extract_global_features()
        +extract_file_features()
    }
    
    class StaticFeatureExtractor {
        <<abstract>>
        +get_base_address()
        +get_functions()
        +extract_function_features()
        +get_basic_blocks()
        +extract_basic_block_features()
        +get_instructions()
        +extract_insn_features()
    }
    
    class DynamicFeatureExtractor {
        <<abstract>>
        +get_processes()
        +extract_process_features()
        +get_process_name()
        +get_threads()
        +extract_thread_features()
        +get_calls()
        +extract_call_features()
        +get_call_name()
    }
    
    FeatureExtractor <|-- StaticFeatureExtractor
    FeatureExtractor <|-- DynamicFeatureExtractor
    
    StaticFeatureExtractor <|-- VivisectExtractor
    StaticFeatureExtractor <|-- IDAExtractor
    StaticFeatureExtractor <|-- PEfileExtractor
    StaticFeatureExtractor <|-- BinjaExtractor
    StaticFeatureExtractor <|-- DotNetExtractor
    
    DynamicFeatureExtractor <|-- CapeExtractor
    DynamicFeatureExtractor <|-- DrakvufExtractor
    DynamicFeatureExtractor <|-- VMRayExtractor
    
    class VivisectExtractor {
        "Extracts features using Vivisect"
    }
    
    class IDAExtractor {
        "Extracts features using IDA Pro"
    }
    
    class PEfileExtractor {
        "Extracts file-level features from PE files"
    }
    
    class BinjaExtractor {
        "Extracts features using Binary Ninja"
    }
    
    class DotNetExtractor {
        "Extracts features from .NET assemblies"
    }
    
    class CapeExtractor {
        "Extracts features from CAPE sandbox reports"
    }
    
    class DrakvufExtractor {
        "Extracts features from DRAKVUF sandbox reports"
    }
    
    class VMRayExtractor {
        "Extracts features from VMRay sandbox reports"
    }
```

Sources: [capa/features/extractors/base_extractor.py:94-302](), [capa/features/extractors/base_extractor.py:362-489]()

### Address System

Features in capa are referenced by addresses, which vary based on the analysis type. The address system provides a consistent way to locate and refer to features across different file formats and analysis methods.

```mermaid
classDiagram
    class Address {
        <<abstract>>
        +__eq__(other)
        +__lt__(other)
        +__hash__()
        +__repr__()
    }
    
    class AbsoluteVirtualAddress {
        "Memory address (VA)"
        +__repr__() -> "absolute(0xADDR)"
    }
    
    class RelativeVirtualAddress {
        "RVA from base address"
        +__repr__() -> "relative(0xADDR)"
    }
    
    class FileOffsetAddress {
        "Address relative to file start"
        +__repr__() -> "file(0xADDR)"
    }
    
    class ProcessAddress {
        "Process in dynamic trace"
        +pid: int
        +ppid: int
        +__repr__() -> "process(pid: X)"
    }
    
    class ThreadAddress {
        "Thread in dynamic trace"
        +process: ProcessAddress
        +tid: int
        +__repr__() -> "process(...), thread(tid: X)"
    }
    
    class DynamicCallAddress {
        "API call in dynamic trace"
        +thread: ThreadAddress
        +id: int
        +__repr__() -> "thread(...), call(id: X)"
    }
    
    Address <|-- AbsoluteVirtualAddress
    Address <|-- RelativeVirtualAddress
    Address <|-- FileOffsetAddress
    Address <|-- ProcessAddress
    Address <|-- ThreadAddress
    Address <|-- DynamicCallAddress
    Address <|-- DNTokenAddress
    Address <|-- DNTokenOffsetAddress
    Address <|-- _NoAddress
    
    class DNTokenAddress {
        ".NET metadata token"
        +__repr__() -> "token(0xADDR)"
    }
    
    class DNTokenOffsetAddress {
        "Offset into .NET token object"
        +token: int
        +offset: int
        +__repr__() -> "token(0xT)+(0xO)"
    }
    
    class _NoAddress {
        "Special case for addressless features"
        +__repr__() -> "no address"
    }
```

Sources: [capa/features/address.py:18-199]()

## Static Feature Extraction

Static feature extractors analyze binary files without executing them, extracting features from the file structure, code, strings, and other static elements. These extractors follow a hierarchical approach to analyze the file at multiple levels of granularity.

### Static Extraction Workflow

```mermaid
flowchart TD
    start["Input File"] --> format["File Format Detection"]
    format --> backend["Backend Selection"]
    backend --> extractor["Create Static Feature Extractor"]
    
    extractor --> global["Extract Global Features"]
    extractor --> file["Extract File Features"]
    
    subgraph "Code Analysis"
        extractor --> functions["Get Functions"]
        functions --> functionFeatures["Extract Function Features"]
        
        functionFeatures --> basicBlocks["Get Basic Blocks"]
        basicBlocks --> blockFeatures["Extract Basic Block Features"]
        
        blockFeatures --> instructions["Get Instructions"]
        instructions --> instructionFeatures["Extract Instruction Features"]
    end
    
    global --> features["Collected Features"]
    file --> features
    functionFeatures --> features
    blockFeatures --> features
    instructionFeatures --> features
```

Sources: [capa/main.py:650-882](), [capa/features/extractors/base_extractor.py:94-302]()

### Static Extraction Levels

Static feature extraction operates at several distinct levels:

| Level | Description | Example Features |
|-------|-------------|-----------------|
| Global | Features applicable to the entire analysis | OS, architecture type |
| File | File-level features | PE sections, imports, exports |
| Function | Features at function scope | Function calls, loops, stack usage |
| Basic Block | Features within a code block | Control flow patterns |
| Instruction | Individual instruction features | Specific operations, register usage |

Each level builds upon the previous, with the extractor traversing through functions, basic blocks, and instructions to comprehensively analyze the binary.

Sources: [capa/features/extractors/base_extractor.py:141-301]()

### Static Extractor Backends

Capa supports multiple backends for static feature extraction, enabling integration with different analysis tools:

| Backend | Purpose | Usage Context |
|---------|---------|---------------|
| Vivisect | Default standalone disassembler | Command-line usage |
| IDA Pro | Integration with IDA Pro | IDA Pro plugin |
| Binary Ninja | Integration with Binary Ninja | Binary Ninja plugin |
| Pefile | Basic file format analysis | Quick file header analysis |
| BinExport2 | Import from Ghidra/IDA | Cross-tool analysis |
| .NET | Analysis of .NET assemblies | .NET-specific features |

Sources: [capa/main.py:50-61](), [capa/main.py:566-601]()

## Dynamic Feature Extraction

Dynamic feature extractors analyze sandbox execution reports to identify runtime behaviors. Instead of examining static code structures, they look at process creation, thread activity, and API calls recorded during sample execution.

### Dynamic Extraction Workflow

```mermaid
flowchart TD
    start["Sandbox Report"] --> format["Report Format Detection"]
    format --> backend["Backend Selection"]
    backend --> extractor["Create Dynamic Feature Extractor"]
    
    extractor --> global["Extract Global Features"]
    extractor --> file["Extract File Features"]
    
    subgraph "Behavioral Analysis"
        extractor --> processes["Get Processes"]
        processes --> processFeatures["Extract Process Features"]
        
        processFeatures --> threads["Get Threads"]
        threads --> threadFeatures["Extract Thread Features"]
        
        threadFeatures --> calls["Get API Calls"]
        calls --> callFeatures["Extract Call Features"]
    end
    
    global --> features["Collected Features"]
    file --> features
    processFeatures --> features
    threadFeatures --> features
    callFeatures --> features
```

Sources: [capa/features/extractors/base_extractor.py:362-489](), [capa/main.py:582-597]()

### Dynamic Extraction Levels

Dynamic feature extraction operates at several distinct levels that mirror the structure of execution traces:

| Level | Description | Example Features |
|-------|-------------|-----------------|
| Global | Features applicable to the entire analysis | Sandbox type, analysis duration |
| File | Features about the sample file | File type, static properties |
| Process | Process-level behaviors | Process creation, injection |
| Thread | Thread-level activities | Thread creation, execution flow |
| Call | Individual API calls | API name, parameters, return values |

Sources: [capa/features/extractors/base_extractor.py:392-478]()

### Dynamic Extractor Backends

Capa supports several sandbox report formats for dynamic analysis:

| Backend | Report Format | Feature Focus |
|---------|--------------|---------------|
| CAPE | JSON reports from CAPE sandbox | Process, API, memory activities |
| DRAKVUF | Log files from DRAKVUF sandbox | Low-level system interactions |
| VMRay | ZIP archives from VMRay Analyzer | Comprehensive behavioral data |

Sources: [capa/main.py:581-597](), [capa/helpers.py:209-229]()

## Feature Types

Features extracted by capa represent characteristics of the code or behavior that can be matched against rules. These features span a wide range, from simple strings to complex code patterns.

### Common Feature Categories

```mermaid
flowchart TD
    Features["Extracted Features"] --> Strings["String Features"]
    Features --> API["API Features"]
    Features --> Code["Code Features"]
    Features --> Meta["Metadata Features"]
    Features --> Struct["Structural Features"]
    Features --> Behavior["Behavioral Features"]
    
    Strings --> S1["ASCII Strings"]
    Strings --> S2["Unicode Strings"]
    Strings --> S3["Stack Strings"]
    
    API --> A1["Import Functions"]
    API --> A2["Referenced APIs"]
    API --> A3["API Sequences"]
    
    Code --> C1["Instructions"]
    Code --> C2["Mnemonics"]
    Code --> C3["Number Values"]
    
    Meta --> M1["Section Names"]
    Meta --> M2["File Properties"]
    Meta --> M3["Compiler Info"]
    
    Struct --> St1["Function Calls"]
    Struct --> St2["Basic Block Patterns"]
    Struct --> St3["Control Flow"]
    
    Behavior --> B1["Process Creation"]
    Behavior --> B2["Registry Access"]
    Behavior --> B3["Network Operations"]
```

Sources: [capa/features/common.py](Not provided in the excerpts, but referenced), [capa/features/extractors/base_extractor.py:141-154](), [capa/features/extractors/base_extractor.py:392-406]()

## Feature Serialization (Freeze)

Capa provides a mechanism to serialize and deserialize extracted features, enabling analysis results to be saved and reused without re-processing the original file. This "freeze" functionality is particularly useful for sharing analysis results or creating test cases.

### Freeze Format

```mermaid
flowchart LR
    FE["Feature Extractor"] -- "serialize" --> Freeze["Freeze Document"]
    Freeze -- "deserialize" --> NullFE["Null Feature Extractor"]
    
    Freeze --> Magic["Magic Header (capa0000)"]
    Freeze --> Compressed["Compressed JSON Data"]
    
    Compressed --> Meta["Metadata:
    - version
    - base_address
    - sample_hashes
    - flavor (static/dynamic)"]
    
    Compressed --> Features["Features:
    - Global features
    - File features
    - Functions/Processes
    - Basic blocks/Threads
    - Instructions/Calls"]
```

The freeze format is a binary format with:
- A magic header (`capa0000`)
- zlib-compressed JSON data containing all extracted features
- Metadata about the sample and extraction process
- Complete hierarchy of features organized by scope

Sources: [capa/features/freeze/__init__.py:16-19](), [capa/features/freeze/__init__.py:635-679]()

### Feature Serialization Process

The feature freeze system follows these steps:

1. Extract features from a binary using any supported extractor
2. Serialize the features into a structured JSON format
3. Compress the JSON data and add a magic header
4. Store the result in a `.frz` file
5. Later, load this file to reconstruct the features without re-analyzing the binary

This process preserves all feature information, including addresses, feature types, and hierarchical relationships.

Sources: [capa/features/freeze/__init__.py:352-457](), [capa/features/freeze/__init__.py:563-608](), [capa/features/freeze/__init__.py:635-679]()

## Integration with Analysis Pipeline

The feature extraction system is a critical component in capa's analysis pipeline. It bridges the gap between raw binary data and the rule matching engine.

```mermaid
flowchart TB
    subgraph "capa Analysis Pipeline"
        InputFile["Input File/Report"] --> FormatDetection["Format Detection"]
        FormatDetection --> BackendSelection["Backend Selection"]
        BackendSelection --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> RuleMatching["Rule Matching"]
        RuleMatching --> CapabilityDetection["Capability Detection"]
        CapabilityDetection --> ResultGeneration["Result Generation"]
    end
    
    subgraph "Feature Extraction Detail"
        FeatureExtraction --> FileFeatures["File Features"]
        FeatureExtraction --> CodeFeatures["Code Features (Static)"]
        FeatureExtraction --> BehaviorFeatures["Behavior Features (Dynamic)"]
        
        FileFeatures --> FM["Feature Matching"]
        CodeFeatures --> FM
        BehaviorFeatures --> FM
    end
```

Sources: [capa/main.py:710-753](), [capa/main.py:849-900]()

Feature extraction is the foundation upon which capa's capability detection is built. By providing a consistent interface across different file formats and analysis methods, it enables the rule matching engine to identify capabilities regardless of how the underlying data was obtained.

---

