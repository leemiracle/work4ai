<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [initialize-canvas.js](initialize-canvas.js)
- [src/index.ts](src/index.ts)
- [src/initializeCanvas.ts](src/initializeCanvas.ts)
- [src/jpeg.ts](src/jpeg.ts)
- [src/psd.ts](src/psd.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)

</details>



This document guides you through installing ag-psd, configuring it for your environment, and performing basic read/write operations on PSD files. For detailed API documentation of individual functions and types, see [API Reference](#4). For understanding the underlying data model and architecture, see [Core Concepts](#3).

---

## Installation and Setup

### Package Installation

Install ag-psd via npm:

```bash
npm install ag-psd
```

The library supports multiple JavaScript environments (Node.js, browser, Web Workers) with minimal configuration.

**Sources:** [README.md:29-33]()

---

### Environment-Specific Configuration

ag-psd requires different setup depending on your execution environment. The library abstracts canvas operations through a factory pattern that must be initialized for Node.js environments.

```mermaid
graph TB
    subgraph "Environment Setup Flow"
        ENV{JavaScript<br/>Environment}
        
        ENV -->|Node.js| NODE_SETUP["Import 'ag-psd/initialize-canvas'<br/>Auto-configures node-canvas"]
        ENV -->|Browser| BROWSER_SETUP["No setup required<br/>Uses HTMLCanvasElement"]
        ENV -->|Web Worker| WORKER_SETUP["Call initializeCanvas()<br/>with OffscreenCanvas factory"]
        
        NODE_SETUP --> NODE_CANVAS["node-canvas dependency<br/>required for image data"]
        BROWSER_SETUP --> NATIVE_CANVAS["Native Canvas API"]
        WORKER_SETUP --> OFFSCREEN["OffscreenCanvas API"]
        
        NODE_CANVAS --> READY[Ready to use<br/>readPsd/writePsd]
        NATIVE_CANVAS --> READY
        OFFSCREEN --> READY
    end
    
    subgraph "Canvas Factory Injection"
        INIT["initializeCanvas(createCanvas)"]
        INIT --> HELPERS["helpers.ts exports<br/>createCanvas/createImageData"]
        HELPERS --> INTERNAL["Used by PsdReader<br/>and PsdWriter"]
    end
```

**Sources:** [src/initializeCanvas.ts:1-9](), [README.md:56-78](), [src/helpers.ts (canvas abstraction)]()

#### Node.js Setup

For reading or writing image data in Node.js, install the `node-canvas` dependency:

```bash
npm install canvas
```

Import the initialization module before using ag-psd:

```javascript
import 'ag-psd/initialize-canvas';
import { readPsd, writePsdBuffer } from 'ag-psd';
```

This import automatically calls `initializeCanvas(createCanvas)` from the `node-canvas` library, configuring the canvas factory for Node.js.

**Sources:** [src/initializeCanvas.ts:1-9](), [README.md:62-78](), [initialize-canvas.js:1-2]()

#### Browser Setup

Browsers require no additional setup as they provide native `HTMLCanvasElement`:

```javascript
import { readPsd, writePsd } from 'ag-psd';
// Ready to use immediately
```

**Sources:** [README.md:104-121]()

#### Web Worker Setup

Web Workers must manually configure the canvas factory using `OffscreenCanvas`:

```javascript
import { initializeCanvas } from 'ag-psd';

const createCanvas = (width, height) => {
  return new OffscreenCanvas(width, height);
};

initializeCanvas(createCanvas);
```

**Sources:** [README.md:154-206]()

---

## Reading PSD Files

### Basic Read Operation

The primary function for reading PSD files is `readPsd()`, which accepts an `ArrayBuffer`, `Buffer`, or typed array and returns a `Psd` object.

```mermaid
graph LR
    subgraph "Read Pipeline"
        INPUT["ArrayBuffer<br/>Buffer<br/>Uint8Array"]
        
        INPUT --> readPsd["readPsd(buffer, options?)"]
        
        readPsd --> createReader["createReader(buffer)"]
        createReader --> readPsdInternal["readPsdInternal(reader, options)"]
        
        readPsdInternal --> PARSE["Parse PSD sections<br/>Header → Resources<br/>→ Layers → Composite"]
        
        PARSE --> PSD_OBJ["Psd object<br/>width, height, children[]<br/>imageResources, canvas"]
    end
```

**Sources:** [src/index.ts:20-25](), [src/psdReader.ts (createReader, readPsd)]()

#### Node.js Example

```javascript
import * as fs from 'fs';
import 'ag-psd/initialize-canvas';
import { readPsd } from 'ag-psd';

const buffer = fs.readFileSync('document.psd');
const psd = readPsd(buffer);

console.log(psd.width, psd.height);
console.log(psd.children.length); // Number of layers

// Access layer image data
if (psd.children[0].canvas) {
  fs.writeFileSync('layer0.png', psd.children[0].canvas.toBuffer());
}
```

**Sources:** [README.md:62-78](), [src/test/psdWriter.spec.ts:14-20]()

#### Browser Example

```javascript
import { readPsd } from 'ag-psd';

fetch('document.psd')
  .then(response => response.arrayBuffer())
  .then(buffer => {
    const psd = readPsd(buffer);
    
    // Display composite image
    document.body.appendChild(psd.canvas);
    
    // Display first layer
    if (psd.children[0].canvas) {
      document.body.appendChild(psd.children[0].canvas);
    }
  });
```

**Sources:** [README.md:104-121]()

### Read Options

The `ReadOptions` interface controls what data is loaded during parsing:

| Option | Type | Description |
|--------|------|-------------|
| `skipLayerImageData` | `boolean` | Skip decoding layer pixel data |
| `skipCompositeImageData` | `boolean` | Skip decoding composite image |
| `skipThumbnail` | `boolean` | Skip decoding thumbnail |
| `skipLinkedFilesData` | `boolean` | Skip loading linked file data |
| `useImageData` | `boolean` | Store raw pixel data in `imageData` instead of `canvas` |
| `useRawThumbnail` | `boolean` | Store raw thumbnail in `thumbnailRaw` instead of decoding |
| `throwForMissingFeatures` | `boolean` | Throw errors for unsupported features |
| `logMissingFeatures` | `boolean` | Log warnings for unsupported features |
| `useRawData` | `boolean` | Do not decompress layer data (v30.0.0+) |

```javascript
// Read only document structure (fast, no image data)
const psd = readPsd(buffer, {
  skipLayerImageData: true,
  skipCompositeImageData: true,
  skipThumbnail: true
});

// Read with raw pixel data to avoid canvas premultiplication
const psd = readPsd(buffer, {
  useImageData: true
});
```

**Sources:** [README.md:275-298](), [CHANGELOG.md:4-5](), [src/psd.ts (ReadOptions interface)]()

---

## Writing PSD Files

### Basic Write Operation

ag-psd provides three write functions with different output types:

```mermaid
graph TB
    subgraph "Write Functions"
        PSD_IN["Psd object"]
        
        PSD_IN --> writePsd["writePsd(psd, options?)<br/>→ ArrayBuffer"]
        PSD_IN --> writePsdUint8Array["writePsdUint8Array(psd, options?)<br/>→ Uint8Array"]
        PSD_IN --> writePsdBuffer["writePsdBuffer(psd, options?)<br/>→ Buffer (Node.js only)"]
        
        writePsd --> createWriter["createWriter()"]
        writePsdUint8Array --> createWriter
        writePsdBuffer --> createWriter
        
        createWriter --> writePsdInternal["writePsdInternal(writer, psd, options)"]
        
        writePsdInternal --> SERIALIZE["Serialize PSD sections<br/>Header → ColorMode → Resources<br/>→ LayerInfo → Composite"]
        
        SERIALIZE --> getWriterBuffer["getWriterBuffer() /<br/>getWriterBufferNoCopy()"]
    end
```

**Sources:** [src/index.ts:27-45](), [src/psdWriter.ts (writePsd, createWriter, getWriterBuffer)]()

#### Creating a Simple PSD

```javascript
import { writePsdBuffer } from 'ag-psd';

const psd = {
  width: 300,
  height: 200,
  children: [
    {
      name: 'Layer 1',
      // Layer properties...
    }
  ]
};

const buffer = writePsdBuffer(psd);
fs.writeFileSync('output.psd', buffer);
```

**Sources:** [README.md:82-99](), [src/test/psdWriter.spec.ts:51-59]()

#### Creating a PSD with Image Data (Node.js)

```javascript
import 'ag-psd/initialize-canvas';
import { createCanvas } from 'canvas';
import { writePsdBuffer } from 'ag-psd';

const canvas = createCanvas(300, 200);
const ctx = canvas.getContext('2d');
ctx.fillStyle = 'red';
ctx.fillRect(0, 0, 300, 200);

const psd = {
  width: 300,
  height: 200,
  canvas: canvas,
  children: [
    {
      name: 'Red Rectangle',
      canvas: canvas
    }
  ]
};

const buffer = writePsdBuffer(psd);
fs.writeFileSync('red-rectangle.psd', buffer);
```

**Sources:** [README.md:82-99](), [src/test/psdWriter.spec.ts:457-490]()

#### Browser Write with Download

```javascript
import { writePsd } from 'ag-psd';

const canvas = document.createElement('canvas');
canvas.width = 200;
canvas.height = 200;
const ctx = canvas.getContext('2d');
ctx.fillStyle = 'blue';
ctx.fillRect(50, 50, 100, 100);

const psd = {
  width: 200,
  height: 200,
  canvas: canvas,
  children: [
    { name: 'Blue Square' }
  ]
};

const arrayBuffer = writePsd(psd);
const blob = new Blob([arrayBuffer], { type: 'application/octet-stream' });

// Trigger download
const a = document.createElement('a');
a.href = URL.createObjectURL(blob);
a.download = 'output.psd';
a.click();
```

**Sources:** [README.md:126-142]()

### Write Options

The `WriteOptions` interface controls write behavior:

| Option | Type | Description |
|--------|------|-------------|
| `generateThumbnail` | `boolean` | Auto-generate thumbnail from composite |
| `trimImageData` | `boolean` | Remove transparent pixels from layer edges |
| `invalidateTextLayers` | `boolean` | Force Photoshop to redraw text layers |
| `logMissingFeatures` | `boolean` | Log warnings for unsupported features |
| `noBackground` | `boolean` | Treat bottom layer as layer, not background |
| `compress` | `boolean` | Use compression for image data |
| `psb` | `boolean` | Write in PSB (Large Document) format |

```javascript
// Write with image trimming and compression
const buffer = writePsdBuffer(psd, {
  trimImageData: true,
  compress: true
});

// Write PSB format for large documents
const buffer = writePsdBuffer(largePsd, {
  psb: true
});
```

**Sources:** [README.md:300-314](), [CHANGELOG.md:139-140](), [CHANGELOG.md:223-227]()

---

## Layer Positioning and Bounds

When writing layers, ag-psd handles layer positioning based on the `left`, `top`, `right`, `bottom` properties and the layer's `canvas` dimensions.

```mermaid
graph TB
    subgraph "Layer Positioning Logic"
        INPUT["Layer with canvas<br/>and optional bounds"]
        
        INPUT --> CHECK_BOUNDS{Has left/top?}
        
        CHECK_BOUNDS -->|Yes| USE_BOUNDS["Position at<br/>left, top offset"]
        CHECK_BOUNDS -->|No| ALIGN_TOPLEFT["Align to<br/>top-left (0, 0)"]
        
        USE_BOUNDS --> CALC_SIZE["right = left + canvas.width<br/>bottom = top + canvas.height"]
        ALIGN_TOPLEFT --> CALC_SIZE
        
        CALC_SIZE --> TRIM_CHECK{trimImageData<br/>option set?}
        
        TRIM_CHECK -->|Yes| TRIM["Trim transparent pixels<br/>Update bounds accordingly"]
        TRIM_CHECK -->|No| KEEP_SIZE["Keep full canvas size"]
        
        TRIM --> WRITE_LAYER["Write layer data<br/>with final bounds"]
        KEEP_SIZE --> WRITE_LAYER
    end
```

**Sources:** [src/test/psdWriter.spec.ts:107-340]()

### Examples of Layer Positioning

```javascript
// Layer at specific position
const psd = {
  width: 1000,
  height: 1000,
  children: [
    {
      name: 'Positioned Layer',
      left: 100,      // Position 100px from left
      top: 50,        // Position 50px from top
      canvas: myCanvas // 300x200 canvas
      // Automatically calculated:
      // right = 100 + 300 = 400
      // bottom = 50 + 200 = 250
    }
  ]
};
```

**Sources:** [src/test/psdWriter.spec.ts:217-240]()

---

## Memory Management Options

### Using Raw Image Data

When reading and writing the same PSD file, canvas alpha premultiplication can corrupt pixel data. Use `useImageData` option to work with raw pixel arrays:

```javascript
// Read with raw image data
const psd = readPsd(inputBuffer, { useImageData: true });

// Modify psd.imageData or layer.imageData as needed
// psd.imageData.data is a Uint8Array/Uint16Array

// Write back without corruption
const outputBuffer = writePsdBuffer(psd);
```

**Sources:** [README.md:363-371](), [CHANGELOG.md:73-75]()

### Skipping Image Data for Metadata-Only Operations

For performance when only reading/modifying metadata:

```javascript
const psd = readPsd(buffer, {
  skipLayerImageData: true,
  skipCompositeImageData: true,
  skipThumbnail: true
});

// Modify layer names, effects, etc.
psd.children[0].name = 'Updated Name';
psd.children[0].opacity = 0.5;

// Write back (preserves original image data)
const output = writePsdBuffer(psd);
```

**Sources:** [README.md:68-70](), [README.md:363-376]()

### Deferred Layer Decompression (v30.0.0+)

For lazy loading of layer pixel data:

```javascript
import { readPsd, decodeLayerPixels } from 'ag-psd';

// Read without decompressing layer data
const psd = readPsd(buffer, { useRawData: true });

// Later, decompress specific layer on demand
decodeLayerPixels(psd.children[0], true); // true for imageData
// Now psd.children[0].imageData is available
```

**Sources:** [CHANGELOG.md:4-5](), [src/index.ts:47-49]()

---

## Common Workflows

### Workflow: Read, Modify, Write

```mermaid
graph LR
    READ["readPsd(buffer,<br/>{useImageData: true})"] --> MODIFY["Modify Psd object<br/>Change layer properties,<br/>add/remove layers"]
    MODIFY --> WRITE["writePsdBuffer(psd,<br/>{invalidateTextLayers: true})"]
    WRITE --> OUTPUT["Output Buffer"]
```

```javascript
import 'ag-psd/initialize-canvas';
import { readPsd, writePsdBuffer } from 'ag-psd';
import * as fs from 'fs';

// Read
const buffer = fs.readFileSync('input.psd');
const psd = readPsd(buffer, { useImageData: true });

// Modify
psd.children[0].name = 'Updated Layer Name';
psd.children[0].opacity = 0.8;
if (psd.children[0].text) {
  psd.children[0].text.text = 'New text content';
}

// Write
const output = writePsdBuffer(psd, {
  invalidateTextLayers: true // Required when modifying text
});
fs.writeFileSync('output.psd', output);
```

**Sources:** [README.md:359-376](), [README.md:447-459]()

### Workflow: Extract Layer Images

```javascript
import { readPsd } from 'ag-psd';
import * as fs from 'fs';

const psd = readPsd(fs.readFileSync('input.psd'));

// Extract all layer images
psd.children.forEach((layer, index) => {
  if (layer.canvas) {
    const filename = `layer-${index}-${layer.name}.png`;
    fs.writeFileSync(filename, layer.canvas.toBuffer());
  }
});
```

**Sources:** [README.md:62-78]()

### Workflow: Create PSD from Scratch

```javascript
import { createCanvas } from 'canvas';
import { writePsdBuffer } from 'ag-psd';

const layer1Canvas = createCanvas(100, 100);
const ctx1 = layer1Canvas.getContext('2d');
ctx1.fillStyle = 'red';
ctx1.fillRect(0, 0, 100, 100);

const layer2Canvas = createCanvas(100, 100);
const ctx2 = layer2Canvas.getContext('2d');
ctx2.fillStyle = 'blue';
ctx2.fillRect(0, 0, 100, 100);

const psd = {
  width: 200,
  height: 200,
  children: [
    {
      name: 'Red Layer',
      left: 0,
      top: 0,
      canvas: layer1Canvas
    },
    {
      name: 'Blue Layer',
      left: 100,
      top: 100,
      canvas: layer2Canvas
    }
  ]
};

const buffer = writePsdBuffer(psd);
fs.writeFileSync('new-document.psd', buffer);
```

**Sources:** [README.md:82-99](), [src/test/psdWriter.spec.ts:108-128]()

---

## Function Reference Summary

| Function | Input | Output | Environment |
|----------|-------|--------|-------------|
| `readPsd` | `ArrayBuffer \| Buffer \| BufferLike` | `Psd` | All |
| `writePsd` | `Psd` | `ArrayBuffer` | All |
| `writePsdUint8Array` | `Psd` | `Uint8Array` | All |
| `writePsdBuffer` | `Psd` | `Buffer` | Node.js only |
| `initializeCanvas` | `(width, height) => Canvas` | `void` | All |
| `decodeLayerPixels` | `Layer, useImageData?` | `void` | All |

**Sources:** [src/index.ts:1-50]()

---

## Next Steps

- For complete API documentation of all functions and types, see [API Reference](#4)
- For understanding the `Psd` and `Layer` data structures, see [Data Structures](#4.3)
- For working with text layers, see [Text Layers](#5.2)
- For working with layer effects, see [Layer Effects](#5.4)
- For advanced compression options, see [Compression Methods](#9.4)
- For platform-specific considerations, see [Browser and Environment Support](#11)

**Sources:** [README.md:1-493](), Table of Contents

---

