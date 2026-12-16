# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [initialize-canvas.js](initialize-canvas.js)
- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/index.ts](src/index.ts)
- [src/initializeCanvas.ts](src/initializeCanvas.ts)
- [src/jpeg.ts](src/jpeg.ts)
- [src/psd.ts](src/psd.ts)

</details>



The ag-psd library is a JavaScript/TypeScript implementation for reading and writing Adobe Photoshop Document (PSD) files in both Node.js and browser environments. It provides a complete data model for PSD document structure and supports bidirectional conversion between binary PSD format and in-memory JavaScript objects.

This page provides a high-level introduction to the library's architecture, core components, and design patterns. For specific API usage, see [API Reference](#4). For details on layer-specific features, see [Layer Processing](#5). For document-level metadata, see [Image Resources](#6).

---

## Purpose and Scope

**ag-psd** enables programmatic manipulation of PSD files without requiring Adobe Photoshop. The library handles:

- **Binary parsing and serialization** of the PSD file format
- **Hierarchical layer structures** with groups and nesting
- **Layer properties** including text, effects, masks, vector content, smart objects, and adjustments
- **Document metadata** such as thumbnails, resolution, layer comps, and timelines
- **Cross-platform execution** in browsers, Node.js, and Web Workers

The library follows the official Adobe PSD specification and extends it through reverse-engineering to support features not fully documented.

Sources: [README.md:1-10](), [package.json:1-5]()

---

## High-Level Architecture

The library follows a layered architecture with clear separation between API, I/O infrastructure, extensibility mechanisms, and data representation.

```mermaid
graph TB
    subgraph "Public API - index.ts"
        readPsd["readPsd(buffer, options)"]
        writePsd["writePsd(psd, options)"]
        writePsdBuffer["writePsdBuffer(psd, options)"]
        writePsdUint8Array["writePsdUint8Array(psd, options)"]
        initializeCanvas["initializeCanvas(factory)"]
    end
    
    subgraph "I/O Layer - psdReader.ts / psdWriter.ts"
        PsdReader["PsdReader<br/>Binary Parser"]
        PsdWriter["PsdWriter<br/>Binary Serializer"]
        createReader["createReader(buffer)"]
        createWriter["createWriter()"]
    end
    
    subgraph "Extensibility - additionalInfo.ts / imageResources.ts"
        InfoHandler["InfoHandler interface<br/>key, has, read, write"]
        infoHandlers["infoHandlers array"]
        infoHandlersMap["infoHandlersMap object"]
        addHandler["addHandler(key, has, read, write)"]
        ResourceHandler["ResourceHandler interface"]
    end
    
    subgraph "Data Model - psd.ts"
        PsdInterface["Psd interface<br/>width, height, children"]
        LayerInterface["Layer interface<br/>name, bounds, canvas"]
        LayerAdditionalInfo["LayerAdditionalInfo<br/>text, effects, mask, vectorFill"]
    end
    
    subgraph "Support Systems"
        helpers["helpers.ts<br/>compression, color, canvas"]
        descriptor["descriptor.ts<br/>Photoshop descriptor serialization"]
        engineData["engineData.ts<br/>text engine parser"]
        jpeg["jpeg.ts<br/>JPEG decoder"]
    end
    
    readPsd --> createReader
    writePsd --> createWriter
    writePsdBuffer --> createWriter
    writePsdUint8Array --> createWriter
    
    createReader --> PsdReader
    createWriter --> PsdWriter
    
    PsdReader --> InfoHandler
    PsdWriter --> InfoHandler
    PsdReader --> ResourceHandler
    PsdWriter --> ResourceHandler
    
    PsdReader --> PsdInterface
    PsdWriter --> PsdInterface
    
    InfoHandler --> addHandler
    addHandler --> infoHandlers
    addHandler --> infoHandlersMap
    
    PsdInterface --> LayerInterface
    LayerInterface --> LayerAdditionalInfo
    
    PsdReader --> helpers
    PsdWriter --> helpers
    InfoHandler --> descriptor
    InfoHandler --> engineData
    PsdReader --> jpeg
```

**Key Design Principles:**

1. **Handler-based extensibility**: Layer properties and document resources use a plugin-like handler system ([additionalInfo.ts:22-27](), [additionalInfo.ts:33-37]())
2. **Shared data model**: Both `Psd` and `Layer` extend `LayerAdditionalInfo`, enabling property composition ([psd.ts:1218-1231]())
3. **Platform abstraction**: Canvas creation is injected via `initializeCanvas()` to support different environments ([src/index.ts:8]())
4. **Bidirectional fidelity**: Files can be read, modified, and written back without data loss

Sources: [src/index.ts:1-50](), [src/additionalInfo.ts:1-41](), [src/psd.ts:1218-1231]()

---

## Core Components

### Entry Points and APIs

The library exposes five primary functions from [src/index.ts]():

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `readPsd(buffer, options?)` | `Psd` | Parse PSD from ArrayBuffer/Buffer |
| `writePsd(psd, options?)` | `ArrayBuffer` | Serialize to ArrayBuffer |
| `writePsdBuffer(psd, options?)` | `Buffer` | Serialize to Node.js Buffer |
| `writePsdUint8Array(psd, options?)` | `Uint8Array` | Memory-efficient serialization |
| `initializeCanvas(factory)` | `void` | Configure canvas implementation |

```mermaid
graph LR
    Buffer["ArrayBuffer /<br/>Node.js Buffer /<br/>TypedArray"] --> readPsd
    readPsd["readPsd(buffer, options)"] --> Psd["Psd object"]
    
    Psd2["Psd object"] --> writePsd["writePsd(psd, options)"]
    writePsd --> ArrayBuffer["ArrayBuffer"]
    
    Psd3["Psd object"] --> writePsdBuffer["writePsdBuffer(psd, options)"]
    writePsdBuffer --> NodeBuffer["Node.js Buffer"]
    
    Psd4["Psd object"] --> writePsdUint8Array["writePsdUint8Array(psd, options)"]
    writePsdUint8Array --> Uint8Array["Uint8Array"]
```

Sources: [src/index.ts:20-45]()

### Binary I/O Infrastructure

**PsdReader** and **PsdWriter** provide low-level binary operations:

- **PsdReader** ([psdReader.ts]()): Sequential byte reading with typed methods (`readUint32`, `readFloat64`, `readUnicodeString`, etc.)
- **PsdWriter** ([psdWriter.ts]()): Sequential byte writing with buffer management (`writeUint32`, `writeFloat64`, `writeUnicodeString`, etc.)

These classes handle:
- Endianness (big-endian for PSD format)
- String encoding (Unicode, Pascal strings, ASCII)
- Section length tracking
- Compressed data (via helpers)

Sources: [src/additionalInfo.ts:5-6]()

### Data Model Hierarchy

The `Psd` and `Layer` interfaces form the document structure:

```mermaid
graph TB
    Psd["Psd interface<br/>(psd.ts:1218-1231)"] --> PsdProps["width: number<br/>height: number<br/>channels: number<br/>bitsPerChannel: number<br/>colorMode: ColorMode"]
    Psd --> PsdChildren["children?: Layer[]"]
    Psd --> PsdExtends["extends LayerAdditionalInfo"]
    
    Layer["Layer interface<br/>(psd.ts:1233-1270)"] --> LayerBasic["name?: string<br/>opacity?: number<br/>blendMode?: BlendMode<br/>hidden?: boolean"]
    Layer --> LayerBounds["top?: number<br/>left?: number<br/>bottom?: number<br/>right?: number"]
    Layer --> LayerExtends["extends LayerAdditionalInfo"]
    Layer --> LayerChildren["children?: Layer[]"]
    
    LayerAdditionalInfo["LayerAdditionalInfo<br/>(psd.ts:1273-1379)"] --> LAIProps["text?: LayerTextData<br/>effects?: LayerEffectsInfo<br/>mask?: LayerMaskData<br/>vectorMask?: LayerVectorMask<br/>vectorFill?: VectorContent<br/>vectorStroke?: VectorStroke<br/>adjustment?: AdjustmentLayer<br/>placedLayer?: PlacedLayer"]
    
    PsdExtends -.-> LayerAdditionalInfo
    LayerExtends -.-> LayerAdditionalInfo
```

**Key characteristics:**

- **Composition over inheritance**: Properties are optional, layers are polymorphic by presence of fields
- **Recursive structure**: `Layer.children` enables arbitrary nesting depth
- **Shared properties**: Both documents and layers can have effects, masks, text, etc.

Sources: [src/psd.ts:1218-1379]()

### Handler Registration System

The handler architecture enables support for 60+ layer properties and 30+ document resources without tightly coupling parsing logic:

```mermaid
graph LR
    subgraph "Registration - additionalInfo.ts:33-41"
        addHandler["addHandler(key, has, read, write)"]
    end
    
    subgraph "Storage"
        infoHandlers["infoHandlers: InfoHandler[]<br/>(additionalInfo.ts:30)"]
        infoHandlersMap["infoHandlersMap: {'{'}[key: string]: InfoHandler{'}'}<br/>(additionalInfo.ts:31)"]
    end
    
    subgraph "Handler Interface - additionalInfo.ts:22-27"
        HandlerDef["InfoHandler {<br/>  key: string<br/>  has: (target) => boolean<br/>  read: (reader, target, ...) => void<br/>  write: (writer, target, ...) => void<br/>}"]
    end
    
    subgraph "Example Handlers"
        TySh["TySh - Text Layer<br/>(additionalInfo.ts:57-150)"]
        vmsk["vmsk - Vector Mask<br/>(additionalInfo.ts:289-354)"]
        lmfx["lmfx - Effects<br/>(additionalInfo.ts:521-543)"]
        SoCo["SoCo - Solid Color Fill<br/>(additionalInfo.ts:154-166)"]
    end
    
    addHandler --> infoHandlers
    addHandler --> infoHandlersMap
    HandlerDef --> addHandler
    
    TySh -.-> addHandler
    vmsk -.-> addHandler
    lmfx -.-> addHandler
    SoCo -.-> addHandler
```

**Handler execution flow:**

1. **Writing**: Iterate `infoHandlers` array, call `has()` to check presence, call `write()` if present
2. **Reading**: Look up handler in `infoHandlersMap` by key, call `read()` to populate target object

Sources: [src/additionalInfo.ts:22-41](), [src/additionalInfo.ts:57-150](), [src/additionalInfo.ts:289-354](), [src/additionalInfo.ts:521-543]()

---

## Read/Write Pipeline

### Reading Pipeline

```mermaid
graph TB
    File["PSD File<br/>(ArrayBuffer)"] --> createReader["createReader(buffer)<br/>(psdReader.ts)"]
    createReader --> ReaderInst["PsdReader instance"]
    
    ReaderInst --> Header["Read Header<br/>Signature: '8BPS'<br/>Version: 1 or 2<br/>Dimensions, Color Mode"]
    Header --> ColorMode["Read Color Mode Data<br/>Palette for Indexed mode"]
    ColorMode --> ImageRes["Read Image Resources<br/>Loop resourceHandlers<br/>Thumbnail, Resolution, etc."]
    ImageRes --> LayerInfo["Read Layer & Mask Info<br/>Layer Records<br/>Layer Channels<br/>Loop infoHandlers"]
    LayerInfo --> Composite["Read Composite Image<br/>Compressed pixel data"]
    Composite --> PsdObj["Psd object<br/>with children array"]
```

**Key reading operations:**

- **Header validation**: Check `8BPS` signature and version (1=PSD, 2=PSB) ([psdReader.ts]())
- **Section parsing**: Each major section has a length prefix for skipping unknown data
- **Handler dispatch**: Use `infoHandlersMap[key]` for O(1) lookup during layer info parsing
- **Hierarchical reconstruction**: Convert flat layer array with section dividers into nested tree

Sources: [src/index.ts:20-25]()

### Writing Pipeline

```mermaid
graph TB
    PsdObj["Psd object"] --> createWriter["createWriter()<br/>(psdWriter.ts)"]
    createWriter --> WriterInst["PsdWriter instance"]
    
    WriterInst --> WHeader["Write Header<br/>Signature, Version, Dimensions"]
    WHeader --> WColorMode["Write Color Mode Data"]
    WColorMode --> WImageRes["Write Image Resources<br/>Loop resourceHandlers"]
    WImageRes --> WLayerInfo["Write Layer & Mask Info<br/>Flatten children tree<br/>Loop infoHandlers<br/>Compress channels"]
    WLayerInfo --> WComposite["Write Composite Image<br/>Compress pixel data"]
    WComposite --> GetBuffer["getWriterBuffer() /<br/>getWriterBufferNoCopy()"]
    GetBuffer --> Output["ArrayBuffer /<br/>Uint8Array /<br/>Buffer"]
```

**Key writing operations:**

- **Tree flattening**: Recursively traverse `children` arrays to create flat layer list with section dividers
- **Handler iteration**: Loop through `infoHandlers` array, check `has()`, write if present
- **Layer ID assignment**: Generate unique IDs and track in `options.layerIds` set ([additionalInfo.ts:595-601]())
- **Buffer finalization**: Copy or transfer internal buffer to output format

Sources: [src/index.ts:27-45]()

---

## Key Capabilities

### Supported Features

| Category | Examples | Handler Keys |
|----------|----------|--------------|
| **Text Layers** | Font, size, color, style runs, warp | `TySh` |
| **Layer Effects** | Drop shadow, glow, bevel, stroke, overlays | `lmfx`, `lfx2`, `lrFX` |
| **Vector Content** | Shapes, fills, strokes, paths | `SoCo`, `GdFl`, `PtFl`, `vscg`, `vstk`, `vmsk`, `vogk` |
| **Adjustments** | Brightness, curves, levels, hue/saturation | `brit`, `curv`, `levl`, `hue2`, `blnc`, etc. |
| **Smart Objects** | Embedded/linked files, filters, transforms | `PlLd`, `SoLd`, `lnk2`, `lnkE` |
| **Masks** | Layer masks, vector masks, clipping masks | `lmsk`, `vmsk` |
| **Metadata** | Thumbnails, resolution, layer comps, timeline | Resource handlers (1036, 1005, 1065, 1075, etc.) |

Sources: [src/additionalInfo.ts:57-1050](), [README.md:11-27]()

### Platform Support

**Environments:**

- **Node.js**: Requires [node-canvas](https://github.com/Automattic/node-canvas) for image data ([README.md:59-64](), [src/initializeCanvas.ts:1-4]())
- **Browser**: Uses native `HTMLCanvasElement` ([README.md:102-120]())
- **Web Worker**: Uses `OffscreenCanvas` ([README.md:154-206]())

**Canvas initialization:**

```typescript
// Node.js
import { createCanvas } from 'canvas';
import { initializeCanvas } from 'ag-psd';
initializeCanvas(createCanvas as any);

// Web Worker
const createCanvas = (width, height) => new OffscreenCanvas(width, height);
initializeCanvas(createCanvas);
```

Sources: [README.md:59-64](), [README.md:154-220](), [src/index.ts:8](), [initialize-canvas.js:1-2]()

### Compression Methods

The library supports three compression methods via [src/helpers.ts]():

1. **Raw (0)**: Uncompressed pixel data
2. **RLE (1)**: Run-length encoding (most common in PSD files)
3. **ZIP (2/3)**: Zlib compression with or without prediction

Compression is applied per-channel and controlled by document settings.

Sources: [README.md:11-18]()

---

## Limitations and Constraints

**Unsupported features:**

- Color modes: Indexed, CMYK, Multichannel, Duotone, LAB (read-only conversion to RGB)
- Bit depths: 16-bit and 32-bit per channel
- File formats: Large Document Format (PSB) has limited support
- Layer types: Pattern overlays (Patt section not implemented)
- Text: Predefined paragraph/character styles, vertical orientation may corrupt files
- Filters: Not all smart object filters are supported

**Data integrity:**

- Composite image and thumbnails are **not automatically regenerated** when layers change
- Text layer bitmap data is **not redrawn** when text properties are modified (requires `invalidateTextLayers` option)
- The library does **not render** layer effects, blending modes, or vector content to pixels

When modifying files, use `useImageData: true` in `ReadOptions` to avoid canvas alpha pre-multiplication corruption.

Sources: [README.md:10-27](), [README.md:359-378](), [README.md:445-468]()

---

## Next Steps

- **Basic usage**: See [Getting Started](#2) for installation and simple examples
- **API details**: See [API Reference](#4) for complete function signatures and options
- **Layer processing**: See [Layer Processing](#5) for text, effects, vectors, adjustments, and smart objects
- **Document metadata**: See [Image Resources](#6) for thumbnails, resolution, and layer comps
- **Advanced topics**: See [Advanced Features](#9) for PSB format, color handling, and compression

Sources: [README.md:1-493]()

---

# Page: Getting Started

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)
- [src/psdReader.ts](src/psdReader.ts)

</details>



This page explains the fundamental architectural concepts of ag-psd: the **data model** (how PSD documents are represented as objects), the **handler architecture** (how the library extends to support 90+ different property types), and the **read/write pipeline** (how binary data flows through the system during parsing and serialization).

For specific API usage patterns, see [Getting Started](#2). For detailed interface documentation, see [API Reference](#4). For information about specific layer types (text, vector, effects, etc.), see [Layer Processing](#5).

---

## Data Model

The ag-psd data model represents Photoshop documents as hierarchical JavaScript objects. At the root is the `Psd` interface, which contains layers in a tree structure. Both documents and layers can have extended properties through a shared composition pattern.

### Core Interfaces

The data model consists of three primary interfaces:

| Interface | Purpose | Key Properties |
|-----------|---------|----------------|
| `Psd` | Document root | `width`, `height`, `colorMode`, `bitsPerChannel`, `children`, `imageResources` |
| `Layer` | Individual layer or group | `top`, `left`, `bottom`, `right`, `blendMode`, `opacity`, `children`, `canvas`/`imageData` |
| `LayerAdditionalInfo` | Shared property bag | `text`, `effects`, `vectorFill`, `vectorStroke`, `mask`, `vectorMask`, `adjustment`, `placedLayer`, etc. |

**Sources:** [src/psd.ts:1781-1806](), [src/psd.ts:1760-1779](), [src/psd.ts:1359-1515]()

### Composition Pattern

Both `Psd` and `Layer` extend `LayerAdditionalInfo`, enabling them to share properties. This design allows document-level properties (e.g., artboards can have effects) and layer-level properties to use the same interfaces.

#### Interface Composition Diagram

```mermaid
graph TB
    subgraph "Base Interfaces"
        LAI["LayerAdditionalInfo"]
        LAI_PROPS["name: string<br/>id: number<br/>effects: LayerEffectsInfo<br/>text: LayerTextData<br/>vectorFill: VectorContent<br/>vectorStroke: object<br/>vectorMask: LayerVectorMask<br/>mask: LayerMaskData<br/>adjustment: AdjustmentLayer<br/>placedLayer: PlacedLayer<br/>sectionDivider: object<br/>...60+ properties"]
        LAI --> LAI_PROPS
    end
    
    subgraph "Document Root"
        PSD["Psd extends<br/>LayerAdditionalInfo"]
        PSD_PROPS["width: number<br/>height: number<br/>colorMode: ColorMode<br/>bitsPerChannel: number<br/>children: Layer[]<br/>imageResources: ImageResources<br/>linkedFiles: LinkedFile[]<br/>canvas/imageData"]
        PSD --> PSD_PROPS
    end
    
    subgraph "Layer Node"
        LAYER["Layer extends<br/>LayerAdditionalInfo"]
        LAYER_PROPS["top/left/bottom/right: number<br/>blendMode: BlendMode<br/>opacity: number<br/>hidden: boolean<br/>clipping: boolean<br/>children: Layer[]<br/>canvas/imageData/rawData"]
        LAYER --> LAYER_PROPS
    end
    
    LAI -.extends.-> PSD
    LAI -.extends.-> LAYER
```

**Sources:** [src/psd.ts:1781-1806](), [src/psd.ts:1760-1779](), [src/psd.ts:1359-1515]()

### Polymorphic Layer Types

Layers are polymorphic through optional properties. A layer's type is determined by which properties are present:

- **Text Layer**: has `text` property of type `LayerTextData`
- **Adjustment Layer**: has `adjustment` property (union of 16 adjustment types)
- **Smart Object**: has `placedLayer` property of type `PlacedLayer`
- **Vector Shape**: has `vectorFill` or `vectorStroke` properties
- **Group Layer**: has `children` array and `sectionDivider` property

A single layer can have multiple capabilities simultaneously (e.g., a text layer with effects, masks, and vector strokes).

**Sources:** [src/psd.ts:1760-1779](), [src/psd.ts:425-459](), [src/psd.ts:1251-1255]()

### Hierarchical Structure

Layers are organized in a tree structure using the `children` array. Groups are represented as layers with `children` and `sectionDivider.type` set to `OpenFolder` or `ClosedFolder`.

#### Layer Tree Construction

```mermaid
graph LR
    subgraph "Flat Array (File Format)"
        F1["Layer 1"]
        F2["Layer 2"]
        F3["Group Start"]
        F4["Layer 3"]
        F5["Layer 4"]
        F6["Group End"]
    end
    
    subgraph "Tree Structure (Memory)"
        ROOT["Psd"]
        ROOT --> L1["Layer 1"]
        ROOT --> L2["Layer 2"]
        ROOT --> GROUP["Group<br/>(Layer with children)"]
        GROUP --> L3["Layer 3"]
        GROUP --> L4["Layer 4"]
    end
    
    F1 -.parse.-> L1
    F2 -.parse.-> L2
    F3 -.parse.-> GROUP
    F4 -.parse.-> L3
    F5 -.parse.-> L4
    F6 -.parse.-> GROUP
```

**Sources:** [src/psdReader.ts:340-393]()

---

## Handler Architecture

The handler architecture is ag-psd's core extensibility mechanism. Two parallel systems exist: **InfoHandlers** for layer properties and **ResourceHandlers** for document metadata. Both use the same plugin-like pattern.

### Handler Interface Pattern

All handlers implement a common interface with four methods:

```mermaid
graph TB
    subgraph "Handler Interface"
        IFACE["InfoHandler / ResourceHandler"]
        KEY["key: string | number<br/>(unique identifier)"]
        HAS["has: (target) => boolean<br/>(check if property exists)"]
        READ["read: (reader, target, ...) => void<br/>(parse binary → object)"]
        WRITE["write: (writer, target, ...) => void<br/>(serialize object → binary)"]
    end
    
    IFACE --> KEY
    IFACE --> HAS
    IFACE --> READ
    IFACE --> WRITE
```

**Sources:** [src/additionalInfo.ts:22-27]()

### InfoHandler System (Layer Properties)

InfoHandlers parse and write layer-level properties stored in the PSD's "Additional Layer Information" section. Each handler is identified by a 4-character key.

#### InfoHandler Registration

```mermaid
graph LR
    subgraph "Registration"
        ADD["addHandler(key, has, read, write)"]
        ALIAS["addHandlerAlias(key, target)"]
    end
    
    subgraph "Storage"
        ARR["infoHandlers: InfoHandler[]<br/>(for iteration during write)"]
        MAP["infoHandlersMap: Record&lt;string, InfoHandler&gt;<br/>(for O(1) lookup during read)"]
    end
    
    ADD --> ARR
    ADD --> MAP
    ALIAS --> MAP
```

**Sources:** [src/additionalInfo.ts:30-41]()

#### Key InfoHandlers and Their Keys

| Handler Key | Property | Layer Type | Description |
|-------------|----------|------------|-------------|
| `TySh` | `text` | Text Layer | Text data, styles, warp, transform |
| `lmfx` | `effects` | Any | Multiple layer effects (modern format) |
| `lrFX` | `effects` | Any | Single layer effects (legacy format) |
| `vmsk`/`vsms` | `vectorMask` | Vector/Shape | Vector mask paths |
| `SoCo` | `vectorFill` | Solid Color Fill | Solid color vector fill |
| `GdFl` | `vectorFill` | Gradient Fill | Gradient vector fill |
| `PtFl` | `vectorFill` | Pattern Fill | Pattern vector fill |
| `vstk` | `vectorStroke` | Vector Stroke | Vector stroke properties |
| `vogk` | `vectorOrigination` | Vector Shape | Vector shape origin data |
| `PlLd`/`SoLd` | `placedLayer` | Smart Object | Placed/smart object data |
| `luni` | `name` | Any | Unicode layer name |
| `lyid` | `id` | Any | Layer ID |
| `lsct`/`lsdk` | `sectionDivider` | Group | Section divider (group boundaries) |
| `brit`/`levl`/`curv`... | `adjustment` | Adjustment | 16 adjustment layer types |

The library includes 60+ info handlers. See the `addHandler()` calls in [src/additionalInfo.ts]() for the complete list.

**Sources:** [src/additionalInfo.ts:57-150](), [src/additionalInfo.ts:154-211](), [src/additionalInfo.ts:289-354](), [src/additionalInfo.ts:1270-1349]()

### ResourceHandler System (Document Metadata)

ResourceHandlers parse and write document-level metadata stored in the "Image Resources" section. Each handler is identified by a numeric ID.

#### Key ResourceHandlers and Their IDs

| Resource ID | Property | Description |
|-------------|----------|-------------|
| 1005 | `resolutionInfo` | Document resolution (DPI) |
| 1032 | `gridAndGuidesInformation` | Grid and guide positions |
| 1036 | `thumbnail` | Document thumbnail image |
| 1060 | `xmpMetadata` | XMP metadata string |
| 1065 | `layerComps` | Layer comp definitions |
| 1075 | `timelineInformation` | Timeline/animation data |
| 4000+ | `animations` | Frame animation data |
| 1082 | `printInformation` | Print settings |

The library includes 30+ resource handlers defined in `src/imageResources.ts`.

**Sources:** See `addHandler()` calls in [src/imageResources.ts]()

### Shared Infrastructure

Both handler systems rely on shared serialization infrastructure:

- **Descriptor System**: `readVersionAndDescriptor()` and `writeVersionAndDescriptor()` handle Photoshop's complex descriptor format used by most modern handlers
- **Effect Parsers**: `parseEffects()` and `serializeEffects()` for layer effects
- **Vector Parsers**: `parseVectorContent()` and `serializeVectorContent()` for vector shapes
- **Track Parsers**: `parseTrackList()` and `serializeTrackList()` for timeline data

**Sources:** [src/descriptor.ts](), [src/additionalInfo.ts:1-11]()

---

## Read/Write Pipeline

The read/write pipeline processes PSD files sequentially, following the binary format specification. Reading parses binary data into objects; writing serializes objects back to binary.

### Read Pipeline

The read pipeline processes four main sections in strict order:

#### Read Pipeline Flow

```mermaid
graph TB
    START["readPsd(reader, options)"]
    
    subgraph "1. Header Section"
        HDR_READ["Read Header<br/>readUint16/readUint32"]
        HDR_VALIDATE["Validate signature '8BPS'<br/>version (1=PSD, 2=PSB)<br/>dimensions, channels"]
        HDR_CREATE["Create Psd object<br/>{width, height, colorMode...}"]
    end
    
    subgraph "2. Color Mode Data"
        CMD_READ["readSection(reader, 1, ...)"]
        CMD_PALETTE["Read palette for Indexed mode<br/>(256 RGB colors)"]
    end
    
    subgraph "3. Image Resources"
        RES_READ["readSection(reader, 1, ...)"]
        RES_LOOP["Loop: read resource blocks"]
        RES_ID["Read resource ID"]
        RES_HANDLER["Lookup in resourceHandlersMap"]
        RES_EXEC["Execute handler.read()"]
    end
    
    subgraph "4. Layer and Mask Info"
        LMI_READ["readSection(reader, 1, ...)"]
        LMI_LAYERS["readLayerInfo(reader, psd, ...)"]
        LMI_RECORDS["Read layer records<br/>(bounds, channels, blend mode)"]
        LMI_PIXELS["Read layer pixel data<br/>(compressed channel data)"]
        LMI_TREE["Construct layer tree<br/>(flatten to hierarchy)"]
        LMI_ADDL["Read additional layer info<br/>(loop infoHandlers)"]
    end
    
    subgraph "5. Composite Image"
        IMG_READ["readImageData(reader, psd)"]
        IMG_DECOMPRESS["Decompress pixel data<br/>(RLE/ZIP)"]
        IMG_CONVERT["Convert color mode<br/>(CMYK/Indexed → RGB)"]
    end
    
    START --> HDR_READ
    HDR_READ --> HDR_VALIDATE
    HDR_VALIDATE --> HDR_CREATE
    HDR_CREATE --> CMD_READ
    CMD_READ --> CMD_PALETTE
    CMD_PALETTE --> RES_READ
    RES_READ --> RES_LOOP
    RES_LOOP --> RES_ID
    RES_ID --> RES_HANDLER
    RES_HANDLER --> RES_EXEC
    RES_EXEC --> LMI_READ
    LMI_READ --> LMI_LAYERS
    LMI_LAYERS --> LMI_RECORDS
    LMI_RECORDS --> LMI_PIXELS
    LMI_PIXELS --> LMI_TREE
    LMI_TREE --> LMI_ADDL
    LMI_ADDL --> IMG_READ
    IMG_READ --> IMG_DECOMPRESS
    IMG_DECOMPRESS --> IMG_CONVERT
```

**Sources:** [src/psdReader.ts:213-338]()

### PsdReader Binary Parsing

The `PsdReader` interface wraps a `DataView` and provides methods for reading typed data:

```mermaid
graph LR
    subgraph "PsdReader Interface"
        READER["PsdReader"]
        VIEW["view: DataView<br/>(binary buffer)"]
        OFFSET["offset: number<br/>(current position)"]
        LARGE["large: boolean<br/>(PSB mode)"]
    end
    
    subgraph "Read Methods"
        U8["readUint8()"]
        U16["readUint16()"]
        U32["readUint32()"]
        F32["readFloat32()"]
        F64["readFloat64()"]
        BYTES["readBytes(length)"]
        STR["readUnicodeString()"]
        SIG["readSignature()"]
        SECTION["readSection(round, func)"]
    end
    
    READER --> VIEW
    READER --> OFFSET
    READER --> LARGE
    READER --> U8
    READER --> U16
    READER --> U32
    READER --> F32
    READER --> F64
    READER --> BYTES
    READER --> STR
    READER --> SIG
    READER --> SECTION
```

**Sources:** [src/psdReader.ts:25-31](), [src/psdReader.ts:33-36](), [src/psdReader.ts:43-207]()

### Write Pipeline

The write pipeline reverses the read process, generating binary data from objects:

#### Write Pipeline Flow

```mermaid
graph TB
    START["writePsd(writer, psd, options)"]
    
    subgraph "1. Header Section"
        HDR_WRITE["Write signature '8BPS'<br/>writeSignature(writer, '8BPS')"]
        HDR_VERSION["Write version<br/>(1 for PSD, 2 for PSB)"]
        HDR_DIMS["Write dimensions, channels,<br/>bitsPerChannel, colorMode"]
    end
    
    subgraph "2. Color Mode Data"
        CMD_WRITE["writeSection(writer, 1, ...)"]
        CMD_PALETTE["Write palette if Indexed<br/>(256 RGB colors)"]
    end
    
    subgraph "3. Image Resources"
        RES_WRITE["writeSection(writer, 1, ...)"]
        RES_LOOP["Loop: resourceHandlers array"]
        RES_CHECK["Check handler.has(psd)"]
        RES_ID["Write resource ID"]
        RES_EXEC["Execute handler.write()"]
    end
    
    subgraph "4. Layer and Mask Info"
        LMI_WRITE["writeSection(writer, 1, ...)"]
        LMI_FLATTEN["Flatten layer tree<br/>(addChildren())"]
        LMI_RECORDS["Write layer records<br/>(bounds, blend modes)"]
        LMI_PIXELS["Write layer pixel data<br/>(compress channels)"]
        LMI_ADDL["Write additional layer info<br/>(loop infoHandlers)"]
    end
    
    subgraph "5. Composite Image"
        IMG_WRITE["Write compression mode"]
        IMG_COMPRESS["Compress pixel data<br/>(RLE/ZIP)"]
        IMG_WRITE_DATA["Write compressed channels"]
    end
    
    START --> HDR_WRITE
    HDR_WRITE --> HDR_VERSION
    HDR_VERSION --> HDR_DIMS
    HDR_DIMS --> CMD_WRITE
    CMD_WRITE --> CMD_PALETTE
    CMD_PALETTE --> RES_WRITE
    RES_WRITE --> RES_LOOP
    RES_LOOP --> RES_CHECK
    RES_CHECK --> RES_ID
    RES_ID --> RES_EXEC
    RES_EXEC --> LMI_WRITE
    LMI_WRITE --> LMI_FLATTEN
    LMI_FLATTEN --> LMI_RECORDS
    LMI_RECORDS --> LMI_PIXELS
    LMI_PIXELS --> LMI_ADDL
    LMI_ADDL --> IMG_WRITE
    IMG_WRITE --> IMG_COMPRESS
    IMG_COMPRESS --> IMG_WRITE_DATA
```

**Sources:** See `writePsd()` in [src/psdWriter.ts]()

### PsdWriter Binary Serialization

The `PsdWriter` interface builds a binary buffer using growable chunks:

```mermaid
graph LR
    subgraph "PsdWriter Interface"
        WRITER["PsdWriter"]
        BUFFERS["buffers: Uint8Array[]<br/>(data chunks)"]
        OFFSET["offset: number<br/>(bytes written)"]
    end
    
    subgraph "Write Methods"
        U8["writeUint8(value)"]
        U16["writeUint16(value)"]
        U32["writeUint32(value)"]
        F32["writeFloat32(value)"]
        F64["writeFloat64(value)"]
        BYTES["writeBytes(data)"]
        STR["writeUnicodeString(text)"]
        SIG["writeSignature(sig)"]
        SECTION["writeSection(round, func)"]
    end
    
    subgraph "Finalization"
        GETBUF["getWriterBuffer()<br/>(copy to ArrayBuffer)"]
        GETNOCOPY["getWriterBufferNoCopy()<br/>(return Uint8Array)"]
    end
    
    WRITER --> BUFFERS
    WRITER --> OFFSET
    WRITER --> U8
    WRITER --> U16
    WRITER --> U32
    WRITER --> F32
    WRITER --> F64
    WRITER --> BYTES
    WRITER --> STR
    WRITER --> SIG
    WRITER --> SECTION
    WRITER --> GETBUF
    WRITER --> GETNOCOPY
```

**Sources:** See `PsdWriter` interface and methods in [src/psdWriter.ts]()

### Handler Execution During Pipeline

Handlers are called at specific points in the pipeline:

1. **Reading**: When encountering an additional info block or image resource, the pipeline looks up the handler by key/ID in the handler map and calls `handler.read()`
2. **Writing**: The pipeline iterates through all registered handlers, checks `handler.has()`, and calls `handler.write()` for properties that exist

This design keeps core I/O logic separate from property-specific parsing logic.

**Sources:** [src/psdReader.ts:749-775](), [src/additionalInfo.ts:33-37]()

### Section-Based Binary Format

Both readers and writers use `readSection()` / `writeSection()` to handle length-prefixed sections:

- Section starts with 4-byte (or 8-byte for PSB) length field
- Function reads/writes content within the section
- Section boundary is enforced (error if exceeded)
- Alignment padding is added as needed (to 2-byte or 4-byte boundaries)

**Sources:** [src/psdReader.ts:1146-1177](), see `writeSection()` in [src/psdWriter.ts]()

---

## Key Concepts Summary

| Concept | Purpose | Implementation |
|---------|---------|----------------|
| **Psd/Layer/LayerAdditionalInfo** | Data model with shared properties | Composition pattern, polymorphic layers |
| **InfoHandler** | Extensible layer property parsing | 60+ handlers registered in `infoHandlersMap` |
| **ResourceHandler** | Extensible document metadata parsing | 30+ handlers registered in `resourceHandlersMap` |
| **PsdReader** | Binary parsing | DataView wrapper with typed read methods |
| **PsdWriter** | Binary serialization | Growable buffer with typed write methods |
| **Sequential Pipeline** | PSD format compliance | Read/write four sections in strict order |

**Sources:** [src/psd.ts](), [src/additionalInfo.ts](), [src/imageResources.ts](), [src/psdReader.ts](), [src/psdWriter.ts]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)

</details>



This document provides a complete reference for all public APIs and configuration options available in the ag-psd library. It covers the core functions for reading and writing PSD files, configuration options, and environment setup requirements.

For detailed information about specific aspects of the API:
- Reading PSD files in detail, see [Reading PSD Files](#4.1)
- Writing PSD files in detail, see [Writing PSD Files](#4.2)  
- Complete data structure definitions, see [Data Structures](#4.3)
- Advanced layer processing features, see [Layer Processing](#5)

## Core API Overview

The ag-psd library provides a simple, unified API for PSD file manipulation with both synchronous and asynchronous capabilities across different JavaScript environments.

### Main API Functions

```mermaid
graph TB
    subgraph "Main Export Functions"
        readPsd["readPsd()"]
        writePsd["writePsd()"]  
        writePsdUint8Array["writePsdUint8Array()"]
        writePsdBuffer["writePsdBuffer()"]
    end
    
    subgraph "Internal Systems"
        PsdReader["PsdReader"]
        PsdWriter["PsdWriter"]
        createReader["createReader()"]
        createWriter["createWriter()"]
    end
    
    subgraph "Helper Functions"
        byteArrayToBase64["byteArrayToBase64()"]
        initializeCanvas["initializeCanvas()"]
    end
    
    subgraph "Data Types"
        Psd["Psd interface"]
        ReadOptions["ReadOptions interface"]
        WriteOptions["WriteOptions interface"]
        BufferLike["BufferLike interface"]
    end
    
    readPsd --> createReader
    readPsd --> PsdReader
    readPsd --> Psd
    
    writePsd --> createWriter
    writePsd --> PsdWriter
    writePsdUint8Array --> createWriter
    writePsdBuffer --> createWriter
    
    readPsd -.-> ReadOptions
    writePsd -.-> WriteOptions
    writePsdUint8Array -.-> WriteOptions
    writePsdBuffer -.-> WriteOptions
    
    readPsd -.-> BufferLike
```

Sources: [src/index.ts:1-46]()

## Primary Functions

### readPsd()

Reads a PSD file from binary data and returns a structured `Psd` object.

**Signature:**
```typescript
readPsd(buffer: ArrayBuffer | BufferLike, options?: ReadOptions): Psd
```

**Parameters:**
- `buffer`: The PSD file data as `ArrayBuffer` or `BufferLike` object
- `options`: Optional reading configuration (see [Reading PSD Files](#4.1))

**Returns:** A `Psd` object containing all parsed PSD data

**Implementation:** Creates a `PsdReader` internally and delegates to `readPsdInternal()`

Sources: [src/index.ts:20-25]()

### writePsd()

Writes a `Psd` object to binary PSD format as an `ArrayBuffer`.

**Signature:**
```typescript
writePsd(psd: Psd, options?: WriteOptions): ArrayBuffer
```

**Parameters:**
- `psd`: The PSD data structure to write
- `options`: Optional writing configuration (see [Writing PSD Files](#4.2))

**Returns:** `ArrayBuffer` containing the binary PSD data

Sources: [src/index.ts:27-31]()

### writePsdUint8Array()

Writes a `Psd` object to binary PSD format as a `Uint8Array` without additional memory allocation.

**Signature:**
```typescript
writePsdUint8Array(psd: Psd, options?: WriteOptions): Uint8Array
```

**Parameters:**
- `psd`: The PSD data structure to write  
- `options`: Optional writing configuration

**Returns:** `Uint8Array` containing the binary PSD data

**Note:** This function avoids double memory allocation compared to `writePsd()`

Sources: [src/index.ts:33-37]()

### writePsdBuffer()

Writes a `Psd` object to binary PSD format as a Node.js `Buffer`.

**Signature:**
```typescript
writePsdBuffer(psd: Psd, options?: WriteOptions): Buffer
```

**Parameters:**
- `psd`: The PSD data structure to write
- `options`: Optional writing configuration  

**Returns:** Node.js `Buffer` containing the binary PSD data

**Throws:** Error if `Buffer` is not supported on the current platform

Sources: [src/index.ts:39-45]()

## Environment Configuration

### Canvas Initialization

The library requires canvas initialization to handle image data processing. The setup varies by environment:

```mermaid
graph LR
    subgraph "Environment Setup"
        NodeJS["Node.js Environment"]
        Browser["Browser Environment"]  
        WebWorker["Web Worker Environment"]
    end
    
    subgraph "Canvas Providers"
        nodeCanvas["node-canvas"]
        htmlCanvas["HTMLCanvasElement"]
        offscreenCanvas["OffscreenCanvas"]
    end
    
    subgraph "Initialization Methods"
        autoInit["'ag-psd/initialize-canvas'"]
        manualInit["initializeCanvas()"]
        initializeCanvasModule["src/initializeCanvas.ts"]
    end
    
    NodeJS --> nodeCanvas
    Browser --> htmlCanvas
    WebWorker --> offscreenCanvas
    
    NodeJS --> autoInit
    Browser --> manualInit
    WebWorker --> manualInit
    
    autoInit --> initializeCanvasModule
    manualInit --> initializeCanvasModule
```

Sources: [src/initializeCanvas.ts:1-26](), [initialize-canvas.js:1-2]()

#### Automatic Node.js Setup

For Node.js environments, import the automatic canvas initializer:

```typescript
import 'ag-psd/initialize-canvas';
import { readPsd } from 'ag-psd';
```

This automatically configures `node-canvas` and JPEG decoding support.

Sources: [initialize-canvas.js:1-2](), [src/initializeCanvas.ts:21-21]()

#### Manual Canvas Setup

For custom environments or browser usage:

```typescript
import { initializeCanvas } from 'ag-psd';

// Provide your canvas creation functions
initializeCanvas(createCanvasFunction, createCanvasFromDataFunction);
```

Sources: [src/index.ts:8-8]()

## BufferLike Interface

The library accepts both `ArrayBuffer` and `BufferLike` objects for input data:

```typescript
interface BufferLike {
    buffer: ArrayBuffer;
    byteOffset: number;
    byteLength: number;
}
```

This allows direct usage with Node.js `Buffer` objects and other buffer-like types without additional copying.

Sources: [src/index.ts:12-16]()

## Helper Functions

### byteArrayToBase64()

Converts a byte array to a base64 string representation.

**Signature:**
```typescript
byteArrayToBase64(bytes: Uint8Array): string
```

**Usage:** Useful for converting binary PSD data or image data to base64 for web transmission or storage.

Sources: [src/index.ts:18-18]()

## Configuration Flow

```mermaid
graph TD
    subgraph "Application Setup"
        ImportLib["Import ag-psd"]
        InitCanvas["Initialize Canvas"]
        ConfigOptions["Configure Options"]
    end
    
    subgraph "Reading Flow"
        LoadBuffer["Load PSD Buffer"]
        CallReadPsd["Call readPsd()"]
        ProcessOptions["Process ReadOptions"]
        ReturnPsd["Return Psd Object"]
    end
    
    subgraph "Writing Flow"  
        PreparePsd["Prepare Psd Object"]
        CallWritePsd["Call writePsd()"]
        ProcessWriteOptions["Process WriteOptions"]
        ReturnBuffer["Return Buffer"]
    end
    
    ImportLib --> InitCanvas
    InitCanvas --> ConfigOptions
    
    ConfigOptions --> LoadBuffer
    LoadBuffer --> CallReadPsd
    CallReadPsd --> ProcessOptions
    ProcessOptions --> ReturnPsd
    
    ConfigOptions --> PreparePsd
    PreparePsd --> CallWritePsd
    CallWritePsd --> ProcessWriteOptions
    ProcessWriteOptions --> ReturnBuffer
```

Sources: [src/index.ts:1-46]()

## Type Exports

The library exports all core types and interfaces for TypeScript usage:

- **Core types:** `Psd`, `ReadOptions`, `WriteOptions`, `PsdReader`, `PsdWriter`
- **ABR support:** All ABR-related types (see [ABR Brush Files](#10.1))
- **CSH support:** All CSH-related types
- **Data structures:** All layer, effect, and resource interfaces (see [Data Structures](#4.3))

Sources: [src/index.ts:1-11]()

## Version History and Breaking Changes

The library has undergone significant evolution with multiple breaking changes. Key architectural changes include:

- **v28.0.0:** Modified layer grouping properties structure
- **v25.0.0:** Added blending ranges and gradient interpolation support
- **v20.0.0:** Added 16-bit image data support with type changes
- **v12.0.0:** Changed layer effects to support multiple instances
- **v11.0.0:** Restructured color representation from arrays to typed objects
- **v7.0.0:** Normalized opacity handling and color representation

For complete version history, see the changelog.

Sources: [CHANGELOG.md:1-380]()

---

# Page: Reading PSD Files

# Reading PSD Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)
- [src/psdReader.ts](src/psdReader.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)

</details>



This page documents the API and process for reading and parsing Adobe Photoshop Document (PSD/PSB) files using the ag-psd library. The library provides functionality to convert PSD binary data into a structured JavaScript object that can be used in applications.

For information on writing PSD files, see [Writing PSD Files](#4.2).

## API Overview

The library provides a simple API for reading PSD files from different sources through the main `readPsd` function and underlying `PsdReader` system.

### PSD Reading Architecture

```mermaid
flowchart TD
    InputBuffer["ArrayBuffer/BufferLike"] --> readPsd["readPsd()"]
    ReadOptions["ReadOptions"] -.-> readPsd
    
    subgraph "Internal Reading System"
        readPsd --> createReader["createReader()"]
        createReader --> PsdReader["PsdReader"]
        PsdReader --> readPsdInternal["readPsd(reader, options)"]
    end
    
    readPsdInternal --> PsdObject["Psd Object"]
    
    subgraph "PsdReader Properties"
        ReaderOffset["offset: number"]
        ReaderView["view: DataView"] 
        ReaderLarge["large: boolean"]
        ReaderGlobalAlpha["globalAlpha: boolean"]
        ReaderLog["log: function"]
    end
    
    PsdReader --> ReaderOffset
    PsdReader --> ReaderView
    PsdReader --> ReaderLarge
    PsdReader --> ReaderGlobalAlpha
    PsdReader --> ReaderLog
```

Sources: [src/index.ts:20-25](), [src/psdReader.ts:24-35]()

### Main Reading Function

The main entry point for reading PSD files is the `readPsd` function:

```typescript
function readPsd(buffer: ArrayBuffer | BufferLike, options?: ReadOptions): Psd
```

#### Parameters

- **buffer**: The binary data of the PSD file, provided as an ArrayBuffer or a BufferLike object with `buffer`, `byteOffset`, and `byteLength` properties
- **options**: Optional configuration parameters for the reading process

#### Internal Reader System

The `readPsd` function internally uses the `PsdReader` system:

1. Creates a `PsdReader` using `createReader(buffer, offset?, length?)`
2. The `PsdReader` contains a `DataView` for efficient binary data access
3. Calls the internal `readPsd(reader, readOptions)` function to perform the actual parsing

```mermaid
classDiagram
    class PsdReader {
        +offset: number
        +view: DataView
        +large: boolean
        +globalAlpha: boolean
        +log: function
        +strict?: boolean
        +debug?: boolean
        +skipThumbnail?: boolean
        +useImageData?: boolean
        +throwForMissingFeatures?: boolean
        +logMissingFeatures?: boolean
    }
    
    class ReadOptions {
        +strict?: boolean
        +debug?: boolean
        +skipLayerImageData?: boolean
        +skipCompositeImageData?: boolean
        +useImageData?: boolean
        +throwForMissingFeatures?: boolean
        +logMissingFeatures?: boolean
        +skipThumbnail?: boolean
        +useRawThumbnail?: boolean
    }
    
    PsdReader --|> ReadOptions : extends
```

Sources: [src/index.ts:20-25](), [src/psdReader.ts:24-35]()

#### Reading Options

The `ReadOptions` interface provides the following options to customize the reading process:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `skipLayerImageData` | boolean | false | Skip reading of layer pixel data to improve performance |
| `skipCompositeImageData` | boolean | false | Skip reading the composite (merged) image data |
| `useImageData` | boolean | false | Return raw `ImageData` objects instead of `HTMLCanvasElement` |
| `useRawData` | boolean | false | Do not decompress layer image data; use `decodeLayerPixels()` to decompress individual layers later |
| `throwForMissingFeatures` | boolean | false | Throw errors when encountering unsupported features |
| `logMissingFeatures` | boolean | false | Log warnings for unsupported features to console |
| `strict` | boolean | false | Throw errors on format inconsistencies using `warnOrThrow` |
| `debug` | boolean | false | Enable debug logging through `reader.log` |
| `skipThumbnail` | boolean | false | Skip processing thumbnail image resource (ID 1036) |
| `useRawThumbnail` | boolean | false | Don't decode thumbnail data, keep as raw bytes |

The `useRawData` option is useful for performance optimization when working with large files. When enabled, layer pixel data is stored compressed in `layer.rawData` and can be selectively decompressed using the `decodeLayerPixels(layer, useImageData?)` function from [src/index.ts:47-49]().

Sources: [src/psdReader.ts:25-31](), [src/psdReader.ts:558-561](), [src/index.ts:47-49]()

## PSD File Reading Process

The reading process follows the PSD file structure format, parsing each section sequentially using specific parsing functions.

### Main Reading Flow

```mermaid
flowchart TD
    Start["readPsd(reader, readOptions)"] --> CheckSignature["checkSignature(reader, '8BPS')"]
    CheckSignature --> ReadVersion["readUint16(reader) // version"]
    ReadVersion --> ValidateVersion{version == 1 or 2?}
    ValidateVersion -- No --> ThrowError[Throw Invalid Version Error]
    ValidateVersion -- Yes --> ReadDimensions["Read channels, height, width, bitsPerChannel, colorMode"]
    
    ReadDimensions --> ReadColorModeSection["readSection() // Color Mode Data"]
    ReadColorModeSection --> ReadImageResourcesSection["readSection() // Image Resources"]
    ReadImageResourcesSection --> ReadLayerMaskSection["readSection() // Layer and Mask Info"]
    
    subgraph "Layer and Mask Processing"
        ReadLayerMaskSection --> ReadLayerInfoSection["readSection() // Layer Info"]
        ReadLayerInfoSection --> readLayerInfo["readLayerInfo(reader, psd, imageResources)"]
        readLayerInfo --> ReadGlobalMask["readGlobalLayerMaskInfo(reader)"]
        ReadGlobalMask --> ReadAdditionalInfo["readAdditionalLayerInfo() // loop"]
    end
    
    ReadAdditionalInfo --> SkipComposite{skipCompositeImageData?}
    SkipComposite -- No --> readImageData["readImageData(reader, psd)"]
    SkipComposite -- Yes --> ReturnPsd[Return Psd Object]
    readImageData --> ReturnPsd
```

Sources: [src/psdReader.ts:212-354]()

### Header Parsing Functions

The process starts by reading the PSD file header using specific reader functions:

```mermaid
flowchart TD
    Start["Header Parsing"] --> checkSignature["checkSignature(reader, '8BPS')"]
    checkSignature --> readVersion["readUint16(reader) // version"]
    readVersion --> skipReserved["skipBytes(reader, 6) // reserved"]
    skipReserved --> readChannels["readUint16(reader) // channels"]
    readChannels --> readHeight["readUint32(reader) // height"]
    readHeight --> readWidth["readUint32(reader) // width"]
    readWidth --> readBitsPerChannel["readUint16(reader) // bitsPerChannel"]
    readBitsPerChannel --> readColorMode["readUint16(reader) // colorMode"]
    
    readColorMode --> ValidateSize{width/height > maxSize?}
    ValidateSize -- Yes --> ThrowSizeError[Throw Invalid Size Error]
    ValidateSize -- No --> ValidateChannels{channels > 16?}
    ValidateChannels -- Yes --> ThrowChannelError[Throw Invalid Channel Count]
    ValidateChannels -- No --> ValidateBits{bitsPerChannel valid?}
    ValidateBits -- No --> ThrowBitsError[Throw Invalid bitsPerChannel]
    ValidateBits -- Yes --> ValidateColorMode{colorMode supported?}
    ValidateColorMode -- No --> ThrowColorModeError[Throw Unsupported Color Mode]
    ValidateColorMode -- Yes --> CreatePsd["Create Psd object with properties"]
```

### Supported Values

The header validation uses these constraints:

| Property | Valid Values | Variable |
|----------|-------------|----------|
| Signature | "8BPS" | Fixed string |
| Version | 1 (PSD), 2 (PSB) | `version` sets `reader.large` |
| Channels | 1-16 | `channels` |
| Dimensions | 1-30000 (PSD), 1-300000 (PSB) | `maxSize` based on version |
| Bits per Channel | 1, 8, 16, 32 | `bitsPerChannel` |
| Color Mode | See `supportedColorModes` | `colorMode` from `ColorMode` enum |

Sources: [src/psdReader.ts:212-231](), [src/psdReader.ts:12-13]()

### 2. Color Mode Data Section

This section is read using `readSection()` and contains additional data for certain color modes:

**Indexed Color Mode**
- 768 bytes of palette data (256 colors × 3 channels RGB)
- Stored in `psd.palette` as an array of RGB objects
- Each channel read separately: R values for all 256 colors, then G values, then B values

**Other Modes**
- Duotone and 32-bit color modes may have data here (not fully supported)
- Unknown data is skipped using `skipBytes(reader, left())`

Sources: [src/psdReader.ts:238-256]()

### 3. Image Resources Section

This section contains document-level metadata stored as individual resources identified by numeric IDs. The library uses the handler registry from `resourceHandlersMap` to process each resource.

**Reading Process**

```mermaid
flowchart TD
    Start["readSection() // Image Resources"] --> Loop["while (left() > 0)"]
    Loop --> Realign["realignWithSignature(reader, isValidSignature)"]
    Realign --> ReadID["readUint16(reader) // resource ID"]
    ReadID --> ReadName["readPascalString(reader, 2) // name"]
    ReadName --> ReadResource["readSection() // resource data"]
    
    ReadResource --> FindHandler["handler = resourceHandlersMap[id]"]
    FindHandler --> CheckSkip{id === 1036 && skipThumbnail?}
    CheckSkip -- Yes --> SkipData["skipBytes(reader, left())"]
    CheckSkip -- No --> HasHandler{handler exists?}
    
    HasHandler -- Yes --> CallHandler["handler.read(reader, imageResources, left)"]
    HasHandler -- No --> SkipUnhandled["skipBytes(reader, left())"]
    
    CallHandler --> NextResource
    SkipData --> NextResource
    SkipUnhandled --> NextResource
    NextResource --> MoreResources{left() > 0?}
    MoreResources -- Yes --> Loop
    MoreResources -- No --> Complete["Store in psd.imageResources"]
```

**Common Image Resources**

| ID | Name | Handler Key | Description |
|----|------|-------------|-------------|
| 1036 | Thumbnail | `1036` | JPEG thumbnail of composite image |
| 1005 | ResolutionInfo | `1005` | DPI and units |
| 1060 | XMP Metadata | `1060` | XML metadata |
| 1065 | Layer Comps | `1065` | Layer composition states |
| 1075 | Timeline | `1075` | Animation timeline data |
| 1026 | Layer Groups | `1026` | Layer group linking |

Sources: [src/psdReader.ts:258-291](), [src/imageResources.ts]()

### Layer and Mask Information Processing

This complex section contains details about all layers and is processed by the `readLayerInfo` function:

```mermaid
flowchart TD
    LayerAndMaskStart["readSection() // Layer and Mask Info"] --> LayerInfoSection["readSection() // Layer Info"]
    LayerInfoSection --> readLayerInfo["readLayerInfo(reader, psd, imageResources)"]
    
    subgraph "readLayerInfo Function"
        ReadLayerCount["readInt16(reader) // layerCount"]
        ReadLayerCount --> CheckGlobalAlpha{layerCount < 0?}
        CheckGlobalAlpha -- Yes --> SetGlobalAlpha["reader.globalAlpha = true<br/>layerCount = -layerCount"]
        CheckGlobalAlpha -- No --> ProcessLayers
        SetGlobalAlpha --> ProcessLayers
        
        ProcessLayers --> LoopLayers["for (i = 0; i < layerCount; i++)"]
        LoopLayers --> readLayerRecord["readLayerRecord(reader, psd, imageResources)"]
        readLayerRecord --> StoreLayer["layers.push(layer)<br/>layerChannels.push(channels)"]
        StoreLayer --> NextLayer{More layers?}
        NextLayer -- Yes --> LoopLayers
        NextLayer -- No --> ReadChannelData
        
        ReadChannelData --> SkipImageData{skipLayerImageData?}
        SkipImageData -- No --> readLayerChannelImageData["readLayerChannelImageData() // for each layer"]
        SkipImageData -- Yes --> BuildHierarchy
        readLayerChannelImageData --> BuildHierarchy["Build layer hierarchy using section dividers"]
    end
    
    readLayerInfo --> readGlobalLayerMaskInfo["readGlobalLayerMaskInfo(reader)"]
    readGlobalLayerMaskInfo --> AdditionalInfoLoop["while (left() > 0)"]
    AdditionalInfoLoop --> readAdditionalLayerInfo["readAdditionalLayerInfo(reader, psd, psd, imageResources)"]
```

Sources: [src/psdReader.ts:356-411](), [src/psdReader.ts:310-340]()

#### Layer Record Reading Function

The `readLayerRecord` function parses each individual layer:

```mermaid
flowchart TD
    readLayerRecord["readLayerRecord(reader, psd, imageResources)"] --> ReadBounds["Read layer bounds<br/>readInt32() x4 // top, left, bottom, right"]
    ReadBounds --> ReadChannelCount["readUint16(reader) // channelCount"]
    ReadChannelCount --> ReadChannels["Loop: read channel info<br/>readInt16() // id<br/>readUint32() // length"]
    ReadChannels --> ReadBlendSig["checkSignature(reader, '8BIM')"]
    ReadBlendSig --> ReadBlendMode["readSignature(reader) // blendMode<br/>toBlendMode[blendMode]"]
    ReadBlendMode --> ReadOpacity["readUint8(reader) / 0xff // opacity"]
    ReadOpacity --> ReadClipping["readUint8(reader) === 1 // clipping"]
    ReadClipping --> ReadFlags["readUint8(reader) // flags<br/>Parse transparencyProtected, hidden, effectsOpen"]
    ReadFlags --> skipReserved["skipBytes(reader, 1) // reserved"]
    
    skipReserved --> readSection["readSection() // extra data"]
    readSection --> readLayerMaskData["readLayerMaskData(reader, layer)"]
    readLayerMaskData --> readLayerBlendingRanges["readLayerBlendingRanges(reader)"]
    readLayerBlendingRanges --> ReadName["readPascalString(reader, 1) // layer.name"]
    ReadName --> FixPadding["Fix name padding if needed<br/>validSignatureAt() check"]
    FixPadding --> AdditionalLoop["while (left() >= 12)"]
    AdditionalLoop --> readAdditionalLayerInfo["readAdditionalLayerInfo(reader, layer, psd, imageResources)"]
    readAdditionalLayerInfo --> ReturnLayer["return { layer, channels }"]
```

### Layer Properties Populated

| Property | Source Function | Description |
|----------|----------------|-------------|
| `top`, `left`, `bottom`, `right` | `readInt32()` | Layer bounds |
| `blendMode` | `readSignature()` + `toBlendMode[]` | Blend mode string |
| `opacity` | `readUint8() / 0xff` | Opacity as 0-1 range |
| `clipping` | `readUint8() === 1` | Clipping flag |
| `transparencyProtected` | `flags & 0x01` | Transparency lock |
| `hidden` | `flags & 0x02` | Layer visibility |
| `effectsOpen` | `flags & 0x20` | Effects panel state |
| `mask` | `readLayerMaskData()` | Layer mask data |
| `blendingRanges` | `readLayerBlendingRanges()` | Blending range settings |
| `name` | `readPascalString()` | Layer name |

Sources: [src/psdReader.ts:413-470]()

#### Layer Channel Image Data

After reading all layer records, `readLayerChannelImageData()` processes the pixel data for each channel:

**Reading Flow**

```mermaid
flowchart TD
    Start["readLayerChannelImageData(reader, psd, layer, channels)"] --> CheckSkip{skipLayerImageData?}
    CheckSkip -- Yes --> Return["return early"]
    CheckSkip -- No --> InitRawData["layer.rawData = { colorMode, bitsPerChannel, channels: [], large }"]
    
    InitRawData --> LoopChannels["for each channel in channels"]
    LoopChannels --> ReadCompression["compression = readUint16(reader) as Compression"]
    ReadCompression --> ReadData["data = readBytes(reader, channel.length - 2)"]
    ReadData --> StoreRaw["layer.rawData.channels.push({ id, compression, data })"]
    
    StoreRaw --> MoreChannels{More channels?}
    MoreChannels -- Yes --> LoopChannels
    MoreChannels -- No --> CheckRawData{useRawData?}
    
    CheckRawData -- Yes --> Return
    CheckRawData -- No --> Decode["decodeLayerImageData(layer, useImageData, throwForMissingFeatures)"]
    Decode --> DeleteRaw["delete layer.rawData"]
    DeleteRaw --> Return
```

**Compression Methods**

The `Compression` enum defines the supported methods:

| Value | Name | Function | Description |
|-------|------|----------|-------------|
| 0 | `RawData` | `readDataRaw()` | Uncompressed pixel data |
| 1 | `RleCompressed` | `readDataRLE()` | Run-length encoding |
| 2 | `ZipWithoutPrediction` | `readDataZip(prediction=false)` | Zlib compression |
| 3 | `ZipWithPrediction` | `readDataZip(prediction=true)` | Zlib with delta prediction |

**Decompression Process**

When `useRawData` is false, `decodeLayerImageData()` from [src/psdReader.ts:574-682]() decompresses each channel:

1. Creates `PixelData` with appropriate bit depth (`createImageDataBitDepth()`)
2. For each channel ID:
   - `ChannelID.UserMask` or `ChannelID.RealUserMask`: Decode to `layer.mask` or `layer.realMask`
   - RGB channels (0, 1, 2): Decode to appropriate offset in RGBA buffer
   - `ChannelID.Transparency`: Decode to alpha channel
3. Convert color space if needed (CMYK → RGB, Grayscale → RGB)
4. Create canvas or imageData from pixel buffer

Sources: [src/psdReader.ts:520-561](), [src/psdReader.ts:574-682](), [src/helpers.ts:294-316]()

### 5. Composite Image Data Section

The final section contains the merged/flattened image visible in Photoshop. The `readImageData()` function processes this section:

**Reading Flow**

```mermaid
flowchart TD
    Start["readImageData(reader, psd)"] --> ReadCompression["compression = readUint16(reader) as Compression"]
    ReadCompression --> ValidateCompression{compression === RawData || RleCompressed?}
    ValidateCompression -- No --> ThrowError["throw Compression type not supported"]
    ValidateCompression -- Yes --> CreateImageData["imageData = createImageDataBitDepth(width, height, bitsPerChannel)"]
    
    CreateImageData --> ResetImageData["resetImageData(imageData) // set to white"]
    ResetImageData --> SwitchColorMode{psd.colorMode}
    
    SwitchColorMode -- Bitmap --> ReadBitmap["Read 1-bit data<br/>decodeBitmap() to RGBA"]
    SwitchColorMode -- RGB/Grayscale --> ReadRGB["Read RGB channels<br/>Handle globalAlpha"]
    SwitchColorMode -- Indexed --> ReadIndexed["Read index data<br/>indexedToRgb(palette)"]
    SwitchColorMode -- CMYK --> ReadCMYK["Read CMYK channels<br/>cmykToRgb()"]
    
    ReadBitmap --> CheckGlobalAlpha
    ReadRGB --> CheckGlobalAlpha
    ReadIndexed --> CheckGlobalAlpha
    ReadCMYK --> CheckGlobalAlpha
    
    CheckGlobalAlpha{reader.globalAlpha?} -- Yes --> RemoveMatte["Remove white matte<br/>premultiply correction"]
    CheckGlobalAlpha -- No --> CreateOutput
    RemoveMatte --> CreateOutput
    
    CreateOutput{useImageData?} -- Yes --> StoreImageData["psd.imageData = imageData"]
    CreateOutput -- No --> StoreCanvas["psd.canvas = imageDataToCanvas(imageData)"]
```

**Color Mode Handling**

| Color Mode | Channels Read | Conversion Function | Output |
|------------|---------------|---------------------|--------|
| Bitmap | 1 (1-bit) | `decodeBitmap()` | Black/white → RGBA |
| Grayscale | 1 + optional alpha | `setupGrayscale()` | Gray → RGB channels |
| RGB | 3 + optional alpha | None | Direct RGBA |
| Indexed | 1 (indices) | `indexedToRgb(palette)` | Lookup → RGBA |
| CMYK | 4 + optional alpha | `cmykToRgb()` | CMYK → RGB approximation |

**Global Alpha Handling**

When `reader.globalAlpha` is true (indicated by negative layer count), the composite image includes a pre-multiplied alpha channel that requires correction. The code at [src/psdReader.ts:909-924]() removes the white matte by:

1. For each semi-transparent pixel (alpha ≠ 0 and ≠ 255):
2. Divide RGB values by alpha to remove pre-multiplication
3. Subtract white background contribution

Sources: [src/psdReader.ts:793-931](), [src/psdReader.ts:933-973](), [src/helpers.ts:136-150]()

## Binary Reading Helper Functions

The `PsdReader` system provides numerous utility functions for reading different data types from the binary buffer:

### Basic Data Type Functions

| Function | Return Type | Implementation |
|----------|-------------|----------------|
| `readUint8(reader)` | number | `reader.view.getUint8(reader.offset++)` |
| `readInt16(reader)` | number | `reader.view.getInt16(reader.offset, false)` big-endian |
| `readUint16(reader)` | number | `reader.view.getUint16(reader.offset, false)` big-endian |
| `readInt32(reader)` | number | `reader.view.getInt32(reader.offset, false)` big-endian |
| `readUint32(reader)` | number | `reader.view.getUint32(reader.offset, false)` big-endian |
| `readFloat32(reader)` | number | `reader.view.getFloat32(reader.offset, false)` big-endian |
| `readFloat64(reader)` | number | `reader.view.getFloat64(reader.offset, false)` big-endian |

### Specialized Reading Functions

| Function | Purpose | Implementation Details |
|----------|---------|----------------------|
| `readSignature(reader)` | Read 4-character signature | `readShortString(reader, 4)` |
| `readPascalString(reader, padTo)` | Pascal-style string | Length byte + string + padding |
| `readUnicodeString(reader)` | Unicode string | `readUint32()` length + UTF-16 chars |
| `readBytes(reader, length)` | Uint8Array | Direct buffer slice with bounds checking |
| `checkSignature(reader, a, b?)` | Validate signature | Throws error if not matching |
| `peekUint8(reader)` | Preview byte | Read without advancing offset |
| `skipBytes(reader, count)` | Skip bytes | `reader.offset += count` |

### Fixed Point and Special Functions

| Function | Purpose | Formula |
|----------|---------|---------|
| `readFixedPoint32(reader)` | 16.16 fixed point | `readInt32() / (1 << 16)` |
| `readFixedPointPath32(reader)` | 8.24 fixed point | `readInt32() / (1 << 24)` |

### Error Handling Functions

The reader includes error handling functions that respect the `ReadOptions`:

- `warnOrThrow(reader, message)` - Uses `reader.strict` to decide whether to throw or log
- Bounds checking in `readBytes()` with graceful degradation for truncated files

Sources: [src/psdReader.ts:42-116](), [src/psdReader.ts:118-206]()

## Layer Hierarchy Construction

The library reconstructs the layer group hierarchy from the flat list of layers using section divider analysis in `readLayerInfo`:

### Hierarchy Building Algorithm

```mermaid
flowchart TD
    StartHierarchy["Initialize: psd.children = []<br/>stack = [psd]"] --> ProcessLoop["for (i = layers.length - 1; i >= 0; i--)"]
    ProcessLoop --> GetLayer["l = layers[i]"]
    GetLayer --> GetDividerType["type = l.sectionDivider?.type || SectionDividerType.Other"]
    
    GetDividerType --> CheckType{type}
    CheckType -- "OpenFolder | ClosedFolder" --> SetFolderProps["l.opened = (type === OpenFolder)<br/>l.children = []"]
    SetFolderProps --> SetBlendMode["if (l.sectionDivider?.key)<br/>l.blendMode = toBlendMode[key]"]
    SetBlendMode --> AddToParent1["stack[stack.length - 1].children.unshift(l)"]
    AddToParent1 --> PushToStack["stack.push(l)"]
    
    CheckType -- "BoundingSectionDivider" --> PopFromStack["stack.pop()"]
    CheckType -- "Other" --> AddToParent2["stack[stack.length - 1].children.unshift(l)"]
    
    PushToStack --> NextIteration
    PopFromStack --> NextIteration
    AddToParent2 --> NextIteration
    NextIteration --> MoreLayers{i >= 0?}
    MoreLayers -- Yes --> GetLayer
    MoreLayers -- No --> HierarchyComplete["Layer hierarchy complete"]
```

### Section Divider Types

The hierarchy construction relies on the `SectionDividerType` enum:

| Type | Value | Purpose | Action |
|------|-------|---------|--------|
| `Other` | 0 | Normal layer | Add to current parent |
| `OpenFolder` | 1 | Open group | Create group, set `opened = true` |
| `ClosedFolder` | 2 | Closed group | Create group, set `opened = false` |
| `BoundingSectionDivider` | 3 | Group end marker | Pop group from stack |

### Stack-Based Processing

The algorithm uses a stack to track the current parent container:
- `stack[0]` is always the root `psd` object
- Folder layers are pushed onto the stack when encountered
- Layers are added to `stack[stack.length - 1].children`
- Bounding dividers pop the stack to close groups

Sources: [src/psdReader.ts:385-410](), [src/helpers.ts:8-38]()

## Usage Examples

### Basic PSD Reading

```javascript
import { readPsd } from 'ag-psd';

// Read from ArrayBuffer
fetch('example.psd')
  .then(response => response.arrayBuffer())
  .then(buffer => {
    const psd = readPsd(buffer, { 
      skipCompositeImageData: false,
      throwForMissingFeatures: true
    });
    
    console.log(`Dimensions: ${psd.width}x${psd.height}`);
    console.log(`Color mode: ${psd.colorMode}`);
    console.log(`Bits per channel: ${psd.bitsPerChannel}`);
    console.log(`Layers: ${psd.children?.length || 0}`);
    
    // Access the composite image
    if (psd.canvas) {
      document.body.appendChild(psd.canvas);
    }
  });
```

### Performance-Optimized Reading

```javascript
import { readPsd } from 'ag-psd';

// Skip image data for metadata-only reading
const psd = readPsd(buffer, {
  skipLayerImageData: true,
  skipCompositeImageData: true,
  logMissingFeatures: true
});

// Only metadata is available
console.log('Layer names:', psd.children?.map(l => l.name));
console.log('Image resources:', Object.keys(psd.imageResources || {}));
```

### Deferred Decompression with Raw Data

```javascript
import { readPsd, decodeLayerPixels } from 'ag-psd';

// Read with raw data to avoid decompressing all layers
const psd = readPsd(buffer, {
  useRawData: true,
  useImageData: true
});

// Decompress only specific layers as needed
psd.children?.forEach(layer => {
  if (layer.name === 'Important Layer') {
    // Decompress this layer's pixel data
    decodeLayerPixels(layer, true);
    console.log(`Layer size: ${layer.imageData?.width}x${layer.imageData?.height}`);
  }
});
```

### Using ImageData Instead of Canvas

```javascript
import { readPsd } from 'ag-psd';

const psd = readPsd(buffer, {
  useImageData: true
});

// Access raw pixel data
if (psd.imageData) {
  const pixels = psd.imageData.data; // Uint8ClampedArray
  console.log(`Pixel data: ${pixels.length} bytes`);
}

// Layer ImageData
psd.children?.forEach(layer => {
  if (layer.imageData) {
    console.log(`Layer "${layer.name}": ${layer.imageData.width}x${layer.imageData.height}`);
  }
});
```

### Error Handling and Debugging

```javascript
import { readPsd } from 'ag-psd';

try {
  const psd = readPsd(buffer, {
    strict: true,
    throwForMissingFeatures: true,
    debug: true
  });
} catch (error) {
  console.error('PSD reading failed:', error.message);
}
```

Sources: [src/index.ts:20-25](), [src/psdReader.ts:24-30]()

## Supported Color Modes

The library supports the following color modes defined in the `supportedColorModes` array from [src/psdReader.ts:12]():

| Color Mode | Enum Value | Bit Depths | Conversion |
|------------|------------|------------|------------|
| Bitmap | `ColorMode.Bitmap` (0) | 1-bit | Converted to RGBA via `decodeBitmap()` |
| Grayscale | `ColorMode.Grayscale` (1) | 8/16/32-bit | Converted to RGB via `setupGrayscale()` |
| Indexed | `ColorMode.Indexed` (2) | 8-bit | Converted to RGB via palette lookup |
| RGB | `ColorMode.RGB` (3) | 8/16/32-bit | Direct RGBA output |
| CMYK | `ColorMode.CMYK` (4) | 8-bit | Converted to RGB via `cmykToRgb()` |

**Unsupported Modes**: Multichannel (7), Duotone (8), Lab (9) will throw an error: `Color mode not supported`.

**Notes**:
- CMYK to RGB conversion is approximated and may not match Photoshop's conversion exactly
- 16-bit and 32-bit data requires `useImageData: true` to access as `Uint16Array` or `Float32Array`
- Without `useImageData`, 16-bit data is converted to 8-bit for canvas compatibility

Sources: [src/psdReader.ts:12-13](), [src/psdReader.ts:806-905](), [src/psdReader.ts:933-959]()

## Error Handling

The library can handle errors in different ways based on the options provided:

- `throwForMissingFeatures`: When true, throws errors for unsupported features
- `logMissingFeatures`: When true, logs warnings for unsupported features
- `strict`: When true, throws errors for format inconsistencies

The library also includes checks for malformed files and attempts to recover in some cases.

Sources: [src/psdReader.ts:37-40](), [src/psdReader.ts:702-714]()

---

# Page: Writing PSD Files

# Writing PSD Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)
- [src/psdWriter.ts](src/psdWriter.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)

</details>



This page documents the API and internal mechanisms for generating PSD (Photoshop Document) files from `Psd` data structures. For information about reading PSD files, see [Reading PSD Files](#4.1). For details about the `Psd` and `Layer` data structures themselves, see [Data Structures](#4.3).

## Public API Functions

The library provides three main functions for writing PSD files, each returning a different output format:

| Function | Return Type | Platform | Use Case |
|----------|-------------|----------|----------|
| `writePsd` | `ArrayBuffer` | Browser & Node.js | Standard cross-platform usage |
| `writePsdUint8Array` | `Uint8Array` | Browser & Node.js | Memory-efficient writing (no buffer copy) |
| `writePsdBuffer` | `Buffer` | Node.js only | Node.js-specific workflows |

All three functions accept the same parameters: a `Psd` object and optional `WriteOptions`.

**Example Usage:**

```typescript
import { writePsd, Psd } from 'ag-psd';

const psd: Psd = {
  width: 800,
  height: 600,
  children: [
    { name: 'Layer 1', canvas: myCanvas }
  ]
};

const buffer = writePsd(psd, { generateThumbnail: true });
```

**Sources:** [src/index.ts:27-45]()

---

## Write Flow Diagram

```mermaid
graph TB
    subgraph "Public API"
        writePsd["writePsd()<br/>Returns ArrayBuffer"]
        writePsdUint8Array["writePsdUint8Array()<br/>Returns Uint8Array"]
        writePsdBuffer["writePsdBuffer()<br/>Returns Buffer"]
    end
    
    subgraph "Internal Infrastructure"
        createWriter["createWriter(size)<br/>Creates PsdWriter"]
        writePsdInternal["writePsd(writer, psd, options)<br/>Main write logic"]
        getWriterBuffer["getWriterBuffer(writer)<br/>With copy"]
        getWriterBufferNoCopy["getWriterBufferNoCopy(writer)<br/>No copy"]
    end
    
    subgraph "Write Sections"
        writeHeader["Write Header<br/>8BPS signature, version,<br/>dimensions, channels"]
        writeColorMode["Write Color Mode Data<br/>Palette for indexed mode"]
        writeResources["Write Image Resources<br/>Thumbnail, resolution,<br/>layer comps, etc."]
        writeLayerInfo["Write Layer Info<br/>Layer records,<br/>channel data, masks"]
        writeComposite["Write Composite Image<br/>RLE compressed pixels"]
    end
    
    writePsd --> createWriter
    writePsdUint8Array --> createWriter
    writePsdBuffer --> createWriter
    
    createWriter --> writePsdInternal
    
    writePsdInternal --> writeHeader
    writeHeader --> writeColorMode
    writeColorMode --> writeResources
    writeResources --> writeLayerInfo
    writeLayerInfo --> writeComposite
    
    writePsdInternal --> getWriterBuffer
    writePsdInternal --> getWriterBufferNoCopy
    
    getWriterBuffer --> writePsd
    getWriterBufferNoCopy --> writePsdUint8Array
    getWriterBufferNoCopy --> writePsdBuffer
```

**Sources:** [src/index.ts:27-45](), [src/psdWriter.ts:216-332]()

---

## WriteOptions Interface

The `WriteOptions` interface controls various aspects of PSD file generation:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `psb` | boolean | false | Write in PSB (Large Document) format for files >30,000px |
| `compress` | boolean | false | Use ZIP compression instead of RLE for layer data |
| `trimImageData` | boolean | false | Trim transparent pixels from layer edges |
| `generateThumbnail` | boolean | false | Auto-generate 160px thumbnail |
| `noBackground` | boolean | false | Treat bottom layer as regular layer instead of background |
| `invalidateTextLayers` | boolean | false | Force Photoshop to re-render text layers on open |

**Format Selection:**
- Regular PSD: Max 30,000×30,000 pixels, uses 32-bit length fields
- PSB format: Max 300,000×300,000 pixels, uses 64-bit length fields for certain sections

**Compression Trade-offs:**
- RLE (default): Faster, universally compatible, moderate compression
- ZIP: Slower, better compression for certain image types

**Sources:** [src/psd.ts:1679-1686](), [src/psdWriter.ts:216-228]()

---

## PsdWriter Structure

The `PsdWriter` object maintains state during the binary serialization process:

```mermaid
graph LR
    subgraph "PsdWriter Fields"
        buffer["buffer: ArrayBuffer<br/>Dynamically resized storage"]
        view["view: DataView<br/>Binary write interface"]
        offset["offset: number<br/>Current write position"]
        tempBuffer["tempBuffer: Uint8Array<br/>Reusable compression buffer"]
    end
    
    subgraph "Write Primitives"
        writeUint8["writeUint8(value)"]
        writeInt16["writeInt16(value)"]
        writeUint32["writeUint32(value)"]
        writeSignature["writeSignature(sig)"]
        writeBytes["writeBytes(buffer)"]
    end
    
    subgraph "Section Writers"
        writeSection["writeSection(round, func)<br/>Auto-calculates length"]
        writeColor["writeColor(color)<br/>Color space conversion"]
    end
    
    buffer --> view
    view --> writeUint8
    view --> writeInt16
    view --> writeUint32
    
    offset --> writeUint8
    offset --> writeInt16
    
    writeUint8 --> writeSignature
    writeBytes --> writeUint8
    
    writeSection --> writeUint32
    writeColor --> writeUint16
```

**Buffer Management:**
- Initial size: 4096 bytes
- Auto-resizes by doubling when space needed exceeds capacity
- `tempBuffer` pre-allocated for largest layer to avoid repeated allocations during compression

**Sources:** [src/psdWriter.ts:6-18](), [src/psdWriter.ts:28-90](), [src/psdWriter.ts:549-574]()

---

## Write Pipeline Overview

The PSD writing process follows the strict file format specification with five sequential sections:

```mermaid
graph TB
    start["Start: writePsd(writer, psd, options)"]
    
    validate["Validation<br/>• Width/height > 0<br/>• Size <= 30,000px (or PSB)<br/>• bitsPerChannel == 8<br/>• ImageData bit depth check"]
    
    prep["Preparation<br/>• Calculate maxBufferSize<br/>• Allocate tempBuffer<br/>• Flatten layer hierarchy<br/>• Generate thumbnail if requested"]
    
    header["Section 1: Header<br/>• Signature: '8BPS'<br/>• Version: 1 (PSD) or 2 (PSB)<br/>• Channels: 3 or 4<br/>• Dimensions, bit depth, color mode"]
    
    colorMode["Section 2: Color Mode Data<br/>• Palette (256×3 bytes) for indexed mode<br/>• Empty for RGB mode"]
    
    resources["Section 3: Image Resources<br/>• Iterate resourceHandlers<br/>• Thumbnail (1036)<br/>• Resolution (1005)<br/>• Layer comps (1065)<br/>• Timeline (1075)"]
    
    layers["Section 4: Layer & Mask Info<br/>• Layer count (negative if alpha)<br/>• Layer records (bounds, blend, opacity)<br/>• Layer channel data (compressed)<br/>• Global layer mask info<br/>• Additional layer info"]
    
    composite["Section 5: Composite Image<br/>• Compression: RLE only<br/>• Channel data (RGB + alpha)<br/>• Apply white matte for alpha"]
    
    done["Return: Buffer extracted from writer"]
    
    start --> validate
    validate --> prep
    prep --> header
    header --> colorMode
    colorMode --> resources
    resources --> layers
    layers --> composite
    composite --> done
```

**Sources:** [src/psdWriter.ts:216-332]()

---

## Data Preparation and Flattening

Before writing, the hierarchical layer tree must be flattened into a linear array following PSD format conventions:

**Flattening Process (`addChildren` function):**

1. For each group layer with `children`:
   - Add closing marker layer: `{ name: '</Layer group>', sectionDivider: { type: BoundingSectionDivider } }`
   - Recursively add children
   - Add group layer with `sectionDivider: { type: OpenFolder | ClosedFolder }`

2. For regular layers:
   - Add layer as-is to flattened array

**Layer Ordering:**
- Bottom-to-top in Photoshop UI = first-to-last in flattened array
- Group structure: `[...children, groupMarker]` with closing divider before opening

**Example Transformation:**

```
Input Tree:           Flattened Array:
- Group A             [0] Layer 1
  - Layer 1           [1] Layer 2  
  - Layer 2           [2] </Layer group>  <- BoundingSectionDivider
- Layer 3             [3] Group A         <- OpenFolder
                      [4] Layer 3
```

**Sources:** [src/psdWriter.ts:505-547]()

---

## Layer Channel Data Writing

Each layer's pixel data is written as compressed channel data:

```mermaid
graph TB
    start["getChannels(layer, background, options)"]
    
    getDim["Get Dimensions<br/>From canvas or imageData"]
    
    checkEmpty{"Has canvas<br/>or imageData?"}
    
    empty["Return empty channels<br/>left = right, top = bottom"]
    
    trim{"trimImageData<br/>option?"}
    
    doTrim["trimData()<br/>Remove transparent edges<br/>Adjust bounds"]
    
    getRaw{"RAW_IMAGE_DATA<br/>exists?"}
    
    useRaw["Use pre-compressed data<br/>layer.imageDataRaw"]
    
    compress{"compress<br/>option?"}
    
    useZip["writeDataZipWithoutPrediction()<br/>Compression.ZipWithoutPrediction"]
    
    useRle["writeDataRLE()<br/>Compression.RleCompressed"]
    
    channels["Build channel array<br/>[-1, 0, 1, 2] for RGBA<br/>[0, 1, 2] for RGB"]
    
    mask["Add mask channels if present<br/>ChannelID.UserMask<br/>ChannelID.RealUserMask"]
    
    result["Return LayerChannelData<br/>top, left, right, bottom, channels[]"]
    
    start --> getDim
    getDim --> checkEmpty
    checkEmpty -->|No| empty
    checkEmpty -->|Yes| trim
    trim -->|Yes| doTrim
    trim -->|No| getRaw
    doTrim --> getRaw
    getRaw -->|Yes| useRaw
    getRaw -->|No| compress
    useRaw --> channels
    compress -->|Yes| useZip
    compress -->|No| useRle
    useZip --> channels
    useRle --> channels
    channels --> mask
    mask --> result
```

**Channel IDs:**
- `-1`: Transparency (alpha channel)
- `0`, `1`, `2`: RGB color channels
- `-2`: User mask
- `-3`: Real user mask

**Sources:** [src/psdWriter.ts:643-752](), [src/psdWriter.ts:680-752]()

---

## Image Resource Writing

Image resources store document-level metadata using the `resourceHandlers` registry:

**Writing Process:**

1. Prepare synthetic resources:
   - `layersGroup`: Array of `layer.linkGroup` values
   - `layerGroupsEnabledId`: Array of `layer.linkGroupEnabled` flags

2. Iterate through `resourceHandlers` array:
   - Call `handler.has(imageResources)` to determine count
   - For each instance:
     - Write `'8BIM'` signature
     - Write resource ID (e.g., `1036` for thumbnail)
     - Write empty pascal string
     - Write section with `handler.write(writer, imageResources, index)`

**Common Resources:**

| ID | Handler Key | Content |
|----|-------------|---------|
| 1005 | Resolution Info | DPI, print settings |
| 1036 | Thumbnail | JPEG preview (160px max dimension) |
| 1060 | XMP Metadata | XML metadata |
| 1065 | Layer Comps | Saved layer visibility states |
| 1075 | Timeline Info | Animation timeline data |

**Sources:** [src/psdWriter.ts:280-291](), [src/imageResources.ts]() (referenced)

---

## Additional Layer Info Writing

Layer properties beyond basic attributes are written using the `infoHandlers` system:

**Writing Logic (`writeAdditionalLayerInfo`):**

```mermaid
graph LR
    start["Iterate infoHandlers"]
    
    check{"handler.has(target)?"}
    
    skip["Skip handler"]
    
    config["Configure section<br/>• Large: 8B64 vs 8BIM<br/>• Padding: 2 or 4 bytes<br/>• Write total length flag"]
    
    write["Write handler data<br/>handler.write(writer, target, psd, options)"]
    
    next["Next handler"]
    
    start --> check
    check -->|No| skip
    check -->|Yes| config
    skip --> next
    config --> write
    write --> next
    next --> start
```

**Special Keys:**
- `Txt2`: Skipped if `invalidateTextLayers` option set
- `vmsk`: Changed to `vsms` for PSB format
- Large keys (PSB only): `vmsk`, `vsms`, `luni`, `artb`, `artd`, etc.

**Four-byte Padding Keys:**
- `Txt2`, `luni`, `vmsk`, `artb`, `artd`, `vogk`, `SoLd`, `lnk2`, `vscg`, `vsms`, `GdFl`, `lmfx`, `lrFX`, `cinf`, `PlLd`, `Anno`, `CAI `, `OCIO`, `GenI`, `FEid`, `curv`, `CgEd`, `vibA`, `blwh`, `grdm`

**Sources:** [src/psdWriter.ts:482-503](), [src/additionalInfo.ts]() (referenced)

---

## Compression Methods

The library supports three compression methods for layer channel data:

### RLE Compression (Default)

**Algorithm:** Run-length encoding with per-scanline counts
- Used for: Layer channels and composite image
- Compatibility: All Photoshop versions
- Performance: Fast encoding/decoding

**Format:**
```
[scanline_count_1] [scanline_count_2] ... [scanline_count_N]
[scanline_1_data] [scanline_2_data] ... [scanline_N_data]
```

**Function:** `writeDataRLE(tempBuffer, data, channels, psb)`

### ZIP Without Prediction

**Algorithm:** Zlib DEFLATE compression via pako library
- Used for: Layer channels (when `compress: true`)
- Compatibility: Photoshop CS and later
- Performance: Slower but better compression for continuous tone images

**Function:** `writeDataZipWithoutPrediction(data, channels)`

### Raw Data

**Special Mode:** For testing and debugging
- No compression, requires pre-compressed data in `layer.imageDataRaw`
- Not for production use

**Sources:** [src/helpers.ts]() (writeDataRLE, writeDataZipWithoutPrediction referenced), [src/psdWriter.ts:730-746]()

---

## Validation and Error Handling

The write process performs strict validation to prevent corrupted files:

**Pre-Write Validation:**

| Check | Error Message | Location |
|-------|---------------|----------|
| `width > 0 && height > 0` | "Invalid document size" | [psdWriter.ts:217-218]() |
| `width <= 30000 && height <= 30000` (PSD) | "Document size is too large..." | [psdWriter.ts:220-221]() |
| `bitsPerChannel === 8` | "bitsPerChannel other than 8 are not supported" | [psdWriter.ts:225-226]() |
| Layer has both `children` and `canvas` | "Invalid layer, cannot have both..." | [psdWriter.ts:512]() |
| Layer has both `children` and `imageData` | "Invalid layer, cannot have both..." | [psdWriter.ts:513]() |

**Bit Depth Verification (`verifyBitCount`):**
- Recursively checks all layers
- Ensures `imageData.data` is not `Uint16Array` or `Uint32Array`
- Ensures mask `imageData` has correct bit depth

**Canvas/ImageData Size Validation:**
- Document canvas must match `psd.width` and `psd.height`
- Layer canvas dimensions determine layer bounds (unless trimmed)
- Mask canvas dimensions validated against mask bounds

**Sources:** [src/psdWriter.ts:200-214](), [src/psdWriter.ts:216-228](), [src/psdWriter.ts:505-547]()

---

## Complete Write Example

```typescript
import { writePsd, Psd, createCanvas } from 'ag-psd';

// Create document
const psd: Psd = {
  width: 800,
  height: 600,
  children: [
    {
      name: 'Background',
      canvas: createBackgroundCanvas(),
      opacity: 1,
      blendMode: 'normal'
    },
    {
      name: 'Text Group',
      opened: true,
      children: [
        {
          name: 'Title',
          text: {
            text: 'Hello World',
            // ... text properties
          }
        },
        {
          name: 'Subtitle',
          effects: {
            dropShadow: [{
              enabled: true,
              color: { r: 0, g: 0, b: 0 },
              opacity: 0.75,
              angle: 120,
              distance: { units: 'Pixels', value: 5 },
              size: { units: 'Pixels', value: 5 }
            }]
          }
        }
      ]
    }
  ],
  imageResources: {
    resolutionInfo: {
      horizontalResolution: 72,
      verticalResolution: 72,
      horizontalResolutionUnit: 'PPI',
      verticalResolutionUnit: 'PPI'
    }
  }
};

// Write with options
const buffer = writePsd(psd, {
  generateThumbnail: true,
  trimImageData: true,
  compress: false,
  psb: false
});

// Save to file (Node.js)
import * as fs from 'fs';
fs.writeFileSync('output.psd', Buffer.from(buffer));
```

**Sources:** [src/index.ts:27-31](), [src/psdWriter.ts:216-332]()

---

## Memory Optimization

For large documents, use `writePsdUint8Array` to avoid buffer copying:

**Memory Comparison:**

```typescript
// Two copies in memory (ArrayBuffer + Uint8Array)
const arrayBuffer = writePsd(psd);
const uint8Array = new Uint8Array(arrayBuffer);

// Single copy in memory
const uint8Array = writePsdUint8Array(psd);
```

**Internal Differences:**
- `writePsd`: Calls `getWriterBuffer(writer)` which uses `buffer.slice(0, offset)` (copy)
- `writePsdUint8Array`: Calls `getWriterBufferNoCopy(writer)` which uses `new Uint8Array(buffer, 0, offset)` (view)

**Sources:** [src/index.ts:27-37](), [src/psdWriter.ts:20-26]()

---

## PSB Format Differences

When `psb: true` option is set, the writer adapts for Large Document Format:

**Changes:**
1. Header version: `2` instead of `1`
2. Layer count length prefix: 8 bytes (64-bit) instead of 4 bytes
3. Channel length fields: 8 bytes for certain sections
4. Section signatures: `'8B64'` instead of `'8BIM'` for large additional info keys
5. Key substitution: `'vmsk'` → `'vsms'` for vector masks

**Large Additional Info Keys:**
- Identified by `largeAdditionalInfoKeys` array
- Includes: `'LMsk'`, `'Lr16'`, `'Lr32'`, `'Layr'`, `'Mt16'`, `'Mt32'`, `'Mtrn'`, `'Alph'`, `'FMsk'`, `'lnk2'`, `'FEid'`, `'FXid'`, `'PxSD'`

**Sources:** [src/psdWriter.ts:252](), [src/psdWriter.ts:487-488](), [src/psdWriter.ts:173-198](), [src/helpers.ts:25-28]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/descriptor.ts](src/descriptor.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)

</details>



This document details the core data structures that represent Photoshop Document (PSD) elements in the ag-psd library. It covers the primary interfaces, types, and their relationships that form the foundation for representing PSD files in memory. For information about reading PSD files, see [Reading PSD Files](#4.1). For information about writing PSD files, see [Writing PSD Files](#4.2).

## Overview of Core Data Structures

The ag-psd library defines a set of TypeScript interfaces and types that represent the various components of a PSD file. These structures enable working with PSD files programmatically, allowing you to manipulate layers, properties, and content.

### Primary Data Structure Hierarchy

```mermaid
classDiagram
    class Psd {
        +width: number
        +height: number
        +channels: number
        +bitsPerChannel: number
        +colorMode: ColorMode
        +children: Layer[]
        +imageResources: ImageResources
        +linkedFiles: LinkedFile[]
        +canvas/imageData
    }
    
    class Layer {
        +top, left, bottom, right: number
        +blendMode: string
        +opacity: number
        +hidden: boolean
        +name: string
        +id: number
        +children: Layer[]
    }
    
    class GroupLayer {
        +children: Layer[]
        +opened: boolean
    }
    
    class StandardLayer {
        +canvas: HTMLCanvasElement
        +imageData: PixelData
    }
    
    class LayerWithMask {
        +mask: LayerMaskData
    }
    
    class TextLayer {
        +text: LayerTextData
    }
    
    class VectorLayer {
        +vectorMask: LayerVectorMask
        +vectorFill: VectorContent
        +vectorStroke: object
    }
    
    class SmartObjectLayer {
        +placedLayer: PlacedLayer
    }
    
    class AdjustmentLayerType {
        +adjustment: AdjustmentLayer
    }
    
    class ImageResources {
        +resolutionInfo: ResolutionInfo
        +thumbnail: HTMLCanvasElement
        +layerComps: LayerComp[]
        +globalAngle: number
        +globalAltitude: number
    }
    
    Psd "1" *-- "many" Layer : children
    Psd "1" *-- "1" ImageResources : imageResources
    Psd "1" o-- "many" LinkedFile : linkedFiles
    
    Layer <|-- GroupLayer
    Layer <|-- StandardLayer
    Layer <|-- LayerWithMask
    Layer <|-- TextLayer
    Layer <|-- VectorLayer
    Layer <|-- SmartObjectLayer
    Layer <|-- AdjustmentLayerType
    
    GroupLayer "1" *-- "many" Layer : children
```

Sources: [src/psd.ts:1698-1743]()

## PSD Document Structure

The main container for all PSD data is the `Psd` interface, which represents an entire Photoshop document.

### Psd Interface Properties

| Property | Type | Description |
|----------|------|-------------|
| `width` | number | Document width in pixels |
| `height` | number | Document height in pixels |
| `channels` | number | Number of color channels |
| `bitsPerChannel` | number | Bits per color channel (usually 8) |
| `colorMode` | ColorMode | Document color mode (RGB, CMYK, etc.) |
| `children` | Layer[] | Root layers and groups |
| `canvas` | HTMLCanvasElement | Composite image (browser environment) |
| `imageData` | PixelData | Alternative to canvas for raw pixel data |
| `imageResources` | ImageResources | Document-wide settings and resources |
| `linkedFiles` | LinkedFile[] | Files linked in smart objects |
| `artboards` | object | Global artboard settings |
| `annotations` | Annotation[] | Document annotations |

Sources: [src/psd.ts:1718-1743]()

### Color Modes

The `ColorMode` enum defines the supported color modes:

```mermaid
graph TD
    subgraph "ColorMode Enum"
        CM["ColorMode"] --> CM0["Bitmap = 0"]
        CM --> CM1["Grayscale = 1"]
        CM --> CM2["Indexed = 2"]
        CM --> CM3["RGB = 3"]
        CM --> CM4["CMYK = 4"]
        CM --> CM7["Multichannel = 7"]
        CM --> CM8["Duotone = 8"]
        CM --> CM9["Lab = 9"]
    end
```

Sources: [src/psd.ts:7-16]()

## Layer Structure

Layers are the fundamental building blocks of a PSD document. The `Layer` interface defines the common properties shared by all layer types.

### Layer Interface Properties

| Property | Type | Description |
|----------|------|-------------|
| `top`, `left`, `bottom`, `right` | number | Layer bounds |
| `blendMode` | BlendMode | Layer blend mode |
| `opacity` | number | Layer opacity (0-1) |
| `clipping` | boolean | Whether layer is clipped to the one below |
| `hidden` | boolean | Whether layer is visible or hidden |
| `name` | string | Layer name |
| `id` | number | Unique layer identifier |
| `canvas` | HTMLCanvasElement | Layer image data (browser environment) |
| `imageData` | PixelData | Alternative to canvas for raw pixel data |
| `mask` | LayerMaskData | Layer mask data if present |
| `effects` | LayerEffectsInfo | Layer effects/styles |
| `children` | Layer[] | Child layers (for groups) |

Sources: [src/psd.ts:1698-1716]()

### Layer Type Detection

Layers can be of different types in Photoshop. The type is determined by the presence of specific properties:

```mermaid
graph TD
    Layer["Layer"] --> GroupTest{"has children[]?"}
    GroupTest -->|Yes| GroupLayer["Group Layer"]
    GroupTest -->|No| LayerTypeCheck
    
    LayerTypeCheck --> TextTest{"has text?"}
    TextTest -->|Yes| TextLayer["Text Layer"]
    TextTest -->|No| AdjustmentTest
    
    AdjustmentTest{"has adjustment?"}
    AdjustmentTest -->|Yes| AdjLayer["Adjustment Layer"]
    AdjustmentTest -->|No| PlacedTest
    
    PlacedTest{"has placedLayer?"}
    PlacedTest -->|Yes| SmartObj["Smart Object Layer"]
    PlacedTest -->|No| VectorTest
    
    VectorTest{"has vectorMask?"}
    VectorTest -->|Yes| VectorLayer["Vector Layer"]
    VectorTest -->|No| StandardLayer["Standard Bitmap Layer"]
```

Sources: [README_PSD.md:156-196]()

## Specialized Layer Data Structures

The library includes specialized interfaces for different layer types and additional layer information.

### Layer Mask Data

The `LayerMaskData` interface represents a layer mask:

```typescript
interface LayerMaskData {
    top?: number;
    left?: number;
    bottom?: number;
    right?: number;
    defaultColor?: number;
    disabled?: boolean;
    positionRelativeToLayer?: boolean;
    fromVectorData?: boolean;
    userMaskDensity?: number;
    userMaskFeather?: number;
    vectorMaskDensity?: number;
    vectorMaskFeather?: number;
    canvas?: HTMLCanvasElement;
    imageData?: PixelData;
}
```

Sources: [src/psd.ts:234-249]()

### Text Layer Data

The `LayerTextData` interface represents text layer content and formatting:

```typescript
interface LayerTextData {
    text: string;
    transform?: number[];
    antiAlias?: AntiAlias;
    gridding?: TextGridding;
    orientation?: Orientation;
    warp?: Warp;
    style?: TextStyle;
    styleRuns?: TextStyleRun[];
    paragraphStyle?: ParagraphStyle;
    paragraphStyleRuns?: ParagraphStyleRun[];
    // ... additional text properties
}
```

Sources: [src/psd.ts:425-459]()

### Layer Effects

The `LayerEffectsInfo` interface contains layer styles and effects:

```typescript
interface LayerEffectsInfo {
    disabled?: boolean;
    scale?: number;
    dropShadow?: LayerEffectShadow[];
    innerShadow?: LayerEffectShadow[];
    outerGlow?: LayerEffectsOuterGlow;
    innerGlow?: LayerEffectInnerGlow;
    bevel?: LayerEffectBevel;
    solidFill?: LayerEffectSolidFill[];
    satin?: LayerEffectSatin;
    stroke?: LayerEffectStroke[];
    gradientOverlay?: LayerEffectGradientOverlay[];
    patternOverlay?: LayerEffectPatternOverlay;
}
```

Sources: [src/psd.ts:211-224]()

### Vector Layer Data

Vector layers use the `LayerVectorMask` interface to define vector paths:

```typescript
interface LayerVectorMask {
    invert?: boolean;
    notLink?: boolean;
    disable?: boolean;
    fillStartsWithAllPixels?: boolean;
    clipboard?: {
        top: number;
        left: number;
        bottom: number;
        right: number;
        resolution: number;
    };
    paths: BezierPath[];
}
```

Sources: [src/psd.ts:1269-1282]()

### Smart Object (Placed Layer) Data

The `PlacedLayer` interface represents smart objects:

```typescript
interface PlacedLayer {
    id: string;
    placed?: string;
    type: PlacedLayerType;
    transform: number[];
    nonAffineTransform?: number[];
    width?: number;
    height?: number;
    resolution?: UnitsValue;
    warp?: Warp;
    crop?: number;
    comp?: number;
    compInfo?: { compID: number; originalCompID: number; };
    filter?: PlacedLayerFilter;
}
```

Sources: [src/psd.ts:1218-1238]()

## Adjustment Layers

Adjustment layers are represented by the `AdjustmentLayer` type, which is a union of various adjustment types:

```mermaid
graph TD
    AdjLayer["AdjustmentLayer"] --> Brightness["BrightnessAdjustment"]
    AdjLayer --> Levels["LevelsAdjustment"]
    AdjLayer --> Curves["CurvesAdjustment"]
    AdjLayer --> Exposure["ExposureAdjustment"]
    AdjLayer --> Vibrance["VibranceAdjustment"]
    AdjLayer --> HueSat["HueSaturationAdjustment"]
    AdjLayer --> ColorBal["ColorBalanceAdjustment"]
    AdjLayer --> BnW["BlackAndWhiteAdjustment"]
    AdjLayer --> Photo["PhotoFilterAdjustment"]
    AdjLayer --> Channel["ChannelMixerAdjustment"]
    AdjLayer --> CLookup["ColorLookupAdjustment"]
    AdjLayer --> Invert["InvertAdjustment"]
    AdjLayer --> Posterize["PosterizeAdjustment"]
    AdjLayer --> Threshold["ThresholdAdjustment"]
    AdjLayer --> Gradient["GradientMapAdjustment"]
    AdjLayer --> Selective["SelectiveColorAdjustment"]
```

Sources: [src/psd.ts:1241-1246]()

Each adjustment type has its own structure with specific properties:

| Adjustment Type | Key Properties |
|-----------------|----------------|
| `BrightnessAdjustment` | brightness, contrast, useLegacy |
| `LevelsAdjustment` | rgb, red, green, blue (each channel has shadow/highlight inputs and outputs) |
| `CurvesAdjustment` | rgb, red, green, blue (each channel has curve points) |
| `ExposureAdjustment` | exposure, offset, gamma |
| `VibranceAdjustment` | vibrance, saturation |
| `HueSaturationAdjustment` | master, reds, yellows, greens, etc. (each with hue, saturation, lightness) |
| `ColorBalanceAdjustment` | shadows, midtones, highlights (each with color balance values) |

Sources: [src/psd.ts:514-709](), [test/read/adjustment-layers/data.json:313-1428]()

## Image Resources

The `ImageResources` interface contains document-wide settings and metadata.

### Key Image Resource Properties

| Property | Type | Description |
|----------|------|-------------|
| `layerState` | number | Active layer state |
| `layerSelectionIds` | number[] | IDs of selected layers |
| `globalAngle` | number | Global light angle for layer effects |
| `globalAltitude` | number | Global light altitude for layer effects |
| `resolutionInfo` | object | Document resolution information |
| `thumbnail` | HTMLCanvasElement | Document thumbnail |
| `printScale` | object | Print scaling options |
| `printInformation` | object | Printing settings |
| `layerComps` | object | Layer compositions |
| `slices` | object[] | Document slices |
| `gridAndGuidesInformation` | object | Grids and guides |

Sources: [src/psd.ts:1494-1674]()

## Common Utility Types

The library defines several utility types used throughout the data structures.

### Color Types

PSD files support multiple color formats, represented by the `Color` type:

```mermaid
graph TD
    Color["Color (Union Type)"] --> RGBA["RGBA<br>r,g,b,a: 0-255"]
    Color --> RGB["RGB<br>r,g,b: 0-255"]
    Color --> FRGB["FRGB<br>fr,fg,fb: 0-1+"]
    Color --> HSB["HSB<br>h,s,b: 0-1"]
    Color --> CMYK["CMYK<br>c,m,y,k: 0-255"]
    Color --> LAB["LAB<br>l: 0-1, a,b: -1 to 1"]
    Color --> Grayscale["Grayscale<br>k: 0-255"]
```

Sources: [src/psd.ts:25-32]()

### Blend Modes

The `BlendMode` type represents layer blending modes:

```typescript
export type BlendMode = 'pass through' | 'normal' | 'dissolve' | 'darken' | 'multiply' |
    'color burn' | 'linear burn' | 'darker color' | 'lighten' | 'screen' | 'color dodge' |
    'linear dodge' | 'lighter color' | 'overlay' | 'soft light' | 'hard light' |
    'vivid light' | 'linear light' | 'pin light' | 'hard mix' | 'difference' | 'exclusion' |
    'subtract' | 'divide' | 'hue' | 'saturation' | 'color' | 'luminosity';
```

Sources: [src/psd.ts:1-5]()

### Units and Measurements

The `UnitsValue` interface represents values with specific measurement units:

```typescript
interface UnitsValue {
    units: Units;
    value: number;
}

type Units = 'Pixels' | 'Points' | 'Picas' | 'Millimeters' | 'Centimeters' | 'Inches' | 'None' | 'Density';
```

Sources: [src/psd.ts:507-512]()

## Pixel Data

The library provides data structures for representing raw pixel data:

```typescript
export type PixelArray = Uint8ClampedArray | Uint8Array | Uint16Array | Float32Array;

export interface PixelData {
    data: PixelArray; // type depends on document bit depth
    width: number;
    height: number;
}
```

Sources: [src/psd.ts:226-232]()

## Data Structure Relationships

The following diagram illustrates how these data structures relate to the actual components in a Photoshop document:

```mermaid
graph TD
    subgraph "Photoshop Document Visual"
        PSDFile["PSD File"]
        DocCanvas["Document Canvas"]
        LayerPanel["Layers Panel"]
        LayerStack["Layer Stack"]
        Layer1["Layer 1"]
        Group1["Group Folder"]
        Layer2["Layer 2 (in group)"]
        AdjLayer["Adjustment Layer"]
        TextLayer["Text Layer"]
        Properties["Properties Panel"]
        Effects["Layer Effects"]
    end
    
    subgraph "AG-PSD Data Structures"
        PsdInterface["Psd interface"]
        CanvasData["canvas/imageData"]
        ChildrenArray["children[]"]
        LayerInterface["Layer interface"]
        GroupInterface["Layer with children[]"]
        NestedLayer["Layer (nested)"]
        AdjustmentType["Layer with adjustment"]
        TextData["Layer with text"]
        LayerProps["Layer properties"]
        EffectsInfo["LayerEffectsInfo"]
    end
    
    PSDFile --> PsdInterface
    DocCanvas --> CanvasData
    LayerPanel --> ChildrenArray
    LayerStack --> ChildrenArray
    Layer1 --> LayerInterface
    Group1 --> GroupInterface
    Layer2 --> NestedLayer
    AdjLayer --> AdjustmentType
    TextLayer --> TextData
    Properties --> LayerProps
    Effects --> EffectsInfo
```

Sources: [src/psd.ts:1698-1743](), [README_PSD.md:7-130]()

## Conclusion

The data structures defined in the ag-psd library provide a comprehensive representation of PSD files in memory. These structures enable programmatic access to all aspects of a Photoshop document, including layers, effects, text, vectors, and document-wide settings.

Understanding these data structures is essential for working with the library's reading and writing functions effectively. For information on using these structures with the library's API, see [Reading PSD Files](#4.1) and [Writing PSD Files](#4.2).

---

# Page: Layer Processing

# Layer Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)

</details>



## Purpose and Scope

Layer Processing encompasses the systems responsible for reading, writing, and managing layer properties in PSD files. This includes the InfoHandler architecture that processes 60+ different layer property types such as text data, effects, vector content, masks, adjustments, smart objects, and metadata.

For information about document-level metadata (thumbnails, resolution, layer comps, animations), see [Image Resources](#6). For the underlying binary serialization format used by many handlers, see [Descriptor System](#7).

## InfoHandler Architecture

The layer processing system is built around an extensible handler architecture. Each layer property type (text, effects, masks, etc.) is managed by a registered `InfoHandler` that knows how to read and write that property.

**Handler Interface Structure**

```mermaid
graph TB
    InfoHandler["InfoHandler Interface"]
    
    InfoHandler --> key["key: string<br/>(e.g., 'TySh', 'lmfx', 'vmsk')"]
    InfoHandler --> has["has(target)<br/>Check if property exists"]
    InfoHandler --> read["read(reader, target, left, psd)<br/>Parse from binary"]
    InfoHandler --> write["write(writer, target, psd, options)<br/>Serialize to binary"]
    
    key --> examples["Examples:<br/>'TySh' = Text Layer<br/>'lmfx' = Multi Effects<br/>'vmsk' = Vector Mask<br/>'PlLd' = Placed Layer"]
    
    has --> check["Returns boolean<br/>target.text !== undefined"]
    read --> parse["Reads bytes using PsdReader<br/>Populates target properties"]
    write --> serialize["Writes bytes using PsdWriter<br/>From target properties"]
```

Sources: [src/additionalInfo.ts:22-27](), [src/additionalInfo.ts:33-37]()

**Handler Registry System**

The library maintains two parallel data structures for handler management:

| Structure | Type | Purpose |
|-----------|------|---------|
| `infoHandlers` | `InfoHandler[]` | Array for iteration during write operations |
| `infoHandlersMap` | `{ [key: string]: InfoHandler }` | Map for O(1) lookup during read operations |

Handlers are registered using `addHandler()` which populates both structures:

```mermaid
graph LR
    addHandler["addHandler(key, has, read, write)"]
    
    addHandler --> array["infoHandlers.push(handler)"]
    addHandler --> map["infoHandlersMap[key] = handler"]
    
    array --> writeLoop["Used during write:<br/>iterate all handlers"]
    map --> readLookup["Used during read:<br/>lookup by key signature"]
```

Sources: [src/additionalInfo.ts:30-31](), [src/additionalInfo.ts:33-41]()

## Handler Categories

The 60+ InfoHandlers are organized by the type of layer property they manage:

```mermaid
graph TB
    subgraph "Text & Typography"
        TySh["TySh<br/>Text Layer Data"]
    end
    
    subgraph "Vector Graphics"
        SoCo["SoCo<br/>Solid Color Fill"]
        GdFl["GdFl<br/>Gradient Fill"]
        PtFl["PtFl<br/>Pattern Fill"]
        vscg["vscg<br/>Vector Fill + Stroke"]
        vstk["vstk<br/>Vector Stroke"]
        vmsk["vmsk<br/>Vector Mask"]
        vogk["vogk<br/>Vector Origination"]
    end
    
    subgraph "Effects & Filters"
        lmfx["lmfx<br/>Multi-Effect Layer"]
        lrFX["lrFX<br/>Legacy Effects"]
        lfx2["lfx2<br/>Single Effect"]
    end
    
    subgraph "Adjustments"
        brit["brit<br/>Brightness/Contrast"]
        levl["levl<br/>Levels"]
        curv["curv<br/>Curves"]
        hue2["hue2<br/>Hue/Saturation"]
        more["...12 more adjustment types"]
    end
    
    subgraph "Smart Objects"
        PlLd["PlLd<br/>Placed Layer"]
        SoLd["SoLd<br/>Smart Object Layer"]
        lnk2["lnk2<br/>Linked Files"]
        lnkE["lnkE<br/>External Links"]
    end
    
    subgraph "Layer Metadata"
        luni["luni<br/>Unicode Name"]
        lyid["lyid<br/>Layer ID"]
        lsct["lsct<br/>Section Divider"]
        lclr["lclr<br/>Layer Color"]
        lspf["lspf<br/>Protection Flags"]
        shmd["shmd<br/>Timeline/Animation"]
    end
    
    subgraph "Masks & Compositing"
        mask["Layer Mask Handlers"]
        blend["Blend Mode Handlers"]
    end
    
    TySh -.-> Page52["See Text Layers (#5.2)"]
    SoCo -.-> Page53["See Vector Layers (#5.3)"]
    lmfx -.-> Page54["See Layer Effects (#5.4)"]
    brit -.-> Page55["See Adjustment Layers (#5.5)"]
    PlLd -.-> Page56["See Smart Objects (#5.6)"]
    vmsk -.-> Page57["See Layer Masks (#5.7)"]
```

Sources: [src/additionalInfo.ts:57-1322]()

## Read Flow for Layer Properties

During PSD file reading, layer properties are processed sequentially as they appear in the file:

```mermaid
graph TB
    Start["Layer Record in PSD File"]
    
    Start --> ReadSig["Read 4-byte signature<br/>(e.g., '8BIM')"]
    ReadSig --> ReadKey["Read 4-byte key<br/>(e.g., 'TySh', 'lmfx')"]
    ReadKey --> ReadLen["Read data length"]
    
    ReadLen --> Lookup["infoHandlersMap[key]"]
    
    Lookup -->|Found| HasHandler["Handler exists"]
    Lookup -->|Not Found| Skip["skipBytes(reader, length)"]
    
    HasHandler --> CallRead["handler.read(reader, layer, left, psd)"]
    
    CallRead --> TyShExample["Example: TySh handler<br/>Reads text transform matrix<br/>Reads TextDescriptor<br/>Reads WarpDescriptor<br/>Parses EngineData<br/>Populates layer.text"]
    
    CallRead --> lmfxExample["Example: lmfx handler<br/>Reads version<br/>Reads LmfxDescriptor<br/>Parses effects structure<br/>Populates layer.effects"]
    
    TyShExample --> PopulateLayer["layer.text = {...}"]
    lmfxExample --> PopulateEffects["layer.effects = {...}"]
    
    PopulateLayer --> NextProp["Next property"]
    PopulateEffects --> NextProp
    Skip --> NextProp
    
    NextProp --> More{More properties?}
    More -->|Yes| ReadSig
    More -->|No| Complete["Layer fully populated"]
```

Sources: [src/psdReader.ts]() (readLayerInfo function), [src/additionalInfo.ts:18-20]()

## Write Flow for Layer Properties

During PSD file writing, the system iterates through all registered handlers to determine which properties to write:

```mermaid
graph TB
    Start["Layer to write"]
    
    Start --> Iterate["for (const handler of infoHandlers)"]
    
    Iterate --> CheckHas["if (handler.has(layer))"]
    
    CheckHas -->|false| NextHandler["Continue to next handler"]
    CheckHas -->|true| WriteHeader["Write signature '8BIM'<br/>Write key (handler.key)<br/>Reserve space for length"]
    
    WriteHeader --> CallWrite["handler.write(writer, layer, psd, options)"]
    
    CallWrite --> TyShWrite["Example: TySh handler<br/>Write version (1)<br/>Write transform matrix<br/>Serialize TextDescriptor<br/>Serialize WarpDescriptor<br/>Write bounds"]
    
    CallWrite --> lmfxWrite["Example: lmfx handler<br/>Write version (0)<br/>Serialize effects to descriptor<br/>Write descriptor"]
    
    TyShWrite --> FillLength["Update length field<br/>with actual bytes written"]
    lmfxWrite --> FillLength
    
    FillLength --> NextHandler
    
    NextHandler --> More{More handlers?}
    More -->|Yes| Iterate
    More -->|No| Complete["All properties written"]
```

Sources: [src/psdWriter.ts]() (writeLayerInfo function), [src/additionalInfo.ts:20](), [src/additionalInfo.ts:33-37]()

## LayerAdditionalInfo Structure

The `LayerAdditionalInfo` interface serves as the base for both `Layer` and `Psd` interfaces, allowing shared properties:

```mermaid
graph TB
    LAI["LayerAdditionalInfo<br/>(Base Interface)"]
    
    LAI --> Basic["Basic Properties<br/>name, id, version<br/>nameSource"]
    LAI --> Effects["effects: LayerEffectsInfo<br/>Multi-effect support"]
    LAI --> Text["text: LayerTextData<br/>Typography & styling"]
    LAI --> Vector["vectorFill: VectorContent<br/>vectorStroke<br/>vectorMask: LayerVectorMask"]
    LAI --> Masks["mask: LayerMaskData<br/>realMask: LayerMaskData"]
    LAI --> Adjustment["adjustment: AdjustmentLayer<br/>16 adjustment types"]
    LAI --> Smart["placedLayer: PlacedLayer<br/>Smart object data"]
    LAI --> Meta["timestamp, timeline<br/>animationFrames, comps<br/>artboard, protected"]
    
    Layer["Layer Interface"]
    Psd["Psd Interface"]
    
    LAI -.-> Layer
    LAI -.-> Psd
    
    Layer --> LayerSpecific["Layer-specific:<br/>top, left, bottom, right<br/>blendMode, opacity<br/>canvas, imageData<br/>children: Layer[]"]
    
    Psd --> PsdSpecific["Document-specific:<br/>width, height<br/>colorMode, bitsPerChannel<br/>imageResources<br/>linkedFiles"]
```

Sources: [src/psd.ts:1359-1515](), [src/psd.ts:1760-1779](), [src/psd.ts:1781-1806]()

## Handler Registration Pattern

Handlers are registered at module load time using a consistent pattern:

```mermaid
graph LR
    Pattern["Handler Registration Pattern"]
    
    Pattern --> Step1["addHandler(<br/>  key,<br/>  hasMethod,<br/>  readMethod,<br/>  writeMethod<br/>)"]
    
    Step1 --> Key["key: '4-char code'<br/>e.g., 'TySh', 'lmfx'"]
    Step1 --> Has["has: (target) => boolean<br/>Usually: hasKey('propertyName')"]
    Step1 --> Read["read: (reader, target, left, psd) => void<br/>Parses binary data"]
    Step1 --> Write["write: (writer, target, psd, options) => void<br/>Serializes to binary"]
    
    Has --> Helper["hasKey helper:<br/>returns (target) =><br/>  target[key] !== undefined"]
```

**Example: Text Layer Handler Registration**

```
addHandler(
  'TySh',                    // key: Text layer signature
  hasKey('text'),           // has: checks if layer.text exists
  (reader, target, ...) => { // read: parses text data
    // Read transform matrix
    // Read TextDescriptor
    // Read WarpDescriptor  
    // Parse EngineData
    // Populate target.text
  },
  (writer, target) => {      // write: serializes text data
    // Write version
    // Write transform matrix
    // Serialize TextDescriptor
    // Serialize WarpDescriptor
    // Write bounds
  }
)
```

Sources: [src/additionalInfo.ts:33-37](), [src/additionalInfo.ts:43-45](), [src/additionalInfo.ts:57-150]()

## Handler Aliases

Some handlers share the same implementation but use different 4-byte keys:

```mermaid
graph LR
    Alias["addHandlerAlias(key, targetKey)"]
    
    Alias --> Example1["'vsms' -> 'vmsk'<br/>Both vector mask variants"]
    Alias --> Example2["'lsdk' -> 'lsct'<br/>Deep nesting section divider"]
    
    Example1 --> Impl["infoHandlersMap['vsms'] =<br/>infoHandlersMap['vmsk']"]
```

This allows multiple PSD format keys to use the same handler implementation.

Sources: [src/additionalInfo.ts:39-41](), [src/additionalInfo.ts:357-358](), [src/additionalInfo.ts:635]()

## Integration with Descriptor System

Many handlers use the descriptor serialization system for complex data structures:

| Handler | Descriptor Usage |
|---------|------------------|
| `TySh` | `TextDescriptor`, `WarpDescriptor` |
| `lmfx` | `LmfxDescriptor` (effects) |
| `SoCo/GdFl/PtFl` | Vector content descriptors |
| `vstk` | `StrokeDescriptor` |
| `vogk` | `VogkDescriptor` (vector origination) |
| `PlLd/SoLd` | Smart object descriptors |
| `shmd` | `TimelineDescriptor`, `FrameListDescriptor` |

The descriptor system provides bidirectional serialization between binary data and JavaScript objects. See [Descriptor System](#7) for details.

Sources: [src/additionalInfo.ts:7]() (descriptor imports), [src/additionalInfo.ts:67](), [src/additionalInfo.ts:159](), [src/additionalInfo.ts:528]()

## Summary

The layer processing subsystem provides:

1. **Extensibility**: New layer property types can be added by registering new handlers
2. **Separation of Concerns**: Each property type has its own isolated handler
3. **Bidirectional Processing**: Symmetric read/write operations for all properties
4. **Shared Infrastructure**: Common patterns (hasKey, descriptor serialization) reduce code duplication
5. **Type Safety**: TypeScript interfaces ensure correct property structure

The handler architecture allows ag-psd to support the full complexity of PSD files while maintaining clean, modular code organization.

---

# Page: Additional Layer Information

# Additional Layer Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/psdReader.ts](src/psdReader.ts)
- [src/psdWriter.ts](src/psdWriter.ts)

</details>



## Purpose and Scope

Additional Layer Information is the extensibility system that manages layer-level properties in PSD files. This system uses a handler registry pattern to parse and serialize over 60 different types of layer metadata, including text properties, effects, masks, vector content, adjustments, and smart object data. Each property type is identified by a unique 4-character key (e.g., `TySh` for text, `lmfx` for effects, `vmsk` for vector masks) and processed by a registered handler.

For document-level metadata (thumbnails, resolution, layer comps, timeline), see [Image Resources](#6). For details on specific layer types, see [Text Layers](#5.2), [Vector Layers](#5.3), [Layer Effects](#5.4), [Adjustment Layers](#5.5), [Smart Objects](#5.6), and [Layer Masks](#5.7).

Sources: [src/additionalInfo.ts:1-50]()

## Handler Architecture

The system is built around the `InfoHandler` interface, which defines a consistent contract for all layer property handlers. Handlers are registered in two parallel data structures: an array for sequential iteration during writing, and a map for O(1) lookup during reading.

```mermaid
graph TB
    subgraph "Registration System"
        ADD_HANDLER["addHandler()"]
        ADD_ALIAS["addHandlerAlias()"]
    end
    
    subgraph "Storage Structures"
        HANDLERS_ARRAY["infoHandlers: InfoHandler[]<br/>Sequential access for writing"]
        HANDLERS_MAP["infoHandlersMap: {[key: string]: InfoHandler}<br/>O(1) lookup for reading"]
    end
    
    subgraph "InfoHandler Interface"
        INTERFACE["InfoHandler<br/>━━━━━━━━━━━━━━━━<br/>key: string<br/>has: HasMethod<br/>read: ReadMethod<br/>write: WriteMethod"]
    end
    
    subgraph "Handler Implementations"
        TYSH["TySh Handler<br/>Text layers"]
        LMFX["lmfx Handler<br/>Multi-effects"]
        VMSK["vmsk Handler<br/>Vector masks"]
        SOCO["SoCo Handler<br/>Solid color fill"]
        PLLD["PlLd Handler<br/>Placed layers"]
        VOGK["vogk Handler<br/>Vector origination"]
        MORE["...60+ handlers"]
    end
    
    ADD_HANDLER --> HANDLERS_ARRAY
    ADD_HANDLER --> HANDLERS_MAP
    ADD_ALIAS --> HANDLERS_MAP
    
    HANDLERS_ARRAY --> INTERFACE
    HANDLERS_MAP --> INTERFACE
    
    INTERFACE --> TYSH
    INTERFACE --> LMFX
    INTERFACE --> VMSK
    INTERFACE --> SOCO
    INTERFACE --> PLLD
    INTERFACE --> VOGK
    INTERFACE --> MORE
```

Sources: [src/additionalInfo.ts:22-41](), [src/additionalInfo.ts:18-27]()

## InfoHandler Interface

Each handler implements four required properties that define its behavior:

| Property | Type | Purpose |
|----------|------|---------|
| `key` | `string` | 4-character identifier (e.g., `'TySh'`, `'lmfx'`, `'vmsk'`) |
| `has` | `HasMethod` | Returns `true` if target object has this property type |
| `read` | `ReadMethod` | Parses binary data and populates target object |
| `write` | `WriteMethod` | Serializes target object property to binary data |

```mermaid
graph LR
    subgraph "InfoHandler Contract"
        KEY["key: string<br/>Unique 4-char ID"]
        HAS["has(target)<br/>Check existence"]
        READ["read(reader, target, left, psd)<br/>Parse from binary"]
        WRITE["write(writer, target, psd, options)<br/>Serialize to binary"]
    end
    
    KEY -.-> HAS
    HAS -.-> READ
    HAS -.-> WRITE
```

**Method Signatures:**

```typescript
type HasMethod = (target: LayerAdditionalInfo) => boolean;

type ReadMethod = (
    reader: PsdReader,
    target: LayerAdditionalInfo,
    left: () => number,
    psd: Psd,
    imageResources: InternalImageResources
) => void;

type WriteMethod = (
    writer: PsdWriter,
    target: LayerAdditionalInfo,
    psd: Psd,
    options: ExtendedWriteOptions
) => void;
```

Sources: [src/additionalInfo.ts:18-27](), [src/additionalInfo.ts:13-16]()

## Registration System

Handlers are registered using `addHandler()` or aliased with `addHandlerAlias()`. Registration occurs at module load time as each handler is defined. The system maintains both sequential (array) and indexed (map) access to support different access patterns during read and write operations.

```mermaid
graph TB
    subgraph "Handler Registration Flow"
        DEFINE["Handler Definition<br/>addHandler('TySh', has, read, write)"]
        CREATE["Create InfoHandler object<br/>{key, has, read, write}"]
        PUSH["Push to infoHandlers array"]
        INDEX["Index in infoHandlersMap[key]"]
    end
    
    subgraph "Alias Registration"
        ALIAS["addHandlerAlias('vsms', 'vmsk')"]
        REUSE["Reuse existing handler<br/>infoHandlersMap['vsms'] = infoHandlersMap['vmsk']"]
    end
    
    DEFINE --> CREATE
    CREATE --> PUSH
    CREATE --> INDEX
    
    ALIAS --> REUSE
    REUSE -.->|"References same handler"| INDEX
```

**Registration Example:**

```typescript
// Basic registration
addHandler(
    'TySh',                           // key
    hasKey('text'),                   // has method
    (reader, target, left) => { ... },  // read method
    (writer, target) => { ... }       // write method
);

// Alias registration (vsms and vmsk use same handler)
addHandlerAlias('vsms', 'vmsk');
```

Sources: [src/additionalInfo.ts:33-41](), [src/additionalInfo.ts:57-150]()

## Read Pipeline Integration

During PSD file reading, the system iterates through additional layer information sections in the binary data. For each section, it looks up the handler by key and invokes the `read` method to populate the target object.

```mermaid
graph TB
    READ_PSD["readAdditionalLayerInfo()<br/>src/psdReader.ts:749"]
    
    READ_SIG["readSignature()<br/>Read 4-char signature"]
    READ_KEY["readSignature()<br/>Read 4-char key"]
    
    LOOKUP["handler = infoHandlersMap[key]<br/>O(1) lookup"]
    
    HAS_HANDLER{"Handler<br/>exists?"}
    
    INVOKE_READ["handler.read(reader, target, left, psd, imageResources)<br/>Parse binary data"]
    
    SKIP["skipBytes()<br/>Unknown handler"]
    
    UPDATE_TARGET["Populate target object<br/>e.g., target.text = {...}"]
    
    READ_PSD --> READ_SIG
    READ_SIG --> READ_KEY
    READ_KEY --> LOOKUP
    LOOKUP --> HAS_HANDLER
    
    HAS_HANDLER -->|"Yes"| INVOKE_READ
    HAS_HANDLER -->|"No"| SKIP
    
    INVOKE_READ --> UPDATE_TARGET
```

**Read Invocation Code:**

```typescript
// From readAdditionalLayerInfo in psdReader.ts
const sig = realignWithSignature(reader, isValidAdditionalInfoSignature);
const key = readSignature(reader);

readSection(reader, 2, left => {
    const handler = infoHandlersMap[key];
    
    if (handler) {
        handler.read(reader, target, left, psd, imageResources);
    } else {
        skipBytes(reader, left());
    }
});
```

Sources: [src/psdReader.ts:749-775](), [src/additionalInfo.ts:30-31]()

## Write Pipeline Integration

During PSD file writing, the system iterates through all registered handlers in the `infoHandlers` array. For each handler, it checks if the target has that property using the `has` method, then invokes `write` to serialize it.

```mermaid
graph TB
    WRITE_INFO["writeAdditionalLayerInfo()<br/>src/psdWriter.ts:482"]
    
    ITERATE["for (const handler of infoHandlers)"]
    
    CHECK_HAS["if (handler.has(target))"]
    
    DETERMINE_SIZE["Determine section size<br/>large = psb && largeAdditionalInfoKeys.includes(key)"]
    
    WRITE_SIG["writeSignature('8BIM' or '8B64')"]
    WRITE_KEY["writeSignature(handler.key)"]
    
    WRITE_SECTION["writeSection()"]
    
    INVOKE_WRITE["handler.write(writer, target, psd, options)<br/>Serialize to binary"]
    
    NEXT{"More<br/>handlers?"}
    
    WRITE_INFO --> ITERATE
    ITERATE --> CHECK_HAS
    
    CHECK_HAS -->|"true"| DETERMINE_SIZE
    CHECK_HAS -->|"false"| NEXT
    
    DETERMINE_SIZE --> WRITE_SIG
    WRITE_SIG --> WRITE_KEY
    WRITE_KEY --> WRITE_SECTION
    WRITE_SECTION --> INVOKE_WRITE
    
    INVOKE_WRITE --> NEXT
    NEXT -->|"Yes"| CHECK_HAS
```

**Write Invocation Code:**

```typescript
// From writeAdditionalLayerInfo in psdWriter.ts
for (const handler of infoHandlers) {
    if (handler.has(target)) {
        const large = options.psb && largeAdditionalInfoKeys.indexOf(handler.key) !== -1;
        
        writeSignature(writer, large ? '8B64' : '8BIM');
        writeSignature(writer, handler.key);
        
        writeSection(writer, fourBytes ? 4 : 2, () => {
            handler.write(writer, target, psd, options);
        });
    }
}
```

Sources: [src/psdWriter.ts:482-503](), [src/additionalInfo.ts:30]()

## Handler Categories

The 60+ registered handlers fall into several functional categories:

| Category | Handler Keys | Purpose |
|----------|--------------|---------|
| **Text** | `TySh` | Text layer content, styling, transformation |
| **Effects** | `lmfx`, `lrFX`, `lfx2` | Layer effects (multi-effect, legacy, extended) |
| **Vector Content** | `SoCo`, `GdFl`, `PtFl`, `vscg` | Solid color, gradient, pattern, vector fill+stroke |
| **Vector Masks** | `vmsk`, `vsms`, `vogk` | Vector mask paths, origination data |
| **Smart Objects** | `PlLd`, `SoLd` | Placed layer metadata, filters, transformations |
| **Linked Files** | `lnk2`, `lnkE` | External file references |
| **Adjustments** | `brit`, `levl`, `curv`, `hue2`, etc. | 16 adjustment layer types |
| **Metadata** | `luni`, `lyid`, `lsct`, `lclr` | Layer name, ID, section divider, color label |
| **Masking** | `lmgm`, `knko` | Layer mask as global mask, knockout |
| **Protection** | `lspf`, `clbl`, `infx` | Layer protection flags, blending options |
| **Animation** | `shmd` | Timeline, animation frames, layer comps |
| **Artboards** | `artb`, `sn2P` | Artboard metadata, aligned rendering |

Sources: [src/additionalInfo.ts:57-979]()

## Common Handler Patterns

### Pattern 1: Simple Property Handlers

Handlers for simple properties that map directly to LayerAdditionalInfo fields:

```typescript
// luni - Layer Unicode Name
addHandler(
    'luni',
    hasKey('name'),  // Check if target.name exists
    (reader, target, left) => {
        const length = readUint32(reader);
        target.name = readUnicodeStringWithLength(reader, length);
        skipBytes(reader, left());  // Skip remaining bytes
    },
    (writer, target) => {
        writeUnicodeString(writer, target.name!);
    }
);
```

Sources: [src/additionalInfo.ts:558-580]()

### Pattern 2: Descriptor-Based Handlers

Handlers that use Photoshop's descriptor serialization format:

```typescript
// TySh - Text Layer
addHandler(
    'TySh',
    hasKey('text'),
    (reader, target, leftBytes) => {
        readInt16(reader); // version
        const transform = [/* read 6 floats */];
        readInt16(reader); // text version
        
        const text: TextDescriptor = readVersionAndDescriptor(reader);
        const warp: WarpDescriptor = readVersionAndDescriptor(reader);
        
        target.text = {
            transform,
            text: text['Txt '].replace(/\r/g, '\n'),
            warp: parseWarp(warp),
            // ... more properties
        };
    },
    (writer, target) => {
        const textDescriptor = { /* serialize text properties */ };
        writeVersionAndDescriptor(writer, '', 'TxLr', textDescriptor);
        // ... write warp, bounds, etc.
    }
);
```

Sources: [src/additionalInfo.ts:57-150]()

### Pattern 3: Complex Binary Structure Handlers

Handlers that parse/write custom binary structures:

```typescript
// vmsk - Vector Mask
addHandler(
    'vmsk',
    hasKey('vectorMask'),
    (reader, target, left, { width, height }) => {
        readUint32(reader); // version
        target.vectorMask = { paths: [] };
        
        const flags = readUint32(reader);
        target.vectorMask.invert = (flags & 1) !== 0;
        
        readVectorMask(reader, target.vectorMask, width, height, left());
    },
    (writer, target, { width, height }) => {
        writeUint32(writer, 3); // version
        writeUint32(writer, flags);
        
        // Write path records
        for (const path of target.vectorMask!.paths) {
            writeUint16(writer, path.open ? 3 : 0);
            // ... write knots
        }
    }
);
```

Sources: [src/additionalInfo.ts:289-354]()

## Helper Utilities

The system provides common helper functions used across handlers:

| Function | Purpose |
|----------|---------|
| `hasKey(key)` | Creates a `has` method checking if `target[key] !== undefined` |
| `readLength64(reader)` | Reads 8-byte length field for large data sections |
| `writeLength64(writer, length)` | Writes 8-byte length field |
| `readBezierKnot(reader, w, h)` | Parses Bezier curve control points |
| `writeBezierKnot(writer, points, w, h)` | Serializes Bezier curve control points |
| `readVectorMask(reader, mask, w, h, size)` | Parses vector mask path data |

```mermaid
graph LR
    subgraph "Helper Functions"
        HASKEY["hasKey(key)<br/>Returns has method"]
        READ64["readLength64()<br/>Read 8-byte length"]
        WRITE64["writeLength64()<br/>Write 8-byte length"]
        READBEZ["readBezierKnot()<br/>Parse Bezier points"]
        WRITEBEZ["writeBezierKnot()<br/>Serialize Bezier"]
        READVEC["readVectorMask()<br/>Parse vector paths"]
    end
    
    HASKEY -->|"Used by"| HANDLERS["Handler Registrations"]
    READ64 -->|"Used by"| HANDLERS
    WRITE64 -->|"Used by"| HANDLERS
    READBEZ -->|"Used by"| READVEC
    WRITEBEZ -->|"Used by"| HANDLERS
    READVEC -->|"Used by"| HANDLERS
```

Sources: [src/additionalInfo.ts:43-50](), [src/additionalInfo.ts:213-230](), [src/additionalInfo.ts:234-287]()

## Handler Aliases

Some handlers are registered under multiple keys to support different PSD versions or contexts:

```typescript
// vsms is an alias for vmsk (used in PSB format)
addHandlerAlias('vsms', 'vmsk');

// lsdk is an alias for lsct (used for deeply nested layers)
addHandlerAlias('lsdk', 'lsct');
```

This allows the same handler implementation to process data stored under different keys without code duplication.

Sources: [src/additionalInfo.ts:357-358](), [src/additionalInfo.ts:635]()

## Special Considerations

### Large Format (PSB) Support

Some handlers require special handling for PSB (large document) format:

- Length fields are 8 bytes instead of 4 bytes
- Signature changes from `8BIM` to `8B64` for large keys
- Keys listed in `largeAdditionalInfoKeys` automatically use 8-byte lengths

```typescript
// During write
const large = options.psb && largeAdditionalInfoKeys.indexOf(key) !== -1;
writeSignature(writer, large ? '8B64' : '8BIM');
```

Sources: [src/psdReader.ts:754](), [src/psdWriter.ts:490-496](), [src/helpers.ts:63-66]()

### Section Alignment

Additional info sections have specific alignment requirements:

- Most sections are padded to 2-byte boundaries
- Some keys (like `Txt2`, `luni`, `vmsk`, `artb`, `vogk`, `SoLd`, etc.) use 4-byte alignment
- The `writeSection` function handles padding automatically

Sources: [src/psdWriter.ts:173-198](), [src/psdWriter.ts:492-494]()

### Error Handling

Handlers may encounter malformed data or unsupported features:

```typescript
handler.read(reader, target, left, psd, imageResources);
```

If `reader.throwForMissingFeatures` is true, exceptions propagate. Otherwise, the handler logs warnings and continues, allowing partial file recovery.

Sources: [src/psdReader.ts:760-764]()

---

# Page: Text Layers

# Text Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [initialize-canvas.js](initialize-canvas.js)
- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/index.ts](src/index.ts)
- [src/initializeCanvas.ts](src/initializeCanvas.ts)
- [src/jpeg.ts](src/jpeg.ts)
- [src/psd.ts](src/psd.ts)

</details>



This document describes the text layer subsystem in ag-psd, including the `TySh` handler, `LayerTextData` interface, engine data parsing, text styling with style runs, and text manipulation. For general information about the handler system that enables text layer processing, see [Additional Layer Information](#5.1).

## Text Layer Data Model

Text layers in PSD files are represented through the `LayerTextData` interface, which provides a comprehensive structure for text content, styling, positioning, and transformation.

### Core LayerTextData Structure

```mermaid
graph TB
    LayerTextData["LayerTextData Interface"]
    
    Content["Text Content<br/>text: string"]
    Transform["Transform & Position<br/>transform: number[6]<br/>top/left/bottom/right"]
    Rendering["Rendering Options<br/>antiAlias: AntiAlias<br/>gridding: TextGridding<br/>orientation: Orientation"]
    Styling["Text Styling<br/>style: TextStyle<br/>styleRuns: TextStyleRun[]"]
    Paragraph["Paragraph Styling<br/>paragraphStyle: ParagraphStyle<br/>paragraphStyleRuns: ParagraphStyleRun[]"]
    Warp["Warp Effect<br/>warp: Warp"]
    Shape["Shape Type<br/>shapeType: 'point' | 'box'<br/>bounds/boundingBox"]
    
    LayerTextData --> Content
    LayerTextData --> Transform
    LayerTextData --> Rendering
    LayerTextData --> Styling
    LayerTextData --> Paragraph
    LayerTextData --> Warp
    LayerTextData --> Shape
```

Sources: [src/psd.ts:425-459]()

### Text Properties

| Property | Type | Description |
|----------|------|-------------|
| `text` | `string` | Text content with `\n` for line breaks |
| `transform` | `number[6]` | 2D transform matrix [xx, xy, yx, yy, tx, ty] |
| `antiAlias` | `AntiAlias` | Anti-aliasing mode: 'none', 'sharp', 'crisp', 'strong', 'smooth', 'platform', 'platformLCD' |
| `gridding` | `TextGridding` | Grid alignment: 'none' or 'round' |
| `orientation` | `Orientation` | Text direction: 'horizontal' or 'vertical' |
| `index` | `number` | Editor index in extra editor data |
| `warp` | `Warp` | Warp transformation effect |
| `top`, `left`, `bottom`, `right` | `number` | Bounding box coordinates |
| `bounds`, `boundingBox` | `UnitsBounds` | Bounds with unit values |
| `shapeType` | `'point' \| 'box'` | Point text or area text |
| `textPath` | `TextPath` | Read-only path information |

Sources: [src/psd.ts:425-459]()

## TySh Handler - Text Layer Handler

The `TySh` handler (Text Shape) is the core InfoHandler responsible for reading and writing text layer data in PSD files.

### Handler Registration and Key

```mermaid
graph LR
    addHandler["addHandler()"]
    Key["key: 'TySh'"]
    Has["has: hasKey('text')"]
    Read["read: ReadMethod"]
    Write["write: WriteMethod"]
    
    addHandler --> Key
    addHandler --> Has
    addHandler --> Read
    addHandler --> Write
    
    infoHandlers["infoHandlers array"]
    infoHandlersMap["infoHandlersMap<br/>{ 'TySh': handler }"]
    
    addHandler --> infoHandlers
    addHandler --> infoHandlersMap
```

Sources: [src/additionalInfo.ts:57-150](), [src/additionalInfo.ts:30-37]()

### Reading Text Layers - TySh Read Method

The TySh read method parses text layer data from the PSD file format:

```mermaid
graph TB
    Start["Read TySh Section"]
    
    Version1["Read Version (must be 1)"]
    ReadTransform["Read 6 x float64<br/>Transform Matrix"]
    Version50["Read Text Version (must be 50)"]
    TextDesc["readVersionAndDescriptor()<br/>TextDescriptor"]
    Version1b["Read Warp Version (must be 1)"]
    WarpDesc["readVersionAndDescriptor()<br/>WarpDescriptor"]
    ReadBounds["Read 4 x float32<br/>Bounds (left/top/right/bottom)"]
    
    ProcessText["Process Text Content<br/>Replace \\r with \\n"]
    ParseEngine["parseEngineData()<br/>decodeEngineData()"]
    Merge["Merge engine data<br/>into LayerTextData"]
    
    Start --> Version1
    Version1 --> ReadTransform
    ReadTransform --> Version50
    Version50 --> TextDesc
    TextDesc --> Version1b
    Version1b --> WarpDesc
    WarpDesc --> ReadBounds
    ReadBounds --> ProcessText
    ProcessText --> ParseEngine
    ParseEngine --> Merge
```

Sources: [src/additionalInfo.ts:57-114]()

### Text Descriptor Structure

The `TextDescriptor` read from the PSD contains:

| Field | Type | Description |
|-------|------|-------------|
| `Txt ` | `string` | Raw text with `\r` line breaks |
| `textGridding` | `enum` | Text gridding mode encoded value |
| `Ornt` | `enum` | Orientation (horizontal/vertical) |
| `AntA` | `enum` | Anti-aliasing mode |
| `bounds` | `descriptor` | Optional text bounds |
| `boundingBox` | `descriptor` | Optional bounding box |
| `TextIndex` | `number` | Editor index |
| `EngineData` | `string` | Serialized engine data containing styles |

Sources: [src/additionalInfo.ts:67-68](), [src/descriptor.ts]()

### Writing Text Layers - TySh Write Method

The write process reverses the read operation:

```mermaid
graph TB
    Start["Write TySh Section"]
    
    WriteVer1["writeInt16(1)<br/>Version"]
    WriteTransform["Write 6 x float64<br/>Transform Matrix"]
    WriteVer50["writeInt16(50)<br/>Text Version"]
    
    BuildDesc["Build TextDescriptor<br/>Convert text \\n to \\r<br/>Encode gridding, orientation, antiAlias"]
    EncodeEngine["encodeEngineData(text)<br/>serializeEngineData()"]
    WriteTextDesc["writeVersionAndDescriptor()<br/>TextDescriptor"]
    
    WriteVer1b["writeInt16(1)<br/>Warp Version"]
    EncodeWarp["encodeWarp(warp)"]
    WriteWarpDesc["writeVersionAndDescriptor()<br/>WarpDescriptor"]
    
    WriteBounds["Write 4 x float32<br/>Bounds"]
    
    Start --> WriteVer1
    WriteVer1 --> WriteTransform
    WriteTransform --> WriteVer50
    WriteVer50 --> BuildDesc
    BuildDesc --> EncodeEngine
    EncodeEngine --> WriteTextDesc
    WriteTextDesc --> WriteVer1b
    WriteVer1b --> EncodeWarp
    EncodeWarp --> WriteWarpDesc
    WriteWarpDesc --> WriteBounds
```

Sources: [src/additionalInfo.ts:115-150]()

## Engine Data System

The engine data system stores rich text styling information in a serialized format within the PSD file.

### Engine Data Pipeline

```mermaid
graph LR
    subgraph Reading
        RawEngine["EngineData String<br/>(from TextDescriptor)"]
        Parse["parseEngineData()<br/>Parse stream format"]
        Parsed["Parsed Engine Object"]
        Decode["decodeEngineData()<br/>Convert to LayerTextData"]
        Final["LayerTextData with styles"]
    end
    
    subgraph Writing
        TextData["LayerTextData"]
        Encode["encodeEngineData()<br/>Build engine object"]
        Encoded["Engine Object"]
        Serialize["serializeEngineData()<br/>Format as stream"]
        Output["EngineData String"]
    end
    
    RawEngine --> Parse
    Parse --> Parsed
    Parsed --> Decode
    Decode --> Final
    
    TextData --> Encode
    Encode --> Encoded
    Encoded --> Serialize
    Serialize --> Output
```

Sources: [src/additionalInfo.ts:97-109](), [src/engineData.ts](), [src/text.ts:9]()

### Engine Data Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `parseEngineData()` | [src/engineData.ts]() | Parse engine data stream format to JavaScript object |
| `serializeEngineData()` | [src/engineData.ts]() | Convert JavaScript object to engine data stream format |
| `decodeEngineData()` | [src/text.ts]() | Extract `LayerTextData` fields from engine object |
| `encodeEngineData()` | [src/text.ts]() | Build engine object from `LayerTextData` |
| `decodeEngineData2()` | [src/engineData2.ts]() | Parse alternative engine data version 2 format |

Sources: [src/engineData.ts](), [src/text.ts](), [src/engineData2.ts]()

## Text Styling System

Text layers support rich formatting through style runs and paragraph style runs.

### TextStyle Properties

```mermaid
graph TB
    TextStyle["TextStyle Interface"]
    
    Font["Font Properties<br/>font: Font<br/>fontSize: number"]
    Decoration["Decorations<br/>fauxBold/fauxItalic<br/>underline/strikethrough"]
    Spacing["Spacing<br/>leading: number<br/>tracking: number<br/>kerning: number<br/>baselineShift: number"]
    Scaling["Scaling<br/>horizontalScale: number<br/>verticalScale: number"]
    Color["Colors<br/>fillColor: Color<br/>strokeColor: Color<br/>fillFlag/strokeFlag"]
    Advanced["Advanced<br/>ligatures: boolean<br/>fontCaps: number<br/>fontBaseline: number"]
    
    TextStyle --> Font
    TextStyle --> Decoration
    TextStyle --> Spacing
    TextStyle --> Scaling
    TextStyle --> Color
    TextStyle --> Advanced
```

Sources: [src/psd.ts:340-375]()

### Style Runs and Paragraph Runs

Style runs allow different formatting for different text segments:

```mermaid
graph TB
    Text["Text: 'Hello World\\nLine 2'"]
    
    StyleRuns["styleRuns: TextStyleRun[]"]
    SR1["{ length: 5,<br/>style: { fillColor: red } }"]
    SR2["{ length: 7,<br/>style: { fillColor: blue } }"]
    SR3["{ length: 6,<br/>style: { fillColor: green } }"]
    
    ParaRuns["paragraphStyleRuns:<br/>ParagraphStyleRun[]"]
    PR1["{ length: 12,<br/>style: { justification: 'left' } }"]
    PR2["{ length: 6,<br/>style: { justification: 'center' } }"]
    
    Text --> StyleRuns
    StyleRuns --> SR1
    StyleRuns --> SR2
    StyleRuns --> SR3
    
    Text --> ParaRuns
    ParaRuns --> PR1
    ParaRuns --> PR2
    
    Result["Result:<br/>'Hello' in red<br/>' World\\n' in blue<br/>'Line 2' in green<br/>First line left-justified<br/>Second line centered"]
    
    SR1 --> Result
    SR2 --> Result
    SR3 --> Result
    PR1 --> Result
    PR2 --> Result
```

Sources: [src/psd.ts:335-443]()

### ParagraphStyle Properties

| Property | Type | Description |
|----------|------|-------------|
| `justification` | `Justification` | 'left', 'right', 'center', 'justify-left', 'justify-right', 'justify-center', 'justify-all' |
| `firstLineIndent` | `number` | First line indentation |
| `startIndent` | `number` | Left margin |
| `endIndent` | `number` | Right margin |
| `spaceBefore` | `number` | Space before paragraph |
| `spaceAfter` | `number` | Space after paragraph |
| `autoHyphenate` | `boolean` | Enable automatic hyphenation |
| `hyphenatedWordSize` | `number` | Minimum word size for hyphenation |
| `wordSpacing` | `number[]` | Word spacing range [min, desired, max] |
| `letterSpacing` | `number[]` | Letter spacing range [min, desired, max] |
| `glyphSpacing` | `number[]` | Glyph scaling range [min, desired, max] |

Sources: [src/psd.ts:311-333]()

## Font Structure

```mermaid
graph LR
    Font["Font Interface"]
    
    Name["name: string<br/>(Full PostScript name<br/>e.g., 'ArialMT')"]
    Script["script?: number<br/>(Script identifier)"]
    Type["type?: number<br/>(Font type)"]
    Synthetic["synthetic?: number<br/>(Synthetic flags)"]
    
    Font --> Name
    Font --> Script
    Font --> Type
    Font --> Synthetic
```

Sources: [src/psd.ts:304-309]()

## Transform and Positioning

### Transform Matrix

Text layers use a 2D affine transformation matrix with 6 values:

```
[xx, xy, yx, yy, tx, ty]

Where:
xx, xy: Rotation and scale for x-axis
yx, yy: Rotation and scale for y-axis
tx, ty: Translation (position offset)

Identity matrix: [1, 0, 0, 1, 0, 0]
Translation only: [1, 0, 0, 1, 50, 50] (moves 50px right, 50px down)
```

Sources: [src/additionalInfo.ts:63-64](), [src/psd.ts:427]()

### Bounding Box

Text layers define bounds in multiple ways:

| Field | Type | Description |
|-------|------|-------------|
| `left`, `top`, `right`, `bottom` | `number` | Simple pixel coordinates |
| `bounds` | `UnitsBounds` | Bounds with unit specifications |
| `boundingBox` | `UnitsBounds` | Bounding box with units |
| `boxBounds` | `number[]` | For box-shaped text |

Sources: [src/psd.ts:433-455]()

## Warp Effects

Text layers can have warp effects applied through the `Warp` interface.

### Warp Structure

```mermaid
graph TB
    Warp["Warp Interface"]
    
    Style["style: WarpStyle<br/>'none', 'arc', 'bulge',<br/>'fish', 'wave', etc."]
    Value["value: number<br/>(Warp intensity)"]
    Perspective["perspective: number<br/>perspectiveOther: number"]
    Rotate["rotate: Orientation<br/>('horizontal' | 'vertical')"]
    Custom["Custom Warp<br/>bounds, uOrder, vOrder<br/>deformNumRows/Cols<br/>customEnvelopeWarp"]
    
    Warp --> Style
    Warp --> Value
    Warp --> Perspective
    Warp --> Rotate
    Warp --> Custom
```

Sources: [src/psd.ts:269-288](), [src/additionalInfo.ts:85-91]()

### Warp Encoding/Decoding

The warp data is encoded/decoded using the descriptor system:

```mermaid
graph LR
    WarpData["LayerTextData.warp"]
    
    Encode["encodeWarp(warp)<br/>Build WarpDescriptor"]
    WarpDesc["WarpDescriptor<br/>{ warpStyle, warpValue,<br/>warpPerspective,<br/>warpRotate }"]
    Write["writeVersionAndDescriptor()"]
    
    Read["readVersionAndDescriptor()"]
    Decode["Decode warp fields<br/>warpStyle.decode()<br/>Ornt.decode()"]
    
    WarpData --> Encode
    Encode --> WarpDesc
    WarpDesc --> Write
    
    Read --> Decode
    Decode --> WarpData
```

Sources: [src/additionalInfo.ts:70-91](), [src/additionalInfo.ts:117-141](), [src/descriptor.ts]()

## Text Shape Types

Text layers support two shape types:

### Point Text vs Area Text

```mermaid
graph TB
    ShapeType["shapeType"]
    
    Point["'point'<br/>Text starts at a point<br/>Expands as needed<br/>pointBase: number[]"]
    Box["'box'<br/>Text constrained to area<br/>Word wraps within bounds<br/>boxBounds: number[]"]
    
    ShapeType --> Point
    ShapeType --> Box
```

Sources: [src/psd.ts:451-453]()

## Text Grid Info

Advanced text layout includes grid information:

| Property | Type | Description |
|----------|------|-------------|
| `isOn` | `boolean` | Grid enabled |
| `show` | `boolean` | Show grid lines |
| `size` | `number` | Grid cell size |
| `leading` | `number` | Leading (line spacing) |
| `color` | `Color` | Grid line color |
| `leadingFillColor` | `Color` | Leading area fill color |
| `alignLineHeightToGridFlags` | `boolean` | Align to grid |

Sources: [src/psd.ts:382-390]()

## Reading Text Layers (Usage)

### Basic Text Layer Reading

```typescript
import { readPsd } from 'ag-psd';

const psd = readPsd(buffer);

for (const layer of psd.children || []) {
  if (layer.text) {
    console.log('Text:', layer.text.text);
    console.log('Font:', layer.text.style?.font?.name);
    console.log('Font size:', layer.text.style?.fontSize);
    console.log('Orientation:', layer.text.orientation);
  }
}
```

### Reading Style Runs

```typescript
if (layer.text?.styleRuns) {
  let position = 0;
  for (const run of layer.text.styleRuns) {
    const segment = layer.text.text.substring(position, position + run.length);
    console.log(`"${segment}":`, run.style);
    position += run.length;
  }
}
```

Sources: Based on [src/additionalInfo.ts:57-114](), usage patterns

## Writing Text Layers (Usage)

### Simple Text Layer

```typescript
import { writePsd } from 'ag-psd';

const psd = {
  width: 400,
  height: 300,
  children: [
    {
      name: 'Text Layer',
      text: {
        text: 'Hello World',
        transform: [1, 0, 0, 1, 50, 50], // Position at (50, 50)
        style: {
          font: { name: 'ArialMT' },
          fontSize: 24,
          fillColor: { r: 0, g: 0, b: 0 }, // Black
        },
      },
    },
  ],
};

const buffer = writePsd(psd);
```

### Multi-Style Text Layer

```typescript
const psd = {
  width: 400,
  height: 300,
  children: [
    {
      name: 'Styled Text',
      text: {
        text: 'Hello World',
        transform: [1, 0, 0, 1, 50, 50],
        style: {
          font: { name: 'ArialMT' },
          fontSize: 24,
        },
        styleRuns: [
          {
            length: 5, // "Hello"
            style: { fillColor: { r: 255, g: 0, b: 0 } }, // Red
          },
          {
            length: 6, // " World"
            style: { fillColor: { r: 0, g: 0, b: 255 } }, // Blue
          },
        ],
        paragraphStyle: {
          justification: 'center',
        },
      },
    },
  ],
};
```

Sources: Based on [src/additionalInfo.ts:115-150](), [README.md:381-443]()

## Text Layer Limitations and Considerations

### Image Data Not Generated

The library does **not** automatically render text to bitmap. When writing text layers:

1. The `layer.canvas` or `layer.imageData` field should be left undefined
2. Photoshop will show a warning prompt on opening
3. User must choose "Update" to regenerate text layer bitmaps
4. Use `invalidateTextLayers` write option to force Photoshop to redraw

```typescript
writePsd(psd, { invalidateTextLayers: true });
```

Sources: [README.md:23-27](), [README.md:307](), [README.md:445-459]()

### Vertical Orientation Issue

Writing text layers with `orientation: 'vertical'` may create broken PSD files that crash Photoshop. This is a known limitation of incomplete text layer implementation.

Sources: [README.md:467]()

### Character and Paragraph Styles

Predefined "Paragraph Styles" and "Character Styles" (style presets) are not supported. Only inline style runs are supported.

Sources: [README.md:25]()

### Text Path (Read-Only)

The `textPath` field in `LayerTextData` is read-only. Any modifications to it will not be saved.

Sources: [src/psd.ts:457-458]()

## Engine Data Versions

The library supports two engine data formats:

| Version | Parser | Use Case |
|---------|--------|----------|
| Version 1 | `parseEngineData()` + `decodeEngineData()` | Standard format from `EngineData` field |
| Version 2 | `decodeEngineData2()` | Alternative format (less common) |

Sources: [src/engineData.ts](), [src/engineData2.ts](), [src/text.ts]()

## Descriptor Type Mappings

Text layer processing uses several descriptor enumerations:

| Type | Code | Values |
|------|------|--------|
| `Annt` | Anti-alias | 'none', 'sharp', 'crisp', 'strong', 'smooth', 'platform', 'platformLCD' |
| `Ornt` | Orientation | 'horizontal', 'vertical' |
| `textGridding` | Gridding | 'none', 'round' |
| `warpStyle` | Warp style | 'none', 'arc', 'arcLower', 'arcUpper', 'arch', 'bulge', 'shellLower', 'shellUpper', 'flag', 'wave', 'fish', 'rise', 'fisheye', 'inflate', 'squeeze', 'twist', 'custom', 'cylinder' |

Sources: [src/descriptor.ts](), [src/additionalInfo.ts:82-90](), [src/psd.ts:251-256]()

---

# Page: Vector Layers

# Vector Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/descriptor.ts](src/descriptor.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)

</details>



This page documents the vector layer processing system in ag-psd, which handles vector masks, vector fills, vector strokes, and vector shape metadata. These features allow PSD files to store resolution-independent graphics using Bezier paths and vector-based fills.

For raster layer masks, see [Layer Masks](#5.7). For layer effects that can include vector-based fills and strokes, see [Layer Effects](#5.4). For text layer vector data, see [Text Layers](#5.2).

## Overview

Vector layers in Photoshop use Bezier paths to define shapes, masks, fills, and strokes that remain resolution-independent. The ag-psd library supports reading and writing vector layer data through a set of specialized InfoHandlers that serialize vector content to and from Photoshop's descriptor format.

Vector layer features include:
- **Vector masks** - Path-based layer clipping using Bezier curves
- **Vector fills** - Solid color, gradient, or pattern fills applied via paths
- **Vector strokes** - Configurable stroke properties with vector-based content
- **Vector origination** - Metadata about the original shape type and transformations

**Sources:** [src/additionalInfo.ts:152-519](), [src/psd.ts:470-504]()

## Handler Architecture

The vector layer system uses six primary InfoHandlers, each identified by a four-character key:

```mermaid
graph TB
    subgraph "Vector InfoHandlers"
        SoCo["SoCo Handler<br/>Solid Color Fill"]
        GdFl["GdFl Handler<br/>Gradient Fill"]
        PtFl["PtFl Handler<br/>Pattern Fill"]
        vscg["vscg Handler<br/>Fill + Stroke Combined"]
        vmsk["vmsk Handler<br/>Vector Mask"]
        vstk["vstk Handler<br/>Vector Stroke"]
        vogk["vogk Handler<br/>Vector Origination"]
    end
    
    subgraph "Layer Data Model"
        vectorFill["layer.vectorFill<br/>VectorContent"]
        vectorStroke["layer.vectorStroke<br/>Object"]
        vectorMask["layer.vectorMask<br/>LayerVectorMask"]
        vectorOrigination["layer.vectorOrigination<br/>Object"]
    end
    
    subgraph "Shared Infrastructure"
        parseVectorContent["parseVectorContent()"]
        serializeVectorContent["serializeVectorContent()"]
        readVersionAndDescriptor["readVersionAndDescriptor()"]
        writeVersionAndDescriptor["writeVersionAndDescriptor()"]
    end
    
    SoCo --> parseVectorContent
    GdFl --> parseVectorContent
    PtFl --> parseVectorContent
    vscg --> parseVectorContent
    vstk --> parseVectorContent
    
    parseVectorContent --> readVersionAndDescriptor
    serializeVectorContent --> writeVersionAndDescriptor
    
    SoCo -.->|"populates"| vectorFill
    GdFl -.->|"populates"| vectorFill
    PtFl -.->|"populates"| vectorFill
    vscg -.->|"populates"| vectorFill
    vstk -.->|"populates"| vectorStroke
    vmsk -.->|"populates"| vectorMask
    vogk -.->|"populates"| vectorOrigination
```

**Handler Selection Logic:**

The handlers use mutual exclusion logic to determine which handler applies:
- `SoCo`: `vectorFill` exists, `vectorStroke` does not exist, fill type is `'color'`
- `GdFl`: `vectorFill` exists, `vectorStroke` does not exist, fill type is `'solid'` or `'noise'` (gradient)
- `PtFl`: `vectorFill` exists, `vectorStroke` does not exist, fill type is `'pattern'`
- `vscg`: Both `vectorFill` and `vectorStroke` exist
- `vstk`: `vectorStroke` exists (independent of fill)
- `vmsk`: `vectorMask` exists

**Sources:** [src/additionalInfo.ts:154-211](), [src/additionalInfo.ts:289-354](), [src/additionalInfo.ts:1051-1102](), [src/descriptor.ts:2257-2370]()

## Vector Masks

Vector masks define layer clipping boundaries using Bezier paths. Each vector mask can contain multiple paths with different boolean operations to create complex shapes.

### Vector Mask Structure

```mermaid
graph LR
    LayerVectorMask["LayerVectorMask"]
    
    LayerVectorMask --> flags["Flags"]
    LayerVectorMask --> paths["paths: BezierPath[]"]
    LayerVectorMask --> clipboard["clipboard?<br/>bounds + resolution"]
    LayerVectorMask --> fillStartsWithAllPixels["fillStartsWithAllPixels?"]
    
    flags --> invert["invert: boolean"]
    flags --> notLink["notLink: boolean"]
    flags --> disable["disable: boolean"]
    
    paths --> BezierPath1["BezierPath"]
    paths --> BezierPath2["BezierPath"]
    paths --> BezierPathN["..."]
    
    BezierPath1 --> open["open: boolean"]
    BezierPath1 --> operation["operation?<br/>BooleanOperation"]
    BezierPath1 --> knots["knots: BezierKnot[]"]
    BezierPath1 --> fillRule["fillRule:<br/>'even-odd' | 'non-zero'"]
```

**Sources:** [src/psd.ts:1279-1292](), [src/psd.ts:470-482]()

### vmsk Handler Implementation

The `vmsk` handler reads and writes vector mask data from the layer additional info section:

```mermaid
graph TB
    subgraph "Reading Process"
        readVmsk["Read vmsk section<br/>readVectorMask()"]
        readVmsk --> readVersion["Read version (3)"]
        readVersion --> readFlags["Read flags<br/>invert, notLink, disable"]
        readFlags --> readSelectors["Loop through selectors"]
        
        readSelectors --> selector0["Selector 0/3:<br/>Path length record"]
        readSelectors --> selector1["Selector 1/2/4/5:<br/>Bezier knot"]
        readSelectors --> selector6["Selector 6:<br/>Fill rule"]
        readSelectors --> selector7["Selector 7:<br/>Clipboard bounds"]
        readSelectors --> selector8["Selector 8:<br/>fillStartsWithAllPixels"]
        
        selector1 --> readBezierKnot["readBezierKnot()<br/>6 fixed-point values"]
    end
    
    subgraph "Writing Process"
        writeVmsk["Write vmsk section"]
        writeVmsk --> writeVersion["Write version (3)"]
        writeVersion --> writeFlags["Write flags"]
        writeFlags --> writeInit["Write selector 6 (init)"]
        writeInit --> writeClipboard["Write selector 7 (clipboard)?"]
        writeClipboard --> writeFill["Write selector 8 (fillStarts)"]
        writeFill --> writePaths["Loop through paths"]
        
        writePaths --> writePathHeader["Write selector 0/3:<br/>path header"]
        writePathHeader --> writeKnots["Write selector 1/2/4/5:<br/>knots"]
        writeKnots --> writeBezierKnot["writeBezierKnot()<br/>6 fixed-point values"]
    end
```

**Selector Types:**
- `0` = Closed subpath length record
- `1` = Closed subpath Bezier knot, linked
- `2` = Closed subpath Bezier knot, unlinked
- `3` = Open subpath length record
- `4` = Open subpath Bezier knot, linked
- `5` = Open subpath Bezier knot, unlinked
- `6` = Path fill rule record
- `7` = Clipboard record
- `8` = Initial fill rule record

**Sources:** [src/additionalInfo.ts:234-287](), [src/additionalInfo.ts:289-354]()

### Boolean Operations

Vector mask paths support boolean operations to combine multiple paths:

| Operation | Description | Code Value |
|-----------|-------------|------------|
| `'exclude'` | Subtract from existing paths | 0 |
| `'combine'` | Unite with existing paths | 1 |
| `'subtract'` | Subtract from existing paths | 2 |
| `'intersect'` | Intersect with existing paths | 3 |

The `booleanOperations` array defines the mapping between numeric indices and operation names.

**Sources:** [src/additionalInfo.ts:232](), [src/psd.ts:475]()

## Bezier Path System

### BezierKnot Structure

Each Bezier knot consists of three control points stored as six coordinate values:

```mermaid
graph LR
    BezierKnot["BezierKnot"]
    
    BezierKnot --> linked["linked: boolean<br/>Smooth curve?"]
    BezierKnot --> points["points: number[]<br/>[x0, y0, x1, y1, x2, y2]"]
    
    points --> p0["Point 0: Control point before"]
    points --> p1["Point 1: Anchor point"]
    points --> p2["Point 2: Control point after"]
    
    style BezierKnot fill:#f9f9f9
    style points fill:#e8f4f8
```

**Coordinate System:**
- Coordinates are stored as fixed-point values in the PSD file
- Coordinates are relative to layer dimensions (normalized 0-1, then scaled)
- The library converts between absolute pixel coordinates and normalized values

**Sources:** [src/psd.ts:470-473](), [src/additionalInfo.ts:213-230]()

### Reading and Writing Bezier Knots

```mermaid
sequenceDiagram
    participant Reader
    participant readBezierKnot
    participant readFixedPointPath32
    
    Reader->>readBezierKnot: width, height
    readBezierKnot->>readFixedPointPath32: Read y0 (normalized)
    readBezierKnot->>readFixedPointPath32: Read x0 (normalized)
    readBezierKnot->>readFixedPointPath32: Read y1 (normalized)
    readBezierKnot->>readFixedPointPath32: Read x1 (normalized)
    readBezierKnot->>readFixedPointPath32: Read y2 (normalized)
    readBezierKnot->>readFixedPointPath32: Read x2 (normalized)
    readBezierKnot-->>Reader: [x0*width, y0*height, x1*width, y1*height, x2*width, y2*height]
```

**File Format Details:**
- Bezier knots are stored with Y coordinate first, then X coordinate
- Values are stored as 32-bit fixed-point numbers (normalized 0-1 range)
- The library multiplies by layer dimensions to get absolute coordinates
- Writing reverses the process: divide by dimensions, write Y before X

**Sources:** [src/additionalInfo.ts:213-230]()

## Vector Fills

Vector fills apply solid colors, gradients, or patterns to shape layers. The fill content is stored using Photoshop's descriptor format.

### VectorContent Type

```mermaid
graph TB
    VectorContent["VectorContent<br/>(union type)"]
    
    VectorContent --> ColorFill["type: 'color'<br/>color: Color"]
    VectorContent --> GradientSolid["EffectSolidGradient<br/>+ ExtraGradientInfo"]
    VectorContent --> GradientNoise["EffectNoiseGradient<br/>+ ExtraGradientInfo"]
    VectorContent --> Pattern["EffectPattern<br/>+ type: 'pattern'<br/>+ ExtraPatternInfo"]
    
    GradientSolid --> solidProps["type: 'solid'<br/>colorStops<br/>opacityStops<br/>smoothness"]
    GradientNoise --> noiseProps["type: 'noise'<br/>colorModel<br/>min, max arrays<br/>roughness"]
    
    GradientSolid --> extraGrad["style, scale, angle<br/>dither, reverse, align<br/>offset, interpolationMethod"]
    GradientNoise --> extraGrad
    
    Pattern --> extraPat["linked, phase"]
```

**Sources:** [src/psd.ts:500-503](), [src/psd.ts:174-192](), [src/psd.ts:484-498]()

### Vector Fill Handlers

The library uses different handlers based on fill type and whether a stroke is present:

| Handler Key | Fill Type | Has Stroke? | Description |
|-------------|-----------|-------------|-------------|
| `SoCo` | `'color'` | No | Solid color fill only |
| `GdFl` | `'solid'` or `'noise'` | No | Gradient fill only |
| `PtFl` | `'pattern'` | No | Pattern fill only |
| `vscg` | Any | Yes | Fill with stroke combined |

**Handler Implementation Pattern:**

```typescript
// All vector fill handlers follow this pattern:
addHandler(
  'SoCo',  // handler key
  target => target.vectorFill !== undefined && 
            target.vectorStroke === undefined &&
            target.vectorFill.type === 'color',  // has() check
  (reader, target) => {
    const descriptor = readVersionAndDescriptor(reader);
    target.vectorFill = parseVectorContent(descriptor);  // read
  },
  (writer, target) => {
    const { descriptor } = serializeVectorContent(target.vectorFill!);
    writeVersionAndDescriptor(writer, '', 'null', descriptor);  // write
  }
);
```

**Sources:** [src/additionalInfo.ts:154-211]()

### parseVectorContent Function

The `parseVectorContent` function converts descriptor data to the `VectorContent` type:

```mermaid
graph TB
    parseVectorContent["parseVectorContent(descriptor)"]
    
    parseVectorContent --> checkClr["Has 'Clr ' field?"]
    parseVectorContent --> checkGrad["Has 'Grad' field?"]
    parseVectorContent --> checkPtrn["Has 'Ptrn' field?"]
    
    checkClr -->|Yes| colorContent["Return:<br/>{type: 'color', color}"]
    
    checkGrad -->|Yes| checkGradType["Check Grad.GrdF"]
    checkGradType --> isSolid["GrdF.CstS?"]
    checkGradType --> isNoise["GrdF.ClNs?"]
    
    isSolid -->|Yes| solidGradient["Parse solid gradient:<br/>colorStops, opacityStops<br/>+ extra gradient info"]
    isNoise -->|Yes| noiseGradient["Parse noise gradient:<br/>colorModel, min, max<br/>+ extra gradient info"]
    
    checkPtrn -->|Yes| patternContent["Parse pattern:<br/>name, id<br/>+ extra pattern info"]
```

**ExtraGradientInfo fields:**
- `style`: `'linear' | 'radial' | 'angle' | 'reflected' | 'diamond'`
- `scale`: percentage value
- `angle`: degrees
- `dither`: boolean
- `interpolationMethod`: `'classic' | 'perceptual' | 'linear' | 'smooth'`
- `reverse`: boolean
- `align`: boolean
- `offset`: `{x, y}` coordinates

**Sources:** [src/descriptor.ts:2257-2324](), [src/psd.ts:484-493]()

## Vector Strokes

Vector strokes define outlined paths with configurable line properties and fill content.

### Vector Stroke Structure

```mermaid
graph TB
    vectorStroke["layer.vectorStroke"]
    
    vectorStroke --> enabled["strokeEnabled: boolean<br/>fillEnabled: boolean"]
    vectorStroke --> lineProps["Line Properties"]
    vectorStroke --> content["content: VectorContent"]
    vectorStroke --> blending["Blending"]
    
    lineProps --> width["lineWidth: UnitsValue"]
    lineProps --> offset["lineDashOffset: UnitsValue"]
    lineProps --> miter["miterLimit: number"]
    lineProps --> caps["lineCapType:<br/>'butt' | 'round' | 'square'"]
    lineProps --> joins["lineJoinType:<br/>'miter' | 'round' | 'bevel'"]
    lineProps --> align["lineAlignment:<br/>'inside' | 'center' | 'outside'"]
    lineProps --> dash["lineDashSet: UnitsValue[]"]
    lineProps --> locks["scaleLock: boolean<br/>strokeAdjust: boolean"]
    
    blending --> mode["blendMode: BlendMode"]
    blending --> opacity["opacity: number"]
    blending --> resolution["resolution: number"]
```

**Sources:** [src/psd.ts:1394-1410](), [src/additionalInfo.ts:1051-1102]()

### vstk Handler Implementation

The `vstk` handler reads and writes stroke descriptors:

```mermaid
sequenceDiagram
    participant Handler as vstk Handler
    participant Descriptor as Descriptor System
    participant Parse as parseVectorContent
    
    Note over Handler: Reading
    Handler->>Descriptor: readVersionAndDescriptor()
    Descriptor-->>Handler: StrokeDescriptor
    Handler->>Handler: Parse stroke properties<br/>(lineWidth, caps, joins, etc.)
    Handler->>Parse: parseVectorContent(desc.strokeStyleContent)
    Parse-->>Handler: VectorContent
    Handler->>Handler: Populate layer.vectorStroke
    
    Note over Handler: Writing
    Handler->>Handler: Build StrokeDescriptor
    Handler->>Parse: serializeVectorContent(stroke.content)
    Parse-->>Handler: descriptor, key
    Handler->>Handler: Add to strokeStyleContent
    Handler->>Descriptor: writeVersionAndDescriptor()
```

**StrokeDescriptor Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `strokeStyleVersion` | `number` | Always `2` |
| `strokeEnabled` | `boolean` | Stroke visibility |
| `fillEnabled` | `boolean` | Fill visibility |
| `strokeStyleLineWidth` | `DescriptorUnitsValue` | Line width with units |
| `strokeStyleLineDashOffset` | `DescriptorUnitsValue` | Dash pattern offset |
| `strokeStyleMiterLimit` | `number` | Miter join limit |
| `strokeStyleLineCapType` | `string` | Encoded cap type |
| `strokeStyleLineJoinType` | `string` | Encoded join type |
| `strokeStyleLineAlignment` | `string` | Encoded alignment |
| `strokeStyleScaleLock` | `boolean` | Scale with layer |
| `strokeStyleStrokeAdjust` | `boolean` | Adjust stroke |
| `strokeStyleLineDashSet` | `DescriptorUnitsValue[]` | Dash pattern |
| `strokeStyleBlendMode` | `string` | Encoded blend mode |
| `strokeStyleOpacity` | `DescriptorUnitsValue` | Opacity percentage |
| `strokeStyleContent` | `DescriptorVectorContent` | Fill content |
| `strokeStyleResolution` | `number` | DPI (typically 72) |

**Sources:** [src/additionalInfo.ts:1051-1102](), [src/descriptor.ts:902-919]()

## Vector Origination

The `vogk` handler stores metadata about the original shape type and transformations, particularly for rounded rectangles and other primitive shapes.

### KeyDescriptorItem Structure

```mermaid
graph TB
    KeyDescriptorItem["KeyDescriptorItem"]
    
    KeyDescriptorItem --> flags["keyShapeInvalidated?<br/>boolean"]
    KeyDescriptorItem --> origin["keyOriginType?<br/>keyOriginResolution?<br/>numbers"]
    KeyDescriptorItem --> radii["keyOriginRRectRadii?<br/>Rounded rectangle corners"]
    KeyDescriptorItem --> bbox["keyOriginShapeBoundingBox?<br/>Original shape bounds"]
    KeyDescriptorItem --> corners["keyOriginBoxCorners?<br/>4 corner points"]
    KeyDescriptorItem --> transform["transform?<br/>2D matrix [6 values]"]
    
    radii --> topRight["topRight: UnitsValue"]
    radii --> topLeft["topLeft: UnitsValue"]
    radii --> bottomLeft["bottomLeft: UnitsValue"]
    radii --> bottomRight["bottomRight: UnitsValue"]
    
    bbox --> top["top: UnitsValue"]
    bbox --> left["left: UnitsValue"]
    bbox --> bottom["bottom: UnitsValue"]
    bbox --> right["right: UnitsValue"]
    
    corners --> cornerA["{x, y} point A"]
    corners --> cornerB["{x, y} point B"]
    corners --> cornerC["{x, y} point C"]
    corners --> cornerD["{x, y} point D"]
    
    transform --> matrix["[xx, xy, yx, yy, tx, ty]"]
```

**Sources:** [src/psd.ts:1259-1277](), [src/additionalInfo.ts:401-519]()

### vogk Handler Implementation

The `vogk` handler reads and writes vector origination descriptors:

**Reading Process:**
1. Read version (must be `1`)
2. Read `keyDescriptorList` array from descriptor
3. For each item, parse:
   - Origin type and resolution
   - Rounded rectangle radii (if present)
   - Shape bounding box (if present)
   - Box corners (if present)
   - Transform matrix (if present)
4. Store in `layer.vectorOrigination.keyDescriptorList`

**Writing Process:**
1. Build descriptor with `keyDescriptorList` array
2. For each item in list:
   - Convert `UnitsValue` fields to descriptor format using `unitsValue()`
   - Convert corner points to `{Hrzn, Vrtc}` format
   - Convert transform array to descriptor object `{xx, xy, yx, yy, tx, ty}`
   - Add `keyOriginIndex` field (array index)
3. Write version (`1`) and descriptor

**Sources:** [src/additionalInfo.ts:401-519]()

## Data Type Reference

### Core Interfaces

```typescript
// Bezier path knot with control points
interface BezierKnot {
  linked: boolean;  // Smooth curve connection
  points: number[]; // [x0, y0, x1, y1, x2, y2]
}

// Complete Bezier path with multiple knots
interface BezierPath {
  open: boolean;
  operation?: BooleanOperation;  // 'exclude' | 'combine' | 'subtract' | 'intersect'
  knots: BezierKnot[];
  fillRule: 'even-odd' | 'non-zero';
}

// Layer vector mask
interface LayerVectorMask {
  invert?: boolean;
  notLink?: boolean;
  disable?: boolean;
  fillStartsWithAllPixels?: boolean;
  clipboard?: {
    top: number;
    left: number;
    bottom: number;
    right: number;
    resolution: number;
  };
  paths: BezierPath[];
}

// Union type for vector fill content
type VectorContent = 
  | { type: 'color'; color: Color; }
  | (EffectSolidGradient & ExtraGradientInfo)
  | (EffectNoiseGradient & ExtraGradientInfo)
  | (EffectPattern & { type: 'pattern'; } & ExtraPatternInfo);
```

**Sources:** [src/psd.ts:470-503](), [src/psd.ts:1279-1292]()

### Helper Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `readBezierKnot()` | Parse single Bezier knot from binary | [src/additionalInfo.ts:213-221]() |
| `writeBezierKnot()` | Serialize single Bezier knot to binary | [src/additionalInfo.ts:223-230]() |
| `readVectorMask()` | Parse complete vector mask section | [src/additionalInfo.ts:234-287]() |
| `parseVectorContent()` | Convert descriptor to VectorContent | [src/descriptor.ts:2257-2324]() |
| `serializeVectorContent()` | Convert VectorContent to descriptor | [src/descriptor.ts:2326-2370]() |
| `parseUnits()` | Parse DescriptorUnitsValue to UnitsValue | [src/descriptor.ts:1827-1831]() |
| `unitsValue()` | Convert UnitsValue to DescriptorUnitsValue | [src/descriptor.ts:1847-1850]() |

**Sources:** [src/additionalInfo.ts:213-287](), [src/descriptor.ts:1827-1850](), [src/descriptor.ts:2257-2370]()

## Complete Handler Flow

```mermaid
graph TB
    subgraph "Read Pipeline"
        readSection["Read Layer Additional Info"]
        readSection --> identifyHandler["Identify handler by key"]
        identifyHandler --> vmskRead["vmsk"]
        identifyHandler --> SoCoRead["SoCo"]
        identifyHandler --> GdFlRead["GdFl"]
        identifyHandler --> PtFlRead["PtFl"]
        identifyHandler --> vscgRead["vscg"]
        identifyHandler --> vstkRead["vstk"]
        identifyHandler --> vogkRead["vogk"]
        
        vmskRead --> readVectorMask["readVectorMask()"]
        SoCoRead --> readDescSoCo["readVersionAndDescriptor()"]
        GdFlRead --> readDescGdFl["readVersionAndDescriptor()"]
        PtFlRead --> readDescPtFl["readVersionAndDescriptor()"]
        vscgRead --> readDescvscg["readVersionAndDescriptor()"]
        vstkRead --> readDescvstk["readVersionAndDescriptor()"]
        vogkRead --> readDescvogk["readVersionAndDescriptor()"]
        
        readDescSoCo --> parseVC["parseVectorContent()"]
        readDescGdFl --> parseVC
        readDescPtFl --> parseVC
        readDescvscg --> parseVC
        readDescvstk --> parseStroke["Parse stroke properties<br/>+ parseVectorContent()"]
        readDescvogk --> parseVogk["Parse vogk descriptor"]
        
        readVectorMask --> populateVectorMask["layer.vectorMask"]
        parseVC --> populateVectorFill["layer.vectorFill"]
        parseStroke --> populateVectorStroke["layer.vectorStroke"]
        parseVogk --> populateVectorOrig["layer.vectorOrigination"]
    end
    
    subgraph "Write Pipeline"
        checkLayer["Check layer properties"]
        checkLayer --> hasVectorMask{"vectorMask?"}
        checkLayer --> hasVectorFill{"vectorFill?"}
        checkLayer --> hasVectorStroke{"vectorStroke?"}
        checkLayer --> hasVectorOrig{"vectorOrigination?"}
        
        hasVectorMask -->|Yes| writeVmsk["Write vmsk section"]
        hasVectorFill -->|Yes| determineFillHandler["Determine handler:<br/>SoCo, GdFl, PtFl, or vscg"]
        hasVectorStroke -->|Yes| writeVstk["Write vstk section"]
        hasVectorOrig -->|Yes| writeVogk["Write vogk section"]
        
        writeVmsk --> writeVectorMaskData["Write version, flags,<br/>paths with bezier knots"]
        determineFillHandler --> serializeVC["serializeVectorContent()"]
        writeVstk --> serializeStroke["Build StrokeDescriptor<br/>+ serializeVectorContent()"]
        writeVogk --> serializeVogkDesc["Build vogk descriptor"]
        
        serializeVC --> writeDesc["writeVersionAndDescriptor()"]
        serializeStroke --> writeDesc
        serializeVogkDesc --> writeDesc
    end
```

**Sources:** [src/additionalInfo.ts:154-519](), [src/additionalInfo.ts:1051-1102]()

---

# Page: Layer Effects

# Layer Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/descriptor.ts](src/descriptor.ts)
- [test/read-write/effects/expected.psd](test/read-write/effects/expected.psd)
- [test/read-write/float-color/expected.psd](test/read-write/float-color/expected.psd)
- [test/read-write/gradient-mode/expected.psd](test/read-write/gradient-mode/expected.psd)
- [test/read-write/strokes/expected.psd](test/read-write/strokes/expected.psd)
- [test/write/effects/expected.psd](test/write/effects/expected.psd)

</details>



Layer effects are visual styling features applied to layers in Photoshop documents, including shadows, glows, bevels, strokes, and overlays. This document covers the handler architecture, effect types, data structures, and serialization mechanisms for reading and writing layer effects in the ag-psd library.

For information about other layer properties like text, masks, or vector content, see [Text Layers](#5.2), [Layer Masks](#5.7), and [Vector Layers](#5.3).

## Overview

Layer effects in Photoshop provide non-destructive styling capabilities such as drop shadows, glows, bevels, strokes, and color/gradient/pattern overlays. The ag-psd library supports both legacy (`lrFX`) and modern (`lmfx`) effect formats, with the modern format allowing multiple instances of certain effect types (e.g., multiple drop shadows or strokes on a single layer).

Effects are stored in the `effects` property of `LayerAdditionalInfo`, which is extended by both the `Psd` and `Layer` interfaces. The library handles bidirectional conversion between PSD binary format and the `LayerEffectsInfo` TypeScript interface.

**Sources:** [src/additionalInfo.ts:521-556]()

## Handler Architecture

```mermaid
graph TB
    subgraph "Effect Handlers"
        LMFX["lmfx handler<br/>(modern multi-effects)"]
        LRFX["lrFX handler<br/>(legacy effects)"]
        LFX2["lfx2 (descriptor variant)"]
    end
    
    subgraph "Handler Methods"
        HAS_MULTI["has: hasMultiEffects()"]
        HAS_KEY["has: hasKey('effects')"]
        READ_LMFX["read: parseEffects()"]
        WRITE_LMFX["write: serializeEffects()"]
        READ_LRFX["read: readEffects()"]
        WRITE_LRFX["write: writeEffects()"]
    end
    
    subgraph "Data Model"
        TARGET["LayerAdditionalInfo"]
        EFFECTS["effects: LayerEffectsInfo"]
    end
    
    subgraph "Serialization"
        DESC["Descriptor Format<br/>readVersionAndDescriptor()"]
        BINARY["Binary Format<br/>effectsHelpers.ts"]
    end
    
    LMFX --> HAS_MULTI
    LMFX --> READ_LMFX
    LMFX --> WRITE_LMFX
    LMFX --> DESC
    
    LRFX --> HAS_KEY
    LRFX --> READ_LRFX
    LRFX --> WRITE_LRFX
    LRFX --> BINARY
    
    READ_LMFX --> EFFECTS
    READ_LRFX --> EFFECTS
    EFFECTS --> TARGET
    
    LFX2 -.-> LMFX
```

### Handler Registration

The library registers three effect-related handlers in the `infoHandlers` array:

1. **`lmfx`** - Modern multi-effect format using descriptor serialization
2. **`lrFX`** - Legacy binary effect format
3. **`lfx2`** - Mentioned in comments as descriptor variant, related to `lmfx`

The `lmfx` handler takes precedence when a layer has multi-effect support (multiple instances of drop shadows, strokes, etc.). The `lrFX` handler provides backward compatibility with older PSD files.

**Sources:** [src/additionalInfo.ts:521-556]()

### lmfx Handler (Modern Format)

The `lmfx` handler handles modern layer effects with multi-instance support:

```typescript
// Has method checks for multi-effects
target => target.effects !== undefined && hasMultiEffects(target.effects)

// Read method
const version = readUint32(reader);
const desc: LmfxDescriptor = readVersionAndDescriptor(reader);
target.effects = parseEffects(desc, !!reader.logMissingFeatures);

// Write method
const desc = serializeEffects(target.effects!, !!options.logMissingFeatures, true);
writeUint32(writer, 0); // version
writeVersionAndDescriptor(writer, '', 'null', desc);
```

The handler uses descriptor serialization, reading a version number (always 0) followed by a descriptor structure containing all effect properties.

**Sources:** [src/additionalInfo.ts:521-543]()

### lrFX Handler (Legacy Format)

The `lrFX` handler provides compatibility with older PSD effect formats:

```typescript
// Has method checks for effects property
hasKey('effects')

// Read method
if (!target.effects) target.effects = readEffects(reader);

// Write method
writeEffects(writer, target.effects!);
```

This handler uses binary serialization through `readEffects()` and `writeEffects()` functions from `effectsHelpers.ts`.

**Sources:** [src/additionalInfo.ts:545-556]()

## LayerEffectsInfo Structure

```mermaid
graph TB
    subgraph "LayerEffectsInfo Interface"
        EFFECTS["LayerEffectsInfo"]
        
        EFFECTS --> DISABLED["disabled?: boolean"]
        EFFECTS --> SCALE["scale?: number"]
        
        EFFECTS --> DROP["dropShadow?: LayerEffectShadow[]"]
        EFFECTS --> INNER["innerShadow?: LayerEffectShadow[]"]
        EFFECTS --> OGLOW["outerGlow?: LayerEffectsOuterGlow"]
        EFFECTS --> IGLOW["innerGlow?: LayerEffectInnerGlow"]
        EFFECTS --> BEVEL["bevel?: LayerEffectBevel"]
        EFFECTS --> SFILL["solidFill?: LayerEffectSolidFill[]"]
        EFFECTS --> SATIN["satin?: LayerEffectSatin"]
        EFFECTS --> STROKE["stroke?: LayerEffectStroke[]"]
        EFFECTS --> GOVER["gradientOverlay?: LayerEffectGradientOverlay[]"]
        EFFECTS --> POVER["patternOverlay?: LayerEffectPatternOverlay"]
    end
    
    subgraph "Multi-Effect Types (Arrays)"
        DROP
        INNER
        SFILL
        STROKE
        GOVER
    end
    
    subgraph "Single-Effect Types"
        OGLOW
        IGLOW
        BEVEL
        SATIN
        POVER
    end
```

The `LayerEffectsInfo` interface contains properties for all supported effect types. Some effects support multiple instances (arrays) while others allow only a single instance.

### Multi-Instance Effects

The following effect types support multiple instances, stored as arrays:

| Effect Type | Property | Interface |
|-------------|----------|-----------|
| Drop Shadow | `dropShadow` | `LayerEffectShadow[]` |
| Inner Shadow | `innerShadow` | `LayerEffectShadow[]` |
| Solid Fill | `solidFill` | `LayerEffectSolidFill[]` |
| Stroke | `stroke` | `LayerEffectStroke[]` |
| Gradient Overlay | `gradientOverlay` | `LayerEffectGradientOverlay[]` |

### Single-Instance Effects

The following effect types allow only one instance per layer:

| Effect Type | Property | Interface |
|-------------|----------|-----------|
| Outer Glow | `outerGlow` | `LayerEffectsOuterGlow` |
| Inner Glow | `innerGlow` | `LayerEffectInnerGlow` |
| Bevel | `bevel` | `LayerEffectBevel` |
| Satin | `satin` | `LayerEffectSatin` |
| Pattern Overlay | `patternOverlay` | `LayerEffectPatternOverlay` |

### Global Properties

- **`disabled`** - Master switch to disable all effects
- **`scale`** - Global scale factor applied to all effect sizes

**Sources:** [src/psd.ts](), [src/descriptor.ts:1-20]()

## Effect Types and Properties

```mermaid
graph TB
    subgraph "Shadow Effects"
        SHADOW["LayerEffectShadow"]
        SHADOW --> SHDW_ENABLED["enabled?: boolean"]
        SHADOW --> SHDW_PRESENT["present?: boolean"]
        SHADOW --> SHDW_BLEND["blendMode?: BlendMode"]
        SHADOW --> SHDW_COLOR["color?: Color"]
        SHADOW --> SHDW_OPACITY["opacity?: number"]
        SHADOW --> SHDW_ANGLE["angle?: number"]
        SHADOW --> SHDW_DISTANCE["distance?: number"]
        SHADOW --> SHDW_SPREAD["spread?: number"]
        SHADOW --> SHDW_SIZE["size?: number"]
        SHADOW --> SHDW_NOISE["useGlobalLight?: boolean<br/>antialiased?: boolean<br/>noise?: number<br/>contour?: EffectContour<br/>layerConceals?: boolean"]
    end
    
    subgraph "Glow Effects"
        GLOW["Outer/Inner Glow"]
        GLOW --> GLOW_ENABLED["enabled?: boolean"]
        GLOW --> GLOW_BLEND["blendMode?: BlendMode"]
        GLOW --> GLOW_COLOR["color?: Color"]
        GLOW --> GLOW_OPACITY["opacity?: number"]
        GLOW --> GLOW_TECHNIQUE["technique?: GlowTechnique"]
        GLOW --> GLOW_CHOKE["choke/spread?: number"]
        GLOW --> GLOW_SIZE["size?: number"]
        GLOW --> GLOW_RANGE["range?: number"]
        GLOW --> GLOW_NOISE["noise?: number<br/>contour?: EffectContour<br/>antialiased?: boolean"]
        GLOW --> GLOW_SOURCE["source?: GlowSource<br/>(inner glow only)"]
    end
    
    subgraph "Stroke Effect"
        STROKE["LayerEffectStroke"]
        STROKE --> STK_ENABLED["enabled?: boolean"]
        STROKE --> STK_POSITION["position?: LineAlignment"]
        STROKE --> STK_SIZE["size?: number"]
        STROKE --> STK_FILL["fillType: 'color'|'gradient'|'pattern'"]
        STROKE --> STK_COLOR["color?: Color"]
        STROKE --> STK_GRADIENT["gradient?: EffectSolidGradient<br/>|EffectNoiseGradient"]
        STROKE --> STK_PATTERN["pattern?: EffectPattern"]
    end
```

### Common Effect Properties

Most effects share common properties:

- **`enabled`** - Whether the effect is active
- **`present`** - Whether the effect is visible in UI (lmfx only)
- **`showInDialog`** - Show in effects dialog (lmfx only)
- **`blendMode`** - Blend mode for the effect
- **`opacity`** - Effect opacity (0-100%)
- **`color`** - Effect color (RGB values)
- **`antialiased`** - Enable anti-aliasing
- **`contour`** - Effect contour curve definition

### Shadow-Specific Properties

Both `dropShadow` and `innerShadow` share the `LayerEffectShadow` interface:

- **`angle`** - Shadow angle in degrees
- **`distance`** - Shadow offset distance in pixels
- **`spread`** - Shadow spread/choke percentage
- **`size`** - Shadow blur size in pixels
- **`useGlobalLight`** - Use global light angle
- **`layerConceals`** - Layer knocks out shadow
- **`noise`** - Noise percentage

### Glow-Specific Properties

Glow effects (`outerGlow`, `innerGlow`) include:

- **`technique`** - `'softer'` or `'precise'`
- **`source`** - `'center'` or `'edge'` (inner glow only)
- **`choke`** - Inner glow choke percentage
- **`spread`** - Outer glow spread percentage
- **`range`** - Effect range percentage

### Bevel Properties

The `LayerEffectBevel` interface includes:

- **`style`** - `'outer'`, `'inner'`, `'emboss'`, `'pillowEmboss'`, `'strokeEmboss'`
- **`technique`** - `'smooth'`, `'chiselHard'`, `'chiselSoft'`
- **`depth`** - Bevel depth percentage
- **`direction`** - `'up'` or `'down'`
- **`soften`** - Soften radius in pixels
- **`highlightMode`** - Highlight blend mode
- **`shadowMode`** - Shadow blend mode
- **`highlightColor`** - Highlight color
- **`shadowColor`** - Shadow color
- **`highlightOpacity`** - Highlight opacity
- **`shadowOpacity`** - Shadow opacity
- **`altitude`** - Light altitude angle
- **`useGlobalLight`** - Use global light
- **`contour`** - Gloss contour
- **`useTexture`** - Enable texture
- **`useShape`** - Use shape contour

### Stroke Properties

The `LayerEffectStroke` interface supports three fill types:

- **`position`** - `'outside'`, `'inside'`, `'center'`
- **`fillType`** - `'color'`, `'gradient'`, `'pattern'`
- **Color fill**: `color` property
- **Gradient fill**: `gradient`, `gradientType`, `angle`, `reverse`, `align`, `scale`, `offset`
- **Pattern fill**: `pattern`, `scale`, `offset`, `align`, `phase`

**Sources:** [src/psd.ts](), [src/descriptor.ts:1-20]()

## Reading and Writing Effects

```mermaid
graph LR
    subgraph "Read Flow"
        PSD_R["PSD Binary"]
        READER["PsdReader"]
        
        PSD_R --> READER
        READER --> LMFX_R["lmfx Handler"]
        READER --> LRFX_R["lrFX Handler"]
        
        LMFX_R --> READ_DESC["readVersionAndDescriptor()"]
        READ_DESC --> PARSE["parseEffects()"]
        
        LRFX_R --> READ_BIN["readEffects()"]
        
        PARSE --> EFFECTS_R["LayerEffectsInfo"]
        READ_BIN --> EFFECTS_R
    end
    
    subgraph "Write Flow"
        EFFECTS_W["LayerEffectsInfo"]
        
        EFFECTS_W --> CHECK["hasMultiEffects()"]
        
        CHECK -->|true| LMFX_W["lmfx Handler"]
        CHECK -->|false| LRFX_W["lrFX Handler"]
        
        LMFX_W --> SERIALIZE["serializeEffects()"]
        SERIALIZE --> WRITE_DESC["writeVersionAndDescriptor()"]
        
        LRFX_W --> WRITE_BIN["writeEffects()"]
        
        WRITE_DESC --> WRITER["PsdWriter"]
        WRITE_BIN --> WRITER
        WRITER --> PSD_W["PSD Binary"]
    end
```

### parseEffects Function

The `parseEffects()` function converts descriptor format to `LayerEffectsInfo`:

1. Reads global properties (`scale`, `masterFXSwitch`)
2. Parses single-effect descriptors (`OrGl`, `IrGl`, `ebbl`, etc.)
3. Parses multi-effect arrays (`dropShadowMulti`, `frameFXMulti`, etc.)
4. Converts descriptor property names to TypeScript interface properties
5. Handles color spaces, units, contours, gradients, and patterns

### serializeEffects Function

The `serializeEffects()` function converts `LayerEffectsInfo` to descriptor format:

1. Writes global properties
2. Determines which effects are present
3. For multi-effects, creates descriptor arrays
4. For single effects, creates single descriptors
5. Converts TypeScript properties to descriptor property names
6. Serializes colors, gradients, patterns, and contours

The third parameter `multi` determines whether to use multi-effect format:
```typescript
serializeEffects(effects, logMissingFeatures, multi)
```

**Sources:** [src/additionalInfo.ts:521-543](), [src/descriptor.ts]()

## Multi-Effect Implementation

Multi-effect support allows multiple instances of certain effect types on a single layer. This is a modern Photoshop feature that the `lmfx` handler supports.

### Detection

The `hasMultiEffects()` function checks if any effect arrays contain multiple elements:

```typescript
function hasMultiEffects(effects: LayerEffectsInfo): boolean {
    return (
        (effects.dropShadow && effects.dropShadow.length > 1) ||
        (effects.innerShadow && effects.innerShadow.length > 1) ||
        (effects.solidFill && effects.solidFill.length > 1) ||
        (effects.stroke && effects.stroke.length > 1) ||
        (effects.gradientOverlay && effects.gradientOverlay.length > 1)
    );
}
```

### Descriptor Arrays

In the descriptor format, multi-effects are stored as arrays:
- `dropShadowMulti` (VlLs of DrSh objects)
- `innerShadowMulti` (VlLs of IrSh objects)
- `solidFillMulti` (VlLs of SoFi objects)
- `frameFXMulti` (VlLs of FrFX objects for strokes)
- `gradientFillMulti` (VlLs of GrFl objects)

Single effects use singular property names:
- `DrSh` for single drop shadow
- `IrSh` for single inner shadow
- `OrGl` for outer glow
- `IrGl` for inner glow
- `ebbl` for bevel

### Array vs Single Effect

When writing effects:
- If `multi` is `true` and effects exist, write to array properties
- If `multi` is `false`, write only first element to singular properties
- This ensures backward compatibility with older readers

**Sources:** [src/additionalInfo.ts:521-543](), [src/descriptor.ts]()

## Effect Descriptor Mappings

```mermaid
graph TB
    subgraph "TypeScript → Descriptor"
        TS_DROP["dropShadow[]"] --> DESC_DROP["dropShadowMulti / DrSh"]
        TS_INNER["innerShadow[]"] --> DESC_INNER["innerShadowMulti / IrSh"]
        TS_OGLOW["outerGlow"] --> DESC_OGLOW["OrGl"]
        TS_IGLOW["innerGlow"] --> DESC_IGLOW["IrGl"]
        TS_BEVEL["bevel"] --> DESC_BEVEL["ebbl"]
        TS_SFILL["solidFill[]"] --> DESC_SFILL["solidFillMulti / SoFi"]
        TS_SATIN["satin"] --> DESC_SATIN["ChFX"]
        TS_STROKE["stroke[]"] --> DESC_STROKE["frameFXMulti / FrFX"]
        TS_GOVER["gradientOverlay[]"] --> DESC_GOVER["gradientFillMulti / GrFl"]
        TS_POVER["patternOverlay"] --> DESC_POVER["patternFill"]
    end
    
    subgraph "Descriptor Keys (OSTypes)"
        DESC_DROP
        DESC_INNER
        DESC_OGLOW
        DESC_IGLOW
        DESC_BEVEL
        DESC_SFILL
        DESC_SATIN
        DESC_STROKE
        DESC_GOVER
        DESC_POVER
    end
```

### Property Name Mappings

The descriptor format uses abbreviated OSType keys (4-character codes):

| TypeScript Property | Singular Descriptor | Multi Descriptor | Class ID |
|---------------------|---------------------|------------------|----------|
| `dropShadow` | `DrSh` | `dropShadowMulti` | `DrSh` |
| `innerShadow` | `IrSh` | `innerShadowMulti` | `IrSh` |
| `outerGlow` | `OrGl` | - | `OrGl` |
| `innerGlow` | `IrGl` | - | `IrGl` |
| `bevel` | `ebbl` | - | `ebbl` |
| `solidFill` | `SoFi` | `solidFillMulti` | `SoFi` |
| `satin` | `ChFX` | - | `ChFX` |
| `stroke` | `FrFX` | `frameFXMulti` | `FrFX` |
| `gradientOverlay` | `GrFl` | `gradientFillMulti` | `GrFl` |
| `patternOverlay` | `patternFill` | - | (varies) |

### Enum Mappings

The descriptor format uses enums for various properties:

**Blend Modes:**
- `BlnM` enum type with values like `Nrml`, `Mltp`, `Scrn`, `Dslv`, etc.

**Techniques:**
- `bvlT` for bevel technique: `SfBL` (softer), `PrBL` (precise)
- `GlwT` for glow technique: `SfBL`, `PrBL`

**Bevel Styles:**
- `BESl` enum: `InrB` (inner), `OtrB` (outer), `Embs` (emboss), `PlEb` (pillow emboss), `Embs` (stroke emboss)

**Glow Source:**
- `IGSr` enum: `SrcC` (center), `SrcE` (edge)

**Sources:** [src/descriptor.ts](), [src/additionalInfo.ts:521-543]()

## Color, Gradient, and Pattern Support

Effects can use colors, gradients, or patterns as fill sources. The library handles conversion between descriptor format and TypeScript interfaces.

### Color Support

Colors are stored as `RGBC` descriptors with `Rd  `, `Grn `, `Bl  ` double values (0-255 range). The library also supports other color spaces through descriptor conversion.

### Gradient Support

Gradients in effects can be:
- **Solid gradients** (`EffectSolidGradient`) with color stops and opacity stops
- **Noise gradients** (`EffectNoiseGradient`) with procedural generation

Gradient properties include:
- `name` - Gradient preset name
- `type` - `'linear'`, `'radial'`, `'angle'`, etc.
- `colorStops` - Array of color positions
- `opacityStops` - Array of opacity positions
- `smoothness` - Gradient smoothness
- `reverse` - Reverse gradient direction
- `dither` - Enable dithering

### Pattern Support

Patterns (`EffectPattern`) include:
- `name` - Pattern name
- `id` - Pattern unique identifier
- `phase` - Pattern phase offset

**Sources:** [src/descriptor.ts](), [src/psd.ts]()

## Legacy Effect Format (lrFX)

The `lrFX` handler uses binary serialization for backward compatibility with older PSD files. This format:

1. Does not support multiple effect instances (arrays are limited to single elements)
2. Uses fixed-size binary structures instead of descriptors
3. Stores effects in a specific binary order
4. Has less flexibility for new effect properties

The `readEffects()` and `writeEffects()` functions in `effectsHelpers.ts` handle this binary format, but the modern `lmfx` format is preferred for new files.

**Sources:** [src/additionalInfo.ts:545-556](), [src/effectsHelpers.ts]()

---

# Page: Adjustment Layers

# Adjustment Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/descriptor.ts](src/descriptor.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)

</details>



This page documents how adjustment layers are implemented and managed in the ag-psd library. Adjustment layers apply color and tonal adjustments to the image without permanently modifying the pixels. The library supports reading and writing various types of adjustment layers from Photoshop documents.

## Architecture Overview

In ag-psd, adjustment layers are represented as Layer objects with an `adjustment` property that contains the specific adjustment settings. Each adjustment type has its own data structure and is processed by dedicated handlers during reading and writing operations.

```mermaid
flowchart TD
    subgraph "Layer Structure"
        Layer["Layer"] -->|"Contains"| Properties["name, visible, opacity, etc."]
        Layer -->|"May have"| Adjustment["adjustment: { type: string, ... }"]
        Adjustment -->|"One of types"| AdjTypes["brightness/contrast\nlevels\ncurves\nexposure\nvibrance\nhue/saturation\ncolor balance\nblack & white\nphoto filter\nchannel mixer\ncolor lookup\ninvert\nposterize\nthreshold\ngradient map\nselective color"]
        Adjustment -->|"Type-specific"| Parameters["Type-specific parameters\n(brightness, contrast, levels, etc.)"]
    end
```

Sources: [src/additionalInfo.ts:3995-5126]()

## Adjustment Layer Handlers

Adjustment layer handlers are registered using the `addHandler` function. Each handler consists of:

1. A key (signature like 'brit' for brightness/contrast)
2. A condition function that checks if a layer has an adjustment of a specific type
3. A read function that parses binary data from a PSD file
4. A write function that serializes adjustment data to binary format

The condition function uses the `adjustmentType` helper function:

```mermaid
flowchart LR
    infoHandlers["infoHandlers[]"] -->|"Contains"| Handlers["Multiple Handlers"]
    Handlers -->|"Has"| Handler["Handler: { key, has, read, write }"]
    Handler -->|"Uses"| AdjustmentType["adjustmentType() function"]
    AdjustmentType -->|"Checks"| LayerType["target.adjustment && target.adjustment.type === type"]
```

Sources: [src/additionalInfo.ts:33-37](), [src/additionalInfo.ts:3995-3997]()

## Supported Adjustment Types

The library supports the following adjustment types:

| Adjustment Type | Signature | Description |
|-----------------|-----------|-------------|
| Brightness/Contrast | 'brit' | Adjusts brightness and contrast values |
| Levels | 'levl' | Adjusts input/output levels for shadows, midtones, and highlights |
| Curves | 'curv' | Applies custom curve adjustments to channels |
| Exposure | 'expA' | Adjusts exposure, offset, and gamma |
| Vibrance | 'vibA' | Adjusts vibrance and saturation |
| Hue/Saturation | 'hue2' | Adjusts hue, saturation, and lightness |
| Color Balance | 'blnc' | Adjusts color balance in shadows, midtones, and highlights |
| Black & White | 'blwh' | Converts to black and white with custom channel mixing |
| Photo Filter | 'phfl' | Applies a color filter effect |
| Channel Mixer | 'mixr' | Mixes color channels |
| Color Lookup | 'clrL' | Applies a color lookup table |
| Invert | 'nvrt' | Inverts colors |
| Posterize | 'post' | Reduces the number of color levels |
| Threshold | 'thrs' | Converts to black and white based on a threshold |
| Gradient Map | 'grdm' | Maps grayscale values to colors from a gradient |
| Selective Color | 'selc' | Adjusts specific color ranges |

Sources: [src/additionalInfo.ts:3996-4764]()

## Adjustment Data Structures

Each adjustment type has its own interface that defines its properties. The main data structures are shown below:

```mermaid
classDiagram
    class AdjustmentBase {
        +string type
    }
    
    class BrightnessAdjustment {
        +string type = "brightness/contrast"
        +number brightness
        +number contrast
        +number meanValue
        +boolean labColorOnly
        +boolean useLegacy
        +boolean auto
    }
    
    class LevelsAdjustment {
        +string type = "levels"
        +LevelsAdjustmentChannel rgb
        +LevelsAdjustmentChannel red
        +LevelsAdjustmentChannel green
        +LevelsAdjustmentChannel blue
        +number presetKind
        +string presetFileName
    }
    
    class CurvesAdjustment {
        +string type = "curves"
        +CurvesAdjustmentChannel rgb
        +CurvesAdjustmentChannel red
        +CurvesAdjustmentChannel green
        +CurvesAdjustmentChannel blue
        +number presetKind
        +string presetFileName
    }
    
    AdjustmentBase <|-- BrightnessAdjustment
    AdjustmentBase <|-- LevelsAdjustment
    AdjustmentBase <|-- CurvesAdjustment
    
    class LevelsAdjustmentChannel {
        +number shadowInput
        +number highlightInput
        +number shadowOutput
        +number highlightOutput
        +number midtoneInput
    }
    
    class CurvesAdjustmentChannel {
        +Array~Point~ points
    }
    
    LevelsAdjustment --> LevelsAdjustmentChannel
    CurvesAdjustment --> CurvesAdjustmentChannel
```

Sources: [src/additionalInfo.ts:4](), [src/additionalInfo.ts:4022-4037](), [src/additionalInfo.ts:4075-4097]()

## Reading and Writing Process

### Reading Adjustment Layers

When reading a PSD file, the library processes each layer's additional information blocks:

```mermaid
flowchart TD
    ReadPSD["Read PSD"] --> ProcessLayers["Process Layers"]
    ProcessLayers --> ReadAdditionalInfo["Read Additional Info"]
    ReadAdditionalInfo -->|"For each block"| CheckSignature["Check signature (e.g., 'brit', 'levl')"]
    CheckSignature -->|"Find handler"| InvokeHandler["Invoke appropriate handler"]
    InvokeHandler --> CreateAdjustment["Create adjustment object"]
    CreateAdjustment --> AssignToLayer["Assign to layer.adjustment"]
```

For example, the brightness/contrast handler reads values like this:

```javascript
target.adjustment = {
    type: 'brightness/contrast',
    brightness: readInt16(reader),
    contrast: readInt16(reader),
    meanValue: readInt16(reader),
    labColorOnly: !!readUint8(reader),
    useLegacy: true,
};
```

Sources: [src/additionalInfo.ts:3996-4020]()

### Writing Adjustment Layers

When writing a PSD file, the library serializes adjustment properties to binary format:

```mermaid
flowchart TD
    WritePSD["Write PSD"] --> WriteLayers["Process Layers"]
    WriteLayers --> WriteAdditionalInfo["Write Additional Info"]
    WriteAdditionalInfo -->|"For adjustment"| IdentifyType["Identify adjustment type"]
    IdentifyType -->|"Find handler"| InvokeWriteHandler["Invoke appropriate write handler"]
    InvokeWriteHandler --> SerializeAdjustment["Serialize adjustment properties"]
    SerializeAdjustment --> WriteToFile["Write to PSD file"]
```

For example, the brightness/contrast write handler:

```javascript
const info = target.adjustment as BrightnessAdjustment;
writeInt16(writer, info.brightness || 0);
writeInt16(writer, info.contrast || 0);
writeInt16(writer, info.meanValue ?? 127);
writeUint8(writer, info.labColorOnly ? 1 : 0);
writeZeros(writer, 1);
```

Sources: [src/additionalInfo.ts:4012-4020]()

## Detailed Adjustment Type Implementations

### Brightness/Contrast

The Brightness/Contrast adjustment includes settings for brightness, contrast, mean value, and lab color only mode. There are two versions of this adjustment:

1. Legacy version ('brit') - Simple brightness and contrast controls
2. Modern version ('CgEd') - Advanced controls with additional options

Sources: [src/additionalInfo.ts:3996-4020](), [src/additionalInfo.ts:4794-4882]()

### Levels

The Levels adjustment includes input and output levels for shadows, midtones, and highlights for each color channel (RGB, Red, Green, Blue). Each channel has the following properties:

- shadowInput
- highlightInput
- shadowOutput
- highlightOutput
- midtoneInput

Sources: [src/additionalInfo.ts:4022-4073]()

### Curves

The Curves adjustment stores curve points for each color channel (RGB, Red, Green, Blue). Each point has input and output values defining the tone curve.

Sources: [src/additionalInfo.ts:4075-4169]()

### Color Balance

The Color Balance adjustment includes color balance values for shadows, midtones, and highlights, with properties for cyan-red, magenta-green, and yellow-blue adjustments.

Sources: [src/additionalInfo.ts:4280-4316]()

### Gradient Map

The Gradient Map adjustment is one of the more complex types, including:

- Gradient type (solid or noise)
- Color stops (location, midpoint, color)
- Opacity stops (location, midpoint, opacity)
- Various settings like smoothness, roughness, color model

Sources: [src/additionalInfo.ts:4584-4706]()

## Working with Adjustment Layers

### Creating an Adjustment Layer

To create an adjustment layer programmatically:

```javascript
const levelsLayer = {
  name: 'Levels Adjustment',
  adjustment: {
    type: 'levels',
    rgb: {
      shadowInput: 0,
      highlightInput: 255,
      shadowOutput: 0,
      highlightOutput: 255,
      midtoneInput: 1.0
    }
  }
};

// Add this layer to your PSD object
psd.children.push(levelsLayer);
```

### Reading Adjustment Properties

To access adjustment properties from an existing layer:

```javascript
if (layer.adjustment && layer.adjustment.type === 'levels') {
  const rgb = layer.adjustment.rgb;
  console.log('Shadow Input:', rgb.shadowInput);
  console.log('Highlight Input:', rgb.highlightInput);
  console.log('Midtone Input:', rgb.midtoneInput);
}
```

## Extension Points

The ag-psd library uses a plugin-like architecture for handling adjustment layers, making it easy to extend with new adjustment types. To add support for a new adjustment type:

1. Define the interface for the adjustment
2. Create a handler using the `addHandler` function
3. Implement the read and write methods for the handler

Sources: [src/additionalInfo.ts:33-37]()

## Preset Support

Some adjustment types (like levels, curves, and channel mixer) support presets through:

- presetKind - Indicates the type of preset
- presetFileName - Stores the name of the preset file

This allows for saving and loading adjustment presets.

Sources: [src/additionalInfo.ts:4776-4792]()

---

# Page: Smart Objects and Linked Files

# Smart Objects and Linked Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)

</details>



## Purpose and Scope

This page documents the smart object and linked file systems in ag-psd. Smart objects in Photoshop preserve source image data in a non-destructive format by referencing external or embedded files. This page covers the `PlacedLayer` data structure, linked file management, the extensive smart object filter system, and the handlers (`PlLd`, `SoLd`, `lnk2`, `lnkE`) that serialize these features.

For information about vector fills and strokes, see [Vector Layers](#5.3). For layer blending effects, see [Layer Effects](#5.4). For text warping, see [Text Layers](#5.2).

## Overview

Smart objects allow non-destructive editing by storing a reference to source content (either embedded or external) along with transformation and filter information. The layer displays the result of applying these transformations and filters to the source, but the original data remains unmodified.

### Architecture

```mermaid
graph TB
    subgraph "Layer with Smart Object"
        LAYER["Layer<br/>(LayerAdditionalInfo)"]
        PLACED["placedLayer:<br/>PlacedLayer"]
    end
    
    subgraph "Document-Level Storage"
        LINKED["linkedFiles:<br/>LinkedFile[]"]
    end
    
    subgraph "PlacedLayer Properties"
        ID["id: string<br/>(GUID)"]
        TYPE["type: PlacedLayerType<br/>'vector' | 'raster' | 'image stack'"]
        TRANS["transform: number[]<br/>(8 values: x,y of 4 corners)"]
        SIZE["width, height:<br/>number (original size)"]
        WARP["warp?: Warp<br/>(distortion)"]
        FILTER["filter?:<br/>PlacedLayerFilter"]
    end
    
    subgraph "LinkedFile Properties"
        LF_ID["id: string<br/>(GUID)"]
        LF_NAME["name: string"]
        LF_DATA["data?: Uint8Array<br/>(embedded content)"]
        LF_EXTERNAL["linkedFile?:<br/>(external file metadata)"]
    end
    
    LAYER --> PLACED
    PLACED --> ID
    PLACED --> TYPE
    PLACED --> TRANS
    PLACED --> SIZE
    PLACED --> WARP
    PLACED --> FILTER
    
    LINKED --> LF_ID
    LINKED --> LF_NAME
    LINKED --> LF_DATA
    LINKED --> LF_EXTERNAL
    
    ID -."references by GUID".-> LF_ID
    
    style PLACED fill:#e1ffe1
    style LINKED fill:#ffe1e1
```

Sources: [src/psd.ts:1229-1249](), [src/psd.ts:712-734](), [src/psd.ts:1359-1530]()

## PlacedLayer Data Structure

### Core Properties

The `PlacedLayer` interface defines a smart object's configuration:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `id` | `string` | Yes | GUID linking to entry in `psd.linkedFiles` |
| `placed` | `string` | No | Unique placement instance identifier |
| `type` | `PlacedLayerType` | Yes | Source type: `'unknown'`, `'vector'`, `'raster'`, `'image stack'` |
| `transform` | `number[]` | Yes | 8 numbers representing x,y coordinates of 4 corners |
| `nonAffineTransform` | `number[]` | No | Non-affine transform if different from `transform` |
| `width` | `number` | No | Original width of linked content |
| `height` | `number` | No | Original height of linked content |
| `resolution` | `UnitsValue` | No | Resolution with units |

Sources: [src/psd.ts:1229-1249]()

### Multi-Page and Video Support

For PDF and video files, additional properties track page/frame information:

| Property | Type | Description |
|----------|------|-------------|
| `pageNumber` | `number` | Current page (for PDF) |
| `totalPages` | `number` | Total pages in document |
| `frameStep` | `Fraction` | Frame step for video (`{ numerator, denominator }`) |
| `duration` | `Fraction` | Video duration |
| `frameCount` | `number` | Total frames in video |

Sources: [src/psd.ts:1229-1249](), [src/psd.ts:1303-1306]()

### Composition and Crop

| Property | Type | Description |
|----------|------|-------------|
| `crop` | `number` | Crop settings |
| `comp` | `number` | Layer composition ID to display |
| `compInfo` | `{ compID: number; originalCompID: number }` | Composition metadata |

Sources: [src/psd.ts:1229-1249]()

### Transform System

The `transform` array contains 8 values representing the x,y coordinates of the four corners of the transformed content:

```
[x0, y0, x1, y1, x2, y2, x3, y3]
```

Where the corners are ordered: top-left, top-right, bottom-left, bottom-right.

```mermaid
graph LR
    subgraph "Original Content"
        O_TL["(0, 0)"]
        O_TR["(width, 0)"]
        O_BL["(0, height)"]
        O_BR["(width, height)"]
    end
    
    subgraph "Transformed Corners"
        T_TL["(x0, y0)<br/>top-left"]
        T_TR["(x1, y1)<br/>top-right"]
        T_BL["(x2, y2)<br/>bottom-left"]
        T_BR["(x3, y3)<br/>bottom-right"]
    end
    
    O_TL -.transform.-> T_TL
    O_TR -.transform.-> T_TR
    O_BL -.transform.-> T_BL
    O_BR -.transform.-> T_BR
```

The `nonAffineTransform` property stores a different transformation when the smart object has a non-affine distortion applied (added in version 14.3.2).

Sources: [src/psd.ts:1229-1249](), [CHANGELOG.md:164-165]()

### Warp

Smart objects can have warps applied. The warp is relative to the linked image size, not the document size:

```typescript
warp?: Warp
```

The `Warp` interface supports both preset warp styles and custom mesh-based warps. See [Text Layers](#5.2) for detailed warp structure documentation.

Sources: [src/psd.ts:1229-1249](), [src/psd.ts:269-288]()

## LinkedFile Structure

Linked files are stored at the document level in `psd.linkedFiles` array. Each smart object layer references its source by matching GUIDs.

### Required Fields

| Property | Type | Description |
|----------|------|-------------|
| `id` | `string` | GUID in format: `20953ddb-9391-11ec-b4f1-c15674f50bc4` |
| `name` | `string` | File name (e.g., `'image.png'`) |

### Optional Metadata

| Property | Type | Description |
|----------|------|-------------|
| `type` | `string` | MIME type or file type identifier |
| `creator` | `string` | Creator application identifier |
| `time` | `string` | Timestamp for external files (changed from `Date` in v15.1.0) |
| `childDocumentID` | `string` | Child document identifier |
| `assetModTime` | `number` | Asset modification timestamp |
| `assetLockedState` | `number` | Lock state flag |

Sources: [src/psd.ts:712-734](), [CHANGELOG.md:132-133]()

### Embedded vs. External Files

**Embedded Files:**
```typescript
data?: Uint8Array  // Complete file data embedded in PSD
```

When `data` is present, the file content is stored inside the PSD file.

**External Files:**
```typescript
linkedFile?: {
  fileSize: number;      // Size in bytes
  name: string;          // File name
  fullPath: string;      // Full file system path
  originalPath: string;  // Path when originally linked
  relativePath: string;  // Relative path from PSD location
}
```

When `linkedFile` is present, the file is stored externally and referenced by path.

Sources: [src/psd.ts:712-734]()

### Composition Descriptor

For smart objects containing compositions:

```typescript
descriptor?: {
  compInfo: {
    compID: number;          // Current composition ID
    originalCompID: number;  // Original composition ID
  };
}
```

Sources: [src/psd.ts:712-734]()

## Handler System

### PlLd and SoLd Handlers

```mermaid
graph TB
    subgraph "InfoHandler Registration"
        ADD["addHandler(key, has, read, write)"]
    end
    
    subgraph "Smart Object Handlers"
        PLLD["PlLd handler<br/>(Placed Layer Data)"]
        SOLD["SoLd handler<br/>(Smart Object Layer Data)"]
    end
    
    subgraph "Read Operations"
        READ_DESC["readVersionAndDescriptor<br/>(parse descriptor data)"]
        PARSE_PLACED["Parse PlacedLayer<br/>from descriptor"]
    end
    
    subgraph "Write Operations"
        BUILD_DESC["Build descriptor<br/>from PlacedLayer"]
        WRITE_DESC["writeVersionAndDescriptor<br/>(serialize descriptor)"]
    end
    
    subgraph "Layer Property"
        LAYER_PLACED["layer.placedLayer:<br/>PlacedLayer | undefined"]
    end
    
    ADD --> PLLD
    ADD --> SOLD
    
    PLLD --> READ_DESC
    SOLD --> READ_DESC
    READ_DESC --> PARSE_PLACED
    PARSE_PLACED --> LAYER_PLACED
    
    LAYER_PLACED --> BUILD_DESC
    BUILD_DESC --> WRITE_DESC
    WRITE_DESC --> PLLD
    WRITE_DESC --> SOLD
```

Both handlers serialize the `placedLayer` property using Photoshop's descriptor format, converting between the `PlacedLayer` interface and internal descriptor structures.

Sources: [src/additionalInfo.ts:1-11](), [Diagram 3]()

### lnk2 and lnkE Handlers

```mermaid
graph TB
    subgraph "ResourceHandler Registration"
        RES_ADD["addHandler(id, has, read, write)"]
    end
    
    subgraph "Linked File Handlers"
        LNK2["lnk2 handler<br/>(resource 1426)<br/>Linked Files 2"]
        LNKE["lnkE handler<br/>(resource 1427)<br/>Linked Files Extended"]
    end
    
    subgraph "Document Property"
        PSD_LINKED["psd.linkedFiles:<br/>LinkedFile[]"]
    end
    
    subgraph "Read Process"
        READ_LNK["Read linked file<br/>descriptors"]
        PARSE_LNK["Parse LinkedFile<br/>objects"]
    end
    
    subgraph "Write Process"
        BUILD_LNK["Build linked file<br/>descriptors"]
        WRITE_LNK["Write descriptors<br/>to resource"]
    end
    
    RES_ADD --> LNK2
    RES_ADD --> LNKE
    
    LNK2 --> READ_LNK
    LNKE --> READ_LNK
    READ_LNK --> PARSE_LNK
    PARSE_LNK --> PSD_LINKED
    
    PSD_LINKED --> BUILD_LNK
    BUILD_LNK --> WRITE_LNK
    WRITE_LNK --> LNK2
    WRITE_LNK --> LNKE
```

The `lnk2` and `lnkE` handlers are image resource handlers (not layer handlers) that store the linked file registry at the document level. Fixed handling for external linked files in version 23.0.0.

Sources: [Diagram 3](), [CHANGELOG.md:50-51](), [src/additionalInfo.ts:1-11]()

## Smart Object Filters

### PlacedLayerFilter Structure

Smart objects can have multiple filters applied in a stack:

```typescript
interface PlacedLayerFilter {
  enabled: boolean;              // Overall filter stack enabled
  validAtPosition: boolean;      // Valid at current position
  maskEnabled: boolean;          // Filter mask enabled
  maskLinked: boolean;           // Mask linked to layer
  maskExtendWithWhite: boolean;  // Extend mask with white
  list: Filter[];                // Array of applied filters
}
```

Sources: [src/psd.ts:1218-1225]()

### Filter Base Structure

Each filter in the `list` array has common properties:

```typescript
type Filter = FilterVariant & {
  name: string;           // Filter name
  opacity: number;        // Filter opacity (0-1)
  blendMode: BlendMode;   // Blending mode
  enabled: boolean;       // Filter enabled
  hasOptions: boolean;    // Has user options
  foregroundColor: Color; // Foreground color at time of application
  backgroundColor: Color; // Background color at time of application
}
```

Sources: [src/psd.ts:1208-1216]()

### Filter Types Overview

The library supports 60+ filter types across multiple categories:

```mermaid
graph TB
    subgraph "Filter Categories"
        BLUR["Blur Filters<br/>(12 types)"]
        DISTORT["Distort Filters<br/>(11 types)"]
        NOISE["Noise Filters<br/>(4 types)"]
        PIXELATE["Pixelate Filters<br/>(7 types)"]
        RENDER["Render Filters<br/>(3 types)"]
        SHARPEN["Sharpen Filters<br/>(4 types)"]
        STYLIZE["Stylize Filters<br/>(8 types)"]
        OTHER["Other Filters<br/>(11 types)"]
    end
    
    BLUR --> BL1["average"]
    BLUR --> BL2["blur / blur more"]
    BLUR --> BL3["box blur"]
    BLUR --> BL4["gaussian blur"]
    BLUR --> BL5["motion blur"]
    BLUR --> BL6["radial blur"]
    BLUR --> BL7["shape blur"]
    BLUR --> BL8["smart blur"]
    BLUR --> BL9["surface blur"]
    
    DISTORT --> D1["displace"]
    DISTORT --> D2["pinch"]
    DISTORT --> D3["polar coordinates"]
    DISTORT --> D4["ripple"]
    DISTORT --> D5["shear"]
    DISTORT --> D6["spherize"]
    DISTORT --> D7["twirl"]
    DISTORT --> D8["wave"]
    DISTORT --> D9["zigzag"]
    DISTORT --> D10["liquify"]
    DISTORT --> D11["perspective warp"]
    
    SHARPEN --> S1["sharpen"]
    SHARPEN --> S2["sharpen edges / more"]
    SHARPEN --> S3["smart sharpen"]
    SHARPEN --> S4["unsharp mask"]
    
    OTHER --> O1["puppet"]
    OTHER --> O2["oil paint"]
    OTHER --> O3["curves"]
    OTHER --> O4["brightness/contrast"]
    OTHER --> O5["invert"]
```

Sources: [src/psd.ts:736-1181]()

### Blur Filter Examples

**Gaussian Blur:**
```typescript
{
  type: 'gaussian blur';
  filter: {
    radius: UnitsValue;  // Blur radius with units
  };
}
```

**Motion Blur:**
```typescript
{
  type: 'motion blur';
  filter: {
    angle: number;       // Degrees
    distance: UnitsValue;
  };
}
```

**Radial Blur:**
```typescript
{
  type: 'radial blur';
  filter: {
    amount: number;
    method: 'spin' | 'zoom';
    quality: 'draft' | 'good' | 'best';
  };
}
```

Sources: [src/psd.ts:738-780]()

### Distortion Filter Examples

**Liquify:**
```typescript
{
  type: 'liquify';
  filter: {
    liquifyMesh: Uint8Array;  // Serialized mesh data
  };
}
```

**Perspective Warp:**
```typescript
{
  type: 'perspective warp';
  filter: {
    quads: number[][];                              // Quad indices
    vertices: { x: UnitsValue; y: UnitsValue; }[];  // Original vertices
    warpedVertices: { x: UnitsValue; y: UnitsValue; }[]; // Warped positions
  };
}
```

**Wave:**
```typescript
{
  type: 'wave';
  filter: {
    numberOfGenerators: number;
    type: 'sine' | 'triangle' | 'square';
    wavelength: { min: number; max: number };
    amplitude: { min: number; max: number };
    scale: { x: number; y: number };
    randomSeed: number;
    undefinedAreas: 'wrap around' | 'repeat edge pixels';
  };
}
```

Sources: [src/psd.ts:1149-1160](), [src/psd.ts:829-838](), [CHANGELOG.md:47-48]()

### Puppet Filter

The puppet filter supports non-destructive puppet warp transformations:

```typescript
{
  type: 'puppet';
  filter: {
    rigidType: boolean;
    bounds: { x: number; y: number; }[];
    puppetShapeList: {
      rigidType: boolean;
      originalVertexArray: { x: number; y: number; }[];
      deformedVertexArray: { x: number; y: number; }[];
      indexArray: number[];
      pinOffsets: { x: number; y: number; }[];
      posFinalPins: { x: number; y: number; }[];
      pinVertexIndices: number[];
      selectedPin: number[];
      pinPosition: { x: number; y: number; }[];
      pinRotation: number[];     // Degrees
      pinOverlay: boolean[];
      pinDepth: number[];
      meshQuality: number;
      meshExpansion: number;
      meshRigidity: number;
      imageResolution: number;
      meshBoundaryPath: { /* path data */ };
    }[];
  };
}
```

Added in version 15.3.0.

Sources: [src/psd.ts:1056-1094](), [CHANGELOG.md:121-122]()

### Adjustment Filter Examples

**Curves:**
```typescript
{
  type: 'curves';
  filter: {
    presetKind: 'custom' | 'default';
    adjustments?: ({
      channels: ('composite' | 'red' | 'green' | 'blue')[];
      curve: { x: number; y: number; curved?: boolean; }[];
    } | {
      channels: ('composite' | 'red' | 'green' | 'blue')[];
      values: number[];
    })[];
  };
}
```

**Brightness/Contrast:**
```typescript
{
  type: 'brightness/contrast';
  filter: {
    brightness: number;
    contrast: number;
    useLegacy: boolean;
  };
}
```

Sources: [src/psd.ts:1161-1181](), [CHANGELOG.md:38-39]()

### Oil Paint Filter

**Standard Oil Paint:**
```typescript
{
  type: 'oil paint';
  filter: {
    lightingOn: boolean;
    stylization: number;
    cleanliness: number;
    brushScale: number;
    microBrush: number;
    lightDirection: number;  // Degrees
    specularity: number;
  };
}
```

**Plugin-Based Oil Paint:**
```typescript
{
  type: 'oil paint plugin';
  filter: {
    name: string;
    gpu: boolean;
    lighting: boolean;
    parameters: {
      name: string;
      value: number;
    }[];
  };
}
```

Sources: [src/psd.ts:1096-1107](), [src/psd.ts:1138-1148]()

## Usage Examples

### Creating a Smart Object Layer

```typescript
const psd: Psd = {
  width: 1000,
  height: 800,
  children: [
    {
      name: 'Smart Object',
      left: 100,
      top: 100,
      right: 600,
      bottom: 500,
      placedLayer: {
        id: '20953ddb-9391-11ec-b4f1-c15674f50bc4',
        type: 'raster',
        transform: [100, 100, 600, 100, 600, 500, 100, 500],
        width: 500,
        height: 400,
      },
    },
  ],
  linkedFiles: [
    {
      id: '20953ddb-9391-11ec-b4f1-c15674f50bc4',
      name: 'source.png',
      data: imageFileData,  // Uint8Array of PNG/JPEG/etc.
    },
  ],
};
```

Sources: [src/test/psdWriter.spec.ts:343-382]()

### External Linked File

```typescript
const psd: Psd = {
  width: 1000,
  height: 800,
  children: [
    {
      name: 'External Smart Object',
      placedLayer: {
        id: 'f4a8e9c0-1234-5678-9abc-def012345678',
        type: 'raster',
        transform: [0, 0, 1000, 0, 1000, 800, 0, 800],
        width: 2000,
        height: 1600,
      },
    },
  ],
  linkedFiles: [
    {
      id: 'f4a8e9c0-1234-5678-9abc-def012345678',
      name: 'external-image.png',
      linkedFile: {
        fileSize: 1024000,
        name: 'external-image.png',
        fullPath: '/Users/username/images/external-image.png',
        originalPath: '/Users/username/images/external-image.png',
        relativePath: '../images/external-image.png',
      },
    },
  ],
};
```

### Smart Object with Warp

```typescript
{
  name: 'Warped Smart Object',
  placedLayer: {
    id: '...',
    type: 'raster',
    transform: [0, 0, 500, 0, 500, 300, 0, 300],
    width: 500,
    height: 300,
    warp: {
      style: 'arc',
      value: 50,
      perspective: 0,
      perspectiveOther: 0,
      rotate: 'horizontal',
    },
  },
}
```

Note: Warp coordinates are relative to the linked image size (500x300), not document coordinates.

Sources: [src/psd.ts:1229-1249](), [src/psd.ts:269-288]()

### Smart Object with Filters

```typescript
{
  name: 'Filtered Smart Object',
  placedLayer: {
    id: '...',
    type: 'raster',
    transform: [0, 0, 800, 0, 800, 600, 0, 600],
    filter: {
      enabled: true,
      validAtPosition: true,
      maskEnabled: false,
      maskLinked: true,
      maskExtendWithWhite: false,
      list: [
        {
          name: 'Gaussian Blur',
          type: 'gaussian blur',
          opacity: 1.0,
          blendMode: 'normal',
          enabled: true,
          hasOptions: true,
          foregroundColor: { r: 0, g: 0, b: 0 },
          backgroundColor: { r: 255, g: 255, b: 255 },
          filter: {
            radius: { units: 'Pixels', value: 5.0 },
          },
        },
      ],
    },
  },
}
```

Sources: [src/psd.ts:1218-1225](), [src/psd.ts:1208-1216]()

### Reading Smart Objects

```typescript
import { readPsd } from 'ag-psd';

const psd = readPsd(buffer);

// Iterate through layers with smart objects
for (const layer of psd.children || []) {
  if (layer.placedLayer) {
    console.log('Smart object:', layer.name);
    console.log('Type:', layer.placedLayer.type);
    console.log('Transform:', layer.placedLayer.transform);
    
    // Find linked file
    const linkedFile = psd.linkedFiles?.find(
      f => f.id === layer.placedLayer.id
    );
    
    if (linkedFile) {
      console.log('Linked file:', linkedFile.name);
      if (linkedFile.data) {
        console.log('Embedded, size:', linkedFile.data.length);
      } else if (linkedFile.linkedFile) {
        console.log('External:', linkedFile.linkedFile.fullPath);
      }
    }
    
    // Check for filters
    if (layer.placedLayer.filter) {
      console.log('Filters:', layer.placedLayer.filter.list.length);
      for (const filter of layer.placedLayer.filter.list) {
        console.log('- Filter:', filter.type, filter.name);
      }
    }
  }
}
```

## Version History and Breaking Changes

### Version 23.0.0
Fixed handling of externally linked files in smart object layers.

### Version 17.0.3
Added extra error checks and fixed writing PSD files without `placedLayer.warp` field.

### Version 17.0.0
Added support for basic set of smart layer filters. Changed filter typing structure.

### Version 15.3.0
Added support for puppet filter.

### Version 15.1.0
Changed `LinkedFile.time` from `Date` to `string` type.

### Version 14.3.2
Added `nonAffineTransform` field for when non-affine transform differs from regular transform.

### Version 11.4.0
Fixed issues with handling smart objects and vector layers.

### Version 11.2.0
Added handling for smart objects (initial implementation).

Sources: [CHANGELOG.md:50-51](), [CHANGELOG.md:100-103](), [CHANGELOG.md:114-115](), [CHANGELOG.md:121-122](), [CHANGELOG.md:132-133](), [CHANGELOG.md:164-165](), [CHANGELOG.md:259-260](), [CHANGELOG.md:269-270]()

## Limitations and Notes

1. **GUID Format**: The `id` field must be a valid GUID in the format `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`. Invalid GUIDs may cause Photoshop to fail opening the file.

2. **Transform Array**: The `transform` array must always contain exactly 8 values representing 4 corner points.

3. **Warp Coordinates**: When using `warp` on smart objects, coordinates are relative to the linked image dimensions (`width` × `height`), not the document or layer dimensions.

4. **Filter Support**: Not all Photoshop filters are fully supported. Some complex filters may have partial implementations.

5. **External Files**: When using external linked files, the paths are platform-specific. Cross-platform compatibility may require path adjustments.

6. **Data Integrity**: Modifying `linkedFiles` after creating references may break smart object associations. Ensure GUID consistency.

7. **Layer ID Requirement**: When writing documents with smart objects, layer IDs may need to be provided to avoid errors during serialization (handlers track IDs for references).

Sources: [src/psd.ts:712-734](), [src/psd.ts:1229-1249](), [src/test/psdWriter.spec.ts:343-382]()

---

# Page: Layer Masks

# Layer Masks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)
- [src/psdReader.ts](src/psdReader.ts)

</details>



Layer masks in ag-psd control layer transparency through bitmap or vector-based masking. This page covers the three types of masks supported by the library: bitmap layer masks (user masks), real masks, and vector masks. For information about vector content and paths used in vector masks, see [Vector Layers](#5.3). For layer effects that can interact with masks, see [Layer Effects](#5.4).

## Mask Types and Architecture

PSD files support three distinct mask types per layer, each stored differently and serving different purposes:

**Mask Type Overview**

```mermaid
graph TB
    Layer["Layer Interface"]
    
    subgraph "Mask Properties"
        UserMask["mask: LayerMaskData<br/>User-created bitmap mask"]
        RealMask["realMask: LayerMaskData<br/>Secondary bitmap mask"]
        VectorMask["vectorMask: LayerVectorMask<br/>Path-based mask"]
    end
    
    subgraph "Bitmap Mask Structure"
        MaskBounds["Bounds (top, left,<br/>bottom, right)"]
        MaskProps["Properties<br/>(disabled, defaultColor,<br/>positionRelativeToLayer,<br/>fromVectorData)"]
        MaskParams["Parameters<br/>(userMaskDensity,<br/>userMaskFeather,<br/>vectorMaskDensity,<br/>vectorMaskFeather)"]
        MaskData["Image Data<br/>(canvas or imageData)"]
    end
    
    subgraph "Vector Mask Structure"
        VectorPaths["paths: BezierPath[]"]
        VectorFlags["Flags (invert,<br/>notLink, disable,<br/>fillStartsWithAllPixels)"]
        VectorClip["clipboard: bounds<br/>and resolution"]
    end
    
    Layer --> UserMask
    Layer --> RealMask
    Layer --> VectorMask
    
    UserMask --> MaskBounds
    UserMask --> MaskProps
    UserMask --> MaskParams
    UserMask --> MaskData
    
    RealMask --> MaskBounds
    RealMask --> MaskProps
    RealMask --> MaskParams
    RealMask --> MaskData
    
    VectorMask --> VectorPaths
    VectorMask --> VectorFlags
    VectorMask --> VectorClip
```

Sources: [src/psd.ts:234-249](), [src/psd.ts:1279-1292](), [src/psd.ts:1360-1411]()

## LayerMaskData Interface

Bitmap masks (both user masks and real masks) use the `LayerMaskData` interface, which stores both metadata and pixel data:

| Property | Type | Description |
|----------|------|-------------|
| `top` | `number` | Top coordinate of mask bounds |
| `left` | `number` | Left coordinate of mask bounds |
| `bottom` | `number` | Bottom coordinate of mask bounds |
| `right` | `number` | Right coordinate of mask bounds |
| `defaultColor` | `number` | Default mask color (0 or 255) |
| `disabled` | `boolean` | Whether mask is disabled |
| `positionRelativeToLayer` | `boolean` | Mask position is relative to layer bounds |
| `fromVectorData` | `boolean` | Mask generated from vector data vs user-created bitmap |
| `userMaskDensity` | `number` | User mask density (0-1) |
| `userMaskFeather` | `number` | User mask feather radius in pixels |
| `vectorMaskDensity` | `number` | Vector mask density (0-1) |
| `vectorMaskFeather` | `number` | Vector mask feather radius |
| `canvas` | `HTMLCanvasElement` | Rendered mask (if `useImageData` is false) |
| `imageData` | `PixelData` | Raw mask pixel data (if `useImageData` is true) |

Sources: [src/psd.ts:234-249]()

## Reading Layer Masks from PSD Files

**Mask Reading Pipeline**

```mermaid
graph TB
    ReadLayer["readLayerRecord<br/>(psdReader.ts:395)"]
    ReadMaskData["readLayerMaskData<br/>(psdReader.ts:454)"]
    ReadChannelData["readLayerChannelImageData<br/>(psdReader.ts:520)"]
    ReadAdditionalInfo["readAdditionalLayerInfo<br/>(psdReader.ts:749)"]
    
    subgraph "Layer Record Section"
        ReadLayer --> ReadMaskData
        ReadLayer --> ReadAdditionalInfo
    end
    
    subgraph "Mask Metadata"
        ReadMaskData --> ParseBounds["Parse bounds<br/>(top, left, bottom, right)"]
        ParseBounds --> ParseFlags["Parse flags byte<br/>(LayerMaskFlags enum)"]
        ParseFlags --> ParseRealMask["Parse real mask<br/>(if present)"]
        ParseRealMask --> ParseParams["Parse mask parameters<br/>(MaskParams enum)"]
    end
    
    subgraph "Channel Image Data"
        ReadChannelData --> CheckChannel["Check channel ID<br/>(ChannelID.UserMask = -2<br/>ChannelID.RealUserMask = -3)"]
        CheckChannel --> ReadCompressed["Read compressed<br/>mask pixel data"]
        ReadCompressed --> DecodeMask["Decode to canvas<br/>or imageData"]
    end
    
    subgraph "Vector Mask (vmsk)"
        ReadAdditionalInfo --> VmskHandler["vmsk handler<br/>(additionalInfo.ts:289)"]
        VmskHandler --> ReadVectorMask["readVectorMask<br/>(additionalInfo.ts:234)"]
        ReadVectorMask --> ParsePaths["Parse BezierPath<br/>structures"]
    end
```

Sources: [src/psdReader.ts:395-452](), [src/psdReader.ts:454-498](), [src/psdReader.ts:520-561]()

### Bitmap Mask Data Reading

The `readLayerMaskData` function parses bitmap mask metadata from the layer record:

```mermaid
graph LR
    Start["Read section<br/>length"]
    
    Start --> ReadBounds["Read 4 x int32<br/>(top, left,<br/>bottom, right)"]
    ReadBounds --> ReadDefault["Read uint8<br/>defaultColor"]
    ReadDefault --> ReadFlags["Read uint8<br/>flags byte"]
    
    subgraph "Flag Parsing"
        ReadFlags --> PosRel["Bit 0:<br/>positionRelativeToLayer"]
        ReadFlags --> Disabled["Bit 1:<br/>disabled"]
        ReadFlags --> FromVector["Bit 4:<br/>fromVectorData"]
        ReadFlags --> HasParams["Bit 16:<br/>MaskHasParametersAppliedToIt"]
    end
    
    HasParams --> CheckSize["Section ≥ 18 bytes?"]
    CheckSize -->|Yes| RealMask["Read real mask<br/>(same structure)"]
    CheckSize -->|No| CheckParams["Check HasParams flag"]
    RealMask --> CheckParams
    
    CheckParams -->|Set| ReadParams["Read mask parameters<br/>based on params byte"]
```

Sources: [src/psdReader.ts:454-498](), [src/helpers.ts:14-20]()

The flags are defined in the `LayerMaskFlags` enum:

```typescript
// From helpers.ts
export const enum LayerMaskFlags {
    PositionRelativeToLayer = 1,
    LayerMaskDisabled = 2,
    LayerMaskFromRenderingOtherData = 16,
    MaskHasParametersAppliedToIt = 16,
}

export const enum MaskParams {
    UserMaskDensity = 1,
    UserMaskFeather = 2,
    VectorMaskDensity = 4,
    VectorMaskFeather = 8,
}
```

Sources: [src/helpers.ts:14-24]()

### Channel-Based Mask Image Data

Mask pixel data is stored as special channels with negative IDs:

```mermaid
graph TB
    Channels["Layer channels array"]
    
    Channels --> Check["Check channel.id"]
    
    Check -->|"-2"| UserMask["ChannelID.UserMask<br/>→ layer.mask"]
    Check -->|"-3"| RealUserMask["ChannelID.RealUserMask<br/>→ layer.realMask"]
    Check -->|"≥0"| ColorChannel["Color channels<br/>(RGB, CMYK, etc.)"]
    Check -->|"-1"| TranspChannel["ChannelID.Transparency<br/>Alpha channel"]
    
    UserMask --> CreateMaskData["Create PixelData<br/>based on mask bounds"]
    RealUserMask --> CreateMaskData
    
    CreateMaskData --> ReadData["readData()<br/>(psdReader.ts:684)"]
    
    subgraph "Decompression"
        ReadData --> CheckComp["Check compression type"]
        CheckComp -->|"0"| RawData["Compression.RawData<br/>readDataRaw()"]
        CheckComp -->|"1"| RLE["Compression.RleCompressed<br/>readDataRLE()"]
        CheckComp -->|"2"| ZipNoPred["Compression.ZipWithoutPrediction<br/>readDataZip()"]
        CheckComp -->|"3"| ZipPred["Compression.ZipWithPrediction<br/>readDataZip()"]
    end
    
    RawData --> GrayScale["setupGrayscale()<br/>(R=G=B=mask value)"]
    RLE --> GrayScale
    ZipNoPred --> GrayScale
    ZipPred --> GrayScale
    
    GrayScale --> ResetAlpha["resetAlpha()<br/>(A=255)"]
    
    ResetAlpha --> Output["Convert to canvas<br/>or store as imageData"]
```

Sources: [src/psdReader.ts:599-636](), [src/psd.ts:1730-1738]()

## Vector Masks

Vector masks use Bezier paths to define the mask shape, allowing resolution-independent masking:

**LayerVectorMask Structure**

```mermaid
graph TB
    VectorMask["LayerVectorMask"]
    
    subgraph "Flags"
        Invert["invert: boolean<br/>Invert mask"]
        NotLink["notLink: boolean<br/>Not linked to layer"]
        Disable["disable: boolean<br/>Mask disabled"]
        FillPixels["fillStartsWithAllPixels: boolean<br/>Fill rule"]
    end
    
    subgraph "Paths"
        PathsArray["paths: BezierPath[]"]
        Path["BezierPath"]
        PathProps["open: boolean<br/>operation: BooleanOperation<br/>fillRule: 'even-odd' | 'non-zero'"]
        Knots["knots: BezierKnot[]"]
        Knot["linked: boolean<br/>points: number[6]"]
    end
    
    subgraph "Clipboard (optional)"
        Clipboard["clipboard"]
        ClipBounds["top, left, bottom, right<br/>resolution"]
    end
    
    VectorMask --> Invert
    VectorMask --> NotLink
    VectorMask --> Disable
    VectorMask --> FillPixels
    VectorMask --> PathsArray
    VectorMask --> Clipboard
    
    PathsArray --> Path
    Path --> PathProps
    Path --> Knots
    Knots --> Knot
```

Sources: [src/psd.ts:1279-1292](), [src/psd.ts:477-482](), [src/psd.ts:470-473]()

### Vector Mask Reading

Vector masks are read from the `vmsk` additional info section:

```mermaid
graph TB
    VmskHandler["vmsk handler<br/>(additionalInfo.ts:289)"]
    
    VmskHandler --> ReadVersion["Read uint32<br/>version (must be 3)"]
    ReadVersion --> ReadFlags["Read uint32<br/>flags"]
    
    subgraph "Flag Parsing"
        ReadFlags --> Invert["Bit 0: invert"]
        ReadFlags --> NotLink["Bit 1: notLink"]
        ReadFlags --> Disable["Bit 2: disable"]
    end
    
    Invert --> CallRead["readVectorMask()<br/>(additionalInfo.ts:234)"]
    NotLink --> CallRead
    Disable --> CallRead
    
    subgraph "readVectorMask Loop"
        CallRead --> ReadSelector["Read uint16<br/>selector"]
        
        ReadSelector -->|"0 or 3"| PathLength["Path length record<br/>(closed/open subpath)"]
        ReadSelector -->|"1,2,4,5"| BezierKnot["Bezier knot record<br/>(linked/unlinked)"]
        ReadSelector -->|"6"| PathFill["Path fill rule record"]
        ReadSelector -->|"7"| ClipboardRec["Clipboard record"]
        ReadSelector -->|"8"| InitialFill["Initial fill rule record"]
        
        PathLength --> CreatePath["Create new BezierPath<br/>set operation, fillRule"]
        BezierKnot --> ReadKnot["readBezierKnot()<br/>(additionalInfo.ts:213)"]
        ReadKnot --> AddKnot["Add knot to<br/>current path"]
        ClipboardRec --> ParseClip["Parse clipboard<br/>bounds & resolution"]
        InitialFill --> SetFill["Set fillStartsWithAllPixels"]
    end
```

Sources: [src/additionalInfo.ts:289-354](), [src/additionalInfo.ts:234-287]()

### Bezier Knot Structure

Each Bezier knot contains three points (anchor, forward control, backward control):

```typescript
// Knot data stored as 6 numbers: [x0, y0, x1, y1, x2, y2]
// Where:
//   (x0, y0) = backward control point
//   (x1, y1) = anchor point  
//   (x2, y2) = forward control point
```

The `readBezierKnot` function reads fixed-point path coordinates and scales them by layer dimensions:

```mermaid
graph LR
    Read["readBezierKnot<br/>(additionalInfo.ts:213)"]
    
    Read --> Y0["Read y0<br/>(32-bit fixed-point 8.24)"]
    Y0 --> X0["Read x0<br/>(32-bit fixed-point 8.24)"]
    X0 --> Y1["Read y1"]
    Y1 --> X1["Read x1"]
    X1 --> Y2["Read y2"]
    Y2 --> X2["Read x2"]
    
    X2 --> Scale["Scale by width/height<br/>x *= width<br/>y *= height"]
    
    Scale --> Return["Return [x0, y0, x1, y1, x2, y2]"]
```

Sources: [src/additionalInfo.ts:213-221]()

## Writing Layer Masks

Writing masks reverses the reading process, serializing mask data into the appropriate PSD sections.

**Mask Writing Architecture**

```mermaid
graph TB
    WriteLayer["writeLayerRecord<br/>(psdWriter.ts)"]
    
    subgraph "Bitmap Masks"
        WriteLayer --> CheckMask["layer.mask exists?"]
        CheckMask -->|Yes| WriteMaskSection["Write mask section<br/>in layer record"]
        WriteMaskSection --> WriteBounds["Write bounds<br/>(4 x int32)"]
        WriteBounds --> WriteDefault["Write defaultColor"]
        WriteDefault --> WriteFlags["Calculate & write<br/>flags byte"]
        WriteFlags --> CheckReal["layer.realMask exists?"]
        CheckReal -->|Yes| WriteReal["Write real mask<br/>(same structure)"]
        WriteReal --> WriteParams
        CheckReal -->|No| WriteParams["Write mask parameters<br/>(if any)"]
    end
    
    subgraph "Mask Channels"
        WriteChannels["writeLayerChannelImageData"]
        WriteChannels --> CompressMask["Compress mask<br/>pixel data"]
        CompressMask --> WriteChannel2["Write to channel -2<br/>(UserMask)"]
        CompressMask --> WriteChannel3["Write to channel -3<br/>(RealUserMask)"]
    end
    
    subgraph "Vector Masks"
        WriteAdditional["writeAdditionalLayerInfo"]
        WriteAdditional --> VmskWriter["vmsk handler.write<br/>(additionalInfo.ts:309)"]
        VmskWriter --> WriteVmskVer["Write version (3)"]
        WriteVmskVer --> WriteVmskFlags["Write flags<br/>(invert|notLink|disable)"]
        WriteVmskFlags --> WriteInitial["Write initial entry<br/>(selector 6)"]
        WriteInitial --> WriteClip["Write clipboard<br/>(selector 7, if present)"]
        WriteClip --> WriteFill["Write fill rule<br/>(selector 8)"]
        WriteFill --> WritePaths["Write each path"]
        WritePaths --> WriteKnots["Write knots<br/>(selector 1,2,4,5)"]
    end
```

Sources: [src/additionalInfo.ts:309-354](), [src/additionalInfo.ts:223-230]()

### Writing Bezier Knots

The `writeBezierKnot` function converts knot coordinates back to fixed-point format:

```mermaid
graph LR
    Write["writeBezierKnot<br/>(additionalInfo.ts:223)"]
    
    Write --> Normalize["Normalize coordinates<br/>by width/height"]
    
    Normalize --> WriteY0["writeFixedPointPath32<br/>(points[1] / height)"]
    WriteY0 --> WriteX0["writeFixedPointPath32<br/>(points[0] / width)"]
    WriteX0 --> WriteY1["writeFixedPointPath32<br/>(points[3] / height)"]
    WriteY1 --> WriteX1["writeFixedPointPath32<br/>(points[2] / width)"]
    WriteX1 --> WriteY2["writeFixedPointPath32<br/>(points[5] / height)"]
    WriteY2 --> WriteX2["writeFixedPointPath32<br/>(points[4] / width)"]
```

Sources: [src/additionalInfo.ts:223-230]()

## Mask Parameters and Density/Feather

Masks support additional parameters for fine-tuning appearance:

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `userMaskDensity` | `number` | 0-1 | Opacity of user-created bitmap mask |
| `userMaskFeather` | `number` | pixels | Feather radius for user mask edges |
| `vectorMaskDensity` | `number` | 0-1 | Opacity of vector mask rendering |
| `vectorMaskFeather` | `number` | pixels | Feather radius for vector mask edges |

These parameters are stored in the mask data section only when the `MaskHasParametersAppliedToIt` flag is set. Each parameter has its own flag in the `MaskParams` enum to indicate presence:

```mermaid
graph TB
    CheckFlag["LayerMaskFlags.<br/>MaskHasParametersAppliedToIt"]
    
    CheckFlag -->|Set| ReadParams["Read uint8<br/>params byte"]
    CheckFlag -->|Not set| Skip["No parameters"]
    
    ReadParams --> Check1["Bit 0:<br/>UserMaskDensity?"]
    ReadParams --> Check2["Bit 1:<br/>UserMaskFeather?"]
    ReadParams --> Check4["Bit 2:<br/>VectorMaskDensity?"]
    ReadParams --> Check8["Bit 3:<br/>VectorMaskFeather?"]
    
    Check1 -->|Set| Read1["Read uint8<br/>density / 255"]
    Check2 -->|Set| Read2["Read float64<br/>feather in pixels"]
    Check4 -->|Set| Read4["Read uint8<br/>density / 255"]
    Check8 -->|Set| Read8["Read float64<br/>feather"]
```

Sources: [src/psdReader.ts:488-494](), [src/helpers.ts:21-26]()

## Boolean Operations for Vector Masks

Vector mask paths can have boolean operations that define how they combine:

| Operation | Description |
|-----------|-------------|
| `exclude` | Subtract this path from previous paths |
| `combine` | Add this path to previous paths |
| `subtract` | Subtract this path from the result |
| `intersect` | Keep only intersection with previous paths |

The operation is stored in the path length record as an int16 value (-1 if undefined):

```typescript
// From additionalInfo.ts:232
export const booleanOperations: BooleanOperation[] = ['exclude', 'combine', 'subtract', 'intersect'];

// Reading: operation index to enum
path.operation = booleanOperations[boolOp];

// Writing: enum to operation index
writeUint16(writer, path.operation ? booleanOperations.indexOf(path.operation) : -1);
```

Sources: [src/additionalInfo.ts:232](), [src/additionalInfo.ts:254](), [src/additionalInfo.ts:341]()

## Real Masks vs User Masks

PSD files can contain both a user mask (`layer.mask`) and a real mask (`layer.realMask`). The distinction:

- **User Mask** (channel ID -2): The visible, editable mask shown in Photoshop's UI
- **Real Mask** (channel ID -3): The underlying mask before vector mask rasterization or other transformations

When a layer has both masks, the real mask stores the original bitmap mask data, while the user mask may be generated from vector data (`fromVectorData` flag set to true). This allows Photoshop to preserve the original bitmap mask even when a vector mask is applied.

```mermaid
graph LR
    VectorMask["Vector Mask<br/>(paths)"]
    RealMask["Real Mask<br/>(original bitmap)"]
    UserMask["User Mask<br/>(displayed)"]
    
    VectorMask -->|Rasterized| Temp["Temporary<br/>bitmap"]
    RealMask -->|Original| Combine["Combine"]
    Temp --> Combine
    Combine --> UserMask
    
    UserMask -->|"fromVectorData = true"| Note["Indicates user mask<br/>derived from vector"]
```

Sources: [src/psdReader.ts:472-486](), [src/psd.ts:1364-1365]()

## Mask Channel IDs

The `ChannelID` enum defines special channel identifiers for masks:

```typescript
// From psd.ts:1730-1738
export const enum ChannelID {
    Color0 = 0,           // red (rgb) / cyan (cmyk)
    Color1 = 1,           // green (rgb) / magenta (cmyk)
    Color2 = 2,           // blue (rgb) / yellow (cmyk)
    Color3 = 3,           // - (rgb) / black (cmyk)
    Transparency = -1,    // Alpha channel
    UserMask = -2,       // Layer mask
    RealUserMask = -3,   // Real user mask
}
```

During layer reading, channels with negative IDs are routed to mask processing rather than color channel processing.

Sources: [src/psd.ts:1730-1738](), [src/psdReader.ts:604-636]()

---

# Page: Image Resources

# Image Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/descriptor.ts](src/descriptor.ts)
- [src/imageResources.ts](src/imageResources.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)

</details>



Image resources store document-level metadata in PSD files, including resolution settings, thumbnails, layer compositions, timeline data, print information, and guides. This system uses a handler architecture with 30+ resource types, each identified by a numeric resource ID.

For layer-level properties (text, effects, masks, adjustments, etc.), see [Additional Layer Information](#5.1).

## ResourceHandler Architecture

The image resources system uses a handler registry pattern where each resource type is registered with a unique numeric ID. Handlers implement read/write operations for their specific resource type.

```mermaid
graph TB
    subgraph "Handler Registration"
        addHandler["addHandler(key, has, read, write)"]
        Interface["ResourceHandler Interface"]
    end
    
    subgraph "Handler Storage"
        Array["resourceHandlers: ResourceHandler[]"]
        Map["resourceHandlersMap: {[key: number]: ResourceHandler}"]
    end
    
    subgraph "Handler Interface"
        Key["key: number<br/>(Resource ID)"]
        Has["has(target): boolean | number"]
        Read["read(reader, target, left)"]
        Write["write(writer, target, index)"]
    end
    
    addHandler --> Array
    addHandler --> Map
    Interface --> Key
    Interface --> Has
    Interface --> Read
    Interface --> Write
    
    style Array fill:#f9f9f9
    style Map fill:#f9f9f9
```

**Sources:** [src/imageResources.ts:14-33]()

### ResourceHandler Interface

The `ResourceHandler` interface defines the contract for all resource handlers:

| Method | Type | Purpose |
|--------|------|---------|
| `key` | `number` | Unique resource ID (e.g., 1005, 1060, 1065) |
| `has` | `(target) => boolean \| number` | Checks if resource exists; returns count for multi-instance resources |
| `read` | `(reader, target, left) => void` | Parses resource from binary stream |
| `write` | `(writer, target, index) => void` | Serializes resource to binary stream |

**Sources:** [src/imageResources.ts:14-19]()

### Handler Registration

Handlers are registered using the `addHandler` function, which adds them to both an array (for iteration during write) and a map (for O(1) lookup during read):

```mermaid
graph LR
    Register["addHandler(1005, has, read, write)"]
    Handler["ResourceHandler object"]
    Push["resourceHandlers.push(handler)"]
    Index["resourceHandlersMap[1005] = handler"]
    
    Register --> Handler
    Handler --> Push
    Handler --> Index
    
    style Handler fill:#f9f9f9
```

**Sources:** [src/imageResources.ts:24-33]()

## Resource Type Catalog

The following table lists the primary resource types supported by ag-psd:

| Resource ID | Name | Interface Field | Purpose |
|-------------|------|-----------------|---------|
| 1005 | Resolution Info | `resolutionInfo` | Horizontal/vertical resolution, units |
| 1010 | Background Color | `backgroundColor` | Document background color |
| 1011 | Print Flags | `printFlags` | Labels, crop marks, color bars, etc. |
| 1024 | Layer State | `layerState` | Active layer index |
| 1026 | Layers Group | `layersGroup` | Layer grouping IDs |
| 1032 | Grid & Guides | `gridAndGuidesInformation` | Grid spacing and guide positions |
| 1034 | Copyright Flag | `copyrighted` | Copyright status |
| 1035 | URL | `url` | Document URL |
| 1036 | Thumbnail | `thumbnail` / `thumbnailRaw` | JPEG-encoded preview image |
| 1037 | Global Angle | `globalAngle` | Global lighting angle for effects |
| 1041 | ICC Untagged | `iccUntaggedProfile` | ICC profile status |
| 1044 | IDs Seed | `idsSeedNumber` | Seed for layer ID generation |
| 1045 | Unicode Alpha Names | `alphaChannelNames` | Unicode alpha channel names |
| 1049 | Global Altitude | `globalAltitude` | Global lighting altitude |
| 1050 | Slices | `slices` | Web slices definition |
| 1053 | Alpha Identifiers | `alphaIdentifiers` | Alpha channel IDs |
| 1054 | URL List | `urlsList` | List of URLs for slices |
| 1057 | Version Info | `versionInfo` | Writer/reader names, file version |
| 1060 | XMP Metadata | `xmpMetadata` | XMP metadata string |
| 1061 | Caption Digest | `captionDigest` | MD5 digest of caption |
| 1062 | Print Scale | `printScale` | Print scaling settings |
| 1064 | Pixel Aspect Ratio | `pixelAspectRatio` | Non-square pixel ratio |
| 1065 | Layer Comps | `layerComps` | Saved layer compositions |
| 1069 | Layer Selection IDs | `layerSelectionIds` | Selected layer IDs |
| 1072 | Layer Groups Enabled | `layerGroupsEnabledId` | Enabled layer group IDs |
| 1075 | Timeline Information | `timelineInformation` | Animation timeline data |
| 1076 | Sheet Disclosure | `sheetDisclosure` | 3D timeline disclosure state |
| 1078 | Onion Skins | `onionSkins` | Onion skinning settings |
| 1080 | Count Information | `countInformation` | Count tool data |
| 1082 | Print Information | `printInformation` | Printer settings, color management |
| 1088 | Path Selection State | `pathSelectionState` | Selected paths |
| 4000 | Animations | `animations` | Frame-based animations |
| 7000 | Image Ready Variables | `imageReadyVariables` | ImageReady variables |
| 7001 | Image Ready Data Sets | `imageReadyDataSets` | ImageReady data sets |

**Sources:** [src/imageResources.ts:90-1523](), [src/psd.ts:1524-1706]()

## Common Resource Types

### Resolution Information (1005)

Stores document resolution and measurement units. The resource contains separate horizontal and vertical resolution values with their respective units.

```mermaid
graph TB
    Resource["Resource 1005"]
    
    subgraph "ResolutionInfo Structure"
        HRes["horizontalResolution: number"]
        HResUnit["horizontalResolutionUnit: 'PPI' | 'PPCM'"]
        WidthUnit["widthUnit: 'Inches' | 'Centimeters' | 'Points' | 'Picas' | 'Columns'"]
        VRes["verticalResolution: number"]
        VResUnit["verticalResolutionUnit: 'PPI' | 'PPCM'"]
        HeightUnit["heightUnit: 'Inches' | 'Centimeters' | 'Points' | 'Picas' | 'Columns'"]
    end
    
    Resource --> HRes
    Resource --> HResUnit
    Resource --> WidthUnit
    Resource --> VRes
    Resource --> VResUnit
    Resource --> HeightUnit
```

**Sources:** [src/imageResources.ts:254-284](), [src/psd.ts:1555-1562]()

### Thumbnail Image (1036)

Contains a JPEG-encoded preview of the composite image. The thumbnail is stored in JPEG format with metadata about dimensions and compression.

The handler supports two modes:
- `useRawThumbnail: false` - Decodes JPEG to canvas (default)
- `useRawThumbnail: true` - Keeps raw JPEG bytes in `thumbnailRaw`

**Sources:** [src/imageResources.ts:1244-1309](), [src/psd.ts:1563-1564]()

### XMP Metadata (1060)

Stores XMP metadata as a UTF-8 encoded string. XMP (Extensible Metadata Platform) contains embedded metadata in XML format.

**Sources:** [src/imageResources.ts:123-132]()

### Layer Compositions (1065)

Layer comps save snapshots of layer visibility, position, and appearance states. Each comp has an ID, name, captured info flags, and optional comment.

```mermaid
graph TB
    Resource["Resource 1065"]
    
    subgraph "Layer Comps Structure"
        List["list: LayerComp[]"]
        LastApplied["lastApplied?: number"]
    end
    
    subgraph "LayerComp Item"
        ID["id: number"]
        Name["name: string"]
        Comment["comment?: string"]
        CapturedInfo["capturedInfo: LayerCompCapturedInfo<br/>Flags: Visibility | Position | Appearance"]
    end
    
    Resource --> List
    Resource --> LastApplied
    List --> ID
    List --> Name
    List --> Comment
    List --> CapturedInfo
```

The `capturedInfo` field uses bit flags:
- `1` - Visibility
- `2` - Position  
- `4` - Appearance (effects, styles)

**Sources:** [src/imageResources.ts:648-688](), [src/psd.ts:1695-1703](), [src/psd.ts:1517-1522]()

### Timeline Information (1075)

Stores animation timeline data including frame rate, duration, global tracks, and audio clips. This resource uses the descriptor system for complex nested structures.

```mermaid
graph TB
    Resource["Resource 1075"]
    
    subgraph "Timeline Structure"
        Enabled["enabled: boolean"]
        FrameStep["frameStep: Fraction"]
        FrameRate["frameRate: number"]
        Time["time: Fraction"]
        Duration["duration: Fraction"]
        WorkInTime["workInTime: Fraction"]
        WorkOutTime["workOutTime: Fraction"]
        Repeats["repeats: number"]
        HasMotion["hasMotion: boolean"]
        GlobalTracks["globalTracks: TimelineTrack[]"]
        AudioClipGroups["audioClipGroups?: AudioClipGroup[]"]
    end
    
    Resource --> Enabled
    Resource --> FrameStep
    Resource --> FrameRate
    Resource --> Time
    Resource --> Duration
    Resource --> WorkInTime
    Resource --> WorkOutTime
    Resource --> Repeats
    Resource --> HasMotion
    Resource --> GlobalTracks
    Resource --> AudioClipGroups
```

**Sources:** [src/imageResources.ts:796-887](), [src/psd.ts:1617-1650]()

### Animations (4000)

Frame-based animations with frame delays and disposal methods. Unlike timeline information (1075), this stores simpler frame sequences for GIF-like animations.

```mermaid
graph TB
    Resource["Resource 4000"]
    
    subgraph "Animations Structure"
        Frames["frames: AnimationFrame[]"]
        Animations["animations: Animation[]"]
    end
    
    subgraph "AnimationFrame"
        ID["id: number"]
        Delay["delay: number (seconds)"]
        Dispose["dispose: 'auto' | 'none' | 'dispose'"]
    end
    
    subgraph "Animation"
        AnimID["id: number"]
        FrameRefs["frames: number[] (frame IDs)"]
        Repeats["repeats?: number"]
        ActiveFrame["activeFrame?: number"]
    end
    
    Resource --> Frames
    Resource --> Animations
    Frames --> ID
    Frames --> Delay
    Frames --> Dispose
    Animations --> AnimID
    Animations --> FrameRefs
    Animations --> Repeats
    Animations --> ActiveFrame
```

**Sources:** [src/imageResources.ts:1426-1523](), [src/psd.ts:290-302]()

### Print Information (1082)

Contains printer settings, color management, and proof setup configuration. This resource uses descriptors for flexible configuration storage.

**Sources:** [src/imageResources.ts:171-236](), [src/psd.ts:1573-1589]()

### Guides and Grid (1032)

Stores document guides (ruler lines) and grid spacing. Guides have positions and directions (horizontal/vertical), while the grid has spacing values.

**Sources:** [src/imageResources.ts:597-635](), [src/psd.ts:1545-1554]()

## Integration with Descriptor System

Complex resources use Photoshop's descriptor serialization format via `readVersionAndDescriptor` and `writeVersionAndDescriptor`. These functions are defined in the descriptor module and provide type-safe serialization of nested objects.

```mermaid
graph LR
    subgraph "Resource Handler"
        Read["read(reader, target)"]
        Write["write(writer, target)"]
    end
    
    subgraph "Descriptor System"
        ReadDesc["readVersionAndDescriptor(reader)"]
        WriteDesc["writeVersionAndDescriptor(writer, name, classID, desc)"]
    end
    
    subgraph "Descriptor Object"
        Vrsn["Vrsn: number"]
        Fields["...resource-specific fields"]
    end
    
    Read --> ReadDesc
    ReadDesc --> Vrsn
    ReadDesc --> Fields
    Fields --> Read
    
    Write --> WriteDesc
    Vrsn --> WriteDesc
    Fields --> WriteDesc
```

**Sources:** [src/imageResources.ts:7](), [src/descriptor.ts:788-799]()

### Descriptor-Based Resources

The following resources use the descriptor system:

| Resource ID | Name | Descriptor Class ID |
|-------------|------|-------------------|
| 1065 | Layer Comps | `'CompList'` |
| 1075 | Timeline Information | `'null'` (root: `'anim'`) |
| 1076 | Sheet Disclosure | `'null'` |
| 1078 | Onion Skins | `'null'` |
| 1080 | Count Information | `'Cnt '` |
| 1082 | Print Information | `'printOutput'` |
| 1088 | Path Selection State | `'null'` |
| 4000 | Animations | `'null'` |

**Sources:** [src/imageResources.ts:652-686](), [src/imageResources.ts:800-886](), [src/imageResources.ts:905-935]()

## Read/Write Pipeline Integration

Image resources are processed in the PSD file's Image Resources section, which appears after the Color Mode Data section and before the Layer and Mask Information section.

```mermaid
graph TB
    subgraph "Reading Resources"
        ReadStart["readImageResources(reader, psd)"]
        ReadLoop["for each resource"]
        ReadSig["Read '8BIM' signature"]
        ReadID["Read resource ID (uint16)"]
        ReadName["Read Pascal string name"]
        ReadSize["Read data size (uint32)"]
        ReadLookup["handler = resourceHandlersMap[id]"]
        ReadHandler["handler.read(reader, psd.imageResources, left)"]
        ReadSkip["Skip if handler not found"]
    end
    
    ReadStart --> ReadLoop
    ReadLoop --> ReadSig
    ReadSig --> ReadID
    ReadID --> ReadName
    ReadName --> ReadSize
    ReadSize --> ReadLookup
    ReadLookup -->|Found| ReadHandler
    ReadLookup -->|Not Found| ReadSkip
    
    subgraph "Writing Resources"
        WriteStart["writeImageResources(writer, psd)"]
        WriteLoop["for each handler in resourceHandlers"]
        WriteCheck["count = handler.has(psd.imageResources)"]
        WriteIterate["for i in 0..count"]
        WriteSig["Write '8BIM' signature"]
        WriteID["Write handler.key"]
        WriteName["Write empty Pascal string"]
        WriteSection["writeSection: handler.write(writer, psd.imageResources, i)"]
    end
    
    WriteStart --> WriteLoop
    WriteLoop --> WriteCheck
    WriteCheck -->|count > 0| WriteIterate
    WriteIterate --> WriteSig
    WriteSig --> WriteID
    WriteID --> WriteName
    WriteName --> WriteSection
```

**Sources:** [src/psdReader.ts]() (readImageResources), [src/psdWriter.ts]() (writeImageResources)

### Handler Execution Flow

During reading:
1. PSD reader encounters the Image Resources section
2. For each resource block, reader extracts the resource ID
3. Handler is looked up in `resourceHandlersMap` using the ID
4. If found, `handler.read()` is called with the reader and target object
5. Handler populates fields in `psd.imageResources`

During writing:
1. PSD writer iterates through all registered handlers in `resourceHandlers`
2. Calls `handler.has()` to check if resource exists and get instance count
3. For each instance, writes the resource header (signature, ID, name)
4. Calls `handler.write()` to serialize the resource data
5. Section is automatically padded to even byte boundary

**Sources:** [src/imageResources.ts:21-33]()

## ImageResources Interface

The `ImageResources` interface in the Psd data model contains optional fields for each resource type. The interface is defined as a TypeScript type with all fields optional:

```typescript
interface ImageResources {
    resolutionInfo?: { ... };
    thumbnail?: HTMLCanvasElement;
    thumbnailRaw?: { width, height, data };
    xmpMetadata?: string;
    layerComps?: { ... };
    timelineInformation?: { ... };
    animations?: { ... };
    // ... 30+ more optional fields
}
```

This design allows documents to include any subset of resources. Missing fields indicate the resource is not present in the file.

**Sources:** [src/psd.ts:1524-1706]()

## Writing Custom Handlers

To add support for a new resource type:

1. Define the resource ID (4-digit hex number)
2. Extend the `ImageResources` interface with the new field
3. Implement the `has` function to check for field existence
4. Implement the `read` function to parse binary data
5. Implement the `write` function to serialize data
6. Register the handler using `addHandler()`

For resources with complex nested structures, use `readVersionAndDescriptor` and `writeVersionAndDescriptor` from the descriptor module. See [Descriptor System](#7) for details on descriptor serialization.

**Sources:** [src/imageResources.ts:24-33]()

---

# Page: Descriptor System

# Descriptor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/descriptor.ts](src/descriptor.ts)
- [src/imageResources.ts](src/imageResources.ts)

</details>



## Purpose and Scope

The Descriptor System is Photoshop's proprietary serialization format for complex data structures embedded within PSD files. This page documents ag-psd's implementation for reading and writing descriptor structures, including type mapping, serialization, and specialized parsers for gradients, effects, and vector content.

For layer-level property handlers that use descriptors, see [Additional Layer Information](#5.1). For document-level resource handlers, see [Image Resources](#6).

**Sources:** [src/descriptor.ts:1-2904]()

## Overview

Descriptors are self-describing binary structures containing typed key-value pairs. They are the primary serialization mechanism for:

- Layer effects (shadows, glows, strokes, bevels)
- Text layer properties and styling
- Vector fills and strokes
- Smart object transformations and warps
- Timeline and animation data
- Gradient and pattern definitions

The descriptor format uses a type system with 4-character codes (OSTypes) and supports nesting, allowing complex hierarchical data to be serialized.

**Sources:** [src/descriptor.ts:1-100](), [src/additionalInfo.ts:1-50]()

## Entry Points

```mermaid
graph TB
    subgraph "Public API"
        RVD["readVersionAndDescriptor()"]
        WVD["writeVersionAndDescriptor()"]
    end
    
    subgraph "Core Functions"
        RDS["readDescriptorStructure()"]
        WDS["writeDescriptorStructure()"]
        ROST["readOSType()"]
        WOST["writeOSType()"]
    end
    
    subgraph "Callers"
        INFO["InfoHandlers<br/>(additionalInfo.ts)"]
        RES["ResourceHandlers<br/>(imageResources.ts)"]
    end
    
    INFO --> RVD
    INFO --> WVD
    RES --> RVD
    RES --> WVD
    
    RVD --> RDS
    WVD --> WDS
    RDS --> ROST
    WDS --> WOST
    
    style RVD fill:#e1f5ff
    style WVD fill:#e1f5ff
    style RDS fill:#fff4e1
    style WDS fill:#fff4e1
```

**Sources:** [src/descriptor.ts:788-799](), [src/additionalInfo.ts:57-150]()

### readVersionAndDescriptor

Reads a versioned descriptor from a PsdReader:

```typescript
function readVersionAndDescriptor(reader: PsdReader, includeClass = false)
```

- Validates version (must be 16)
- Delegates to `readDescriptorStructure`
- Returns a plain JavaScript object with descriptor contents

**Sources:** [src/descriptor.ts:788-794]()

### writeVersionAndDescriptor

Writes a versioned descriptor to a PsdWriter:

```typescript
function writeVersionAndDescriptor(
    writer: PsdWriter, 
    name: string, 
    classID: string, 
    descriptor: any, 
    root = ''
)
```

- Writes version (16)
- Delegates to `writeDescriptorStructure`
- `root` parameter provides context for type inference

**Sources:** [src/descriptor.ts:796-799]()

## Descriptor Structure Format

```mermaid
graph LR
    DESC["Descriptor"] --> HEADER["Class Structure"]
    DESC --> ITEMS["Item Count"]
    DESC --> KVPAIRS["Key-Value Pairs"]
    
    HEADER --> NAME["Unicode Name"]
    HEADER --> CLASSID["Class ID<br/>(ASCII or 4-char)"]
    
    KVPAIRS --> KEY1["Key"]
    KVPAIRS --> TYPE1["OSType"]
    KVPAIRS --> VAL1["Value"]
    
    KEY1 --> KEYSTR["ASCII String or<br/>4-char signature"]
    TYPE1 --> TYPESIG["4-char type code<br/>(doub, TEXT, enum, etc)"]
    VAL1 --> VALDATA["Type-specific data"]
```

**Sources:** [src/descriptor.ts:364-380](), [src/descriptor.ts:382-479]()

### Class Structure

Every descriptor has a class structure containing:

| Field | Type | Description |
|-------|------|-------------|
| name | Unicode String | Human-readable name (often empty) |
| classID | ASCII String or 4-char | Type identifier for the descriptor |

**Sources:** [src/descriptor.ts:777-786]()

### Key Format

Keys are stored as either:
- **4-character signature** (length = 0, then 4 bytes)
- **ASCII string** (length > 0, then length bytes)

```typescript
function readAsciiStringOrClassId(reader: PsdReader) {
    const length = readInt32(reader);
    return readAsciiString(reader, length || 4);
}
```

**Sources:** [src/descriptor.ts:344-347](), [src/descriptor.ts:349-362]()

## Type System (OSTypes)

The descriptor system supports 16 fundamental types identified by 4-character codes:

```mermaid
graph TB
    subgraph "Primitive Types"
        DOUB["doub<br/>Double (8 bytes)"]
        LONG["long<br/>Integer (4 bytes)"]
        BOOL["bool<br/>Boolean (1 byte)"]
        TEXT["TEXT<br/>Unicode String"]
        ENUM["enum<br/>Enumerated Value"]
    end
    
    subgraph "Unit Types"
        UNTF["UntF<br/>Unit Double<br/>(units + value)"]
        UNFL["UnFl<br/>Unit Float<br/>(units + value)"]
    end
    
    subgraph "Complex Types"
        OBJC["Objc/GlbO<br/>Nested Descriptor"]
        VLLS["VlLs<br/>List/Array"]
        TDTA["tdta<br/>Raw Binary Data"]
        OBAR["ObAr<br/>Object Array"]
        PTH["Pth<br/>File Path"]
    end
    
    subgraph "Reference Types"
        OBJ["obj<br/>Reference Structure"]
        TYPE["type/GlbC<br/>Class"]
        ALIS["alis<br/>Alias"]
    end
    
    subgraph "Uncommon"
        COMP["comp<br/>Large Integer<br/>(64-bit)"]
    end
```

**Sources:** [src/descriptor.ts:481-575]()

### Type Reading Logic

The `readOSType` function switches on the type signature:

| OSType | Byte Size | Description |
|--------|-----------|-------------|
| `doub` | 8 | IEEE 754 double-precision float |
| `long` | 4 | Signed 32-bit integer |
| `bool` | 1 | Boolean (0 or 1) |
| `TEXT` | Variable | Unicode string with 4-byte length prefix |
| `enum` | Variable | Two ASCII strings: type.value |
| `UntF` | 12 | 4-byte unit signature + 8-byte double |
| `UnFl` | 8 | 4-byte unit signature + 4-byte float |
| `Objc` | Variable | Nested descriptor structure |
| `VlLs` | Variable | List with count + typed items |
| `tdta` | Variable | Raw bytes with 4-byte length prefix |
| `ObAr` | Variable | Object array (for mesh points, etc.) |
| `Pth ` | Variable | File path structure |
| `obj ` | Variable | Reference structure |

**Sources:** [src/descriptor.ts:481-575]()

### Units Map

Unit values use 4-character signatures mapped to readable names:

```typescript
const unitsMap: Dict = {
    '#Ang': 'Angle',
    '#Rsl': 'Density',
    '#Rlt': 'Distance',
    '#Nne': 'None',
    '#Prc': 'Percent',
    '#Pxl': 'Pixels',
    '#Mlm': 'Millimeters',
    '#Pnt': 'Points',
    'RrPi': 'Picas',
    'RrIn': 'Inches',
    'RrCm': 'Centimeters',
};
```

**Sources:** [src/descriptor.ts:32-44]()

## Type Inference System

Since descriptors don't store explicit schema information, the system infers types from field names using static mappings.

```mermaid
graph TB
    FIELD["Field Name<br/>(e.g., 'Opct', 'Txt', 'enab')"]
    
    FIELD --> CHECK1{"In typeToField?"}
    CHECK1 -->|Yes| TYPE1["Direct Type<br/>(TEXT, long, bool, etc.)"]
    
    CHECK1 -->|No| CHECK2{"In fieldToExtType?"}
    CHECK2 -->|Yes| TYPE2["Objc<br/>+ ExtType for nested"]
    
    CHECK2 -->|No| CHECK3{"Array field?"}
    CHECK3 -->|Yes| TYPE3["VlLs<br/>+ Array element type"]
    
    CHECK3 -->|No| RUNTIME{"Runtime Context Check"}
    RUNTIME --> SPECIAL["Special case logic<br/>(Hrzn/Vrtc, Sz, etc.)"]
    
    style TYPE1 fill:#e1ffe1
    style TYPE2 fill:#fff4e1
    style TYPE3 fill:#ffe1f5
```

**Sources:** [src/descriptor.ts:179-342]()

### typeToField Mappings

Fields are categorized by their OSType:

```typescript
const typeToField: { [key: string]: string[]; } = {
    'TEXT': ['Txt ', 'printerName', 'Nm  ', 'Idnt', ...],
    'tdta': ['EngineData', 'LUT3DFileData', ...],
    'long': ['TextIndex', 'RndS', 'Mdpn', 'Vrsn', ...],
    'enum': ['textGridding', 'Ornt', 'warpStyle', ...],
    'bool': ['PstS', 'enab', 'uglg', 'Vsbl', ...],
    'doub': ['warpValue', 'Intr', 'Wdth', 'xx', ...],
    'UntF': ['sdwO', 'hglO', 'Opct', 'blur', ...],
    'VlLs': ['Crv ', 'Clrs', 'Trns', 'pathList', ...],
    // ...
};
```

**Sources:** [src/descriptor.ts:179-252]()

### Extended Type System

For nested objects (`Objc` type), the `fieldToExtType` map provides class information:

```typescript
const fieldToExtType: ExtTypeDict = {
    strokeStyleContent: makeType('', 'solidColorLayer'),
    Grad: makeType('Gradient', 'Grdn'),
    patternFill: makeType('', 'patternFill'),
    'Clr ': makeType('', 'RGBC'),
    DrSh: makeType('', 'DrSh'),  // Drop Shadow
    IrSh: makeType('', 'IrSh'),  // Inner Shadow
    // ... 140+ mappings
};
```

**Sources:** [src/descriptor.ts:61-143]()

### Runtime Type Resolution

The `getTypeByKey` function handles special cases that can't be statically determined:

```typescript
function getTypeByKey(key: string, value: any, root: string, parent: any) {
    if (key === 'Hrzn' || key === 'Vrtc') {
        // Context-dependent: could be 'long', 'doub', or 'UntF'
        if (root === 'slices') return 'long';
        return typeof value === 'number' ? 'doub' : 'UntF';
    }
    // ... more context-sensitive logic
}
```

**Sources:** [src/descriptor.ts:315-342]()

## Specialized Descriptor Types

### Color Descriptors

```mermaid
graph LR
    COLOR["DescriptorColor"] --> RGBC["RGBC<br/>RGB Color"]
    COLOR --> HSBC["HSBC<br/>HSB Color"]
    COLOR --> CMYC["CMYC<br/>CMYK Color"]
    COLOR --> GRYC["GRYC<br/>Grayscale"]
    COLOR --> LABC["LABC<br/>Lab Color"]
    
    RGBC --> RD["Rd (0-255)<br/>Grn (0-255)<br/>Bl (0-255)"]
    RGBC --> RF["redFloat (0-1)<br/>greenFloat (0-1)<br/>blueFloat (0-1)"]
    
    HSBC --> HV["H (angle)<br/>Strt (0-100)<br/>Brgh (0-100)"]
    
    CMYC --> CM["Cyn (0-100)<br/>Mgnt (0-100)<br/>Ylw (0-100)<br/>Blck (0-100)"]
```

**Sources:** [src/descriptor.ts:809-844]()

Color descriptors are identified by their `_classID` field:

| Class ID | Color Space | Fields |
|----------|-------------|--------|
| `RGBC` | RGB | `'Rd  '`, `'Grn '`, `'Bl  '` (0-255) or `redFloat`, `greenFloat`, `blueFloat` (0-1) |
| `HSBC` | HSB | `'H   '` (angle), `Strt`, `Brgh` |
| `CMYC` | CMYK | `'Cyn '`, `Mgnt`, `'Ylw '`, `Blck` |
| `GRYC` | Grayscale | `'Gry '` |
| `LABC` | Lab | `Lmnc`, `'A   '`, `'B   '` |

**Sources:** [src/descriptor.ts:809-844](), [src/descriptor.ts:1685-1707]()

### Gradient Descriptors

Gradients come in two types: solid (color stops) and noise (procedural).

```typescript
export type DesciptorGradient = {
    'Nm  ': string;
    GrdF: 'GrdF.CstS';  // Custom Stops
    Intr: number;        // Smoothness (0-4096)
    Clrs: {              // Color stops
        'Clr ': DescriptorColor;
        Type: 'Clry.UsrS';
        Lctn: number;    // Location (0-4096)
        Mdpn: number;    // Midpoint (0-100)
    }[];
    Trns: {              // Transparency stops
        Opct: DescriptorUnitsValue;
        Lctn: number;
        Mdpn: number;
    }[];
} | {
    GrdF: 'GrdF.ClNs';  // Color Noise
    Smth: number;        // Roughness (0-4096)
    'Nm  ': string;
    ClrS: string;        // Color space
    RndS: number;        // Random seed
    // ... min/max arrays
};
```

**Sources:** [src/descriptor.ts:851-876](), [src/descriptor.ts:1587-1653]()

### Vector Content Descriptors

Vector fills and strokes serialize as specialized descriptor types:

```typescript
export type DescriptorVectorContent = 
    DescriptorColorContent | 
    DescriptorGradientContent | 
    DescriptorPatternContent;

interface DescriptorGradientContent {
    Dthr?: boolean;                    // Dither
    Angl?: DescriptorUnitsValue;       // Angle
    Type: string;                       // Gradient style
    Grad: DesciptorGradient;
    Rvrs?: boolean;                    // Reverse
    'Scl '?: DescriptorUnitsValue;    // Scale
    Algn?: boolean;                    // Align with layer
    Ofst?: { Hrzn: ...; Vrtc: ...; }; // Offset
}
```

**Sources:** [src/descriptor.ts:878-900](), [src/descriptor.ts:1684-1709]()

### Effect Descriptors

Layer effects are serialized using two descriptor formats:

**Lfx2Descriptor** (single effect instances):

```typescript
interface Lfx2Descriptor {
    'Scl '?: DescriptorUnitsValue;     // Scale
    masterFXSwitch?: boolean;
    DrSh?: EffectDescriptor;           // Drop Shadow
    IrSh?: EffectDescriptor;           // Inner Shadow
    OrGl?: EffectDescriptor;           // Outer Glow
    IrGl?: EffectDescriptor;           // Inner Glow
    ebbl?: EffectDescriptor;           // Bevel
    SoFi?: EffectDescriptor;           // Solid Fill
    patternFill?: EffectDescriptor;
    GrFl?: EffectDescriptor;           // Gradient Fill
    ChFX?: EffectDescriptor;           // Satin
    FrFX?: EffectDescriptor;           // Stroke
}
```

**LmfxDescriptor** (multi-effect arrays):

```typescript
interface LmfxDescriptor {
    'Scl '?: DescriptorUnitsValue;
    masterFXSwitch?: boolean;
    dropShadowMulti?: EffectDescriptor[];
    innerShadowMulti?: EffectDescriptor[];
    solidFillMulti?: EffectDescriptor[];
    gradientFillMulti?: EffectDescriptor[];
    frameFXMulti?: EffectDescriptor[];  // Multiple strokes
    numModifyingFX?: number;
}
```

**Sources:** [src/descriptor.ts:1155-1184](), [src/descriptor.ts:1223-1272]()

### Timeline Descriptors

Animation timeline data uses nested descriptor structures:

```mermaid
graph TB
    TIMELINE["TimelineDescriptor"]
    
    TIMELINE --> SCOPE["timeScope<br/>TimeScopeDescriptor"]
    TIMELINE --> TRACKS["trackList<br/>TimelineTrackDescriptor[]"]
    
    SCOPE --> TIMING["Strt, duration<br/>inTime, outTime<br/>(FractionDescriptor)"]
    
    TRACKS --> TRACK["TimelineTrackDescriptor"]
    TRACK --> TRACKID["trackID<br/>(enum)"]
    TRACK --> KEYS["keyList<br/>TimelineKeyDescriptor[]"]
    
    KEYS --> KEY["TimelineKeyDescriptor"]
    KEY --> TIME["time<br/>(FractionDescriptor)"]
    KEY --> ANIMKEY["animKey<br/>TimelineAnimKeyDescriptor"]
    
    ANIMKEY --> TYPES["Type: keyType.Opct<br/>keyType.Pstn<br/>keyType.Trnf<br/>keyType.sheetStyle<br/>keyType.globalLighting"]
```

**Sources:** [src/descriptor.ts:1131-1138](), [src/descriptor.ts:1110-1122](), [src/descriptor.ts:1076-1100]()

## Parsing and Serialization Helpers

### parseEffects / serializeEffects

Converts between `LayerEffectsInfo` and descriptor formats:

```typescript
function parseEffects(
    info: Lfx2Descriptor & LmfxDescriptor, 
    log: boolean
): LayerEffectsInfo

function serializeEffects(
    e: LayerEffectsInfo, 
    log: boolean, 
    multi: boolean
): Lfx2Descriptor & LmfxDescriptor
```

The `multi` parameter determines whether to use single-effect or multi-effect format.

**Sources:** [src/descriptor.ts:1223-1296]()

### parseVectorContent / serializeVectorContent

Handles vector fill and stroke descriptors:

```typescript
function parseVectorContent(
    descriptor: DescriptorVectorContent
): VectorContent

function serializeVectorContent(
    content: VectorContent
): { descriptor: DescriptorVectorContent; key?: string }
```

**Sources:** [src/descriptor.ts:1684-1783]()

### parseTrackList / serializeTrackList

Converts timeline track arrays:

```typescript
function parseTrackList(
    trackList: TimelineTrackDescriptor[], 
    logMissingFeatures: boolean
): TimelineTrack[]

function serializeTrackList(
    tracks: TimelineTrack[]
): TimelineTrackDescriptor[]
```

**Sources:** [src/descriptor.ts:1376-1423]()

### parseColor / serializeColor

Color conversion utilities:

```typescript
function parseColor(color: DescriptorColor): Color

function serializeColor(color: Color): DescriptorColor
```

These handle the various color space formats and normalize to/from the library's unified `Color` type.

**Sources:** [src/descriptor.ts:1685-1707]()

## Usage Pattern in Handlers

### Reading Pattern

```typescript
// In an InfoHandler read method:
const desc = readVersionAndDescriptor(reader);

// Parse specific fields
target.vectorFill = parseVectorContent(desc);
```

**Sources:** [src/additionalInfo.ts:159-161]()

### Writing Pattern

```typescript
// In an InfoHandler write method:
const { descriptor } = serializeVectorContent(target.vectorFill!);
writeVersionAndDescriptor(writer, '', 'null', descriptor);
```

**Sources:** [src/additionalInfo.ts:162-165]()

### Complex Example: Text Layer (TySh)

```typescript
// Reading
const text: TextDescriptor = readVersionAndDescriptor(reader);
target.text = {
    text: text['Txt '].replace(/\r/g, '\n'),
    index: text.TextIndex || 0,
    gridding: textGridding.decode(text.textGridding),
    antiAlias: Annt.decode(text.AntA),
    orientation: Ornt.decode(text.Ornt),
    // ... more fields
};

// Writing
const textDescriptor: TextDescriptor = {
    'Txt ': (text.text || '').replace(/\r?\n/g, '\r'),
    textGridding: textGridding.encode(text.gridding),
    Ornt: Ornt.encode(text.orientation),
    AntA: Annt.encode(text.antiAlias),
    TextIndex: text.index || 0,
    EngineData: serializeEngineData(encodeEngineData(text)),
};
writeVersionAndDescriptor(writer, '', 'TxLr', textDescriptor, 'text');
```

**Sources:** [src/additionalInfo.ts:57-150]()

## Units and Values

### DescriptorUnitsValue

Unit-annotated values combine a numeric value with a unit:

```typescript
interface DescriptorUnitsValue {
    units: DescriptorUnits;  // 'Pixels', 'Percent', 'Angle', etc.
    value: number;
}
```

**Sources:** [src/descriptor.ts:804-807]()

### Conversion Utilities

Helper functions convert between descriptors and internal types:

```typescript
// Parse units (throws if undefined)
function parseUnits(value: DescriptorUnitsValue | number): UnitsValue

// Parse with fallback to number
function parseUnitsOrNumber(value: DescriptorUnitsValue | number): UnitsValue | number

// Parse percentage (0-100 → 0-1)
function parsePercent(value: DescriptorUnitsValue): number

// Parse angle
function parseAngle(value: DescriptorUnitsValue): number

// Create unit value
function unitsValue(value: UnitsValue | undefined, field: string): DescriptorUnitsValue

// Create percent value (0-1 → 0-100)
function unitsPercent(value: number | undefined): DescriptorUnitsValue

// Create angle value
function unitsAngle(value: number | undefined): DescriptorUnitsValue
```

**Sources:** [src/descriptor.ts:1709-1783]()

## Reference Tables

### Common Field Name Conventions

| Prefix | Meaning | Example |
|--------|---------|---------|
| `Nm  ` | Name | Gradient name, pattern name |
| `Clr ` | Color | Fill color, shadow color |
| `Opct` | Opacity | Layer opacity, effect opacity |
| `Md  ` | Mode | Blend mode |
| `enab` | Enabled | Effect enabled flag |
| `Vrsn` | Version | Descriptor version |
| `Hrzn` / `Vrtc` | Horizontal / Vertical | Offsets, positions |
| `Top ` / `Left` / `Btom` / `Rght` | Bounds | Rectangle bounds |

**Sources:** [src/descriptor.ts:179-252]()

### Enumeration Decoders

The system uses bidirectional enum mappings created with `createEnum`:

```typescript
export const Annt = createEnum<AntiAlias>('Annt', 'sharp', {
    none: 'Anno',
    sharp: 'antiAliasSharp',
    crisp: 'AnCr',
    strong: 'AnSt',
    smooth: 'AnSm',
    platform: 'antiAliasPlatformGray',
    platformLCD: 'antiAliasPlatformLCD',
});

export const BlnM = createEnum<BlendMode>('BlnM', 'normal', {
    'pass through': 'pass',
    'normal': 'Nrml',
    'multiply': 'Mltp',
    // ... 40+ blend modes
});
```

**Sources:** [src/descriptor.ts:1785-2904]()

### Object Array Types

The `ObAr` type is used for specific array structures:

| Field Name | Type | Description |
|------------|------|-------------|
| `meshPoints` | `rationalPoint` | Warp mesh point coordinates |
| `quiltSliceX` | `UntF` | Quilt warp X divisions |
| `quiltSliceY` | `UntF` | Quilt warp Y divisions |

**Sources:** [src/descriptor.ts:577-581](), [src/descriptor.ts:651-669]()

## Error Handling

The descriptor system uses several error handling strategies:

1. **Version Validation**: Requires descriptor version 16
2. **Type Validation**: Throws on unknown OSTypes
3. **Units Validation**: Throws on invalid unit signatures
4. **Logging**: Optional logging for missing features via `logErrors` flag

```typescript
if (version !== 16) {
    throw new Error(`Invalid descriptor version: ${version}`);
}

if (!unitsMap[units]) {
    throw new Error(`Invalid units: ${units}`);
}
```

**Sources:** [src/descriptor.ts:788-794](), [src/descriptor.ts:481-575]()

---

# Page: Helper Utilities

# Helper Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [initialize-canvas.js](initialize-canvas.js)
- [package-lock.json](package-lock.json)
- [src/helpers.ts](src/helpers.ts)
- [src/initializeCanvas.ts](src/initializeCanvas.ts)
- [src/jpeg.ts](src/jpeg.ts)
- [src/psdReader.ts](src/psdReader.ts)
- [src/test/helpers.spec.ts](src/test/helpers.spec.ts)

</details>



This page documents the utility functions and support systems in `src/helpers.ts` that provide cross-cutting infrastructure used throughout the library. These include compression/decompression algorithms (RLE, ZIP), color space conversions, blend mode mappings, canvas abstraction for platform independence, and pixel data manipulation functions.

For information about binary reading/writing primitives (e.g., `readUint16`, `writeUint32`), see [API Reference](#4). For canvas initialization in specific environments (browser, Node.js, Web Workers), see [Browser and Environment Support](#11).

---

## Overview of Helper Systems

The helper utilities layer provides foundational functionality organized into several subsystems:

```mermaid
graph TB
    subgraph "Compression System"
        writeDataRLE["writeDataRLE()<br/>RLE Encoder"]
        writeDataZipWithoutPrediction["writeDataZipWithoutPrediction()<br/>ZIP Encoder"]
        readDataRLE["readDataRLE()<br/>RLE Decoder"]
        readDataZip["readDataZip()<br/>ZIP Decoder"]
    end
    
    subgraph "Color & Enumeration"
        toBlendMode["toBlendMode map<br/>40+ blend modes"]
        fromBlendMode["fromBlendMode map"]
        ColorSpace["ColorSpace enum<br/>RGB, HSB, CMYK, Lab, Grayscale"]
        layerColors["layerColors array"]
        createEnum["createEnum()<br/>Generic enum factory"]
    end
    
    subgraph "Canvas Abstraction"
        createCanvas["createCanvas()<br/>Platform factory"]
        createImageData["createImageData()"]
        initializeCanvas["initializeCanvas()<br/>Configuration"]
        imageDataToCanvas["imageDataToCanvas()"]
    end
    
    subgraph "Pixel Utilities"
        decodeBitmap["decodeBitmap()<br/>1-bit → RGBA"]
        resetImageData["resetImageData()<br/>Clear to default"]
        hasAlpha["hasAlpha()<br/>Alpha detection"]
        offsetForChannel["offsetForChannel()<br/>Channel offset calculation"]
    end
    
    subgraph "JPEG Decoder"
        decodeJpeg["decodeJpeg()<br/>JPEG → ImageData"]
        parse["parse()<br/>JPEG parsing"]
        buildHuffmanTable["buildHuffmanTable()"]
    end
    
    writeDataRLE -.-> readDataRLE
    writeDataZipWithoutPrediction -.-> readDataZip
    createCanvas --> imageDataToCanvas
    createImageData --> imageDataToCanvas
    
    style writeDataRLE fill:#f9f9f9
    style readDataRLE fill:#f9f9f9
    style writeDataZipWithoutPrediction fill:#f9f9f9
    style readDataZip fill:#f9f9f9
```

**Sources:** [src/helpers.ts:1-399](), [src/jpeg.ts:1-1167]()

---

## Compression and Decompression

### Compression Methods

The library supports three compression methods for layer channel data and composite images:

| Compression Type | Write Function | Read Function | Use Case |
|-----------------|----------------|---------------|----------|
| Raw (0) | `writeDataRaw()` | `readDataRaw()` | Uncompressed data |
| RLE (1) | `writeDataRLE()` | `readDataRLE()` | Run-length encoding, good for flat colors |
| ZIP without prediction (2) | `writeDataZipWithoutPrediction()` | `readDataZip()` | General compression via pako |
| ZIP with prediction (3) | N/A | `readDataZip()` | Delta encoding + ZIP |

**Sources:** [src/helpers.ts:213-354](), [src/psdReader.ts:684-705]()

### RLE Compression Algorithm

The RLE (Run-Length Encoding) implementation uses a hybrid approach that switches between repeated value encoding and literal sequences:

```mermaid
graph LR
    Input["PixelData input"] --> Scan["Scan for runs"]
    Scan --> Check{"3+ identical<br/>values?"}
    Check -->|Yes| Repeated["Write: (1-count), value"]
    Check -->|No| Literal["Write: (count-1), values..."]
    Repeated --> Next["Next pixel"]
    Literal --> Next
    Next --> Check
    Next --> Output["Compressed buffer"]
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

#### Implementation Details

The `writeDataRLE()` function at [src/helpers.ts:226-323]() implements PackBits RLE compression:

- **Header**: Each scanline begins with a 2-byte (or 4-byte for PSB) length field
- **Repeated runs**: Encoded as `(1 - count), value` where count is 3-128
- **Literal runs**: Encoded as `(count - 1), value1, value2, ...` where count is 1-128
- **Look-ahead**: Uses 3-value look-ahead to detect repeated sequences efficiently

The corresponding `readDataRLE()` function at [src/psdReader.ts:1079-1152]() decodes the compressed data:

```typescript
// Pseudocode from readDataRLE
while (offset < end) {
  const header = readByte();
  if (header >= 128) {
    // Repeated run: copy same value (256 - header + 1) times
    const count = 256 - header + 1;
    const value = readByte();
    // ... copy value count times
  } else {
    // Literal run: copy (header + 1) literal values
    const count = header + 1;
    // ... copy count bytes
  }
}
```

**Sources:** [src/helpers.ts:226-323](), [src/psdReader.ts:1079-1152](), [src/test/helpers.spec.ts:40-122]()

### ZIP Compression

ZIP compression uses the `pako` library to provide zlib deflate/inflate:

```mermaid
graph LR
    subgraph "Write (Compression)"
        Input1["PixelData"] --> Extract["Extract channel<br/>by offset"]
        Extract --> Deflate["deflateSync()<br/>(pako)"]
        Deflate --> Output1["Compressed<br/>Uint8Array"]
    end
    
    subgraph "Read (Decompression)"
        Input2["Compressed<br/>Uint8Array"] --> Inflate["inflateSync()<br/>(pako)"]
        Inflate --> Predicted{"Prediction<br/>enabled?"}
        Predicted -->|Yes| DecodePred["decodePredicted()<br/>Delta decode"]
        Predicted -->|No| NoPred["Direct copy"]
        DecodePred --> Copy["copyChannelToPixelData()"]
        NoPred --> Copy
        Copy --> Output2["PixelData"]
    end
```

**ZIP without prediction** (`writeDataZipWithoutPrediction()` at [src/helpers.ts:325-354]()):
- Extracts each channel into a separate `Uint8Array`
- Compresses each channel independently using `deflateSync()`
- Concatenates compressed buffers

**ZIP with prediction** (read-only support at [src/psdReader.ts:1045-1077]()):
- Uses delta encoding where each pixel stores the difference from the previous pixel
- The `decodePredicted()` function at [src/psdReader.ts:1035-1043]() restores original values by adding deltas

**Sources:** [src/helpers.ts:1-2](), [src/helpers.ts:325-354](), [src/psdReader.ts:1-1](), [src/psdReader.ts:1035-1077]()

---

## Color and Enumeration Systems

### Blend Mode Mappings

Photoshop uses 4-character signatures for blend modes, which the library maps to human-readable strings:

```mermaid
graph LR
    subgraph "toBlendMode Mapping"
        norm["'norm'"] --> normal["'normal'"]
        mul["'mul '"] --> multiply["'multiply'"]
        scrn["'scrn'"] --> screen["'screen'"]
        over["'over'"] --> overlay["'overlay'"]
        more["... 36 more"]
    end
    
    subgraph "fromBlendMode Reverse"
        normal2["'normal'"] --> norm2["'norm'"]
        multiply2["'multiply'"] --> mul2["'mul '"]
        screen2["'screen'"] --> scrn2["'scrn'"]
        overlay2["'overlay'"] --> over2["'over'"]
    end
```

The mappings are defined at [src/helpers.ts:8-40]():

```typescript
export const toBlendMode: { [key: string]: BlendMode } = {
  'pass': 'pass through',
  'norm': 'normal',
  'diss': 'dissolve',
  'dark': 'darken',
  'mul ': 'multiply',
  // ... 35 more blend modes
};

export const fromBlendMode: { [key: string]: string } = {};
Object.keys(toBlendMode).forEach(key => fromBlendMode[toBlendMode[key]] = key);
```

The library supports over 40 blend modes including:
- **Basic**: normal, dissolve
- **Darken**: darken, multiply, color burn, linear burn, darker color
- **Lighten**: lighten, screen, color dodge, linear dodge, lighter color
- **Overlay**: overlay, soft light, hard light, vivid light, linear light, pin light, hard mix
- **Difference**: difference, exclusion, subtract, divide
- **Color**: hue, saturation, color, luminosity

**Sources:** [src/helpers.ts:8-40]()

### Color Space Enumeration

The `ColorSpace` enum at [src/helpers.ts:77-83]() defines supported color spaces:

| Value | Color Space | Notes |
|-------|-------------|-------|
| 0 | RGB | Red, Green, Blue |
| 1 | HSB | Hue, Saturation, Brightness |
| 2 | CMYK | Cyan, Magenta, Yellow, Black |
| 7 | Lab | CIE L*a*b* |
| 8 | Grayscale | Single channel |

**Sources:** [src/helpers.ts:77-83]()

### Layer Color Tags

The `layerColors` array at [src/helpers.ts:42-44]() provides the 8 color tags available for layers:

```typescript
export const layerColors: LayerColor[] = [
  'none', 'red', 'orange', 'yellow', 'green', 'blue', 'violet', 'gray'
];
```

These correspond to the color labels visible in Photoshop's Layers panel.

**Sources:** [src/helpers.ts:42-44]()

### Generic Enum Factory

The `createEnum()` function at [src/helpers.ts:63-75]() creates bidirectional enum converters:

```mermaid
graph LR
    Map["Map object<br/>{key: value}"] --> createEnum["createEnum(prefix, def, map)"]
    createEnum --> Encode["encode(val)<br/>val → 'prefix.mapValue'"]
    createEnum --> Decode["decode(str)<br/>'prefix.value' → key"]
    
    Encode -.-> Validation1["Validates value exists"]
    Decode -.-> Validation2["Validates value exists"]
```

Example usage:
```typescript
const myEnum = createEnum<MyType>('MyType', 'default', {
  'key1': 'value1',
  'key2': 'value2'
});

myEnum.encode('key1'); // Returns "MyType.value1"
myEnum.decode('MyType.value1'); // Returns "key1"
```

**Sources:** [src/helpers.ts:57-75]()

---

## Canvas Abstraction Layer

The canvas abstraction allows the library to work across different JavaScript environments by providing platform-specific canvas implementations.

### Architecture

```mermaid
graph TB
    subgraph "Application Code"
        App["readPsd() / writePsd()"]
    end
    
    subgraph "Canvas Interface"
        createCanvas["createCanvas(width, height)"]
        createImageData["createImageData(width, height)"]
    end
    
    subgraph "Platform Implementations"
        Browser["Browser:<br/>document.createElement('canvas')"]
        NodeJS["Node.js:<br/>require('canvas').createCanvas"]
        Worker["Web Worker:<br/>new OffscreenCanvas()"]
    end
    
    subgraph "Initialization"
        initializeCanvas["initializeCanvas(<br/>  createCanvasMethod,<br/>  createImageDataMethod<br/>)"]
    end
    
    App --> createCanvas
    App --> createImageData
    
    initializeCanvas --> createCanvas
    initializeCanvas --> createImageData
    
    createCanvas -.-> Browser
    createCanvas -.-> NodeJS
    createCanvas -.-> Worker
```

**Sources:** [src/helpers.ts:372-398](), [src/initializeCanvas.ts:1-9]()

### Default Implementations

**Browser environment** (automatic detection at [src/helpers.ts:383-390]()):
```typescript
if (typeof document !== 'undefined') {
  createCanvas = (width, height) => {
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    return canvas;
  };
}
```

**Node.js environment** (via `ag-psd/initialize-canvas`):
```typescript
import { createCanvas } from 'canvas';
import { initializeCanvas } from './index';

initializeCanvas(createCanvas as any);
```

**Web Worker environment**:
```typescript
const createCanvas = (width, height) => {
  return new OffscreenCanvas(width, height);
};
agPsd.initializeCanvas(createCanvas);
```

**Sources:** [src/helpers.ts:383-390](), [src/initializeCanvas.ts:1-9](), [initialize-canvas.js:1-2]()

### ImageData Creation

The `createImageData()` function at [src/helpers.ts:378-381]() provides a platform-independent way to create `ImageData` objects:

```typescript
export let createImageData: (width: number, height: number) => ImageData = (width, height) => {
  if (!tempCanvas) tempCanvas = createCanvas(1, 1);
  return tempCanvas.getContext('2d')!.createImageData(width, height);
};
```

It can be overridden via `initializeCanvas()` to use platform-specific implementations.

**Sources:** [src/helpers.ts:378-381](), [src/helpers.ts:392-398]()

### Pixel Data to Canvas Conversion

The `imageDataToCanvas()` function at [src/helpers.ts:163-192]() converts various pixel data formats to canvas elements:

```mermaid
graph TB
    Input["PixelData input"] --> Check{"data type?"}
    Check -->|Uint8ClampedArray| Direct["Use directly as ImageData"]
    Check -->|Float32Array| Float["Convert 32-bit float<br/>Apply gamma correction"]
    Check -->|Uint16Array| U16["Convert 16-bit<br/>Shift right by 8"]
    
    Direct --> Put["putImageData(imageData, 0, 0)"]
    Float --> Put
    U16 --> Put
    
    Put --> Canvas["HTMLCanvasElement"]
    
    style Input fill:#f9f9f9
    style Canvas fill:#f9f9f9
```

**Bit depth handling**:
- **8-bit** (`Uint8ClampedArray`): Direct copy to canvas
- **16-bit** (`Uint16Array`): Right-shift by 8 bits to convert to 8-bit
- **32-bit** (`Float32Array`): Apply gamma correction (power 1/2.2) and scale to 0-255

**Sources:** [src/helpers.ts:163-192]()

---

## Pixel Data Utilities

### Bitmap Decoding

The `decodeBitmap()` function at [src/helpers.ts:194-211]() converts 1-bit packed bitmap data to RGBA:

```typescript
// Pseudocode
for each row:
  for each byte in row:
    for each bit in byte (8 bits):
      if bit is set:
        pixel = black (0, 0, 0, 255)
      else:
        pixel = white (255, 255, 255, 255)
```

This is used for the Bitmap color mode where each pixel is represented by a single bit.

**Sources:** [src/helpers.ts:194-211](), [src/psdReader.ts:807-822]()

### Channel Offset Calculation

The `offsetForChannel()` function at [src/helpers.ts:125-134]() calculates the byte offset for a channel within a pixel array:

| Channel ID | CMYK Mode | RGB Mode |
|------------|-----------|----------|
| Color0 (Red/Cyan) | 0 | 0 |
| Color1 (Green/Magenta) | 1 | 1 |
| Color2 (Blue/Yellow) | 2 | 2 |
| Color3 (Black) | 3 | N/A |
| Transparency | 4 | 3 |
| Other | channelId + 1 | channelId + 1 |

This handles the difference in pixel stride between CMYK (5 bytes per pixel) and RGB (4 bytes per pixel).

**Sources:** [src/helpers.ts:125-134](), [src/psdReader.ts:563-572]()

### Image Data Reset

The `resetImageData()` function at [src/helpers.ts:152-161]() initializes pixel data to transparent black:

```typescript
export function resetImageData({ data }: PixelData) {
  const alpha = (data instanceof Float32Array) ? 1.0 : 
                ((data instanceof Uint16Array) ? 0xffff : 0xff);
  
  for (let p = 0, size = data.length | 0; p < size; p = (p + 4) | 0) {
    data[p + 0] = 0;  // Red
    data[p + 1] = 0;  // Green
    data[p + 2] = 0;  // Blue
    data[p + 3] = alpha;  // Full opacity
  }
}
```

The alpha value is adjusted based on bit depth (8-bit: 255, 16-bit: 65535, 32-bit: 1.0).

**Sources:** [src/helpers.ts:152-161](), [src/psdReader.ts:804]()

### Alpha Channel Detection

The `hasAlpha()` function at [src/helpers.ts:140-150]() checks if an image contains semi-transparent pixels:

```typescript
export function hasAlpha(data: PixelData) {
  const size = data.width * data.height * 4;
  
  for (let i = 3; i < size; i += 4) {
    if (data.data[i] !== 255) {
      return true;
    }
  }
  
  return false;
}
```

This is used to determine whether a layer should be treated as background or a regular layer.

**Sources:** [src/helpers.ts:140-150]()

---

## JPEG Decoder

The library includes a complete JPEG decoder at [src/jpeg.ts:1-1167]() for handling thumbnails and JPEG-compressed layer data.

### Decoder Pipeline

```mermaid
graph TB
    Input["JPEG Uint8Array"] --> parse["parse(data)<br/>Parse markers and tables"]
    
    parse --> SOI["SOI marker<br/>(Start of Image)"]
    SOI --> APP["APP0-15 markers<br/>(JFIF, EXIF, Adobe)"]
    APP --> DQT["DQT marker<br/>(Quantization Tables)"]
    DQT --> SOF["SOF marker<br/>(Frame Header)"]
    SOF --> DHT["DHT marker<br/>(Huffman Tables)"]
    DHT --> SOS["SOS marker<br/>(Scan Data)"]
    
    SOS --> decodeScan["decodeScan()<br/>Huffman decode"]
    decodeScan --> buildComponentData["buildComponentData()<br/>IDCT transform"]
    buildComponentData --> getData["getData()<br/>YCbCr → RGB"]
    
    getData --> Output["ImageData"]
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Sources:** [src/jpeg.ts:622-963](), [src/jpeg.ts:1097-1166]()

### Key Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `decodeJpeg()` | Main entry point | [src/jpeg.ts:1097-1166]() |
| `parse()` | Parse JPEG structure | [src/jpeg.ts:622-963]() |
| `buildHuffmanTable()` | Build Huffman decode tree | [src/jpeg.ts:101-143]() |
| `decodeScan()` | Decode compressed scan data | [src/jpeg.ts:145-425]() |
| `buildComponentData()` | Apply IDCT to 8×8 blocks | [src/jpeg.ts:427-616]() |
| `getData()` | Convert to RGB and create output | [src/jpeg.ts:965-1095]() |

### Memory Protection

The decoder includes safeguards at [src/jpeg.ts:87-99]() to prevent out-of-memory errors on malicious files:

```typescript
const maxResolutionInMP = 100;  // 100 megapixels max
const maxMemoryUsageBytes = 64 * 1024 * 1024;  // 64MB max
let totalBytesAllocated = 0;

function requestMemoryAllocation(increaseAmount: number) {
  const totalMemoryImpactBytes = totalBytesAllocated + increaseAmount;
  if (totalMemoryImpactBytes > maxMemoryUsageBytes) {
    throw new Error(`Max memory limit exceeded by at least ${exceededAmount}MB`);
  }
  totalBytesAllocated = totalMemoryImpactBytes;
}
```

**Sources:** [src/jpeg.ts:87-99]()

---

## Type Definitions

### Core Pixel Data Types

```typescript
// From psd.ts (referenced in helpers)
export interface PixelData {
  width: number;
  height: number;
  data: PixelArray;  // Uint8ClampedArray | Uint16Array | Float32Array
}

export type PixelArray = Uint8Array | Uint8ClampedArray | Uint16Array | Float32Array;
```

### Helper-Specific Types

Defined at [src/helpers.ts:100-123]():

```typescript
export interface ChannelData {
  channelId: ChannelID;
  compression: Compression;
  buffer: Uint8Array | undefined;
  length: number;
}

export interface Bounds {
  top: number;
  left: number;
  right: number;
  bottom: number;
}

export interface LayerChannelData {
  layer: Layer;
  channels: ChannelData[];
  top: number;
  left: number;
  right: number;
  bottom: number;
  mask?: Bounds;
  realMask?: Bounds;
}
```

**Sources:** [src/helpers.ts:100-123]()

### Enumeration Types

Defined at [src/helpers.ts:77-98]():

```typescript
export const enum ColorSpace {
  RGB = 0,
  HSB = 1,
  CMYK = 2,
  Lab = 7,
  Grayscale = 8,
}

export const enum LayerMaskFlags {
  PositionRelativeToLayer = 1,
  LayerMaskDisabled = 2,
  InvertLayerMaskWhenBlending = 4,  // obsolete
  LayerMaskFromRenderingOtherData = 8,
  MaskHasParametersAppliedToIt = 16,
}

export const enum MaskParams {
  UserMaskDensity = 1,
  UserMaskFeather = 2,
  VectorMaskDensity = 4,
  VectorMaskFeather = 8,
}
```

**Sources:** [src/helpers.ts:77-98]()

---

## External Dependencies

The helper utilities rely on two external libraries:

| Library | Version | Purpose | Import |
|---------|---------|---------|--------|
| `pako` | 2.1.0 | Zlib compression/decompression | `deflate`, `inflate` |
| `base64-js` | 1.5.1 | Base64 encoding (used in engine data) | Not directly in helpers.ts |

**Sources:** [src/helpers.ts:1](), [package-lock.json:239-257]()

### Pako Usage

The `deflate` function from pako is used in `writeDataZipWithoutPrediction()` at [src/helpers.ts:336]():

```typescript
const buffer = deflateSync(channel);
```

The `inflate` function is used in `readDataZip()` at [src/psdReader.ts:1046]():

```typescript
const decompressed = inflateSync(compressed);
```

**Sources:** [src/helpers.ts:1](), [src/helpers.ts:336](), [src/psdReader.ts:1](), [src/psdReader.ts:1046]()

---

# Page: Advanced Features

# Advanced Features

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



This document provides an overview of advanced capabilities in ag-psd that extend beyond basic reading and writing operations. These features include:

- **Large Document Format (PSB)**: Support for files exceeding 2GB and dimensions beyond 30,000 pixels
- **Color Handling**: Multiple color spaces (RGB, CMYK, HSB, Lab, Grayscale) with 8-bit, 16-bit, and 32-bit channel depth support
- **Canvas Integration**: Platform-agnostic canvas abstraction for Node.js, browsers, and Web Workers
- **Compression Methods**: RLE, ZIP with/without prediction, and raw data compression options

For basic reading and writing, see [Reading PSD Files](#4.1) and [Writing PSD Files](#4.2). For platform-specific setup, see [Browser and Environment Support](#11).

## Large Document Format (PSB)

PSB (Photoshop Big) format extends PSD to support files exceeding 2GB and documents larger than 30,000×30,000 pixels. The primary difference is the use of 8-byte (64-bit) length fields instead of 4-byte (32-bit) fields in the file structure.

**Format Detection and Version Flags**

```mermaid
graph LR
    subgraph "File Reading"
        FileHeader["File Header"] --> VersionField["version field"]
        VersionField --> PSD["version=1<br/>Standard PSD"]
        VersionField --> PSB["version=2<br/>PSB Format"]
    end
    
    subgraph "Writing Options"
        WriteOptions["WriteOptions"] --> PSBFlag["psb: true"]
        PSBFlag --> OutputFormat["Output Format Selection"]
    end
    
    subgraph "Length Field Encoding"
        PSD --> Field32["4-byte lengths<br/>Max 2GB"]
        PSB --> Field64["8-byte lengths<br/>Max 4 exabytes"]
    end
    
    PSD --> readPsd
    PSB --> readPsd
    OutputFormat --> writePsd
```

Reading PSB files is automatic based on the version field in the file header. Writing requires setting `psb: true` in `WriteOptions`.

Current limitations include JavaScript's integer precision constraints and memory limitations for files approaching theoretical PSB maximums. See [Large Document Format (PSB)](#9.1) for implementation details.

**Sources:** [CHANGELOG.md:223-228](), [README.md:10-15]()

## Color Handling

The library provides a comprehensive color type system supporting multiple color spaces and bit depths. The `Color` union type encompasses seven distinct color representations, each with specific value ranges and use cases.

**Color Type System**

```mermaid
graph TB
    subgraph "Color Types"
        ColorUnion["Color (union type)"]
        ColorUnion --> RGBA["RGBA<br/>{r,g,b,a: 0-255}"]
        ColorUnion --> RGB["RGB<br/>{r,g,b: 0-255}"]
        ColorUnion --> FRGB["FRGB<br/>{fr,fg,fb: 0-1+}"]
        ColorUnion --> HSB["HSB<br/>{h,s,b: 0-1}"]
        ColorUnion --> CMYK["CMYK<br/>{c,m,y,k: 0-255}"]
        ColorUnion --> LAB["LAB<br/>{l: 0-1, a,b: -1 to 1}"]
        ColorUnion --> Grayscale["Grayscale<br/>{k: 0-255}"]
    end
    
    subgraph "Bit Depth Support"
        BitDepth["bitsPerChannel"]
        BitDepth --> Bit8["8-bit: Uint8Array"]
        BitDepth --> Bit16["16-bit: Uint16Array"]
        BitDepth --> Bit32["32-bit: Float32Array"]
    end
    
    subgraph "ColorMode enum"
        CMEnum["ColorMode enum"]
        CMEnum --> RGB_MODE["RGB = 3"]
        CMEnum --> CMYK_MODE["CMYK = 4"]
        CMEnum --> Lab_MODE["Lab = 9"]
        CMEnum --> Grayscale_MODE["Grayscale = 1"]
    end
```

The `ColorMode` enum [src/psd.ts:7-16]() defines the document's primary color mode, while individual colors can use any supported type. FRGB supports HDR values exceeding 1.0 for 32-bit workflows.

For bit depth handling, the `PixelArray` type [src/psd.ts:226]() varies based on `bitsPerChannel`. When `useImageData: true` is set in read options, original bit depth is preserved in `Uint8Array`, `Uint16Array`, or `Float32Array` format. See [Color Handling](#9.2) for conversion details and color space operations.

**Sources:** [src/psd.ts:1-32](), [CHANGELOG.md:69-74](), [CHANGELOG.md:184-195]()

## Canvas Integration

The library uses a platform-agnostic canvas abstraction to support different JavaScript environments. Canvas creation is delegated to environment-specific factories configured via `initializeCanvas`.

**Cross-Platform Canvas Architecture**

```mermaid
graph TB
    subgraph "Initialization"
        initializeCanvas["initializeCanvas(factory)"]
        initializeCanvas --> createCanvas["createCanvas function"]
        initializeCanvas --> createImageData["createImageData function"]
    end
    
    subgraph "Platform Implementations"
        NodeJS["Node.js<br/>node-canvas"]
        Browser["Browser<br/>HTMLCanvasElement"]
        Worker["Web Worker<br/>OffscreenCanvas"]
    end
    
    subgraph "Image Data Representations"
        CanvasField["layer.canvas<br/>psd.canvas"]
        ImageDataField["layer.imageData<br/>psd.imageData"]
    end
    
    NodeJS --> createCanvas
    Browser --> createCanvas
    Worker --> createCanvas
    
    createCanvas --> CanvasField
    createImageData --> ImageDataField
```

**Platform-Specific Setup**

| Platform | Setup Code | Canvas Type |
|----------|------------|-------------|
| **Node.js** | `import 'ag-psd/initialize-canvas'` | `node-canvas` Canvas |
| **Browser** | No setup required | `HTMLCanvasElement` |
| **Web Worker** | Manual `initializeCanvas(OffscreenCanvas)` | `OffscreenCanvas` |

The `useImageData` read option bypasses canvas creation entirely, returning raw pixel data in `PixelData` objects. This avoids premultiplied alpha issues and preserves original bit depth.

Implementation details in [src/initializeCanvas.ts:1-8]() show automatic Node.js setup, while [README.md:154-206]() demonstrates Web Worker configuration. See [Canvas Integration](#9.3) for `imageDataToCanvas` conversion and advanced usage patterns.

**Sources:** [src/initializeCanvas.ts:1-8](), [src/index.ts:8](), [CHANGELOG.md:369-382]()

## Advanced Reading Options

The library provides several advanced options for controlling data processing and memory usage during PSD reading.

### Memory and Performance Optimization

```mermaid
graph LR
    subgraph "Read Options"
        SkipComposite["skipCompositeImageData"]
        SkipLayers["skipLayerImageData"] 
        UseImageData["useImageData"]
        UseRawThumbnail["useRawThumbnail"]
        ThrowMissing["throwForMissingFeatures"]
        LogMissing["logMissingFeatures"]
    end
    
    subgraph "Memory Impact"
        ReducedMemory["Reduced Memory Usage"]
        PreservedPrecision["Preserved Data Precision"]
        RawData["Raw Binary Data"]
    end
    
    subgraph "Error Handling"
        ErrorThrow["Throw on Unknown Features"]
        ErrorLog["Log Missing Features"]
        SilentIgnore["Silent Ignore"]
    end
    
    SkipComposite --> ReducedMemory
    SkipLayers --> ReducedMemory
    UseImageData --> PreservedPrecision
    UseRawThumbnail --> RawData
    
    ThrowMissing --> ErrorThrow
    LogMissing --> ErrorLog
    
    style ReducedMemory fill:#ccffcc
    style PreservedPrecision fill:#ffcccc
```

These options allow fine-tuned control over processing behavior:

- `skipCompositeImageData`: Excludes document-level composite image
- `skipLayerImageData`: Excludes all layer image data  
- `useImageData`: Returns `ImageData` objects instead of canvas elements
- `useRawThumbnail`: Provides compressed thumbnail data without decompression
- `throwForMissingFeatures`: Enables strict error handling for unsupported features

**Sources:** [README_PSD.md:50-61](), [CHANGELOG.md:345-348]()

---

# Page: Large Document Format (PSB)

# Large Document Format (PSB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/psdReader.ts](src/psdReader.ts)
- [src/psdWriter.ts](src/psdWriter.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)

</details>



This document covers the Photoshop Large Document Format (PSB) support in ag-psd, including reading, writing, and technical implementation details for handling large PSD files that exceed standard size limitations.

For information about standard PSD file processing, see [Reading PSD Files](#4.1) and [Writing PSD Files](#4.2). For color handling specifics, see [Color Handling](#9.2).

## Overview

The PSB (Photoshop Large Document Format) is Adobe's solution for PSD files that exceed the size and dimension limitations of the standard PSD format. The ag-psd library provides comprehensive support for both reading and writing PSB files while maintaining compatibility with all layer types, effects, and metadata.

PSB files use a modified file structure that supports larger dimensions and file sizes compared to standard PSD files, though the library still operates within 32-bit integer constraints.

Sources: [CHANGELOG.md:204-208]()

## Format Differences

```mermaid
graph TB
    subgraph "Standard PSD Format"
        PSD[PSD File] --> PSDLimits["Max 30,000 x 30,000 pixels<br/>Max 2GB file size<br/>32-bit length fields"]
    end
    
    subgraph "PSB Format Extensions"
        PSB[PSB File] --> PSBLimits["Max 300,000 x 300,000 pixels<br/>Larger file sizes<br/>64-bit length fields<br/>(with 32-bit constraints)"]
    end
    
    subgraph "ag-psd Implementation"
        Reader[readPsd function] --> FormatDetection[Format Detection]
        FormatDetection --> PSDPath[Standard PSD Processing]
        FormatDetection --> PSBPath[PSB Processing Pipeline]
        PSBPath --> SizeConstraints["32-bit integer limits<br/>2GB practical limit"]
    end
    
    PSB --> Reader
    PSD --> Reader
```

Sources: [CHANGELOG.md:204-208]()

## Reading PSB Files

The `readPsd` function automatically detects and handles PSB files without requiring special configuration. The same function is used for both PSD and PSB files.

```mermaid
graph LR
    subgraph "PSB Reading Pipeline"
        PSBFile[PSB Binary Data] --> readPsd[readPsd function]
        readPsd --> FormatCheck[Format Detection]
        FormatCheck --> PSBReader[PSB Format Handler]
        PSBReader --> DataStructures[Standard Psd Object]
    end
    
    subgraph "Supported PSB Features"
        DataStructures --> Layers[Layer Processing]
        DataStructures --> Effects[Layer Effects]
        DataStructures --> SmartObjects[Smart Objects]
        DataStructures --> TextLayers[Text Layers]
        DataStructures --> VectorData[Vector Data]
    end
    
    subgraph "Size Validation"
        PSBReader --> SizeCheck[32-bit Range Check]
        SizeCheck --> ErrorHandling[Error on >2GB]
    end
```

**Basic PSB Reading:**
```typescript
import { readPsd } from 'ag-psd';

// Automatically detects PSB format
const psd = readPsd(psbBuffer);
console.log(psd.width, psd.height); // May exceed standard PSD limits
```

Sources: [CHANGELOG.md:204-208](), [test/read/psb-test/data.json:1-10]()

## Writing PSB Files

To write files in PSB format, use the `psb: true` option in the write configuration. This is necessary when the document exceeds standard PSD limitations.

```mermaid
graph LR
    subgraph "PSB Writing Process"
        PsdObject[Psd Object] --> writePsd[writePsd function]
        writePsd --> PSBOption["psb: true option"]
        PSBOption --> PSBWriter[PSB Format Writer]
        PSBWriter --> PSBBinary[PSB Binary Output]
    end
    
    subgraph "Format Selection Logic"
        SizeCheck[Dimension Check] --> StandardPSD["<= 30,000px: PSD"]
        SizeCheck --> LargePSD["> 30,000px: PSB Required"]
        LargePSD --> ForcesPSB[Auto PSB Selection]
    end
    
    subgraph "PSB Write Options"
        PSBOption --> CompressOpt[Compression Options]
        PSBOption --> ValidationOpt[Size Validation]
    end
```

**Writing PSB Files:**
```typescript
import { writePsd } from 'ag-psd';

// Force PSB format
const psbBuffer = writePsd(psd, {
  psb: true,
  compress: true // Optional compression
});

// Large documents automatically use PSB
const largePsd = {
  width: 50000,  // Exceeds PSD limits
  height: 40000,
  children: []
};
const autoBuffer = writePsd(largePsd); // Automatically uses PSB
```

Sources: [CHANGELOG.md:206]()

## Implementation Architecture

```mermaid
graph TB
    subgraph "Core Processing Layer"
        PsdReader[PsdReader System] --> FormatHandler[Format Handler]
        PsdWriter[PsdWriter System] --> FormatHandler
    end
    
    subgraph "Format Handler Implementation"
        FormatHandler --> HeaderParser[Header Parser]
        HeaderParser --> PSDHeader[PSD Header Processing]
        HeaderParser --> PSBHeader[PSB Header Processing]
        
        FormatHandler --> SectionParser[Section Parser]
        SectionParser --> LengthFields32[32-bit Length Fields]
        SectionParser --> LengthFields64[64-bit Length Fields]
    end
    
    subgraph "Data Processing"
        LengthFields32 --> StandardSections[Standard Sections]
        LengthFields64 --> ExtendedSections[Extended Sections]
        StandardSections --> LayerProcessing[Layer Processing]
        ExtendedSections --> LayerProcessing
    end
    
    subgraph "Output Generation"
        LayerProcessing --> PsdStructure[Psd Object Structure]
        PsdStructure --> ValidationLayer[Size Validation]
        ValidationLayer --> ErrorHandling[32-bit Limit Errors]
    end
```

The PSB implementation extends the existing PSD processing pipeline to handle larger file structures while maintaining the same output format and API.

Sources: [CHANGELOG.md:204-208]()

## Smart Objects in PSB

PSB files can contain smart objects that reference other PSB files, creating nested large document structures.

```mermaid
graph TD
    subgraph "PSB Smart Object Handling"
        MainPSB[Main PSB File] --> SmartObjectRef[Smart Object Reference]
        SmartObjectRef --> LinkedPSB[Linked PSB File]
        LinkedPSB --> NestedProcessing[Nested PSB Processing]
    end
    
    subgraph "Linked File Structure"
        LinkedFiles[linkedFiles array] --> PSBRef["type: '8BPB'<br/>creator: '8BIM'"]
        PSBRef --> FileDescriptor[File Descriptor]
        FileDescriptor --> CompInfo[Composition Info]
    end
    
    subgraph "Error Handling"
        NestedProcessing --> SizeValidation[Size Validation]
        SizeValidation --> SmartObjectError[Smart Object Error Fix]
    end
```

**PSB Smart Object Example:**
```typescript
// From test data showing PSB smart object structure
const linkedFile = {
  id: "ae510cb7-a61b-11e9-94bb-fc5c6d69ac5c",
  name: "ウニフラ白.psb", // PSB extension
  type: "8BPB",          // PSB type identifier
  creator: "8BIM",
  descriptor: {
    compInfo: {
      compID: -1,
      originalCompID: -1
    }
  }
};
```

Sources: [CHANGELOG.md:179](), [test/read/psb-test/data.json:1707-1719]()

## Limitations and Constraints

| Constraint | Standard PSD | PSB Format | ag-psd Implementation |
|------------|--------------|------------|----------------------|
| Max Width/Height | 30,000 pixels | 300,000 pixels | 32-bit integer limit |
| File Size | 2GB | Theoretically larger | 2GB practical limit |
| Length Fields | 32-bit | 64-bit | Constrained to 32-bit |
| Compatibility | Full | Full | Full feature support |

**Size Validation:**
```mermaid
graph LR
    subgraph "Size Constraint Checking"
        FileSize[File Size Check] --> Size2GB["> 2GB Check"]
        Size2GB --> ThrowError[Throw Error]
        
        Dimensions[Dimension Check] --> Int32Max["32-bit Integer Max"]
        Int32Max --> RangeError[Range Error]
    end
    
    subgraph "Error Messages"
        ThrowError --> ErrorMsg1["File too large (>2GB)"]
        RangeError --> ErrorMsg2["Dimensions exceed 32-bit range"]
    end
```

**Key Limitations:**
- Files larger than 2GB will throw an error during processing
- Dimensions are still constrained by 32-bit integer ranges
- Memory usage scales with file size and complexity
- Some very large PSB files created by newer Photoshop versions may not be fully supported

Sources: [CHANGELOG.md:208]()

## Technical File Structure

```mermaid
graph TB
    subgraph "PSB File Structure"
        PSBHeader[PSB File Header] --> Signature["Signature: '8BPB'"]
        PSBHeader --> Version[Version: 2]
        PSBHeader --> Dimensions[Extended Dimensions]
    end
    
    subgraph "Section Layout"
        ColorMode[Color Mode Data] --> LengthField64[64-bit Length]
        ImageResources[Image Resources] --> LengthField64_2[64-bit Length]
        LayerMask[Layer & Mask Info] --> LengthField64_3[64-bit Length]
        ImageData[Image Data] --> LengthField64_4[64-bit Length]
    end
    
    subgraph "Processing Pipeline"
        LengthField64 --> Parser32[32-bit Constrained Parser]
        LengthField64_2 --> Parser32
        LengthField64_3 --> Parser32
        LengthField64_4 --> Parser32
    end
```

The PSB format uses 64-bit length fields for sections but ag-psd processes them within 32-bit constraints to maintain compatibility and performance.

Sources: [test/read/psb-test/data.json:1-50]()

---

# Page: Color Handling

# Color Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [src/descriptor.ts](src/descriptor.ts)
- [src/helpers.ts](src/helpers.ts)
- [src/test/helpers.spec.ts](src/test/helpers.spec.ts)
- [test/read-write/effects/expected.psd](test/read-write/effects/expected.psd)
- [test/read-write/float-color/expected.psd](test/read-write/float-color/expected.psd)
- [test/read-write/gradient-mode/expected.psd](test/read-write/gradient-mode/expected.psd)
- [test/read-write/strokes/expected.psd](test/read-write/strokes/expected.psd)
- [test/write/effects/expected.psd](test/write/effects/expected.psd)

</details>



This document covers color space support, color modes, color data types, and color processing within the ag-psd library. It explains how the library handles different color formats when reading and writing PSD files, including color conversion, bit depth management, and color usage across various PSD components.

For information about canvas integration and image data handling, see [Canvas Integration](#9.3). For details about layer effects that use colors, see [Layer Effects](#5.4).

## Color Modes vs Color Spaces

The library distinguishes between two color-related concepts:

1. **ColorMode** (document-level): Determines the color mode of the entire PSD document
2. **ColorSpace** (descriptor/effect-level): Specifies color representation within effects, adjustments, and descriptors

### Document Color Modes

The `ColorMode` enum defines the primary color mode of the PSD document and determines how the composite image data is stored.

**Document Color Mode Diagram**

```mermaid
graph TB
    subgraph "Full Support"
        CM["ColorMode enum"]
        CM --> RGB["RGB (3)<br/>Red-Green-Blue"]
    end
    
    subgraph "Read-Only with Conversion"
        CM --> Bitmap["Bitmap (0)<br/>1-bit monochrome"]
        CM --> Grayscale["Grayscale (1)<br/>8/16-bit grayscale"]
        Bitmap --> DecodeBitmap["decodeBitmap()"]
        Grayscale --> ConvertRGB["Convert to RGB"]
        DecodeBitmap --> RGBOutput["RGB Output"]
        ConvertRGB --> RGBOutput
    end
    
    subgraph "Not Supported"
        CM --> Indexed["Indexed (2)"]
        CM --> CMYK["CMYK (4)"]
        CM --> Multichannel["Multichannel (7)"]
        CM --> Duotone["Duotone (8)"]
        CM --> Lab["Lab (9)"]
    end
```

**Sources:** [src/psd.ts:7-16](), [src/helpers.ts:194-211]()

### ColorSpace Enum

The `ColorSpace` enum (defined in `helpers.ts`) is used within descriptors and effects to specify how color values should be interpreted. This is separate from the document's overall color mode.

```typescript
export const enum ColorSpace {
    RGB = 0,
    HSB = 1,      // Hue-Saturation-Brightness
    CMYK = 2,     // Cyan-Magenta-Yellow-Black
    Lab = 7,      // Lightness, a*, b*
    Grayscale = 8,
}
```

**ColorSpace Usage Mapping**

| ColorSpace Value | Descriptor ClassID | Color Type | Usage Context |
|------------------|-------------------|------------|---------------|
| `RGB (0)` | `'RGBC'` | `RGB` / `RGBA` | Layer effects, fills, strokes |
| `HSB (1)` | `'HSBC'` | `HSB` | Color picker values |
| `CMYK (2)` | `'CMYC'` | `CMYK` | Print-oriented effects |
| `Lab (7)` | `'LbCl'` | `LAB` | Lab color adjustments |
| `Grayscale (8)` | `'Grsc'` | `Grayscale` | Grayscale effects |

**Sources:** [src/helpers.ts:77-84](), [src/descriptor.ts:469-472]()

### Color Mode Support Matrix

| Color Mode | Read Support | Write Support | Conversion Function |
|------------|--------------|---------------|---------------------|
| Bitmap | ✅ | ❌ | `decodeBitmap()` |
| Grayscale | ✅ | ❌ | Automatic to RGB |
| RGB | ✅ | ✅ | Native |
| CMYK | ❌ | ❌ | Not implemented |
| Lab | ❌ | ❌ | Not implemented |

The library automatically converts Bitmap (1-bit) and Grayscale images to RGB format during reading. Bitmap conversion uses the `decodeBitmap()` function to expand 1-bit pixels into full RGBA values. Writing operations only support RGB color mode.

**Sources:** [README_PSD.md:26-48](), [src/helpers.ts:194-211]()

## Color Data Types

The library defines a comprehensive `Color` union type to handle different color spaces and formats used throughout PSD files. Each color format has specific properties and value ranges.

**Color Type System**

```mermaid
graph TB
    subgraph "Color Union Type"
        Color["Color = RGBA | RGB | FRGB | HSB | CMYK | LAB | Grayscale"]
    end
    
    subgraph "Integer Color Types (0-255)"
        RGBA["RGBA<br/>{r: number, g: number,<br/>b: number, a: number}"]
        RGB["RGB<br/>{r: number, g: number,<br/>b: number}"]
        CMYK["CMYK<br/>{c: number, m: number,<br/>y: number, k: number}"]
        Grayscale["Grayscale<br/>{k: number}"]
    end
    
    subgraph "Floating Point Types"
        FRGB["FRGB (Float RGB)<br/>{fr: number, fg: number,<br/>fb: number}<br/>Range: 0-1 (can exceed)"]
        HSB["HSB<br/>{h: number, s: number,<br/>b: number}<br/>Range: 0-1"]
        LAB["LAB<br/>{l: number, a: number,<br/>b: number}<br/>l: 0-1, a/b: -1 to 1"]
    end
    
    Color --> RGBA
    Color --> RGB
    Color --> FRGB
    Color --> HSB
    Color --> CMYK
    Color --> LAB
    Color --> Grayscale
```

**Sources:** [src/psd.ts:25-32]()

### Color Type Definitions

| Type | Properties | Value Range | Typical Usage |
|------|-----------|-------------|---------------|
| `RGBA` | `r, g, b, a` | 0-255 | Canvas/ImageData, layer colors with transparency |
| `RGB` | `r, g, b` | 0-255 | Solid colors without alpha |
| `FRGB` | `fr, fg, fb` | 0-1 (can exceed) | HDR/32-bit color values |
| `HSB` | `h, s, b` | 0-1 | Color picker, hue-based adjustments |
| `CMYK` | `c, m, y, k` | 0-255 | Print-oriented effects |
| `LAB` | `l, a, b` | l: 0-1, a/b: -1 to 1 | Lab color space adjustments |
| `Grayscale` | `k` | 0-255 | Grayscale effects (k = black) |

**Sources:** [src/psd.ts:25-32]()

### Color Type Detection Logic

When working with color values in the codebase, the library uses property presence to determine the color format. This pattern is used throughout descriptor parsing and serialization.

**Color Type Detection Flow**

```mermaid
flowchart TD
    Start["Color value object"] --> CheckL{"Has 'l'<br/>property?"}
    CheckL -->|Yes| LAB["LAB color<br/>{l, a, b}"]
    CheckL -->|No| CheckC{"Has 'c'<br/>property?"}
    CheckC -->|Yes| CMYK["CMYK color<br/>{c, m, y, k}"]
    CheckC -->|No| CheckH{"Has 'h'<br/>property?"}
    CheckH -->|Yes| HSB["HSB color<br/>{h, s, b}"]
    CheckH -->|No| CheckK{"Has 'k'<br/>property?"}
    CheckK -->|Yes| Grayscale["Grayscale color<br/>{k}"]
    CheckK -->|No| CheckA{"Has 'a'<br/>property?"}
    CheckA -->|Yes| RGBA["RGBA color<br/>{r, g, b, a}"]
    CheckA -->|No| CheckFR{"Has 'fr'<br/>property?"}
    CheckFR -->|Yes| FRGB["FRGB color<br/>{fr, fg, fb}"]
    CheckFR -->|No| RGB["RGB color<br/>{r, g, b}"]
```

This detection logic is implicitly used when reading and writing color descriptors, particularly in the descriptor serialization code that maps color properties to their appropriate `ColorSpace` enum values and classIDs.

**Sources:** [README_PSD.md:726-742](), [src/descriptor.ts:469-472]()

## Bit Depth Handling

The library supports different bit depths for color channels through the `bitsPerChannel` property on the `Psd` interface. Each bit depth uses a specific typed array format for pixel data storage.

**Bit Depth Architecture**

```mermaid
graph TB
    subgraph "Bit Depth Values"
        BD["bitsPerChannel<br/>(Psd property)"]
        BD --> Bit1["1 (Bitmap)"]
        BD --> Bit8["8 (Standard)"]
        BD --> Bit16["16 (Extended Range)"]
        BD --> Bit32["32 (HDR/Float)"]
    end
    
    subgraph "Pixel Data Arrays"
        Bit1 --> BitProcess["Special bitmap<br/>processing"]
        Bit8 --> Uint8Arr["Uint8ClampedArray<br/>or Uint8Array<br/>Range: 0-255"]
        Bit16 --> Uint16Arr["Uint16Array<br/>Range: 0-65535"]
        Bit32 --> Float32Arr["Float32Array<br/>Range: 0-1 (linear)"]
    end
    
    subgraph "Canvas Conversion"
        BitProcess --> DecodeBitmap["decodeBitmap()<br/>→ 8-bit RGBA"]
        Uint16Arr --> Shift8["Right shift 8 bits<br/>→ 8-bit"]
        Float32Arr --> GammaConvert["Gamma 2.2<br/>→ sRGB 8-bit"]
        Uint8Arr --> Direct["Direct to canvas"]
    end
    
    subgraph "imageDataToCanvas()"
        DecodeBitmap --> Canvas["HTMLCanvasElement"]
        Shift8 --> Canvas
        GammaConvert --> Canvas
        Direct --> Canvas
    end
```

**Sources:** [src/psd.ts:226-232](), [src/helpers.ts:163-192](), [src/helpers.ts:194-211]()

### Bit Depth Pixel Array Types

| Bit Depth | TypedArray Type | Value Range | Notes |
|-----------|----------------|-------------|-------|
| 1-bit | `Uint8Array` | 0 or 1 (packed) | Requires `decodeBitmap()` expansion |
| 8-bit | `Uint8ClampedArray` / `Uint8Array` | 0-255 | Standard color depth |
| 16-bit | `Uint16Array` | 0-65535 | Extended precision |
| 32-bit | `Float32Array` | 0-1 (linear) | HDR, can exceed 1.0 |

**Sources:** [src/helpers.ts:152-161](), [README_PSD.md:113-124]()

### 32-bit Color Space Conversion

For 32-bit documents, the library stores pixel values in **linear color space** (0-1 range). The `imageDataToCanvas()` function handles conversion to sRGB for display.

**32-bit to 8-bit sRGB Conversion Process:**

```typescript
// From imageDataToCanvas() function
if (src instanceof Float32Array) {
    for (let i = 0, size = src.length; i < size; i += 4) {
        dst[i + 0] = Math.round(Math.pow(src[i + 0], 1.0 / 2.2) * 255);  // Red
        dst[i + 1] = Math.round(Math.pow(src[i + 1], 1.0 / 2.2) * 255);  // Green
        dst[i + 2] = Math.round(Math.pow(src[i + 2], 1.0 / 2.2) * 255);  // Blue
        dst[i + 3] = Math.round(src[i + 3] * 255);                        // Alpha (no gamma)
    }
}
```

**Key Points:**
- RGB channels: Apply gamma 2.2 correction (`Math.pow(linear, 1.0 / 2.2)`)
- Alpha channel: Linear scaling without gamma correction
- Result: sRGB color space suitable for canvas display

**Sources:** [src/helpers.ts:174-180](), [README_PSD.md:116-124]()

### 16-bit Conversion

16-bit pixel data uses a simple bit shift to convert to 8-bit for canvas display:

```typescript
// From imageDataToCanvas() function
const shift = (src instanceof Uint16Array) ? 8 : 0;
for (let i = 0, size = src.length; i < size; i++) {
    dst[i] = src[i] >>> shift;  // Right shift 8 bits: 0-65535 → 0-255
}
```

**Sources:** [src/helpers.ts:182-187]()

### Bitmap Decoding

1-bit bitmap data requires special decoding via the `decodeBitmap()` function, which expands packed bits into full RGBA pixels:

```typescript
export function decodeBitmap(
    input: PixelArray,
    output: PixelArray,
    width: number,
    height: number
)
```

For each bit: `0` → black `(0, 0, 0, 255)`, `1` → white `(255, 255, 255, 255)`

**Sources:** [src/helpers.ts:194-211]()

## Color Usage in PSD Components

Colors are used extensively throughout the PSD structure in various components and effects.

```mermaid
graph TD
    subgraph "Layer Effects"
        LE["LayerEffectsInfo"]
        LE --> Shadow["Drop/Inner Shadow"]
        LE --> Glow["Outer/Inner Glow"]
        LE --> Stroke["Stroke Effect"]
        LE --> Overlay["Color/Gradient Overlay"]
        LE --> Bevel["Bevel Highlight/Shadow"]
    end
    
    subgraph "Text Properties"
        TP["TextStyle"]
        TP --> FillColor["fillColor"]
        TP --> StrokeColor["strokeColor"]
    end
    
    subgraph "Vector Content"
        VC["VectorContent"]
        VC --> SolidColor["Solid Color Fill"]
        VC --> GradientStops["Gradient Color Stops"]
    end
    
    subgraph "Adjustment Layers"
        AL["AdjustmentLayer"]
        AL --> ColorBalance["Color Balance"]
        AL --> PhotoFilter["Photo Filter"]
        AL --> BlackWhite["Black & White Tint"]
    end
```

**Sources:** [src/psd.ts:45-224](), [src/psd.ts:364-375](), [src/psd.ts:500-503](), [src/psd.ts:595-649]()

### Layer Effects Color Properties

Layer effects extensively use color properties with different blend modes and opacity settings:

| Effect Type | Color Properties | Blend Mode Support |
|-------------|------------------|-------------------|
| Drop Shadow | `color`, `blendMode`, `opacity` | ✅ |
| Inner Shadow | `color`, `blendMode`, `opacity` | ✅ |
| Outer Glow | `color`, `blendMode`, `opacity` | ✅ |
| Inner Glow | `color`, `blendMode`, `opacity` | ✅ |
| Stroke | `color`, `blendMode`, `opacity` | ✅ |
| Color Overlay | `color`, `blendMode`, `opacity` | ✅ |
| Bevel | `highlightColor`, `shadowColor` | ✅ |

**Sources:** [src/psd.ts:45-159]()

## Implementation Details

The color handling system integrates with various parts of the library architecture.

```mermaid
graph TB
    subgraph "Color Processing Pipeline"
        Input["PSD Binary Data"]
        Input --> Parser["Color Mode Parser"]
        Parser --> ColorData["Raw Color Data"]
        ColorData --> Converter["Bit Depth Converter"]
        Converter --> PixelData["PixelData structure"]
        PixelData --> Canvas["Canvas/ImageData"]
    end
    
    subgraph "Color Type System"
        ColorUnion["Color union type"]
        ColorUnion --> TypeGuards["Type detection logic"]
        TypeGuards --> Components["PSD Components"]
        Components --> Serializer["Binary Serialization"]
    end
    
    subgraph "Canvas Integration"
        PixelData --> CanvasElement["HTMLCanvasElement"]
        PixelData --> ImageDataObj["ImageData object"]
        CanvasElement --> AlphaPremult["Alpha premultiplication"]
        ImageDataObj --> RawAccess["Direct pixel access"]
    end
```

**Sources:** [src/psd.ts:226-232](), [README_PSD.md:108-125]()

### Color Conversion Strategy

The library employs different strategies for color handling based on the target environment:

1. **Canvas Mode**: Automatic conversion to 8-bit RGBA with alpha premultiplication
2. **ImageData Mode**: Preserves original bit depth and color accuracy
3. **Raw Mode**: Direct access to pixel arrays without conversion

This allows applications to choose the appropriate level of color fidelity versus processing convenience.

**Sources:** [README_PSD.md:110-113]()

---

# Page: Canvas Integration

# Canvas Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [initialize-canvas.js](initialize-canvas.js)
- [package-lock.json](package-lock.json)
- [src/helpers.ts](src/helpers.ts)
- [src/index.ts](src/index.ts)
- [src/initializeCanvas.ts](src/initializeCanvas.ts)
- [src/jpeg.ts](src/jpeg.ts)
- [src/psd.ts](src/psd.ts)
- [src/test/helpers.spec.ts](src/test/helpers.spec.ts)

</details>



## Purpose and Scope

Canvas integration in ag-psd abstracts platform-specific canvas creation via the `initializeCanvas` function. The library uses two factory functions (`createCanvas` and `createImageData`) that must be injected at runtime to support different JavaScript environments. Without initialization, calls to `createCanvas` throw an error: `"Canvas not initialized, use initializeCanvas method to set up createCanvas method"`.

The `createCanvasFromData` helper [src/helpers.ts:356-370]() decodes JPEG thumbnails and layer previews embedded in PSD files using the internal JPEG decoder [src/jpeg.ts:1097-1166](). Browser environments auto-initialize canvas factories using the DOM API [src/helpers.ts:383-390](), while Node.js requires manual initialization via `require('ag-psd/initialize-canvas')`.

For color mode conversion and bit depth handling, see [Color Handling](#9.2). For compression algorithms used in PSD image data, see [Compression Methods](#9.4).

## Architecture Overview

The canvas system uses two global function variables (`createCanvas` and `createImageData`) that are set via `initializeCanvas`. By default, `createCanvas` throws an error until initialized [src/helpers.ts:372-374](). Browser environments automatically set `createCanvas` to `document.createElement('canvas')` [src/helpers.ts:383-390]() if the `document` global exists.

**Canvas Factory Initialization Flow**

```mermaid
graph TB
    UserCode["User Code"] --> InitCheck{"typeof document !== 'undefined'"}
    
    InitCheck -->|"Yes"| AutoInit["Auto-initialize<br/>createCanvas = (w, h) => {<br/>  const canvas = document.createElement('canvas');<br/>  canvas.width = w;<br/>  canvas.height = h;<br/>  return canvas;<br/>}"]
    InitCheck -->|"No"| ManualInit["Manual initializeCanvas()<br/>required"]
    
    ManualInit --> NodeInit["Node.js:<br/>require('ag-psd/initialize-canvas')"]
    ManualInit --> WorkerInit["Web Worker:<br/>initializeCanvas(...)"]
    
    NodeInit --> SetFactories["Set createCanvas<br/>Set createImageData"]
    WorkerInit --> SetFactories
    AutoInit --> SetFactories
    
    SetFactories --> UsagePoints["Usage Points"]
    
    UsagePoints --> imageDataToCanvas["imageDataToCanvas()"]
    UsagePoints --> createCanvasFromData["createCanvasFromData()"]
    UsagePoints --> PsdReaderUsage["PsdReader image decoding"]
```

**JPEG Decoding Integration**

```mermaid
graph LR
    JPEGBytes["Uint8Array<br/>(JPEG data)"] --> createCanvasFromData["createCanvasFromData(data)"]
    
    createCanvasFromData --> CreateEmpty["createCanvas(100, 100)"]
    CreateEmpty --> GetContext["canvas.getContext('2d')"]
    GetContext --> DecodeJpeg["decodeJpeg(data, createImageData)"]
    
    DecodeJpeg --> Parse["parse(data)<br/>Extract frame, tables"]
    Parse --> BuildComponentData["buildComponentData(component)<br/>IDCT, dequantization"]
    BuildComponentData --> GetData["getData(decoded)<br/>YCbCr → RGB"]
    GetData --> ImageData["ImageData object"]
    
    ImageData --> SetDimensions["canvas.width = imageData.width<br/>canvas.height = imageData.height"]
    SetDimensions --> PutImageData["context.putImageData(imageData, 0, 0)"]
    PutImageData --> ReturnCanvas["return canvas"]
```

Sources: [src/helpers.ts:372-398](), [src/helpers.ts:356-370](), [src/jpeg.ts:1097-1166]()

## Environment-Specific Implementations

The library supports three JavaScript environments via different canvas factory implementations. The global `createCanvas` and `createImageData` variables [src/helpers.ts:372-381]() must be assigned platform-specific factory functions.

| Environment | Initialization Method | Canvas Type | createImageData Source |
|-------------|----------------------|-------------|----------------------|
| Browser | Automatic [src/helpers.ts:383-390]() | `HTMLCanvasElement` | `tempCanvas.getContext('2d').createImageData(w, h)` |
| Node.js | `require('ag-psd/initialize-canvas')` [initialize-canvas.js:1]() | `node-canvas` Canvas | Same as browser |
| Web Worker | Manual `initializeCanvas(...)` | `OffscreenCanvas` | User-provided factory |

**Environment Initialization Code Paths**

```mermaid
graph TB
    LibraryLoad["ag-psd library loads"] --> BrowserCheck{"typeof document !== 'undefined'"}
    
    BrowserCheck -->|"true"| BrowserPath["Browser auto-init<br/>[helpers.ts:383-390]"]
    BrowserCheck -->|"false"| NonBrowserPath["No auto-init"]
    
    BrowserPath --> SetBrowserCanvas["createCanvas = (width, height) => {<br/>  const canvas = document.createElement('canvas');<br/>  canvas.width = width;<br/>  canvas.height = height;<br/>  return canvas;<br/>}"]
    
    NonBrowserPath --> NodePath["Node.js Path"]
    NonBrowserPath --> WorkerPath["Web Worker Path"]
    
    NodePath --> RequireInit["require('ag-psd/initialize-canvas')"]
    RequireInit --> ImportCanvas["import { createCanvas } from 'canvas'"]
    ImportCanvas --> CallInit["initializeCanvas(createCanvas as any)"]
    
    WorkerPath --> UserInit["User calls initializeCanvas()"]
    UserInit --> UserFactory["User provides:<br/>(w, h) => new OffscreenCanvas(w, h)"]
    
    SetBrowserCanvas --> Ready["createCanvas available"]
    CallInit --> Ready
    UserFactory --> Ready
```

Sources: [src/helpers.ts:372-398](), [src/initializeCanvas.ts:1-4](), [initialize-canvas.js:1]()

## Canvas Factory Functions

The `initializeCanvas` function [src/helpers.ts:392-398]() accepts two optional parameters that set the global `createCanvas` and `createImageData` variables. If `createImageDataMethod` is not provided, a default implementation is used that creates a temporary 1×1 canvas to generate ImageData objects [src/helpers.ts:376-381]().

### Function Signature

```typescript
export function initializeCanvas(
    createCanvasMethod: (width: number, height: number) => HTMLCanvasElement,
    createImageDataMethod?: (width: number, height: number) => ImageData
)
```

The `createCanvasMethod` parameter sets the global `createCanvas` variable, while `createImageDataMethod` sets the global `createImageData` variable. Both are used throughout the library:

| Function Variable | Usage Points | Default Behavior |
|------------------|--------------|------------------|
| `createCanvas` | `imageDataToCanvas()` [src/helpers.ts:163-192](), `createCanvasFromData()` [src/helpers.ts:356-370]() | Throws error until initialized |
| `createImageData` | `imageDataToCanvas()` [src/helpers.ts:166-171](), JPEG decoder [src/jpeg.ts:1097-1166]() | Uses `tempCanvas.getContext('2d').createImageData(w, h)` |

**Canvas Factory Usage Example**

```mermaid
graph TB
    UserApp["User Application"] --> InitCall["initializeCanvas(canvasFactory)"]
    
    InitCall --> SetGlobal["Global variables set:<br/>createCanvas = canvasFactory<br/>createImageData = default or custom"]
    
    SetGlobal --> PsdRead["readPsd(buffer)"]
    PsdRead --> DecodeLayer["Decode layer image data"]
    
    DecodeLayer --> NeedCanvas{"Layer has image?"}
    NeedCanvas -->|"Yes"| CallImageDataToCanvas["imageDataToCanvas(pixelData)"]
    
    CallImageDataToCanvas --> CreateCanvasCall["canvas = createCanvas(width, height)"]
    CreateCanvasCall --> CheckDataType{"pixelData.data instanceof<br/>Uint8ClampedArray?"}
    
    CheckDataType -->|"Yes"| DirectUse["imageData = pixelData"]
    CheckDataType -->|"No"| ConvertData["imageData = createImageData(w, h)<br/>Convert Float32Array/Uint16Array → Uint8ClampedArray"]
    
    DirectUse --> PutData["canvas.getContext('2d').putImageData(imageData, 0, 0)"]
    ConvertData --> PutData
    PutData --> ReturnCanvas["return canvas"]
```

Sources: [src/helpers.ts:372-398](), [src/helpers.ts:163-192]()

## JPEG Decoding Integration

The `decodeJpeg` function [src/jpeg.ts:1097-1166]() converts JPEG-compressed thumbnail and layer preview data from PSD files into ImageData objects. The decoder supports baseline DCT (0xFFC0), extended DCT (0xFFC1), and progressive DCT (0xFFC2) JPEG formats [src/jpeg.ts:802-848]().

### Decoder Pipeline

The JPEG decoder processes data through a sequential pipeline:

| Stage | Function | Input | Output |
|-------|----------|-------|--------|
| 1. Parse | `parse()` [src/jpeg.ts:622-963]() | `Uint8Array` | `Decoded` object with frame, tables, components |
| 2. Decode | `decodeScan()` [src/jpeg.ts:145-425]() | Compressed scan data | MCU coefficient blocks |
| 3. Reconstruct | `buildComponentData()` [src/jpeg.ts:427-616]() | Coefficient blocks | `Uint8Array[]` scan lines per component |
| 4. Convert | `getData()` [src/jpeg.ts:965-1095]() | Component scan lines | `Uint8Array` RGB/CMYK pixel data |
| 5. Format | `decodeJpeg()` [src/jpeg.ts:1097-1166]() | Pixel data | `ImageData` object |

**JPEG Decode and Canvas Creation**

```mermaid
graph TB
    JPEGData["Uint8Array<br/>(JPEG bytes)"] --> Parse["parse(data)"]
    
    Parse --> ExtractFrame["Extract frame:<br/>width, height, precision,<br/>component count"]
    ExtractFrame --> ExtractTables["Extract tables:<br/>quantizationTables[],<br/>huffmanTablesDC[],<br/>huffmanTablesAC[]"]
    
    ExtractTables --> PrepareComponents["prepareComponents(frame)<br/>Allocate blocks: Int32Array[64]<br/>per MCU block"]
    PrepareComponents --> DecodeScan["decodeScan(data, offset, frame,<br/>  components, resetInterval, ...)"]
    
    DecodeScan --> DecodeBaseline["decodeBaseline() OR<br/>decodeDCFirst()/decodeACFirst()<br/>Fill coefficient blocks"]
    DecodeBaseline --> BuildComponent["buildComponentData(component)"]
    
    BuildComponent --> QuantizeAndInverse["quantizeAndInverse(zz, r, R)<br/>Dequantize, IDCT"]
    QuantizeAndInverse --> ComponentLines["Uint8Array[] lines<br/>(8×8 blocks assembled)"]
    
    ComponentLines --> GetData["getData(decoded)"]
    GetData --> ColorConvert["Color space conversion:<br/>1-component: Grayscale<br/>3-component: YCbCr → RGB<br/>4-component: CMYK → RGB"]
    
    ColorConvert --> CreateImageDataObj["createImageData(width, height)"]
    CreateImageDataObj --> FillPixels["Fill imageData.data array<br/>from converted RGB data"]
    FillPixels --> ReturnImageData["return imageData"]
```

Sources: [src/jpeg.ts:622-963](), [src/jpeg.ts:145-425](), [src/jpeg.ts:427-616](), [src/jpeg.ts:965-1095](), [src/jpeg.ts:1097-1166]()

## Memory Management and Limits

The JPEG decoder enforces hard limits to prevent out-of-memory errors from malformed data. The `requestMemoryAllocation` function [src/jpeg.ts:91-99]() throws an error if allocation would exceed `maxMemoryUsageBytes`.

### Protection Mechanisms

| Limit Type | Value | Enforcement Point | Error Message |
|-----------|-------|-------------------|---------------|
| Resolution | 100 megapixels | Frame header parsing [src/jpeg.ts:820-824]() | `"maxResolutionInMP limit exceeded by ${exceededAmount}MP"` |
| Memory | 64 MB | Each allocation request [src/jpeg.ts:91-99]() | `"Max memory limit exceeded by at least ${exceededAmount}MB"` |

The `totalBytesAllocated` variable [src/jpeg.ts:89]() accumulates memory usage across:
- Quantization table allocation [src/jpeg.ts:784]()
- Huffman table allocation [src/jpeg.ts:861]()
- MCU block allocation [src/jpeg.ts:674]()
- Component line buffer allocation [src/jpeg.ts:595]()
- Final image data allocation [src/jpeg.ts:972]()

The decoder resets `totalBytesAllocated = 0` at the start of each `decodeJpeg` call [src/jpeg.ts:1098]().

Sources: [src/jpeg.ts:87-99](), [src/jpeg.ts:820-824](), [src/jpeg.ts:1098]()

## Node.js Specific Features

The Node.js initialization module [src/initializeCanvas.ts:1-4]() imports the `createCanvas` function from the `canvas` package and calls `initializeCanvas(createCanvas as any)`. This allows the library to create `node-canvas` Canvas objects instead of throwing the initialization error.

### Node.js Initialization

The entry point `initialize-canvas.js` [initialize-canvas.js:1]() loads the compiled `initializeCanvas` module, executing the initialization automatically when required:

```javascript
require('./dist/initializeCanvas.js');
```

Users import it via:

```javascript
require('ag-psd/initialize-canvas');  // Auto-initializes node-canvas
const { readPsd } = require('ag-psd');
```

The `canvas` package provides a Canvas constructor that implements most of the HTMLCanvasElement API, plus Node.js-specific methods like `toBuffer()`. The README example [README.md:76-77]() demonstrates converting a layer canvas to a PNG buffer:

```javascript
fs.writeFileSync('layer-1.png', (psd.children[0].canvas as any).toBuffer());
```

**Node.js Canvas Workflow**

```mermaid
graph TB
    UserCode["require('ag-psd/initialize-canvas')"] --> LoadInit["Load dist/initializeCanvas.js"]
    LoadInit --> ImportCanvas["import { createCanvas } from 'canvas'"]
    ImportCanvas --> CallInit["initializeCanvas(createCanvas as any)"]
    
    CallInit --> SetGlobal["Global createCanvas set:<br/>createCanvas = canvas.createCanvas"]
    
    SetGlobal --> ReadPsd["readPsd(buffer)"]
    ReadPsd --> DecodeImage["Decode layer/composite image"]
    
    DecodeImage --> CallFactory["createCanvas(width, height)"]
    CallFactory --> NodeCanvasObj["node-canvas Canvas object"]
    NodeCanvasObj --> GetContext["canvas.getContext('2d')"]
    GetContext --> PutImageData["putImageData(imageData, 0, 0)"]
    
    PutImageData --> LayerCanvas["layer.canvas property"]
    LayerCanvas --> UserAccess["User code accesses canvas"]
    UserAccess --> ToBuffer["canvas.toBuffer()"]
    ToBuffer --> BufferOutput["Node.js Buffer (PNG/JPEG)"]
```

Sources: [src/initializeCanvas.ts:1-4](), [initialize-canvas.js:1](), [README.md:76-77]()

## API Reference

### Core Functions

**`initializeCanvas(createCanvas, createCanvasFromData)`**
- Initializes canvas factory functions for the environment
- `createCanvas`: Function that creates empty canvas of specified dimensions  
- `createCanvasFromData`: Function that creates canvas from JPEG data
- Called automatically when using `initialize-canvas.js` entry point

**`decodeJpeg(encoded, createImageData)`**
- Decodes JPEG data into ImageData object
- `encoded`: JPEG data as Uint8Array
- `createImageData`: Function to create ImageData object of specified dimensions
- Returns: ImageData object with decoded pixel data
- Supports grayscale (1 component), RGB (3 component), and CMYK (4 component) JPEGs

### Entry Points

| File | Purpose | Usage |
|------|---------|-------|
| `index.js` | Main library entry | `require('ag-psd')` |
| `initialize-canvas.js` | Auto-initialize Node.js canvas | `require('ag-psd/initialize-canvas')` |
| `src/initializeCanvas.ts` | Manual initialization | Import and call `initialize()` |

Sources: [src/index.ts:8](), [src/initializeCanvas.ts:23-25](), [src/jpeg.ts:1097-1166](), [initialize-canvas.js:1]()

---

# Page: Compression Methods

# Compression Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [src/helpers.ts](src/helpers.ts)
- [src/psdReader.ts](src/psdReader.ts)
- [src/psdWriter.ts](src/psdWriter.ts)
- [src/test/helpers.spec.ts](src/test/helpers.spec.ts)

</details>



## Purpose and Scope

This document explains the image data compression methods supported by ag-psd for reading and writing PSD files. The library supports three primary compression formats: raw uncompressed data, Run-Length Encoding (RLE), and ZIP-based compression with optional prediction. These methods are used to compress pixel channel data for both layer images and composite images.

For information about other binary data handling, see the I/O Infrastructure in the main architecture overview. For details on how canvas and image data are processed, see [Canvas Integration](#9.3).

---

## Compression Type Overview

PSD files support four compression methods, defined by the `Compression` enum:

| Compression Value | Name | Description | Use Case |
|-------------------|------|-------------|----------|
| 0 | `RawData` | Uncompressed pixel data | Small images, 1-bit bitmaps |
| 1 | `RleCompressed` | Run-Length Encoding | Default for most layer data |
| 2 | `ZipWithoutPrediction` | Deflate compression | Optional for smaller file sizes |
| 3 | `ZipWithPrediction` | Deflate with delta prediction | Used by Photoshop for certain data |

The compression method is specified as a 16-bit value preceding each channel's image data in the PSD file format.

**Sources:** [src/psdReader.ts:529-547](), [src/psdWriter.ts:622-636]()

---

## Compression Method Selection

```mermaid
graph TB
    subgraph "Reading (psdReader.ts)"
        READ_COMP["readUint16()<br/>Read compression value"]
        READ_COMP --> CHECK_COMP{"Compression<br/>Type?"}
        CHECK_COMP -->|0| READ_RAW["readDataRaw()<br/>Direct byte copy"]
        CHECK_COMP -->|1| READ_RLE["readDataRLE()<br/>Decode RLE"]
        CHECK_COMP -->|2| READ_ZIP["readDataZip()<br/>inflate + copy"]
        CHECK_COMP -->|3| READ_ZIP_PRED["readDataZip()<br/>inflate + decodePredicted()"]
    end
    
    subgraph "Writing (psdWriter.ts / helpers.ts)"
        WRITE_OPTS{"WriteOptions<br/>compress flag?"}
        WRITE_OPTS -->|false| USE_RLE["writeDataRLE()<br/>Default method"]
        WRITE_OPTS -->|true| USE_ZIP["writeDataZipWithoutPrediction()"]
        
        RAW_DATA{"Has raw<br/>data cached?"}
        RAW_DATA -->|yes| REUSE["Reuse cached buffer<br/>and compression type"]
        RAW_DATA -->|no| WRITE_OPTS
    end
    
    READ_RAW --> PIXEL_DATA["PixelData<br/>RGBA channels"]
    READ_RLE --> PIXEL_DATA
    READ_ZIP --> PIXEL_DATA
    READ_ZIP_PRED --> PIXEL_DATA
    
    USE_RLE --> BUFFER["Compressed<br/>Uint8Array"]
    USE_ZIP --> BUFFER
    REUSE --> BUFFER
```

**Sources:** [src/psdReader.ts:684-704](), [src/psdWriter.ts:727-746](), [src/helpers.ts:226-323]()

---

## Reading Compressed Data

### Raw Data (Compression 0)

Raw data is stored as sequential bytes representing pixel values. For 8-bit images, each byte directly represents a channel value. For 16-bit and 32-bit images, multi-byte values are read with big-endian byte order (32-bit values require byte swapping).

```mermaid
graph LR
    subgraph "readDataRaw() Flow"
        INPUT["Compressed<br/>Uint8Array"] --> SWAP{"bitDepth<br/>== 32?"}
        SWAP -->|yes| ENDIAN["Swap bytes<br/>[0,1,2,3] → [3,2,1,0]"]
        SWAP -->|no| CONVERT
        ENDIAN --> CONVERT["bytesToArray()<br/>Create typed array"]
        CONVERT --> COPY["copyChannelToPixelData()<br/>Interleave into RGBA"]
        COPY --> OUTPUT["PixelData<br/>output"]
    end
```

The `readDataRaw()` function handles bit depth conversion by creating the appropriate typed array (`Uint8Array`, `Uint16Array`, or `Float32Array`) and copying values into the interleaved RGBA pixel data at the specified channel offset.

**Sources:** [src/psdReader.ts:1014-1033](), [src/psdReader.ts:981-1003]()

---

### RLE Compression (Compression 1)

Run-Length Encoding compresses sequences of repeated values. Each scanline is compressed independently, with byte counts stored at the beginning of the data block.

#### RLE Data Structure

```mermaid
graph TB
    subgraph "RLE Compressed Channel Data"
        HEADER["Line Length Table<br/>height × (2 or 4 bytes)"]
        HEADER --> LINE1["Scanline 1<br/>RLE encoded bytes"]
        LINE1 --> LINE2["Scanline 2<br/>RLE encoded bytes"]
        LINE2 --> LINEN["...<br/>Scanline N"]
    end
    
    subgraph "RLE Encoding Scheme"
        BYTE["Control Byte"]
        BYTE --> REPEAT{"Value?"}
        REPEAT -->|"0..127"| LITERAL["n+1 literal bytes follow<br/>Copy directly"]
        REPEAT -->|"128"| NOP["No operation<br/>Skip"]
        REPEAT -->|"129..255"| RUN["Repeat next byte<br/>(257-n) times"]
    end
```

The `readDataRLE()` function processes scanlines sequentially:

1. Read line length table (2 bytes per line for PSD, 4 bytes for PSB)
2. For each scanline, decode RLE-encoded bytes
3. Write decoded values to the appropriate channel offset in PixelData

**Sources:** [src/psdReader.ts:1079-1167](), [src/psdReader.ts:814-846]()

---

### ZIP Compression (Compression 2 & 3)

ZIP compression uses the DEFLATE algorithm (via the `pako` library). Compression type 2 applies deflate directly to channel data, while type 3 applies delta prediction before compression.

```mermaid
graph TB
    subgraph "readDataZip() Process"
        COMPRESSED["Compressed<br/>Uint8Array"] --> INFLATE["inflateSync(compressed)<br/>pako library"]
        INFLATE --> DECOMPRESSED["Decompressed<br/>bytes"]
        
        DECOMPRESSED --> PRED{"prediction<br/>enabled?"}
        PRED -->|yes| DECODE_PRED["decodePredicted()<br/>Reverse delta encoding"]
        PRED -->|no| ARRAY_CONV
        
        DECODE_PRED --> ARRAY_CONV["bytesToArray()<br/>Create typed array"]
        ARRAY_CONV --> HANDLE_32{"bitDepth<br/>== 32?"}
        
        HANDLE_32 -->|yes| PLANAR["Reconstruct from<br/>planar format<br/>RRRRGGGGBBBBAAAA"]
        HANDLE_32 -->|no| COPY["copyChannelToPixelData()<br/>Interleave into RGBA"]
        
        PLANAR --> OUTPUT["PixelData<br/>output"]
        COPY --> OUTPUT
    end
```

#### Delta Prediction Decoding

For compression type 3, delta prediction is reversed using modular arithmetic:

```
for each row:
  for x = 1 to width-1:
    data[x] = (data[x-1] + data[x]) % mod
```

Where `mod` is 256 for 8-bit, 65536 for 16-bit, or applied to individual bytes for 32-bit data.

**Sources:** [src/psdReader.ts:1045-1077](), [src/psdReader.ts:1035-1043](), [src/psdReader.ts:696-701]()

---

## Writing Compressed Data

### RLE Encoding Implementation

The `writeDataRLE()` function implements a sophisticated RLE encoder optimized for photographic image data. It processes each scanline independently and supports both PSD (2-byte lengths) and PSB (4-byte lengths) formats.

```mermaid
graph TB
    subgraph "writeDataRLE() Algorithm"
        START["For each scanline<br/>For each channel offset"] --> INIT["Initialize output offset<br/>Reserve space for line lengths"]
        
        INIT --> SCAN["Scan pixels in groups of 3"]
        SCAN --> CHECK3{"3 consecutive<br/>identical values?"}
        
        CHECK3 -->|yes| COUNT_RUN["Count run length<br/>(max 128)"]
        COUNT_RUN --> WRITE_RUN["Write: (1-count), value"]
        WRITE_RUN --> NEXT_PIXEL
        
        CHECK3 -->|no| START_LIT["Start literal sequence"]
        START_LIT --> BUILD_LIT["Accumulate different values<br/>(max 128)"]
        BUILD_LIT --> CHECK_NEXT{"Next 3 values<br/>identical?"}
        CHECK_NEXT -->|yes| END_LIT["End literal early"]
        CHECK_NEXT -->|no| CONTINUE["Continue literal<br/>if under 128"]
        
        CONTINUE --> BUILD_LIT
        END_LIT --> WRITE_LIT["Write: (count-1), [values...]"]
        WRITE_LIT --> NEXT_PIXEL
        
        NEXT_PIXEL --> MORE{"More<br/>pixels?"}
        MORE -->|yes| SCAN
        MORE -->|no| WRITE_LENGTH["Write scanline length<br/>to header"]
        
        WRITE_LENGTH --> DONE["Return buffer slice"]
    end
```

Key optimizations:
- **Lookahead**: Checks 3 values ahead to detect runs early
- **Early termination**: Stops literal sequences when a run is detected
- **Edge handling**: Special cases for last 1-2 pixels in scanline
- **Stride-based access**: Works with interleaved RGBA data by using `offset` and `step` parameters

**Sources:** [src/helpers.ts:226-323]()

---

### ZIP Compression Implementation

The `writeDataZipWithoutPrediction()` function provides an alternative compression method that typically achieves better compression ratios than RLE for photographic content.

```mermaid
graph TB
    subgraph "writeDataZipWithoutPrediction()"
        INPUT["PixelData<br/>RGBA interleaved"] --> EXTRACT["For each offset:<br/>Extract channel to buffer"]
        EXTRACT --> CHANNEL["Uint8Array<br/>(width × height bytes)"]
        
        CHANNEL --> DEFLATE["deflateSync(channel)<br/>pako library"]
        DEFLATE --> COMPRESSED["Compressed<br/>Uint8Array"]
        
        COMPRESSED --> ACCUMULATE["Accumulate buffers<br/>for all offsets"]
        ACCUMULATE --> CONCAT["Concatenate into<br/>single buffer"]
        CONCAT --> OUTPUT["Return combined<br/>compressed data"]
    end
```

This method:
1. Extracts each channel into a separate planar buffer
2. Compresses each channel independently using DEFLATE
3. Concatenates the compressed channels

Note: The library does **not** implement prediction (compression type 3) when writing. Only ZIP without prediction is supported for write operations.

**Sources:** [src/helpers.ts:325-354](), [src/psdWriter.ts:740-742]()

---

## Compression Method Usage

### Layer Image Data

For layer images, compression is chosen based on `WriteOptions`:

```typescript
if (options.compress) {
    buffer = writeDataZipWithoutPrediction(data, [offset]);
    compression = Compression.ZipWithoutPrediction;
} else {
    buffer = writeDataRLE(tempBuffer, data, [offset], !!options.psb);
    compression = Compression.RleCompressed;
}
```

**Default behavior**: RLE compression is used unless `compress: true` is specified in options.

**Sources:** [src/psdWriter.ts:740-746]()

---

### Composite Image Data

The composite (merged) image always uses RLE compression, as Photoshop does not support ZIP compression for composite image data:

```typescript
writeUint16(writer, Compression.RleCompressed); 
// Photoshop doesn't support zip compression of composite image data
```

**Sources:** [src/psdWriter.ts:306]()

---

### Mask Data

Layer masks and real masks follow the same compression logic as layer image data, controlled by `WriteOptions.compress`.

**Sources:** [src/psdWriter.ts:630-636]()

---

## Performance Characteristics

| Method | Compression Ratio | Speed | Use Case |
|--------|------------------|-------|----------|
| **Raw** | 1:1 (no compression) | Fastest | Bitmap images, testing |
| **RLE** | 2:1 to 4:1 typical | Fast encode/decode | Default, good for images with runs |
| **ZIP** | 3:1 to 8:1 typical | Slower, depends on pako | Smaller files, archival |

### RLE Performance Notes

- **Best case**: Large areas of solid color (compression > 100:1)
- **Worst case**: High-frequency noise (expansion up to 1.5:1)
- **Typical photographic content**: 2:1 to 4:1 compression
- **Memory overhead**: Requires temporary buffer approximately 2× raw size

**Sources:** [src/psdWriter.ts:247-248]()

---

### ZIP Performance Notes

- Compression quality depends on `pako` library implementation
- Better compression for photographic content than RLE
- Significantly slower than RLE (2-5× encoding time)
- Read performance similar between ZIP and RLE (both I/O bound)

**Sources:** [package-lock.json:13](), [src/psdReader.ts:1]()

---

## Special Cases

### Bitmap (1-bit) Images

Bitmap images (ColorMode.Bitmap) use specialized encoding where 8 pixels are packed into each byte. RLE compression is applied to these packed bytes:

```typescript
if (compression === Compression.RleCompressed) {
    bytes = new Uint8Array(psd.width * psd.height);
    readDataRLE(reader, { data: bytes, width: psd.width, height: psd.height }, 
                psd.width, psd.height, 8, 1, [0], reader.large);
}
```

**Sources:** [src/psdReader.ts:814-817]()

---

### Large Document Format (PSB)

PSB files use 32-bit lengths instead of 16-bit:

- RLE line length table uses 4 bytes per scanline instead of 2
- Large format flag is passed through the compression chain

```typescript
const lengths = large ? new Uint32Array(...) : new Uint16Array(...);
```

**Sources:** [src/psdReader.ts:1083-1092](), [src/helpers.ts:312-318]()

---

### Raw Image Data Preservation

When `RAW_IMAGE_DATA` is enabled (for testing/debugging), the library can preserve and reuse the original compressed data:

```typescript
if (RAW_IMAGE_DATA && (layer as any).imageDataRaw) {
    buffer = (layer as any).imageDataRaw[channelId];
    compression = (layer as any).imageDataRawCompression[channelId];
}
```

This allows round-trip testing without recompression.

**Sources:** [src/psdWriter.ts:736-739](), [src/helpers.ts:6]()

---

## Error Handling

### Compression Type Validation

The reader validates compression types and attempts to recover from corrupted data:

```typescript
if (compression > 3) {
    reader.offset -= 1;  // Try 1-byte shift
    compression = readUint16(reader) as Compression;
}
if (compression > 3) {
    reader.offset -= 3;  // Try 3-byte shift
    compression = readUint16(reader) as Compression;
}
if (compression > 3) throw new Error(`Invalid compression: ${compression}`);
```

This handles broken PSD files with misaligned channel data.

**Sources:** [src/psdReader.ts:534-547]()

---

## Dependencies

The compression system relies on:

- **pako 2.1.0**: DEFLATE compression/decompression library
  - `inflateSync()`: Decompresses ZIP data
  - `deflateSync()`: Compresses ZIP data

**Sources:** [package-lock.json:13](), [src/psdReader.ts:1](), [src/helpers.ts:1]()

---

# Page: Additional File Formats

# Additional File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/abr.ts](src/abr.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)
- [test/abr-read/sample-and-pattern/data.json](test/abr-read/sample-and-pattern/data.json)
- [test/abr-read/special/data.json](test/abr-read/special/data.json)
- [test/abr-read/special/pattern-c02fddff-f05a-1172-9a0f-f7bad69dd4b0.png](test/abr-read/special/pattern-c02fddff-f05a-1172-9a0f-f7bad69dd4b0.png)

</details>



This document covers support for file formats beyond the core PSD format in the ag-psd library. Currently, the library supports Adobe Photoshop Brush (.abr) files, which contain definitions for custom brushes, brush dynamics, and related texture patterns.

For information about the core PSD file processing, see [Core Concepts](#3). For details about descriptor parsing used by these formats, see [Descriptor System](#7).

## ABR File Format Support

The ag-psd library provides comprehensive support for reading Adobe Photoshop Brush (.abr) files through the `readAbr` function. ABR files contain brush definitions, sample data, patterns, and hierarchical information used by Photoshop's brush engine.

### Supported ABR Versions

The library supports ABR file versions 6, 7, 9, and 10 with minor versions 1 and 2. Earlier versions (1 and 2) are not supported due to format differences.

```mermaid
graph TD
    ABRFile["ABR Binary File"] --> VersionCheck["Version Check<br/>(6, 7, 9, 10)"]
    VersionCheck --> MinorVersion["Minor Version<br/>(1, 2)"]
    MinorVersion --> SectionParser["Section Parser"]
    
    SectionParser --> SampSection["'samp' Section<br/>Sample Data"]
    SectionParser --> DescSection["'desc' Section<br/>Brush Descriptors"]
    SectionParser --> PattSection["'patt' Section<br/>Pattern Data"]
    SectionParser --> PhrySection["'phry' Section<br/>Hierarchy Info"]
    
    SampSection --> SampleArray["SampleInfo[]"]
    DescSection --> BrushArray["Brush[]"]
    PattSection --> PatternArray["PatternInfo[]"]
    PhrySection --> HierarchyData["Hierarchy Data"]
    
    SampleArray --> AbrObject["Abr Object"]
    BrushArray --> AbrObject
    PatternArray --> AbrObject
```

**Sources:** [src/abr.ts:325-574]()

## Data Structures

### Core ABR Interface

The `Abr` interface represents the complete contents of an ABR file, containing three main collections of data:

| Property | Type | Description |
|----------|------|-------------|
| `brushes` | `Brush[]` | Array of brush definitions with all parameters |
| `samples` | `SampleInfo[]` | Binary sample data for brush tips |
| `patterns` | `PatternInfo[]` | Texture patterns used by brushes |

**Sources:** [src/abr.ts:8-12]()

### Brush Definition Structure

The `Brush` interface defines a complete brush with all its properties and dynamics:

```mermaid
graph TB
    Brush["Brush Interface"] --> BasicProps["Basic Properties<br/>name, shape, spacing"]
    Brush --> ShapeDynamics["shapeDynamics<br/>BrushDynamics"]
    Brush --> Scatter["scatter<br/>Scatter Settings"]
    Brush --> Texture["texture<br/>Texture Settings"]
    Brush --> DualBrush["dualBrush<br/>Dual Brush Settings"]
    Brush --> ColorDynamics["colorDynamics<br/>Color Variation"]
    Brush --> Transfer["transfer<br/>Transfer Settings"]
    Brush --> BrushPose["brushPose<br/>Pose Override"]
    Brush --> ToolOptions["toolOptions<br/>Tool-specific Settings"]
    
    ShapeDynamics --> SizeDyn["sizeDynamics"]
    ShapeDynamics --> AngleDyn["angleDynamics"]
    ShapeDynamics --> RoundDyn["roundnessDynamics"]
    
    ToolOptions --> BrushType["type: brush | mixer brush | smudge brush"]
    ToolOptions --> FlowDyn["flowDynamics"]
    ToolOptions --> OpacityDyn["opacityDynamics"]
```

**Sources:** [src/abr.ts:42-149]()

### Brush Dynamics System

The `BrushDynamics` interface controls how brush properties vary during painting:

| Property | Type | Description |
|----------|------|-------------|
| `control` | `string` | Input source: 'pen pressure', 'pen tilt', 'fade', etc. |
| `steps` | `number` | Number of steps for fade control |
| `jitter` | `number` | Randomization amount (0-1) |
| `minimum` | `number` | Minimum value threshold (0-1) |

**Sources:** [src/abr.ts:20-25]()

## Reading Process

### Section-Based Parsing

ABR files use a section-based format with 8BIM signatures. The `readAbr` function processes each section according to its type:

```mermaid
graph LR
    BinaryData["Binary ABR Data"] --> CreateReader["createReader()"]
    CreateReader --> ReadVersion["readInt16()<br/>Version Check"]
    ReadVersion --> ReadMinor["readInt16()<br/>Minor Version"]
    ReadMinor --> SectionLoop["Section Processing Loop"]
    
    SectionLoop --> CheckSig["checkSignature()<br/>'8BIM'"]
    CheckSig --> ReadType["readSignature()<br/>Section Type"]
    ReadType --> ReadSize["readUint32()<br/>Section Size"]
    ReadSize --> ProcessSection["Process Section"]
    
    ProcessSection --> SampProcessor["'samp' Processor<br/>parseSampleData()"]
    ProcessSection --> DescProcessor["'desc' Processor<br/>parseDescriptor()"]
    ProcessSection --> PattProcessor["'patt' Processor<br/>readPattern()"]
    ProcessSection --> PhryProcessor["'phry' Processor<br/>parseHierarchy()"]
```

**Sources:** [src/abr.ts:325-574]()

### Sample Data Processing

Sample sections contain binary brush tip data with RLE compression support:

```mermaid
graph TD
    SampSection["'samp' Section"] --> BrushLoop["Brush Sample Loop"]
    BrushLoop --> ReadLength["readUint32()<br/>Brush Length"]
    ReadLength --> ReadID["readPascalString()<br/>Sample ID"]
    ReadID --> SkipBytes["skipBytes()<br/>Version-specific Skip"]
    SkipBytes --> ReadBounds["Read Bounds<br/>x, y, w, h"]
    ReadBounds --> ReadDepth["readInt16()<br/>Bit Depth"]
    ReadDepth --> ReadCompression["readUint8()<br/>Compression Type"]
    ReadCompression --> ProcessAlpha["Process Alpha Data"]
    
    ProcessAlpha --> RawData["compression = 0<br/>readBytes()"]
    ProcessAlpha --> RLEData["compression = 1<br/>readDataRLE()"]
    
    RawData --> AlphaArray["Uint8Array Alpha"]
    RLEData --> AlphaArray
    AlphaArray --> SampleInfo["SampleInfo Object"]
```

**Sources:** [src/abr.ts:345-392]()

### Descriptor Processing Integration

The 'desc' section uses the library's descriptor system to parse complex brush parameters:

```mermaid
graph LR
    DescSection["'desc' Section"] --> ReadVersionDesc["readVersionAndDescriptor()"]
    ReadVersionDesc --> DescDescriptor["DescDescriptor Object"]
    DescDescriptor --> BrushArray["desc.Brsh[]"]
    
    BrushArray --> ParseBasic["Parse Basic Properties<br/>parseBrushShape()"]
    BrushArray --> ParseDynamics["Parse Dynamics<br/>parseDynamics()"]
    BrushArray --> ParseTexture["Parse Texture Settings"]
    BrushArray --> ParseToolOpts["Parse Tool Options"]
    
    ParseDynamics --> SizeDyn["sizeDynamics"]
    ParseDynamics --> AngleDyn["angleDynamics"]
    ParseDynamics --> RoundDyn["roundnessDynamics"]
    ParseDynamics --> ScatterDyn["scatterDynamics"]
    
    ParseToolOpts --> BrushTool["Brush Tool"]
    ParseToolOpts --> MixerTool["Mixer Brush Tool"]
    ParseToolOpts --> SmudgeTool["Smudge Tool"]
```

**Sources:** [src/abr.ts:394-540]()

## Integration with PSD System

### Shared Components

ABR processing leverages several components from the main PSD system:

| Component | Usage | Source |
|-----------|-------|---------|
| `createReader` | Binary data reading | [src/abr.ts:1-6]() |
| `readVersionAndDescriptor` | Descriptor parsing | [src/abr.ts:1-6]() |
| `readPattern` | Pattern data parsing | [src/abr.ts:1-6]() |
| `BlendMode` | Blend mode definitions | [src/abr.ts:1-6]() |
| `PatternInfo` | Pattern structure | [src/abr.ts:1-6]() |

### Utility Functions

The ABR module includes specialized parsing functions that convert descriptor data to brush-specific formats:

```mermaid
graph TB
    UtilityFuncs["Utility Functions"] --> ParseDynamics["parseDynamics()<br/>DynamicsDescriptor → BrushDynamics"]
    UtilityFuncs --> ParseBrushShape["parseBrushShape()<br/>BrushShapeDescriptor → BrushShape"]
    UtilityFuncs --> ParseUnits["parseUnitsToNumber()<br/>DescriptorUnitsValue → number"]
    UtilityFuncs --> ParsePercent["parsePercent()<br/>DescriptorUnitsValue → 0-1"]
    UtilityFuncs --> ParseAngle["parseAngle()<br/>DescriptorUnitsValue → degrees"]
    
    ParseDynamics --> BrushDynamics["BrushDynamics Interface"]
    ParseBrushShape --> BrushShape["BrushShape Interface"]
    ParseUnits --> NumberValue["Numeric Values"]
    ParsePercent --> PercentValue["Percentage Values (0-1)"]
    ParseAngle --> AngleValue["Angle Values (degrees)"]
```

**Sources:** [src/abr.ts:298-323]()

### Error Handling

The ABR reader includes comprehensive error handling for unsupported versions and invalid data:

- **Version validation**: Rejects unsupported ABR versions with descriptive errors
- **Compression validation**: Handles both raw and RLE compressed sample data
- **Bounds validation**: Ensures sample dimensions are valid
- **Section alignment**: Maintains 4-byte alignment for section boundaries

**Sources:** [src/abr.ts:333-387]()

---

# Page: ABR Brush Files

# ABR Brush Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/abr.ts](src/abr.ts)
- [src/descriptor.ts](src/descriptor.ts)
- [test/abr-read/sample-and-pattern/data.json](test/abr-read/sample-and-pattern/data.json)
- [test/abr-read/special/data.json](test/abr-read/special/data.json)
- [test/abr-read/special/pattern-c02fddff-f05a-1172-9a0f-f7bad69dd4b0.png](test/abr-read/special/pattern-c02fddff-f05a-1172-9a0f-f7bad69dd4b0.png)

</details>



This page documents the ABR (Adobe Brush) file format support in ag-psd. ABR files store Photoshop brush presets, including brush shapes, dynamics, texture settings, and tool options. The library provides read-only support for ABR files through the `readAbr` function.

For information about reading and writing PSD files, see [Reading PSD Files](#4.1) and [Writing PSD Files](#4.2). For information about pattern handling within PSD files, see [Image Resources](#6).

## Overview

ABR files are binary files that contain brush preset data used by Photoshop's painting tools. The ag-psd library supports reading ABR files versions 6, 7, 9, and 10, which are the descriptor-based formats introduced in Photoshop CS and later versions. Earlier versions (1 and 2) are not supported.

An ABR file contains three main types of data:
- **Brushes**: Complete brush presets with shape, dynamics, texture, and tool options
- **Samples**: Raster image data for sampled brush tips
- **Patterns**: Pattern images used for texture overlays

Sources: [src/abr.ts:1-776]()

## File Format Structure

The ABR file format uses a chunked structure where each section is identified by an `8BIM` signature followed by a four-character type code.

```mermaid
graph TB
    subgraph "ABR File Structure"
        Header["File Header<br/>version: Int16<br/>minorVersion: Int16"]
        
        Header --> Chunks["Chunks Loop"]
        
        Chunks --> Sig8BIM["8BIM Signature"]
        Sig8BIM --> ChunkType["Chunk Type<br/>4-char signature"]
        ChunkType --> Size["Size: UInt32"]
        Size --> Data["Chunk Data"]
        
        Data --> SampType{Type?}
        SampType -->|samp| SampData["Sample Data<br/>Brush tip images"]
        SampType -->|desc| DescData["Descriptor Data<br/>Brush definitions"]
        SampType -->|patt| PattData["Pattern Data<br/>Texture patterns"]
        SampType -->|phry| PhryData["Hierarchy Data<br/>Brush organization"]
        
        SampData --> Align["4-byte alignment padding"]
        DescData --> Align
        PattData --> Align
        PhryData --> Align
        
        Align --> Chunks
    end
    
    style Header fill:#f9f9f9
    style SampData fill:#e8f4f8
    style DescData fill:#e8f4f8
    style PattData fill:#e8f4f8
    style PhryData fill:#e8f4f8
```

**Supported Versions**

| Version | Minor Version | Description |
|---------|---------------|-------------|
| 6 | 1 or 2 | CS brush format |
| 7 | 1 or 2 | CS2+ brush format |
| 9 | 1 or 2 | CC brush format |
| 10 | 1 or 2 | CC 2018+ brush format |

Sources: [src/abr.ts:516-528](), [src/abr.ts:529-773]()

## Data Model

### Core Interfaces

The top-level `Abr` interface contains all data parsed from an ABR file:

```typescript
interface Abr {
    brushes: Brush[];
    samples: SampleInfo[];
    patterns: PatternInfo[];
}
```

**SampleInfo** represents rasterized brush tip data:
- `id`: UUID string identifying the sample
- `bounds`: Rectangle defining sample position and dimensions
- `alpha`: Uint8Array containing 8-bit alpha channel data

**PatternInfo** represents texture pattern data (same structure used in PSD files).

Sources: [src/abr.ts:5-9](), [src/abr.ts:11-15]()

### Brush Structure

```mermaid
graph TB
    subgraph "Brush Interface"
        Brush["Brush"]
        Brush --> Name["name: string"]
        Brush --> Shape["shape: BrushShape"]
        Brush --> Spacing["spacing: number"]
        Brush --> Flags["noise: boolean<br/>wetEdges: boolean<br/>useBrushSize: boolean"]
        
        Brush --> OptProps["Optional Properties"]
        OptProps --> ShapeDyn["shapeDynamics"]
        OptProps --> Scatter["scatter"]
        OptProps --> Texture["texture"]
        OptProps --> DualBrush["dualBrush"]
        OptProps --> ColorDyn["colorDynamics"]
        OptProps --> Transfer["transfer"]
        OptProps --> BrushPose["brushPose"]
        OptProps --> ToolOpts["toolOptions"]
    end
    
    subgraph "Shape Types"
        Shape --> CompShape["ComputedBrushShape<br/>type: 'computed'"]
        Shape --> SampShape["SampledBrushShape<br/>type: 'sampled'"]
        Shape --> TipsShape["TipsBrushShape<br/>type: 'tips'"]
        Shape --> DynShape["DynamicBrushShape<br/>type: 'dynamic'"]
    end
    
    subgraph "Dynamics System"
        ShapeDyn --> SizeDyn["sizeDynamics: BrushDynamics"]
        ShapeDyn --> AngleDyn["angleDynamics: BrushDynamics"]
        ShapeDyn --> RoundDyn["roundnessDynamics: BrushDynamics"]
        
        SizeDyn --> DynStruct["BrushDynamics<br/>control: string<br/>steps: number<br/>jitter: number<br/>minimum: number"]
    end
```

Sources: [src/abr.ts:100-208](), [src/abr.ts:17-23](), [src/abr.ts:34-98]()

## Reading ABR Files

### readAbr Function

The `readAbr` function is the main entry point for parsing ABR files:

```typescript
readAbr(buffer: ArrayBufferView, options?: {
    logMissingFeatures?: boolean;
}): Abr
```

**Parameters**:
- `buffer`: ArrayBuffer view containing the ABR file data
- `options.logMissingFeatures`: When true, logs warnings for unhandled sections

**Returns**: `Abr` object containing brushes, samples, and patterns

**Process Flow**:

```mermaid
graph TB
    Start["readAbr(buffer, options)"]
    Start --> CreateReader["createReader<br/>Initialize binary reader"]
    CreateReader --> ReadVer["readInt16<br/>Read version"]
    ReadVer --> CheckVer{Version<br/>6/7/9/10?}
    
    CheckVer -->|No| ThrowErr["throw Error<br/>'Unsupported ABR version'"]
    CheckVer -->|Yes| ReadMinor["readInt16<br/>Read minorVersion"]
    
    ReadMinor --> Loop{More chunks?}
    Loop -->|Yes| Check8BIM["checkSignature(reader, '8BIM')"]
    Check8BIM --> ReadType["readSignature(reader)<br/>Get chunk type"]
    ReadType --> ReadSize["readUint32(reader)<br/>Get chunk size"]
    
    ReadSize --> Switch{Chunk Type}
    
    Switch -->|samp| ParseSamp["Parse Sample Section<br/>readPascalString<br/>readInt32 (bounds)<br/>readDataRLE or readBytes"]
    Switch -->|desc| ParseDesc["Parse Descriptor Section<br/>readVersionAndDescriptor<br/>parseBrushShape<br/>parseDynamics"]
    Switch -->|patt| ParsePatt["Parse Pattern Section<br/>readPattern (loop)"]
    Switch -->|phry| ParsePhry["Parse Hierarchy Section<br/>readVersionAndDescriptor"]
    
    ParseSamp --> AddSample["samples.push(...)"]
    ParseDesc --> AddBrush["brushes.push(...)"]
    ParsePatt --> AddPattern["patterns.push(...)"]
    ParsePhry --> SkipPhry["Skip (optional)"]
    
    AddSample --> Align["Align to 4-byte boundary"]
    AddBrush --> Align
    AddPattern --> Align
    SkipPhry --> Align
    
    Align --> Loop
    
    Loop -->|No| Return["return { brushes, samples, patterns }"]
```

Sources: [src/abr.ts:516-776](), [src/abr.ts:529-773]()

### Sample Section Parsing

The 'samp' section contains rasterized brush tip images stored with RLE or raw compression:

**Structure**:
1. Brush length (UInt32) - padded to 4-byte alignment
2. ID string (Pascal string)
3. Skip bytes: 10 bytes (v1) or 264 bytes (v2)
4. Bounds: y, x, h, w (4 × Int32)
5. Bit depth (Int16): 8 or 16
6. Compression (UInt8): 0 = raw, 1 = RLE
7. Alpha data

Sources: [src/abr.ts:536-583]()

### Descriptor Section Parsing

The 'desc' section contains brush definitions encoded as Photoshop descriptors:

```mermaid
graph TB
    DescSect["'desc' Section"]
    DescSect --> ReadDesc["readVersionAndDescriptor<br/>Parse descriptor structure"]
    ReadDesc --> DescStruct["DescDescriptor<br/>Brsh: array"]
    
    DescStruct --> LoopBrush["For each brush in Brsh[]"]
    LoopBrush --> ParseShape["parseBrushShape(brush.Brsh)<br/>Determine shape type"]
    
    ParseShape --> ShapeType{_classID?}
    ShapeType -->|computedBrush| CompParse["Parse computed brush<br/>Dmtr, Hrdn, Angl, Rndn"]
    ShapeType -->|sampledBrush| SampParse["Parse sampled brush<br/>Dmtr, Angl, Rndn, sampledData"]
    ShapeType -->|dBrush| DynParse["Parse dynamic brush<br/>Shp, Dmtr, Dnst, Lngt"]
    ShapeType -->|dTips| TipsParse["Parse tips brush<br/>dtipsType, dtipsHardness"]
    
    CompParse --> ParseDyn["Parse dynamics<br/>parseDynamics(szVr, angleDynamics, etc)"]
    SampParse --> ParseDyn
    DynParse --> ParseDyn
    TipsParse --> ParseDyn
    
    ParseDyn --> ParseOpt["Parse optional properties<br/>useScatter → scatter<br/>useTexture → texture<br/>dualBrush.useDualBrush → dualBrush"]
    ParseOpt --> CreateBrush["Create Brush object<br/>brushes.push(b)"]
```

Sources: [src/abr.ts:585-733](), [src/abr.ts:423-500](), [src/abr.ts:414-421]()

## Brush Shape Types

### Type Hierarchy

The library supports four distinct brush shape types, each with specific properties:

| Type | Interface | Description | Key Properties |
|------|-----------|-------------|----------------|
| `'computed'` | `ComputedBrushShape` | Round/soft brushes generated algorithmically | `hardness`, `roundness` |
| `'sampled'` | `SampledBrushShape` | Custom raster brush tips | `sampledData` (ID reference) |
| `'dynamic'` | `DynamicBrushShape` | Bristle brushes with physics simulation | `density`, `length`, `clumping`, `thickness`, `stiffness` |
| `'tips'` | `TipsBrushShape` | Erodible and airbrush tips | `tipsType`, `tipsHardness`, `tipsErodibleTipHeightMap` |

Sources: [src/abr.ts:34-98]()

### ComputedBrushShape

Generated programmatically with adjustable hardness and roundness:

```typescript
interface ComputedBrushShape {
    type: 'computed';
    size: number;           // Diameter in pixels
    angle: number;          // Rotation angle in degrees
    roundness: number;      // 0-1 (circle to ellipse)
    hardness: number;       // 0-1 (soft to hard edge)
    spacingOn: boolean;     // Enable spacing control
    spacing: number;        // Spacing as percentage
    flipX: boolean;
    flipY: boolean;
}
```

Parsed from descriptor class `'computedBrush'` with fields:
- `Dmtr`: Diameter (UntF units)
- `Hrdn`: Hardness (UntF percent)
- `Angl`: Angle (UntF angle)
- `Rndn`: Roundness (UntF percent)

Sources: [src/abr.ts:36-46](), [src/abr.ts:228-238](), [src/abr.ts:425-437]()

### SampledBrushShape

References rasterized image data from the 'samp' section:

```typescript
interface SampledBrushShape {
    type: 'sampled';
    name: string;           // Display name
    size: number;           // Scale factor
    angle: number;
    roundness: number;
    spacingOn: boolean;
    spacing: number;
    flipX: boolean;
    flipY: boolean;
    sampledData: string;    // UUID matching SampleInfo.id
}
```

The `sampledData` field contains a UUID that references a `SampleInfo` entry in the `samples` array. The actual alpha channel image data is stored separately in the 'samp' section.

Sources: [src/abr.ts:48-59](), [src/abr.ts:241-253](), [src/abr.ts:438-451]()

### DynamicBrushShape (Bristle Brushes)

Simulates natural bristle brushes with physics properties:

```typescript
interface DynamicBrushShape {
    type: 'dynamic';
    size: number;
    angle: number;
    shape: DynamicBrushShapeShape;  // 10 predefined shapes
    density: number;        // Bristle density
    length: number;         // Bristle length
    clumping: number;       // How bristles clump together
    thickness: number;      // Individual bristle thickness
    stiffness: number;      // Bristle stiffness
    physics: boolean;       // Enable physics simulation
    spacing: number;
    spacingOn: boolean;
    flipX: boolean;
    flipY: boolean;
}
```

**Available shapes**: 'round point', 'round blunt', 'round curve', 'round angle', 'round fan', 'flat point', 'flat blunt', 'flat curve', 'flat angle', 'flat fan'

Sources: [src/abr.ts:83-98](), [src/abr.ts:26-28](), [src/abr.ts:278-294](), [src/abr.ts:452-468]()

### TipsBrushShape (Erodible Brushes)

Specialized brushes with erosion and airbrush capabilities:

```typescript
interface TipsBrushShape {
    type: 'tips';
    angle: number;
    size: number;
    shape: DynamicBrushShapeShape;
    physics: boolean;
    spacing: number;
    spacingOn: boolean;
    flipX: boolean;
    flipY: boolean;
    
    // Tips-specific properties
    tipsType: TipsBrushShapeShape;      // 6 types
    tipsLengthRatio: number;
    tipsHardness: number;
    tipsGridSize?: number;              // For erodible tips
    tipsErodibleTipHeightMap?: number[]; // Height map data
    
    // Airbrush properties
    tipsAirbrushCutoffAngle: number;
    tipsAirbrushGranularity: number;
    tipsAirbrushStreakiness: number;
    tipsAirbrushSplatSize: number;
    tipsAirbrushSplatCount: number;
}
```

**Tips types**: 'erodible point', 'erodible flat', 'erodible round', 'erodible square', 'erodible triangle', 'custom'

The `tipsErodibleTipHeightMap` contains height values for custom erosion patterns.

Sources: [src/abr.ts:61-81](), [src/abr.ts:30-32](), [src/abr.ts:255-276](), [src/abr.ts:469-495](), [src/abr.ts:502-514]()

## Brush Dynamics

Brush dynamics control how brush properties vary during stroke application, responding to pen pressure, tilt, rotation, or other inputs.

### BrushDynamics Interface

```typescript
interface BrushDynamics {
    control: 'off' | 'fade' | 'pen pressure' | 'pen tilt' | 
             'stylus wheel' | 'initial direction' | 'direction' | 
             'initial rotation' | 'rotation';
    steps: number;      // Number of steps for 'fade' control
    jitter: number;     // Random variation (0-1)
    minimum: number;    // Minimum value (0-1)
}
```

Parsed from descriptor `DynamicsDescriptor`:
- `bVTy`: Control type index (0-8)
- `fStp`: Fade steps
- `jitter`: Jitter percentage (UntF)
- `'Mnm '`: Minimum percentage (UntF)

Sources: [src/abr.ts:17-23](), [src/abr.ts:24-24](), [src/abr.ts:219-224](), [src/abr.ts:414-421]()

### Dynamics Applications

Dynamics can be applied to multiple brush properties:

**Shape Dynamics** (`shapeDynamics`):
- `sizeDynamics`: Varies brush size
- `angleDynamics`: Varies rotation angle
- `roundnessDynamics`: Varies roundness
- Additional controls: `minimumDiameter`, `minimumRoundness`, `tiltScale`, `brushProjection`

**Scatter** (`scatter`):
- `scatterDynamics`: Varies brush position perpendicular to stroke
- `countDynamics`: Varies number of marks per spacing interval
- Controls: `bothAxes`, `count`

**Transfer** (`transfer`):
- `flowDynamics`: Varies paint flow
- `opacityDynamics`: Varies opacity
- `wetnessDynamics`: Varies wetness (mixer brush)
- `mixDynamics`: Varies mix ratio (mixer brush)

Sources: [src/abr.ts:103-113](), [src/abr.ts:114-119](), [src/abr.ts:152-157](), [src/abr.ts:606-618](), [src/abr.ts:620-627](), [src/abr.ts:671-678]()

## Additional Brush Properties

### Texture

Applies pattern overlays to brush strokes:

```typescript
interface Brush {
    texture?: {
        id: string;                 // Pattern UUID
        name: string;               // Pattern name
        invert: boolean;
        scale: number;              // Scale factor
        brightness: number;         // Adjustment (-128 to 128)
        contrast: number;           // Adjustment (-128 to 128)
        blendMode: BlendMode;       // How texture blends
        depth: number;              // Effect strength (0-1)
        depthMinimum: number;       // Minimum depth (0-1)
        depthDynamics: BrushDynamics;
        textureEachTip: boolean;    // Apply per-tip vs per-stroke
    };
}
```

The `id` field references a `PatternInfo` entry in the `patterns` array.

Sources: [src/abr.ts:120-132](), [src/abr.ts:629-643]()

### Dual Brush

Combines two brush shapes using blend modes:

```typescript
interface Brush {
    dualBrush?: {
        flip: boolean;
        shape: BrushShape;          // Secondary brush shape
        blendMode: BlendMode;
        useScatter: boolean;
        spacing: number;
        count: number;
        bothAxes: boolean;
        countDynamics: BrushDynamics;
        scatterDynamics: BrushDynamics;
    };
}
```

Sources: [src/abr.ts:133-143](), [src/abr.ts:645-658]()

### Color Dynamics

Varies foreground/background color mixing and HSB adjustments:

```typescript
interface Brush {
    colorDynamics?: {
        foregroundBackground: BrushDynamics;  // FG/BG jitter
        hue: number;                          // Hue jitter (0-1)
        saturation: number;                   // Saturation jitter (0-1)
        brightness: number;                   // Brightness jitter (0-1)
        purity: number;                       // Purity adjustment (0-1)
        perTip: boolean;                      // Apply per-tip vs per-stroke
    };
}
```

Sources: [src/abr.ts:144-151](), [src/abr.ts:660-669]()

### Brush Pose

Overrides tablet input values:

```typescript
interface Brush {
    brushPose?: {
        overrideAngle: boolean;
        overrideTiltX: boolean;
        overrideTiltY: boolean;
        overridePressure: boolean;
        pressure: number;       // 0-1
        tiltX: number;          // Degrees
        tiltY: number;          // Degrees
        angle: number;          // Degrees
    };
}
```

When override flags are enabled, the specified values replace tablet input.

Sources: [src/abr.ts:158-167](), [src/abr.ts:680-691]()

### Tool Options

Configuration for Photoshop painting tools:

```typescript
interface Brush {
    toolOptions?: {
        type: 'brush' | 'mixer brush' | 'smudge brush';
        brushPreset: boolean;
        flow: number;                   // 0-100
        opacity: number;                // 0-100
        mode: BlendMode;
        
        // Smoothing
        smooth: number;
        smoothing: boolean;
        smoothingValue: number;
        smoothingRadiusMode: boolean;
        smoothingCatchup: boolean;
        smoothingCatchupAtEnd: boolean;
        smoothingZoomCompensation: boolean;
        pressureSmoothing: boolean;
        
        // Pressure overrides
        usePressureOverridesSize: boolean;
        usePressureOverridesOpacity: boolean;
        useLegacy: boolean;
        
        // Mixer brush specific
        wetness?: number;               // 0-100
        dryness?: number;               // 0-100
        mix?: number;                   // 0-100
        autoFill?: boolean;
        autoClean?: boolean;
        loadSolidColorOnly?: boolean;
        sampleAllLayers?: boolean;
        
        // Smudge brush specific
        smudgeFingerPainting?: boolean;
        smudgeSampleAllLayers?: boolean;
        strength?: number;              // 0-100
        
        // Dynamics
        flowDynamics?: BrushDynamics;
        opacityDynamics?: BrushDynamics;
        sizeDynamics?: BrushDynamics;
    };
}
```

Tool type mapping from descriptor `_classID`:
- `'_'` → `'brush'`
- `'MixB'` → `'mixer brush'`
- `'SmTl'` → `'smudge brush'`

Sources: [src/abr.ts:177-208](), [src/abr.ts:370-402](), [src/abr.ts:406-412](), [src/abr.ts:694-729]()

## Patterns in ABR Files

The 'patt' section contains pattern images that can be referenced by texture settings. Patterns are parsed using the same `readPattern` function used for PSD image resources:

```typescript
interface PatternInfo {
    id: string;             // UUID
    name: string;           // Pattern name
    x: number;              // Virtual canvas X
    y: number;              // Virtual canvas Y
    bounds: {
        x: number;
        y: number;
        w: number;
        h: number;
    };
    // ... additional image data fields
}
```

Each pattern is identified by a UUID stored in the `id` field, which is referenced by brush texture settings.

Sources: [src/abr.ts:735-741]()

## Descriptor Parsing

ABR brush definitions use Photoshop's descriptor serialization format. The library leverages the shared descriptor system documented in [Descriptor System](#7).

Key descriptor types used in ABR files:

**BrushShapeDescriptor** variants:
- `'computedBrush'`: Standard computed brushes
- `'sampledBrush'`: Custom sampled brushes
- `'dBrush'`: Dynamic bristle brushes
- `'dTips'`: Tips/erodible brushes

**Helper parsing functions**:
- `parseUnitsToNumber`: Converts descriptor UntF values to numeric pixels
- `parseAngle`: Converts descriptor angle values to degrees
- `parsePercent`: Converts descriptor percentages to 0-1 range
- `parseDynamics`: Converts descriptor dynamics to `BrushDynamics` objects
- `parseBrushShape`: Converts shape descriptors to `BrushShape` objects
- `BlnM.decode`: Converts blend mode descriptor values to `BlendMode` enum

Sources: [src/abr.ts:226-294](), [src/abr.ts:296-404](), [src/abr.ts:414-421](), [src/abr.ts:423-500](), [src/descriptor.ts:1-20]()

## Usage Example

```typescript
import { readAbr } from 'ag-psd';
import * as fs from 'fs';

// Load ABR file
const buffer = fs.readFileSync('brushes.abr');
const abr = readAbr(buffer, { logMissingFeatures: false });

console.log(`Found ${abr.brushes.length} brushes`);
console.log(`Found ${abr.samples.length} sample images`);
console.log(`Found ${abr.patterns.length} patterns`);

// Examine first brush
const brush = abr.brushes[0];
console.log(`Brush: ${brush.name}`);
console.log(`Shape type: ${brush.shape.type}`);

if (brush.shape.type === 'sampled') {
    // Find corresponding sample data
    const sample = abr.samples.find(s => s.id === brush.shape.sampledData);
    if (sample) {
        console.log(`Sample dimensions: ${sample.bounds.w}x${sample.bounds.h}`);
        // Access alpha channel: sample.alpha
    }
}

if (brush.texture) {
    // Find corresponding pattern
    const pattern = abr.patterns.find(p => p.id === brush.texture!.id);
    if (pattern) {
        console.log(`Texture: ${pattern.name}`);
    }
}

// Check for dynamics
if (brush.shapeDynamics) {
    console.log(`Size control: ${brush.shapeDynamics.sizeDynamics.control}`);
}

if (brush.toolOptions) {
    console.log(`Tool: ${brush.toolOptions.type}`);
    console.log(`Opacity: ${brush.toolOptions.opacity}%`);
}
```

Sources: [src/abr.ts:516-776]()

## Limitations

Current ABR support has the following limitations:

1. **Read-only**: The library cannot write/create ABR files, only parse them
2. **Version support**: Only versions 6, 7, 9, and 10 are supported; versions 1 and 2 throw an error
3. **16-bit RLE**: 16-bit RLE compressed samples are not implemented (will throw error)
4. **Hierarchy section**: The 'phry' (hierarchy) section is parsed but not fully interpreted - brush organization data is not exposed in the API
5. **Sample reconstruction**: While sample alpha data is accessible, the library doesn't provide utilities to reconstruct the brush tip as a visible image

Sources: [src/abr.ts:523-524](), [src/abr.ts:571-573](), [src/abr.ts:742-760]()

---

# Page: Browser and Environment Support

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

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/test/common.ts](src/test/common.ts)
- [src/test/psdReader.spec.ts](src/test/psdReader.spec.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)
- [test/read-write/effects/expected.psd](test/read-write/effects/expected.psd)
- [test/read-write/float-color/expected.psd](test/read-write/float-color/expected.psd)
- [test/read-write/gradient-mode/expected.psd](test/read-write/gradient-mode/expected.psd)
- [test/read-write/strokes/expected.psd](test/read-write/strokes/expected.psd)
- [test/write/effects/expected.psd](test/write/effects/expected.psd)

</details>



The ag-psd library uses a comprehensive file-based testing infrastructure to validate PSD reading, writing, and round-trip fidelity. Tests verify structural accuracy through JSON comparison and visual fidelity through pixel-level canvas comparison.

The test suite validates compatibility across Photoshop versions CS6 through 24.1 and ensures that files can be read, modified, and written back without data loss.

## Test Organization

### Directory Structure

```mermaid
graph TB
    subgraph "Test Code"
        TestDir["src/test/"]
        PsdReaderSpec["psdReader.spec.ts<br/>Reading validation"]
        PsdWriterSpec["psdWriter.spec.ts<br/>Writing validation"]
        CommonUtils["common.ts<br/>Test utilities"]
    end
    
    subgraph "Test Data: test/"
        ReadTests["read/<br/>Feature-specific tests"]
        ReadWriteTests["read-write/<br/>Round-trip tests"]
        WriteTests["write/<br/>Generation tests"]
        AbrTests["abr-read/<br/>Brush file tests"]
    end
    
    subgraph "Test Case Structure"
        SrcFile["src.psd / src.psb<br/>Input file"]
        DataJson["data.json<br/>Expected structure"]
        ExpectedPng["*.png<br/>Expected images"]
        ExpectedPsd["expected.psd<br/>Expected binary"]
    end
    
    subgraph "Test Outputs: results/"
        ResultsRead["read/<br/>Generated data.json & PNG"]
        ResultsWrite["read-write/<br/>Generated PSD"]
        ResultsFailures["failures/<br/>Failed image diffs"]
    end
    
    TestDir --> PsdReaderSpec
    TestDir --> PsdWriterSpec
    TestDir --> CommonUtils
    
    ReadTests --> SrcFile
    ReadTests --> DataJson
    ReadTests --> ExpectedPng
    
    ReadWriteTests --> SrcFile
    ReadWriteTests --> ExpectedPsd
    
    PsdReaderSpec --> ReadTests
    PsdReaderSpec --> ReadWriteTests
    PsdWriterSpec --> WriteTests
    
    PsdReaderSpec --> ResultsRead
    PsdWriterSpec --> ResultsWrite
    PsdReaderSpec --> ResultsFailures
```

The test suite is organized into three main categories stored in `test/`:

| Directory | Purpose | Test Files |
|-----------|---------|------------|
| `test/read/` | Feature validation for PSD reading | `psdReader.spec.ts` |
| `test/read-write/` | Round-trip fidelity testing | `psdReader.spec.ts` |
| `test/write/` | PSD generation from scratch | `psdWriter.spec.ts` |
| `test/abr-read/` | Adobe Brush file parsing | Not shown |

Sources: [src/test/psdReader.spec.ts:10-13](), [src/test/psdWriter.spec.ts:10-12](), [src/test/common.ts:1-10]()

### Test Framework

The library uses Mocha as the test runner with Chai for assertions. The `node-canvas` library provides platform-independent canvas implementation for Node.js environments.

```mermaid
graph LR
    subgraph "Test Execution"
        Mocha["Mocha Test Runner"]
        ChaiAssert["Chai expect()"]
        SourceMaps["source-map-support"]
    end
    
    subgraph "Test Utilities: common.ts"
        ReadPsdFromFile["readPsdFromFile()"]
        CompareCanvases["compareCanvases()"]
        CompareBuffers["compareBuffers()"]
        ImportPSD["importPSD()"]
        LoadImages["loadImagesFromDirectory()"]
    end
    
    subgraph "Canvas Support"
        NodeCanvas["node-canvas library"]
        InitCanvas["initializeCanvas"]
        CreateCanvas["createCanvas()"]
    end
    
    Mocha --> ChaiAssert
    Mocha --> SourceMaps
    
    ChaiAssert --> ReadPsdFromFile
    ChaiAssert --> CompareCanvases
    ChaiAssert --> CompareBuffers
    
    ReadPsdFromFile --> NodeCanvas
    CompareCanvases --> CreateCanvas
    InitCanvas --> NodeCanvas
```

Sources: [src/test/common.ts:1-16](), [src/test/psdReader.spec.ts:1-8]()

## Reading Tests

### Test Case Structure

Each test case in `test/read/` follows a standard structure:

```
test/read/feature-name/
  ├── src.psd          # Input PSD file
  ├── data.json        # Expected Psd object structure
  ├── canvas.png       # Expected composite image
  ├── layer-0.png      # Expected layer 0 image
  ├── layer-1.png      # Expected layer 1 image
  └── layer-0-mask.png # Expected layer 0 mask (if present)
```

### Test Execution Flow

Test Execution Flow for Reading Tests

```mermaid
graph TB
    subgraph "Discovery: psdReader.spec.ts"
        ScanDirs["fs.readdirSync(readFilesPath)"]
        FilterTests["filter(f => !/pattern|cmyk/.test(f))"]
        IterateTests["forEach(f => it('reads PSD file'))"]
    end
    
    subgraph "Load Test Data"
        ReadPSD["readPsdFromFile(src.psd)"]
        LoadExpected["importPSD(basePath)<br/>Parse data.json"]
        LoadImages["loadImagesFromDirectory()<br/>Load *.png files"]
    end
    
    subgraph "Extract Actual Data"
        PushCanvases["pushLayerCanvases(psd.children)"]
        SaveCanvasArray["compare[] = [{canvas, name}]"]
        SaveFiles["compareFiles[] = [{data, name}]"]
    end
    
    subgraph "Validation"
        CompareJSON["expect(psd).eql(expected)"]
        CompareImages["compareCanvases(expected, actual)"]
        CompareFileData["compareTwoFiles(expected, actual)"]
    end
    
    subgraph "Results Output"
        WriteJSON["fs.writeFileSync(results/data.json)"]
        WritePNG["saveCanvas(results/layer-N.png)"]
        WriteFailures["saveCanvas(results/failures/)"]
    end
    
    ScanDirs --> FilterTests
    FilterTests --> IterateTests
    IterateTests --> ReadPSD
    
    ReadPSD --> LoadExpected
    ReadPSD --> LoadImages
    ReadPSD --> PushCanvases
    
    PushCanvases --> SaveCanvasArray
    PushCanvases --> SaveFiles
    
    SaveCanvasArray --> CompareJSON
    SaveCanvasArray --> CompareImages
    SaveFiles --> CompareFileData
    
    CompareJSON --> WriteJSON
    CompareImages --> WritePNG
    CompareImages --> WriteFailures
```

Sources: [src/test/psdReader.spec.ts:83-231](), [src/test/common.ts:57-74]()

### Validation Methods

Test Validation Methods

```mermaid
graph LR
    subgraph "Structural Validation"
        ClearCanvas["psd.canvas = undefined"]
        ClearImageData["delete psd.imageData"]
        ClearMetadata["delete psd.imageResources.xmpMetadata"]
        ChaiExpect["expect(psd).eql(expected)"]
    end
    
    subgraph "Visual Validation: compareCanvases()"
        SizeCheck["width/height match"]
        GetImageData["getImageData(0,0,w,h)"]
        PixelLoop["for(i=0; i<length; i++)"]
        ComparePixel["expectedData[i] !== actualData[i]"]
        SaveFailure["fs.writeFileSync(failures/)"]
    end
    
    subgraph "Binary Validation: compareBuffers()"
        LengthCheck["actual.length === expected.length"]
        ByteLoop["for(i=start; i<length; i++)"]
        CompareByte["expected[i] !== actual[i+offset]"]
        ThrowError["throw Error(Buffers differ)"]
    end
    
    ClearCanvas --> ClearImageData
    ClearImageData --> ClearMetadata
    ClearMetadata --> ChaiExpect
    
    SizeCheck --> GetImageData
    GetImageData --> PixelLoop
    PixelLoop --> ComparePixel
    ComparePixel --> SaveFailure
    
    LengthCheck --> ByteLoop
    ByteLoop --> CompareByte
    CompareByte --> ThrowError
```

Sources: [src/test/psdReader.spec.ts:98-227](), [src/test/common.ts:136-188]()

### Read Test Options

The test suite validates various reading options:

| Option | Purpose | Test File |
|--------|---------|-----------|
| `skipCompositeImageData` | Skip reading composite image | `layers/src.psd` |
| `skipLayerImageData` | Skip reading layer images | `layers/src.psd` |
| `throwForMissingFeatures` | Throw on unimplemented features | All tests |
| `logMissingFeatures` | Log unimplemented features | All tests |
| `useImageData` | Use ImageData instead of Canvas | Round-trip tests |

Sources: [src/test/psdReader.spec.ts:14-19](), [src/test/psdReader.spec.ts:28-36]()

## Round-Trip Tests

Round-trip tests validate that a PSD file can be read and written back with perfect binary fidelity. These tests are critical for ensuring no data loss during file manipulation.

### Round-Trip Test Structure

```
test/read-write/feature-name/
  ├── src.psd          # Input PSD file
  └── expected.psd     # Expected binary output after write
```

### Round-Trip Flow

Round-Trip Validation Flow

```mermaid
graph TB
    subgraph "Test Discovery"
        ScanRW["fs.readdirSync(readWriteFilesPath)"]
        IterateRW["forEach(f => it('reads-writes PSD'))"]
    end
    
    subgraph "Read Phase"
        ReadSource["readPsdFromFile(src.psd)"]
        ParseOptions["useImageData: true<br/>useRawThumbnail: true"]
    end
    
    subgraph "Write Phase"
        WriteBuffer["writePsdBuffer(psd, opts)"]
        WriteOpts["logMissingFeatures: true<br/>psb: ext === 'psb'"]
        SaveToResults["fs.writeFileSync(results/expected.psd)"]
    end
    
    subgraph "Binary Comparison: compareBuffers()"
        LoadExpected["fs.readFileSync(expected.psd)"]
        ByteCompare["for(i=0; i<length; i++)<br/>expected[i] !== actual[i]"]
        ThrowOnDiff["throw Error(offset 0xNN)"]
    end
    
    ScanRW --> IterateRW
    IterateRW --> ReadSource
    ReadSource --> ParseOptions
    ParseOptions --> WriteBuffer
    
    WriteBuffer --> WriteOpts
    WriteOpts --> SaveToResults
    SaveToResults --> LoadExpected
    
    LoadExpected --> ByteCompare
    ByteCompare --> ThrowOnDiff
```

Sources: [src/test/psdReader.spec.ts:234-262]()

### Round-Trip Options

The round-trip tests use specific options to ensure complete data preservation:

| Option | Value | Purpose |
|--------|-------|---------|
| `useImageData` | `true` | Preserve raw pixel data format |
| `useRawThumbnail` | `true` | Preserve compressed thumbnail data |
| `throwForMissingFeatures` | `true` | Fail if unimplemented features found |
| `logMissingFeatures` | `true` | Log any missing feature handlers |
| `psb` | `ext === 'psb'` | Write PSB format for large documents |

Sources: [src/test/psdReader.spec.ts:238-249]()

## Writing Tests

### Write Test Structure

Writing tests validate PSD generation from JSON data structures and canvas images:

```
test/write/feature-name/
  ├── data.json        # Psd object structure to write
  ├── canvas.png       # Composite image data
  ├── layer-0.png      # Layer image data
  └── expected.psd     # Expected binary output
```

### Write Test Flow

Write Test Validation Flow

```mermaid
graph TB
    subgraph "Load Test Data: psdWriter.spec.ts"
        LoadJSON["JSON.parse(data.json)"]
        LoadCanvas["loadCanvasFromFile(canvas.png)"]
        LoadLayers["loadCanvasFromFile(layer-N.png)"]
        LoadMasks["loadCanvasFromFile(layer-N-mask.png)"]
    end
    
    subgraph "Construct Psd Object"
        BuildPsd["psd: Psd = {...}"]
        AttachCanvas["psd.canvas = canvas"]
        AttachChildren["psd.children[i].canvas = layer"]
        AttachMasks["psd.children[i].mask.canvas = mask"]
    end
    
    subgraph "Write Phase"
        CreateWriter["createWriter()"]
        WritePsd["writePsd(writer, psd, opts)"]
        GetBuffer["getWriterBuffer(writer)"]
    end
    
    subgraph "Validation"
        LoadExpected["fs.readFileSync(expected.psd)"]
        CompareBuffers["compareBuffers(buffer, expected)"]
        SaveResult["fs.writeFileSync(results/expected.psd)"]
    end
    
    LoadJSON --> BuildPsd
    LoadCanvas --> AttachCanvas
    LoadLayers --> AttachChildren
    LoadMasks --> AttachMasks
    
    BuildPsd --> CreateWriter
    AttachCanvas --> WritePsd
    AttachChildren --> WritePsd
    AttachMasks --> WritePsd
    
    WritePsd --> GetBuffer
    GetBuffer --> LoadExpected
    LoadExpected --> CompareBuffers
    CompareBuffers --> SaveResult
```

Sources: [src/test/psdWriter.spec.ts:30-454]()

### Layer Bounds Handling Tests

The writer tests extensively validate layer positioning and bounds calculation:

| Test Scenario | Input | Expected Behavior |
|---------------|-------|-------------------|
| Undefined bounds | No `left`/`top`/`right`/`bottom` | Align to 0,0 |
| Larger than document | Canvas > document size | Use full canvas size |
| Smaller than document | Canvas < document size | Align to top-left |
| With trim option | `trimImageData: true` | Trim transparent pixels |
| With left/top offsets | `left`, `top` specified | Position at offset |

Sources: [src/test/psdWriter.spec.ts:107-340]()

## Test Utilities

### Core Utility Functions

Core Test Utilities from common.ts

```mermaid
graph TB
    subgraph "File Loading: common.ts"
        ReadPsdFromFile["readPsdFromFile(fileName, opts)<br/>→ Psd"]
        ImportPSD["importPSD(dirName)<br/>Parse data.json → Psd"]
        LoadImages["loadImagesFromDirectory(dirName)<br/>→ ImageMap"]
    end
    
    subgraph "Canvas Operations"
        LoadCanvasFromFile["loadCanvasFromFile(path)<br/>→ Canvas"]
        SaveCanvas["saveCanvas(fileName, canvas)<br/>→ void"]
        CreateCanvas["createCanvas(width, height)<br/>from node-canvas"]
    end
    
    subgraph "Comparison Functions"
        CompareCanvases["compareCanvases(expected, actual, name)<br/>Pixel-level validation"]
        CompareBuffers["compareBuffers(actual, expected, test)<br/>Byte-level validation"]
        CompareTwoFiles["compareTwoFiles(expectedPath, actual, name)<br/>File comparison"]
    end
    
    subgraph "Buffer Utilities"
        CreateReaderFromBuffer["createReaderFromBuffer(buffer)<br/>→ PsdReader"]
        ToArrayBuffer["toArrayBuffer(buffer)<br/>Buffer → ArrayBuffer"]
        ExpectBuffersEqual["expectBuffersEqual(actual, expected, name)"]
    end
    
    ReadPsdFromFile --> CreateReaderFromBuffer
    LoadImages --> LoadCanvasFromFile
    LoadCanvasFromFile --> CreateCanvas
    
    CompareCanvases --> SaveCanvas
    CompareBuffers --> ExpectBuffersEqual
    CompareTwoFiles --> CompareBuffers
```

Sources: [src/test/common.ts:1-200]()

### Function Reference

| Function | Location | Purpose |
|----------|----------|---------|
| `readPsdFromFile(fileName, options?)` | [src/test/common.ts:80-84]() | Load PSD file and parse to `Psd` object |
| `importPSD(dirName)` | [src/test/common.ts:57-64]() | Load expected `data.json` structure |
| `loadImagesFromDirectory(dirName)` | [src/test/common.ts:66-74]() | Load all PNG files as canvases |
| `compareCanvases(expected, actual, name)` | [src/test/common.ts:136-170]() | Pixel-by-pixel canvas comparison |
| `compareBuffers(actual, expected, test, start?, offset?)` | [src/test/common.ts:172-188]() | Byte-by-byte buffer comparison |
| `saveCanvas(fileName, canvas)` | [src/test/common.ts:107-111]() | Save canvas as PNG file |
| `createReaderFromBuffer(buffer)` | [src/test/common.ts:76-78]() | Create `PsdReader` from Node Buffer |

### Comparison Logic

The comparison functions provide detailed error reporting:

**`compareCanvases()` behavior:**
- Validates canvas dimensions match
- Compares pixel data using `getImageData()`
- Saves failing images to `results/failures/` directory
- Reports exact pixel index and values on mismatch

**`compareBuffers()` behavior:**
- Validates buffer lengths match
- Compares byte-by-byte with optional offset
- Reports hex offset and values on mismatch
- Supports partial buffer comparison with `start` parameter

Sources: [src/test/common.ts:136-188]()

## Running Tests

### Test Execution

Standard Mocha test commands:

```bash
# Run all tests
npm test

# Run specific test file
npm test -- src/test/psdReader.spec.ts

# Run tests matching pattern
npm test -- --grep "reads PSD file"

# Run tests with debug output
npm test -- --grep "specific-feature"
```

### Test Configuration

Key test options configured in `psdReader.spec.ts`:

| Option | Value | Purpose |
|--------|-------|---------|
| `throwForMissingFeatures` | `true` | Fail on unimplemented handlers |
| `logMissingFeatures` | `true` | Log missing feature warnings |
| `strict` | `false` | Allow minor deviations |
| `debug` | `true` | Enable debug logging |

Sources: [src/test/psdReader.spec.ts:14-19]()

### Debugging Failed Tests

When tests fail, the framework generates diagnostic outputs:

**Results Directory Structure:**
```
results/
  ├── read/
  │   └── feature-name/
  │       ├── data.json         # Actual parsed structure
  │       ├── canvas.png         # Actual composite image
  │       └── layer-*.png        # Actual layer images
  ├── read-write/
  │   └── feature-name/
  │       └── expected.psd       # Actual written binary
  └── failures/
      └── feature-name-*.png     # Failed canvas comparisons
```

**Failure Analysis:**
1. Check `results/failures/` for visual diffs
2. Compare `results/*/data.json` with expected structure
3. Use binary diff tools on `results/*/expected.psd` vs `test/*/expected.psd`
4. Enable `logMissingFeatures` to identify unsupported handlers

Sources: [src/test/psdReader.spec.ts:209-222]()

## Development Workflow

### File Organization

```mermaid
graph TB
    subgraph "Source Structure"
        SrcTest["src/test/"]
        PsdReaderSpec["psdReader.spec.ts"]
        CommonUtils["common.ts"]
    end
    
    subgraph "Test Data"
        TestDir["test/"]
        ReadDir["read/"]
        ReadWriteDir["read-write/"]
        ABRDir["abr-read/"]
    end
    
    subgraph "Output Structure"  
        ResultsDir["results/"]
        ReadResults["read/"]
        ReadWriteResults["read-write/"]
        Failures["failures/"]
    end
    
    subgraph "Excluded Files"
        NodeModules["node_modules/"]
        DistDir["dist/"]
        Coverage["coverage/"]
        VSCode[".vscode/"]
    end
    
    SrcTest --> PsdReaderSpec
    SrcTest --> CommonUtils
    
    TestDir --> ReadDir
    TestDir --> ReadWriteDir
    TestDir --> ABRDir
    
    ResultsDir --> ReadResults
    ResultsDir --> ReadWriteResults
    ResultsDir --> Failures
```

Sources: [.gitignore:1-17](), [.npmignore:1-18]()

### Test File Patterns

The test suite follows consistent naming patterns:

| Directory | Purpose | File Format | Content |
|-----------|---------|-------------|---------|
| `test/read/*/` | Reading validation | `src.psd`, `src.psb`, `data.json`, `*.png` | Input files and expected outputs |
| `test/read-write/*/` | Round-trip validation | `src.psd`, `expected.psd` | Input and expected binary output |
| `results/read/*/` | Test outputs | `data.json`, `*.png` | Generated test results |
| `results/failures/` | Failed comparisons | `*.png` | Images that failed validation |

### Debugging and Development Features

The test suite includes extensive debugging capabilities:

```mermaid
graph LR
    subgraph "Debug Options"
        ThrowMissing["throwForMissingFeatures"]
        LogMissing["logMissingFeatures"]
        LogDev["logDevFeatures"]
        StrictMode["strict: false"]
        DebugMode["debug: true"]
    end
    
    subgraph "Skip Options"
        SkipComposite["skipCompositeImageData"]
        SkipLayers["skipLayerImageData"]
        SkipThumbnail["skipThumbnail"]
        UseImageData["useImageData"]
        UseRawThumb["useRawThumbnail"]
    end
    
    subgraph "Output Control"
        InvalidateText["invalidateTextLayers"]
        TrimImageData["trimImageData"]
        GenerateThumb["generateThumbnail"]
        NoBackground["noBackground"]
    end
    
    ThrowMissing --> SkipComposite
    LogMissing --> SkipLayers
    LogDev --> SkipThumbnail
    
    UseImageData --> InvalidateText
    UseRawThumb --> TrimImageData
    InvalidateText --> GenerateThumb
```

Sources: [src/test/psdReader.spec.ts:14-19](), [src/test/psdReader.spec.ts:234-245]()

## Contributing Guidelines

### Running Tests

Standard test execution follows Mocha patterns:

```bash
# Run all tests
npm test

# Run specific test file
npm test -- --grep "reads PSD file"

# Run with debug output
npm test -- --grep "specific-test-name"
```

### Adding New Test Cases

To add new PSD test cases:

1. Create directory in `test/read/` or `test/read-write/`
2. Add `src.psd` or `src.psb` file
3. For read tests: Add `data.json` with expected structure and `*.png` reference images
4. For round-trip tests: Add `expected.psd` with expected binary output
5. Run tests to generate `results/` directory with actual outputs

### Special Test Considerations

| Test Type | Exclusions | Reason |
|-----------|------------|---------|
| Pattern Tests | `/pattern/` filter | Requires ZIP compression |
| CMYK Tests | `/cmyk/` filter | Cannot convert CMYK to RGB |
| Smart Object Tests | Special handling | Complex embedded data |
| Text Layer Tests | Font validation | System font dependencies |

Sources: [src/test/psdReader.spec.ts:81-83](), [src/test/psdReader.spec.ts:233]()

---

# Page: File Format Reference

# File Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/psdReader.ts](src/psdReader.ts)
- [src/psdWriter.ts](src/psdWriter.ts)

</details>



This document describes the binary structure and layout of Adobe Photoshop Document (PSD) files as processed by the ag-psd library. It covers the low-level file format details, binary encoding, and how different sections map to the codebase components.

For information about the JavaScript object structure returned by `readPsd()`, see [Data Structures](#4.3). For details about reading and writing PSD files, see [Reading PSD Files](#4.1) and [Writing PSD Files](#4.2).

## PSD File Structure Overview

PSD files follow a structured binary format with five main sections that are processed sequentially by the library's reading and writing systems.

```mermaid
graph TD
    PSDFile["PSD Binary File"] --> Header["File Header<br/>26 bytes"]
    Header --> ColorMode["Color Mode Data Section<br/>Variable length"]
    ColorMode --> Resources["Image Resources Section<br/>Variable length"] 
    Resources --> LayerInfo["Layer and Mask Information<br/>Variable length"]
    LayerInfo --> ImageData["Image Data Section<br/>Variable length"]
    
    Header --> PsdReader["PsdReader.readPsd()"]
    ColorMode --> PsdReader
    Resources --> ResourceHandlers["Image Resource Handlers"]
    LayerInfo --> InfoHandlers["Additional Info Handlers"]
    ImageData --> CanvasCreation["Canvas/ImageData Creation"]
    
    PsdReader --> PsdObject["Psd Object Structure"]
    ResourceHandlers --> PsdObject
    InfoHandlers --> PsdObject
    CanvasCreation --> PsdObject
```

Sources: [src/psd-reader.ts](), [src/psd-writer.ts](), [README_PSD.md:7-21]()

## File Header Structure

The PSD file header is exactly 26 bytes and contains essential file metadata. This header is processed first by the reader to determine how to parse the rest of the file.

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 4 | Signature | Always "8BPS" |
| 4 | 2 | Version | 1 for PSD, 2 for PSB |
| 6 | 6 | Reserved | Must be zero |
| 12 | 2 | Channels | Number of color channels (1-56) |
| 14 | 4 | Height | Image height in pixels |
| 18 | 4 | Width | Image width in pixels |
| 22 | 2 | Depth | Bits per channel (1, 8, 16, 32) |
| 24 | 2 | Color Mode | Color mode enumeration |

### File Header Processing

```mermaid
graph LR
    BinaryHeader["Binary Header<br/>26 bytes"] --> readPsdHeader["readPsdHeader()"]
    readPsdHeader --> HeaderValidation["Signature Validation<br/>'8BPS' check"]
    HeaderValidation --> VersionCheck["Version Check<br/>PSD vs PSB"]
    VersionCheck --> PsdInfo["Psd Object<br/>width, height, channels<br/>bitsPerChannel, colorMode"]
    
    HeaderValidation --> Error1["Throw 'Invalid signature'"]
    VersionCheck --> Error2["Throw 'Unsupported version'"]
```

The color mode field uses these enumerated values:
- 0: Bitmap
- 1: Grayscale  
- 2: Indexed
- 3: RGB
- 4: CMYK
- 7: Multichannel
- 8: Duotone
- 9: Lab

Sources: [src/psd-reader.ts](), [src/psd.ts](), [README_PSD.md:34-48]()

## Color Mode Data Section

This section contains color palette data for indexed color images. For most RGB documents, this section is empty (length = 0).

```mermaid
graph TD
    ColorModeSection["Color Mode Data"] --> LengthField["Length Field<br/>4 bytes"]
    LengthField --> ColorData["Color Data<br/>Variable length"]
    
    ColorData --> IndexedColors["Indexed Color Palette<br/>768 bytes (256×3)"]
    ColorData --> DuotoneData["Duotone Specification<br/>Variable length"]
    ColorData --> EmptyData["Empty<br/>(RGB/CMYK/Lab)"]
    
    LengthField --> SkipSection["Skip if length = 0"]
```

Sources: [src/psd-reader.ts](), [src/psd-writer.ts]()

## Image Resources Section

The Image Resources section contains document-wide metadata and settings. Each resource has a standardized structure with type-specific data.

### Resource Structure

```mermaid
graph TD
    ResourceSection["Image Resources"] --> ResourceCount["Multiple Resources"]
    ResourceCount --> Resource["Individual Resource"]
    
    Resource --> Signature["Signature<br/>'8BIM' (4 bytes)"]
    Signature --> ResourceID["Resource ID<br/>2 bytes"]
    ResourceID --> ResourceName["Pascal String Name<br/>Variable length"]
    ResourceName --> DataLength["Data Length<br/>4 bytes"]
    DataLength --> ResourceData["Resource Data<br/>Variable length"]
    
    ResourceData --> Thumbnail["1036: Thumbnail"]
    ResourceData --> VersionInfo["1057: Version Info"]
    ResourceData --> XMP["1060: XMP Metadata"]
    ResourceData --> Resolution["1005: Resolution Info"]
    ResourceData --> PrintInfo["1082: Print Information"]
```

### Key Resource Types

| ID | Name | Handler Function | Description |
|----|------|------------------|-------------|
| 1005 | ResolutionInfo | `readResolutionInfo` | Print resolution settings |
| 1036 | Thumbnail | `readThumbnail` | Document thumbnail image |
| 1057 | VersionInfo | `readVersionInfo` | Photoshop version information |
| 1060 | XmpMetadata | `readXmpMetadata` | XMP metadata as XML |
| 1069 | LayerSelectionIds | `readLayerSelectionIds` | Selected layer IDs |
| 1082 | PrintInformation | `readPrintInformation` | Print settings |

Sources: [src/image-resources.ts](), [src/image-resource-handlers.ts](), [README_PSD.md:529-613]()

## Layer and Mask Information Section

This section contains all layer data, including image data, effects, text, and other layer-specific information. It's the most complex part of the PSD format.

### Layer Info Structure

```mermaid
graph TD
    LayerSection["Layer & Mask Info"] --> SectionLength["Section Length<br/>4 bytes"]
    SectionLength --> LayerInfo["Layer Info"]
    LayerInfo --> MaskInfo["Global Layer Mask Info"]
    MaskInfo --> AdditionalInfo["Additional Layer Information"]
    
    LayerInfo --> LayerCount["Layer Count<br/>2 bytes"]
    LayerCount --> LayerRecords["Layer Records<br/>Variable length each"]
    LayerRecords --> LayerImageData["Layer Image Data<br/>Variable length each"]
    
    LayerRecords --> LayerRecord["Individual Layer Record"]
    LayerRecord --> Bounds["Layer Bounds<br/>16 bytes (top,left,bottom,right)"]
    Bounds --> ChannelInfo["Channel Information<br/>6 bytes per channel"]
    ChannelInfo --> BlendMode["Blend Mode Signature<br/>'8BIM' + 4 byte mode"]
    BlendMode --> LayerFlags["Layer Flags<br/>1 byte"]
    LayerFlags --> LayerName["Layer Name<br/>Pascal string"]
    LayerName --> AdditionalData["Additional Layer Data<br/>Variable length"]
```

### Additional Layer Information

Each layer can contain multiple additional information blocks that define effects, text, vector data, and other features.

```mermaid
graph TD
    AdditionalData["Additional Layer Data"] --> InfoBlock["Info Block"]
    InfoBlock --> InfoSignature["Signature<br/>'8BIM' or '8B64'"]
    InfoSignature --> InfoKey["4-byte Key"]
    InfoKey --> InfoLength["Data Length<br/>4 bytes"]
    InfoLength --> InfoData["Block Data<br/>Variable length"]
    
    InfoData --> TextLayer["'TySh': Text Layer Data"]
    InfoData --> Effects["'lrFX': Layer Effects"]
    InfoData --> VectorMask["'vmsk': Vector Mask"]
    InfoData --> SmartObject["'SoLd': Smart Object"]
    InfoData --> Unicode["'luni': Unicode Name"]
    InfoData --> Adjustment["'brit'/'levl'/etc: Adjustments"]
    
    TextLayer --> EngineData["Engine Data Parser"]
    Effects --> DescriptorParser["Descriptor Parser"]
    VectorMask --> VectorParser["Vector Content Parser"]
```

The additional info system uses over 50 different handler types to process layer-specific data. Each handler is responsible for parsing and writing a specific type of layer information.

Sources: [src/additional-info.ts](), [src/additional-info-handlers.ts](), [README_PSD.md:126-528]()

## Binary Encoding Details

### Data Types and Encoding

PSD files use big-endian byte ordering for all multi-byte values. The library handles this conversion automatically.

| Type | Size | Description | Read Function |
|------|------|-------------|---------------|
| uint8 | 1 byte | Unsigned 8-bit integer | `readUint8` |
| uint16 | 2 bytes | Unsigned 16-bit integer | `readUint16` |
| uint32 | 4 bytes | Unsigned 32-bit integer | `readUint32` |
| int16 | 2 bytes | Signed 16-bit integer | `readInt16` |
| int32 | 4 bytes | Signed 32-bit integer | `readInt32` |
| float64 | 8 bytes | 64-bit floating point | `readFloat64` |
| Pascal String | Variable | Length byte + string data | `readPascalString` |
| Unicode String | Variable | Length + UTF-16 data | `readUnicodeString` |

### Descriptor System

Complex data structures in PSD files (like layer effects and text formatting) are encoded using Adobe's descriptor format. This is a binary serialization format that can represent nested objects, arrays, and various data types.

```mermaid
graph TD
    DescriptorData["Binary Descriptor Data"] --> DescriptorReader["readVersionAndDescriptor()"]
    DescriptorReader --> DescriptorObject["Structured Object"]
    
    DescriptorObject --> ObjectType["Object Type<br/>'Objc'"]
    DescriptorObject --> ReferenceType["Reference Type<br/>'obj '"]
    DescriptorObject --> ListType["List Type<br/>'VlLs'"]
    DescriptorObject --> ValueTypes["Value Types<br/>'long', 'doub', 'TEXT', etc."]
    
    DescriptorObject --> EffectsParser["parseEffects()"]
    DescriptorObject --> ColorParser["parseColor()"]
    DescriptorObject --> UnitsParser["parseUnitsValue()"]
    DescriptorObject --> GradientParser["parseGradient()"]
```

Sources: [src/descriptor.ts](), [src/descriptor-reader.ts](), [src/descriptor-writer.ts]()

## Image Data Compression

PSD files support several compression methods for image data:

| Method | Value | Description |
|--------|-------|-------------|
| Raw | 0 | Uncompressed data |
| RLE | 1 | Run-length encoding |
| ZIP | 2 | ZIP compression (deflate) |
| ZIP Prediction | 3 | ZIP with prediction |

```mermaid
graph TD
    ImageData["Layer Image Data"] --> CompressionType["Compression Method<br/>2 bytes"]
    CompressionType --> RawData["Raw Data<br/>Direct pixel values"]
    CompressionType --> RLEData["RLE Compressed<br/>Run-length encoded"]
    CompressionType --> ZipData["ZIP Compressed<br/>Deflate algorithm"]
    
    RawData --> PixelDecoding["Direct pixel reading"]
    RLEData --> RLEDecoder["RLE decompression"]
    ZipData --> ZipDecoder["ZIP decompression"]
    
    PixelDecoding --> CanvasCreation["Canvas/ImageData creation"]
    RLEDecoder --> CanvasCreation
    ZipDecoder --> CanvasCreation
```

Sources: [src/psd-reader.ts](), [src/compression.ts](), [src/image-data.ts]()

## PSB (Large Document) Format

PSB files use the same structure as PSD but with 64-bit length fields instead of 32-bit fields for sections that can exceed 2GB.

```mermaid
graph TD
    FormatDetection["File Header Version"] --> PSDFormat["Version 1: PSD"]
    FormatDetection --> PSBFormat["Version 2: PSB"]
    
    PSDFormat --> PSD32Bit["32-bit length fields<br/>2GB file limit"]
    PSBFormat --> PSB64Bit["64-bit length fields<br/>No practical limit"]
    
    PSD32Bit --> ReadFunction["readUint32()"]
    PSB64Bit --> ReadFunction64["readUint64()"]
```

The library automatically detects the format based on the version field in the header and uses the appropriate field sizes throughout the parsing process.

Sources: [src/psd-reader.ts](), [src/psd-writer.ts](), [README_PSD.md]()

---

# Page: Migration and Breaking Changes

# Migration and Breaking Changes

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



This document provides a comprehensive guide for migrating between major versions of ag-psd. It catalogs all breaking API changes, documents migration patterns, and explains the evolution of core data structures across versions.

For general library usage and current API documentation, see [API Reference](#4). For understanding the data model structure, see [Data Structures](#4.3).

## Overview

The ag-psd library has undergone significant API evolution since its early versions, with breaking changes introduced to improve type safety, align with Photoshop specifications, and simplify common use cases. This document covers:

- **Major version migrations** with step-by-step upgrade instructions
- **Breaking changes catalog** organized by version
- **Common migration patterns** that appear across multiple upgrades
- **API evolution timeline** showing how interfaces have changed

Breaking changes are typically introduced in major version increments (e.g., v10.0.0 → v11.0.0) and are clearly marked in the CHANGELOG. Minor and patch versions maintain backward compatibility.

Sources: [CHANGELOG.md:1-399](), [README.md:1-493]()

## API Evolution Timeline

The following diagram shows the major breaking changes introduced across versions:

```mermaid
timeline
    title ag-psd Breaking Changes Timeline
    section v5-v7
        v5.0.0 : Canvas initialization simplified
               : Import path simplified
        v7.0.0 : Opacity normalized to 0-1 range
               : Colors changed to RGBA arrays
    section v9-v11
        v9.0.0 : Effects fields changed to UnitsValue
        v10.0.0 : Multiple interface removals
                : Mask density to 0-1 range
                : sheetColors renamed to layerColor
        v11.0.0 : Color arrays to typed objects
    section v12-v14
        v12.0.0 : Single effects to effect arrays
        v13.0.0 : Warp meshPoints restructured
        v14.0.0 : Color value ranges fixed
    section Recent
        v22.0.0 : PsdReader type changed
        v28.0.0 : Layer groups restructured
        v29.0.0 : initializeCanvas simplified
```

Sources: [CHANGELOG.md:1-399]()

## Major Version Migrations

### v29.0.0 Migration: Simplified Canvas Initialization

**Breaking Change**: Removed `createCanvasFromData` parameter from `initializeCanvas` function.

**Migration**:

```typescript
// Before (v28.x)
import { createCanvas } from 'canvas';
import { initializeCanvas } from 'ag-psd';

initializeCanvas(createCanvas, createCanvasFromData);

// After (v29.0+)
import { createCanvas } from 'canvas';
import { initializeCanvas } from 'ag-psd';

initializeCanvas(createCanvas);
```

The library now handles canvas data internally without requiring a separate factory function.

Sources: [CHANGELOG.md:9-10](), [src/initializeCanvas.ts:1-9]()

### v28.0.0 Migration: Layer Groups Restructure

**Breaking Change**: Removed `layersGroup` and `layerGroupsEnabledId` from `imageResources`, added `linkGroup` and `linkGroupEnabled` to layer objects.

**Migration**:

```typescript
// Before (v27.x)
const psd: Psd = {
  imageResources: {
    layersGroup: [...],
    layerGroupsEnabledId: [...]
  }
};

// After (v28.0+)
const psd: Psd = {
  children: [
    {
      name: 'Layer 1',
      linkGroup: 1,
      linkGroupEnabled: true
    }
  ]
};
```

Layer grouping information moved from document-level resources to individual layer properties for better encapsulation.

Sources: [CHANGELOG.md:25-26]()

### v14.0.0 Migration: Color Value Ranges

**Breaking Change**: Fixed color value ranges to match Photoshop specification. HSB, CMYK, Lab, and Grayscale color types now use correct ranges.

**Before and After Value Ranges**:

| Color Type | Component | Old Range | New Range |
|------------|-----------|-----------|-----------|
| RGB/RGBA | r, g, b, a | 0-255 | 0-255 (unchanged) |
| HSB | h, s, b | varies | 0-1 |
| CMYK | c, m, y, k | varies | 0-255 |
| LAB | l | varies | 0-1 |
| LAB | a, b | varies | -1 to 1 |
| Grayscale | k | varies | 0-255 |

**Migration**:

```typescript
// Before (v13.x)
const hsbColor = { h: 180, s: 50, b: 100 }; // arbitrary ranges

// After (v14.0+)
const hsbColor: HSB = { h: 0.5, s: 0.5, b: 1.0 }; // normalized 0-1

// Before (v13.x)
const labColor = { l: 50, a: 20, b: -10 }; // arbitrary ranges

// After (v14.0+)
const labColor: LAB = { l: 0.5, a: 0.2, b: -0.1 }; // l: 0-1, a/b: -1 to 1
```

Sources: [CHANGELOG.md:183-196](), [src/psd.ts:25-32]()

### v13.0.0 Migration: Warp Mesh Points

**Breaking Change**: Changed `meshPoints` representation in warp structures from directional arrays to coordinate pairs.

**Migration**:

```typescript
// Before (v12.x)
interface Warp {
  meshPoints: { 
    type: 'horizontal' | 'vertical'; 
    values: number[]; 
  }[];
}

// After (v13.0+)
interface Warp {
  meshPoints: { x: number; y: number; }[];
}

// Migration example
const oldWarp = {
  meshPoints: [
    { type: 'horizontal', values: [0, 10, 20, 30] },
    { type: 'vertical', values: [0, 15, 25, 35] }
  ]
};

const newWarp = {
  meshPoints: [
    { x: 0, y: 0 },
    { x: 10, y: 15 },
    { x: 20, y: 25 },
    { x: 30, y: 35 }
  ]
};
```

Sources: [CHANGELOG.md:203-217](), [src/psd.ts:269-288]()

### v12.0.0 Migration: Multiple Layer Effects

**Breaking Change**: Converted single effect properties to arrays to support multiple instances of the same effect type.

**Affected Properties**:
- `dropShadow` → `dropShadow[]`
- `innerShadow` → `innerShadow[]`
- `solidFill` → `solidFill[]`
- `stroke` → `stroke[]`
- `gradientOverlay` → `gradientOverlay[]`

**Migration**:

```typescript
// Before (v11.x)
const layer: Layer = {
  effects: {
    dropShadow: {
      enabled: true,
      size: { units: 'Pixels', value: 5 }
    }
  }
};

// After (v12.0+)
const layer: Layer = {
  effects: {
    dropShadow: [
      {
        enabled: true,
        size: { units: 'Pixels', value: 5 }
      }
    ]
  }
};
```

**Important**: Writing files with multiple instances of these effects creates a newer effects section format that older Photoshop versions may not read correctly.

Sources: [CHANGELOG.md:230-238](), [src/psd.ts:211-224]()

### v11.0.0 Migration: Color Type System

**Breaking Change**: Changed from numeric arrays to typed color objects with mode-specific fields.

```mermaid
graph LR
    subgraph "Before v11.0.0"
        ARR["color: [r, g, b, a]<br/>number array"]
    end
    
    subgraph "After v11.0.0"
        RGB["RGBA: {r, g, b, a}"]
        HSB["HSB: {h, s, b}"]
        CMYK["CMYK: {c, m, y, k}"]
        LAB["LAB: {l, a, b}"]
        GRAY["Grayscale: {k}"]
        
        UNION["Color = RGBA | HSB | CMYK | LAB | Grayscale"]
        
        RGB --> UNION
        HSB --> UNION
        CMYK --> UNION
        LAB --> UNION
        GRAY --> UNION
    end
    
    ARR -.Migration.-> UNION
```

**Migration**:

```typescript
// Before (v10.x)
var color = [red, green, blue, alpha]; // [255, 0, 0, 255] for red

// After (v11.0+)
var rgbColor: RGB = { r: 255, g: 0, b: 0 };
var rgbaColor: RGBA = { r: 255, g: 0, b: 0, a: 255 };
var hsbColor: HSB = { h: 0.5, s: 1.0, b: 1.0 };
var labColor: LAB = { l: 0.5, a: 0.0, b: 0.5 };
var cmykColor: CMYK = { c: 0, m: 255, y: 255, k: 0 };
var grayscaleColor: Grayscale = { k: 128 };

// Type checking colors
if ('r' in color) {
  // RGB or RGBA color
  const red = color.r;
} else if ('h' in color) {
  // HSB color
  const hue = color.h;
} else if ('l' in color) {
  // Lab color
  const lightness = color.l;
} else if ('c' in color) {
  // CMYK color
  const cyan = color.c;
} else {
  // Grayscale color
  const k = color.k;
}
```

Sources: [CHANGELOG.md:276-308](), [src/psd.ts:25-32]()

### v10.0.0 Migration: Multiple Interface Changes

**Breaking Changes**:
1. Removed `unicodeAlphaNames` image resource (use `alphaChannelNames` instead)
2. Replaced `sheetColors` with `layerColor`
3. Changed mask density from 0-255 to 0-1 range
4. Removed `metadata` field from layers

**Migration**:

```typescript
// Before (v9.x)
const psd: Psd = {
  imageResources: {
    unicodeAlphaNames: ['Alpha 1', 'Alpha 2']
  },
  children: [
    {
      sheetColors: 3,
      metadata: { /* ... */ },
      mask: {
        userMaskDensity: 255
      }
    }
  ]
};

// After (v10.0+)
const psd: Psd = {
  imageResources: {
    alphaChannelNames: ['Alpha 1', 'Alpha 2']
  },
  children: [
    {
      layerColor: 'blue',
      // metadata removed
      mask: {
        userMaskDensity: 1.0 // normalized to 0-1
      }
    }
  ]
};
```

Sources: [CHANGELOG.md:310-318](), [src/psd.ts:1257]()

### v9.0.0 Migration: UnitsValue Introduction

**Breaking Change**: Changed numerical effect properties to `UnitsValue` objects containing both value and units.

```mermaid
graph TD
    subgraph "Before v9.0.0"
        NUM["size: number<br/>distance: number<br/>etc."]
    end
    
    subgraph "After v9.0.0"
        UNITS["UnitsValue Interface"]
        VAL["value: number"]
        UNIT["units: Units"]
        
        UNITS --> VAL
        UNITS --> UNIT
    end
    
    subgraph "Units Enum"
        UNITS_LIST["'Pixels' | 'Points' | 'Picas'<br/>'Millimeters' | 'Centimeters'<br/>'Inches' | 'None' | 'Density'"]
    end
    
    NUM -.Migration.-> UNITS
    UNIT --> UNITS_LIST
```

**Migration**:

```typescript
// Before (v8.x)
const effect: LayerEffectShadow = {
  size: 5,
  distance: 10
};

// After (v9.0+)
const effect: LayerEffectShadow = {
  size: { units: 'Pixels', value: 5 },
  distance: { units: 'Pixels', value: 10 }
};
```

**Affected Properties**: Most size/distance related properties in layer effects, vector strokes, and other measurements.

Sources: [CHANGELOG.md:326-339](), [src/psd.ts:507-512]()

### v7.0.0 Migration: Opacity and Color Normalization

**Breaking Changes**:
1. Opacity normalized to 0-1 range (previously 0-255)
2. Colors changed to arrays of 4 values `[R, G, B, A]` in 0-255 range

**Migration**:

```typescript
// Before (v6.x)
const layer: Layer = {
  opacity: 128, // 0-255 range
  effects: {
    dropShadow: {
      opacity: 200,
      color: /* varied format */
    }
  }
};

// After (v7.0+)
const layer: Layer = {
  opacity: 0.5, // 0-1 range (128/255 ≈ 0.5)
  effects: {
    dropShadow: {
      opacity: 0.78, // 200/255 ≈ 0.78
      color: [255, 0, 0, 255] // RGBA array
    }
  }
};
```

Sources: [CHANGELOG.md:345-350]()

### v5.0.0 Migration: Canvas Initialization Simplification

**Breaking Changes**:
1. Simplified canvas initialization on Node.js
2. Changed `writePsd()` to always return `ArrayBuffer` (use `writePsdBuffer()` for `Buffer`)
3. Unified script import path

**Migration**:

```typescript
// Before (v4.x) - Node.js
import { createCanvas } from 'canvas';
import { readPsd, initializeCanvas } from 'ag-psd';
initializeCanvas(createCanvas);

// After (v5.0+) - Node.js
import 'ag-psd/initialize-canvas';
import { readPsd } from 'ag-psd';

// Before (v4.x) - Import paths
// node
import { readPsd } from 'ag-psd';
// browser
import { readPsd } from 'ag-psd/dist/browser';

// After (v5.0+) - Unified import
import { readPsd } from 'ag-psd'; // works in both environments

// Before (v4.x) - Writing
const buffer: Buffer = writePsd(psd);

// After (v5.0+) - Writing
const arrayBuffer: ArrayBuffer = writePsd(psd);
const buffer: Buffer = writePsdBuffer(psd); // for Node.js
```

Sources: [CHANGELOG.md:368-398](), [README.md:56-99](), [src/initializeCanvas.ts:1-9](), [initialize-canvas.js:1-2]()

## Common Migration Patterns

### Pattern 1: Range Normalization

Multiple versions introduced normalization of numeric ranges to standard 0-1 or 0-255 ranges. This pattern appears in:

- **v7.0.0**: Opacity (0-255 → 0-1)
- **v10.0.0**: Mask density (0-255 → 0-1)
- **v14.0.0**: HSB components (arbitrary → 0-1), Lab L (arbitrary → 0-1)

**General Migration Strategy**:
1. Identify the old range for the property
2. Calculate the normalization factor
3. Divide old values by the factor

```typescript
// Example normalization function
function normalizeToZeroOne(oldValue: number, oldMax: number): number {
  return oldValue / oldMax;
}

// Usage
const opacity = normalizeToZeroOne(128, 255); // 0.5
```

Sources: [CHANGELOG.md:310-318](), [CHANGELOG.md:345-350](), [CHANGELOG.md:183-196]()

### Pattern 2: Primitive to Structured Types

Several migrations involved converting primitive types to structured objects:

- **v9.0.0**: `number` → `UnitsValue`
- **v11.0.0**: `number[]` → `Color` union types
- **v13.0.0**: Directional arrays → coordinate pairs

**Migration Strategy**:

```mermaid
graph LR
    PRIM["Primitive Value"]
    STRUCT["Structured Object"]
    META["Add Metadata"]
    TYPE["Add Type Info"]
    
    PRIM --> META
    META --> TYPE
    TYPE --> STRUCT
```

Sources: [CHANGELOG.md:326-339](), [CHANGELOG.md:276-308](), [CHANGELOG.md:203-217]()

### Pattern 3: Single to Array Properties

**v12.0.0** introduced the pattern of converting single-value properties to arrays to support multiple instances:

```typescript
// Generic migration pattern
function migrateToArray<T>(value: T | undefined): T[] | undefined {
  if (value === undefined) return undefined;
  return [value];
}

// Usage
const oldLayer = { effects: { dropShadow: { ... } } };
const newLayer = { 
  effects: { 
    dropShadow: migrateToArray(oldLayer.effects.dropShadow) 
  } 
};
```

Sources: [CHANGELOG.md:230-238]()

### Pattern 4: Property Relocation

Some migrations moved properties between objects:

- **v28.0.0**: Document-level `layersGroup` → layer-level `linkGroup`
- **v10.0.0**: Layer `sheetColors` → `layerColor`

**Migration Strategy**:
1. Read from old location
2. Transform if needed
3. Write to new location
4. Remove from old location

Sources: [CHANGELOG.md:25-26](), [CHANGELOG.md:310-318]()

## Breaking Changes Reference

Complete table of all breaking changes by version:

| Version | Change | Type | Migration Complexity |
|---------|--------|------|---------------------|
| v29.0.0 | Removed `createCanvasFromData` parameter | Function signature | Low |
| v28.0.0 | `layersGroup` → `linkGroup` on layers | Property relocation | Medium |
| v22.0.0 | Changed `PsdReader` type | Type definition | Low |
| v14.0.0 | Fixed color value ranges | Value normalization | Medium |
| v13.0.0 | `meshPoints` structure changed | Data structure | Medium |
| v12.0.0 | Effects to arrays | Property type | Medium |
| v11.0.0 | Color arrays to typed objects | Type system | High |
| v10.0.0 | Multiple interface changes | Multiple | High |
| v9.0.0 | Numbers to `UnitsValue` | Property type | High |
| v7.0.0 | Opacity and color normalization | Value normalization | Medium |
| v5.0.0 | Canvas initialization simplified | API simplification | Medium |

Sources: [CHANGELOG.md:1-399]()

## Version Compatibility Matrix

The following shows which versions introduced types and when they became incompatible:

```mermaid
graph TD
    subgraph "Type Evolution"
        V5["v5.0.0<br/>Simplified imports"]
        V7["v7.0.0<br/>Opacity: 0-1<br/>Colors: RGBA arrays"]
        V9["v9.0.0<br/>UnitsValue introduced"]
        V10["v10.0.0<br/>layerColor<br/>Normalized density"]
        V11["v11.0.0<br/>Typed color objects"]
        V12["v12.0.0<br/>Effect arrays"]
        V13["v13.0.0<br/>Warp meshPoints"]
        V14["v14.0.0<br/>Color ranges fixed"]
        V28["v28.0.0<br/>Layer link groups"]
        V29["v29.0.0<br/>Canvas init simplified"]
    end
    
    V5 --> V7
    V7 --> V9
    V9 --> V10
    V10 --> V11
    V11 --> V12
    V12 --> V13
    V13 --> V14
    V14 -.Major gap.-> V28
    V28 --> V29
    
    style V11 stroke-width:3px
    style V12 stroke-width:3px
    style V14 stroke-width:3px
```

**Recommendation**: When migrating across multiple major versions, upgrade one major version at a time and test at each step.

Sources: [CHANGELOG.md:1-399]()

## Reading Legacy Files

The library maintains backward compatibility for reading PSD files created with older versions of Photoshop or ag-psd. However, the in-memory representation follows the current API:

- Files written with any version of ag-psd can be read by newer versions
- Older data structures are automatically migrated to current format during read
- Files written with newer effect formats (v12.0.0+) may have compatibility issues with older Photoshop versions

**Example Reading Strategy**:

```typescript
import { readPsd } from 'ag-psd';

// Read options remain stable across versions
const psd = readPsd(buffer, {
  skipLayerImageData: false,
  skipCompositeImageData: false,
  skipThumbnail: false,
  useImageData: true // Recommended to avoid canvas premultiplication
});

// Data structure follows current API
if (psd.children?.[0]?.effects?.dropShadow) {
  // Always an array in v12.0.0+
  const shadows = psd.children[0].effects.dropShadow;
  shadows.forEach(shadow => {
    // UnitsValue format (v9.0.0+)
    const size = shadow.size?.value;
    const units = shadow.size?.units;
  });
}
```

Sources: [src/index.ts:20-25](), [README.md:276-298]()

## Writing Files for Maximum Compatibility

To write files that maintain compatibility with older versions of Photoshop:

1. **Avoid multiple effect instances** (pre-v12.0.0 format):
   - Use only one element in effect arrays
   - Older Photoshop versions may not read files with multiple drop shadows, strokes, etc.

2. **Use standard color modes**:
   - RGB colors are most widely compatible
   - Other color modes may have limited support

3. **Test with target Photoshop version**:
   - Open files in the oldest Photoshop version you need to support
   - Check for warnings or errors

```typescript
// Maximum compatibility write
const psd: Psd = {
  width: 300,
  height: 200,
  children: [
    {
      effects: {
        // Single effect only for older Photoshop compatibility
        dropShadow: [
          {
            enabled: true,
            size: { units: 'Pixels', value: 5 },
            color: { r: 0, g: 0, b: 0 } // RGB for compatibility
          }
        ]
      }
    }
  ]
};

const buffer = writePsdBuffer(psd, {
  generateThumbnail: true, // Helps with previews
  trimImageData: false // Preserve exact dimensions
});
```

Sources: [CHANGELOG.md:230-238](), [src/index.ts:27-45]()

## TypeScript Type Safety During Migration

When migrating, TypeScript can help identify breaking changes:

```typescript
// Use type assertions during migration to identify issues
import { Psd, Layer, LayerEffectsInfo } from 'ag-psd';

// Old code (v11.x)
const oldLayer = {
  effects: {
    dropShadow: { enabled: true } // Single object
  }
};

// TypeScript will error on this assignment in v12.0.0+
const newLayer: Layer = oldLayer; // Error: Type mismatch

// Corrected migration
const migratedLayer: Layer = {
  effects: {
    dropShadow: [oldLayer.effects.dropShadow] // Wrap in array
  }
};
```

**Recommended Migration Workflow**:
1. Update ag-psd version
2. Run TypeScript compiler
3. Fix type errors one by one
4. Test with actual PSD files
5. Verify round-trip read/write

Sources: [src/psd.ts:1-2500](), [src/index.ts:1-50]()

## Testing Migration

When migrating between versions, use this testing strategy:

```typescript
import { readPsd, writePsdBuffer } from 'ag-psd';
import * as fs from 'fs';

// Test round-trip fidelity
function testMigration(inputPath: string) {
  // Read with old version data
  const buffer = fs.readFileSync(inputPath);
  const psd = readPsd(buffer, {
    useImageData: true, // Avoid canvas corruption
    throwForMissingFeatures: true // Fail on unsupported features
  });
  
  // Verify critical properties
  console.assert(psd.width > 0, 'Invalid width');
  console.assert(psd.children?.length > 0, 'No layers');
  
  // Write with new version
  const output = writePsdBuffer(psd);
  
  // Re-read to verify
  const psd2 = readPsd(output, { useImageData: true });
  
  // Compare critical fields
  console.assert(psd.width === psd2.width, 'Width mismatch');
  console.assert(psd.children?.length === psd2.children?.length, 'Layer count mismatch');
  
  return true;
}
```

Sources: [src/test/psdWriter.spec.ts:14-20](), [README.md:359-377]()