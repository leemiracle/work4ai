<!-- source: DeepWiki mcp.deepwiki.com · repo zeux/meshoptimizer · page 6 JavaScript API · fetched 2026-11-12 -->

# JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- js/README.md
- js/meshopt_clusterizer.js
- js/meshopt_encoder.js
- js/meshopt_encoder.test.js
- js/meshopt_simplifier.js
- tools/wasmpack.py
- tools/wasmstubs.cpp

</details>



The JavaScript API for meshoptimizer provides web applications with access to high-performance mesh optimization and decompression functionality through WebAssembly. This integration allows for efficient processing and loading of 3D meshes directly in the browser, supporting both ES modules and CommonJS formats.

## Overview

The JavaScript integration is built around several specialized modules, each wrapping a subset of the native C++ library's functionality. These modules are compiled to WebAssembly using a custom pipeline involving `wasmpack.py` to embed and compress the WASM binary within the JavaScript source files.

```mermaid
graph TD
    subgraph "NPM Package Structure"
        Decoder["MeshoptDecoder (.mjs / .cjs)"]
        Encoder["MeshoptEncoder (.js)"]
        Simplifier["MeshoptSimplifier (.js)"]
        Clusterizer["MeshoptClusterizer (.js)"]
        Tangents["MeshoptTangents (.js)"]
    end

    subgraph "WASM Pipeline"
        WasmStubs["wasmstubs.cpp"]
        WasmPack["wasmpack.py"]
        Clang["Clang/WASI-SDK"]
    end

    subgraph "Internal Patterns"
        Ready["ready Promise"]
        Supported["supported Boolean"]
        Workers["WebWorkers (Decoder only)"]
    end

    Clang --> WasmPack
    WasmPack --> Decoder & Encoder & Simplifier & Clusterizer & Tangents
    WasmStubs --> Clang

    Decoder --> Ready & Supported & Workers
    Encoder --> Ready & Supported
    Simplifier --> Ready & Supported
```

Sources: [js/README.md:3-12](), [Makefile:171-194](), [tools/wasmpack.py:1-49]()

## Module Structure and Initialization

Each component follows a consistent pattern for initialization and availability checks. Because WebAssembly compilation is asynchronous, applications must wait for the module to be initialized before calling any API functions.

| Property | Type | Description |
| :--- | :--- | :--- |
| `supported` | `boolean` | Indicates if the current environment supports WebAssembly. |
| `ready` | `Promise` | Resolves when WASM compilation and initialization are complete. |

### Usage Pattern
```javascript
import { MeshoptDecoder } from 'meshoptimizer';

if (MeshoptDecoder.supported) {
    MeshoptDecoder.ready.then(() => {
        // Safe to call functions like decodeVertexBuffer
    });
}
```

Sources: [js/README.md:9-14](), [js/meshopt_simplifier.js:3-12]()

## Compilation Pipeline

The JavaScript modules are generated via a specialized build process defined in the `Makefile`. This process uses the WASI-SDK to target `wasm32-wasi`.

1.  **Stubbing**: `tools/wasmstubs.cpp` provides minimal libc implementations (like `sbrk`, `memcpy`, `memset`) to keep the WASM binary size small.
2.  **Compilation**: `clang++` compiles specific C++ source files for each module (e.g., `src/simplifier.cpp` for the Simplifier).
3.  **Packing**: `tools/wasmpack.py` takes the resulting `.wasm` file, compresses it, and patches it into the `.js` or `.mjs` template as a base64-encoded string.

```mermaid
graph LR
    subgraph "Code Entity Space"
        STUBS["tools/wasmstubs.cpp"]
        PACKER["tools/wasmpack.py"]
        SRC["src/*.cpp"]
    end

    subgraph "Build Targets"
        D_WASM["build/decoder_base.wasm"]
        S_WASM["build/simplifier.wasm"]
        JS_OUT["js/meshopt_simplifier.js"]
    end

    SRC --> D_WASM
    SRC --> S_WASM
    STUBS --> D_WASM
    STUBS --> S_WASM
    D_WASM --> PACKER
    S_WASM --> PACKER
    PACKER --> JS_OUT
```

Sources: [Makefile:36-61](), [Makefile:171-194](), [tools/wasmstubs.cpp:1-32](), [tools/wasmpack.py:34-40]()

## Sub-Modules

The JavaScript API is divided into several child modules, each covering a specific part of the mesh processing pipeline.

### [MeshoptDecoder](#6.1)
The primary module for runtime decompression. It includes both scalar and SIMD WebAssembly variants, automatically selecting the best one for the browser. It supports vertex/index decompression and attribute filters (Octahedral, Quaternion, Exponential, Color).
For details, see [MeshoptDecoder](#6.1).

### [MeshoptSimplifier](#6.2)
This group of modules provides mesh processing capabilities directly in the browser or Node.js:
*   **MeshoptSimplifier**: Edge-collapse simplification (`simplify`, `simplifySloppy`).
*   **MeshoptEncoder**: Compression and optimization (`encodeVertexBuffer`, `reorderMesh`).
*   **MeshoptClusterizer**: Meshlet generation and bounds computation.
*   **MeshoptTangents**: Tangent space generation.
For details, see [MeshoptSimplifier](#6.2).

### [Web Demos](#6.3)
The repository includes interactive web demos that showcase the library's integration with popular engines like `three.js`. These demos demonstrate the use of the `MeshoptDecoder` for loading compressed GLBs and the `MeshoptSimplifier` for real-time LOD generation.
For details, see [Web Demos](#6.3).

Sources: [js/README.md:16-56](), [js/meshopt_encoder.js:3-10](), [js/meshopt_clusterizer.js:3-10]()

---

