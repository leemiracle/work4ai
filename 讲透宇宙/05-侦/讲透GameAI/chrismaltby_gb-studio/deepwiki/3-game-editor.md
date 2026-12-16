<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · page 3 Game Editor · fetched 2026-11-12 -->

# Game Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/world/WorldPage.tsx
- src/components/world/WorldView.tsx
- src/components/world/entities/scenes/cursor/modes/useSceneGridSelectionCursorMode.tsx
- src/components/world/inspector/WorldInspectorRouter.tsx
- src/components/world/navigator/WorldNavigator.tsx
- src/components/world/toolbar/ToolPicker.tsx
- src/shared/lib/tiles/grid.ts
- src/store/features/editor/editorState.ts
- test/components/world/entities/scenes/cursor/modes/useSceneGridSelectionCursorMode.test.tsx
- test/store/features/editor/editorState.test.ts
- test/tiles/grid.test.ts

</details>



The Game Editor is the core visual workspace in GB Studio where developers design and structure their Game Boy games. It coordinates multiple specialized panels, canvas views, and tools—managed centrally by the Redux store in `src/store/features/editor/editorState.ts:1-220]()`—to enable seamless creation of worlds, scenes, actors, triggers, and graphical assets.

```mermaid
flowchart TD
    subgraph "Game_Editor_Workspace"
        WE["World Editor\n(WorldView.tsx)"]
        SM["Scene Management\n(SceneView.tsx)"]
        AS["Actor & Trigger System"]
        SE["Sprite Editor"]
        NI["Navigators & Inspectors\n(WorldNavigator.tsx)"]
    end
    
    NI --> |"selects"| WE
    WE --> |"contains"| SM
    SM --> |"contains"| AS
    NI --> |"inspects"| NI
    
    subgraph "State & Storage"
        ED["EditorState\n(editorState.ts)"]
    end
    
    WE -.-> ED
    SM -.-> ED
    AS -.-> ED
```

Sources:
- [src/store/features/editor/editorState.ts:1-220]()
- [src/components/world/WorldView.tsx:1-60]()
- [src/components/world/navigator/WorldNavigator.tsx:1-48]()

## 3.1. World Editor

The World Editor provides a bird's-eye canvas (`WorldView.tsx`) where all scenes and notes within a project are laid out [src/components/world/WorldView.tsx:111-166]()]. Users can select editing tools via `ToolPicker.tsx` [src/components/world/toolbar/ToolPicker.tsx:38-70](), navigate using zoom and scroll coordinates, create scene connections, and execute clipboard operations.

For details, see [World Editor](#3.1).

Sources:
- [src/components/world/WorldView.tsx:111-166]()
- [src/components/world/toolbar/ToolPicker.tsx:38-70]()

## 3.2. Scene Management

Scene Management covers individual scene architecture, tilemap layouts, collision data, and multi-layered editing. Redux reducers and grid helpers handle operations like grid selections, copying, and pasting tile data (`src/shared/lib/tiles/grid.ts:1-125]`). Inspector panes allow configuring background assignments and color modes.

For details, see [Scene Management](#3.2).

Sources:
- [src/shared/lib/tiles/grid.ts:1-125]()
- [src/components/world/inspector/WorldInspectorRouter.tsx:14-50]()

## 3.3. Actor & Trigger System

The Actor & Trigger System handles interactive entities placed inside scenes, including non-player characters, enemies, the player start position, and spatial trigger zones [src/components/world/inspector/WorldInspectorRouter.tsx:28-33]()]. Prefabs enable reusable entity templates across multiple scenes, configured through dedicated inspector routers and reducers [src/store/features/editor/editorState.ts:36-60]().

For details, see [Actor & Trigger System](#3.3).

Sources:
- [src/components/world/inspector/WorldInspectorRouter.tsx:28-33]()
- [src/store/features/editor/editorState.ts:36-60]()

## 3.4. Sprite Editor

The Sprite Editor manages metasprites, tile palettes, animation timelines, and sprite tile detection [src/store/features/editor/editorState.ts:199-211]()]. It enables the assembly of multi-tile character and object animations used throughout game scenes.

For details, see [Sprite Editor](#3.4).

Sources:
- [src/store/features/editor/editorState.ts:199-211]()

## 3.5. Navigators & Inspectors

Navigators and inspectors provide hierarchical browsing and property editing for all project resources. The `WorldNavigator.tsx` sidebar organizes panes for scenes, prefabs, custom events, constants, and variables [src/components/world/navigator/WorldNavigator.tsx:34-40](), while `WorldInspectorRouter.tsx` dynamically routes inspection panels based on active entity selections [src/components/world/inspector/WorldInspectorRouter.tsx:14-52]().

For details, see [Navigators & Inspectors](#3.5).

Sources:
- [src/components/world/navigator/WorldNavigator.tsx:34-40]()
- [src/components/world/inspector/WorldInspectorRouter.tsx:14-52]()

---

