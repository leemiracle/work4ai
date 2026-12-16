<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · extra page Asset Components & Dialogs · fetched 2026-11-12 -->

# Asset Components & Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deploy/demo/README.md
- design-qa.md
- docs/superpowers/plans/2026-08-07-manual-asset-generation-consistency.md
- docs/superpowers/specs/2026-08-07-manual-asset-generation-consistency-design.md
- scripts/create_demo_snapshot.py
- services/extraction/persistence.py
- test/test_scripts/test_create_demo_snapshot.py
- test/test_services/test_extraction_persistence.py
- web/src/components/AssetCreateDialog.spec.ts
- web/src/components/AssetCreateDialog.vue
- web/src/components/AssetVariantStrip.spec.ts
- web/src/components/AssetVariantStrip.vue
- web/src/components/SceneAssetVariantPicker.spec.ts
- web/src/components/SceneAssetVariantPicker.vue
- web/src/features/workbench/nodes/WatermarkNode.vue
- web/src/pages/ShortDramaManualGenerationState.test.mjs
- web/src/pages/WorkflowPage.vue

</details>



This page details the frontend components and dialogs related to asset management within the NovelVids application. It covers the creation, selection, and editing of assets and their variants, focusing on the `AssetCreateDialog`, `AssetVariantStrip`, `SceneAssetVariantPicker`, batch generation dialogs, and annotation editing. These components are crucial for users to define and refine the visual and auditory elements of their short dramas.

## AssetCreateDialog

The `AssetCreateDialog` component (`web/src/components/AssetCreateDialog.vue`[]) is a versatile dialog used for creating and editing assets (characters, scenes, props). It supports three primary modes: AI generation, selection from a library, and direct upload.

### Modes of Operation

The dialog operates in one of three modes, determined by the `CreateMode` type: `'ai'`, `'library'`, or `'upload'` [web/src/components/AssetCreateDialog.vue:41-41]().

*   **AI Mode (`'ai'`)**: In this mode, users can generate asset images using AI models.
    *   Users provide a `canonical_name`, `description`, and `base_traits` for the asset [web/src/components/AssetCreateDialog.vue:105-107]().
    *   For character assets, `gender`, `age`, and `voice` can also be specified [web/src/components/AssetCreateDialog.vue:108-110]().
    *   Image generation parameters like `clarity`, `aspectRatio`, `outputFormat`, and `generationCount` are configurable [web/src/components/AssetCreateDialog.vue:112-112]().
    *   The `generateAsset` API endpoint is called to initiate the AI generation process [web/src/components/AssetCreateDialog.vue:1000-1000]().
    *   The dialog polls the `api.task` endpoint to monitor the generation status [web/src/components/AssetCreateDialog.vue:1001-1001]().
    *   Cost estimation for image generation is displayed using `estimateImageCost` [web/src/components/AssetCreateDialog.vue:35-35]().
*   **Library Mode (`'library'`)**: Users can select existing assets from a public or project-specific library.
    *   The `api.assetLibrary` endpoint is used to fetch available library items [web/src/components/AssetCreateDialog.vue:118-118, 121-121]().
    *   `LibraryItem` objects can represent either an `Asset` or a `DigitalHuman` [web/src/components/AssetCreateDialog.vue:42-42]().
    *   Users can search and filter library items [web/src/components/AssetCreateDialog.vue:120-120]().
*   **Upload Mode (`'upload'`)**: Allows users to upload an image directly to be used as the asset's main image.
    *   The `api.upload` endpoint handles file uploads [web/src/components/AssetCreateDialog.vue:1210-1210]().
    *   Uploaded images are previewed before saving [web/src/components/AssetCreateDialog.vue:122-123]().

### Data Flow and State Management

The dialog uses `ref` and `computed` properties for managing its internal state, such as `mode`, `name`, `description`, `prompt`, `gender`, `age`, `voice`, `imageParameters`, `referenceImages`, `pendingReferenceImages`, `generationHistory`, and `selectedVariant` [web/src/components/AssetCreateDialog.vue:104-150]().

The `AssetCreateDialog` interacts with the backend API through the `api` service [web/src/components/AssetCreateDialog.vue:33-33](). Key API calls include:
*   `api.imageGenerationModels()`: Fetches available AI image generation models [web/src/components/AssetCreateDialog.vue:400-400]().
*   `api.digitalHumans()`: Retrieves digital human assets for character creation [web/src/components/AssetCreateDialog.vue:401-401]().
*   `api.assetLibrary()`: Loads assets from the library [web/src/components/AssetCreateDialog.vue:402-402]().
*   `api.asset()`: Fetches details of an existing asset for editing [web/src/components/AssetCreateDialog.vue:403-403]().
*   `api.assetGenerationHistory()`: Retrieves the generation history for an asset [web/src/components/AssetCreateDialog.vue:404-404]().
*   `api.generateAsset()`: Initiates AI image generation [web/src/components/AssetCreateDialog.vue:1000-1000]().
*   `api.createAsset()` / `api.updateAsset()`: Saves new or updated asset information [web/src/components/AssetCreateDialog.vue:1060-1060, 1070-1070]().
*   `api.createAssetVariant()` / `api.updateAssetVariant()`: Manages asset variants [web/src/components/AssetCreateDialog.vue:1061-1061, 1071-1071]().
*   `api.upload()`: Handles file uploads for images [web/src/components/AssetCreateDialog.vue:1210-1210]().
*   `api.recordAssetImageEdit()`: Records image annotation edits [web/src/components/AssetCreateDialog.vue:1300-1300]().

### Asset Editing and Variants

When editing an existing asset, the dialog pre-populates fields with the asset's data [web/src/components/AssetCreateDialog.vue:500-500](). It also displays a `AssetVariantStrip` component to manage different versions or states of the asset.

#### AssetCreateDialog Workflow
```mermaid
graph TD
    A[User opens AssetCreateDialog] --> B{Mode Selection};
    B -- "AI Mode" --> C[Input Asset Details & Prompt];
    C --> D[Configure Image Generation Parameters];
    D --> E[Initiate AI Generation (api.generateAsset)];
    E --> F{Poll Task Status (api.task)};
    F -- "Completed" --> G[Display Generated Image];
    F -- "Failed" --> H[Display Error];
    B -- "Library Mode" --> I[Search & Select from Library (api.assetLibrary)];
    I --> J[Load Selected Asset Details];
    B -- "Upload Mode" --> K[Upload Image (api.upload)];
    K --> L[Preview Uploaded Image];
    G --> M[Save Asset (api.createAsset/updateAsset)];
    J --> M;
    L --> M;
    M --> N[Asset Created/Updated];
    N --> O[Close Dialog];
    subgraph "Variant Management"
        G --> P[Select/Edit Variant];
        P --> Q[Update Variant (api.updateAssetVariant)];
        Q --> N;
    end
```
Sources:
* `web/src/components/AssetCreateDialog.vue`
* `web/src/components/AssetCreateDialog.spec.ts`

## AssetVariantStrip

The `AssetVariantStrip` component (`web/src/components/AssetVariantStrip.vue`[]) displays and manages different variants of an asset. This is particularly useful for characters or scenes that might have multiple appearances or states (e.g., "injured Eren" or "night scene").

### Functionality

*   **Display Variants**: Shows a horizontal strip of thumbnails for the base asset and all its variants [web/src/components/AssetVariantStrip.vue:159-178]().
*   **Selection**: Users can select the base asset or any variant. The selected item is highlighted [web/src/components/AssetVariantStrip.vue:162-162, 171-171]().
*   **Creation/Editing**: Provides options to create a new variant (`beginCreate` [web/src/components/AssetVariantStrip.vue:88-95]()) or edit an existing one (`beginEdit` [web/src/components/AssetVariantStrip.vue:97-103]()).
*   **Chapter Applicability**: Indicates which variant is currently active for the given `chapterNumber` [web/src/components/AssetVariantStrip.vue:27-27, 176-176]().
*   **Deletion**: Allows deletion of variants after confirmation [web/src/components/AssetVariantStrip.vue:116-132]().
*   **Draft Management**: Emits `draft` events to the parent component (`AssetCreateDialog`) when a variant is being edited, allowing the parent to manage the draft state [web/src/components/AssetVariantStrip.vue:61-63, 95-95, 103-103, 154-154]().

### Data Flow

The component receives an `asset` object and an optional `draft` from its parent. It loads variants using `api.assetVariants(props.asset.id)` [web/src/components/AssetVariantStrip.vue:78-78](). Changes to variants (creation, update, deletion) are handled via `api.createAssetVariant`, `api.updateAssetVariant`, and `api.deleteAssetVariant` respectively.

```mermaid
graph TD
    A[AssetCreateDialog] -->|props.asset, props.draft| B[AssetVariantStrip];
    B -->|select event| A;
    B -->|draft event| A;
    B -- "Load Variants" --> C[api.assetVariants];
    B -- "Create Variant" --> D[api.createAssetVariant];
    B -- "Update Variant" --> E[api.updateAssetVariant];
    B -- "Delete Variant" --> F[api.deleteAssetVariant];
    C --> B;
    D --> B;
    E --> B;
    F --> B;
```
Sources:
* `web/src/components/AssetVariantStrip.vue`
* `web/src/components/AssetVariantStrip.spec.ts`

## SceneAssetVariantPicker

The `SceneAssetVariantPicker` component (`web/src/components/SceneAssetVariantPicker.vue`[]) is used within the storyboard workspace to select assets and their specific variants for a scene.

### Functionality

*   **Asset Listing**: Displays a list of available assets, optionally filtered by a search query [web/src/components/SceneAssetVariantPicker.vue:45-54]().
*   **Variant Listing**: For a selected asset, it shows all its available variants, including the base form [web/src/components/SceneAssetVariantPicker.vue:61-70]().
*   **Selection**: Users can select an asset and a specific variant. The selection can be in "add" or "replace" mode [web/src/components/SceneAssetVariantPicker.vue:28-28, 137-147]().
*   **Thumbnail Display**: Shows thumbnails for assets and variants, falling back to the original image if a thumbnail is unavailable [web/src/components/SceneAssetVariantPicker.vue:90-104, 113-114]().
*   **Dynamic Positioning**: The picker dynamically positions itself relative to an anchor element, ensuring it stays within the viewport [web/src/components/SceneAssetVariantPicker.vue:150-175]().
*   **Search**: Allows searching assets by `canonical_name`, `aliases`, and variant names [web/src/components/SceneAssetVariantPicker.vue:45-54]().

### Data Flow

The picker receives `assets`, `selectedAssetIds`, and `selectedVariantIds` as props. When a user makes a selection, it emits a `select` event with a `SceneAssetVariantSelection` object containing the `assetId`, `variantId`, and `selected` status [web/src/components/SceneAssetVariantPicker.vue:34-35, 137-147]().

```mermaid
graph TD
    A[Storyboard Workspace] -->|props.assets, selectedAssetIds, selectedVariantIds| B[SceneAssetVariantPicker];
    B -->|select event (SceneAssetVariantSelection)| A;
    B -->|close event| A;
```
Sources:
* `web/src/components/SceneAssetVariantPicker.vue`
* `web/src/components/SceneAssetVariantPicker.spec.ts`

## Batch Generate Dialog

While not a distinct component named "Batch Generate Dialog", the functionality for batch generation of assets is present in `WorkflowPage.vue`. This page allows users to manage assets for a chapter, including extracting them from text and generating their main images.

### WorkflowPage Steps

The `WorkflowPage` (`web/src/pages/WorkflowPage.vue`[]) guides users through three steps:
1.  **Content Understanding**: Extracts characters and scenes from the chapter text [web/src/pages/WorkflowPage.vue:17-17, 20-21]().
2.  **Visual Assets**: Manages the visual assets (characters, scenes, props) [web/src/pages/WorkflowPage.vue:17-17](). This is where batch generation occurs.
3.  **Creative Canvas**: For storyboard and video generation [web/src/pages/WorkflowPage.vue:17-17]().

### Batch Generation

On the "Visual Assets" step, users can initiate a batch generation process for all assets that do not yet have a main image [web/src/pages/WorkflowPage.vue:23-23]().
*   The `batchGenerate` function identifies `pending` assets (those without `main_image`) [web/src/pages/WorkflowPage.vue:23-23]().
*   It then iterates through these pending assets, calling the `generate(asset)` function for each [web/src/pages/WorkflowPage.vue:23-23]().
*   The `generate` function calls `api.generateAsset(asset.id)` and polls the task status until completion or failure [web/src/pages/WorkflowPage.vue:22-22]().
*   Progress is indicated by `batchGenerating` and `processing` flags [web/src/pages/WorkflowPage.vue:16-16, 23-23]().

```mermaid
graph TD
    A[WorkflowPage - Visual Assets Step] --> B{Identify Pending Assets};
    B --> C{For each pending asset};
    C --> D[Call api.generateAsset(asset.id)];
    D --> E{Poll Task Status (api.task)};
    E -- "Completed" --> F[Update Asset (load)];
    E -- "Failed" --> G[Display Error];
    C -- "All assets processed" --> H[Batch Generation Complete];
```
Sources:
* `web/src/pages/WorkflowPage.vue`
* `web/src/pages/ShortDramaManualGenerationState.test.mjs`

## Annotation Editing

Image annotation editing is integrated into the asset creation/editing workflow, specifically within the `AssetCreateDialog`. The `ImageAnnotationEditor` component (`web/src/components/ImageAnnotationEditor.vue`[]) is used for this purpose.

### Functionality

*   **Launch Editor**: The annotation editor is opened from the `AssetCreateDialog` when a user wants to modify an asset's image [web/src/components/AssetCreateDialog.vue:149-149, 1280-1280]().
*   **Drawing Tools**: Provides a suite of drawing tools (move, rectangle, ellipse, grid, arrow, freehand, brush width, color, zoom, undo, clear) [design-qa.md:43-43]().
*   **New Image Version**: Saving annotations creates a *new* image version rather than overwriting the original source asset [design-qa.md:45-45](). This is crucial for maintaining generation history.
*   **API Interaction**: When an annotated image is saved, `api.recordAssetImageEdit()` is called to persist the changes and create a new generation history record [web/src/components/AssetCreateDialog.vue:1300-1300, design-qa.md:46-46]().

### Data Flow

The `AssetCreateDialog` passes the image to be annotated to the `ImageAnnotationEditor`. Upon saving, the editor returns the annotated image data, which the dialog then uploads via `api.upload()` and records the edit using `api.recordAssetImageEdit()`.

```mermaid
graph TD
    A[AssetCreateDialog] --> B[Open ImageAnnotationEditor];
    B --> C[User Annotates Image];
    C --> D[Save Annotated Image];
    D --> E[Upload Image (api.upload)];
    E --> F[Record Edit (api.recordAssetImageEdit)];
    F --> G[Update Asset (AssetCreateDialog)];
```
Sources:
* `web/src/components/AssetCreateDialog.vue`
* `web/src/components/ImageAnnotationEditor.vue`
* `design-qa.md`

---

