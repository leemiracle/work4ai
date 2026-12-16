<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 9 Advanced Features · fetched 2026-11-16 -->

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

