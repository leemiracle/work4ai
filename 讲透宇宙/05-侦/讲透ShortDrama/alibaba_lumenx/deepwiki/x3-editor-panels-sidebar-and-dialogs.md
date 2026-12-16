<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · extra page Editor Panels, Sidebar and Dialogs · fetched 2026-11-12 -->

# Editor Panels, Sidebar and Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx
- frontend/src/components/modules/ScriptEditor/components/PasteHintBar.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/ImportDialog.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/PipelineLinkDialog.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx
- frontend/src/components/modules/ScriptEditor/panels/CharacterPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/LocationPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/NotesPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/PipelinePanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/PropsPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/ShotPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/index.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/OutlineView.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/SceneNavigator.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/index.tsx
- frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx
- frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx

</details>



This page details the user interface components surrounding the core script editing area within the LumenX Script Editor. This includes the various side panels (right-hand side), the sidebar (left-hand side), the top toolbar, and several dialogs for import, export, and snapshot management. It also covers the `StoryboardView` and the editor's paste handling mechanism.

## Editor Shell Layout

The `ScriptEditorShell` component [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:30-34]() orchestrates the overall layout of the script editor. It uses a three-column structure: a left sidebar, the central editor content area (which can switch to `StoryboardView`), and a right panel. The visibility and collapse state of these sidebars are managed by the `useEditorStore` Zustand store [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:51-53]().

```mermaid
graph TD
    A[ScriptEditorShell] --> B[FormatToolbar]
    A --> C[Top Toolbar]
    A --> D[Main Content Area]
    D --> D1{View Mode}
    D1 -- "edit, read, focus" --> D2[EditorContent]
    D1 -- "storyboard" --> D3[StoryboardView]
    A --> E[LeftSidebar]
    A --> F[RightPanelContainer]

    subgraph "Main Content Area"
        D2 -- "Offline/Local Restore Banner" --> D4[Status Indicators]
        D3 -- "Shot Click Event" --> A
    end

    subgraph "ScriptEditorShell State"
        S[useEditorStore]
        S -- "isDirty, lastSavedAt, wordCount" --> C
        S -- "derivedScenes" --> D3
        S -- "leftSidebarCollapsed, rightSidebarCollapsed" --> E
        S -- "leftSidebarCollapsed, rightSidebarCollapsed" --> F
        S -- "currentFormat, currentRendering" --> B
    end

    subgraph "Hooks"
        H1[useEditorSetup] --> A
        H2[usePasteHandler] --> A
        H3[useKeyboardShortcuts] --> A
        H4[useContinuityCheck] --> A
        H5[useSceneFolding] --> A
        H6[useViewMode] --> A
        H7[useOfflineCache] --> A
        H8[useL3Completion] --> A
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:1px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#cfc,stroke:#333,stroke-width:1px
    style E fill:#fcc,stroke:#333,stroke-width:1px
    style F fill:#fcf,stroke:#333,stroke-width:1px
    style S fill:#eee,stroke:#333,stroke-width:1px
    style H1 fill:#eef,stroke:#333,stroke-width:1px
    style H2 fill:#eef,stroke:#333,stroke-width:1px
    style H3 fill:#eef,stroke:#333,stroke-width:1px
    style H4 fill:#eef,stroke:#333,stroke-width:1px
    style H5 fill:#eef,stroke:#333,stroke-width:1px
    style H6 fill:#eef,stroke:#333,stroke-width:1px
    style H7 fill:#eef,stroke:#333,stroke-width:1px
    style H8 fill:#eef,stroke:#333,stroke-width:1px
```
Title: Script Editor Shell Architecture
Sources: [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:1-251]()

## Editor Panels (Right Sidebar)

The right sidebar, rendered by `RightPanelContainer` [frontend/src/components/modules/ScriptEditor/panels/index.tsx:33-38](), provides contextual information and tools related to the script content. It features a tabbed interface allowing users to switch between different panels. The active panel and its locked state are managed by `useEditorStore` [frontend/src/components/modules/ScriptEditor/panels/index.tsx:40-43]().

The panels include:
*   **Characters Panel (`CharacterPanel`)**: Displays a list of characters detected in the script.
*   **Props Panel (`PropsPanel`)**: Lists props extracted from action text. The `extractProps` function [frontend/src/components/modules/ScriptEditor/panels/PropsPanel.tsx:23-40]() uses regular expressions to identify potential props in both Chinese and English text.
*   **Locations Panel (`LocationPanel`)**: Shows locations identified in scene headings.
*   **Shots Panel (`ShotPanel`)**: Provides an overview of `shotBlock` elements in the script.
*   **Notes Panel (`NotesPanel`)**: Lists all `note` elements, allowing filtering by resolved/unresolved status. Notes are extracted by traversing the editor's document and checking for nodes of type 'note' [frontend/src/components/modules/ScriptEditor/panels/NotesPanel.tsx:34-46]().
*   **Pipeline Panel (`PipelinePanel`)**: Likely provides status or controls related to the content generation pipeline.
*   **L3 Completion Panel (`L3CompletionPanel`)**: Offers AI-assisted completion features.

The `RightPanelContainer` dynamically switches the active panel based on the editor's selection if the panel is not locked [frontend/src/components/modules/ScriptEditor/panels/index.tsx:83-109](). For example, selecting a character cue will automatically switch to the Characters panel.

```mermaid
graph TD
    A[RightPanelContainer] --> B{Tab Bar}
    A --> C{Panel Content Area}

    subgraph "Tab Bar"
        B -- "Primary Tabs" --> B1[Characters]
        B -- "Primary Tabs" --> B2[Shots]
        B -- "Primary Tabs" --> B3[Pipeline]
        B -- "Secondary Tabs" --> B4[Locations]
        B -- "Secondary Tabs" --> B5[Props]
        B -- "Secondary Tabs" --> B6[Notes]
        B -- "Secondary Tabs" --> B7[L3 Completion (AI)]
        B -- "Toggle Lock" --> B8[Lock/Unlock Button]
    end

    subgraph "Panel Content Area"
        C -- "activePanel === 'characters'" --> P1[CharacterPanel]
        C -- "activePanel === 'shots'" --> P2[ShotPanel]
        C -- "activePanel === 'pipeline'" --> P3[PipelinePanel]
        C -- "activePanel === 'locations'" --> P4[LocationPanel]
        C -- "activePanel === 'props'" --> P5[PropsPanel]
        C -- "activePanel === 'notes'" --> P6[NotesPanel]
        C -- "activePanel === 'ai'" --> P7[L3CompletionPanel]
    end

    subgraph "State Management"
        S[useEditorStore] --> A
        S -- "activeRightPanel" --> B
        S -- "rightPanelLocked" --> B8
        S -- "derivedScenes" --> P4, P5, P6
    end

    subgraph "Editor Interaction"
        E[Editor (Tiptap)] --> A
        A -- "on 'selectionUpdate' event" --> S
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:1px
    style C fill:#cfc,stroke:#333,stroke-width:1px
    style P1 fill:#eef,stroke:#333,stroke-width:1px
    style P2 fill:#eef,stroke:#333,stroke-width:1px
    style P3 fill:#eef,stroke:#333,stroke-width:1px
    style P4 fill:#eef,stroke:#333,stroke-width:1px
    style P5 fill:#eef,stroke:#333,stroke-width:1px
    style P6 fill:#eef,stroke:#333,stroke-width:1px
    style P7 fill:#eef,stroke:#333,stroke-width:1px
    style S fill:#eee,stroke:#333,stroke-width:1px
    style E fill:#eee,stroke:#333,stroke-width:1px
```
Title: Right Panel Container Architecture
Sources: [frontend/src/components/modules/ScriptEditor/panels/index.tsx:1-223]()

## Editor Sidebar (Left Sidebar)

The left sidebar, managed by `LeftSidebar` [frontend/src/components/modules/ScriptEditor/sidebar/index.tsx:19-21](), provides navigation and search functionalities. It also uses a tabbed interface.

The sidebar tabs include:
*   **Scene Navigator (`SceneNavigator`)**: Lists all scenes in the script, allowing quick navigation. It also supports visual reordering of scenes via drag-and-drop (though the actual editor transaction for reordering is a placeholder) [frontend/src/components/modules/ScriptEditor/sidebar/SceneNavigator.tsx:185-198](). Users can assign colors to scenes.
*   **Outline View (`OutlineView`)**: Presents a hierarchical view of the script, showing sections and nested scenes. It extracts sections and scenes by traversing the editor's document [frontend/src/components/modules/ScriptEditor/sidebar/OutlineView.tsx:31-74]().
*   **Search Panel (`SearchPanel`)**: Allows users to search for text within the script, with options to filter by node type (e.g., scene heading, character cue, dialogue, action, note) [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:12-13](). Search results provide snippets and allow direct navigation to the match location [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:94-101]().

```mermaid
graph TD
    A[LeftSidebar] --> B{Tab Bar}
    A --> C{Tab Content Area}

    subgraph "Tab Bar"
        B -- "Tab: Scenes" --> B1[Film Icon]
        B -- "Tab: Outline" --> B2[TreePine Icon]
        B -- "Tab: Search" --> B3[Search Icon]
    end

    subgraph "Tab Content Area"
        C -- "activeTab === 'scenes'" --> P1[SceneNavigator]
        C -- "activeTab === 'outline'" --> P2[OutlineView]
        C -- "activeTab === 'search'" --> P3[SearchPanel]
    end

    subgraph "State Management"
        S[useState<SidebarTab>] --> A
        S -- "activeTab" --> B, C
        E[Editor (Tiptap)] --> P1, P2, P3
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:1px
    style C fill:#cfc,stroke:#333,stroke-width:1px
    style P1 fill:#eef,stroke:#333,stroke-width:1px
    style P2 fill:#eef,stroke:#333,stroke-width:1px
    style P3 fill:#eef,stroke:#333,stroke-width:1px
    style S fill:#eee,stroke:#333,stroke-width:1px
    style E fill:#eee,stroke:#333,stroke-width:1px
```
Title: Left Sidebar Architecture
Sources: [frontend/src/components/modules/ScriptEditor/sidebar/index.tsx:1-88]()

## Toolbar

The `FormatToolbar` [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:26-27]() is located at the top of the editor. It provides controls for:
*   **Script Format Selection**: Allows choosing between different screenplay formats (e.g., 'hollywood', 'chinese_film') [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:31-35]().
*   **Text Rendering Selection**: Configures how text is rendered (e.g., 'latin', 'cjk_zh') [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:37-41]().
*   **Undo/Redo**: Standard undo and redo functionality for editor changes [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:50-56]().
*   **AI Tool (Placeholder)**: A button for future AI-assisted features [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:125-133]().
*   **View Mode Toggle**: Switches the editor's display mode between 'edit', 'storyboard', 'read', and 'focus' [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:43-48]().
*   **Export (Placeholder)**: A button for exporting the script [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:163-170]().

The `useFormatEngine` hook manages the `currentFormat` and `currentRendering` states [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:28]().

## Dialogs

The editor integrates several dialogs for managing script data:

### Import Dialog (`ImportDialog`)
This dialog facilitates importing scripts from various formats. It likely handles parsing and converting external script data into the editor's internal Tiptap JSON format.

### Export Dialog (`ExportDialog`)
The `ExportDialog` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:99-100]() allows users to export the script in different formats:
*   **Fountain (`.fountain`)**: A plain text markup language for screenplays. Handled by `toFountain` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:129]().
*   **Final Draft FDX (`.fdx`)**: An XML-based format for Final Draft software. Handled by `toFDX` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:131]().
*   **Plain Text (`.txt`)**: Simple text export. Handled by `toPlainText` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:138]().
*   **PDF (`.pdf`)**: Exported via a backend API call to `scriptEditorApi.exportDocument` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:148]().
*   **DOCX (`.docx`)**: Also exported via a backend API call to `scriptEditorApi.exportDocument` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:148]().

Frontend serialization functions (`toFountain`, `toFDX`, `toPlainText`) convert the Tiptap JSON document to the target format, while PDF and DOCX exports leverage the backend for more complex rendering. The `downloadBlob` and `downloadText` utility functions handle the actual file download in the browser [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:81-96]().

### Snapshot List Dialog (`SnapshotListDialog`)
The `SnapshotListDialog` [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:45-49]() allows users to view and restore previous versions (snapshots) of their script.
*   It fetches a list of snapshots for the current project using `scriptEditorApi.listSnapshots` [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:61]().
*   Snapshots are displayed with their creation timestamp, formatted using `formatRelativeTime` and `formatTimestamp` [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:158]().
*   Users can restore a snapshot, which calls `scriptEditorApi.restoreSnapshot` [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:79]() and updates the editor content via the `onRestore` callback.

### Pipeline Link Dialog (`PipelineLinkDialog`)
This dialog is likely used to link script elements to the content generation pipeline, possibly for initiating asset generation or other pipeline stages.

## Storyboard View (`StoryboardView`)

The `StoryboardView` [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:75-77]() provides a visual representation of the script's `shotBlock` elements.
*   It extracts `ShotBlockData` from the editor's document by traversing the AST and identifying nodes of type 'shotBlock' [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:29-53]().
*   Each shot is displayed as a card, showing its number, description, duration, status (draft, confirmed, rendered), and a thumbnail if available [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:184-200]().
*   The view includes statistics like total shots and total duration [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:99-104]().
*   It supports drag-and-drop reordering of shots, which updates the visual order but requires an editor transaction to persist the change in the script document [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:107-139]().
*   Clicking on a shot card navigates the editor to the corresponding `shotBlock` in the script [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:61-77]().

## Paste Handling

The `usePasteHandler` hook [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:10]() is responsible for processing pasted content. It analyzes the pasted text and can suggest formatting options via the `PasteHintBar` [frontend/src/components/modules/ScriptEditor/components/PasteHintBar.tsx](). This helps maintain script formatting consistency when content is brought in from external sources.

Sources:
- [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:1-251]()
- [frontend/src/components/modules/ScriptEditor/panels/index.tsx:1-223]()
- [frontend/src/components/modules/ScriptEditor/panels/PropsPanel.tsx:1-116]()
- [frontend/src/components/modules/ScriptEditor/panels/NotesPanel.tsx:1-155]()
- [frontend/src/components/modules/ScriptEditor/sidebar/index.tsx:1-88]()
- [frontend/src/components/modules/ScriptEditor/sidebar/SceneNavigator.tsx:1-228]()
- [frontend/src/components/modules/ScriptEditor/sidebar/OutlineView.tsx:1-180]()
- [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:1-183]()
- [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:1-173]()
- [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:1-252]()
- [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:1-215]()
- [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:1-248]()
- [frontend/src/components/modules/ScriptEditor/components/PasteHintBar.tsx]()

---

