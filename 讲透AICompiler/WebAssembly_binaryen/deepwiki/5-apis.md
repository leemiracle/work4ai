<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/binaryen · page 5 APIs · fetched 2026-11-17 -->

# APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binaryen-c.cpp](src/binaryen-c.cpp)
- [src/binaryen-c.h](src/binaryen-c.h)
- [src/js/binaryen.js-post.js](src/js/binaryen.js-post.js)
- [test/binaryen.js/expressions.js](test/binaryen.js/expressions.js)
- [test/binaryen.js/expressions.js.txt](test/binaryen.js/expressions.js.txt)
- [test/binaryen.js/kitchen-sink.js](test/binaryen.js/kitchen-sink.js)
- [test/binaryen.js/kitchen-sink.js.txt](test/binaryen.js/kitchen-sink.js.txt)
- [test/example/c-api-kitchen-sink.c](test/example/c-api-kitchen-sink.c)
- [test/example/c-api-kitchen-sink.txt](test/example/c-api-kitchen-sink.txt)

</details>



This page provides a detailed overview of Binaryen's programming interfaces, which enable developers to programmatically create, manipulate, and optimize WebAssembly modules. These APIs serve as the foundation for integrating Binaryen's powerful WebAssembly toolchain capabilities into other systems and applications.

For information about Binaryen's internal module representation and IR structure, see [IR and Module Structure](#2.2). If you're looking for information about the command-line tools built on top of these APIs, refer to [Command-line Tools](#4) instead.

## API Architecture

Binaryen provides two main APIs:

1.  **C API**: A comprehensive low-level interface defined in `binaryen-c.h` and implemented in `binaryen-c.cpp`. [src/binaryen-c.h:18-40](), [src/binaryen-c.cpp:17-40]()
2.  **JavaScript API**: A higher-level interface for web and Node.js environments, built on top of the C API and exposed via Emscripten bindings. [src/js/binaryen.js-post.js:3-28]()

The following diagram illustrates how these APIs fit into the overall Binaryen architecture:

```mermaid
graph TD
    subgraph "Binaryen Architecture"
        Core["Core IR (wasm.h)"]
        Binary["Binary Format (wasm-binary.h)"]
        Passes["Optimization Passes (pass.h)"]
        
        subgraph "APIs"
            CAPI["C API (binaryen-c.cpp/h)"]
            JSAPI["JavaScript API (binaryen.js)"]
        end
        
        subgraph "Tools"
            CLI["Command-line Tools"]
            ExternalTools["External Toolchains"]
        end
    end
    
    Core --> CAPI
    Binary --> CAPI
    Passes --> CAPI
    CAPI --> JSAPI
    CAPI --> CLI
    CAPI --> ExternalTools
    JSAPI --> ExternalTools
```

Sources: [src/binaryen-c.cpp:23-37](), [src/binaryen-c.h:1-42]()

## C API

The C API provides a complete interface for working with WebAssembly modules. It is designed to be thread-safe for most operations: expressions can be created in parallel, and `BinaryenAddFunction` is thread-safe, allowing for concurrent function generation. [src/binaryen-c.h:32-39]()

For details, see [C API](#5.1).

### Core Data Types and Entity Mapping

The C API maps high-level WebAssembly concepts to opaque pointer types or specific numeric identifiers.

| C API Type | Description |
| :--- | :--- |
| `BinaryenModuleRef` | Pointer to a `wasm::Module` instance. [src/binaryen-c.h:74-76]() |
| `BinaryenExpressionRef` | Pointer to a `wasm::Expression` AST node. [src/binaryen-c.h:74-76]() |
| `BinaryenType` | A `uintptr_t` representing a `wasm::Type`. [src/binaryen-c.h:96]() |
| `BinaryenHeapType` | A `uintptr_t` representing a `wasm::HeapType`. [src/binaryen-c.h:141]() |
| `BinaryenLiteral` | A C-compatible struct matching `wasm::Literal`. [src/binaryen-c.cpp:49-51]() |

### System to Code Entity Space: C API

The following diagram maps high-level system operations to specific C API functions and their underlying C++ implementation types.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Create["Create Module"]
        AddFunc["Add Function"]
        Optim["Run Optimizer"]
    end

    subgraph "Code Entity Space (C API)"
        BinaryenModuleCreate["BinaryenModuleCreate()"]
        BinaryenAddFunction["BinaryenAddFunction()"]
        BinaryenModuleOptimize["BinaryenModuleOptimize()"]
    end

    subgraph "Underlying Core (C++)"
        wasm_Module["class wasm::Module"]
        wasm_Function["class wasm::Function"]
        wasm_PassRunner["class wasm::PassRunner"]
    end

    Create -.-> BinaryenModuleCreate
    AddFunc -.-> BinaryenAddFunction
    Optim -.-> BinaryenModuleOptimize

    BinaryenModuleCreate --- wasm_Module
    BinaryenAddFunction --- wasm_Function
    BinaryenModuleOptimize --- wasm_PassRunner
```

Sources: [src/binaryen-c.h:84-250](), [src/binaryen-c.cpp:45-111](), [test/example/c-api-kitchen-sink.c:186-210]()

## JavaScript API

The JavaScript API provides a JavaScript-friendly interface. It includes a `Module` class that wraps the C API's module management and provides namespaces for expression building (e.g., `module.i32.add`). [src/js/binaryen.js-post.js:52-149]()

For details, see [JavaScript API](#5.2).

### Type System and Constants

The JavaScript API initializes constants that correspond to Binaryen's internal IDs for types, expression kinds, and features. [src/js/binaryen.js-post.js:29-51]()

```javascript
// Types are accessed as properties of the binaryen object
const i32 = binaryen.i32; // Maps to BinaryenTypeInt32()
const v128 = binaryen.v128; // Maps to BinaryenTypeVec128()
```

Sources: [src/js/binaryen.js-post.js:52-60](), [test/binaryen.js/kitchen-sink.js:49-83]()

### Expression IDs and Features

The JS API exposes internal identifiers and feature flags used for validation and module configuration.

| Category | JS Code Entity | Source |
| :--- | :--- | :--- |
| **Expression IDs** | `binaryen.BlockId`, `binaryen.IfId`, etc. | [src/js/binaryen.js-post.js:63-149]() |
| **Features** | `binaryen.Features.SIMD128`, `binaryen.Features.GC` | [src/js/binaryen.js-post.js:172-201]() |
| **External Kinds** | `binaryen.ExternalFunction`, `binaryen.ExternalMemory` | [src/js/binaryen.js-post.js:152-160]() |

Sources: [test/binaryen.js/kitchen-sink.js:85-174](), [test/binaryen.js/kitchen-sink.js.txt:19-116]()

### System to Code Entity Space: JS API

The following diagram maps high-level JavaScript usage to the underlying Emscripten-generated bindings.

```mermaid
graph LR
    subgraph "JS Developer Space"
        JS_Module["new binaryen.Module()"]
        JS_i32_const["module.i32.const(val)"]
        JS_optimize["module.optimize()"]
    end

    subgraph "Emscripten Binding Space"
        _BinaryenModuleCreate["_BinaryenModuleCreate"]
        _BinaryenConst["_BinaryenConst"]
        _BinaryenModuleOptimize["_BinaryenModuleOptimize"]
    end

    JS_Module --> _BinaryenModuleCreate
    JS_i32_const --> _BinaryenConst
    JS_optimize --> _BinaryenModuleOptimize
```

Sources: [src/js/binaryen.js-post.js:52-169](), [test/binaryen.js/expressions.js:11-27]()

## Common Usage Patterns

The typical workflow involves module creation, expression building, function definition, and finally optimization or serialization.

```mermaid
graph TD
    subgraph "Typical Binaryen API Workflow"
        A["Create Module"] --> B["Define Types"]
        B --> C["Build Expressions (AST)"]
        C --> D["Add Functions/Globals"]
        D --> E["Validate Module"]
        E --> F["Optimize Module"]
        F --> G1["Emit Binary (Wasm)"]
        F --> G2["Emit Text (WAT)"]
    end
```

### Advanced Features

Both APIs support modern WebAssembly extensions, including:
*   **SIMD**: Vector operations via `BinaryenSIMD*` functions. [test/example/c-api-kitchen-sink.c:115-158]()
*   **GC**: Garbage collection types (structs/arrays) via `BinaryenHeapType`. [src/binaryen-c.h:141-178]()
*   **Atomic Operations**: Thread-safe memory access and synchronization. [src/js/binaryen.js-post.js:88-92]()
*   **Stringref**: Specialized string handling for GC. [src/binaryen-c.h:111]()

Sources: [src/binaryen-c.h:141-178](), [test/example/c-api-kitchen-sink.c:115-182](), [test/binaryen.js/kitchen-sink.js:138-148]()

---

