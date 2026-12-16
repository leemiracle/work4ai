<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 4 API Reference · fetched 2026-11-16 -->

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

