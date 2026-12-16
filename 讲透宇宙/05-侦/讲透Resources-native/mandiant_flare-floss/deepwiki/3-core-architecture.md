<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/api_hooks.py](floss/api_hooks.py)
- [floss/const.py](floss/const.py)
- [floss/decoding_manager.py](floss/decoding_manager.py)
- [floss/features/extract.py](floss/features/extract.py)
- [floss/function_argument_getter.py](floss/function_argument_getter.py)
- [floss/identify.py](floss/identify.py)
- [floss/main.py](floss/main.py)
- [floss/render/default.py](floss/render/default.py)
- [floss/render/json.py](floss/render/json.py)
- [floss/results.py](floss/results.py)
- [floss/string_decoder.py](floss/string_decoder.py)
- [floss/tightstrings.py](floss/tightstrings.py)
- [floss/utils.py](floss/utils.py)

</details>



This document describes the overall architecture of FLARE-FLOSS (FireEye Labs Obfuscated String Solver), including its major components, data flow, and how these components interact to extract obfuscated strings from binary files. For specific implementation details about individual string extraction techniques, see [String Extraction System](#4).

## Overview

FLARE-FLOSS is designed with a modular architecture that enables the extraction of four main types of strings:
1. Static strings: directly readable ASCII and UTF-16LE strings in the binary
2. Stack strings: strings constructed on the stack at runtime
3. Tight strings: special form of stack strings, decoded in tight loops
4. Decoded strings: strings created by runtime decoding functions

The system also has specialized support for language-specific string extraction from binaries written in Go, Rust, and preliminary support for .NET.

```mermaid
graph TB
    subgraph "FLOSS Core Architecture"
        CLI["CLI Interface<br/>main.py"]
        BinaryProcessor["Binary Processor"]
        AnalysisEngine["Analysis Engine"]
        StringExtractors["String Extractors"]
        ResultsManager["Results Manager"]
        OutputRenderers["Output Renderers"]
        
        CLI --> BinaryProcessor
        BinaryProcessor --> AnalysisEngine
        AnalysisEngine --> StringExtractors
        StringExtractors --> ResultsManager
        ResultsManager --> OutputRenderers
        
        subgraph "Analysis Engine"
            VivisectWorkspace["Vivisect Workspace"]
            LangDetector["Language Detector"]
            FunctionAnalyzer["Function Analyzer"]
            DecodingIdentifier["Decoding Function Identifier"]
            
            VivisectWorkspace --> LangDetector
            VivisectWorkspace --> FunctionAnalyzer
            FunctionAnalyzer --> DecodingIdentifier
        end
        
        subgraph "String Extractors"
            StaticExtractor["Static String Extractor"]
            StackExtractor["Stack String Extractor"]
            TightExtractor["Tight String Extractor"]
            DecodingExtractor["Decoding String Extractor"]
            LangExtractor["Language-Specific Extractor"]
            
            LangDetector -.-> LangExtractor
            DecodingIdentifier -.-> DecodingExtractor
        end
    end
```

Sources: [floss/main.py](), [floss/utils.py](), [floss/string_decoder.py](), [floss/stackstrings.py](), [floss/tightstrings.py]()

## Core Components

### Main Orchestrator (main.py)

The `main.py` module orchestrates the entire FLOSS workflow. It processes command-line arguments, initializes components, manages the analysis, and coordinates the output rendering.

Key responsibilities include:
- Parsing command-line arguments
- Loading the binary file
- Configuring the analysis based on user options
- Initializing the Vivisect workspace
- Detecting the programming language of the binary
- Orchestrating string extraction
- Collecting and formatting results

Sources: [floss/main.py:510-836]()

### Analysis Engine

The Analysis Engine is responsible for examining the binary and identifying potential string decoding functions. It consists of several key components:

1. **Vivisect Workspace**: Provides disassembly and program analysis capabilities
2. **Language Detector**: Identifies the programming language of the binary
3. **Function Analyzer**: Analyzes functions to extract features
4. **Decoding Function Identifier**: Identifies potential string decoding routines

```mermaid
graph TD
    subgraph "Analysis Engine Details"
        BinaryFile["Binary File"]
        VivisectWorkspace["Vivisect Workspace<br/>(load_vw)"]
        LangDetector["Language Detector<br/>(identify_language_and_version)"]
        FunctionAnalyzer["Function Analyzer<br/>(find_decoding_function_features)"]
        DecodingIdentifier["Decoding Identifier<br/>(get_top_functions)"]
        
        BinaryFile --> VivisectWorkspace
        VivisectWorkspace --> LangDetector
        VivisectWorkspace --> FunctionAnalyzer
        FunctionAnalyzer --> DecodingIdentifier
        
        subgraph "Function Analysis"
            ExtractFeatures["Extract Features<br/>(extract_function_features)"]
            CalculateScores["Calculate Scores<br/>(get_function_score_weighted)"]
            
            ExtractFeatures --> CalculateScores
        end
        
        FunctionAnalyzer --> ExtractFeatures
    end
```

Sources: [floss/main.py:416-456](), [floss/identify.py:128-200](), [floss/language/identify.py]()

### String Extraction Subsystem

FLOSS employs multiple extraction techniques to find different types of strings:

1. **Static String Extractor**: Extracts strings directly from the binary file
2. **Stack String Extractor**: Identifies strings constructed on the stack during function execution
3. **Tight String Extractor**: Specializes in finding strings created in tight loops
4. **Decoding String Extractor**: Emulates potential decoding functions to extract decoded strings
5. **Language-Specific Extractors**: Specialized extractors for Go, Rust, and other languages

```mermaid
graph LR
    subgraph "String Extraction System"
        Binary["Binary File"]
        
        subgraph "Extraction Techniques"
            Static["Static String Extraction<br/>(get_static_strings)"]
            Stack["Stack String Extraction<br/>(extract_stackstrings)"]
            Tight["Tight String Extraction<br/>(extract_tightstrings)"]
            Decoded["Decoded String Extraction<br/>(decode_strings)"]
            LangSpecific["Language-Specific Extraction"]
        end
        
        Binary --> Static
        Binary --> Stack
        Binary --> Tight
        Binary --> Decoded
        Binary --> LangSpecific
        
        subgraph "Decoded String Extraction Details"
            DecodingIdentify["Identify Decoders<br/>(get_top_functions)"]
            DecodingEmulate["Emulate Functions<br/>(emulate_function)"]
            DecodingExtract["Extract Strings<br/>(extract_delta_bytes)"]
            
            DecodingIdentify --> DecodingEmulate
            DecodingEmulate --> DecodingExtract
        end
        
        Decoded --> DecodingIdentify
    end
```

Sources: [floss/string_decoder.py:138-189](), [floss/main.py:675-822]()

### Emulation System

The emulation system is a central component for dynamic string extraction techniques. It uses CPU emulation to trace execution and monitor memory changes.

Key components:
- **Emulator**: Based on Vivisect's emulator with customizations
- **Emulator Driver**: Controls emulation execution flow
- **API Hooks**: Simulates API behavior during emulation
- **Decoding Manager**: Manages emulation of potential decoding functions
- **Memory Monitors**: Tracks memory changes during emulation

```mermaid
graph TB
    subgraph "Emulation System"
        EmulatorInit["Emulator Initialization<br/>(make_emulator)"]
        EmulationDriver["Emulation Driver<br/>(DebuggerEmulatorDriver)"]
        ApiHooks["API Hooks<br/>(defaultHooks)"]
        DeltaCollector["Delta Collector<br/>(DeltaCollectorHook)"]
        MemoryDiff["Memory Differencing<br/>(memdiff)"]
        
        EmulatorInit --> EmulationDriver
        EmulationDriver --> ApiHooks
        EmulationDriver --> DeltaCollector
        DeltaCollector --> MemoryDiff
        
        subgraph "API Hooks"
            MemAlloc["Memory Allocation<br/>(MemoryAllocationHook)"]
            MemFree["Memory Free<br/>(MemoryFreeHook)"]
            StringOps["String Operations<br/>(StrlenHook, MemcpyHook)"]
            ExitHandling["Exit/Exception<br/>(ExitExceptionHook)"]
        end
        
        ApiHooks --> MemAlloc
        ApiHooks --> MemFree
        ApiHooks --> StringOps
        ApiHooks --> ExitHandling
    end
```

Sources: [floss/utils.py:115-126](), [floss/decoding_manager.py:147-221](), [floss/api_hooks.py:48-435]()

### Results Processing

After extraction, FLOSS processes and organizes the results:

1. **Result Document**: Central data structure containing all extraction results
2. **Metadata**: Information about the analysis (runtime, binary details)
3. **Strings Collection**: Organized by string type
4. **Rendering System**: Formats results for output (text or JSON)

```mermaid
graph TD
    subgraph "Results and Rendering"
        StringResults["String Results"]
        ResultDocument["Result Document<br/>(ResultDocument)"]
        Renderer["Results Renderer"]
        Output["Output (Text/JSON)"]
        
        StringResults --> ResultDocument
        ResultDocument --> Renderer
        Renderer --> Output
        
        subgraph "Result Document Structure"
            Metadata["Metadata"]
            Analysis["Analysis Configuration"]
            Strings["Strings Collections"]
            
            Metadata --- Analysis
            Analysis --- Strings
        end
        
        subgraph "Renderers"
            TextRenderer["Text Renderer<br/>(render/default.py)"]
            JSONRenderer["JSON Renderer<br/>(render/json.py)"]
        end
        
        Renderer --> TextRenderer
        Renderer --> JSONRenderer
    end
```

Sources: [floss/results.py:57-320](), [floss/render/default.py:330-380](), [floss/render/json.py:22-44]()

## Detailed Data Flow

The following diagram illustrates the complete data flow through the FLARE-FLOSS system, from binary input to final output:

```mermaid
flowchart TD
    subgraph "FLOSS Execution Flow"
        Input["Binary Input"]
        ParseArgs["Parse Arguments<br/>(make_parser)"]
        LoadBinary["Load Binary<br/>(load_vw)"]
        DetectLang["Detect Language<br/>(identify_language_and_version)"]
        
        Input --> ParseArgs
        ParseArgs --> LoadBinary
        LoadBinary --> DetectLang
        
        subgraph "String Extraction"
            Static["Extract Static Strings<br/>(get_static_strings)"]
            LangSpecific["Extract Language-Specific<br/>(language/go/extract.py, language/rust/extract.py)"]
            IdentifyDecoders["Identify Decoding Functions<br/>(find_decoding_function_features)"]
            StackStrings["Extract Stack Strings<br/>(extract_stackstrings)"]
            TightStrings["Extract Tight Strings<br/>(extract_tightstrings)"]
            DecodedStrings["Extract Decoded Strings<br/>(decode_strings)"]
        end
        
        DetectLang --> Static
        DetectLang --> LangSpecific
        DetectLang --> IdentifyDecoders
        
        IdentifyDecoders --> StackStrings
        IdentifyDecoders --> TightStrings
        IdentifyDecoders --> DecodedStrings
        
        subgraph "Results Processing"
            CollectResults["Collect Results<br/>(ResultDocument)"]
            RenderResults["Render Results<br/>(render)"]
            OutputResults["Output Results"]
        end
        
        Static --> CollectResults
        LangSpecific --> CollectResults
        StackStrings --> CollectResults
        TightStrings --> CollectResults
        DecodedStrings --> CollectResults
        
        CollectResults --> RenderResults
        RenderResults --> OutputResults
    end
```

Sources: [floss/main.py:510-836](), [floss/string_decoder.py:138-189](), [floss/results.py:222-227]()

## Key Classes and Data Structures

### Important Data Structures

1. **ResultDocument** - The main data container for all analysis results
   - Contains metadata, analysis configuration, and extracted strings
   - Used to organize and track all found strings

2. **String Types** - FLOSS uses specialized classes for different string types:
   - `StaticString`: Strings extracted directly from the binary
   - `StackString`: Strings constructed on the stack
   - `TightString`: Special form of stack strings
   - `DecodedString`: Strings created by decoding functions

3. **Analysis Configuration** - Controls which string types to extract
   - Allows enabling/disabling specific extraction techniques

```mermaid
classDiagram
    class ResultDocument {
        +Metadata metadata
        +Analysis analysis
        +Strings strings
    }
    
    class Metadata {
        +String file_path
        +String version
        +int imagebase
        +int min_length
        +Runtime runtime
        +String language
        +String language_version
    }
    
    class Analysis {
        +bool enable_static_strings
        +bool enable_stack_strings
        +bool enable_tight_strings
        +bool enable_decoded_strings
        +Functions functions
    }
    
    class Strings {
        +List~StackString~ stack_strings
        +List~TightString~ tight_strings
        +List~DecodedString~ decoded_strings
        +List~StaticString~ static_strings
        +List~StaticString~ language_strings
    }
    
    class StringBase {
        +String string
        +StringEncoding encoding
    }
    
    class StaticString {
        +String string
        +int offset
        +StringEncoding encoding
    }
    
    class StackString {
        +int function
        +String string
        +StringEncoding encoding
        +int program_counter
        +int stack_pointer
        +int original_stack_pointer
        +int offset
        +int frame_offset
    }
    
    class DecodedString {
        +int address
        +AddressType address_type
        +String string
        +StringEncoding encoding
        +int decoded_at
        +int decoding_routine
    }
    
    ResultDocument *-- Metadata
    ResultDocument *-- Analysis
    ResultDocument *-- Strings
    
    Strings *-- StaticString
    Strings *-- StackString
    Strings *-- DecodedString
    
    StringBase <|-- StaticString
    StringBase <|-- StackString
    StringBase <|-- DecodedString
```

Sources: [floss/results.py:57-227]()

### Emulation Components

1. **Emulator** - Provides CPU and memory emulation for dynamic analysis
   - Customized Vivisect emulator to handle specific needs

2. **Delta Collection** - Tracks memory changes during emulation
   - `Snapshot`: Captures memory state at a point in time
   - `Delta`: Compares before/after states to detect changes

3. **API Hooks** - Simulates API behavior during emulation
   - Mimics memory allocation, string operations, etc.

Sources: [floss/decoding_manager.py:72-222](), [floss/api_hooks.py:48-435]()

## Integration with External Components

FLOSS relies on several external libraries, with Vivisect being the most critical dependency:

1. **Vivisect** - Provides disassembly, program analysis, and emulation
   - Used to create a workspace for the binary
   - Provides emulation capabilities for dynamic analysis

2. **Viv_utils** - Helper utilities for working with Vivisect
   - Simplifies interaction with Vivisect API

3. **Rich** - Used for formatting console output
   - Enhances readability of text output

Sources: [floss/main.py:28-36](), [floss/render/default.py:22-25]()

## Conclusion

FLARE-FLOSS's architecture is designed to be modular and extensible, allowing for the implementation of various string extraction techniques. The core workflow involves loading a binary, identifying potential string decoding functions through feature analysis, emulating those functions to extract obfuscated strings, and finally presenting the results in a readable format.

The system's strength lies in its ability to combine static and dynamic analysis techniques to extract different types of obfuscated strings that would be missed by traditional string extraction tools.

---

