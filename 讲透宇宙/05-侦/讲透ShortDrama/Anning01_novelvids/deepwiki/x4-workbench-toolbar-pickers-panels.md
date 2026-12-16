<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · extra page Workbench Toolbar, Pickers & Panels · fetched 2026-11-12 -->

# Workbench Toolbar, Pickers & Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md
- docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md
- docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md
- web/src/features/workbench/components/MediaLibraryPicker.spec.ts
- web/src/features/workbench/components/MediaLibraryPicker.vue
- web/src/features/workbench/components/WorkbenchMediaResultState.vue
- web/src/features/workbench/components/WorkbenchNodeFrame.spec.ts
- web/src/features/workbench/components/WorkbenchSelect.vue
- web/src/features/workbench/components/WorkbenchToolbar.spec.ts
- web/src/features/workbench/components/WorkbenchToolbar.vue
- web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts
- web/src/features/workbench/components/assetTypePresentation.ts
- web/src/features/workbench/config/nodeCapabilities.test.ts
- web/src/features/workbench/config/nodeCapabilities.ts
- web/src/features/workbench/interaction/selectionAutoPan.ts
- web/src/features/workbench/nodes/NoteNode.vue
- web/src/features/workbench/nodes/SectionNode.vue
- web/src/features/workbench/nodes/VideoResultNode.vue
- web/src/features/workbench/store/workbenchPersistence.test.ts

</details>



This page details the implementation of the Workbench's interactive elements, including the main toolbar, media library pickers, the prompt editor panel, and various UI components like the node frame and custom select dropdowns. It covers their functionality, data flow, and integration within the Vue Flow-based creative canvas.

## Workbench Toolbar

The `WorkbenchToolbar.vue` component [web/src/features/workbench/components/WorkbenchToolbar.vue:1-224]() provides a central control panel for common actions within the creative canvas. It includes buttons for adding various node types, uploading media, and performing canvas-level operations like undo/redo, copy/paste, and auto-arrangement.

### Add Node Menu

The "Add Node" menu, triggered by a `Plus` icon, allows users to create new nodes on the canvas. The available node types include:
- **Assets**: `addAsset` [web/src/features/workbench/components/WorkbenchToolbar.vue:100]()
- **Shots (Video)**: `addShot` [web/src/features/workbench/components/WorkbenchToolbar.vue:101]()
- **Notes**: `addNote` [web/src/features/workbench/components/WorkbenchToolbar.vue:102]()
- **Watermarks**: `addWatermark` [web/src/features/workbench/components/WorkbenchToolbar.vue:103]() (conditionally enabled by `watermarkEnabled` prop [web/src/features/workbench/components/WorkbenchToolbar.vue:35]())
- **Video Composers**: `addComposer` [web/src/features/workbench/components/WorkbenchToolbar.vue:104]() (conditionally enabled by `composerEnabled` prop [web/src/features/workbench/components/WorkbenchToolbar.vue:36]())

The menu also provides direct upload options for images, videos, and audio files. These use hidden `<input type="file">` elements [web/src/features/workbench/components/WorkbenchToolbar.vue:184-186]() to handle file selection and emit `uploadImage`, `uploadVideo`, or `uploadAudio` events [web/src/features/workbench/components/WorkbenchToolbar.vue:117-120]() with the selected files.

The menu's open/close state is managed by `addMenuOpen` [web/src/features/workbench/components/WorkbenchToolbar.vue:63]() and controlled by `toggleAddMenu` [web/src/features/workbench/components/WorkbenchToolbar.vue:70](). It includes accessibility features like `aria-haspopup`, `aria-expanded`, and focus management [web/src/features/workbench/components/WorkbenchToolbar.vue:72-74]().

### Canvas Operations

The toolbar includes buttons for:
- **Undo/Redo**: `canUndo` [web/src/features/workbench/components/WorkbenchToolbar.vue:28]() and `canRedo` [web/src/features/workbench/components/WorkbenchToolbar.vue:29]() props control their enabled state.
- **Copy/Paste**: `canCopy` [web/src/features/workbench/components/WorkbenchToolbar.vue:31]() and `canPaste` [web/src/features/workbench/components/WorkbenchToolbar.vue:32]() props.
- **Delete Selection**: `hasSelection` [web/src/features/workbench/components/WorkbenchToolbar.vue:30]() prop.
- **Auto-Arrange Layout**: Emits an `auto-arrange` event [web/src/features/workbench/components/WorkbenchToolbar.vue:56]().
- **Run Selected Configuration**: The main action button, whose text and enabled state are determined by the `runState` prop [web/src/features/workbench/components/WorkbenchToolbar.vue:34]() and `workbenchCapabilities` [web/src/features/workbench/execution/workbenchCapabilities.ts]().

The toolbar's behavior and appearance are designed to align with the reference implementation, including button sizes, tooltips, and disabled states [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:204-207]().

### Toolbar State Management

The `WorkbenchToolbar` component receives various props to control the enabled/disabled state of its buttons, reflecting the current state of the canvas and user selection. For example, `canUndo`, `canRedo`, `hasSelection`, `canCopy`, `canPaste`, and `canCreateSection` directly influence button interactivity [web/src/features/workbench/components/WorkbenchToolbar.vue:28-33](). The `runState` prop [web/src/features/workbench/components/WorkbenchToolbar.vue:34]() is crucial for determining the primary "Run" button's text and availability, based on the selected nodes and their execution capabilities [web/src/features/workbench/execution/workbenchCapabilities.ts]().

The `WorkbenchToolbar.spec.ts` file [web/src/features/workbench/components/WorkbenchToolbar.spec.ts:1-85]() contains tests verifying the correct rendering of menu items, file input behavior, and emission of actions like `auto-arrange`.

#### Toolbar Actions Diagram

```mermaid
graph TD
    A[User Interaction] --> B{WorkbenchToolbar.vue}
    B -- "addAsset, addShot, addNote, addWatermark, addComposer" --> C[emit Add Node Event]
    B -- "uploadImage, uploadVideo, uploadAudio" --> D[emit Upload File Event]
    B -- "undo, redo, copy, paste, deleteSelection, auto-arrange, runSelected" --> E[emit Canvas Action Event]

    subgraph "Add Node Menu"
        F[Plus Button Click] --> G{toggleAddMenu()}
        G -- "addMenuOpen = true" --> H[Show Menu]
        H -- "Select '资产'" --> I[addNode('addAsset')]
        H -- "Select '上传图片'" --> J[chooseFiles(imageInput)]
        J --> K[Hidden Input Change] --> L[emitFiles('image', event)]
    end

    subgraph "Canvas Actions"
        M[Undo Button Click] --> N[emit('undo')]
        O[Run Button Click] --> P[emit('runSelected')]
        P -- "runState prop" --> Q{workbenchCapabilities.ts}
        Q -- "Determines button text/enabled" --> P
    end

    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [web/src/features/workbench/components/WorkbenchToolbar.vue:1-224]()
- [web/src/features/workbench/components/WorkbenchToolbar.spec.ts:1-85]()
- [web/src/features/workbench/execution/workbenchCapabilities.ts]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:204-207]()

## Media Library Picker

The `MediaLibraryPicker.vue` component [web/src/features/workbench/components/MediaLibraryPicker.vue:1-73]() provides a modal interface for selecting existing media assets, specifically audio references and digital humans.

It is a generic picker that can operate in two `kind` modes: `'audio'` or `'digital-human'` [web/src/features/workbench/components/MediaLibraryPicker.vue:10]().
- When `kind` is `'audio'`, it fetches audio references using `api.audioReferences` [web/src/features/workbench/components/MediaLibraryPicker.vue:34]().
- When `kind` is `'digital-human'`, it fetches digital humans using `api.digitalHumans` [web/src/features/workbench/components/MediaLibraryPicker.vue:34]().

The picker supports:
- **Search**: Users can search by nickname, gender, occupation, or asset ID [web/src/features/workbench/components/MediaLibraryPicker.vue:60](). The `search` model [web/src/features/workbench/components/MediaLibraryPicker.vue:15]() is used to filter results.
- **Pagination**: Results are loaded in pages, and users can load more items [web/src/features/workbench/components/MediaLibraryPicker.vue:45, 69]().
- **Selection**: Clicking an item emits a `choose` event [web/src/features/workbench/components/MediaLibraryPicker.vue:63]() with the selected `LibraryItem`.
- **Loading State**: Displays a loading spinner when fetching data [web/src/features/workbench/components/MediaLibraryPicker.vue:67]().
- **Error Handling**: Shows an error message if loading fails [web/src/features/workbench/components/MediaLibraryPicker.vue:39, 61]().

The `load` function [web/src/features/workbench/components/MediaLibraryPicker.vue:26]() handles fetching data from the API, managing `loading` and `error` states, and ensuring that only the latest request's results are processed using `requestId` [web/src/features/workbench/components/MediaLibraryPicker.vue:28, 36]().

### Media Library Picker Data Flow

```mermaid
graph TD
    A[User opens MediaLibraryPicker] --> B{props.open = true}
    B --> C[watch(props.open)]
    C -- "immediate: true" --> D[load(true) - reset = true]

    subgraph "load() function"
        D --> E[Increment requestId]
        E --> F[Set loading = true, error = '']
        F --> G{props.kind == 'audio'?}
        G -- Yes --> H[api.audioReferences(page, search)]
        G -- No --> I[api.digitalHumans(page, search)]
        H --> J{Response received}
        I --> J
        J -- "currentRequestId == requestId" --> K[Update items.value, pages.value]
        J -- "currentRequestId != requestId" --> L[Discard old response]
        K --> M[Set loading = false]
        M --> N[Render items in grid]
        N -- "User clicks 'Load More'" --> O[loadMore()]
        O --> P[Increment page.value]
        P --> Q[load()]
        N -- "User types in search" --> R[search.value updated]
        R -- "User clicks 'Search'" --> S[submitSearch()]
        S --> T[load(true)]
    end

    N -- "User clicks an item" --> U[emit('choose', item)]
    N -- "User clicks 'Close'" --> V[emit('close')]
```
Sources:
- [web/src/features/workbench/components/MediaLibraryPicker.vue:1-73]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:10]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:34]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:26]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:28]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:36]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:60]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:15]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:45]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:69]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:67]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:39]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:61]()
- [web/src/features/workbench/components/MediaLibraryPicker.spec.ts]()

## Prompt Editor Panel & Action Registry

The `WorkbenchPromptEditorPanel.vue` component [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:8]() provides a rich-text editor for node prompts, supporting mentions and integrating with an action registry for node-specific operations.

### Prompt Editor Panel

The panel is a dialog (`role="dialog"`) that appears anchored to a specific node on the canvas [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:23-32](). It displays a `label`, `placeholder`, and `hint` based on its `config` prop [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:10-21]().

Key features include:
- **Positioning**: It dynamically adjusts its position to stay anchored below the associated node, even when the canvas pans [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:23-52]().
- **Mentions**: While not explicitly shown in the provided snippets, the `mentions` prop [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:42]() suggests support for rich-text mentions within the prompt.
- **Action Bar**: The panel includes an extensible bottom action bar where node-specific actions and controls can be rendered [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:54-106]().

### Prompt Action Registry

The `workbenchPromptActionRegistry` [web/src/features/workbench/prompt/promptActionRegistry.ts]() is a mechanism to dynamically register and retrieve actions associated with specific nodes. This allows for context-sensitive controls within the prompt editor panel.

- **Registration**: Actions are registered using `registry.register('node-key', actionConfig)` [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:64](). An action configuration includes an `id`, `label`, `enabled` and `busy` states, `progress`, and an array of `controls`.
- **Controls**: Controls can be custom Vue components, such as `MediaGenerationModelSelector` or `ImageGenerationParameterPanel` [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:71, 84](), allowing for highly customizable UI elements within the action bar. Each control has a `modelValue` and an `updateModelValue` function for two-way data binding.
- **Execution**: An action can have a `run` function [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:105]() that is invoked when the action button is clicked.

This registry pattern allows for a flexible and extensible prompt editing experience, where the available actions and controls adapt to the type and state of the node being edited.

#### Prompt Editor Panel & Action Registry Diagram

```mermaid
graph TD
    A[User selects Node on Canvas] --> B{WorkbenchPromptEditorPanel.vue}
    B -- "nodeKey, config, modelValue, materials, mentions" --> C[Render Prompt Editor]

    subgraph "Prompt Editor Panel"
        C --> D[Textarea for Prompt Input]
        C --> E[Action Bar]
        E -- "Uses workbenchPromptActionRegistry" --> F[Registered Actions & Controls]
        F -- "e.g., MediaGenerationModelSelector" --> G[Model Selection UI]
        F -- "e.g., ImageGenerationParameterPanel" --> H[Parameter Settings UI]
        F -- "run() method" --> I[Execute Node-Specific Action]
    end

    subgraph "workbenchPromptActionRegistry"
        J[createWorkbenchPromptActionRegistry()] --> K[Registry Instance]
        K -- "register(nodeKey, actionConfig)" --> L[Store Actions for Node]
        L -- "actionConfig: id, label, enabled, busy, progress, controls[], run()" --> K
    end

    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:8]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:23-32]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:10-21]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:23-52]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:42]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:54-106]()
- [web/src/features/workbench/prompt/promptActionRegistry.ts]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:64]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:71]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:84]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:105]()

## Workbench Node Frame

The `WorkbenchNodeFrame.vue` component [web/src/features/workbench/components/WorkbenchNodeFrame.vue]() serves as a generic wrapper for all node types on the creative canvas. It provides a consistent visual structure and common functionalities such as selection indication, a header, and a toolbar for node-specific actions.

Nodes like `VideoResultNode.vue` [web/src/features/workbench/nodes/VideoResultNode.vue:57](), `NoteNode.vue` [web/src/features/workbench/nodes/NoteNode.vue:86](), and `SectionNode.vue` [web/src/features/workbench/nodes/SectionNode.vue:89]() utilize this frame to maintain a unified look and feel.

Key aspects of `WorkbenchNodeFrame`:
- **Selection State**: It visually indicates when a node is selected, often by applying a specific CSS class.
- **Header**: Provides a consistent header area for displaying node titles and status information.
- **Meta Information**: Allows for displaying additional metadata, such as media size in `VideoResultNode` [web/src/features/workbench/nodes/VideoResultNode.vue:61-63]().
- **Toolbar Actions**: Offers a slot (`#toolbar-actions`) for node-specific buttons or controls, like the download button in `VideoResultNode` [web/src/features/workbench/nodes/VideoResultNode.vue:64-75]().
- **Content Area**: A main slot for the node's unique content.

The `docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:247-252]() document specifies that `WorkbenchNodeFrame.vue` should unify the selected state toolbar, including node information, color, pinning, etc.

### Example: VideoResultNode using WorkbenchNodeFrame

The `VideoResultNode.vue` component [web/src/features/workbench/nodes/VideoResultNode.vue:1-93]() wraps its content within `WorkbenchNodeFrame` [web/src/features/workbench/nodes/VideoResultNode.vue:57-60]().
- It passes `data` props to the frame, including `kind`, `title`, `status`, and styling flags like `body_flush`, `floating_header`, and `borderless_media`.
- It uses the `#meta` slot to display `mediaSizeLabel` [web/src/features/workbench/nodes/VideoResultNode.vue:61-63]().
- It uses the `#toolbar-actions` slot to provide a download button for the video result [web/src/features/workbench/nodes/VideoResultNode.vue:64-75]().

This modular approach ensures consistency across different node types while allowing for specialized functionality within each node.

Sources:
- [web/src/features/workbench/components/WorkbenchNodeFrame.vue]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:57]()
- [web/src/features/workbench/nodes/NoteNode.vue:86]()
- [web/src/features/workbench/nodes/SectionNode.vue:89]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:247-252]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:1-93]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:57-60]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:61-63]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:64-75]()
- [web/src/features/workbench/components/WorkbenchNodeFrame.spec.ts]()

## Select Components

The `WorkbenchSelect.vue` component [web/src/features/workbench/components/WorkbenchSelect.vue:1-159]() provides a custom dropdown select input for use within the workbench. It is designed to be accessible and to handle positioning within the Vue Flow canvas environment.

Key features:
- **Custom Styling**: Allows for custom styling and icon integration for each option [web/src/features/workbench/components/WorkbenchSelect.vue:140-142]().
- **Keyboard Navigation**: Supports keyboard navigation (up/down arrows, Home/End, Escape) for accessibility [web/src/features/workbench/components/WorkbenchSelect.vue:114-116, 133-137]().
- **Dynamic Placement**: The dropdown menu can open either below or above the trigger button, depending on available space, to ensure it remains visible within the canvas or panel boundaries [web/src/features/workbench/components/WorkbenchSelect.vue:26-38](). This is handled by `updatePlacement` [web/src/features/workbench/components/WorkbenchSelect.vue:26]().
- **Exclusive Popover**: Uses `claimExclusivePopover` [web/src/features/workbench/components/WorkbenchSelect.vue:42]() to ensure only one select dropdown is open at a time, preventing overlapping UI elements.
- **Props**: Takes `modelValue`, `options` (an array of `{ label, value, disabled, icon }`), `label`, `placeholder`, `iconOnly`, and `fallbackIcon` [web/src/features/workbench/components/WorkbenchSelect.vue:9-16]().

This component is used in various places where a custom selection input is needed, such as for selecting asset types or model configurations. For example, `assetTypePresentationOptions` [web/src/features/workbench/components/assetTypePresentation.ts:13]() defines the options for asset type selection, including their labels and icons.

Sources:
- [web/src/features/workbench/components/WorkbenchSelect.vue:1-159]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:140-142]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:114-116]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:133-137]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:26-38]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:26]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:42]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:9-16]()
- [web/src/features/workbench/components/assetTypePresentation.ts:13]()

## Workbench CSS

The styling for the workbench components is primarily defined in `web/src/features/workbench/styles/workbench.css`. This file is responsible for matching dimensions, new node/dialog styles, and responsive behavior [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:61]().

Specific examples of CSS application can be seen in components like:
- `WorkbenchToolbar.vue`: The main toolbar has a `workbench-toolbar` class [web/src/features/workbench/components/WorkbenchToolbar.vue:125]() that applies styles for its layout and interaction.
- `NoteNode.vue`: Uses `workbench-note` class [web/src/features/workbench/nodes/NoteNode.vue:86]() for its overall styling and `noteStyle` computed property [web/src/features/workbench/nodes/NoteNode.vue:19]() to apply dynamic background colors.
- `SectionNode.vue`: Uses `workbench-section` class [web/src/features/workbench/nodes/SectionNode.vue:89]() and `backgroundStyle` computed property [web/src/features/workbench/nodes/SectionNode.vue:21]() for its visual presentation, including dynamic colors and borders.
- `WorkbenchSelect.vue`: Uses `workbench-select` class [web/src/features/workbench/components/WorkbenchSelect.vue:99]() for its custom dropdown styling, with additional classes like `is-open` and `is-above` [web/src/features/workbench/components/WorkbenchSelect.vue:100]() for state-dependent visual changes.

The `nodrag` and `nowheel` classes are frequently applied to elements within nodes and toolbars [web/src/features/workbench/components/WorkbenchToolbar.vue:125](), [web/src/features/workbench/nodes/NoteNode.vue:87](), [web/src/features/workbench/nodes/NoteNode.vue:102](), [web/src/features/workbench/nodes/SectionNode.vue:90](), [web/src/features/workbench/nodes/SectionNode.vue:113](), [web/src/features/workbench/components/WorkbenchSelect.vue:99](), [web/src/features/workbench/components/WorkbenchSelect.vue:108]() to prevent Vue Flow from interpreting interactions with these elements as canvas dragging or zooming.

Sources:
- [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:61]()
- [web/src/features/workbench/components/WorkbenchToolbar.vue:125]()
- [web/src/features/workbench/nodes/NoteNode.vue:86]()
- [web/src/features/workbench/nodes/NoteNode.vue:19]()
- [web/src/features/workbench/nodes/SectionNode.vue:89]()
- [web/src/features/workbench/nodes/SectionNode.vue:21]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:99]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:100]()
- [web/src/features/workbench/components/WorkbenchToolbar.vue:125]()
- [web/src/features/workbench/nodes/NoteNode.vue:87]()
- [web/src/features/workbench/nodes/NoteNode.vue:102]()
- [web/src/features/workbench/nodes/SectionNode.vue:90]()
- [web/src/features/workbench/nodes/SectionNode.vue:113]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:99]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:108]()

---

