<!-- source: DeepWiki mcp.deepwiki.com · repo numandev1/react-native-decompiler · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/decompilers/decompilerList.ts](src/decompilers/decompilerList.ts)
- [src/decompilers/react/jsxConverter.ts](src/decompilers/react/jsxConverter.ts)
- [src/editors/converters/babelInlineConverters.ts](src/editors/converters/babelInlineConverters.ts)
- [src/fileParsers/reactNativeFolderParser.ts](src/fileParsers/reactNativeFolderParser.ts)
- [src/fileParsers/reactNativeSingleParser.ts](src/fileParsers/reactNativeSingleParser.ts)
- [src/main.ts](src/main.ts)
- [src/module.ts](src/module.ts)
- [src/plugin.ts](src/plugin.ts)
- [src/router.ts](src/router.ts)
- [src/taggers/taggerList.ts](src/taggers/taggerList.ts)
- [src/util/bindingArrayMap.ts](src/util/bindingArrayMap.ts)

</details>



This glossary defines technical terms, domain-specific concepts, and abbreviations used throughout the `react-native-decompiler` codebase.

## System Architecture Overview

The decompiler operates as a multi-stage pipeline where code is ingested, transformed into a high-level `Module` representation, and then iteratively refined through specialized plugins managed by a `Router`.

### Pipeline Data Flow

The following diagram illustrates how raw bundle files are transformed into structured `Module` objects and processed.

**Pipeline Flow: File to Decompiled Source**
```mermaid
graph TD
    subgraph "Ingestion Phase"
        A["Input Bundle (APK/IPA/JS)"] --> B["FileParserRouter"]
        B --> C["ReactNativeSingleParser"]
        B --> D["ReactNativeFolderParser"]
        B --> E["WebpackParser"]
    end

    subgraph "Module Entity Space"
        C & D & E --> F["Module Object"]
        F -- "moduleId" --> G["number"]
        F -- "moduleCode" --> H["BlockStatement (AST)"]
        F -- "tags" --> I["string[]"]
    end

    subgraph "Execution Phase"
        F --> J["Router (Taggers)"]
        J --> K["Router (Editors)"]
        K --> L["Router (Decompilers)"]
        L --> M["Output File System"]
    end
```
**Sources:** [src/main.ts:102-103](), [src/main.ts:157-200](), [src/router.ts:22-47]()

---

## Core Definitions

### Module
The primary data structure representing a single unit of code extracted from a bundle. It encapsulates the Babel AST, metadata like `moduleId`, and state flags used by plugins.
*   **Key Field `moduleCode`**: The actual logic of the module, represented as a `BlockStatement` [src/module.ts:31-31]().
*   **Key Field `tags`**: A list of strings used to signal properties to downstream plugins (e.g., `jsx`, `babel-interop`) [src/module.ts:74-74]().
*   **Method `unpack()`**: Renames minified parameters (e.g., `a`, `b`, `c`) to standard names like `require`, `module`, and `exports` [src/module.ts:129-142]().

### Router
The execution engine that coordinates the application of `Plugin` instances. It handles multi-pass execution and performance tracking [src/router.ts:22-25]().
*   **`runPass(pass)`**: Filters plugins assigned to a specific pass number and executes them against the module's AST [src/router.ts:49-53]().
*   **`runPlugin(constructor)`**: Allows a plugin to trigger another plugin's execution immediately, facilitating recursive transformations [src/router.ts:148-160]().

### Plugin
An abstract base class for all transformation logic. Plugins are categorized into three lists: `taggerList`, `editorList`, and `decompilerList` [src/plugin.ts:27-40]().
*   **`getVisitor()`**: Returns a Babel `Visitor` object for AST traversal [src/plugin.ts:46-46]().
*   **`evaluate()`**: Used for complex plugins that require manual control over the traversal or non-AST logic [src/plugin.ts:49-49]().

---

## Domain Concepts

### __d (Define)
The global function used by the Metro bundler (React Native) to define a module. It typically accepts the module factory function, a numeric ID, and a dependency map [src/fileParsers/reactNativeSingleParser.ts:62-67]().

### Param Mapping
A configuration object that identifies which arguments in the module factory function correspond to standard CommonJS variables [src/interfaces/paramMappings.ts]().
*   **`SEVEN_PARAM_MAPPING`**: The standard mapping for React Native bundles where `require` is at index 1 and `exports` is at index 5 [src/fileParsers/reactNativeSingleParser.ts:27-32]().

### Tagger
A specific type of plugin that populates the `tags` array or sets boolean flags (like `isNpmModule`) on a `Module`. These run in the first phase of the pipeline [src/taggers/taggerList.ts:24-33]().

### Editor
Plugins that perform structural AST cleanup, such as unwrapping comma operators or converting inlined Babel helpers back to `require` calls [src/editors/editorList.ts]().

### Decompiler
The final phase of plugins that perform high-level transformations, such as converting `React.createElement` to JSX or CommonJS to ES6 modules [src/decompilers/decompilerList.ts:35-56]().

---

## Utility Entities

### BindingArrayMap
A specialized map used to associate Babel `Binding` objects with multiple values. It is essential for tracking variable usage across scopes [src/util/bindingArrayMap.ts:22-24]().

### PerformanceTracker
A utility class that provides `startTimer` and `stopAndPrintTime` methods. It is used by parsers and the Router to generate the performance report triggered by the `-p` flag [src/util/performanceTracker.ts](), [src/main.ts:80-82]().

**Entity Mapping: Code Logic to Class Responsibilities**
| Code Entity | Responsibility | Implementation Detail |
| :--- | :--- | :--- |
| `FileParserRouter` | Format Detection | Uses `canParse()` heuristics [src/main.ts:102-103]() |
| `BabelInlineConverters` | Helper Restoration | Replaces inlined code with `@babel/runtime` [src/editors/converters/babelInlineConverters.ts:23-26]() |
| `JSXConverter` | React Reconstruction | Converts `createElement` calls to `jsxElement` [src/decompilers/react/jsxConverter.ts:49-51]() |
| `CacheParse` | Persistence | Reads/Writes `.cache` files to avoid re-parsing [src/main.ts:31-31]() |

**Sources:** [src/module.ts:25-54](), [src/router.ts:22-32](), [src/plugin.ts:23-35](), [src/fileParsers/reactNativeSingleParser.ts:26-32](), [src/util/bindingArrayMap.ts:22-25]()