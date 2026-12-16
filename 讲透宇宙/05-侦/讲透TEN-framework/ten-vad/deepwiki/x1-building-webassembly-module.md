<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Building WebAssembly Module · fetched 2026-11-25 -->

# Building WebAssembly Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sample_array.js](examples/sample_array.js)
- [examples/test_browser.html](examples/test_browser.html)
- [examples/test_node.js](examples/test_node.js)
- [lib/Web/README.md](lib/Web/README.md)
- [lib/Web/ten_vad.d.ts](lib/Web/ten_vad.d.ts)
- [lib/Web/ten_vad.js](lib/Web/ten_vad.js)
- [lib/Web/ten_vad.wasm](lib/Web/ten_vad.wasm)

</details>



This document describes the process of building TEN VAD as a WebAssembly module using Emscripten. It covers the build architecture, CMake configuration, compiler flags, and build commands required to generate `ten_vad.wasm` and `ten_vad.js` for browser and Node.js environments.

For information about building native C/C++ example applications with ONNX Runtime, see [7.3.1](#7.3.1). For general build prerequisites and dependencies, see [7.1](#7.1). For JavaScript/WebAssembly API usage, see [2.4.5](#2.4.5) and [4.5](#4.5).

## Overview

The WebAssembly build produces a standalone module that can run in web browsers and Node.js environments. The build process consists of two stages: first compiling an inference engine static library, then linking it with VAD processing code into a WebAssembly module.

## Build Architecture

```mermaid
graph LR
    subgraph "Source Code"
        InferSrc["Inference Engine\nC/C++ Sources"]
        VADSrc["VAD Processing\nC/C++ Sources"]
        Header["include/ten_vad.h"]
    end
    
    subgraph "Stage 1: Static Library"
        CMake1["CMake Configuration\nStatic Library Flags"]
        Compile1["emcc/em++ Compilation"]
        StaticLib["libInferEngine.a\n~200KB"]
    end
    
    subgraph "Stage 2: WASM Module"
        CMake2["CMake Configuration\nWASM Link Flags"]
        Link["emcc Linking"]
        WASMJS["ten_vad.js\n~5KB ES6 Module"]
        WASMBin["ten_vad.wasm\n~278KB Binary"]
    end
    
    subgraph "Output & Usage"
        NodeTest["test_node.js\nNode.js Example"]
        BrowserTest["test_browser.html\nBrowser Example"]
    end
    
    InferSrc --> CMake1
    CMake1 --> Compile1
    Compile1 --> StaticLib
    
    VADSrc --> CMake2
    Header --> CMake2
    StaticLib --> Link
    CMake2 --> Link
    Link --> WASMJS
    Link --> WASMBin
    
    WASMJS --> NodeTest
    WASMBin --> NodeTest
    WASMJS --> BrowserTest
    WASMBin --> BrowserTest
```

**Build Architecture: Two-Stage Compilation Process**

The build separates the inference engine (proprietary/third-party code) from public VAD processing code. This allows independent optimization and maintenance of each component.

Sources: [lib/Web/README.md:16-40]()

## Prerequisites

### Required Tools

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Emscripten SDK | Latest stable | WebAssembly compiler toolchain |
| CMake | 3.10+ | Build system generator |
| Python | 3.6+ | Build scripts and tools |

### Environment Setup

```bash
# Install and activate Emscripten SDK
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh

# Verify installation
emcc --version
```

The `$EMSDK` environment variable must point to the Emscripten SDK root directory.

Sources: [lib/Web/README.md:186-190]()

## Stage 1: Static Library Configuration

### CMake Configuration for libInferEngine.a

```cmake
# Compiler selection
set(CMAKE_C_COMPILER emcc)
set(CMAKE_CXX_COMPILER em++)

# Optimization and compatibility flags
set(CMAKE_CXX_FLAGS
    "${CMAKE_CXX_FLAGS} \
    -std=c++11 \
    -s ALLOW_MEMORY_GROWTH=1 \
    -s LLD_REPORT_UNDEFINED \
    -fno-rtti \
    -fno-exceptions \
    -fPIE \
    -funroll-loops \
    -fvisibility=hidden \
    -finline-functions"
)

# Build static library target
add_library(InferEngine STATIC ${INFERENCE_ENGINE_SOURCES})
```

### Compiler Flags Explained

```mermaid
graph TD
    Flags["Static Library\nCompiler Flags"]
    
    Flags --> Opt["Optimization"]
    Flags --> Size["Size Reduction"]
    Flags --> Security["Security"]
    Flags --> WASM["WebAssembly"]
    
    Opt --> UnrollLoops["-funroll-loops\nLoop unrolling"]
    Opt --> Inline["-finline-functions\nAggressive inlining"]
    
    Size --> NoRTTI["-fno-rtti\nDisable RTTI\n~20-30% smaller"]
    Size --> NoExcept["-fno-exceptions\nDisable exceptions"]
    Size --> Hidden["-fvisibility=hidden\nHide internal symbols"]
    
    Security --> PIE["-fPIE\nPosition independent"]
    
    WASM --> MemGrowth["-s ALLOW_MEMORY_GROWTH=1\nDynamic allocation"]
    WASM --> Undef["-s LLD_REPORT_UNDEFINED\nReport link errors"]
```

**Static Library Compiler Flags**

| Flag Category | Flags | Impact |
|--------------|-------|--------|
| **Optimization** | `-funroll-loops`, `-finline-functions` | Faster execution, larger code size |
| **Size Reduction** | `-fno-rtti`, `-fno-exceptions`, `-fvisibility=hidden` | 20-30% size reduction |
| **WebAssembly** | `-s ALLOW_MEMORY_GROWTH=1` | Enables runtime memory expansion |
| **Security** | `-fPIE`, `-fvisibility=hidden` | Symbol hiding, position-independent code |

Sources: [lib/Web/README.md:42-76]()

## Stage 2: WebAssembly Module Configuration

### Main Module Build (Recommended)

The main module approach creates a standalone, independently loadable WebAssembly module with complete runtime support. This is the recommended configuration for TEN VAD.

```cmake
# Create executable target (generates .wasm + .js)
add_executable(ten_vad ${VAD_SOURCES})

# Link with imported static library
add_library(InferEngine STATIC IMPORTED)
set_target_properties(InferEngine PROPERTIES 
    IMPORTED_LOCATION ${INFER_ENGINE_LIB_PATH}
)
target_link_libraries(ten_vad InferEngine)

# WebAssembly-specific link flags
set_target_properties(ten_vad PROPERTIES
    LINK_FLAGS
    "-O3 \
    -s EXPORTED_FUNCTIONS='[\"_free\", \"_malloc\"]' \
    -s MODULARIZE=1 \
    -s EXPORT_ES6=1 \
    -s EXPORT_NAME=createVADModule \
    -s ALLOW_TABLE_GROWTH=1 \
    -s ENVIRONMENT='web,worker' \
    -s ALLOW_MEMORY_GROWTH=1 \
    -s ASSERTIONS=0 \
    -s DISABLE_EXCEPTION_CATCHING=1 \
    -s NO_FILESYSTEM=1 \
    -s NO_EXIT_RUNTIME=1 \
    -s STRICT=1 \
    -flto \
    -fvisibility=hidden \
    -ffunction-sections \
    -fdata-sections \
    -fomit-frame-pointer \
    -Wl,--gc-sections \
    --closure 1"
)
```

Sources: [lib/Web/README.md:86-120]()

### Linker Flags Explained

```mermaid
graph TD
    LinkFlags["WebAssembly Module\nLink Flags"]
    
    LinkFlags --> Module["Module Format"]
    LinkFlags --> Opt["Optimization"]
    LinkFlags --> Size["Size Reduction"]
    LinkFlags --> Runtime["Runtime Config"]
    LinkFlags --> Features["Feature Control"]
    
    Module --> Modularize["-s MODULARIZE=1\nES6 factory function"]
    Module --> ES6["-s EXPORT_ES6=1\nES6 module export"]
    Module --> Name["-s EXPORT_NAME=createVADModule\nFactory name"]
    
    Opt --> O3["-O3\nMaximum optimization"]
    Opt --> LTO["-flto\nLink-time optimization"]
    Opt --> GC["-Wl,--gc-sections\nDead code elimination"]
    Opt --> Closure["--closure 1\nGoogle Closure Compiler"]
    
    Size --> Sections["-ffunction-sections\n-fdata-sections\nIsolate functions/data"]
    Size --> Assertions["-s ASSERTIONS=0\nDisable runtime checks"]
    Size --> Omit["-fomit-frame-pointer\nRemove frame pointers"]
    
    Runtime --> MemGrow["-s ALLOW_MEMORY_GROWTH=1\nDynamic memory"]
    Runtime --> NoExit["-s NO_EXIT_RUNTIME=1\nPersistent runtime"]
    Runtime --> Env["-s ENVIRONMENT='web,worker'\nTarget environments"]
    
    Features --> NoFS["-s NO_FILESYSTEM=1\nRemove filesystem"]
    Features --> NoExcept["-s DISABLE_EXCEPTION_CATCHING=1\nRemove exception handling"]
    Features --> TableGrow["-s ALLOW_TABLE_GROWTH=1\nDynamic function table"]
```

**WebAssembly Link Flags by Category**

| Category | Flags | Purpose | Size Impact |
|----------|-------|---------|-------------|
| **Module Format** | `-s MODULARIZE=1`<br>`-s EXPORT_ES6=1`<br>`-s EXPORT_NAME=createVADModule` | ES6 module with custom factory | Minimal |
| **Optimization** | `-O3`, `-flto`<br>`-Wl,--gc-sections`<br>`--closure 1` | Maximum optimization, dead code removal, JS minification | -30-40% |
| **Size Reduction** | `-ffunction-sections`<br>`-fdata-sections`<br>`-s ASSERTIONS=0` | Function/data isolation, remove runtime checks | -15-25% |
| **Runtime Config** | `-s ALLOW_MEMORY_GROWTH=1`<br>`-s NO_EXIT_RUNTIME=1`<br>`-s ENVIRONMENT='web,worker'` | Dynamic memory, persistent runtime, browser/worker target | Minimal |
| **Feature Exclusion** | `-s NO_FILESYSTEM=1`<br>`-s DISABLE_EXCEPTION_CATCHING=1` | Remove unused filesystem and exception support | -10-15% |

Sources: [lib/Web/README.md:122-131]()

### Exported Functions

```cmake
-s EXPORTED_FUNCTIONS='["_free", "_malloc"]'
```

The `_free` and `_malloc` functions are explicitly exported to enable manual memory management from JavaScript. VAD API functions (`_ten_vad_create`, `_ten_vad_process`, `_ten_vad_destroy`, `_ten_vad_get_version`) are automatically exported via `EMSCRIPTEN_KEEPALIVE` macros in the C source code.

Sources: [lib/Web/README.md:265-271]()

## Build Commands

### Method 1: Using Emscripten Wrappers (Recommended)

Emscripten provides `emcmake` and `emmake` wrapper scripts that automatically configure the build environment.

```bash
# Configure with CMake
emcmake cmake path/to/cmake/file \
    -DCMAKE_TOOLCHAIN_FILE=${EMSDK}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake \
    -DCMAKE_BUILD_TYPE=Release \
    -G "Unix Makefiles"

# Build with Make
emmake make VERBOSE=1 -j4
```

**What `emcmake` does:**
- Sets `CC=emcc`, `CXX=em++`, `AR=emar`, `RANLIB=emranlib`
- Adds Emscripten-specific CMake variables
- Ensures toolchain file is loaded correctly

Sources: [lib/Web/README.md:191-210]()

### Method 2: Direct CMake/Make (Advanced)

For CI/CD pipelines or custom build environments, manually configure the toolchain:

```bash
# Set environment variables
export CC=emcc
export CXX=em++
export AR=emar
export RANLIB=emranlib

# Configure with CMake
cmake path/to/cmake/file \
    -DCMAKE_TOOLCHAIN_FILE=${EMSDK}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake \
    -DEMSCRIPTEN_ROOT_PATH=${EMSDK}/upstream/emscripten \
    -DCMAKE_BUILD_TYPE=Release \
    -G "Unix Makefiles"

# Build with Make
make VERBOSE=1 -j4
```

**Note:** `EMSCRIPTEN_ROOT_PATH` is optional when using `emcmake` (auto-detected from `$EMSDK`), but recommended for direct `cmake`.

Sources: [lib/Web/README.md:212-243]()

### CMake Options Reference

| Option | Required | Description |
|--------|----------|-------------|
| `CMAKE_TOOLCHAIN_FILE` | Yes | Path to Emscripten CMake toolchain file |
| `CMAKE_BUILD_TYPE` | Yes | Build configuration (`Release` or `Debug`) |
| `EMSCRIPTEN_ROOT_PATH` | No* | Emscripten installation path (auto-detected by emcmake) |
| `-G "Unix Makefiles"` | Yes | CMake generator (use "MinGW Makefiles" on Windows) |

\* Auto-detected when using `emcmake`

Sources: [lib/Web/README.md:234-242]()

## Output Files

```mermaid
graph LR
    Build["Build Process"]
    
    Build --> JS["ten_vad.js\n~5KB\nJavaScript Glue Code"]
    Build --> WASM["ten_vad.wasm\n~278KB\nWebAssembly Binary"]
    Build --> TS["ten_vad.d.ts\nTypeScript Definitions\nManually maintained"]
    
    JS --> NodeLoader["Node.js Loading\nrequire() + fs.readFileSync"]
    JS --> BrowserLoader["Browser Loading\nimport('./ten_vad.js')"]
    
    WASM --> NodeLoader
    WASM --> BrowserLoader
    
    TS --> TypeCheck["TypeScript\nType Checking"]
```

**Build Output Artifacts**

### ten_vad.js

ES6 module containing:
- WebAssembly module loader
- Memory management utilities
- JavaScript-WASM interface glue code
- Factory function `createVADModule()`

Size: ~5KB (minified via Closure Compiler)

### ten_vad.wasm

WebAssembly binary containing:
- Compiled VAD processing logic
- Inference engine implementation
- Exported C API functions

Size: ~278KB (optimized with LTO and dead code elimination)

### ten_vad.d.ts

TypeScript type definitions (manually maintained):
- Module interface declarations
- Memory access helpers
- High-level TypeScript wrapper class

Sources: [lib/Web/README.md:132-147](), [lib/Web/ten_vad.d.ts:1-80]()

## Module Loading and Initialization

### Browser Environment

```javascript
// Import ES6 module
import createVADModule from './ten_vad.js';

// Initialize module
const Module = await createVADModule();

// Allocate handle pointer
const handlePtr = Module._malloc(4);

// Create VAD instance
Module._ten_vad_create(handlePtr, 256, 0.5);

// Get version
const versionPtr = Module._ten_vad_get_version();
const version = Module.UTF8ToString(versionPtr);
```

Sources: [examples/test_browser.html:372-399](), [lib/Web/README.md:139-146]()

### Node.js Environment

```javascript
const fs = require('fs');
const path = require('path');

// Read and modify module file for Node.js compatibility
const wasmJsContent = fs.readFileSync('./ten_vad.js', 'utf8');
const modifiedContent = wasmJsContent
    .replace(/import\.meta\.url/g, `"${path.resolve('./ten_vad.js')}"`)
    .replace(/export default createVADModule;/, 'module.exports = createVADModule;');

// Write temporary file
fs.writeFileSync('./ten_vad_temp.js', modifiedContent);

// Load WASM binary
const wasmBinary = fs.readFileSync('./ten_vad.wasm');

// Load module
const createVADModule = require(path.resolve('./ten_vad_temp.js'));
const Module = await createVADModule({
    wasmBinary: wasmBinary,
    locateFile: (filePath) => filePath.endsWith('.wasm') ? './ten_vad.wasm' : filePath,
    noInitialRun: false,
    noExitRuntime: true
});
```

Sources: [examples/test_node.js:469-516]()

## Memory Management

```mermaid
graph TD
    JSContext["JavaScript Context"]
    WASMHeap["WebAssembly\nLinear Memory"]
    
    JSContext --> Malloc["Module._malloc(size)\nAllocate WASM memory"]
    Malloc --> Ptr["Returns pointer\nint32 address"]
    
    Ptr --> Write["Write data to HEAPU8/HEAP16/HEAP32/HEAPF32"]
    Write --> Call["Call WASM function\nwith pointer"]
    
    Call --> Read["Read results from\nHEAPU8/HEAP16/HEAP32/HEAPF32"]
    Read --> Free["Module._free(ptr)\nRelease memory"]
    
    Malloc -.-> WASMHeap
    Write -.-> WASMHeap
    Read -.-> WASMHeap
    Free -.-> WASMHeap
```

**WebAssembly Memory Management Flow**

### Memory Access Helpers

The module provides typed array views into WebAssembly linear memory:

| Typed Array | Element Size | Purpose |
|-------------|--------------|---------|
| `HEAPU8` | 1 byte | Unsigned byte access, UTF-8 strings |
| `HEAP16` | 2 bytes | Signed 16-bit integers (audio samples) |
| `HEAP32` | 4 bytes | Signed 32-bit integers (handles, flags) |
| `HEAPF32` | 4 bytes | 32-bit floats (probabilities) |

### Example: Processing Audio Frame

```javascript
// Allocate memory for audio samples (256 samples * 2 bytes)
const audioPtr = Module._malloc(256 * 2);

// Copy audio data to WASM memory
const audioData = new Int16Array([/* audio samples */]);
Module.HEAP16.set(audioData, audioPtr / 2);

// Allocate output pointers
const probPtr = Module._malloc(4);
const flagPtr = Module._malloc(4);

// Process audio
Module._ten_vad_process(handle, audioPtr, 256, probPtr, flagPtr);

// Read results
const probability = Module.HEAPF32[probPtr >> 2];
const flag = Module.HEAP32[flagPtr >> 2];

// Free memory
Module._free(audioPtr);
Module._free(probPtr);
Module._free(flagPtr);
```

Sources: [examples/test_node.js:185-224](), [lib/Web/ten_vad.d.ts:50-68]()

## Verification and Testing

### Running Browser Test

```bash
# Serve files with a local HTTP server
python3 -m http.server 8000

# Open browser to:
# http://localhost:8000/examples/test_browser.html
```

The test page provides:
- Array test with generated audio
- Array test with real audio data
- Performance benchmark
- Visual output console

Sources: [examples/test_browser.html:1-425]()

### Running Node.js Test

```bash
# Test with generated audio
node examples/test_node.js

# Test with WAV file
node examples/test_node.js input.wav output.txt

# Expected output:
# Loading WebAssembly module...
# Module loaded successfully. Version: 1.0.0
# Audio info: 160000 bytes, 312 frames, 5000.00ms
# [0] 0.850000, 1
# [1] 0.920000, 1
# ...
# Time: 25ms, Audio: 5000.00ms, RTF: 0.005000
```

Sources: [examples/test_node.js:520-564]()

### Performance Validation

Expected real-time factor (RTF) benchmarks:

| Platform | RTF Range | Frames/Second |
|----------|-----------|---------------|
| Chrome Desktop | 0.0050-0.0100 | ~6,000-12,000 |
| Firefox Desktop | 0.0080-0.0150 | ~4,000-8,000 |
| Safari Desktop | 0.0060-0.0120 | ~5,000-10,000 |
| Node.js (v18+) | 0.0050-0.0090 | ~6,000-12,000 |

RTF < 0.0160 indicates real-time processing capability (frame duration = 16ms at 256 samples/frame, 16kHz).

Sources: [examples/test_node.js:420-463](), [examples/test_browser.html:318-366]()

## TypeScript Definitions

The `ten_vad.d.ts` file is manually maintained and provides type-safe interfaces for TypeScript projects.

### Why Manual Maintenance?

TEN VAD uses C API with `EMSCRIPTEN_KEEPALIVE` macros rather than Embind bindings. Automatic TypeScript generation (`--emit-tsd`) only works with Embind bindings, which provide C++ type information. Since this project uses pure C API, the `.d.ts` file must be maintained manually.

### Type Information Sources

The type definitions are derived from:
1. **C Header File (`include/ten_vad.h`)**: API definitions and function signatures
2. **Emscripten Conventions**: WASM compilation patterns (function name prefixes, memory model)
3. **TypeScript Best Practices**: Type-safe wrapper classes and interfaces

Sources: [lib/Web/README.md:247-274](), [lib/Web/ten_vad.d.ts:1-80]()

## Alternative: Side Module Build

For advanced use cases requiring dynamic plugin loading or shared main runtime:

```cmake
# Create shared library target (generates .wasm only)
add_library(ten_vad SHARED ${LIBRARY_SOURCES})

set_target_properties(ten_vad PROPERTIES 
    LINK_FLAGS "-s SIDE_MODULE=1 ..."
    SUFFIX ".wasm"
)

# Link with static library
target_link_libraries(ten_vad InferEngine)
```

**Side Module Use Cases:**
- Plugin systems with multiple WASM modules sharing a main runtime
- Lazy loading of modules
- Minimizing total bundle size with multiple modules

**Output:** `ten_vad.wasm` only (~278KB)

**Note:** Side modules require a main module to provide the runtime environment. This approach is not recommended for standalone deployment.

Sources: [lib/Web/README.md:149-179]()

## Troubleshooting

### Build Errors

**Issue:** `undefined reference to '__cxa_throw'`
- **Cause:** Exception support disabled with `-fno-exceptions` but code uses exceptions
- **Solution:** Remove exception usage or enable exception support

**Issue:** `wasm-ld: error: undefined symbol: __errno_location`
- **Cause:** Missing libc imports
- **Solution:** Add `-s ERROR_ON_UNDEFINED_SYMBOLS=0` temporarily to identify missing symbols

### Module Loading Errors

**Issue:** `TypeError: Module.HEAPU8 is undefined`
- **Cause:** Module not fully initialized
- **Solution:** Ensure `await createVADModule()` completes before accessing memory

**Issue:** `WebAssembly.instantiate(): Compiling function failed`
- **Cause:** WASM file corrupted or incompatible browser
- **Solution:** Rebuild WASM, verify browser supports WebAssembly

### Performance Issues

**Issue:** RTF > 1.0 (slower than real-time)
- **Cause:** Debug build or missing optimizations
- **Solution:** Use `-DCMAKE_BUILD_TYPE=Release` and verify optimization flags

Sources: Based on common Emscripten build issues and WebAssembly debugging practices

---

