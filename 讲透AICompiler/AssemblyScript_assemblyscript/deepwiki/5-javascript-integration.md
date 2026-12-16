<!-- source: DeepWiki mcp.deepwiki.com · repo AssemblyScript/assemblyscript · page 5 JavaScript Integration · fetched 2026-11-17 -->

# JavaScript Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/loader/README.md](lib/loader/README.md)
- [lib/loader/index.d.ts](lib/loader/index.d.ts)
- [lib/loader/index.js](lib/loader/index.js)
- [lib/loader/package.json](lib/loader/package.json)
- [lib/loader/tests/assembly/index.ts](lib/loader/tests/assembly/index.ts)
- [lib/loader/tests/build/default.wasm](lib/loader/tests/build/default.wasm)
- [lib/loader/tests/build/legacy.wasm](lib/loader/tests/build/legacy.wasm)
- [lib/loader/tests/index.html](lib/loader/tests/index.html)
- [lib/loader/tests/index.js](lib/loader/tests/index.js)
- [src/bindings/js.ts](src/bindings/js.ts)
- [tests/compiler/bindings/esm.debug.js](tests/compiler/bindings/esm.debug.js)
- [tests/compiler/bindings/esm.release.js](tests/compiler/bindings/esm.release.js)
- [tests/compiler/bindings/noExportRuntime.debug.js](tests/compiler/bindings/noExportRuntime.debug.js)
- [tests/compiler/bindings/noExportRuntime.release.js](tests/compiler/bindings/noExportRuntime.release.js)
- [tests/compiler/bindings/raw.debug.js](tests/compiler/bindings/raw.debug.js)
- [tests/compiler/bindings/raw.release.js](tests/compiler/bindings/raw.release.js)

</details>



This page documents how AssemblyScript modules integrate with JavaScript environments. It covers the mechanisms for instantiating WebAssembly modules and managing data transfer between JavaScript and WebAssembly.

## Overview

AssemblyScript's JavaScript integration layer provides a bridge between WebAssembly modules and JavaScript host environments. This integration is primarily facilitated through two mechanisms: the **AssemblyScript Loader** (a runtime library) and the **JS Bindings Generator** (a compiler-time feature).

**Note:** The AssemblyScript loader has been deprecated as of AssemblyScript 0.20. It is recommended to switch to the new [JavaScript Bindings Generator](#5.1) which generates static glue code at compile-time. [lib/loader/README.md:5-6]()

The JavaScript integration system addresses several key challenges:
1.  **Module Instantiation**: Simplifying the process of loading and linking WebAssembly modules.
2.  **Memory Management**: Facilitating access to the WebAssembly module's linear memory.
3.  **Lifting and Lowering**: Converting complex types (strings, arrays, objects) between JS and Wasm.
4.  **Reference Counting**: Managing the lifetime of managed objects across the JS/Wasm boundary.

Sources: [lib/loader/README.md:1-5](), [src/bindings/js.ts:51-99]()

## Integration Architecture

The following diagram illustrates how the system components associate with specific code entities to bridge the JS/Wasm gap.

### Architecture Mapping
```mermaid
flowchart TB
    subgraph "JavaScript Host"
        App["JS Application"]
        Loader["lib/loader/index.js"]
        GeneratedJS["Generated Bindings (JSBuilder)"]
    end

    subgraph "WebAssembly Module"
        Exports["Module Exports"]
        WasmMem["WebAssembly.Memory"]
        Runtime["AS Runtime (__new, __pin)"]
    end

    App -->|instantiate| Loader
    App -->|call| GeneratedJS
    
    Loader -.->|ASUtil Interface| Exports
    GeneratedJS -->|__lift / __lower| WasmMem
    GeneratedJS -->|Manage Lifetime| Runtime
    
    subgraph "Core Integration Entities"
        direction LR
        JSBuilder["src/bindings/js.ts: JSBuilder"]
        LoaderLib["lib/loader/index.js: postInstantiate"]
        RTTI["__rtti_base"]
    end

    LoaderLib -.->|Reads| RTTI
    JSBuilder -.->|Generates| GeneratedJS
```
Sources: [lib/loader/index.js:96-111](), [src/bindings/js.ts:113-118](), [lib/loader/index.d.ts:23-100]()

## The Loader Library

The AssemblyScript loader is a tiny module loader that makes working with AssemblyScript modules convenient by mirroring the WebAssembly API while providing utilities to allocate and read strings, arrays, and classes.

### Key Utilities (`ASUtil`)
The loader mixes in several utility methods into the module's exports:
*   **Strings**: `__newString` and `__getString` for UTF-16 conversion. [lib/loader/index.js:137-169]()
*   **Arrays**: `__newArray`, `__getArray`, and `__getArrayView` which utilize Runtime Type Information (RTTI) to correctly interpret memory layout. [lib/loader/index.js:191-226]()
*   **Lifetime**: `__pin` and `__unpin` to manually protect objects from the AssemblyScript Garbage Collector. [lib/loader/index.js:101-102]()

For details, see [Loader Library](#5.2).

## JavaScript Bindings Generator

The Bindings Generator (`JSBuilder`) is a compiler component that produces static JavaScript glue code. Unlike the loader, which is a generic runtime library, the generated bindings are tailored to the specific exports and imports of your AssemblyScript program.

### Lifting and Lowering
The generator handles the "Lifting" (Wasm -> JS) and "Lowering" (JS -> Wasm) of complex types:
*   **Lifting**: Reading a pointer from Wasm memory and creating a corresponding JS representation (e.g., `__liftString`). [src/bindings/js.ts:127-130]()
*   **Lowering**: Taking a JS object and allocating/writing it into Wasm memory (e.g., `__lowerString`). [src/bindings/js.ts:127-130]()

### Binding Logic Flow
```mermaid
flowchart LR
    subgraph "JS Input"
        Input["JS String/Array"]
    end

    subgraph "Generated Glue"
        Lower["__lowerString()"]
        Retain["__retain()"]
        Call["exports.func()"]
        Release["__release()"]
        Lift["__liftString()"]
    end

    subgraph "Wasm Module"
        Func["Wasm Function"]
        Heap["Wasm Heap"]
    end

    Input --> Lower
    Lower -->|Allocate| Heap
    Lower --> Retain
    Retain --> Call
    Call --> Func
    Func -->|Return Pointer| Lift
    Call --> Release
    Release -->|Cleanup| Heap
    Lift --> Output["JS Result"]
```
Sources: [src/bindings/js.ts:189-205](), [tests/compiler/bindings/esm.debug.js:107-116]()

For details, see [JavaScript Bindings Generator](#5.1).

## Complex Type Handling

### Runtime Type Information (RTTI)
Integration relies on RTTI stored at `__rtti_base` in the Wasm module. This information includes:
*   **Flags**: Identifying if a type is an `ARRAY`, `STRING`, or `ARRAYBUFFERVIEW`. [lib/loader/index.js:11-13]()
*   **Alignment**: The memory alignment of values (e.g., `VAL_ALIGN_OFFSET`). [lib/loader/index.js:16]()
*   **Signedness**: Whether numeric values are signed or floating point. [lib/loader/index.js:18-19]()

### Reference Counting and Finalization
To prevent memory leaks and use-after-free errors, the integration layer manages object lifetimes:
*   **Pinning**: Objects passed to JS are often "pinned" or "retained" so the AssemblyScript GC doesn't collect them while JS still holds a reference. [src/bindings/js.ts:136-137]()
*   **Internref**: The generator uses an `Internref` pattern (and potentially `FinalizationRegistry`) to track when JS objects are garbage collected so they can be "unpinned" in Wasm. [src/bindings/js.ts:134-135]()

Sources: [lib/loader/index.js:113-124](), [src/bindings/js.ts:134-137]()

## TypeScript Definitions Generator
In addition to JS glue code, AssemblyScript can generate `.d.ts` files. These files provide type definitions for the generated JS bindings, allowing for a type-safe development experience in TypeScript projects.

Sources: [lib/loader/index.d.ts:1-125](), [src/bindings/js.ts:113-118]()

---

