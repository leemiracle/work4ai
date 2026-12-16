<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · extra page Canvas Interaction Internals · fetched 2026-11-12 -->

# Canvas Interaction Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- apps/web/src/components/agent/attachmentList.vue
- apps/web/src/components/agent/attachmentPreview.vue
- apps/web/src/components/agent/textAttachments.ts
- apps/web/src/lib/canvasShortcuts.ts
- apps/web/src/pages/workspace/canvasFile.ts
- apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts
- apps/web/src/pages/workspace/panels/canvas/canvasHost.vue
- apps/web/src/pages/workspace/panels/canvas/components/canvasMenu.vue
- apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue
- apps/web/src/pages/workspace/panels/canvas/index.vue
- apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts
- apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts

</details>



This page details the implementation of the canvas interaction layer in the Toonflow web frontend (`apps/web`), focusing on clipboard operations, keyboard shortcut management, selection layout helpers, canvas query engines, transaction history with undo/redo batching, node/canvas menus, file drop/import, `canvasFile` persistence, and the patched `vue-flow` core behaviors.

---

## 1. Clipboard & IndexedDB Serialization

Clipboard operations for nodes and edges are managed by `apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts`. Rather than relying solely on text strings, Toonflow uses an IndexedDB database named `toonflow.nodeClipboard` to store complete node configurations and edge connections while emitting a unique command URI string (`toonflow:paste-node:<uuid>`) to the system clipboard.

```mermaid
graph TD
    copyNodesToClipboard["copyNodesToClipboard()"] --> jsonStringify["JSON.parse(JSON.stringify(nodes))"]
    jsonStringify --> stripFields["Strip runtime fields (computedPosition, handleBounds, selected)"]
    stripFields --> openClipboardDatabase["openClipboardDatabase()"]
    openClipboardDatabase --> storeSnapshot["Store snapshot at 'latest' with command URI"]
    storeSnapshot --> writeClipboardText["writeClipboardData() / writeClipboardText(command)"]
    
    sub5["Code Entity Space"]
    style copyNodesToClipboard fill:none
    style openClipboardDatabase fill:none
    style writeClipboardText fill:none
```
Sources: `apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts`

### Key Implementation Details
* **Database Management**: `openClipboardDatabase()` initializes and opens the `toonflow.nodeClipboard` IndexedDB store [apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts:10-17]().
* **Snapshot Filtering**: `copyNodesToClipboard()` serializes selected nodes and internal edges, filtering out volatile runtime properties such as `computedPosition`, `handleBounds`, `selected`, `dimensions`, `resizing`, `dragging`, and `events` [apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts:39-57]().
* **Cross-Project File Guards**: `readClipboardNodes()` verifies that any referenced workspace files belong to the active project directory, throwing an error if a user attempts to cross-paste file dependencies across different projects [apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts:92-96]().

Sources: `apps/web/src/pages/workspace/panels/canvas/nodeClipboard.ts`

---

## 2. Keyboard Shortcuts & Event Mapping

Keyboard shortcuts are centralized in `apps/web/src/lib/canvasShortcuts.ts`. The module provides normalization routines, modifier detection (`Ctrl`, `Alt`, `Shift`, `Meta`), and event matcher bindings for actions such as grouping, panning, zooming, node creation, copying, pasting, and undo/redo operations.

### Shortcut Definitions & Normalization
* **Default Shortcuts**: Defined in `defaultCanvasShortcuts`, mapping logical actions like `group`, `arrange`, `zoomIn`, and `fitView` to platform-aware modifier combinations (e.g., `Meta` on macOS, `Ctrl` on Windows/Linux) [apps/web/src/lib/canvasShortcuts.ts:1-26]().
* **Normalization**: `normalizeShortcut()` validates key bindings, checks for duplicate modifiers, and standardizes shortcut strings [apps/web/src/lib/canvasShortcuts.ts:70-83]().
* **Event Matching**: `shortcutMatches()` inspects incoming `KeyboardEvent` streams to determine if they trigger a configured canvas action [apps/web/src/lib/canvasShortcuts.ts:104-106]().

Sources: `apps/web/src/lib/canvasShortcuts.ts`

---

## 3. Selection, Arrangement & File Drop Helpers

Selection processing, automatic layout arrangement, and drag-and-drop file imports are implemented in `apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts`, `arrangeSelection.ts`, and `selectionNodes.ts`.

### File Drop & Import Pipelines
* **File Drag Validation**: `isCanvasFileDrag()` inspects `DataTransfer` types for `application/toonflow-asset` or standard file drops [apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts:62-64]().
* **Drop Processing**: `dropCanvasFiles()` reads asset blobs or dropped OS files and dispatches them to `importCanvasFiles()` [apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts:73-90]().
* **Node Generation from Files**: `importCanvasFiles()` maps dropped image, audio, video, or text files to corresponding remote node components (`remote-imageNode`, `remote-textNode`, etc.) and adds them to the Vue Flow instance [apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts:92-124]().

Sources: `apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts`, `apps/web/src/pages/workspace/panels/canvas/arrangeSelection.ts`

---

## 4. Canvas Queries & Data Projections

Agent interactions with the canvas are mediated by query utilities in `apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts`. This module projects node trees, edges, and viewport states safely to prevent excessive memory consumption or circular JSON references.

### Safeguards and Limits
* **JSON Size Bounding**: `jsonSize()` recursively evaluates memory footprint and enforces hard byte limits (e.g., 64KB response thresholds) [apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts:18-58]().
* **Value Projection**: `projectValue()` truncates excessively deep nested objects, oversized strings, and circular references while providing pagination and offset markers [apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts:61-123]().
* **Read Tool Routing**: Restricts tool execution to safe read methods defined in `readNames` (e.g., `getCanvas`, `findCanvasNodes`, `getCanvasNodes`, `getCanvasEdges`, `getNodeTools`) [apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts:13-16]().

Sources: `apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts`

---

## 5. History & Undo/Redo Batching

The history engine in `apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts` provides transactional undo/redo capabilities with automatic debouncing, revision tracking, and node event synchronization.

```mermaid
graph TD
    userMutation["User Action / Mutation"] --> recordDebounce["record() / commit() (debounced)"]
    recordDebounce --> captureSnapshot["capture() CanvasSnapshot"]
    captureSnapshot --> pushStack["Push to snapshots stack (max 101 steps)"]
    
    undoAction["undo() / redo()"] --> restoreFunc["restore(index)"]
    restoreFunc --> emitNodeEvents["Emit 'save' and 'delete' via useNodeEvent()"]
    emitNodeEvents --> updateFlow["flow.setNodes() / flow.setEdges()"]
    updateFlow --> nextTickCheck["nextTick() & revision validation"]
    
    sub5["Code Entity Space"]
    style userMutation fill:none
    style recordDebounce fill:none
    style restoreFunc fill:none
    style emitNodeEvents fill:none
    style updateFlow fill:none
```
Sources: `apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts`

### Snapshot Management & Restoration
* **History Depth**: Retains up to 101 steps of structural canvas snapshots; internal node states, media generation outputs, and external files are kept separate from structural undo history [apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts:40-41]().
* **Node Event Dispatch**: During history rollback (`restore()`), the engine dispatches `save` and `delete` lifecycle events to affected nodes using `useNodeEvent()` [apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts:71-74]().
* **Drag Grouping**: `onNodeDragStart` and `onNodeDragStop` group node-dragging motions into single atomic history checkpoints [apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts:146-162]().

Sources: `apps/web/src/pages/workspace/panels/canvas/useCanvasHistory.ts`

---

## 6. Node Menus & Canvas File Persistence

Canvas menus and file operations are handled by `apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue`, `canvasMenu.vue`, and `apps/web/src/pages/workspace/canvasFile.ts`.

### Menus & Persistence Mechanics
* **Node Context Menus**: `nodeMenu.vue` manages contextual operations like creating selection duplicates, aligning/arranging selected nodes horizontally or vertically, and cleaning up deleted nodes [apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue:33-53]().
* **Canvas Menu & Project Name**: `canvasMenu.vue` handles renaming workspace project names, triggering canvas picker directory trees, and displaying provider credit balances [apps/web/src/pages/workspace/panels/canvas/components/canvasMenu.vue:3-58]().
* **Canvas File Validation**: `isCanvasFile()` reads the header bytes of workspace JSON files to confirm the presence of the `{ toonflowCanvas: true }` marker flag [apps/web/src/pages/workspace/canvasFile.ts:27-52]().

Sources: `apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue`, `apps/web/src/pages/workspace/panels/canvas/components/canvasMenu.vue`, `apps/web/src/pages/workspace/canvasFile.ts`

---

## 7. Patched Vue-Flow Core & Multi-Canvas Hosting

Toonflow applies targeted patches to the upstream Vue Flow library via `patches/vueFlowCore.patch`, while `apps/web/src/pages/workspace/panels/canvas/canvasHost.vue` coordinates multiple concurrent canvas instances and background tabs.

### Multi-Canvas Hosting
* **Instance Management**: `canvasHost.vue` maintains an active map of canvas panel instances (`instances`) indexed by runtime keys [apps/web/src/pages/workspace/panels/canvas/canvasHost.vue:38-40]().
* **Canvas Activation**: `ensureCanvas()` reads json canvas documents dynamically from workspace files, validating viewport coordinates and node structures before instantiating active panels [apps/web/src/pages/workspace/panels/canvas/canvasHost.vue:77-95]().
* **Patched Core**: Upstream `vue-flow` behaviors are modified via patch files to correct multi-selection bounds calculation, custom CSS scaling offsets, and background tab lifecycle preservation.

Sources: `apps/web/src/pages/workspace/panels/canvas/canvasHost.vue`, `patches/vueFlowCore.patch`

---

