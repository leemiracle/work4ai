# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/Makefile](doc/Makefile)
- [src/Main.cpp](src/Main.cpp)

</details>



This guide covers the installation, basic usage, and core workflow of ddisasm. It provides practical instructions for disassembling binaries and understanding ddisasm's input/output formats. For details about the internal analysis algorithms, see [Analysis Engine](#3). For comprehensive information about binary format processing, see [Binary Processing Pipeline](#4).

## Overview

Ddisasm is a fast and accurate disassembler that converts binary executables into reassemblable assembly code. It uses Datalog-based static analysis to identify code locations, generate symbolic expressions, and infer function boundaries. The tool processes ELF and PE binaries across multiple architectures (x86, ARM, MIPS) and outputs results in the GTIRB intermediate representation format.

## Installation

### Docker Installation

The simplest way to run ddisasm is using the pre-built Docker image:

```bash
docker pull grammatech/ddisasm:latest
```

Start an interactive container with your files mounted:

```bash
docker run -v $PWD/examples:/examples -it grammatech/ddisasm:latest
```

The Docker image includes ddisasm along with `gtirb-pprinter` for generating assembly output and rewritten binaries.

Sources: [README.md:36-48]()

## Basic Workflow

### High-Level Process Flow

```mermaid
flowchart TD
    Binary["Binary File<br/>(ELF, PE)"] --> Docker["Docker Container<br/>grammatech/ddisasm"]
    Docker --> CLI["ddisasm command<br/>Main.cpp:main()"]
    CLI --> GtirbBuilder["GtirbBuilder::read()<br/>Binary Parsing"]
    GtirbBuilder --> IR["GTIRB IR<br/>(*.gtirb)"]
    IR --> Analysis["Analysis Pipeline<br/>Souffle Datalog"]
    Analysis --> Enhanced["Enhanced GTIRB<br/>with Analysis Results"]
    Enhanced --> Outputs{Output Options}
    Outputs --> IRFile["GTIRB File<br/>(--ir)"]
    Outputs --> JSONFile["JSON File<br/>(--json)"]
    Outputs --> ASMFile["Assembly File<br/>(--asm)"]
    Outputs --> PPrinter["gtirb-pprinter<br/>Binary Generation"]
    PPrinter --> NewBinary["Rewritten Binary"]
```

### Command-Line Interface Structure

```mermaid
flowchart LR
    subgraph "Main.cpp Command Processing"
        Args["Command Line Arguments"] --> BoostPO["boost::program_options<br/>Parser"]
        BoostPO --> VM["po::variables_map<br/>Parsed Options"]
        VM --> Validation["Parameter Validation<br/>checkOutputParamIsWritable()"]
    end
    
    subgraph "Core Processing Pipeline"
        Validation --> GtirbRead["GtirbBuilder::read()<br/>Binary Loading"]
        GtirbRead --> PipelineSetup["AnalysisPipeline<br/>Configuration"]
        PipelineSetup --> PassExecution["Analysis Pass Execution<br/>DisassemblyPass, SccPass, etc."]
    end
    
    subgraph "Output Generation"
        PassExecution --> IROutput["GTIRB IR Output<br/>(--ir flag)"]
        PassExecution --> JSONOutput["JSON Output<br/>(--json flag)"] 
        PassExecution --> ASMOutput["PrettyPrinter<br/>(--asm flag)"]
    end
```

Sources: [Main.cpp:126-456](), [README.md:58-87]()

## Command-Line Interface

### Essential Options

| Option | Purpose | Example |
|--------|---------|---------|
| `--ir <file>` | Output GTIRB intermediate representation | `ddisasm binary --ir output.gtirb` |
| `--asm <file>` | Output assembly listing | `ddisasm binary --asm output.s` |
| `--json <file>` | Output GTIRB in JSON format | `ddisasm binary --json output.json` |
| `--threads <n>` | Set number of analysis threads | `ddisasm binary --threads 4` |
| `--debug-dir <dir>` | Generate debugging CSV files | `ddisasm binary --debug-dir ./debug` |

### Analysis Control Options

| Option | Purpose | Impact |
|--------|---------|--------|
| `--no-analysis` | Skip disassembly, only parse binary | Fast GTIRB creation without analysis |
| `--skip-function-analysis` | Skip function boundary inference | Faster analysis, less precise functions |
| `--ignore-errors` | Continue on disassembly errors | Allows processing of problematic binaries |
| `--self-diagnose` | Use relocations for validation | Quality assessment using relocation data |

Sources: [Main.cpp:132-166]()

## Supported Formats

### Binary Formats and Architectures

| Binary Format | Architectures | Status |
|---------------|---------------|--------|
| ELF (Linux) | x86_32, x86_64, ARM32, ARM64, MIPS32 | Full support |
| PE (Windows) | x86_32, x86_64, ARM32, ARM64 | Full support |
| Archives | All supported architectures | Multi-module processing |

### Input/Output Format Flow

```mermaid
flowchart TD
    subgraph "Input Formats"
        ELF["ELF Binaries<br/>Executables, Libraries"]
        PE["PE Binaries<br/>Windows Executables, DLLs"]
        Archive["Archive Files<br/>Static Libraries"]
    end
    
    subgraph "Processing Pipeline" 
        LIEF["LIEF Library<br/>Binary Parsing"]
        Readers["Format Readers<br/>ElfReader, PeReader<br/>ArchiveReader"]
        GTIRB["GTIRB Creation<br/>GtirbBuilder::read()"]
    end
    
    subgraph "Output Formats"
        IROut["GTIRB IR<br/>Binary Format"]
        JSONOut["GTIRB JSON<br/>Human Readable"]
        ASMOut["Assembly Files<br/>Reassemblable Code"]
        BinaryOut["Rewritten Binaries<br/>via gtirb-pprinter"]
    end
    
    ELF --> LIEF
    PE --> LIEF
    Archive --> LIEF
    LIEF --> Readers
    Readers --> GTIRB
    GTIRB --> IROut
    GTIRB --> JSONOut
    GTIRB --> ASMOut
    ASMOut --> BinaryOut
```

Sources: [README.md:19-33](), [Main.cpp:91-102]()

## Basic Usage Examples

### Simple Disassembly

```bash
# Disassemble binary to GTIRB format
ddisasm /path/to/binary --ir binary.gtirb

# Generate assembly listing
ddisasm /path/to/binary --asm binary.s

# Output both GTIRB and assembly
ddisasm /path/to/binary --ir binary.gtirb --asm binary.s
```

### Complete Workflow Example

```bash
# Start container with examples
docker run -v $PWD/examples:/examples -it grammatech/ddisasm:latest

# Build example binary
cd /examples/ex1
gcc ex.c -o ex

# Disassemble to GTIRB
ddisasm ex --ir ex.gtirb

# Generate assembly listing
ddisasm ex --asm ex.s

# Create rewritten binary using gtirb-pprinter
gtirb-pprinter ex.gtirb -b ex_rewritten

# Manual reassembly from generated assembly
gcc -nostartfiles ex.s -o ex_manual
```

### Advanced Analysis Options

```bash
# Multi-threaded analysis with debugging
ddisasm large_binary --ir output.gtirb --threads 8 --debug-dir ./debug

# Skip function analysis for faster processing
ddisasm binary --ir output.gtirb --skip-function-analysis

# Generate JSON output for programmatic processing  
ddisasm binary --json output.json
```

Sources: [README.md:58-87](), [Main.cpp:276-327]()

## Analysis Pipeline Overview

### Main Execution Flow

The analysis pipeline in ddisasm follows this sequence controlled by `main()`:

1. **Binary Loading**: `GtirbBuilder::read()` parses the input binary using LIEF library
2. **Pipeline Configuration**: `AnalysisPipeline` is configured with analysis passes
3. **Pass Execution**: Sequential execution of analysis passes per module
4. **Output Generation**: Results written in requested formats (GTIRB, JSON, assembly)

### Key Analysis Passes

| Pass Class | Purpose | Controlled By |
|------------|---------|---------------|
| `DisassemblyPass` | Core Souffle-based analysis | Always executed |
| `SccPass` | Strongly connected component analysis | `--skip-function-analysis` |
| `NoReturnPass` | No-return function identification | `--skip-function-analysis` |  
| `FunctionInferencePass` | Function boundary refinement | `--skip-function-analysis` |

Sources: [Main.cpp:276-286](), [Main.cpp:319-327]()

## Output Options

### GTIRB Intermediate Representation

GTIRB (GrammaTech Intermediate Representation for Binaries) is ddisasm's primary output format. It contains:

- **Modules**: Binary components with associated metadata
- **Sections**: Code and data sections with addresses
- **Symbols**: Named locations and symbolic expressions  
- **AuxData**: Analysis results and auxiliary information

### Pretty-Printed Assembly

The `--asm` option generates reassemblable assembly code via integration with `gtirb_pprint::PrettyPrinter`. The assembly includes:

- Symbolic references instead of hard-coded addresses
- Proper section directives and alignment
- Debug information (with `--debug` flag)
- CFI directives (unless `--no-cfi-directives`)

Sources: [Main.cpp:359-448]()

## Next Steps

After completing basic disassembly, you can:

- **Programmatic Analysis**: Use GTIRB APIs to analyze the intermediate representation programmatically
- **Binary Rewriting**: Modify the GTIRB and regenerate binaries using gtirb-pprinter  
- **Custom Analysis**: Extend the analysis with custom Souffle rules (see [Analysis Engine](#3))
- **Advanced Features**: Explore function inference, exception handling, and architecture-specific analysis

For detailed information about the analysis algorithms, see [Analysis Engine](#3). For binary format specifics, see [Binary Processing Pipeline](#4). For development and customization, see [Development Guide](#6).

Sources: [README.md:64-88]()

---

# Page: Analysis Engine

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datalog/basic_function_inference.dl](src/datalog/basic_function_inference.dl)
- [src/datalog/cfg.dl](src/datalog/cfg.dl)
- [src/datalog/code_inference.dl](src/datalog/code_inference.dl)
- [src/datalog/code_inference_postprocess.dl](src/datalog/code_inference_postprocess.dl)
- [src/datalog/data_access_analysis.dl](src/datalog/data_access_analysis.dl)
- [src/datalog/debug_stats.dl](src/datalog/debug_stats.dl)
- [src/datalog/main.dl](src/datalog/main.dl)
- [src/datalog/relative_jump_tables.dl](src/datalog/relative_jump_tables.dl)
- [src/datalog/self_diagnose.dl](src/datalog/self_diagnose.dl)
- [src/datalog/symbolization.dl](src/datalog/symbolization.dl)
- [src/datalog/use_def_analysis.dl](src/datalog/use_def_analysis.dl)
- [src/datalog/value_analysis.dl](src/datalog/value_analysis.dl)

</details>



## Purpose and Scope

The Analysis Engine is the core intelligence of ddisasm, implemented as a sophisticated multi-phase Datalog analysis system using the Souffle engine. This system transforms raw binary instructions into a comprehensive understanding of program structure, including code blocks, symbolic expressions, control flow graphs, and function boundaries.

This document covers the overall analysis architecture and pipeline coordination. For specific details on individual analysis phases, see [Code Inference System](#3.1), [Symbolization Process](#3.2), [Control Flow Analysis](#3.3), and [Architecture Support](#3.4). For information about the broader application framework that orchestrates these analyses, see [Application Framework](#5).

## Analysis Pipeline Architecture

The analysis engine operates through a carefully orchestrated multi-phase pipeline where each phase builds upon the results of previous phases. The main coordination occurs in `main.dl`, which defines the overall structure and includes all analysis modules.

### Multi-Phase Analysis Flow

```mermaid
flowchart TD
    INPUT["Binary Instructions<br/>(from GTIRB)"] --> PHASE1
    
    subgraph PHASE1["Phase 1: Code Inference"]
        CI["code_inference.dl<br/>Block Detection"]
        CI --> CIP["code_inference_postprocess.dl<br/>Block Refinement"]
        CIP --> CFG["cfg.dl<br/>Control Flow Graph"]
    end
    
    subgraph PHASE2["Phase 2: Analysis Foundation"]
        UDA["use_def_analysis.dl<br/>Def-Use Chains"]
        VA["value_analysis.dl<br/>Value Propagation"]
        DAA["data_access_analysis.dl<br/>Memory Access Patterns"]
        BDA["boundary_value_analysis.dl<br/>Boundary Detection"]
    end
    
    subgraph PHASE3["Phase 3: Symbolization"]
        SYM["symbolization.dl<br/>Symbol Resolution"]
        PR["pointer_reattribution.dl<br/>Address Analysis"]
        JT["relative_jump_tables.dl<br/>Jump Table Detection"]
    end
    
    subgraph PHASE4["Phase 4: Function Analysis"]
        FI["basic_function_inference.dl<br/>Function Boundaries"]
        STA["register_type_analysis.dl<br/>Type Inference"]
    end
    
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4
    PHASE4 --> OUTPUT["Enhanced GTIRB<br/>with Analysis Results"]
    
    subgraph ARCH["Architecture Support"]
        ARCHMOD["arch/arch.dl<br/>ISA Abstractions"]
        ARM64["arch/arm64_*.dl"]
        ARM32["arch/arm32_*.dl"] 
        X86["arch/x86_*.dl"]
        MIPS["arch/mips_*.dl"]
    end
    
    ARCH --> PHASE1
    ARCH --> PHASE2
    ARCH --> PHASE3
```

Sources: [src/datalog/main.dl:23-141](), [src/datalog/code_inference.dl:30-49](), [src/datalog/symbolization.dl:24-54]()

### Core Analysis Components

The analysis engine is built around several key Datalog components that work together to understand binary structure:

```mermaid
graph TD
    subgraph CORE["Core Predicates"]
        CODE["code(EA)"]
        BLOCK["block(Block)"]
        CIB["code_in_block(EA,Block)"]
        INST["instruction(EA,Size,...)"]
    end
    
    subgraph USEDEF["Def-Use Analysis"]
        DEF["def(EA,Reg)"]
        USED["used(EA,Reg,Index)"]
        DEFUSED["def_used(EA_def,Reg,EA_used,Index)"]
        REGDEFUSE["reg_def_use"]
    end
    
    subgraph VALUE["Value Analysis"]
        VALREG["value_reg(EA,Reg,...)"]
        BESTVR["best_value_reg(EA,Reg,...)"]
        CONSTVAL["const_value_reg_used(...)"]
    end
    
    subgraph SYMBOL["Symbolization"]
        SYMOP["symbolic_operand(EA,Index,Value,Type)"]
        SYMDATA["symbolic_data(EA,Size,Value)"]
        SYMEXPR["symbolic_expr(EA,Size,Symbol,Offset)"]
    end
    
    subgraph CFG_COMP["Control Flow"]
        CFGEDGE["cfg_edge(Src,Dest,...)"]
        JUMPTBL["jump_table(Src,Memory)"]
        RESOLVED["resolved_transfer(EA,Dest,Type)"]
    end
    
    CORE --> USEDEF
    CORE --> VALUE
    USEDEF --> VALUE
    VALUE --> SYMBOL
    SYMBOL --> CFG_COMP
    CORE --> CFG_COMP
```

Sources: [src/datalog/main.dl:218-224](), [src/datalog/use_def_analysis.dl:390-391](), [src/datalog/value_analysis.dl:66-67](), [src/datalog/symbolization.dl:74-84](), [src/datalog/cfg.dl:30-31]()

## Key Analysis Phases

### Phase 1: Code Inference

Code inference is the foundation of the analysis, responsible for identifying valid instruction sequences and organizing them into basic blocks. The main algorithm uses a multi-step approach:

1. **Invalid Instruction Detection**: Identifies definitely invalid instruction locations
2. **Block Candidate Generation**: Creates potential code blocks through recursive traversal
3. **Conflict Resolution**: Uses weighted interval scheduling to resolve overlapping blocks
4. **Block Refinement**: Post-processes blocks for optimal boundaries

```mermaid
graph TD
    subgraph CI["Code Inference Process"]
        INVALID["invalid(EA,Type)<br/>Invalid Instructions"]
        TARGETS["basic_target(EA)<br/>Entry Points"] 
        CANDIDATES["code_in_block_candidate(EA,Block)<br/>Potential Blocks"]
        REFINED["code_in_block_candidate_refined(EA,Block)<br/>Conflict-Free Blocks"]
        FINAL["code_in_block(EA,Block)<br/>Final Blocks"]
    end
    
    subgraph WIS["Weighted Interval Scheduling"]
        OVERLAP["block_overlap(...)<br/>Overlapping Blocks"]
        POINTS["block_points(...)<br/>Heuristic Scoring"]
        SCHEDULE["wis_schedule(...)<br/>Optimal Selection"]
    end
    
    INVALID --> TARGETS
    TARGETS --> CANDIDATES
    CANDIDATES --> REFINED
    OVERLAP --> POINTS
    POINTS --> SCHEDULE  
    SCHEDULE --> FINAL
    REFINED --> OVERLAP
```

Sources: [src/datalog/code_inference.dl:30-49](), [src/datalog/code_inference.dl:750-769](), [src/datalog/code_inference.dl:982-999]()

### Phase 2: Use-Def and Value Analysis

This phase builds the foundation for understanding data flow by tracking register definitions and uses, then propagating values through the program.

The `RegisterDefUse` component extends `AdvancedDefUsed` to handle register-specific analysis:

```mermaid
graph TD
    subgraph DEFUSE["Def-Use Analysis"]
        BASICDU["BasicDefUse<register>"]
        ADVDU["AdvancedDefUsed<register>"]
        REGDU["RegisterDefUse"]
        STACKDU["StackVarDefUse"]
    end
    
    subgraph VALUECOMP["Value Analysis Components"]
        VALEDGE["value_reg_edge(EA,Reg,EA_prev,Reg_prev,Mult,Offset)"]
        VALREG2["value_reg(EA,Reg,EA_from,Reg_from,Mult,Offset,Steps)"]
        BESTVR2["best_value_reg(EA,Reg,EA_from,Mult,Offset,Type)"]
    end
    
    BASICDU --> ADVDU
    ADVDU --> REGDU
    ADVDU --> STACKDU
    REGDU --> VALEDGE
    VALEDGE --> VALREG2
    VALREG2 --> BESTVR2
```

Sources: [src/datalog/use_def_analysis.dl:118-322](), [src/datalog/use_def_analysis.dl:323-416](), [src/datalog/value_analysis.dl:61-67]()

### Phase 3: Symbolization and Jump Table Detection

Symbolization creates symbolic expressions for addresses and constants, while jump table detection identifies indirect control transfer patterns.

The symbolization process uses multiple heuristics to distinguish between addresses and regular data:

- **Address Array Detection**: Identifies sequences of evenly-spaced pointers
- **Data Access Patterns**: Uses memory access analysis to validate pointer candidates  
- **Relocation Information**: Leverages binary metadata when available

```mermaid
graph TD
    subgraph SYMPROCESS["Symbolization Process"]
        SYMCAND["symbolic_operand_candidate(EA,Index,Dest,Type)"]
        SYMPOINTS["symbolic_operand_point(EA,Index,Points,Reason)"]
        SYMOP2["symbolic_operand(EA,Index,Value,Type)"]
        DATACAND["data_object_candidate(EA,Size,Type)"]
        DATAOBJ["data_object(EA,Size,Type)"]
    end
    
    subgraph JUMPTABLES["Jump Table Detection"]
        JTSTART["jump_table_start(EA,Size,TableStart,Ref,Scale)"]
        RJTE["relative_jump_table_entry(EA,TableStart,Size,Ref,Dest,Scale,Offset)"]
        JTCAND["jump_table_candidate_refined(EA,Size,Dest)"]
    end
    
    SYMCAND --> SYMPOINTS
    SYMPOINTS --> SYMOP2
    DATACAND --> DATAOBJ  
    SYMOP2 --> JTSTART
    DATAOBJ --> JTSTART
    JTSTART --> RJTE
    RJTE --> JTCAND
```

Sources: [src/datalog/symbolization.dl:180-356](), [src/datalog/symbolization.dl:558-880](), [src/datalog/relative_jump_tables.dl:259-294]()

### Phase 4: Control Flow Graph Construction

The final major phase constructs the control flow graph by connecting basic blocks through various types of edges:

- **Fallthrough edges**: Sequential execution between adjacent blocks
- **Direct edges**: Explicit jumps and calls with known targets  
- **Indirect edges**: Resolved through jump table and value analysis
- **Exception edges**: From exception handling metadata

```mermaid
graph TD
    subgraph CFGBUILD["CFG Construction"]
        FALLTHR["Fallthrough Edges<br/>may_fallthrough(From,To)"]
        DIRECT["Direct Transfers<br/>direct_jump/call(EA,Dest)"] 
        INDIRECT["Indirect Resolution<br/>resolved_transfer(EA,Dest,Type)"]
        EXCEPT["Exception Edges<br/>lsda_callsite_addresses(...)"]
    end
    
    subgraph CFGOUTPUT["CFG Output"]
        CFGEDGE2["cfg_edge(Src,Dest,Conditional,Indirect,Type)"]
        CFGSYM["cfg_edge_to_symbol(Src,Symbol,...)"]
        CFGTOP["cfg_edge_to_top(Src,...)"]
    end
    
    FALLTHR --> CFGEDGE2
    DIRECT --> CFGEDGE2
    INDIRECT --> CFGEDGE2
    EXCEPT --> CFGEDGE2
    INDIRECT --> CFGSYM
    INDIRECT --> CFGTOP
```

Sources: [src/datalog/cfg.dl:237-264](), [src/datalog/cfg.dl:111-154](), [src/datalog/cfg.dl:95-101]()

## Architecture Integration

The analysis engine achieves cross-architecture support through a clean abstraction layer defined in the `arch` component. Each supported architecture provides specific implementations of key predicates:

### Architecture-Specific Predicates

| Predicate Category | Purpose | Example Predicates |
|-------------------|---------|-------------------|
| Instruction Classification | Identify instruction types | `arch.call()`, `arch.jump()`, `arch.return()` |
| Register Operations | Abstract register usage | `arch.move_reg_reg()`, `arch.reg_arithmetic_operation()` |
| Memory Operations | Abstract memory access | `arch.load()`, `arch.store()`, `arch.pc_relative_addr()` |
| Control Flow | Architecture control flow | `arch.conditional()`, `arch.delay_slot()` |

```mermaid
graph TD
    subgraph ARCHBASE["Architecture Base"]
        ARCHCORE["arch/arch.dl<br/>Common Abstractions"]
    end
    
    subgraph ARCHIMPL["Architecture Implementations"] 
        ARM64IMPL["arch/arm64_*.dl<br/>ARM64-specific rules"]
        ARM32IMPL["arch/arm32_*.dl<br/>ARM32/Thumb rules"]
        X86IMPL["arch/x86_*.dl<br/>x86/x64 rules"]
        MIPSIMPL["arch/mips_*.dl<br/>MIPS32 rules"]
    end
    
    subgraph ANALYSIS["Analysis Modules"]
        CODINF["code_inference.dl"]
        SYMBOL["symbolization.dl"] 
        VALANA["value_analysis.dl"]
        CFGMOD["cfg.dl"]
    end
    
    ARCHCORE --> ARM64IMPL
    ARCHCORE --> ARM32IMPL
    ARCHCORE --> X86IMPL
    ARCHCORE --> MIPSIMPL
    
    ARM64IMPL --> ANALYSIS
    ARM32IMPL --> ANALYSIS
    X86IMPL --> ANALYSIS
    MIPSIMPL --> ANALYSIS
```

Sources: [src/datalog/main.dl:94-114](), [src/datalog/main.dl:96-113]()

## Error Handling and Diagnostics

The analysis engine includes comprehensive diagnostic capabilities to detect and report analysis issues:

### Analysis Validation

The engine provides several debugging and validation predicates:

- `block_still_overlap()`: Reports unresolved block conflicts
- `missing_relocation_handling()`: Identifies unprocessed relocations  
- `false_negative()` / `false_positive()`: Validates symbolization results
- `missed_jump_table()`: Reports potentially undetected jump tables

These diagnostics help identify analysis limitations and guide improvements to the heuristic system.

Sources: [src/datalog/code_inference.dl:107-109](), [src/datalog/debug_stats.dl:74-83](), [src/datalog/self_diagnose.dl:1-4](), [src/datalog/debug_stats.dl:54-62]()

---

# Page: Code Inference System

# Code Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datalog/basic_function_inference.dl](src/datalog/basic_function_inference.dl)
- [src/datalog/cfg.dl](src/datalog/cfg.dl)
- [src/datalog/code_inference.dl](src/datalog/code_inference.dl)
- [src/datalog/code_inference_postprocess.dl](src/datalog/code_inference_postprocess.dl)
- [src/datalog/data_access_analysis.dl](src/datalog/data_access_analysis.dl)
- [src/datalog/debug_stats.dl](src/datalog/debug_stats.dl)
- [src/datalog/main.dl](src/datalog/main.dl)
- [src/datalog/relative_jump_tables.dl](src/datalog/relative_jump_tables.dl)
- [src/datalog/self_diagnose.dl](src/datalog/self_diagnose.dl)
- [src/datalog/symbolization.dl](src/datalog/symbolization.dl)
- [src/datalog/use_def_analysis.dl](src/datalog/use_def_analysis.dl)
- [src/datalog/value_analysis.dl](src/datalog/value_analysis.dl)

</details>



The Code Inference System is ddisasm's core algorithm for identifying valid instructions and organizing them into code blocks. It distinguishes executable code from data in binary sections, resolves overlapping instruction candidates using sophisticated heuristics, and produces the fundamental `code_in_block`, `block`, and `code` predicates that form the foundation for all subsequent analysis phases.

For control flow graph construction that builds on code inference results, see [Control Flow Analysis](#3.3). For the symbolization process that operates on the identified code blocks, see [Symbolization Process](#3.2).

## System Architecture

The code inference system operates through a multi-phase pipeline that transforms raw instruction candidates into verified code blocks:

```mermaid
graph TD
    subgraph "Phase 1: Block Discovery"
        A["invalid instructions"] --> B["must_fallthrough backward traversal"]
        C["basic_target discovery"] --> D["may_fallthrough forward traversal"]
        E["after_end linear sweep"] --> F["code_in_block_candidate"]
    end
    
    subgraph "Phase 2: Data Block Generation"
        F --> G["data_block_candidate"]
        G --> H["relative_address jump tables"]
    end
    
    subgraph "Phase 3: Block Refinement"
        H --> I["common_tail removal"]
        I --> J["code_in_block_candidate_refined"]
    end
    
    subgraph "Phase 4: Conflict Resolution"
        J --> K["known_block propagation"]
        K --> L["impossible_block identification"]
        L --> M["unresolved_block scoring"]
    end
    
    subgraph "Phase 5: Weighted Interval Scheduling"
        M --> N["block_points assignment"]
        N --> O["wis_schedule algorithm"]
        O --> P["final_block selection"]
    end
    
    P --> Q["code_in_block output"]
    P --> R["block output"]
    P --> S["code output"]
```

Sources: [src/datalog/code_inference.dl:30-49]()

## Block Discovery and Candidate Generation

The system begins by identifying potential code locations through multiple discovery mechanisms:

### Basic Targets and Entry Points

The `basic_target` predicate identifies starting addresses for code exploration from various sources including known code addresses, relocations, entry points, and symbol information:

```mermaid
graph LR
    subgraph "Target Sources"
        A["known_code"] 
        B["relative_address"]
        C["address_in_data with relocations"]
        D["entry_point"]
        E["defined_symbol"]
        F["fde_addresses"]
    end
    
    A --> G["basic_target"]
    B --> G
    C --> G  
    D --> G
    E --> G
    F --> G
    
    G --> H["possible_target"]
    H --> I["code_in_block_candidate"]
```

Sources: [src/datalog/code_inference.dl:310-356](), [src/datalog/code_inference.dl:426-433]()

### Forward and Backward Traversal

The system performs both forward and backward traversals to build a comprehensive set of code block candidates:

| Traversal Type | Predicate | Purpose |
|---------------|-----------|---------|
| Forward | `may_fallthrough` | Explore potential execution paths |
| Backward | `must_fallthrough` | Propagate invalidity constraints |
| Linear | `after_end` | Sweep after no-fallthrough blocks |

The traversal rules distinguish between different types of control flow edges:

- **must_fallthrough**: Conservative edges for sequential execution
- **may_fallthrough**: Potential edges including conditional branches  
- **likely_fallthrough**: Conditional jumps that typically continue

Sources: [src/datalog/code_inference.dl:115-181](), [src/datalog/code_inference.dl:444-470]()

## Weighted Interval Scheduling Algorithm

When multiple overlapping block candidates exist, the system employs a weighted interval scheduling algorithm to select the optimal non-overlapping set:

```mermaid
graph TD
    subgraph "WIS Algorithm Components"
        A["unresolved_interval"] --> B["interval sorting by end address"]
        B --> C["wis_schedule computation"]
        C --> D["optimal_interval selection"]
    end
    
    subgraph "Scoring System"  
        E["block_heuristic"] --> F["block_points calculation"]
        G["negative_block_heuristic"] --> F
        F --> H["block_total_points"]
    end
    
    subgraph "Interval Types"
        I["padding blocks (type 0-1)"]
        J["code blocks (type 2-3)"] 
        K["data blocks (type 4)"]
    end
    
    H --> A
    I --> L["type_ordering_map"]
    J --> L
    K --> L
    L --> A
```

The algorithm implementation uses dynamic programming with the recurrence relation:
- `wis_schedule(i) = max(wis_schedule(i-1), weight(i) + wis_schedule(prev_non_overlapping(i)))`

Sources: [src/datalog/code_inference.dl:981-1000](), [src/datalog/code_inference.dl:1018-1040](), [src/datalog/code_inference.dl:1125-1200]()

## Block Types and Heuristic System

### Block Type Hierarchy

The system recognizes three primary block types with specific priority ordering:

```mermaid
graph LR
    subgraph "Block Type Priority"
        A["known_block"] --> B["High Priority"]
        C["code blocks"] --> D["Medium Priority"] 
        E["data blocks"] --> D
        F["padding blocks"] --> G["Low Priority"]
    end
    
    subgraph "Resolution States"
        H["known_block"] --> I["Must Include"]
        J["impossible_block"] --> K["Must Exclude"]
        L["unresolved_block"] --> M["Heuristic Scoring"]
    end
```

### Heuristic Weight Categories

The heuristic system assigns points to block candidates based on multiple criteria:

| Heuristic Category | Example Rules | Weight Range |
|-------------------|---------------|--------------|
| Structural | `block_limit`, `function_symbol` | High positive |
| Architectural | ARM/Thumb alignment, delay slots | Medium |
| Data Access | `preferred_data_access` | Medium positive |
| Conflicts | `multiple_fallthrough_to` | Negative |
| Metadata | `fde_addresses`, relocations | High positive |

Sources: [src/datalog/code_inference.dl:840-890](), [src/datalog/code_inference_weights.dl]()

## Integration with Analysis Components

The code inference system integrates tightly with several other analysis components:

```mermaid
graph TB
    subgraph "Input Dependencies"
        A["instruction decoder"] --> B["possible_ea"]
        C["binary metadata"] --> D["basic_target"]
        E["relative_jump_tables"] --> F["data_block_candidate"]
    end
    
    subgraph "Code Inference Core"  
        B --> G["code_inference.dl"]
        D --> G
        F --> G
    end
    
    subgraph "Output Consumers"
        G --> H["cfg.dl"]
        G --> I["symbolization.dl"]
        G --> J["use_def_analysis.dl"]
        G --> K["value_analysis.dl"]
    end
    
    subgraph "Postprocessing"
        G --> L["code_inference_postprocess.dl"]
        L --> M["refined_block"]
        M --> N["block_information"]
    end
```

### Data Block Integration

Data blocks are identified through references from code block candidates and integrated into the same resolution framework:

- `data_block_candidate` from `relative_address` jump tables
- Object symbol metadata creating `known_block` entries  
- String detection and pointer array heuristics
- Conflict resolution with code blocks using the same WIS algorithm

Sources: [src/datalog/code_inference.dl:640-676](), [src/datalog/code_inference.dl:730-732]()

## Failure Detection and Diagnostics

The system includes comprehensive failure detection mechanisms:

- `block_still_overlap`: Reports unresolved conflicts after WIS
- `interval_schedule_tie`: Identifies ambiguous scheduling decisions
- `impossible_jump_target`: Flags invalid control flow destinations
- Performance monitoring through step limits and convergence checks

These diagnostics are essential for debugging complex binaries where standard heuristics may fail.

Sources: [src/datalog/code_inference.dl:105-110](), [src/datalog/debug_stats.dl:54-70]()

---

# Page: Symbolization Process

# Symbolization Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datalog/basic_function_inference.dl](src/datalog/basic_function_inference.dl)
- [src/datalog/cfg.dl](src/datalog/cfg.dl)
- [src/datalog/code_inference.dl](src/datalog/code_inference.dl)
- [src/datalog/code_inference_postprocess.dl](src/datalog/code_inference_postprocess.dl)
- [src/datalog/data_access_analysis.dl](src/datalog/data_access_analysis.dl)
- [src/datalog/debug_stats.dl](src/datalog/debug_stats.dl)
- [src/datalog/main.dl](src/datalog/main.dl)
- [src/datalog/relative_jump_tables.dl](src/datalog/relative_jump_tables.dl)
- [src/datalog/self_diagnose.dl](src/datalog/self_diagnose.dl)
- [src/datalog/symbolization.dl](src/datalog/symbolization.dl)
- [src/datalog/use_def_analysis.dl](src/datalog/use_def_analysis.dl)
- [src/datalog/value_analysis.dl](src/datalog/value_analysis.dl)

</details>



## Purpose and Scope

The symbolization process is responsible for identifying and generating symbolic expressions throughout a disassembled binary. This includes determining when immediate operands, memory operands, and data values should be represented as symbols rather than raw numeric addresses. The process transforms numeric addresses into meaningful symbolic references like function names, data labels, and relative offsets between symbols.

This document covers the core symbolization analysis pipeline, heuristic-based decision making, and symbol-symbol relationship detection. For information about the preceding code inference phase, see [Code Inference System](#3.1). For details on control flow analysis that uses symbolization results, see [Control Flow Analysis](#3.3).

## Analysis Pipeline Overview

The symbolization process operates as a multi-phase analysis that builds upon earlier results from code inference, use-def analysis, value analysis, and data access analysis.

### Symbolization Analysis Flow

```mermaid
graph TD
    subgraph "Input Analyses"
        CI["code_inference.dl<br/>Code blocks and instructions"]
        UD["use_def_analysis.dl<br/>Def-use chains"]
        VA["value_analysis.dl<br/>Register value tracking"]
        DA["data_access_analysis.dl<br/>Memory access patterns"]
    end
    
    subgraph "Core Symbolization"
        SO["Symbolic Operands<br/>symbolic_operand_candidate<br/>symbolic_operand_point"]
        SD["Symbolic Data<br/>data_object_candidate<br/>data_object_point"]
        SMS["Symbol-Symbol<br/>symbol_minus_symbol_candidate"]
    end
    
    subgraph "Heuristic Evaluation"
        HP["Heuristic Points<br/>symbolic_operand_total_points<br/>data_object_total_points"]
        CF["Conflict Resolution<br/>data_object_conflict<br/>discarded_data_object"]
    end
    
    subgraph "Final Results"
        SE["symbolic_expr<br/>Final symbolic expressions"]
        DO["data_object<br/>Final data objects"]
        SMS_FINAL["symbol_minus_symbol<br/>Relative symbols"]
    end
    
    CI --> SO
    CI --> SD
    UD --> SO
    UD --> SD
    VA --> SO
    VA --> SD
    DA --> SD
    
    SO --> HP
    SD --> HP
    SMS --> SMS_FINAL
    
    HP --> CF
    CF --> SE
    CF --> DO
    
    style SO fill:#e1f5fe
    style SD fill:#e8f5e8
    style SMS fill:#fff3e0
```

Sources: [src/datalog/symbolization.dl:23-55](), [src/datalog/main.dl:132-135]()

## Symbolic Operand Analysis

### Operand Symbolization Pipeline

The system identifies instruction operands that should be represented symbolically rather than as raw immediate values. This process uses multiple candidate generation strategies followed by heuristic-based scoring.

```mermaid
graph TD
    subgraph "Candidate Generation"
        DC["Direct Calls<br/>direct_call(EA,Dest)<br/>symbolic_operand_candidate"]
        DJ["Direct Jumps<br/>direct_jump(EA,Dest)<br/>symbolic_operand_candidate"]
        PC["PC-Relative<br/>pc_relative_operand(EA,Index,Dest)"]
        REL["Relocations<br/>relocation(EA+Offset,Type,Symbol)"]
        EXEC["Executable Immediates<br/>binary_type('EXEC')"]
    end
    
    subgraph "Scoring Heuristics"
        PIE["PIE Code Bonus<br/>symbolic_operand_point(+10)"]
        ADDR["Used for Address<br/>def_used_for_address(EA)<br/>symbolic_operand_point(+1)"]
        CMP["Compared to Non-Address<br/>cmp_immediate_to_reg<br/>symbolic_operand_point(-1)"]
        LOGIC["Logic Operation<br/>arch.logic_operation<br/>symbolic_operand_point(-1)"]
        EXC["Exception Section<br/>exception_section<br/>symbolic_operand_point(-2)"]
    end
    
    subgraph "Final Selection"
        TOTAL["symbolic_operand_total_points<br/>Sum all heuristic points"]
        FILTER["Points >= 0<br/>Accept as symbolic"]
        RESULT["symbolic_operand<br/>Final symbolic operands"]
    end
    
    DC --> PIE
    DJ --> PIE
    PC --> PIE
    REL --> PIE
    EXEC --> PIE
    
    PIE --> TOTAL
    ADDR --> TOTAL
    CMP --> TOTAL
    LOGIC --> TOTAL
    EXC --> TOTAL
    
    TOTAL --> FILTER
    FILTER --> RESULT
```

Sources: [src/datalog/symbolization.dl:185-355](), [src/datalog/symbolization.dl:290-320]()

### Key Operand Types

The system handles several categories of symbolic operands:

| Operand Type | Detection Method | Example |
|--------------|------------------|---------|
| **Direct Calls** | `direct_call(EA,Dest)` | `call function_name` |
| **Direct Jumps** | `direct_jump(EA,Dest)` | `jmp loop_start` |
| **PC-Relative** | `pc_relative_operand(EA,Index,Dest)` | `lea rax, [rip+data]` |
| **Relocations** | `relocation(EA+Offset,Type,Symbol)` | `mov eax, symbol@GOT` |
| **Split Loads** | `split_load_operand(EA,Index,Dest)` | Architecture-specific patterns |

Sources: [src/datalog/symbolization.dl:185-238](), [src/datalog/symbolization.dl:241-284]()

## Data Symbolization Analysis

### Data Object Classification

The symbolization process identifies different types of data objects and assigns them symbolic meaning based on access patterns and content analysis.

```mermaid
graph TD
    subgraph "Data Object Types"
        SYM["Symbol Objects<br/>address_in_data_refined<br/>Pointer-sized data"]
        STR["String Objects<br/>ascii_string<br/>string_candidate_refined"]
        SMS_OBJ["Symbol-Symbol Objects<br/>relative_jump_table_entry<br/>Jump table entries"]
        OTHER["Other Objects<br/>preferred_data_access<br/>General memory accesses"]
    end
    
    subgraph "Scoring System"
        BIAS["Data Object Bias<br/>data_object_point(-2)<br/>Default penalty"]
        ARRAY["Pointer Array<br/>address_array<br/>data_object_point(+3)"]
        ACCESS["Data Access<br/>preferred_data_access<br/>data_object_point(+5)"]
        ALIGN["Aligned Access<br/>EA % pointer_size = 0<br/>data_object_point(+2)"]
        RELOC["Has Relocation<br/>relocation(EA)<br/>data_object_point(+10)"]
    end
    
    subgraph "Conflict Resolution"
        CONFLICTS["data_object_conflict<br/>Range/Size/Type mismatches"]
        POINTS["data_object_total_points<br/>Sum heuristic scores"]
        DISCARD["discarded_data_object<br/>Lower scoring conflicts"]
    end
    
    SYM --> BIAS
    STR --> BIAS
    SMS_OBJ --> BIAS
    OTHER --> BIAS
    
    BIAS --> ARRAY
    ARRAY --> ACCESS
    ACCESS --> ALIGN
    ALIGN --> RELOC
    
    RELOC --> CONFLICTS
    CONFLICTS --> POINTS
    POINTS --> DISCARD
```

Sources: [src/datalog/symbolization.dl:558-879](), [src/datalog/symbolization.dl:706-808]()

### Address Array Detection

One of the most important heuristics identifies arrays of pointers, which are common in jump tables, virtual function tables, and other data structures.

The `address_array` predicate detects sequences of evenly-spaced pointers by:
1. Finding at least 3 consecutive addresses with consistent spacing
2. Verifying all pointers target the same type (code or same data segment)
3. Requiring the first pointer in the sequence to be the actual start

Sources: [src/datalog/symbolization.dl:586-695]()

## Symbol-Symbol Relationships

### Relative Symbol Detection

The system detects symbol-minus-symbol relationships, commonly used in position-independent code and jump tables where entries are stored as relative offsets.

```mermaid
graph TD
    subgraph "Detection Sources"
        RJT["Relative Jump Tables<br/>relative_jump_table_entry<br/>TableStart references"]
        DISP["Displacement Symbolization<br/>instruction_displacement_offset<br/>X64 addressing modes"]
        REL_EXPR["Relocation Expressions<br/>symbol_minus_symbol_from_relocation"]
    end
    
    subgraph "Symbol-Symbol Calculation"
        CANDIDATE["symbol_minus_symbol_candidate<br/>EA,Size,Symbol1,Symbol2,Scale,Offset"]
        TARGET["relative_jump_table_entry_target<br/>Calculate actual destinations"]
        SIGNED["jump_table_signed<br/>Sign extension detection"]
    end
    
    subgraph "Expression Generation"
        FINAL["symbol_minus_symbol<br/>Final relative expressions"]
        EXPR["symbolic_expr_symbol_minus_symbol<br/>Named symbol expressions"]
    end
    
    RJT --> CANDIDATE
    DISP --> CANDIDATE
    REL_EXPR --> CANDIDATE
    
    CANDIDATE --> TARGET
    TARGET --> SIGNED
    SIGNED --> FINAL
    FINAL --> EXPR
```

Sources: [src/datalog/symbolization.dl:376-437](), [src/datalog/relative_jump_tables.dl:326-344]()

### Jump Table Analysis Integration

Symbol-minus-symbol analysis is closely integrated with jump table detection from `relative_jump_tables.dl`. The system:

1. Detects relative address patterns in data sections
2. Calculates actual target addresses using reference points
3. Validates targets are valid code locations
4. Generates appropriate symbolic expressions

Sources: [src/datalog/relative_jump_tables.dl:43-92](), [src/datalog/symbolization.dl:381-389]()

## Heuristic Scoring System

### Heuristic Framework

The symbolization process uses a comprehensive point-based scoring system to resolve ambiguous cases and select the best symbolic interpretations.

| Heuristic Category | Points | Purpose |
|-------------------|--------|---------|
| **Positive Evidence** | +1 to +10 | Increase likelihood of symbolization |
| **Negative Evidence** | -1 to -10 | Decrease likelihood of symbolization |
| **Conflict Resolution** | Variable | Choose between competing interpretations |

### Key Scoring Rules

**Symbolic Operands:**
- PIE code: +10 points (high confidence in position-independent binaries)
- Used for address calculation: +1 point
- Compared to non-address: -1 point (likely constant, not symbol)
- Logic operations: -1 point (likely bitmask, not address)
- Exception sections: -2 points (metadata, not normal symbols)

**Data Objects:**
- Has relocation: +10 points (strong evidence from linker)
- Data access pattern: +5 points (accessed by code)
- Pointer array member: +3 points (part of systematic structure)
- Properly aligned: +2 points (follows typical alignment rules)
- Default bias: -2 points (conservative approach)

Sources: [src/datalog/symbolization.dl:290-355](), [src/datalog/symbolization.dl:706-833]()

## Integration with Analysis Components

### Dependency Chain

The symbolization process integrates results from multiple earlier analysis phases:

```mermaid
graph LR
    subgraph "Prerequisites"
        CODE["Code Inference<br/>code_in_block<br/>block boundaries"]
        DEF_USE["Use-Def Analysis<br/>reg_def_use.def_used<br/>Variable lifetimes"]  
        VALUE["Value Analysis<br/>best_value_reg<br/>Register contents"]
        DATA_ACCESS["Data Access<br/>data_access_pattern<br/>Memory usage"]
    end
    
    subgraph "Symbolization Core"
        POINTER["Pointer Reattribution<br/>pointer_reattribution.dl"]
        MAIN["Main Symbolization<br/>symbolization.dl"]
    end
    
    subgraph "Outputs Used By"
        CFG["Control Flow<br/>cfg.dl<br/>resolved_transfer"]
        FUNCTIONS["Function Analysis<br/>basic_function_inference.dl"]
        POSTPROCESS["Post-processing<br/>code_inference_postprocess.dl"]
    end
    
    CODE --> MAIN
    DEF_USE --> MAIN
    VALUE --> MAIN
    DATA_ACCESS --> MAIN
    
    MAIN --> POINTER
    POINTER --> MAIN
    
    MAIN --> CFG
    MAIN --> FUNCTIONS
    MAIN --> POSTPROCESS
```

Sources: [src/datalog/symbolization.dl:57-64](), [src/datalog/main.dl:132-135]()

### Output Relations

The symbolization process produces several key output relations used throughout the rest of the analysis:

- `symbolic_expr`: Final symbolic expressions with symbol names and offsets
- `symbolic_expr_symbol_minus_symbol`: Relative symbol expressions  
- `symbolic_expr_attribute`: Additional attributes for symbolic expressions
- `data_object_boundary`: Boundaries between different data objects
- `labeled_ea`: Addresses that need labels for symbolic reference

These outputs feed into the control flow graph construction, function boundary detection, and final assembly generation phases.

Sources: [src/datalog/symbolization.dl:130-175]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datalog/basic_function_inference.dl](src/datalog/basic_function_inference.dl)
- [src/datalog/cfg.dl](src/datalog/cfg.dl)
- [src/datalog/code_inference.dl](src/datalog/code_inference.dl)
- [src/datalog/code_inference_postprocess.dl](src/datalog/code_inference_postprocess.dl)
- [src/datalog/data_access_analysis.dl](src/datalog/data_access_analysis.dl)
- [src/datalog/debug_stats.dl](src/datalog/debug_stats.dl)
- [src/datalog/main.dl](src/datalog/main.dl)
- [src/datalog/relative_jump_tables.dl](src/datalog/relative_jump_tables.dl)
- [src/datalog/self_diagnose.dl](src/datalog/self_diagnose.dl)
- [src/datalog/symbolization.dl](src/datalog/symbolization.dl)
- [src/datalog/use_def_analysis.dl](src/datalog/use_def_analysis.dl)
- [src/datalog/value_analysis.dl](src/datalog/value_analysis.dl)

</details>



This document covers ddisasm's control flow graph (CFG) construction, jump table detection, and indirect call/branch resolution mechanisms. The control flow analysis operates on the blocks identified by code inference to create a precise representation of program control flow.

For information about the initial identification of code blocks, see [Code Inference System](#3.1). For details about symbolic expression generation that supports control flow analysis, see [Symbolization Process](#3.2).

## CFG Construction Overview

The control flow analysis builds upon the results of code inference to create a comprehensive control flow graph. The system identifies different types of control flow edges and resolves indirect transfers through sophisticated analysis techniques.

### CFG Construction Pipeline

```mermaid
flowchart TD
    BLOCKS["refined_block<br/>code_in_refined_block"] --> DIRECT["Direct Edge Analysis<br/>Fallthrough, Direct Jumps/Calls"]
    DIRECT --> INDIRECT["Indirect Transfer Analysis<br/>Register jumps, Memory-based"]
    INDIRECT --> JUMPTABLES["Jump Table Detection<br/>Pattern matching, Value analysis"]
    JUMPTABLES --> RESOLUTION["Transfer Resolution<br/>resolved_transfer"]
    RESOLUTION --> CFG["cfg_edge<br/>cfg_edge_to_top<br/>cfg_edge_to_symbol"]
    
    VALUE["Value Analysis<br/>best_value_reg"] --> INDIRECT
    DATA["Data Access Analysis<br/>data_access_pattern"] --> JUMPTABLES
    SYMBOLS["Symbolic Data<br/>symbolic_data"] --> RESOLUTION
```

Sources: [src/datalog/cfg.dl:1-30](), [src/datalog/code_inference_postprocess.dl:32-36]()

## CFG Edge Types

The system creates several types of CFG edges, each capturing different control flow semantics:

### Core CFG Edge Predicate

The main `cfg_edge` predicate captures all control flow relationships:

```datalog
cfg_edge(src:address, dest:address, conditional:symbol, indirect:symbol, type:symbol)
```

| Field | Description | Values |
|-------|-------------|--------|
| `conditional` | Whether edge is conditional | "true", "false" |
| `indirect` | Whether target is computed | "true", "false" |  
| `type` | Edge classification | "fallthrough", "branch", "call", "return" |

Sources: [src/datalog/cfg.dl:28-31]()

### Fallthrough Edges

Fallthrough edges represent sequential execution between adjacent blocks:

```mermaid
flowchart TD
    FALLTHROUGH["Fallthrough Edge Detection"] --> CHECKS["Control Flow Checks<br/>may_fallthrough<br/>!no_return_call_propagated<br/>!nop_block"]
    CHECKS --> CONDITIONAL["Conditional Analysis<br/>arch.conditional<br/>arch.jump"]
    CONDITIONAL --> EDGE["cfg_edge(Src, Dest, Conditional, 'false', 'fallthrough')"]
    
    SECT_BOUND["Section Boundary Check<br/>!loaded_section(_,End,_)"] --> CHECKS
    PLT_CHECK["PLT Block Check<br/>!plt_block(Src,_)"] --> CHECKS
```

Sources: [src/datalog/cfg.dl:237-259]()

### Direct Transfer Edges

Direct jumps and calls with known destinations create direct edges:

```mermaid
flowchart TD
    DIRECT_JUMP["direct_jump(EA, Dest)"] --> JUMP_EDGE["cfg_edge(EA, Dest, Conditional, 'false', 'branch')"]
    DIRECT_CALL["direct_call(EA, Dest)"] --> CALL_EDGE["cfg_edge(EA, Dest, 'false', 'false', 'call')"]
    
    CONDITIONAL_CHECK["arch.conditional(EA, _)"] --> JUMP_EDGE
    DELAY_SLOT["arch.delay_slot handling"] --> JUMP_EDGE
```

Sources: [src/datalog/cfg.dl:275-295]()

## Jump Table Detection and Resolution

Jump tables present one of the most challenging aspects of control flow analysis. The system uses multiple complementary approaches to detect and resolve jump table entries.

### Jump Table Detection Pipeline

```mermaid
flowchart TD
    INDIRECT_JUMP["indirect_jump(EA)"] --> PATTERN_MATCH["Data Access Pattern Matching"]
    PATTERN_MATCH --> TABLE_START["jump_table_start detection"]
    TABLE_START --> ELEMENT_ACCESS["jump_table_element_access"]
    ELEMENT_ACCESS --> PROPAGATION["Jump Table Propagation"]
    
    VALUE_ANALYSIS["Value Analysis<br/>value_reg"] --> ELEMENT_ACCESS
    DATA_ACCESS["data_access_pattern"] --> PATTERN_MATCH
    SYMBOLIC_DATA["symbolic_data"] --> PROPAGATION
    
    PROPAGATION --> RESOLVED["resolved_transfer"]
```

Sources: [src/datalog/cfg.dl:54-105](), [src/datalog/relative_jump_tables.dl:258-275]()

### Jump Table Element Access Detection

The system identifies how jump table elements are accessed through various addressing patterns:

```datalog
jump_table_element_access(EA:address, Size:unsigned, TableStart:address, RegIndex:register)
```

Key detection patterns include:
- Index register scaling: `data_access(EA,_,"NONE","NONE",RegIndex,Size,TableStart,Size)`
- Base + index combinations: `data_access(EA,_,"NONE",RegBase,RegIndex,Size,Offset,Size)`
- PC-relative access: `pc_relative_operand(EA,1,TableStartAddr)`

Sources: [src/datalog/relative_jump_tables.dl:98-167]()

### Relative Jump Table Resolution

Relative jump tables store offsets rather than absolute addresses. The system resolves these through:

```mermaid
flowchart TD
    REL_TABLE["Relative Jump Table Entry"] --> SIGN_EXT["Sign Extension Detection<br/>jump_table_signed"]
    SIGN_EXT --> TARGET_CALC["Target Calculation<br/>relative_jump_table_entry_target"]
    TARGET_CALC --> VALIDATION["Target Validation<br/>code(Dest) or padding handling"]
    VALIDATION --> TRANSFER["resolved_transfer"]
    
    ARCH_EXT["arch.extend_load<br/>arch.extend_reg"] --> SIGN_EXT
    DATA_WORD["data_word/data_uword"] --> TARGET_CALC
```

Sources: [src/datalog/relative_jump_tables.dl:325-345]()

## Indirect Transfer Resolution

Indirect transfers require sophisticated analysis to determine their targets. The system combines value analysis, data access patterns, and symbolic information.

### Resolution Mechanisms

```mermaid
flowchart TD
    INDIRECT["Indirect Transfer<br/>indirect_jump/indirect_call<br/>reg_jump/reg_call"] --> METHODS["Resolution Methods"]
    
    METHODS --> DATA_PTR["Data Pointer Resolution<br/>data_access_pattern_candidate_refined"]
    METHODS --> REG_VALUE["Register Value Resolution<br/>value_reg analysis"]
    METHODS --> JUMP_TABLE["Jump Table Resolution<br/>jump_table detection"]
    
    DATA_PTR --> SYMBOLIC["symbolic_data lookup"] 
    REG_VALUE --> CONST_VAL["Constant value extraction"]
    JUMP_TABLE --> TABLE_ENTRIES["Table entry enumeration"]
    
    SYMBOLIC --> RESOLVED["resolved_transfer"]
    CONST_VAL --> RESOLVED
    TABLE_ENTRIES --> RESOLVED
```

Sources: [src/datalog/cfg.dl:137-167]()

### External Symbol Resolution

For transfers to external symbols, the system creates separate edges:

```datalog
cfg_edge_to_symbol(src:address, Symbol:symbol, conditional:symbol, indirect:symbol, type:symbol)
```

This handles:
- PLT entries: `plt_entry(EA, Function)`  
- Import tables: `pe_import_entry(DataPointer, _, Symbol, _)`
- External relocations: `symbolic_expr` pointing to undefined symbols

Sources: [src/datalog/cfg.dl:44-46](), [src/datalog/cfg.dl:180-233]()

## Integration with Other Analyses

The control flow analysis deeply integrates with other ddisasm components to achieve accurate results.

### Value Analysis Integration

```mermaid
flowchart TD
    VALUE_REG["value_reg(EA_def, Reg, EA_from, 'NONE', _, Dest, _)"] --> REG_JUMP["Register Jump Resolution"]
    CONST_VAL["const_value_reg_used"] --> TABLE_ACCESS["Jump Table Access Resolution"] 
    BEST_VALUE["best_value_reg"] --> LOOP_DETECT["Loop-based Access Detection"]
    
    REG_JUMP --> RESOLVED["resolved_transfer(EA, DestAddr, 'branch')"]
    TABLE_ACCESS --> ELEMENT_ACCESS["jump_table_element_access"]
    LOOP_DETECT --> PATTERN["data_access_pattern_candidate"]
```

Sources: [src/datalog/cfg.dl:156-167](), [src/datalog/relative_jump_tables.dl:100-125]()

### Data Access Pattern Integration

Data access patterns help identify jump table structures and memory-based control transfers:

- `data_access_pattern_candidate_refined` identifies memory locations accessed by indirect transfers
- Pattern multipliers help determine jump table entry sizes and spacing
- Access validation ensures patterns correspond to valid control flow targets

Sources: [src/datalog/cfg.dl:146-154](), [src/datalog/relative_jump_tables.dl:142-156]()

## Implementation Architecture

### Core Control Flow Predicates

| Predicate | Purpose | Key Fields |
|-----------|---------|------------|
| `cfg_edge` | Main CFG edges | src, dest, conditional, type |
| `cfg_edge_to_top` | Unknown destinations | src, conditional, type |  
| `cfg_edge_to_symbol` | External symbols | src, Symbol, conditional, type |
| `resolved_transfer` | Known indirect targets | EA, Dest, Type |
| `jump_table` | Jump table detection | Src, Memory |

Sources: [src/datalog/cfg.dl:28-46](), [src/datalog/cfg.dl:111-112]()

### Edge Creation Process

The system creates CFG edges through a systematic process:

1. **Fallthrough Analysis**: Sequential execution between adjacent blocks
2. **Direct Transfer Analysis**: Known jump and call destinations  
3. **Indirect Transfer Analysis**: Register and memory-based transfers
4. **Jump Table Analysis**: Pattern-based table detection and resolution
5. **External Symbol Analysis**: Transfers to imported functions
6. **Validation and Filtering**: Ensuring edges represent valid control flow

This multi-phase approach ensures comprehensive coverage of all control flow patterns while maintaining precision through careful validation at each step.

Sources: [src/datalog/cfg.dl:237-400]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datalog/arch/arch.dl](src/datalog/arch/arch.dl)
- [src/datalog/arch/arm32/arch_arm.dl](src/datalog/arch/arm32/arch_arm.dl)
- [src/datalog/arch/arm32/jump_operations.dl](src/datalog/arch/arm32/jump_operations.dl)
- [src/datalog/arch/arm32_code_inference.dl](src/datalog/arch/arm32_code_inference.dl)
- [src/datalog/arch/arm32_code_inference_weights.dl](src/datalog/arch/arm32_code_inference_weights.dl)
- [src/datalog/arch/arm64/arch_arm64.dl](src/datalog/arch/arm64/arch_arm64.dl)
- [src/datalog/arch/arm_binaries.dl](src/datalog/arch/arm_binaries.dl)
- [src/datalog/arch/intel/arch_x86.dl](src/datalog/arch/intel/arch_x86.dl)
- [src/datalog/arch/intel/arch_x86_32.dl](src/datalog/arch/intel/arch_x86_32.dl)
- [src/datalog/arch/intel/arch_x86_64.dl](src/datalog/arch/intel/arch_x86_64.dl)
- [src/datalog/arch/mips32/arch_mips32.dl](src/datalog/arch/mips32/arch_mips32.dl)
- [src/datalog/binary/elf/elf_binaries.dl](src/datalog/binary/elf/elf_binaries.dl)
- [src/datalog/binary/elf/exceptions.dl](src/datalog/binary/elf/exceptions.dl)
- [src/datalog/binary/pe/pe_binaries.dl](src/datalog/binary/pe/pe_binaries.dl)
- [src/datalog/code_inference_weights.dl](src/datalog/code_inference_weights.dl)
- [src/datalog/symbols.dl](src/datalog/symbols.dl)

</details>



This document covers ddisasm's multi-architecture analysis system, explaining how the disassembler adapts its analysis to different instruction set architectures (ISAs) and their specific characteristics. The architecture support system enables ddisasm to analyze binaries for ARM32, ARM64, x86-32, x86-64, and MIPS32 architectures with architecture-specific analysis rules and heuristics.

For information about the overall analysis engine design, see [Analysis Engine](#3). For binary format processing, see [Binary Processing Pipeline](#4).

## Architecture Abstraction System

ddisasm uses a component-based architecture abstraction system built on Souffle Datalog components. The base `Arch` component in [src/datalog/arch/arch.dl:83-571]() defines a standardized interface that all architecture implementations must implement, providing consistent abstractions for instruction semantics, register handling, and memory access patterns.

### Architecture Component Structure

```mermaid
graph TD
    subgraph "Base Architecture Interface"
        ARCH_COMP["Arch Component<br/>arch.dl:83-571"]
        
        OPS["Operation Types<br/>jump_operation<br/>move_operation<br/>call_operation<br/>return_operation"]
        
        REGS["Register Abstractions<br/>stack_pointer<br/>frame_pointer<br/>return_reg<br/>pc_reg"]
        
        MEM["Memory Access<br/>memory_access<br/>load/store<br/>reg_relative_load"]
        
        ARITH["Arithmetic Operations<br/>reg_arithmetic_operation<br/>reg_reg_arithmetic_operation"]
    end
    
    subgraph "Architecture Implementations"
        ARM32["ARM Component<br/>arch_arm.dl:29-583"]
        ARM64["ARM64 Component<br/>arch_arm64.dl:29-191"]
        X86_32["X86_32 Component<br/>arch_x86_32.dl:25-45"]
        X86_64["X86_64 Component<br/>arch_x86_64.dl:25-32"]
        MIPS32["MIPS32 Component<br/>arch_mips32.dl:24-583"]
    end
    
    ARCH_COMP --> ARM32
    ARCH_COMP --> ARM64
    ARCH_COMP --> X86_32
    ARCH_COMP --> X86_64
    ARCH_COMP --> MIPS32
    
    ARCH_COMP --> OPS
    ARCH_COMP --> REGS
    ARCH_COMP --> MEM
    ARCH_COMP --> ARITH
```

**Architecture Selection and Initialization**

The architecture is selected at compile time through preprocessor macros in [src/datalog/arch/arch.dl:30-47]():

```mermaid
flowchart TD
    COMPILE["Compile-time Architecture Selection"]
    
    subgraph "Macro-based Selection"
        ARM64_MACRO["#ifdef ARCH_ARM64<br/>#include arch_arm64.dl<br/>.init arch = ARM64"]
        ARM32_MACRO["#elif ARCH_ARM32<br/>#include arch_arm.dl<br/>.init arch = ARM"]
        X86_32_MACRO["#elif ARCH_IA32<br/>#include arch_x86_32.dl<br/>.init arch = X86_32"]
        X86_64_MACRO["#elif ARCH_AMD64<br/>#include arch_x86_64.dl<br/>.init arch = X86_64"]
        MIPS_MACRO["#elif ARCH_MIPS32<br/>#include arch_mips32.dl<br/>.init arch = MIPS32"]
    end
    
    COMPILE --> ARM64_MACRO
    COMPILE --> ARM32_MACRO
    COMPILE --> X86_32_MACRO
    COMPILE --> X86_64_MACRO
    COMPILE --> MIPS_MACRO
    
    ARM64_MACRO --> ARM64_INST[".init arch = ARM64"]
    ARM32_MACRO --> ARM32_INST[".init arch = ARM"]
    X86_32_MACRO --> X86_32_INST[".init arch = X86_32"]
    X86_64_MACRO --> X86_64_INST[".init arch = X86_64"]
    MIPS_MACRO --> MIPS_INST[".init arch = MIPS32"]
```

Sources: [src/datalog/arch/arch.dl:30-47]()

## Supported Architectures

ddisasm supports five major architecture families, each with specific instruction handling, register conventions, and analysis heuristics.

### Architecture-Specific Features

| Architecture | Component | Pointer Size | Key Features |
|--------------|-----------|--------------|--------------|
| ARM32 | `ARM` | 4 bytes | Thumb/ARM modes, literal pools, IT blocks |
| ARM64 | `ARM64` | 8 bytes | ADRP/ADD pairs, page addressing |
| x86-32 | `X86_32` | 4 bytes | Complex addressing, get_pc_thunk |
| x86-64 | `X86_64` | 8 bytes | RIP-relative addressing |
| MIPS32 | `MIPS32` | 4 bytes | Delay slots, branch likely |

### ARM32 Architecture Support

ARM32 support includes handling for dual instruction modes and ARM-specific constructs:

```mermaid
graph TD
    subgraph "ARM32 Instruction Handling"
        ARM_MODE["ARM Mode Instructions<br/>4-byte aligned<br/>EA band 1 = 0"]
        THUMB_MODE["Thumb Mode Instructions<br/>2/4-byte instructions<br/>EA band 1 = 1"]
        
        IT_BLOCKS["IT Block Processing<br/>it_conditional<br/>Conditional execution"]
        
        LITERAL_POOLS["Literal Pool Analysis<br/>litpool_ref<br/>litpool_confidence"]
    end
    
    subgraph "ARM32 Memory Access"
        PC_REL["PC-Relative Addressing<br/>pc_relative_addr<br/>pc_relative_disp"]
        
        LOAD_STORE["Load/Store Operations<br/>LDR/STR variants<br/>LDM/STM operations"]
        
        COMPOSITE["Composite Data Access<br/>composite_data_access"]
    end
    
    ARM_MODE -.-> IT_BLOCKS
    THUMB_MODE --> IT_BLOCKS
    
    PC_REL --> LITERAL_POOLS
    LOAD_STORE --> COMPOSITE
```

Sources: [src/datalog/arch/arm32/arch_arm.dl:158-191](), [src/datalog/arch/arm32_code_inference.dl:285-315]()

### x86 Architecture Family

The x86 architecture family shares common instruction semantics through the `X86` component:

```mermaid
graph TD
    subgraph "X86 Common Features"
        X86_BASE["X86 Base Component<br/>arch_x86.dl:25-333"]
        
        ADDR_MODES["Complex Addressing<br/>Base + Index*Scale + Offset<br/>op_indirect_mapped"]
        
        STRING_OPS["String Operations<br/>REP prefixes<br/>loop_prefix"]
        
        CONDITIONS["Condition Codes<br/>Intel condition mapping<br/>conditional_operation"]
    end
    
    subgraph "Architecture Variants"
        IA32["X86_32<br/>32-bit mode<br/>get_pc_thunk patterns"]
        AMD64["X86_64<br/>64-bit mode<br/>RIP-relative addressing"]
    end
    
    X86_BASE --> IA32
    X86_BASE --> AMD64
    
    X86_BASE --> ADDR_MODES
    X86_BASE --> STRING_OPS
    X86_BASE --> CONDITIONS
```

Sources: [src/datalog/arch/intel/arch_x86.dl:25-333](), [src/datalog/arch/intel/arch_x86_32.dl:32-44]()

## Architecture-Specific Analysis

Each architecture implements specialized analysis rules for instruction semantics, control flow patterns, and data access recognition.

### Operation Type Classification

Architectures classify instructions into semantic categories for analysis:

```mermaid
flowchart TD
    subgraph "Operation Classification System"
        INST_OP["instruction_get_operation<br/>Instruction → Operation"]
        
        subgraph "Operation Types"
            JUMP_OPS["jump_operation<br/>Branch instructions"]
            CALL_OPS["call_operation<br/>Function calls"] 
            MOVE_OPS["move_operation<br/>Data movement"]
            ARITH_OPS["arithmetic_operation<br/>ALU operations"]
            LOAD_OPS["load_operation<br/>Memory reads"]
            STORE_OPS["store_operation<br/>Memory writes"]
        end
        
        subgraph "Architecture-Specific Rules"
            ARM_RULES["ARM: BL, BX, LDR pc<br/>contains('MOV', Operation)"]
            X86_RULES["X86: CALL, JMP, LEA<br/>contains('MOV', Operation)"]
            MIPS_RULES["MIPS: JAL, JR, BEQZ<br/>delay_slot handling"]
        end
    end
    
    INST_OP --> JUMP_OPS
    INST_OP --> CALL_OPS
    INST_OP --> MOVE_OPS
    INST_OP --> ARITH_OPS
    INST_OP --> LOAD_OPS
    INST_OP --> STORE_OPS
    
    JUMP_OPS --> ARM_RULES
    JUMP_OPS --> X86_RULES
    JUMP_OPS --> MIPS_RULES
```

Sources: [src/datalog/arch/arch.dl:105-157](), [src/datalog/arch/arm32/arch_arm.dl:39-50](), [src/datalog/arch/intel/arch_x86.dl:33-35]()

### Memory Access Analysis

Architecture-specific memory access patterns are abstracted through the `memory_access` predicate:

```mermaid
graph TD
    subgraph "Memory Access Abstraction"
        MEM_ACCESS["memory_access<br/>(AccessType, EA, SrcOp, DstOp,<br/> DirectReg, BaseReg, IndexReg, Mult, Offset)"]
        
        subgraph "Architecture Implementations"
            ARM_MEM["ARM Memory Access<br/>LDR/STR with offsets<br/>PC-relative loads"]
            
            X86_MEM["X86 Memory Access<br/>Complex SIB addressing<br/>Segment overrides"]
            
            MIPS_MEM["MIPS Memory Access<br/>Base + offset<br/>Load/store pairs"]
        end
        
        subgraph "Derived Analysis"
            LOAD_PRED["load(EA, SrcOp, DstOp, DstReg, BaseReg, IndexReg, Mult, Offset)"]
            STORE_PRED["store(EA, SrcOp, DstOp, SrcReg, BaseReg, IndexReg, Mult, Offset)"]
            REG_REL["reg_relative_load<br/>Register-relative data access"]
        end
    end
    
    MEM_ACCESS --> ARM_MEM
    MEM_ACCESS --> X86_MEM
    MEM_ACCESS --> MIPS_MEM
    
    MEM_ACCESS --> LOAD_PRED
    MEM_ACCESS --> STORE_PRED
    MEM_ACCESS --> REG_REL
```

Sources: [src/datalog/arch/arch.dl:294-318](), [src/datalog/arch/arm32/memory_access.dl](), [src/datalog/arch/intel/memory_access.dl]()

## Code Inference and Architecture-Specific Heuristics

Each architecture implements specialized code inference rules and heuristics for identifying valid code blocks and distinguishing code from data.

### ARM32 Code Inference

ARM32 has extensive architecture-specific code inference rules due to its dual instruction modes and literal pools:

```mermaid
flowchart TD
    subgraph "ARM32 Code Inference Rules"
        INVALID["Invalid Instructions<br/>invalid(EA, Reason)"]
        
        subgraph "Validation Rules"
            DOUBLEWORD["Doubleword Operations<br/>LDRD/STRD register pairs<br/>Even register requirement"]
            
            PC_RESTRICT["PC Usage Restrictions<br/>PC not allowed in AND, MUL<br/>Writeback conflicts"]
            
            THUMB_VALID["Thumb Instruction Validation<br/>IT block constraints<br/>Register restrictions"]
        end
        
        subgraph "Heuristic Analysis"
            PLAUSIBLE["contains_plausible_instr_seq<br/>movw/movt pairs<br/>push/adjust-sp patterns"]
            
            IMPLAUSIBLE["contains_implausible_instr_seq<br/>movs r0, r0 patterns"]
            
            LITPOOL_CONF["litpool_confidence<br/>Literal pool validation<br/>Reference analysis"]
        end
    end
    
    INVALID --> DOUBLEWORD
    INVALID --> PC_RESTRICT
    INVALID --> THUMB_VALID
    
    PLAUSIBLE --> LITPOOL_CONF
    IMPLAUSIBLE --> LITPOOL_CONF
```

### Architecture-Specific Heuristic Weights

Code inference uses configurable heuristic weights that vary by architecture:

| Heuristic | ARM32 Weight | Generic Weight | Purpose |
|-----------|--------------|----------------|---------|
| `arm: plt-block` | 7 | N/A | ARM PLT stub detection |
| `arm: litpool ref block` | 10-12 | N/A | Literal pool reference validation |
| `arm: dangling thumb instruction` | -1 | N/A | Invalid Thumb instruction penalty |
| `plausible_block: movw/movt` | 6 | N/A | ARM immediate load patterns |

Sources: [src/datalog/arch/arm32_code_inference.dl:33-51](), [src/datalog/arch/arm32_code_inference_weights.dl:25-89](), [src/datalog/code_inference_weights.dl:55-95]()

## Integration with Binary Formats

Architecture support integrates closely with binary format handling, providing format-specific analysis rules for ELF and PE binaries.

### ELF Architecture Integration

```mermaid
graph TD
    subgraph "ELF Architecture Integration"
        ELF_SECTIONS["ELF Section Types<br/>elf_section_type<br/>PROGBITS, NOBITS, etc."]
        
        PLT_ANALYSIS["PLT Analysis<br/>plt_entry<br/>pc_relative_jump detection"]
        
        EXCEPTION_HANDLING["Exception Handling<br/>fde_entry, cie_entry<br/>DWARF unwinding info"]
        
        subgraph "Architecture-Specific ELF Rules"
            ARM_EXIDX["ARM Exception Index<br/>arm_exidx_entry<br/>Function boundary detection"]
            
            X86_THUNKS["x86 PC Thunks<br/>get_pc_thunk<br/>Position-independent code"]
        end
    end
    
    ELF_SECTIONS --> PLT_ANALYSIS
    PLT_ANALYSIS --> EXCEPTION_HANDLING
    
    EXCEPTION_HANDLING --> ARM_EXIDX
    EXCEPTION_HANDLING --> X86_THUNKS
```

### PE Architecture Integration

PE binaries require different architecture-specific analysis:

```mermaid
graph TD
    subgraph "PE Architecture Integration"
        PE_SECTIONS["PE Section Characteristics<br/>pe_section_characteristics<br/>Executable, readable, writable flags"]
        
        IMPORT_ANALYSIS["Import Analysis<br/>pe_import_entry<br/>External library functions"]
        
        INCREMENTAL_LINKING["Incremental Linking<br/>incremental_linking_candidate<br/>Jump trampolines"]
        
        subgraph "x86-Specific PE Features"
            NPAD["Multi-byte NOPs<br/>npad patterns<br/>MSVC compiler artifacts"]
            
            PADDING["INT3 Padding<br/>is_padding<br/>Code alignment"]
        end
    end
    
    PE_SECTIONS --> IMPORT_ANALYSIS
    IMPORT_ANALYSIS --> INCREMENTAL_LINKING
    
    INCREMENTAL_LINKING --> NPAD
    NPAD --> PADDING
```

Sources: [src/datalog/binary/elf/elf_binaries.dl:49-95](), [src/datalog/binary/pe/pe_binaries.dl:86-180]()

## Extensibility and New Architecture Support

The architecture abstraction system is designed for extensibility. Adding support for a new architecture involves:

1. **Creating an Architecture Component**: Implement the `Arch` interface in a new `.comp` definition
2. **Operation Classification**: Define architecture-specific `*_operation` predicates  
3. **Register Abstractions**: Implement calling convention and register mapping rules
4. **Memory Access Patterns**: Define `memory_access` rules for the architecture's addressing modes
5. **Code Inference Rules**: Add architecture-specific validation and heuristic rules
6. **Integration Setup**: Add the new architecture to the conditional compilation system

The modular design ensures that architecture-specific analysis can be developed independently while maintaining compatibility with the overall analysis framework.

Sources: [src/datalog/arch/arch.dl:83-571](), [src/datalog/arch/arm32_code_inference.dl:1-25]()

---

# Page: Binary Processing Pipeline

# Binary Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AuxDataSchema.h](src/AuxDataSchema.h)
- [src/FunInfer.cpp](src/FunInfer.cpp)
- [src/Registration.cpp](src/Registration.cpp)
- [src/gtirb-builder/ArchiveReader.cpp](src/gtirb-builder/ArchiveReader.cpp)
- [src/gtirb-builder/ArchiveReader.h](src/gtirb-builder/ArchiveReader.h)
- [src/gtirb-builder/CMakeLists.txt](src/gtirb-builder/CMakeLists.txt)
- [src/gtirb-builder/ElfReader.cpp](src/gtirb-builder/ElfReader.cpp)
- [src/gtirb-builder/ElfReader.h](src/gtirb-builder/ElfReader.h)
- [src/gtirb-builder/GtirbBuilder.cpp](src/gtirb-builder/GtirbBuilder.cpp)
- [src/gtirb-builder/GtirbBuilder.h](src/gtirb-builder/GtirbBuilder.h)
- [src/gtirb-decoder/core/SectionLoader.cpp](src/gtirb-decoder/core/SectionLoader.cpp)
- [src/tests/ArchiveReader.Test.cpp](src/tests/ArchiveReader.Test.cpp)
- [src/tests/ElfReader.Test.cpp](src/tests/ElfReader.Test.cpp)
- [src/tests/Main.Test.cpp](src/tests/Main.Test.cpp)

</details>



## Purpose and Scope

The Binary Processing Pipeline is ddisasm's system for reading various binary formats and converting them into GTIRB (GrammaTech Intermediate Representation for Binaries) format for analysis. This document covers the input parsing phase that transforms raw binary files into a structured intermediate representation suitable for static analysis.

For information about GTIRB IR structure and auxiliary data schemas, see [GTIRB Intermediate Representation](#4.1). For format-specific parsing details, see [ELF Binary Processing](#4.2) and [PE Binary Processing](#4.3). For the analysis engine that processes the generated GTIRB, see [Analysis Engine](#3).

## Pipeline Architecture Overview

The binary processing pipeline follows a factory pattern where `GtirbBuilder` serves as the main entry point and dispatches to format-specific readers based on binary type detection.

```mermaid
flowchart TD
    Input["Binary Files<br/>(ELF, PE, Archives, GTIRB)"] --> GtirbBuilder["GtirbBuilder::read()"]
    
    GtirbBuilder --> Detection{"Format Detection"}
    
    Detection --> |"LIEF::ELF::is_elf()"| ElfPath["ELF Processing"]
    Detection --> |"LIEF::PE::is_pe()"| PePath["PE Processing"] 
    Detection --> |"ArchiveReader::isAr()"| ArchivePath["Archive Processing"]
    Detection --> |"gtirb::IR::load()"| GtirbPath["Existing GTIRB"]
    
    ElfPath --> ElfReader["ElfReader"]
    PePath --> PeReader["PeReader"]
    ArchivePath --> ArchiveReader["ArchiveReader"]
    
    ElfReader --> LIEF_ELF["LIEF::ELF::Parser"]
    PeReader --> LIEF_PE["LIEF::Parser"] 
    ArchiveReader --> ExtractFiles["Extract .o files"]
    
    LIEF_ELF --> GtirbIR["GTIRB IR Creation"]
    LIEF_PE --> GtirbIR
    ExtractFiles --> LIEF_ELF
    GtirbPath --> GtirbIR
    
    GtirbIR --> Context["gtirb::Context"]
    GtirbIR --> Module["gtirb::Module"]
    GtirbIR --> AuxData["AuxData Tables"]
    
    Context --> Output["Enhanced GTIRB<br/>Ready for Analysis"]
    Module --> Output
    AuxData --> Output
```

Sources: [src/gtirb-builder/GtirbBuilder.cpp:31-129](), [src/gtirb-builder/ElfReader.cpp:51-57](), [src/gtirb-builder/ArchiveReader.cpp:31-50]()

## GtirbBuilder Class Hierarchy

The `GtirbBuilder` class provides a uniform interface for processing different binary formats through inheritance and the template method pattern.

```mermaid
classDiagram
    class GtirbBuilder {
        +read(string Path) ErrorOr~GTIRB~
        +build() void
        #initModule() void
        #buildSections() void*
        #buildSymbols() void*  
        #addEntryBlock() void*
        #addAuxData() void*
        #endianness() ByteOrder
        #format() FileFormat
        #isa() ISA
        -Path string
        -Binary shared_ptr~LIEF_Binary~
        -Context shared_ptr~gtirb_Context~
        -IR gtirb_IR*
        -Module gtirb_Module*
    }
    
    class ElfReader {
        +ElfReader(Path, Name, Context, IR, Binary)
        #buildSections() void
        #buildSymbols() void
        #addEntryBlock() void
        #addAuxData() void
        -Elf shared_ptr~LIEF_ELF_Binary~
        -resurrectSections() void
        -resurrectSymbols() void
        -getTls() optional~pair~uint64,uint64~~
    }
    
    class PeReader {
        +PeReader(Path, Name, Context, IR, Binary)
        #buildSections() void
        #buildSymbols() void
        #addEntryBlock() void
        #addAuxData() void
        -Pe shared_ptr~LIEF_PE_Binary~
    }
    
    class ArchiveReader {
        +read(string Path) ArchiveReader
        +readFile(ArchiveReaderFile, vector~uint8~)
        +isAr(string Path) bool
        +Files list~ArchiveReaderFile~
        -Path string
        -Stream ifstream
    }
    
    GtirbBuilder <|-- ElfReader
    GtirbBuilder <|-- PeReader
    GtirbBuilder -- ArchiveReader : uses
```

Sources: [src/gtirb-builder/GtirbBuilder.h:45-86](), [src/gtirb-builder/ElfReader.h:43-111](), [src/gtirb-builder/ArchiveReader.h:84-111]()

## Binary Format Detection and Dispatch

The pipeline begins with format detection in `GtirbBuilder::read()`, which determines the appropriate processing path based on file content and extensions.

| Format | Detection Method | Handler Class | LIEF Parser |
|--------|-----------------|---------------|-------------|
| ELF | `LIEF::ELF::is_elf()` | `ElfReader` | `LIEF::ELF::Parser::parse()` |
| PE | `LIEF::PE::is_pe()` | `PeReader` | `LIEF::Parser::parse()` |
| Archive | `ArchiveReader::isAr()` | `ArchiveReader` | Individual file parsing |
| GTIRB | `gtirb::IR::load()` | Direct loading | N/A |

Special handling occurs for ELF files without sections at [src/gtirb-builder/GtirbBuilder.cpp:49-53](), where the parser is invoked twice with different counting methods to handle sectionless binaries.

Sources: [src/gtirb-builder/GtirbBuilder.cpp:42-82]()

## LIEF Integration Architecture  

The pipeline leverages the LIEF library for binary parsing, providing a consistent interface across different binary formats while handling format-specific details.

```mermaid
flowchart LR
    subgraph "Input Layer"
        BinaryFile["Binary File<br/>(.exe, .elf, .o, .a)"]
    end
    
    subgraph "LIEF Parsing Layer"
        LiefBinary["LIEF::Binary<br/>(shared_ptr)"]
        LiefElf["LIEF::ELF::Binary"]
        LiefPe["LIEF::PE::Binary"] 
        LiefParser["LIEF::Parser"]
        ElfParser["LIEF::ELF::Parser"]
    end
    
    subgraph "ddisasm Processing Layer"
        GBuilder["GtirbBuilder"]
        EReader["ElfReader"] 
        PReader["PeReader"]
    end
    
    subgraph "GTIRB Output Layer"
        GtirbContext["gtirb::Context"]
        GtirbModule["gtirb::Module"]
        GtirbSections["gtirb::Section"]
        GtirbSymbols["gtirb::Symbol"]
        AuxDataTables["AuxData Tables"]
    end
    
    BinaryFile --> LiefParser
    BinaryFile --> ElfParser
    LiefParser --> LiefBinary
    ElfParser --> LiefBinary
    
    LiefBinary --> LiefElf
    LiefBinary --> LiefPe
    
    LiefElf --> EReader
    LiefPe --> PReader
    EReader --> GtirbModule
    PReader --> GtirbModule
    
    GtirbModule --> GtirbSections
    GtirbModule --> GtirbSymbols
    GtirbModule --> AuxDataTables
    
    GBuilder --> GtirbContext
```

Sources: [src/gtirb-builder/GtirbBuilder.cpp:46-48](), [src/gtirb-builder/ElfReader.cpp:55-56]()

## GTIRB Module Construction Process

Each binary format reader follows a standardized four-phase construction process implemented in the base `GtirbBuilder::build()` method:

1. **Module Initialization** (`initModule()`)
   - Sets binary path, file format, ISA, and byte order
   - Creates GTIRB Module and adds to IR

2. **Section Processing** (`buildSections()`) 
   - Converts LIEF sections to GTIRB sections
   - Handles special cases like TLS rebasing, relocatable objects
   - Creates ByteIntervals with appropriate content

3. **Symbol Processing** (`buildSymbols()`)
   - Processes symbol tables (dynsym, symtab)
   - Handles symbol versioning and deduplication  
   - Creates GTIRB symbols with correct addresses

4. **Auxiliary Data Creation** (`addAuxData()`)
   - Populates format-specific auxiliary data tables
   - Stores relocation information, dynamic entries, etc.

Sources: [src/gtirb-builder/GtirbBuilder.cpp:139-146](), [src/gtirb-builder/ElfReader.cpp:618-773]()

## AuxData Schema Registration

The pipeline uses a comprehensive set of auxiliary data schemas to store metadata that doesn't fit into the core GTIRB model. These schemas are registered at startup to enable serialization.

```mermaid
graph TB
    subgraph "Registration System"
        RegFunction["registerAuxDataTypes()"]
        RegLoaders["registerDatalogLoaders()"]
    end
    
    subgraph "Binary Format Schemas"
        ElfSymInfo["ElfSymbolInfo"]
        ElfDynEntries["DynamicEntries"] 
        ElfRelocations["Relocations"]
        PeDataDirs["PeDataDirectories"]
        PeImports["PeImportedSymbols"]
        PeExports["PeExportedSymbols"]
    end
    
    subgraph "Architecture Schemas"
        ArchInfo["ArchInfo"]
        SectionProps["SectionProperties"]
        SectionIndex["SectionIndex"]
        Alignment["Alignment"]
    end
    
    subgraph "Analysis Schemas"
        SCCs["Sccs"]
        FunctionEntries["FunctionEntries"]
        FunctionBlocks["FunctionBlocks"]
        SouffleFacts["SouffleFacts"]
        SouffleOutputs["SouffleOutputs"]
    end
    
    RegFunction --> ElfSymInfo
    RegFunction --> ElfDynEntries
    RegFunction --> ElfRelocations
    RegFunction --> PeDataDirs
    RegFunction --> PeImports
    RegFunction --> PeExports
    RegFunction --> ArchInfo
    RegFunction --> SectionProps
    RegFunction --> SectionIndex
    RegFunction --> Alignment
    RegFunction --> SCCs
    RegFunction --> FunctionEntries
    RegFunction --> FunctionBlocks
    RegFunction --> SouffleFacts
    RegFunction --> SouffleOutputs
```

The schema definitions provide type safety and serialization support for complex metadata structures like `ElfSymbolInfo` (Size, Type, Binding, Visibility, SectionIndex) and `PeImportEntry` (IAT address, Ordinal, Function, Library).

Sources: [src/Registration.cpp:40-85](), [src/AuxDataSchema.h:34-64]()

## Error Handling and Validation

The pipeline implements comprehensive error handling through the `gtirb::ErrorOr` pattern, providing specific error categories for different failure modes:

| Error Type | Condition | Error Code |
|------------|-----------|------------|
| `FileNotFound` | Input file path doesn't exist | `GtirbBuilder::build_error::FileNotFound` |
| `ParseError` | LIEF parsing fails or archive corruption | `GtirbBuilder::build_error::ParseError` |
| `NotSupported` | Unsupported binary format (e.g., Mach-O) | `GtirbBuilder::build_error::NotSupported` |

Archive processing includes additional validation for format compliance, extended filename handling, and member extraction as implemented in `ArchiveReaderFile::build()`.

Sources: [src/gtirb-builder/GtirbBuilder.cpp:208-236](), [src/gtirb-builder/ArchiveReader.cpp:61-76]()

---

# Page: GTIRB Intermediate Representation

# GTIRB Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AuxDataSchema.h](src/AuxDataSchema.h)
- [src/FunInfer.cpp](src/FunInfer.cpp)
- [src/Registration.cpp](src/Registration.cpp)
- [src/gtirb-builder/ArchiveReader.cpp](src/gtirb-builder/ArchiveReader.cpp)
- [src/gtirb-builder/ArchiveReader.h](src/gtirb-builder/ArchiveReader.h)
- [src/gtirb-builder/CMakeLists.txt](src/gtirb-builder/CMakeLists.txt)
- [src/gtirb-builder/ElfReader.cpp](src/gtirb-builder/ElfReader.cpp)
- [src/gtirb-builder/ElfReader.h](src/gtirb-builder/ElfReader.h)
- [src/gtirb-builder/GtirbBuilder.cpp](src/gtirb-builder/GtirbBuilder.cpp)
- [src/gtirb-builder/GtirbBuilder.h](src/gtirb-builder/GtirbBuilder.h)
- [src/gtirb-decoder/core/SectionLoader.cpp](src/gtirb-decoder/core/SectionLoader.cpp)
- [src/tests/ArchiveReader.Test.cpp](src/tests/ArchiveReader.Test.cpp)
- [src/tests/ElfReader.Test.cpp](src/tests/ElfReader.Test.cpp)
- [src/tests/Main.Test.cpp](src/tests/Main.Test.cpp)

</details>



## Purpose and Scope

The GTIRB Intermediate Representation system serves as the core data structure for representing binary executables and object files within ddisasm. This system converts various binary formats (ELF, PE, archives) into a unified, structured representation that can be efficiently analyzed by ddisasm's Souffle-based analysis engine.

This page covers the GTIRB IR structure, binary processing pipeline, and auxiliary data schemas. For information about the analysis engine that processes GTIRB data, see [Analysis Engine](#3). For details on specific binary format processing, see [ELF Binary Processing](#4.2) and [PE Binary Processing](#4.3).

## Core GTIRB Structure

The GTIRB intermediate representation organizes binary information into a hierarchical structure consisting of modules, sections, byte intervals, and symbols, enriched with auxiliary metadata.

### GTIRB Entity Hierarchy

```mermaid
graph TB
    IR["gtirb::IR<br/>Root Container"]
    MODULE["gtirb::Module<br/>Binary Module"]
    SECTION["gtirb::Section<br/>Memory Section"]
    BYTEINTERVAL["gtirb::ByteInterval<br/>Contiguous Memory"]
    SYMBOL["gtirb::Symbol<br/>Named Location"]
    CODEBLOCK["gtirb::CodeBlock<br/>Executable Code"]
    DATABLOCK["gtirb::DataBlock<br/>Data Content"]
    AUXDATA["AuxData Tables<br/>Metadata"]
    
    IR --> MODULE
    MODULE --> SECTION
    MODULE --> SYMBOL
    MODULE --> AUXDATA
    SECTION --> BYTEINTERVAL
    BYTEINTERVAL --> CODEBLOCK
    BYTEINTERVAL --> DATABLOCK
```

The `gtirb::Context` provides memory management and UUID generation for all GTIRB entities. The `gtirb::IR` serves as the root container that holds one or more modules representing individual binaries or object files.

**Sources**: [src/gtirb-builder/GtirbBuilder.h:52-56](), [src/gtirb-builder/GtirbBuilder.cpp:131-137]()

### Module Properties and Metadata

Each `gtirb::Module` captures essential binary properties including file format, instruction set architecture, byte order, and binary path. These properties are extracted during the initial parsing phase and drive subsequent analysis decisions.

| Property | Type | Purpose |
|----------|------|---------|
| `BinaryPath` | `std::string` | Original file path |
| `FileFormat` | `gtirb::FileFormat` | ELF, PE, or RAW |
| `ISA` | `gtirb::ISA` | Target architecture |
| `ByteOrder` | `gtirb::ByteOrder` | Endianness |

**Sources**: [src/gtirb-builder/GtirbBuilder.cpp:148-154](), [src/gtirb-builder/GtirbBuilder.cpp:170-206]()

## Binary Processing Pipeline

The binary-to-GTIRB conversion pipeline transforms raw binary files into structured GTIRB representation through a series of specialized reader classes and processing stages.

### Binary Format Processing Flow

```mermaid
graph TB
    BINARY["Binary Files<br/>ELF, PE, Archives"]
    LIEF_PARSE["LIEF::Parser<br/>Binary Format Detection"]
    
    subgraph "Reader Selection"
        ELF_READER["ElfReader<br/>LIEF::ELF::Binary"]
        PE_READER["PeReader<br/>LIEF::PE::Binary"] 
        ARCHIVE_READER["ArchiveReader<br/>Archive Processing"]
    end
    
    subgraph "GTIRB Construction"
        INIT_MODULE["initModule()<br/>Basic Properties"]
        BUILD_SECTIONS["buildSections()<br/>Memory Layout"]
        BUILD_SYMBOLS["buildSymbols()<br/>Symbol Table"]
        ADD_ENTRY["addEntryBlock()<br/>Entry Points"]
        ADD_AUXDATA["addAuxData()<br/>Metadata"]
    end
    
    GTIRB_OUTPUT["Enhanced GTIRB<br/>Ready for Analysis"]
    
    BINARY --> LIEF_PARSE
    LIEF_PARSE --> ELF_READER
    LIEF_PARSE --> PE_READER
    LIEF_PARSE --> ARCHIVE_READER
    
    ELF_READER --> INIT_MODULE
    PE_READER --> INIT_MODULE
    ARCHIVE_READER --> INIT_MODULE
    
    INIT_MODULE --> BUILD_SECTIONS
    BUILD_SECTIONS --> BUILD_SYMBOLS
    BUILD_SYMBOLS --> ADD_ENTRY
    ADD_ENTRY --> ADD_AUXDATA
    ADD_AUXDATA --> GTIRB_OUTPUT
```

The `GtirbBuilder::read()` method serves as the entry point, performing format detection and delegating to appropriate reader classes. Each reader implements the `build()` pipeline consistently across different binary formats.

**Sources**: [src/gtirb-builder/GtirbBuilder.cpp:31-129](), [src/gtirb-builder/GtirbBuilder.cpp:139-146]()

### Section and ByteInterval Creation

Binary sections are mapped to GTIRB sections with associated flags and byte intervals. The ElfReader handles complex scenarios including sectionless binaries, TLS segments, and relocatable object files.

```mermaid
graph LR
    subgraph "Binary Sections"
        ELF_SECT[".text, .data, .bss<br/>LIEF::ELF::Section"]
        SEGMENT["PT_LOAD Segments<br/>For Sectionless"]
        TLS_SEGMENT["PT_TLS Segment<br/>Thread-Local Storage"]
    end
    
    subgraph "GTIRB Sections"
        GTIRB_SECT["gtirb::Section<br/>Named + Flags"]
        BYTE_INT["gtirb::ByteInterval<br/>Address + Content"]
    end
    
    subgraph "Section Processing"
        RESURRECT["resurrectSections()<br/>Sectionless Recovery"]
        TLS_REBASE["TLS Rebasing<br/>tlsBaseAddress()"]
        RELOCATE["relocateSections()<br/>Object Files"]
    end
    
    ELF_SECT --> GTIRB_SECT
    SEGMENT --> RESURRECT
    RESURRECT --> GTIRB_SECT
    TLS_SEGMENT --> TLS_REBASE
    TLS_REBASE --> GTIRB_SECT
    GTIRB_SECT --> BYTE_INT
    RELOCATE --> BYTE_INT
```

Special handling includes resurrection of sections for sectionless binaries through `resurrectSections()` and TLS segment rebasing to avoid address conflicts with regular sections.

**Sources**: [src/gtirb-builder/ElfReader.cpp:618-773](), [src/gtirb-builder/ElfReader.cpp:75-272]()

## Auxiliary Data Schemas

Auxiliary data provides structured metadata that enriches the base GTIRB representation with binary-specific information required for analysis and reassembly.

### Core Auxiliary Data Types

```mermaid
graph TB
    subgraph "Binary Metadata"
        BINARY_TYPE["BinaryType<br/>Executable Classification"]
        DDISASM_VER["DdisasmVersion<br/>Tool Version"]
        ARCH_INFO["ArchInfo<br/>Architecture Details"]
    end
    
    subgraph "Section Information"
        ALIGNMENT["Alignment<br/>Section Alignment"]
        SECT_PROPS["SectionProperties<br/>Type + Flags"]
        SECT_INDEX["SectionIndex<br/>Index Mapping"]
    end
    
    subgraph "Symbol Data"
        ELF_SYM_INFO["ElfSymbolInfo<br/>Size + Type + Binding"]
        ELF_SYM_VERSIONS["ElfSymbolVersions<br/>Version Information"]
        SYMBOL_FORWARDING["SymbolForwarding<br/>Symbol Aliases"]
    end
    
    subgraph "Dynamic Information"
        DYN_ENTRIES["DynamicEntries<br/>ELF Dynamic Section"]
        RELOCATIONS["Relocations<br/>Relocation Records"]
        LIBRARIES["Libraries<br/>Shared Library Dependencies"]
    end
```

Each auxiliary data type is defined with a specific schema in `AuxDataSchema.h` and registered during system initialization through the `registerAuxDataTypes()` function.

**Sources**: [src/AuxDataSchema.h:74-181](), [src/Registration.cpp:40-85]()

### ELF-Specific Auxiliary Data

ELF binaries require extensive metadata to preserve relocation information, dynamic linking details, and symbol versioning data that may not be directly representable in the core GTIRB model.

| Schema | Purpose | Data Structure |
|--------|---------|----------------|
| `ElfSymbolInfo` | Symbol metadata | `{Size, Type, Binding, Visibility, SectionIndex}` |
| `DynamicEntries` | Dynamic section entries | `{Tag, Value}` pairs |
| `Relocations` | Relocation records | `{Address, Type, Name, Addend, SymbolIndex, SectionName, RelType}` |
| `ElfSymbolVersions` | Symbol versioning | Version-to-symbol mappings |

The `ElfReader` populates these auxiliary data tables during symbol processing, handling complex scenarios like symbol versioning and relocation processing for both dynamic and static symbols.

**Sources**: [src/AuxDataSchema.h:36-64](), [src/gtirb-builder/ElfReader.cpp:931-1071]()

## Architecture and Format Support

The GTIRB system supports multiple binary formats and architectures through a registration-based loader system that maps format-architecture-endianness combinations to specific loader implementations.

### Supported Target Configurations

```mermaid
graph TB
    subgraph "Supported Formats"
        ELF_FORMAT["ELF<br/>Executable and Linkable"]
        PE_FORMAT["PE<br/>Portable Executable"]
        RAW_FORMAT["RAW<br/>Raw Binary Data"]
        ARCHIVE_FORMAT["Archives<br/>AR Format"]
    end
    
    subgraph "Supported Architectures"
        X86_32["IA32<br/>x86 32-bit"]
        X86_64["X64<br/>x86 64-bit"]
        ARM_32["ARM<br/>32-bit ARM"]
        ARM_64["ARM64<br/>64-bit ARM"]
        MIPS_32["MIPS32<br/>Big/Little Endian"]
    end
    
    subgraph "Loader Registration"
        REGISTER["registerDatalogLoaders()<br/>Loader Mapping"]
        LOADER_MAP["Format + ISA + Endian<br/>-> Loader Function"]
    end
    
    ELF_FORMAT --> LOADER_MAP
    PE_FORMAT --> LOADER_MAP
    RAW_FORMAT --> LOADER_MAP
    
    X86_32 --> LOADER_MAP
    X86_64 --> LOADER_MAP
    ARM_32 --> LOADER_MAP
    ARM_64 --> LOADER_MAP
    MIPS_32 --> LOADER_MAP
    
    LOADER_MAP --> REGISTER
```

The loader registration system in `Registration.cpp` maps each supported combination to a specific loader function that handles architecture-specific processing requirements.

**Sources**: [src/Registration.cpp:87-154]()

### Archive File Processing

Archive files receive special handling through the `ArchiveReader` class, which extracts individual object files and processes them as separate GTIRB modules within a single IR container.

The archive processing pipeline handles multiple archive formats (GNU, BSD) and manages extended filename formats, symbol tables, and individual object file extraction for subsequent GTIRB conversion.

**Sources**: [src/gtirb-builder/ArchiveReader.cpp:45-154](), [src/gtirb-builder/GtirbBuilder.cpp:84-119]()

---

# Page: ELF Binary Processing

# ELF Binary Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AuxDataSchema.h](src/AuxDataSchema.h)
- [src/FunInfer.cpp](src/FunInfer.cpp)
- [src/Registration.cpp](src/Registration.cpp)
- [src/datalog/arch/arch.dl](src/datalog/arch/arch.dl)
- [src/datalog/arch/arm32/arch_arm.dl](src/datalog/arch/arm32/arch_arm.dl)
- [src/datalog/arch/arm32/jump_operations.dl](src/datalog/arch/arm32/jump_operations.dl)
- [src/datalog/arch/arm64/arch_arm64.dl](src/datalog/arch/arm64/arch_arm64.dl)
- [src/datalog/arch/intel/arch_x86.dl](src/datalog/arch/intel/arch_x86.dl)
- [src/datalog/arch/intel/arch_x86_32.dl](src/datalog/arch/intel/arch_x86_32.dl)
- [src/datalog/arch/intel/arch_x86_64.dl](src/datalog/arch/intel/arch_x86_64.dl)
- [src/datalog/arch/mips32/arch_mips32.dl](src/datalog/arch/mips32/arch_mips32.dl)
- [src/datalog/binary/elf/elf_binaries.dl](src/datalog/binary/elf/elf_binaries.dl)
- [src/datalog/binary/elf/exceptions.dl](src/datalog/binary/elf/exceptions.dl)
- [src/datalog/binary/pe/pe_binaries.dl](src/datalog/binary/pe/pe_binaries.dl)
- [src/datalog/symbols.dl](src/datalog/symbols.dl)
- [src/gtirb-builder/ElfReader.cpp](src/gtirb-builder/ElfReader.cpp)
- [src/gtirb-builder/ElfReader.h](src/gtirb-builder/ElfReader.h)
- [src/tests/Main.Test.cpp](src/tests/Main.Test.cpp)

</details>



This page documents ddisasm's ELF (Executable and Linkable Format) binary processing system, which transforms ELF binaries into GTIRB intermediate representation for analysis. The system handles ELF-specific features including section processing, symbol versioning, dynamic entries, exception handling information, and special cases like sectionless binaries.

For PE binary processing, see [PE Binary Processing](#4.3). For the broader binary processing pipeline context, see [Binary Processing Pipeline](#4).

## ELF Processing Architecture

The ELF processing system uses the LIEF library to parse ELF binaries and converts them into GTIRB IR format, while preserving ELF-specific information in auxiliary data structures.

```mermaid
graph TD
    LIEF["LIEF::ELF::Binary<br/>ELF Parser"] --> ElfReader["ElfReader<br/>Main Processing Class"]
    
    ElfReader --> buildSections["buildSections()<br/>Section Conversion"]
    ElfReader --> buildSymbols["buildSymbols()<br/>Symbol Processing"]
    ElfReader --> addAuxData["addAuxData()<br/>ELF Auxiliary Data"]
    
    buildSections --> GTIRB_Sections["GTIRB Sections<br/>with ELF Properties"]
    buildSymbols --> GTIRB_Symbols["GTIRB Symbols<br/>with Version Info"]
    addAuxData --> AuxData["ELF AuxData<br/>Relocations, Dynamic Entries"]
    
    GTIRB_Sections --> Module["GTIRB Module"]
    GTIRB_Symbols --> Module
    AuxData --> Module
    
    Module --> DatalogRules["ELF Datalog Rules<br/>elf_binaries.dl"]
    DatalogRules --> Analysis["ELF-Specific Analysis<br/>PLT, GOT, Exceptions"]
```

**ELF Processing Pipeline**

Sources: [src/gtirb-builder/ElfReader.cpp:51-57](), [src/gtirb-builder/ElfReader.h:43-55]()

## ElfReader Class Architecture

The `ElfReader` class extends `GtirbBuilder` and serves as the primary interface for ELF binary processing, managing the conversion from LIEF's ELF representation to GTIRB format.

```mermaid
graph TD
    GtirbBuilder["GtirbBuilder<br/>Base Class"] --> ElfReader["ElfReader<br/>ELF Processor"]
    
    subgraph "Core Processing Methods"
        ElfReader --> buildSections["buildSections()<br/>Convert ELF sections to GTIRB"]
        ElfReader --> buildSymbols["buildSymbols()<br/>Process symbols with versioning"] 
        ElfReader --> addEntryBlock["addEntryBlock()<br/>Create entry point block"]
        ElfReader --> addAuxData["addAuxData()<br/>Add ELF auxiliary data"]
    end
    
    subgraph "Special Cases"
        ElfReader --> resurrectSections["resurrectSections()<br/>Handle sectionless binaries"]
        ElfReader --> resurrectSymbols["resurrectSymbols()<br/>Recover stripped symbols"]
        ElfReader --> createGPforMIPS["createGPforMIPS()<br/>MIPS global pointer"]
    end
    
    subgraph "Symbol Versioning System"
        buildSymbols --> updateVersionMap["updateVersionMap()<br/>Track symbol versions"]
        buildSymbols --> getVersionedName["getVersionedName()<br/>Generate versioned names"]
        buildSymbols --> LiefToGtirbSymbols["LiefToGtirbSymbols<br/>Symbol mapping"]
    end
    
    subgraph "Data Members"
        ElfReader --> Elf["std::shared_ptr<LIEF::ELF::Binary><br/>LIEF ELF object"]
        ElfReader --> VersionToIds["VersionToIds<br/>Version string mapping"]
        ElfReader --> Symbols["Symbols<br/>Symbol version tracking"]
        ElfReader --> SectionRelocations["SectionRelocations<br/>Section address mapping"]
    end
```

**ElfReader Class Structure and Methods**

Sources: [src/gtirb-builder/ElfReader.h:43-111](), [src/gtirb-builder/ElfReader.cpp:51-57]()

## Section Processing System

ELF sections are converted to GTIRB sections with appropriate flags and properties, handling both regular sections and special cases like TLS sections and relocated object files.

```mermaid
graph TD
    ELF_Sections["ELF Sections<br/>LIEF Section Objects"] --> SectionAnalysis["Section Analysis"]
    
    SectionAnalysis --> LoadedCheck{"section.has(ALLOC)"}
    LoadedCheck -->|Yes| ProcessLoaded["Process Loaded Section"]
    LoadedCheck -->|No| CheckLiteral{"In Literals Set?"}
    CheckLiteral -->|Yes| ProcessLiteral["Process Literal Section"]
    CheckLiteral -->|No| Skip["Skip Section"]
    
    ProcessLoaded --> FlagMapping["Map ELF Flags to GTIRB"]
    FlagMapping --> Executable["EXECINSTR → Executable"]
    FlagMapping --> Writable["WRITE → Writable"] 
    FlagMapping --> TLS["TLS → ThreadLocal"]
    FlagMapping --> Initialized["!NOBITS → Initialized"]
    
    ProcessLoaded --> SpecialCases["Handle Special Cases"]
    SpecialCases --> TlsRebase["TLS Section Rebasing<br/>tlsBaseAddress()"]
    SpecialCases --> ObjFileReloc["Object File Relocation<br/>SectionRelocations map"]
    
    ProcessLoaded --> CreateByteInterval["Create ByteInterval<br/>with section content"]
    ProcessLiteral --> CreateDataBlock["Create DataBlock<br/>for literal data"]
    
    CreateByteInterval --> AuxDataUpdate["Update AuxData"]
    CreateDataBlock --> AuxDataUpdate
    AuxDataUpdate --> SectionIndex["SectionIndex<br/>section index mapping"]
    AuxDataUpdate --> SectionProperties["SectionProperties<br/>ELF type and flags"]
    AuxDataUpdate --> Alignment["Alignment<br/>section alignment"]
```

**Section Processing Flow**

Sources: [src/gtirb-builder/ElfReader.cpp:618-773](), [src/gtirb-builder/ElfReader.h:108-109]()

## Symbol Processing and Versioning

ELF symbol processing handles complex versioning schemes where symbols can have multiple versions from different symbol tables (.dynsym, .symtab).

```mermaid
graph TD
    ELF_Symbols["ELF Symbol Tables<br/>.dynsym, .symtab"] --> LoadSymbols["LoadSymbols Lambda<br/>Process each table"]
    
    LoadSymbols --> updateVersionMap["updateVersionMap()<br/>Track symbol versions"]
    
    subgraph "Symbol Key Generation"
        updateVersionMap --> getSymbolKey["getSymbolKey()<br/>Create unique key"]
        getSymbolKey --> SymbolKey["SymbolKey Tuple<br/>(Value,Size,Type,Binding,Visibility,SecIndex,Name)"]
    end
    
    subgraph "Version Processing"
        updateVersionMap --> HasVersion{"symbol.has_version()"}
        HasVersion -->|Yes| DynSymVersion["Use symbol_version()->value()"]
        HasVersion -->|No| ParseName["getNameAndVersionStr()<br/>Parse Name@Version"]
        
        ParseName --> VersionToIds["VersionToIds Map<br/>Version string → Version IDs"]
        DynSymVersion --> VersionMap["VersionMap<br/>Version → Table Indexes"]
        VersionToIds --> VersionMap
    end
    
    subgraph "Symbol Creation"
        VersionMap --> CreateGtirbSymbol["Create GTIRB Symbol<br/>with versioned name"]
        CreateGtirbSymbol --> VersionedName["Versioned Name<br/>Name@VersionID"]
        CreateGtirbSymbol --> SpecialSections["Handle Special Sections<br/>UNDEF, ABS, etc."]
        CreateGtirbSymbol --> LiefToGtirbSymbols["Update Symbol Mapping"]
    end
    
    subgraph "AuxData Generation"
        CreateGtirbSymbol --> SymbolInfo["ElfSymbolInfo<br/>(Size,Type,Binding,Visibility,SecIndex)"]
        CreateGtirbSymbol --> SymbolTabIdxInfo["ElfSymbolTabIdxInfo<br/>Table index information"]
        CreateGtirbSymbol --> SymVerEntries["ElfSymbolVersionsEntries<br/>Version entries"]
    end
```

**Symbol Processing with Version Handling**

Sources: [src/gtirb-builder/ElfReader.cpp:931-1050](), [src/gtirb-builder/ElfReader.cpp:863-929]()

## Sectionless Binary Support

For stripped binaries without section headers, ddisasm reconstructs essential sections by analyzing program headers and dynamic entries.

```mermaid
graph TD
    SectionlessCheck{"sections().size() == 0"} -->|Yes| resurrectSections["resurrectSections()"]
    
    resurrectSections --> GetDynEntries["getDynamicEntries()<br/>Parse dynamic section"]
    GetDynEntries --> SegmentAnalysis["Analyze LOAD segments"]
    
    SegmentAnalysis --> RXSegment["RX Segment<br/>Executable code"]
    SegmentAnalysis --> RWSegment["RW Segment<br/>Data sections"]
    
    RXSegment --> FakeTextSection["Create .fake.text.segment<br/>Executable section"]
    
    RWSegment --> GotAnalysis["GOT Analysis<br/>PLTGOT dynamic entry"]
    GotAnalysis --> CreateGot["Create .got section<br/>From PLTGOT address"]
    GotAnalysis --> CreateFakeData["Create .fake.data<br/>Before GOT"]
    GotAnalysis --> CreateBss["Create .bss section<br/>Zero-filled region"]
    
    CreateGot --> BssDetection["BSS Detection<br/>Find consecutive zeros"]
    BssDetection --> BssDistance["BssDistance calculation<br/>Offset to zero region"]
    
    subgraph "Section Properties"
        FakeTextSection --> SetFlags1["Set section flags<br/>Loaded, Readable, Executable"]
        CreateGot --> SetFlags2["Set section flags<br/>Loaded, Readable, Writable"]  
        CreateFakeData --> SetFlags3["Set section flags<br/>Loaded, Readable, Writable"]
        CreateBss --> SetFlags4["Set section flags<br/>Loaded, Readable, Writable"]
    end
    
    SetFlags1 --> UpdateAuxData["Update AuxData<br/>Alignment, SectionIndex, SectionProperties"]
    SetFlags2 --> UpdateAuxData
    SetFlags3 --> UpdateAuxData
    SetFlags4 --> UpdateAuxData
```

**Sectionless Binary Reconstruction**

Sources: [src/gtirb-builder/ElfReader.cpp:75-272](), [src/gtirb-builder/ElfReader.cpp:371-439]()

## ELF-Specific Datalog Rules

The ELF processing system integrates with Souffle Datalog analysis through ELF-specific rules that handle PLT/GOT analysis, exception processing, and binary format detection.

| Rule Category | Purpose | Key Predicates |
|---|---|---|
| Section Classification | Identify ELF section types and properties | `elf_section_type/2`, `data_section/1`, `bss_section/1` |
| PLT/GOT Analysis | Analyze procedure linkage tables | `plt_entry/2`, `plt_block/2`, `got_section/1` |
| Exception Handling | Process DWARF exception information | `fde_entry/6`, `lsda_callsite/8`, `cie_entry/4` |
| Dynamic Analysis | Handle dynamic linking structures | `pe_data_directory/3` (shared predicates) |
| Binary Format | ELF-specific binary properties | `binary_format("ELF")` conditions |

**ELF Datalog Rule Categories**

Sources: [src/datalog/binary/elf/elf_binaries.dl:27-330](), [src/datalog/binary/elf/exceptions.dl:23-330]()

## Exception Handling Integration

ELF binaries contain DWARF exception handling information that ddisasm processes to generate CFI (Call Frame Information) directives and symbolic expressions for exception tables.

```mermaid
graph TD
    EH_Frame[".eh_frame Section<br/>DWARF Exception Data"] --> CIE_Entries["CIE Entries<br/>cie_entry/4"]
    EH_Frame --> FDE_Entries["FDE Entries<br/>fde_entry/6"]
    
    GCC_Except[".gcc_except_table<br/>LSDA Data"] --> LSDA_Entries["LSDA Entries<br/>lsda/7"]
    LSDA_Entries --> CallSites["Call Sites<br/>lsda_callsite/8"]
    LSDA_Entries --> TypeTable["Type Table<br/>lsda_type_entry/3"]
    
    subgraph "CFI Processing"
        FDE_Entries --> FDE_Instructions["FDE Instructions<br/>fde_instruction/7"]
        FDE_Instructions --> CFI_Directives["CFI Directives<br/>cfi_directive/8"]
        CFI_Directives --> StartProc[".cfi_startproc"]
        CFI_Directives --> EndProc[".cfi_endproc"]
        CFI_Directives --> LSDA_Ref[".cfi_lsda"]
        CFI_Directives --> Personality[".cfi_personality"]
    end
    
    subgraph "Symbolization"
        CallSites --> RegionSymbols["Region Symbol Expressions<br/>lsda_symbol_minus_symbol/7"]
        TypeTable --> TypeSymbols["Type Symbol Expressions<br/>symbolic_data/3"]
        FDE_Instructions --> SpecialEncoding["Special Encodings<br/>symbol_special_encoding/2"]
        SpecialEncoding --> ULEB128["uleb128 encoding"]
        SpecialEncoding --> SLEB128["sleb128 encoding"]
    end
    
    RegionSymbols --> SymbolicExpressions["Symbolic Expressions<br/>in GTIRB"]
    TypeSymbols --> SymbolicExpressions
    CFI_Directives --> GtirbAuxData["GTIRB AuxData<br/>CFI Information"]
```

**Exception Handling Data Flow**

Sources: [src/datalog/binary/elf/exceptions.dl:28-330](), [src/datalog/binary/elf/elf_binaries.dl:187-330]()

---

# Page: PE Binary Processing

# PE Binary Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gtirb-builder/PeReader.cpp](src/gtirb-builder/PeReader.cpp)
- [src/gtirb-builder/PeReader.h](src/gtirb-builder/PeReader.h)
- [src/gtirb-decoder/format/PeLoader.cpp](src/gtirb-decoder/format/PeLoader.cpp)
- [src/gtirb-decoder/format/PeLoader.h](src/gtirb-decoder/format/PeLoader.h)
- [src/gtirb-decoder/target/PeX64Loader.h](src/gtirb-decoder/target/PeX64Loader.h)
- [src/gtirb-decoder/target/PeX86Loader.h](src/gtirb-decoder/target/PeX86Loader.h)

</details>



This page documents ddisasm's support for PE (Portable Executable) binary format processing on Windows platforms. The PE processing system converts Windows executables and DLLs into GTIRB intermediate representation and loads PE-specific information for Datalog analysis.

For ELF binary processing, see [ELF Binary Processing](#4.2). For general GTIRB structure, see [GTIRB Intermediate Representation](#4.1).

## PE Reader Architecture

The PE binary processing is centered around the `PeReader` class, which inherits from `GtirbBuilder` and uses the LIEF library to parse PE files. The `PeReader` orchestrates the conversion of PE binaries into GTIRB modules with appropriate auxiliary data.

```mermaid
graph TB
    PE_FILE["PE Binary File"] --> LIEF_PE["LIEF::PE::Binary"]
    LIEF_PE --> PE_READER["PeReader"]
    
    subgraph PE_READER["PeReader Processing"]
        BUILD["build()"] --> INIT_MODULE["initModule()"]
        INIT_MODULE --> BUILD_SECTIONS["buildSections()"]
        BUILD_SECTIONS --> BUILD_SYMBOLS["buildSymbols()"]
        BUILD_SYMBOLS --> ADD_ENTRY["addEntryBlock()"]
        ADD_ENTRY --> ADD_AUX["addAuxData()"]
    end
    
    subgraph AUX_DATA["PE Auxiliary Data Extraction"]
        RESOURCES["resources()"]
        IMPORT_ENTRIES["importEntries()"]
        EXPORT_ENTRIES["exportEntries()"]
        DATA_DIRS["dataDirectories()"]
        DEBUG_DATA["debugData()"]
    end
    
    ADD_AUX --> RESOURCES
    ADD_AUX --> IMPORT_ENTRIES
    ADD_AUX --> EXPORT_ENTRIES
    ADD_AUX --> DATA_DIRS
    ADD_AUX --> DEBUG_DATA
    
    PE_READER --> GTIRB_MODULE["GTIRB Module with PE AuxData"]
```

Sources: [src/gtirb-builder/PeReader.h:28-50](), [src/gtirb-builder/PeReader.cpp:33-58]()

## PE Section Processing

PE sections are processed with their specific characteristics and converted to GTIRB sections. The system handles executable, readable, writable, and initialized flags, while filtering out discardable sections.

```mermaid
graph LR
    PE_SECTIONS["PE Sections"] --> CHARACTERISTICS["Section Characteristics"]
    
    subgraph CHARACTERISTICS["Section Characteristics Analysis"]
        EXECUTABLE["MEM_EXECUTE"]
        READABLE["MEM_READ"] 
        WRITABLE["MEM_WRITE"]
        INITIALIZED["!CNT_UNINITIALIZED_DATA"]
        DISCARDABLE["MEM_DISCARDABLE"]
    end
    
    CHARACTERISTICS --> FILTER["Filter Allocated & Non-Discardable"]
    FILTER --> GTIRB_SECTION["GTIRB Section"]
    
    subgraph GTIRB_SECTION["GTIRB Section Creation"]
        FLAGS["Section Flags"]
        BYTE_INTERVAL["ByteInterval Creation"]
        SECTION_PROPS["SectionProperties AuxData"]
    end
    
    GTIRB_SECTION --> MODULE["GTIRB Module"]
```

The section processing handles both initialized and uninitialized sections differently. Initialized sections get their content copied into `ByteInterval` objects, while uninitialized sections create empty intervals of the appropriate size.

| PE Section Flag | GTIRB Section Flag | Description |
|---|---|---|
| `MEM_EXECUTE` | `Executable` | Section contains executable code |
| `MEM_READ` | `Readable` | Section is readable |
| `MEM_WRITE` | `Writable` | Section is writable |
| `!CNT_UNINITIALIZED_DATA` | `Initialized` | Section has initial data |
| - | `Loaded` | Added for all allocated sections |

Sources: [src/gtirb-builder/PeReader.cpp:67-127]()

## Symbol and Import/Export Handling

The PE reader extracts and processes import and export tables, creating GTIRB symbols and auxiliary data for later analysis. Import entries support both named imports and ordinal-based imports.

```mermaid
graph TB
    subgraph IMPORTS["Import Processing"]
        PE_IMPORTS["Pe->imports()"] --> IMPORT_LOOP["For Each Import Library"]
        IMPORT_LOOP --> IMPORT_ENTRIES["Process Import Entries"]
        IMPORT_ENTRIES --> IAT_ADDR["IAT Address + ImageBase"]
        IAT_ADDR --> FUNCTION_NAME["Function Name or Ordinal"]
    end
    
    subgraph EXPORTS["Export Processing"] 
        PE_EXPORTS["Pe->get_export()->entries()"] --> EXPORT_LOOP["For Each Export"]
        EXPORT_LOOP --> EXPORT_ADDR["Address + ImageBase"]
        EXPORT_ADDR --> EXPORT_NAME["Export Name"]
    end
    
    subgraph SYMBOLS["Symbol Creation"]
        IMPORTED_SYMS["Imported Symbols"]
        EXPORTED_SYMS["Exported Symbols"]
        GTIRB_SYMS["GTIRB Symbols"]
    end
    
    IMPORTS --> IMPORTED_SYMS
    EXPORTS --> EXPORTED_SYMS
    IMPORTED_SYMS --> GTIRB_SYMS
    EXPORTED_SYMS --> GTIRB_SYMS
    
    GTIRB_SYMS --> AUX_DATA["PeImportedSymbols & PeExportedSymbols AuxData"]
```

The system handles duplicate import entries by maintaining a set of imported names to avoid creating duplicate symbols. Import entries can reference functions either by name or by ordinal number.

Sources: [src/gtirb-builder/PeReader.cpp:129-155](), [src/gtirb-builder/PeReader.cpp:393-425]()

## PE-Specific Data Extraction

The PE reader extracts comprehensive auxiliary data including resources, data directories, debug information, and load configuration data. This information is stored in GTIRB auxiliary data tables for use during analysis.

### Auxiliary Data Types

| AuxData Schema | Purpose | Data Source |
|---|---|---|
| `BinaryType` | Executable type (EXE/DLL) and subsystem | PE header characteristics |
| `Libraries` | Imported library names | Import table |
| `Relocations` | Base relocation entries | Relocation table |
| `ImportEntries` | Detailed import information | Import address table |
| `ExportEntries` | Export table data | Export directory |
| `PeResources` | Embedded resources | Resource directory |
| `PeDataDirectories` | Data directory entries | PE optional header |
| `PeDebugData` | Debug information | Debug directory |
| `PeLoadConfig` | Load configuration data | Load config directory |

```mermaid
graph TB
    PE_BINARY["PE Binary"] --> OPTIONAL_HEADER["Optional Header"]
    PE_BINARY --> DATA_DIRS["Data Directories"]
    PE_BINARY --> DEBUG_DIR["Debug Directory"]
    PE_BINARY --> LOAD_CONFIG["Load Configuration"]
    PE_BINARY --> RESOURCES["Resource Directory"]
    PE_BINARY --> RELOCATIONS["Relocation Table"]
    
    OPTIONAL_HEADER --> BINARY_TYPE["BinaryType AuxData"]
    DATA_DIRS --> PE_DATA_DIRS["PeDataDirectories AuxData"]
    DEBUG_DIR --> PE_DEBUG["PeDebugData AuxData"]  
    LOAD_CONFIG --> PE_LOAD_CONFIG["PeLoadConfig AuxData"]
    RESOURCES --> PE_RESOURCES["PeResources AuxData"]
    RELOCATIONS --> RELOC_AUX["Relocations AuxData"]
    
    subgraph AUX_DATA["GTIRB Auxiliary Data"]
        BINARY_TYPE
        PE_DATA_DIRS
        PE_DEBUG
        PE_LOAD_CONFIG
        PE_RESOURCES
        RELOC_AUX
    end
```

The resource processing is particularly complex, involving reconstruction of resource headers and mapping resource data to byte intervals in the GTIRB representation.

Sources: [src/gtirb-builder/PeReader.cpp:172-236](), [src/gtirb-builder/PeReader.cpp:238-453]()

## Data Loading for Analysis

PE-specific data is loaded into Souffle relations for Datalog analysis through dedicated loader functions. The loading system separates symbol-related data from structural data directories.

```mermaid
graph LR
    GTIRB_MODULE["GTIRB Module"] --> PE_SYMBOL_LOADER["PeSymbolLoader"]
    GTIRB_MODULE --> PE_DATA_DIR_LOADER["PeDataDirectoryLoader"]
    
    subgraph PE_SYMBOL_LOADER["PeSymbolLoader Function"]
        EXPORT_REL["pe_export_entry relation"]
        IMPORT_REL["pe_import_entry relation"] 
        RELOC_REL["relocation relation"]
    end
    
    subgraph PE_DATA_DIR_LOADER["PeDataDirectoryLoader Function"]
        DATA_DIR_REL["pe_data_directory relation"]
        DEBUG_REL["pe_debug_data relation"]
        LOAD_CONFIG_REL["pe_load_config relation"]
    end
    
    PE_SYMBOL_LOADER --> SOUFFLE["Souffle Program"]
    PE_DATA_DIR_LOADER --> SOUFFLE
```

The loader functions use template specializations to convert GTIRB auxiliary data into Souffle tuples with proper field mapping.

Sources: [src/gtirb-decoder/format/PeLoader.cpp:25-67](), [src/gtirb-decoder/format/PeLoader.h:34-43]()

## Architecture-Specific Processing

PE processing is integrated with architecture-specific loaders to create complete analysis pipelines for x86 and x64 Windows binaries.

```mermaid
graph TB
    subgraph PEX86_LOADER["PeX86Loader Composition"]
        MODULE_LOADER_X86["ModuleLoader"]
        SECTION_LOADER_X86["SectionLoader"] 
        X86_LOADER["X86Loader"]
        DATA_LOADER_X86["DataLoader(DWORD)"]
        PE_SYMBOL_LOADER_X86["PeSymbolLoader"]
        PE_DATA_DIR_LOADER_X86["PeDataDirectoryLoader"]
        SOUFFLE_X86["souffle_disasm_x86_32"]
    end
    
    subgraph PEX64_LOADER["PeX64Loader Composition"]
        MODULE_LOADER_X64["ModuleLoader"]
        SECTION_LOADER_X64["SectionLoader"]
        X64_LOADER["X64Loader"] 
        DATA_LOADER_X64["DataLoader(QWORD)"]
        PE_SYMBOL_LOADER_X64["PeSymbolLoader"]
        PE_DATA_DIR_LOADER_X64["PeDataDirectoryLoader"]
        SOUFFLE_X64["souffle_disasm_x86_64"]
    end
    
    PE_BINARY["PE Binary"] --> ARCH_DETECT["Architecture Detection"]
    ARCH_DETECT --> PEX86_LOADER
    ARCH_DETECT --> PEX64_LOADER
```

The architecture-specific loaders combine format-specific PE processing with architecture-specific instruction decoding and analysis rules. The key difference between x86 and x64 loaders is the pointer size handling in the `DataLoader` component.

Sources: [src/gtirb-decoder/target/PeX86Loader.h:33-43](), [src/gtirb-decoder/target/PeX64Loader.h:33-43]()

## Limitations and Warnings

The PE processing system includes detection and warnings for unsupported features:

- **Control Flow Guard (CFG)**: Detected but not fully supported
- **Profile Guided Optimization (POGO)**: Detected with warnings issued

These limitations are handled gracefully with warning messages to inform users about potential analysis gaps.

Sources: [src/gtirb-builder/PeReader.cpp:42-57]()

---

# Page: Application Framework

# Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Main.cpp](src/Main.cpp)
- [src/passes/FunctionInferencePass.cpp](src/passes/FunctionInferencePass.cpp)
- [src/passes/FunctionInferencePass.h](src/passes/FunctionInferencePass.h)
- [src/passes/NoReturnPass.cpp](src/passes/NoReturnPass.cpp)
- [src/passes/NoReturnPass.h](src/passes/NoReturnPass.h)
- [src/passes/SccPass.cpp](src/passes/SccPass.cpp)
- [src/tests/NoReturnPass.Test.cpp](src/tests/NoReturnPass.Test.cpp)
- [src/tests/SccPass.Test.cpp](src/tests/SccPass.Test.cpp)

</details>



The Application Framework encompasses ddisasm's main application architecture, including the entry point execution flow, analysis pipeline coordination, and the pass-based analysis system. This framework orchestrates the entire disassembly process from binary input to final output generation.

For information about the specific analysis algorithms and Souffle Datalog implementation, see [Analysis Engine](#3). For details about binary format processing and GTIRB representation, see [Binary Processing Pipeline](#4).

## Main Application Architecture

The application follows a pipeline-based architecture where the main entry point coordinates binary parsing, analysis execution, and output generation through a series of configurable analysis passes.

```mermaid
flowchart TD
    CLI["Command Line Interface<br/>main()"] --> PARSE["Binary Parsing<br/>GtirbBuilder::read()"]
    PARSE --> PIPELINE["AnalysisPipeline<br/>Setup & Configuration"]
    
    PIPELINE --> PASSES["Analysis Passes<br/>DisassemblyPass<br/>SccPass<br/>NoReturnPass<br/>FunctionInferencePass"]
    
    PASSES --> TRANSFORM["GTIRB Transformation<br/>AuxData Updates"]
    TRANSFORM --> OUTPUT["Output Generation<br/>GTIRB/JSON/Assembly"]
    
    CONFIG["Configuration<br/>--debug-dir<br/>--interpreter<br/>--hints<br/>--threads"] --> PIPELINE
    
    subgraph "Pass Execution"
        LOAD["loadImpl()"]
        ANALYZE["analyzeImpl()"]  
        TRANS["transformImpl()"]
        LOAD --> ANALYZE --> TRANS
    end
    
    PASSES --> LOAD
```

*Application Framework Main Flow*

The main application in [`src/Main.cpp`](src/Main.cpp:126-456)() orchestrates the entire process through distinct phases: command-line processing, binary parsing via `GtirbBuilder`, pipeline configuration, pass execution, and output generation.

**Sources:** `src/Main.cpp:126-456`, `src/AnalysisPipeline.h:48-59`

## Analysis Pipeline Architecture

The `AnalysisPipeline` class provides a framework for executing analysis passes in sequence, with support for debugging, profiling, and interpreter-based execution.

```mermaid
classDiagram
    class AnalysisPipeline {
        +push~T~()
        +addListener()
        +run(Context, Module)
        +setDatalogThreadCount()
        +setDatalogProfileDir()
        +configureDebugDir()
        +configureSouffleInterpreter()
        +loadHints()
        +enableSouffleOutputs()
    }
    
    class AnalysisPass {
        <<abstract>>
        +getName() string
        +hasLoad() bool
        +hasTransform() bool
        +load()
        +analyze() 
        +transform()
        #loadImpl()
        #analyzeImpl()
        #transformImpl()
    }
    
    class DatalogAnalysisPass {
        <<abstract>>
        #Program SouffleProgram*
        +getSourceFilename() string
    }
    
    class DisassemblyPass {
        +getName() "disassembly"
        +getSourceFilename() "main.dl"
    }
    
    class FunctionInferencePass {
        +getName() "function inference" 
        +getSourceFilename() "function_inference.dl"
    }
    
    class NoReturnPass {
        +getName() "no return analysis"
        +getSourceFilename() "no_return_analysis.dl"
    }
    
    class SccPass {
        +getName() "scc analysis"
        -Sccs map~UUID, size_t~
    }
    
    AnalysisPipeline --> AnalysisPass : manages
    AnalysisPass <|-- DatalogAnalysisPass
    AnalysisPass <|-- SccPass
    DatalogAnalysisPass <|-- DisassemblyPass
    DatalogAnalysisPass <|-- FunctionInferencePass  
    DatalogAnalysisPass <|-- NoReturnPass
```

*Analysis Pass Class Hierarchy*

The pipeline executes passes in registration order, with each pass implementing a three-phase execution model: load data from GTIRB, analyze using Souffle or other algorithms, and transform the GTIRB representation with results.

**Sources:** `src/passes/FunctionInferencePass.h:30-61`, `src/passes/NoReturnPass.h:30-61`, `src/passes/SccPass.cpp:49-97`

## Pass Execution Model

Analysis passes follow a standardized execution pattern with three distinct phases, allowing for modular and composable analysis components.

| Phase | Method | Purpose | GTIRB Access |
|-------|--------|---------|--------------|
| Load | `loadImpl()` | Extract data from GTIRB into analysis format | Read-only |
| Analyze | `analyzeImpl()` | Perform analysis computations | No access |
| Transform | `transformImpl()` | Apply results back to GTIRB | Read-write |

```mermaid
sequenceDiagram
    participant Pipeline as "AnalysisPipeline"
    participant Pass as "AnalysisPass"
    participant Module as "gtirb::Module"
    participant Program as "SouffleProgram"
    
    Pipeline->>Pass: load(Context, Module)
    Pass->>Module: Read GTIRB data
    Pass->>Program: Load facts into Souffle
    
    Pipeline->>Pass: analyze(Module)  
    Pass->>Program: Execute Datalog rules
    Pass->>Pass: Process results
    
    Pipeline->>Pass: transform(Context, Module)
    Pass->>Module: Update AuxData tables
    Pass->>Module: Modify CFG/symbols
```

*Pass Execution Sequence*

This pattern ensures clean separation between data extraction, computation, and result integration, enabling passes to be developed and tested independently.

**Sources:** `src/passes/FunctionInferencePass.cpp:144-170`, `src/passes/NoReturnPass.cpp:57-70`, `src/passes/SccPass.cpp:49-97`

## Core Analysis Passes

The framework includes several built-in analysis passes that perform different aspects of binary analysis, from basic disassembly to high-level function boundary inference.

```mermaid
flowchart LR
    subgraph "Required Passes"
        DISASM["DisassemblyPass<br/>Code inference<br/>Symbolization<br/>CFG construction"]
    end
    
    subgraph "Optional Function Analysis"
        SCC["SccPass<br/>Strongly connected<br/>components"]
        NORET["NoReturnPass<br/>Remove fallthrough<br/>from no-return calls"]
        FUNC["FunctionInferencePass<br/>Refine function<br/>boundaries"]
        
        SCC --> NORET --> FUNC
    end
    
    DISASM --> SCC
    
    SKIP["--skip-function-analysis<br/>Command line flag"] -.-> SCC
    SKIP -.-> NORET  
    SKIP -.-> FUNC
```

*Analysis Pass Dependencies*

The `DisassemblyPass` is always executed and performs the core disassembly work. The function analysis passes are optional and can be skipped via the `--skip-function-analysis` flag in [`src/Main.cpp:281-286`](src/Main.cpp:281-286)().

**Sources:** `src/Main.cpp:276-286`, `src/passes/DisassemblyPass.h:55`, `src/passes/FunctionInferencePass.h:30-32`, `src/passes/NoReturnPass.h:30-33`

## Pass Implementation Details

### FunctionInferencePass

The `FunctionInferencePass` refines function boundaries by analyzing Souffle results and creating appropriate GTIRB function representations with proper symbol mappings.

Key operations in [`src/passes/FunctionInferencePass.cpp:35-142`](src/passes/FunctionInferencePass.cpp:35-142)():
- Processes `function_entry_final` relation to identify function entry points
- Creates UUID mappings between functions and entry blocks
- Generates synthetic labels for functions without existing symbols
- Updates `FunctionEntries`, `FunctionBlocks`, and `FunctionNames` AuxData tables

### NoReturnPass

The `NoReturnPass` refines the control flow graph by removing fallthrough edges from blocks that call functions that never return.

Implementation in [`src/passes/NoReturnPass.cpp:30-55`](src/passes/NoReturnPass.cpp:30-55)():
- Analyzes `block_call_no_return` relation results
- Removes `EdgeType::Fallthrough` edges from identified no-return blocks
- Uses `boost::remove_edge_if` to filter the GTIRB CFG

### SccPass

The `SccPass` computes strongly connected components in the control flow graph, focusing on intraprocedural analysis by filtering out call and return edges.

Implementation in [`src/passes/SccPass.cpp:54-91`](src/passes/SccPass.cpp:54-91)():
- Applies `KeepIntraProcedural` edge filter to exclude calls/returns
- Uses Boost Graph Library's `strong_components` algorithm
- Stores results in `Sccs` AuxData table mapping UUIDs to component IDs

**Sources:** `src/passes/FunctionInferencePass.cpp:35-142`, `src/passes/NoReturnPass.cpp:30-55`, `src/passes/SccPass.cpp:33-91`

## Configuration and Extensibility

The pipeline supports extensive configuration for debugging, profiling, and custom analysis scenarios.

| Configuration | Purpose | Implementation |
|---------------|---------|----------------|
| `--debug-dir` | CSV output for debugging | [`src/Main.cpp:295-298`](src/Main.cpp:295-298)() |
| `--interpreter` | Use Souffle interpreter | [`src/Main.cpp:300-305`](src/Main.cpp:300-305)() |
| `--threads` | Datalog parallelism | [`src/Main.cpp:288`](src/Main.cpp:288)() |
| `--profile` | Souffle profiling | [`src/Main.cpp:289-293`](src/Main.cpp:289-293)() |
| `--hints` | User-provided hints | [`src/Main.cpp:309-312`](src/Main.cpp:309-312)() |
| `--with-souffle-relations` | Export Datalog facts | [`src/Main.cpp:314-317`](src/Main.cpp:314-317)() |

The framework's modular design allows for easy addition of new analysis passes by inheriting from `AnalysisPass` or `DatalogAnalysisPass` and implementing the three-phase execution pattern.

**Sources:** `src/Main.cpp:132-166`, `src/Main.cpp:288-317`

---

# Page: Main Application Flow

# Main Application Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Main.cpp](src/Main.cpp)

</details>



This document describes ddisasm's main execution pipeline, from command-line processing through binary analysis to output generation. It covers the orchestration logic in the main application entry point, showing how the various analysis components are initialized and executed.

For details about the individual analysis passes themselves, see [Analysis Passes](#5.2). For information about how data is loaded into the Souffle analysis engine, see [Data Loading System](#5.3).

## Overview

The main application flow follows a linear pipeline that transforms input binaries into disassembled output through several distinct phases:

```mermaid
flowchart TD
    START[/"ddisasm command invocation"/] --> REGISTER["Register components<br/>registerAuxDataTypes()<br/>registerDatalogLoaders()<br/>gtirb_pprint::registerPrettyPrinters()"]
    
    REGISTER --> CLI["Command-line parsing<br/>boost::program_options"]
    CLI --> VALIDATE["Argument validation<br/>checkOutputParamIsWritable()"]
    
    VALIDATE --> BUILD["GTIRB construction<br/>GtirbBuilder::read()"]
    BUILD --> SETUP["AnalysisPipeline setup<br/>Pass registration<br/>Configuration"]
    
    SETUP --> EXECUTE["Pipeline execution<br/>Pipeline.run() per module"]
    EXECUTE --> OUTPUT["Output generation<br/>GTIRB, JSON, Assembly"]
    
    OUTPUT --> END[/"Process completion"/]
```

**Main Application Flow Overview**

Sources: [src/Main.cpp:126-456]()

## Command-Line Processing

The main function uses `boost::program_options` to handle command-line argument parsing and validation. The application supports multiple output formats and various analysis configuration options.

### Argument Definition and Parsing

```mermaid
flowchart LR
    subgraph "Command Line Options"
        INPUT[["input-file"]]
        OUTPUT_IR[["--ir"]]
        OUTPUT_JSON[["--json"]]
        OUTPUT_ASM[["--asm"]]
        DEBUG_OPT[["--debug"]]
        THREADS[["--threads"]]
        NO_ANALYSIS[["--no-analysis"]]
        INTERPRETER[["--interpreter"]]
        HINTS[["--hints"]]
    end
    
    subgraph "Validation Functions"
        CHECK_WRITABLE["checkOutputParamIsWritable()"]
        CHECK_PATH["checkPathIsWritable()"]
    end
    
    INPUT --> VARIABLES_MAP["po::variables_map vm"]
    OUTPUT_IR --> VARIABLES_MAP
    OUTPUT_JSON --> VARIABLES_MAP
    OUTPUT_ASM --> VARIABLES_MAP
    DEBUG_OPT --> VARIABLES_MAP
    THREADS --> VARIABLES_MAP
    NO_ANALYSIS --> VARIABLES_MAP
    INTERPRETER --> VARIABLES_MAP
    HINTS --> VARIABLES_MAP
    
    VARIABLES_MAP --> CHECK_WRITABLE
    CHECK_WRITABLE --> CHECK_PATH
```

**Command-Line Processing Components**

The application performs several validation steps before proceeding with analysis:

| Validation Check | Purpose | Code Location |
|------------------|---------|---------------|
| Input file presence | Ensures required input file is specified | [src/Main.cpp:197-202]() |
| Output path writability | Validates output file paths can be created | [src/Main.cpp:114-124]() |
| Interpreter dependencies | Checks `--debug-dir` when using `--interpreter` | [src/Main.cpp:204-209]() |
| Profile configuration | Validates profiling setup requirements | [src/Main.cpp:212-218]() |

Sources: [src/Main.cpp:132-218]()

## GTIRB Initialization

The application uses `GtirbBuilder::read()` to parse the input binary and construct the initial GTIRB intermediate representation. This phase handles multiple binary formats and creates the foundational data structure for analysis.

```mermaid
flowchart TD
    INPUT_FILE["Input binary file<br/>(ELF, PE, Archive)"] --> GTIRB_BUILDER["GtirbBuilder::read()"]
    
    GTIRB_BUILDER --> SUCCESS{{"Success?"}}
    SUCCESS -->|No| ERROR["Error handling<br/>Print error message<br/>Exit with code 1"]
    SUCCESS -->|Yes| GTIRB_RESULT["std::unique_ptr<GtirbZeroBuilder>"]
    
    GTIRB_RESULT --> MODULE_COUNT["Count modules<br/>std::distance(Modules)"]
    MODULE_COUNT --> ADD_VERSION["Add ddisasmVersion<br/>AuxData table"]
    
    ADD_VERSION --> NO_ANALYSIS_CHECK{{"--no-analysis flag?"}}
    NO_ANALYSIS_CHECK -->|Yes| EARLY_OUTPUT["Output raw GTIRB<br/>Skip analysis pipeline"]
    NO_ANALYSIS_CHECK -->|No| CONTINUE["Continue to analysis<br/>pipeline setup"]
```

**GTIRB Initialization Flow**

The initialization process creates several key components:

- **GTIRB IR**: The main intermediate representation container
- **Module collection**: Individual binary modules (important for archive processing)
- **Context**: Manages GTIRB object lifecycle and memory
- **Version metadata**: Tracks ddisasm version in `ddisasmVersion` AuxData table

Sources: [src/Main.cpp:224-274]()

## Analysis Pipeline Setup and Execution

The `AnalysisPipeline` class orchestrates the disassembly process through a configurable sequence of analysis passes. The pipeline setup varies based on command-line options and binary characteristics.

### Pipeline Configuration

```mermaid
flowchart TD
    PIPELINE_CREATE["AnalysisPipeline Pipeline"] --> ADD_LISTENER["Pipeline.addListener()<br/>DDisasmPipelineListener"]
    
    ADD_LISTENER --> CORE_PASS["Pipeline.push<DisassemblyPass>()<br/>Core disassembly logic"]
    
    CORE_PASS --> FUNC_ANALYSIS{{"--skip-function-analysis?"}}
    FUNC_ANALYSIS -->|No| SCC_PASS["Pipeline.push<SccPass>()<br/>Strongly connected components"]
    FUNC_ANALYSIS -->|Yes| CONFIG_THREADS
    
    SCC_PASS --> NO_RETURN["Pipeline.push<NoReturnPass>()<br/>No-return function analysis"]
    NO_RETURN --> FUNC_INFERENCE["Pipeline.push<FunctionInferencePass>()<br/>Function boundary detection"]
    
    FUNC_INFERENCE --> CONFIG_THREADS["Pipeline.setDatalogThreadCount()<br/>Thread configuration"]
    CONFIG_THREADS --> PROFILE_CONFIG{{"Profile directory set?"}}
    
    PROFILE_CONFIG -->|Yes| SETUP_PROFILE["Pipeline.setDatalogProfileDir()<br/>Souffle profiling setup"]
    PROFILE_CONFIG -->|No| DEBUG_CONFIG
    SETUP_PROFILE --> DEBUG_CONFIG
    
    DEBUG_CONFIG{{"Debug directory set?"}} -->|Yes| CONFIG_DEBUG["Pipeline.configureDebugDir()"]
    DEBUG_CONFIG -->|No| INTERPRETER_CONFIG
    CONFIG_DEBUG --> INTERPRETER_CONFIG
    
    INTERPRETER_CONFIG{{"Interpreter mode?"}} -->|Yes| CONFIG_INTERP["Pipeline.configureSouffleInterpreter()"]
    INTERPRETER_CONFIG -->|No| HINTS_CONFIG
    CONFIG_INTERP --> HINTS_CONFIG
    
    HINTS_CONFIG{{"Hints file provided?"}} -->|Yes| LOAD_HINTS["Pipeline.loadHints()"]
    HINTS_CONFIG -->|No| SOUFFLE_CONFIG
    LOAD_HINTS --> SOUFFLE_CONFIG
    
    SOUFFLE_CONFIG{{"--with-souffle-relations?"}} -->|Yes| ENABLE_OUTPUTS["Pipeline.enableSouffleOutputs()"]
    SOUFFLE_CONFIG -->|No| READY
    ENABLE_OUTPUTS --> READY["Pipeline ready for execution"]
```

**Analysis Pipeline Configuration Flow**

### Module Processing

The pipeline processes each GTIRB module individually, allowing ddisasm to handle multi-module archives:

```mermaid
flowchart LR
    MODULE_ITER["for (auto &Module : Modules)"] --> PROCESS_LOG["std::cerr << Processing module"]
    PROCESS_LOG --> RUN_PIPELINE["Pipeline.run(*GTIRB->Context, Module)"]
    RUN_PIPELINE --> CLEANUP["Remove provisional AuxData<br/>Relocations, SectionIndex"]
    CLEANUP --> NEXT_MODULE["Next module iteration"]
    NEXT_MODULE --> MODULE_ITER
```

**Per-Module Processing Loop**

| Pipeline Component | Purpose | Configuration Options |
|--------------------|---------|----------------------|
| `DDisasmPipelineListener` | Progress reporting and logging | Always added |
| `DisassemblyPass` | Core Souffle-based analysis | `--self-diagnose`, `--ignore-errors`, `--no-cfi-directives` |
| `SccPass` | Strongly connected component analysis | Skipped with `--skip-function-analysis` |
| `NoReturnPass` | Identifies non-returning functions | Skipped with `--skip-function-analysis` |
| `FunctionInferencePass` | Refines function boundaries | Skipped with `--skip-function-analysis` |

Sources: [src/Main.cpp:276-327]()

## Output Generation

The application supports multiple output formats, each handled by different components. Output generation occurs after all analysis is complete and can produce multiple formats simultaneously.

### Output Format Handling

```mermaid
flowchart TD
    OUTPUT_CHECK{{"Output formats requested"}} --> IR_OUTPUT{{"--ir specified?"}}
    
    IR_OUTPUT -->|Yes| IR_FORMAT{{"Output to stdout?"}}
    IR_FORMAT -->|Yes| IR_STDOUT["setStdoutToBinary()<br/>GTIRB->IR->save(std::cout)"]
    IR_FORMAT -->|No| IR_FILE["std::ofstream out<br/>GTIRB->IR->save(out)"]
    IR_OUTPUT -->|No| JSON_CHECK
    
    IR_STDOUT --> JSON_CHECK
    IR_FILE --> JSON_CHECK
    
    JSON_CHECK{{"--json specified?"}} -->|Yes| JSON_FORMAT{{"Output to stdout?"}}
    JSON_FORMAT -->|Yes| JSON_STDOUT["GTIRB->IR->saveJSON(std::cout)"]
    JSON_FORMAT -->|No| JSON_FILE["std::ofstream out<br/>GTIRB->IR->saveJSON(out)"]
    JSON_CHECK -->|No| ASM_CHECK
    
    JSON_STDOUT --> ASM_CHECK
    JSON_FILE --> ASM_CHECK
    
    ASM_CHECK{{"--asm specified or default?"}} -->|Yes| PE_ARTIFACTS["Handle PE-specific artifacts<br/>generate-import-libs<br/>generate-resources"]
    ASM_CHECK -->|No| CLEANUP
    
    PE_ARTIFACTS --> PRETTY_PRINT["gtirb_pprint::PrettyPrinter<br/>per-module assembly generation"]
    PRETTY_PRINT --> CLEANUP["GTIRB->Context->ForgetAllocations()"]
```

**Output Generation Decision Tree**

### Pretty Printing Process

The assembly output generation uses the `gtirb_pprint` library and involves several steps for each module:

```mermaid
flowchart LR
    subgraph "Per Module Assembly Generation"
        GET_FORMAT["getModuleFileFormat(Module)"] --> GET_ISA["getModuleISA(Module)"]
        GET_ISA --> GET_SYNTAX["getDefaultSyntax(format, isa, ListingMode)"]
        GET_SYNTAX --> SET_TARGET["pprinter.setTarget()"]
        
        SET_TARGET --> APPLY_FIXUPS["gtirb_pprint::applyFixups()<br/>Pre-print transforms"]
        APPLY_FIXUPS --> SET_OPTIONS["Configure debug mode<br/>keep-functions policy"]
        SET_OPTIONS --> OUTPUT_PATH["Determine output path<br/>Handle multi-module directories"]
        OUTPUT_PATH --> PRINT_ASM["pprinter.print()"]
    end
```

**Pretty Printing Process per Module**

### PE-Specific Output Generation

For PE format binaries, additional build artifacts can be generated:

| Artifact Type | Command-line Option | Generator Class | Purpose |
|---------------|-------------------|-----------------|---------|
| Import Libraries | `--generate-import-libs` | `gtirb_bprint::PeBinaryPrinter::libs()` | .DEF and .LIB files for imported libraries |
| Resources | `--generate-resources` | `gtirb_bprint::PeBinaryPrinter::resources()` | .RES files for embedded resources |

Sources: [src/Main.cpp:329-456]()

## Error Handling and Cleanup

The main application includes comprehensive error handling at each major phase:

- **Command-line errors**: Invalid arguments cause immediate exit with usage information
- **File access errors**: Input/output file problems are detected early with descriptive messages  
- **Binary parsing errors**: `GtirbBuilder::read()` failures are caught and reported with error details
- **Analysis errors**: The `--ignore-errors` flag controls whether analysis failures terminate execution
- **Memory cleanup**: `GTIRB->Context->ForgetAllocations()` ensures proper resource deallocation

The application returns `EXIT_SUCCESS` (0) on successful completion or various error codes for different failure modes.

Sources: [src/Main.cpp:190-195](), [src/Main.cpp:228-232](), [src/Main.cpp:450-455]()

---

# Page: Analysis Passes

# Analysis Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/passes/FunctionInferencePass.cpp](src/passes/FunctionInferencePass.cpp)
- [src/passes/FunctionInferencePass.h](src/passes/FunctionInferencePass.h)
- [src/passes/NoReturnPass.cpp](src/passes/NoReturnPass.cpp)
- [src/passes/NoReturnPass.h](src/passes/NoReturnPass.h)
- [src/passes/SccPass.cpp](src/passes/SccPass.cpp)
- [src/tests/NoReturnPass.Test.cpp](src/tests/NoReturnPass.Test.cpp)
- [src/tests/SccPass.Test.cpp](src/tests/SccPass.Test.cpp)

</details>



Analysis passes are specialized processing components that perform specific analyses on GTIRB intermediate representation after the initial code inference. These passes refine and enhance the disassembly results by computing higher-level program properties such as function boundaries, control flow characteristics, and semantic properties.

For information about the core Souffle-based analysis engine that performs initial disassembly, see [Analysis Engine](#3). For details about how GTIRB data is loaded into analysis components, see [Data Loading System](#5.3).

## Pass Architecture

The analysis pass system provides a modular framework for implementing specialized analyses that operate on GTIRB modules. All passes inherit from a common base class hierarchy and follow a consistent execution model.

```mermaid
classDiagram
    class AnalysisPass {
        +getName() string
        +run(Context, Module) AnalysisPassResult
        +hasLoad() bool
        +hasTransform() bool
        +hasAnalyze() bool
        #loadImpl(Result, Context, Module, PreviousPass)
        #transformImpl(Result, Context, Module)
        #analyzeImpl(Result, Module)
    }
    
    class DatalogAnalysisPass {
        +getSourceFilename() string
        #Program SouffleProgram*
        #loadImpl(Result, Context, Module, PreviousPass)
        #transformImpl(Result, Context, Module)
    }
    
    class FunctionInferencePass {
        +getName() "function inference"
        +getSourceFilename() "src/passes/datalog/function_inference.dl"
        #loadImpl(Result, Context, Module, PreviousPass)
        #transformImpl(Result, Context, Module)
    }
    
    class NoReturnPass {
        +getName() "no return analysis"
        +getSourceFilename() "src/passes/datalog/no_return_analysis.dl"
        #loadImpl(Result, Context, Module, PreviousPass)
        #transformImpl(Result, Context, Module)
    }
    
    class SccPass {
        +getName() "scc analysis"
        #loadImpl(Result, Context, Module, PreviousPass)
        #analyzeImpl(Result, Module)
        #transformImpl(Result, Context, Module)
        -Sccs map~UUID,size_t~
    }
    
    AnalysisPass <|-- DatalogAnalysisPass
    AnalysisPass <|-- SccPass
    DatalogAnalysisPass <|-- FunctionInferencePass
    DatalogAnalysisPass <|-- NoReturnPass
```

Sources: [src/passes/FunctionInferencePass.h:33-60](), [src/passes/NoReturnPass.h:34-60](), [src/passes/SccPass.cpp:49-97]()

## Pass Execution Model

Each analysis pass follows a three-phase execution model that separates data loading, analysis computation, and result transformation.

```mermaid
flowchart TD
    Start["AnalysisPass::run()"] --> Load["loadImpl()"]
    Load --> LoadGTIRB["Load GTIRB data<br/>CompositeLoader"]
    LoadGTIRB --> LoadSouffle["Create Souffle program<br/>(DatalogAnalysisPass)"]
    LoadSouffle --> Analyze["analyzeImpl()"]
    Analyze --> RunAnalysis["Execute analysis<br/>Program->run()"]
    RunAnalysis --> Transform["transformImpl()"]
    Transform --> UpdateGTIRB["Update GTIRB AuxData<br/>Module.addAuxData()"]
    UpdateGTIRB --> Result["AnalysisPassResult"]
    
    LoadGTIRB --> SccAnalyze["Direct C++ analysis<br/>(SccPass)"]
    SccAnalyze --> Transform
```

Sources: [src/passes/FunctionInferencePass.cpp:144-170](), [src/passes/SccPass.cpp:49-97](), [src/passes/NoReturnPass.cpp:57-70]()

## Core Analysis Passes

### Function Inference Pass

The `FunctionInferencePass` identifies function boundaries and creates function metadata by analyzing control flow patterns and existing symbol information.

**Key Operations:**
- Queries `function_entry_final` relation from Souffle analysis
- Creates function UUIDs and maps entry points to functions  
- Generates function symbols for unlabeled entry points
- Updates `FunctionEntries`, `FunctionBlocks`, and `FunctionNames` auxiliary data

**Symbol Selection Logic:**
- Prefers symbols of type `FUNC` over others
- Prioritizes `GLOBAL` binding over `LOCAL` binding  
- Avoids underscore-prefixed symbols when possible

```mermaid
flowchart LR
    SouffleResults["function_entry_final<br/>in_function_final"] --> ProcessEntries["Process Function Entries<br/>Generate UUIDs"]
    ProcessEntries --> CreateSymbols["Create Missing Symbols<br/>.L_<hexaddr> format"]
    CreateSymbols --> SelectBest["Select Best Existing<br/>Symbol (FUNC, GLOBAL)"]
    SelectBest --> UpdateAuxData["Update AuxData:<br/>FunctionEntries<br/>FunctionBlocks<br/>FunctionNames"]
    
    ExistingSymbols["Existing ELF Symbols<br/>ElfSymbolInfo"] --> SelectBest
```

Sources: [src/passes/FunctionInferencePass.cpp:35-142](), [src/passes/FunctionInferencePass.h:30-61]()

### No Return Pass

The `NoReturnPass` refines the control flow graph by removing fallthrough edges after calls to functions that never return, improving analysis accuracy.

**Key Operations:**
- Identifies blocks that call non-returning functions via `block_call_no_return` relation
- Removes fallthrough edges from these blocks in the CFG
- Preserves other edge types (calls, returns, branches)

```mermaid
flowchart TD
    CFGInput["Input CFG<br/>gtirb::CFG"] --> SouffleQuery["Query block_call_no_return<br/>Souffle relation"]
    SouffleQuery --> IdentifyBlocks["Identify NoReturn<br/>CodeBlocks"]
    IdentifyBlocks --> RemoveEdges["Remove Fallthrough Edges<br/>boost::remove_edge_if()"]
    RemoveEdges --> UpdatedCFG["Updated CFG<br/>Fallthrough edges removed"]
    
    EdgeFilter["Edge Filter:<br/>NoReturn.count(Block) &&<br/>EdgeType::Fallthrough"] --> RemoveEdges
```

Sources: [src/passes/NoReturnPass.cpp:30-55](), [src/passes/NoReturnPass.h:30-61]()

### Strongly Connected Components Pass

The `SccPass` computes strongly connected components in the control flow graph, identifying loops and recursive call patterns for optimization and analysis.

**Key Operations:**
- Filters CFG to include only intraprocedural edges (Branch, Fallthrough)
- Computes SCCs using Boost Graph Library's `strong_components` algorithm
- Stores SCC membership in `Sccs` auxiliary data

**Edge Filtering:**
The pass uses `KeepIntraProcedural` filter to exclude Call and Return edges, focusing on loop detection within functions rather than across function boundaries.

```mermaid
flowchart TD
    InputCFG["gtirb::CFG<br/>All edge types"] --> FilterEdges["KeepIntraProcedural<br/>Branch + Fallthrough only"]
    FilterEdges --> FilteredCFG["boost::filtered_graph<br/>CfgFiltered"]
    FilteredCFG --> BuildIndexMap["Create vertex_index_map<br/>Boost property map"]
    BuildIndexMap --> ComputeSCC["strong_components()<br/>Boost algorithm"]
    ComputeSCC --> StoreSCC["Store in Sccs map<br/>UUID -> component_id"]
    StoreSCC --> AuxData["gtirb::schema::Sccs<br/>AuxData"]
```

Sources: [src/passes/SccPass.cpp:33-97](), [src/tests/SccPass.Test.cpp:9-155]()

## Pass Integration and Dependencies

Analysis passes can depend on results from previous passes and often work together to build comprehensive program understanding.

| Pass | Dependencies | Input Data | Output AuxData |
|------|-------------|------------|----------------|
| `SccPass` | None | CFG edges | `gtirb::schema::Sccs` |
| `NoReturnPass` | `SccPass` | CFG, SCC data | Modified CFG |
| `FunctionInferencePass` | CFG analysis | Code blocks, symbols | `FunctionEntries`, `FunctionBlocks`, `FunctionNames` |

**Common Data Loaders:**
- `BlocksLoader` - Loads code block information
- `CfgLoader` - Loads control flow graph edges  
- `SymbolicExpressionLoader` - Loads symbolic expressions
- `FdeEntriesLoader` - Loads exception handling frame entries
- `PaddingLoader` - Loads padding information

Sources: [src/passes/FunctionInferencePass.cpp:147-170](), [src/passes/NoReturnPass.cpp:60-70](), [src/tests/NoReturnPass.Test.cpp:78-82]()

---

# Page: Data Loading System

# Data Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gtirb-decoder/Relations.cpp](src/gtirb-decoder/Relations.cpp)
- [src/gtirb-decoder/Relations.h](src/gtirb-decoder/Relations.h)
- [src/gtirb-decoder/arch/Arm32Loader.cpp](src/gtirb-decoder/arch/Arm32Loader.cpp)
- [src/gtirb-decoder/arch/Arm32Loader.h](src/gtirb-decoder/arch/Arm32Loader.h)
- [src/gtirb-decoder/arch/Arm64Loader.cpp](src/gtirb-decoder/arch/Arm64Loader.cpp)
- [src/gtirb-decoder/arch/Arm64Loader.h](src/gtirb-decoder/arch/Arm64Loader.h)
- [src/gtirb-decoder/arch/X64Loader.cpp](src/gtirb-decoder/arch/X64Loader.cpp)
- [src/gtirb-decoder/arch/X64Loader.h](src/gtirb-decoder/arch/X64Loader.h)
- [src/gtirb-decoder/core/DataLoader.cpp](src/gtirb-decoder/core/DataLoader.cpp)
- [src/gtirb-decoder/core/DataLoader.h](src/gtirb-decoder/core/DataLoader.h)
- [src/gtirb-decoder/core/InstructionLoader.cpp](src/gtirb-decoder/core/InstructionLoader.cpp)
- [src/gtirb-decoder/core/InstructionLoader.h](src/gtirb-decoder/core/InstructionLoader.h)

</details>



The Data Loading System is responsible for extracting structured facts from GTIRB intermediate representation and loading them into Souffle Datalog relations for analysis. This system acts as the crucial bridge between the binary representation stored in GTIRB modules and the logic programming environment where ddisasm's core analysis algorithms operate.

This document covers the loader architecture, fact extraction processes, and architecture-specific instruction decoding. For information about the GTIRB intermediate representation structure, see [GTIRB Intermediate Representation](#4.1). For details about the Souffle analysis engine that consumes these loaded facts, see [Analysis Engine](#3).

## System Architecture

The data loading system consists of specialized loaders that process different types of binary content and convert them into Datalog facts.

### Data Loading Pipeline

```mermaid
graph TD
    GTIRB["GTIRB::Module"] --> DL["DataLoader"]
    GTIRB --> IL["InstructionLoader"]
    
    DL --> BI1["ByteInterval Processing"]
    BI1 --> DF["DataFacts"]
    DF --> DR1["address_in_data"]
    DF --> DR2["ascii_string"] 
    DF --> DR3["repeated_byte"]
    
    IL --> BI2["ByteInterval Processing"]
    BI2 --> BF["BinaryFacts"]
    BF --> IR1["instruction"]
    BF --> IR2["op_immediate"]
    BF --> IR3["op_regdirect"]
    BF --> IR4["op_indirect"]
    BF --> IR5["register_access"]
    
    DR1 --> SP["SouffleProgram"]
    DR2 --> SP
    DR3 --> SP
    IR1 --> SP
    IR2 --> SP
    IR3 --> SP
    IR4 --> SP
    IR5 --> SP
```

Sources: [src/gtirb-decoder/core/DataLoader.cpp:29-37](), [src/gtirb-decoder/core/InstructionLoader.cpp:64-81]()

### Loader Class Hierarchy

```mermaid
graph TD
    DL["DataLoader"] --> GTIRB_MOD["gtirb::Module"]
    
    IL["InstructionLoader"] --> GTIRB_MOD
    IL --> A32["Arm32Loader"]
    IL --> A64["Arm64Loader"] 
    IL --> X64["X64Loader"]
    
    A32 --> CS_ARM["CS_ARCH_ARM"]
    A64 --> CS_ARM64["CS_ARCH_ARM64"]
    X64 --> CS_X86["CS_ARCH_X86"]
    
    CBL["CodeBlockLoader<T>"] --> IL
    
    BF["BinaryFacts"] --> IF["InstructionFacts"]
    BF --> OF["OperandFacts"]
    
    DF2["DataFacts"] --> ADDR["Addresses"]
    DF2 --> ASCII["Ascii"]
    DF2 --> RB["RepeatedByte"]
```

Sources: [src/gtirb-decoder/core/InstructionLoader.h:222-295](), [src/gtirb-decoder/core/DataLoader.h:31-67](), [src/gtirb-decoder/arch/Arm32Loader.h:34-91]()

## Core Data Loader

The `DataLoader` class processes data sections of binaries to identify patterns and potential addresses within raw byte sequences.

### Data Extraction Process

| Pattern Type | Detection Method | Output Relation |
|-------------|------------------|-----------------|
| Addresses | Pointer-sized values within memory bounds | `address_in_data` |
| ASCII Strings | Printable character sequences | `ascii_string` |
| Repeated Bytes | Consecutive identical bytes | `repeated_byte` |

The loader processes each `gtirb::ByteInterval` in loaded and initialized sections, scanning for these patterns simultaneously in a single pass through the data.

```mermaid
graph LR
    BI["ByteInterval"] --> SCAN["Sequential Scan"]
    
    SCAN --> PTR_CHECK["Pointer Size Check"]
    PTR_CHECK --> ADDR_VALID["Address Range Validation"]
    ADDR_VALID --> ADDR_FACT["address_in_data(Addr, Value)"]
    
    SCAN --> ASCII_CHECK["Printable Character Check"]
    ASCII_CHECK --> NULL_TERM["Null Termination Check"]
    NULL_TERM --> ASCII_FACT["ascii_string(Start, End)"]
    
    SCAN --> BYTE_CMP["Byte Comparison"]
    BYTE_CMP --> COUNT["Count Repeated"]
    COUNT --> REPEAT_FACT["repeated_byte(Addr, Byte, Count)"]
```

Sources: [src/gtirb-decoder/core/DataLoader.cpp:78-165]()

The data loader supports both 32-bit and 64-bit pointer sizes and handles big-endian and little-endian byte ordering through the `Pointer` and `Endian` enumerations.

Sources: [src/gtirb-decoder/core/DataLoader.h:43-66]()

## Instruction Loading System

The instruction loading system uses architecture-specific loaders that leverage the Capstone disassembly framework to decode instructions and extract operand information.

### Instruction Loader Base Class

The `InstructionLoader` base class provides the framework for instruction processing:

```mermaid
graph TD
    MOD["gtirb::Module"] --> SEC["sections()"]
    SEC --> EXEC_CHECK["Executable Flag Check"]
    EXEC_CHECK --> BYTEINT["byte_intervals()"]
    BYTEINT --> DECODE["decode()"]
    
    DECODE --> CS["Capstone cs_disasm()"]
    CS --> BUILD["build()"]
    BUILD --> BF["BinaryFacts"]
    
    BF --> INS_FACTS["InstructionFacts"]
    BF --> OP_FACTS["OperandFacts"]
    
    INS_FACTS --> INSTS["instructions()"]
    INS_FACTS --> INVALID["invalid()"]
    INS_FACTS --> SHIFTS["shiftedOps()"]
    INS_FACTS --> REGACC["registerAccesses()"]
    
    OP_FACTS --> IMM["imm()"]
    OP_FACTS --> REG["reg()"]
    OP_FACTS --> IND["indirect()"]
    OP_FACTS --> SPECIAL["special()"]
```

Sources: [src/gtirb-decoder/core/InstructionLoader.h:246-279](), [src/gtirb-decoder/core/InstructionLoader.cpp:64-81]()

### Operand Type System

The system represents different operand types through a variant-based approach:

```cpp
using Operand = std::variant<ImmOp, RegOp, RegBitFieldOpVector, IndirectOp, FPImmOp, SpecialOp>;
```

| Operand Type | Structure | Usage |
|-------------|-----------|--------|
| `ImmOp` | `{Value, Size}` | Immediate constants |
| `RegOp` | `string` | Register names |
| `IndirectOp` | `{Reg1, Reg2, Reg3, Mult, Disp, Size}` | Memory references |
| `SpecialOp` | `{Type, Value}` | Architecture-specific operands |
| `FPImmOp` | `{Value}` | Floating-point constants |
| `RegBitFieldOpVector` | `vector<string>` | Register lists (ARM) |

Sources: [src/gtirb-decoder/Relations.h:132](), [src/gtirb-decoder/Relations.h:81-131]()

## Architecture-Specific Loaders

### ARM 32-bit Loader

The `Arm32Loader` handles the complexity of ARM/Thumb dual instruction sets and various ARM architecture profiles.

```mermaid
graph TD
    ARCH_INFO["ArchInfo"] --> PROFILE_CHECK["Profile Check"]
    PROFILE_CHECK --> EXEC_MODES["ExecutionModes"]
    
    EXEC_MODES --> ARM_MODE["CS_MODE_ARM"]
    EXEC_MODES --> THUMB_MODE["CS_MODE_THUMB"]
    
    ARM_MODE --> MODIFIERS1["Modifiers: [0]"]
    THUMB_MODE --> MODIFIERS2["Modifiers: [0, CS_MODE_MCLASS]"]
    
    MODIFIERS1 --> V8_VARIANTS1["CS_MODE_V8 variants"]
    MODIFIERS2 --> V8_VARIANTS2["CS_MODE_V8 variants"]
    
    V8_VARIANTS1 --> CS_MODES["CsModes[ExecutionMode]"]
    V8_VARIANTS2 --> CS_MODES
    
    CS_MODES --> DECODE["decode() with multiple modes"]
```

The ARM32 loader maintains a map of execution modes to Capstone mode combinations and attempts decoding with multiple modes until successful.

Sources: [src/gtirb-decoder/arch/Arm32Loader.cpp:36-115](), [src/gtirb-decoder/arch/Arm32Loader.cpp:155-206]()

### Special ARM32 Operand Handling

ARM32 instructions require special handling for register bitfields in load/store multiple instructions:

```mermaid
graph TD
    INST["ARM Instruction"] --> TYPE_CHECK["Instruction Type Check"]
    TYPE_CHECK --> LDM_STM["LdmStm Instructions"]
    TYPE_CHECK --> PUSH_POP["PushPop Instructions"] 
    TYPE_CHECK --> VLD_VST["VldVst Instructions"]
    TYPE_CHECK --> REGULAR["Regular Instructions"]
    
    LDM_STM --> BITFIELD_IDX["regBitFieldInitialIndex = 1"]
    PUSH_POP --> BITFIELD_IDX2["regBitFieldInitialIndex = 0"]
    VLD_VST --> BITFIELD_IDX3["regBitFieldInitialIndex = 0"]
    
    BITFIELD_IDX --> REG_COLLECT["Collect Register Bitfields"]
    BITFIELD_IDX2 --> REG_COLLECT
    BITFIELD_IDX3 --> REG_COLLECT
    
    REG_COLLECT --> REG_VECTOR["vector<string>"]
    REGULAR --> NORMAL_OP["Normal Operand Processing"]
```

Sources: [src/gtirb-decoder/arch/Arm32Loader.cpp:277-342]()

### ARM64 and x86-64 Loaders

The `Arm64Loader` and `X64Loader` follow simpler architectures with fixed-size instructions:

**ARM64 Loader Features:**
- 4-byte fixed instruction size
- Shift and extend operation metadata extraction
- System register operand parsing
- Barrier and prefetch instruction support

**x86-64 Loader Features:**
- Variable instruction size (MinInstructionSize = 1)
- Instruction prefix parsing
- Immediate and displacement offset tracking
- Segment register support in memory operands

Sources: [src/gtirb-decoder/arch/Arm64Loader.cpp:29-53](), [src/gtirb-decoder/arch/X64Loader.cpp:30-56]()

## Fact Insertion Pipeline

The loaded facts are organized into structured containers and inserted into Souffle relations:

```mermaid
graph TD
    BF["BinaryFacts"] --> INSERT["InstructionLoader::insert()"]
    
    INSERT --> INST_REL["instruction"]
    INSERT --> WRITE_REL["instruction_writeback"]
    INSERT --> COND_REL["instruction_cond_code"]
    INSERT --> ACC_REL["instruction_op_access"]
    INSERT --> INVALID_REL["invalid_op_code"]
    INSERT --> SHIFT_REL["op_shifted"]
    INSERT --> SHIFT_REG_REL["op_shifted_w_reg"]
    INSERT --> REG_ACC_REL["register_access"]
    INSERT --> IMM_REL["op_immediate"]
    INSERT --> REG_REL["op_regdirect"]
    INSERT --> FP_REL["op_fp_immediate"] 
    INSERT --> IND_REL["op_indirect"]
    INSERT --> SPEC_REL["op_special"]
    INSERT --> BIT_REL["op_register_bitfield"]
    
    DF["DataFacts"] --> DATA_INSERT["DataLoader::operator()"]
    DATA_INSERT --> ADDR_REL["address_in_data"]
    DATA_INSERT --> ASCII_REL["ascii_string"]
    DATA_INSERT --> BYTE_REL["repeated_byte"]
```

Sources: [src/gtirb-decoder/core/InstructionLoader.cpp:64-81](), [src/gtirb-decoder/core/DataLoader.cpp:29-37]()

The relations insertion uses template-based insertion methods defined in the `relations` namespace, allowing type-safe insertion of fact containers into Souffle program relations.

Sources: [src/gtirb-decoder/Relations.h:40-52]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/gitlab-ci.yml](.ci/gitlab-ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cpack-config.cmake](cpack-config.cmake)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/gtirb-decoder/CMakeLists.txt](src/gtirb-decoder/CMakeLists.txt)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/tests/CMakeLists.txt](src/tests/CMakeLists.txt)

</details>



This comprehensive guide covers building, testing, and contributing to ddisasm. It provides detailed information about the build system, dependency management, testing infrastructure, and continuous integration pipeline. For information about using ddisasm as an application, see [Getting Started](#2). For details about the core analysis system, see [Analysis Engine](#3).

## Development Environment Setup

ddisasm requires a C++17 compiler and several key dependencies. The project uses CMake for build configuration and supports multiple development workflows through Docker containers, Conan package management, and native builds.

### Required Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Souffle | 2.4+ | Datalog analysis engine |
| GTIRB | 2.2.0+ | Intermediate representation |
| gtirb-pprinter | 2.0.0+ | Assembly code generation |
| LIEF | 0.16.6+ | Binary parsing |
| Capstone | 5.0.1+ | Instruction disassembly |
| Boost | 1.67+ | Utilities and system libraries |

The build system automatically detects architecture-specific requirements and generates appropriate Souffle code for each supported platform.

Sources: [CMakeLists.txt:225-358]()

## Build System Architecture

ddisasm uses a sophisticated CMake-based build system that generates architecture-specific Souffle code and manages complex multi-library dependencies. The system supports both single-file and multi-file Souffle code generation strategies.

### Souffle Code Generation Pipeline

```mermaid
flowchart TD
    DL_SRC["Datalog Sources<br/>datalog/*.dl files"] --> SOUFFLE_BIN["souffle binary"]
    
    ARCH_CONFIG["Architecture Configuration<br/>DDISASM_ARM_32, DDISASM_X86_64, etc."] --> GEN_FUNC["Code Generation Functions"]
    
    GEN_FUNC --> SINGLE["GENERATE_ARCH_CPP_SINGLE<br/>-g single .cpp file"]
    GEN_FUNC --> MANY["GENERATE_ARCH_CPP_MANY<br/>-G multiple files"]
    
    SINGLE --> STATIC_LIB["ddisasm_datalog_${ARCH}<br/>Static Library"]
    MANY --> STATIC_LIB
    
    SOUFFLE_BIN --> SINGLE
    SOUFFLE_BIN --> MANY
    DL_SRC --> SINGLE
    DL_SRC --> MANY
    
    STATIC_LIB --> DDISASM_EXE["ddisasm executable<br/>Final linking"]
    STATIC_LIB --> TEST_EXE["TestDdisasm<br/>Unit tests"]
    
    CMAKE_OPTIONS["Build Options<br/>DDISASM_GENERATE_MANY<br/>DDISASM_SOUFFLE_PROFILING"] --> GEN_FUNC
```

The build system generates separate static libraries for each supported architecture using the `GENERATE_ARCH_STATIC_LIB` function. Each library contains compiled Souffle code specific to that architecture's analysis rules.

Sources: [src/CMakeLists.txt:173-292](), [src/CMakeLists.txt:301-420]()

### CMake Build Configuration

The main CMake configuration supports extensive customization through build options:

```mermaid
graph TB
    CMAKE_CONFIG["CMakeLists.txt<br/>Main Configuration"] --> ARCH_OPTIONS["Architecture Options<br/>DDISASM_ARM_32, DDISASM_X86_64, etc."]
    CMAKE_CONFIG --> BUILD_OPTIONS["Build Options<br/>DDISASM_GENERATE_MANY<br/>DDISASM_SOUFFLE_PROFILING"]
    CMAKE_CONFIG --> DEP_MANAGEMENT["Dependency Management<br/>ENABLE_CONAN<br/>DDISASM_USE_SYSTEM_BOOST"]
    
    ARCH_OPTIONS --> DATALOG_GEN["Datalog Code Generation<br/>Architecture-specific rules"]
    BUILD_OPTIONS --> COMPILE_FLAGS["Compilation Flags<br/>-fopenmp, -O3, etc."]
    DEP_MANAGEMENT --> FIND_PACKAGE["find_package calls<br/>GTIRB, Capstone, Boost"]
    
    DATALOG_GEN --> STATIC_LIBS["Static Libraries<br/>ddisasm_datalog_arm64<br/>ddisasm_datalog_x86_64"]
    COMPILE_FLAGS --> TARGET_CONFIG["Target Configuration<br/>Compiler-specific settings"]
    FIND_PACKAGE --> LINK_CONFIG["Library Linking<br/>target_link_libraries"]
    
    STATIC_LIBS --> FINAL_TARGETS["Final Targets<br/>ddisasm, funinfer"]
    TARGET_CONFIG --> FINAL_TARGETS
    LINK_CONFIG --> FINAL_TARGETS
```

Sources: [CMakeLists.txt:30-71](), [CMakeLists.txt:135-220](), [src/CMakeLists.txt:468-590]()

## Testing Infrastructure

ddisasm employs a comprehensive testing strategy combining unit tests, integration tests, and end-to-end validation across multiple platforms and configurations.

### Test Framework Architecture

```mermaid
flowchart LR
    subgraph UNIT_TESTS["Unit Tests"]
        GTEST["GoogleTest Framework<br/>TestDdisasm executable"]
        TEST_SOURCES["Test Sources<br/>*.Test.cpp files"]
        TEST_COMPONENTS["Component Tests<br/>SccPass, NoReturnPass<br/>ElfReader, DatalogIO"]
    end
    
    subgraph INTEGRATION_TESTS["Integration Tests"]
        PYTHON_TESTS["Python Test Suite<br/>python -m unittest"]
        END2END["end2end_test.py<br/>Disassemble-reassemble"]
        CFG_TESTS["cfg_test.py<br/>Control flow validation"]
        MISC_TESTS["misc_test.py<br/>Feature validation"]
    end
    
    subgraph CI_TESTS["CI Test Matrix"]
        UBUNTU_TESTS["Ubuntu 20.04<br/>gcc, clang builds"]
        WINDOWS_TESTS["Windows<br/>MSVC x86/x64"]
        STATIC_TESTS["Static builds<br/>Self-contained binaries"]
        PACKAGE_TESTS["Package tests<br/>Debian, Conan validation"]
    end
    
    GTEST --> TEST_SOURCES
    TEST_SOURCES --> TEST_COMPONENTS
    PYTHON_TESTS --> END2END
    PYTHON_TESTS --> CFG_TESTS
    PYTHON_TESTS --> MISC_TESTS
    
    UNIT_TESTS --> CI_TESTS
    INTEGRATION_TESTS --> CI_TESTS
```

The testing framework validates both the internal components and the complete disassembly pipeline across different binary formats and architectures.

Sources: [src/tests/CMakeLists.txt:11-89](), [CMakeLists.txt:416-424](), [.ci/gitlab-ci.yml:480-488]()

## CI/CD Pipeline

The GitLab CI pipeline orchestrates building, testing, and deployment across multiple platforms and configurations through a sophisticated multi-stage workflow.

### Pipeline Architecture

```mermaid
flowchart TD
    subgraph PIPELINE_STAGES["GitLab CI Pipeline Stages"]
        BUILD_IMAGES["build-images<br/>Docker image creation"]
        PREBUILD["prebuild<br/>Format checking, setup"]
        BUILD["build<br/>Multi-platform compilation"]
        BUILD_PACKAGES["build-packages<br/>Package creation"]
        TEST_AND_TAG["test-and-tag<br/>Test execution"]
        PACKAGE_TESTS["package-tests<br/>Installation validation"]
        DEPLOY["deploy<br/>Registry uploads"]
    end
    
    subgraph BUILD_MATRIX["Build Matrix"]
        UBUNTU_GCC["build-ubuntu20-gcc<br/>RelWithDebInfo"]
        UBUNTU_CLANG["build-ubuntu20-clang-debug<br/>Debug build"]
        WINDOWS_VS["conan-windows-release<br/>MSVC builds"]
        PYTHON_WHEEL["python-manylinux-2010-release<br/>Python packaging"]
        STATIC_BUILD["build-static<br/>Self-contained binary"]
    end
    
    subgraph PACKAGE_OUTPUTS["Package Outputs"]
        DEB_PACKAGES["Debian packages<br/>ddisasm, ddisasm-dbg"]
        CONAN_PACKAGES["Conan packages<br/>Cross-platform builds"]
        PYTHON_WHEELS["Python wheels<br/>PyPI distribution"]
        DOCKER_IMAGES["Docker images<br/>grammatech/ddisasm"]
        WINDOWS_ZIP["Windows ZIP<br/>Runtime package"]
    end
    
    BUILD_IMAGES --> PREBUILD
    PREBUILD --> BUILD
    BUILD --> BUILD_MATRIX
    BUILD_MATRIX --> BUILD_PACKAGES
    BUILD_PACKAGES --> TEST_AND_TAG
    TEST_AND_TAG --> PACKAGE_TESTS
    PACKAGE_TESTS --> DEPLOY
    DEPLOY --> PACKAGE_OUTPUTS
```

The pipeline supports both unstable (main branch) and stable (release branch) deployment workflows, with automatic package version management and multi-registry distribution.

Sources: [.ci/gitlab-ci.yml:29-41](), [.ci/gitlab-ci.yml:490-590](), [.ci/gitlab-ci.yml:852-885]()

### Key CI Jobs

| Job Category | Purpose | Key Jobs |
|--------------|---------|----------|
| Build Images | Docker container preparation | `build-ci-image-ubuntu20`, `build-ci-image-conan-ubuntu20` |
| Code Quality | Format and style checking | `check-format` (pre-commit hooks) |
| Native Builds | Platform-specific compilation | `build-ubuntu20-gcc`, `build-ubuntu20-clang-debug` |
| Package Builds | Distribution package creation | `build-ubuntu20-packages`, `conan-windows-release-package` |
| Testing | Validation and verification | `run-ubuntu20-gcc`, `test-ubuntu20-ddisasm-package` |
| Deployment | Registry and repository uploads | `conan-gcc9-release-publish`, `python-manylinux-2010-publish-internal` |

Sources: [.ci/gitlab-ci.yml:148-152](), [.ci/gitlab-ci.yml:459-478](), [.ci/gitlab-ci.yml:724-743]()

## Development Workflow

### Building from Source

1. **Configure Build Environment**:
```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo \
         -DDDISASM_GENERATE_MANY=ON \
         -DBUILD_FUNINFER=1
```

2. **Compile with Parallel Jobs**:
```bash
make -j8
```

3. **Run Tests**:
```bash
ctest -V
```

The build system automatically detects available architectures and generates appropriate Souffle code. Use `DDISASM_GENERATE_MANY=OFF` for faster builds during development.

### Conan Development Workflow

For dependency management and cross-platform builds:

1. **Setup Conan Environment**:
```bash
pip install conan~=1.59
conan profile new default --detect
conan remote add gitlab ${CI_API_V4_URL}/packages/conan
```

2. **Build with Conan**:
```bash
conan install . --build=missing
cmake .. -DENABLE_CONAN=ON
cmake --build . --parallel
```

Sources: [.ci/gitlab-ci.yml:83-90](), [.ci/gitlab-ci.yml:192-199]()

### Code Quality Standards

The project enforces code quality through automated tools configured in the CI pipeline:

- **clang-format**: C++ code formatting
- **black**: Python code formatting  
- **flake8**: Python linting
- **cmake-format**: CMake file formatting

All formatting checks run via `pre-commit run --all-files` in the `check-format` CI job.

Sources: [.ci/gitlab-ci.yml:148-152]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/Dockerfile.conan-ubuntu20](.ci/Dockerfile.conan-ubuntu20)
- [.ci/Dockerfile.manylinux2010](.ci/Dockerfile.manylinux2010)
- [.ci/Dockerfile.static](.ci/Dockerfile.static)
- [.ci/Dockerfile.ubuntu20](.ci/Dockerfile.ubuntu20)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [conanfile.py](conanfile.py)
- [requirements-dev.txt](requirements-dev.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/gtirb-decoder/CMakeLists.txt](src/gtirb-decoder/CMakeLists.txt)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/tests/CMakeLists.txt](src/tests/CMakeLists.txt)

</details>



This section documents ddisasm's CMake-based build system, including its sophisticated Souffle Datalog code generation pipeline, dependency management through Conan, and multi-architecture support. The build system handles the complex task of generating C++ code from Datalog specifications for each supported architecture and managing dependencies across multiple platforms.

For information about testing infrastructure, see [Testing Infrastructure](#6.2). For CI/CD and packaging details, see [CI/CD and Packaging](#6.3).

## Build System Architecture

The build system consists of several interconnected components that transform Datalog analysis rules into executable code while managing complex multi-architecture dependencies.

### High-Level Build Flow

```mermaid
graph TD
    subgraph "Source Code"
        DATALOG["Datalog Files<br/>(.dl files)"]
        CPP_SRC["C++ Source<br/>(Main.cpp, etc.)"]
        CMAKE_SRC["CMake Files<br/>(CMakeLists.txt)"]
    end
    
    subgraph "Dependency Resolution"
        CONAN["Conan Package<br/>Manager"]
        SYSTEM_DEPS["System Dependencies<br/>(Souffle, LIEF, etc.)"]
    end
    
    subgraph "Code Generation"
        SOUFFLE_GEN["souffle compiler<br/>-g flag"]
        ARCH_CPP["Generated C++<br/>per architecture"]
    end
    
    subgraph "Compilation"
        CMAKE_BUILD["CMake Build<br/>System"]
        STATIC_LIBS["Architecture-specific<br/>Static Libraries"]
        DDISASM_EXE["ddisasm<br/>Executable"]
    end
    
    DATALOG --> SOUFFLE_GEN
    CONAN --> CMAKE_BUILD
    SYSTEM_DEPS --> CMAKE_BUILD
    CMAKE_SRC --> CMAKE_BUILD
    
    SOUFFLE_GEN --> ARCH_CPP
    ARCH_CPP --> STATIC_LIBS
    CPP_SRC --> CMAKE_BUILD
    STATIC_LIBS --> CMAKE_BUILD
    CMAKE_BUILD --> DDISASM_EXE
```

Sources: [CMakeLists.txt:1-491](), [src/CMakeLists.txt:102-292](), [conanfile.py:1-204]()

## CMake Configuration Structure

### Project Configuration and Versioning

The build system uses a hierarchical CMake structure with version information extracted from `version.txt`:

| CMake Variable | Purpose | Source |
|----------------|---------|--------|
| `DDISASM_MAJOR_VERSION` | Major version number | [CMakeLists.txt:11-12]() |
| `DDISASM_MINOR_VERSION` | Minor version number | [CMakeLists.txt:14-15]() |
| `DDISASM_PATCH_VERSION` | Patch version number | [CMakeLists.txt:17-18]() |
| `DDISASM_BUILD_REVISION` | Git commit hash | [CMakeLists.txt:44-52]() |

### Architecture Support Options

The build system supports multiple architectures through CMake options:

```mermaid
graph LR
    subgraph "Architecture Options"
        ARM32["DDISASM_ARM_32<br/>(Default: ON)"]
        ARM64["DDISASM_ARM_64<br/>(Default: ON)"]
        MIPS32["DDISASM_MIPS_32<br/>(Default: ON)"]
        X86_32["DDISASM_X86_32<br/>(Default: ON)"]
        X86_64["DDISASM_X86_64<br/>(Default: ON)"]
    end
    
    subgraph "Generated Targets"
        LIB_ARM32["ddisasm_datalog_arm32"]
        LIB_ARM64["ddisasm_datalog_arm64"]
        LIB_MIPS32["ddisasm_datalog_mips32"]
        LIB_X86_32["ddisasm_datalog_x86_32"]
        LIB_X86_64["ddisasm_datalog_x86_64"]
    end
    
    ARM32 --> LIB_ARM32
    ARM64 --> LIB_ARM64
    MIPS32 --> LIB_MIPS32
    X86_32 --> LIB_X86_32
    X86_64 --> LIB_X86_64
```

Sources: [CMakeLists.txt:30-34](), [CMakeLists.txt:56-71](), [src/CMakeLists.txt:301-420]()

## Souffle Code Generation Process

The build system implements a sophisticated code generation pipeline that transforms Datalog rules into optimized C++ code for each supported architecture.

### Code Generation Functions

The CMake build system defines several key functions for Souffle code generation:

| Function | Purpose | Mode |
|----------|---------|------|
| `GENERATE_ARCH_CPP_SINGLE` | Generate single C++ file | [src/CMakeLists.txt:173-185]() |
| `GENERATE_ARCH_CPP_MANY` | Generate multiple C++ files | [src/CMakeLists.txt:187-231]() |
| `GENERATE_ARCH_STATIC_LIB` | Create architecture-specific library | [src/CMakeLists.txt:233-292]() |

### Souffle Generation Pipeline

```mermaid
graph TD
    subgraph "Datalog Sources"
        BASE_DL["Base Datalog Sources<br/>DATALOG_BASE_SOURCES"]
        ARCH_DL["Architecture-specific<br/>Datalog Sources"]
    end
    
    subgraph "Souffle Compilation"
        SOUFFLE_CMD["souffle main.dl<br/>-g output.cpp<br/>-MARCH_ARCH<br/>-jauto"]
        STAGING["Staging Directory<br/>(for GENERATE_MANY)"]
        FINAL_CPP["Generated C++<br/>ddisasm_ARCH"]
    end
    
    subgraph "Static Library Creation"
        ARCH_LIB["ddisasm_datalog_ARCH<br/>Static Library"]
        COMPILER_FLAGS["Architecture-specific<br/>Compiler Flags"]
        LINK_FLAGS["Linker Options<br/>(whole-archive)"]
    end
    
    BASE_DL --> SOUFFLE_CMD
    ARCH_DL --> SOUFFLE_CMD
    SOUFFLE_CMD --> STAGING
    STAGING --> FINAL_CPP
    FINAL_CPP --> ARCH_LIB
    COMPILER_FLAGS --> ARCH_LIB
    ARCH_LIB --> LINK_FLAGS
```

Sources: [src/CMakeLists.txt:136-169](), [src/CMakeLists.txt:204-210](), [src/CMakeLists.txt:255-288]()

### Souffle Configuration

The build system configures Souffle compilation with specific parameters:

- **Preprocessor**: Uses `mcpp` or `mcpp.exe` on Windows [src/CMakeLists.txt:123-127]()
- **Profiling**: Optional profiling support via `DDISASM_SOUFFLE_PROFILING` [src/CMakeLists.txt:129-134]()
- **Parallelization**: Automatic thread detection with `-jauto` flag [src/CMakeLists.txt:181]()
- **Architecture Macros**: Each architecture gets specific `-MARCH_ARCH` defines [src/CMakeLists.txt:182]()

## Dependency Management

### Primary Dependencies

The build system manages several critical dependencies:

| Dependency | Version | Purpose | Configuration |
|------------|---------|---------|---------------|
| Souffle | 2.4 | Datalog engine | [conanfile.py:80](), [.ci/Dockerfile.ubuntu20:27]() |
| LIEF | 0.16.6 | Binary parser | [conanfile.py:78](), [CMakeLists.txt:358]() |
| GTIRB | dev/2.2.0+ | Intermediate representation | [conanfile.py:92](), [CMakeLists.txt:225]() |
| gtirb-pprinter | dev/2.0.0+ | Assembly generation | [conanfile.py:93](), [CMakeLists.txt:232]() |
| Capstone | 5.0.1+ | Disassembly engine | [CMakeLists.txt:310-339]() |
| Boost | 1.67+ | System libraries | [CMakeLists.txt:290-302]() |

### Conan Integration

When `ENABLE_CONAN` is set, the build system uses Conan for dependency management:

```mermaid
graph LR
    subgraph "Conan Configuration"
        CONANFILE["conanfile.py<br/>Dependency specs"]
        BUILD_REQ["Build Requirements<br/>(libehp, lief, souffle)"]
        RUNTIME_REQ["Runtime Requirements<br/>(boost, gtirb, capstone)"]
    end
    
    subgraph "CMake Integration"
        CONAN_CMAKE["conanbuildinfo.cmake<br/>Generated by Conan"]
        CMAKE_SETUP["conan_basic_setup(TARGETS)<br/>CMake function"]
        TARGET_LINKS["CONAN_PKG:: targets<br/>for linking"]
    end
    
    CONANFILE --> BUILD_REQ
    CONANFILE --> RUNTIME_REQ
    BUILD_REQ --> CONAN_CMAKE
    RUNTIME_REQ --> CONAN_CMAKE
    CONAN_CMAKE --> CMAKE_SETUP
    CMAKE_SETUP --> TARGET_LINKS
```

Sources: [CMakeLists.txt:75-80](), [conanfile.py:81-101](), [conanfile.py:143-180]()

### System vs. Package Dependencies

The build system supports both Conan-managed and system-installed dependencies:

**System Dependencies** (when not using Conan):
- Uses `find_package()` for GTIRB, gtirb-pprinter, LIEF
- Uses `find_library()` and `find_program()` for Capstone, Souffle
- Manual path detection for include directories

**Conan Dependencies**:
- All dependencies resolved through Conan packages
- Cross-platform compatibility through Conan profiles
- Version pinning for reproducible builds

Sources: [CMakeLists.txt:225-359](), [src/CMakeLists.txt:103-119]()

## Compiler-Specific Configuration

### MSVC Configuration

The build system includes extensive MSVC support through helper functions:

| Function | Purpose | Key Options |
|----------|---------|-------------|
| `set_common_msvc_options` | Standard MSVC flags | `/W4`, `/permissive-`, `/EHsc` |
| `set_souffle_msvc_options` | Souffle-specific MSVC flags | Disable specific warnings |

**MSVC-specific configurations:**
- Warning level 4 (`/W4`) [src/CMakeLists.txt:4]()
- Permissive mode disabled (`/permissive-`) [src/CMakeLists.txt:15]()
- Exception handling (`/EHsc`) [src/CMakeLists.txt:16]()
- Large object support (`/bigobj`) [src/CMakeLists.txt:17]()

### GCC/Clang Configuration

**Optimization and Warning Flags:**
- Optimization level 3 (`-O3`) for generated code [src/CMakeLists.txt:275]()
- OpenMP support (`-fopenmp` for GCC, `-fopenmp=libgomp` for Clang) [src/CMakeLists.txt:295-299]()
- Specific warning suppressions for generated Souffle code [src/CMakeLists.txt:277-279]()

Sources: [src/CMakeLists.txt:1-100](), [src/CMakeLists.txt:269-286]()

## Build Targets and Libraries

### Primary Executables

| Target | Type | Purpose | Dependencies |
|--------|------|---------|---------------|
| `ddisasm` | Executable | Main disassembler | All architecture libraries |
| `funinfer` | Executable | Function inference tool | Pipeline libraries only |

### Static Libraries

The build system generates multiple static libraries:

```mermaid
graph TD
    subgraph "Generated Libraries"
        GEN_LIBS["Generated Static Libs<br/>ddisasm_datalog_ARCH"]
    end
    
    subgraph "Analysis Libraries"
        PIPELINE["ddisasm_pipeline<br/>(CLI, Analysis)"]
        PASSES["Analysis Passes<br/>(scc_pass, no_return_pass)"]
        DECODER["gtirb_decoder<br/>(Data loading)"]
        BUILDER["gtirb_builder<br/>(IR construction)"]
    end
    
    subgraph "Final Executable"
        DDISASM["ddisasm executable"]
        FUNINFER["funinfer executable"]
    end
    
    GEN_LIBS --> DDISASM
    PIPELINE --> DDISASM
    PASSES --> DDISASM
    DECODER --> DDISASM
    BUILDER --> DDISASM
    
    PIPELINE --> FUNINFER
    PASSES --> FUNINFER
    DECODER --> FUNINFER
```

**Whole-archive Linking:**
- Generated libraries use whole-archive linking to ensure all analysis rules are included
- Platform-specific linking: `-Wl,--whole-archive` (Linux), `-Wl,-all_load` (macOS), `/WHOLEARCHIVE` (MSVC)

Sources: [src/CMakeLists.txt:534-566](), [src/CMakeLists.txt:625-701]()

### Specialized Build Options

| Option | Purpose | Default |
|--------|---------|---------|
| `DDISASM_GENERATE_MANY` | Generate multiple C++ files vs. single file | OFF |
| `DDISASM_STATIC_DRIVERS` | Create statically-linked executables | OFF |
| `DDISASM_SOUFFLE_PROFILING` | Enable Souffle profiler output | OFF |
| `BUILD_SHARED_LIBS` | Build shared vs. static libraries | ON |

Sources: [CMakeLists.txt:37-38](), [CMakeLists.txt:84-108](), [CMakeLists.txt:35](), [CMakeLists.txt:102]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/arm64_asm_examples/ex_cfg/Makefile](examples/arm64_asm_examples/ex_cfg/Makefile)
- [examples/arm64_asm_examples/ex_cfg/src.s](examples/arm64_asm_examples/ex_cfg/src.s)
- [examples/asm_examples/ex_cfg/Makefile](examples/asm_examples/ex_cfg/Makefile)
- [examples/asm_examples/ex_cfg/ex_original.s](examples/asm_examples/ex_cfg/ex_original.s)
- [examples/asm_examples/ex_dll_export_thunk/Makefile.windows](examples/asm_examples/ex_dll_export_thunk/Makefile.windows)
- [examples/asm_examples/ex_dll_export_thunk/ex.asm](examples/asm_examples/ex_dll_export_thunk/ex.asm)
- [examples/ex_call_once/Makefile](examples/ex_call_once/Makefile)
- [examples/ex_call_once/ex.cpp](examples/ex_call_once/ex.cpp)
- [tests/asm_db.py](tests/asm_db.py)
- [tests/cfg_test.py](tests/cfg_test.py)
- [tests/check_gtirb.py](tests/check_gtirb.py)
- [tests/disassemble_reassemble_check.py](tests/disassemble_reassemble_check.py)
- [tests/end2end_test.py](tests/end2end_test.py)
- [tests/function_inference_test.py](tests/function_inference_test.py)
- [tests/linux-elf-x64.yaml](tests/linux-elf-x64.yaml)
- [tests/linux-elf-x86.yaml](tests/linux-elf-x86.yaml)
- [tests/main_inference_test.py](tests/main_inference_test.py)
- [tests/qemu-elf-arm.yaml](tests/qemu-elf-arm.yaml)
- [tests/qemu-elf-arm64.yaml](tests/qemu-elf-arm64.yaml)
- [tests/qemu-elf-mips32.yaml](tests/qemu-elf-mips32.yaml)
- [tests/wine-pe-x86.yaml](tests/wine-pe-x86.yaml)

</details>



This document describes ddisasm's comprehensive testing framework, which validates disassembly accuracy through round-trip testing, control flow graph validation, and architecture-specific verification. For information about build configuration and CI/CD pipelines, see [CI/CD and Packaging](#6.3).

## Overview

The testing infrastructure consists of three main components:

1. **Round-trip Testing**: Disassemble binaries, reassemble them, and verify functional equivalence
2. **GTIRB Validation**: Comprehensive checks on the intermediate representation quality  
3. **Architecture-Specific Testing**: Specialized tests for ARM, x86, MIPS, and other supported architectures

## Core Testing Framework

### Test Orchestration Pipeline

```mermaid
flowchart TD
    YAML["YAML Config Files"] --> E2E["end2end_test.py"]
    E2E --> DRT["disassemble_reassemble_test()"]
    
    DRT --> COMPILE["compile()"]
    COMPILE --> DDISASM["disassemble()"]
    DDISASM --> GTIRB["GTIRB IR"]
    
    GTIRB --> CHECKS["check_gtirb.py validations"]
    GTIRB --> PPRINT["binary_print()"]
    PPRINT --> REASSEMBLED["Reassembled Binary"]
    
    REASSEMBLED --> TEST["test() execution"]
    TEST --> RESULT["Test Result"]
    
    CHECKS --> VALIDATORS["CFG Validators"]
    VALIDATORS --> CFGTEST["cfg_test.py"]
    VALIDATORS --> FUNCTEST["function_inference_test.py"]
    VALIDATORS --> MAINTEST["main_inference_test.py"]
```

The testing pipeline begins with YAML configuration files that define test matrices across different platforms, architectures, compilers, and optimization levels. The `TestExamples.test_examples()` method orchestrates execution by reading these configurations and invoking `disassemble_reassemble_test()` for each test case.

Sources: [tests/end2end_test.py:61-78](), [tests/disassemble_reassemble_check.py:343-478]()

### Round-Trip Testing Process

The core testing methodology validates ddisasm through a disassemble-reassemble-test cycle:

```mermaid
flowchart TD
    EXAMPLE["Test Example"] --> COMPILERS["Multiple Compilers"]
    COMPILERS --> OPTS["Multiple Optimizations"]
    
    OPTS --> BINARY["Compiled Binary"]
    BINARY --> STRIP{"Strip Binary?"}
    STRIP -->|Yes| STRIPPED["get_target() with strip"]
    STRIP -->|No| UNSTRIPPED["Original Binary"]
    
    STRIPPED --> DISASM["ddisasm disassembly"]
    UNSTRIPPED --> DISASM
    
    DISASM --> GTIRB_IR["GTIRB IR + Analysis"]
    GTIRB_IR --> VALIDATE["check_gtirb validations"]
    GTIRB_IR --> REASSEMBLE["gtirb-pprinter reassembly"]
    
    REASSEMBLE --> NEWBIN["Reassembled Binary"]
    NEWBIN --> EXECUTE["Execute and Compare Output"]
    EXECUTE --> PASS{"Test Passes?"}
    
    PASS -->|No| FAIL["Report Error"]
    PASS -->|Yes| SUCCESS["Test Success"]
```

Each test example is compiled with multiple compilers (`gcc`, `clang`) and optimization levels (`-O0`, `-O1`, `-O2`, `-O3`, `-Os`). The `disassemble_reassemble_test()` function manages this matrix, calling `compile()`, `disassemble()`, `binary_print()`, and `test()` in sequence.

Sources: [tests/disassemble_reassemble_check.py:343-478](), [tests/disassemble_reassemble_check.py:153-179](), [tests/disassemble_reassemble_check.py:192-223]()

## GTIRB Validation Framework

### Validation Check Categories

The `check_gtirb.py` module provides comprehensive validation of GTIRB intermediate representation quality:

| Check Function | Purpose |
|----------------|---------|
| `check_unreachable` | Identifies unreachable code blocks |
| `check_unresolved_branch` | Finds branches without resolved targets |
| `check_cfg_empty` | Ensures CFG contains nodes |
| `check_main_is_code` | Validates main symbol points to code |
| `check_decode_mode_matches_arch` | Verifies decode modes match architecture |
| `check_outgoing_edges` | Validates edge multiplicity constraints |
| `check_edge_instruction_group` | Ensures instruction types match edge types |
| `check_cfg_completeness` | Verifies direct calls/jumps have edges |
| `check_dangling_auxdata` | Detects invalid auxiliary data references |

Sources: [tests/check_gtirb.py:489-499]()

### CFG Validation Architecture

```mermaid
flowchart TD
    GTIRB["GTIRB Module"] --> NODES["CFG Nodes"]
    NODES --> FILTER["Filter by Section/Function"]
    
    FILTER --> UNREACHABLE["check_unreachable()"]
    FILTER --> UNRESOLVED["check_unresolved_branch()"]
    FILTER --> EDGES["check_outgoing_edges()"]
    
    UNREACHABLE --> SKIP_FUNCS["belongs_to_skipped_func()"]
    SKIP_FUNCS --> PADDING["is_padding()"]
    
    EDGES --> MULTI_CHECK["Multiple Edge Validation"]
    MULTI_CHECK --> FALLTHROUGH["≤1 Fallthrough"]
    MULTI_CHECK --> DIRECT_CALL["≤1 Direct Call"]  
    MULTI_CHECK --> DIRECT_JUMP["≤1 Direct Jump"]
    
    UNRESOLVED --> PROXY_CHECK["ProxyBlock Analysis"]
    PROXY_CHECK --> SYMBOL_CHECK["has_symbolic_branch()"]
```

The validation framework filters out system-generated code in sections like `.plt`, `.init`, `.fini`, and `.MIPS.stubs`, as well as compiler-generated functions like `_start`, `__libc_csu_init`, and exception handling code.

Sources: [tests/check_gtirb.py:126-161](), [tests/check_gtirb.py:53-74](), [tests/check_gtirb.py:88-111]()

## Architecture-Specific Testing

### Control Flow Graph Testing

The `cfg_test.py` module contains specialized tests for architecture-specific CFG features:

```mermaid
flowchart TD
    CFG_TESTS["CfgTests Class"] --> JUMP_TABLES["Jump Table Tests"]
    CFG_TESTS --> ARM_TESTS["ARM-specific Tests"]  
    CFG_TESTS --> MIPS_TESTS["MIPS-specific Tests"]
    CFG_TESTS --> X86_TESTS["X86-specific Tests"]
    
    JUMP_TABLES --> REL_SWITCH["test_relative_jump_tables()"]
    JUMP_TABLES --> SWITCH_OVERLAP["test_switch_overlap()"]
    JUMP_TABLES --> SWITCH_LIMITED["test_switch_limited_by_cmp()"]
    
    ARM_TESTS --> TBB_CFG["test_arm_tbb_cfg()"]
    ARM_TESTS --> ARM_JUMPS["test_arm_jumptable_cfg()"]
    ARM_TESTS --> BX_PC["test_arm_cfg_bx_pc()"]
    
    MIPS_TESTS --> MIPS_CFG["test_mips_cfg()"]
    MIPS_TESTS --> NOP_BLOCK["test_nop_block()"]
    
    X86_TESTS --> OBJ_CFG["test_x86_64_object_cfg()"]
```

Each architecture test validates specific instruction patterns and CFG edge generation. For example, `test_arm_tbb_cfg()` validates Thumb branch table (TBB/TBH) jump table detection across multiple ARM assembly examples.

Sources: [tests/cfg_test.py:19-47](), [tests/cfg_test.py:364-438](), [tests/cfg_test.py:194-234]()

### Function Inference Testing

The `function_inference_test.py` module validates that ddisasm identifies the same function entry points in both stripped and unstripped binaries:

```mermaid
flowchart TD
    FUNC_TEST["Function Inference Test"] --> COMPILE_BOTH["Compile Test Binary"]
    COMPILE_BOTH --> UNSTRIPPED["Disassemble with --skip-function-analysis"]
    COMPILE_BOTH --> STRIPPED_DIS["Disassemble Stripped Binary"]
    
    UNSTRIPPED --> EXTRACT_FUNCS["get_function_addresses()"]
    STRIPPED_DIS --> EXTRACT_FUNCS_STRIP["get_function_addresses()"]
    
    EXTRACT_FUNCS --> COMPARE["Compare Function Sets"]
    EXTRACT_FUNCS_STRIP --> COMPARE
    COMPARE --> VALIDATE["Assert Equal Function Addresses"]
```

The `check_function_inference()` method extracts function entry addresses from the `functionEntries` auxiliary data and compares them between stripped and unstripped versions to ensure function inference accuracy.

Sources: [tests/function_inference_test.py:21-56](), [tests/function_inference_test.py:14-19]()

## Test Configuration System

### YAML Configuration Structure

Test configurations are defined in YAML files for different platforms and architectures:

| Configuration File | Target Platform |
|-------------------|-----------------|
| `linux-elf-x64.yaml` | Linux x86-64 ELF |
| `linux-elf-x86.yaml` | Linux x86-32 ELF |
| `qemu-elf-arm64.yaml` | ARM64 with QEMU |
| `qemu-elf-arm.yaml` | ARM32 with QEMU |
| `qemu-elf-mips32.yaml` | MIPS32 with QEMU |
| `wine-pe-x86.yaml` | Windows PE with Wine |

Each YAML configuration defines build matrices, test parameters, and CFG validation checks:

```yaml
build: &default-build
  c: ["gcc", "clang"]
  cpp: ["g++", "clang++"]  
  optimizations: ["-O0", "-O1", "-O2", "-O3", "-Os"]
  flags: []

test: &default-test
  wrapper: null
  strip_exe: "strip"
  strip: false
  cfg_checks:
    - unreachable
    - unresolved_branch
    - cfg_completeness
```

Sources: [tests/linux-elf-x64.yaml:8-29](), [tests/qemu-elf-arm64.yaml:8-31]()

### Platform Compatibility System

The `compatible_test()` function filters test cases based on platform compatibility and nightly test configuration:

```mermaid
flowchart TD
    TEST_CONFIG["Test Configuration"] --> PLATFORM_CHECK{"Platform Compatible?"}
    PLATFORM_CHECK -->|No| SKIP["Skip Test"]
    PLATFORM_CHECK -->|Yes| NIGHTLY_CHECK{"Nightly Test?"}
    
    NIGHTLY_CHECK -->|Yes| ENV_CHECK{"DDISASM_NIGHTLY set?"}
    NIGHTLY_CHECK -->|No| ARCH_CHECK{"Architecture Match?"}
    
    ENV_CHECK -->|No| SKIP
    ENV_CHECK -->|Yes| ARCH_CHECK
    
    ARCH_CHECK -->|Windows| VSCMD_CHECK{"VSCMD_ARG_TGT_ARCH matches?"}
    ARCH_CHECK -->|Other| RUN_TEST["Run Test"]
    
    VSCMD_CHECK -->|Yes| RUN_TEST
    VSCMD_CHECK -->|No| SKIP
```

This system ensures tests only run on compatible platforms and respects environment-based test selection for nightly builds.

Sources: [tests/end2end_test.py:15-36]()

## Cross-Architecture Testing Support

### Emulation and Cross-Compilation

The testing framework supports multiple architectures through emulation and cross-compilation:

```mermaid
flowchart TD
    NATIVE["Native x86-64"] --> DIRECT["Direct Execution"]
    
    ARM32["ARM32 Tests"] --> QEMU_ARM["qemu-arm -L /usr/arm-linux-gnueabihf"]
    ARM64["ARM64 Tests"] --> QEMU_ARM64["qemu-aarch64 -L /usr/aarch64-linux-gnu"]
    MIPS32["MIPS32 Tests"] --> QEMU_MIPS["qemu-mips -L /usr/mips-linux-gnu"]
    
    WINDOWS["Windows PE"] --> WINE["Wine Emulation"]
    
    ARM32 --> CROSS_ARM["arm-linux-gnueabihf-gcc"]
    ARM64 --> CROSS_ARM64["aarch64-linux-gnu-gcc"]
    MIPS32 --> CROSS_MIPS["mips-linux-gnu-gcc"]
    WINDOWS --> MINGW["i686-w64-mingw32-gcc"]
```

Cross-compilation toolchains and emulation wrappers are configured in the YAML test files. The `build_chroot_wrapper()` function supports running tests in OS chroots for additional isolation.

Sources: [tests/disassemble_reassemble_check.py:120-135](), [tests/qemu-elf-arm64.yaml:20](), [tests/wine-pe-x86.yaml:35]()

## Assembly Database Integration

### Test Result Upload System

The `asm_db.py` module provides optional database integration for tracking disassembly results:

```mermaid
flowchart TD
    TEST_SUCCESS["Successful Disassembly"] --> ASM_PRINT["asm_print() generates .s file"]
    ASM_PRINT --> UPLOAD_CHECK{"upload=True?"}
    
    UPLOAD_CHECK -->|No| SKIP_DB["Skip Database"]
    UPLOAD_CHECK -->|Yes| DB_CONN["DB() connection"]
    
    DB_CONN --> INSERT_ASM["INSERT INTO assembly table"]
    INSERT_ASM --> INSERT_DIS["INSERT INTO disassembled table"]
    
    INSERT_DIS --> METADATA["Store CI metadata"]
    METADATA --> COMMIT["Commit transaction"]
```

The database stores assembly contents with MD5 checksums and tracks compilation metadata including compiler versions, optimization flags, platform information, and CI pipeline details.

Sources: [tests/asm_db.py:40-98](), [tests/disassemble_reassemble_check.py:428-437]()

---

# Page: CI/CD and Packaging

# CI/CD and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/PKGBUILD](.ci/PKGBUILD)
- [.ci/gitlab-ci.yml](.ci/gitlab-ci.yml)
- [cpack-config.cmake](cpack-config.cmake)

</details>



This document describes ddisasm's comprehensive continuous integration, continuous deployment, and packaging infrastructure. The CI/CD system automates building, testing, and distributing ddisasm across multiple platforms and package formats, including Docker images, Python wheels, Debian packages, Windows binaries, and Conan packages.

For information about the build system configuration and dependencies, see [Build System and Dependencies](#6.1). For details about the testing framework itself, see [Testing Infrastructure](#6.2).

## CI/CD Pipeline Overview

The ddisasm project uses GitLab CI/CD with a sophisticated multi-stage pipeline that supports multiple architectures, build configurations, and package formats.

### Pipeline Architecture

```mermaid
graph TD
    subgraph "Stage 1: Image Building"
        BUILD_IMAGES["build-images"]
        CONAN_UBUNTU20["build-ci-image-conan-ubuntu20"]
        UBUNTU20["build-ci-image-ubuntu20"] 
        STATIC_IMG["build-ci-image-static"]
        MANYLINUX["build-ci-image-manylinux2010"]
    end

    subgraph "Stage 2: Pre-build"
        PREBUILD["prebuild"]
        FORMAT_CHECK["check-format"]
        DOCKER_VARS["docker-image-vars"]
    end

    subgraph "Stage 3: Build"
        BUILD["build"]
        GCC_BUILD["build-ubuntu20-gcc"]
        CLANG_BUILD["build-ubuntu20-clang-debug"]
        STATIC_BUILD["build-static"]
        CONAN_BUILD["build-conan-gcc9-release"]
        PYTHON_BUILD["python-manylinux-2010-release"]
        WIN_BUILD["conan-windows-release"]
    end

    subgraph "Stage 4: Package Creation"
        PKG_BUILD["build-packages"]
        DEB_PKG["build-ubuntu20-packages"]
        WIN_PKG["conan-windows-release-package"]
    end

    subgraph "Stage 5: Testing"
        TEST_TAG["test-and-tag"]
        UNIT_TESTS["run-ubuntu20-gcc"]
        PKG_TESTS["package-tests"]
        WIN_TESTS["conan-windows-release-test-x64"]
    end

    subgraph "Stage 6: Deployment"
        DEPLOY["deploy"]
        CONAN_PUB["conan-gcc9-release-publish"]
        PYTHON_PUB["python-manylinux-2010-publish-internal"]
        DOCKER_PUB["docker-image"]
        APT_PUB["public-focal-unstable"]
    end

    BUILD_IMAGES --> PREBUILD
    PREBUILD --> BUILD
    BUILD --> PKG_BUILD
    PKG_BUILD --> TEST_TAG
    TEST_TAG --> DEPLOY
```

**Sources:** [.ci/gitlab-ci.yml:29-41]()

### Build Matrix and Configurations

The pipeline supports multiple build configurations across different platforms:

| Platform | Build Type | Compiler | Package Format |
|----------|------------|----------|----------------|
| Ubuntu 20.04 | Release/Debug | GCC/Clang | .deb, Docker |
| Windows | Release/Debug | MSVC | .zip, Conan |
| ManyLinux | Release | GCC | Python wheel |
| Static | Release | GCC | Static binary |

**Sources:** [.ci/gitlab-ci.yml:490-530](), [.ci/gitlab-ci.yml:411-457]()

## Docker Image Management

### CI Image Building Strategy

The pipeline builds and manages multiple Docker images for different build environments using Kaniko for container-based builds.

```mermaid
graph LR
    subgraph "Base Images"
        UBUNTU_BASE["ubuntu:20.04"]
        MANYLINUX_BASE["quay.io/pypa/manylinux2010_x86_64"]
    end

    subgraph "CI Images"
        UBUNTU20["ubuntu20:$IMAGE_TAG"]
        CONAN_UBUNTU20["conan-ubuntu20:$IMAGE_TAG"]
        STATIC["static:$IMAGE_TAG"]
        MANYLINUX["manylinux2010_x86_64:$IMAGE_TAG"]
    end

    subgraph "Dockerfiles"
        DF_UBUNTU[".ci/Dockerfile.ubuntu20"]
        DF_CONAN[".ci/Dockerfile.conan-ubuntu20"]
        DF_STATIC[".ci/Dockerfile.static"]
        DF_MANY[".ci/Dockerfile.manylinux2010"]
    end

    UBUNTU_BASE --> DF_UBUNTU
    DF_UBUNTU --> UBUNTU20
    
    UBUNTU_BASE --> DF_CONAN
    DF_CONAN --> CONAN_UBUNTU20
    
    UBUNTU_BASE --> DF_STATIC
    DF_STATIC --> STATIC
    
    MANYLINUX_BASE --> DF_MANY
    DF_MANY --> MANYLINUX
```

**Sources:** [.ci/gitlab-ci.yml:91-146]()

### Image Tagging and Registry Management

Images are tagged based on branch names and pushed to both internal GitLab registry and Docker Hub:

- **Branch-based tagging**: `$CI_COMMIT_REF_SLUG` for feature branches
- **Latest tagging**: Applied to main branch builds
- **Cache management**: Separate cache repositories for build optimization

**Sources:** [.ci/gitlab-ci.yml:5-8](), [.ci/gitlab-ci.yml:106-118]()

## Package Building and Distribution

### Conan Package Management

The project uses Conan for C++ dependency management and package distribution across multiple platforms.

```mermaid
graph TB
    subgraph "Conan Build Process"
        CONAN_PROFILE["conan profile"]
        CONAN_INSTALL["conan install"]
        CMAKE_BUILD["cmake build"]
        CONAN_PACKAGE["conan package"]
    end

    subgraph "Platform Targets"
        LINUX_CONAN["Linux GCC 9 Release"]
        WIN_DEBUG["Windows Debug"]
        WIN_RELEASE["Windows Release"]
    end

    subgraph "Publishing"
        GITLAB_CONAN["GitLab Conan Registry"]
    end

    CONAN_PROFILE --> CONAN_INSTALL
    CONAN_INSTALL --> CMAKE_BUILD
    CMAKE_BUILD --> CONAN_PACKAGE

    CONAN_PACKAGE --> LINUX_CONAN
    CONAN_PACKAGE --> WIN_DEBUG
    CONAN_PACKAGE --> WIN_RELEASE

    LINUX_CONAN --> GITLAB_CONAN
    WIN_DEBUG --> GITLAB_CONAN
    WIN_RELEASE --> GITLAB_CONAN
```

**Sources:** [.ci/gitlab-ci.yml:169-209](), [.ci/gitlab-ci.yml:297-354]()

### Python Wheel Distribution

Python packages are built using manylinux containers for maximum compatibility:

- **manylinux2010**: Ensures compatibility with older Linux distributions
- **auditwheel**: Repairs wheels to bundle dependencies
- **Internal/External PyPI**: Dual publication strategy

**Sources:** [.ci/gitlab-ci.yml:211-296]()

### Debian Package Creation

The system generates `.deb` packages with proper dependency management:

```mermaid
graph TD
    subgraph "Debian Packaging"
        CMAKE_BUILD["CMake Build"]
        CPACK_CONFIG["cpack-config.cmake"]
        CPACK_DEB["CPack DEB Generator"]
        
        subgraph "Package Types"
            MAIN_PKG["ddisasm.deb"]
            DEBUG_PKG["ddisasm-dbg.deb"]
        end
    end

    subgraph "Dependencies"
        LIBGTIRB["libgtirb"]
        GTIRB_PPRINTER["libgtirb-pprinter"]
        CAPSTONE["libcapstone-dev"]
        BOOST["libboost-*"]
    end

    CMAKE_BUILD --> CPACK_CONFIG
    CPACK_CONFIG --> CPACK_DEB
    CPACK_DEB --> MAIN_PKG
    CPACK_DEB --> DEBUG_PKG

    LIBGTIRB --> MAIN_PKG
    GTIRB_PPRINTER --> MAIN_PKG
    CAPSTONE --> MAIN_PKG
    BOOST --> MAIN_PKG
```

**Sources:** [cpack-config.cmake:1-29](), [.ci/gitlab-ci.yml:724-750]()

## Testing and Quality Assurance

### Multi-Stage Testing Strategy

The CI pipeline implements comprehensive testing across multiple stages:

1. **Format Checking**: Pre-commit hooks validation
2. **Unit Testing**: CTest-based regression tests
3. **Package Testing**: Installation and functionality verification
4. **Integration Testing**: End-to-end disassembly testing

**Sources:** [.ci/gitlab-ci.yml:148-152](), [.ci/gitlab-ci.yml:480-488]()

### Package Validation Process

```mermaid
graph TB
    subgraph "Package Testing Flow"
        PKG_BUILD["Package Build"]
        APT_REPO_SETUP["setup-apt-repo"]
        LOCAL_REPO["Local APT Repository"]
        
        subgraph "Installation Tests"
            DDISASM_PKG_TEST["test-ubuntu-ddisasm-package"]
            DEBUG_PKG_TEST["test-ubuntu-ddisasm-dbg-package"]
        end
        
        subgraph "Validation"
            VERSION_CHECK["ddisasm --version"]
            DEBUG_SYMBOLS["Debug Symbol Verification"]
        end
    end

    PKG_BUILD --> APT_REPO_SETUP
    APT_REPO_SETUP --> LOCAL_REPO
    LOCAL_REPO --> DDISASM_PKG_TEST
    LOCAL_REPO --> DEBUG_PKG_TEST
    
    DDISASM_PKG_TEST --> VERSION_CHECK
    DEBUG_PKG_TEST --> DEBUG_SYMBOLS
```

**Sources:** [.ci/gitlab-ci.yml:752-800]()

## Deployment and Distribution

### Multi-Channel Distribution Strategy

ddisasm is distributed through multiple channels based on branch and release status:

| Channel | Trigger | Package Types | Target |
|---------|---------|---------------|---------|
| Unstable | Main branch | All formats | Internal/Public repos |
| Stable | Release branches | All formats | Public distribution |
| Development | Feature branches | Manual trigger | Limited distribution |

**Sources:** [.ci/gitlab-ci.yml:154-167]()

### APT Repository Management

The project maintains both public and internal APT repositories:

```mermaid
graph LR
    subgraph "Package Sources"
        DEB_ARTIFACTS["*.deb artifacts"]
    end

    subgraph "APT Repositories"
        PUB_FOCAL_UNSTABLE["public-focal-unstable"]
        INT_FOCAL_UNSTABLE["internal-focal-unstable"]
        PUB_FOCAL_STABLE["public-focal-stable"]
        INT_FOCAL_STABLE["internal-focal-stable"]
    end

    subgraph "Distribution Components"
        UNSTABLE["unstable component"]
        STABLE["stable component"]
    end

    DEB_ARTIFACTS --> PUB_FOCAL_UNSTABLE
    DEB_ARTIFACTS --> INT_FOCAL_UNSTABLE
    DEB_ARTIFACTS --> PUB_FOCAL_STABLE
    DEB_ARTIFACTS --> INT_FOCAL_STABLE

    PUB_FOCAL_UNSTABLE --> UNSTABLE
    INT_FOCAL_UNSTABLE --> UNSTABLE
    PUB_FOCAL_STABLE --> STABLE
    INT_FOCAL_STABLE --> STABLE
```

**Sources:** [.ci/gitlab-ci.yml:887-931]()

### Windows Package Distribution

Windows packages are distributed as ZIP archives containing runtime binaries and dependencies:

- **Runtime Package**: Contains `ddisasm.exe`, required DLLs, and licenses
- **File Server Upload**: Automated upload to both public and internal file servers
- **Version Management**: Branch-based versioning with proper semantic versioning

**Sources:** [.ci/gitlab-ci.yml:356-410](), [.ci/gitlab-ci.yml:933-958]()

## Environment Configuration and Variables

### Key CI/CD Variables

The pipeline uses several important environment variables:

- `IMAGE_TAG`: Derived from branch name for image isolation
- `CONAN_PASSWORD`: GitLab job token for Conan authentication
- `EXTRA_INDEX_URL`: Internal PyPI repository access
- `GTIRB_VERSION`, `GTIRB_PPRINTER_VERSION`: Dependency version pinning

**Sources:** [.ci/gitlab-ci.yml:1-14]()

### Branch-Specific Behavior

The CI system adapts behavior based on Git branch patterns:

- **Main branch**: Automatic unstable releases, latest Docker tags
- **Release branches**: Stable releases, public distribution
- **Feature branches**: Manual deployment, limited scope

**Sources:** [.ci/gitlab-ci.yml:827-846]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [src/gtirb-decoder/format/ElfLoader.cpp](src/gtirb-decoder/format/ElfLoader.cpp)
- [src/gtirb-decoder/format/ElfLoader.h](src/gtirb-decoder/format/ElfLoader.h)
- [src/gtirb-decoder/target/ElfArm32Loader.h](src/gtirb-decoder/target/ElfArm32Loader.h)
- [src/gtirb-decoder/target/ElfArm64Loader.h](src/gtirb-decoder/target/ElfArm64Loader.h)
- [src/gtirb-decoder/target/ElfX64Loader.h](src/gtirb-decoder/target/ElfX64Loader.h)
- [src/tests/inputs/ar/basic.a](src/tests/inputs/ar/basic.a)
- [src/tests/inputs/ar/bsd.a](src/tests/inputs/ar/bsd.a)
- [src/tests/inputs/ar/empty.a](src/tests/inputs/ar/empty.a)
- [src/tests/inputs/ar/gnu.a](src/tests/inputs/ar/gnu.a)

</details>



This document covers specialized topics in ddisasm that extend beyond basic disassembly operations. These include the sophisticated exception handling analysis system and development environment configuration. For information about the core analysis engine, see [Analysis Engine](#3). For basic usage and getting started, see [Getting Started](#2).

## Exception Handling Analysis

ddisasm provides comprehensive support for exception handling analysis in ELF binaries through DWARF exception handling information and ARM-specific exception tables. This system enables accurate control flow analysis in the presence of exception handling constructs.

### DWARF Exception Handling Support

The exception handling analysis system processes standard DWARF exception handling sections to understand exception-related control flow patterns. The `ElfExceptionDecoder` class serves as the main interface for parsing and loading exception handling information.

```mermaid
flowchart TD
    ELF["ELF Binary"] --> SECTIONS["Exception Sections"]
    
    subgraph SECTIONS["Exception Sections"]
        EHFRAME[".eh_frame<br/>Call Frame Info"]
        EHFRAMEHDR[".eh_frame_hdr<br/>Frame Header"]
        GCCEXCEPT[".gcc_except_table<br/>Language Data"]
        ARMEXIDX[".ARM.exidx<br/>ARM Unwind"]
    end
    
    subgraph DECODER["ElfExceptionDecoder"]
        PARSER["EHFrameParser_t<br/>from libehp"]
        CIEP["CIE Processing"]
        FDEP["FDE Processing"] 
        LSDAP["LSDA Processing"]
    end
    
    subgraph RELATIONS["Souffle Relations"]
        CIER["cie_entry<br/>cie_encoding<br/>cie_personality"]
        FDER["fde_entry<br/>fde_pointer_locations<br/>fde_instruction"]
        LSDAR["lsda<br/>lsda_pointer_locations<br/>lsda_callsite<br/>lsda_type_entry"]
        ARMER["arm_exidx_entry"]
    end
    
    SECTIONS --> DECODER
    DECODER --> PARSER
    PARSER --> CIEP
    PARSER --> FDEP
    PARSER --> LSDAP
    
    CIEP --> CIER
    FDEP --> FDER
    LSDAP --> LSDAR
    ARMEXIDX --> ARMER
```

**Exception Section Processing**

The system identifies and processes multiple exception handling sections:

- **`.eh_frame`**: Contains Call Frame Information (CIE) entries and Frame Description Entries (FDE)
- **`.eh_frame_hdr`**: Provides indexing information for efficient eh_frame access
- **`.gcc_except_table`**: Contains Language Specific Data Areas (LSDA) with exception handling metadata
- **`.ARM.exidx`**: ARM-specific exception index tables for unwind information

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:140-197]()

### Call Frame Information Processing

The `ElfExceptionDecoder` processes Call Frame Information entries to understand stack unwinding and exception propagation patterns.

```mermaid
flowchart LR
    subgraph CIE["CIE Processing"]
        CIEENTRY["getCIEEntry()"]
        CIEENC["getCIEEncoding()"]
        CIEPERS["getCIEPersonality()"]
    end
    
    subgraph FDE["FDE Processing"]  
        FDEENTRY["getFDE()"]
        FDEPTR["getFDEPointerLocations()"]
        FDEINSN["getEHProgramInstruction()"]
    end
    
    subgraph LSDA["LSDA Processing"]
        LSDAENTRY["getLSDA()"]
        LSDAPTR["getLSDAPointerLocations()"]
        CALLSITE["getLSDACallSite()"]
        TYPEENTRY["getLSDATypetableEntry()"]
    end
    
    CIEENTRY --> FDEENTRY
    CIEENC --> FDEPTR
    CIEPERS --> FDEINSN
    
    FDEENTRY --> LSDAENTRY
    FDEPTR --> LSDAPTR
    FDEINSN --> CALLSITE
    CALLSITE --> TYPEENTRY
```

**CIE Entry Processing**

CIE entries contain fundamental exception handling parameters including code alignment factor (CAF) and data alignment factor (DAF). The `getCIEEntry` method extracts these values along with position and length information.

**FDE Entry Processing**  

Frame Description Entries describe how to unwind stack frames for specific address ranges. The `getFDE` method captures the relationship between FDEs and their associated CIEs, along with start/end addresses and LSDA references.

**LSDA Processing**

Language Specific Data Areas contain exception handling tables including call sites and type information. The `getLSDACallSite` method processes individual call site entries that define exception handling behavior for specific instruction ranges.

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:270-369](), [src/gtirb-decoder/format/ElfLoader.h:41-69]()

### ARM Exception Table Support

For ARM32 binaries, ddisasm processes ARM Exception Handling ABI (EHABI) tables found in `.ARM.exidx` sections. These tables provide compact exception handling information specific to ARM architectures.

| Field | Purpose | Processing |
|-------|---------|------------|
| `FnPrel` | Function address (PC-relative) | Decoded using `decodePrel31()` |
| `Data` | Unwind data or table reference | Checked for CANTUNWIND marker |
| `CantUnwind` | Flag indicating no unwinding needed | Extracted as boolean value |

The `ArmUnwindLoader` function processes these entries to identify function boundaries and exception handling capabilities. Each entry is validated and converted into `arm_exidx_entry` relations for Souffle analysis.

```mermaid
flowchart TD
    EXIDX[".ARM.exidx Section"] --> VALIDATE["Validate Entry"]
    VALIDATE --> DECODE["decodePrel31()"]
    DECODE --> EXTRACT["Extract Function Start"]
    EXTRACT --> CHECK["Check CANTUNWIND"]
    CHECK --> RELATION["arm_exidx_entry Relation"]
    
    VALIDATE -->|"Invalid Entry"| PURGE["Purge Relations"]
```

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:452-502](), [src/gtirb-decoder/target/ElfArm32Loader.h:44]()

## Development Environment

ddisasm maintains strict code quality standards through automated tooling and pre-commit hooks. The development environment is configured to enforce consistent formatting, style guidelines, and quality checks across the codebase.

### Pre-commit Hook Configuration

The development workflow uses pre-commit hooks to ensure code quality and consistency before commits are accepted.

```mermaid
flowchart LR
    COMMIT["git commit"] --> HOOKS["Pre-commit Hooks"]
    
    subgraph HOOKS["Pre-commit Hooks"]
        BLACK["black<br/>Python formatter"]
        CLANG["clang-format<br/>C++ formatter"] 
        CMAKE["cmake-format<br/>CMake formatter"]
        FLAKE8["flake8<br/>Python linter"]
        BASIC["Basic checks<br/>EOF, whitespace, conflicts"]
    end
    
    HOOKS --> PASS["All checks pass"]
    HOOKS --> FAIL["Check failures"]
    
    PASS --> ACCEPT["Commit accepted"]
    FAIL --> REJECT["Commit rejected"]
```

**Code Formatting Standards**

| Tool | Language | Configuration | Purpose |
|------|----------|---------------|---------|
| `black` | Python | `--line-length 79` | Automatic Python code formatting |
| `clang-format` | C/C++ | `-i` (in-place) | C++ code formatting and style |
| `cmake-format` | CMake | Default settings | CMake file formatting |
| `flake8` | Python | Custom config | Python code linting and style |

**Quality Enforcement Rules**

The pre-commit configuration enforces several quality standards:

- **End-of-file fixing**: Ensures all files end with proper newlines
- **Trailing whitespace removal**: Eliminates unnecessary whitespace  
- **Merge conflict detection**: Prevents commits with unresolved conflicts
- **Python style compliance**: Enforces PEP 8 standards with black/flake8 compatibility

Sources: [.pre-commit-config.yaml:1-31](), [.flake8:1-9]()

### Repository Organization and Ignored Files

The repository structure is organized to separate build artifacts, generated files, and external dependencies from source code.

```mermaid
flowchart TD
    REPO["Repository Root"] --> SOURCE["Source Files"]
    REPO --> GENERATED["Generated/Build Files"]
    REPO --> EXTERNAL["External Dependencies"]
    
    subgraph SOURCE["Source Files<br/>(Tracked)"]
        CPP["C++ Source<br/>.cpp, .h files"]
        DL["Datalog Rules<br/>.dl files"]  
        PY["Python Scripts<br/>.py files"]
        CMAKE["Build Config<br/>CMakeLists.txt"]
    end
    
    subgraph GENERATED["Generated Files<br/>(Ignored)"]
        BUILD["build/<br/>Build directory"]
        BINARIES["bin/<br/>Compiled executables"]
        EXAMPLES["examples/*<br/>Generated examples"]
        DOCS["doc/src_docs/<br/>Generated docs"]
    end
    
    subgraph EXTERNAL["External Deps<br/>(Ignored)"]
        GTIRB["/gtirb<br/>GTIRB library"]
        PPRINTER["/gtirb-pprinter<br/>Pretty printer"]
        LIBEHP["/libehp<br/>Exception handling"]
    end
```

**Build Artifact Management**

The `.gitignore` configuration excludes several categories of generated files:

- **Compiled objects**: `*.o`, `*.a` files from compilation
- **Executables**: `bin/souffle_disasm*`, `bin/datalog_decoder`  
- **Build directories**: `build/`, `standalone_compilation/`
- **Generated examples**: All files in `examples/**` subdirectories
- **External dependencies**: `/gtirb`, `/gtirb-pprinter`, `/libehp`

This organization ensures that only source files and configuration are tracked in version control, while build artifacts and dependencies are managed separately.

Sources: [.gitignore:1-49]()

---

# Page: Exception Handling Analysis

# Exception Handling Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gtirb-decoder/format/ElfLoader.cpp](src/gtirb-decoder/format/ElfLoader.cpp)
- [src/gtirb-decoder/format/ElfLoader.h](src/gtirb-decoder/format/ElfLoader.h)
- [src/gtirb-decoder/target/ElfArm32Loader.h](src/gtirb-decoder/target/ElfArm32Loader.h)
- [src/gtirb-decoder/target/ElfArm64Loader.h](src/gtirb-decoder/target/ElfArm64Loader.h)
- [src/gtirb-decoder/target/ElfX64Loader.h](src/gtirb-decoder/target/ElfX64Loader.h)

</details>



This document covers ddisasm's exception handling analysis capabilities, including DWARF exception handling support and ARM-specific exception processing. The system extracts exception handling metadata from binary formats and integrates it into the Datalog analysis pipeline.

For information about the broader analysis engine that processes this exception data, see [Analysis Engine](#3). For details about ELF binary processing in general, see [ELF Binary Processing](#4.2).

## Overview

ddisasm's exception handling analysis extracts and processes exception handling metadata from binary files to improve disassembly accuracy. The system supports two primary exception handling mechanisms:

- **DWARF Exception Handling**: Standard exception handling format used by GCC and other compilers on Unix-like systems
- **ARM Exception Handling ABI (EHABI)**: ARM-specific exception handling format for 32-bit ARM binaries

The exception handling analysis is implemented through specialized loader functions that extract exception metadata from binary sections and convert it into Datalog relations for analysis by the Souffle engine.

## DWARF Exception Handling Processing

### Architecture Overview

```mermaid
graph TB
    subgraph "ELF Sections"
        EH_FRAME[".eh_frame<br/>Exception Handling Frames"]
        EH_FRAME_HDR[".eh_frame_hdr<br/>Frame Header Index"]  
        GCC_EXCEPT[".gcc_except_table<br/>Language-Specific Data"]
    end
    
    subgraph "ElfExceptionDecoder"
        EHP_PARSER["EHFrameParser_t<br/>(ehp.hpp library)"]
        CIE_EXTRACTOR["CIE Extractor<br/>Common Info Entries"]
        FDE_EXTRACTOR["FDE Extractor<br/>Frame Desc Entries"]
        LSDA_EXTRACTOR["LSDA Extractor<br/>Lang-Specific Data"]
    end
    
    subgraph "Souffle Relations"
        CIE_RELATIONS["cie_entry<br/>cie_encoding<br/>cie_personality"]
        FDE_RELATIONS["fde_entry<br/>fde_pointer_locations<br/>fde_instruction"] 
        LSDA_RELATIONS["lsda<br/>lsda_pointer_locations<br/>lsda_callsite<br/>lsda_type_entry"]
    end
    
    EH_FRAME --> EHP_PARSER
    EH_FRAME_HDR --> EHP_PARSER  
    GCC_EXCEPT --> EHP_PARSER
    
    EHP_PARSER --> CIE_EXTRACTOR
    EHP_PARSER --> FDE_EXTRACTOR
    EHP_PARSER --> LSDA_EXTRACTOR
    
    CIE_EXTRACTOR --> CIE_RELATIONS
    FDE_EXTRACTOR --> FDE_RELATIONS
    LSDA_EXTRACTOR --> LSDA_RELATIONS
```

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:115-268]()

### ElfExceptionDecoder Implementation

The `ElfExceptionDecoder` class serves as the main component for processing DWARF exception handling information. It coordinates between binary section extraction and Souffle relation population:

```mermaid
graph LR
    subgraph "ElfExceptionDecoder Class"
        CONSTRUCTOR["ElfExceptionDecoder()<br/>Constructor"]
        ADD_EXCEPTION["addExceptionInformation()<br/>Main Processing"]
        EHP_PARSER_FIELD["ehParser<br/>EHFrameParser_t instance"]
    end
    
    subgraph "Helper Methods"
        GET_CIE["getCIEEntry()<br/>getCIEEncoding()<br/>getCIEPersonality()"]
        GET_FDE["getFDE()<br/>getFDEPointerLocations()<br/>getEHProgramInstruction()"]
        GET_LSDA["getLSDA()<br/>getLSDAPointerLocations()<br/>getLSDACallSite()<br/>getLSDATypetableEntry()"]
    end
    
    CONSTRUCTOR --> EHP_PARSER_FIELD
    ADD_EXCEPTION --> GET_CIE
    ADD_EXCEPTION --> GET_FDE  
    ADD_EXCEPTION --> GET_LSDA
    EHP_PARSER_FIELD --> GET_CIE
    EHP_PARSER_FIELD --> GET_FDE
    EHP_PARSER_FIELD --> GET_LSDA
```

Sources: [src/gtirb-decoder/format/ElfLoader.h:41-69](), [src/gtirb-decoder/format/ElfLoader.cpp:121-198]()

### Exception Data Processing Pipeline

The DWARF exception handling processing follows a structured pipeline that extracts different types of exception metadata:

| Component | Section Source | Souffle Relations | Purpose |
|-----------|---------------|-------------------|---------|
| CIE (Common Information Entry) | `.eh_frame` | `cie_entry`, `cie_encoding`, `cie_personality` | Defines common exception handling information shared across functions |
| FDE (Frame Description Entry) | `.eh_frame` | `fde_entry`, `fde_pointer_locations`, `fde_instruction` | Describes exception handling for individual functions |
| LSDA (Language-Specific Data Area) | `.gcc_except_table` | `lsda`, `lsda_pointer_locations`, `lsda_callsite`, `lsda_type_entry` | Contains language-specific exception handling data (C++ exceptions, etc.) |

The processing occurs in the `addExceptionInformation` method, which iterates through CIE and FDE entries and populates the corresponding Souffle relations with structured exception data.

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:200-268]()

## ARM Exception Handling Processing

### ARM EHABI Support

The `ArmUnwindLoader` function processes ARM Exception Handling ABI (EHABI) information from the `.ARM.exidx` section. This ARM-specific format provides exception handling metadata for 32-bit ARM binaries:

```mermaid
graph TD
    subgraph "ARM Exception Processing"
        EXIDX_SECTION[".ARM.exidx Section<br/>ARM Exception Index"]
        SECTION_GETTER["getSection()<br/>Section Retrieval"]
        BYTES_GETTER["getSectionBytes()<br/>Raw Bytes Access"]
        EXIDX_PARSER["ExidxEntry Parser<br/>PREL31 Decoding"]
    end
    
    subgraph "Data Structures"
        EXIDX_ENTRY["ExidxEntry Struct<br/>{FnPrel, Data}"]
        PREL31_DECODER["decodePrel31()<br/>Address Calculation"]
    end
    
    subgraph "Output"
        ARM_RELATION["arm_exidx_entry<br/>Souffle Relation"]
    end
    
    EXIDX_SECTION --> SECTION_GETTER
    SECTION_GETTER --> BYTES_GETTER
    BYTES_GETTER --> EXIDX_PARSER
    EXIDX_PARSER --> EXIDX_ENTRY
    EXIDX_ENTRY --> PREL31_DECODER
    PREL31_DECODER --> ARM_RELATION
```

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:371-502]()

### ARM Exception Entry Processing

The ARM exception handling loader processes entries from the `.ARM.exidx` section, extracting function start addresses and unwind information:

- **PREL31 Encoding**: Uses 31-bit PC-relative addressing to encode function addresses
- **Exception Data**: Processes unwind data to determine if functions can be unwound
- **Error Handling**: Implements robust error handling to avoid analysis failures

The loader populates the `arm_exidx_entry` relation with function start addresses and unwind capability flags.

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:452-502]()

## Integration with Target Loaders

Exception handling analysis is integrated into architecture-specific target loaders through the `ElfExceptionLoader` function. Different architectures include exception handling support as appropriate:

```mermaid
graph TB
    subgraph "Architecture Integration"
        ELF_ARM32["ElfArm32Loader<br/>ARM 32-bit"]
        ELF_ARM64["ElfArm64Loader<br/>ARM 64-bit"]  
        ELF_X64["ElfX64Loader<br/>x86-64"]
    end
    
    subgraph "Exception Components"
        ELF_EXCEPTION["ElfExceptionLoader<br/>DWARF Exception Handling"]
        ARM_UNWIND["ArmUnwindLoader<br/>ARM EHABI Support"]
    end
    
    subgraph "Common Loaders"
        MODULE_LOADER["ModuleLoader"]
        SECTION_LOADER["SectionLoader"]
        SYMBOL_LOADER["ElfSymbolLoader"]
    end
    
    ELF_ARM32 --> ELF_EXCEPTION
    ELF_ARM32 --> ARM_UNWIND
    ELF_ARM64 --> ELF_EXCEPTION
    ELF_X64 --> ELF_EXCEPTION
    
    ELF_EXCEPTION --> MODULE_LOADER
    ELF_EXCEPTION --> SECTION_LOADER
    ARM_UNWIND --> SYMBOL_LOADER
```

Sources: [src/gtirb-decoder/target/ElfArm32Loader.h:33-46](), [src/gtirb-decoder/target/ElfArm64Loader.h:33-44](), [src/gtirb-decoder/target/ElfX64Loader.h:33-44]()

### Loader Architecture Integration

The exception handling loaders are integrated into the `CompositeLoader` framework:

- **Universal Support**: `ElfExceptionLoader` is included in all ELF target loaders (ARM32, ARM64, x86-64)
- **Architecture-Specific**: `ArmUnwindLoader` is only included in the ARM32 target loader
- **Load Order**: Exception loaders execute after core module and section loading but before final analysis

This integration ensures that exception handling metadata is available to the Souffle analysis engine for all supported architectures.

Sources: [src/gtirb-decoder/target/ElfArm32Loader.h:42-44](), [src/gtirb-decoder/target/ElfArm64Loader.h:42-42](), [src/gtirb-decoder/target/ElfX64Loader.h:42-42]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [src/tests/inputs/ar/basic.a](src/tests/inputs/ar/basic.a)
- [src/tests/inputs/ar/bsd.a](src/tests/inputs/ar/bsd.a)
- [src/tests/inputs/ar/empty.a](src/tests/inputs/ar/empty.a)
- [src/tests/inputs/ar/gnu.a](src/tests/inputs/ar/gnu.a)

</details>



This document covers the development environment setup for ddisasm, including repository organization, code quality tools, formatting standards, and development workflow. For information about build systems and dependencies, see [Build System and Dependencies](#6.1). For testing infrastructure details, see [Testing Infrastructure](#6.2).

## Repository Organization

The ddisasm repository follows a structured layout that separates source code, documentation, examples, and build artifacts. The project maintains clean separation between different types of files to support both development and distribution workflows.

```mermaid
graph TD
    REPO["ddisasm Repository"] --> SRC["src/"]
    REPO --> DOC["doc/"]
    REPO --> EXAMPLES["examples/"]
    REPO --> BUILD["build/"]
    REPO --> CONFIG["Configuration Files"]
    
    SRC --> TESTS["tests/"]
    SRC --> MAIN_CODE["Main Source Code"]
    
    TESTS --> TEST_INPUTS["inputs/"]
    TEST_INPUTS --> AR_FILES["ar/ (Archive test files)"]
    
    CONFIG --> GITIGNORE[".gitignore"]
    CONFIG --> PRECOMMIT[".pre-commit-config.yaml"] 
    CONFIG --> FLAKE8[".flake8"]
    CONFIG --> CMAKE["CMakeLists.txt"]
    
    BUILD --> ARTIFACTS["Build Artifacts"]
    BUILD --> TEMP_FILES["Temporary Files"]
    
    EXAMPLES --> SAMPLE_BINS["Sample Binaries"]
    EXAMPLES --> OUTPUT_FILES["Generated Outputs"]
```

Sources: [.gitignore:1-49](), [src/tests/inputs/ar/]()

## Code Quality and Pre-commit Hooks

The development environment enforces code quality through automated pre-commit hooks that run before each commit. These hooks ensure consistent formatting and catch common issues early in the development process.

```mermaid
flowchart TD
    COMMIT["git commit"] --> PRECOMMIT["Pre-commit Hooks"]
    
    PRECOMMIT --> BLACK["black (Python formatter)"]
    PRECOMMIT --> CLANG["clang-format (C/C++)"]
    PRECOMMIT --> HOOKS["pre-commit-hooks"]
    PRECOMMIT --> CMAKE_FMT["cmake-format"]
    PRECOMMIT --> FLAKE8["flake8 (Python linter)"]
    
    BLACK --> BLACK_CHECK["Line length: 79 chars"]
    
    CLANG --> CLANG_CHECK["Format .c/.h/.cpp/.hpp files"]
    
    HOOKS --> EOF["end-of-file-fixer"]
    HOOKS --> WHITESPACE["trailing-whitespace"]
    HOOKS --> MERGE["check-merge-conflict"]
    
    CMAKE_FMT --> CMAKE_CHECK["Format CMakeLists.txt"]
    
    FLAKE8 --> LINT_CHECK["Python code analysis"]
    
    BLACK_CHECK --> PASS_FAIL{All checks pass?}
    CLANG_CHECK --> PASS_FAIL
    EOF --> PASS_FAIL
    WHITESPACE --> PASS_FAIL
    MERGE --> PASS_FAIL
    CMAKE_CHECK --> PASS_FAIL
    LINT_CHECK --> PASS_FAIL
    
    PASS_FAIL -->|Yes| COMMIT_SUCCESS["Commit proceeds"]
    PASS_FAIL -->|No| COMMIT_FAIL["Commit blocked"]
```

Sources: [.pre-commit-config.yaml:1-31]()

## Formatting Standards

The project enforces specific formatting standards for different programming languages to maintain code consistency across the codebase.

### Python Code Standards

| Tool | Configuration | Purpose |
|------|---------------|---------|
| `black` | Line length: 79 characters | Python code formatting |
| `flake8` | Ignores E203, W503 | Python linting with Black compatibility |

The Python formatting configuration accommodates Black's formatting decisions that may conflict with some PEP8 extensions:
- **E203** (Whitespace before ':'): Black uses `a[b : c]` format
- **W503** (Line break before binary operator): Black places operators at line start

### C/C++ Code Standards

| Tool | Configuration | File Extensions |
|------|---------------|-----------------|
| `clang-format` | In-place formatting (`-i`) | `.c`, `.h`, `.cpp`, `.hpp` |

### CMake Standards

| Tool | Configuration | Purpose |
|------|---------------|---------|
| `cmake-format` | Default formatting | CMakeLists.txt files |

Sources: [.pre-commit-config.yaml:2-31](), [.flake8:1-9]()

## Development Workflow

The development workflow integrates code quality checks at multiple stages to ensure high code quality before integration.

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant LOCAL as "Local Repository"
    participant HOOKS as "Pre-commit Hooks"
    participant REMOTE as "Remote Repository"
    
    DEV->>LOCAL: Edit code files
    DEV->>LOCAL: git add changes
    DEV->>LOCAL: git commit
    
    LOCAL->>HOOKS: Trigger pre-commit
    
    HOOKS->>HOOKS: Run black formatter
    HOOKS->>HOOKS: Run clang-format
    HOOKS->>HOOKS: Run flake8 linter
    HOOKS->>HOOKS: Run cmake-format
    HOOKS->>HOOKS: Check file endings
    HOOKS->>HOOKS: Check whitespace
    
    alt All checks pass
        HOOKS->>LOCAL: Allow commit
        LOCAL->>REMOTE: git push
    else Checks fail
        HOOKS->>DEV: Block commit with errors
        DEV->>LOCAL: Fix formatting issues
        DEV->>LOCAL: git add fixes
        DEV->>LOCAL: git commit (retry)
    end
```

Sources: [.pre-commit-config.yaml:1-31]()

## File Organization Patterns

The repository uses consistent patterns for organizing different types of files, with clear separation between source code, build artifacts, and temporary files.

### Ignored File Categories

The `.gitignore` configuration reveals the project's file organization strategy:

| Category | Patterns | Purpose |
|----------|----------|---------|
| Build Artifacts | `*.o`, `*.a`, `bin/souffle_disasm*` | Compiled binaries and libraries |
| Documentation | `doc/*.1.gz`, `doc/src_docs/*` | Generated documentation |
| Examples | `examples/**/ex*`, `examples/**/*.gtirb` | Example outputs and intermediate files |
| Test Data | `src/tests/inputs/hello.gtirb` | Generated test artifacts |
| Temporary | `*.aux`, `*.log`, `*.nav`, `*.out` | LaTeX and other temporary files |
| Standalone | `standalone_compilation/` | Standalone build directory |
| External | `/gtirb`, `/gtirb-pprinter`, `/libehp` | External dependencies |

### Test Input Organization

Test inputs are organized by format type, with special handling for archive files that contain binary data:

```mermaid
graph TD
    TEST_INPUTS["src/tests/inputs/"] --> AR_DIR["ar/"]
    
    AR_DIR --> GNU_STYLE["gnu.a"]
    AR_DIR --> BSD_STYLE["bsd.a"] 
    AR_DIR --> EMPTY["empty.a"]
    AR_DIR --> BASIC["basic.a"]
    
    GNU_STYLE --> GNU_DESC["GNU-style long names<br/>Uses // table"]
    BSD_STYLE --> BSD_DESC["BSD-style long names<br/>Uses #1/N format"]
    EMPTY --> EMPTY_DESC["Empty archive<br/>Just !<arch> header"]
    BASIC --> BASIC_DESC["Basic archive<br/>Standard member format"]
```

Sources: [.gitignore:16-49](), [src/tests/inputs/ar/gnu.a:1-8](), [src/tests/inputs/ar/bsd.a:1-4](), [src/tests/inputs/ar/empty.a:1-2](), [src/tests/inputs/ar/basic.a:1-5]()

## Development Environment Setup

To set up the development environment:

1. **Install pre-commit hooks**: The repository includes configuration for automated code quality checks
2. **Configure formatting tools**: Ensure `black`, `clang-format`, `flake8`, and `cmake-format` are available
3. **Understand file organization**: Follow established patterns for placing different types of files
4. **Respect gitignore patterns**: Avoid committing build artifacts, temporary files, or generated content

The pre-commit configuration automatically handles most formatting requirements, making it easier for developers to maintain consistent code style across the project.

Sources: [.pre-commit-config.yaml:1-31](), [.gitignore:1-49](), [.flake8:1-9]()