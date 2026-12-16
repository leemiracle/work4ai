<!-- source: DeepWiki mcp.deepwiki.com · repo numandev1/react-native-decompiler · page 5 Editor Plugins · fetched 2026-11-16 -->

# Editor Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/editors/editorList.ts](src/editors/editorList.ts)

</details>



The **Editor** phase is the second stage of the `react-native-decompiler` pipeline, executing immediately after the **Tagger** phase and before the main **Decompiler** phase [src/router.ts:100-110](). While Taggers identify the nature of modules, Editors perform structural and line-level AST transformations to normalize the code.

The primary goal of this phase is to "undo" specific minification patterns and transpilation artifacts that would otherwise confuse the more complex decompiler logic in later passes. The editors are registered in a central `editorList` [src/editors/editorList.ts:22-28]() and are executed by the `Router` across two distinct passes.

### Execution Pipeline

The Editor phase operates on the AST (Abstract Syntax Tree) generated from the `moduleCode` [src/module.ts:24](). By cleaning up the AST early, these plugins ensure that subsequent passes (like JSX conversion or Class reconstruction) encounter a more standard JavaScript structure.

#### Editor Pass Architecture
The following diagram illustrates how the `editorList` integrates into the `Router` execution flow:

**Editor Plugin Integration**
```mermaid
graph TD
    subgraph "Router Execution Engine"
        A["Tagger Phase (Pass 0)"] --> B["Editor Phase (Pass 1 & 2)"]
        B --> C["Decompiler Phase (Pass 1-4)"]
    end

    subgraph "editorList [src/editors/editorList.ts]"
        B1["CommaOperatorUnwrapper (Pass 1)"]
        B2["BabelInlineConverters (Pass 2)"]
        B3["EsModuleCleaner (Pass 2)"]
        B4["NoUndefinedExport (Pass 2)"]
    end

    B --- B1
    B --- B2
    B --- B3
    B --- B4
```
**Sources:** [src/editors/editorList.ts:22-28](), [src/router.ts:100-110]()

---

### Structural Editors
Structural editors focus on the fundamental shape of the JavaScript code. They transform complex, minified expressions into multiple discrete statements, which is essential for accurate variable tracking and scope analysis.

*   **CommaOperatorUnwrapper**: This plugin targets the comma operator (`,`), which minifiers use to chain multiple expressions into a single statement. It "unwraps" these into separate lines, making the code readable and allowing Babel's scope crawler to correctly identify variable assignments.
*   **NoUndefinedExport**: This plugin cleans up unnecessary export assignments where a module attempts to export an `undefined` value, often a remnant of aggressive dead-code elimination or specific bundling configurations.
*   **EsModuleCleaner**: Handles the removal of `__esModule` flag definitions [src/editors/editorList.ts:17]() that are redundant once the decompiler has identified the module type.

For more details on these structural transformations, see **[Structural Editors (#5.1)]**.

**Sources:** [src/editors/editorList.ts:16-20](), [src/editors/unwrappers/commaOperatorUnwrapper.ts:1-10]()

---

### Babel Inline Converters
Babel often inlines small helper functions (like `_interopRequireDefault` or `_classCallCheck`) directly into every file in a bundle to save on import overhead. This results in significant code duplication and obscures the original source logic.

The `BabelInlineConverters` plugin [src/editors/editorList.ts:19]() identifies these inlined patterns and replaces them with standard `require()` calls to `@babel/runtime/helpers`. This not only cleans the code but also allows the decompiler to treat these helpers as standard external dependencies.

**Inlined Helper Detection**
```mermaid
graph LR
    subgraph "Natural Language Space"
        H1["Class Check Helper"]
        H2["Default Import Helper"]
        H3["Array Slicing Helper"]
    end

    subgraph "Code Entity Space (BabelInlineConverters)"
        C1["classCallCheck"]
        C2["interopRequireDefault"]
        C3["slicedToArray"]
    end

    H1 --- C1
    H2 --- C2
    H3 --- C3

    C1 --> R["require('@babel/runtime/helpers/classCallCheck')"]
    C2 --> R2["require('@babel/runtime/helpers/interopRequireDefault')"]
```

For a deep dive into the detection heuristics for these helpers, see **[Babel Inline Converters (#5.2)]**.

**Sources:** [src/editors/editorList.ts:19](), [src/editors/converters/babelInlineConverters.ts:1-20]()

---

### Editor List Configuration
The order of execution is defined in `editorList.ts`. Note that `CommaOperatorUnwrapper` typically runs in Pass 1 to prepare the ground for the more specific converters in Pass 2.

| Plugin | Pass | Purpose |
| :--- | :--- | :--- |
| `CommaOperatorUnwrapper` | 1 | Splits `a(), b()` into `a(); b();` |
| `BabelInlineConverters` | 2 | Replaces inlined helpers with `@babel/runtime` |
| `EsModuleCleaner` | 2 | Removes `Object.defineProperty(exports, "__esModule", ...)` |
| `NoUndefinedExport` | 2 | Removes `exports.foo = undefined` |

**Sources:** [src/editors/editorList.ts:22-28]()

---

