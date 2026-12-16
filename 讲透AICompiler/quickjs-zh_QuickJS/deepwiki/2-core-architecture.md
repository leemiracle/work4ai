<!-- source: DeepWiki mcp.deepwiki.com · repo quickjs-zh/QuickJS · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [quickjs.c](quickjs.c)
- [quickjs.h](quickjs.h)
- [readme.txt](readme.txt)

</details>



This document explains the high-level architecture of QuickJS and how its main components interact. It provides an overview of the central structures and systems that form the foundation of the QuickJS JavaScript engine.

For detailed information about specific components, see:
- [JSRuntime and JSContext](#2.1)
- [JSValue System](#2.2)
- [Memory Management](#2.3)
- [Atom System](#2.4)

## Architectural Overview

### QuickJS High-Level Architecture

```mermaid
graph TD
    Engine["QuickJS Engine"] --> Runtime["Core Runtime"]
    Engine --> Tools["Command-line Tools"]
    Engine --> StdLib["Standard Library"]
    Engine --> Extensions["Extensions"]
    
    Runtime --> JSRuntime["JSRuntime"]
    Runtime --> JSContext["JSContext"]
    Runtime --> JSValue["JSValue System"]
    Runtime --> Memory["Memory Management"]
    Runtime --> Compiler["Compiler & Bytecode"]
    Runtime --> Objects["Object System"]
    Runtime --> Modules["Module System"]
    
    Tools --> QJS["qjs Interpreter"]
    Tools --> QJSC["qjsc Compiler"]
    Tools --> QJSCalc["qjscalc Calculator"]
    
    StdLib --> StdModule["std Module"]
    StdLib --> OSModule["os Module"]
    
    Extensions --> BigNum["BigInt/BigFloat"]
    Extensions --> Unicode["Unicode Support"]
```

Sources: [README.md:69-72](), [quickjs.c:1-65]()

The core of QuickJS consists of the following main components:

1. **Core Runtime**: The foundation of the engine including JSRuntime, JSContext, JSValue, memory management, and execution model
2. **Command-line Tools**: A set of programs for running JavaScript code (qjs, qjsc, qjscalc)
3. **Standard Library**: Built-in JavaScript modules for file I/O, OS interaction, etc.
4. **Extensions**: Optional features like BigInt/BigFloat support

This document focuses on the Core Runtime, which is the heart of the QuickJS engine.

## Core Runtime Components

### Component Relationships

```mermaid
graph TD
    JSRuntime["JSRuntime"] --> MemoryMgr["Memory Manager"]
    JSRuntime --> AtomTable["Atom Table"]
    JSRuntime --> ClassDefs["Class Definitions"]
    JSRuntime --> ShapeCache["Shape Cache"]
    JSRuntime --> JobQueue["Promise Job Queue"]
    JSRuntime --> ContextsList["JSContext List"]
    
    ContextsList --> JSContext["JSContext"]
    
    JSContext --> GlobalObj["Global Object"]
    JSContext --> Prototypes["Class Prototypes"]
    JSContext --> LoadedModules["Loaded Modules"]
    
    JSContext --> JSValues["JSValues"]
    
    JSValues --> Primitives["Primitives"]
    JSValues --> Objects["JS Objects"]
    JSValues --> Functions["JS Functions"]
    
    Objects --> ShapePtr["Shape Pointer"]
    Objects --> PropertyStorage["Property Storage"]
    
    ShapePtr --> ShapeCache
```

Sources: [quickjs.c:236-305](), [quickjs.c:412-458](), [quickjs.h:49-51]()

### JSRuntime

The JSRuntime is the central structure in QuickJS, defined in [quickjs.c:236-305](). Each runtime instance represents a completely isolated JavaScript environment. The runtime is responsible for:

- Memory allocation and management
- Garbage collection through reference counting and cycle detection
- Atom table management (for string interning)
- Class definitions and shape cache for objects
- Promise job queue
- Module loading system

A program can create multiple runtime instances, but there's no direct sharing of objects between them. The C API provides functions like `JS_NewRuntime()` and `JS_FreeRuntime()` to create and destroy runtime instances.

Sources: [quickjs.c:236-305](), [quickjs.h:334-348]()

### JSContext

A JSContext, defined in [quickjs.c:412-458](), represents a JavaScript execution context or realm. Each context has:

- Its own global object
- Built-in prototype objects (Object, Function, Array, etc.)
- JavaScript values and objects
- RegExp and eval capabilities (which can be disabled)

Multiple contexts can exist within a single runtime, allowing for isolated execution environments that can share objects when needed. The contexts within a runtime are linked in a list from the `context_list` field of JSRuntime.

Sources: [quickjs.c:412-458](), [quickjs.h:353-368]()

### JSValue

JSValue, defined throughout [quickjs.h:66-245](), is the core representation of JavaScript values. QuickJS uses efficient encoding techniques:

1. **NaN-boxing** (default in 32-bit systems): Encodes all values into a 64-bit integer, using the IEEE-754 NaN patterns to store pointers and other data
2. **Tagged union** (used in 64-bit systems): Uses a tag field and a union to store different types of values

JSValue handles all JavaScript value types:
- Primitive values (numbers, booleans, null, undefined)
- String and symbol references
- Object references
- Special values (exceptions, uninitialized)

The reference counting system is integrated into the JSValue handling with functions like `JS_DupValue()` and `JS_FreeValue()`.

Sources: [quickjs.h:66-245](), [quickjs.c:460-464]()

### Memory Management

QuickJS uses a combination of techniques for memory management:

1. **Reference counting**: Each object has a reference count that is incremented when referenced and decremented when dereferenced. When the count reaches zero, the object is freed.
2. **Cycle detection**: A separate garbage collector phase detects and removes circular references that reference counting alone cannot handle.

This approach provides deterministic cleanup in most cases, with fallback cycle detection for complex cases. The garbage collection phases are defined in the `JSGCPhaseEnum` enumeration [quickjs.c:211-214]().

Sources: [quickjs.c:211-214](), [README.md:711-713]()

### Compiler and Execution Pipeline

```mermaid
flowchart LR
    Source["JavaScript Source"] --> Parser["Parser"]
    Parser --> BytecodeGen["Bytecode Generator"]
    BytecodeGen --> Bytecode["Bytecode"]
    Bytecode --> Interpreter["VM Interpreter"]
    Interpreter --> Result["Result"]
    
    Bytecode --> QJSC["qjsc Compiler"]
    QJSC --> CSource["C Source"]
    CSource --> CCompiler["C Compiler"]
    CCompiler --> Executable["Executable"]
    Executable --> Interpreter
```

Sources: [README.md:654-667]()

The compiler is designed for speed, with no intermediate representation such as an AST, making it suitable for on-the-fly compilation. The bytecode is optimized for size and execution efficiency. The maximum stack size is computed at compile time to avoid runtime stack overflow checks.

The bytecode operations are defined in the `OPCodeEnum` enumeration [quickjs.c:995-1015](), which includes operations for all JavaScript language features.

Sources: [README.md:654-667](), [quickjs.c:995-1015]()

### Object System

QuickJS uses a shape-based object system for efficient property access, defined in [quickjs.c:858-969]():

- Object shapes (property names and attributes) are shared between similar objects
- Shape hash table in the runtime stores and manages object shapes
- Arrays are optimized with fast access paths
- Support for all ECMAScript object types and exotic behaviors

The shape system allows efficient property lookup and storage, while minimizing memory usage by sharing common object layouts. Each object's shape points to an entry in the shape cache, which defines property names, attributes, and lookup structures.

Sources: [quickjs.c:858-969](), [README.md:695-701]()

## Execution Model

JavaScript execution in QuickJS follows these steps:

1. **Runtime creation**: A JSRuntime is created to manage resources
2. **Context creation**: A JSContext is created within the runtime
3. **Code evaluation**: JavaScript code is parsed, compiled to bytecode, and executed
4. **Value processing**: Results are handled as JSValue objects
5. **Cleanup**: Reference counting and GC handle memory cleanup

The C API functions `JS_Eval()`, `JS_Call()`, and `JS_EvalFunction()` provide different ways to execute JavaScript code.

Sources: [quickjs.h:784-790](), [quickjs.h:773-781]()

## Integration with Host Environment

### QuickJS C API Structure

```mermaid
graph TD
    HostApp["Host Application"] --> JSAPI["QuickJS C API"]
    
    JSAPI --> RuntimeAPI["Runtime Management"]
    JSAPI --> ContextAPI["Context Operations"]
    JSAPI --> ValueAPI["Value Handling"]
    JSAPI --> EvalAPI["Code Evaluation"]
    JSAPI --> ObjectAPI["Object Manipulation"]
    JSAPI --> FunctionAPI["Function Calling"]
    
    RuntimeAPI --> JSRuntime["JSRuntime"]
    ContextAPI --> JSContext["JSContext"]
    ValueAPI --> JSValue["JSValue"]
    
    JSRuntime --> JSContext
    JSContext --> JSValue
```

Sources: [quickjs.h:334-368](), [quickjs.h:506-682](), [quickjs.h:784-790]()

The C API enables:
- Creating and managing runtime environments
- Evaluating JavaScript code
- Manipulating JavaScript values from C
- Exposing C functions to JavaScript
- Handling callbacks between JavaScript and C

The integration API is designed to be simple yet complete, making it easy to embed QuickJS in other applications. The key API functions include:

| Category | Key Functions | Purpose |
|----------|---------------|---------|
| Runtime Management | `JS_NewRuntime`, `JS_FreeRuntime` | Create and destroy runtime instances |
| Context Management | `JS_NewContext`, `JS_FreeContext` | Create and destroy contexts |
| Value Handling | `JS_NewXXX`, `JS_ToXXX`, `JS_DupValue`, `JS_FreeValue` | Create, convert, and manage values |
| Code Execution | `JS_Eval`, `JS_Call`, `JS_EvalFunction` | Execute JavaScript code |
| Object Manipulation | `JS_GetProperty`, `JS_SetProperty`, `JS_DefineProperty` | Work with JavaScript objects |
| Error Handling | `JS_GetException`, `JS_Throw`, `JS_IsException` | Handle JavaScript exceptions |

Sources: [quickjs.h:334-368](), [quickjs.h:952-970]()

## Extensibility

QuickJS can be extended in several ways:

1. **C Functions**: Define new functions in C and expose them to JavaScript using `JS_NewCFunction()` and related functions
2. **Custom Classes**: Define custom object types with specific behaviors using `JS_NewClass()`
3. **Native Modules**: Create native modules that can be imported from JavaScript
4. **Memory Handlers**: Provide custom memory allocation functions via `JS_NewRuntime2()`
5. **Module Loaders**: Customize how modules are loaded and resolved with `JS_SetModuleLoaderFunc()`

This architecture allows QuickJS to be both small and fully-featured, making it suitable for embedded systems and other environments where resources are limited.

Sources: [quickjs.h:487-505](), [quickjs.h:873-877](), [quickjs.h:952-970]()

---

