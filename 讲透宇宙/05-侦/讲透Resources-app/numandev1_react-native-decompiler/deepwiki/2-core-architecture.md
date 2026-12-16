<!-- source: DeepWiki mcp.deepwiki.com · repo numandev1/react-native-decompiler · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.ts](src/main.ts)
- [src/module.ts](src/module.ts)
- [src/plugin.ts](src/plugin.ts)
- [src/router.ts](src/router.ts)

</details>



The core architecture of `react-native-decompiler` is designed as a multi-stage transformation pipeline. It ingests minified JavaScript bundles, abstracts them into a structured data model, and executes series of AST (Abstract Syntax Tree) transformations via a prioritized plugin system.

## The Decompilation Pipeline

The execution flow is managed by `src/main.ts` and follows a linear sequence of stages to convert raw bundles into readable source code.

### 1. Bundle Parsing & Discovery
The process begins with the `FileParserRouter`, which detects the bundle format (e.g., Metro or Webpack) and extracts individual module definitions [src/main.ts:102-103](). Each extracted module is instantiated as a `Module` object containing its raw code, ID, and dependencies [src/module.ts:76-91]().

### 2. Normalization (Unpacking)
Before any logic analysis occurs, the system performs "unpacking." This stage renames standard minified parameters (like `a, b, c, d`) to their functional equivalents (`globals`, `require`, `module`, `exports`) based on the detected `paramMappings` [src/module.ts:129-142]().

### 3. Multi-Stage Plugin Execution
The transformation logic is divided into three distinct phases, each managed by a `Router` instance [src/router.ts:22](). The `Router` executes plugins in "passes," allowing earlier transformations to feed into later, more complex ones.

| Phase | Purpose | Key File |
| :--- | :--- | :--- |
| **Taggers** | Metadata identification (NPM modules, polyfills, static content). | `src/taggers/taggerList.ts` |
| **Editors** | Structural AST cleanup (unwrapping comma operators, inlining Babel helpers). | `src/editors/editorList.ts` |
| **Decompilers** | High-level reconstruction (Classes, JSX, ES6 Imports/Exports). | `src/decompilers/decompilerList.ts` |

For details on the execution engine, see [Plugin System & Router](#2.2).

### 4. Code Generation & Formatting
Once the AST is fully transformed, the system uses `@babel/generator` to produce JavaScript strings. Finally, it applies `Prettier` and `ESLint` to ensure the output matches modern coding standards [src/main.ts:20-25]().

---

## System Entity Map

The following diagram bridges the high-level pipeline stages to the specific classes and lists that implement them.

**Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Ingestion Space"
        A["FileParserRouter"] -->|"routes to"| B["ReactNativeSingleParser"]
        A -->|"routes to"| C["WebpackSingleParser"]
    end

    subgraph "Data Space"
        B & C -->|"creates"| D["Module Class"]
        D -->|"stores"| E["moduleCode (BlockStatement)"]
        D -->|"stores"| F["tags (string[])"]
    end

    subgraph "Execution Space"
        G["Router"] -->|"orchestrates"| H["taggerList"]
        G -->|"orchestrates"| I["editorList"]
        G -->|"orchestrates"| J["decompilerList"]
        
        H & I & J -->|"implements"| K["Plugin (Abstract Base)"]
    end

    E --> G
```
**Sources:** [src/main.ts:102-103](), [src/module.ts:25-50](), [src/router.ts:22-47](), [src/plugin.ts:27-29]()

---

## Key Components

### Module Data Model
The `Module` class is the central unit of state. It maintains the Babel AST of the module body (`moduleCode`), a list of `tags` that inform plugin behavior, and dependency tracking [src/module.ts:25-48]().
For details, see [Module Data Model](#2.1).

### Plugin System & Router
Plugins are modular units of logic that either use a Babel `Visitor` for simple pattern matching or an `evaluate` method for complex structural changes [src/plugin.ts:46-49](). The `Router` manages the lifecycle of these plugins, handling performance tracking and multi-pass execution [src/router.ts:49-106]().
For details, see [Plugin System & Router](#2.2).

### Caching System
To optimize development and repeated runs, the system implements a caching layer. It stores processed module metadata and MD5 checksums of the `moduleCode` to skip redundant processing [src/module.ts:144-163]().
For details, see [Caching System](#2.3).

---

## Execution Flow Detail

The diagram below illustrates how a single `Module` flows through the `Router` across different plugin lists.

**Module Transformation Flow**
```mermaid
sequenceDiagram
    participant CLI as main.ts
    participant PR as FileParserRouter
    participant M as Module Instance
    participant R as Router
    participant P as Plugin (Tagger/Editor/Decompiler)

    CLI->>PR: route(cmdArgs)
    PR->>M: new Module()
    CLI->>M: unpack() (Renames a,b,c -> require,module,exports)
    
    loop For each Phase (Tagger, Editor, Decompiler)
        CLI->>R: new Router(pluginList, module)
        loop For each Pass (1 to maxPass)
            R->>P: evaluate() or getVisitor()
            P->>M: Mutate AST / Add Tags
            R->>P: afterPass()
        end
    end

    CLI->>CLI: Generate Code & Run ESLint
```
**Sources:** [src/main.ts:147-175](), [src/router.ts:49-106](), [src/module.ts:129-142]()

---

