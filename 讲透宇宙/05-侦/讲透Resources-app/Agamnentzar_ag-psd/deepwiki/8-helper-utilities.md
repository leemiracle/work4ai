<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 8 Helper Utilities · fetched 2026-11-16 -->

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

