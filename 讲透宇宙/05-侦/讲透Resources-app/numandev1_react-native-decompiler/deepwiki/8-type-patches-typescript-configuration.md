<!-- source: DeepWiki mcp.deepwiki.com · repo numandev1/react-native-decompiler · page 8 Type Patches & TypeScript Configuration · fetched 2026-11-16 -->

# Type Patches & TypeScript Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/@babel+types+7.12.11.patch](patches/@babel+types+7.12.11.patch)
- [patches/@types+babel__traverse+7.11.0.patch](patches/@types+babel__traverse+7.11.0.patch)
- [patches/@types+command-line-args+5.0.0.patch](patches/@types+command-line-args+5.0.0.patch)
- [patches/@types+fs-extra+9.0.6.patch](patches/@types+fs-extra+9.0.6.patch)
- [tsconfig.json](tsconfig.json)

</details>



The `react-native-decompiler` project utilizes TypeScript for static type safety and a robust development experience. Because the decompilation process involves heavy AST (Abstract Syntax Tree) manipulation and complex file system operations, the standard type definitions provided by `@types` packages are sometimes insufficient or overly restrictive.

This page outlines the project's TypeScript configuration and the use of `patch-package` to augment external type definitions for Babel, `fs-extra`, and `command-line-args`.

## TypeScript Configuration

The project is configured to compile into CommonJS modules targeting `ES2018`. The configuration enforces strict type checking and ensures that the output is optimized for a Node.js environment.

| Option | Value | Purpose |
| :--- | :--- | :--- |
| `module` | `commonjs` | Ensures compatibility with Node.js runtime [tsconfig.json:4-4](). |
| `target` | `ES2018` | Provides a balance of modern JS features and compatibility [tsconfig.json:5-5](). |
| `strict` | `true` | Enables all strict type-checking options [tsconfig.json:7-7](). |
| `outDir` | `out` | Redirects compiled `.js` files to the `out` directory [tsconfig.json:17-17](). |
| `incremental` | `true` | Speeds up subsequent builds by reusing information from previous compilations [tsconfig.json:16-16](). |

Sources: [tsconfig.json:1-29]()

## Type Augmentation via patch-package

The project uses `patch-package` to modify files within `node_modules`. This is primarily used to fix missing methods or add generics to third-party type definitions, allowing for safer code without resorting to `any` casts.

### Generic Type Improvements
Several patches introduce generics to allow for better type inference when handling dynamic data:

*   **`fs-extra`**: Augmented `readJson`, `writeJson`, and their synchronous counterparts to support generics. This allows the compiler to know the structure of JSON data read from the cache or configuration files [patches/@types+fs-extra+9.0.6.patch:64-98]().
*   **`command-line-args`**: The `commandLineArgs` function and `CommandLineOptions` interface were patched to accept a generic type parameter `T`. This ensures that CLI flags accessed in the code are type-safe [patches/@types+command-line-args+5.0.0.patch:9-21]().

### Babel API Augmentation
The most critical patches are applied to Babel's traversal and types packages. These patches expose internal methods necessary for the `Router` to manage scope and sibling nodes during multi-pass decompilation.

*   **Scope Management**: Added `Scope.crawl()` to force a re-scan of the scope and updated `registerBinding` to be generic [patches/@types+babel__traverse+7.11.0.patch:9-19]().
*   **Sibling Navigation**: Added `getPrevSibling()` and `getNextSibling()` to `NodePath`, which are used extensively by plugins to analyze surrounding context [patches/@types+babel__traverse+7.11.0.patch:27-28]().
*   **Type Aliases**: Added `Scope` to the `Aliases` interface in `@babel/types` to assist in structural checks [patches/@babel+types+7.12.11.patch:9-9]().

### Patch Application Logic

The following diagram illustrates how the build system integrates these patches into the developer workflow.

**Type Patch Integration Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        A["npm install"] --> B["postinstall script"]
        B --> C["patch-package"]
        C --> D["Apply .patch files to node_modules/"]
    end

    subgraph "Code Entities"
        D --> E["@types/babel__traverse"]
        D --> F["@types/fs-extra"]
        D --> G["@types/command-line-args"]
    end

    E --> H["tsc (TypeScript Compiler)"]
    F --> H
    G --> H
    H --> I["out/ (Compiled JS)"]
```
Sources: [patches/@types+babel__traverse+7.11.0.patch:1-41](), [patches/@types+fs-extra+9.0.6.patch:50-102](), [patches/@types+command-line-args+5.0.0.patch:1-25]()

## Scoping: Child Pages

This parent page provides a high-level overview. For deep technical details on specific configurations, refer to the child pages:

### [Babel Type Patches](#8.1)
Detailed breakdown of why `Scope.crawl` and `NodePath` sibling methods are necessary for safe AST mutation. Explains the interaction between the `Router` and the Babel `Scope` object.

### [ESLint Output Configuration](#8.2)
Explains the `eslintConfig.ts` module, which defines the rules used to format the final decompiled code. It covers how the tool uses ESLint programmatically and how the `--noEslint` flag interacts with this configuration.

---

**Type System Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        "File System"
        "CLI Options"
        "AST Traversal"
    end

    subgraph "Code Entity Space"
        "File System" --- fs["readJson&lt;T&gt;()"]
        "CLI Options" --- cli["commandLineArgs&lt;T&gt;()"]
        "AST Traversal" --- babel["NodePath.getNextSibling()"]
    end
```
Sources: [patches/@types+fs-extra+9.0.6.patch:64-64](), [patches/@types+command-line-args+5.0.0.patch:10-10](), [patches/@types+babel__traverse+7.11.0.patch:28-28]()

---

