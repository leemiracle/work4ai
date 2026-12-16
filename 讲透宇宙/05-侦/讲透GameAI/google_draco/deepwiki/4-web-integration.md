<!-- source: DeepWiki mcp.deepwiki.com · repo google/draco · page 4 Web Integration · fetched 2026-11-12 -->

# Web Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- javascript/draco_decoder.js
- javascript/draco_decoder.wasm
- javascript/draco_decoder_gltf.js
- javascript/draco_decoder_gltf.wasm
- javascript/draco_encoder.js
- javascript/draco_wasm_wrapper.js
- javascript/draco_wasm_wrapper_gltf.js
- javascript/npm/draco3d/package.json
- javascript/npm/draco3dgltf/package.json
- maya/draco_maya_wrapper_macos.tar.bz
- maya/draco_maya_wrapper_windows.tar.bz
- src/draco/core/draco_version.h
- unity/Plugin/libdracodec_unity_android.tar.bz
- unity/Plugin/libdracodec_unity_ios.tar.bz
- unity/Plugin/libdracodec_unity_macos.tar.bz

</details>



This page documents Draco's web integration capabilities, explaining how the library can be used in web browsers to decode compressed 3D models. Draco provides JavaScript and WebAssembly decoders that integrate with 3D rendering libraries like Three.js, enabling efficient loading and display of compressed 3D geometry in web applications.

For details on the specific JS interfaces, see [JavaScript API](#4.1). For technical details on the Wasm implementation, see [WebAssembly Support](#4.2).

## Architecture Overview

Draco's web integration follows a modular architecture designed for efficient decoding in browser environments. It leverages Emscripten-generated glue code to bridge the high-performance C++ core with the browser's JavaScript environment.

### Code-to-System Mapping
The following diagram maps the logical web components to the specific files and modules within the Draco repository.

```mermaid
graph TD
    subgraph "Natural Language: Web Environment"
        JS_API["JavaScript API"]
        WASM_CORE["Wasm Execution Engine"]
        GLTF_EXT["glTF Extension Support"]
    end

    subgraph "Code Entity: Draco Repository"
        DracoDecoderModule["DracoDecoderModule (draco_decoder.js)"]
        WasmBinary["draco_decoder.wasm"]
        WasmWrapper["draco_wasm_wrapper.js"]
        GltfDecoder["draco_decoder_gltf.js"]
    end

    JS_API --- DracoDecoderModule
    WASM_CORE --- WasmBinary
    WASM_CORE --- WasmWrapper
    GLTF_EXT --- GltfDecoder
```
Sources: [javascript/draco_decoder.js:2-8](), [javascript/draco_wasm_wrapper.js:1-2]()

## Decoder Modules

Draco provides two primary decoder types for web environments, typically distributed via NPM packages like `draco3d` [javascript/npm/draco3d/package.json:2-5]() and `draco3dgltf` [javascript/npm/draco3dgltf/package.json:2-5]().

| Component | File Path | Role |
|:---|:---|:---|
| **JavaScript Decoder** | `javascript/draco_decoder.js` | Emscripten-generated module containing the core decoding logic. [javascript/draco_decoder.js:2-8]() |
| **WebAssembly Decoder** | `javascript/draco_decoder.wasm` | Compiled C++ core for high-performance decompression. [javascript/draco_decoder.wasm:1]() |
| **Wasm Wrapper** | `javascript/draco_wasm_wrapper.js` | Helper script to manage Wasm memory and module instantiation. [javascript/draco_wasm_wrapper.js:1-10]() |
| **Encoder** | `javascript/draco_encoder.js` | JavaScript interface for compressing meshes in web/Node.js environments. [javascript/draco_encoder.js:2-8]() |

### Versioning
The web modules are aligned with the core C++ library version. The current version is defined in the core headers and reflected in the NPM manifests.
*   **Library Version:** `1.5.7` [src/draco/core/draco_version.h:21]()
*   **NPM Version:** `1.5.7` [javascript/npm/draco3d/package.json:3]()

## Decoder Lifecycle and Initialization

The decoder initialization process ensures that the runtime environment (Web or Node.js) is correctly detected and the appropriate binary assets are loaded.

```mermaid
sequenceDiagram
    participant App as "Web Application"
    participant Mod as "DracoDecoderModule (JS)"
    participant Wasm as "draco_decoder.wasm"

    App->>Mod: Instantiate Module()
    Mod->>Mod: Detect ENVIRONMENT_IS_WEB/NODE
    alt is WebAssembly Supported
        Mod->>Wasm: Fetch/Load Binary
        Wasm->>Mod: instantiate(ma)
    end
    Mod->>Mod: onRuntimeInitialized()
    Mod-->>App: resolve(readyPromise)
```
Sources: [javascript/draco_decoder.js:8](), [javascript/draco_decoder.js:10](), [javascript/draco_decoder.wasm:1]()

## Key Features

### 1. Multi-Environment Support
The JavaScript glue code detects whether it is running in a browser `window`, a `Worker`, or `Node.js` [javascript/draco_decoder.js:8](). This allows Draco to be used in server-side geometry processing or client-side rendering.

### 2. Version Validation
The `isVersionSupported` function [javascript/draco_decoder.js:8]() ensures that the decoder can handle the bitstream version of the input data. It currently supports major versions up to 1 and specific minor version ranges [javascript/draco_decoder.js:8]().

### 3. Parallel Decoding
While the core decoder is synchronous, web integrations (like the Three.js `DRACOLoader`) typically wrap these modules in Web Workers to prevent blocking the main UI thread during heavy decompression tasks.

## Integration Examples

### Node.js Integration
In Node.js, the decoder utilizes the `fs` module to load the Wasm binary and provides a synchronous or asynchronous interface for reading data [javascript/draco_decoder.js:8]().

### glTF Support
For glTF assets, a specialized version of the decoder (`draco3dgltf`) is provided. This package is optimized for the `KHR_draco_mesh_compression` extension requirements [javascript/npm/draco3dgltf/package.json:4]().

---

**Next Steps:**
*   For detailed API usage and Three.js integration, see [JavaScript API](#4.1).
*   For low-level WebAssembly configuration and performance tuning, see [WebAssembly Support](#4.2).

---

