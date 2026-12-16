<!-- source: DeepWiki mcp.deepwiki.com · repo munificent/craftinginterpreters · page 4 C Implementation (clox) · fetched 2026-11-17 -->

# C Implementation (clox)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/a-virtual-machine.md](book/a-virtual-machine.md)
- [book/chunks-of-bytecode.md](book/chunks-of-bytecode.md)
- [c/chunk.h](c/chunk.h)
- [c/compiler.c](c/compiler.c)
- [c/compiler.h](c/compiler.h)
- [c/debug.c](c/debug.c)
- [c/memory.c](c/memory.c)
- [c/object.c](c/object.c)
- [c/object.h](c/object.h)
- [c/table.c](c/table.c)
- [c/table.h](c/table.h)
- [c/vm.c](c/vm.c)
- [c/vm.h](c/vm.h)
- [note/log.txt](note/log.txt)
- [site/a-virtual-machine.html](site/a-virtual-machine.html)
- [site/chunks-of-bytecode.html](site/chunks-of-bytecode.html)

</details>



This page provides an overview of the C implementation of the Lox programming language, known as clox. Unlike the Java implementation (jlox) described in [Java Implementation (jlox)](#3), clox is a bytecode virtual machine implementation designed for performance. This document explains the architecture, key components, and implementation details of clox.

## Overview

clox is a bytecode virtual machine implementation of the Lox language written in C. It follows a two-step approach:
1. Compilation: Source code is compiled to an intermediate bytecode representation
2. Execution: The bytecode is executed by a virtual machine

This approach offers significant performance advantages over jlox's tree-walking interpreter approach. For example, a recursive Fibonacci calculation that might take jlox over a minute could run in under a second in clox.

## System Architecture

```mermaid
flowchart TB
    SourceCode["Source Code"] --> Scanner["Scanner"]
    Scanner -->|"Tokens"| Compiler["Compiler"]
    Compiler -->|"Bytecode"| VM["Virtual Machine"]
    VM --> Result["Execution Result"]
    
    VM --> GC["Garbage Collector"]
    GC --> VM
    
    subgraph CompilerInternals["Compiler Internals"]
        direction TB
        Parse["Parse"] --> Expression["expression()"]
        Expression --> Statement["statement()"]
        Statement --> Declaration["declaration()"]
    end
    
    subgraph VMExecution["VM Execution"]
        direction TB
        Run["run()"] --> ReadByte["READ_BYTE()"]
        ReadByte --> Dispatch["Instruction Dispatch"]
        Dispatch --> StackOps["Stack Operations"]
    end
```

Sources: [c/compiler.c](), [c/vm.c](), [c/object.c]()

The architecture provides several advantages:
1. **Memory efficiency**: Bytecode is a more compact representation than an AST
2. **Execution speed**: Bytecode instructions execute faster than walking a tree
3. **Cache-friendly**: Sequential bytecode instructions have better memory locality

## Bytecode Representation

At the core of clox is the bytecode representation, defined primarily in the Chunk structure.

```mermaid
classDiagram
    class Chunk {
        int count
        int capacity
        uint8_t* code
        int* lines
        ValueArray constants
    }
    
    class ValueArray {
        int capacity
        int count
        Value* values
    }
    
    class Value {
        ValueType type
        union data
    }
    
    Chunk --> ValueArray : contains
    ValueArray --> Value : contains many
```

Sources: [c/chunk.h:10-120]()

A `Chunk` represents a sequence of bytecode instructions. Each instruction consists of an operation code (OpCode) followed by zero or more operand bytes. The `code` array stores these bytes sequentially.

The OpCodes are defined in [c/chunk.h:11-103]() and include operations for:
- Loading constants (OP_CONSTANT)
- Arithmetic operations (OP_ADD, OP_SUBTRACT, etc.)
- Variable manipulation (OP_GET_LOCAL, OP_SET_GLOBAL, etc.)
- Control flow (OP_JUMP, OP_LOOP, etc.)
- Function calls (OP_CALL, OP_CLOSURE)
- Object operations (OP_GET_PROPERTY, OP_METHOD, etc.)

The `constants` field in Chunk stores a table of constant values used by the bytecode. When an instruction needs to reference a constant (like a number or string), it uses an index into this table.

The `lines` array maintains a mapping from instruction offsets to source line numbers, which is essential for error reporting.

## Virtual Machine

The Virtual Machine (VM) is responsible for executing the bytecode, defined in `vm.h` and `vm.c`.

```mermaid
classDiagram
    class VM {
        CallFrame frames[FRAMES_MAX]
        int frameCount
        Value stack[STACK_MAX]
        Value* stackTop
        Table globals
        Table strings
        Obj* objects
        ObjUpvalue* openUpvalues
        size_t bytesAllocated
        size_t nextGC
    }
    
    class CallFrame {
        ObjClosure* closure
        uint8_t* ip
        Value* slots
    }
    
    VM --> CallFrame : contains many
```

Sources: [c/vm.h:28-82](), [c/vm.c:28-148]()

The VM is stack-based, meaning operations primarily work with values on a stack. The `stack` array stores these values, with `stackTop` pointing to the next available slot.

The instruction pointer (`ip` in each CallFrame) keeps track of the current instruction being executed. As each instruction is processed, the VM:
1. Reads the next instruction byte
2. Dispatches to the appropriate handler based on the opcode
3. Manipulates the stack and other VM state according to the instruction
4. Advances the instruction pointer

```mermaid
flowchart LR
    subgraph VirtualMachine["Virtual Machine Execution"]
        direction TB
        IP["Instruction Pointer"] --> Decode["Decode Instruction"]
        Decode --> Execute["Execute Instruction"]
        Execute --> Advance["Advance IP"]
        Advance --> IP
        
        Execute --> Push["Push to Stack"]
        Execute --> Pop["Pop from Stack"]
    end
    
    subgraph ValueStack["Value Stack"]
        direction TB
        Value1["Value n"] --> Value2["Value n-1"]
        Value2 --> ValueBottom["..."]
    end
    
    Push --> ValueStack
    Pop --> Execute
```

Sources: [c/vm.c:395-872]()

The main execution loop is in the `run()` function in `vm.c`. It uses a big switch statement to handle different opcodes.

Call frames (`frames` array) represent active function calls. Each frame contains:
- A pointer to the closure being executed
- The instruction pointer within that closure's code
- A pointer to the base of the frame's stack slots

Other important VM components include:
- `globals`: A hash table storing global variables
- `strings`: A hash table for string interning
- `objects`: A linked list of all heap-allocated objects
- `openUpvalues`: A list of upvalues for closures

## Compiler

The compiler translates Lox source code into bytecode. Unlike many language implementations that separate lexing, parsing, and code generation into distinct phases, clox uses a single-pass compiler that performs all these tasks in one go.

```mermaid
flowchart TB
    Source["Source Code"] --> Scanner["Scanner"]
    Scanner -->|"Tokens"| Parser["Parser"]
    Parser --> Expression["Expression Parsing"]
    Expression --> Statement["Statement Compilation"]
    Statement --> EmitCode["Code Emission"]
    EmitCode --> Chunk["Bytecode Chunk"]
    
    subgraph ParsingStrategy["Pratt Parsing"]
        direction TB
        ParsePrecedence["parsePrecedence()"] --> PrefixRule["Prefix Rule"]
        ParsePrecedence --> InfixRule["Infix Rule"]
        PrefixRule --> EmitInstruction["Emit Instructions"]
        InfixRule --> EmitInstruction
    end
```

Sources: [c/compiler.c:24-34](), [c/compiler.c:52-65](), [c/compiler.c:410-411]()

Key components of the compiler include:

1. **Parser State**: Tracks the current and previous tokens, error states, and panic mode for error recovery
2. **Precedence Rules**: Define how expressions are parsed based on operator precedence
3. **Local Variables**: Managed in a stack-like array for efficient access
4. **Emitter Functions**: Generate bytecode instructions for the parsed constructs

The parsing strategy is based on Vaughan Pratt's "top-down operator precedence parsing," which is particularly well-suited for expression-oriented languages like Lox. The `parsePrecedence()` function is the heart of this approach, handling the parsing of expressions with different precedence levels.

## Object System

clox uses a flexible object system to represent different types of runtime values. All objects share a common header but have type-specific data.

```mermaid
classDiagram
    class Obj {
        ObjType type
        bool isMarked
        Obj* next
    }
    
    class ObjString {
        Obj obj
        int length
        char* chars
        uint32_t hash
    }
    
    class ObjFunction {
        Obj obj
        int arity
        int upvalueCount
        Chunk chunk
        ObjString* name
    }
    
    class ObjClosure {
        Obj obj
        ObjFunction* function
        ObjUpvalue** upvalues
        int upvalueCount
    }
    
    class ObjClass {
        Obj obj
        ObjString* name
        Table methods
    }
    
    class ObjInstance {
        Obj obj
        ObjClass* klass
        Table fields
    }
    
    Obj <|-- ObjString
    Obj <|-- ObjFunction
    Obj <|-- ObjClosure
    Obj <|-- ObjClass
    Obj <|-- ObjInstance
```

Sources: [c/object.h:64-178](), [c/object.c:13-254]()

The object types include:
- **Strings** (`ObjString`): Immutable sequences of characters
- **Functions** (`ObjFunction`): Chunks of bytecode with metadata
- **Closures** (`ObjClosure`): Functions that capture variables from their enclosing scopes
- **Classes** (`ObjClass`): Templates for creating instances
- **Instances** (`ObjInstance`): Objects with fields and methods
- **Bound Methods** (`ObjBoundMethod`): Methods attached to specific instances
- **Upvalues** (`ObjUpvalue`): References to variables in outer scopes
- **Natives** (`ObjNative`): C functions callable from Lox

Each object type has specific allocation, manipulation, and garbage collection behavior.

## Memory Management

clox uses a mark-sweep garbage collector to manage memory:

```mermaid
flowchart TB
    Allocate["Object Allocation"] -->|"fills memory"| Collect["Garbage Collection"]
    Collect -->|"identifies unused"| Free["Object Freeing"]
    Free -->|"makes space"| Allocate
    
    subgraph MarkAndSweep["Mark and Sweep Process"]
        direction TB
        MarkRoots["Mark Roots"] --> Trace["Trace References"]
        Trace --> Sweep["Sweep Unmarked Objects"]
    end
    
    subgraph Roots["Root Objects"]
        Stack["VM Stack"] --> MarkRoots
        Globals["Global Variables"] --> MarkRoots
        CallFrames["Call Frames"] --> MarkRoots
        OpenUpvalues["Open Upvalues"] --> MarkRoots
    end
```

Sources: [c/memory.c:19-349]()

The garbage collection process:
1. **Mark Phase**: Starting from "root" objects (those directly accessible from the VM), mark all reachable objects
2. **Sweep Phase**: Free any objects that weren't marked

The marking process is implemented in several functions:
- `markRoots()`: Marks all directly accessible objects
- `markObject()`: Marks a single object
- `markValue()`: Marks a value if it's an object
- `blackenObject()`: Recursively marks all objects referenced by an object

The sweep phase is implemented in `sweep()`, which traverses the linked list of all objects and frees those that aren't marked.

To make the garbage collector more efficient, objects are stored in a linked list, and the VM keeps track of the total amount of allocated memory to trigger collection at appropriate times. The growth factor for the heap is defined in [c/memory.c:20]().

## Hash Tables

Hash tables are used extensively in clox for:
- Global variable storage
- String interning
- Instance fields
- Class methods

```mermaid
classDiagram
    class Table {
        int count
        int capacity
        Entry* entries
    }
    
    class Entry {
        ObjString* key
        Value value
    }
    
    Table --> Entry : contains many
```

Sources: [c/table.h:8-19](), [c/table.c:10-213]()

The hash table implementation uses linear probing for collision resolution and supports tombstone entries for deletion. The string hash function uses a variation of FNV-1a, implemented in [c/table.c:136-143]().

A key optimization is string interning: by ensuring that equal strings are represented by the same object, string equality can be checked by simply comparing pointers. This is implemented in the `tableFindString()` function in [c/table.c:164-193]().

## Value Representation

Values in clox need to represent different types (numbers, booleans, nil, objects) efficiently:

```mermaid
classDiagram
    class Value {
        ValueType type
        union { bool boolean, double number, Obj* obj }
    }
    
    class ValueType {
        <<enumeration>>
        VAL_BOOL
        VAL_NIL
        VAL_NUMBER
        VAL_OBJ
    }
    
    Value --> ValueType : has
```

Each Value stores a type tag and the actual value in a union. This allows the VM to check a value's type before attempting operations and to perform appropriate type-specific handling.

## Debugging Facilities

clox includes debugging capabilities to help understand what's happening during execution:

1. **Chunk Disassembly**: Converts bytecode back to a human-readable form in [c/debug.c:12-18]()
2. **Instruction Tracing**: Optionally prints each instruction as it's executed in [c/vm.c:450-474]()
3. **Stack Visualization**: Shows the stack contents during execution in [c/vm.c:452-459]()
4. **Line Number Tracking**: Maps bytecode instructions back to source code lines in [c/debug.c:69-75]()

The disassembly functionality is particularly useful for understanding the compiled bytecode. The `disassembleChunk()` function in [c/debug.c:12-18]() prints out each instruction in a chunk, and `disassembleInstruction()` in [c/debug.c:67-228]() handles the details of displaying individual instructions.

## Conclusion

clox represents a significant improvement in performance over jlox while maintaining the complete semantics of the Lox language. Its bytecode-based approach provides both execution speed and memory efficiency advantages.

The modular design makes clox a good foundation for further language experimentation and extension, with clearly separated components for compilation, execution, and memory management.

---

