<!-- source: DeepWiki mcp.deepwiki.com · repo wasmerio/wasmer · page 6 APIs and Language Bindings · fetched 2026-11-16 -->

# APIs and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/de/README.md](docs/de/README.md)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/cache/Cargo.toml](lib/cache/Cargo.toml)
- [lib/compiler-cranelift/Cargo.toml](lib/compiler-cranelift/Cargo.toml)
- [lib/compiler-llvm/Cargo.toml](lib/compiler-llvm/Cargo.toml)
- [lib/compiler-singlepass/Cargo.toml](lib/compiler-singlepass/Cargo.toml)
- [lib/compiler/Cargo.toml](lib/compiler/Cargo.toml)
- [lib/types/Cargo.toml](lib/types/Cargo.toml)
- [lib/vm/Cargo.toml](lib/vm/Cargo.toml)
- [tests/wasi-wast/wasi/tests/poll_oneoff.rs](tests/wasi-wast/wasi/tests/poll_oneoff.rs)

</details>



This page provides an overview of Wasmer's API architecture and language bindings, which enable developers to embed WebAssembly runtime capabilities in various programming languages. For information about using the Wasmer CLI directly, see [Wasmer CLI](#5).

## Overview

Wasmer provides robust APIs that allow WebAssembly modules to be loaded, compiled, instantiated, and executed from within host applications written in different programming languages. This capability is provided through a layered API architecture:

1. **Core Rust API** - The native implementation of Wasmer
2. **C API** - A C interface that wraps the Rust implementation
3. **Language Bindings** - SDKs for multiple programming languages built on top of the C API

```mermaid
graph TD
    subgraph "Wasmer API Architecture"
        RustAPI["Rust API\n(Core Implementation)"]
        CAPI["C API\n(FFI Wrapper)"]
        
        RustAPI --> CAPI
        
        subgraph "Language Bindings"
            PyBinding["Python SDK"]
            JSBinding["JavaScript SDK"]
            GoBinding["Go SDK"]
            PHPBinding["PHP SDK"]
            RubyBinding["Ruby SDK"]
            CSharpBinding["C# SDK"]
            JavaBinding["Java SDK"]
            OtherBindings["Other SDKs\n(D, Zig, OCaml, etc.)"]
        end
        
        CAPI --> PyBinding
        CAPI --> JSBinding
        CAPI --> GoBinding
        CAPI --> PHPBinding
        CAPI --> RubyBinding
        CAPI --> CSharpBinding
        CAPI --> JavaBinding
        CAPI --> OtherBindings
    end
    
    subgraph "Host Applications"
        RustApp["Rust Applications"]
        CApp["C/C++ Applications"]
        PyApp["Python Applications"]
        JSApp["JavaScript Applications"]
        OtherApps["Other Applications"]
    end
    
    RustAPI --> RustApp
    CAPI --> CApp
    PyBinding --> PyApp
    JSBinding --> JSApp
    OtherBindings --> OtherApps
```

Sources: [README.md:119-147](), [lib/api/src/lib.rs:28-100]()

## Core API Components

The Wasmer API is built around several key components that represent WebAssembly concepts:

```mermaid
graph TD
    subgraph "Core API Components"
        Module["Module\n(Compiled WebAssembly code)"]
        Store["Store\n(Runtime state container)"]
        Instance["Instance\n(Runtime module instance)"]
        Imports["Imports\n(External dependencies)"]
        
        subgraph "Externs"
            Func["Functions\n(Executable code)"]
            Mem["Memories\n(Linear memory)"]
            Global["Globals\n(Global variables)"]
            Table["Tables\n(Function references)"]
        end
        
        Module --> |"instantiate()"| Instance
        Store --> Instance
        Imports --> Instance
        Instance --> |"exports.get_*()"| Func
        Instance --> |"exports.get_*()"| Mem
        Instance --> |"exports.get_*()"| Global
        Instance --> |"exports.get_*()"| Table
    end
```

Sources: [lib/api/src/lib.rs:129-223]()

### Key Components

- **Store**: Contains all WebAssembly objects and manages the runtime state
- **Module**: Represents a compiled WebAssembly module ready for instantiation
- **Instance**: An instantiated module with its own state and exported items
- **Externs**: Items that can be imported or exported between the host and WebAssembly:
  - Functions: Executable code that can be called
  - Memories: Linear memory regions that can be read and written
  - Globals: Global variables that can be get or set
  - Tables: Arrays of function references

### Values and Types

Wasmer defines a set of primitive types that correspond to WebAssembly value types:

| WebAssembly Type | Rust API Type | Description |
|------------------|---------------|-------------|
| i32              | i32           | 32-bit integer |
| i64              | i64           | 64-bit integer |
| f32              | f32           | 32-bit float |
| f64              | f64           | 64-bit float |
| funcref          | -             | Function reference |
| externref        | -             | External reference |
| v128             | -             | 128-bit vector (SIMD) |

Sources: [lib/types/src/value.rs:1-101]()

## Rust API

The Rust API is the native implementation of Wasmer and provides the most direct access to Wasmer's capabilities.

### Basic Usage

Here's the basic flow for using the Rust API:

```mermaid
sequenceDiagram
    participant App as Rust Application
    participant Wasmer as Wasmer API
    participant WASM as WebAssembly Module

    App->>Wasmer: Create Store
    App->>Wasmer: Compile Module from bytes/WAT
    App->>Wasmer: Create ImportObject
    App->>Wasmer: Instantiate Module with ImportObject
    App->>Wasmer: Get exported function
    App->>Wasmer: Call function with parameters
    Wasmer->>WASM: Execute function
    WASM->>Wasmer: Return result
    Wasmer->>App: Return Value to application
```

### Example

The Rust API allows for a straightforward way to compile and run WebAssembly modules:

```rust
use wasmer::{Store, Module, Instance, Value, imports};

// Create a store
let mut store = Store::default();

// Compile the module
let module = Module::new(&store, wasm_bytes)?;

// Create import object 
let import_object = imports! {};

// Instantiate the module
let instance = Instance::new(&mut store, &module, &import_object)?;

// Get an exported function and call it
let add_one = instance.exports.get_function("add_one")?;
let result = add_one.call(&mut store, &[Value::I32(42)])?;
assert_eq!(result[0], Value::I32(43));
```

Sources: [lib/api/src/lib.rs:40-64]()

## C API

The C API provides a standardized interface to Wasmer that can be used from C and C++ applications and serves as the foundation for other language bindings.

### Design

The C API follows the WebAssembly C API standard, making it compatible with other WebAssembly runtimes that implement the same standard.

```mermaid
graph TD
    subgraph "C API Structure"
        WasmEngine["wasm_engine_t\n(Compilation engine)"]
        WasmStore["wasm_store_t\n(Runtime store)"]
        WasmModule["wasm_module_t\n(Compiled module)"]
        WasmInstance["wasm_instance_t\n(Module instance)"]
        
        subgraph "Extern Types"
            WasmFunc["wasm_func_t\n(Function)"]
            WasmMemory["wasm_memory_t\n(Memory)"]
            WasmGlobal["wasm_global_t\n(Global)"]
            WasmTable["wasm_table_t\n(Table)"]
        end
        
        WasmEngine --> WasmStore
        WasmStore --> WasmModule
        WasmModule --> WasmInstance
        WasmInstance --> WasmFunc
        WasmInstance --> WasmMemory
        WasmInstance --> WasmGlobal
        WasmInstance --> WasmTable
    end
```

Sources: [README.md:154-157]()

## Language Bindings

Wasmer provides official bindings for numerous programming languages, allowing developers to embed WebAssembly execution capabilities in a wide variety of applications.

### Available Language Bindings

| Language | Package | Documentation |
|----------|---------|---------------|
| Rust | `wasmer` crate | [Rust docs](https://docs.rs/wasmer/) |
| C/C++ | `wasmer.h` header | [C API docs](https://docs.rs/wasmer-c-api/) |
| Python | `wasmer` PyPI package | [Python docs](https://wasmerio.github.io/wasmer-python/) |
| JavaScript | `@wasmerio` NPM packages | [JS docs](https://docs.wasmer.io/integrations/js/reference-api) |
| Go | `wasmer` Go package | [Go docs](https://pkg.go.dev/github.com/wasmerio/wasmer-go/wasmer) |
| PHP | `wasm` PECL package | [PHP docs](https://wasmerio.github.io/wasmer-php/) |
| Ruby | `wasmer` Ruby Gem | [Ruby docs](https://www.rubydoc.info/gems/wasmer/) |
| C# | `WasmerSharp` NuGet package | [C# docs](https://migueldeicaza.github.io/WasmerSharp/) |
| Java | `wasmer-jni` package | [Java docs](https://github.com/wasmerio/wasmer-java/) |
| D | `wasmer` Dub package | [D docs](https://chances.github.io/wasmer-d) |
| Zig | `wasmer` Zig package | [Zig docs](https://wasmer-zig-api.crappy.systems/) |

Sources: [README.md:126-147](), [README.md:154-222]()

### Common Binding Pattern

Despite implementation differences, language bindings follow a common pattern:

```mermaid
sequenceDiagram
    participant Host as Host Language
    participant Binding as Language Binding
    participant CAPI as C API
    participant Wasmer as Wasmer Runtime
    participant WASM as WebAssembly Module

    Host->>Binding: Call binding API function
    Binding->>CAPI: Transform parameters & call C API
    CAPI->>Wasmer: Invoke Wasmer runtime
    Wasmer->>WASM: Execute WebAssembly code
    WASM->>Wasmer: Return result
    Wasmer->>CAPI: Pass result back
    CAPI->>Binding: Transform result to host types
    Binding->>Host: Return result to host language
```

Sources: [README.md:119-147]()

## Example Usage in Different Languages

### Python

```python
from wasmer import Store, Module, Instance

# Create a store
store = Store()

# Compile the module
module = Module(store, wasm_bytes)

# Instantiate the module
instance = Instance(module)

# Call an exported function
result = instance.exports.add_one(42)
assert result == 43
```

### JavaScript

```javascript
import { WASI } from "@wasmer/wasi";
import { WasmFs } from "@wasmer/wasmfs";

// Create a virtual filesystem
const wasmFs = new WasmFs();

// Create a WASI instance
const wasi = new WASI({
  args: ["command", "arg1", "arg2"],
  env: { "KEY": "value" },
  fs: wasmFs
});

// Fetch and instantiate the WebAssembly module
const module = await WebAssembly.compileStreaming(fetch("module.wasm"));
const instance = await wasi.instantiate(module);

// Run the WebAssembly module
await wasi.start(instance);
```

### Go

```go
package main

import (
    "github.com/wasmerio/wasmer-go/wasmer"
)

func main() {
    // Create a store
    engine := wasmer.NewEngine()
    store := wasmer.NewStore(engine)

    // Compile the module
    module, _ := wasmer.NewModule(store, wasmBytes)

    // Instantiate the module
    instance, _ := wasmer.NewInstance(module, wasmer.NewImportObject())

    // Get the exported function
    addOne, _ := instance.Exports.GetFunction("add_one")

    // Call the function
    result, _ := addOne(42)
    // result == 43
}
```

Sources: [README.md:126-147]()

## Feature Support Across Bindings

While all bindings provide access to core Wasmer functionality, feature support may vary:

| Feature | Rust | C/C++ | Python | JavaScript | Go | PHP | Others |
|---------|------|-------|--------|------------|-----|-----|--------|
| Module compilation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Varies |
| Module instantiation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Function calls | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Memory access | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Varies |
| Table operations | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Varies |
| Multiple compilers | ✓ | ✓ | ✓ | Limited | ✓ | Limited | Varies |
| WASI support | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Varies |
| Headless mode | ✓ | ✓ | ✓ | N/A | ✓ | ✓ | Varies |

Sources: [lib/api/src/lib.rs:69-113]()

## Integration Implementation Details

### Binding Architecture

```mermaid
graph TD
    subgraph "Language Binding Architecture"
        Native["Native Language API\n(Python, JS, Go, etc.)"]
        Wrapper["Language Wrapper Layer"]
        FFI["FFI Layer"]
        
        Native <--> Wrapper
        Wrapper <--> FFI
        FFI <--> CHeader["wasmer.h C API"]
        CHeader <--> WasmerCore["Wasmer Core (Rust)"]
    end
    
    subgraph "Host Program"
        App["Application Code"]
        BindingLib["Binding Library"]
        
        App <--> BindingLib
        BindingLib <--> Native
    end
```

Sources: [README.md:119-147](), [lib/api/src/lib.rs:28-64]()

### Common Binding Implementation Pattern

Most language bindings follow a similar implementation pattern:

1. **Low-level FFI layer** that directly interfaces with the Wasmer C API
2. **Wrapper layer** that converts between host language types and C API types
3. **High-level API** that provides an idiomatic interface for the host language

This layered approach allows the bindings to provide a natural experience for users of each language while sharing the same core implementation.

## Cargo Features and API Configuration

The Wasmer Rust API can be configured with various Cargo features to enable different capabilities:

| Feature | Description |
|---------|-------------|
| `sys` | Compiles Wasmer as a native executable with compilers and engines |
| `js` | Compiles Wasmer to WebAssembly for use in JavaScript environments |
| `cranelift` | Enables the Cranelift compiler backend |
| `llvm` | Enables the LLVM compiler backend for optimized performance |
| `singlepass` | Enables the Singlepass compiler for fast compilation |
| `wasi` | Enables WASI support |
| `wat` | Enables parsing of WebAssembly text format |

Sources: [lib/api/src/lib.rs:258-356](), [lib/cli-compiler/README.md:8-14]()

## Using Wasmer in JavaScript Environments

When the `js` feature is enabled, the Wasmer API can be compiled to WebAssembly itself, allowing it to run in JavaScript environments:

```mermaid
graph TD
    subgraph "JavaScript Environment"
        JSApp["JavaScript Application"]
        WasmerJS["Wasmer-JS\n(WebAssembly Module)"]
        WasmModule["User WebAssembly Module"]
        
        JSApp --> WasmerJS
        WasmerJS --> WasmModule
        WasmModule --> WasmerJS
        WasmerJS --> JSApp
    end
```

This allows developers to create Rust applications that use Wasmer to execute WebAssembly, and then compile those Rust applications to WebAssembly using tools like wasm-pack and wasm-bindgen.

Sources: [lib/api/src/lib.rs:357-392]()

## Conclusion

Wasmer's APIs and language bindings provide a powerful and flexible way to embed WebAssembly execution capabilities in a wide range of applications and programming languages. The layered architecture, with the Rust API as the foundation, the C API as the bridge, and language-specific bindings as the user interface, ensures that developers can work with WebAssembly in a way that feels natural in their preferred programming language.

For more details on specific languages, refer to the language-specific documentation linked in the [Language Bindings](#language-bindings) section.

---

