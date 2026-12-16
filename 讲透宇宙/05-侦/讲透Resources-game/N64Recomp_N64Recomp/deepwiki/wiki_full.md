# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



N64Recomp is a tool designed to statically recompile Nintendo 64 binaries into C code that can be compiled and run on modern platforms. Unlike dynamic recompilers or emulators that translate code at runtime, static recompilation performs the translation once during an offline process, resulting in native code that can run efficiently without continuous translation overhead.

For detailed information on the specific recompilation process, see [Core Recompilation Engine](#2).

## Purpose and Scope

The primary goals of N64Recomp are:

1. Transform MIPS assembly from N64 games into readable and functional C code while preserving original behavior
2. Enable porting N64 games to modern platforms
3. Provide tools for modding and extending N64 games
4. Allow running portions of N64 binaries in standalone environments
5. Offer a faster alternative to emulation for simulating N64 code behavior

Sources: [README.md:1-5]()

## System Architecture

N64Recomp consists of several interconnected components that work together to process N64 binaries and produce usable output:

```mermaid
graph TD
    subgraph "Core Components"
        N64RecompCore["N64Recomp Core Library"]
        N64RecompElf["ELF Parsing Library"]
        N64RecompCLI["Command Line Interface"]
    end
    
    subgraph "Specialized Tools"
        RSPRecomp["RSP Microcode Recompiler"]
        LiveRecomp["Live Recompilation with JIT"]
        ModTool["Mod Creation Tool"]
        OfflineMod["Offline Mod Recompiler"]
    end
    
    subgraph "Input"
        ELF["ELF Files"]
        ROM["N64 ROMs"]
        Symbols["Symbol Metadata"]
        Config["TOML Configuration"]
    end
    
    subgraph "Output"
        CCode["C Source Code"]
        Headers["Header Files"]
        JITCode["JIT-compiled Native Code"]
        ModPackages["Mod Packages (.nrm)"]
    end
    
    ELF --> N64RecompElf
    ROM --> N64RecompCLI
    Symbols --> N64RecompCLI
    Config --> N64RecompCLI
    
    N64RecompElf --> N64RecompCore
    N64RecompCLI --> N64RecompCore
    
    N64RecompCore --> CCode
    N64RecompCore --> Headers
    
    N64RecompCore --> RSPRecomp
    N64RecompCore --> LiveRecomp
    N64RecompCore --> ModTool
    N64RecompCore --> OfflineMod
    
    RSPRecomp --> CCode
    LiveRecomp --> JITCode
    ModTool --> ModPackages
    OfflineMod --> CCode
```

Sources: [CMakeLists.txt:77-93](), [CMakeLists.txt:114-128](), [CMakeLists.txt:130-139](), [CMakeLists.txt:142-156](), [CMakeLists.txt:158-166](), [CMakeLists.txt:169-181]()

## Recompilation Workflow

The recompilation process follows these steps:

```mermaid
flowchart TD
    Input["Input Sources:
    - ELF/ROM
    - Symbol Metadata
    - Configuration"] --> Parse["Parse Input Files"]
    
    Parse --> Context["Create Context:
    - Sections
    - Functions
    - Symbols
    - Relocations"]
    
    Context --> Analyze["Analyze Functions:
    - Identify jump tables
    - Detect branch targets
    - Track register usage"]
    
    Analyze --> Process["Process Instructions:
    - Translate MIPS to C
    - Handle control flow
    - Process function calls"]
    
    Process --> Generate["Generate Output:
    - C functions (default: one per file)
    - Header files
    - Relocation data"]
    
    Generate --> Build["Build with C Compiler"]
    Generate --> JIT["JIT Compile (optional)"]
    
    Build --> Runtime["Run in Target Environment"]
    JIT --> Runtime
```

Sources: [README.md:15-20](), [README.md:24-29]()

## Core Component Relationships

The N64Recomp codebase is organized into several key libraries and executables with clear relationships:

```mermaid
classDiagram
    class N64Recomp {
        "Core recompilation library"
        analysis.cpp
        operations.cpp
        cgenerator.cpp
        recompilation.cpp
        mod_symbols.cpp
    }
    
    class N64RecompElf {
        "ELF parsing library"
        elf.cpp
        symbol_lists.cpp
    }
    
    class N64RecompCLI {
        "Command-line interface"
        config.cpp
        main.cpp
    }
    
    class RSPRecomp {
        "RSP microcode recompiler"
        rsp_recomp.cpp
    }
    
    class LiveRecomp {
        "JIT compilation library"
        live_generator.cpp
        sljitLir.c
    }
    
    class RecompModTool {
        "Mod creation tool"
        config.cpp
        mod_symbols.cpp
        main.cpp
    }
    
    class OfflineModRecomp {
        "Offline mod recompiler"
        config.cpp
        main.cpp
    }
    
    N64RecompCLI --> N64Recomp : uses
    N64RecompCLI --> N64RecompElf : uses
    RSPRecomp ..> Rabbitizer : depends on
    LiveRecomp --> N64Recomp : extends
    RecompModTool --> N64RecompElf : uses
    OfflineModRecomp --> N64Recomp : uses
    N64Recomp --> Rabbitizer : uses
```

Sources: [CMakeLists.txt:81-87](), [CMakeLists.txt:99-101](), [CMakeLists.txt:118-121](), [CMakeLists.txt:138-139](), [CMakeLists.txt:172-174](), [CMakeLists.txt:145-148](), [CMakeLists.txt:161-163]()

## External Dependencies

N64Recomp relies on several external libraries to provide key functionality:

| Library | Purpose | Used By |
|---------|---------|---------|
| Rabbitizer | MIPS instruction decoding and analysis | N64Recomp, RSPRecomp |
| ELFIO | Parsing ELF files | N64RecompElf |
| tomlplusplus | TOML configuration parsing | N64RecompCLI, Config system |
| fmt | String formatting | Throughout codebase |
| SLJIT | JIT compiler | LiveRecomp |

Sources: [CMakeLists.txt:8-56](), [CMakeLists.txt:58-63](), [README.md:56-59]()

## Key Features

### Instruction Translation

The recompiler processes MIPS instructions one-by-one and produces corresponding C code. For example, the instruction `addiu $r4, $r4, 0x20` gets recompiled into `ctx->r4 = ADD32(ctx->r4, 0X20);`. The translation is intentionally literal to maintain behavioral accuracy while keeping complexity manageable.

Sources: [README.md:17-18]()

### Overlay Support

N64Recomp can handle both statically linked and relocatable overlays by:

1. Emitting function lookups for function pointers/virtual functions
2. Modifying instructions with relocation data to enable runtime relocation
3. Providing macros (`RELOC_HI16`, `RELOC_LO16`) that the runtime can implement to handle dynamic address adjustment

Sources: [README.md:24-29]()

### Mod Support

The system includes tools specifically designed for modding:

- **RecompModTool**: Creates mod packages (.nrm files) from ELF files
- **OfflineModRecomp**: Recompiles mods into C code for integration

These tools enable easier development and distribution of game modifications.

Sources: [CMakeLists.txt:142-156](), [CMakeLists.txt:158-166](), [README.md:36-41]()

### Single File Output Mode

For patching purposes, N64Recomp can output all recompiled functions into a single file rather than one file per function. This allows developers to:

1. Create patches by modifying specific functions
2. Leverage linker behavior to replace original functions with patched versions
3. Iterate on patches more efficiently without recompiling the entire codebase

Sources: [README.md:36-41]()

## Configuration

N64Recomp is configured via TOML files that specify:

- Input and output file paths
- Functions to stub out or ignore
- Instruction patches
- Output mode settings (single file vs. per-function)

The configuration system allows fine-grained control over the recompilation process.

Sources: [README.md:31-35]()

## Build Requirements

N64Recomp requires:

- CMake 3.20 or above
- C++ compiler with C++20 support
- Recursive cloning (with submodules)

Sources: [CMakeLists.txt:1-5](), [README.md:53-54]()

This overview provides a high-level understanding of the N64Recomp system. For more detailed information on specific components, refer to the corresponding documentation pages.

---

# Page: Core Recompilation Engine

# Core Recompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/recompilation.cpp](src/recompilation.cpp)

</details>



## Overview

The Core Recompilation Engine is the central component of N64Recomp responsible for transforming N64 MIPS assembly code into C source code or directly to JIT-compiled native code. This engine processes instructions, analyzes control flow, resolves function calls, and generates equivalent high-level code that preserves the behavior of the original N64 binary.

For information about the specific instruction analysis algorithms, see [Instruction Analysis](#2.1). For details on symbol management and context, see [Context and Symbol Management](#2.2).

Sources: [src/recompilation.cpp](). 

## Architecture

The recompilation engine follows a pipeline architecture with distinct processing stages:

```mermaid
flowchart TD
    subgraph "Core Recompilation Engine"
        direction LR
        Input["Input
        - Context w/ Function Data
        - Section Data"]
        
        A["Instruction Analysis
        - Jump Tables
        - Branch Targets"]
        
        P["Instruction Processing
        - Resolve Function Calls
        - Handle Control Flow
        - Process Operations"]
        
        G["Code Generation
        - C Code 
        - JIT Native Code"]
        
        Input --> A
        A --> P
        P --> G
    end
```

The recompilation process takes a `Context` object containing the disassembled functions and sections as input. It analyzes function instructions to identify control flow structures like branch targets and jump tables, processes each instruction to determine its high-level meaning, and finally generates equivalent code using a `Generator` implementation.

Sources: [src/recompilation.cpp:755-866]()

## Instruction Processing Flow

The engine processes each instruction individually, mapping MIPS assembly operations to equivalent high-level code constructs:

```mermaid
sequenceDiagram
    participant RecompFunction as "recompile_function"
    participant ProcessInstr as "process_instruction"
    participant Generator as "Generator Implementation"
    participant JALResolver as "resolve_jal"
    
    RecompFunction->>RecompFunction: Disassemble Instructions
    RecompFunction->>RecompFunction: Analyze Function (branch targets, jump tables)
    
    loop For Each Instruction
        RecompFunction->>ProcessInstr: Process Instruction
        
        alt Branch/Jump Instruction
            ProcessInstr->>ProcessInstr: Identify branch target
            
            alt JAL Instruction
                ProcessInstr->>JALResolver: Resolve function call target
                JALResolver-->>ProcessInstr: Match/NoMatch/CreateStatic/Ambiguous
                ProcessInstr->>Generator: emit_function_call variants
            else Conditional Branch
                ProcessInstr->>Generator: emit_branch_condition
                ProcessInstr->>Generator: emit_goto
            else Return (jr ra)
                ProcessInstr->>Generator: emit_return
            end
            
        else Arithmetic/Logic Instruction
            ProcessInstr->>Generator: process_binary_op/process_unary_op
        else Memory Access
            ProcessInstr->>Generator: process_store_op
        else Special Instruction
            ProcessInstr->>Generator: Specialized handlers
        end
        
        ProcessInstr->>ProcessInstr: Handle delay slot
    end
    
    RecompFunction->>Generator: emit_function_end
```

This sequence shows how the recompiler handles different instruction types, with special focus on control flow operations that require complex resolution.

Sources: [src/recompilation.cpp:104-754]()

## Core Components

The recompilation engine consists of several key components that work together:

```mermaid
classDiagram
    class Generator {
        <<interface>>
        +emit_function_start(name, index)
        +emit_function_end()
        +emit_goto(label)
        +emit_branch_condition(condition, context)
        +emit_branch_close()
        +emit_function_call(context, funcIndex)
        +emit_return(context, funcIndex)
        +process_binary_op(op, context)
        +process_unary_op(op, context)
        +process_store_op(op, context)
    }
    
    class CGenerator {
        +std::ostream& output
        +emit_function_start(name, index)
        +emit_function_end()
        +emit_goto(label)
        +emit_function_call(context, funcIndex)
    }
    
    class InstructionContext {
        +int rd, rs, rt, sa
        +int fd, fs, ft
        +int cop1_cs
        +uint16_t imm16
        +RelocType reloc_type
        +uint32_t reloc_section_index
        +uint32_t reloc_target_section_offset
    }
    
    class RecompileFunction {
        +recompile_function(context, index, output)
        +recompile_function_custom(generator, context, index, output)
    }
    
    Generator <|-- CGenerator
    RecompileFunction --> Generator: uses
    RecompileFunction ..> InstructionContext: creates
```

The `Generator` interface defines all operations that can be performed during code generation, with `CGenerator` being the primary implementation that produces C code. The recompilation process creates an `InstructionContext` for each instruction to track register usage and relocation information.

Sources: [src/recompilation.cpp:11-15](), [src/recompilation.cpp:589-600]()

## Function Resolution

The recompilation engine uses a sophisticated function resolution mechanism to handle JAL (Jump And Link) instructions:

```mermaid
flowchart TD
    JAL["JAL Instruction
    Target: 0xXXXXXXXX"] --> |"resolve_jal()"| Resolution
    
    subgraph Resolution
        CheckLookup["Check if using
        lookup for all calls"] -->|"Yes"| Ambiguous
        
        CheckLookup -->|"No"| FindMatches["Find functions
        with matching VRAM"]
        
        FindMatches --> InSameSection{"Function in
        same section?"}
        
        InSameSection -->|"Yes"| ExactMatch["Use exact match"]
        
        InSameSection -->|"No"| RelocationCheck{"Target section
        relocatable?"}
        
        RelocationCheck -->|"No"| CandidateMatch["Add as candidate"]
        
        CandidateMatch --> NumMatches{"Number of
        matches?"}
        
        NumMatches -->|"0"| NoMatch["No Match"]
        NumMatches -->|"1"| Match["Match (Direct Call)"]
        NumMatches -->|">1"| Ambiguous["Ambiguous (Lookup)"]
    end
    
    Match --> DirectCall["Direct function call"]
    NoMatch --> Error["Error or fallback"]
    Ambiguous --> IndirectCall["Indirect function lookup"]
```

This process determines whether a function call can be directly resolved at recompilation time or must be resolved at runtime through a function lookup mechanism.

Sources: [src/recompilation.cpp:24-102]()

## Instruction Processing

The recompilation engine handles different instruction types using specialized processors:

| Instruction Type | Handler | Output |
|------------------|---------|--------|
| Arithmetic/Logic | Binary Operation Processor | Assignment statements with operators |
| Memory Access | Store Operation Processor | Memory store operations |
| Branch/Jump | Branch Processor | goto statements or function calls |
| Function Calls | JAL Resolver | Function calls (direct or indirect) |
| Function Returns | Return Processor | return statements |
| Floating Point | FP Operation Processor | FP operations with NaN/FR checks |
| Jump Tables | Jump Table Processor | switch/case constructs |
| Special (Syscall, Break) | Special Instruction Processor | Specialized handler calls |

The engine uses lookup tables for binary operations, unary operations, conditional branches, and store operations to map MIPS instruction IDs to corresponding high-level operations.

Sources: [src/recompilation.cpp:659-726](), [src/recompilation.cpp:727-739]()

## Jump Table Processing

One of the more complex aspects of the recompilation engine is jump table handling:

```mermaid
flowchart TD
    Analyze["Analyze Function"] --> IdentifyJT["Identify Jump Tables
    - Detect table loads
    - Find jr instruction"]
    
    IdentifyJT --> CollectEntries["Collect Jump
    Table Entries"]
    
    CollectEntries --> ProcessLW["Process LW instruction
    (modified to get table offset)"]
    
    ProcessLW --> ProcessJR["Process JR instruction"]
    
    ProcessJR --> EmitSwitch["Generate switch statement
    with cases for each entry"]
```

The recompiler identifies jump tables during analysis, then transforms them into switch/case statements for cleaner code output. This involves detecting the load instruction (LW) that reads the jump table entry and the jump register (JR) instruction that uses it.

Sources: [src/recompilation.cpp:449-455](), [src/recompilation.cpp:524-546]()

## Delay Slot Handling

MIPS processors execute the instruction following a branch even when the branch is taken (known as the delay slot). The recompilation engine handles this by:

1. Identifying branch/jump instructions
2. Processing the delay slot instruction before the branch target
3. Ensuring the delay slot instruction effect happens before control flow changes

This maintains the original program semantics while producing clean, sequential code.

Sources: [src/recompilation.cpp:207-221](), [src/recompilation.cpp:229-249]()

## Code Generation Interface

The `Generator` interface serves as an abstraction that allows for different output formats:

```mermaid
flowchart TD
    subgraph "Recompilation Engine"
        RecompFunction["recompile_function_impl()"]
    end
    
    subgraph "Generator Interface"
        GenInterface["Generator"]
        CGen["CGenerator
        (C Code Output)"]
        LiveGen["LiveGenerator
        (JIT Native Code)"]
        
        GenInterface --> CGen
        GenInterface --> LiveGen
    end
    
    RecompFunction --> GenInterface: uses
    
    CGen --> COutput["C Source Files"]
    LiveGen --> NativeOutput["Executable Machine Code"]
```

The templated design of the recompilation engine allows it to produce different output formats by switching the `Generator` implementation. The standard `CGenerator` produces C code, while the `LiveGenerator` can produce directly executable native code through JIT compilation.

Sources: [src/recompilation.cpp:755-876]()

## Usage Example

The recompilation engine is typically used as follows:

1. Create a `Context` object containing the N64 program's functions and sections
2. For each function to be recompiled:
   a. Call `recompile_function()` with an appropriate output stream
   b. The function returns `true` if recompilation succeeded, `false` otherwise
3. Process the generated code (compile, link, etc.)

For custom output formats, use `recompile_function_custom()` with a custom `Generator` implementation.

Sources: [src/recompilation.cpp:867-876]()

## Relocation Handling

The recompiler processes relocation entries in the original binary to ensure references between code and data sections are properly maintained:

| Relocation Type | Description | Handling |
|-----------------|-------------|----------|
| R_MIPS_HI16 | High 16 bits of address | Adjusted based on section base address |
| R_MIPS_LO16 | Low 16 bits of address | Adjusted based on section base address |
| R_MIPS_26 | 26-bit jump target | Converted to function call |

Special handling is applied to relocations that reference symbols in other sections, particularly when dealing with positions that may change at runtime.

Sources: [src/recompilation.cpp:164-205]()

## Limitations and Special Cases

The recompilation engine has several special cases and limitations:

1. **Ambiguous function calls**: When a function call target can't be uniquely identified, it falls back to a runtime lookup mechanism
2. **Jump tables**: Require specific patterns to be detected correctly
3. **Branches outside function**: Can indicate errors in the original binary or function boundary detection
4. **Floating-point operations**: Require special handling for MIPS FR bit and NaN values

These cases are handled with specialized code or appropriate error reporting.

Sources: [src/recompilation.cpp:281-326](), [src/recompilation.cpp:369-371]()

---

# Page: Instruction Analysis

# Instruction Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis.cpp](src/analysis.cpp)

</details>



## Purpose and Scope

The Instruction Analysis component of N64Recomp is responsible for analyzing MIPS instructions from N64 binaries to identify control flow patterns, particularly jump tables and their targets. This analysis is a critical step in the recompilation process, as it allows the system to accurately recreate the original program's control flow in the generated C code.

This page details how the analysis system tracks register state, identifies patterns in instruction sequences, and detects jump tables. For information about the larger recompilation context that this analysis feeds into, see [Context and Symbol Management](#2.2).

Sources: [src/analysis.cpp:1-9]()

## Register State Tracking

At the core of the analysis system is the `RegState` struct, which tracks the state of each MIPS register as instructions are processed. This tracking allows the system to follow how addresses are constructed and how values flow through registers.

```mermaid
classDiagram
    class RegState {
        +uint32_t prev_lui
        +uint32_t prev_addiu_vram
        +uint32_t prev_addu_vram
        +uint8_t prev_addend_reg
        +uint32_t prev_got_offset
        +bool valid_lui
        +bool valid_addiu
        +bool valid_addend
        +bool valid_got_offset
        +uint32_t loaded_lw_vram
        +uint32_t loaded_addu_vram
        +uint32_t loaded_address
        +uint8_t loaded_addend_reg
        +bool valid_loaded
        +bool valid_got_loaded
        +invalidate()
    }
```

The `RegState` struct tracks two main categories of information:
1. **Address Construction** - How registers are used to build addresses using `lui`, `addiu`, and `addu` instructions
2. **Memory Access** - How values are loaded from constructed addresses, particularly for jump tables

Each register's state includes flags to track validity of different operations and the addresses associated with them.

Sources: [src/analysis.cpp:13-54]()

## Instruction Analysis Process

The instruction analysis system processes MIPS instructions one by one, updating the state of registers affected by each instruction. This approach allows the system to track how values flow through registers across instruction sequences.

```mermaid
flowchart TD
    subgraph "Register State Tracking"
        direction TB
        RegState["Register States Array[32]"]
        StackState["Stack States Vector"]
    end

    Input["Input: MIPS Instruction"] --> |"Parse"| InstrFields["Extract Fields (rd, rs, rt, imm)"]
    
    InstrFields --> |"Analyze by Instruction Type"| SwitchInstr["Switch on Instruction Type"]
    
    SwitchInstr --> LUI["Process lui
    - Set register high bits
    - Mark valid_lui"]
    
    SwitchInstr --> ADDIU["Process addiu
    - Copy src reg state
    - Add immediate offset
    - Mark valid_addiu"]
    
    SwitchInstr --> ADDU["Process addu
    - Check for address build pattern
    - Check for moves (rs or rt = 0)
    - Update register state"]
    
    SwitchInstr --> LW["Process lw
    - Check for stack loads
    - Check for jump table loads
    - Check for GOT loads"]
    
    SwitchInstr --> SW["Process sw
    - Check for stack stores
    - Update stack state"]
    
    SwitchInstr --> JR["Process jr
    - Check for jump table usage
    - Record jump table if detected"]
    
    LUI & ADDIU & ADDU & LW & SW & JR --> RegState
    SW --> StackState
    
    RegState --> Output["Output: Updated Register States"]
    StackState --> Output
```

The key instruction types analyzed are:

| Instruction | Analysis Purpose |
|-------------|------------------|
| `lui`       | Tracks the high 16 bits of an address being constructed |
| `addiu`     | Tracks the low 16 bits being added to the high bits |
| `addu`      | Tracks address construction or register moves |
| `lw`        | Tracks loads from jump tables or GOT entries |
| `sw`        | Tracks stack state for later loads |
| `jr`        | Identifies jump table usage |

Sources: [src/analysis.cpp:59-265]()

## Jump Table Detection

Jump tables are a key control flow structure that the instruction analysis system must detect to correctly recompile N64 code. Jump tables are typically constructed through a sequence of instructions:

```mermaid
sequenceDiagram
    participant CPU as "CPU"
    participant Reg as "Registers"
    participant Mem as "Memory"
    
    Note over CPU, Reg: Jump Table Address Construction
    CPU->>Reg: "lui $reg, table_hi"
    CPU->>Reg: "addiu $reg, $reg, table_lo"
    CPU->>Reg: "addu $reg, $reg, $offset_reg"
    
    Note over CPU, Mem: Jump Table Access
    CPU->>Mem: "lw $target, 0($reg)"
    
    Note over CPU: Jump Execution
    CPU->>CPU: "jr $target"
```

The analysis system detects these patterns by tracking register state across multiple instructions and identifying when a register used in a `jr` instruction contains a value loaded from a calculated address. When such a pattern is found, the system records it as a jump table for later processing.

For position-independent code, the pattern is slightly different, involving the Global Offset Table (GOT):

```mermaid
flowchart LR
    subgraph "Position Independent Jump Table"
        direction TB
        LoadGOT["lw $reg, offset($gp)
        (Load GOT entry)"]
        
        AddOffset["addu $reg, $reg, $offset_reg
        (Add index offset)"]
        
        LoadTarget["lw $target, offset($reg)
        (Load jump target)"]
        
        Jump["jr $target
        (Jump to target)"]
        
        LoadGOT --> AddOffset --> LoadTarget --> Jump
    end
```

Sources: [src/analysis.cpp:222-252](), [src/analysis.cpp:164-221]()

## Function Analysis Workflow

The function analysis process works by processing all instructions in a function, tracking register states, and identifying jump tables.

```mermaid
flowchart TD
    Start["Start Function Analysis"] --> InitState["Initialize Register States"]
    
    InitState --> ProcessLoop["For each instruction in function"]
    
    ProcessLoop --> |"Process"| AnalyzeInstr["analyze_instruction()
    - Update register states
    - Detect patterns"]
    
    AnalyzeInstr --> ProcessLoop
    
    ProcessLoop --> |"Complete"| ProcessPICode["Process Position-Independent Code
    - Convert GOT-relative addresses to absolute"]
    
    ProcessPICode --> SortJTables["Sort Jump Tables by Address"]
    
    SortJTables --> SizeJTables["Determine Jump Table Sizes
    - Find valid entries
    - Calculate entry count"]
    
    SizeJTables --> End["End Function Analysis"]
```

Key steps in the function analysis process:

1. Initialize register and stack states
2. Process each instruction, updating the states
3. For position-independent code, convert GOT-relative addresses to absolute addresses
4. Sort jump tables by their address
5. Determine the size of each jump table by checking for valid entries

The result is a `FunctionStats` object containing information about the function's jump tables and other properties discovered during analysis.

Sources: [src/analysis.cpp:267-351]()

## Jump Table Resolution

After identifying jump tables, the analysis system must determine their size and contents. This is done by examining the memory at the calculated jump table address and checking if the entries point to valid locations within the current function.

```mermaid
flowchart TD
    Start["Start Jump Table Resolution"] --> SortJTables["Sort Jump Tables by Address"]
    
    SortJTables --> ProcessJTables["For each jump table"]
    
    ProcessJTables --> FindEnd["Find End Address
    (Next jump table or section end)"]
    
    FindEnd --> ReadEntries["Read Entries Until:
    - Reach end address
    - Entry points outside function
    - Entry is invalid"]
    
    ReadEntries --> StoreEntries["Store Valid Entries"]
    
    StoreEntries --> ProcessJTables
    
    ProcessJTables --> |"Complete"| ValidateJTables["Validate Jump Tables
    (Must have at least one entry)"]
    
    ValidateJTables --> End["End Jump Table Resolution"]
```

For position-independent code using the GOT, the system performs additional processing to convert relative offsets to absolute addresses.

Sources: [src/analysis.cpp:306-348]()

## Key Data Structures

The analysis process builds and populates several key data structures:

| Structure | Purpose |
|-----------|---------|
| `RegState[32]` | Tracks the state of each CPU register during analysis |
| `std::vector<RegState>` | Tracks values stored on the stack |
| `JumpTable` | Stores information about detected jump tables |
| `FunctionStats` | Collects analysis results for a function |

The `JumpTable` structure contains:
- The table's virtual RAM address (`vram`)
- The ROM address (`rom`)
- The section index
- The instruction that uses the jump table (`jr_vram`)
- The register containing the offset (`addend_reg`)
- The entries in the table

Sources: [src/analysis.cpp:13-54](), [src/analysis.cpp:267-291]()

## Integration with the Recompilation Process

The instruction analysis system is a critical component of the recompilation process, providing essential information about control flow that the code generator uses to produce correct C code.

```mermaid
flowchart LR
    subgraph "N64Recomp Recompilation Pipeline"
        direction TB
        Parser["Input Parser
        - ELF
        - ROM
        - Symbols"]
        
        Context["Context Creation
        - Sections
        - Functions
        - Symbols"]
        
        Analysis["Instruction Analysis
        - Jump tables
        - Control flow"]
        
        Generation["Code Generation
        - C code
        - JIT code"]
        
        Parser --> Context --> Analysis --> Generation
    end
```

The analysis system works by:
1. Reading MIPS instructions from a function
2. Tracking register states and identifying patterns
3. Detecting jump tables and other control structures
4. Providing this information to the code generator

This information enables the code generator to correctly handle complex control flow constructs like switch statements, indirect function calls, and other non-linear control flow.

Sources: [src/analysis.cpp:267-351]()

---

# Page: Context and Symbol Management

# Context and Symbol Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/recompiler/context.h](include/recompiler/context.h)
- [src/mod_symbols.cpp](src/mod_symbols.cpp)

</details>



This page documents the `Context` data structure and its symbol management functionality in the N64Recomp system. The Context class serves as the central repository for all recompilation data, maintaining collections of code sections, functions, symbols, and relationships between them. This system provides the foundation needed for accurate code analysis and transformation during the recompilation process.

For information about the instruction analysis that operates on this data, see [Instruction Analysis](#2.1).

## Core Data Structure Overview

The `Context` class serves as the central hub for all recompilation data, managing multiple collections that represent both the original code and the metadata needed for recompilation.

```mermaid
classDiagram
    class Context {
        +vector~Section~ sections
        +vector~Function~ functions
        +vector~vector~size_t~~ section_functions
        +map~uint32_t, vector~size_t~~ functions_by_vram
        +map~string, size_t~ functions_by_name
        +vector~ReferenceSymbol~ reference_symbols
        +map~string, SymbolReference~ reference_symbols_by_name
        +vector~ImportSymbol~ import_symbols
        +vector~EventSymbol~ event_symbols
        +bool add_reference_symbol()
        +bool find_reference_symbol()
        +bool import_reference_context()
    }
    
    class Section {
        +uint32_t rom_addr
        +uint32_t ram_addr
        +uint32_t size
        +string name
        +vector~Reloc~ relocs
        +bool relocatable
        +bool executable
    }
    
    class Function {
        +uint32_t vram
        +uint32_t rom
        +vector~uint32_t~ words
        +string name
        +uint16_t section_index
        +bool ignored
        +bool reimplemented
        +bool stubbed
    }
    
    class Reloc {
        +uint32_t address
        +uint32_t target_section_offset
        +uint32_t symbol_index
        +uint16_t target_section
        +RelocType type
        +bool reference_symbol
    }
    
    Context o-- "many" Section : contains
    Context o-- "many" Function : contains
    Section o-- "many" Reloc : contains
```

Sources: [include/recompiler/context.h:201-569]()

## Symbol Types and Relationships

The Context manages several types of symbols that represent different kinds of code entities:

```mermaid
classDiagram
    class ReferenceSymbol {
        +string name
        +uint16_t section_index
        +uint32_t section_offset
        +bool is_function
    }
    
    class ImportSymbol {
        +ReferenceSymbol base
        +size_t dependency_index
    }
    
    class EventSymbol {
        +ReferenceSymbol base
    }
    
    class SymbolReference {
        +uint16_t section_index
        +size_t symbol_index
    }
    
    ReferenceSymbol <|-- ImportSymbol : base
    ReferenceSymbol <|-- EventSymbol : base
    SymbolReference --> ReferenceSymbol : refers to
```

Sources: [include/recompiler/context.h:110-173]()

### Symbol Types Explained

- **ReferenceSymbol**: Base symbol type containing a name, section information, and function flag
- **ImportSymbol**: Represents a symbol imported from a dependency
- **EventSymbol**: Represents an event that can trigger callbacks
- **SymbolReference**: A reference to a symbol by section and index

The system maintains special section indices for different symbol categories:

| Section Constant | Value | Purpose |
|------------------|-------|---------|
| SectionAbsolute  | -2    | Absolute addresses (non-relocatable) |
| SectionImport    | -3    | Symbols imported from mod dependencies |
| SectionEvent     | -4    | Event symbols for the callback system |

Sources: [include/recompiler/context.h:77-79]()

## Symbol Management Functions

The Context class provides methods for adding and finding different types of symbols:

```mermaid
flowchart TD
    Context["Context"] --> AddSymbols["Symbol Addition"]
    Context --> FindSymbols["Symbol Resolution"]
    
    AddSymbols --> AddReference["add_reference_symbol()"]
    AddSymbols --> AddImport["add_import_symbol()"]
    AddSymbols --> AddEvent["add_event_symbol()"]
    AddSymbols --> AddDependency["add_dependency()"]
    
    FindSymbols --> FindReference["find_reference_symbol()"]
    FindSymbols --> FindImport["find_import_symbol()"]
    FindSymbols --> FindEvent["find_event_symbol()"]
    FindSymbols --> FindByVRAM["find_function_by_vram_section()"]
```

Sources: [include/recompiler/context.h:272-505]()

### Key Symbol Management Functions

- **add_reference_symbol()**: Adds a standard symbol to the reference table
- **add_import_symbol()**: Adds a symbol imported from a dependency
- **add_event_symbol()**: Adds an event symbol
- **find_reference_symbol()**: Looks up any symbol by name
- **find_import_symbol()**: Finds an imported symbol from a specific dependency
- **find_event_symbol()**: Finds an event symbol by name

These functions allow the recompilation system to resolve references to symbols during the code analysis and generation phases.

## Context Creation and Loading

The Context can be created from different sources:

```mermaid
flowchart LR
    subgraph "Input Sources"
        ELF["ELF File"]
        SymbolFile["Symbol File"]
        ROM["ROM Binary"]
    end
    
    subgraph "Creation Methods"
        FromELF["from_elf_file()"]
        FromSymbol["from_symbol_file()"]
    end
    
    subgraph "Result"
        Context["Populated Context"]
    end
    
    ELF --> FromELF
    SymbolFile --> FromSymbol
    ROM --> FromSymbol
    
    FromELF --> Context
    FromSymbol --> Context
```

Sources: [include/recompiler/context.h:267-268]()

## Mod Symbol File Format

The Context data can be serialized to and deserialized from a binary symbol file format used for mods:

```mermaid
graph TD
    FileHeader["File Header
    - Magic ('N64RSYMS')
    - Version"]
    
    SubHeader["Sub Header
    - Section count
    - Symbol counts"]
    
    StringData["String Data
    - Symbol names
    - Dependency names"]
    
    Sections["Sections
    - Metadata
    - Functions
    - Relocations"]
    
    Dependencies["Dependencies
    - Mod IDs"]
    
    Symbols["Symbol Data
    - Imports
    - Exports
    - Events
    - Callbacks
    - Hooks"]
    
    FileHeader --> SubHeader
    SubHeader --> StringData
    StringData --> Sections
    Sections --> Dependencies
    Dependencies --> Symbols
```

Sources: [src/mod_symbols.cpp:5-21](), [src/mod_symbols.cpp:466-507](), [src/mod_symbols.cpp:522-806]()

The system uses two main functions for managing mod symbols:

- **parse_mod_symbols()**: Deserializes a binary file into a Context
- **symbols_to_bin_v1()**: Serializes a Context into a binary file

These functions enable saving and loading of Context data for mod integration and distribution.

## Dependency Management

The Context also manages mod dependencies and associated concepts:

```mermaid
flowchart TD
    Context["Context"] --> Dependencies["dependencies_by_name"]
    Context --> ImportSymbols["import_symbols"]
    Context --> DependencyEvents["dependency_events"]
    Context --> Callbacks["callbacks"]
    
    subgraph "Dependency System"
        Dependencies --> |"refers to"| ModA["Mod A"]
        Dependencies --> |"refers to"| ModB["Mod B"]
        
        ImportSymbols --> |"imported from"| ModA
        ImportSymbols --> |"imported from"| ModB
        
        DependencyEvents --> |"event from"| ModA
        
        Callbacks --> |"responds to"| DependencyEvents
    end
```

Sources: [include/recompiler/context.h:234-246](), [include/recompiler/context.h:272-535]()

### Key Dependency Components

- **dependencies_by_name**: Maps dependency names to indices
- **import_symbols**: Symbols imported from dependencies
- **dependency_events**: Events provided by dependencies
- **callbacks**: Functions connected to dependency events

These structures enable mods to interact with each other through a defined interface of symbols and events.

## Section and Function Organization

The Context maintains several collections to organize functions and sections efficiently:

```mermaid
flowchart TD
    Context["Context"] --> Sections["sections"]
    Context --> Functions["functions"]
    Context --> SectionFunctions["section_functions"]
    Context --> FunctionsByVRAM["functions_by_vram"]
    Context --> FunctionsByName["functions_by_name"]
    
    Sections --> |"indexed by"| SectionIndex["section_index"]
    Functions --> |"contains"| SectionIndex
    
    SectionFunctions --> |"groups by"| SectionIndex
    FunctionsByVRAM --> |"indexes by"| VRAM["VRAM address"]
    FunctionsByName --> |"indexes by"| Name["function name"]
```

Sources: [include/recompiler/context.h:213-231]()

This organization allows the system to quickly:
- Find all functions in a particular section
- Look up functions by their VRAM address
- Find functions by name

These lookups are essential during instruction analysis and code generation, enabling efficient resolution of function references and jumps.

## Context in the Recompilation Workflow

The Context class plays a central role in the N64Recomp system's overall workflow:

```mermaid
flowchart LR
    Input["Input File
    (ELF/Symbol File)"]
    
    Context["Context
    - Sections
    - Functions
    - Symbols"]
    
    Analysis["Instruction Analysis
    - Control Flow
    - Register Usage"]
    
    Generator["Code Generator
    - C Code
    - JIT Code"]
    
    Output["Output
    - C Source
    - Binary Symbols"]
    
    Input --> |"loads"| Context
    Context --> |"provides data to"| Analysis
    Analysis --> |"informs"| Generator
    Context --> |"provides symbols to"| Generator
    Generator --> |"produces"| Output
    Context --> |"serializes to"| Output
```

Sources: [include/recompiler/context.h:571-574]()

The Context provides all the necessary information for analyzing functions, resolving symbols, and generating code. Its comprehensive organization of code entities ensures that the recompilation process can accurately transform N64 code while preserving the relationships between different components.

---

# Page: Input Processing

# Input Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/elf.cpp](src/elf.cpp)
- [src/main.cpp](src/main.cpp)
- [src/symbol_lists.cpp](src/symbol_lists.cpp)

</details>



This page documents how the N64Recomp system processes various input files to prepare them for recompilation. Input processing is a critical first step in the recompilation pipeline, responsible for parsing different file formats, extracting code and data sections, and building the internal representation used throughout the recompilation process.

For information about the configuration options that control input processing, see [Configuration System](#3.1).

## Input Types Overview

N64Recomp supports multiple input formats, each serving different purposes:

| Input Type | Description | Primary Use Case |
|------------|-------------|------------------|
| ELF Files | Object files that contain compiled N64 code with symbols, sections, and relocations | Primary source for recompilation from source code |
| Symbol Files | Custom format with function and section definitions | Used with existing ROMs without source code |
| ROM Files | N64 ROM images (.z64, .n64, .v64) | Used alongside symbol files when no source is available |
| Reference Symbol Files | Symbol files from the original game | Used for mod development to identify and patch functions |

These different input types allow N64Recomp to handle both source-based recompilation and ROM-based recompilation scenarios.

Sources: [src/main.cpp:315-448]()

## Input Processing Workflow

```mermaid
flowchart TD
    Start["Start Recompilation"]
    ConfigLoad["Load Configuration File"]
    InputCheck["Check Input Type"]
    
    ELFPath["ELF File Path Present?"]
    SymPath["Symbol File Path Present?"]

    ReadELF["Read ELF File
    - Parse sections
    - Extract symbols
    - Process relocations"]
    
    ReadSym["Read Symbol File"]
    ReadROM["Read ROM File"]

    ManualFuncs["Add Manual Functions"]
    ApplyConfig["Apply Configuration
    - Mark stubbed functions
    - Mark ignored functions
    - Rename functions
    - Apply instruction patches"]

    Context["Create Context Object"]
    
    Start --> ConfigLoad
    ConfigLoad --> InputCheck
    InputCheck --> ELFPath
    
    ELFPath -->|Yes| ReadELF
    ELFPath -->|No| SymPath
    
    SymPath -->|Yes| ReadSym
    SymPath -->|No| Error["Error: No input file specified"]
    
    ReadSym --> ReadROM
    ReadROM --> Context
    
    ReadELF --> ManualFuncs
    ManualFuncs --> ApplyConfig
    
    ReadROM --> ApplyConfig
    
    ApplyConfig --> RecompileStart["Begin Recompilation"]
```

The workflow shows how N64Recomp processes input files based on configuration settings, building a unified context regardless of input type.

Sources: [src/main.cpp:269-448]()

## Context Building

The central data structure in N64Recomp is the `Context`, which holds all information extracted from input files:

```mermaid
classDiagram
    class Context {
        +vector~Section~ sections
        +vector~Function~ functions
        +map~string, size_t~ functions_by_name
        +map~uint32_t, vector~size_t~~ functions_by_vram
        +vector~vector~size_t~~ section_functions
        +vector~uint8_t~ rom
        +from_elf_file()
        +from_symbol_file()
        +import_reference_context()
    }
    
    class Section {
        +string name
        +uint32_t ram_addr
        +uint32_t rom_addr
        +uint32_t size
        +vector~Reloc~ relocs
        +uint16_t bss_section_index
        +uint32_t bss_size
        +bool relocatable
        +bool executable
        +bool has_mips32_relocs
    }
    
    class Function {
        +string name
        +uint32_t vram
        +uint32_t rom
        +vector~uint32_t~ words
        +uint16_t section_index
        +bool ignored
        +bool stubbed
        +bool reimplemented
        +map~size_t, string~ function_hooks
    }
    
    class Reloc {
        +uint32_t address
        +uint32_t symbol_index
        +uint32_t target_section_offset
        +uint16_t target_section
        +RelocType type
        +bool reference_symbol
    }
    
    Context "1" *-- "many" Section
    Context "1" *-- "many" Function
    Section "1" *-- "many" Reloc
```

This data structure represents the complete knowledge about the N64 binary being processed, containing all sections, functions, symbols, and their relationships.

Sources: [src/main.cpp:12-14](), [src/elf.cpp:9-193]()

## ELF File Processing

ELF (Executable and Linkable Format) files are the primary input source when recompiling from source code. The ELF processing involves several steps:

1. Loading the ELF file and verifying it's a 32-bit MIPS big-endian ELF
2. Reading all sections (code, data, bss, etc.)
3. Processing the symbol table to extract functions and data symbols
4. Handling relocations (R_MIPS_HI16, R_MIPS_LO16, R_MIPS_26, etc.)
5. Building the ROM image by copying section data

### ELF Section Processing

```mermaid
flowchart TD
    LoadELF["Load ELF File"]
    VerifyHeader["Verify ELF Header
    - 32-bit MIPS
    - Big Endian"]
    
    FindSegments["Find Load Segments"]
    ScanSections["Scan Sections for:
    - Executable code
    - Data
    - BSS
    - Relocations"]
    
    BuildROM["Build ROM Image
    - Copy section data
    - Calculate addresses"]
    
    ProcessSymbols["Process Symbol Table
    - Functions
    - Data symbols"]
    
    ProcessRelocs["Process Relocations
    - R_MIPS_HI16/LO16 pairs
    - R_MIPS_26 (jump targets)
    - R_MIPS_32 (data references)"]
    
    UpdateContext["Update Context with
    - Sections
    - Functions
    - Relocations"]
    
    LoadELF --> VerifyHeader
    VerifyHeader --> FindSegments
    FindSegments --> ScanSections
    ScanSections --> BuildROM
    BuildROM --> ProcessSymbols
    ProcessSymbols --> ProcessRelocs
    ProcessRelocs --> UpdateContext
```

This diagram illustrates the process of extracting information from an ELF file to build the context needed for recompilation.

Sources: [src/elf.cpp:198-608](), [src/elf.cpp:619-651]()

### Relocation Processing

One of the most complex aspects of ELF processing is handling relocations, which specify how to adjust addresses when code is loaded at a different base address:

| Relocation Type | Description | Handling |
|-----------------|-------------|----------|
| R_MIPS_HI16 | High 16 bits of 32-bit address | Paired with LO16, adjusted after calculating full address |
| R_MIPS_LO16 | Low 16 bits of 32-bit address | Paired with HI16, uses sign-extended immediate |
| R_MIPS_26 | 26-bit jump target | Adjusted relative to section base |
| R_MIPS_32 | 32-bit absolute address | Direct relocation |
| R_MIPS_NONE | No relocation | Used for disabled relocations |

N64Recomp pays special attention to HI16/LO16 pairs since they work together to reference 32-bit addresses in MIPS code.

Sources: [src/elf.cpp:367-604]()

## Symbol File Processing

For ROM-based recompilation where source code is unavailable, N64Recomp uses custom symbol files along with the actual ROM:

1. Read the ROM file to access the raw binary data
2. Load the symbol file which defines:
   - Sections (address ranges in the ROM)
   - Functions (name, address, size)
   - Data symbols
3. Apply special handling for renamed, reimplemented, or ignored functions
4. Create a context with the parsed information

```mermaid
flowchart TD
    ReadROM["Read ROM File"]
    ReadSymbols["Read Symbol File"]
    
    BuildSections["Build Sections"]
    BuildFunctions["Extract Functions"]
    
    HandleReimpl["Handle Special Functions
    - Renamed (_recomp suffix)
    - Reimplemented
    - Ignored"]
    
    BuildContext["Build Context"]
    
    ReadROM --> BuildContext
    ReadSymbols --> BuildSections
    BuildSections --> BuildFunctions
    BuildFunctions --> HandleReimpl
    HandleReimpl --> BuildContext
```

Symbol files provide a way to define the structure of an existing ROM without having the original source code.

Sources: [src/main.cpp:386-446]()

## Function and Symbol Management

After loading from either ELF or symbol files, N64Recomp applies several transformations to the functions:

### Special Function Handling

The system maintains lists of functions that need special handling:

1. **Reimplemented Functions**: Functions that are implemented natively in the runtime environment
2. **Ignored Functions**: Functions that should not be recompiled
3. **Renamed Functions**: Functions that need to be renamed (usually with _recomp suffix)

These lists are defined in the source code and can be extended via configuration.

Sources: [src/symbol_lists.cpp:3-660](), [src/main.cpp:472-510]()

### Manual Functions and Patches

N64Recomp supports adding manual function definitions and applying instruction patches:

1. **Manual Functions**: Functions explicitly added to the context that aren't in the input file
2. **Instruction Patches**: Single-instruction modifications applied to specific addresses
3. **Function Hooks**: Text inserted at specific points in a function's recompiled code

```mermaid
flowchart TD
    LoadContext["Loaded Context"]
    
    AddManual["Add Manual Functions
    from Configuration"]
    
    ApplyStubs["Apply Function Stubbing"]
    ApplyIgnore["Mark Ignored Functions"]
    ApplyRename["Rename Functions"]
    
    ApplyPatches["Apply Instruction Patches"]
    ApplyHooks["Apply Function Hooks"]
    
    FinalContext["Final Processed Context"]
    
    LoadContext --> AddManual
    AddManual --> ApplyStubs
    ApplyStubs --> ApplyIgnore
    ApplyIgnore --> ApplyRename
    ApplyRename --> ApplyPatches
    ApplyPatches --> ApplyHooks
    ApplyHooks --> FinalContext
```

This functionality allows for precise control over the recompilation process, enabling users to fix bugs or modify behavior of the original code.

Sources: [src/main.cpp:16-73](), [src/main.cpp:515-571]()

## Reference Symbol Handling

For modding purposes, N64Recomp supports reference symbol files:

1. **Function Reference Symbols**: Define functions from the original game
2. **Data Reference Symbols**: Define data structures from the original game
3. **Import Reference Context**: Merge reference symbols with the main context

Reference symbols allow mods to patch specific functions in the original game without needing to rebuild everything.

```mermaid
flowchart TD
    LoadConfig["Load Configuration"]
    
    CheckRefSym["Check for Reference Symbol Files"]
    
    LoadFuncRef["Load Function Reference Symbols"]
    LoadDataRef["Load Data Reference Symbols"]
    
    ImportRef["Import Reference Context"]
    
    ResolveRefs["Resolve References
    - Map Mod Functions to Original
    - Handle Cross-Module Relocations"]
    
    CheckRefSym -->|"Present"| LoadFuncRef
    CheckRefSym -->|"Not Present"| BuildMain["Build Main Context Only"]
    
    LoadFuncRef --> LoadDataRef
    LoadDataRef --> ImportRef
    ImportRef --> ResolveRefs
    ResolveRefs --> Continue["Continue Recompilation"]
```

Reference symbols are crucial for the modding workflow, allowing patches to target specific parts of the original game.

Sources: [src/main.cpp:324-345]()

## Context Dumping

For debugging and analysis purposes, N64Recomp can dump the processed context to TOML files:

1. Functions and sections are written to a function context file
2. Data symbols are written to a data context file
3. Relocations are also included in the dumped files

This functionality helps in understanding the structure of the binary and verifying that input processing worked correctly.

Sources: [src/main.cpp:160-251]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)

</details>



The N64Recomp Configuration System provides a flexible and robust mechanism for controlling the recompilation process. It uses TOML (Tom's Obvious, Minimal Language) format files to specify various aspects of the recompilation, including input/output paths, compilation options, function behaviors, and code modifications. This document explains how the configuration system works and the available configuration options.

## Overview

The configuration system is centered around the `N64Recomp::Config` class, which loads and stores all configuration options from a TOML file. The system supports a wide range of configuration options that affect various aspects of the recompilation process, from basic input/output file paths to complex function patches and hooks.

```mermaid
graph TD
    subgraph "Configuration System"
        TOML["TOML Config File"]
        ConfigParser["Config Parser
        (config.cpp)"]
        ConfigClass["N64Recomp::Config Class"]
        
        TOML --> ConfigParser
        ConfigParser --> ConfigClass
    end
    
    subgraph "Core Recompilation Engine"
        Context["N64Recomp::Context"]
        RecompEngine["Recompilation Engine"]
        
        ConfigClass --> Context
        ConfigClass --> RecompEngine
    end
    
    subgraph "Input Processing"
        ELF["ELF Parser"]
        SymbolFile["Symbol File Parser"]
        
        ConfigClass --> ELF
        ConfigClass --> SymbolFile
    end
    
    subgraph "Code Generation"
        CGen["C Code Generator"]
        JITGen["JIT Code Generator"]
        
        ConfigClass --> CGen
        ConfigClass --> JITGen
    end
```

**Configuration Flow Diagram**

Sources: [src/config.cpp:248-471]()

## Configuration File Format

The configuration file uses TOML format, which is designed to be easy to read and write. The configuration is organized into sections, each containing related settings.

### Basic Structure

```
[input]
# Input/output file paths and basic configuration
elf_path = "path/to/elf_file"
symbols_file_path = "path/to/symbols_file"
output_func_path = "path/to/output"
# ... more settings

[patches]
# Functions to stub out
stubs = ["func1", "func2"]
# Functions to ignore
ignored = ["func3", "func4"]
# Instruction patches
[[patches.instruction]]
func = "functionName"
vram = 0x80123456
value = 0x12345678
```

Sources: [src/config.cpp:248-471]()

## Configuration Class

The `N64Recomp::Config` class is defined in `config.h` and implemented in `config.cpp`. It parses the TOML configuration file and provides access to all configuration options.

```mermaid
classDiagram
    class Config {
        +int32_t entrypoint
        +int32_t functions_per_output_file
        +bool has_entrypoint
        +bool uses_mips3_float_mode
        +bool single_file_output
        +bool use_absolute_symbols
        +bool unpaired_lo16_warnings
        +bool trace_mode
        +bool allow_exports
        +bool strict_patch_mode
        +std::filesystem::path elf_path
        +std::filesystem::path symbols_file_path
        +std::filesystem::path func_reference_syms_file_path
        +std::vector<std::filesystem::path> data_reference_syms_file_paths
        +std::filesystem::path rom_file_path
        +std::filesystem::path output_func_path
        +std::filesystem::path relocatable_sections_path
        +std::vector<std::string> stubbed_funcs
        +std::vector<std::string> ignored_funcs
        +std::vector<std::string> renamed_funcs
        +std::vector<InstructionPatch> instruction_patches
        +std::vector<FunctionTextHook> function_hooks
        +std::vector<FunctionSize> manual_func_sizes
        +std::vector<ManualFunction> manual_functions
        +std::string bss_section_suffix
        +std::string recomp_include
        +Config(const char* path)
        +bool good()
    }

    class InstructionPatch {
        +std::string func_name
        +int32_t vram
        +uint32_t value
    }

    class FunctionTextHook {
        +std::string func_name
        +int32_t before_vram
        +std::string text
    }

    class FunctionSize {
        +std::string func_name
        +uint32_t size_bytes
    }

    class ManualFunction {
        +std::string func_name
        +std::string section_name
        +uint32_t vram
        +uint32_t size
    }

    Config --> "*" InstructionPatch : contains
    Config --> "*" FunctionTextHook : contains
    Config --> "*" FunctionSize : contains
    Config --> "*" ManualFunction : contains
```

**Configuration Class Structure**

Sources: [src/config.h:8-71]()

## Key Configuration Options

The configuration system supports numerous options organized into logical categories:

### Input/Output Options

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `elf_path` | Path | Path to input ELF file | Required if using ELF input |
| `symbols_file_path` | Path | Path to symbols file | Required if using symbols input |
| `rom_file_path` | Path | Path to ROM file | Optional |
| `output_func_path` | Path | Output path for recompiled functions | Required |
| `relocatable_sections_path` | Path | Path for relocatable sections info | Empty (disabled) |
| `output_binary_path` | Path | Path for output binary | Empty (disabled) |

Sources: [src/config.cpp:258-288](), [src/config.cpp:354-360]()

### Compilation Options

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `entrypoint` | uint32_t | Program entrypoint address | Optional |
| `functions_per_output_file` | int32_t | Number of functions per output file | 50 |
| `single_file_output` | bool | Output all functions to a single file | false |
| `uses_mips3_float_mode` | bool | Use MIPS3 floating-point mode | false |
| `trace_mode` | bool | Enable trace mode | false |
| `allow_exports` | bool | Allow exported symbol data | false |
| `strict_patch_mode` | bool | Enable strict patch mode | false (true if using reference symbols) |

Sources: [src/config.cpp:260-274](), [src/config.cpp:307-327](), [src/config.cpp:379-388](), [src/config.cpp:412-462]()

### Function Handling Options

| Option | Type | Description |
|--------|------|-------------|
| `stubbed_funcs` | string[] | Functions to be stubbed out |
| `ignored_funcs` | string[] | Functions to be ignored during recompilation |
| `renamed_funcs` | string[] | Functions to be renamed |
| `manual_funcs` | object[] | Manually defined functions |
| `function_sizes` | object[] | Manually specified function sizes |

Sources: [src/config.cpp:58-128](), [src/config.cpp:130-158](), [src/config.cpp:340-351]()

## Instruction and Function Patching

The configuration system supports various ways to modify the recompilation output:

### Instruction Patches

Instruction patches allow modifying specific instructions in a function:

```toml
[[patches.instruction]]
func = "functionName"
vram = 0x80123456  # VRAM address of the instruction
value = 0x12345678  # New value for the instruction
```

The system validates that the instruction address is word-aligned (multiple of 4).

Sources: [src/config.cpp:160-202]()

### Function Text Hooks

Function text hooks allow inserting custom C code at specific points in a function:

```toml
[[patches.hook]]
func = "functionName"
before_vram = 0x80123456  # Optional: VRAM address to insert before
text = "// Custom C code here"
```

If `before_vram` is provided, the system validates that it's word-aligned.

Sources: [src/config.cpp:204-246]()

## Symbol File Integration

The configuration system also handles symbol files, which define functions, sections, and relocations:

```mermaid
flowchart TD
    subgraph "Config Loading"
        ConfigFile["TOML Config File"] --> |"Parse"| Config["N64Recomp::Config"]
    end
    
    subgraph "Symbol Loading"
        SymbolFile["Symbol File (TOML)"] --> |"Parse"| ContextCreation["Create N64Recomp::Context"]
        RefSymFile["Reference Symbol File"] --> |"Parse"| RefSymbols["Reference Symbols"]
        DataSymFile["Data Symbol File"] --> |"Parse"| DataSymbols["Data Reference Symbols"]
        
        RefSymbols --> ContextCreation
        DataSymbols --> ContextCreation
    end
    
    Config --> |"Configure"| ContextCreation
    
    ContextCreation --> Functions["Functions"]
    ContextCreation --> Sections["Sections"]
    ContextCreation --> Relocations["Relocations"]
```

**Symbol Integration Flow**

Sources: [src/config.cpp:492-647](), [src/config.cpp:649-672](), [src/config.cpp:675-778]()

### Symbol File Format

Symbol files use TOML format to define sections and functions:

```toml
[[section]]
name = "sectionName"
rom = 0x12345678  # ROM address
vram = 0x80123456 # VRAM address
size = 0x1000     # Section size

[[section.functions]]
name = "functionName"
vram = 0x80123456 # Function VRAM address
size = 0x100      # Function size
```

Sources: [src/config.cpp:492-647]()

### Reference Symbols

The system supports importing reference symbols from another context, which is useful for patching ROMs:

```toml
[input]
func_reference_syms_file = "path/to/reference_symbols.toml"
data_reference_syms_files = ["path/to/data_symbols1.toml", "path/to/data_symbols2.toml"]
```

Sources: [src/config.cpp:424-443](), [src/config.cpp:649-672](), [src/config.cpp:675-778]()

## Helper Functions

The configuration system includes several helper functions to extract specific data from the TOML file:

| Function | Purpose |
|----------|---------|
| `get_manual_funcs` | Extract manually defined functions |
| `get_data_syms_paths` | Extract paths to data symbol files |
| `get_stubbed_funcs` | Extract functions to be stubbed out |
| `get_ignored_funcs` | Extract functions to be ignored |
| `get_renamed_funcs` | Extract functions to be renamed |
| `get_func_sizes` | Extract function sizes |
| `get_instruction_patches` | Extract instruction patches |
| `get_function_hooks` | Extract function text hooks |

Sources: [src/config.cpp:15-246]()

## Error Handling

The configuration system includes robust error handling:

1. The constructor sets `bad` to true initially and only sets it to false if parsing completes without errors
2. The `good()` method returns whether parsing was successful
3. The system throws `toml::parse_error` exceptions for invalid configurations
4. Error messages include the location and description of the error

For example, when validating function sizes:

```cpp
if (func_size.value() & (4 - 1)) {
    // It's not, so throw an error (and make it look like a normal toml one).
    throw toml::parse_error("Function size is not divisible by 4", el.source());
}
```

Sources: [src/config.cpp:142-145](), [src/config.cpp:248-471]()

## Integration with Context System

The configuration is used by the `N64Recomp::Context` class to load symbol files and build the recompilation context:

```cpp
bool N64Recomp::Context::from_symbol_file(const std::filesystem::path& symbol_file_path, std::vector<uint8_t>&& rom, N64Recomp::Context& out, bool with_relocs) {
    // Parse symbol file and build context
}
```

The context system uses the configuration to determine how to process the input files and generate the output.

Sources: [src/config.cpp:492-647]()

## Example Configuration

Here's an example of a basic configuration file:

```toml
[input]
elf_path = "game.elf"
output_func_path = "output/"
single_file_output = false
functions_per_output_file = 100
trace_mode = true

[patches]
stubs = ["debug_print", "debug_assert"]
ignored = ["unused_function"]

[[patches.instruction]]
func = "player_update"
vram = 0x80245678
value = 0x03E00008  # jr $ra (return)

[[patches.hook]]
func = "game_init"
text = "// Initialize custom variables\ngame_state.custom_value = 0;"
```

Sources: [src/config.cpp:248-471]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cgenerator.cpp](src/cgenerator.cpp)

</details>



This document describes the code generation system in N64Recomp, which transforms analyzed MIPS instructions into executable output formats. The N64Recomp system supports multiple output targets, with C code generation being the primary focus, while also offering just-in-time compilation capabilities through the LiveGenerator. For information about the runtime environment needed to execute the generated code, see [Runtime Environment](#4.2).

## Overview of the Code Generation System

The N64Recomp code generation system takes the internal representation of analyzed N64 instructions and transforms them into executable code. This process involves translating MIPS registers, operations, and control flow structures into the target language or format.

```mermaid
flowchart TD
    subgraph "Input"
        AnalyzedCode["Analyzed N64 Code
        - Functions
        - Instruction Operations
        - Control Flow"]
    end

    subgraph "Code Generation System"
        Generator["Generator Interface
        (Abstract Generator Class)"]
        CGen["CGenerator
        (C Code Generation)"]
        LiveGen["LiveGenerator
        (JIT Code Generation)"]
        Generator --> CGen
        Generator --> LiveGen
    end

    subgraph "Output"
        CCode["C Source Files"]
        NativeCode["Native Executable Code"]
    end

    AnalyzedCode --> Generator
    CGen --> CCode
    LiveGen --> NativeCode
```

Sources: [src/cgenerator.cpp:7-8]()

## Generator Architecture

The code generation system is built around an abstract `Generator` interface that defines the operations needed to emit code for different instruction types. Concrete implementations like `CGenerator` and `LiveGenerator` provide platform-specific implementations.

```mermaid
classDiagram
    class Generator {
        <<interface>>
        +process_binary_op(BinaryOp, InstructionContext)
        +process_unary_op(UnaryOp, InstructionContext)
        +process_store_op(StoreOp, InstructionContext)
        +emit_function_start(string, size_t)
        +emit_function_end()
        +emit_goto(string)
        +emit_function_call(Context, size_t)
        +emit_return(Context, size_t)
    }
    
    class CGenerator {
        -std::ofstream output_file
        +emit_function_start(string, size_t)
        +emit_function_end()
        +emit_goto(string)
        +emit_function_call(Context, size_t)
        +emit_return(Context, size_t)
        +process_binary_op(BinaryOp, InstructionContext)
        +process_unary_op(UnaryOp, InstructionContext)
        +process_store_op(StoreOp, InstructionContext)
    }
    
    class LiveGenerator {
        -sljit_compiler* compiler
        +LiveGeneratorOutput finish()
        +process_binary_op(BinaryOp, InstructionContext)
        +process_unary_op(UnaryOp, InstructionContext)
        +process_store_op(StoreOp, InstructionContext)
    }
    
    Generator <|-- CGenerator
    Generator <|-- LiveGenerator
```

Sources: [src/cgenerator.cpp:395-660]()

## C Code Generation

The `CGenerator` class is responsible for generating C code from the analyzed N64 instructions. It implements the `Generator` interface and provides methods to emit C code for various N64 operations.

### Operation Translation

The system translates N64 operations into C equivalents using a combination of function calls and operators:

#### Binary Operations

Binary operations handle arithmetic, logical, and comparison operations between two operands. The system uses a mapping table (`c_op_fields`) to determine whether each operation should be expressed as a function call or with an infix operator.

```mermaid
flowchart TD
    BinOp["Binary Operation
    (e.g., ADD, SUB, OR)"]
    
    subgraph "Operation Mapping"
        OpMap["BinaryOpType to Operation Mapping"]
        FuncString["Function String
        (e.g., 'ADD32', 'MEM_W')"]
        InfixString["Infix String
        (e.g., '+', '==', '&')"]
        OpMap --> FuncString
        OpMap --> InfixString
    end
    
    subgraph "Operand Translation"
        OpA["Operand A
        (e.g., Rs, Rt, Imm)"]
        OpB["Operand B
        (e.g., Rt, Imm)"]
        StrA["String Representation A"]
        StrB["String Representation B"]
        OpA --> StrA
        OpB --> StrB
    end
    
    BinOp --> OpMap
    BinOp --> OpA
    BinOp --> OpB
    
    FuncString --> |"If function"| FuncCall["Function call: FUNC(A, B)"]
    InfixString --> |"If infix"| InfixExpr["Infix expression: A OP B"]
    
    FuncCall --> CExpr["C Expression"]
    InfixExpr --> CExpr
    
    StrA --> FuncCall
    StrA --> InfixExpr
    StrB --> FuncCall
    StrB --> InfixExpr
```

Sources: [src/cgenerator.cpp:11-79](), [src/cgenerator.cpp:344-393](), [src/cgenerator.cpp:565-573]()

Example binary operation mappings:

| Operation Type | Function String | Infix String | Example Output |
|----------------|----------------|--------------|----------------|
| Add64          |                | +            | `a + b`        |
| Sub32          | SUB32          |              | `SUB32(a, b)`  |
| And64          |                | &            | `a & b`        |
| LW             | MEM_W          |              | `MEM_W(a, b)`  |
| Equal          |                | ==           | `a == b`       |

Sources: [src/cgenerator.cpp:25-71]()

#### Unary Operations

Unary operations transform a single operand and include type conversions, arithmetic negation, and bit manipulations. The system defines various unary operation types that are applied during operand string generation.

```mermaid
flowchart LR
    UnaryOp["Unary Operation
    (e.g., ToS32, NegateFloat)"]
    
    Operand["Operand
    (e.g., Rd, Rs)"]
    
    OpStr["Operand String
    (e.g., 'ctx->r4')"]
    
    UnaryTrans["Apply Unary Transformation
    (e.g., 'S32(ctx->r4)', '-ctx->f2.fl')"]
    
    Operand --> OpStr
    UnaryOp --> UnaryTrans
    OpStr --> UnaryTrans
    
    UnaryTrans --> FinalStr["Final String"]
```

Sources: [src/cgenerator.cpp:126-342](), [src/cgenerator.cpp:574-583]()

Example unary operations:

| Operation Type | Example Output           |
|----------------|--------------------------|
| ToS32          | `S32(ctx->r4)`           |
| NegateFloat    | `-ctx->f2.fl`            |
| AbsFloat       | `fabsf(ctx->f2.fl)`      |
| ConvertSFromD  | `CVT_S_D(ctx->f4.d)`     |

Sources: [src/cgenerator.cpp:217-341]()

#### Store Operations

Store operations write data to memory. These are handled by the `process_store_op` method, which generates appropriate memory access syntax based on the store type.

```mermaid
flowchart TD
    StoreOp["Store Operation
    (e.g., SW, SH, SD)"]
    
    BaseReg["Base Register"]
    Offset["Immediate Offset"]
    Value["Value to Store"]
    
    StoreType{"Store Type"}
    
    StoreType -->|"SD, SDL, SDR"| FuncSyntax["Function Syntax"]
    StoreType -->|"SW, SH, SB"| AssignSyntax["Assignment Syntax"]
    StoreType -->|"Special"| RdramSyntax["Function with RDRAM"]
    
    FuncSyntax --> Output1["SD(value, offset, base)"]
    AssignSyntax --> Output2["MEM_W(offset, base) = value"]
    RdramSyntax --> Output3["do_swl(rdram, offset, base, value)"]
    
    BaseReg --> StoreType
    Offset --> StoreType
    Value --> StoreType
```

Sources: [src/cgenerator.cpp:585-660]()

Example store operations:

| Store Type | Example Output                         |
|------------|----------------------------------------|
| SD         | `SD(ctx->r5, 16, ctx->r29)`            |
| SW         | `MEM_W(4, ctx->r2) = ctx->r4`          |
| SWL        | `do_swl(rdram, 0, ctx->r2, ctx->r4)`   |

Sources: [src/cgenerator.cpp:604-659]()

### Register Representation

The system translates N64 registers into their C code representation through helper functions:

| Register Type | Function           | Example Output   |
|---------------|-------------------|------------------|
| General Purpose | `gpr_to_string`  | `ctx->r4`        |
| Floating Point (float) | `fpr_to_string` | `ctx->f6.fl`     |
| Floating Point (double) | `fpr_double_to_string` | `ctx->f4.d`      |

Sources: [src/cgenerator.cpp:81-107]()

### Control Flow Generation

#### Function Generation

Functions are emitted with appropriate declarations and context setup:

```c
RECOMP_FUNC void function_name(uint8_t* rdram, recomp_context* ctx) {
    uint64_t hi = 0, lo = 0, result = 0;
    int c1cs = 0;
    // Function body
}
```

Sources: [src/cgenerator.cpp:395-407]()

#### Branches and Jumps

Conditional branches are implemented using if statements and goto statements:

```mermaid
flowchart TD
    Branch["Branch Instruction
    (e.g., BEQ, BNE)"]
    
    Condition["Condition Expression
    (e.g., ctx->r4 == 0)"]
    
    IfStmt["if (condition) {
        goto target;
    }"]
    
    GotoStmt["goto target;"]
    
    Branch --> Condition
    Condition --> IfStmt
    Branch -->|"Unconditional"| GotoStmt
```

Sources: [src/cgenerator.cpp:431-456]()

#### Switch Statements for Jump Tables

Jump tables are implemented using switch statements:

```c
switch (jr_addend_XXXXXXXX >> 2) {
    case 0: goto label_0; break;
    case 1: goto label_1; break;
    // ...
    default: switch_error(__func__, 0xXXXXXXXX, 0xXXXXXXXX);
}
```

Sources: [src/cgenerator.cpp:463-478]()

### Special Operations

The C generator also handles special operations that don't fit into the regular operation categories:

1. System calls: `recomp_syscall_handler(rdram, ctx, 0xXXXXXXXX)`
2. Break instructions: `do_break(0xXXXXXXXX)`
3. Function calls: `function_name(rdram, ctx)`
4. Mult/div operations: Special handling for multiply/divide operations that affect HI/LO registers

Sources: [src/cgenerator.cpp:512-547]()

## Relocation and Reference Handling

The system handles relocations (sections of code that need to be adjusted based on load addresses) by generating appropriate macro invocations in the output code:

```mermaid
flowchart TD
    Reloc["Relocation in Instruction"]
    
    RelocType{"Relocation Type"}
    
    RelocType -->|"R_MIPS_HI16"| HI16["RELOC_HI16(section, offset)"]
    RelocType -->|"R_MIPS_LO16"| LO16["RELOC_LO16(section, offset)"]
    
    RefTag{"Reference Tag?"}
    
    RefTag -->|"Yes"| RefPrefix["Add REF_ prefix"]
    RefTag -->|"No"| NoPrefix["No prefix"]
    
    RefPrefix --> FinalHI["REF_RELOC_HI16(section, offset)"]
    RefPrefix --> FinalLO["REF_RELOC_LO16(section, offset)"]
    
    NoPrefix --> RegHI["RELOC_HI16(section, offset)"]
    NoPrefix --> RegLO["RELOC_LO16(section, offset)"]
```

Sources: [src/cgenerator.cpp:109-124]()

## Summary

The code generation system in N64Recomp provides a flexible architecture for translating analyzed N64 instructions into different output formats. The primary output format is C code, implemented by the `CGenerator` class, which handles register translation, operation mapping, and control flow generation. The system is designed with a clean separation between the abstract generator interface and concrete implementations, allowing for future expansion to additional output formats.

---

# Page: Live Recompilation

# Live Recompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LiveRecomp/live_generator.cpp](LiveRecomp/live_generator.cpp)
- [include/recompiler/live_recompiler.h](include/recompiler/live_recompiler.h)

</details>



This document explains the Live Recompilation system in N64Recomp, which dynamically generates executable native code directly from N64 MIPS instructions using the SLJIT library. Unlike static recompilation (which produces C code requiring additional compilation), live recompilation creates machine code that can be immediately executed, enabling faster development cycles and runtime code generation capabilities.

## System Architecture

The Live Recompilation system consists of several key components that work together to translate N64 instructions into native executable code:

```mermaid
classDiagram
    class LiveGenerator {
        -sljit_compiler* compiler
        -LiveGeneratorInputs inputs
        -LiveGeneratorContext* context
        -bool errored
        +process_binary_op()
        +process_unary_op()
        +process_store_op()
        +emit_function_start()
        +emit_function_end()
        +finish()
    }
    
    class Generator {
        <<interface>>
        +process_binary_op()
        +process_unary_op()
        +process_store_op()
        +emit_function_start()
        +emit_function_end()
    }
    
    class LiveGeneratorOutput {
        +void* code
        +vector<recomp_func_t*> functions
        +vector<unique_ptr<void*[]>> jump_tables
        +set_reference_symbol_jump()
        +populate_import_symbol_jumps()
    }
    
    class LiveGeneratorContext {
        +unordered_map<string, sljit_label*> labels
        +vector<sljit_label*> func_labels
        +vector<InnerCall> inner_calls
        +vector<unique_ptr<void*[]>> pending_jump_tables
    }
    
    class LiveGeneratorInputs {
        +function_pointer get_function
        +function_pointer syscall_handler
        +function_pointer cop0_status_read
        +int32_t* reference_section_addresses
        +unordered_map<size_t, size_t> entry_func_hooks
    }
    
    class ShimFunction {
        -void* code
        -recomp_func_t* func
        +get_func()
    }
    
    Generator <|-- LiveGenerator : implements
    LiveGenerator ..> LiveGeneratorOutput : creates
    LiveGenerator *-- LiveGeneratorContext : contains
    LiveGenerator o-- LiveGeneratorInputs : uses
    LiveGenerator --> ShimFunction : can create
```

Key components:

1. **LiveGenerator**: Core class that implements the Generator interface and uses SLJIT to emit native instructions
2. **LiveGeneratorOutput**: Contains the compiled code, function pointers, and jump tables
3. **LiveGeneratorInputs**: Provides callback functions and configuration needed for recompilation
4. **LiveGeneratorContext**: Maintains internal state during compilation, including labels and jumps
5. **ShimFunction**: Helper class that creates lightweight wrapper functions

Sources: [include/recompiler/live_recompiler.h:90-143](), [LiveRecomp/live_generator.cpp:73-85]()

## Recompilation Process

The Live Recompilation process follows a structured workflow to transform N64 MIPS instructions into executable native code:

```mermaid
flowchart TD
    A["Initialize with live_recompiler_init()"] --> B["Create LiveGenerator with inputs"]
    B --> C["Process N64 MIPS Instructions"]
    C --> D1["Binary Operations\nprocess_binary_op()"]
    C --> D2["Unary Operations\nprocess_unary_op()"]
    C --> D3["Store Operations\nprocess_store_op()"]
    C --> D4["Control Flow\nemit_* methods"]
    D1 & D2 & D3 & D4 --> E["Call LiveGenerator.finish()"]
    E --> F["Resolve jumps and references"]
    F --> G["Generate executable code"]
    G --> H["Return LiveGeneratorOutput"]
    H --> I["Execute via function pointers"]
```

1. **Initialization**:
   - Configure rabbitizer library settings
   - Create a LiveGenerator instance with appropriate inputs

2. **Instruction Processing**:
   - Process binary operations (add, subtract, compare, etc.)
   - Process unary operations (lui, negation, etc.)
   - Process store operations (sw, sb, sd, etc.)
   - Generate control flow (branches, jumps, function calls)

3. **Finalization**:
   - Resolve all jumps and references
   - Generate executable machine code
   - Create function pointers to entry points
   - Return a LiveGeneratorOutput object containing the recompiled code

4. **Execution**:
   - Call the function pointers with appropriate arguments

Sources: [LiveRecomp/live_generator.cpp:18-24](), [LiveRecomp/live_generator.cpp:87-200](), [LiveRecomp/live_generator.cpp:1901-1903]()

## Register and Memory Management

The live recompilation system uses a specific allocation strategy for SLJIT registers and manages memory access through a structured approach:

### Register Allocation

SLJIT registers are assigned specific roles to maintain consistency throughout the generated code:

```
Registers::rdram = SLJIT_S0        // Holds (rdram - rdram_offset)
Registers::ctx = SLJIT_S1          // Points to recomp_context
Registers::c1cs = SLJIT_S2         // COP1 control/status register
Registers::hi = SLJIT_S3           // HI register
Registers::lo = SLJIT_S4           // LO register
Registers::arithmetic_temp1-4      // Temporary calculation registers
```

### Memory Access Framework

Memory operations are handled through the RDRAM pointer with a specific offset:

```c
constexpr uint64_t rdram_offset = 0xFFFFFFFF80000000ULL;
```

This offset facilitates the translation between N64 virtual addresses and actual memory locations in the emulator.

### Register Access Functions

The system uses helper functions to get values from registers:

```c
void get_gpr_values(int gpr, sljit_sw& out, sljit_sw& outw)
bool get_operand_values(N64Recomp::Operand operand, const N64Recomp::InstructionContext& context, sljit_sw& out, sljit_sw& outw)
```

These functions handle special cases such as the zero register and translate between N64's register model and SLJIT's register model.

Sources: [LiveRecomp/live_generator.cpp:26-36](), [LiveRecomp/live_generator.cpp:16](), [LiveRecomp/live_generator.cpp:257-372]()

## Instruction Translation

The LiveGenerator translates different types of MIPS instructions into native code through specialized methods:

### Binary Operations

The `process_binary_op()` method handles binary operations like arithmetic, logic, and comparison:

```mermaid
flowchart TD
    A["process_binary_op()"] --> B["Check if output is $zero register"]
    B -->|"Yes"| C["Skip operation (optimization)"]
    B -->|"No"| D["Get operand values"]
    D --> E["Check for relocations"]
    E -->|"Has relocation"| F["Handle relocation"]
    E -->|"No relocation"| G["Continue processing"]
    F --> G
    G --> H{"Operation type"}
    
    H -->|"Arithmetic"| I1["Generate arithmetic instruction"]
    H -->|"Logical"| I2["Generate logical instruction"]
    H -->|"Comparison"| I3["Generate comparison instruction"]
    H -->|"Memory load"| I4["Generate load instruction"]
    
    I1 & I2 & I3 & I4 --> J["Emit SLJIT instruction(s)"]
```

Key features:
- Supports arithmetic operations (Add32, Add64, Sub32, Sub64)
- Handles logical operations (And64, Or64, Xor64, Nor64)
- Implements shifts (Sll32, Srl32, Sra32) with proper masking
- Manages comparison operations with sign sensitivity
- Processes memory loads with alignment handling
- Handles relocations for memory references

Sources: [LiveRecomp/live_generator.cpp:387-798]()

### Unary Operations

The `process_unary_op()` method handles single-operand instructions:

```c
void N64Recomp::LiveGenerator::process_unary_op(const UnaryOp& op, const InstructionContext& ctx)
```

Key operations:
- Load Upper Immediate (LUI)
- Floating-point operations (negate, absolute value, square root)
- Type conversions (integer/float, different precisions)
- Rounding operations (round, ceil, floor, truncate)

Sources: [LiveRecomp/live_generator.cpp:863-1124]()

### Store Operations

The `process_store_op()` method handles memory write operations:

```c
void N64Recomp::LiveGenerator::process_store_op(const StoreOp& op, const InstructionContext& ctx)
```

Key features:
- Handles various store types (SD, SW, SH, SB)
- Manages unaligned stores (SDL, SDR, SWL, SWR)
- Applies byte swapping for endianness
- Handles relocations for memory addresses

Sources: [LiveRecomp/live_generator.cpp:1126-1260]()

### Control Flow Operations

Several methods handle function boundaries, jumps, branches, and calls:

| Method | Purpose |
|--------|---------|
| `emit_function_start()` | Starts a function, sets up register context |
| `emit_function_end()` | Ends a function, resolves pending jumps |
| `emit_goto()` | Generates an unconditional jump |
| `emit_label()` | Creates a label as a jump target |
| `emit_branch_condition()` | Creates a conditional branch |
| `emit_switch()` | Generates a jump table for switch statements |
| `emit_function_call()` | Generates a call to another function |
| `emit_return()` | Generates function return code |

Sources: [LiveRecomp/live_generator.cpp:1263-1642]()

## Jump Tables and Switch Statements

The live recompilation system implements jump tables for efficient switch statement execution:

```mermaid
flowchart TD
    A["emit_switch()"] --> B["Create vector of jump target labels"]
    B --> C["Allocate jump table array"]
    C --> D["Load jump target register"]
    D --> E["Subtract jump table base address"]
    E --> F["Bounds check jump table index"]
    F -->|"Out of bounds"| G["Generate error jump"]
    F -->|"In bounds"| H["Calculate jump table entry address"]
    H --> I["Load and jump to target address"]
    G --> J["Call switch_error function"]
```

Key implementation details:
1. Jump tables are allocated during the compilation process
2. The code calculates the table index from the register value
3. Bounds checking prevents invalid memory accesses
4. Error handling reports incorrect jumps
5. During finalization, the table is populated with correct addresses

Sources: [LiveRecomp/live_generator.cpp:1539-1599](), [LiveRecomp/live_generator.cpp:109-146]()

## Relocation Handling

The system handles relocations to adjust addresses between different memory layouts:

```c
void N64Recomp::LiveGenerator::load_relocated_address(const InstructionContext& ctx, int reg)
```

Key relocation types:
- **HI16/LO16**: For 32-bit addresses split across two instructions
- **Section-relative**: For addresses relative to a section base
- **Reference symbol**: For addresses of symbols in other modules

Relocations are processed during code generation and may require runtime resolution when the actual addresses are only known at execution time.

Sources: [LiveRecomp/live_generator.cpp:849-861](), [LiveRecomp/live_generator.cpp:410-452](), [LiveRecomp/live_generator.cpp:883-910]()

## Error Handling

The LiveGenerator employs several mechanisms for error detection and handling:

1. **Error Tracking**: The `errored` flag is set when an error is detected
2. **Assertions**: Debug builds use assertions to verify expected conditions
3. **Switch Errors**: Out-of-bounds switch cases generate error handler code
4. **Validation**: Input operations and contexts are validated before processing

The `finish()` method checks the error state and returns an invalid output if errors occurred, preventing the execution of potentially incorrect code.

Sources: [LiveRecomp/live_generator.cpp:87-99](), [LiveRecomp/live_generator.cpp:1584-1586]()

## Integration with N64Recomp

The live recompilation system integrates with the rest of N64Recomp through specific interface points:

```mermaid
flowchart TD
    A["N64 ROM/ELF Analysis"] --> B["Context Creation"]
    B --> C["Function Analysis"]
    C --> D{"Recompilation Method"}
    
    D -->|"Static"| E1["Generate C Code\n(C Generator)"]
    D -->|"Live"| E2["Generate JIT Code\n(LiveGenerator)"]
    
    E2 --> F1["Process binary/unary/store ops"]
    F1 --> F2["Emit control flow structures"]
    F2 --> F3["LiveGenerator.finish()"]
    F3 --> F4["LiveGeneratorOutput"]
    
    F4 --> G1["Function Pointers"]
    G1 --> G2["Runtime Execution"]
    
    E1 --> H1["C Compiler"]
    H1 --> H2["Executable"]
    H2 --> G2
    
    G2 --> I["Callback Functions"]
    I --> J1["get_function()"]
    I --> J2["syscall_handler()"]
    I --> J3["cop0_status_read/write()"]
```

### Key Integration Points:

1. **Function Recompilation**: The `recompile_function_live()` function uses LiveGenerator to recompile a single function:

   ```c
   bool N64Recomp::recompile_function_live(
       LiveGenerator& generator, 
       const Context& context,
       size_t function_index, 
       std::ostream& output_file, 
       std::span<std::vector<uint32_t>> static_funcs_out, 
       bool tag_reference_relocs
   )
   ```

2. **Runtime Callbacks**: LiveGeneratorInputs provides function pointers for runtime operations:
   - System calls
   - COP0/COP1 operations
   - Function lookups
   - Error handling
   - Event triggering

3. **Symbol Resolution**: The system handles references to functions in other modules through a dynamic resolution mechanism.

4. **Hook System**: Function entry and exit points can be hooked for debugging or instrumentation.

Sources: [LiveRecomp/live_generator.cpp:1901-1903](), [include/recompiler/live_recompiler.h:69-89]()

## ShimFunction

The `ShimFunction` class creates lightweight JIT-compiled wrapper functions:

```c
N64Recomp::ShimFunction::ShimFunction(recomp_func_ext_t* to_shim, uintptr_t value)
```

This class is used to:
1. Wrap an existing function with a specific parameter value
2. Generate a minimal JIT function that passes the parameter and calls the target
3. Provide a standard function pointer interface

This mechanism is useful for creating specialized variants of generic functions with bound parameters.

Sources: [LiveRecomp/live_generator.cpp:1905-1930](), [include/recompiler/live_recompiler.h:148-156]()

## Performance Considerations

The live recompilation system incorporates several optimizations to improve performance:

1. **Register Allocation**: Strategic use of SLJIT registers to minimize memory access
2. **Zero Register Optimization**: Skipping operations that output to the zero register
3. **Immediate Value Handling**: Special cases for common immediate values
4. **Inlining**: Common operations are inlined rather than called
5. **Specialized Paths**: Optimized code paths for common instruction patterns

These optimizations help ensure that the generated code is efficient while maintaining accuracy to the original N64 behavior.

Sources: [LiveRecomp/live_generator.cpp:387-390](), [LiveRecomp/live_generator.cpp:863-866]()

## Conclusion

The Live Recompilation system provides a powerful mechanism for executing N64 code directly without the intermediate step of C code generation and compilation. It offers advantages in development speed and enables dynamic code generation scenarios that would be difficult with static recompilation.

The system's architecture balances performance with accuracy, ensuring that the recompiled code behaves as expected while taking advantage of the host system's capabilities.

---

# Page: Runtime Environment

# Runtime Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LiveRecomp/live_recompiler_test.cpp](LiveRecomp/live_recompiler_test.cpp)
- [include/recomp.h](include/recomp.h)

</details>



The Runtime Environment in N64Recomp provides the necessary structures, macros, and utility functions to support the execution of recompiled N64 code. It serves as the foundation that enables translated code to run correctly by maintaining CPU state, providing memory access abstractions, and emulating the behavior of MIPS instructions. For information about the live recompilation process itself, see [Live Recompilation](#4.1).

## Core Runtime Components

The runtime environment consists of several key components that work together to create an execution context for recompiled N64 code:

```mermaid
flowchart TD
    subgraph "Runtime Environment Components"
        Context["recomp_context
        CPU State Storage"]
        MemAccess["Memory Access Utilities
        MEM_W, MEM_H, MEM_B, etc."]
        MIPSEmul["MIPS Instruction Emulation
        DMULT, DDIV, etc."]
        CompilerDefs["Cross-Platform Compiler Definitions
        RECOMP_FUNC, SET_FENV_ACCESS"]
        FloatEnv["Floating-Point Environment
        get_cop1_cs, set_cop1_cs"]
        SupportFuncs["Runtime Support Functions
        get_function, recomp_syscall_handler"]
    end
    
    Context --> MemAccess
    Context --> MIPSEmul
    Context --> FloatEnv
    
    MIPSEmul --> FloatEnv
    
    SupportFuncs --> Context
```

Sources: [include/recomp.h:414-427]()

## CPU State Representation

The core of the runtime environment is the `recomp_context` structure which maintains the state of the N64 CPU during execution. It stores:

- 32 general-purpose registers (GPRs)
- 32 floating-point registers (FPRs)
- HI and LO registers for multiplication/division results
- Control and status registers
- MIPS floating-point mode flags

```mermaid
classDiagram
    class recomp_context {
        +gpr r0, r1, r2, ..., r31
        +fpr f0, f1, f2, ..., f31
        +uint64_t hi, lo
        +uint32_t* f_odd
        +uint32_t status_reg
        +uint8_t mips3_float_mode
    }

    class gpr {
        uint64_t value
    }

    class fpr {
        +double d
        +float fl, fh
        +uint32_t u32l, u32h
        +uint64_t u64
    }

    recomp_context *-- "32" gpr : contains
    recomp_context *-- "32" fpr : contains
```

Sources: [include/recomp.h:401-427]()

The `fpr` (floating-point register) type is implemented as a union to allow different views of the same data, facilitating various floating-point operations and conversions. This mirrors the way the N64's MIPS R4300i processor can interpret floating-point registers in different formats.

## Memory Access Model

The runtime environment provides macros for accessing memory in a way that emulates the N64's memory addressing behavior. This includes handling of sign extension, alignment, and endianness differences.

```mermaid
flowchart LR
    subgraph "Memory Access Flow"
        direction LR
        MemAddr["Virtual Address
        (e.g. 0x80XXXXXX)"] --> OffsetCalc["Calculate RDRAM Offset
        Address - 0xFFFFFFFF80000000"]
        OffsetCalc --> EndianAdj["Apply Endian Adjustment
        (if needed)"]
        EndianAdj --> Access["Access Memory
        at Calculated Location"]
    end
```

Sources: [include/recomp.h:95-124]()

Memory access macros handle different data sizes and signedness:

| Macro | Description | Implementation |
|-------|-------------|----------------|
| `MEM_W` | Load signed 32-bit word | `*(int32_t*)(rdram + address)` |
| `MEM_H` | Load signed 16-bit halfword | `*(int16_t*)(rdram + (address ^ 2))` |
| `MEM_B` | Load signed 8-bit byte | `*(int8_t*)(rdram + (address ^ 3))` |
| `MEM_HU` | Load unsigned 16-bit halfword | `*(uint16_t*)(rdram + (address ^ 2))` |
| `MEM_BU` | Load unsigned 8-bit byte | `*(uint8_t*)(rdram + (address ^ 3))` |
| `SD` | Store 64-bit doubleword | Complex macro that splits into two 32-bit stores |
| `LD` | Load 64-bit doubleword | `load_doubleword(rdram, offset, reg)` |

Sources: [include/recomp.h:95-124]()

Special handling is also provided for unaligned memory operations through functions like `do_lwl`, `do_lwr`, `do_swl`, `do_swr`, which emulate the MIPS instructions for loading and storing partial words across alignment boundaries.

## Cross-Platform Support

To ensure consistent behavior across different compilers and platforms, the runtime environment includes compiler-specific definitions:

```mermaid
flowchart TD
    subgraph "Cross-Platform Abstractions"
        CompilerDetect{"Compiler
        Detection"}
        CompilerDetect -->|MSVC| MSVC["__declspec(noinline)
        _Pragma(\"fenv_access(on)\")"]
        CompilerDetect -->|Clang| Clang["extern inline __attribute__((weak,noinline))
        _Pragma(\"STDC FENV_ACCESS ON\")"]
        CompilerDetect -->|GCC| GCC["__attribute__((noipa, optimize(\"rounding-math\")))
        No FENV_ACCESS pragma"]
        
        MSVC & Clang & GCC --> RECOMP_FUNC["RECOMP_FUNC
        Macro Definition"]
    end
```

Sources: [include/recomp.h:11-36]()

The runtime also provides platform-independent implementations of 64-bit arithmetic operations:

- `DMULT`/`DMULTU`: 64-bit signed/unsigned multiplication producing 128-bit result
- `DDIV`/`DDIVU`: 64-bit signed/unsigned division with quotient and remainder

These implementations utilize either GCC's `__int128` type or MSVC's intrinsics (`_mul128`, `_umul128`) depending on the platform.

Sources: [include/recomp.h:39-82]()

## Floating-Point Environment Control

The N64's floating-point behavior is emulated through functions that manage the host system's floating-point environment:

```mermaid
flowchart TD
    subgraph "Floating-Point Control"
        get_cop1_cs["get_cop1_cs()
        Maps host rounding mode to N64 format"] --> fegetround["fegetround()
        Get current rounding mode"]
        
        set_cop1_cs["set_cop1_cs()
        Sets host rounding mode from N64 format"] --> fesetround["fesetround()
        Set new rounding mode"]
        
        RoundingModes["Rounding Modes:
        - FE_TONEAREST (0)
        - FE_TOWARDZERO (1)
        - FE_UPWARD (2)
        - FE_DOWNWARD (3)"]
        
        RoundingModes --> get_cop1_cs
        RoundingModes --> set_cop1_cs
    end
```

Sources: [include/recomp.h:264-306]()

Conversion macros and functions provide rounding-mode-aware conversion between floating-point and integer types, ensuring behavior matches the N64:

- `CVT_W_S`, `CVT_W_D`: Convert float/double to 32-bit int with rounding
- `CVT_L_S`, `CVT_L_D`: Convert float/double to 64-bit int with rounding
- `TRUNC_W_S`, `TRUNC_W_D`: Truncate float/double to 32-bit int
- `TRUNC_L_S`, `TRUNC_L_D`: Truncate float/double to 64-bit int

Sources: [include/recomp.h:350-394]()

## Function Calling Convention

The runtime environment defines a standard calling convention for recompiled functions and provides support for function lookup:

```mermaid
flowchart TB
    subgraph "Function Calling Flow"
        RecompFunc["recomp_func_t
        (void (*)(uint8_t*, recomp_context*))"] --> LookupFunc["get_function() / LOOKUP_FUNC()
        Maps virtual addresses to functions"]
        
        RecompCall["Recompiled Function Call"] --> |"Uses LOOKUP_FUNC macro"| LookupFunc
        
        LookupFunc --> |"Returns function pointer"| FuncExec["Function Execution
        function(rdram, ctx)"]
        
        ExtendedFunc["recomp_func_ext_t
        (void (*)(uint8_t*, recomp_context*, uintptr_t))"] --> |"For special cases"| FuncExec
    end
```

Sources: [include/recomp.h:442-467]()

The primary function signature for recompiled code is `recomp_func_t`, which takes two parameters:
- `rdram`: Pointer to the RDRAM memory buffer
- `ctx`: Pointer to the `recomp_context` structure

An extended function signature `recomp_func_ext_t` is also defined, which includes a third parameter for special purposes like passing mod IDs.

## Relocation Support

The runtime environment includes support for relocating code references:

```mermaid
flowchart LR
    subgraph "Relocation Process"
        SectionAddrs["section_addresses
        Array of section base addresses"] --> RelocationMacros["RELOC_HI16
        RELOC_LO16
        Calculate relocated addresses"]
        
        RelocationMacros --> |"Used by recompiled code"| AddressCalc["Final Address Calculation
        section_addresses[i] + offset"]
    end
```

Sources: [include/recomp.h:453-465]()

The relocation mechanism works with:

- An array of section base addresses (`section_addresses`)
- Macros that calculate relocated addresses (`RELOC_HI16` and `RELOC_LO16`)
- Support for handling MIPS-style high/low 16-bit addressing

## Integration with Live Recompiler

When used with the Live Recompiler, the runtime environment enables JIT-compiled code to execute correctly:

```mermaid
flowchart TD
    subgraph "Live Recompilation Integration"
        LiveRecomp["LiveRecompiler
        JIT compilation of N64 code"] --> |"Generates code that uses"| RuntimeStructs["Runtime Structures
        recomp_context, etc."]
        
        RuntimeStructs --> |"Store CPU state"| JITExec["JIT Code Execution"]
        
        RuntimeUtils["Runtime Utilities
        Memory access, MIPS emulation"] --> |"Used by"| JITExec
        
        JITExec --> |"Updates"| RuntimeStructs
    end
```

Sources: [LiveRecomp/live_recompiler_test.cpp:69-79](), [include/recomp.h:414-427]()

In the Live Recompiler test implementation, we can see how the runtime environment is used:

1. A `recomp_context` is initialized
2. RDRAM memory is set up
3. The function lookup mechanism is configured
4. JIT-compiled functions are executed with the context

## Runtime Support Functions

The runtime environment provides several support functions:

| Function | Purpose |
|----------|---------|
| `get_function` | Looks up function pointers by virtual address |
| `recomp_syscall_handler` | Handles system calls |
| `switch_error` | Reports errors in switch-case statements |
| `do_break` | Handles break instructions |
| `cop0_status_read`/`cop0_status_write` | Access COP0 status register |

Sources: [include/recomp.h:436-470]()

These functions provide critical runtime support for recompiled code, handling error conditions, system calls, and other operations that cannot be directly recompiled.

## Summary

The N64Recomp Runtime Environment provides a comprehensive framework for executing recompiled N64 code. It includes:

1. Data structures for maintaining CPU state
2. Memory access abstractions that handle N64 addressing peculiarities
3. MIPS instruction emulation for complex operations
4. Cross-platform support through careful compiler-specific definitions
5. Floating-point environment control to match N64 behavior
6. Function calling conventions and lookup mechanisms
7. Support for relocations and other runtime services

This environment allows recompiled code to execute correctly across different platforms while maintaining behavior consistent with the original N64 hardware.

---

# Page: Additional Tools

# Additional Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/main.cpp](src/main.cpp)

</details>



The N64Recomp ecosystem includes several specialized tools that complement the core recompilation engine. This page documents the purpose and functionality of these auxiliary tools, which extend the capabilities of the system beyond basic static recompilation.

For information about the core recompilation process, see [Core Recompilation Engine](#2).

## Overview of Additional Tools

The N64Recomp repository includes the following specialized tools:

- **RSPRecomp**: A dedicated recompiler for the Reality Signal Processor (RSP) microcode
- **RecompModTool**: A tool for creating N64 ROM modifications as distributable packages
- **OfflineModRecomp**: A tool for recompiling mod packages to C code
- **LiveRecomp**: A Just-In-Time (JIT) compiler for dynamic recompilation at runtime

These tools are designed to work independently yet integrate seamlessly with the core recompilation system.

### Tool Chain Architecture

```mermaid
flowchart TD
    subgraph "Input Sources"
        N64ROM["N64 ROM File"]
        ELF["ELF Binary"]
        RSPCode["RSP Microcode"]
        ModSource["Mod Source Code"]
    end

    subgraph "Core Tools"
        N64RecompCLI["N64RecompCLI
        (Main Recompiler)"]
        RSPRecomp["RSPRecomp
        (RSP Microcode Recompiler)"]
    end

    subgraph "Modding Tools"
        RecompModTool["RecompModTool
        (Mod Package Creator)"]
        OfflineModRecomp["OfflineModRecomp
        (Mod Recompiler)"]
    end

    subgraph "Runtime Tools"
        LiveRecomp["LiveRecomp
        (JIT Recompiler)"]
    end

    subgraph "Output Targets"
        CCode["C Source Code"]
        NRMFile[".nrm Mod Package"]
        RSPCCode["RSP C Source Code"]
        JITCode["JIT Native Code"]
    end

    N64ROM --> N64RecompCLI
    ELF --> N64RecompCLI
    ELF --> RecompModTool
    RSPCode --> RSPRecomp
    ModSource --> RecompModTool

    N64RecompCLI --> CCode
    RSPRecomp --> RSPCCode
    RecompModTool --> NRMFile
    NRMFile --> OfflineModRecomp
    OfflineModRecomp --> CCode
    CCode --> LiveRecomp
    LiveRecomp --> JITCode
```

Sources: [CMakeLists.txt:132-195]()

## RSP Recompiler (RSPRecomp)

The RSP Recompiler is a specialized tool designed to translate N64's Reality Signal Processor microcode into C code. The RSP is a vector processing unit within the N64 that handles audio processing, certain graphics tasks, and other specialized computations.

### Purpose and Functionality

RSPRecomp parses RSP microcode instructions and generates equivalent C code that can run on modern hardware. This allows for accurate emulation of the RSP's functionality without requiring a cycle-accurate emulation of the hardware itself.

### Implementation Details

The RSP recompiler is implemented as a standalone executable that uses the rabbitizer library for RSP instruction decoding, along with fmt and tomlplusplus for configuration and output formatting.

```mermaid
flowchart LR
    RSPMicrocode["RSP Microcode
    (Binary)"] --> RSPRecomp["RSPRecomp"]
    
    subgraph "RSPRecomp Internal Process"
        Parse["Parse RSP Instructions"]
        Analyze["Analyze Control Flow"]
        Generate["Generate C Code"]
    end
    
    RSPRecomp --> Parse
    Parse --> Analyze
    Analyze --> Generate
    
    Generate --> COutput["RSP C Implementation"]
    
    COutput --> Compile["C Compiler"]
    Compile --> Executable["Executable with
    RSP Functionality"]
```

Sources: [CMakeLists.txt:131-139]()

## Modding Tools

N64Recomp includes a set of tools designed specifically for creating and processing game modifications. These tools allow developers to create redistributable mod packages that can be applied to ROMs.

### RecompModTool

RecompModTool is responsible for creating mod packages in the `.nrm` format (N64Recomp Mod). It processes an ELF file containing the modified code and generates a mod package that can be distributed and applied to the target ROM.

#### Key Features

- Extracts modified functions and data from an ELF file
- Creates a binary symbol file that maps functions to their locations
- Packages the modifications in a portable format

```mermaid
flowchart LR
    ModSource["Mod Source Code"] --> Compile["Compile to ELF"]
    Compile --> ELF["ELF Binary"]
    
    ELF --> RecompModTool["RecompModTool"]
    
    subgraph "RecompModTool Process"
        ExtractSections["Extract Sections"]
        ProcessSymbols["Process Symbols"]
        PackageMod["Package Mod"]
    end
    
    RecompModTool --> ExtractSections
    ExtractSections --> ProcessSymbols
    ProcessSymbols --> PackageMod
    
    PackageMod --> NRMFile[".nrm Mod Package"]
```

Sources: [CMakeLists.txt:142-155](), [src/mod_symbols.cpp]()

### OfflineModRecomp

OfflineModRecomp takes a `.nrm` mod package and recompiles it to C code. This allows the mod to be statically integrated into a build, providing better performance than dynamic runtime patching.

#### Key Features

- Parses mod packages
- Recompiles modified functions to C code
- Integrates with the main recompilation engine

```mermaid
flowchart LR
    NRMFile[".nrm Mod Package"] --> OfflineModRecomp["OfflineModRecomp"]
    
    subgraph "OfflineModRecomp Process"
        ExtractMod["Extract Mod Content"]
        ProcessFunctions["Process Functions"]
        GenerateCode["Generate C Code"]
    end
    
    OfflineModRecomp --> ExtractMod
    ExtractMod --> ProcessFunctions
    ProcessFunctions --> GenerateCode
    
    GenerateCode --> CCode["C Source Code"]
    CCode --> Compile["C Compiler"]
    Compile --> ModLib["Compiled Mod Library"]
```

Sources: [CMakeLists.txt:157-166]()

## Live Recompiler (LiveRecomp)

LiveRecomp is a dynamic recompilation tool that uses Just-In-Time (JIT) compilation to translate N64 code directly to native machine code at runtime. It provides a higher-performance alternative to the static C code generation approach.

### Implementation

LiveRecomp uses the SLJIT (Simple Lightweight JIT) library to generate native code for the host platform. It extends the core recompilation process with a specialized generator that targets machine code rather than C code.

```mermaid
classDiagram
    class Generator {
        <<interface>>
        +process_binary_op()
        +process_unary_op()
        +process_store_op()
        +emit_function_start()
        +emit_function_end()
        +emit_goto()
    }
    
    class CGenerator {
        +emit_function_start()
        +emit_function_end()
        +emit_goto()
    }
    
    class LiveGenerator {
        -sljit_compiler* compiler
        +LiveGeneratorOutput finish()
    }
    
    Generator <|-- CGenerator
    Generator <|-- LiveGenerator
    
    class N64RecompEngine {
        +recompile_function()
    }
    
    N64RecompEngine --> Generator : uses
```

### JIT Compilation Process

```mermaid
flowchart TD
    N64Code["N64 MIPS Code"] --> Parser["Instruction Parser"]
    Parser --> Analysis["Instruction Analysis"]
    
    Analysis --> LiveGenerator["LiveGenerator"]
    
    subgraph "SLJIT Process"
        CompilerInit["Initialize SLJIT Compiler"]
        EmitCode["Emit Machine Code Instructions"]
        Optimize["Apply Optimizations"]
        Finalize["Finalize Code"]
    end
    
    LiveGenerator --> CompilerInit
    CompilerInit --> EmitCode
    EmitCode --> Optimize
    Optimize --> Finalize
    
    Finalize --> NativeCode["Executable Native Code"]
    NativeCode --> Execute["Direct Execution"]
```

Sources: [CMakeLists.txt:169-181](), [LiveRecomp/live_generator.cpp]()

## Integration and Workflows

These additional tools integrate with each other and the core N64Recomp system to enable various workflows for different use cases.

### Typical Workflows

| Workflow | Tools Used | Purpose |
| --- | --- | --- |
| ROM Recompilation | N64RecompCLI | Convert N64 ROM to C code for static compilation |
| RSP Translation | RSPRecomp | Translate RSP microcode to C for integration with emulators |
| Mod Creation | RecompModTool | Create distributable mod packages from source code |
| Mod Integration | OfflineModRecomp | Convert mods to C code for static integration |
| Dynamic Execution | LiveRecomp | Directly execute N64 code with JIT compilation |

### Complete Toolchain Flow

```mermaid
flowchart TD
    subgraph "Source Inputs"
        ROM["N64 ROM"]
        RSPCode["RSP Microcode"]
        ModCode["Mod Source Code"]
    end
    
    subgraph "Primary Tools"
        N64RecompCLI["N64RecompCLI"]
        RSPRecomp["RSPRecomp"]
        RecompModTool["RecompModTool"]
    end
    
    subgraph "Secondary Processing"
        LiveRecomp["LiveRecomp (JIT)"]
        OfflineModRecomp["OfflineModRecomp"]
    end
    
    subgraph "Build System"
        CCompiler["C Compiler"]
    end
    
    subgraph "Runtime"
        Executable["Executable Application"]
    end
    
    ROM --> N64RecompCLI
    RSPCode --> RSPRecomp
    ModCode --> RecompModTool
    
    N64RecompCLI --> CCode["Game C Code"]
    RSPRecomp --> RSPCCode["RSP C Code"]
    RecompModTool --> NRMFile[".nrm Mod Package"]
    
    CCode --> LiveRecomp
    CCode --> CCompiler
    RSPCCode --> CCompiler
    
    NRMFile --> OfflineModRecomp
    OfflineModRecomp --> ModCCode["Mod C Code"]
    ModCCode --> CCompiler
    
    LiveRecomp --> JITCode["JIT Native Code"]
    JITCode --> Executable
    
    CCompiler --> Executable
```

Sources: [src/main.cpp:269-1069](), [CMakeLists.txt:1-196]()

## Summary

The additional tools in the N64Recomp ecosystem extend the core recompilation capabilities in several important ways:

- **RSPRecomp** enables translation of specialized RSP microcode
- **RecompModTool** and **OfflineModRecomp** provide a complete modding pipeline
- **LiveRecomp** offers high-performance JIT execution

Each tool is designed with a specific purpose in mind but works as part of an integrated toolchain. This modular approach allows developers to use the appropriate tools for their specific needs while maintaining compatibility across the ecosystem.

---

# Page: RSP Recompiler

# RSP Recompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RSPRecomp/src/rsp_recomp.cpp](RSPRecomp/src/rsp_recomp.cpp)

</details>



The RSP Recompiler is a specialized component within the N64Recomp ecosystem that statically translates RSP (Reality Signal Processor) microcode from N64 binaries into readable and efficient C code. This tool specifically addresses the unique architectural features of the N64's RSP, including its vector processing unit, DMEM/IMEM memory regions, and DMA operations.

## Overview and Architecture

The RSP Recompiler processes RSP microcode binaries extracted from N64 ROMs and translates each RSP instruction into equivalent C code. It supports the full RSP instruction set, including the specialized vector processing instructions that make the RSP particularly effective for audio and certain graphics processing tasks on the N64.

```mermaid
flowchart TD
    subgraph "Inputs"
        Config["Configuration File
        (TOML)"]
        ROMFile["ROM File
        (N64 Binary)"]
    end

    subgraph "RSP Recompiler Components"
        Parser["RSP Instruction Parser
        (rabbitizer library)"]
        Analysis["Branch and Control Flow Analysis
        (get_branch_targets)"]
        VectorProcessor["Vector Instruction Handler
        (vector_operands map)"]
        GPRProcessor["GPR Instruction Handler"]
        MemoryProcessor["Memory Operation Handler"]
        BranchProcessor["Branch/Jump Handler"]
        OverlaySystem["Microcode Overlay System"]
        CodeGenerator["C Code Generator"]
    end

    subgraph "Outputs"
        CppFile["C++ Implementation File"]
        OverlayPermutations["Overlay Permutation Functions"]
    end

    Config --> Parser
    ROMFile --> Parser
    Parser --> Analysis
    Analysis --> BranchProcessor
    Parser --> VectorProcessor
    Parser --> GPRProcessor
    Parser --> MemoryProcessor
    VectorProcessor --> CodeGenerator
    GPRProcessor --> CodeGenerator
    MemoryProcessor --> CodeGenerator
    BranchProcessor --> CodeGenerator
    Analysis --> OverlaySystem
    OverlaySystem --> OverlayPermutations
    CodeGenerator --> CppFile
```

Sources: [RSPRecomp/src/rsp_recomp.cpp:1-14](), [RSPRecomp/src/rsp_recomp.cpp:1087-1196]()

## Recompilation Workflow

The RSP Recompiler follows a systematic process to transform RSP assembly code into C code:

```mermaid
sequenceDiagram
    participant Config as "Configuration (TOML)"
    participant ROM as "ROM File"
    participant Parser as "RSP Instruction Parser"
    participant Analysis as "Branch & Control Flow Analysis"
    participant Process as "Instruction Processing"
    participant Generate as "C Code Generation"
    participant Output as "Output File"
    
    Config->>Parser: Load configuration
    ROM->>Parser: Extract microcode
    Parser->>Parser: Decode instruction bytes
    Parser->>Analysis: Generate branch targets
    Analysis->>Analysis: Identify indirect jumps
    Analysis->>Analysis: Detect overlay swap points
    
    loop For each instruction
        Parser->>Process: Process next instruction
        alt Vector instruction
            Process->>Process: Look up in vector_operands
            Process->>Generate: Generate vector operation code
        else GPR instruction
            Process->>Generate: Generate arithmetic/logical operation
        else Memory operation
            Process->>Generate: Generate memory access code
        else Branch/Jump
            Process->>Generate: Generate control flow code
        end
    end
    
    Generate->>Output: Write function definitions
    Generate->>Output: Write jump tables
    Generate->>Output: Write overlay swap handlers
```

Sources: [RSPRecomp/src/rsp_recomp.cpp:225-574](), [RSPRecomp/src/rsp_recomp.cpp:1004-1086]()

## Key Data Structures

The RSP Recompiler uses several key data structures to manage the recompilation process:

### Vector Instruction Operands Map

This map defines how to translate each RSP vector instruction based on its operand types:

```mermaid
classDiagram
    class RspOperand {
        <<enumeration>>
        None
        Vt
        VtIndex
        Vd
        Vs
        VsIndex
        De
        Rt
        Rs
        Imm7
    }
    
    class vector_operands {
        map~InstrId, array~RspOperand, 3~~
    }
    
    class InstrId {
        <<rabbitizer library>>
        rsp_vabs
        rsp_vadd
        rsp_lqv
        rsp_sqv
        ...
    }
    
    vector_operands --> RspOperand : "contains arrays of"
    vector_operands --> InstrId : "keyed by"
```

Sources: [RSPRecomp/src/rsp_recomp.cpp:20-115]()

### Branch and Resume Targets

These structures track control flow destinations and resume points for overlay swapping:

```mermaid
classDiagram
    class BranchTargets {
        unordered_set~uint32_t~ direct_targets
        unordered_set~uint32_t~ indirect_targets
    }

    class ResumeTargets {
        unordered_set~uint32_t~ non_delay_targets
        unordered_set~uint32_t~ delay_targets
    }

    class get_branch_targets {
        <<function>>
        analyze branch instructions
        return BranchTargets
    }

    class get_overlay_swap_resume_targets {
        <<function>>
        analyze DMA instructions
        update ResumeTargets
    }

    get_branch_targets --> BranchTargets : returns
    get_overlay_swap_resume_targets --> ResumeTargets : updates
```

Sources: [RSPRecomp/src/rsp_recomp.cpp:182-223]()

## RSP Instruction Processing

The RSP Recompiler handles different categories of RSP instructions:

### Vector Instructions

The RSP's vector processing unit (VPU) is a key feature for multimedia operations. The recompiler translates these complex instructions into C function calls:

| Instruction Type | Implementation | Example |
|------------------|----------------|---------|
| Vector Memory | Generates memory load/store with vector registers | `rsp.LQV(rsp.vpu.r[vt], rs, imm)` |
| Vector Arithmetic | Generates vector math operations | `rsp.VADD<element>(rsp.vpu.r[vd], rsp.vpu.r[vs], rsp.vpu.r[vt])` |
| Vector-Scalar | Transfers data between VPU and GPR | `rsp.MFC2(rt, rsp.vpu.r[vs])` |
| VU Special Ops | Handles reciprocal, etc. | `rsp.VRCP<element>(rsp.vpu.r[vd], de, rsp.vpu.r[vt])` |

Sources: [RSPRecomp/src/rsp_recomp.cpp:316-372]()

### GPR Instructions

General-purpose register instructions are translated to C expressions:

| Instruction Type | Implementation Example |
|------------------|------------------------|
| Arithmetic | `rd = RSP_ADD32(rs, rt)` |
| Logical | `rd = rs & rt` |
| Shifts | `rd = S32(RSP_SIGNED(rt) >> (rs & 31))` |
| Comparisons | `rd = RSP_SIGNED(rs) < RSP_SIGNED(rt) ? 1 : 0` |

Sources: [RSPRecomp/src/rsp_recomp.cpp:380-454]()

### Memory Operations

Memory access instructions are handled with specific macros:

| Operation | Implementation |
|-----------|----------------|
| Word Load | `rt = RSP_MEM_W_LOAD(offset, rs)` |
| Half Load | `rt = RSP_MEM_H_LOAD(offset, rs)` |
| Byte Load | `rt = RSP_MEM_B(offset, rs)` |
| Word Store | `RSP_MEM_W_STORE(offset, rs, rt)` |

Sources: [RSPRecomp/src/rsp_recomp.cpp:455-481]()

### Control Flow

Branch and jump instructions translate to C control flow statements:

| Instruction | Implementation |
|-------------|----------------|
| Jump | `goto L_XXXX` |
| JAL | `r31 = return_addr; goto L_XXXX` |
| Indirect Jump | `goto do_indirect_jump` with switch table |
| Conditional Branch | `if (condition) { ... goto L_XXXX }` |

Sources: [RSPRecomp/src/rsp_recomp.cpp:482-533](), [RSPRecomp/src/rsp_recomp.cpp:576-593]()

## Overlay System

The RSP Recompiler supports microcode overlays, a common technique in N64 RSP programming where different code segments are swapped in and out of the limited IMEM space:

```mermaid
graph TD
    subgraph "Overlay Configuration"
        TomlConfig["TOML Configuration File"]
        SlotConfig["OverlaySlotConfig"]
        OverlayConfig["OverlayConfig"]
    end
    
    subgraph "Overlay Processing"
        Permutation["Permutation Generator"]
        FunctionGenerator["Function Generator"]
        SwapHandler["Overlay Swap Handler"]
    end
    
    subgraph "Runtime"
        InitialFunc["Initial Function"]
        PermutationFuncs["Permutation Functions"]
        DispatchFunc["Dispatch Function"]
    end
    
    TomlConfig --> SlotConfig
    SlotConfig --> OverlayConfig
    SlotConfig --> Permutation
    OverlayConfig --> Permutation
    
    Permutation --> FunctionGenerator
    FunctionGenerator --> InitialFunc
    FunctionGenerator --> PermutationFuncs
    Permutation --> SwapHandler
    SwapHandler --> DispatchFunc
    
    InitialFunc --> DispatchFunc
    PermutationFuncs --> DispatchFunc
```

The overlay system creates permutation functions for all possible combinations of overlay slots, enabling dynamic swapping between different microcode variants.

Sources: [RSPRecomp/src/rsp_recomp.cpp:619-639](), [RSPRecomp/src/rsp_recomp.cpp:824-901](), [RSPRecomp/src/rsp_recomp.cpp:902-1002]()

## Configuration System

The RSP Recompiler is configured via TOML files that specify:

| Configuration Parameter | Purpose |
|-------------------------|---------|
| text_offset | Offset in ROM where microcode begins |
| text_size | Size of the microcode section |
| text_address | RSP IMEM address where code is loaded |
| rom_file_path | Path to the source ROM file |
| output_file_path | Where to write generated C code |
| output_function_name | Name of the generated function |
| extra_indirect_branch_targets | Additional indirect jump targets |
| unsupported_instructions | Instructions to replace with early returns |
| overlay_slots | Configuration for overlay regions |

Sources: [RSPRecomp/src/rsp_recomp.cpp:640-822]()

## Usage Example

To use the RSP Recompiler:

1. Create a TOML configuration file specifying the microcode location and output preferences
2. Run the RSP Recompiler with the configuration file as the argument
3. Compile the generated C++ code with your project

```
$ RSPRecomp my_rsp_config.toml
```

The recompiler will generate a C++ file containing:
- A function that implements the RSP microcode
- Vector operations through the RSP class
- Jump tables for indirect branches
- Overlay management functions if applicable

Sources: [RSPRecomp/src/rsp_recomp.cpp:1087-1196]()

## Integration with N64Recomp

The RSP Recompiler complements the main N64Recomp system by providing specialized translation of RSP microcode. While the main recompiler (described in [Core Recompilation Engine](#2)) handles the N64's main CPU code, the RSP Recompiler specifically targets the RSP coprocessor's specialized instruction set and architecture.

The two systems can be used together to create a comprehensive recompilation of both CPU and RSP code, resulting in fully portable C implementations of N64 games and applications.

Sources: [RSPRecomp/src/rsp_recomp.cpp:1176-1194]()

---

# Page: Modding Tools

# Modding Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OfflineModRecomp/main.cpp](OfflineModRecomp/main.cpp)
- [RecompModTool/main.cpp](RecompModTool/main.cpp)
- [src/analysis.h](src/analysis.h)

</details>



This document describes the toolchain for creating and processing modifications (mods) for recompiled N64 games. These tools enable developers to create new functionality, replace existing code, or hook into original game functions without modifying the base recompiled code.

For information about the core recompilation process, see [Core Recompilation Engine](#2).

## 1. Overview

The N64Recomp Modding Tools consist of two main components:

1. **RecompModTool** - Creates mod packages (.nrm files) from source code
2. **OfflineModRecomp** - Recompiles mod packages into C code for integration with the main recompiled code

Together, these tools provide a complete workflow from mod development to integration with the recompiled N64 game.

```mermaid
flowchart LR
    subgraph "Mod Development"
        ModSrc["Mod Source Code"] --> ELF["ELF File"]
        ModConfig["Mod Config (TOML)"] --> RecompModTool
    end
    
    subgraph "Mod Packaging"
        ELF --> RecompModTool["RecompModTool"]
        RecompModTool --> NRMFile[".nrm Mod Package"]
    end
    
    subgraph "Integration"
        NRMFile --> OfflineModRecomp["OfflineModRecomp"]
        RefSymbols["Reference Symbols"] --> OfflineModRecomp
        OfflineModRecomp --> ModCCode["Mod C Code"]
        ModCCode --> Compile["Compile"]
        Compile --> BuiltMod["Built Mod"]
    end
    
    subgraph "Runtime"
        BuiltMod --> ModLoader["Mod Loader"]
        RecompiledGame["Recompiled Game"] --> ModLoader
        ModLoader --> ModifiedGame["Modified Game"]
    end
```

Sources: [RecompModTool/main.cpp:1089-1207](), [OfflineModRecomp/main.cpp:27-233]()

## 2. RecompModTool

The RecompModTool creates mod packages by processing ELF files and mod configuration files. It handles the conversion of compiled mod code into a format that can be integrated with the recompiled N64 game.

### 2.1 Configuration Format

Mods are defined using a TOML configuration file with two main sections:

1. **manifest** - Contains metadata about the mod, including ID, version, dependencies, etc.
2. **inputs** - Specifies files and paths needed to build the mod

Here's an example structure of a mod configuration file:

```toml
[manifest]
id = "example_mod"
version = "1.0.0"
display_name = "Example Mod"
description = "This is an example mod"
authors = ["Example Author"]
game_id = "ZELDA_OOT"
minimum_recomp_version = "1.0.0"
dependencies = ["base_mod:1.0.0"]

[inputs]
elf_path = "build/mod.elf"
mod_filename = "example_mod"
func_reference_syms_file = "reference/functions.bin"
data_reference_syms_files = ["reference/data.bin"]
additional_files = ["config/default.json"]
```

Sources: [RecompModTool/main.cpp:25-38](), [RecompModTool/main.cpp:400-442]()

### 2.2 Workflow

```mermaid
flowchart TD
    Start["Start"] --> ParseConfig["Parse TOML Config"]
    ParseConfig --> LoadRefSymbols["Load Reference Symbols"]
    LoadRefSymbols --> ParseELF["Parse Mod ELF File"]
    ParseELF --> BuildContext["Build Mod Context"]
    BuildContext --> ProcessReplacements["Process Function Replacements"]
    ProcessReplacements --> ProcessHooks["Process Function Hooks"]
    ProcessHooks --> ProcessEvents["Process Events"]
    ProcessEvents --> ProcessImports["Process Imports"]
    ProcessImports --> CreateSymbols["Create Symbol File"]
    CreateSymbols --> WriteBinary["Write Binary File"]
    WriteBinary --> WriteManifest["Write Manifest"]
    WriteManifest --> CreateZip["Create .nrm Package"]
    CreateZip --> End["End"]
```

Sources: [RecompModTool/main.cpp:1089-1207](), [RecompModTool/main.cpp:524-969]()

### 2.3 Mod Features

The RecompModTool supports several ways to modify the original game code:

| Feature | Description | Section Naming Convention |
|---------|-------------|---------------------------|
| Function Patching | Replace existing functions | `.patch` or `.forcepatch` |
| Function Hooking | Insert code at the beginning of a function | `.hook_{function_name}` |
| Function Return Hooking | Insert code at the end of a function | `.hookret_{function_name}` |
| Exported Functions | Make functions available to other mods | `.export` |
| Imported Functions | Use functions from other mods | `.import_{mod_id}` |
| Event Handling | Register events that can be triggered | `.event` |
| Callbacks | Register callbacks for events from other mods | `.callback_{mod_id}:{event_name}` |

Sources: [RecompModTool/main.cpp:612-720]()

## 3. Mod Package Format

A mod package (.nrm file) is a zip archive with a specific structure:

```mermaid
graph TD
    NRM[".nrm Package"] --> SymFile["mod_syms.bin\n(Symbol Data)"]
    NRM --> BinFile["mod_binary.bin\n(Binary Data)"]
    NRM --> ManifestFile["mod.json\n(Metadata)"]
    NRM --> AdditionalFiles["Additional Files\n(Optional)"]
```

Sources: [RecompModTool/main.cpp:21-23](), [RecompModTool/main.cpp:971-1087]()

### 3.1 Symbol File

The symbol file (`mod_syms.bin`) contains structured data describing the mod's sections, functions, relocations, exported functions, hooks, and replacements. This information is used to properly integrate the mod with the base game code.

The symbol file follows a binary format that encodes:

- Sections with their addresses and sizes
- Functions with their addresses and names
- Relocations for proper address resolution
- Function replacements and hooks
- Import and export definitions
- Event declarations and callbacks

Sources: [RecompModTool/main.cpp:1175-1189]()

### 3.2 Binary File

The binary file (`mod_binary.bin`) contains the actual compiled code of the mod. This data is processed and patched during the recompilation process.

Sources: [RecompModTool/main.cpp:1192-1195]()

### 3.3 Manifest

The manifest file (`mod.json`) contains metadata about the mod in JSON format, including:

- Mod ID and version
- Display name and description
- Authors
- Game ID
- Minimum recompiler version
- Dependencies
- Configuration options

Sources: [RecompModTool/main.cpp:475-522]()

## 4. OfflineModRecomp

The OfflineModRecomp tool converts a mod package into C code that can be compiled and integrated with the recompiled game. It processes the symbol and binary files from the mod package and generates C code that implements the mod's functionality.

### 4.1 Workflow

```mermaid
flowchart TD
    Start["Start"] --> ReadSymbols["Read Mod Symbol File"]
    ReadSymbols --> ReadBinary["Read Mod Binary File"]
    ReadBinary --> LoadRefSymbols["Load Reference Symbols"]
    LoadRefSymbols --> BuildContext["Build Mod Context"]
    BuildContext --> PopulateRelocs["Populate Relocations"]
    PopulateRelocs --> EmitHeader["Emit Header"]
    EmitHeader --> EmitImports["Emit Imports"]
    EmitImports --> EmitFunctions["Emit Functions"]
    EmitFunctions --> EmitEvents["Emit Events"]
    EmitEvents --> EmitExports["Emit Exports"]
    EmitExports --> End["End"]
```

Sources: [OfflineModRecomp/main.cpp:27-233]()

### 4.2 Generated Code Structure

The generated C code includes:

- Import function pointer arrays and defines for accessing imported functions
- Reference symbol function pointers for accessing original ROM functions
- Event handling infrastructure
- Recompiled functions with proper integration with the runtime
- Export function definitions

```mermaid
graph TD
    subgraph "Generated C Code"
        Includes["Includes\n(mod_recomp.h)"]
        APIDecl["API Version\nDeclaration"]
        Imports["Import Function\nPointers and Defines"]
        References["Reference Symbol\nPointers and Defines"]
        EventInfra["Event Infrastructure"]
        RuntimeFuncs["Runtime Function\nPointers"]
        FuncPrototypes["Function Prototypes"]
        FuncImpl["Function\nImplementations"]
    end
    
    subgraph "Runtime Integration"
        ModLoader["Mod Loader"] --> LoadMod["Load Mod"]
        LoadMod --> SetupImports["Setup Imports"]
        SetupImports --> SetupReferences["Setup References"]
        SetupReferences --> SetupEvents["Setup Events"]
        SetupEvents --> RegisterFuncs["Register Functions"]
    end
    
    Imports --> SetupImports
    References --> SetupReferences
    EventInfra --> SetupEvents
    FuncImpl --> RegisterFuncs
```

Sources: [OfflineModRecomp/main.cpp:130-232]()

## 5. Integration with N64Recomp System

The modding tools integrate with the core N64Recomp system through the following mechanisms:

```mermaid
graph TD
    subgraph "N64Recomp Core"
        Context["Context\n(context.cpp)"]
        SymbolManager["Symbol Management\n(mod_symbols.cpp)"]
        ELFParser["ELF Parser\n(elf.cpp)"]
        RecompEngine["Recompilation Engine\n(recompilation.cpp)"]
    end
    
    subgraph "Modding Tools"
        RecompModTool["RecompModTool"]
        OfflineModRecomp["OfflineModRecomp"]
    end
    
    RecompModTool --> SymbolManager
    RecompModTool --> ELFParser
    RecompModTool --> Context
    
    OfflineModRecomp --> SymbolManager
    OfflineModRecomp --> RecompEngine
    OfflineModRecomp --> Context
```

Sources: [RecompModTool/main.cpp:10-11](), [OfflineModRecomp/main.cpp:6-7]()

## 6. Mod Configuration Options

The modding system supports rich configuration options for mods, allowing for customizable behavior:

| Option Type | Description |
|-------------|-------------|
| Native Libraries | External native libraries that can be loaded by the mod |
| Dependencies | Other mods that this mod depends on |
| Config Schema | Declarative configuration options for the mod |
| Additional Files | Extra files to include in the mod package |

These options are specified in the mod configuration file and are included in the generated mod package.

Sources: [RecompModTool/main.cpp:32-37](), [RecompModTool/main.cpp:41-46]()

## 7. Advanced Features

### 7.1 Function Replacements and Hooks

The modding system allows for different types of code modifications:

```mermaid
flowchart LR
    subgraph "Original Game"
        Original["Original Function"]
    end
    
    subgraph "Mod Types"
        Replacement["Replacement\n(Complete override)"]
        Hook["Hook\n(Run before original)"]
        ReturnHook["Return Hook\n(Run after original)"]
    end
    
    Original --> Replacement
    Original --> Hook --> Original
    Original --> Original --> ReturnHook
```

Sources: [RecompModTool/main.cpp:653-719]()

### 7.2 Events and Callbacks

The modding system includes an event system that allows mods to register events and other mods to register callbacks for those events:

```mermaid
flowchart TD
    subgraph "Mod A"
        EventDecl["Event Declaration\n(.event section)"]
        EventTrigger["Event Trigger\nCode"]
    end
    
    subgraph "Mod B"
        Callback["Callback Function\n(.callback_modA:eventName section)"]
    end
    
    EventDecl --> EventRegistry["Event Registry"]
    Callback --> CallbackRegistry["Callback Registry"]
    
    EventTrigger --> EventRegistry
    EventRegistry --> CallbackRegistry
    CallbackRegistry --> Callback
```

Sources: [RecompModTool/main.cpp:627-641](), [RecompModTool/main.cpp:729-755]()

The system also supports dependency management, allowing mods to specify which other mods they depend on and which versions are compatible.

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope

This document details the build system and continuous integration/continuous deployment (CI/CD) infrastructure of the N64Recomp repository. It covers the CMake-based build configuration, dependency management via Git submodules, and the automated testing pipeline implemented through GitHub Actions. This infrastructure ensures the N64Recomp codebase remains buildable across multiple platforms and architectures.

For information about the core recompilation engine that transforms N64 assembly into C code, see [Core Recompilation Engine](#2).

Sources: [CMakeLists.txt:1-196](), [.github/workflows/validate.yml:1-66]()

## Build System Overview

N64Recomp uses CMake as its primary build system, enabling cross-platform builds while maintaining a unified build configuration. The build system generates multiple targets including libraries and executables that form the complete N64Recomp toolchain.

```mermaid
flowchart TD
    subgraph "Build Process"
        CMake["CMake Configuration
        (CMakeLists.txt)"] --> Targets["Project Targets Generation"]
        Targets --> Compilation["Compilation Process"]
        Compilation --> Artifacts["Build Artifacts"]
    end

    subgraph "Dependencies"
        Git["Git Submodules
        (.gitmodules)"] --> Rabbitizer["rabbitizer
        (MIPS Instruction Library)"]
        Git --> ELFIO["ELFIO
        (ELF Parsing)"]
        Git --> FMT["fmt
        (Formatting)"]
        Git --> TOML["tomlplusplus
        (Configuration)"]
        Git --> SLJIT["sljit
        (JIT Compiler)"]
    end

    subgraph "Build Targets"
        Targets --> CoreLib["N64Recomp
        (Core Library)"]
        Targets --> ElfLib["N64RecompElf
        (ELF Parsing)"]
        Targets --> CLI["N64RecompCLI
        (Command Line Tool)"]
        Targets --> RSP["RSPRecomp
        (RSP Microcode Tool)"]
        Targets --> ModTool["RecompModTool
        (Modding Tool)"]
        Targets --> OfflineMod["OfflineModRecomp
        (Offline Mod Tool)"]
        Targets --> LiveRecomp["LiveRecomp
        (JIT Library)"]
    end

    CMake --> Git
```

The build system is configured to use C17 and C++20 standards, ensuring modern language features are available throughout the codebase.

Sources: [CMakeLists.txt:1-4](), [.gitmodules:1-15]()

## Project Structure and Components

The N64Recomp project is organized into multiple components, each with specific responsibilities:

| Component | Type | Purpose | Dependencies |
|-----------|------|---------|--------------|
| `N64Recomp` | Library | Core recompilation functionality | SymbolLists, fmt, rabbitizer, tomlplusplus |
| `N64RecompElf` | Library | ELF file parsing | fmt |
| `N64RecompCLI` | Executable | Command-line interface | N64Recomp, N64RecompElf |
| `RSPRecomp` | Executable | RSP microcode recompiler | fmt, rabbitizer, tomlplusplus |
| `RecompModTool` | Executable | Tool for mod creation | fmt, tomlplusplus, N64RecompElf |
| `OfflineModRecomp` | Executable | Offline mod recompiler | N64Recomp |
| `LiveRecomp` | Library | JIT recompilation | N64Recomp, sljit |
| `SymbolLists` | Library | Symbol management | None |

```mermaid
classDiagram
    class N64Recomp {
        +analysis.cpp
        +operations.cpp
        +cgenerator.cpp
        +recompilation.cpp
        +mod_symbols.cpp
    }
    
    class N64RecompElf {
        +elf.cpp
        +symbol_lists.cpp
    }
    
    class N64RecompCLI {
        +config.cpp
        +main.cpp
    }
    
    class RSPRecomp {
        +rsp_recomp.cpp
    }
    
    class RecompModTool {
        +config.cpp
        +mod_symbols.cpp
        +main.cpp
    }
    
    class OfflineModRecomp {
        +config.cpp
        +main.cpp
    }
    
    class LiveRecomp {
        +live_generator.cpp
        +sljitLir.c
    }
    
    class SymbolLists {
        +symbol_lists.cpp
    }
    
    class Dependencies {
        +rabbitizer
        +ELFIO
        +fmt
        +tomlplusplus
        +sljit
    }
    
    N64RecompCLI --> N64Recomp : uses
    N64RecompCLI --> N64RecompElf : uses
    RecompModTool --> N64RecompElf : uses
    OfflineModRecomp --> N64Recomp : uses
    LiveRecomp --> N64Recomp : uses
    LiveRecomp --> Dependencies : uses sljit
    N64Recomp --> SymbolLists : uses
    N64Recomp --> Dependencies : uses rabbitizer, fmt, tomlplusplus
    N64RecompElf --> Dependencies : uses fmt, ELFIO
    RSPRecomp --> Dependencies : uses fmt, rabbitizer, tomlplusplus
```

Sources: [CMakeLists.txt:78-195]()

## Dependency Management

N64Recomp uses Git submodules to manage external dependencies. This approach ensures consistent versions of dependencies across all development environments and deployments.

### Core Dependencies

1. **rabbitizer**: A MIPS instruction library used for parsing and analyzing N64 assembly code
2. **ELFIO**: A C++ library for reading and generating ELF files
3. **fmt**: A modern formatting library for C++
4. **tomlplusplus**: A TOML parser and serializer for C++
5. **sljit**: A stack-less Just-In-Time compiler used by the LiveRecomp component

The dependencies are declared in `.gitmodules` and integrated into the build system through CMake:

```mermaid
flowchart TD
    subgraph "Dependency Management"
        Submodules[".gitmodules
        Git Submodule Declarations"] --> Init["git submodule init/update
        Fetches dependency code"]
        Init --> CMakeIntegration["CMake Integration
        add_subdirectory()/target_link_libraries()"]
    end
    
    subgraph "Library Integration"
        CMakeIntegration --> Rabbitizer["rabbitizer Library
        MIPS instruction handling"]
        CMakeIntegration --> FMT["fmt Library
        String formatting"]
        CMakeIntegration --> TOML["tomlplusplus Library
        Configuration parsing"]
        CMakeIntegration --> ELFIO["ELFIO Library
        ELF file parsing"]
        CMakeIntegration --> SLJIT["sljit Library
        JIT compilation"]
    end
    
    subgraph "Project Components"
        Rabbitizer --> N64Recomp["N64Recomp Core Library"]
        FMT --> N64Recomp
        FMT --> N64RecompElf["N64RecompElf Library"]
        TOML --> N64Recomp
        ELFIO --> N64RecompElf
        SLJIT --> LiveRecomp["LiveRecomp Library"]
    end
```

Sources: [.gitmodules:1-15](), [CMakeLists.txt:8-62]()

## Build Configuration

The build system supports multiple build configurations and platforms, controlled through CMake:

### Build Types

- **Debug**: Includes debug symbols and minimal optimization, useful for development and debugging
- **Release**: Optimized build for production use, with debug symbols stripped

### Platform Support

The build system supports multiple platforms:
- Linux (x86_64 and ARM64)
- Windows (x86_64)
- macOS (Intel and Apple Silicon)

### Compiler Requirements

- C17 standard for C code
- C++20 standard for C++ code
- Standard-compliant compilers (GCC, Clang, MSVC)

Sources: [CMakeLists.txt:1-4](), [.github/workflows/validate.yml:14-18]()

## CI/CD Pipeline

N64Recomp uses GitHub Actions for continuous integration and validation of the codebase. The pipeline ensures that all changes can be built successfully across different platforms and configurations.

```mermaid
flowchart TD
    subgraph "GitHub Events"
        Push["Push to main branch"] --> Trigger
        PR["Pull Request opened/updated"] --> Trigger
        Trigger["Workflow Trigger
        (.github/workflows/validate.yml)"] --> Matrix
    end
    
    subgraph "Build Matrix"
        Matrix["Build Matrix Configuration
        - OS: Ubuntu, Windows, macOS
        - Arch: x64, ARM64
        - Type: Debug, Release"] --> Jobs
        Jobs["Job Creation
        10 separate build jobs"] --> Checkout
    end
    
    subgraph "Job Steps"
        Checkout["Checkout Code with Submodules"] --> Cache
        Cache["Configure ccache
        (speeds up builds)"] --> InstallDeps
        InstallDeps["Install Dependencies
        (ninja, etc)"] --> Configure
        Configure["CMake Configuration"] --> Build
        Build["Build N64Recomp"] --> Results
    end
    
    Results["Build Results"] --> Notification["Status Notification
    Success/Failure"]
```

### Build Matrix

The CI/CD pipeline uses a build matrix to test multiple configurations:

- **Operating Systems**:
  - Ubuntu Latest (x64)
  - Windows Latest (x64)
  - macOS 13 (Intel/x64)
  - macOS 14 (Apple Silicon/ARM64)
  - Ubuntu 22.04 (ARM64 via Blaze)

- **Build Types**:
  - Debug
  - Release

This matrix ensures the code builds correctly across all supported environments.

### Build Acceleration

The CI/CD pipeline uses ccache to speed up builds by caching compiled objects between runs:

1. The ccache configuration is unique per platform and build type
2. Cache hits significantly reduce build times for subsequent runs
3. The cache is shared across builds of the same branch

Sources: [.github/workflows/validate.yml:1-66]()

## Building the Project Locally

To build N64Recomp locally, follow these general steps:

1. **Clone the repository with submodules**:
   ```
   git clone --recursive https://github.com/N64Recomp/N64Recomp.git
   ```

2. **Create a build directory**:
   ```
   cd N64Recomp
   mkdir build
   cd build
   ```

3. **Configure with CMake**:
   ```
   cmake .. -DCMAKE_BUILD_TYPE=Release
   ```

4. **Build the project**:
   ```
   cmake --build . --config Release
   ```

### Platform-Specific Considerations

#### Windows
- Visual Studio or Ninja generator is recommended
- MSVC compiler is required for best compatibility

#### Linux
- GCC or Clang compilers are supported
- Install dependencies: `ninja-build`, etc.

#### macOS
- Clang compiler is used by default
- Install dependencies with Homebrew: `brew install ninja`

Sources: [.github/workflows/validate.yml:29-45]()

## Ignored Files and Build Artifacts

The repository's `.gitignore` configuration excludes various files to keep the repository clean:

- Build outputs (`build/`, `Debug/`, `Release/`, etc.)
- Compiled binaries (`.exe`, `.o`, etc.)
- IDE-specific files (`.vscode/`, `.vs/`, etc.)
- Input/output files (`.elf`, `.z64`, etc.)
- User-specific configuration files

This ensures that only source code and build configuration files are tracked in version control.

Sources: [.gitignore:1-51]()