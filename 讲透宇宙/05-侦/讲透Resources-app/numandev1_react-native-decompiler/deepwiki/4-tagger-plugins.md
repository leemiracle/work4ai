<!-- source: DeepWiki mcp.deepwiki.com · repo numandev1/react-native-decompiler · page 4 Tagger Plugins · fetched 2026-11-16 -->

# Tagger Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/taggers/taggerList.ts](src/taggers/taggerList.ts)

</details>



The **Tagger** phase is the first stage of the plugin pipeline executed by the `Router`. Its primary purpose is to analyze the raw code and metadata of a `Module` to assign "tags"—boolean flags or string identifiers—that influence how the module is handled in subsequent **Editor** and **Decompiler** phases.

Taggers do not typically transform the AST; instead, they categorize modules (e.g., as NPM modules, CSS, or empty files) to optimize the decompilation process and improve the accuracy of module name resolution.

### The Role of Tags

Tags are stored within the `Module` instance and serve as signals for the rest of the system. For example:
*   **`isNpmModule`**: Set by module finders to indicate the code originates from a third-party library. This often prevents unnecessary decompilation of library internals and helps in mapping `require()` calls to package names.
*   **`isIgnored`**: Set when a module is empty or irrelevant, signaling the `Router` to skip further processing.
*   **`isStatic`**: Set for non-JavaScript content like CSS, which requires different output handling.

### Tagger Execution Order

Taggers are executed in two distinct passes defined in the `taggerList`. This ordering ensures that basic identification (like finding NPM modules) happens before more complex remapping logic.

#### Tagger Execution Flow
The following diagram illustrates how the `Router` iterates through the `taggerList` to process a `Module`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Start Tagger Phase"]
        Pass1["Pass 1: Identification"]
        Pass2["Pass 2: Refinement & Static Detection"]
        End["End Tagger Phase"]
    end

    subgraph "Code Entity Space"
        ModuleInstance["class Module"]
        RouterExec["class Router"]
        TaggerList["taggerList.ts"]
        
        EmptyIgnorer["EmptyIgnorer"]
        SimpleFinder["SimpleModuleFinder"]
        PolyfillFinder["PolyfillModuleFinder"]
        BabelFinder["BabelModuleFinder"]
        
        Remapper["PassthroughModuleRemapper"]
        CssFinder["CssFinder"]
    end

    Start --> RouterExec
    RouterExec --> TaggerList
    
    TaggerList -- "Pass 1" --> EmptyIgnorer
    EmptyIgnorer --> SimpleFinder
    SimpleFinder --> PolyfillFinder
    PolyfillFinder --> BabelFinder
    
    BabelFinder -- "Pass 2" --> Remapper
    Remapper --> CssFinder
    CssFinder --> End

    EmptyIgnorer -. "sets isIgnored" .-> ModuleInstance
    SimpleFinder -. "sets isNpmModule" .-> ModuleInstance
    CssFinder -. "sets isStatic" .-> ModuleInstance
```
**Sources:**
* `src/taggers/taggerList.ts:24-35`
* `src/module.ts` (for tag definitions)

---

### Tagger Categories

#### NPM Module Finders
These plugins attempt to match the module's code or metadata against known patterns used by popular libraries and build tools. They are critical for reconstructing a readable file tree, as they map numeric IDs back to human-readable package names.
*   **SimpleModuleFinder**: Matches modules based on exact string matches or common library signatures.
*   **BabelModuleFinder**: Identifies internal Babel helpers and transpilation artifacts.
*   **PolyfillModuleFinder**: Detects standard environment polyfills (e.g., `es6.promise`).

For details, see [NPM Module Finders](#4.1).

**Sources:**
* `src/taggers/taggerList.ts:27-29`

#### Structural & Static Taggers
These taggers handle the lifecycle and content type of the module, ensuring that the decompiler doesn't waste resources on empty files or misinterpret static assets.
*   **EmptyIgnorer**: Flags modules with no meaningful content so they can be discarded early.
*   **CssFinder**: Detects static CSS strings often found in Webpack or React Native Web bundles and sets the `isStatic` flag.
*   **PassthroughModuleRemapper**: Handles modules that simply re-export another module (common in bundled code), ensuring dependencies point to the ultimate destination.

For details, see [Other Taggers](#4.2).

**Sources:**
* `src/taggers/taggerList.ts:26`
* `src/taggers/taggerList.ts:31-32`

---

### Plugin Pipeline Integration
Taggers implement the `PluginConstructor` interface. While they have access to the Babel AST via `getVisitor`, many taggers operate on the `Module` object directly during the `evaluate` or `afterPass` hooks to set metadata.

| Plugin | Pass | Primary Responsibility | Target Tag/Field |
| :--- | :--- | :--- | :--- |
| `EmptyIgnorer` | 1 | Detects null/empty modules | `module.isIgnored` |
| `SimpleModuleFinder` | 1 | Matches known NPM strings | `module.isNpmModule` |
| `PassthroughModuleRemapper` | 2 | Resolves `module.exports = require(x)` | `module.dependencies` |
| `CssFinder` | 2 | Identifies raw CSS content | `module.isStatic` |

**Sources:**
* `src/taggers/taggerList.ts:24-33`
* `src/plugin.ts`

---

