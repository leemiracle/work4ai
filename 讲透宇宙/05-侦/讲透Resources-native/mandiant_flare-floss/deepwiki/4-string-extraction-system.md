<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 4 String Extraction System · fetched 2026-11-16 -->

# String Extraction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/api_hooks.py](floss/api_hooks.py)
- [floss/const.py](floss/const.py)
- [floss/decoding_manager.py](floss/decoding_manager.py)
- [floss/function_argument_getter.py](floss/function_argument_getter.py)
- [floss/main.py](floss/main.py)
- [floss/string_decoder.py](floss/string_decoder.py)
- [floss/utils.py](floss/utils.py)

</details>



## Purpose and Scope

The String Extraction System in FLARE-FLOSS is responsible for identifying and extracting various types of strings from binary files. Unlike simple string utilities, FLOSS can recover strings that are:

- Encoded or obfuscated
- Constructed on the stack at runtime
- Built in tight loops
- Dynamically decoded by functions

This document describes the architecture, components, and functionality of the String Extraction System. For information about language-specific string extraction, see [Language-Specific Extraction](#5).

## Overview of String Types

FLOSS extracts four main types of strings:

| String Type | Description | Extraction Method |
|-------------|-------------|-------------------|
| Static Strings | Plain ASCII and UTF-16LE strings found directly in the binary | Direct byte pattern matching |
| Stack Strings | Strings constructed on the stack at runtime | Memory monitoring during emulation |
| Tight Strings | Special form of stack strings, decoded in tight loops | Targeted loop emulation |
| Decoded Strings | Strings that are decoded by functions in the binary | Function identification, context extraction, and emulation |

Additionally, FLOSS supports language-specific string extraction for Go and Rust binaries, which have unique string storage mechanisms.

Sources: [floss/main.py:86-90]()

## Architecture

The String Extraction System is the core component of FLOSS, orchestrating the identification and extraction of various string types.

**String Extraction System Architecture**
```mermaid
flowchart TD
    subgraph "String Extraction System"
        direction LR
        Binary["Binary Input"] --> Loader["Binary Loader"]
        Loader --> StringAnalyzer["String Analyzer"]
        
        StringAnalyzer --> StaticExtractor["Static String Extractor"]
        StringAnalyzer --> StackExtractor["Stack String Extractor"]
        StringAnalyzer --> TightExtractor["Tight String Extractor"]
        StringAnalyzer --> DecodedExtractor["Decoded String Extractor"]
        
        StaticExtractor --> ResultCollector["Result Collector"]
        StackExtractor --> ResultCollector
        TightExtractor --> ResultCollector
        DecodedExtractor --> ResultCollector
        
        DecodedExtractor --> FunctionIdentifier["Decoding Function Identifier"]
        FunctionIdentifier --> EmulationDriver["Emulation Driver"]
        EmulationDriver --> APHooks["API Hooks"]
        EmulationDriver --> MemoryMonitor["Memory Monitor"]
        MemoryMonitor --> DeltaExtractor["Memory Delta Extractor"]
        DeltaExtractor --> StringParser["String Parser"]
        StringParser --> ResultCollector
        
        ResultCollector --> ResultDocument["Result Document"]
        
        subgraph "Emulation Framework"
            EmulationDriver
            APHooks
            MemoryMonitor
            DeltaExtractor
        end
    end
```

Sources: [floss/main.py:563-823](), [floss/string_decoder.py:138-189](), [floss/decoding_manager.py:147-221]()

## String Extraction Process

The following diagram illustrates how the String Extraction System processes a binary file to extract strings.

**String Extraction Process Flow**
```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant Static as "Static Extractor"
    participant Stack as "Stack Extractor"
    participant Tight as "Tight Extractor"
    participant Decoder as "String Decoder"
    participant Result as "Result Document"
    
    User->>Main: Analyze binary
    Main->>Static: Extract static strings
    Static-->>Main: Return static strings
    
    alt Language Specific Extraction
        Main->>Main: Identify language (Go/Rust)
        Main->>Main: Extract language-specific strings
    end
    
    alt Stack Strings Enabled
        Main->>Stack: Extract stack strings
        Stack-->>Main: Return stack strings
    end
    
    alt Tight Strings Enabled
        Main->>Tight: Extract tight strings
        Tight-->>Main: Return tight strings
    end
    
    alt Decoded Strings Enabled
        Main->>Decoder: Identify decoding functions
        Decoder->>Decoder: Extract function contexts
        Decoder->>Decoder: Emulate functions
        Decoder->>Decoder: Extract memory deltas
        Decoder->>Decoder: Parse strings from memory changes
        Decoder-->>Main: Return decoded strings
    end
    
    Main->>Result: Collect all strings
    Result-->>User: Return results
```

Sources: [floss/main.py:510-836]()

## Static String Extraction

Static string extraction is the most straightforward process in FLOSS. It scans the binary file directly for ASCII and UTF-16LE strings.

**Static String Extraction Process**
```mermaid
flowchart LR
    Binary["Binary File"] --> Mapper["Memory Mapper"]
    Mapper --> Extractor["ASCII/Unicode Extractor"]
    Extractor --> Filter["String Filter"]
    Filter --> StringList["Static String List"]
```

The process includes:

1. **Memory Mapping**: The binary file is memory-mapped for efficient access
2. **Pattern Matching**: Both ASCII and UTF-16LE patterns are searched
3. **Filtering**: Potential false positives and known artifacts are removed
4. **Length Validation**: Only strings meeting the minimum length requirement are kept

Static string extraction is performed even when other extraction methods are disabled, as these strings are used for language identification.

Sources: [floss/utils.py:601-619](), [floss/utils.py:274-300]()

## Stack String Extraction

Stack strings are created when a program builds strings on the stack at runtime, often to evade static analysis. FLOSS identifies and extracts these strings through emulation.

**Stack String Extraction Process**
```mermaid
flowchart TD
    Binary["Binary File"] --> VivLoader["Vivisect Workspace Loader"]
    VivLoader --> Functions["Function Selector"]
    Functions --> Emulator["Function Emulator"]
    Emulator --> StackMonitor["Stack Memory Monitor"]
    StackMonitor --> StringExtractor["String Pattern Matcher"]
    StringExtractor --> StackStrings["Stack String List"]
    
    subgraph "Emulation Support"
        APIHooks["API Hooks"] -.-> Emulator
        MemoryMap["Memory Management"] -.-> Emulator
    end
```

The process works by:

1. **Function Selection**: Identifies candidate functions for analysis
2. **Emulation Setup**: Creates an emulator with stack memory initialized
3. **Function Emulation**: Executes the function code in the emulator
4. **Stack Monitoring**: Monitors the stack memory for changes during execution
5. **String Extraction**: Extracts string patterns from the stack memory

Stack string extraction is particularly effective for malware that constructs strings character by character to avoid detection.

Sources: [floss/main.py:763-778]()

## Tight String Extraction

Tight strings are a specialized form of stack strings that are constructed in tight loops (small, frequently executed code sections). These are often used for encoding/decoding operations.

**Tight String Extraction Process**
```mermaid
flowchart TD
    Binary["Binary Input"] --> VivWorkspace["Vivisect Workspace"]
    VivWorkspace --> TightFunctions["Tight Loop Function Identifier"]
    TightFunctions --> Emulator["Function Emulator"]
    Emulator --> LoopDetector["Tight Loop Detector"]
    LoopDetector --> MemoryMonitor["Memory Monitor"]
    MemoryMonitor --> StringExtractor["String Pattern Matcher"]
    StringExtractor --> TightStrings["Tight String List"]
```

Key aspects of tight string extraction:

1. **Tight Loop Identification**: Functions containing small, repetitive loops are identified
2. **Targeted Emulation**: These functions are emulated with special attention to the loops
3. **Memory Monitoring**: Changes to memory during loop execution are tracked
4. **Pattern Detection**: String patterns constructed by the loops are extracted

Tight string extraction requires less computational resources than full decoded string extraction while still capturing many obfuscation techniques.

Sources: [floss/main.py:780-791]()

## Decoded String Extraction

Decoded string extraction is the most sophisticated capability of FLOSS. It identifies potential string decoding functions, extracts the contexts in which they are called, emulates their execution, and captures the decoded strings from memory.

**Decoded String Extraction System**
```mermaid
flowchart TD
    Binary["Binary Input"] --> Features["Feature Extraction"]
    Features --> FunctionIdentifier["Decoding Function Identifier"]
    FunctionIdentifier --> ContextExtractor["Decoding Context Extractor"]
    ContextExtractor --> EmulationDriver["Emulation Driver"]
    EmulationDriver --> MemoryMonitor["Memory Monitor"]
    MemoryMonitor --> DeltaExtractor["Memory Delta Extractor"]
    DeltaExtractor --> StringParser["String Parser"]
    StringParser --> DecodedStrings["Decoded String List"]
    
    subgraph "Function Selection Features"
        NzXOR["Non-zeroing XOR"]
        Moves["Memory Moves"]
        LoopStructs["Loop Structures"]
        TightLoops["Tight Loops"]
        FuncCalls["Function Calls"]
        XrefCount["XRef Count"]
    end
    
    Features --> FunctionSelection["Function Selection"]
    FunctionSelection --> TopFunctions["Top Scoring Functions"]
    
    NzXOR -.-> FunctionSelection
    Moves -.-> FunctionSelection
    LoopStructs -.-> FunctionSelection
    TightLoops -.-> FunctionSelection
    FuncCalls -.-> FunctionSelection
    XrefCount -.-> FunctionSelection
    
    TopFunctions --> EmulationDriver
```

The process includes these key steps:

1. **Feature Extraction**: Analyzes functions for characteristics of string decoders
2. **Function Scoring**: Ranks functions based on their likelihood of being decoders
3. **Context Extraction**: Identifies arguments and state for each call to candidate functions
4. **Function Emulation**: Executes candidate functions with extracted contexts
5. **Memory Differencing**: Compares memory before and after function execution
6. **String Extraction**: Identifies string patterns in changed memory regions

This approach allows FLOSS to recover strings from sophisticated obfuscation techniques found in malware.

Sources: [floss/string_decoder.py:138-189](), [floss/decoding_manager.py:147-221](), [floss/function_argument_getter.py:63-138]()

## Emulation Framework

The emulation framework is the engine that powers stack, tight, and decoded string extraction. It provides a controlled environment to execute binary code and observe its effects on memory.

**Emulation Framework Architecture**
```mermaid
flowchart TD
    FunctionCode["Function Code"] --> Emulator["Vivisect Emulator"]
    Emulator --> VirtMem["Virtual Memory Manager"]
    Emulator --> VCPU["Virtual CPU"]
    
    subgraph "API Hook System"
        direction LR
        ApiHooks["API Hook Manager"]
        MemAllocHook["Memory Allocation Hooks"]
        StringHook["String Function Hooks"]
        FreeHook["Memory Free Hooks"]
        IOHook["I/O Function Hooks"]
    end
    
    ApiHooks --> Emulator
    
    Monitor["Execution Monitor"] --> Emulator
    Monitor --> DeltaCollector["Memory Delta Collector"]
    
    DeltaCollector --> MemDiff["Memory Differencing"]
    MemDiff --> StringExtract["String Extraction"]
    
    VCPU --> StateSnapshot["CPU State Snapshots"]
    VirtMem --> MemSnapshot["Memory Snapshots"]
    
    StateSnapshot --> PreState["Pre-Execution State"]
    MemSnapshot --> PreMem["Pre-Execution Memory"]
    
    StateSnapshot --> PostState["Post-Execution State"]
    MemSnapshot --> PostMem["Post-Execution Memory"]
    
    PreState --> Delta["State Delta"]
    PreMem --> Delta
    PostState --> Delta
    PostMem --> Delta
    
    Delta --> StringExtract
```

Key components of the emulation framework:

1. **Vivisect Emulator**: Provides CPU and memory emulation
2. **Virtual Memory Manager**: Handles memory mapping and access
3. **API Hook System**: Simulates common library functions
4. **Execution Monitor**: Tracks execution and collects snapshots
5. **Memory Delta Collector**: Identifies changes in memory
6. **String Extraction**: Finds string patterns in changed memory

The emulation framework allows FLOSS to observe how malware manipulates strings at runtime without actually executing the malware.

Sources: [floss/utils.py:115-127](), [floss/api_hooks.py:48-414](), [floss/decoding_manager.py:121-221]()

## Integration with FLOSS

The String Extraction System is integrated with the FLOSS main module, which orchestrates the overall string extraction process.

**Integration Flow**
```mermaid
flowchart TD
    CLI["CLI Interface"] --> Main["main.py"]
    Main --> LoadViv["Load Binary in Vivisect"]
    LoadViv --> LangID["Language Identification"]
    
    LangID --> EnabledChecks{"Check Enabled\nExtraction Types"}
    
    EnabledChecks -->|Static| StaticExtract["Extract Static Strings"]
    EnabledChecks -->|Stack| StackExtract["Extract Stack Strings"]
    EnabledChecks -->|Tight| TightExtract["Extract Tight Strings"]
    EnabledChecks -->|Decoded| DecodedExtract["Extract Decoded Strings"]
    
    StaticExtract --> Results["Result Collection"]
    StackExtract --> Results
    TightExtract --> Results
    DecodedExtract --> Results
    
    LangID -->|Go/Rust| LangExtract["Extract Language-Specific Strings"]
    LangExtract --> Results
    
    Results --> Document["Result Document"]
    Document --> Renderer["Result Renderer"]
    Renderer -->|JSON| JSONOut["JSON Output"]
    Renderer -->|Text| TextOut["Text Output"]
```

The integration process:

1. **User Input Processing**: CLI arguments determine which extraction types to enable
2. **Binary Loading**: The target file is loaded and analyzed using Vivisect
3. **Language Detection**: The binary's programming language is identified
4. **Extraction Pipeline**: Enabled extraction methods are executed in sequence
5. **Result Collection**: All extracted strings are collected in a Result Document
6. **Output Rendering**: Results are formatted according to user specifications

Each extraction type can be enabled or disabled through command-line arguments, allowing users to customize the analysis based on their needs.

Sources: [floss/main.py:510-836]()

## Performance Considerations

String extraction, especially for decoded strings, can be computationally intensive. FLOSS implements several optimizations to maintain reasonable performance:

| Optimization | Description |
|--------------|-------------|
| Function Selection | Only analyzes functions likely to be string decoders |
| Emulation Limits | Restricts the number of instructions executed per function |
| Early Termination | Stops emulation early if a function is unlikely to produce more strings |
| Memory Limits | Prevents excessive memory allocation during emulation |
| API Hooking | Simulates common API functions instead of emulating their code |

For large binaries or files with many potential decoding functions, the extraction process can take significant time. Users can selectively enable only the string types they need to improve performance.

Sources: [floss/string_decoder.py:120-135](), [floss/const.py:25-37](), [floss/decoding_manager.py:96-107]()

## Conclusion

The String Extraction System is the core technology behind FLOSS's ability to extract obfuscated strings from malware. By combining static analysis, emulation, and heuristic-based function identification, it can recover strings that would be invisible to conventional string utilities.

This capability is critical for malware analysis, as strings often contain crucial information about a malware's purpose, command and control infrastructure, and behaviors. By making these strings accessible, FLOSS helps analysts understand and combat malicious software more effectively.

---

