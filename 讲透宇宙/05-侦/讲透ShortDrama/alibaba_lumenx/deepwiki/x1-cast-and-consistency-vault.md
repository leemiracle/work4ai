<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · extra page Cast and Consistency Vault · fetched 2026-11-12 -->

# Cast and Consistency Vault

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ArtDirection.tsx
- frontend/src/components/modules/AssetGrid.tsx
- frontend/src/components/modules/Cast.tsx
- frontend/src/components/modules/CharacterWorkbench.tsx
- frontend/src/components/modules/ConsistencyVault.tsx
- frontend/src/components/modules/StoryboardComposer.tsx
- frontend/src/components/modules/cast/CastWorkbenchModal.tsx
- frontend/src/components/modules/cast/VoiceCloneModal.tsx
- frontend/src/components/modules/cast/VoiceDesignModal.tsx
- frontend/src/components/modules/cast/VoicePickerModal.tsx
- frontend/src/components/modules/storyboard-r2v/AssetDrawer.tsx
- frontend/src/components/modules/storyboard-r2v/VideoConfigModal.tsx
- frontend/src/components/project/CreateProjectDialog.tsx
- src/apps/comic_gen/assets.py

</details>



This page documents the asset management features within LumenX Studio, focusing on the **Cast** module (for the unified R2V workflow) and the legacy **Consistency Vault** (for the I2V workflow). These modules provide interfaces for browsing, generating, uploading, and managing reference images and motion-reference videos for characters, scenes, and props. They are crucial for building and maintaining the visual reference library consumed by downstream modules like Storyboard and Video Generation.

The scope includes the frontend components `frontend/src/components/modules/Cast.tsx`, `frontend/src/components/modules/cast/CastWorkbenchModal.tsx`, `frontend/src/components/modules/ConsistencyVault.tsx`, and `frontend/src/components/modules/CharacterWorkbench.tsx`, along with shared sub-components like `VariantSelector`, `VideoVariantSelector`, `UploadAssetModal`, `VoicePickerModal`, `VoiceCloneModal`, and `VoiceDesignModal`. For backend asset generation logic, refer to [2.5. Asset Generation](). For how these assets are consumed, see [4.3.3. Storyboard R2V Workbench]() and [4.3.4. Legacy Storyboard, Motion and Assembly]().

## Workflow Modes and Module Selection

LumenX Studio supports two primary workflow modes, which dictate which asset management module is presented to the user:

-   **Unified R2V Workflow (`workflowMode: "r2v"`)**: Uses the **Cast** module (`frontend/src/components/modules/Cast.tsx`) and the **CastWorkbenchModal** (`frontend/src/components/modules/cast/CastWorkbenchModal.tsx`). This is the recommended and default workflow for new projects.
-   **Legacy I2V Workflow (`workflowMode: "i2v_legacy"`)**: Uses the **Consistency Vault** module (`frontend/src/components/modules/ConsistencyVault.tsx`) and the **CharacterWorkbench** (`frontend/src/components/modules/CharacterWorkbench.tsx`). This mode is maintained for compatibility with older projects.

The `CreateProjectDialog` allows users to select the workflow mode when creating a new project [frontend/src/components/project/CreateProjectDialog.tsx:105-136]().

## Cast Module (Unified R2V Workflow)

The `Cast` module (`frontend/src/components/modules/Cast.tsx`) is the asset management step for the R2V workflow. It provides a read-only, per-episode view of frame-referenced assets (characters, scenes, props).

### Design Principles

-   **Per-episode lens**: Displays assets relevant to the current episode, aggregated from frame references.
-   **Three sections**: Organizes assets into Characters, Scenes, and Props.
-   **Status badges**: Indicates asset readiness (`ready`, `pending`, `new`).
-   **Workbench launcher**: Clicking an asset opens the `CastWorkbenchModal` for generation and variant selection.

Sources: [frontend/src/components/modules/Cast.tsx:2-20]()

### Data Aggregation

The `Cast` module aggregates asset data from `currentProject.frames`, `currentProject.characters`, `currentProject.scenes`, and `currentProject.props`. It calculates `appearances` (how many frames reference an asset) and determines `status` based on the presence of a `referenceImageUrl`. Assets without a reference image are marked `pending`.

The `resolveCharacterImage`, `resolveSceneImage`, and `resolvePropImage` functions handle legacy fallback URLs to ensure existing data renders correctly during migration to the unified `reference_sheet` schema.

Sources: [frontend/src/components/modules/Cast.tsx:110-148](), [frontend/src/components/modules/Cast.tsx:52-73]()

### Cast Workbench Modal

The `CastWorkbenchModal` (`frontend/src/components/modules/cast/CastWorkbenchModal.tsx`) is a unified interface for generating and iterating on reference images for a single character, scene, or prop.

#### Design Intent

-   **Single prompt**: For characters, the legacy `headshot`/`full_body`/`three_view` triplet is fused into a single "character reference sheet" composition. Scenes and props have their own templates.
-   **Editable prompt**: Prompt templates are pre-filled but fully editable. The art-direction style is shown read-only.
-   **Variant gallery**: Generated variants appear in a side gallery. Clicking a variant selects it as the entity's reference image. Multiple re-rolls accumulate.
-   **Toast notifications**: Provides feedback for long-running generation tasks.

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:2-19]()

#### Generation Flow

The generation process within `CastWorkbenchModal` involves:

1.  **Prompt Construction**: The prompt is built from the entity's name, description, and a composition guidance template (e.g., `CHARACTER_TEMPLATES` for characters [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:101-125]()). The project's art direction style is appended by the backend if `apply_style` is true.
2.  **API Call**: `api.generateAsset` is called with the constructed prompt, negative prompt, model, and size.
3.  **Task Polling**: `startAssetPoll` initiates an interval to poll `api.getTaskStatus` for the returned `taskId`.
4.  **State Update**: On completion or failure, the project store is updated, and toast notifications are displayed.

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:37-84](), [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:300-340]()

#### Asset Locking

The `CastWorkbenchModal` allows users to "lock" an asset, preventing further AI generation for it. This is useful when a satisfactory reference image has been achieved. The lock state is managed by `api.toggleAssetLock`.

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:400-410]()

#### Voice Picker, Clone, and Design Modals

For characters, the `CastWorkbenchModal` integrates voice management through `VoicePickerModal`, `VoiceCloneModal`, and `VoiceDesignModal`.

-   **`VoicePickerModal`**: Allows selecting a voice for a character from system voices, cloned voices, or designed voices. It supports previewing voices and applies the selected voice to the character.
    -   **System Voices**: Fetched via `api.getVoices()`.
    -   **Custom Voices (Clone/Design)**: Fetched via `api.listCustomVoices(seriesId)`.
    -   **Preview**: `api.previewVoice` generates and plays audio for a given voice ID and sample text.
    -   **Deletion**: `api.deleteCustomVoice` removes custom voices.
    Sources: [frontend/src/components/modules/cast/VoicePickerModal.tsx:1-176]()
-   **`VoiceCloneModal`**: (Not shown in provided code, but referenced) Allows users to clone a voice.
-   **`VoiceDesignModal`**: (Not shown in provided code, but referenced) Allows users to design a custom voice.

These voice modals are opened from the `CastWorkbenchModal` when managing a character.

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:690-700]()

### Cast Module Component Architecture

```mermaid
graph TD
  Cast["Cast\n(modules/Cast.tsx)"]
  Cast --> CWM["CastWorkbenchModal\n(modules/cast/CastWorkbenchModal.tsx)"]
  CWM --> VPM["VoicePickerModal\n(modules/cast/VoicePickerModal.tsx)"]
  VPM --> VCM["VoiceCloneModal\n(modules/cast/VoiceCloneModal.tsx)"]
  VPM --> VDM["VoiceDesignModal\n(modules/cast/VoiceDesignModal.tsx)"]
  CWM --> GMG["GroupedModelGrid\n(common/GroupedModelGrid.tsx)"]
  CWM --> PI["PreviewImage\n(shared/preview/PreviewImage.tsx)"]
  CWM --> VS["VariantSelector\n(common/VariantSelector.tsx)"]
  Cast --> PI_Cast["PreviewImage"]
  Cast --> LBP["LightboxProvider\n(shared/preview/LightboxProvider.tsx)"]
  Cast --> WAB["WorkflowActionButton\n(shared/WorkflowActionButton.tsx)"]
  Cast --> SPH["StepPageHeader\n(shared/StepPageHeader.tsx)"]
```

Sources: [frontend/src/components/modules/Cast.tsx:32](), [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:29-31](), [frontend/src/components/modules/cast/VoicePickerModal.tsx:28-30]()

### Generation Task Polling (Unified)

The `startAssetPoll` function in `CastWorkbenchModal.tsx` manages the polling for asset generation tasks.

```mermaid
sequenceDiagram
  participant "User" as U
  participant "CastWorkbenchModal" as CWM
  participant "useProjectStore" as PS
  participant "api.generateAsset" as GA
  participant "api.getTaskStatus" as GTS
  participant "api.getProject" as GP
  participant "toastStore" as TS

  U->>CWM: "Click Generate"
  CWM->>PS: "addGeneratingTask(entityId, generationType)"
  CWM->>GA: "POST /projects/{id}/assets/{assetId}/generate"
  GA-->>CWM: "{ _task_id }"
  CWM->>CWM: "startAssetPoll(entityId, taskId, ...)"
  loop "every 2.5 seconds"
    CWM->>GTS: "GET /tasks/{taskId}/status"
    GTS-->>CWM: "{ status: 'completed' | 'failed' | 'processing' }"
    alt "status == 'completed'"
      CWM->>CWM: "clearInterval"
      CWM->>PS: "removeGeneratingTask"
      CWM->>GP: "GET /projects/{id}"
      GP-->>CWM: "freshProjectData"
      CWM->>PS: "updateProject(projectId, freshProjectData)"
      CWM->>TS: "toast.success('Generation complete')"
      break
    alt "status == 'failed'"
      CWM->>CWM: "clearInterval"
      CWM->>PS: "removeGeneratingTask"
      CWM->>TS: "toast.error('Generation failed')"
      break
    end
  end
```

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:37-84]()

## Consistency Vault (Legacy I2V Workflow)

The `ConsistencyVault` module (`frontend/src/components/modules/ConsistencyVault.tsx`) is the legacy asset management step for the I2V workflow. It provides a tabbed browser for viewing, generating, uploading, and managing reference images and motion-reference videos for characters, scenes, and props.

### Component Architecture

**Consistency Vault component tree**

```mermaid
graph TD
  CV["ConsistencyVault\n(modules/ConsistencyVault.tsx)"]
  
  CV -->|"activeTab === character"| CW["CharacterWorkbench\n(modules/CharacterWorkbench.tsx)"]
  CV -->|"activeTab === scene/prop"| CDM["CharacterDetailModal\n(inline in ConsistencyVault.tsx)"]
  CV --> AC["AssetCard\n(inline in ConsistencyVault.tsx)"]
  CV --> CAD["CreateAssetDialog\n(inline in ConsistencyVault.tsx)"]
  CV --> UAM["UploadAssetModal\n(modals/UploadAssetModal.tsx)"]
  
  CW --> WP1["WorkbenchPanel\nfull_body"]
  CW --> WP2["WorkbenchPanel\nthree_view"]
  CW --> WP3["WorkbenchPanel\nheadshot"]
  WP1 --> VS1["VariantSelector\n(common/VariantSelector.tsx)"]
  WP2 --> VS2["VariantSelector"]
  WP3 --> VS3["VariantSelector"]
  WP1 --> VVS1["VideoVariantSelector\n(common/VideoVariantSelector.tsx)"]
  WP3 --> VVS3["VideoVariantSelector"]
  
  CDM --> VS4["VariantSelector"]
  CDM --> VVS4["VideoVariantSelector"]
```

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:1-50](), [frontend/src/components/modules/CharacterWorkbench.tsx:1-30]()

### Tabbed Asset Browser

`ConsistencyVault` renders a top-level tab bar for three asset types. `activeTab` drives which list is displayed and which `crudApi` methods are called.

| Tab | Icon | Data source | `crudApi` used |
|---|---|---|---|
| `character` | `User` | `currentProject.characters` | `createCharacter`, `deleteCharacter` |
| `scene` | `MapPin` | `currentProject.scenes` | `createScene`, `deleteScene` |
| `prop` | `Box` | `currentProject.props` | `createProp`, `deleteProp` |

The `assets` variable is computed directly from `currentProject` based on the active tab.
The asset grid renders one `AssetCard` per entry and appends a "Add {activeTab}" card that opens `CreateAssetDialog`.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:20-21](), [frontend/src/components/modules/ConsistencyVault.tsx:355-444]()

### AssetCard

`AssetCard` (defined inline in `ConsistencyVault.tsx`) renders a thumbnail card for a single asset. It surfaces:

-   The asset's primary image (first available variant URL).
-   A generating spinner overlay when `isAssetGenerating(asset.id)` is true.
-   Quick-action buttons for generate, upload, lock/unlock, and delete.
-   A click handler that sets `selectedAssetId` and `selectedAssetType`, which opens either `CharacterWorkbench` or `CharacterDetailModal` via `AnimatePresence`.

The lock toggle calls `api.toggleAssetLock` directly and refreshes the project on success.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:414-430]()

### Generation State Management

Generation status is tracked globally in the `useProjectStore` Zustand store so that in-progress tasks survive tab navigation. Each task is stored as `{ assetId, generationType, batchSize }`.

| Store action | When called |
|---|---|
| `addGeneratingTask(assetId, generationType, batchSize)` | Immediately before calling the API |
| `removeGeneratingTask(assetId, generationType)` | On poll completion (success or failure) |

Helper selectors:

-   `isAssetGenerating(assetId)` — returns `true` if any task exists for that asset.
-   `getAssetGeneratingTypes(assetId)` — returns `[{ type, batchSize }]` for all in-flight tasks for that asset.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:23-57]()

### Image Generation Flow (`handleGenerate`)

**`handleGenerate` polling flow**

```mermaid
sequenceDiagram
  participant "User" as U
  participant "ConsistencyVault" as CV
  participant "api.generateAsset" as GA
  participant "api.getTaskStatus (poll)" as GTS
  participant "api.getProject" as GP
  participant "useProjectStore" as PS

  U->>CV: "Click generate"
  CV->>PS: "addGeneratingTask(assetId, generationType, batchSize)"
  CV->>GA: "POST /projects/{id}/assets/{assetId}/generate"
  GA-->>CV: "{ _task_id }"
  loop "every 2 seconds"
    CV->>GTS: "GET /tasks/{task_id}/status"
    GTS-->>CV: "{ status: pending | processing | completed | failed }"
  end
  CV->>GP: "GET /projects/{id}"
  GP-->>CV: "updatedProject"
  CV->>PS: "updateProject + removeGeneratingTask"
```

Key parameters passed to `api.generateAsset`:

| Parameter | Source |
|---|---|
| `projectId` | `currentProject.id` |
| `assetId` | from the clicked asset |
| `type` | `activeTab` (`"character"`, `"scene"`, `"prop"`) |
| `stylePrompt` | `currentProject.art_direction.style_config.positive_prompt` |
| `generationType` | defaults to `"all"`; can be `"full_body"`, `"three_view"`, `"headshot"` |
| `prompt` | custom prompt text |
| `applyStyle` | boolean from style settings |
| `negativePrompt` | from style/advanced settings |
| `batchSize` | 1–4, controlled in `VariantSelector` |
| `t2iModel` | `currentProject.model_settings.t2i_model` |

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:69-160]()

### Video Generation Flow (`handleGenerateVideo`)

`handleGenerateVideo` creates motion-reference videos by calling `api.generateMotionRef`. It maps asset-level sub-types to backend asset type values:

| `type` arg | `assetSubType` arg | `finalAssetType` sent | `generationType` key |
|---|---|---|---|
| `"character"` | `"full_body"` (default) | `"full_body"` | `"video_full_body"` |
| `"character"` | `"head_shot"` | `"head_shot"` | `"video_head_shot"` |
| `"scene"` | any | `"scene"` | `"video_full_body"` |
| `"prop"` | any | `"prop"` | `"video_full_body"` |

Polling occurs every 3 seconds (vs. 2 seconds for images). On completion, `api.getProject` is called to refresh the project state.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:207-297]()

### CharacterWorkbench (Character Modal)

When a character asset is clicked, `CharacterWorkbench` (`frontend/src/components/modules/CharacterWorkbench.tsx`) opens as a full-screen overlay. It presents three side-by-side `WorkbenchPanel` columns, one for each image type.

**CharacterWorkbench panel layout**

```mermaid
graph LR
  CW["CharacterWorkbench"]
  CW --> P1["WorkbenchPanel\n1. Master Asset (full_body)\naspectRatio=9:16"]
  CW --> P2["WorkbenchPanel\n2. Three-Views (three_view)\naspectRatio=16:9\nisLocked if no full_body"]
  CW --> P3["WorkbenchPanel\n3. Avatar/Headshot (headshot)\naspectRatio=1:1\nisLocked if no full_body"]
  P1 -->|"mode=static"| VS["VariantSelector"]
  P1 -->|"mode=motion"| VVS["VideoVariantSelector"]
  P3 -->|"mode=static"| VS2["VariantSelector"]
  P3 -->|"mode=motion"| VVS2["VideoVariantSelector"]
```

#### Panel Modes (Static vs Motion)

Panels 1 and 3 (`full_body` and `headshot`) support two modes toggled by a `Static | Motion` switcher:

-   **Static mode**: shows `VariantSelector` for browsing and generating still images.
-   **Motion mode**: shows `VideoVariantSelector` and a motion prompt text area. Generation calls `handleGenerateMotionRef`, which invokes `onGenerateVideo` with a fixed 5-second duration.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:29-36]()

#### Reverse Generation

When a user uploads a non-full-body image first (three-view or headshot upload detected via `is_uploaded_source` on variants), the workbench enters **reverse generation mode** for the full-body panel. The prompts are prefixed with `"STRICTLY MAINTAIN the SAME character appearance..."` to enforce consistency.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:50-66]()

#### Prompt Initialization

Each panel's prompt is initialized from a template that incorporates `asset.name` and `asset.description`. If the asset already has a stored prompt (e.g., `asset.full_body_prompt`), that takes precedence. Prompts are re-initialized when the asset changes.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:59-83](), [frontend/src/components/modules/CharacterWorkbench.tsx:186-207]()

#### Audio Upload for Motion References

`WorkbenchPanel` supports uploading an audio file to drive lip-sync in generated motion reference videos. The audio is uploaded via `api.uploadFile`, returning a URL that is passed as `audioUrl` to `api.generateMotionRef`. When audio is present, the default motion prompt template switches to a lip-sync variant.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:124-171]()

#### Variant Actions in CharacterWorkbench

| Action | API call |
|---|---|
| Select variant | `api.selectAssetVariant(projectId, assetId, "character", variantId, subType)` |
| Delete variant | `api.deleteAssetVariant(projectId, assetId, "character", variantId)` |
| Favorite variant | `api.favoriteAssetVariant(projectId, assetId, "character", variantId, isFavorited, subType)` |

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:258-290]()

#### Footer Controls

The workbench footer contains:
-   **Negative Prompt** textarea — applies to all panels.
-   **Apply Art Direction Style** checkbox — when checked, `stylePrompt` from `currentProject.art_direction.style_config.positive_prompt` is appended to generation calls.
-   A collapsible **Art Direction Style** preview showing the positive and negative style prompts that will be appended.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:430-510]()

### CharacterDetailModal (Scene/Prop Modal)

When a scene or prop asset is clicked, `CharacterDetailModal` (defined inline in `ConsistencyVault.tsx`) opens. It has a two-column layout:

-   **Left (50%)**: A tab switcher between `Image Reference` and `Video Reference`, containing either `VariantSelector` or `VideoVariantSelector`.
-   **Right (50%)**: Description editor, video prompt editor (when video tab is active), style settings, and advanced settings (negative prompt).

Unlike `CharacterWorkbench`, scenes and props have only a single image type (no `full_body` / `three_view` / `headshot` breakdown). Generation always uses `generationType = "all"`.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:520-800]()

#### Style Controls

| Control | Default |
|---|---|
| `applyStyle` checkbox | `true` |
| `negativePrompt` textarea | `"low quality, bad anatomy..."` (prefilled) |
| Style preview | Shows `stylePrompt` from `art_direction` when `applyStyle` is `true` |

The advanced settings section (negative prompt) is toggled by a `ChevronRight` button and animated with `framer-motion`.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:526-550](), [frontend/src/components/modules/ConsistencyVault.tsx:685-745]()

### UploadAssetModal

`UploadAssetModal` (`frontend/src/components/modals/UploadAssetModal.tsx`) allows users to upload their own reference images rather than AI-generating them.

**Supported upload sub-types by asset type:**

| `assetType` | Available `uploadType` values | Backend field |
|---|---|---|
| `character` | `full_body`, `head_shot`, `three_views` | per-type asset slot |
| `scene` | `image` | `image_asset` |
| `prop` | `image` | `image_asset` |

The modal supports:
-   File selection via `<input type="file">` or drag-and-drop (`onDrop`).
-   Validation: image files only, max 10 MB.
-   A description field pre-filled from `defaultDescription` that will be saved alongside the upload (used for subsequent generation).

On submit, `api.uploadAsset(scriptId, assetType, assetId, file, uploadType, description)` is called. On success, `onUploadComplete(updatedScript)` is invoked, which triggers `updateProject` in the store.

Uploaded variants are flagged with `is_uploaded_source = true` on the backend, which `CharacterWorkbench` detects to activate reverse generation mode.

Sources: [frontend/src/components/modals/UploadAssetModal.tsx:81-108](), [frontend/src/components/modals/UploadAssetModal.tsx:18-30]()

### Description Sync

The **同步描述 (Sync Descriptions)** button in the header calls `api.syncDescriptions(currentProject.id)`. This propagates any description edits made in the Script Processor module back to the asset objects in the project. Existing generated images are not deleted; only the stored description field is updated. Re-generating after sync will use the new descriptions.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:314-334]()

### Asset CRUD

| Operation | Handler | API call |
|---|---|---|
| Create | `handleCreateAsset` | `crudApi.createCharacter/Scene/Prop` |
| Delete | `handleDeleteAsset` | `crudApi.deleteCharacter/Scene/Prop` |
| Update description | `handleUpdateDescription` | `api.updateAssetDescription` |
| Toggle lock | inline in `AssetCard` | `api.toggleAssetLock` |

After every mutation, `api.getProject` is called to refresh the project, and `updateProject` is dispatched to the store.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:163-204](), [frontend/src/components/modules/ConsistencyVault.tsx:59-67]()

## Shared Components

### VariantSelector Component

`VariantSelector` (`frontend/src/components/common/VariantSelector.tsx`) is a shared component used inside both `CastWorkbenchModal`, `CharacterWorkbench` (per panel) and `CharacterDetailModal`.

**VariantSelector internal layout**

```mermaid
graph TD
  VS["VariantSelector"]
  VS --> MV["Main Viewer\n(selected variant image or fallback URL)"]
  VS --> GC["Generation Controls\nbatchSize selector x1 x2 x3 x4\nGenerate button"]
  VS --> FS["Variants Filmstrip\n(scrollable thumbnail row)"]
  VS --> LB["Lightbox Modal\n(click-to-zoom)"]
  
  FS --> TH["Thumbnail\nselect / delete / favorite actions"]
```

Key props:

| Prop | Type | Purpose |
|---|---|---|
| `asset` | `ImageAsset` | Provides `variants[]` and `selected_id` |
| `currentImageUrl` | `string` | Legacy fallback URL if no variants exist |
| `onSelect(variantId)` | function | Called when user clicks a thumbnail |
| `onDelete(variantId)` | function | Called from delete button on thumbnail |
| `onFavorite(variantId, bool)` | function | Marks variant as protected from auto-cleanup |
| `onGenerate(batchSize)` | function | Called when Generate button is clicked |
| `isGenerating` | boolean | Shows spinner overlay on main viewer |
| `aspectRatio` | `"9:16" \| "16:9" \| "1:1"` | Controls `aspect-*` CSS class |

**Favoriting** marks a variant with `is_favorited = true`, which prevents it from being auto-deleted by `cleanup_old_variants` on the backend. Favorited variants show a yellow star badge and a "Protected" label; the delete button is hidden while favorited.

Sources: [frontend/src/components/common/VariantSelector.tsx:1-256]()

### VideoVariantSelector Component

`VideoVariantSelector` (`frontend/src/components/common/VideoVariantSelector.tsx`) mirrors `VariantSelector` but for `VideoTask` objects.

Key props:

| Prop | Type | Purpose |
|---|---|---|
| `videos` | `VideoTask[]` | List of video tasks |
| `onDelete(videoId)` | function | Deletes selected video |
| `onGenerate(duration)` | function | Triggers generation at given duration |
| `isGenerating` | boolean | Shows spinner in empty state |
| `aspectRatio` | `string` | Controls aspect ratio class |

The component auto-selects the latest completed video on mount. Thumbnails use `video.image_url` (a static snapshot/poster frame). Status indicators on thumbnails:

| `video.status` | Indicator |
|---|---|
| `pending` / `processing` | Spinning `RefreshCw` icon |
| `failed` | Red `X` icon |
| `completed` | `Play` icon |

Sources: [frontend/src/components/common/VideoVariantSelector.tsx:1-193]()

## Backend Asset Generation (`AssetGenerator`)

The `AssetGenerator` class (`src/apps/comic_gen/assets.py`) handles the backend logic for generating character, scene, and prop images.

### `generate_character`

This method is responsible for generating character assets. In the R2V workflow, it specifically handles the `reference_sheet` generation type.

-   **Prompting**: Constructs a prompt based on the character's name, description, and a composition guidance. It also incorporates `positive_prompt` and `negative_prompt` from the art direction.
-   **Image Generation**: Calls `self._get_model_for(model_name).generate()` to invoke the appropriate image generation model (e.g., `WanxImageModel` or `MuleRouterImageModel`).
-   **Variant Management**: Creates an `ImageVariant` for each generated image and appends it to the `character.reference_sheet.image_variants` list. It also sets the `selected_image_id` if it's the first variant.
-   **OSS Upload**: If configured, uploads the generated image to OSS and updates the variant's URL to the OSS object key.
-   **Status Update**: Updates the character's `status` to `GenerationStatus.PROCESSING` and then `GenerationStatus.COMPLETED` or `FAILED`.

Sources: [src/apps/comic_gen/assets.py:65-148]()

### `cleanup_old_variants`

This utility function enforces a limit on the number of non-favorited variants per asset (`MAX_VARIANTS_PER_ASSET`). It removes the oldest non-favorited variants when the limit is exceeded, ensuring favorited variants are always preserved.

Sources: [src/apps/comic_gen/assets.py:13-39]()

### Aspect Ratio to Size Mapping

The `ASPECT_RATIO_TO_SIZE` dictionary defines standard image dimensions for different aspect ratios, used during generation.

Sources: [src/apps/comic_gen/assets.py:41-47]()

## Data Flow Summary

**Data flow through Cast/Consistency Vault**

```mermaid
flowchart TD
  Store["useProjectStore\ncurrentProject\ngeneratingTasks"]
  
  Store -->|"characters / scenes / props"| Cast_CV["Cast / ConsistencyVault"]
  Cast_CV -->|"addGeneratingTask / removeGeneratingTask"| Store
  Cast_CV -->|"updateProject"| Store

  Cast_CV -->|"api.generateAsset"| BE_IMG["Backend: AssetGenerator\n(src/apps/comic_gen/assets.py)"]
  Cast_CV -->|"api.generateMotionRef"| BE_VID["Backend: VideoGenerator\n(src/apps/comic_gen/video.py)"]
  Cast_CV -->|"api.uploadAsset"| BE_UPL["Backend: Upload endpoint\n(src/apps/comic_gen/api.py)"]
  Cast_CV -->|"api.syncDescriptions"| BE_SYNC["Backend: syncDescriptions\n(src/apps/comic_gen/api.py)"]
  Cast_CV -->|"api.getTaskStatus (poll)"| BE_TASK["Backend: task status endpoint"]
  Cast_CV -->|"crudApi.create/delete*"| BE_CRUD["Backend: CRUD endpoints"]
  Cast_CV -->|"api.getVoices / listCustomVoices / previewVoice / deleteCustomVoice"| BE_AUDIO["Backend: AudioGenerator\n(src/apps/comic_gen/audio.py)"]

  BE_IMG -->|"_task_id"| Cast_CV
  BE_VID -->|"_task_id"| Cast_CV
  BE_AUDIO -->|"voice data / audio URL"| Cast_CV
```

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:69-160](), [frontend/src/components/modules/ConsistencyVault.tsx:207-297](), [frontend/src/lib/api.ts](), [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:37-84](), [frontend/src/components/modules/cast/VoicePickerModal.tsx:103-116](), [src/apps/comic_gen/assets.py:65-148]()

---

