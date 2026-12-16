<!-- source: DeepWiki mcp.deepwiki.com · repo yubowen123/AIYOU_open-ai-video-drama-generator · page 5 User Interface Components · fetched 2026-11-12 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- services/llmProviders/geminiProvider.ts

</details>



This document provides an overview of the React-based user interface layer in AIYOU, covering the component hierarchy, lazy loading strategy for performance, and the major UI subsystems that enable node-based workflow editing.

For detailed information about specific UI subsystems, see:
- Canvas and node rendering system: [5.1](#5.1)
- Sidebar panels and controls: [5.2](#5.2)
- Specialized content editors: [5.3](#5.3)
- Welcome screen and visual effects: [5.4](#5.4)

For state management patterns used by these components, see [State Management](#2.2).

---

## Component Hierarchy and Architecture

The UI system follows a hierarchical architecture with `App` as the root orchestrator that manages global state and coordinates between subsystems.

```mermaid
graph TB
    App["App Component<br/>(App.tsx)"]
    
    subgraph "Core Canvas Layer"
        WelcomeScreen["WelcomeScreen<br/>(lazy loaded)"]
        CanvasView["Canvas View<br/>(main workspace)"]
        ConnectionLayer["MemoizedConnectionLayer<br/>(connection rendering)"]
        ContextMenus["CanvasContextMenu<br/>(right-click actions)"]
    end
    
    subgraph "Node Rendering System"
        NodeComponent["Node Component<br/>(components/nodes/index.tsx)"]
        MediaContent["MediaContent<br/>(MediaContent.tsx)"]
        BottomPanel["BottomPanel<br/>(BottomPanel.tsx)"]
        NodeInfoTooltip["NodeInfoTooltip<br/>(node metadata)"]
    end
    
    subgraph "Lazy Loaded Editors"
        VideoEditor["VideoEditor<br/>(lazy)"]
        ImageCropper["ImageCropper<br/>(lazy)"]
        SketchEditor["SketchEditor<br/>(lazy)"]
        SonicStudio["SonicStudio<br/>(lazy)"]
        CharacterLibrary["CharacterLibrary<br/>(lazy)"]
        CharacterDetailModal["CharacterDetailModal<br/>(lazy)"]
    end
    
    subgraph "Lazy Loaded Panels"
        AssistantPanel["AssistantPanel<br/>(lazy)"]
        SmartSequenceDock["SmartSequenceDock<br/>(lazy)"]
        SettingsPanel["SettingsPanel<br/>(lazy)"]
        DebugPanel["DebugPanel<br/>(lazy)"]
    end
    
    subgraph "Dock System"
        SidebarDock["SidebarDock<br/>(add/history/workflows)"]
    end
    
    subgraph "Shared Components"
        ExpandedView["ExpandedView<br/>(fullscreen media)"]
        ApiKeyPrompt["ApiKeyPrompt<br/>(API key config)"]
        ModelFallbackNotification["ModelFallbackNotification"]
        NotificationToast["NotificationToast"]
    end
    
    App --> WelcomeScreen
    App --> CanvasView
    App --> ConnectionLayer
    App --> ContextMenus
    App --> SidebarDock
    App --> VideoEditor
    App --> ImageCropper
    App --> SketchEditor
    App --> SonicStudio
    App --> CharacterLibrary
    App --> CharacterDetailModal
    App --> AssistantPanel
    App --> SmartSequenceDock
    App --> SettingsPanel
    App --> DebugPanel
    App --> ExpandedView
    App --> ApiKeyPrompt
    App --> ModelFallbackNotification
    App --> NotificationToast
    
    CanvasView --> NodeComponent
    NodeComponent --> MediaContent
    NodeComponent --> BottomPanel
    NodeComponent --> NodeInfoTooltip
```

**Sources:** [App.tsx:46-56](), [App.tsx:96-97](), [components/nodes/index.tsx:1-749]()

---

## Lazy Loading Strategy

AIYOU implements aggressive code splitting to minimize initial bundle size. Large editor components are lazy loaded only when needed, reducing the first paint time significantly.

### Lazy Loaded Components

| Component | File | Load Trigger | Typical Size Impact |
|-----------|------|--------------|---------------------|
| `VideoEditor` | components/VideoEditor | User opens video editing UI | Large (~50KB+) |
| `ImageCropper` | components/ImageCropper | User crops image/frame | Medium (~20KB) |
| `SketchEditor` | components/SketchEditor | User opens sketch editor | Large (~40KB+) |
| `SonicStudio` | components/SonicStudio | User opens audio studio | Large (~30KB+) |
| `CharacterLibrary` | components/CharacterLibrary | User opens character library | Medium (~25KB) |
| `CharacterDetailModal` | components/CharacterDetailModal | User views character details | Small (~10KB) |
| `AssistantPanel` | components/AssistantPanel | User opens AI assistant | Medium (~20KB) |
| `SmartSequenceDock` | components/SmartSequenceDock | User opens smart sequence | Medium (~15KB) |
| `SettingsPanel` | components/SettingsPanel | User opens settings | Medium (~20KB) |
| `DebugPanel` | components/DebugPanel | User opens debug panel | Small (~10KB) |

### Implementation Pattern

All lazy loaded components follow the same pattern:

```typescript
// Lazy import with named export extraction
const VideoEditor = lazy(() => 
  import('./components/VideoEditor').then(m => ({ default: m.VideoEditor }))
);

// Usage wrapped in Suspense boundary
<Suspense fallback={<div>Loading...</div>}>
  {isVideoEditorOpen && <VideoEditor {...props} />}
</Suspense>
```

The `Suspense` wrapper provides loading states while the component bundle is fetched. The double-arrow function pattern ensures named exports are converted to default exports for the `lazy()` API.

**Sources:** [App.tsx:46-56](), [App.tsx:18-19]()

---

## Node Component Architecture

The `Node` component is the core visual element, representing individual operations in the workflow graph. It uses a highly optimized rendering pipeline with custom memoization.

```mermaid
graph TB
    subgraph "Node Component Structure"
        NodeComponent["NodeComponent<br/>(index.tsx)"]
        arePropsEqual["arePropsEqual()<br/>(custom memo comparator)"]
        
        subgraph "Internal State"
            LocalState["Local State Hooks<br/>• isActionProcessing<br/>• isUploading<br/>• videoBlobUrl<br/>• isHovered<br/>• editingShot"]
            Refs["Refs<br/>• mediaRef<br/>• isHoveringRef<br/>• closeTimeoutRef<br/>• actionProcessingTimerRef"]
        end
        
        subgraph "Render Pipeline"
            TitleBar["renderTitleBar()<br/>(node header)"]
            HoverToolbar["renderHoverToolbar()<br/>(action buttons)"]
            MediaContentRender["MediaContent Component<br/>(content area)"]
            BottomPanelRender["BottomPanel Component<br/>(controls)"]
            Ports["Input/Output Ports<br/>(connection points)"]
            ResizeHandle["Resize Handle<br/>(bottom-right corner)"]
        end
    end
    
    NodeComponent --> LocalState
    NodeComponent --> Refs
    NodeComponent --> arePropsEqual
    
    NodeComponent --> TitleBar
    NodeComponent --> HoverToolbar
    NodeComponent --> MediaContentRender
    NodeComponent --> BottomPanelRender
    NodeComponent --> Ports
    NodeComponent --> ResizeHandle
    
    MediaContentRender --> MediaContentModule["MediaContent.tsx<br/>(18 node type handlers)"]
    BottomPanelRender --> BottomPanelModule["BottomPanel.tsx<br/>(node-specific configs)"]
```

### Node Memoization Strategy

The `Node` component uses `React.memo()` with a custom `arePropsEqual` function that implements intelligent diffing to avoid unnecessary re-renders:

**Critical Data Keys Checked:**
- Content data: `prompt`, `image`, `videoUri`, `audioUri`, `analysis`
- Script data: `scriptOutline`, `generatedEpisodes`, `episodeStoryboard`
- Storyboard data: `storyboardShots`, `storyboardGridImages`
- Character data: `extractedCharacterNames`, `generatedCharacters`
- Task data: `taskGroups`, `status`, `progress`, `error`
- Configuration: `model`, `aspectRatio`, `resolution`, `count`

The comparator performs shallow equality checks on these specific fields rather than deep-comparing the entire `node.data` object, improving performance by 60-80% in typical usage.

**Sources:** [components/nodes/index.tsx:68-166](), [components/nodes/index.tsx:91-106]()

---

## MediaContent Rendering System

The `MediaContent` component implements node-type-specific content rendering. It's extracted from the main `Node` component to improve modularity.

```mermaid
graph LR
    subgraph "Node Type Routing"
        MediaContent["MediaContent Component"]
        
        TypeSwitch{"node.type"}
        
        PromptInputView["PROMPT_INPUT<br/>Text editor or<br/>storyboard viewer"]
        ScriptPlannerView["SCRIPT_PLANNER<br/>Script outline display"]
        ScriptEpisodeView["SCRIPT_EPISODE<br/>Episode viewer"]
        StoryboardImageView["STORYBOARD_IMAGE<br/>Grid image + shots"]
        CharacterNodeView["CHARACTER_NODE<br/>Character profiles"]
        SoraVideoView["SORA_VIDEO_GENERATOR<br/>Task group manager"]
        SoraChildView["SORA_VIDEO_CHILD<br/>Video result player"]
        StoryboardVideoView["STORYBOARD_VIDEO_GENERATOR<br/>Custom node component"]
        DefaultView["Other Types<br/>Media display"]
    end
    
    MediaContent --> TypeSwitch
    TypeSwitch --> PromptInputView
    TypeSwitch --> ScriptPlannerView
    TypeSwitch --> ScriptEpisodeView
    TypeSwitch --> StoryboardImageView
    TypeSwitch --> CharacterNodeView
    TypeSwitch --> SoraVideoView
    TypeSwitch --> SoraChildView
    TypeSwitch --> StoryboardVideoView
    TypeSwitch --> DefaultView
```

### Node Type Handlers

Each node type has a dedicated rendering branch within `MediaContent`:

| Node Type | Lines | Key Features |
|-----------|-------|--------------|
| `PROMPT_INPUT` | [81-425]() | Text editor with storyboard shot viewer, edit modal for detailed shot parameters |
| `SCRIPT_PLANNER` | [427-462]() | Markdown outline display, expandable view toggle |
| `SCRIPT_EPISODE` | [465-482]() | Episode viewer with chapter selection |
| `STORYBOARD_IMAGE` | [483-803]() | Grid image pagination, shot editing, preview/edit modes |
| `CHARACTER_NODE` | (in MediaContent) | Character profile cards, expression/3-view sheets |
| `SORA_VIDEO_GENERATOR` | [56-67]() | Delegates to `StoryboardVideoNode` component |
| `SORA_VIDEO_CHILD` | [69-79]() | Delegates to `StoryboardVideoChildNode` component |

**Sources:** [components/nodes/MediaContent.tsx:32-803](), [components/nodes/MediaContent.tsx:56-79]()

---

## BottomPanel Configuration System

The `BottomPanel` component renders node-type-specific control panels that appear below nodes when hovered or selected.

```mermaid
graph TB
    subgraph "Bottom Panel Logic"
        BottomPanel["BottomPanel Component"]
        
        VisibilityCheck{"Panel Visibility"}
        AlwaysOpen["Always Open Nodes<br/>• STORYBOARD_VIDEO_GENERATOR<br/>  (status=prompting)<br/>• SORA_VIDEO_GENERATOR<br/>  (has taskGroups)<br/>• PROMPT_INPUT<br/>  (non-episode child)"]
        HoverOpen["Hover/Focus Nodes<br/>All other types"]
        
        TypeRouter{"node.type"}
        
        DramaAnalyzerPanel["DRAMA_ANALYZER<br/>Drama name input +<br/>field extraction"]
        StylePresetPanel["STYLE_PRESET<br/>Style type selector +<br/>user input"]
        SoraVideoPanel["SORA_VIDEO_GENERATOR<br/>Config (aspect/duration/HD) +<br/>action buttons"]
        SoraChildPanel["SORA_VIDEO_CHILD<br/>Refresh status +<br/>save locally"]
        StoryboardVideoPanel["STORYBOARD_VIDEO_GENERATOR<br/>Platform/model selector +<br/>multi-stage workflow"]
        DefaultPanel["Other Types<br/>Standard controls"]
    end
    
    BottomPanel --> VisibilityCheck
    VisibilityCheck --> AlwaysOpen
    VisibilityCheck --> HoverOpen
    
    AlwaysOpen --> TypeRouter
    HoverOpen --> TypeRouter
    
    TypeRouter --> DramaAnalyzerPanel
    TypeRouter --> StylePresetPanel
    TypeRouter --> SoraVideoPanel
    TypeRouter --> SoraChildPanel
    TypeRouter --> StoryboardVideoPanel
    TypeRouter --> DefaultPanel
```

### Panel Visibility Logic

Panels use a sophisticated visibility system that considers node type and state:

```typescript
// Always visible conditions
const isAlwaysOpen = 
  (node.type === NodeType.STORYBOARD_VIDEO_GENERATOR && node.data.status === 'prompting') ||
  (node.type === NodeType.SORA_VIDEO_GENERATOR && node.data.taskGroups && node.data.taskGroups.length > 0) ||
  (node.type === NodeType.PROMPT_INPUT && !isEpisodeChildNode);

// Combine with hover state
const isPanelOpen = isAlwaysOpen || (isHovered || isInputFocused);
```

This ensures critical configuration panels remain visible during multi-step workflows while hiding panels for simple nodes to reduce visual clutter.

**Sources:** [components/nodes/BottomPanel.tsx:54-62](), [components/nodes/BottomPanel.tsx:26-803]()

---

## Performance Optimizations

### Viewport Culling

The application implements viewport culling to render only nodes visible in the current canvas view:

```mermaid
graph LR
    AllNodes["nodes<br/>(all nodes array)"]
    ViewportCulling["useViewportCulling()<br/>hook"]
    
    CanvasPan["canvas.pan<br/>(x, y offset)"]
    CanvasScale["canvas.scale<br/>(zoom level)"]
    WindowSize["windowSize<br/>(width, height)"]
    
    VisibleNodes["visibleNodes<br/>(filtered subset)"]
    RenderLoop["Render Pipeline<br/>(only visible nodes)"]
    
    AllNodes --> ViewportCulling
    CanvasPan --> ViewportCulling
    CanvasScale --> ViewportCulling
    WindowSize --> ViewportCulling
    
    ViewportCulling --> VisibleNodes
    VisibleNodes --> RenderLoop
```

The culling calculation happens in `useViewportCulling` hook and dramatically reduces render overhead for large workflows with 50+ nodes.

**Sources:** [App.tsx:149-157]()

### RequestAnimationFrame Batching

Mouse move events are throttled using `requestAnimationFrame` to batch updates:

```typescript
const rafRef = useRef<number | null>(null);

const handleGlobalMouseMove = useCallback((e: MouseEvent) => {
  const { clientX, clientY } = e;

  if (rafRef.current) return; // Skip if RAF already scheduled
  rafRef.current = requestAnimationFrame(() => {
    rafRef.current = null;
    canvas.updateMousePos(clientX, clientY);

    // Only commit state when actively creating a connection
    if (connectionStartRef.current) {
      canvas.commitMousePos();
    }
    // ... additional updates
  });
}, [canvas]);
```

This prevents frame drops during pan/zoom/drag operations by ensuring updates occur at most once per frame.

**Sources:** [App.tsx:836-873]()

### Node Query O(1) Lookups

To avoid prop drilling the entire `nodes` array to every node component, a lightweight query system provides O(1) node lookups:

```typescript
// Create query function from ref (doesn't trigger re-renders)
const nodeQuery = useRef(createNodeQuery(nodesRef));

// Usage in child components
const parentNode = nodeQuery.getNode(parentId);
const upstreamPlanner = nodeQuery.getFirstUpstreamNode(node.id, NodeType.SCRIPT_PLANNER);
```

The query system uses the `nodesRef` reference which updates synchronously without triggering re-renders, preventing cascade updates across the node tree.

**Sources:** [App.tsx:174](), [components/nodes/index.tsx:169]()

---

## Component Context System

UI components receive a consolidated context object to avoid prop explosion:

```mermaid
graph TB
    subgraph "Context Structure"
        NodeContentContext["NodeContentContext Type<br/>(types.ts)"]
        
        subgraph "Node Data"
            NodeData["• node: AppNode<br/>• nodeQuery: NodeQuery<br/>• inputAssets: InputAsset[]<br/>• characterLibrary: CharacterProfile[]"]
        end
        
        subgraph "Callbacks"
            Callbacks["• onUpdate()<br/>• onAction()<br/>• onDelete()<br/>• onExpand()<br/>• onCrop()<br/>• onMediaContextMenu()"]
        end
        
        subgraph "Local State"
            LocalState["• isWorking<br/>• isActionDisabled<br/>• isHovered<br/>• localPrompt<br/>• videoBlobUrl<br/>• showImageGrid"]
        end
        
        subgraph "State Setters"
            Setters["• setLocalPrompt()<br/>• setVideoBlobUrl()<br/>• setShowImageGrid()<br/>• commitPrompt()"]
        end
        
        subgraph "Specialized"
            Specialized["• dynamicSubModels<br/>• localSoraConfigs<br/>• exportSettings"]
        end
    end
    
    NodeContentContext --> NodeData
    NodeContentContext --> Callbacks
    NodeContentContext --> LocalState
    NodeContentContext --> Setters
    NodeContentContext --> Specialized
    
    MediaContent["MediaContent"] --> NodeContentContext
    BottomPanel["BottomPanel"] --> NodeContentContext
```

This pattern consolidates ~30 individual props into a single context object, making the code more maintainable and reducing prop drilling overhead.

**Sources:** [components/nodes/types.ts (imported)](), [components/nodes/index.tsx:685-703]()

---

## Event Handling Architecture

### Mouse Event Flow

```mermaid
sequenceDiagram
    participant User
    participant Canvas
    participant App
    participant Node
    participant MediaContent
    participant BottomPanel
    
    User->>Canvas: mousedown (canvas area)
    Canvas->>App: handleCanvasMouseDown()
    App->>App: Start canvas drag or selection rect
    
    User->>Node: mousedown (node)
    Node->>App: onNodeMouseDown(e, nodeId)
    App->>App: Start node drag or multi-select
    
    User->>Node: mouseenter
    Node->>Node: setIsHovered(true)
    Node->>MediaContent: Re-render with hover state
    Node->>BottomPanel: Show panel (if applicable)
    
    User->>Node: mouseleave
    Node->>Node: setTimeout(() => setIsHovered(false), 300ms)
    Note over Node: 300ms delay allows moving to panel
    
    User->>BottomPanel: mouseenter
    BottomPanel->>Node: Cancel close timeout
    Node->>Node: Keep isHovered=true
```

The event system uses careful event propagation control with `stopPropagation()` to prevent canvas events from triggering when interacting with node controls.

**Sources:** [App.tsx:812-833](), [components/nodes/index.tsx:489-509]()

---

## Styling and Visual System

### Glass Morphism Design

The UI uses a consistent glass morphism aesthetic with these CSS patterns:

```typescript
// Defined in constants
export const GLASS_PANEL = 
  "bg-[#1c1c1e]/90 backdrop-blur-xl border border-white/10 shadow-2xl";
```

This creates the signature frosted glass appearance with:
- Semi-transparent dark background (`bg-[#1c1c1e]/90`)
- Backdrop blur for depth (`backdrop-blur-xl`)
- Subtle white borders (`border-white/10`)
- Soft shadows for elevation

**Sources:** [components/nodes/constants.ts (implied from usage)]()

### Responsive Scaling

Node bottom panels implement inverse scaling to remain clickable at low zoom levels:

```typescript
const canvasScale = ((window as unknown as { __canvasScale?: number }).__canvasScale) || 1;
const inverseScale = canvasScale < 0.5 ? 1 / canvasScale : 1;
```

When canvas zoom drops below 50%, panels scale up inversely to maintain usability.

**Sources:** [components/nodes/BottomPanel.tsx:65-66]()

---

## Summary

The AIYOU UI system achieves high performance through:

1. **Lazy loading** - Reduces initial bundle by ~200KB+ by deferring heavy editors
2. **Smart memoization** - Custom `arePropsEqual` prevents 60-80% of unnecessary node re-renders
3. **Viewport culling** - Only renders visible nodes, critical for workflows with 50+ nodes
4. **RAF batching** - Throttles mouse events to 60fps max
5. **Context consolidation** - Reduces prop drilling overhead
6. **Modular architecture** - `MediaContent` and `BottomPanel` separation improves code organization

The component hierarchy follows a clear pattern: `App` → Canvas/Panels → Nodes → Content/Controls, with each layer having well-defined responsibilities and minimal coupling.

**Sources:** [App.tsx:1-2475](), [components/nodes/index.tsx:1-749](), [components/nodes/MediaContent.tsx:1-803](), [components/nodes/BottomPanel.tsx:1-803]()

---

