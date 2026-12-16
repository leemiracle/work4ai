<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64Recomp · page 2 Core Recompilation Engine · fetched 2026-11-16 -->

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

