<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/fickling · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/fickle.py](fickling/fickle.py)

</details>



This document covers the fundamental systems that power fickling's pickle analysis and manipulation capabilities. This includes the opcode interpretation engine, AST generation system, and core data structures that enable both security analysis and code injection features.

For information about security analysis algorithms and threat detection, see [Security Analysis System](#2.2). For ML-specific security features, see [ML-Specific Security](#2.3). For runtime protection mechanisms, see [Runtime Protection Hooks](#2.4).

## System Overview

Fickling's core architecture centers around a sophisticated pickle processing engine that can parse, interpret, and manipulate Python pickle bytecode. The system operates by converting pickle opcodes into Abstract Syntax Trees (ASTs), enabling both security analysis and code generation capabilities.

```mermaid
graph TB
    subgraph "Input Processing"
        INPUT["Pickle Bytecode"]
        STREAM["make_stream()"]
        GENOPS["pickletools.genops()"]
    end
    
    subgraph "Core Engine"
        OPCODES["Opcode Classes"]
        PICKLED["Pickled Container"]
        INTERPRETER["Interpreter"]
        STACK["Stack[ast.expr]"]
        MEMORY["Memory Dict"]
    end
    
    subgraph "Output Generation"
        AST_MODULE["ast.Module"]
        PROPERTIES["ASTProperties"]
        BYTECODE["Modified Bytecode"]
    end
    
    INPUT --> STREAM
    STREAM --> GENOPS
    GENOPS --> OPCODES
    OPCODES --> PICKLED
    PICKLED --> INTERPRETER
    INTERPRETER --> STACK
    INTERPRETER --> MEMORY
    INTERPRETER --> AST_MODULE
    AST_MODULE --> PROPERTIES
    PICKLED --> BYTECODE
    
    style PICKLED fill:#ff6b6b
    style INTERPRETER fill:#4ecdc4
    style OPCODES fill:#45b7d1
```

**Core Architecture Data Flow**

Sources: [fickling/fickle.py:685-751](), [fickling/fickle.py:885-974]()

## Opcode System

The opcode system forms the foundation of pickle processing, providing a type-safe representation of pickle bytecode operations. Each opcode class corresponds to a specific pickle operation and knows how to interpret itself and generate equivalent Python AST nodes.

### Opcode Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        OPCODE["Opcode"]
        NOOP["NoOp"]
        CONSTANT["ConstantOpcode"]
        STACK_SLICE["StackSliceOpcode"]
        DYNAMIC["DynamicLength"]
    end
    
    subgraph "Concrete Opcodes"
        GLOBAL["Global"]
        REDUCE["Reduce"]
        MARK["Mark"]
        STOP["Stop"]
        UNICODE["Unicode/BinUnicode"]
        INT["Int/BinInt"]
        TUPLE["Tuple/TupleOne"]
        BUILD["Build"]
    end
    
    subgraph "Opcode Registry"
        OPCODES_BY_NAME["OPCODES_BY_NAME dict"]
        OPCODE_INFO["OPCODE_INFO_BY_NAME dict"]
    end
    
    OPCODE --> NOOP
    OPCODE --> CONSTANT
    OPCODE --> STACK_SLICE
    OPCODE --> DYNAMIC
    
    NOOP --> GLOBAL
    OPCODE --> REDUCE
    OPCODE --> MARK
    OPCODE --> STOP
    CONSTANT --> UNICODE
    CONSTANT --> INT
    STACK_SLICE --> TUPLE
    OPCODE --> BUILD
    
    OPCODE --> OPCODES_BY_NAME
    OPCODES_BY_NAME --> OPCODE_INFO
```

**Opcode Class Hierarchy and Registration System**

The opcode system uses automatic registration through metaclass behavior. When opcode classes are defined, they automatically register themselves in the `OPCODES_BY_NAME` dictionary based on their `name` attribute.

| Base Class | Purpose | Key Methods |
|------------|---------|-------------|
| `Opcode` | Base for all opcodes | `run()`, `encode()`, `__new__()` |
| `ConstantOpcode` | Represents constant values | `validate()`, `new()` |
| `StackSliceOpcode` | Processes stack slices to mark | `run()` with stack_slice parameter |
| `DynamicLength` | Variable-length encoding | `encode_length()`, `validate()` |

Sources: [fickling/fickle.py:51-142](), [fickling/fickle.py:221-260](), [fickling/fickle.py:300-324]()

### Opcode Instantiation and Execution

```mermaid
graph LR
    subgraph "Opcode Creation"
        GENOPS_DATA["genops() output"]
        OPCODE_NEW["Opcode.__new__()"]
        REGISTRY_LOOKUP["OPCODES_BY_NAME lookup"]
        CONCRETE_CLASS["Concrete Opcode Class"]
    end
    
    subgraph "Execution"
        INTERPRETER_STEP["Interpreter.step()"]
        OPCODE_RUN["opcode.run()"]
        STACK_UPDATE["Stack Manipulation"]
        AST_GENERATION["AST Node Creation"]
    end
    
    GENOPS_DATA --> OPCODE_NEW
    OPCODE_NEW --> REGISTRY_LOOKUP
    REGISTRY_LOOKUP --> CONCRETE_CLASS
    
    CONCRETE_CLASS --> INTERPRETER_STEP
    INTERPRETER_STEP --> OPCODE_RUN
    OPCODE_RUN --> STACK_UPDATE
    OPCODE_RUN --> AST_GENERATION
```

**Opcode Instantiation and Execution Flow**

The opcode system uses a factory pattern where `Opcode.__new__()` automatically selects the appropriate concrete class based on the opcode name from `pickletools`.

Sources: [fickling/fickle.py:97-108](), [fickling/fickle.py:944-959]()

## Pickled Container Class

The `Pickled` class serves as the primary container for pickle data and operations. It implements `MutableSequence[Opcode]` and provides both low-level opcode manipulation and high-level code injection capabilities.

### Core Data Structure

```mermaid
graph TB
    subgraph "Pickled Class"
        OPCODES_LIST["_opcodes: List[Opcode]"]
        AST_CACHE["_ast: ast.Module | None"]
        PROPERTIES_CACHE["_properties: ASTProperties | None"]
        INVALID_FLAG["_has_invalid_opcode: bool"]
    end
    
    subgraph "Key Methods"
        LOAD["load() - Parse bytecode"]
        DUMPS["dumps() - Generate bytecode"]
        INSERT_PYTHON["insert_python() - Code injection"]
        AST_PROPERTY["ast property - Get AST"]
        PROPERTIES_PROP["properties property - Get analysis"]
    end
    
    subgraph "Analysis Integration"
        IMPORTS["has_import property"]
        CALLS["has_call property"]
        UNSAFE_IMPORTS["unsafe_imports()"]
        NON_STD_IMPORTS["non_standard_imports()"]
    end
    
    OPCODES_LIST --> LOAD
    OPCODES_LIST --> DUMPS
    OPCODES_LIST --> INSERT_PYTHON
    AST_CACHE --> AST_PROPERTY
    PROPERTIES_CACHE --> PROPERTIES_PROP
    
    AST_PROPERTY --> IMPORTS
    AST_PROPERTY --> CALLS
    PROPERTIES_PROP --> UNSAFE_IMPORTS
    PROPERTIES_PROP --> NON_STD_IMPORTS
```

**Pickled Class Structure and Capabilities**

### Code Injection Methods

The `Pickled` class provides several methods for injecting arbitrary Python code into pickle files:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `insert_python()` | Insert eval/exec calls | `module`, `attr`, `run_first`, `use_output_as_unpickle_result` |
| `append_python()` | Append code at end | `module`, `attr`, `pop_result` |
| `insert_python_obj()` | Insert Python objects | `obj` (int, float, str, bytes, list, dict) |
| `insert_function_call_on_unpickled_object()` | Call function on result | `function_definition`, `compile_code` |

Sources: [fickling/fickle.py:422-490](), [fickling/fickle.py:493-516](), [fickling/fickle.py:528-627]()

## Interpreter System

The `Interpreter` class converts pickle opcodes into Python AST nodes by simulating the pickle virtual machine. It maintains a stack and memory system that mirrors pickle's execution model.

### Interpreter Architecture

```mermaid
graph TB
    subgraph "Interpreter State"
        STACK["Stack[ast.expr | MarkObject]"]
        MEMORY["memory: dict[int, ast.expr]"]
        MODULE_BODY["module_body: ModuleBody"]
        VAR_COUNTER["_var_counter: int"]
        OPCODES_ITER["_opcodes: Iterator[Opcode]"]
    end
    
    subgraph "Execution Methods"
        RUN["run() - Execute all opcodes"]
        STEP["step() - Execute one opcode"]
        NEW_VARIABLE["new_variable() - Create AST var"]
        TO_AST["to_ast() - Generate Module"]
    end
    
    subgraph "Output"
        AST_MODULE["ast.Module"]
        STATEMENTS["List[ast.stmt]"]
        RESULT_VAR["result variable"]
    end
    
    STACK --> STEP
    MEMORY --> STEP
    MODULE_BODY --> STEP
    VAR_COUNTER --> NEW_VARIABLE
    OPCODES_ITER --> STEP
    
    RUN --> STEP
    STEP --> NEW_VARIABLE
    TO_AST --> AST_MODULE
    AST_MODULE --> STATEMENTS
    STATEMENTS --> RESULT_VAR
```

**Interpreter Execution Architecture**

### Stack and Memory Management

The interpreter maintains separate stack and memory systems:

- **Stack**: Holds `ast.expr` nodes and `MarkObject` instances during execution
- **Memory**: Maps memo IDs to AST expressions for pickle's memoization feature
- **ModuleBody**: Collects AST statements as they are generated

```mermaid
graph LR
    subgraph "Stack Operations"
        PUSH["stack.append()"]
        POP["stack.pop()"]
        MARK_OBJ["MarkObject instances"]
    end
    
    subgraph "Memory Operations"
        MEMO_PUT["PUT/BINPUT opcodes"]
        MEMO_GET["GET/BINGET opcodes"]
        MEMO_DICT["memory[id] = expr"]
    end
    
    subgraph "AST Generation"
        NEW_VAR["new_variable()"]
        AST_ASSIGN["ast.Assign creation"]
        MODULE_APPEND["module_body.append()"]
    end
    
    PUSH --> MARK_OBJ
    POP --> NEW_VAR
    MEMO_PUT --> MEMO_DICT
    MEMO_GET --> MEMO_DICT
    NEW_VAR --> AST_ASSIGN
    AST_ASSIGN --> MODULE_APPEND
```

**Stack and Memory Management in Interpreter**

Sources: [fickling/fickle.py:885-974](), [fickling/fickle.py:819-857](), [fickling/fickle.py:859-883]()

## AST Properties Analysis

The `ASTProperties` class performs static analysis on generated AST to extract security-relevant information. It uses the visitor pattern to traverse AST nodes and collect import statements, function calls, and other potentially dangerous constructs.

### Analysis Capabilities

```mermaid
graph TB
    subgraph "ASTProperties Visitor"
        VISITOR["ast.NodeVisitor"]
        VISIT_IMPORT["visit_Import()"]
        VISIT_IMPORT_FROM["visit_ImportFrom()"]
        VISIT_CALL["visit_Call()"]
    end
    
    subgraph "Collected Data"
        IMPORTS_LIST["imports: List[ast.Import | ast.ImportFrom]"]
        CALLS_LIST["calls: List[ast.Call]"]
        NON_SETSTATE["non_setstate_calls: List[ast.Call]"]
        SAFE_IMPORTS["likely_safe_imports: set[str]"]
    end
    
    subgraph "Analysis Methods"
        IS_STD_MODULE["is_std_module()"]
        UNSAFE_CHECK["unsafe pattern detection"]
        STD_LIB_CHECK["stdlib_list integration"]
    end
    
    VISITOR --> VISIT_IMPORT
    VISITOR --> VISIT_IMPORT_FROM
    VISITOR --> VISIT_CALL
    
    VISIT_IMPORT --> IMPORTS_LIST
    VISIT_IMPORT_FROM --> IMPORTS_LIST
    VISIT_CALL --> CALLS_LIST
    VISIT_CALL --> NON_SETSTATE
    
    IS_STD_MODULE --> STD_LIB_CHECK
    IMPORTS_LIST --> UNSAFE_CHECK
    CALLS_LIST --> UNSAFE_CHECK
```

**AST Properties Analysis System**

The analysis identifies potentially dangerous patterns:

- **Unsafe imports**: `os`, `subprocess`, `sys`, `socket`, `eval`, etc.
- **Non-standard imports**: Modules not in Python's standard library
- **Function calls**: Distinguishes between `__setstate__` calls and other function calls

Sources: [fickling/fickle.py:326-348](), [fickling/fickle.py:754-807](), [fickling/fickle.py:43-44]()

## Key Abstractions and Design Patterns

### Factory Pattern for Opcodes
The opcode system uses a factory pattern where `Opcode.__new__()` automatically instantiates the correct concrete class based on the opcode name.

### Visitor Pattern for AST Analysis  
`ASTProperties` extends `ast.NodeVisitor` to traverse and analyze generated AST nodes.

### Mutable Sequence Protocol
`Pickled` implements `MutableSequence[Opcode]` to provide list-like operations for opcode manipulation.

### Lazy Evaluation
Both AST generation and properties analysis use lazy evaluation with caching to avoid redundant computation.

Sources: [fickling/fickle.py:1-1733]()

---

