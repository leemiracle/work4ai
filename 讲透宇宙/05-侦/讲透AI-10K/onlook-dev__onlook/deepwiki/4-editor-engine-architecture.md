<!-- source: DeepWiki mcp.deepwiki.com · repo onlook-dev/onlook · page 4 Editor Engine Architecture · fetched 2026-11-19 -->

# Editor Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx)
- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx](apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx](apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/main.tsx](apps/web/client/src/app/project/[id]/_components/main.tsx)
- [apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx](apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx)
- [apps/web/client/src/app/projects/page.tsx](apps/web/client/src/app/projects/page.tsx)
- [apps/web/client/src/components/store/editor/insert/index.ts](apps/web/client/src/components/store/editor/insert/index.ts)
- [apps/web/client/src/components/store/editor/sandbox/session.ts](apps/web/client/src/components/store/editor/sandbox/session.ts)
- [apps/web/client/src/components/store/editor/sandbox/terminal.ts](apps/web/client/src/components/store/editor/sandbox/terminal.ts)
- [apps/web/client/src/components/store/editor/state/index.ts](apps/web/client/src/components/store/editor/state/index.ts)
- [apps/web/client/src/components/ui/avatar-dropdown/index.tsx](apps/web/client/src/components/ui/avatar-dropdown/index.tsx)
- [apps/web/client/src/components/ui/settings-modal/with-project.tsx](apps/web/client/src/components/ui/settings-modal/with-project.tsx)
- [packages/models/src/editor/index.ts](packages/models/src/editor/index.ts)
- [packages/ui/src/components/dropdown-menu.tsx](packages/ui/src/components/dropdown-menu.tsx)

</details>



## Purpose and Scope

This document describes the **EditorEngine** architecture, which serves as the central state management system for the Onlook visual editor. The EditorEngine coordinates all editor operations using MobX observables, managing state, user interactions, sandbox connections, and file system operations.

This page focuses on the EditorEngine's structure, manager hierarchy, and state management patterns. For details about the file system layer and synchronization, see [File System & Sync Engine](#5.1). For information about UI components that consume this state, see [Main Editor Interface](#3.2).

---

## Architecture Overview

The EditorEngine implements a hierarchical manager pattern where a central `EditorEngine` store coordinates specialized manager classes. Each manager handles a specific domain of functionality (state, branches, sandboxes, elements, actions, etc.) while maintaining observable state through MobX.

### EditorEngine Manager Hierarchy

```mermaid
graph TB
    EditorEngine["EditorEngine<br/>(Central Store)"]
    
    subgraph "Core Managers"
        StateManager["StateManager<br/>editorMode, insertMode<br/>UI state flags"]
        BranchManager["BranchManager<br/>Multi-branch workflow"]
        ActionManager["ActionManager<br/>Undo/redo stack"]
        ElementsManager["ElementsManager<br/>Selection, hover"]
    end
    
    subgraph "Per-Branch Managers"
        SandboxManager["SandboxManager<br/>Branch-specific sandbox"]
        SessionManager["SessionManager<br/>CodeProvider connection"]
        GitManager["GitManager<br/>Git operations"]
        ErrorManager["ErrorManager<br/>Terminal errors"]
    end
    
    subgraph "File System Layer"
        CodeFileSystem["CodeFileSystem<br/>JSX processing + OIDs"]
        CodeProviderSync["CodeProviderSync<br/>Bidirectional sync"]
    end
    
    subgraph "Feature Managers"
        InsertManager["InsertManager<br/>Element insertion"]
        OverlayManager["OverlayManager<br/>Visual overlays"]
        FramesManager["FramesManager<br/>IFrame management"]
        ChatManager["ChatManager<br/>AI conversation"]
    end
    
    EditorEngine --> StateManager
    EditorEngine --> BranchManager
    EditorEngine --> ActionManager
    EditorEngine --> ElementsManager
    EditorEngine --> InsertManager
    EditorEngine --> OverlayManager
    EditorEngine --> FramesManager
    EditorEngine --> ChatManager
    
    BranchManager --> SandboxManager
    SandboxManager --> SessionManager
    SandboxManager --> GitManager
    SandboxManager --> ErrorManager
    SandboxManager --> CodeFileSystem
    
    SessionManager --> CodeProviderSync
    CodeProviderSync --> CodeFileSystem
```

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:1-224](), [apps/web/client/src/components/store/editor/state/index.ts:1-58]()

---

## EditorEngine Core Structure

The `EditorEngine` serves as the root MobX store, instantiating and coordinating all manager classes. It implements the `makeAutoObservable` pattern to ensure all properties and methods are reactive.

### Key Responsibilities

| Responsibility | Manager | Description |
|---------------|---------|-------------|
| **Editor Modes** | `StateManager` | Manages `EditorMode` (DESIGN, CODE, PREVIEW, PAN) and `InsertMode` |
| **Multi-Branch** | `BranchManager` | Coordinates multiple sandbox instances per branch |
| **Sandbox Connection** | `SandboxManager` | Per-branch sandbox, session, and file system management |
| **File Operations** | `CodeFileSystem` | JSX processing, OID injection, metadata indexing |
| **Synchronization** | `CodeProviderSync` | Bidirectional file sync with CodeSandbox |
| **Element Selection** | `ElementsManager` | Tracks selected and hovered DOM elements |
| **Actions** | `ActionManager` | Undo/redo stack for reversible operations |
| **Insertion** | `InsertManager` | Handles drawing and dropping new elements |
| **Overlays** | `OverlayManager` | Visual feedback (selection boxes, measurements) |

**Sources:** Diagram 2 from high-level architecture, [apps/web/client/src/components/store/editor/state/index.ts:12-58]()

---

## State Management and Editor Modes

The `StateManager` class manages the current editor mode and UI state flags. All UI components observe these properties to react to mode changes.

### StateManager Class Structure

```mermaid
classDiagram
    class StateManager {
        +EditorMode editorMode
        +InsertMode|null insertMode
        +LeftPanelTabValue|null leftPanelTab
        +BrandTabValue|null brandTab
        +BranchTabValue|null branchTab
        +ChatType chatMode
        +boolean hotkeysOpen
        +boolean publishOpen
        +boolean leftPanelLocked
        +boolean canvasPanning
        +boolean isDragSelecting
        +boolean shouldHideOverlay
        +clear() void
    }
    
    class EditorMode {
        <<enumeration>>
        DESIGN
        CODE
        PREVIEW
        PAN
    }
    
    class InsertMode {
        <<enumeration>>
        INSERT_TEXT
        INSERT_DIV
        INSERT_IMAGE
    }
    
    StateManager --> EditorMode
    StateManager --> InsertMode
```

### Mode Transitions

The editor supports four primary modes defined in `EditorMode` enum:

| Mode | Purpose | UI Behavior |
|------|---------|-------------|
| **DESIGN** | Default editing mode | Shows overlay, enables selection, displays design panels |
| **CODE** | Code editing mode | Shows code editor, file tree, hides design overlays |
| **PREVIEW** | Preview mode | Hides all editor UI, allows interaction with live preview |
| **PAN** | Canvas panning | Enables dragging the canvas, disables element selection |

**Sources:** [apps/web/client/src/components/store/editor/state/index.ts:12-58](), [packages/models/src/editor/index.ts:7-18]()

### Insert Modes

When inserting new elements, the editor enters an `InsertMode` which overlays the primary `EditorMode`:

- **INSERT_TEXT**: Draw text elements with crosshair cursor
- **INSERT_DIV**: Draw div elements with crosshair cursor  
- **INSERT_IMAGE**: Drag-and-drop image placement

Insert modes are cleared when the user completes the insertion or cancels the operation.

**Sources:** [packages/models/src/editor/index.ts:14-18](), [apps/web/client/src/components/store/editor/insert/index.ts:27-509]()

---

## SandboxManager and Branch Isolation

Each branch in a project has its own `SandboxManager` instance, providing isolated sandbox environments for parallel development. The `SandboxManager` coordinates the `SessionManager`, `GitManager`, and `CodeFileSystem`.

### SandboxManager Architecture

```mermaid
graph TB
    SandboxManager["SandboxManager<br/>(Per-Branch Instance)"]
    
    SessionManager["SessionManager<br/>session.provider: Provider"]
    GitManager["GitManager<br/>Git operations"]
    ErrorManager["ErrorManager<br/>Terminal errors"]
    CodeFileSystem["CodeFileSystem<br/>Virtual FS with OIDs"]
    
    CodeProviderSync["CodeProviderSync<br/>Singleton per sandbox+fs"]
    Provider["Provider<br/>(CodeSandbox API)"]
    
    SandboxManager -->|"Creates on init"| SessionManager
    SandboxManager -->|"Creates on init"| GitManager
    SandboxManager -->|"Owns"| ErrorManager
    SandboxManager -->|"Owns"| CodeFileSystem
    
    SandboxManager -->|"Initializes when provider ready"| CodeProviderSync
    
    SessionManager -->|"session.provider"| Provider
    CodeProviderSync -->|"Uses"| Provider
    CodeProviderSync -->|"Syncs with"| CodeFileSystem
    
    SandboxManager -->|"Delegates file ops"| CodeFileSystem
```

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:20-224]()

### Initialization Lifecycle

The `SandboxManager.init()` method follows a non-blocking initialization pattern:

1. **Asynchronous Connection**: Calls `SessionManager.start()` without awaiting, allowing UI to load
2. **Provider Reaction**: Uses MobX `reaction()` to watch for `session.provider` becoming available
3. **Sync Engine Setup**: When provider is ready, initializes `CodeProviderSync` singleton
4. **Preload Script Injection**: Ensures the preload script exists in the sandbox
5. **Index Rebuild**: Rebuilds the OID index for all JSX files

```typescript
// Simplified initialization pattern
async init() {
    // Start connection asynchronously
    if (!this.session.provider) {
        this.session.start(this.branch.sandbox.id).catch(err => {
            console.error('[SandboxManager] Initial connection failed:', err);
        });
    }

    // React to provider becoming available
    this.providerReactionDisposer = reaction(
        () => this.session.provider,
        async (provider) => {
            if (provider) {
                await this.initializeSyncEngine(provider);
                await this.gitManager.init();
            }
        },
        { fireImmediately: true }
    );
}
```

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:39-63]()

### File System Operations

The `SandboxManager` delegates file operations to `CodeFileSystem` while maintaining a clean API:

| Method | Delegates To | Purpose |
|--------|--------------|---------|
| `readFile(path)` | `CodeFileSystem.readFile()` | Read file contents |
| `writeFile(path, content)` | `CodeFileSystem.writeFile()` | Write with OID injection |
| `listAllFiles()` | `CodeFileSystem.listAll()` | List all files recursively |
| `fileExists(path)` | `CodeFileSystem.exists()` | Check file existence |
| `deleteFile(path)` | `CodeFileSystem.deleteFile()` | Delete with index update |
| `rename(old, new)` | `CodeFileSystem.moveFile()` | Rename with index update |

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:135-189]()

---

## Integration with UI Components

UI components access the `EditorEngine` through the `useEditorEngine()` React hook, which provides the MobX store context. Components use the `observer` HOC to re-render when observed properties change.

### UI Component Integration Pattern

```mermaid
sequenceDiagram
    participant UI as "UI Component<br/>(observer)"
    participant Hook as "useEditorEngine()"
    participant Engine as "EditorEngine"
    participant State as "StateManager"
    participant Sandbox as "SandboxManager"
    
    UI->>Hook: useEditorEngine()
    Hook-->>UI: editorEngine instance
    
    UI->>Engine: editorEngine.state.editorMode
    Engine->>State: Read editorMode
    State-->>UI: Returns EditorMode.DESIGN
    
    Note over UI: User clicks mode toggle
    UI->>State: editorMode = EditorMode.CODE
    State->>State: Update observable
    Note over State: MobX triggers re-render
    State-->>UI: Re-render with new mode
    
    UI->>Sandbox: editorEngine.activeSandbox.readFile(path)
    Sandbox->>Sandbox: Delegates to CodeFileSystem
    Sandbox-->>UI: Returns file content
```

**Sources:** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:1-236](), [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx:1-125]()

### Example: GestureScreen Component

The `GestureScreen` component handles mouse events on the canvas and delegates to the `EditorEngine`:

```typescript
export const GestureScreen = observer(({ frame, isResizing }: { frame: Frame, isResizing: boolean }) => {
    const editorEngine = useEditorEngine();
    
    const handleMouseEvent = useCallback(
        async (e: React.MouseEvent<HTMLDivElement>, action: MouseAction) => {
            // Get element at mouse position
            const el: DomElement = await frameData.view.getElementAtLoc(pos.x, pos.y, shouldGetStyle);
            
            switch (action) {
                case MouseAction.MOVE:
                    editorEngine.elements.mouseover(el);
                    break;
                case MouseAction.MOUSE_DOWN:
                    editorEngine.elements.click([el]);
                    break;
                case MouseAction.DOUBLE_CLICK:
                    editorEngine.ide.openCodeBlock(el.oid);
                    break;
            }
        },
        [editorEngine]
    );
    
    return (
        <div
            className={gestureScreenClassName}
            onMouseMove={throttledMouseMove}
            onMouseDown={handleMouseDown}
            onDoubleClick={handleDoubleClick}
        />
    );
});
```

**Sources:** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:13-236]()

### Example: Mode Toggle Components

Multiple UI components observe and control the editor mode:

**BottomBar Toolbar:**
```typescript
export const BottomBar = observer(() => {
    const editorEngine = useEditorEngine();
    
    return (
        <ToggleGroup
            type="single"
            value={editorEngine.state.editorMode}
            onValueChange={(value) => {
                if (value) {
                    editorEngine.state.editorMode = value as EditorMode;
                }
            }}
        >
            {toolbarItems.map((item) => (
                <ToggleGroupItem value={item.mode} />
            ))}
        </ToggleGroup>
    );
});
```

**LeftPanel Conditional Rendering:**
```typescript
export const LeftPanel = observer(() => {
    const editorEngine = useEditorEngine();
    return (
        <>
            <div className={cn('size-full', 
                editorEngine.state.editorMode !== EditorMode.DESIGN && 'hidden')}>
                <DesignPanel />
            </div>
            <div className={cn('size-full', 
                editorEngine.state.editorMode !== EditorMode.CODE && 'hidden')}>
                <CodePanel />
            </div>
        </>
    );
});
```

**Sources:** [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx:56-124](), [apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx:8-18](), [apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx:31-95]()

---

## InsertManager and Element Creation

The `InsertManager` handles the creation and insertion of new elements through drawing gestures or drag-and-drop operations. It coordinates with the overlay system to provide visual feedback during insertion.

### Insert Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant Gesture as "GestureScreen"
    participant Insert as "InsertManager"
    participant Overlay as "OverlayManager"
    participant Frame as "IFrameView"
    participant Action as "ActionManager"
    
    User->>Gesture: Press mouse (start draw)
    Gesture->>Insert: insert.start(e)
    Insert->>Insert: isDrawing = true
    Insert->>Insert: Store drawOrigin
    Insert->>Overlay: updateInsertRect(origin)
    
    User->>Gesture: Drag mouse
    Gesture->>Insert: insert.draw(e)
    Insert->>Insert: Calculate rect dimensions
    Insert->>Overlay: updateInsertRect(currentRect)
    
    User->>Gesture: Release mouse
    Gesture->>Insert: insert.end(e, frameView)
    Insert->>Frame: getInsertLocation(x, y)
    Frame-->>Insert: ActionLocation
    Insert->>Insert: createInsertAction()
    Insert->>Action: action.run(insertAction)
    Insert->>Overlay: updateInsertRect(null)
    Insert->>Insert: editorMode = DESIGN
```

**Sources:** [apps/web/client/src/components/store/editor/insert/index.ts:27-509](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:139-158]()

### Insert Action Creation

The `InsertManager.createInsertAction()` method builds an `InsertElementAction` with proper element metadata:

```typescript
async createInsertAction(
    frameView: IFrameView,
    newRect: RectDimensions,
    origin: ElementPosition,
): Promise<InsertElementAction | undefined> {
    const location = await frameView.getInsertLocation(origin.x, origin.y);
    const mode = this.editorEngine.state.insertMode;
    const domId = createDomId();
    const oid = createOid();
    
    const actionElement: ActionElement = {
        domId,
        oid,
        branchId,
        tagName: mode === InsertMode.INSERT_TEXT ? 'p' : 'div',
        attributes: {
            [EditorAttributes.DATA_ONLOOK_DOM_ID]: domId,
            [EditorAttributes.DATA_ONLOOK_INSERTED]: 'true',
            [EditorAttributes.DATA_ONLOOK_ID]: oid,
        },
        styles: {
            width: `${width}px`,
            height: `${height}px`,
        },
    };
    
    return {
        type: 'insert-element',
        targets: [{ frameId, branchId, domId, oid: null }],
        location,
        element: actionElement,
        editText: mode === InsertMode.INSERT_TEXT,
    };
}
```

**Sources:** [apps/web/client/src/components/store/editor/insert/index.ts:158-226]()

### Image Insertion

The `InsertManager` also handles image insertion through drag-and-drop with special behaviors:

| Drop Target | Behavior | Method |
|-------------|----------|--------|
| **`<img>` element** | Replace `src` attribute | `updateImageSource()` |
| **Any element (Alt key)** | Set `background-image` style | `updateElementBackgroundAction()` |
| **Any location** | Insert new `<img>` element | `insertImageElement()` |

**Sources:** [apps/web/client/src/components/store/editor/insert/index.ts:228-386]()

---

## Observability and Reactivity

The EditorEngine leverages MobX's `makeAutoObservable` to provide automatic reactivity. Any component wrapped with `observer` will re-render when accessed observable properties change.

### MobX Integration Pattern

```mermaid
graph LR
    subgraph "EditorEngine (Observable)"
        State["StateManager<br/>makeAutoObservable"]
        Sandbox["SandboxManager<br/>makeAutoObservable"]
        Elements["ElementsManager<br/>makeAutoObservable"]
    end
    
    subgraph "UI Layer (Observers)"
        GestureScreen["GestureScreen<br/>observer()"]
        BottomBar["BottomBar<br/>observer()"]
        LeftPanel["LeftPanel<br/>observer()"]
        ModeToggle["ModeToggle<br/>observer()"]
    end
    
    State -->|"editorMode changes"| BottomBar
    State -->|"editorMode changes"| LeftPanel
    State -->|"editorMode changes"| ModeToggle
    State -->|"insertMode changes"| GestureScreen
    
    Elements -->|"selected changes"| GestureScreen
    Sandbox -->|"errors changes"| BottomBar
```

### Observable Properties

Key observable properties that trigger UI updates:

| Class | Observable Property | Consumers |
|-------|-------------------|-----------|
| `StateManager` | `editorMode` | ModeToggle, LeftPanel, BottomBar, GestureScreen |
| `StateManager` | `insertMode` | BottomBar, GestureScreen, OverlayManager |
| `StateManager` | `shouldHideOverlay` | OverlayManager |
| `SandboxManager` | `errors` | TerminalArea, ErrorManager |
| `SandboxManager` | `preloadScriptState` | FrameManager |
| `ElementsManager` | `selected` | RightPanel, StylePanel, LayersPanel |
| `FramesManager` | `selected` | Canvas, FrameContainer |

**Sources:** [apps/web/client/src/components/store/editor/state/index.ts:29-31](), [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx:56-60]()

---

## Cleanup and Lifecycle Management

The EditorEngine and its managers implement cleanup methods to properly dispose of resources when branches are switched or the editor is closed.

### Cleanup Responsibilities

| Manager | Cleanup Actions |
|---------|----------------|
| `SandboxManager` | Dispose provider reaction, release sync engine, clear session |
| `CodeProviderSync` | Stop watchers, clear file hashes, remove from singleton registry |
| `CodeFileSystem` | Save index to disk, clear index cache |
| `SessionManager` | Disconnect from provider, stop CLI sessions |
| `FileSystem` | Close all file watchers, clear pending timeouts |

**Example cleanup flow:**
```typescript
class SandboxManager {
    clear() {
        this.providerReactionDisposer?.();
        this.providerReactionDisposer = undefined;
        this.sync?.release();
        this.sync = null;
        this.preloadScriptState = PreloadScriptState.NOT_INJECTED;
        this.session.clear();
    }
}
```

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:216-224](), [apps/web/client/src/services/sync-engine/sync-engine.ts:103-124](), [packages/file-system/src/code-fs.ts:264-271](), [packages/file-system/src/fs.ts:567-580]()

---

## Summary

The EditorEngine architecture provides:

1. **Centralized State Management**: Single MobX store coordinating all editor operations
2. **Hierarchical Managers**: Specialized managers for different domains (state, branches, sandboxes, elements)
3. **Branch Isolation**: Per-branch sandbox instances with independent file systems
4. **Reactive UI**: Automatic re-rendering through MobX observables and `observer` HOC
5. **Clean Separation**: UI components consume state without direct coupling to implementation details
6. **Resource Management**: Proper cleanup and disposal of connections and watchers

The architecture supports complex workflows like multi-branch editing, undo/redo, element insertion, and real-time synchronization while maintaining a clear separation of concerns and predictable reactivity model.

---

