<!-- source: DeepWiki mcp.deepwiki.com · repo 4ian/GDevelop · page 3 IDE Components · fetched 2026-11-12 -->

# IDE Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/Extensions/Builtin/SpriteExtension/Sprite.h
- Core/GDCore/IDE/Events/EventsRemover.cpp
- Core/GDCore/IDE/Events/EventsRemover.h
- newIDE/app/src/AiGeneration/UseEnsureExtensionInstalled.js
- newIDE/app/src/AssetStore/ExtensionStore/ExtensionsSearchDialog.js
- newIDE/app/src/AssetStore/ExtensionStore/InstallExtension.js
- newIDE/app/src/AssetStore/ExtensionStore/UseExtensionUpdates.js
- newIDE/app/src/BehaviorsEditor/NewBehaviorDialog.js
- newIDE/app/src/BehaviorsEditor/index.js
- newIDE/app/src/EventsFunctionsExtensionEditor/index.js
- newIDE/app/src/EventsFunctionsList/index.js
- newIDE/app/src/EventsSheet/ClipboardKind.js
- newIDE/app/src/EventsSheet/EventsTree/index.js
- newIDE/app/src/EventsSheet/SelectionHandler.js
- newIDE/app/src/EventsSheet/SelectionHandler.spec.js
- newIDE/app/src/EventsSheet/Toolbar.js
- newIDE/app/src/EventsSheet/index.js
- newIDE/app/src/InstancesEditor/InstancesAdder.js
- newIDE/app/src/InstancesEditor/InstancesMover.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/index.js
- newIDE/app/src/InstancesEditor/InstancesResizer.js
- newIDE/app/src/InstancesEditor/InstancesRotator.js
- newIDE/app/src/InstancesEditor/InstancesSelection.js
- newIDE/app/src/InstancesEditor/InstancesSelection.spec.js
- newIDE/app/src/InstancesEditor/SelectedInstances.js
- newIDE/app/src/InstancesEditor/SelectionRectangle.js
- newIDE/app/src/InstancesEditor/ViewPosition.js
- newIDE/app/src/InstancesEditor/WindowBorder.js
- newIDE/app/src/InstancesEditor/WindowMask.js
- newIDE/app/src/InstancesEditor/index.js
- newIDE/app/src/MainFrame/EditorContainers/HomePage/LearnSection/CoursePage.js
- newIDE/app/src/MainFrame/Preferences/PreferencesContext.js
- newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js
- newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js
- newIDE/app/src/MainFrame/index.js
- newIDE/app/src/ObjectEditor/Editors/Cube3DEditor.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/SpritesList.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.spec.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/index.js
- newIDE/app/src/ObjectEditor/ObjectEditorDialog.js
- newIDE/app/src/ObjectGroupsList/index.js
- newIDE/app/src/ObjectsList/EnumerateObjects.spec.js
- newIDE/app/src/ObjectsList/index.js
- newIDE/app/src/PlatformSpecificAssetsEditor/ImageResizer.js
- newIDE/app/src/ProjectManager/InstalledExtensionDetails.js
- newIDE/app/src/ProjectManager/index.js
- newIDE/app/src/ResourcesList/ResourceSelector.js
- newIDE/app/src/ResourcesList/ResourceSelectorWithThumbnail.js
- newIDE/app/src/ResourcesList/index.js
- newIDE/app/src/SceneEditor/index.js
- newIDE/app/src/UI/KeyboardShortcuts/index.js
- newIDE/app/src/UI/ListIcon.js
- newIDE/app/src/UI/SemiControlledAutoComplete.js
- newIDE/app/src/UI/SortableVirtualizedItemList/ItemRow.js
- newIDE/app/src/UI/SortableVirtualizedItemList/index.js
- newIDE/app/src/Utils/Clipboard.js
- newIDE/app/src/Utils/GridHelpers.js
- newIDE/app/src/Utils/Rectangle.js
- newIDE/app/src/fixtures/TestProject.js

</details>



## Purpose and Scope

This document provides an overview of the React-based IDE components that comprise GDevelop's editor interface. It describes the major UI components, their responsibilities, and how they integrate with the core engine. For detailed information about specific components, see:
- Main Frame orchestration and tab management: [Main Frame and Editor Tabs](#3.1)
- Visual scene layout editor: [Scene Editor](#3.2)
- Event programming interface: [Events Sheet](#3.3)
- Object configuration dialogs: [Object Editor](#3.4)
- Asset management: [Resource Management](#3.5)

The IDE runs in Electron (desktop) or web browsers, rendering a React application that communicates with the C++ core engine via WebAssembly bindings (see [C++ to JavaScript Bindings](#2.3)).

---

## IDE Architecture

The IDE follows a component hierarchy where `MainFrame` acts as the central orchestrator, managing multiple editor instances through a tab system. Each editor operates on the shared `gdProject` data structure accessed through `libGD.js` bindings.

**Architecture Diagram: IDE Component Hierarchy**

```mermaid
graph TB
    MainFrame["MainFrame<br/>(MainFrame/index.js)"]
    
    subgraph "Tab Management"
        EditorTabsHandler["EditorTabsHandler<br/>(EditorTabs/EditorTabsHandler.js)"]
        EditorTabsPane["EditorTabsPane<br/>3-pane layout"]
    end
    
    subgraph "Primary Editors"
        SceneEditor["SceneEditor<br/>(SceneEditor/index.js)"]
        EventsSheet["EventsSheet<br/>(EventsSheet/index.js)"]
        ProjectManager["ProjectManager<br/>(ProjectManager/index.js)"]
        ExtensionEditor["EventsFunctionsExtensionEditor<br/>(EventsFunctionsExtensionEditor/index.js)"]
    end
    
    subgraph "Scene Editor Components"
        InstancesEditor["InstancesEditor<br/>(InstancesEditor/index.js)"]
        ObjectsList["ObjectsList<br/>(ObjectsList/index.js)"]
        PropertiesPanel["Properties Panel"]
    end
    
    subgraph "Supporting Components"
        ResourcesList["ResourcesList<br/>(ResourcesList/index.js)"]
        ObjectGroupsList["ObjectGroupsList<br/>(ObjectGroupsList/index.js)"]
        ObjectEditorDialog["ObjectEditorDialog<br/>(ObjectEditor/ObjectEditorDialog.js)"]
    end
    
    subgraph "Core Data Access"
        LibGD["libGD.js<br/>WebAssembly bindings"]
        GDProject["gdProject<br/>C++ project data"]
    end
    
    MainFrame --> EditorTabsHandler
    EditorTabsHandler --> EditorTabsPane
    
    EditorTabsPane --> SceneEditor
    EditorTabsPane --> EventsSheet
    EditorTabsPane --> ProjectManager
    EditorTabsPane --> ExtensionEditor
    
    SceneEditor --> InstancesEditor
    SceneEditor --> ObjectsList
    SceneEditor --> PropertiesPanel
    
    MainFrame --> ResourcesList
    MainFrame --> ObjectGroupsList
    MainFrame --> ObjectEditorDialog
    
    SceneEditor --> LibGD
    EventsSheet --> LibGD
    ProjectManager --> LibGD
    ObjectsList --> LibGD
    
    LibGD --> GDProject
```

Sources: [newIDE/app/src/MainFrame/index.js:1-1200](), [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js]()

---

## MainFrame Orchestrator

The `MainFrame` component serves as the application's central hub, responsible for project lifecycle, editor coordination, and state management.

**Key Responsibilities:**

| Responsibility | Implementation |
|---|---|
| Project lifecycle | `openFromFileMetadata()`, `closeProject()`, `saveProject()` |
| Editor tab management | `EditorTabsHandler` integration |
| Dialog coordination | Manages preferences, about, profile dialogs |
| Toolbar rendering | `setToolbar()` callback to editors |
| Unsaved changes tracking | `UnsavedChangesContext` provider |
| Storage provider integration | Multiple storage backends (cloud, local, etc.) |

**State Management:**

The MainFrame maintains the following critical state:

```javascript
type State = {|
  currentProject: ?gdProject,
  currentFileMetadata: ?FileMetadata,
  editorTabs: EditorTabsState,
  snackMessage: string,
  snackMessageOpen: boolean,
  updateStatus: ElectronUpdateStatus,
  // ... dialog open states
|};
```

The `currentProject` is a WebAssembly object (`gdProject` from `libGD.js`) that all editors share. State updates trigger React re-renders, but the underlying C++ project data persists across renders.

Sources: [newIDE/app/src/MainFrame/index.js:302-313](), [newIDE/app/src/MainFrame/index.js:374-391]()

---

## Editor Tab System

The IDE supports up to three concurrent editor panes (left, center, right), each containing multiple tabs. The `EditorTabsHandler` manages tab state and operations.

**Editor Tab Management Diagram**

```mermaid
graph LR
    subgraph "EditorTabsState"
        CenterPane["centerPane<br/>EditorTab[]"]
        LeftPane["leftPane?<br/>EditorTab[]"]
        RightPane["rightPane?<br/>EditorTab[]"]
        CurrentTab["currentTab<br/>per-pane tracking"]
    end
    
    subgraph "Tab Operations"
        OpenTab["openEditorTab()<br/>create or focus tab"]
        CloseTab["closeEditorTab()<br/>remove from pane"]
        ChangeTab["changeCurrentTab()<br/>switch active tab"]
        NotifyPreview["notifyPreviewOrExportWillStart()<br/>save editor states"]
    end
    
    subgraph "Editor Types"
        Layout["layout<br/>Scene editor"]
        LayoutEvents["layout events<br/>Scene events"]
        ExternalEvents["external events"]
        ExtensionEditor["events functions extension"]
        Debugger["debugger"]
        StartPage["start page<br/>Home screen"]
    end
    
    OpenTab --> CenterPane
    OpenTab --> LeftPane
    OpenTab --> RightPane
    
    CloseTab --> CenterPane
    
    Layout -.rendered by.-> SceneEditorContainer
    LayoutEvents -.rendered by.-> EventsEditorContainer
```

**Tab Persistence:**

Tab state is saved per-project in preferences:

```javascript
editorStateByProject: {
  [projectId: string]: {
    editorTabs: EditorTabsPersistedState
  }
}
```

When reopening a project, `useEditorTabsStateSaving` restores the previous tab layout.

Sources: [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js](), [newIDE/app/src/MainFrame/EditorTabs/UseEditorTabsStateSaving.js](), [newIDE/app/src/MainFrame/index.js:186-187]()

---

## Primary Editor Components

### Scene Editor

The `SceneEditor` component provides visual layout editing for game scenes. It integrates multiple sub-components for instance placement, object management, and layer configuration.

**Scene Editor Component Structure:**

```mermaid
graph TB
    SceneEditor["SceneEditor<br/>Container & coordinator"]
    
    subgraph "Display Options"
        MosaicDisplay["MosaicEditorsDisplay<br/>Desktop: resizable panels"]
        DrawerDisplay["SwipeableDrawerEditorsDisplay<br/>Mobile: drawer navigation"]
    end
    
    subgraph "Core Editing"
        InstancesEditor["InstancesEditor<br/>PIXI.js/Three.js rendering"]
        InstancesSelection["InstancesSelection<br/>Selection state tracking"]
        InstancesMover["InstancesMover<br/>Transform operations"]
    end
    
    subgraph "Side Panels"
        ObjectsList["ObjectsList<br/>TreeView of objects"]
        PropertiesEditor["Properties Panel<br/>Instance/object properties"]
        LayersList["LayersList<br/>Layer visibility & order"]
        InstancesList["InstancesList<br/>All instances in scene"]
    end
    
    subgraph "Dialogs"
        ObjectEditorDialog["ObjectEditorDialog<br/>Edit object configuration"]
        LayerEditorDialog["LayerEditorDialog<br/>Layer effects & properties"]
        ScenePropertiesDialog["ScenePropertiesDialog<br/>Scene settings"]
    end
    
    SceneEditor --> MosaicDisplay
    SceneEditor --> DrawerDisplay
    
    SceneEditor --> InstancesEditor
    InstancesEditor --> InstancesSelection
    InstancesEditor --> InstancesMover
    
    MosaicDisplay --> ObjectsList
    MosaicDisplay --> PropertiesEditor
    MosaicDisplay --> LayersList
    MosaicDisplay --> InstancesList
    
    SceneEditor --> ObjectEditorDialog
    SceneEditor --> LayerEditorDialog
    SceneEditor --> ScenePropertiesDialog
```

The editor operates on three C++ containers:
- `gdLayout` - scene definition
- `gdObjectsContainer` - scene-local objects
- `gdInitialInstancesContainer` - placed instances

Sources: [newIDE/app/src/SceneEditor/index.js:185-249](), [newIDE/app/src/SceneEditor/index.js:297-353]()

### Events Sheet

The `EventsSheet` component provides the visual programming interface for game logic. It renders events as a tree structure using `react-sortable-tree`.

**Events Sheet Architecture:**

| Component | Purpose |
|---|---|
| `EventsTree` | Renders event tree using `react-sortable-tree` |
| `EventsRenderingService` | Maps event types to React components |
| `InstructionEditorDialog` | Modal for editing conditions/actions |
| `SelectionHandler` | Tracks selected events and instructions |
| `EventsSearcher` | Find/replace across event sheets |

**Selection State:**

```javascript
type SelectionState = {
  selectedEvents: Set<gdBaseEvent>,
  selectedInstructions: Array<{
    instruction: gdInstruction,
    isCondition: boolean,
    instrsList: gdInstructionsList
  }>
};
```

Sources: [newIDE/app/src/EventsSheet/index.js:133-161](), [newIDE/app/src/EventsSheet/index.js:238-289]()

### Project Manager

The `ProjectManager` provides a hierarchical view of project structure (scenes, extensions, external events) using a `TreeView` component.

**Project Manager Tree Structure:**

```mermaid
graph TB
    Root["Project Root"]
    
    GameSettings["Game Settings<br/>gameSettingsRootFolderId"]
    Properties["Properties"]
    Dashboard["Manage (Dashboard)"]
    Variables["Global Variables"]
    Resources["Resources"]
    
    Scenes["Scenes<br/>scenesRootFolderId"]
    Scene1["Scene1<br/>SceneTreeViewItemContent"]
    Scene2["Scene2"]
    
    Extensions["Extensions<br/>extensionsRootFolderId"]
    Ext1["Extension1<br/>ExtensionTreeViewItemContent"]
    
    ExternalEvents["External Events<br/>externalEventsRootFolderId"]
    ExternalLayouts["External Layouts<br/>externalLayoutsRootFolderId"]
    
    Root --> GameSettings
    Root --> Scenes
    Root --> Extensions
    Root --> ExternalEvents
    Root --> ExternalLayouts
    
    GameSettings --> Properties
    GameSettings --> Dashboard
    GameSettings --> Variables
    GameSettings --> Resources
    
    Scenes --> Scene1
    Scenes --> Scene2
    
    Extensions --> Ext1
```

Each tree item implements the `TreeViewItemContent` interface:

```javascript
interface TreeViewItemContent {
  getName(): string | React.Node;
  getId(): string;
  onClick(): void;
  buildMenuTemplate(i18n: I18nType, index: number): Array<MenuItemTemplate>;
  rename(newName: string): void;
  edit(): void;
  delete(): void;
}
```

Sources: [newIDE/app/src/ProjectManager/index.js:90-110](), [newIDE/app/src/ProjectManager/index.js:125-145]()

---

## Supporting UI Components

### Objects List

The `ObjectsList` displays scene and global objects in a two-section tree view. Objects can be organized into folders and support drag-and-drop operations.

**Object List Structure:**

```javascript
// Root folders
sceneObjectsRootFolderId = 'scene-objects'
globalObjectsRootFolderId = 'global-objects'

// Tree structure
ObjectFolderTreeViewItem {
  content: ObjectFolderTreeViewItemContent | ObjectTreeViewItemContent
  getChildren(): TreeViewItem[]
}
```

**Object Context:**

Objects are always wrapped with context information:

```javascript
type ObjectWithContext = {|
  object: gdObject,
  global: boolean  // true if in globalObjectsContainer
|};
```

Sources: [newIDE/app/src/ObjectsList/index.js:60-70](), [newIDE/app/src/ObjectsList/index.js:117-147]()

### Resources List

The `ResourcesList` manages project assets (images, audio, fonts, etc.) in a sortable virtualized list. Resources are stored in `gdResourcesManager` within the project.

**Resource Management Components:**

```mermaid
graph LR
    ResourcesList["ResourcesList<br/>Virtualized list UI"]
    ResourceSelector["ResourceSelector<br/>Autocomplete picker"]
    ResourceThumbnail["ResourceThumbnail<br/>Image/Audio preview"]
    
    ResourcesList --> SortableVirtualizedItemList
    ResourceSelector --> ResourceChooserDialog
    
    ResourcesList -.operations.-> ResourcesManager["gdResourcesManager<br/>(C++ via libGD.js)"]
    
    ResourceChooserDialog["ResourceChooserDialog<br/>Multi-source picker"]
    ResourceSources["ResourceSources<br/>Local, URL, Asset Store"]
    
    ResourceChooserDialog --> ResourceSources
```

Sources: [newIDE/app/src/ResourcesList/index.js:62-60](), [newIDE/app/src/ResourcesList/ResourceSelector.js:1-50]()

### Preferences System

The `PreferencesContext` provides global settings accessible throughout the IDE. Preferences are persisted to `localStorage` and include UI theme, language, keyboard shortcuts, and editor defaults.

**Preferences Architecture:**

```javascript
type PreferencesValues = {|
  language: string,
  themeName: string,
  codeEditorThemeName: string,
  hiddenAlertMessages: { [AlertMessageIdentifier]: boolean },
  eventsSheetShowObjectThumbnails: boolean,
  autosaveOnPreview: boolean,
  userShortcutMap: ShortcutMap,
  newObjectDialogDefaultTab: 'asset-store' | 'new-object',
  // ... 30+ preferences
|};

type Preferences = {|
  values: PreferencesValues,
  setLanguage: (language: string) => void,
  setThemeName: (themeName: string) => void,
  // ... setters for each preference
|};
```

The `PreferencesProvider` loads preferences from `localStorage` on mount and saves changes automatically.

Sources: [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:178-235](), [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:40-93]()

---

## Dialog System

The IDE uses Material-UI `Dialog` components for modal interactions. Major dialogs include:

| Dialog | Purpose | Key Props |
|---|---|---|
| `ObjectEditorDialog` | Edit object properties, behaviors, variables | `gdObject`, `onApply`, `onCancel` |
| `PreferencesDialog` | IDE settings | Tabbed interface for preferences/shortcuts |
| `NewObjectDialog` | Create objects from Asset Store or blank | Object type selection, asset browsing |
| `ScenePropertiesDialog` | Scene settings | Window size, stop conditions, behaviors data |
| `ProfileDialog` | User account management | Authentication, subscription, profile |

**Object Editor Dialog Structure:**

The `ObjectEditorDialog` uses tabs to organize object configuration:

```mermaid
graph TB
    ObjectEditorDialog["ObjectEditorDialog"]
    
    Tabs["Tabs Component"]
    PropertiesTab["Properties Tab<br/>ObjectEditor (type-specific)"]
    BehaviorsTab["Behaviors Tab<br/>BehaviorsEditor"]
    VariablesTab["Variables Tab<br/>VariablesList"]
    EffectsTab["Effects Tab<br/>EffectsList"]
    
    ObjectEditorDialog --> Tabs
    
    Tabs --> PropertiesTab
    Tabs --> BehaviorsTab
    Tabs --> VariablesTab
    Tabs --> EffectsTab
    
    PropertiesTab -.renders.-> SpriteEditor["SpriteEditor<br/>(for Sprite objects)"]
    PropertiesTab -.renders.-> TextEditor["TextEditor<br/>(for Text objects)"]
    PropertiesTab -.renders.-> GenericEditor["Other type-specific editors"]
    
    BehaviorsTab --> NewBehaviorDialog["NewBehaviorDialog<br/>Add behavior from store"]
```

The editor is type-specific - `ObjectsEditorService` maps object types to editor components:

```javascript
ObjectsEditorService.registerEditor(
  'Sprite',
  SpriteEditor  // Component for sprite objects
);
```

Sources: [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:86-93](), [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:200-280]()

---

## Keyboard Shortcuts and Commands

The IDE provides two systems for keyboard interaction:

**KeyboardShortcuts Class:**

Low-level keyboard event handling for specific components (EventsSheet, SceneEditor, InstancesEditor):

```javascript
class KeyboardShortcuts {
  constructor({
    shortcutCallbacks: {
      onDelete: () => void,
      onCopy: () => void,
      onPaste: () => void,
      onUndo: () => void,
      onRedo: () => void,
      onZoomIn: () => void,
      onZoomOut: () => void,
    }
  });
  
  onKeyDown(event: KeyboardEvent): void;
  onKeyUp(event: KeyboardEvent): void;
}
```

**Command Palette:**

High-level command system with searchable UI:

```javascript
CommandPaletteWithAlgoliaSearch {
  commands: Array<CommandOption>
  onCommandSelected: (command: CommandOption) => void
}
```

Shortcuts are customizable via `PreferencesContext.userShortcutMap`.

Sources: [newIDE/app/src/UI/KeyboardShortcuts/index.js:1-50](), [newIDE/app/src/MainFrame/MainFrameCommands.js](), [newIDE/app/src/KeyboardShortcuts/DefaultShortcuts.js]()

---

## Editor-to-Core Communication

All editors communicate with the C++ core through `libGD.js` bindings. Data flow follows this pattern:

**Data Flow Diagram:**

```mermaid
sequenceDiagram
    participant Editor as React Editor<br/>(e.g., SceneEditor)
    participant LibGD as libGD.js<br/>(WebAssembly)
    participant Core as GDCore<br/>(C++ classes)
    
    Editor->>LibGD: Access gdProject reference
    LibGD->>Core: Forward to C++ object
    Core-->>LibGD: Return data/object
    LibGD-->>Editor: JavaScript proxy object
    
    Editor->>LibGD: Mutate data (e.g., layout.setName())
    LibGD->>Core: Update C++ data
    Core-->>LibGD: Success
    LibGD-->>Editor: Void/updated reference
    
    Editor->>Editor: setState() to trigger re-render
    Editor->>LibGD: Re-read data for rendering
    LibGD->>Core: Fetch current state
    Core-->>LibGD: Current data
    LibGD-->>Editor: Render with updated data
```

**Critical Rules:**

1. **Never store C++ object references in React state** - they may be invalidated
2. **Always access via refs or props** - use `currentProjectRef.current`
3. **Force re-renders after mutations** - React doesn't detect C++ changes
4. **Delete C++ objects explicitly** - call `.delete()` to free memory

Example mutation pattern:

```javascript
// Get fresh reference
const project = currentProjectRef.current;
const layout = project.getLayout(layoutName);

// Mutate C++ object
layout.setName(newName);

// Trigger React update
forceUpdate();
onUnsavedChanges();
```

Sources: [newIDE/app/src/MainFrame/index.js:280-286](), [newIDE/app/src/MainFrame/index.js:612-625]()

---

## Responsive Design

The IDE adapts to different screen sizes using `ResponsiveWindowMeasurer`:

**Window Size Categories:**

```javascript
type WindowSizeType = 'small' | 'medium' | 'large' | 'xlarge';

useResponsiveWindowSize() => {
  windowSize: WindowSizeType,
  isMobile: boolean,
  isLandscape: boolean
}
```

**Responsive Patterns:**

| Screen Size | Scene Editor Display | Events Sheet | Project Manager |
|---|---|---|---|
| Desktop (xlarge/large) | `MosaicEditorsDisplay` | Full features | Always visible sidebar |
| Tablet (medium) | Simplified mosaic | Reduced toolbar | Drawer |
| Mobile (small) | `SwipeableDrawerEditorsDisplay` | Touch-optimized | Drawer only |

Components use `ScreenTypeMeasurer` for device detection:

```javascript
const screenType = useScreenType(); // 'desktop' | 'tablet' | 'touch'
```

Sources: [newIDE/app/src/UI/Responsive/ResponsiveWindowMeasurer.js](), [newIDE/app/src/UI/Responsive/ScreenTypeMeasurer.js](), [newIDE/app/src/SceneEditor/index.js:651-723]()

---

## Component Lifecycle and Performance

**Key Performance Optimizations:**

1. **Virtualized Lists:** `react-virtualized` for long lists (Objects, Events, Resources)
2. **Memoization:** `React.memo()` and `useMemo()` for expensive renders
3. **Lazy Loading:** Dynamic imports for heavy editors
4. **Debounced Updates:** Search bars, auto-save use `lodash/debounce`
5. **WebAssembly Efficiency:** Minimize JS↔C++ boundary crossings

**Rendering Optimization Example:**

```javascript
// EventsTree uses react-virtualized for 1000+ events
<AutoSizer>
  {({ height, width }) => (
    <SortableTreeWithoutDndContext
      treeData={eventsTreeData}
      rowHeight={eventHeightsCache.getEventHeight}
      // Only renders visible events
    />
  )}
</AutoSizer>
```

Sources: [newIDE/app/src/EventsSheet/EventsTree/index.js:200-250](), [newIDE/app/src/ObjectsList/index.js:550-600]()

---

