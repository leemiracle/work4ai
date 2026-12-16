<!-- source: DeepWiki mcp.deepwiki.com · repo Soulghost/iblessing · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [iblessing/iblessing/main.cpp](iblessing/iblessing/main.cpp)

</details>



## Purpose and Scope

The `iblessing` project is an iOS security exploiting toolkit designed for comprehensive binary analysis of iOS applications. It provides a unified framework for **application information gathering**, **static analysis**, and **dynamic analysis** of Mach-O binaries through a two-stage architecture consisting of scanners and generators.

The toolkit operates as a command-line interface that orchestrates analysis workflows through specialized dispatchers, leveraging industry-standard disassembly and emulation engines. For detailed information about building and installation procedures, see [Getting Started](#2). For in-depth coverage of individual analysis modules, see [Analysis Modules](#4).

**Sources:** [README.md:12-14](), [README.md:16-24]()

## System Architecture Overview

The `iblessing` architecture follows a layered design where a CLI orchestrator coordinates analysis through specialized dispatchers that leverage a core analysis library integrated with external engines.

**CLI Orchestration and Mode Dispatch**

```mermaid
graph TB
    subgraph "CLI Interface"
        MAIN["main.cpp<br/>CLI Orchestrator"]
        ARGPARSE["ArgumentParser<br/>Command Line Processing"]
        REGISTRY["PluginRegistry<br/>Plugin Management"]
    end
    
    subgraph "Dispatch Layer"
        SD["ScannerDispatcher<br/>Scanner Coordination"]
        GD["GeneratorDispatcher<br/>Generator Coordination"] 
        TM["TestManager<br/>Test Execution"]
    end
    
    subgraph "Core Analysis Engine"
        CORE["iblessing-core.dylib/.so<br/>Analysis Library"]
        VM["VirtualMemoryV2<br/>Memory Emulation"]
        OBJC["ObjcRuntime<br/>Runtime Analysis"]
        MACHO["MachO Parser<br/>Binary Parsing"]
    end
    
    subgraph "External Engines"
        UE["Unicorn Engine<br/>CPU Emulation"]
        CE["Capstone Engine<br/>Disassembly"]
        KE["Keystone Engine<br/>Assembly"]
    end
    
    MAIN --> ARGPARSE
    MAIN --> REGISTRY
    MAIN --> SD
    MAIN --> GD  
    MAIN --> TM
    
    SD --> CORE
    GD --> CORE
    
    CORE --> VM
    CORE --> OBJC
    CORE --> MACHO
    
    VM --> UE
    OBJC --> CE
    MACHO --> CE
    
    CORE --> KE
```

The system entry point in [main.cpp:26-265]() processes command-line arguments and dispatches to one of three operational modes: `scan`, `generator`, or `test`. The `ScannerDispatcher` coordinates binary analysis scanners, while the `GeneratorDispatcher` processes scanner reports to produce actionable outputs such as IDA scripts and web servers.

**Sources:** [iblessing/iblessing/main.cpp:26-265](), [README.md:149-169]()

## Core Component Relationships

The `iblessing-core` library serves as the foundation for all analysis operations, providing memory management, Objective-C runtime introspection, and integration with external analysis engines.

**Core Library Architecture**

```mermaid
graph TD
    subgraph "iblessing-core Library Structure"
        subgraph "Memory Management"
            VM2["VirtualMemoryV2<br/>Memory Emulation"]
            DYLD["DyldSimulator<br/>Symbol Binding"]
        end
        
        subgraph "Runtime Analysis"
            OBJC_RT["ObjcRuntime<br/>Class/Method Analysis"]
            SYMTAB["SymbolTable<br/>Symbol Management"]
        end
        
        subgraph "Binary Processing"
            MACHO_PARSER["MachO Parser<br/>Binary Structure"]
            ARM64_DISASM["ARM64Disassembler<br/>Instruction Analysis"]
        end
        
        subgraph "Scanner Framework"
            SCANNER_BASE["Scanner<br/>Base Analysis Class"]
            SCANNER_CTX["ScannerContext<br/>Analysis State"]
        end
        
        subgraph "Generator Framework"
            GENERATOR_BASE["Generator<br/>Report Processing"]
            SERIAL_MGR["SerializationManager<br/>Output Formatting"]
        end
    end
    
    subgraph "External Dependencies"
        UNICORN["libunicorn.a<br/>CPU Emulation"]
        CAPSTONE["libcapstone.a<br/>Disassembly Engine"]
        KEYSTONE["libkeystone.a<br/>Assembly Engine"]
    end
    
    VM2 --> UNICORN
    ARM64_DISASM --> CAPSTONE
    OBJC_RT --> CAPSTONE
    DYLD --> SYMTAB
    
    SCANNER_BASE --> VM2
    SCANNER_BASE --> OBJC_RT
    SCANNER_BASE --> ARM64_DISASM
    
    GENERATOR_BASE --> SERIAL_MGR
    SCANNER_CTX --> SCANNER_BASE
```

The core library exposes a plugin-based architecture where scanners inherit from a base `Scanner` class and generators extend a base `Generator` class. The `ScannerContext` manages analysis state and working directories, while external engines provide low-level disassembly and emulation capabilities.

**Sources:** [README.md:19-23](), [iblessing/iblessing/main.cpp:42](), [iblessing/iblessing/main.cpp:116-133]()

## Analysis Workflow and Data Flow

The `iblessing` system implements a two-stage pipeline where scanners analyze Mach-O binaries to produce structured reports, which generators then transform into various output formats.

**Scanner to Generator Pipeline**

```mermaid
graph LR
    subgraph "Input Stage"
        BINARY["Mach-O Binary<br/>iOS Application"]
        ARGS["CLI Arguments<br/>--mode scan<br/>--identifier scanner-id<br/>--file binary-path"]
    end
    
    subgraph "Scan Stage"
        DISPATCH["ScannerDispatcher.start()<br/>Scanner Coordination"]
        LOAD["Binary Loading<br/>Memory Mapping"]
        ANALYZE["Scanner Analysis<br/>Dynamic/Static Execution"]
        REPORT["Report Generation<br/>.iblessing.txt output"]
    end
    
    subgraph "Generate Stage"
        GEN_DISPATCH["GeneratorDispatcher.start()<br/>Generator Coordination"]
        PROCESS["Report Processing<br/>Data Transformation"]
        OUTPUT["Output Generation<br/>Scripts/Servers/Statistics"]
    end
    
    subgraph "Output Formats"
        IDA["IDA Python Scripts<br/>Cross-reference injection"]
        SERVER["Web Query Server<br/>127.0.0.1:2345"]
        STATS["Analysis Statistics<br/>Usage reporting"]
    end
    
    BINARY --> DISPATCH
    ARGS --> DISPATCH
    
    DISPATCH --> LOAD
    LOAD --> ANALYZE
    ANALYZE --> REPORT
    
    REPORT --> GEN_DISPATCH
    GEN_DISPATCH --> PROCESS
    PROCESS --> OUTPUT
    
    OUTPUT --> IDA
    OUTPUT --> SERVER
    OUTPUT --> STATS
```

The workflow begins when [main.cpp:150-246]() processes scan mode arguments and instantiates a `ScannerDispatcher`. Scanners perform binary analysis using Unicorn engine emulation and Capstone disassembly, generating structured reports. These reports can then be processed by generators to produce IDA scripts for reverse engineering, web servers for interactive analysis, or statistical summaries.

**Sources:** [iblessing/iblessing/main.cpp:150-246](), [README.md:334-409](), [README.md:473-502]()

## Built-in Analysis Modules

The toolkit includes specialized scanners for different aspects of iOS binary analysis, each targeting specific attack surfaces and reverse engineering needs.

**Scanner Specialization Matrix**

| Scanner Type | Identifier | Primary Function | Output Format |
|--------------|------------|------------------|---------------|
| **ObjcMethodXrefScanner** | `objc-msg-xref` | Dynamic `objc_msgSend` call tracing | Method cross-reference chains |
| **ObjcClassXrefScanner** | `objc-class-xref` | Static class reference detection | Class usage locations |
| **SymbolWrapperScanner** | `symbol-wrapper` | Function wrapper detection | Wrapper function mappings |
| **AppInfoScanner** | `app-info` | Application metadata extraction | Bundle information and URLs |
| **ObjcUnserializationScanner** | `predicate` | NSPredicate vulnerability detection | SQL injection surfaces |

**Generator Output Matrix**

| Generator Type | Identifier | Input Source | Output Format |
|----------------|------------|--------------|---------------|
| **IDAObjMsgXREFGenerator** | `ida-objc-msg-xref` | `objc-msg-xref` reports | IDA Python cross-reference scripts |
| **ObjcMsgXrefServerGenerator** | `objc-msg-xref-server` | `objc-msg-xref` reports | HTTP query server on port 2345 |
| **IDASymbolWrapperGenerator** | `ida-symbol-wrapper-naming` | `symbol-wrapper` reports | IDA function renaming scripts |
| **StatisticsGenerator** | `objc-msg-xref-statistic` | `objc-msg-xref` reports | Usage statistics and metrics |

The most sophisticated scanner, `objc-msg-xref`, uses Unicorn engine emulation to trace Objective-C method calls dynamically, supporting anti-wrapper detection to identify function call obfuscation patterns commonly used in iOS applications.

**Sources:** [README.md:153-159](), [README.md:164-169](), [README.md:25-34]()

---

