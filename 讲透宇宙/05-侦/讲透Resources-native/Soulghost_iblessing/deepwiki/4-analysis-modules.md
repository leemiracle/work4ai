<!-- source: DeepWiki mcp.deepwiki.com · repo Soulghost/iblessing · page 4 Analysis Modules · fetched 2026-11-16 -->

# Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing/builtin/scanner/AppInfoScanner.mm](iblessing/iblessing/builtin/scanner/AppInfoScanner.mm)
- [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp](iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp)
- [iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp](iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp)
- [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp](iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp)
- [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.hpp](iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.hpp)
- [iblessing/iblessing/builtin/scanner/SymbolXREFScanner.cpp](iblessing/iblessing/builtin/scanner/SymbolXREFScanner.cpp)
- [iblessing/iblessing/main.cpp](iblessing/iblessing/main.cpp)

</details>



Analysis Modules form the core analytical capabilities of iblessing, providing a plugin-based framework for performing different types of binary analysis on iOS applications. The system is organized around two main component types: **Scanners** that extract information from binaries, and **Generators** that transform scanner results into actionable outputs like IDA scripts and analysis reports.

For detailed information about the scanner framework implementation, see [Scanner Framework](#4.1). For generator-specific functionality, see [Generator Framework](#4.3). For core library integration details, see [Core Library (iblessing-core)](#3.2).

## System Architecture

The Analysis Modules system operates through a dispatcher-based architecture where the CLI orchestrates analysis through specialized dispatchers that manage scanner and generator execution.

### Analysis Module Flow

```mermaid
graph TD
    CLI["main.cpp<br/>CLI Entry Point"] --> Parser["ArgumentParser<br/>Command Processing"]
    Parser --> ModeSwitch{"Mode Selection"}
    
    ModeSwitch -->|scan| ScannerDispatcher["ScannerDispatcher<br/>Scanner Orchestration"]
    ModeSwitch -->|generator| GeneratorDispatcher["GeneratorDispatcher<br/>Generator Orchestration"]
    
    ScannerDispatcher --> ScannerRegistry["Scanner Registry<br/>Plugin Registration"]
    GeneratorDispatcher --> GeneratorRegistry["Generator Registry<br/>Plugin Registration"]
    
    ScannerRegistry --> ObjcScanners["Objective-C Scanners"]
    ScannerRegistry --> SymbolScanners["Symbol Scanners"] 
    ScannerRegistry --> SecurityScanners["Security Scanners"]
    ScannerRegistry --> AppScanners["App Info Scanners"]
    
    GeneratorRegistry --> IDAGenerators["IDA Script Generators"]
    GeneratorRegistry --> ServerGenerators["Web Server Generators"]
    GeneratorRegistry --> StatsGenerators["Statistics Generators"]
    
    ObjcScanners --> Reports["Analysis Reports<br/>.iblessing.txt"]
    SymbolScanners --> Reports
    SecurityScanners --> Reports
    AppScanners --> Reports
    
    Reports --> IDAGenerators
    Reports --> ServerGenerators
    Reports --> StatsGenerators
```

Sources: [iblessing/iblessing/main.cpp:26-265]()

### Scanner Registration and Discovery

The system uses a constructor-based registration mechanism where scanners automatically register themselves at program startup:

```mermaid
graph LR
    Constructor["__attribute__((constructor))<br/>Static Registration"] --> ScannerDispatcher["ScannerDispatcher::getInstance()"]
    ScannerDispatcher --> RegisterCall["registerScanner(id, factory)"]
    RegisterCall --> Factory["Lambda Factory Function"]
    Factory --> Instance["Scanner Instance Creation"]
    
    CLI_List["CLI --list"] --> ScannerDispatcher
    ScannerDispatcher --> AllScanners["allScanners()"]
    AllScanners --> Display["Scanner ID + Description Display"]
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:73-78](), [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:21-26](), [iblessing/iblessing/builtin/scanner/AppInfoScanner.mm:21-26]()

## Built-in Scanner Types

The system provides several categories of specialized scanners for different analysis tasks:

| Scanner Category | Scanner ID | Purpose | Key Techniques |
|-----------------|------------|---------|----------------|
| **Objective-C Analysis** | `objc-msg-xref` | Method cross-reference analysis | Unicorn emulation, dynamic tracing |
| | `objc-class-xref` | Class cross-reference analysis | Static disassembly, pattern matching |
| **Symbol Analysis** | `symbol-wrapper` | Function wrapper detection | Control flow analysis, call graph |
| | `symbol-xref` | Function cross-reference analysis | Static analysis, symbol resolution |
| **Security Analysis** | `objc-unserialization` | Unsafe deserialization detection | Pattern matching, vulnerability scanning |
| **Application Analysis** | `app-info` | Metadata and configuration extraction | Plist parsing, string analysis |

### Objective-C Analysis Scanners

The `ObjcMethodXrefScanner` represents the most sophisticated scanner, using CPU emulation to trace method calls dynamically:

```mermaid
graph TD
    Start["ObjcMethodXrefScanner::start()"] --> MemLoad["Memory::createFromMachO()"]
    MemLoad --> ObjcLoad["ObjC Runtime Loading"]
    ObjcLoad --> MethodEnum["Method Enumeration"]
    
    MethodEnum --> ThreadPool["pthread Worker Pool"]
    ThreadPool --> UnicornSetup["Unicorn Engine Setup"]
    UnicornSetup --> Hooks["Register Instruction Hooks"]
    
    Hooks --> Emulation["CPU Emulation Loop"]
    Emulation --> MsgSendDetect["objc_msgSend Detection"]
    MsgSendDetect --> CallTrace["Method Call Tracing"]
    CallTrace --> StateManager["ProgramStateManager<br/>Branch Tracking"]
    
    StateManager --> MethodChain["MethodChain Generation"]
    MethodChain --> Serialization["ObjcMethodChainSerializationManager"]
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:1075-1200](), [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:832-915]()

### Symbol Analysis Scanners

The `SymbolWrapperScanner` identifies function wrappers that obscure direct symbol calls:

```mermaid
graph TD
    SymbolWrapper["SymbolWrapperScanner::start()"] --> MemCreate["Memory::createFromMachO()"]
    MemCreate --> SymbolExpr["Parse symbols= option"]
    SymbolExpr --> WrapperAnalyser["SimpleWrapperAnalyser::create()"]
    
    WrapperAnalyser --> TargetSet["Set targetSymbols"]
    TargetSet --> Analysis["wrapperAnalyser->start()"]
    Analysis --> AntiWrapper["Generate antiWrapper mapping"]
    
    AntiWrapper --> Serialize["SymbolWrapperSerializationManager"]
    Serialize --> Output["_wrapper-graph.iblessing.txt"]
```

Sources: [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:28-61]()

## Scanner Framework Integration

All scanners inherit from the base `Scanner` class and integrate with the core library components:

```mermaid
graph TB
    BaseScanner["Scanner Base Class"] --> Implementation["Concrete Scanner Implementation"]
    Implementation --> MachO["macho: MachO Context"]
    Implementation --> Memory["memory: Memory Manager"]
    Implementation --> ObjC["objc: ObjC Runtime"]
    
    MachO --> SymbolTable["SymbolTable Access"]
    Memory --> VirtualMemory["VirtualMemoryV2"]
    ObjC --> RuntimeInfo["ObjcClassRuntimeInfo"]
    
    Implementation --> Options["options: map<string, string>"]
    Implementation --> Paths["inputPath, outputPath, fileName"]
    
    Options --> Configuration["Scanner-specific Configuration"]
    Paths --> OutputGen["Report Generation"]
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:9-42](), [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:9-19]()

## Analysis Techniques and Engine Integration

The scanners leverage multiple analysis engines for comprehensive binary analysis:

```mermaid
graph LR
    Scanner["Scanner Instance"] --> UnicornEng["Unicorn Engine<br/>CPU Emulation"]
    Scanner --> CapstoneEng["Capstone Engine<br/>Disassembly"]
    Scanner --> KeystoneEng["Keystone Engine<br/>Assembly"]
    
    UnicornEng --> DynamicTrace["Dynamic Execution Tracing"]
    UnicornEng --> StateMan["Program State Management"] 
    UnicornEng --> MemEmu["Memory Emulation"]
    
    CapstoneEng --> StaticAnal["Static Code Analysis"]
    CapstoneEng --> InsnDecode["Instruction Decoding"]
    CapstoneEng --> ControlFlow["Control Flow Analysis"]
    
    DynamicTrace --> CallChains["Method Call Chains"]
    StaticAnal --> XRefDetect["Cross-Reference Detection"]
    MemEmu --> RuntimeSim["ObjC Runtime Simulation"]
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:24-42](), [iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp:74-153]()

## Scanner Output and Serialization

Scanners produce structured output files that generators can process:

| Output Type | File Pattern | Content | Used By |
|-------------|--------------|---------|---------|
| Method Chains | `*_method-chain.iblessing.txt` | Objective-C method call sequences | IDA script generators |
| Call Snapshots | `*_method-call-snapshot.iblessing.txt` | Method call state snapshots | Analysis tools |
| Wrapper Graphs | `*_wrapper-graph.iblessing.txt` | Function wrapper mappings | Symbol analysis |
| App Info | `*_info.iblessing.txt` | Application metadata and configurations | Security assessment |

The serialization system uses specialized managers for different data types:

```mermaid
graph TD
    ScannerOutput["Scanner Analysis Results"] --> ChainSerial["ObjcMethodChainSerializationManager"]
    ScannerOutput --> SnapshotSerial["ObjcMethodCallSnapshotSerializationManager"] 
    ScannerOutput --> WrapperSerial["SymbolWrapperSerializationManager"]
    
    ChainSerial --> ChainFile["method-chain.iblessing.txt"]
    SnapshotSerial --> SnapshotFile["method-call-snapshot.iblessing.txt"]
    WrapperSerial --> WrapperFile["wrapper-graph.iblessing.txt"]
    
    ChainFile --> Generators["Generator Framework"]
    SnapshotFile --> Generators
    WrapperFile --> Generators
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:29-30](), [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:52-57]()

---

