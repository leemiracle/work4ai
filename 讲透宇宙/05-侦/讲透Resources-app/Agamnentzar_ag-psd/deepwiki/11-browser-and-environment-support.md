<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 11 Browser and Environment Support · fetched 2026-11-16 -->

# Browser and Environment Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [initialize-canvas.js](initialize-canvas.js)
- [package-lock.json](package-lock.json)
- [src/helpers.ts](src/helpers.ts)
- [src/initializeCanvas.ts](src/initializeCanvas.ts)
- [src/jpeg.ts](src/jpeg.ts)
- [src/test/helpers.spec.ts](src/test/helpers.spec.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)

</details>



This document covers how ag-psd supports different JavaScript runtime environments, including Node.js, browsers, and Web Workers. It explains environment-specific setup requirements, canvas initialization patterns, and the differences in API usage across platforms.

For information about canvas image data processing, see [Canvas Integration](#9.3). For details about the core reading and writing APIs, see [API Reference](#4).

## Environment Support Overview

The ag-psd library is designed to work across multiple JavaScript environments with different capabilities and constraints. Each environment requires specific setup and has different canvas implementations available.

### Environment Support Matrix

| Environment | Canvas Support | Image Data | Bundling | Special Requirements |
|-------------|----------------|------------|-----------|---------------------|
| Node.js | node-canvas | ✅ | CommonJS/ESM | System dependencies |
| Browser | HTMLCanvasElement | ✅ | ESM/Bundle | Native canvas API |
| Web Worker | OffscreenCanvas | ✅ | ESM/Bundle | OffscreenCanvas support |
| Bundle (Script) | HTMLCanvasElement | ✅ | Global variable | Script tag loading |

```mermaid
graph TB
    subgraph "Environment Support Architecture"
        Library[ag-psd Library] --> NodeEnv["Node.js Environment"]
        Library --> BrowserEnv["Browser Environment"]
        Library --> WorkerEnv["Web Worker Environment"]
        Library --> BundleEnv["Bundle Environment"]
        
        NodeEnv --> NodeCanvas["node-canvas"]
        NodeEnv --> InitCanvas["initialize-canvas import"]
        NodeCanv## Environment Support Overview

The ag-psd library is designed to work across multiple JavaScript environments with different capabilities and constraints. Each environment requires specific setup and has different canvas implementations available.

### Environment Support Matrix

| Environment | Canvas Support | Image Data | Bundling | Special Requirements |
|-------------|----------------|------------|-----------|---------------------|
| Node.js | node-canvas | ✅ | CommonJS/ESM | System dependencies |
| Browser | HTMLCanvasElement | ✅ | ESM/Bundle | Native canvas API |
| Web Worker | OffscreenCanvas | ✅ | ESM/Bundle | OffscreenCanvas support |
| Bundle (Script) | HTMLCanvasElement | ✅ | Global variable | Script tag loading |

Environment Support Flow Diagram
```mermaid
graph TB
    subgraph "Environment Support Architecture"
        Library[ag-psd Library] --> NodeEnv["Node.js Environment"]
        Library --> BrowserEnv["Browser Environment"]
        Library --> WorkerEnv["Web Worker Environment"]
        Library --> BundleEnv["Bundle Environment"]
        
        NodeEnv --> NodeCanvas["node-canvas"]
        NodeEnv --> InitCanvas["initialize-canvas import"]
        NodeCanvas --> SystemDeps["System Dependencies<br/>libcairo2-dev, libjpeg8-dev"]
        
        BrowserEnv --> NativeCanvas["HTMLCanvasElement"]
        BrowserEnv --> ESMImport["ESM Import"]
        
        WorkerEnv --> OffscreenCanvas["OffscreenCanvas"]
        WorkerEnv --> ImageBitmap["ImageBitmap Transfer"]
        
        BundleEnv --> GlobalAPI["agPsd Global"]
        BundleEnv --> ScriptTag["Script Tag Loading"]
    end
    
    subgraph "Canvas Initialization"
        InitCanvas --> CreateCanvas["createCanvas function"]
        InitCanvas --> CreateFromData["createCanvasFromData function"]
        CreateCanvas --> CanvasImpl["Canvas Implementation"]
        CreateFromData --> CanvasImpl
    end
```

Sources: [README.md:56-286](), [.travis.yml:1-21](), [typings/canvas.d.ts:1-18]()

## Node.js Environment

Node.js requires additional setup for canvas support through the node-canvas library and system-level dependencies.

### System Dependencies

Node.js environments need specific system packages installed before node-canvas can function properly:

```mermaid
graph LR
    subgraph "Node.js Setup Requirements"
        NodeJS["Node.js Runtime"] --> SystemPackages["System Packages"]
        SystemPackages --> Cairo["libcairo2-dev"]
        SystemPackages --> JPEG["libjpeg8-dev"] 
        SystemPackages --> Pango["libpango1.0-dev"]
        SystemPackages --> GIF["libgif-dev"]
        SystemPackages --> GCC["g++-4.8"]
        
        SystemPackages --> NodeCanvas["node-canvas npm package"]
        NodeCanvas --> AgPsdInit["ag-psd/initialize-canvas"]
        AgPsdInit --> CanvasSupport["Canvas Support Enabled"]
    end
```

### Node.js Usage Patterns

**Reading PSD Files in Node.js:**
```javascript
import * as fs from 'fs';
import 'ag-psd/initialize-canvas'; // Required for image data
import { readPsd } from 'ag-psd';

const buffer = fs.readFileSync('my-file.psd');
const psd = readPsd(buffer);
```

**Writing PSD Files in Node.js:**
```javascript
import 'ag-psd/initialize-canvas'; // Required for image data
import { writePsdBuffer } from 'ag-psd';

const buffer = writePsdBuffer(psd);
fs.writeFileSync('output.psd', buffer);
```

The `initialize-canvas` import configures the library to use node-canvas for canvas operations and image data processing.

Sources: [README.md:56-100](), [.travis.yml:7-18](), [typings/canvas.d.ts:14-17]()

## Browser Environment

Browser environments use the native HTMLCanvasElement and require no additional dependencies beyond the ag-psd library itself.

### Browser Import Methods

**ESM Module Import:**
```javascript
import { readPsd, writePsd } from 'ag-psd';
```

**Script Bundle:**
```html
<script src="node_modules/ag-psd/dist/bundle.js"></script>
<script>
  var readPsd = agPsd.readPsd;
</script>
```

### Browser Canvas Integration

```mermaid
graph TD
    subgraph "Browser Canvas Flow"
        PsdData["ArrayBuffer PSD Data"] --> ReadPsd["readPsd()"]
        ReadPsd --> PsdObject["Psd Object"]
        PsdObject --> LayerCanvas["layer.canvas: HTMLCanvasElement"]
        PsdObject --> CompositeCanvas["psd.canvas: HTMLCanvasElement"]
        
        LayerCanvas --> DOMAppend["document.body.appendChild()"]
        CompositeCanvas --> DOMAppend
        
        NewCanvas["HTMLCanvasElement"] --> PsdWrite["Psd Object for Writing"]
        PsdWrite --> WritePsd["writePsd()"]
        WritePsd --> OutputBuffer["ArrayBuffer Output"]
        OutputBuffer --> BlobDownload["Blob + FileSaver.js"]
    end
```

### Browser Reading Example

The browser can directly work with ArrayBuffer data from XMLHttpRequest or fetch operations:

```javascript
const xhr = new XMLHttpRequest();
xhr.open('GET', 'my-file.psd', true);
xhr.responseType = 'arraybuffer';
xhr.addEventListener('load', function () {
  const psd = readPsd(xhr.response);
  document.body.appendChild(psd.children[0].canvas);
});
```

Sources: [README.md:102-153](), [index.js:1-2](), [index.d.ts:1-2]()

## Web Worker Environment

Web Workers require OffscreenCanvas support and special handling for transferring canvas data between threads.

### Web Worker Canvas Initialization

```mermaid
graph TB
    subgraph "Web Worker Canvas Setup"
        WorkerJS["worker.js"] --> ImportScripts["importScripts('bundle.js')"]
        ImportScripts --> CreateCanvas["createCanvas = (w,h) => new OffscreenCanvas(w,h)"]
        ImportScripts --> CreateFromData["createCanvasFromData function"]
        CreateCanvas --> InitCall["agPsd.initializeCanvas()"]
        CreateFromData --> InitCall
        InitCall --> WorkerReady["Worker Ready for PSD Processing"]
    end
    
    subgraph "Data Transfer Pattern"
        MainThread["Main Thread"] --> PostMessage["postMessage(buffer, [buffer])"]
        PostMessage --> WorkerReceive["Worker onmessage"]
        WorkerReceive --> ProcessPSD["agPsd.readPsd()"]
        ProcessPSD --> TransferBitmap["canvas.transferToImageBitmap()"]
        TransferBitmap --> PostBack["postMessage({psd, image}, [bitmap])"]
        PostBack --> MainReceive["Main Thread onmessage"]
    end
```

### Web Worker Reading Implementation

**Worker Script:**
```javascript
importScripts('bundle.js');

const createCanvas = (width, height) => new OffscreenCanvas(width, height);
const createCanvasFromData = (data) => {
  const image = new Image();
  image.src = 'data:image/jpeg;base64,' + agPsd.byteArrayToBase64(data);
  const canvas = new OffscreenCanvas(image.width, image.height);
  canvas.getContext('2d').drawImage(image, 0, 0);
  return canvas;
};

agPsd.initializeCanvas(createCanvas, createCanvasFromData);
```

### Web Worker Writing Implementation

Writing in Web Workers requires converting transferred ImageBitmap back to OffscreenCanvas:

```javascript
const canvas = new OffscreenCanvas(image.width, image.height);
canvas.getContext('bitmaprenderer').transferFromImageBitmap(image);
// Need separate canvas for 2d operations
const canvas2 = new OffscreenCanvas(canvas.width, canvas.height);
canvas2.getContext('2d').drawImage(canvas, 0, 0);
psd.canvas = canvas2;
```

Sources: [README.md:155-288]()

## Canvas Initialization Patterns

The library supports different canvas creation patterns depending on the environment through the `initializeCanvas` function:

### Canvas Initialization Flow

```mermaid
graph TD
    subgraph "Canvas Initialization System"
        Environment["Runtime Environment"] --> Detection["Environment Detection"]
        Detection --> NodeJSPath["Node.js Path"]
        Detection --> BrowserPath["Browser Path"]
        Detection --> WorkerPath["Web Worker Path"]
        
        NodeJSPath --> NodeCanvasImport["require('canvas')"]
        NodeCanvasImport --> NodeCreateCanvas["canvas.createCanvas"]
        NodeCreateCanvas --> NodeInitialize["Auto-initialization"]
        
        BrowserPath --> NativeCanvas["Native HTMLCanvasElement"]
        NativeCanvas --> BrowserCreateCanvas["document.createElement('canvas')"]
        BrowserCreateCanvas --> BrowserInitialize["Auto-initialization"]
        
        WorkerPath --> OffscreenCanvas["OffscreenCanvas"]
        OffscreenCanvas --> WorkerCreateCanvas["new OffscreenCanvas()"]
        WorkerCreateCanvas --> ManualInitialize["Manual agPsd.initializeCanvas()"]
        
        NodeInitialize --> CanvasReady["Canvas System Ready"]
        BrowserInitialize --> CanvasReady
        ManualInitialize --> CanvasReady
    end
```

### Canvas Function Signatures

The canvas initialization system expects two functions:

**createCanvas Function:**
```typescript
(width: number, height: number) => HTMLCanvasElement | OffscreenCanvas
```

**createCanvasFromData Function:**
```typescript
(data: Uint8Array) => HTMLCanvasElement | OffscreenCanvas
```

Sources: [README.md:164-236](), [typings/canvas.d.ts:1-18]()

## Environment Detection and Module Loading

The library handles different module loading patterns and environment detection automatically in most cases:

### Module Loading Patterns

```mermaid
graph LR
    subgraph "Module Loading Architecture"
        EntryPoint["ag-psd Entry Point"] --> CommonJS["CommonJS (index.js)"]
        EntryPoint --> ESModule["ES Module (index.d.ts)"]
        EntryPoint --> Bundle["Browser Bundle (dist/bundle.js)"]
        
        CommonJS --> NodeRequire["require('./dist/index.js')"]
        ESModule --> TypeScriptExport["export * from './dist/index'"]
        Bundle --> GlobalVariable["window.agPsd"]
        
        NodeRequire --> NodeRuntime["Node.js Runtime"]
        TypeScriptExport --> ModernBrowser["Modern Browser/Bundler"]
        GlobalVariable --> LegacyBrowser["Legacy Browser/Script Tag"]
    end
```

### Environment-Specific Build Outputs

The library provides different build outputs for different consumption patterns:

| File | Purpose | Environment |
|------|---------|-------------|
| `index.js` | CommonJS entry | Node.js |
| `index.d.ts` | TypeScript definitions | All environments |
| `dist/bundle.js` | Browser bundle | Script tag loading |
| `dist/index.js` | Compiled output | Module systems |

Sources: [index.js:1-2](), [index.d.ts:1-2](), [.npmignore:1-18]()

## Platform-Specific Considerations

### Node.js Platform Requirements

Node.js environments have specific version support and system dependency requirements:

**Supported Node.js Versions:**
- Node.js 10.x
- Node.js 12.x  
- Node.js 14.x
- Node.js 16.x

**Required System Packages (Ubuntu/Debian):**
- `libcairo2-dev` - Cairo graphics library
- `libjpeg8-dev` - JPEG image support
- `libpango1.0-dev` - Text rendering
- `libgif-dev` - GIF image support
- `g++-4.8` - C++ compiler for native modules

### Browser Platform Requirements

**Modern Browsers:**
- Native HTMLCanvasElement support
- ArrayBuffer support
- ES6 module support (for ESM usage)

**Web Worker Requirements:**
- OffscreenCanvas API support
- ImageBitmap transferable objects
- Canvas bitmaprenderer context

### Performance Considerations

Each environment has different performance characteristics:

- **Node.js**: Native module overhead, but better memory control
- **Browser**: Native canvas performance, but browser memory limits
- **Web Worker**: Parallel processing, but data transfer overhead

Sources: [.travis.yml:1-21](), [README.md:155-288]()

## Troubleshooting Environment Issues

### Common Node.js Issues

**Missing System Dependencies:**
```bash
# Ubuntu/Debian
sudo apt-get install libcairo2-dev libjpeg8-dev libpango1.0-dev libgif-dev g++-4.8

# CentOS/RHEL
sudo yum install cairo-devel libjpeg-turbo-devel pango-devel giflib-devel gcc-c++
```

**node-canvas Installation Problems:**
- Ensure Python 2.7 is available for native module compilation
- Check that system dependencies are installed before `npm install`
- Use `npm rebuild canvas` if canvas was installed before system dependencies

### Common Browser Issues

**Module Loading Problems:**
- Verify correct import syntax for your bundler
- Check that bundle.js is properly served for script tag usage
- Ensure CORS headers are set for cross-origin PSD file requests

### Common Web Worker Issues

**OffscreenCanvas Support:**
- Verify browser supports OffscreenCanvas API
- Check that bitmaprenderer context is available
- Ensure ImageBitmap objects are properly marked as transferable

**Canvas Context Conflicts:**
- Cannot use both '2d' and 'bitmaprenderer' contexts on same canvas
- Create separate canvases for different context types
- Use `transferToImageBitmap()` before transferring to main thread

Sources: [README.md:155-288](), [.travis.yml:7-18]()

---

