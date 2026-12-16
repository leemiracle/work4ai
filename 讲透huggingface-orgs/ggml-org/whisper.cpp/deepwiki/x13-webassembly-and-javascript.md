<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page WebAssembly and JavaScript · fetched 2026-11-18 -->

# WebAssembly and JavaScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/javascript/CMakeLists.txt](bindings/javascript/CMakeLists.txt)
- [bindings/javascript/README.md](bindings/javascript/README.md)
- [bindings/javascript/emscripten.cpp](bindings/javascript/emscripten.cpp)
- [bindings/javascript/package-tmpl.json](bindings/javascript/package-tmpl.json)
- [bindings/javascript/whisper.js](bindings/javascript/whisper.js)
- [examples/bench.wasm/CMakeLists.txt](examples/bench.wasm/CMakeLists.txt)
- [examples/bench.wasm/README.md](examples/bench.wasm/README.md)
- [examples/bench.wasm/index-tmpl.html](examples/bench.wasm/index-tmpl.html)
- [examples/command.wasm/README.md](examples/command.wasm/README.md)
- [examples/command.wasm/index-tmpl.html](examples/command.wasm/index-tmpl.html)
- [examples/command/README.md](examples/command/README.md)
- [examples/helpers.js](examples/helpers.js)
- [examples/lsp/README.md](examples/lsp/README.md)
- [examples/server.py](examples/server.py)
- [examples/stream.wasm/README.md](examples/stream.wasm/README.md)
- [examples/stream.wasm/emscripten.cpp](examples/stream.wasm/emscripten.cpp)
- [examples/stream.wasm/index-tmpl.html](examples/stream.wasm/index-tmpl.html)
- [examples/stream/README.md](examples/stream/README.md)
- [examples/sycl/README.md](examples/sycl/README.md)
- [examples/talk-llama/README.md](examples/talk-llama/README.md)
- [examples/wchess/README.md](examples/wchess/README.md)
- [examples/wchess/wchess.wasm/CMakeLists.txt](examples/wchess/wchess.wasm/CMakeLists.txt)
- [examples/wchess/wchess.wasm/index-tmpl.html](examples/wchess/wchess.wasm/index-tmpl.html)
- [examples/whisper.wasm/CMakeLists.txt](examples/whisper.wasm/CMakeLists.txt)
- [examples/whisper.wasm/README.md](examples/whisper.wasm/README.md)
- [examples/whisper.wasm/emscripten.cpp](examples/whisper.wasm/emscripten.cpp)
- [examples/whisper.wasm/index-tmpl.html](examples/whisper.wasm/index-tmpl.html)

</details>



## Purpose and Scope

This page documents the WebAssembly (WASM) and JavaScript integration layer in `whisper.cpp`, enabling the Whisper ASR transformer model to execute entirely client-side inside web browsers. Using [Emscripten](https://emscripten.org/), the C++ core of `whisper.cpp` and `ggml` is compiled into WASM modules utilizing 128-bit WebAssembly SIMD intrinsics `[examples/whisper.wasm/README.md:11-12]`. 

The scope includes the Emscripten binding code (`bindings/javascript/emscripten.cpp`), the browser-facing build configuration (`examples/whisper.wasm/CMakeLists.txt`), threading support via `coi-serviceworker.js`, and the suite of browser demonstration applications: `whisper.wasm`, `stream.wasm`, `command.wasm`, `bench.wasm`, and `wchess.wasm`.

Sources: `examples/whisper.wasm/README.md:1-68()`, `bindings/javascript/emscripten.cpp:1-94()`

---

## Emscripten C++ to JavaScript Bindings

The JavaScript binding bridges browser scripting environments with the native C++ functions exposed by `whisper.h`. The Emscripten bindings are defined using `EMSCRIPTEN_BINDINGS` macros, mapping C++ functions and runtime wrappers to callable JavaScript objects `[bindings/javascript/emscripten.cpp:20-93]`.

### Key Exposed Functions

- `init(path_model)`: Wraps `whisper_init_from_file_with_params` to load a GGUF/GGML model file into global context `g_context` `[bindings/javascript/emscripten.cpp:21-32]`.
- `free()`: Releases the model context via `whisper_free` `[bindings/javascript/emscripten.cpp:34-39]`.
- `full_default(audio, lang, translate)`: Configures a `whisper_full_params` structure with greedy sampling, sets up thread counts based on `std::thread::hardware_concurrency()`, copies audio buffers from JavaScript typed arrays into WebAssembly heap memory, and invokes `whisper_full` `[bindings/javascript/emscripten.cpp:41-92]`.

```mermaid
graph TD
    A["JavaScript Frontend"] -->| "init(path_model)" | B["emscripten::function('init')"]
    B -->| "whisper_init_from_file_with_params" | C["struct whisper_context* g_context"]
    A -->| "full_default(audio, lang, translate)" | D["emscripten::function('full_default')"]
    D -->| "whisper_full_params" | E["whisper_full(...)"]
    E -->| "GGML Tensor Ops" | F["WebAssembly Heap (HEAPU8)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Emscripten binding architecture bridging JavaScript invocation to native Whisper C++ execution.*

Sources: `bindings/javascript/emscripten.cpp:1-94()`

---

## Data Flow and Memory Management

Passing audio data from the browser's JavaScript runtime to the WebAssembly heap requires copying floating-point PCM samples into a shared memory layout. 

1. **Audio Acquisition**: Audio is captured via HTML5 file inputs or microphone streams (via `MediaStreamAPI`) at a sample rate of 16kHz (`WHISPER_SAMPLE_RATE`).
2. **Buffer Allocation**: The Emscripten binding extracts the length (`n`) of the incoming JavaScript audio array `[bindings/javascript/emscripten.cpp:58]`.
3. **Memory View Creation**: A vector `pcmf32` is resized to `n`, and a memory view is constructed over Emscripten's exported `HEAPU8` buffer (`emscripten::val::module_property("HEAPU8")`) `[bindings/javascript/emscripten.cpp:60-65]`.
4. **Data Copy**: JavaScript copies audio bytes into the WASM memory view via `.call<void>("set", audio)` `[bindings/javascript/emscripten.cpp:66]`.
5. **Inference Execution**: `whisper_full` processes the PCM buffer in the WebAssembly module, utilizing multi-threading constrained by `INITIAL_MEMORY=512MB` and `MAXIMUM_MEMORY=2000MB` with memory growth enabled `[examples/whisper.wasm/CMakeLists.txt:35-37]`, `[bindings/javascript/emscripten.cpp:87]`.

```mermaid
sequenceDiagram
    participant JS as "JavaScript Runtime"
    participant WASM as "Emscripten HEAPU8"
    participant CPP as "whisper_full"

    JS->>JS: "Capture Audio Float32Array"
    JS->>WASM: "Allocate vector pcmf32.resize(n)"
    JS->>WASM: "memoryView.set(audio)"
    WASM->>CPP: "whisper_full(g_context, params, pcmf32.data(), n)"
    CPP-->>JS: "Print Realtime / Emit Transcripts"
```
*Figure 2: Sequence of data transfer from JavaScript audio arrays to the WebAssembly memory heap.*

Sources: `bindings/javascript/emscripten.cpp:41-93()`, `examples/whisper.wasm/CMakeLists.txt:31-41()`

---

## WASM Demo Applications

`whisper.cpp` provides several specialized WASM demonstration applications located under `examples/`. Each demo targets a specific use case and is compiled using Emscripten via CMake.

| Demo Name | Source Directory | Primary Purpose |
| :--- | :--- | :--- |
| **whisper.wasm** | `examples/whisper.wasm/` | General-purpose file & microphone transcription with model download options (`tiny`, `base`, `small`, and quantized variants) `[examples/whisper.wasm/README.md:1-18]`, `[examples/whisper.wasm/CMakeLists.txt:44-50]`. |
| **stream.wasm** | `examples/stream.wasm/` | Real-time streaming transcription of microphone audio sliced into rolling windows `[examples/stream.wasm/README.md:1-5]`, `[examples/stream.wasm/index-tmpl.html:4-4]`. |
| **command.wasm** | `examples/command.wasm/` | Voice assistant example that classifies recognized speech into restricted command vocabularies `[examples/command.wasm/README.md:1-5]`. |
| **bench.wasm** | `examples/bench.wasm/` | Performance benchmarking suite measuring token throughput and graph processing latency in browser runtimes `[examples/bench.wasm/README.md:1-5]`. |
| **wchess.wasm** | `examples/wchess/` | Voice-controlled chess game integrating speech command recognition with chess move validation `[examples/whisper.wasm/README.md:55]`. |

Sources: `examples/whisper.wasm/README.md:1-68()`, `examples/stream.wasm/README.md:1-46()`, `examples/command.wasm/README.md:1-48()`, `examples/bench.wasm/README.md:1-48()`, `examples/whisper.wasm/CMakeLists.txt:1-51()`

---

## Build System and Multithreading Configuration

Building the WASM targets requires [Emscripten SDK](https://emscripten.org/) and `emcmake`. 

```bash
git clone https://github.com/ggml-org/whisper.cpp
cd whisper.cpp
mkdir build-em && cd build-em
emcmake cmake ..
make -j
```
*Figure 3: Emscripten CMake build sequence.*

### Single File vs. Modular Outputs

By default, the WASM targets are built with `WHISPER_WASM_SINGLE_FILE=ON`, which embeds the compiled WebAssembly binary as a base64 encoded string directly inside the main JavaScript file (`main.js`) `[examples/whisper.wasm/README.md:55-58]`. Passing `-DWHISPER_WASM_SINGLE_FILE=OFF` instructs CMake to generate a discrete `.wasm` binary file (e.g., `libmain.wasm`) `[examples/whisper.wasm/README.md:59-63]`.

### Multithreading and Cross-Origin Isolation (`coi-serviceworker.js`)

Because `whisper.cpp` leverages pthreads (`-s USE_PTHREADS=1`) for parallel matrix operations across CPU cores, browsers require **Cross-Origin Isolation** headers (`Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`) to enable `SharedArrayBuffer`. The demo pages automatically include `coi-serviceworker.js` to register a service worker that injects these isolation headers locally when served via Python or static web servers `[examples/whisper.wasm/index-tmpl.html:27]`, `[examples/whisper.wasm/CMakeLists.txt:33]`.

Sources: `examples/whisper.wasm/README.md:29-68()`, `examples/whisper.wasm/CMakeLists.txt:1-51()`, `examples/whisper.wasm/index-tmpl.html:1-30()`

---

