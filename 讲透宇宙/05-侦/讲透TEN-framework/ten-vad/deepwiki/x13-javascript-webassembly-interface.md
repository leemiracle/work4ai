<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page JavaScript/WebAssembly Interface · fetched 2026-11-25 -->

# JavaScript/WebAssembly Interface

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



## Purpose and Scope

This page documents the JavaScript/WebAssembly binding for TEN VAD, which enables voice activity detection in both Node.js and browser environments. The binding provides a lightweight (~277KB WASM binary) interface to the native C/C++ VAD engine through Emscripten-compiled WebAssembly.

For Python bindings, see [2.4.1](#2.4.1) and [2.4.2](#2.4.2). For Java bindings, see [2.4.3](#2.4.3). For Go bindings, see [2.4.4](#2.4.4). For general language binding architecture, see [2.4](#2.4).

---

## Architecture Overview

### Compilation Strategy

The JavaScript interface uses Emscripten to compile the C/C++ VAD engine into WebAssembly. The compilation produces two artifacts:

| File | Size | Purpose |
|------|------|---------|
| `ten_vad.wasm` | ~277KB | WebAssembly binary containing VAD engine |
| `ten_vad.js` | ~5KB | JavaScript loader and runtime glue code |

The compilation is configured as a **Main Module** (not a Side Module), providing a standalone, independently loadable module with complete runtime support. The module exports functions prefixed with `_` (Emscripten convention) and provides ES6 module exports.

Sources: [lib/Web/README.md:16-38](), [lib/Web/README.md:82-147]()

### Module Architecture Diagram

```mermaid
graph TB
    subgraph "Source Code"
        CCore["C/C++ VAD Engine<br/>ten_vad.h<br/>Core API functions"]
        InferLib["Static Library<br/>libInferEngine.a<br/>Inference engine"]
    end
    
    subgraph "Emscripten Build"
        EmCC["emcc/em++<br/>Compiler"]
        LinkFlags["-s MODULARIZE=1<br/>-s EXPORT_ES6=1<br/>-s EXPORTED_FUNCTIONS"]
    end
    
    subgraph "Output Artifacts"
        WASM["ten_vad.wasm<br/>277KB binary"]
        JSGlue["ten_vad.js<br/>ES6 module loader"]
    end
    
    subgraph "JavaScript Runtime"
        NodeJS["Node.js Environment<br/>require/import"]
        Browser["Browser Environment<br/>ES6 import"]
        Memory["WebAssembly.Memory<br/>HEAP16, HEAPF32, etc."]
    end
    
    CCore --> EmCC
    InferLib --> EmCC
    LinkFlags --> EmCC
    EmCC --> WASM
    EmCC --> JSGlue
    
    JSGlue --> NodeJS
    JSGlue --> Browser
    WASM --> NodeJS
    WASM --> Browser
    NodeJS --> Memory
    Browser --> Memory
```

Sources: [lib/Web/README.md:82-147](), [examples/test_node.js:22-25](), [examples/test_browser.html:376-377]()

---

## Module Loading and Initialization

### ES6 Module Export Configuration

The WASM module is built with Emscripten flags that configure it as an ES6 module:

```
-s MODULARIZE=1          # Wrap in factory function
-s EXPORT_ES6=1          # Use ES6 export syntax
-s EXPORT_NAME=createVADModule  # Factory function name
```

The generated `ten_vad.js` exports a factory function `createVADModule()` that returns a Promise resolving to the module instance.

Sources: [lib/Web/README.md:86-99]()

### Loading in Browser

Browser loading uses standard ES6 module imports:

```javascript
// Import the factory function
import createVADModule from './lib/Web/ten_vad.js';

// Initialize module (returns Promise<TenVADModule>)
const vadModule = await createVADModule();
```

The module automatically locates and loads the `.wasm` file from the same directory as `ten_vad.js`.

Sources: [examples/test_browser.html:86](), [examples/test_browser.html:376-377]()

### Loading in Node.js

Node.js requires additional configuration because Emscripten generates browser-targeted code by default. The test implementation demonstrates a workaround:

```javascript
// Read and modify the module file for Node.js compatibility
const wasmJsContent = fs.readFileSync(WASM_JS_FILE, 'utf8');
const modifiedContent = wasmJsContent
    .replace(/import\.meta\.url/g, `"${path.resolve(WASM_JS_FILE)}"`)
    .replace(/export default createVADModule;/, 'module.exports = createVADModule;');

// Load WASM binary explicitly
const wasmBinary = fs.readFileSync(WASM_BINARY_FILE);

// Create module with binary
const createVADModule = require(path.resolve(tempPath));
const vadModule = await createVADModule({
    wasmBinary: wasmBinary,
    locateFile: (filePath) => filePath.endsWith('.wasm') ? WASM_BINARY_FILE : filePath,
    noInitialRun: false,
    noExitRuntime: true
});
```

This approach:
1. Replaces browser-specific `import.meta.url` with file system paths
2. Converts ES6 export to CommonJS `module.exports`
3. Provides WASM binary directly via `wasmBinary` option
4. Configures runtime to persist after initialization

Sources: [examples/test_node.js:481-501]()

### Initialization Options

| Option | Purpose | Required |
|--------|---------|----------|
| `wasmBinary` | Pre-loaded WASM binary (Uint8Array) | Node.js only |
| `locateFile` | Custom path resolver for `.wasm` file | Node.js only |
| `noInitialRun` | Skip automatic main() execution | No (false) |
| `noExitRuntime` | Keep runtime alive after init | No (true) |

Sources: [examples/test_node.js:496-500]()

---

## Memory Management and Data Types

### WebAssembly Linear Memory

WebAssembly uses a single linear memory space, exposed as typed arrays:

| Property | Type | Purpose |
|----------|------|---------|
| `HEAP16` | Int16Array | 16-bit signed integers (audio samples) |
| `HEAPF32` | Float32Array | 32-bit floats (probability outputs) |
| `HEAP32` | Int32Array | 32-bit signed integers (flags, pointers) |
| `HEAPU8` | Uint8Array | 8-bit unsigned bytes (raw memory, strings) |

All pointers returned by `_malloc()` are byte offsets into this linear memory.

Sources: [lib/Web/ten_vad.d.ts:55-58]()

### Memory Management Workflow

```mermaid
graph LR
    subgraph "JavaScript"
        JSArray["JavaScript Array<br/>Int16Array audio"]
        Malloc["_malloc(size)<br/>Returns ptr (byte offset)"]
        CopyData["HEAP16.set(data, ptr/2)<br/>Copy to WASM memory"]
        CallFunc["_ten_vad_process(ptr, ...)<br/>Call C function"]
        ReadResult["getValue(outPtr, 'float')<br/>Read result"]
        Free["_free(ptr)<br/>Release memory"]
    end
    
    subgraph "WASM Linear Memory"
        Memory["Single contiguous buffer<br/>Accessed via typed arrays"]
    end
    
    JSArray --> Malloc
    Malloc --> Memory
    CopyData --> Memory
    Memory --> CallFunc
    CallFunc --> Memory
    Memory --> ReadResult
    ReadResult --> Free
    Free --> Memory
```

Sources: [examples/test_node.js:186-216](), [examples/test_browser.html:226-260]()

### Memory Allocation Pattern

The typical pattern for processing a frame:

```javascript
// Allocate WASM memory for input audio (256 samples * 2 bytes)
const audioPtr = vadModule._malloc(HOP_SIZE * 2);

// Allocate memory for output values (4 bytes each)
const probPtr = vadModule._malloc(4);
const flagPtr = vadModule._malloc(4);

try {
    // Copy Int16 audio data to WASM memory
    // Divide by 2 because HEAP16 is indexed by 16-bit words
    vadModule.HEAP16.set(frameData, audioPtr / 2);
    
    // Call VAD processing
    vadModule._ten_vad_process(vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr);
    
    // Read results
    const probability = vadModule.getValue(probPtr, 'float');
    const flag = vadModule.getValue(flagPtr, 'i32');
} finally {
    // Always free allocated memory
    vadModule._free(audioPtr);
    vadModule._free(probPtr);
    vadModule._free(flagPtr);
}
```

Sources: [examples/test_node.js:188-215](), [examples/test_browser.html:230-259]()

### Important Memory Indexing Rules

When accessing `HEAP16`, pointers must be divided by 2 because:
- `_malloc()` returns **byte offsets**
- `HEAP16` is indexed in **16-bit words** (2 bytes each)
- Example: byte offset 512 → HEAP16 index 256

When accessing `HEAPF32` or `HEAP32`, divide pointers by 4 (4 bytes per element).

Sources: [examples/test_node.js:193](), [examples/test_browser.html:236]()

---

## Exported API Functions

### C Function Mapping

The WebAssembly module exports C API functions with `_` prefix (Emscripten convention):

| C Function | WASM Export | Purpose |
|------------|-------------|---------|
| `ten_vad_create()` | `_ten_vad_create()` | Initialize VAD instance |
| `ten_vad_process()` | `_ten_vad_process()` | Process audio frame |
| `ten_vad_destroy()` | `_ten_vad_destroy()` | Destroy VAD instance |
| `ten_vad_get_version()` | `_ten_vad_get_version()` | Get version string |

Additionally, memory management functions are exported:

| Function | Purpose |
|----------|---------|
| `_malloc(size)` | Allocate `size` bytes, returns pointer |
| `_free(ptr)` | Free memory at `ptr` |

Sources: [lib/Web/ten_vad.d.ts:10-48](), [lib/Web/README.md:94-95]()

### API Function Signatures

```typescript
// Initialize VAD
_ten_vad_create(
    handlePtr: number,      // Pointer to store handle (4 bytes allocated)
    hopSize: number,        // Frame size in samples (e.g., 256)
    threshold: number       // Detection threshold [0.0, 1.0]
): number;                  // Returns 0 on success, -1 on error

// Process audio frame
_ten_vad_process(
    handle: number,         // VAD handle from create
    audioDataPtr: number,   // Pointer to Int16 audio samples
    audioDataLength: number,// Number of samples (must equal hopSize)
    outProbabilityPtr: number, // Pointer for output probability (4 bytes)
    outFlagPtr: number      // Pointer for output flag (4 bytes)
): number;                  // Returns 0 on success, -1 on error

// Destroy VAD
_ten_vad_destroy(
    handlePtr: number       // Pointer to handle
): number;                  // Returns 0 on success, -1 on error

// Get version
_ten_vad_get_version(): number;  // Returns pointer to version string
```

Sources: [lib/Web/ten_vad.d.ts:12-48]()

---

## Helper Functions

### Required Helper Functions

Emscripten does not always provide convenience methods like `getValue()` and `UTF8ToString()` in all build configurations. The test implementations add these helpers if missing:

```javascript
function addHelperFunctions() {
    // getValue: Read typed value from memory
    if (!vadModule.getValue) {
        vadModule.getValue = function(ptr, type) {
            switch (type) {
                case 'i32': return vadModule.HEAP32[ptr >> 2];
                case 'float': return vadModule.HEAPF32[ptr >> 2];
                default: throw new Error(`Unsupported type: ${type}`);
            }
        };
    }
    
    // UTF8ToString: Convert C string to JavaScript string
    if (!vadModule.UTF8ToString) {
        vadModule.UTF8ToString = function(ptr) {
            if (!ptr) return '';
            let result = '';
            let i = ptr;
            while (vadModule.HEAPU8[i]) {
                result += String.fromCharCode(vadModule.HEAPU8[i++]);
            }
            return result;
        };
    }
}
```

Sources: [examples/test_node.js:43-65](), [examples/test_browser.html:114-138]()

### Helper Function Implementations

**`getValue(ptr, type)`**: Reads a typed value from WASM memory at the given pointer.

| Type | Reads From | Index Calculation |
|------|------------|-------------------|
| `'i32'` | `HEAP32` | `ptr >> 2` (divide by 4) |
| `'float'` | `HEAPF32` | `ptr >> 2` (divide by 4) |

**`UTF8ToString(ptr)`**: Decodes a null-terminated C string from WASM memory to a JavaScript string. Reads bytes from `HEAPU8` until encountering `\0`.

Sources: [examples/test_node.js:44-64]()

---

## VAD Lifecycle and Usage Patterns

### Complete VAD Lifecycle

```mermaid
graph TD
    Init["1. Load WASM Module<br/>await createVADModule()"]
    AddHelpers["2. Add Helper Functions<br/>addHelperFunctions()"]
    AllocHandle["3. Allocate Handle Pointer<br/>handlePtr = _malloc(4)"]
    Create["4. Create VAD Instance<br/>_ten_vad_create(handlePtr, hopSize, threshold)"]
    ReadHandle["5. Read Handle Value<br/>handle = getValue(handlePtr, 'i32')"]
    
    subgraph "Per-Frame Processing Loop"
        AllocMem["Allocate Memory<br/>audioPtr, probPtr, flagPtr"]
        CopyAudio["Copy Audio to WASM<br/>HEAP16.set(samples, audioPtr/2)"]
        Process["Process Frame<br/>_ten_vad_process(handle, audioPtr, ...)"]
        ReadResults["Read Results<br/>probability, flag"]
        FreeMem["Free Memory<br/>_free(audioPtr, probPtr, flagPtr)"]
    end
    
    Destroy["6. Destroy VAD<br/>_ten_vad_destroy(handlePtr)"]
    FreeHandle["7. Free Handle Pointer<br/>_free(handlePtr)"]
    
    Init --> AddHelpers
    AddHelpers --> AllocHandle
    AllocHandle --> Create
    Create --> ReadHandle
    ReadHandle --> AllocMem
    AllocMem --> CopyAudio
    CopyAudio --> Process
    Process --> ReadResults
    ReadResults --> FreeMem
    FreeMem --> AllocMem
    AllocMem --> Destroy
    Destroy --> FreeHandle
```

Sources: [examples/test_node.js:147-224](), [examples/test_browser.html:191-268]()

### VAD Creation Pattern

```javascript
function createVADInstance() {
    try {
        // Allocate 4 bytes for the handle
        vadHandlePtr = vadModule._malloc(4);
        
        // Create VAD with hopSize=256, threshold=0.5
        const result = vadModule._ten_vad_create(vadHandlePtr, HOP_SIZE, VOICE_THRESHOLD);
        
        if (result === 0) {
            // Read the handle value from the pointer
            vadHandle = vadModule.getValue(vadHandlePtr, 'i32');
            return true;
        } else {
            console.error(`VAD creation failed with code: ${result}`);
            vadModule._free(vadHandlePtr);
            return false;
        }
    } catch (error) {
        console.error(`Error creating VAD instance: ${error.message}`);
        return false;
    }
}
```

The handle pointer (`vadHandlePtr`) stores the address of the handle, while the handle value (`vadHandle`) is the actual handle passed to `_ten_vad_process()`.

Sources: [examples/test_node.js:147-164](), [examples/test_browser.html:191-208]()

### Frame Processing Pattern

```javascript
async function processAudio(inputBuf, frameNum, outProbs, outFlags) {
    if (!createVADInstance()) {
        return -1;
    }
    
    const startTime = getTimestamp();
    
    for (let i = 0; i < frameNum; i++) {
        // Extract frame from input buffer
        const frameStart = i * HOP_SIZE;
        const frameData = inputBuf.slice(frameStart, frameStart + HOP_SIZE);
        
        // Allocate WASM memory
        const audioPtr = vadModule._malloc(HOP_SIZE * 2);  // Int16 = 2 bytes
        const probPtr = vadModule._malloc(4);              // float = 4 bytes
        const flagPtr = vadModule._malloc(4);              // int32 = 4 bytes
        
        try {
            // Copy audio to WASM memory (divide by 2 for HEAP16 indexing)
            vadModule.HEAP16.set(frameData, audioPtr / 2);
            
            // Process frame
            const result = vadModule._ten_vad_process(
                vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr
            );
            
            if (result === 0) {
                // Read results
                const probability = vadModule.getValue(probPtr, 'float');
                const flag = vadModule.getValue(flagPtr, 'i32');
                
                outProbs[i] = probability;
                outFlags[i] = flag;
            }
        } finally {
            // Always free memory
            vadModule._free(audioPtr);
            vadModule._free(probPtr);
            vadModule._free(flagPtr);
        }
    }
    
    const endTime = getTimestamp();
    destroyVADInstance();
    
    return endTime - startTime;
}
```

Sources: [examples/test_node.js:175-224]()

### VAD Destruction Pattern

```javascript
function destroyVADInstance() {
    if (vadHandlePtr && vadModule) {
        // Destroy VAD using the handle pointer
        vadModule._ten_vad_destroy(vadHandlePtr);
        
        // Free the handle pointer memory
        vadModule._free(vadHandlePtr);
        
        // Clear references
        vadHandlePtr = null;
        vadHandle = null;
    }
}
```

Sources: [examples/test_node.js:166-173](), [examples/test_browser.html:210-217]()

---

## Audio Data Handling

### Input Audio Requirements

| Parameter | Value |
|-----------|-------|
| Sample Rate | 16000 Hz |
| Bit Depth | 16-bit signed integer |
| Channels | Mono (single channel) |
| Data Type | `Int16Array` in JavaScript |

Sources: [examples/test_node.js:19]()

### Audio Frame Structure

```mermaid
graph LR
    subgraph "Audio Buffer (Int16Array)"
        F0["Frame 0<br/>0-255"]
        F1["Frame 1<br/>256-511"]
        F2["Frame 2<br/>512-767"]
        Fn["Frame N<br/>N*256 to (N+1)*256-1"]
    end
    
    subgraph "Processing"
        Extract["slice(start, end)"]
        Copy["HEAP16.set()"]
        Process["_ten_vad_process()"]
    end
    
    F0 --> Extract
    F1 --> Extract
    F2 --> Extract
    Fn --> Extract
    Extract --> Copy
    Copy --> Process
```

Sources: [examples/test_node.js:184-187]()

### Frame Extraction Example

```javascript
const HOP_SIZE = 256;  // Frame size in samples
const inputBuf = new Int16Array(80000);  // 5 seconds at 16kHz

// Calculate number of frames
const frameNum = Math.floor(inputBuf.length / HOP_SIZE);

for (let i = 0; i < frameNum; i++) {
    const frameStart = i * HOP_SIZE;
    const frameData = inputBuf.slice(frameStart, frameStart + HOP_SIZE);
    // frameData is now an Int16Array with HOP_SIZE samples
}
```

Sources: [examples/test_node.js:184-187]()

### WAV File Processing

The Node.js test includes WAV file parsing:

```javascript
function parseWAVHeader(buffer) {
    // Validate RIFF header
    const riffHeader = buffer.toString('ascii', 0, 4);
    if (riffHeader !== 'RIFF') throw new Error('Invalid WAV file');
    
    // Validate WAVE format
    const waveHeader = buffer.toString('ascii', 8, 12);
    if (waveHeader !== 'WAVE') throw new Error('Not WAVE format');
    
    // Parse format chunk
    const channels = buffer.readUInt16LE(offset + 10);
    const sampleRate = buffer.readUInt32LE(offset + 12);
    const bitsPerSample = buffer.readUInt16LE(offset + 22);
    
    // Locate data chunk
    // ... chunk parsing logic ...
    
    return { sampleRate, channels, bitsPerSample, dataOffset, dataSize };
}
```

The parser extracts raw PCM data and converts it to `Int16Array` for VAD processing.

Sources: [examples/test_node.js:282-352]()

---

## Platform-Specific Implementations

### Node.js Implementation

The Node.js implementation (`test_node.js`) provides:

- **WAV file processing**: Reads `.wav` files from disk, parses headers, extracts PCM data
- **Command-line interface**: Accepts `inputFile` and `outputFile` arguments
- **File system operations**: Reads/writes audio files and results
- **Benchmark mode**: Performance testing with synthetic audio

**Key characteristics**:
- Uses `fs` and `path` modules for file operations
- Modifies Emscripten output for CommonJS compatibility
- Explicitly loads WASM binary as `Uint8Array`

Sources: [examples/test_node.js:1-564]()

### Browser Implementation

The browser implementation (`test_browser.html`) provides:

- **Interactive UI**: Buttons for running tests, benchmarks, and clearing output
- **Visual feedback**: Color-coded console output (status, error, success messages)
- **Real-time display**: Scrolling output window showing frame-by-frame results
- **ES6 module loading**: Uses native `import` statements

**Key characteristics**:
- Pure client-side execution (no server required)
- Uses `performance.now()` for timing
- Automatically loads WASM from relative path
- Supports both generated and real audio sample data

Sources: [examples/test_browser.html:1-425]()

### Implementation Comparison

| Feature | Node.js | Browser |
|---------|---------|---------|
| Module Loading | Modified CommonJS | Native ES6 import |
| WASM Binary | Explicit `fs.readFileSync()` | Automatic fetch |
| Timing | `Date.now()` | `performance.now()` |
| File I/O | Full filesystem access | None (memory only) |
| UI | Console output | HTML/DOM |
| Audio Input | WAV files from disk | Generated or embedded arrays |

Sources: [examples/test_node.js:469-516](), [examples/test_browser.html:372-399]()

---

## TypeScript Support

### Type Definitions

The module includes TypeScript definitions in `ten_vad.d.ts`:

```typescript
export interface TenVADModule {
  // Core API functions
  _ten_vad_create(handlePtr: number, hopSize: number, threshold: number): number;
  _ten_vad_process(handle: number, audioDataPtr: number, audioDataLength: number,
                   outProbabilityPtr: number, outFlagPtr: number): number;
  _ten_vad_destroy(handlePtr: number): number;
  _ten_vad_get_version(): number;
  
  // Memory management
  _malloc(size: number): number;
  _free(ptr: number): void;
  
  // Memory access
  HEAP16: Int16Array;
  HEAPF32: Float32Array;
  HEAP32: Int32Array;
  HEAPU8: Uint8Array;
  
  // Utility methods
  getValue(ptr: number, type: 'i8' | 'i16' | 'i32' | 'float' | 'double'): number;
  UTF8ToString(ptr: number): string;
}

export class TenVAD {
  constructor(module: TenVADModule);
  create(hopSize: number, threshold: number): boolean;
  process(audioData: Int16Array): { probability: number; flag: number };
  destroy(): void;
  getVersion(): string;
}
```

The interface defines:
- **Low-level API**: Direct WASM function bindings with `_` prefix
- **Memory types**: Typed array views of linear memory
- **High-level wrapper**: `TenVAD` class for ergonomic TypeScript usage

Sources: [lib/Web/ten_vad.d.ts:1-149]()

### Type Definition Maintenance

The `.d.ts` file is **manually maintained** (not auto-generated) because:

1. TEN VAD uses C API with `EMSCRIPTEN_KEEPALIVE` macros, not Embind C++ bindings
2. Emscripten's `--emit-tsd` flag only works with Embind
3. Manual definitions provide better documentation and wrapper class support

Type information is derived from:
- C header file (`ten_vad.h`) for function signatures
- Emscripten conventions for naming (`_` prefix, memory models)
- TypeScript best practices for wrapper patterns

Sources: [lib/Web/README.md:247-274]()

---

## Build Configuration Reference

### Emscripten Compiler Flags

The WASM module is built with these key flags:

| Category | Flags | Effect |
|----------|-------|--------|
| **Module Format** | `-s MODULARIZE=1`<br>`-s EXPORT_ES6=1`<br>`-s EXPORT_NAME=createVADModule` | Wraps in factory function, ES6 export, custom name |
| **Optimization** | `-O3`, `-flto`<br>`--closure 1`<br>`-Wl,--gc-sections` | Maximum optimization, LTO, dead code removal, JS minification |
| **Size Reduction** | `-fno-rtti`, `-fno-exceptions`<br>`-s ASSERTIONS=0`<br>`-s DISABLE_EXCEPTION_CATCHING=1` | Disable C++ features, runtime checks, exceptions (~15-30% smaller) |
| **Runtime** | `-s ALLOW_MEMORY_GROWTH=1`<br>`-s NO_EXIT_RUNTIME=1`<br>`-s ENVIRONMENT='web,worker'` | Dynamic memory, persistent runtime, browser/worker only |
| **Exports** | `-s EXPORTED_FUNCTIONS='["_free","_malloc"]'` | Explicitly export memory functions |

Sources: [lib/Web/README.md:89-114]()

### Build Commands

Using Emscripten wrapper scripts (recommended):

```bash
# Configure with CMake
emcmake cmake path/to/cmake/file \
    -DCMAKE_TOOLCHAIN_FILE=${EMSDK}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake \
    -DCMAKE_BUILD_TYPE=Release \
    -G "Unix Makefiles"

# Build with Make
emmake make VERBOSE=1 -j4
```

Sources: [lib/Web/README.md:195-204]()

---

## Performance Characteristics

### Module Size

| Component | Size | Notes |
|-----------|------|-------|
| `ten_vad.wasm` | ~277KB | Compressed binary with LTO and dead code elimination |
| `ten_vad.js` | ~5KB | Minified with Closure Compiler |
| **Total** | **~282KB** | Significantly smaller than Silero VAD (2.16-2.22MB) |

Sources: [lib/Web/README.md:136]()

### Real-Time Performance

From benchmark tests:

```
100 frames: 16ms total, 0.160ms/frame, RTF: 0.010
1000 frames: 51ms total, 0.051ms/frame, RTF: 0.003
10000 frames: 501ms total, 0.050ms/frame, RTF: 0.031
```

Where RTF (Real-Time Factor) = `processingTime / audioTime`:
- Each frame represents 16ms of audio (256 samples @ 16kHz)
- RTF < 1.0 means faster than real-time
- Observed RTF ranges from 0.003 to 0.031 (300x to 30x real-time)

Sources: [examples/test_node.js:420-463](), [examples/test_browser.html:318-366]()

### Memory Overhead

Typical memory allocation per frame:

```
Audio input:  256 samples × 2 bytes = 512 bytes
Probability:  1 float × 4 bytes = 4 bytes
Flag:         1 int32 × 4 bytes = 4 bytes
-------------------------------------------------
Total per frame: 520 bytes
```

For a 10-second audio clip at 16kHz (625 frames):
- Total allocation: ~325KB (transient, freed immediately after processing)
- WASM module memory: ~277KB (persistent)

Sources: [examples/test_node.js:188-190]()

---

