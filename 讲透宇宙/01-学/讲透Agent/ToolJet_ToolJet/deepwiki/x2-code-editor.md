<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · extra page Code Editor · fetched 2026-11-13 -->

# Code Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/icons/widgets/fileButton.jsx](frontend/assets/images/icons/widgets/fileButton.jsx)
- [frontend/src/AppBuilder/CodeBuilder/utils.js](frontend/src/AppBuilder/CodeBuilder/utils.js)
- [frontend/src/AppBuilder/CodeEditor/CodeHinter.jsx](frontend/src/AppBuilder/CodeEditor/CodeHinter.jsx)
- [frontend/src/AppBuilder/CodeEditor/CodehinterOverlayTriggers.jsx](frontend/src/AppBuilder/CodeEditor/CodehinterOverlayTriggers.jsx)
- [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx](frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx)
- [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx](frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx)
- [frontend/src/AppBuilder/CodeEditor/SearchBox.jsx](frontend/src/AppBuilder/CodeEditor/SearchBox.jsx)
- [frontend/src/AppBuilder/CodeEditor/SearchBox.scss](frontend/src/AppBuilder/CodeEditor/SearchBox.scss)
- [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx](frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx)
- [frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js](frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js)
- [frontend/src/AppBuilder/CodeEditor/styles.scss](frontend/src/AppBuilder/CodeEditor/styles.scss)
- [frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js](frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Runjs/Runjs.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/Runjs/Runjs.jsx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Runpy.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/Runpy.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/CustomComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/CustomComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Elements/Code.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Elements/Code.jsx)
- [frontend/src/AppBuilder/_hooks/useStableCallback.ts](frontend/src/AppBuilder/_hooks/useStableCallback.ts)
- [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js](frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js)
- [frontend/src/_components/Portal/Portal.jsx](frontend/src/_components/Portal/Portal.jsx)
- [frontend/src/_helpers/codehinterPortalDimensions.js](frontend/src/_helpers/codehinterPortalDimensions.js)
- [frontend/src/_hooks/use-portal.jsx](frontend/src/_hooks/use-portal.jsx)
- [frontend/src/modules/workflows/pages/WorkflowEditorPage/context.js](frontend/src/modules/workflows/pages/WorkflowEditorPage/context.js)

</details>



The Code Editor is a core system within ToolJet that provides JavaScript expression editing capabilities across the application. It serves as the primary interface for writing, validating, and executing code in contexts such as component properties, query transformations, event handlers, and dedicated JavaScript/Python code blocks.

## Architecture Overview

The Code Editor system is built on [CodeMirror 6](https://codemirror.net/) and is integrated with ToolJet's reactive state management. It consists of several specialized components that handle single-line inputs, multi-line scripts, and real-time evaluation.

### Component Relationship Diagram
This diagram bridges the "Natural Language Space" (User UI concepts) to the "Code Entity Space" (internal components and stores).

```mermaid
graph TD
    subgraph "Editor Components"
        CH["CodeHinter (Main Wrapper)"]
        SLCE["SingleLineCodeEditor"]
        MLCE["MultiLineCodeEditor"]
        PB["PreviewBox"]
    end

    subgraph "Logic & Extensions"
        AC["autocompleteExtensionConfig.js"]
        RR["utils.js (resolveReferences)"]
        KH["useQueryPanelKeyHooks"]
    end

    subgraph "State Management"
        Store["Zustand Store (useStore)"]
        RS["resolvedStore slice"]
        WS["workflowStore"]
    end

    CH --> SLCE
    CH --> MLCE
    SLCE --> PB
    SLCE --> AC
    MLCE --> AC
    SLCE --> RR
    PB --> RR
    
    AC --> Store
    RR --> Store
    KH --> Store
    AC --> WS
    Store --> RS
```

Sources:
- [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:52-117]()
- [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:59-151]()
- [frontend/src/AppBuilder/CodeEditor/CodeHinter.jsx:16-22]()
- [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js:59-165]()

## Core Components

### SingleLineCodeEditor
Used for property fields in the Inspector panel. It is optimized for compact expressions and includes a "bridge" mode to switch between raw values and JavaScript mode (FX).

- **Implementation**: Uses `CodeMirror` with `javascript` language support [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:7-8]().
- **Context Awareness**: Injects `cellValue` and `rowData` when used within Table columns or ListViews by checking `TableColumnContext` and traversing the ancestor chain via `findNearestSubcontainerAncestor` [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:64-93]().
- **Evaluation**: Integrates `PreviewBox` for immediate feedback [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:3-3]().

### MultiLineCodeEditor
Used for RunJS, RunPy, and query transformations. It supports multiple languages and advanced editor features.

- **Language Support**: Supports `javascript`, `python`, `sql`, `jsx`, and `css` via the `langSupport` map [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:33-39]().
- **Features**: Includes line wrapping, line numbers, and a custom search panel integration [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:41-54]().
- **Search**: Implements `handleSearchPanel` for in-editor text searching, utilizing the `@codemirror/search` extension [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:23-24]().

### PreviewBox
A dedicated component for live evaluation of expressions.

- **Data Flow**: Takes `currentValue`, resolves it via `resolveReferences`, and displays the result [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:119-127]().
- **Data Sanitization**: Implements `sanitizeLargeDataset` to prevent UI lag when resolving objects larger than 5KB. For large arrays, it only shows the first element and a count of hidden items [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:24-117]().
- **Type Visualization**: Uses `@textea/json-viewer` for structured object/array inspection [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:12-12]().

Sources:
- [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:7-93]()
- [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:33-54]()
- [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:24-152]()

## Reference Resolution and Autocomplete

ToolJet uses a custom resolution engine to bridge the "Natural Language" references (e.g., `{{components.text1.text}}`) to the internal "Code Entity" state.

### Resolution Logic
The `resolveReferences` function evaluates expressions against the current application state, including `globals`, `secrets`, and `customVariables` [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:189-194]().

- **Execution Scope**: Injects `components`, `queries`, `globals`, `variables`, and `constants` into the evaluation scope.
- **Security**: Filters out circular references using `hasCircularDependency` and prevents direct query execution calls like `.run()` during resolution to avoid unintended side effects [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:168-173]().

### Autocomplete System
The `autocompleteExtensionConfig.js` manages suggestions by scanning the `resolvedStore`.

- **Hint Generation**: `generateHints` maps raw state data to CodeMirror completion objects, providing labels, types, and sections [frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js:105-140]().
- **Ranking**: Suggestions are ordered by relevance: Context hints (rank 0) → Row-scoped components (rank 0.5) → Regular suggestions (rank 1) → JS Methods (rank 2) [frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js:130-139]().
- **Caching**: The `codeHinterSlice` maintains a `_contextHintsCache` outside of the Zustand state to avoid "object not extensible" errors during rapid updates [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js:21-22]().

Sources:
- [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:189-212]()
- [frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js:105-212]()
- [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js:21-165]()

## The CodeHinter Overlay System

For complex scripts, ToolJet provides a "Portal" mode that opens the editor in a draggable, resizable modal.

- **Portal Trigger**: Managed by the `usePortal` hook which renders the editor into a `ReactPortal` [frontend/src/_hooks/use-portal.jsx:35-61]().
- **Draggable UI**: Uses `react-rnd` (React Resizable and Draggable) to allow users to move and resize the code editor overlay [frontend/src/_components/Portal/Portal.jsx:178-200]().
- **Persistence**: Remembers editor dimensions across sessions using `writeCodehinterPopupEditorDimensions` and `readCodehinterPopupEditorDimensions` [frontend/src/AppBuilder/CodeEditor/CodeHinter.jsx:68-70](), [frontend/src/_components/Portal/Portal.jsx:95-98]().
- **AI Integration**: Provides a "Generate code" button in the portal header for specific components like `Runjs` and `transformation` when `isCopilotEnabled` is true [frontend/src/_components/Portal/Portal.jsx:106-139]().

### Keybindings
The `useQueryPanelKeyHooks` provides standard IDE shortcuts within the editor.
- `Mod-Enter`: Runs the current query via `runQueryOnShortcut` [frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js:32-35]().
- `Mod-Shift-Enter`: Previews the current query via `previewQueryOnShortcut` [frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js:37-40]().

Sources:
- [frontend/src/_hooks/use-portal.jsx:4-61]()
- [frontend/src/_components/Portal/Portal.jsx:178-200]()
- [frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js:7-48]()

## Data Flow Diagram

The following diagram illustrates how user input in the Code Editor is processed through the resolution engine to produce a live preview.

```mermaid
graph LR
    subgraph "Input Layer"
        UI["User Typed: {{queries.get_data.data[0].name}}"]
    end

    subgraph "Processing Layer"
        Parse["removeNestedDoubleCurlyBraces()"]
        Resolve["resolveReferences()"]
        Coerce["computeCoercion()"]
    end

    subgraph "Entity Layer (Zustand)"
        RS["resolvedStore.modules"]
        Exposed["exposedValues.queries"]
    end

    UI --> Parse
    Parse --> Resolve
    Resolve --> RS
    RS --> Exposed
    Exposed --> Coerce
    Coerce --> Result["Result: 'John Doe'"]
    Result --> PB["PreviewBox Display"]
```

Sources:
- [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:189-212]()
- [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js:86-107]()
- [frontend/src/AppBuilder/CodeEditor/utils.js]()

---

