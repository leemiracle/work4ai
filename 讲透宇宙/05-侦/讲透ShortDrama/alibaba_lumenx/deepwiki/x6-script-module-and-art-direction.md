<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · extra page Script Module and Art Direction · fetched 2026-11-12 -->

# Script Module and Art Direction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/scripts/check-playground-colors.mjs
- frontend/src/components/common/GroupedModelGrid.tsx
- frontend/src/components/modals/UploadAssetModal.tsx
- frontend/src/components/modules/ArtDirection.tsx
- frontend/src/components/modules/Cast.tsx
- frontend/src/components/modules/EntityConfirmModal.tsx
- frontend/src/components/modules/ScriptProcessor.tsx
- frontend/src/components/modules/VideoAssembly.tsx
- frontend/src/components/modules/cast/VoiceCloneModal.tsx
- frontend/src/components/modules/cast/VoiceDesignModal.tsx
- frontend/src/components/modules/cast/VoicePickerModal.tsx
- frontend/src/components/series/SeriesArtDirectionPanel.tsx
- frontend/src/components/settings/UpdateChecker.tsx

</details>



This page documents the Script Module, focusing on the `ScriptProcessor` component for script editing and entity management, and the `ArtDirection` module for defining visual styles. It covers how entities are extracted and reconciled, how art styles are recommended and applied, and how style configurations propagate through the pipeline.

---

## Script Processor Module

The Script Processor Module is the first step in the LumenX Studio production pipeline. It provides a script text editor, an AI-powered entity extraction flow, and an entity management panel where characters, scenes, and props extracted from the script can be inspected, edited, and managed. This page documents the `ScriptProcessor` React component and its subcomponents.

For details on the backend LLM processing that parses the script, see [LLM Integration and Prompt Assembly](#2.4). For the Zustand store that holds project and entity state, see [State Management and API Client](#4.2). For the API client methods invoked here, see [State Management and API Client](#4.2).

---

## Component Overview

The `ScriptProcessor` component is defined in [frontend/src/components/modules/ScriptProcessor.tsx]() and renders a two-panel layout:

- **Left panel**: A full-height textarea for editing the raw script text.
- **Right panel** (collapsible): The Entity Recognition Panel, listing all `ScriptNode` objects derived from the current project.

A floating attribute modal overlays both panels when a node is selected, and a `CreateEntityDialog` modal is used to manually add new entities.

**Layout of `ScriptProcessor`**

```mermaid
graph TD
    SP["ScriptProcessor"]
    SP --> LE["Left: Script Editor (textarea)"]
    SP --> EP["Right: Entity Recognition Panel"]
    SP --> AM["Floating Attribute Modal (AnimatePresence)"]
    SP --> CD["CreateEntityDialog (AnimatePresence)"]
    EP --> NL["Node List (ScriptNode[])"]
    EP --> PlusBtn["Plus Button -> setIsCreateDialogOpen"]
    NodeCard["NodeCard (click -> setSelectedNode)"]
    NL --> NodeCard
    NodeCard --> DeleteBtn["Trash2 Button -> handleDeleteNode"]
    AM --> SaveBtn["Save Button -> api.updateAssetAttributes"]
```

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:129-356]()

---

## ScriptNode Interface

`ScriptNode` is a local TypeScript interface that provides a flat, unified representation of characters, scenes, and props extracted from the backend `Project` model. It is defined at [frontend/src/components/modules/ScriptProcessor.tsx:9-19]().

| Field | Type | Applicable To | Description |
|---|---|---|---|
| `type` | `"character" \| "scene" \| "prop"` | All | Entity category |
| `id` | `string` (optional) | All | Backend entity ID |
| `name` | `string` | All | Display name |
| `desc` | `string` | All | Visual description |
| `age` | `string` (optional) | character | Character age |
| `gender` | `string` (optional) | character | Character gender |
| `clothing` | `string` (optional) | character | Clothing description |
| `visual_weight` | `number` (optional) | character, scene | Importance scale 1–5 |

The component populates `nodes: ScriptNode[]` from `currentProject` in a `useEffect` that runs whenever `currentProject` changes [frontend/src/components/modules/ScriptProcessor.tsx:50-88](). The mapping is:

- `currentProject.characters` → `type: "character"`, mapping `description → desc`, `age`, `gender`, `clothing`, `visual_weight`
- `currentProject.scenes` → `type: "scene"`, mapping `description → desc`, `visual_weight`
- `currentProject.props` → `type: "prop"`, mapping `description → desc`

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:9-19](), [frontend/src/components/modules/ScriptProcessor.tsx:50-88]()

---

## Entity Extraction Flow

Clicking the "提取实体" (Extract Entities) button triggers `handleAnalyze`, which calls `analyzeProject(script)` from `useProjectStore`.

**Entity Extraction Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant ScriptProcessor
    participant useProjectStore
    participant api_ts as "api.ts"
    participant Backend as "PUT /projects/{id}/reparse"

    User->>ScriptProcessor: "Click 提取实体"
    ScriptProcessor->>useProjectStore: "analyzeProject(script)"
    useProjectStore->>useProjectStore: "set({ isAnalyzing: true })"
    useProjectStore->>api_ts: "api.extractPreview(currentProject.id, script)"
    api_ts->>Backend: "PUT /projects/{scriptId}/extract_preview { script_text }"
    Backend-->>api_ts: "ExtractionPreview (characters, scenes, props)"
    api_ts-->>useProjectStore: "preview"
    useProjectStore->>useProjectStore: "set({ pendingExtraction: preview, pendingExtractionScript: script, isAnalyzing: false })"
    useProjectStore-->>ScriptProcessor: "pendingExtraction updated"
    ScriptProcessor->>ScriptProcessor: "useEffect -> open ReconcileModal if series_id"
```

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:100-147](), [frontend/src/store/projectStore.ts:261-287](), [frontend/src/lib/api.ts:72-75]()

The `isAnalyzing` boolean from the store drives the spinner animation on the "提取实体" button and its disabled state.

### Entity Reconciliation (`EntityConfirmModal`)

After `api.extractPreview` completes, if the current project belongs to a series (`currentProject?.series_id` is not null), a `lumenx:openReconcile` event is dispatched [frontend/src/components/modules/ScriptProcessor.tsx:90-98](). This event is handled by `ScriptProcessor` to open the `ReconcileModal` (which is `EntityConfirmModal` in the codebase) [frontend/src/components/modules/EntityConfirmModal.tsx]().

The `EntityConfirmModal` allows users to:
- **Review extracted entities**: See newly extracted characters, scenes, and props.
- **Reconcile with existing series entities**: Match new entities to existing ones in the series or create new ones.
- **Confirm or discard**: Apply the changes to the project or cancel.

This reconciliation step is crucial for maintaining consistency across episodes in a series.

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:90-98](), [frontend/src/components/modules/EntityConfirmModal.tsx]()

---

## Script Text Editing

The script textarea at [frontend/src/components/modules/ScriptProcessor.tsx:157-170]() is an uncontrolled-style textarea bound to local `script` state. On every keystroke, it:

1. Updates local `script` state via `setScript`.
2. Calls `updateProject(currentProject.id, { originalText: newText })` to keep the Zustand store's `currentProject.originalText` in sync.

This local sync does **not** persist to the backend — persistence only happens when the user triggers `handleAnalyze` (re-parse).

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:157-170]()

---

## Entity Recognition Panel

The right panel is animated with `framer-motion` and toggled by a collapse button [frontend/src/components/modules/ScriptProcessor.tsx:174-245](). It renders each `ScriptNode` as a card with:

- An icon indicating type: `User` (blue) for characters, `MapPin` (green) for scenes, `Box` (yellow) for props.
- A `visual_weight` bar (5-segment indicator) shown when `node.visual_weight` is set.
- A `Trash2` delete button visible on hover, calling `handleDeleteNode`.
- Click on the card → `setSelectedNode(node)` to open the attribute modal.

A `+` button in the panel header opens the `CreateEntityDialog`.

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:174-245]()

---

## CRUD Operations

### Delete Entity

`handleDeleteNode` at [frontend/src/components/modules/ScriptProcessor.tsx:150-166]() dispatches to the correct `crudApi` method based on `node.type`, then refreshes the project:

| `node.type` | API call |
|---|---|
| `"character"` | `crudApi.deleteCharacter(projectId, node.id)` |
| `"scene"` | `crudApi.deleteScene(projectId, node.id)` |
| `"prop"` | `crudApi.deleteProp(projectId, node.id)` |

After deletion, `api.getProject(currentProject.id)` is called to fetch the updated project, which is then written to the store via `updateProject`.

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:150-166]()

### Create Entity

`handleCreateNode` at [frontend/src/components/modules/ScriptProcessor.tsx:356]() receives `{ name, description, type }` from `CreateEntityDialog` and dispatches:

| `data.type` | API call |
|---|---|
| `"character"` | `crudApi.createCharacter(projectId, data)` |
| `"scene"` | `crudApi.createScene(projectId, data)` |
| `"prop"` | `crudApi.createProp(projectId, data)` |

After creation, the project is re-fetched and the store is updated.

**CRUD Call Graph**

```mermaid
flowchart TD
    SP["ScriptProcessor"]
    SP -->|"handleDeleteNode"| D{"node.type?"}
    D -->|"character"| DC["crudApi.deleteCharacter"]
    D -->|"scene"| DS["crudApi.deleteScene"]
    D -->|"prop"| DP["crudApi.deleteProp"]

    SP -->|"handleCreateNode"| C{"node.type?"}
    C -->|"character"| CC["crudApi.createCharacter"]
    C -->|"scene"| CS["crudApi.createScene"]
    C -->|"prop"| CP["crudApi.createProp"]

    DC --> GET["api.getProject -> updateProject"]
    DS --> GET
    DP --> GET
    CC --> GET
    CS --> GET
    CP --> GET
```

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:150-166](), [frontend/src/components/modules/ScriptProcessor.tsx:356](), [frontend/src/lib/api.ts:504-550]()

---

## Attribute Editing Modal

When a `ScriptNode` is selected, a full-screen overlay renders at [frontend/src/components/modules/ScriptProcessor.tsx:248-356](). The modal presents:

- **Visual Description** (`desc`): textarea, editable for all entity types.
- **Age**, **Gender**, **Clothing**: text inputs shown only for `type === "character"`.
- **Visual Weight**: a 1–5 button row shown for `character` and `scene` types. The tooltip labels convey: `1` = background extra, `3` = supporting character, `5` = core protagonist (requires LoRA training).

All edits via form fields call `handleNodeUpdate`, which updates local `nodes[]` state and `selectedNode` immediately without any API call [frontend/src/components/modules/ScriptProcessor.tsx:123-127]().

The **"保存配置"** (Save Configuration) button at [frontend/src/components/modules/ScriptProcessor.tsx:344-356]() persists edits to the backend by constructing an `attributes` object and calling `api.updateAssetAttributes(projectId, node.id, node.type, attributes)`. On success it calls `updateProject` with the returned updated project.

**Attribute fields sent per entity type:**

| Field | Character | Scene | Prop |
|---|---|---|---|
| `description` | ✓ | ✓ | ✓ |
| `visual_weight` | ✓ | ✓ | — |
| `age` | ✓ | — | — |
| `gender` | ✓ | — | — |
| `clothing` | ✓ | — | — |

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:248-356](), [frontend/src/lib/api.ts:358-365]()

---

## CreateEntityDialog Sub-component

`CreateEntityDialog` is defined at [frontend/src/components/modules/ScriptProcessor.tsx:356](). It is a self-contained modal with:

- A type selector toggle between `"character"`, `"scene"`, and `"prop"`.
- A **Name** text input (required).
- A **Description** textarea.
- A **Create** button calling `onCreate({ name, description, type })`.

It renders into the same `z-50` overlay layer as the attribute modal. The `onClose` and `onCreate` handlers are passed down from `ScriptProcessor`.

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:356]()

---

## State Dependencies

**Component state and store connections**

```mermaid
flowchart TD
    subgraph "useProjectStore (Zustand)"
        CP["currentProject"]
        UP["updateProject()"]
        AP["analyzeProject()"]
        IA["isAnalyzing"]
        PE["pendingExtraction"]
    end

    subgraph "ScriptProcessor (local state)"
        SC["script: string"]
        ND["nodes: ScriptNode[]"]
        SN["selectedNode: ScriptNode | null"]
        SP2["showPanel: boolean"]
        ICD["isCreateDialogOpen: boolean"]
        RO["reconcileOpen: boolean"]
    end

    CP -->|"useEffect sync"| ND
    CP -->|"originalText"| SC
    AP -->|"sets"| IA
    IA -->|"drives button disabled + spinner"| SC
    PE -->|"triggers"| RO

    SC -->|"updateProject on change"| UP
    SN -->|"api.updateAssetAttributes on save"| CP
```

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:21-35](), [frontend/src/store/projectStore.ts:189-231]()

---

## API Methods Used

| Method | Location | Purpose |
|---|---|---|
| `analyzeProject(script)` | `useProjectStore` | Re-parse script via `PUT /projects/{id}/reparse` |
| `api.extractPreview(projectId, script)` | `api.ts` | Extract entities from script for preview/reconciliation |
| `api.getProject(id)` | `api.ts` | Refresh project after CRUD ops |
| `api.updateAssetAttributes(...)` | `api.ts` | Persist attribute edits from the modal |
| `crudApi.createCharacter(...)` | `api.ts` | Create a new character entity |
| `crudApi.deleteCharacter(...)` | `api.ts` | Delete a character entity |
| `crudApi.createScene(...)` | `api.ts` | Create a new scene entity |
| `crudApi.deleteScene(...)` | `api.ts` | Delete a scene entity |
| `crudApi.createProp(...)` | `api.ts` | Create a new prop entity |
| `crudApi.deleteProp(...)` | `api.ts` | Delete a prop entity |
| `updateProject(id, data)` | `useProjectStore` | Write refreshed project back to store |

Sources: [frontend/src/lib/api.ts:49-586](), [frontend/src/store/projectStore.ts:261-287]()

---

## Art Direction Module

The `ArtDirection` module, implemented in [frontend/src/components/modules/ArtDirection.tsx](), allows users to define and apply a visual style to their project. This style influences subsequent asset generation steps (e.g., character images, scene backgrounds, storyboard frames).

### Core Functionality

The module provides:
- **Style Recommendation**: AI-generated style suggestions.
- **Style Presets**: Predefined visual styles.
- **Custom Styles**: User-defined styles with positive and negative prompts.
- **Series-level Inheritance**: Art direction can be inherited from a parent series.
- **Prompt Management**: Editing positive and negative prompts for selected styles.

Sources: [frontend/src/components/modules/ArtDirection.tsx:1-1204]()

### Data Flow and State Management

The `ArtDirection` component interacts heavily with the `useProjectStore` Zustand store to manage the current project's art direction settings.

```mermaid
graph TD
    User[("User Interaction")] --> ArtDirectionComponent["ArtDirection (frontend/src/components/modules/ArtDirection.tsx)"]

    subgraph Frontend State
        ADState["Local State (selectedStyle, customStyles, aiRecommendations, presets, categories, etc.)"]
        ProjectStore["useProjectStore (currentProject, updateProject, analyzeArtStyle, isAnalyzingArtStyle)"]
    end

    subgraph Backend API
        API["api.ts (getStylePresets, analyzeArtStyle, updateProjectArtDirection, updateSeries, getSeries, clearProjectArtDirection)"]
    end

    ArtDirectionComponent --> ADState
    ArtDirectionComponent --> ProjectStore
    ProjectStore --> API
    API --> Backend["Backend (src/apps/comic_gen/api.py)"]

    ADState -- "Updates UI" --> ArtDirectionComponent
    ProjectStore -- "Provides project data" --> ArtDirectionComponent
    Backend -- "Returns data" --> API
    API -- "Updates project/series" --> ProjectStore
```

Sources: [frontend/src/components/modules/ArtDirection.tsx:1-1204](), [frontend/src/store/projectStore.ts]()

Key state variables and their roles:
- `currentProject`: The active project, containing its `art_direction` configuration.
- `selectedStyle`: The currently chosen `StyleConfig` for the project.
- `customStyles`: User-created styles.
- `aiRecommendations`: Styles suggested by AI.
- `presets`, `categories`: Loaded from `api.getStylePresets()`.
- `seriesBaseline`: The `StyleConfig` inherited from the parent series, if any.

Sources: [frontend/src/components/modules/ArtDirection.tsx:20-29](), [frontend/src/components/modules/ArtDirection.tsx:56-59]()

### Style Recommendation

The "AI 推荐" (AI Recommendation) feature is triggered by `analyzeArtStyle` from `useProjectStore` [frontend/src/components/modules/ArtDirection.tsx:20](). This calls the backend API to generate `ai_recommendations` based on the script content. These recommendations are then displayed to the user.

Sources: [frontend/src/components/modules/ArtDirection.tsx:20]()

### Style Presets and Custom Styles

The module fetches a list of `StylePreset` and `StylePresetCategory` objects from the backend via `api.getStylePresets()` [frontend/src/components/modules/ArtDirection.tsx:130](). These presets are displayed in a categorized grid. Users can select a preset, or create/edit custom styles.

Each `StyleConfig` (whether preset, recommended, or custom) includes:
- `id`: Unique identifier.
- `name`: Display name.
- `positive_prompt`: Text to guide image generation (e.g., "cinematic lighting, vibrant colors").
- `negative_prompt`: Text to avoid in image generation (e.g., "blurry, low quality").

Sources: [frontend/src/components/modules/ArtDirection.tsx:130](), [frontend/src/components/modules/ArtDirection.tsx:134-142]()

### Series-level Art Direction

LumenX supports inheriting art direction from a parent series.
- If a project is part of a series (`currentProject?.series_id` is set) and has no explicit `art_direction` configured, it **inherits** the `art_direction` from the series (`seriesBaseline`) [frontend/src/components/modules/ArtDirection.tsx:66-78]().
- Users can **override** the series baseline by applying a project-specific style.
- A project's art direction can be **promoted** to become the series baseline [frontend/src/components/modules/ArtDirection.tsx:114-128]().
- The project's art direction can be **reset** to inherit from the series again [frontend/src/components/modules/ArtDirection.tsx:88-112]().

This inheritance mechanism ensures visual consistency across episodes in a series while allowing for episode-specific variations.

Sources: [frontend/src/components/modules/ArtDirection.tsx:66-78](), [frontend/src/components/modules/ArtDirection.tsx:88-112](), [frontend/src/components/modules/ArtDirection.tsx:114-128]()

### Prompt Management

Users can edit the `positive_prompt` and `negative_prompt` associated with a selected style. These prompts are crucial for guiding the image generation models. The `resolvePositivePrompt` helper function ensures that the correct positive prompt is displayed, falling back to the preset's prompt if a custom one isn't defined [frontend/src/components/modules/ArtDirection.tsx:134-142]().

Sources: [frontend/src/components/modules/ArtDirection.tsx:134-142]()

### Downstream Propagation of `style_config`

The `style_config` chosen in the Art Direction module is stored within the `currentProject.art_direction.style_config` object in the `useProjectStore`. This `style_config` is then propagated downstream to other modules that perform asset generation.

For example, when generating character images, scene images, or storyboard frames, the `AssetGenerator` (backend) and `StoryboardR2V` (frontend) modules access this `style_config` to construct appropriate prompts for the underlying image/video generation models. The `positive_prompt` and `negative_prompt` from the `style_config` are appended or prepended to the entity-specific prompts, ensuring that all generated visuals adhere to the chosen art style.

This centralized `style_config` ensures a consistent visual aesthetic throughout the entire project pipeline.

Sources: [frontend/src/components/modules/ArtDirection.tsx:1-1204](), [frontend/src/store/projectStore.ts]()

---

