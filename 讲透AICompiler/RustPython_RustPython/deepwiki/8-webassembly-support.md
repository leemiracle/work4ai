<!-- source: DeepWiki mcp.deepwiki.com · repo RustPython/RustPython · page 8 WebAssembly Support · fetched 2026-11-17 -->

# WebAssembly Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile.bin](Dockerfile.bin)
- [Dockerfile.wasm](Dockerfile.wasm)
- [Lib/_dummy_os.py](Lib/_dummy_os.py)
- [wasm/.gitignore](wasm/.gitignore)
- [wasm/.prettierrc](wasm/.prettierrc)
- [wasm/README.md](wasm/README.md)
- [wasm/demo/package-lock.json](wasm/demo/package-lock.json)
- [wasm/demo/package.json](wasm/demo/package.json)
- [wasm/demo/snippets/fibonacci.py](wasm/demo/snippets/fibonacci.py)
- [wasm/demo/snippets/import_pypi.py](wasm/demo/snippets/import_pypi.py)
- [wasm/demo/snippets/mandelbrot.py](wasm/demo/snippets/mandelbrot.py)
- [wasm/demo/src/index.ejs](wasm/demo/src/index.ejs)
- [wasm/demo/src/style.css](wasm/demo/src/style.css)
- [wasm/demo/webpack.config.js](wasm/demo/webpack.config.js)
- [wasm/example/index.html](wasm/example/index.html)
- [wasm/notebook/package.json](wasm/notebook/package.json)
- [wasm/notebook/snippets/python-js-css/main.txt](wasm/notebook/snippets/python-js-css/main.txt)
- [wasm/notebook/snippets/python-js.txt](wasm/notebook/snippets/python-js.txt)
- [wasm/notebook/snippets/python-markdown-math.txt](wasm/notebook/snippets/python-markdown-math.txt)
- [wasm/notebook/src/editor.js](wasm/notebook/src/editor.js)
- [wasm/notebook/src/index.ejs](wasm/notebook/src/index.ejs)
- [wasm/notebook/src/index.js](wasm/notebook/src/index.js)
- [wasm/notebook/src/process.js](wasm/notebook/src/process.js)
- [wasm/notebook/src/style.css](wasm/notebook/src/style.css)
- [wasm/notebook/src/tools.js](wasm/notebook/src/tools.js)
- [wasm/notebook/webpack.config.js](wasm/notebook/webpack.config.js)

</details>



## Purpose and Scope

This document covers RustPython's WebAssembly compilation capabilities, including building for WASI runtimes and browser environments, deployment strategies, and the JavaScript interoperability layer. RustPython is designed to be highly portable, allowing the same Python code to run in standard CLI environments and within modern WebAssembly runtimes.

RustPython supports two distinct WebAssembly deployment models:
- **WASI target** (`wasm32-wasip1`): Standalone modules that run in WASI-compliant runtimes (like Wasmer or Wasmtime) for server-side or CLI usage.
- **Browser target**: JavaScript-integrated modules compiled with `wasm-pack` for in-browser Python execution.

For details on WASI deployment, see [WASI Deployment](#8.1). For details on browser integration, see [Browser Integration](#8.2).

## WebAssembly Architecture

RustPython's WebAssembly support bridges the gap between the Rust-implemented VM and the WebAssembly execution environment.

```mermaid
graph TB
    subgraph "RustPython Codebase"
        VM["rustpython-vm"]
        WasmCrate["crates/wasm/"]
        Stdlib["rustpython-stdlib"]
    end
    
    subgraph "WASI Environment"
        WASITarget["wasm32-wasip1"]
        WasiRuntime["WASI Runtime<br/>(Wasmer/Wasmtime)"]
        FrozenLib["Frozen Stdlib<br/>(freeze-stdlib)"]
    end
    
    subgraph "Browser Environment"
        WasmPack["wasm-pack"]
        JSAPI["JavaScript API<br/>(wasm-bindgen)"]
        BrowserDemos["Web Applications<br/>(demo/notebook)"]
    end
    
    VM --> WASITarget
    VM --> WasmPack
    WasmCrate --> WasmPack
    Stdlib --> FrozenLib
    
    WASITarget --> WasiRuntime
    FrozenLib --> WasiRuntime
    
    WasmPack --> JSAPI
    JSAPI --> BrowserDemos
```

**Sources:** [wasm/demo/package.json:1-40](), [wasm/notebook/webpack.config.js:1-73](), [Dockerfile.wasm:1-33]()

## WASI Deployment (wasm32-wasip1)

The `wasm32-wasip1` target produces a standalone WebAssembly module that conforms to the WebAssembly System Interface (WASI) specification. This target is suitable for server-side execution and CLI tools.

A key feature for WASI deployment is the `freeze-stdlib` flag. Because WASI environments may have restricted filesystem access, this feature bundles the Python standard library directly into the WASM binary.

For more details, see [WASI Deployment](#8.1).

**Sources:** [Dockerfile.wasm:14-14](), [wasm/demo/webpack.config.js:65-71]()

## Browser Integration

RustPython provides a rich integration for web browsers using `wasm-pack` and `wasm-bindgen`. This allows for bidirectional communication where JavaScript can call Python functions and vice-versa.

### Demo Applications
The project maintains two primary browser-based demonstrations:
1.  **Standard Demo**: A REPL-like interface for executing Python snippets [wasm/demo/src/index.ejs:1-85]().
2.  **Notebook**: A cell-based interactive environment supporting Python, Markdown, and Math (via KaTeX) [wasm/notebook/src/index.js:1-230]().

### Interoperability
Interoperability is handled via a dedicated WASM crate that exposes the VM to JavaScript. In the notebook environment, specific helper functions like `injectPython` and `handlePyError` are used to manage state and error reporting between the two languages [wasm/notebook/src/index.js:178-188]().

For more details, see [Browser Integration](#8.2).

**Sources:** [wasm/notebook/src/index.js:36-46](), [wasm/notebook/src/process.js:28-41](), [wasm/demo/webpack.config.js:1-73]()

## Build and Tooling

The build pipeline for WebAssembly involves several layers of tooling:
- **Rust Toolchain**: Compiles the core VM to `wasm32`.
- **wasm-pack**: Generates the JavaScript glue code and TypeScript definitions [Dockerfile.wasm:9-10]().
- **Webpack**: Bundles the generated WASM and JS with frontend assets like CodeMirror (for editing) and Xterm.js (for terminal emulation) [wasm/demo/package.json:14-23]().

### Webpack Configuration Example
The demo applications use `WasmPackPlugin` to automate the compilation of the Rust crates during the frontend build process.

```javascript
// wasm/demo/webpack.config.js:65-71
if (!env.noWasmPack) {
    config.plugins.push(
        new WasmPackPlugin({
            crateDirectory: path.join(__dirname, '../../crates/wasm'),
        }),
    );
}
```

**Sources:** [wasm/demo/webpack.config.js:65-71](), [wasm/demo/package.json:1-23](), [wasm/notebook/src/index.js:1-15]()

## Testing Infrastructure

RustPython ensures WebAssembly stability through automated CI jobs. These jobs run:
1.  **Browser Tests**: Automated UI tests using `geckodriver` and Firefox to verify the `wasm-pack` builds [wasm/demo/package.json:28-28]().
2.  **WASI Tests**: Running the Python suite within runtimes like `Wasmer`.

**Sources:** [wasm/demo/package.json:28-28](), [Dockerfile.wasm:25-25]()

---

