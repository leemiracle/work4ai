<!-- source: DeepWiki mcp.deepwiki.com · repo 1egoman/debundle · page 4 Utilities and Helpers · fetched 2026-11-16 -->

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/filePathResolver.js](src/filePathResolver.js)
- [src/utils/convertToIntegerKey.js](src/utils/convertToIntegerKey.js)
- [src/utils/getModuleLocation.spec.js](src/utils/getModuleLocation.spec.js)

</details>



This document covers the utility functions and helper modules that support the core debundling functionality. These utilities handle low-level operations such as data structure conversion, path resolution, and module location determination that enable the main debundling pipeline to function correctly.

For information about the core transformation logic, see [Module Transformation Engine](#2.2). For details about bundle-specific processing, see [Bundle Format Support](#3).

## Overview

The utilities system provides foundational services for the debundling process, organized into several categories:

```mermaid
graph TB
    subgraph "Data Structure Utilities"
        A[convertToIntegerKey]
        B[reverseObject]
    end
    
    subgraph "Path Resolution Utilities"
        C[filePathResolver]
        D[getModulePath]
        E[getModuleLocation]
    end
    
    subgraph "Module Analysis Utilities"
        F[Module Hierarchy Builder]
        G[Lookup Table Processor]
    end
    
    subgraph "Core Debundling Pipeline"
        H[Bundle Parser]
        I[AST Transformer]
        J[File Writer]
    end
    
    A --> H
    B --> C
    C --> J
    D --> C
    E --> C
    F --> C
    G --> C
    
    C --> I
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
```

**Sources:** [src/utils/convertToIntegerKey.js:1-19](), [src/filePathResolver.js:1-96]()

## Data Structure Conversion Utilities

### convertToIntegerKey Function

The `convertToIntegerKey` utility handles conversion of object keys to integer format with configurable error handling.

```mermaid
flowchart LR
    A["Input Object"] --> B["convertToIntegerKey()"]
    B --> C{"Key is Integer?"}
    C -->|Yes| D["Parse as Integer"]
    C -->|No| E{"Graceful Failure?"}
    E -->|Yes| F["Keep Original Key"]
    E -->|No| G["Throw Error"]
    D --> H["Output Object"]
    F --> H
    
    style B fill:#f9f9f9
```

The function accepts two parameters:
- `obj`: The input object to process 
- `gracefulFailure`: Boolean flag controlling error behavior (default: `true`)

Key conversion logic:
- Integer keys are parsed using `parseInt()`
- Non-integer keys are preserved when `gracefulFailure` is enabled
- Throws error for non-integer keys when `gracefulFailure` is disabled

**Sources:** [src/utils/convertToIntegerKey.js:1-19]()

### Object Reversal Utility

The `reverseObject` function in `filePathResolver.js` swaps keys and values in an object structure:

```javascript
function reverseObject(obj) {
  return Object.keys(obj).reduce((acc, i) => {
    acc[obj[i]] = i; // Reverse keys and values
    return acc;
  }, {});
}
```

This utility supports debugging by reversing the `getModulePathMemory` object to map module IDs back to their paths.

**Sources:** [src/filePathResolver.js:89-94]()

## Path Resolution System

### filePathResolver Function

The `filePathResolver` is the primary utility for converting module arrays into file path specifications. It processes modules with the following signature:

```javascript
filePathResolver(modules, knownPaths, pathPrefix='dist/')
```

**Input Structure:**
- `modules`: Array of module objects with `{id, code, lookup}` structure
- `knownPaths`: Object mapping module IDs to known file paths
- `pathPrefix`: Base directory for output files

**Output Structure:**
- Array of objects with `{filePath, code}` structure

### Module Hierarchy Resolution

The path resolution process follows this algorithm:

```mermaid
flowchart TD
    A["Module with lookup table"] --> B["getModulePath()"]
    A2["Module without lookup"] --> B2["Use module.id as path"]
    
    B --> C["Module Hierarchy Array"]
    B2 --> C2["Simple path array"]
    
    C --> D{"Is Entry Point?"}
    C2 --> D
    
    D -->|Yes| E["Set path to 'index'"]
    D -->|No| F["Process hierarchy"]
    
    F --> G["Extract root node_module"]
    F --> H["Build require path"]
    F --> I["Apply path.join()"]
    
    G --> J["Final module path"]
    H --> J
    I --> J
    E --> J
    
    J --> K["Combine with pathPrefix"]
    K --> L["Validate path safety"]
    L --> M["Return filePath + code"]
    
    style B fill:#f9f9f9
    style F fill:#f9f9f9
```

**Path Construction Rules:**
1. Entry points default to `index` filename
2. Node modules are prefixed with `node_modules/`
3. Relative paths are resolved using `path.join()`
4. Final paths must remain within the `pathPrefix` directory

**Sources:** [src/filePathResolver.js:8-86]()

### Module Location Resolution

The `getModuleLocation` function (referenced in tests) determines the final file system location for each module:

**Core Resolution Strategies:**

| Strategy | Condition | Path Result |
|----------|-----------|-------------|
| Direct ID mapping | No knownPaths entry | `pathPrefix/moduleId` |
| Known path mapping | Module ID in knownPaths | `pathPrefix/knownPath` |
| Entry point default | Entry module with lookup | `pathPrefix/index` |
| Lookup table resolution | Module has lookup table | Resolved from parent module |
| Node module handling | Non-relative require | `pathPrefix/node_modules/moduleName` |

**Lookup Table Processing:**

```mermaid
graph TD
    A["Module with lookup table"] --> B["Find parent module"]
    B --> C["Get parent's known path"]
    C --> D["Find require string in lookup"]
    D --> E{"Require type?"}
    
    E -->|"./relative"| F["Resolve relative to parent"]
    E -->|"../relative"| G["Resolve with path.dirname()"]
    E -->|"node-module"| H["Place in node_modules/"]
    
    F --> I["Final resolved path"]
    G --> I
    H --> I
    
    style B fill:#f9f9f9
    style D fill:#f9f9f9
```

**Sources:** [src/utils/getModuleLocation.spec.js:8-257]()

## Error Handling and Validation

### Path Safety Validation

The `filePathResolver` includes safety checks to prevent path traversal attacks:

```javascript
if (!filePath.startsWith(pathPrefix)) {
  let err = `Don't have enough information to expand bundle into named files...`;
  throw new Error(err);
}
```

When paths break out of the designated output directory, the system:
1. Identifies the problematic module hierarchy
2. Lists required known paths for resolution
3. Throws detailed error with remediation steps

### Node Module Path Handling

The system provides configurable behavior for node module path generation:

- `appendTrailingIndexFilesToNodeModules=false`: `node_modules/foo/`
- `appendTrailingIndexFilesToNodeModules=true`: `node_modules/foo/index`

This flexibility accommodates different bundler conventions for node module resolution.

**Sources:** [src/filePathResolver.js:74-80](), [src/utils/getModuleLocation.spec.js:226-257]()

## Integration with Core Pipeline

### Memory Management

The utilities maintain state through the `getModulePathMemory` object, which tracks path resolution decisions for debugging purposes. This memory can be reversed using `reverseObject()` to map module IDs back to their resolution paths.

### Console Logging

The path resolution utilities provide detailed console output for debugging:
- Module path reconstruction status
- Entry point identification  
- Final path mappings

This logging integrates with the overall debundling process to provide visibility into the path resolution decisions.

**Sources:** [src/filePathResolver.js:19-29](), [src/filePathResolver.js:75-77]()

---

