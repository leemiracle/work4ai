<!-- source: DeepWiki mcp.deepwiki.com · repo yubowen123/AIYOU_open-ai-video-drama-generator · page 3 Node Types Reference · fetched 2026-11-12 -->

# Node Types Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- services/llmProviders/geminiProvider.ts
- types.ts

</details>



This page provides a comprehensive reference for all node types available in the AIYOU platform. Nodes are the fundamental building blocks of the production workflow, where each node type performs a specific function in the content generation pipeline. 

For information about the node system architecture and execution flow, see [Node System](#2.1). For details on how nodes validate connections and manage dependencies, see [Node Validation and Helpers](#3.6). For implementation details of AI service integration within nodes, see [AI Service Integration](#4).

## Node Type Overview

AIYOU provides **21 distinct node types** organized into five functional categories. Each node type is defined in the `NodeType` enum and implements a specific role in the production pipeline, from initial content input through final video export.

### Node Type Hierarchy

The following diagram shows how node types are organized by their functional category and primary purpose:

```mermaid
graph TB
    subgraph InputAnalysis["Input & Analysis Nodes"]
        PROMPT_INPUT["PROMPT_INPUT<br/>Text Input"]
        VIDEO_ANALYZER["VIDEO_ANALYZER<br/>Video Analysis"]
        IMAGE_EDITOR["IMAGE_EDITOR<br/>Image Editing"]
        DRAMA_ANALYZER["DRAMA_ANALYZER<br/>Drama Analysis"]
    end
    
    subgraph ScriptGen["Script Generation Nodes"]
        SCRIPT_PLANNER["SCRIPT_PLANNER<br/>Script Planning"]
        SCRIPT_EPISODE["SCRIPT_EPISODE<br/>Episode Breakdown"]
        DRAMA_REFINED["DRAMA_REFINED<br/>Refined Content"]
    end
    
    subgraph CharacterDesign["Character Design Nodes"]
        CHARACTER_NODE["CHARACTER_NODE<br/>Character Generator"]
        STYLE_PRESET["STYLE_PRESET<br/>Style Templates"]
    end
    
    subgraph Storyboard["Storyboard Nodes"]
        STORYBOARD_GENERATOR["STORYBOARD_GENERATOR<br/>Shot Planning"]
        STORYBOARD_IMAGE["STORYBOARD_IMAGE<br/>Grid Generation"]
        STORYBOARD_SPLITTER["STORYBOARD_SPLITTER<br/>Shot Extraction"]
    end
    
    subgraph VideoGen["Video Generation Nodes"]
        SORA_VIDEO_GENERATOR["SORA_VIDEO_GENERATOR<br/>Sora Pipeline"]
        SORA_VIDEO_CHILD["SORA_VIDEO_CHILD<br/>Sora Output"]
        STORYBOARD_VIDEO_GENERATOR["STORYBOARD_VIDEO_GENERATOR<br/>Multi-Provider Gen"]
        STORYBOARD_VIDEO_CHILD["STORYBOARD_VIDEO_CHILD<br/>Video Output"]
        VIDEO_EDITOR["VIDEO_EDITOR<br/>Video Editing"]
    end
    
    subgraph Legacy["Legacy Nodes"]
        IMAGE_GENERATOR["IMAGE_GENERATOR<br/>Image Gen"]
        VIDEO_GENERATOR["VIDEO_GENERATOR<br/>Video Gen"]
        AUDIO_GENERATOR["AUDIO_GENERATOR<br/>Audio Gen"]
    end
```

Sources: [types.ts:32-53]()

### Node Type Enumeration

All node types are defined in the `NodeType` enum, which serves as the canonical source of truth for node type identifiers throughout the codebase.

| Category | Node Types | Count |
|----------|-----------|-------|
| Input & Analysis | `PROMPT_INPUT`, `VIDEO_ANALYZER`, `IMAGE_EDITOR`, `DRAMA_ANALYZER` | 4 |
| Script Generation | `SCRIPT_PLANNER`, `SCRIPT_EPISODE`, `DRAMA_REFINED` | 3 |
| Character Design | `CHARACTER_NODE`, `STYLE_PRESET` | 2 |
| Storyboard | `STORYBOARD_GENERATOR`, `STORYBOARD_IMAGE`, `STORYBOARD_SPLITTER` | 3 |
| Video Generation | `SORA_VIDEO_GENERATOR`, `SORA_VIDEO_CHILD`, `STORYBOARD_VIDEO_GENERATOR`, `STORYBOARD_VIDEO_CHILD`, `VIDEO_EDITOR` | 5 |
| Legacy | `IMAGE_GENERATOR`, `VIDEO_GENERATOR`, `AUDIO_GENERATOR` | 3 |
| **Total** | | **21** |

Sources: [types.ts:32-53]()

## AppNode Data Structure

Every node instance in the workflow is represented by the `AppNode` interface, which defines the complete state and metadata for a node. The interface consists of several key components:

### Core Node Properties

```mermaid
graph LR
    AppNode["AppNode Interface"]
    
    AppNode --> Identity["Identity<br/>id: string<br/>type: NodeType"]
    AppNode --> Position["Position<br/>x: number<br/>y: number<br/>width?: number<br/>height?: number"]
    AppNode --> State["State<br/>title: string<br/>status: NodeStatus<br/>inputs: string[]"]
    AppNode --> Data["data: object<br/>(type-specific fields)"]
    
    Identity --> NodeType["NodeType enum<br/>21 types"]
    State --> NodeStatus["NodeStatus enum<br/>IDLE | WORKING<br/>SUCCESS | ERROR"]
```

Sources: [types.ts:198-392]()

### Node Data Field Categories

The `data` object within `AppNode` contains type-specific fields that vary based on the node's function. The following table summarizes the major field categories:

| Field Category | Example Fields | Used By Node Types |
|----------------|----------------|-------------------|
| **Prompt & Model** | `prompt`, `model`, `negativePrompt` | All generative nodes |
| **Media Output** | `image`, `images`, `videoUri`, `videoUris`, `audioUri` | All output nodes |
| **Script Data** | `scriptOutline`, `scriptTheme`, `scriptGenre`, `scriptVisualStyle`, `generatedEpisodes` | `SCRIPT_PLANNER`, `SCRIPT_EPISODE` |
| **Character Data** | `extractedCharacterNames`, `characterConfigs`, `generatedCharacters` | `CHARACTER_NODE` |
| **Storyboard Data** | `storyboardShots`, `storyboardGridImages`, `splitShots`, `episodeStoryboard` | Storyboard nodes |
| **Video Config** | `aspectRatio`, `resolution`, `duration`, `quality`, `modelConfig` | Video generation nodes |
| **Task Management** | `taskGroups`, `soraTaskId`, `taskGroupId`, `taskNumber`, `provider` | Sora nodes |
| **UI State** | `progress`, `error`, `statusMessage`, `isLoading`, `isCached` | All nodes |

Sources: [types.ts:207-390]()

## Node Type to Component Mapping

The rendering logic for nodes is distributed across several component files based on node type. The following diagram maps node types to their rendering implementations:

```mermaid
graph TB
    subgraph Routing["Node Component Routing<br/>(index.tsx)"]
        NodeComponent["NodeComponent<br/>Main Entry Point"]
    end
    
    subgraph MediaContent["MediaContent.tsx"]
        PROMPT_INPUT_Render["PROMPT_INPUT<br/>lines 81-424"]
        SCRIPT_PLANNER_Render["SCRIPT_PLANNER<br/>lines 427-463"]
        SCRIPT_EPISODE_Render["SCRIPT_EPISODE<br/>lines 465-482"]
        STORYBOARD_IMAGE_Render["STORYBOARD_IMAGE<br/>lines 483-790"]
        StoryboardVideo["STORYBOARD_VIDEO_GENERATOR<br/>STORYBOARD_VIDEO_CHILD<br/>lines 57-79"]
    end
    
    subgraph BottomPanel["BottomPanel.tsx"]
        DRAMA_ANALYZER_Panel["DRAMA_ANALYZER<br/>lines 69-112"]
        STYLE_PRESET_Panel["STYLE_PRESET<br/>lines 114-184"]
        SORA_VIDEO_Panel["SORA_VIDEO_GENERATOR<br/>lines 186-381"]
        SORA_CHILD_Panel["SORA_VIDEO_CHILD<br/>lines 384-611"]
        StoryboardVideo_Panel["STORYBOARD_VIDEO_GENERATOR<br/>lines 614-857"]
    end
    
    subgraph Specialized["Specialized Components"]
        StoryboardVideoNode["StoryboardVideoNode"]
        StoryboardVideoChildNode["StoryboardVideoChildNode"]
    end
    
    NodeComponent --> MediaContent
    NodeComponent --> BottomPanel
    
    StoryboardVideo --> StoryboardVideoNode
    StoryboardVideo --> StoryboardVideoChildNode
```

Sources: [components/nodes/index.tsx:1-749](), [components/nodes/MediaContent.tsx:1-800](), [components/nodes/BottomPanel.tsx:1-857]()

## Node Configuration System

Each node type has associated configuration that defines its visual appearance, default dimensions, and UI behavior:

### Visual Configuration

The `getNodeConfig()` function maps node types to their visual styling:

```mermaid
graph LR
    getNodeConfig["getNodeConfig()"]
    
    getNodeConfig --> Icons["Icon Mapping"]
    getNodeConfig --> Colors["Color Scheme"]
    getNodeConfig --> Borders["Border Styles"]
    
    Icons --> Type["lucide-react icons<br/>Type, ImageIcon, VideoIcon, etc."]
    Colors --> Tailwind["Tailwind color classes<br/>text-amber-400, text-cyan-400, etc."]
    Borders --> BorderColors["border-amber-500/30, etc."]
```

Sources: [components/nodes/index.tsx:578-594]()

### Dimension Configuration

The `getNodeHeight()` function determines default heights for each node type:

| Node Type | Default Height | Logic |
|-----------|----------------|-------|
| `STORYBOARD_GENERATOR` | `STORYBOARD_NODE_HEIGHT` (constant) | Fixed height for storyboard planning |
| `STORYBOARD_IMAGE` | 600px | Large canvas for grid display |
| `CHARACTER_NODE` | `CHARACTER_NODE_HEIGHT` (constant) | Character sheet layout |
| `DRAMA_ANALYZER` | 600px | Analysis result display |
| `SORA_VIDEO_GENERATOR` | 700px | Task group management UI |
| `SORA_VIDEO_CHILD` | 500px | Video preview + controls |
| `SCRIPT_PLANNER` (with outline) | 500px | Script outline display |
| Fixed-height nodes | `DEFAULT_FIXED_HEIGHT` | `VIDEO_ANALYZER`, `IMAGE_EDITOR`, `PROMPT_INPUT`, `SCRIPT_PLANNER`, `SCRIPT_EPISODE` |
| `AUDIO_GENERATOR` | `AUDIO_NODE_HEIGHT` | Audio waveform display |
| Aspect-ratio nodes | Calculated from aspect ratio | `IMAGE_GENERATOR`, `VIDEO_GENERATOR` |

Sources: [components/nodes/index.tsx:597-612](), [components/nodes/constants.ts:26-30]()

## Node Status Lifecycle

All nodes follow a common status lifecycle defined by the `NodeStatus` enum:

```mermaid
stateDiagram-v2
    [*] --> IDLE: Node created
    IDLE --> WORKING: Action triggered
    WORKING --> SUCCESS: Generation complete
    WORKING --> ERROR: Generation failed
    SUCCESS --> WORKING: Regenerate/Retry
    ERROR --> WORKING: Retry
    SUCCESS --> [*]
    ERROR --> [*]
```

The status values are:
- `IDLE`: Node is ready for input or configuration
- `WORKING`: Node is actively processing (AI generation, API calls, etc.)
- `SUCCESS`: Node has successfully completed its task
- `ERROR`: Node encountered an error during processing

Sources: [types.ts:55-60]()

## Type-Specific Data Interfaces

Several node types utilize specialized data structures defined in `types.ts`:

### Storyboard Shot Structures

| Interface | Purpose | Used By |
|-----------|---------|---------|
| `StoryboardShot` | Basic shot definition with 8 fields | `STORYBOARD_GENERATOR` |
| `DetailedStoryboardShot` | Full shot with camera, timeline, dialogue | `PROMPT_INPUT` (episodeStoryboard) |
| `SplitStoryboardShot` | Individual panel from grid with metadata | `STORYBOARD_SPLITTER`, `STORYBOARD_VIDEO_GENERATOR` |

Sources: [types.ts:79-157]()

### Character Profile Structure

The `CharacterProfile` interface defines a comprehensive character representation with 25+ fields including:
- Basic info: `name`, `alias`, `roleType`, `basicStats`, `profession`
- AI-generated content: `appearance`, `personality`, `motivation`, `values`, `weakness`
- Generated assets: `expressionSheet` (9-grid), `threeViewSheet` (3-view)
- Regeneration support: Stored prompts for expression and three-view
- Status tracking: Individual task statuses for profile, expression, three-view

Sources: [types.ts:159-196]()

### Task Group Structures

Video generation nodes use specialized task structures:

**`SoraTaskGroup`**: Used by `SORA_VIDEO_GENERATOR` to manage batch video generation with 20+ fields including shot data, Sora model config, reference images, provider settings, and generation status.

**`StoryboardVideoGeneratorData`**: Inline data structure for `STORYBOARD_VIDEO_GENERATOR` with shot selection, multi-provider model config, image fusion settings, and child node management.

Sources: [types.ts:458-503](), [types.ts:555-597]()

## Performance Optimization

The node component implements several performance optimizations:

### Memoization Strategy

The `arePropsEqual()` function uses a multi-tier comparison strategy to minimize unnecessary re-renders:

1. **Fast path**: Reference equality check for `node` object and scalar props
2. **Interaction state**: Check drag/resize/selection states
3. **Critical data keys**: Compare 40+ important `node.data` fields using a constant array
4. **Input arrays**: Deep comparison of `inputs` and `inputAssets`

The critical data keys array is defined at module level to avoid allocation on every comparison.

Sources: [components/nodes/index.tsx:68-166]()

### Memoized Event Handlers

Event handlers are memoized using `useCallback` to maintain referential equality across renders:

```typescript
const handleNodeMouseDown = useCallback((e: React.MouseEvent) => onNodeMouseDown(e, node.id), [onNodeMouseDown, node.id]);
const handleResizeMouseDown = useCallback((e: React.MouseEvent) => onResizeMouseDown(e, node.id, nodeWidth, nodeHeight), [onResizeMouseDown, node.id, nodeWidth, nodeHeight]);
```

Sources: [components/nodes/index.tsx:719-725]()

### Style Object Memoization

Container styles are memoized with `useMemo` to prevent object recreation:

```typescript
const containerStyle = useMemo(() => ({
    left: node.x, top: node.y, width: nodeWidth, height: nodeHeight,
    background: isSelected ? 'rgba(28, 28, 30, 0.85)' : 'rgba(28, 28, 30, 0.6)',
    transition: isInteracting ? 'none' : 'all 0.5s cubic-bezier(0.32, 0.72, 0, 1)',
    backdropFilter: isInteracting ? 'none' : 'blur(24px)',
    willChange: isInteracting ? 'left, top, width, height' : 'auto'
}), [node.x, node.y, nodeWidth, nodeHeight, isSelected, isInteracting]);
```

Sources: [components/nodes/index.tsx:709-716]()

## Code Organization

The node implementation is split across multiple files for maintainability:

| File | Responsibility | Lines |
|------|----------------|-------|
| `components/nodes/index.tsx` | Main node component, memoization, event handling | ~750 |
| `components/nodes/MediaContent.tsx` | Node-specific content rendering | ~3000+ |
| `components/nodes/BottomPanel.tsx` | Node-specific bottom control panels | ~2500+ |
| `components/nodes/constants.ts` | Shared constants (dimensions, colors, options) | ~200 |
| `components/nodes/helpers.tsx` | Utility components (SecureVideo, AudioVisualizer, etc.) | ~400 |
| `components/nodes/types.ts` | TypeScript interfaces for node props and context | ~100 |

Sources: [components/nodes/index.tsx:1-749](), [components/nodes/MediaContent.tsx:1-800](), [components/nodes/BottomPanel.tsx:1-857]()

---

