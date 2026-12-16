<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 3 Core Concepts · fetched 2026-11-16 -->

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

