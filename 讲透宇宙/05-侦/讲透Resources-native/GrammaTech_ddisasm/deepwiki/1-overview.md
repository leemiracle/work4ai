<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/ddisasm · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [doc/Makefile](doc/Makefile)
- [examples/asm_examples/ex_tls_local_exec/Makefile](examples/asm_examples/ex_tls_local_exec/Makefile)
- [examples/asm_examples/ex_tls_local_exec/ex_original.s](examples/asm_examples/ex_tls_local_exec/ex_original.s)
- [src/datalog/binary/elf/tls.dl](src/datalog/binary/elf/tls.dl)
- [tests/misc_test.py](tests/misc_test.py)
- [version.txt](version.txt)

</details>



## Purpose and Scope

DDisasm is a fast and accurate binary disassembler that transforms executable binaries into reassemblable assembly code through sophisticated static analysis. This document covers the complete ddisasm system architecture, from binary parsing through datalog-based analysis to GTIRB intermediate representation generation.

For information about building and installing ddisasm, see [Getting Started](#2). For detailed analysis engine internals, see [Analysis Engine](#3). For binary format processing specifics, see [Binary Processing Pipeline](#4).

## Key Features and Capabilities

DDisasm distinguishes itself through several core capabilities that enable high-quality disassembly results:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Datalog-Based Analysis** | Uses Souffle declarative logic programming for disassembly rules and heuristics | [src/datalog/](/) |
| **Multi-Architecture Support** | Supports x86_32, x86_64, ARM32, ARM64, MIPS32 instruction sets | [src/datalog/arch/](/) |
| **Code Inference** | Identifies valid code blocks using weighted interval scheduling | [Code Inference System](#3.1) |
| **Symbolization** | Generates symbolic expressions for memory references and relocations | [Symbolization Process](#3.2) |
| **Control Flow Analysis** | Reconstructs control flow graphs and detects indirect branches | [Control Flow Analysis](#3.3) |
| **Binary Format Support** | Handles ELF and PE executables, libraries, and object files | [Binary Processing Pipeline](#4) |

Sources: [README.md:1-17](), [CHANGELOG.md:11-42]()

## System Architecture Overview

DDisasm employs a multi-stage pipeline that transforms binary executables into analyzable intermediate representations through sophisticated datalog-based static analysis.

### High-Level Data Flow

```mermaid
graph TB
    subgraph "Input Processing"
        BinaryFiles["Binary Files<br/>(ELF, PE, Archives)"]
        LIEF["LIEF Parser<br/>Library"]
        FormatReaders["Format Readers<br/>(ElfReader, PeReader)"]
    end
    
    subgraph "Intermediate Representation"
        GTIRB["GTIRB IR<br/>(Modules, Sections<br/>Symbols, AuxData)"]
        DataLoaders["Data Loaders<br/>(InstructionLoader<br/>DataLoader, SectionLoader)"]
    end
    
    subgraph "Analysis Engine"
        SouffleEngine["Souffle Datalog<br/>Analysis Engine"]
        CodeInference["Code Inference<br/>(Block Detection<br/>Conflict Resolution)"]
        Symbolization["Symbolization<br/>(Expression Generation<br/>Pointer Analysis)"]
        CFGAnalysis["CFG Analysis<br/>(Control Flow<br/>Function Boundaries)"]
    end
    
    subgraph "Output Generation"
        EnhancedGTIRB["Enhanced GTIRB<br/>(Analysis Results)"]
        PPrinter["gtirb-pprinter<br/>Assembly Generation"]
        OutputFormats["Output Formats<br/>(Assembly, Binary<br/>JSON, GTIRB)"]
    end
    
    BinaryFiles --> LIEF
    LIEF --> FormatReaders
    FormatReaders --> GTIRB
    GTIRB --> DataLoaders
    DataLoaders --> SouffleEngine
    
    SouffleEngine --> CodeInference
    SouffleEngine --> Symbolization
    SouffleEngine --> CFGAnalysis
    
    CodeInference --> EnhancedGTIRB
    Symbolization --> EnhancedGTIRB
    CFGAnalysis --> EnhancedGTIRB
    
    EnhancedGTIRB --> PPrinter
    PPrinter --> OutputFormats
```

Sources: [README.md:8-17](), [CHANGELOG.md:98-137]()

### Core Technology Stack

```mermaid
graph TB
    subgraph "External Dependencies"
        Souffle["Souffle 2.4<br/>Datalog Engine"]
        LIEFLib["LIEF 0.16.6<br/>Binary Parser"]
        Capstone["Capstone 5.0.1<br/>Disassembler"]
        GTIRBLib["GTIRB<br/>IR Framework"]
        Boost["Boost Libraries<br/>C++ Extensions"]
    end
    
    subgraph "DDisasm Core Components"
        MainApp["Main Application<br/>(ddisasm executable)"]
        Disassembler["Disassembler<br/>(GtirbModuleDisassembler)"]
        DatalogPasses["Analysis Passes<br/>(DisassemblyPass<br/>FunctionInferencePass<br/>NoReturnPass)"]
        GTIRBDecoder["GTIRB Decoder<br/>(gtirb-decoder component)"]
    end
    
    subgraph "Analysis Rules"
        ArchRules["Architecture Rules<br/>(arm32_code_inference.dl<br/>x86_code_inference.dl<br/>mips32_code_inference.dl)"]
        BinaryRules["Binary Format Rules<br/>(elf/tls.dl<br/>pe/exceptions.dl)"]
        CoreRules["Core Analysis Rules<br/>(code_inference.dl<br/>symbolization.dl<br/>function_inference.dl)"]
    end
    
    Souffle --> DatalogPasses
    LIEFLib --> MainApp
    Capstone --> GTIRBDecoder
    GTIRBLib --> Disassembler
    Boost --> MainApp
    
    MainApp --> Disassembler
    Disassembler --> DatalogPasses
    DatalogPasses --> GTIRBDecoder
    
    DatalogPasses --> ArchRules
    DatalogPasses --> BinaryRules
    DatalogPasses --> CoreRules
```

Sources: [CHANGELOG.md:130-137](), [README.md:6](), [version.txt:1-3]()

## Binary Format and Architecture Support

DDisasm provides comprehensive support for modern binary formats and instruction set architectures through modular analysis components.

### Supported Binary Formats

| Format | Platform | File Types | Key Features |
|--------|----------|------------|--------------|
| **ELF** | Linux | Executables, Libraries (.so), Object files (.o), Archives (.a) | Full relocation support, TLS models, exception handling |
| **PE** | Windows | Executables (.exe), DLLs (.dll) | Import/export tables, SAFESEH, incremental linking |

### Supported Architectures

| Architecture | Instruction Set | Key Analysis Features |
|--------------|-----------------|----------------------|
| **x86_64** | Intel/AMD 64-bit | Complex addressing modes, SIMD instructions, RIP-relative addressing |
| **x86_32** | Intel/AMD 32-bit | Legacy addressing, dynamic TLS, thunk functions |
| **ARM64** | AArch64 | Page/offset addressing, Advanced SIMD, conditional execution |
| **ARM32** | ARMv7 | ARM/Thumb modes, literal pools, IT blocks |
| **MIPS32** | MIPS32 | Delay slots, big-endian support, jump tables |

Sources: [README.md:19-33](), [CHANGELOG.md:180](), [misc_test.py:27-60]()

## Main Analysis Workflow

DDisasm follows a systematic approach to binary analysis, progressing through distinct phases that build upon each other to produce accurate disassembly results.

### Analysis Pipeline Phases

```mermaid
graph TD
    subgraph "Phase 1: Binary Loading"
        BinaryParsing["Binary Parsing<br/>(LIEF + Format Readers)"]
        GTIRBCreation["GTIRB Creation<br/>(Sections, Symbols<br/>Initial Metadata)"]
        DataLoading["Data Loading<br/>(InstructionLoader<br/>DataLoader, SectionLoader)"]
    end
    
    subgraph "Phase 2: Code Inference"
        InstructionDecode["Instruction Decoding<br/>(Capstone Disassembly)"]
        BlockCandidates["Block Candidates<br/>(Heuristic Analysis)"]
        ConflictResolution["Conflict Resolution<br/>(Weighted Interval<br/>Scheduling)"]
    end
    
    subgraph "Phase 3: Symbolization"
        RelocationAnalysis["Relocation Analysis<br/>(GOT/PLT Processing)"]
        ExpressionGeneration["Expression Generation<br/>(Symbolic References)"]
        PointerReattribution["Pointer Reattribution<br/>(Address Resolution)"]
    end
    
    subgraph "Phase 4: Control Flow"
        CFGConstruction["CFG Construction<br/>(Edge Detection)"]
        FunctionBoundaries["Function Boundaries<br/>(Entry Point Detection)"]
        IndirectAnalysis["Indirect Analysis<br/>(Jump Tables, Calls)"]
    end
    
    BinaryParsing --> GTIRBCreation
    GTIRBCreation --> DataLoading
    DataLoading --> InstructionDecode
    
    InstructionDecode --> BlockCandidates
    BlockCandidates --> ConflictResolution
    ConflictResolution --> RelocationAnalysis
    
    RelocationAnalysis --> ExpressionGeneration
    ExpressionGeneration --> PointerReattribution
    PointerReattribution --> CFGConstruction
    
    CFGConstruction --> FunctionBoundaries
    FunctionBoundaries --> IndirectAnalysis
```

Sources: [CHANGELOG.md:109-128](), [misc_test.py:165-196]()

### Thread Local Storage (TLS) Analysis

DDisasm provides sophisticated analysis of Thread Local Storage patterns across multiple TLS models, demonstrating the depth of its binary understanding capabilities.

| TLS Model | Optimization Level | Key Analysis Features |
|-----------|-------------------|----------------------|
| **General Dynamic (GD)** | Dynamic TLS with GOT relocations | `tls_global_dynamic`, `__tls_get_addr` calls |
| **Local Dynamic (LD)** | Dynamic TLS with static offsets | `tls_local_dynamic`, `@DTPOFF` resolution |
| **Initial Executable (IE)** | Static TLS with GOT | `@GOTTPOFF` relocations, startup resolution |
| **Local Executable (LE)** | Static TLS, link-time | `@TPOFF` relocations, segment register analysis |
| **TLS Descriptors** | Optimized dynamic TLS | `tls_descriptor`, lazy relocation functions |

Sources: [src/datalog/binary/elf/tls.dl:24-173](), [CHANGELOG.md:125-147]()

## Testing and Quality Assurance

DDisasm maintains high reliability through comprehensive testing infrastructure that validates analysis accuracy across diverse binary types and architectures.

### Test Categories

| Test Suite | Purpose | Key Components |
|------------|---------|----------------|
| **End-to-End Tests** | Disassemble-reassemble validation | `end2end_test.py`, round-trip testing |
| **CFG Tests** | Control flow correctness | `cfg_test.py`, jump table verification |
| **Function Tests** | Function boundary accuracy | Function inference validation |
| **Architecture Tests** | ISA-specific analysis | ARM, x86, MIPS test cases |
| **Binary Format Tests** | ELF/PE processing | Symbol handling, relocation processing |

Sources: [misc_test.py:27-958](), [CHANGELOG.md:168-183]()

DDisasm represents a sophisticated approach to binary analysis that combines the precision of formal logic programming with practical engineering solutions for real-world binary analysis challenges.

---

