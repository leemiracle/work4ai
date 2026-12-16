<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · extra page Scope Analyzer · fetched 2026-11-16 -->

# Scope Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/astViewer.js](client/js/astViewer.js)
- [img/scopeanalysis.png](img/scopeanalysis.png)

</details>



The Scope Analyzer module provides structural visibility into variable scoping, identifier bindings, reference resolution, and lexical hierarchies within the parsed Abstract Syntax Tree (AST). It acts as an analytical bridge between raw JavaScript source code, the Monaco editor instances, and the AST rendering engine, enabling developers to inspect variable lifecycles and scopes interactively.

Sources: [client/js/astViewer.js:1-208]()

---

## Scope Tree and Identifier Bindings

The scope analysis subsystem evaluates lexical environments across program boundaries. It constructs a hierarchical scope tree where each node represents a distinct scope domain (such as global, function, or block scopes). Within these scopes, identifier bindings (variables, parameters, functions, imports) and their corresponding reference sites are cataloged.

The frontend view relies on node mapping structures to manage hierarchical expansion and state tracking. As defined in `ASTViewer`, node states—including collapse/expand status, selection pointers, and unique node identifiers—are maintained via internal collections:

```javascript
// State management structures in ASTViewer
selectedNode: null,
expandedNodes: new Set(),
nodeMap: new Map(),
nodeIdCounter: 0
```

Sources: [client/js/astViewer.js:11-14]()

---

## Filtering, Search, and Spatial Indexing

To handle complex obfuscated scripts containing thousands of nodes, the analyzer incorporates search filtering and a spatial index for rapid position lookup. 

### Search Mechanics
The search feature scans AST node headers for query strings matching property values, node types, or identifier names. When a match is found, parent nodes are automatically expanded to ensure visibility, and the matching element is highlighted:

```javascript
// Search matching and automatic parent expansion logic
allHeaders.forEach(header => {
  const text = header.textContent.toLowerCase();
  if (text.includes(queryLower)) {
    this.searchMatches.push(header);
    header.classList.add('search-match');
    
    let parent = header.closest('.ast-node');
    while (parent) {
      if (parent.classList.contains('collapsed')) {
        parent.classList.remove('collapsed');
        const nodeId = parent.dataset.nodeId;
        if (nodeId) this.expandedNodes.add(nodeId);
      }
      parent = parent.parentElement?.closest('.ast-node');
    }
  }
});
```

### Spatial Indexing
For efficient cursor-to-node synchronization, the system maintains a spatial index (`_lineIndex` and `_nodesByLine`) that maps source code line and column ranges directly to AST node IDs. This avoids full tree traversals during rapid cursor movements.

Sources: [client/js/astViewer.js:33-39](), [client/js/astViewer.js:137-154]()

---

## Bidirectional Editor and AST Synchronization

Bidirectional synchronization ensures that moving the cursor in the Monaco editor highlights the corresponding node in the Scope/AST viewer, and selecting a node in the viewer reveals its location in the source code.

Live synchronization flags (`inputLiveSync` and `outputLiveSync`) control whether cursor movements automatically trigger AST position updates. Debounce timers (`_parseDebounceTimer` and `_highlightDebounceTimer`) prevent performance degradation during rapid editing or cursor navigation.

```mermaid
title "Natural Language Space to Code Entity Space - Synchronization Architecture"

graph TD
    UserCursor["User Cursor Movement"] --> EditorManager["EditorManager Component"]
    EditorManager --> ASTViewerSync["ASTViewer._syncingFromCursor"]
    ASTViewerSync --> SpatialIndex["Spatial Index _lineIndex"]
    SpatialIndex --> NodeHighlight["ASTNode Highlight & Scroll"]

    subgraph "Code Entity Space"
      ASTViewer["client/js/astViewer.js:ASTViewer"]
      InitFn["client/js/astViewer.js:init()"]
      SearchFn["client/js/astViewer.js:performSearch()"]
      IndexMap["client/js/astViewer.js:_lineIndex"]
    end

    UserCursor -.-> ASTViewer
    EditorManager -.-> InitFn
    ASTViewerSync -.-> SearchFn
    SpatialIndex -.-> IndexMap
```

Sources: [client/js/astViewer.js:15-38](), [client/js/astViewer.js:64-90]()

---

## Data Flow and Component Integration

The scope and AST analysis pipeline processes input code through initialization routines, builds spatial reference maps, and manages user interactions via search and event listeners.

```mermaid
title "Scope and AST Data Flow Pipeline"

graph TD
    InputCode["Source Code Input"] --> ParseCode["ASTViewer.updateFromCode"]
    ParseCode --> BuildTree["Generate AST & Node Map"]
    BuildTree --> SpatialMap["Build Spatial Line Index"]
    
    UserSearch["User Search Query"] --> Debounce["Search Input Debounce (150ms)"]
    Debounce --> ExecuteSearch["ASTViewer.performSearch"]
    ExecuteSearch --> ExpandParents["Auto-expand Parent AST Nodes"]
    ExpandParents --> HighlightMatch["Highlight & Scroll to Match"]

    subgraph "Code Entity Space"
      ParseAST["client/js/astViewer.js:updateFromCode"]
      SearchHandler["client/js/astViewer.js:setupSearchListeners"]
      MatchNav["client/js/astViewer.js:navigateSearch"]
    end

    ParseCode -.-> ParseAST
    Debounce -.-> SearchHandler
    ExecuteSearch -.-> MatchNav
```

Sources: [client/js/astViewer.js:64-120](), [client/js/astViewer.js:125-198]()

---

