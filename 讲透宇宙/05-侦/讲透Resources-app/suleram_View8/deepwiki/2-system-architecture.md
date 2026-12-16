<!-- source: DeepWiki mcp.deepwiki.com · repo suleram/View8 · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Parser/shared_function_info.py](Parser/shared_function_info.py)
- [README.md](README.md)
- [Simplify/simplify.py](Simplify/simplify.py)
- [Translate/jump_blocks.py](Translate/jump_blocks.py)

</details>



This document describes the overall architecture of the View8 system, outlining its primary components and how they interact to decompile V8 bytecode cache files into readable JavaScript-like code. For information about using View8, see [Overview](#1). For details about specific subsystems, refer to the [Parser System](#3), [Translation System](#4), or [Simplification System](#5) documentation.

## 1. High-Level System Components

View8 follows a pipeline architecture with three main processing subsystems that work in sequence to transform bytecode into readable code:

```mermaid
graph TD
    subgraph "View8 System"
        EntryPoint["view8.py Entry Point"]
        
        subgraph "Version Detection"
            VersionDetector["VersionDetector.exe"]
        end
        
        subgraph "Parser System"
            CacheParser["parse_v8cache.py"]
            SFIParser["sfi_file_parser.py"]
            SFI["SharedFunctionInfo"]
        end
        
        subgraph "Translation System"
            TranslateEngine["translate.py"]
            JumpBlocks["jump_blocks.py"]
            TranslateTable["translate_table.py"]
        end
        
        subgraph "Simplification System"
            SimplifyEngine["simplify.py"]
            ContextStack["function_context_stack.py"]
            GlobalScopeReplace["global_scope_replace.py"]
        end
    end
    
    EntryPoint --> CacheParser
    CacheParser --> VersionDetector
    CacheParser --> SFIParser
    SFIParser --> SFI
    SFI --> TranslateEngine
    TranslateEngine --> TranslateTable
    TranslateEngine --> JumpBlocks
    SFI --> SimplifyEngine
    SimplifyEngine --> ContextStack
    SimplifyEngine --> GlobalScopeReplace
```

Sources: [Parser/shared_function_info.py](), [Translate/jump_blocks.py](), [Simplify/simplify.py](), [README.md]()

## 2. Processing Pipeline

The View8 system processes V8 bytecode files through a linear sequence of operations that transform the low-level bytecode into a more readable JavaScript-like syntax:

```mermaid
flowchart LR
    Input["V8 Cache File"] --> A["Version Detection"]
    A --> B["Disassembly"]
    B --> C["Parse SharedFunctionInfo"]
    C --> D["Translate Bytecode"]
    D --> E["Convert Jumps to Logical Flow"]
    E --> F["Simplify Code"]
    F --> G["Replace Global Scope References"]
    G --> Output["Decompiled JavaScript-like Code"]
    
    subgraph "Parser"
        B
        C
    end
    
    subgraph "Translation"
        D
        E
    end
    
    subgraph "Simplification"
        F
        G
    end
```

Sources: [Parser/shared_function_info.py:52-54](), [README.md:1-2]()

## 3. Core Data Structures

The View8 system utilizes several key data structures to represent and process bytecode:

### 3.1 Shared Function Information

The `SharedFunctionInfo` class is the primary data model representing a function extracted from V8 bytecode:

```mermaid
classDiagram
    class SharedFunctionInfo {
        +string name
        +string declarer
        +string function_header
        +int argument_count
        +int register_count
        +List~CodeLine~ code
        +List const_pool
        +Dict exception_table
        +translate_bytecode()
        +simplify_bytecode()
        +decompile()
        +export()
    }
    
    class CodeLine {
        +string v8_opcode
        +string line_num
        +string v8_instruction
        +string translated
        +string decompiled
        +boolean visible
    }
    
    SharedFunctionInfo "1" *-- "*" CodeLine
```

Sources: [Parser/shared_function_info.py:15-25](), [Parser/shared_function_info.py:5-12]()

### 3.2 Code Representation

View8 uses the `CodeLine` class to represent each line of bytecode and its corresponding translated and decompiled representations:

| Attribute | Description |
|-----------|-------------|
| `v8_opcode` | The original V8 opcode |
| `line_num` | The line number in the original bytecode |
| `v8_instruction` | The full V8 instruction text |
| `translated` | The intermediate translated representation |
| `decompiled` | The final decompiled JavaScript-like code |
| `visible` | Flag to determine if the line should be included in the output |

Sources: [Parser/shared_function_info.py:5-12](), [Translate/jump_blocks.py:1-8]()

## 4. Control Flow Translation

The most complex part of View8 is the translation of bytecode jumps into logical control flow structures. This is primarily handled by the `JumpBlocks` class in [Translate/jump_blocks.py]().

```mermaid
graph TD
    subgraph "Jump Block Processing"
        Init["Initialize JumpBlocks<br/>with code and jump_table"]
        GetJumps["Get all jumps and sort by<br/>start and end offsets"]
        Process["Process jumps by type"]
        
        subgraph "Jump Types"
            Loops["Handle Loops<br/>(while blocks)"]
            Exceptions["Handle Exceptions<br/>(try-catch blocks)"]
            If["Handle If Statements<br/>(if-else blocks)"]
            Switch["Handle Switches<br/>(switch-case blocks)"]
            JSReceiver["Remove IfJSReceiver<br/>(unnecessary type checks)"]
        end
        
        ExpandCode["Expand code lines<br/>for final output"]
    end
    
    Init --> GetJumps
    GetJumps --> Process
    Process --> Loops
    Process --> Exceptions
    Process --> If
    Process --> Switch
    Process --> JSReceiver
    Loops --> ExpandCode
    Exceptions --> ExpandCode
    If --> ExpandCode
    Switch --> ExpandCode
    JSReceiver --> ExpandCode
```

Sources: [Translate/jump_blocks.py:11-424]()

### 4.1 Jump Block Types

The `JumpBlocks` class handles different types of control flow constructs:

| Jump Type | Handler Method | Description |
|-----------|---------------|-------------|
| `Loop` | `handle_loop` | Converts loop jumps to `while (true)` blocks with appropriate `break` and `continue` statements |
| `Exception` | `handle_exception` | Converts exception jumps to `try/catch` blocks |
| `If` | `handle_if` | Processes conditional jumps into `if/else` statements |
| `IntSwitch` | `handle_int_switch` | Converts integer switch jumps to `switch/case` statements |
| `Jump` | `handle_jump` | Handles unconditional jumps |

Sources: [Translate/jump_blocks.py:410-415](), [Translate/jump_blocks.py:121-374]()

## 5. Code Simplification Process

After translating bytecode to structured code, View8 applies simplification to make the code more readable. This is handled by the `SimplifyCode` class in [Simplify/simplify.py]().

```mermaid
graph TD
    subgraph "Simplification System"
        Init["Initialize SimplifyCode<br/>with function information"]
        BlockSimplify["simplify_block<br/>Process code blocks recursively"]
        LineSimplify["simplify_line<br/>Process individual lines"]
        
        subgraph "Line Processing"
            ContextChange["Handle context changes<br/>(Push/Pop Context)"]
            ReplaceScope["Replace scope references<br/>with actual indices"]
            ReplaceReg["Replace registers<br/>with constant values"]
            TrackRegisters["Track register assignments<br/>and dependencies"]
        end
        
        OutputCode["Output simplified code"]
    end
    
    Init --> BlockSimplify
    BlockSimplify --> LineSimplify
    LineSimplify --> ContextChange
    LineSimplify --> ReplaceScope
    LineSimplify --> ReplaceReg
    LineSimplify --> TrackRegisters
    LineSimplify --> BlockSimplify
    BlockSimplify --> OutputCode
```

Sources: [Simplify/simplify.py:94-250](), [Simplify/simplify.py:253-258]()

### 5.1 Register Management

The simplification process tracks register values and uses them to replace temporary registers with their actual values:

| Concept | Description |
|---------|-------------|
| `Register` class | Tracks value, initialization index, and overwrite status of registers |
| `reg_scope` | Dictionary mapping register names to their values in the current scope |
| `prev_reg_scope` | Register values from the parent scope |
| Constant detection | Determines if a register holds a constant value that can be inlined |
| Context tracking | Manages function context stack and scope references |

Sources: [Simplify/simplify.py:87-91](), [Simplify/simplify.py:29-46](), [Simplify/simplify.py:159-177]()

## 6. System Workflow

The following sequence diagram illustrates how the different components of View8 interact during the decompilation process:

```mermaid
sequenceDiagram
    actor User
    participant EntryPoint as "view8.py"
    participant Parser as "Parser System"
    participant Translator as "Translation System"
    participant Simplifier as "Simplification System"
    
    User->>EntryPoint: Run with input file
    EntryPoint->>Parser: process file
    
    Parser->>Parser: Detect V8 version
    Parser->>Parser: Run disassembler binary
    Parser->>Parser: Parse into SharedFunctionInfo objects
    Parser-->>EntryPoint: Return parsed functions
    
    loop For each function
        EntryPoint->>Translator: translate_bytecode(function)
        Translator->>Translator: Process bytecode instructions
        Translator->>Translator: Build jump table
        Translator->>Translator: Convert jumps to logical flow
        Translator-->>EntryPoint: Return translated code
        
        EntryPoint->>Simplifier: simplify_translated_bytecode(function)
        Simplifier->>Simplifier: Process code blocks recursively
        Simplifier->>Simplifier: Replace registers with constants
        Simplifier->>Simplifier: Handle context changes
        Simplifier-->>EntryPoint: Return simplified code
    end
    
    EntryPoint->>User: Write output file
```

Sources: [Parser/shared_function_info.py:52-54](), [README.md:18-46]()

## 7. Component Responsibilities

| Component | Primary Class/Function | Responsibility |
|-----------|------------------------|----------------|
| Version Detection | `VersionDetector.exe` | Detects V8 bytecode version for compatibility |
| Parser System | `SharedFunctionInfo` | Parses disassembled bytecode into structured data |
| Translation System | `translate_bytecode()` | Translates bytecode into intermediate code |
| Jump Block Processor | `JumpBlocks.convert()` | Converts jumps to logical control structures |
| Simplification System | `SimplifyCode.simplify_block()` | Simplifies intermediate code to readable form |

Sources: [Parser/shared_function_info.py:37-41](), [Translate/jump_blocks.py:409-424](), [Simplify/simplify.py:222-250]()

## 8. Architectural Benefits

The View8 system architecture offers several advantages:

1. **Separation of Concerns**: Each subsystem has a distinct responsibility, making the codebase more maintainable.
2. **Pipeline Processing**: The linear processing pipeline makes it easy to understand the flow of data through the system.
3. **Modular Design**: Components can be enhanced or replaced independently without affecting the entire system.
4. **Version Compatibility**: The version detection mechanism ensures compatibility with different V8 versions.
5. **Structured Representation**: The `SharedFunctionInfo` model provides a clear representation of V8 functions.

Sources: [README.md:1-16](), [Parser/shared_function_info.py:15-72]()

---

