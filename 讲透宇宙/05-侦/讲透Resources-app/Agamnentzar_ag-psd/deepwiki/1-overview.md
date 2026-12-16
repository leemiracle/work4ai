<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 1 Overview · fetched 2026-11-16 -->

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

