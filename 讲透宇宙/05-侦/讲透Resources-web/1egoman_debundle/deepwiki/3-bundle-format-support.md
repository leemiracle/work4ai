<!-- source: DeepWiki mcp.deepwiki.com · repo 1egoman/debundle · page 3 Bundle Format Support · fetched 2026-11-16 -->

# Bundle Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decoders/browserify.js](src/decoders/browserify.js)
- [src/decoders/webpack.js](src/decoders/webpack.js)

</details>



This document provides an overview of the bundle formats supported by the debundle tool and explains how each format is detected and processed. The debundle tool currently supports two major JavaScript bundling formats: Webpack and Browserify. Each format has distinct structural characteristics that require specialized parsing and transformation logic.

For detailed processing specifics of each format, see [Webpack Bundle Processing](#3.1) and [Browserify Bundle Processing](#3.2). For information about the overall system architecture, see [Architecture](#2).

## Supported Bundle Formats

The debundle tool implements a decoder-based architecture where each supported bundle format has its own specialized decoder module. The system currently supports:

| Format | Decoder Module | Entry Point Function | Primary Characteristics |
|--------|---------------|---------------------|-------------------------|
| Webpack | `src/decoders/webpack.js` | `webpackDecoder` | Array-based module storage, numeric IDs |
| Browserify | `src/decoders/browserify.js` | `browserifyDecoder` | Object-based module storage, lookup tables |

## Bundle Format Detection Architecture

The following diagram shows how the debundle tool's decoder system determines which format-specific decoder to use:

```mermaid
flowchart TD
    A["Bundle Input"] --> B["AST Parsing"]
    B --> C["Structure Analysis"]
    C --> D{"Bundle Format Detection"}
    
    D -->|"ArrayExpression"| E["webpackDecoder"]
    D -->|"ObjectExpression"| F["browserifyDecoder"]
    
    E --> G["Webpack Module Array"]
    F --> H["Browserify Module Object"]
    
    G --> I["Module Processing Pipeline"]
    H --> I
    
    I --> J["Debundled Output"]
```

Sources: [src/decoders/webpack.js:16-28](), [src/decoders/browserify.js:22-26]()

## Bundle Structure Comparison

The fundamental difference between supported bundle formats lies in their module organization structure:

```mermaid
graph TB
    subgraph "Webpack Bundle Structure"
        WB["IIFE Function Call"] --> WA["ArrayExpression"]
        WA --> WM1["Module[0]: FunctionExpression"]
        WA --> WM2["Module[1]: FunctionExpression"]
        WA --> WM3["Module[n]: FunctionExpression"]
        
        WM1 --> WC1["__webpack_require__(id)"]
        WM2 --> WC2["__webpack_require__(id)"]
    end
    
    subgraph "Browserify Bundle Structure"
        BB["IIFE Function Call"] --> BA["ObjectExpression"]
        BA --> BM1["ModuleID: ArrayExpression"]
        BA --> BM2["ModuleID: ArrayExpression"]
        BA --> BM3["ModuleID: ArrayExpression"]
        
        BM1 --> BC1["[FunctionExpression, LookupTable]"]
        BM2 --> BC2["[FunctionExpression, LookupTable]"]
        
        BC1 --> BL1["require(path)"]
        BC2 --> BL2["require(path)"]
    end
```

Sources: [src/decoders/webpack.js:4-15](), [src/decoders/browserify.js:3-21]()

## Decoder Function Interfaces

Each decoder implements a consistent interface while handling format-specific parsing requirements:

### Webpack Decoder Interface

The `webpackDecoder` function processes webpack bundles by extracting modules from an array structure:

- **Input**: `moduleArrayAST` (ArrayExpression), `knownPaths` (object)
- **Output**: Array of module objects with `id` and `code` properties
- **Validation**: Ensures input is ArrayExpression type
- **Processing**: Maps array elements to module descriptors with sequential IDs

### Browserify Decoder Interface  

The `browserifyDecoder` function processes browserify bundles by extracting modules from an object structure:

- **Input**: `moduleArrayAST` (ObjectExpression) 
- **Output**: Array of module objects with `id`, `code`, and `lookup` properties
- **Validation**: Ensures input is ObjectExpression type
- **Processing**: Extracts module functions and lookup tables from nested arrays

Sources: [src/decoders/webpack.js:16-28](), [src/decoders/browserify.js:22-61]()

## Module Extraction Process

The following diagram illustrates how each decoder extracts individual modules from their respective bundle formats:

```mermaid
sequenceDiagram
    participant BP as "Bundle Parser"
    participant WD as "webpackDecoder" 
    participant BD as "browserifyDecoder"
    participant MT as "Module Tree"
    
    BP->>WD: moduleArrayAST (Array)
    WD->>WD: Validate ArrayExpression
    WD->>WD: Map elements to modules
    WD->>MT: [{id, code}, ...]
    
    BP->>BD: moduleArrayAST (Object)  
    BD->>BD: Validate ObjectExpression
    BD->>BD: Extract properties
    BD->>BD: Process [function, lookup] pairs
    BD->>BD: Transform require calls
    BD->>MT: [{id, code, lookup}, ...]
```

Sources: [src/decoders/webpack.js:22-27](), [src/decoders/browserify.js:29-109]()

## Require Call Transformation

A critical difference between the formats is how they handle module dependencies:

- **Webpack**: Uses numeric IDs in `__webpack_require__(id)` calls that reference array indices
- **Browserify**: Uses string paths in `require(path)` calls with lookup tables for resolution

The Browserify decoder performs inline transformation of require calls during the extraction process, while Webpack require transformation happens in a separate pipeline stage.

Sources: [src/decoders/webpack.js:30-33](), [src/decoders/browserify.js:68-102]()

## Limitations and Constraints

Both decoders have specific structural expectations:

1. **Webpack bundles** must have an ArrayExpression as the first parameter to the root IIFE
2. **Browserify bundles** must have an ObjectExpression as the first parameter to the root IIFE  
3. **Module validation** ensures each extracted module conforms to expected AST patterns
4. **Error handling** provides specific error messages for malformed bundle structures

Sources: [src/decoders/webpack.js:18-20](), [src/decoders/browserify.js:24-26](), [src/decoders/browserify.js:32-34](), [src/decoders/browserify.js:40-42](), [src/decoders/browserify.js:50-52]()

---

