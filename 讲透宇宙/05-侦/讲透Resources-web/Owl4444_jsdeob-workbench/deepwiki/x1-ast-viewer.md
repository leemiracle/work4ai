<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · extra page AST Viewer · fetched 2026-11-16 -->

# AST Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/astViewer.js](client/js/astViewer.js)

</details>



## Purpose and Scope

The AST Viewer module provides hierarchical rendering, spatial indexing, search capabilities, and bidirectional cursor synchronization for Abstract Syntax Trees (ASTs) generated during deobfuscation. It serves as the primary visual debugging interface for inspecting AST structures from either the input or output code panes.

The scope of this document covers the internal architecture of the `ASTViewer` object, performance optimizations (such as lazy loading and node limits), spatial index construction for cursor-to-node mapping, search functionality, and visitor template generation.

Sources: `client/js/astViewer.js:1-60`

---

## AST Viewer Architecture and State Management

The `ASTViewer` is structured as a singleton object containing state variables for tracking active AST trees, rendered nodes, selection status, and synchronization preferences. 

```mermaid
graph TD
    subgraph "Natural Language Space: AST Management"
      A["Initialization & Config"] --> B["Node Map & Indexing"]
      B --> C["Lazy Loading & Limits"]
    end

    subgraph "Code Entity Space: client/js/astViewer.js"
      A1["ASTViewer.init()"]:::codeEntity --> B1["ASTViewer.nodeMap (Map)"]:::codeEntity
      B1 --> C1["ASTViewer.MAX_RENDER_NODES"]:::codeEntity
      C1 --> D1["ASTViewer._lazyNodeData"]:::codeEntity
    end

    classDef codeEntity font-family:monospace;
```

### Key State Properties
* `ast`, `inputAst`, `outputAst`: References to the currently active, input, and output Babel AST structures (`client/js/astViewer.js:6-8`).
* `currentSource`: String indicator (`'input'` or `'output'`) tracking which AST is currently rendered (`client/js/astViewer.js:9`).
* `nodeMap`: Maps unique string identifiers to actual AST node references for O(1) lookup (`client/js/astViewer.js:13`).
* `expandedNodes`: A `Set` storing node identifiers that are currently expanded in the DOM tree (`client/js/astViewer.js:12`).

Sources: `client/js/astViewer.js:5-60`

---

## Lazy Loading and Performance Guards

Rendering deep or massive ASTs can block the main thread and exhaust DOM memory. The AST Viewer employs strict performance thresholds and a lazy-loading mechanism to keep the UI responsive.

```mermaid
graph TD
    subgraph "Natural Language Space: Performance Control"
      S1["Render Request"] --> S2["Check Node Count vs Threshold"]
      S2 -- "Exceeds MAX_RENDER_NODES" --> S3["Activate Lazy Mode"]
      S2 -- "Within Limits" --> S4["Full Render"]
      S3 --> S5["Store Unrendered Data in _lazyNodeData"]
    end

    subgraph "Code Entity Space: client/js/astViewer.js"
      E1["ASTViewer.MAX_RENDER_NODES"]:::codeEntity --> E2["ASTViewer.lazyLoadEnabled"]:::codeEntity
      E2 --> E3["ASTViewer._lazyNodeData"]:::codeEntity
    end

    classDef codeEntity font-family:monospace;
```

### Performance Limits
* `MAX_RENDER_NODES`: Hard ceiling (default `5000`) on rendered nodes before triggering safety warnings (`client/js/astViewer.js:21`).
* `MAX_RENDER_DEPTH`: Maximum recursion depth (default `50`) to prevent stack overflows on heavily nested constructs (`client/js/astViewer.js:22`).
* `lazyLoadThreshold`: Node count threshold (default `1000`) that switches rendering into lazy mode (`client/js/astViewer.js:29`). When active, nodes deeper than `lazyLoadDepth` (`3`) store their payload in `_lazyNodeData` and are populated on user expansion (`client/js/astViewer.js:28-31`).

Sources: `client/js/astViewer.js:20-32`

---

## Spatial Index and Cursor Synchronization

To link the Monaco editor cursor position with the AST view, `ASTViewer` builds a spatial index (`_lineIndex` and `_nodesByLine`) mapping line and column ranges to specific AST node identifiers.

```mermaid
graph TD
    subgraph "Natural Language Space: Spatial Indexing"
      MI["Editor Cursor Position Change"] --> SI["Query _lineIndex Spatial Map"]
      SI --> SN["Locate Corresponding AST Node ID"]
      SN --> SC["Synchronize and Highlight AST Node"]
    end

    subgraph "Code Entity Space: client/js/astViewer.js"
      MI1["EditorManager cursor event"]:::codeEntity --> SI1["ASTViewer._lineIndex"]:::codeEntity
      SI1 --> SN1["ASTViewer._nodesByLine"]:::codeEntity
      SN1 --> SC1["ASTViewer.inputLiveSync / outputLiveSync"]:::codeEntity
    end

    classDef codeEntity font-family:monospace;
```

### Cursor Synchronization Flow
* `init()` hooks event listeners and checks initial editor states (`client/js/astViewer.js:64-90`).
* `inputLiveSync` and `outputLiveSync` flags control whether cursor movements in the editor automatically focus and highlight the corresponding node in the active AST (`client/js/astViewer.js:15-18`).
* Debounce timers (`_highlightDebounceTimer`) prevent excessive re-indexing or rapid DOM reflows during fast navigation (`client/js/astViewer.js:37-38`).

Sources: `client/js/astViewer.js:33-90`

---

## Search and Navigation

The search subsystem allows users to query AST node properties, types, and inline values in real-time.

```mermaid
graph TD
    subgraph "Natural Language Space: Search & Match"
      Q1["User Types Query"] --> Q2["Debounced Input Event"]
      Q2 --> Q3["Traverse DOM Headers (.ast-node-header)"]
      Q3 --> Q4["Populate searchMatches Array"]
      Q4 --> Q5["Expand Parent Nodes & Scroll to Match"]
    end

    subgraph "Code Entity Space: client/js/astViewer.js"
      R1["ASTViewer.setupSearchListeners()"]:::codeEntity --> R2["ASTViewer.performSearch()"]:::codeEntity
      R2 --> R3["ASTViewer.searchMatches"]:::codeEntity
      R3 --> R4["ASTViewer.navigateSearch()"]:::codeEntity
      R4 --> R5["ASTViewer.highlightCurrentMatch()"]:::codeEntity
    end

    classDef codeEntity font-family:monospace;
```

### Search Functions
* `setupSearchListeners()`: Attaches debounced input handlers and keydown triggers (Enter for next/previous, Escape to clear) (`client/js/astViewer.js:93-120`).
* `performSearch(query)`: Iterates over `.ast-node-header` elements, checks for string matches, expands parent DOM nodes automatically if collapsed, and stores results in `searchMatches` (`client/js/astViewer.js:125-164`).
* `navigateSearch(direction)`: Cycles through `searchMatches` indices and triggers `highlightCurrentMatch()` to scroll the target node into view (`client/js/astViewer.js:169-198`).
* `clearSearch()`: Resets all match highlights and clears search state arrays (`client/js/astViewer.js:203-208`).

Sources: `client/js/astViewer.js:93-208`

---

