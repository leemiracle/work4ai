<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page JavaScript/Node.js Setup · fetched 2026-11-25 -->

# JavaScript/Node.js Setup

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



## Overview

This page covers setup procedures for TEN VAD in JavaScript environments (Node.js and browsers). TEN VAD provides a prebuilt WebAssembly module that requires no compilation or npm installation - simply load the files and initialize.

**Key Setup Steps:**
1. Locate prebuilt WebAssembly files in `lib/Web/`
2. Configure module loader for your environment (Node.js or browser)
3. Initialize module with helper functions
4. Verify setup with test script

For detailed API documentation, see page 4.5. For complete usage examples, see page 5.5.

---

## Quick Start

### Node.js (5 minutes)

```bash
# 1. Clone repository (if not already done)
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad

# 2. Run example (no installation required)
cd examples
node test_node.js s0724-s0730.wav out.txt
```

The example script at [examples/test_node.js:1-564]() handles all module loading automatically.

### Browser (2 minutes)

```bash
# 1. Start local web server
python3 -m http.server 8000

# 2. Open browser to http://localhost:8000/examples/test_browser.html
```

The example page at [examples/test_browser.html:1-424]() demonstrates browser integration.

Sources: [README.md:400-418]()

---

## Prerequisites

### Node.js Requirements

- **Node.js**: Version 14.0 or higher (ES6 module support required)
- **npm**: Version 6.0 or higher (if installing via npm)

### Browser Requirements

- **Modern browser** with WebAssembly support:
  - Chrome 57+
  - Firefox 52+
  - Safari 11+
  - Edge 16+
- **ES6 module support** for `import` statements
- **Web server** for local development (to handle CORS and module loading)

Sources: [lib/Web/README.md:22-37]()

---

## Package Structure

### Prebuilt WebAssembly Files

TEN VAD provides prebuilt WebAssembly modules in the `lib/Web/` directory. No npm package installation is required if you use these files directly.

**File Structure:**

```
lib/Web/
├── ten_vad.wasm      # WebAssembly binary (~278KB)
├── ten_vad.js        # JavaScript glue code (~5KB)
├── ten_vad.d.ts      # TypeScript type definitions
└── README.md         # Build documentation
```

**File Descriptions:**

| File | Size | Description |
|------|------|-------------|
| `ten_vad.wasm` | ~278KB | Compiled WebAssembly module containing VAD inference engine |
| `ten_vad.js` | ~5KB | ES6 module loader and runtime glue code |
| `ten_vad.d.ts` | ~1KB | TypeScript definitions for type-safe development |

Sources: [lib/Web/README.md:133-136](), [examples/test_node.js:22-25]()

---

## Module Loading Architecture

```mermaid
graph TB
    subgraph "JavaScript Environment"
        UserCode["User Application Code"]
    end
    
    subgraph "TEN VAD Module Loading"
        JSLoader["ten_vad.js<br/>(ES6 Module Loader)"]
        WASMBinary["ten_vad.wasm<br/>(Binary Module)"]
        ModuleFactory["createVADModule()<br/>Factory Function"]
    end
    
    subgraph "WASM Runtime"
        Module["VAD Module Instance"]
        Memory["WebAssembly.Memory<br/>(HEAP8, HEAP16, HEAPF32)"]
        Functions["Exported Functions<br/>(_ten_vad_create, _ten_vad_process, etc.)"]
    end
    
    UserCode -->|"import createVADModule"| JSLoader
    JSLoader -->|"loads"| WASMBinary
    JSLoader -->|"returns"| ModuleFactory
    ModuleFactory -->|"await createVADModule()"| Module
    Module -->|"exposes"| Memory
    Module -->|"exposes"| Functions
```
</thinking>

<old_str>
# JavaScript/Node.js Setup

## Purpose and Scope

This document covers installation and setup procedures for using TEN VAD in JavaScript environments, including both Node.js applications and web browsers. It explains how to use the prebuilt WebAssembly module, configure module loading paths, and initialize the VAD instance.

For API usage examples and detailed function documentation, see [JavaScript API Reference](#4.5). For complete working examples, see [JavaScript/Node.js Examples](#5.5).
</old_str>

<new_str>
# JavaScript/Node.js Setup

## Overview

This page covers setup procedures for TEN VAD in JavaScript environments. The library provides prebuilt WebAssembly binaries requiring no compilation or npm installation.

**Prebuilt Files (`lib/Web/`):**
- `ten_vad.wasm` (278KB): WebAssembly binary containing inference engine
- `ten_vad.js` (5KB): ES6 module loader exposing `createVADModule()` factory
- `ten_vad.d.ts` (1KB): TypeScript type definitions

**Setup Steps:**
1. Load `createVADModule()` from `ten_vad.js` (handles WASM loading)
2. Inject helper functions (`getValue`, `UTF8ToString`) for memory access
3. Allocate handle pointer and call `_ten_vad_create(handlePtr, hopSize, threshold)`

**Environment-Specific Handling:**
- **Node.js**: Requires path resolution workarounds for `import.meta.url` in CommonJS contexts
- **Browser**: Direct ES6 module import; requires web server for CORS compliance

For API documentation, see page 4.5. For complete examples, see page 5.5.

Sources: [lib/Web/README.md:1-40](), [examples/test_node.js:1-25](), [examples/test_browser.html:86-87]()

---

## Node.js Setup

### Module Loading Architecture

Node.js requires special handling for WebAssembly ES6 modules. The generated `ten_vad.js` uses `import.meta.url` which is not available in CommonJS contexts. The test script demonstrates path resolution workarounds.

**File Dependencies:**

```mermaid
graph LR
    App["user-app.js"]
    Loader["lib/Web/ten_vad.js"]
    Binary["lib/Web/ten_vad.wasm"]
    Temp["ten_vad_temp.js<br/>(runtime generated)"]
    
    App -->|"require() or import"| Loader
    App -->|"path resolution"| Temp
    Temp -->|"loads binary"| Binary
    Loader -->|"modified for Node"| Temp
```

Sources: [examples/test_node.js:22-25](), [examples/test_node.js:469-516]()

### Direct File Loading (CommonJS)

The generated `ten_vad.js` uses ES6 `import.meta.url` which fails in CommonJS contexts. The workaround patches the module at runtime:

```javascript
// From examples/test_node.js:469-516
const fs = require('fs');
const path = require('path');

const WASM_JS_FILE = path.join('./../lib/Web', 'ten_vad.js');
const WASM_BINARY_FILE = path.join('./../lib/Web', 'ten_vad.wasm');

// Read ES6 module and convert to CommonJS
const wasmJsContent = fs.readFileSync(WASM_JS_FILE, 'utf8');
const modifiedContent = wasmJsContent
    .replace(/import\.meta\.url/g, `"${path.resolve(WASM_JS_FILE)}"`)
    .replace(/export default createVADModule;/, 'module.exports = createVADModule;');

// Write temporary CommonJS version
const tempPath = './ten_vad_temp.js';
fs.writeFileSync(tempPath, modifiedContent);

// Preload WASM binary to bypass fetch()
const wasmBinary = fs.readFileSync(WASM_BINARY_FILE);

// Instantiate module
const createVADModule = require(path.resolve(tempPath));
const vadModule = await createVADModule({
    wasmBinary: wasmBinary,
    locateFile: (filePath) => filePath.endsWith('.wasm') ? WASM_BINARY_FILE : filePath,
    noInitialRun: false,
    noExitRuntime: true
});

fs.unlinkSync(tempPath);
```

**`createVADModule()` Configuration Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `wasmBinary` | `Uint8Array` | Preloaded binary; bypasses HTTP `fetch()` |
| `locateFile` | `(path: string) => string` | Path resolver for `.wasm` file |
| `noInitialRun` | `boolean` | Set `false` to skip automatic `main()` call |
| `noExitRuntime` | `boolean` | Set `true` to keep runtime alive after initialization |

Sources: [examples/test_node.js:469-516]()

### ES6 Native Import (Experimental)

Node.js 14+ with `"type": "module"` in `package.json` supports native ES6 imports:

```javascript
// Requires package.json: { "type": "module" }
import createVADModule from './lib/Web/ten_vad.js';

const vadModule = await createVADModule({
    locateFile: (path) => new URL(path, import.meta.url).href
});
```

**Note:** This approach is cleaner but requires all dependencies to use ES6 modules. The CommonJS method above is more compatible with existing Node.js projects.

Sources: [lib/Web/README.md:139-146]()

### Helper Function Injection

Emscripten-generated modules lack `getValue()` and `UTF8ToString()` by default. These must be added after module initialization:

```javascript
// From examples/test_node.js:43-65
function addHelperFunctions(vadModule) {
    if (!vadModule.getValue) {
        vadModule.getValue = function(ptr, type) {
            switch (type) {
                case 'i32': 
                    return vadModule.HEAP32[ptr >> 2];    // 4-byte aligned
                case 'float': 
                    return vadModule.HEAPF32[ptr >> 2];   // 4-byte aligned
                default: 
                    throw new Error(`Unsupported type: ${type}`);
            }
        };
    }
    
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

addHelperFunctions(vadModule);
```

**Memory Access Helper Functions:**

| Function | Return Type | Use Case | Memory View |
|----------|-------------|----------|-------------|
| `getValue(ptr, 'i32')` | `number` | Read VAD handle, flags | `HEAP32[ptr >> 2]` |
| `getValue(ptr, 'float')` | `number` | Read VAD probability | `HEAPF32[ptr >> 2]` |
| `UTF8ToString(ptr)` | `string` | Read version string | `HEAPU8[ptr...ptr+n]` |

**Usage Example:**
```javascript
const versionPtr = vadModule._ten_vad_get_version();
const version = vadModule.UTF8ToString(versionPtr);  // "0.5.0"

const probPtr = vadModule._malloc(4);
// ... call _ten_vad_process ...
const probability = vadModule.getValue(probPtr, 'float');  // 0.872451
```

Sources: [examples/test_node.js:43-65](), [examples/test_node.js:137-145]()

---

## Browser Setup

### ES6 Module Import

Browsers support direct ES6 module imports. The `ten_vad.js` loader automatically fetches `ten_vad.wasm` via relative path resolution.

**HTML Integration:**

```html
<!-- From examples/test_browser.html:86-399 -->
<!DOCTYPE html>
<html>
<head>
    <title>TEN VAD Browser Test</title>
</head>
<body>
    <h1>TEN VAD WebAssembly Test</h1>
    <button id="btnTest">Run Test</button>
    <div id="output"></div>
    
    <script type="module">
        import createVADModule from './../lib/Web/ten_vad.js';
        
        // Initialize module (WASM loads automatically)
        const vadModule = await createVADModule();
        
        // Add helper functions
        addHelperFunctions(vadModule);
        
        // Ready for use
        const versionPtr = vadModule._ten_vad_get_version();
        console.log('Version:', vadModule.UTF8ToString(versionPtr));
    </script>
</body>
</html>
```

**Browser-Specific Helper Functions:**

```javascript
// From examples/test_browser.html:114-138
function addHelperFunctions(vadModule) {
    if (!vadModule.getValue) {
        vadModule.getValue = function(ptr, type) {
            const buffer = vadModule.HEAPU8.buffer;
            const view = new DataView(buffer);
            
            switch (type) {
                case 'i32': return view.getInt32(ptr, true);      // Little-endian
                case 'float': return view.getFloat32(ptr, true);  // Little-endian
                default: throw new Error(`Unsupported type: ${type}`);
            }
        };
    }
    
    if (!vadModule.UTF8ToString) {
        vadModule.UTF8ToString = function(ptr) {
            if (!ptr) return '';
            const HEAPU8 = vadModule.HEAPU8;
            let endPtr = ptr;
            while (HEAPU8[endPtr]) ++endPtr;
            const bytes = HEAPU8.subarray(ptr, endPtr);
            return new TextDecoder('utf-8').decode(bytes);
        };
    }
}
```

**Difference from Node.js:** Browser version uses `DataView` for endianness-safe memory access and `TextDecoder` API for UTF-8 decoding.

Sources: [examples/test_browser.html:86-138](), [examples/test_browser.html:372-399]()

### Local Web Server Setup

Browsers enforce CORS policies that block `file://` protocol access to WASM modules. A web server is required for development.

**Python 3:**
```bash
cd /path/to/ten-vad
python3 -m http.server 8000
# Navigate to http://localhost:8000/examples/test_browser.html
```

**Node.js (http-server):**
```bash
npm install -g http-server
cd /path/to/ten-vad
http-server -p 8000
```

**VS Code Live Server:**
1. Install "Live Server" extension (ritwickdey.LiveServer)
2. Right-click `examples/test_browser.html` → "Open with Live Server"
3. Browser opens automatically at `http://127.0.0.1:5500/examples/test_browser.html`

**CORS Error Symptoms:**
```
Access to fetch at 'file:///path/to/ten_vad.wasm' from origin 'null' has been blocked by CORS policy
```

Sources: [examples/test_browser.html:1-10]()

---

## Module Initialization Sequence

**Complete Initialization Flow:**

```mermaid
sequenceDiagram
    participant App["Application<br/>(test_node.js)"]
    participant Factory["createVADModule()<br/>(ten_vad.js)"]
    participant WASM["ten_vad.wasm"]
    participant Module["Module Object"]
    participant VAD["VAD Instance"]
    
    App->>Factory: "await createVADModule({wasmBinary})"
    Factory->>WASM: "WebAssembly.instantiate()"
    WASM-->>Factory: "WebAssembly.Instance"
    
    Factory->>Module: "Initialize HEAP8, HEAP16, HEAPU8, HEAPF32, HEAP32"
    Factory->>Module: "Bind: _malloc, _free"
    Factory->>Module: "Bind: _ten_vad_create, _ten_vad_process, _ten_vad_destroy"
    Factory->>Module: "Bind: _ten_vad_get_version"
    Factory-->>App: "Return Module"
    
    App->>Module: "addHelperFunctions(Module)"
    Note over Module: "Adds getValue(), UTF8ToString()"
    
    App->>Module: "_ten_vad_get_version()"
    Module-->>App: "char* version"
    
    App->>Module: "handlePtr = _malloc(4)"
    Module-->>App: "Pointer (int32)"
    
    App->>Module: "_ten_vad_create(handlePtr, 256, 0.5)"
    Module-->>App: "0 (success)"
    
    App->>Module: "vadHandle = getValue(handlePtr, 'i32')"
    Module-->>App: "Handle value"
    
    Note over App,VAD: "VAD instance ready for processing"
    
    App->>Module: "audioPtr = _malloc(512)"
    App->>Module: "HEAP16.set(audioData, audioPtr/2)"
    App->>Module: "_ten_vad_process(vadHandle, audioPtr, 256, probPtr, flagPtr)"
    Module->>VAD: "Process audio frame"
    VAD-->>Module: "Write probability, flag"
    Module-->>App: "0 (success)"
    
    App->>Module: "prob = getValue(probPtr, 'float')"
    App->>Module: "flag = getValue(flagPtr, 'i32')"
```

Sources: [examples/test_node.js:137-224](), [examples/test_browser.html:219-268]()

---

## Memory Management

### WebAssembly Heap Views

Emscripten exposes multiple typed array views over the same linear memory buffer:

| Heap View | Type | Element Size | Access Pattern | TEN VAD Use Case |
|-----------|------|--------------|----------------|------------------|
| `HEAP8` | `Int8Array` | 1 byte | `HEAP8[i]` | Signed byte data |
| `HEAPU8` | `Uint8Array` | 1 byte | `HEAPU8[i]` | UTF-8 strings, raw bytes |
| `HEAP16` | `Int16Array` | 2 bytes | `HEAP16[i]` | PCM audio samples (16-bit) |
| `HEAPF32` | `Float32Array` | 4 bytes | `HEAPF32[i]` | VAD probability output |
| `HEAP32` | `Int32Array` | 4 bytes | `HEAP32[i]` | Pointers, handles, flags |

**Aligned Access via Bit Shifting:**
- `HEAP16[ptr / 2]` or `HEAP16[ptr >> 1]` (2-byte alignment)
- `HEAP32[ptr / 4]` or `HEAP32[ptr >> 2]` (4-byte alignment)
- `HEAPF32[ptr / 4]` or `HEAPF32[ptr >> 2]` (4-byte alignment)

**Memory Layout Diagram:**

```mermaid
graph TB
    Memory["WebAssembly.Memory<br/>(shared linear buffer)"]
    
    HEAP8["HEAP8: Int8Array"]
    HEAPU8["HEAPU8: Uint8Array"]
    HEAP16["HEAP16: Int16Array"]
    HEAPF32["HEAPF32: Float32Array"]
    HEAP32["HEAP32: Int32Array"]
    
    Memory -->|"1-byte elements"| HEAP8
    Memory -->|"1-byte elements"| HEAPU8
    Memory -->|"2-byte elements"| HEAP16
    Memory -->|"4-byte elements"| HEAPF32
    Memory -->|"4-byte elements"| HEAP32
    
    Audio["HEAP16.set(audioData, ptr/2)"]
    Prob["HEAPF32[ptr>>2]"]
    Flag["HEAP32[ptr>>2]"]
    Str["HEAPU8[ptr...ptr+len]"]
    
    HEAP16 -->|"Write int16 samples"| Audio
    HEAPF32 -->|"Read float prob"| Prob
    HEAP32 -->|"Read int flag"| Flag
    HEAPU8 -->|"Read UTF-8 string"| Str
```

**Access Pattern Example:**
```javascript
// Audio input: write Int16Array to WASM memory
const audioPtr = vadModule._malloc(HOP_SIZE * 2);  // 256 samples * 2 bytes
vadModule.HEAP16.set(audioData, audioPtr / 2);     // Divide by 2 for 2-byte alignment

// Probability output: read float from WASM memory
const probPtr = vadModule._malloc(4);
// ... _ten_vad_process() writes to probPtr ...
const probability = vadModule.HEAPF32[probPtr >> 2];  // Shift right 2 for 4-byte alignment
```

Sources: [examples/test_node.js:188-217](), [examples/test_browser.html:230-260]()

### Manual Memory Allocation Pattern

Example from [examples/test_node.js:147-173]() showing allocation, usage, and cleanup:

```javascript
// From examples/test_node.js:147-164
function createVADInstance(vadModule, HOP_SIZE, VOICE_THRESHOLD) {
    // Allocate 4 bytes for ten_vad_handle_t* (pointer to pointer)
    const vadHandlePtr = vadModule._malloc(4);
    
    // Call C API: int ten_vad_create(ten_vad_handle_t** handle, int hop_size, float threshold)
    const result = vadModule._ten_vad_create(vadHandlePtr, HOP_SIZE, VOICE_THRESHOLD);
    
    if (result === 0) {
        // Dereference pointer: read opaque handle value
        const vadHandle = vadModule.getValue(vadHandlePtr, 'i32');
        return { vadHandle, vadHandlePtr };
    } else {
        console.error(`VAD creation failed with code: ${result}`);
        vadModule._free(vadHandlePtr);
        return null;
    }
}

// From examples/test_node.js:166-173
function destroyVADInstance(vadModule, vadHandlePtr) {
    // C API: void ten_vad_destroy(ten_vad_handle_t** handle)
    vadModule._ten_vad_destroy(vadHandlePtr);
    // Free JavaScript-allocated pointer memory
    vadModule._free(vadHandlePtr);
}
```

**Memory Ownership Rules:**

| Allocation Site | Ownership | Deallocation Method | Notes |
|-----------------|-----------|---------------------|-------|
| `_malloc()` | JavaScript | `_free()` required | Manual memory management |
| `_ten_vad_create()` internal | C library | `_ten_vad_destroy()` | Opaque handle, managed by library |
| C stack variables | C library | Automatic | Out of scope after function returns |

**Frame Processing Memory Pattern:**
```javascript
// From examples/test_node.js:188-217
for (let i = 0; i < frameNum; i++) {
    const audioPtr = vadModule._malloc(HOP_SIZE * 2);  // 512 bytes
    const probPtr = vadModule._malloc(4);              // 4 bytes
    const flagPtr = vadModule._malloc(4);              // 4 bytes
    
    try {
        vadModule.HEAP16.set(frameData, audioPtr / 2);
        vadModule._ten_vad_process(vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr);
        
        const probability = vadModule.getValue(probPtr, 'float');
        const flag = vadModule.getValue(flagPtr, 'i32');
    } finally {
        vadModule._free(audioPtr);  // Always free in finally block
        vadModule._free(probPtr);
        vadModule._free(flagPtr);
    }
}
```

Sources: [examples/test_node.js:147-173](), [examples/test_node.js:188-217]()

---

## TypeScript Support

### Type Definitions

The [lib/Web/ten_vad.d.ts:1-68]() file provides TypeScript type definitions for the WebAssembly module. It is manually maintained because automatic generation (`emcc --emit-tsd`) requires Embind C++ bindings, but TEN VAD uses pure C API with `EMSCRIPTEN_KEEPALIVE` macros.

**TypeScript Usage:**

```typescript
import createVADModule from './lib/Web/ten_vad.js';
import type { TenVADModule } from './lib/Web/ten_vad';

// Type-safe module initialization
const vadModule: TenVADModule = await createVADModule();

// Type-checked memory operations
const audioPtr: number = vadModule._malloc(512);
vadModule.HEAP16.set(audioData, audioPtr / 2);

// Type-checked C API calls with correct signatures
const result: number = vadModule._ten_vad_create(handlePtr, 256, 0.5);
const version: string = vadModule.UTF8ToString(vadModule._ten_vad_get_version());
```

**Type Definition Structure:**

| Interface/Type | Source | Description |
|----------------|--------|-------------|
| `TenVADModule` | [lib/Web/ten_vad.d.ts:10-68]() | Main module with `_ten_vad_*` functions |
| `_malloc()`, `_free()` | [lib/Web/ten_vad.d.ts:51-52]() | Memory allocation exports |
| `HEAP8`, `HEAP16`, etc. | [lib/Web/ten_vad.d.ts:55-58]() | Typed array views |
| `getValue()`, `UTF8ToString()` | [lib/Web/ten_vad.d.ts:61-66]() | Helper functions (injected) |

**C Header to TypeScript Mapping:**

```c
// include/ten_vad.h
TENVAD_API int ten_vad_create(ten_vad_handle_t **handle, int hop_size, float threshold);
```
```typescript
// lib/Web/ten_vad.d.ts:18
_ten_vad_create(handlePtr: number, hopSize: number, threshold: number): number;
```

**Why Manual Maintenance:** Emscripten's `--emit-tsd` flag only works with Embind (C++ class bindings). TEN VAD uses raw C API, so type definitions are derived from [include/ten_vad.h]() and Emscripten conventions.

Sources: [lib/Web/ten_vad.d.ts:1-68](), [lib/Web/README.md:247-274]()

---

## Common Setup Issues

### Issue 1: `import.meta.url` Error in Node.js

**Symptom:**
```
ReferenceError: import is not defined in ES module scope
```

**Root Cause:** The generated `ten_vad.js` uses ES6 `import.meta.url` for path resolution, which fails in CommonJS `require()` contexts.

**Solution:** Use the runtime patching approach from [examples/test_node.js:481-489]() to convert ES6 module to CommonJS.

Alternative: Add `"type": "module"` to `package.json`, but this requires all dependencies to use ES6 modules.

Sources: [examples/test_node.js:481-489]()

### Issue 2: CORS Error in Browser

**Symptom:**
```
Access to fetch at 'file:///path/to/ten_vad.wasm' from origin 'null' has been blocked by CORS policy
```

**Root Cause:** Browsers enforce CORS policy. The `file://` protocol has origin `null` which cannot fetch other local files.

**Solution:** Serve files via HTTP. See [Local Web Server Setup](#local-web-server-setup) for methods.

**Quick Fix:**
```bash
cd /path/to/ten-vad
python3 -m http.server 8000
# Open http://localhost:8000/examples/test_browser.html
```

Sources: [examples/test_browser.html:1-10]()

### Issue 3: WebAssembly Compilation Failed

**Symptom:**
```
CompileError: WebAssembly.instantiate(): Compiling function #123 failed: invalid opcode
```

**Root Causes:**
1. Corrupted `ten_vad.wasm` file
2. Incorrect file path in `locateFile()` callback
3. Browser lacks WebAssembly support (very old browsers)

**Solutions:**
1. Verify WASM file integrity: `ls -lh lib/Web/ten_vad.wasm` should show ~278KB
2. Check browser console for 404 errors indicating wrong path
3. Test in modern browser (Chrome 57+, Firefox 52+, Safari 11+)

Sources: [lib/Web/README.md:133-136]()

### Issue 4: Missing Helper Functions

**Symptom:**
```
TypeError: vadModule.getValue is not a function
TypeError: vadModule.UTF8ToString is not a function
```

**Root Cause:** Emscripten does not export `getValue()` or `UTF8ToString()` by default. These must be manually added.

**Solution:** Call `addHelperFunctions(vadModule)` immediately after module initialization:

```javascript
const vadModule = await createVADModule();
addHelperFunctions(vadModule);  // Required before using getValue/UTF8ToString
```

See complete implementation at [examples/test_node.js:43-65]() (Node.js) or [examples/test_browser.html:114-138]() (Browser).

Sources: [examples/test_node.js:43-65](), [examples/test_browser.html:114-138]()

---

## Verification

### Quick Test Script (Node.js)

```javascript
// test-vad-setup.js
const fs = require('fs');
const path = require('path');

async function testSetup() {
    console.log('Testing TEN VAD WebAssembly setup...');
    
    // 1. Check files exist
    const wasmFile = './lib/Web/ten_vad.wasm';
    const jsFile = './lib/Web/ten_vad.js';
    
    if (!fs.existsSync(wasmFile)) {
        console.error('❌ Missing:', wasmFile);
        return;
    }
    if (!fs.existsSync(jsFile)) {
        console.error('❌ Missing:', jsFile);
        return;
    }
    console.log('✓ Files found');
    
    // 2. Load module (simplified)
    const wasmBinary = fs.readFileSync(wasmFile);
    const jsContent = fs.readFileSync(jsFile, 'utf8');
    
    console.log('✓ Files readable');
    console.log(`  WASM size: ${wasmBinary.length} bytes`);
    console.log(`  JS size: ${jsContent.length} bytes`);
    
    console.log('\n✓ Setup verification complete');
    console.log('Run examples/test_node.js for full functionality test');
}

testSetup().catch(console.error);
```

Run: `node test-vad-setup.js`

Sources: [examples/test_node.js:469-549]()

### Quick Test Page (Browser)

Create `test-setup.html`:

```html
<!DOCTYPE html>
<html>
<head><title>VAD Setup Test</title></head>
<body>
    <h1>TEN VAD Setup Test</h1>
    <div id="output">Loading...</div>
    
    <script type="module">
        import createVADModule from './lib/Web/ten_vad.js';
        
        async function test() {
            try {
                const module = await createVADModule();
                document.getElementById('output').innerHTML = 
                    '✓ Module loaded successfully<br>' +
                    'Memory: ' + module.HEAPU8.length + ' bytes';
            } catch (e) {
                document.getElementById('output').innerHTML = 
                    '❌ Error: ' + e.message;
            }
        }
        test();
    </script>
</body>
</html>
```

Sources: [examples/test_browser.html:1-424]()

---

## Next Steps

After completing setup:

1. **Learn the API:** See [JavaScript API Reference](#4.5) for detailed function documentation
2. **Run examples:** See [JavaScript/Node.js Examples](#5.5) for complete working code
3. **Build from source:** See [Building WebAssembly](#7.2.6) if you need to customize the build

Sources: [lib/Web/README.md:1-282]()

---

