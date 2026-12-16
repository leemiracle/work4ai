<!-- source: DeepWiki mcp.deepwiki.com · repo onnxsim/onnxsim · page 4 Web Interface · fetched 2026-11-17 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/convertmodel/index.html](scripts/convertmodel/index.html)
- [scripts/convertmodel/interface.cpp](scripts/convertmodel/interface.cpp)
- [scripts/convertmodel/worker.js](scripts/convertmodel/worker.js)

</details>



This page describes the browser-based ONNX model converter hosted at `onnxsim.github.io/onnxsim`. It covers the client-side architecture, the UI flow in `index.html`, the Web Worker in `worker.js`, and the Emscripten bindings in `interface.cpp` that expose the C++ simplification logic to JavaScript. All processing happens entirely in the browser — no model data is sent to a server.

For the build process that produces the WASM artifact consumed here, see [WebAssembly Build](#6.2). For deployment via GitHub Actions, see [Web App Deployment](#7.2).

---

## How It Works

The web app compiles the same C++ simplification core used by the Python API and CLI into a WebAssembly module (`onnxsim.js` + `onnxsim.wasm`). The JavaScript frontend loads this module and offloads all computation to a Web Worker so the browser UI remains responsive during processing.

**Key property:** The `.onnx` file bytes never leave the browser. Parsing, simplification, and serialization all happen within the WASM runtime in the worker thread.

---

## Component Map

**Figure: Web Interface Component Relationships**

```mermaid
flowchart TD
    subgraph "Browser Main Thread"
        UI["index.html\n(UI, radio buttons, checkboxes, file input)"]
        Worker_API["new Worker(\"worker.js\")"]
        DL["Download Button\n(data: URL trigger)"]
    end

    subgraph "Browser Worker Thread"
        WJ["worker.js\nWeb Worker"]
        WASM["onnxsim.js + onnxsim.wasm\n(Emscripten WASM module)"]
    end

    subgraph "WASM Exports (interface.cpp)"
        SIM["onnxsimplify_export()"]
        OPT["onnxoptimizer_optimize()"]
        OPT_FIXED["onnxoptimizer_optimize_fixed()"]
        PASSES["onnxoptimizer_passes()"]
        FUSE_PASSES["onnxoptimizer_fuse_elimination_passes()"]
    end

    subgraph "C++ Core"
        SIMPLIFY_CPP["Simplify() in onnxsim.cpp"]
        OPT_LIB["onnx::optimization::Optimize()"]
        OPT_FIXED_LIB["onnx::optimization::OptimizeFixed()"]
    end

    UI -->|"postMessage([mode, buf, passes, ...])"| Worker_API
    Worker_API --> WJ
    WJ -->|"importScripts"| WASM
    WJ -->|"runtime.onnxsimplify_export()"| SIM
    WJ -->|"runtime.onnxoptimizer_optimize()"| OPT
    WJ -->|"runtime.onnxoptimizer_optimize_fixed()"| OPT_FIXED
    SIM --> SIMPLIFY_CPP
    OPT --> OPT_LIB
    OPT_FIXED --> OPT_FIXED_LIB
    WJ -->|"postMessage(['convert-done', dataURL])"| UI
    UI --> DL
```

Sources: [scripts/convertmodel/index.html:1-115](), [scripts/convertmodel/worker.js:1-55](), [scripts/convertmodel/interface.cpp:1-119]()

---

## Operation Modes

The UI exposes three distinct processing modes, selectable via radio buttons. The chosen mode is sent as the first element of the `postMessage` array from the main thread to the worker.

| Mode | Radio Value | Worker Dispatch | C++ Function Called |
|---|---|---|---|
| Simplify | `simplify` | `runtime.onnxsimplify_export()` | `Simplify()` in `onnxsim.cpp` |
| Optimize | `optimize` | `runtime.onnxoptimizer_optimize()` | `onnx::optimization::Optimize()` |
| Fixed Optimize | `optimize_fixed` | `runtime.onnxoptimizer_optimize_fixed()` | `onnx::optimization::OptimizeFixed()` |

Sources: [scripts/convertmodel/index.html:88-99](), [scripts/convertmodel/worker.js:20-44](), [scripts/convertmodel/interface.cpp:55-101]()

### Mode-Specific Options

**Simplify mode** reads three additional controls that are passed to `onnxsimplify_export()`:

| Control | Element ID | Parameter |
|---|---|---|
| Constant folding toggle | `id_simplify_constant_fold` | `constant_folding` (bool) |
| Shape inference toggle | `id_simplify_shape_inference` | `shape_inference` (bool) |
| Tensor size threshold | `id_simplify_tensor_size_threshold` | `tensor_size_threshold` (size_t, default `1000000000`) |

When mode is `simplify`, the pass list sent to the worker is the set of **unchecked** optimizer passes (i.e., passes to skip). When mode is `optimize` or `optimize_fixed`, the pass list is the set of **checked** passes to apply.

Sources: [scripts/convertmodel/index.html:59-78](), [scripts/convertmodel/index.html:101-111]()

---

## UI Flow

**Figure: User Interaction Sequence**

```mermaid
sequenceDiagram
    participant U as "User (Browser)"
    participant M as "index.html (Main Thread)"
    participant W as "worker.js (Worker Thread)"
    participant C as "WASM (interface.cpp)"

    U->>M: "Select .onnx file"
    M->>M: "Read mode, passes, options"
    M->>M: "file.arrayBuffer() → buf"
    M->>W: "postMessage([mode, buf, passes, constant_fold, shape_inference, threshold])"
    W->>C: "runtime.onnxsimplify_export() or optimize variant"
    C->>C: "ParseFromArray → Simplify/Optimize → SerializeToString"
    C-->>W: "typed_memory_view (byte array)"
    W->>W: "result.toBase64() → data: URL"
    W-->>M: "postMessage(['convert-done', dataURL])"
    M->>U: "Enable Download button"
    U->>M: "Click Download"
    M->>U: "Trigger <a> download"
```

Sources: [scripts/convertmodel/index.html:31-80](), [scripts/convertmodel/worker.js:15-54]()

### Output Filename

The download filename is derived from the input filename with the mode appended before `.onnx`. For example, uploading `resnet.onnx` with mode `simplify` produces `resnet.simplify.onnx`.

Sources: [scripts/convertmodel/index.html:63-63]()

---

## WASM Module: `interface.cpp`

`scripts/convertmodel/interface.cpp` is compiled by Emscripten and serves as the bridge between JavaScript and the C++ core. It uses the `emscripten::bind` API to expose five functions to JavaScript.

### Exported Functions

**Figure: WASM Binding Exports**

```mermaid
flowchart LR
    subgraph "EMSCRIPTEN_BINDINGS (interface.cpp:111-119)"
        F1["onnxsimplify_export(data, skip_optimizers, constant_folding, shape_inference, tensor_size_threshold)"]
        F2["onnxoptimizer_optimize(data, passes_ary)"]
        F3["onnxoptimizer_optimize_fixed(data, passes_ary)"]
        F4["onnxoptimizer_passes()"]
        F5["onnxoptimizer_fuse_elimination_passes()"]
    end

    F1 -->|"calls"| SIMPLIFY["Simplify() (onnxsim.h)"]
    F1 -->|"validates via"| CHECK["onnx::checker::check_model()"]
    F2 -->|"calls"| OPT["onnx::optimization::Optimize()"]
    F3 -->|"calls"| OPT_FIXED["onnx::optimization::OptimizeFixed()"]
    F4 -->|"calls"| GET_PASSES["onnx::optimization::GetAvailablePasses()"]
    F5 -->|"calls"| GET_FUSE["onnx::optimization::GetFuseAndEliminationPass()"]
```

Sources: [scripts/convertmodel/interface.cpp:10-119]()

### `onnxsimplify_export`

[scripts/convertmodel/interface.cpp:10-53]()

Takes raw model bytes as a `std::string`, deserializes with `ParseFromArray`, calls `Simplify()`, then validates the result with `onnx::checker::check_model()`. If any step fails, returns `em::val::null()`. On success, returns a `typed_memory_view` over the serialized bytes.

Note the `static std::string result` for the serialized output — this is a module-lifetime buffer reused across calls.

### `onnxoptimizer_optimize` and `onnxoptimizer_optimize_fixed`

[scripts/convertmodel/interface.cpp:55-101]()

Both follow the same pattern: deserialize → apply optimizer passes → serialize. `optimize` calls `onnx::optimization::Optimize()` and `optimize_fixed` calls `onnx::optimization::OptimizeFixed()`. Neither performs ONNX model validity checking after the fact, unlike `onnxsimplify_export`.

### Pass List Initialization

When the page loads, `create_onnxsim()` is called in the main thread (separately from the worker) to populate the checkbox list using `onnxoptimizer_passes()` and `onnxoptimizer_fuse_elimination_passes()`. Passes returned by `onnxoptimizer_fuse_elimination_passes()` are pre-checked.

Sources: [scripts/convertmodel/index.html:6-29]()

---

## Web Worker: `worker.js`

[scripts/convertmodel/worker.js:1-55]()

The worker uses `importScripts("./onnxsim.js")` to load the WASM module, then calls `create_onnxsim()` with two hooks:

- **`preRun`**: Sets `runtime.ENV.LOG_THRESHOLD = "-1"` to enable verbose C++ logging output.
- **`print` / `printErr`**: Forwards `stdout` and `stderr` lines to the main thread via `postMessage(["stdout", str])` and `postMessage(["stderr", str])`, which the main thread appends to the `#log-output` `<pre>` element.

After `create_onnxsim()` resolves, the worker registers a `message` listener that dispatches on `e.data[0]` (the mode string) and calls the appropriate WASM export.

### Message Protocol

| Direction | Format | Description |
|---|---|---|
| Main → Worker | `[mode, buf, passes, constant_fold?, shape_inference?, threshold?]` | Trigger processing; `buf` is `ArrayBuffer` (transferred) |
| Worker → Main | `["stdout", str]` | C++ stdout line |
| Worker → Main | `["stderr", str]` | C++ stderr line |
| Worker → Main | `["convert-done", dataURL]` | Base64 `data:` URL of result bytes |

Sources: [scripts/convertmodel/worker.js:1-55](), [scripts/convertmodel/index.html:37-57]()

---

## Deployment

The files `index.html`, `worker.js`, `onnxsim.js`, and `onnxsim.wasm` are all placed together in `scripts/convertmodel/` and deployed as a static site to GitHub Pages. The WASM artifact is produced by the `static.yml` workflow using Emscripten. See [Web App Deployment](#7.2) for the full CI pipeline. See [WebAssembly Build](#6.2) for the build instructions.

---

