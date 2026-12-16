<!-- source: DeepWiki mcp.deepwiki.com · repo P1sec/hermes-dec · page 5 Decompilation Pipeline · fetched 2026-11-16 -->

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/decompilation/defs.py](src/hermes_dec/decompilation/defs.py)
- [src/hermes_dec/decompilation/hbc_decompiler.py](src/hermes_dec/decompilation/hbc_decompiler.py)

</details>



This document provides a comprehensive overview of the multi-pass decompilation system in `hermes-dec`. The decompilation pipeline transforms Hermes bytecode into readable pseudo-JavaScript through a sequential series of analysis and transformation passes.

For detailed information about the core data structures used throughout the pipeline, see [Core Data Structures](#5.1). For implementation details of individual passes, see sections [Pass 1: Control Flow Analysis](#5.2) through [Pass 4: Closure Variable Naming](#5.5). For information about how the final code is generated and formatted, see [Code Generation and Output](#5.6).

## Pipeline Architecture

The decompilation pipeline is implemented as a four-pass sequential processing system. Each pass takes a `DecompiledFunctionBody` object as input, enriches it with additional information, and passes it to the next stage. The pipeline is coordinated by the `decompile_function()` function in `src/hermes_dec/decompilation/hbc_decompiler.py`, which invokes each pass in sequence [src/hermes_dec/decompilation/hbc_decompiler.py:39-79]().

### Pipeline Passes Overview

```mermaid
graph LR
    INPUT["HBCReader<br/>Parsed Bytecode"]
    INIT["Initialize<br/>DecompiledFunctionBody"]
    
    PASS1["pass1_set_metadata()<br/>Control Flow Analysis"]
    PASS2["pass2_transform_code()<br/>Code Transformation"]
    PASS3["pass3_parse_forin_loops()<br/>Loop Recognition"]
    PASS4["pass4_name_closure_vars()<br/>Variable Naming"]
    OUTPUT["output_code()<br/>Generate Output"]
    
    INPUT --> INIT
    INIT --> PASS1
    PASS1 --> PASS2
    PASS2 --> PASS3
    PASS3 --> PASS4
    PASS4 --> OUTPUT
    
    PASS1 -.->|"Populates:<br/>basic_blocks<br/>jump_targets<br/>exc_handlers"| PASS1
    PASS2 -.->|"Populates:<br/>statements<br/>(List[TokenString])"| PASS2
    PASS3 -.->|"Populates:<br/>nested_frames<br/>Modifies statements"| PASS3
    PASS4 -.->|"Populates:<br/>local_items<br/>Modifies statements"| PASS4
```

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:65-78](), [src/hermes_dec/decompilation/defs.py:120-154]()

| Pass | Function | Primary Purpose | Key Outputs |
|------|----------|-----------------|-------------|
| **Pass 1** | `pass1_set_metadata()` | Build control flow graph and identify basic blocks | `basic_blocks`, `jump_targets`, `jump_anchors`, `ret_anchors`, exception handler mappings |
| **Pass 2** | `pass2_transform_code()` | Convert bytecode instructions to token representations | `statements` (list of `TokenString` objects) |
| **Pass 3** | `pass3_parse_forin_loops()` | Identify and reconstruct for-in loop patterns | `nested_frames` containing loop boundaries |
| **Pass 4** | `pass4_name_closure_vars()` | Track environments and name closure variables | `local_items` with `Environment` objects, modified `statements` |

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:65-75]()

## Entry Point and State Management

The decompilation process begins with the `do_decompilation()` function [src/hermes_dec/decompilation/hbc_decompiler.py:97-115](), which initializes the global state and orchestrates the decompilation of all functions in the bytecode file.

### Decompilation State Objects

```mermaid
graph TB
    STATE["HermesDecompiler<br/>(Global State)"]
    READER["hbc_reader: HBCReader"]
    FUNCBODY["DecompiledFunctionBody<br/>(Per-Function State)"]
    
    STATE -->|"Contains"| READER
    STATE -->|"Tracks"| CALLDIRECT["calldirect_function_ids: Set[int]"]
    STATE -->|"Maintains"| INDENT["indent_level: int"]
    
    STATE -->|"Passed to"| FUNCBODY
    
    FUNCBODY -->|"References"| FUNCOBJ["function_object<br/>(from HBCReader)"]
    FUNCBODY -->|"Contains"| BLOCKS["basic_blocks: List[BasicBlock]"]
    FUNCBODY -->|"Contains"| STMTS["statements: List[TokenString]"]
    FUNCBODY -->|"Contains"| FRAMES["nested_frames: List[NestedFrame]"]
    FUNCBODY -->|"Contains"| ENVS["local_items: Dict[int, Environment]"]
```

**Sources:** [src/hermes_dec/decompilation/defs.py:22-33](), [src/hermes_dec/decompilation/defs.py:120-154]()

The `HermesDecompiler` class serves as a container for global state shared across all function decompilations [src/hermes_dec/decompilation/defs.py:22-33](). It holds:

- **`hbc_reader`**: The `HBCReader` instance containing the parsed bytecode file.
- **`calldirect_function_ids`**: A set tracking which functions are called via `CallDirect` instructions, requiring decompilation [src/hermes_dec/decompilation/hbc_decompiler.py:104-113]().
- **`indent_level`**: Current indentation level for output formatting [src/hermes_dec/decompilation/defs.py:33]().

The `DecompiledFunctionBody` class represents the state for a single function being decompiled [src/hermes_dec/decompilation/defs.py:120-154](). It accumulates information through the pipeline passes:

- **Metadata**: `function_id`, `function_name`, `function_object`, `is_global`, `is_closure`, `is_async`, `is_generator`.
- **Control Flow**: `basic_blocks`, `jump_anchors`, `jump_targets`, exception handler information.
- **Intermediate Representation**: `statements` (list of `TokenString` objects containing tokens).
- **High-Level Structures**: `nested_frames` for loops, `local_items` for environment tracking.
- **Closure Information**: `parent_environment`, `environment_id`.

**Sources:** [src/hermes_dec/decompilation/defs.py:22-33](), [src/hermes_dec/decompilation/defs.py:120-154]()

## Function Processing Workflow

The `decompile_function()` function orchestrates the complete decompilation of a single function by initializing state, invoking passes, and generating output [src/hermes_dec/decompilation/hbc_decompiler.py:39-79]().

```mermaid
graph TD
    START["decompile_function(state, function_id, **kwargs)"]
    
    INIT["Initialize DecompiledFunctionBody"]
    SETFUNC["Set function_object from HBCReader"]
    SETGLOBAL["Set is_global flag"]
    SETKWARGS["Apply kwargs (is_closure, etc.)"]
    GETEXC["Get exception handlers if present"]
    
    P1["pass1_set_metadata(state, dehydrated)"]
    P2["pass2_transform_code(state, dehydrated)"]
    P3["pass3_parse_forin_loops(state, dehydrated)"]
    P4["pass4_name_closure_vars(state, dehydrated)"]
    
    OUT["dehydrated.output_code(state)"]
    END["Return"]
    
    START --> INIT
    INIT --> SETFUNC
    SETFUNC --> SETGLOBAL
    SETGLOBAL --> SETKWARGS
    SETKWARGS --> GETEXC
    GETEXC --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> OUT
    OUT --> END
```

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:39-79]()

### Initialization Phase

The function begins by creating a `DecompiledFunctionBody` instance and populating it with basic metadata [src/hermes_dec/decompilation/hbc_decompiler.py:41-47]():

```python
dehydrated = DecompiledFunctionBody()
dehydrated.function_id = function_id
dehydrated.function_object = state.hbc_reader.function_headers[function_id]
dehydrated.is_global = (
    function_id == state.hbc_reader.header.globalCodeIndex
)
```

The `**kwargs` parameter allows passing additional context when decompiling nested closures, such as `parent_environment`, `environment_id`, `is_closure`, `is_generator`, and `is_async` flags [src/hermes_dec/decompilation/hbc_decompiler.py:51-52]().

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:41-62]()

## Pass 1: Control Flow Analysis

The first pass analyzes the bytecode instructions to identify control flow structures and build a control flow graph (CFG) represented as `BasicBlock` objects.

For details, see [Pass 1: Control Flow Analysis](#5.2).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:66](), [src/hermes_dec/decompilation/defs.py:43-101]()

## Pass 2: Code Transformation

Pass 2 iterates through all bytecode instructions and transforms each into a `TokenString` containing a sequence of `Token` objects. This creates an intermediate representation that preserves semantic information.

For details, see [Pass 2: Code Transformation](#5.3).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:69](), [src/hermes_dec/decompilation/defs.py:154]()

## Pass 3: Loop Recognition

Pass 3 identifies for-in loop patterns in the token stream by recognizing the specific instruction sequences (like `GetPNameList` and `GetNextPName`) that the Hermes compiler generates for `for...in` loops.

For details, see [Pass 3: Loop Recognition](#5.4).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:72](), [src/hermes_dec/decompilation/defs.py:152]()

## Pass 4: Closure Variable Naming

Pass 4 tracks environment objects and generates human-readable names for closure-captured variables. It processes environment-related tokens and replaces register-based environment operations with named variable references.

For details, see [Pass 4: Closure Variable Naming](#5.5).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:75](), [src/hermes_dec/decompilation/defs.py:114-118]()

## Output Generation

After all passes complete, `output_code()` generates the final decompiled output by traversing the statement list and rendering tokens to text with appropriate formatting and indentation [src/hermes_dec/decompilation/defs.py:157-211]().

For details, see [Code Generation and Output](#5.6).

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:78](), [src/hermes_dec/decompilation/defs.py:157-211]()

## Multi-Function Processing

The complete decompilation process handles multiple functions through the `do_decompilation()` workflow [src/hermes_dec/decompilation/hbc_decompiler.py:97-115]().

```mermaid
graph TD
    START["do_decompilation(state, file_handle)"]
    
    READ["state.hbc_reader.read_whole_file()"]
    
    INIT["Initialize calldirect_function_ids = set()"]
    
    GLOBAL["Decompile global function"]
    
    TRACK["During decompilation:<br/>CallDirect instructions add to<br/>calldirect_function_ids"]
    
    LOOP["For each function_id in<br/>sorted(calldirect_function_ids)"]
    
    DECOMP["decompile_function(state, function_id)"]
    
    START --> READ
    READ --> INIT
    INIT --> GLOBAL
    GLOBAL --> TRACK
    TRACK --> LOOP
    LOOP --> DECOMP
    DECOMP --> LOOP
```

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:97-115]()

The decompilation process:

1. **Parses the entire HBC file** using `HBCReader.read_whole_file()` [src/hermes_dec/decompilation/hbc_decompiler.py:102]().
2. **Decompiles the global function** (specified by `header.globalCodeIndex`) [src/hermes_dec/decompilation/hbc_decompiler.py:106-109]().
3. **Tracks direct calls**: Whenever a `CallDirect` instruction is encountered during Pass 2, the target function ID is added to `state.calldirect_function_ids` [src/hermes_dec/decompilation/hbc_decompiler.py:104]().
4. **Iterates through discovered functions**: After global decompilation, it iterates through `calldirect_function_ids` and decompiles each referenced function [src/hermes_dec/decompilation/hbc_decompiler.py:112-113]().

**Sources:** [src/hermes_dec/decompilation/hbc_decompiler.py:97-115]()

---

