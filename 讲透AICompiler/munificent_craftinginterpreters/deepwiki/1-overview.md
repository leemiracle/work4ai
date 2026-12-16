<!-- source: DeepWiki mcp.deepwiki.com · repo munificent/craftinginterpreters · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [book/a-map-of-the-territory.md](book/a-map-of-the-territory.md)
- [book/introduction.md](book/introduction.md)
- [book/the-lox-language.md](book/the-lox-language.md)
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
- [site/a-map-of-the-territory.html](site/a-map-of-the-territory.html)
- [site/introduction.html](site/introduction.html)
- [site/the-lox-language.html](site/the-lox-language.html)
- [tool/bin/test.dart](tool/bin/test.dart)
- [tool/lib/src/mustache.dart](tool/lib/src/mustache.dart)
- [tool/lib/src/page_parser.dart](tool/lib/src/page_parser.dart)
- [tool/lib/src/term.dart](tool/lib/src/term.dart)
- [tool/pubspec.lock](tool/pubspec.lock)
- [tool/pubspec.yaml](tool/pubspec.yaml)

</details>



This document provides a comprehensive overview of the Crafting Interpreters repository, which contains two complete implementations of the Lox programming language along with the source for the "Crafting Interpreters" book. The repository demonstrates how to build interpreters from scratch using two different approaches: a tree-walk interpreter in Java (jlox) and a bytecode virtual machine in C (clox).

For detailed information about the Lox language itself, see [The Lox Language](#2). For specific implementation details, refer to the [Java Implementation (jlox)](#3) or [C Implementation (clox)](#4) documentation.

## Repository Structure

The repository is organized into several main components:

- `book/`: Markdown source files for the book content
- `java/`: Source code for the Java implementation (jlox)
- `c/`: Source code for the C implementation (clox)
- `site/`: Generated HTML files for the published book
- `tool/`: Build system written in Dart

Sources: [README.md:1-66]()

## The Lox Language

Lox is a dynamically-typed, garbage-collected programming language with C-like syntax. It supports variables, functions, classes, inheritance, and closures. The language was designed to be small enough to implement in a book but complete enough to demonstrate key programming language concepts.

Key language features include:

- **Data Types**: Numbers, strings, Booleans, nil, functions, classes, and instances
- **Expressions**: Arithmetic, comparison, logical operators, etc.
- **Statements**: Variable declarations, control flow, functions, classes
- **Object-Oriented Programming**: Classes, methods, inheritance
- **First-class Functions**: Functions can be passed as arguments and stored in variables
- **Closures**: Functions capture and remember their surrounding lexical scope

```mermaid
graph TD
    subgraph "Lox Syntax Elements"
        Expressions["Expressions"] --> Literals["Literals\n(numbers, strings, etc.)"]
        Expressions --> Operators["Operators\n(arithmetic, comparison, etc.)"]
        Expressions --> FunctionCalls["Function Calls"]
        
        Statements["Statements"] --> VariableDeclarations["Variable Declarations"]
        Statements --> ControlFlow["Control Flow\n(if, while, for)"]
        Statements --> FunctionDeclarations["Function Declarations"]
        Statements --> ClassDeclarations["Class Declarations"]
        Statements --> Print["Print Statements"]
    end
```

Sources: [site/the-lox-language.html:110-326](), [book/the-lox-language.md:5-235]()

## Implementation Approaches

The repository contains two distinct implementations of Lox:

### jlox - Tree-walk Interpreter (Java)

The Java implementation is a classic tree-walk interpreter that:
1. Scans source code into tokens
2. Parses tokens into an Abstract Syntax Tree (AST)
3. Resolves variables
4. Directly interprets the AST by walking the tree

### clox - Bytecode Virtual Machine (C)

The C implementation is a bytecode virtual machine that:
1. Scans source code into tokens
2. Compiles directly to bytecode (without building an explicit AST)
3. Executes the bytecode in a virtual machine
4. Manages memory using a mark-sweep garbage collector

```mermaid
graph LR
    subgraph "Implementation Comparison"
        subgraph "jlox (Java)"
            jSource["Source Code"] --> jScanner["Scanner"]
            jScanner --> jParser["Parser"]
            jParser --> jAST["AST"]
            jAST --> jResolver["Resolver"]
            jResolver --> jInterpreter["Interpreter"]
            jInterpreter --> jResult["Result"]
        end
        
        subgraph "clox (C)"
            cSource["Source Code"] --> cScanner["Scanner"]
            cScanner --> cCompiler["Compiler"]
            cCompiler --> cBytecode["Bytecode"]
            cBytecode --> cVM["Virtual Machine"]
            cVM --> cResult["Result"]
        end
    end
```

Sources: [c/compiler.c:22-1587](), [c/vm.c:27-100](), [site/a-map-of-the-territory.html:99-267]()

## clox Architecture

The C implementation (clox) consists of several interconnected components:

### Scanner

The scanner reads source code and breaks it into tokens, handling lexical analysis.

### Compiler

The compiler converts tokens directly into bytecode without building an intermediate AST representation. It performs:
- Parsing expressions and statements 
- Variable resolution
- Function and class declaration compilation
- Bytecode generation

```mermaid
graph TD
    subgraph "Compiler Pipeline"
        Source["Source Code"] --> Scanner["Scanner"]
        Scanner --> |"Tokens"| Compiler["Compiler"]
        Compiler --> |"Parse"| ParsePrecedence["parsePrecedence()"]
        ParsePrecedence --> Expression["expression()"]
        ParsePrecedence --> Binary["binary()"]
        ParsePrecedence --> Unary["unary()"]
        Expression --> Statement["statement()"]
        Statement --> Declaration["declaration()"]
        Compiler --> |"Bytecode"| Chunk["Chunk"]
    end
```

Sources: [c/compiler.c:22-280](), [c/compiler.c:402-866]()

### Chunk

A chunk represents a sequence of bytecode instructions along with related data like constants and line number information.

```mermaid
flowchart TD
    subgraph "Bytecode Structure"
        Chunk["Chunk"] --> Code["code[]\n(bytecode instructions)"]
        Chunk --> Constants["constants\n(ValueArray)"]
        Chunk --> Lines["lines[]\n(line number information)"]
    end
```

Sources: [c/chunk.h:1-78]()

### Virtual Machine

The VM executes bytecode instructions and manages runtime state, including:
- Instruction dispatch
- Stack operations
- Memory management
- Garbage collection
- Runtime error handling

```mermaid
flowchart TD
    subgraph "Virtual Machine Architecture"
        VM["VM"] --> Stack["stack[]"]
        VM --> Frames["CallFrame[]"]
        VM --> IP["instruction pointer"]
        VM --> Objects["objects (linked list)"]
        VM --> Globals["globals (hash table)"]
        VM --> Strings["strings (hash table)"]
        VM --> GC["Garbage Collector"]
        
        Frames --> Closure["closure (function)"]
        Frames --> LocalIP["ip (instruction pointer)"]
        Frames --> Slots["slots (stack view)"]
    end
```

Sources: [c/vm.h:9-109](), [c/vm.c:395-455](), [c/vm.c:477-830]()

### Object System

The object system implements various runtime objects:
- Strings
- Functions and closures
- Classes and instances
- Native functions
- Upvalues (for closures)

```mermaid
classDiagram
    class Obj {
        +ObjType type
        +bool isMarked
        +Obj* next
    }
    
    class ObjString {
        +Obj obj
        +int length
        +char* chars
        +uint32_t hash
    }
    
    class ObjFunction {
        +Obj obj
        +int arity
        +int upvalueCount
        +Chunk chunk
        +ObjString* name
    }
    
    class ObjClosure {
        +Obj obj
        +ObjFunction* function
        +ObjUpvalue** upvalues
        +int upvalueCount
    }
    
    class ObjClass {
        +Obj obj
        +ObjString* name
        +Table methods
    }
    
    class ObjInstance {
        +Obj obj
        +ObjClass* klass
        +Table fields
    }
    
    Obj <|-- ObjString
    Obj <|-- ObjFunction
    Obj <|-- ObjClosure
    Obj <|-- ObjClass
    Obj <|-- ObjInstance
```

Sources: [c/object.h:11-219](), [c/object.c:12-253]()

### Memory Management

The memory management system allocates and frees memory, with a garbage collector to automatically reclaim unused objects:
- Mark-sweep garbage collection algorithm
- Object allocation and freeing
- Memory usage tracking
- Runtime roots identification (stack, globals, etc.)

```mermaid
flowchart TD
    subgraph "Garbage Collection Process"
        Allocation["Object Allocation"] --> |"Trigger\nCollection"| MarkRoots["Mark Roots\n(stack, globals, upvalues)"]
        MarkRoots --> TraceReferences["Trace References\n(transitive closure)"]
        TraceReferences --> Sweep["Sweep Unmarked Objects"]
        Sweep --> |"Reclaim\nMemory"| Allocation
    end
```

Sources: [c/memory.c:19-349]()

## Build System

The repository includes a Dart-based build system that:
- Processes book Markdown content
- Extracts and compiles code snippets
- Generates the HTML site
- Provides a development server

Sources: [tool/pubspec.yaml:1-18](), [README.md:77-110]()

## Running the Interpreters

After building the project, you can run either interpreter from the root of the repository:

```
./clox    # Run the C implementation
./jlox    # Run the Java implementation
```

Both interpreters accept a file path to run a Lox script or can be run without arguments for an interactive REPL session.

Sources: [README.md:67-76]()

---

