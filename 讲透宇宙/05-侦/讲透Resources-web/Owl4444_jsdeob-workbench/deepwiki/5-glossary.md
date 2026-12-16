<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/js/astViewer.js](client/js/astViewer.js)
- [client/js/recipeManager.js](client/js/recipeManager.js)
- [server/transforms/runner.js](server/transforms/runner.js)

</details>



## Purpose and Scope

This section defines key domain terms, architectural concepts, UI modes, and engine features used throughout the `jsdeob-workbench` codebase. Each entry details its role, implementation, and code pointers to help developers navigate the client, server, and transform runner architectures.

---

## Core Concepts & AST Terminology

### Abstract Syntax Tree (AST)
* **Definition**: A hierarchical tree representation of the syntactic structure of JavaScript source code. In `jsdeob-workbench`, code is parsed using `@babel/parser` [server/transforms/runner.js:6-31]() into a tree of nodes (e.g., `StringLiteral`, `Identifier`, `CallExpression`) which can then be manipulated, traversed, and regenerated via `@babel/generator` [server/transforms/runner.js:8-122]().
* **Code Pointers**: `server/transforms/runner.js:27-31` [server/transforms/runner.js:27-31](), `client/js/astViewer.js:5-15` [client/js/astViewer.js:5-15]().

### Visitor
* **Definition**: An object pattern used by Babel's traversal mechanism (`@babel/traverse`) where methods corresponding to AST node types (e.g., `Identifier(path)`, `MemberExpression(path)`) are invoked automatically as the traversal walks the tree depth-first.
* **Implementation**: User scripts define visitors directly or via exported modules which are executed by the runner's `smartTraverse` wrapper [server/transforms/runner.js:46-60]().
* **Code Pointers**: `server/transforms/runner.js:46-60` [server/transforms/runner.js:46-60](), `README.md:143-163` [README.md:143-163]().

### Built-in Transform
* **Definition**: A pre-packaged, standard deobfuscation pass provided out-of-the-box by the workbench (e.g., *Constant Folding*, *Decode Strings*, *Opaque Predicate Removal*). These are loaded via the server API and displayed in the transformation library.
* **Code Pointers**: `README.md:107-119` [README.md:107-119](), `client/js/recipeManager.js:140-148` [client/js/recipeManager.js:140-148]().

### Plugin Category
* **Definition**: A logical grouping mechanism for custom plugins based on their physical folder structure under the `plugins/` directory (e.g., `plugins/Utilities/`). The folder name dictates the category assigned to the plugin in the client UI sidebar.
* **Code Pointers**: `README.md:120-130` [README.md:120-130](), `client/js/recipeManager.js:153-162` [client/js/recipeManager.js:153-162]().

```mermaid
graph TD
    A["User Plugin File"] --> B["plugins/Utilities/Bracket-to-dot.js"]
    B --> C["API.getPlugins()"]
    C --> D["RecipeManager.userPlugins"]
    D --> E["UI Sidebar Grouping"]

    subgraph "Code Entity Space"
      B
      C
      D
    end
```

Sources: `server/transforms/runner.js:6-60`, `client/js/astViewer.js:5-15`, `client/js/recipeManager.js:140-162`, `README.md:107-163`

---

## Recipe Execution & Workflow

### Recipe Chain
* **Definition**: An ordered sequence of transform steps (built-in transforms, user plugins, or quick scripts) executed sequentially against an input script. The output of one step becomes the input of the next.
* **Code Pointers**: `client/js/recipeManager.js:5-19` [client/js/recipeManager.js:5-19]().

### Quick Script
* **Definition**: An ad-hoc, inline transformation script written directly in the client script editor (`Ctrl+E`) and tested instantly (`Ctrl+Enter`) or appended to the recipe chain without requiring a permanent file save.
* **Code Pointers**: `README.md:56-93` [README.md:56-93](), `client/js/recipeManager.js:9-10` [client/js/recipeManager.js:9-10]().

### Loop Card
* **Definition**: A specialized control-flow recipe item that repeats a designated sub-chain of transforms multiple times (useful for iterative deobfuscation passes where resolving one layer exposes another).
* **Code Pointers**: `client/js/recipeManager.js:20-24` [client/js/recipeManager.js:20-24]().

### Config Parameters
* **Definition**: Dynamic parameters parsed from special comment blocks (`// CONFIG PARAMETERS:`) in plugin code. The workbench parses these comments to automatically generate UI input controls on recipe cards.
* **Implementation**: Scanned using regex extraction in `RecipeManager.parseConfigComments(code)` to configure default values, types (string, number, boolean, array, object), and descriptions.
* **Code Pointers**: `client/js/recipeManager.js:34-121` [client/js/recipeManager.js:34-121](), `README.md:167-175` [README.md:167-175]().

Sources: `client/js/recipeManager.js:5-121`, `README.md:56-175`

---

## UI, Modes & Analysis Tools

### Simple / Large-File Mode
* **Definition**: Editor performance modes managed by `EditorManager` to handle large obfuscated bundles or massive AST outputs without locking the browser UI, adjusting Monaco editor features and syntax highlighting thresholds.

### Diff Mode
* **Definition**: A visual inspection mode in the editor and AST viewer that highlights differences between input and output source code or between intermediate transformation steps (`intermediateSteps`).
* **Code Pointers**: `client/js/astViewer.js:10` [client/js/astViewer.js:10](), `client/js/recipeManager.js:16-19` [client/js/recipeManager.js:16-19]().

### Eval Panel
* **Definition**: A raw JavaScript evaluation pane toggled via `Ctrl+Shift+E` allowing manual execution of expressions against the current context (marked as dangerous / intended for sandboxed local analysis).
* **Code Pointers**: `README.md:188-195` [README.md:188-195]().

### Spatial Index
* **Definition**: An internal coordinate map (`_lineIndex`, `_nodesByLine`) maintained by `ASTViewer` to provide $O(1)$ fast lookups of AST nodes corresponding to specific line and column numbers in the source editor during cursor synchronization.
* **Code Pointers**: `client/js/astViewer.js:33-38` [client/js/astViewer.js:33-38]().

### Lazy Loading
* **Definition**: A performance optimization in `ASTViewer` that prevents DOM bloat by only rendering visible AST nodes up to a pre-configured depth (`lazyLoadDepth: 3`) and rendering deeper nodes on-demand when expanded.
* **Code Pointers**: `client/js/astViewer.js:26-32` [client/js/astViewer.js:26-32]().

```mermaid
graph TD
    A["Editor Cursor Move"] --> B["ASTViewer._lineIndex Lookup"]
    B --> C["Spatial Index match"]
    C --> D["Highlight AST Node Tree"]
    
    subgraph "ASTViewer Code Space"
      A
      B
      C
      D
    end
```

Sources: `client/js/astViewer.js:10-38`, `client/js/recipeManager.js:16-19`, `README.md:188-195`

---

## Engine, Safeguards & Packaging

### Nesting Depth Guard / Stack-Overflow Guard
* **Definition**: Preflight safety checks implemented on both client and server to prevent infinite recursion or excessive AST nesting depth from crashing the Node.js process or browser thread.
* **Code Pointers**: `README.md:196-199` [README.md:196-199](), `server/transforms/runner.js:21-31` [server/transforms/runner.js:21-31]().

### Pkg Snapshot
* **Definition**: The standalone executable distribution artifact created via `pkg`, bundling the Node.js runtime, Express backend, static assets, and plugin directories into a single binary.
* **Code Pointers**: `README.md:196-201` [README.md:196-201]().

### Sandbox Globals (`runTransform`)
* **Definition**: The set of runtime objects injected into user-provided scripts via `new Function(...)` inside `runTransform`. Includes `ast`, `traverse` (wrapped as `smartTraverse`), `t`, `config`, `stats`, `parser`, `generate`, and `run`.
* **Implementation**:
```javascript
const fn = new Function(
  'ast', 'traverse', 't', 'types', 'config', 'stats', 'console',
  ...
  transformCode
);
```
* **Code Pointers**: `server/transforms/runner.js:96-110` [server/transforms/runner.js:96-110](), `README.md:59-68` [README.md:59-68]().

```mermaid
graph TD
    A["runTransform()"] --> B["new Function() Sandbox"]
    B --> C["Injected Globals: ast, traverse, t, config, stats, parser, generate, run"]
    C --> D["User Transform Execution"]
    D --> E["Return { code, ast, stats, logs, modified }"]

    subgraph "server/transforms/runner.js"
      A
      B
      C
      E
    end
```

Sources: `server/transforms/runner.js:19-128`, `README.md:56-68, 196-201`