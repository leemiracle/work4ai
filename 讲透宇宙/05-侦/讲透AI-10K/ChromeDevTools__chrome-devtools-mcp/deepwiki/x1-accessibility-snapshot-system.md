<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · extra page Accessibility Snapshot System · fetched 2026-11-19 -->

# Accessibility Snapshot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TextSnapshot.ts](src/TextSnapshot.ts)
- [src/formatters/SnapshotFormatter.ts](src/formatters/SnapshotFormatter.ts)
- [src/utils/polyfill.ts](src/utils/polyfill.ts)
- [tests/formatters/snapshotFormatter.test.js.snapshot](tests/formatters/snapshotFormatter.test.js.snapshot)
- [tests/formatters/snapshotFormatter.test.ts](tests/formatters/snapshotFormatter.test.ts)
- [tests/tools/snapshot.test.ts](tests/tools/snapshot.test.ts)

</details>



## Purpose and Scope

The Accessibility Snapshot System creates structured representations of web pages using Chrome's Accessibility API and assigns stable unique identifiers (UIDs) to elements. These snapshots enable AI agents to target specific page elements for interaction without relying on brittle CSS selectors or XPath expressions. The system translates the accessibility tree into a human-readable text format, supporting both compact and verbose modes, and integrates with DevTools selection state.

**Sources:** [src/formatters/SnapshotFormatter.ts:10-15](), [src/TextSnapshot.ts:17-30]()

## Snapshot Data Model

The system uses the `TextSnapshot` class to encapsulate the tree state and `TextSnapshotNode` for individual nodes.

```mermaid
classDiagram
    class TextSnapshot {
        +TextSnapshotNode root
        +Map~string, TextSnapshotNode~ idToNode
        +string snapshotId
        +string? selectedElementUid
        +boolean hasSelectedElement
        +boolean verbose
        +create(page, options) static
        +resolveCdpElementId(cdpBackendNodeId) string?
    }
    
    class TextSnapshotNode {
        +string id
        +number? backendNodeId
        +string? loaderId
        +TextSnapshotNode[] children
        +string? role
        +string? name
        +string? value
        +boolean? disabled
        +boolean? focused
        +boolean? checked
        +elementHandle() Promise~ElementHandle|null~
    }
    
    TextSnapshot "1" --> "1" TextSnapshotNode : root
    TextSnapshot "1" --> "*" TextSnapshotNode : idToNode map
    TextSnapshotNode "1" --> "*" TextSnapshotNode : children
```

**Key Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `root` | `TextSnapshotNode` | The root of the accessibility tree [src/TextSnapshot.ts:24]() |
| `idToNode` | `Map<string, TextSnapshotNode>` | Fast lookup map for resolving UIDs to nodes [src/TextSnapshot.ts:25]() |
| `snapshotId` | `string` | Unique identifier for the snapshot session [src/TextSnapshot.ts:26]() |
| `selectedElementUid` | `string?` | UID of element currently selected in DevTools [src/TextSnapshot.ts:27]() |
| `verbose` | `boolean` | Flag indicating if non-interactive nodes are included [src/TextSnapshot.ts:29]() |

**Sources:** [src/TextSnapshot.ts:17-45](), [src/types.js:15-27]()

## Snapshot Creation and Formatting

The `TextSnapshot` class handles tree generation and UID assignment, while `SnapshotFormatter` handles the presentation layer.

### Creation and Formatting Flow

```mermaid
sequenceDiagram
    participant Tool as take_snapshot Tool
    participant TS as TextSnapshot
    participant Page as McpPage
    participant Formatter as SnapshotFormatter
    
    Tool->>TS: create(page, {verbose})
    TS->>Page: pptrPage.accessibility.snapshot()
    Page-->>TS: SerializedAXNode Tree
    TS->>TS: assignIds(node)
    Note over TS: Assigns stable UIDs based on loaderId + backendNodeId
    TS->>TS: insertExtraNodes()
    Note over TS: Injects custom handles from in-page tools
    TS-->>Tool: TextSnapshot Instance
    
    Tool->>Formatter: new SnapshotFormatter(snapshot)
    Formatter->>Formatter: toString()
    Note over Formatter: Recursive #formatNode traversal
    Formatter-->>Tool: Formatted Text String
```

**Sources:** [src/TextSnapshot.ts:47-62](), [src/TextSnapshot.ts:73-110](), [src/formatters/SnapshotFormatter.ts:17-33]()

### Verbose vs. Compact Modes
- **Compact (Default)**: Uses `interestingOnly: true` in the CDP accessibility snapshot. This filters out presentational and structural nodes that don't contribute to the interactive tree, significantly saving tokens. [src/TextSnapshot.ts:55-59]()
- **Verbose**: Includes the full tree (`interestingOnly: false`). If a DevTools-selected element is missing from a compact snapshot, the `SnapshotFormatter` prepends a warning note suggesting a verbose snapshot. [src/TextSnapshot.ts:55-59](), [src/formatters/SnapshotFormatter.ts:22-29]()

**Sources:** [src/TextSnapshot.ts:55-59](), [src/formatters/SnapshotFormatter.ts:22-29]()

## UID Assignment and Stability

The system ensures UIDs remain stable across multiple snapshots to prevent AI agents from losing track of elements after navigations or DOM mutations.

### UID Generation Strategy
1. **Unique Backend Key**: Combines `loaderId` and `backendNodeId` to create a globally unique identifier for the node within the browser session. [src/TextSnapshot.ts:78]()
2. **ID Mapping Persistence**: `McpPage` maintains a `uniqueBackendNodeIdToMcpId` map. If a node with the same unique key is encountered again, its previous MCP ID is reused. [src/TextSnapshot.ts:79-87](), [src/McpPage.ts:119]()
3. **ID Format**: New IDs are generated as `${snapshotId}_${idCounter++}`. [src/TextSnapshot.ts:85]()
4. **Cleanup**: After snapshotting, the system removes keys from the persistence map that were not seen in the current tree, preventing memory leaks. [src/TextSnapshot.ts:142-146]()

**Sources:** [src/TextSnapshot.ts:73-90](), [src/TextSnapshot.ts:142-146](), [src/McpPage.ts:119]()

## Formatting Implementation

The `SnapshotFormatter` performs a recursive traversal of the tree, generating an indented text representation.

### Attribute Mapping
The formatter maps internal boolean properties to descriptive strings to make them more readable for AI agents. If a boolean property like `disabled` is true, it appends both the state (`disabled`) and the capability (`disableable`).
- `disabled` -> `disableable` [src/formatters/SnapshotFormatter.ts:184]()
- `expanded` -> `expandable` [src/formatters/SnapshotFormatter.ts:185]()
- `focused` -> `focusable` [src/formatters/SnapshotFormatter.ts:186]()
- `selected` -> `selectable` [src/formatters/SnapshotFormatter.ts:187]()

### Example Output
```text
uid=1_1 root "My App"
  uid=1_2 button "Submit" disableable disabled
  uid=1_3 textbox "Username" value="guest" focusable focused [selected in the DevTools Elements panel]
```

**Sources:** [src/formatters/SnapshotFormatter.ts:39-55](), [src/formatters/SnapshotFormatter.ts:183-188](), [tests/formatters/snapshotFormatter.test.ts:44-50]()

## Element Resolution for Input Tools

Input tools (e.g., `click`, `type_text`, `hover`) resolve the snapshot-provided `uid` back to a live Puppeteer `ElementHandle`.

```mermaid
graph TD
    subgraph "ToolExecution"
        UID["Input Param: uid='1_3'"]
    end
    
    subgraph "McpPageState"
        Page["McpPage"]
        TS["TextSnapshot (textSnapshot field)"]
    end
    
    subgraph "ResolutionPipeline"
        GetPage["context.getSelectedMcpPage()"]
        MapLookup["Page.textSnapshot.idToNode.get(uid)"]
        LiveHandle["node.elementHandle()"]
    end
    
    UID --> GetPage
    GetPage --> MapLookup
    MapLookup --> LiveHandle
    LiveHandle --> Action["Puppeteer Action (e.g. pptrPage.click())"]
```

### Resolution Logic
The `McpPage` provides `getElementByUid(uid)`, which retrieves the node from the stored `textSnapshot.idToNode` map and calls the `elementHandle()` factory. [src/McpPage.ts:118](), [src/McpPage.ts:251-257](). The `elementHandle` is an asynchronous function that returns the live reference to the browser element. [src/types.js:25]()

**Sources:** [src/McpPage.ts:118-120](), [src/McpPage.ts:251-257](), [src/types.js:25]()

## Integration with DevTools Selection

The snapshot system tracks the element currently selected in the Chrome DevTools Elements panel.

1. **Detection**: During snapshot creation, the system retrieves `cdpBackendNodeId` from `DevToolsData` (which is populated via the `UniverseManager`). [src/TextSnapshot.ts:133-134]()
2. **Resolution**: It resolves this backend ID to the corresponding MCP `uid` by traversing the snapshot tree. [src/TextSnapshot.ts:136-138](), [src/TextSnapshot.ts:151-168]()
3. **Annotation**: The `SnapshotFormatter` appends ` [selected in the DevTools Elements panel]` to the line representing that specific node during stringification. [src/formatters/SnapshotFormatter.ts:45-47]()

**Sources:** [src/TextSnapshot.ts:133-140](), [src/TextSnapshot.ts:151-168](), [src/formatters/SnapshotFormatter.ts:45-47]()

## Summary of Key Classes and Functions

| Entity | Location | Role |
|--------|----------|------|
| `TextSnapshot` | `src/TextSnapshot.ts` | Orchestrates tree capture, stable ID assignment, and extra node insertion. [src/TextSnapshot.ts:17]() |
| `SnapshotFormatter` | `src/formatters/SnapshotFormatter.ts` | Generates string/JSON representations of the accessibility tree. [src/formatters/SnapshotFormatter.ts:10]() |
| `assignIds` | `src/TextSnapshot.ts` | Internal function that maps CDP backend IDs to stable MCP UIDs. [src/TextSnapshot.ts:73]() |
| `insertExtraNodes` | `src/TextSnapshot.ts` | Injects DOM nodes (e.g. from 3P tools) into the accessibility tree by finding closest ancestors. [src/TextSnapshot.ts:173]() |
| `McpPage.textSnapshot` | `src/McpPage.ts` | Stores the last captured snapshot for UID-to-element resolution. [src/McpPage.ts:118]() |

**Sources:** [src/TextSnapshot.ts:17](), [src/formatters/SnapshotFormatter.ts:10](), [src/TextSnapshot.ts:73](), [src/TextSnapshot.ts:173](), [src/McpPage.ts:118]()

---

