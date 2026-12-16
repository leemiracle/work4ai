<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · extra page Storyboard R2V Workbench · fetched 2026-11-12 -->

# Storyboard R2V Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/StoryboardR2V.tsx
- frontend/src/components/modules/storyboard-r2v/AssetChipBar.tsx
- frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx
- frontend/src/components/modules/storyboard-r2v/FieldTagChip.tsx
- frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx
- frontend/src/components/modules/storyboard-r2v/PolishPanel.tsx
- frontend/src/components/modules/storyboard-r2v/PromptExpandModal.tsx
- frontend/src/components/modules/storyboard-r2v/ShotCard.tsx
- frontend/src/components/modules/storyboard-r2v/StoryboardGenerateDialog.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/SectionShell.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/ShotPanel.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueueButton.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx
- frontend/src/components/modules/storyboard-r2v/shotNodeHelpers.ts

</details>



The Storyboard R2V Workbench, implemented in `frontend/src/components/modules/StoryboardR2V.tsx` [frontend/src/components/modules/StoryboardR2V.tsx:40-40](), is a core module within LumenX Studio for generating video from storyboard frames. It supports both a two-step `t2i_i2v` workflow (Text-to-Image followed by Image-to-Video) and a direct `direct_r2v` workflow (Reference-to-Video). This workbench provides a rich UI for managing individual shots, configuring generation parameters, reviewing candidates, and managing the task queue.

## Purpose and Scope

The Storyboard R2V Workbench is designed to streamline the process of turning static storyboard frames into dynamic video clips. It allows users to:
- Define and refine prompts for each shot.
- Generate initial images (T2I) as a first step for I2V.
- Configure video generation parameters (model, duration, resolution, etc.).
- Review and compare multiple video candidates.
- Manage the lifecycle of generation tasks.
- Integrate character, scene, and prop assets into prompts.
- Refine dialogue audio and dub videos.

This page details the main `StoryboardR2V` component and its key sub-components, explaining their roles, data flow, and interactions.

## Core Concepts

### ShotNode Model

The `ShotNode` interface [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:37-104]() represents a single storyboard shot within the workbench. It encapsulates all the data required for generating and managing a video clip, including:
- `id`: Unique identifier for the shot.
- `prompt`: The main text prompt for generation.
- `tabMode`: `"t2i_i2v"` or `"direct_r2v"`, indicating the current generation workflow for the shot.
- `t2iImageUrl`, `t2iTaskId`, `t2iStatus`: Fields related to the Text-to-Image (T2I) generation step, used in `t2i_i2v` mode.
- `t2iImageUrls`, `t2iSelectedIndex`: A history of generated T2I images and the currently active one. The history is bounded by `T2I_HISTORY_LIMIT` (10 images) [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:107-107]() to prevent excessive local storage usage.
- `videoUrl`, `videoTaskId`, `videoStatus`: Fields for the most recent video generation attempt.
- `finalTakeId`: The ID of the video task selected as the final output for assembly.
- `videoTaskIdsByTab`: A record storing lists of video task IDs for each `tabMode`, preserving generation history.
- `imageUrl`: The URL of the storyboard frame image.
- `duration`, `visualDescription`, `assembledPrompt`, `dialogueStructured`, `cameraMovementStructured`, `shotSize`, `cameraAngle`, `transitionHint`: Structured metadata derived from the script or user input.
- `isVideoPinned`: A boolean indicating if a user has manually pinned an active video take, preventing automatic selection of newer generations.

### Generation Modes: `t2i_i2v` vs `direct_r2v`

The workbench supports two primary video generation workflows:

1.  **`t2i_i2v` (Text-to-Image then Image-to-Video)**:
    -   **Step 1 (T2I)**: The user first generates an initial image from a text prompt using a T2I model. This image serves as the "first frame" or reference for the subsequent video generation. This is handled by the `T2ISubsection` component.
    -   **Step 2 (I2V)**: Once an image is selected, it is used as input for an Image-to-Video (I2V) model to generate the final video clip.
    -   This mode is suitable when precise control over the initial visual is desired before motion is added.

2.  **`direct_r2v` (Direct Reference-to-Video)**:
    -   The user directly generates a video from a text prompt and potentially other reference assets (like character images, scene images) using a Reference-to-Video (R2V) model.
    -   This mode bypasses the explicit T2I step, offering a more direct path to video generation when an initial image is not strictly required or can be inferred by the R2V model.

The `tabMode` property of `ShotNode` [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:40-40]() controls which workflow is active for a given shot. The available models for each mode are filtered based on `VIDEO_I2V_MODELS` and `VIDEO_R2V_MODELS` from the model catalog [frontend/src/lib/modelCatalog.ts]().

## `StoryboardR2V` Component Structure

The main `StoryboardR2V` component orchestrates the entire workbench. It manages the list of `ShotNode`s, global video configuration, and various modal/drawer states.

```mermaid
graph TD
    A[StoryboardR2V] --> B[ShotCard (for each shot)]
    A --> C[AssetDrawer]
    A --> D[TaskQueuePanel]
    A --> E[CompareModal]
    A --> F[GenerationBanner]
    A --> G[StoryboardGenerateDialog]
    B --> B1[Prompt Input]
    B --> B2[AssetChipBar]
    B --> B3[DialogueAudioRow]
    B --> B4[PolishPanel]
    B --> B5[ParamsSection]
    B --> B6[T2ISubsection]
    B --> B7[CandidatesSection]
    B5 --> B5a[Model Picker]
    B5 --> B5b[Basic Params]
    B5 --> B5c[Advanced Params]
    B7 --> B7a[CandidateThumb (for each video task)]

    subgraph ShotNode Data Flow
        ShotNode[ShotNode Model] --> B
        ShotNode --> B5
        ShotNode --> B6
        ShotNode --> B7
    end

    subgraph Global State
        ProjectStore[useProjectStore] --> A
        ProjectStore --> B
        ProjectStore --> C
        ProjectStore --> D
    end

    subgraph Model Catalog
        ModelCatalog[Model Catalog] --> A
        ModelCatalog --> B5a
    end
```

Sources: [frontend/src/components/modules/StoryboardR2V.tsx:40-40]()

### State Management

-   **`shots`**: An array of `ShotNode` objects, derived from `currentProject.frames`. This state is initialized by mapping `currentProject.frames` to `ShotNode`s using `frameToShotNode` [frontend/src/components/modules/StoryboardR2V.tsx:54-55](). `migrateShotNode` is used for backward compatibility with older local storage drafts [frontend/src/components/modules/StoryboardR2V.tsx:51-51]().
-   **`videoConfig`**: Global video generation settings, including selected I2V and R2V models, and default duration. This state is persisted in `localStorage` [frontend/src/components/modules/StoryboardR2V.tsx:62-64]() to maintain user preferences across sessions.
-   **`drawerState`**: Controls the visibility and target shot of the `AssetDrawer` [frontend/src/components/modules/StoryboardR2V.tsx:118-121]().
-   **`queueOpen`**: Controls the visibility of the `TaskQueuePanel` [frontend/src/components/modules/StoryboardR2V.tsx:126-127]().
-   **`compareSelectedIds`**: A `Set` of video task IDs selected for comparison in the `CompareModal` [frontend/src/components/modules/StoryboardR2V.tsx:129-129]().

Sources: [frontend/src/components/modules/StoryboardR2V.tsx:52-129]()

### Key Functions and Handlers

-   **`handleShotParamsChange`**: Updates a `ShotNode`'s parameters (e.g., model, duration, negative prompt) and persists model selections to `localStorage` [frontend/src/components/modules/StoryboardR2V.tsx:160-160]().
-   **`handleGenerateT2I`**: Triggers a T2I image generation for a specific shot in `t2i_i2v` mode [frontend/src/components/modules/StoryboardR2V.tsx:170-170]().
-   **`handleGenerateVideo`**: Initiates video generation for a shot, assembling the prompt and parameters based on the current `tabMode` and calling the backend API [frontend/src/components/modules/StoryboardR2V.tsx:171-171]().
-   **`handleRefineFrame`**: Calls the backend to refine the prompt for a shot, typically used for polishing text prompts [frontend/src/components/modules/StoryboardR2V.tsx:172-172]().
-   **`handleUpdateDialogue`**: Updates the dialogue text for a shot [frontend/src/components/modules/StoryboardR2V.tsx:173-173]().
-   **`handleSSEEvent`**: Processes Server-Sent Events (SSE) from the backend, updating the status of video tasks and T2I generations in real-time [frontend/src/components/modules/StoryboardR2V.tsx:200-200](). This is crucial for providing live feedback on generation progress.
-   **`buildAssembledPrompt`**: A helper function that constructs the final prompt string for generation by combining the shot's prompt, visual description, and structured dialogue/camera movement information [frontend/src/components/modules/storyboard-r2v/buildAssembledPrompt.ts]().

Sources: [frontend/src/components/modules/StoryboardR2V.tsx:160-200]()

## Shot-Panel Components

Each `ShotCard` [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:160-160]() within the `StoryboardR2V` workbench represents a single storyboard frame and contains several sub-components that manage its specific generation workflow.

### `ShotCard`

The `ShotCard` component [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:160-160]() is the primary container for a single shot's UI. It displays the shot's prompt, provides controls for editing, generation, and navigation, and hosts the `ParamsSection`, `T2ISubsection`, and `CandidatesSection`.

-   **Props**: Receives the `ShotNode` data, index, total shots, project assets (characters, scenes, props), and various callback functions for updating the shot, generating content, and managing its lifecycle [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:110-157]().
-   **UI Elements**:
    -   Prompt input area.
    -   Action buttons (move up/down, duplicate, delete).
    -   Tab selector for `t2i_i2v` or `direct_r2v` mode [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:175-175]().
    -   Generation controls (count selector, generate button) [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:143-149]().
    -   `AssetChipBar` for inserting assets into the prompt [frontend/src/components/modules/storyboard-r2v/AssetChipBar.tsx:1-10]().
    -   `DialogueAudioRow` for managing dialogue and audio [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:1-10]().
    -   `PolishPanel` for prompt refinement [frontend/src/components/modules/storyboard-r2v/PolishPanel.tsx]().
    -   `PromptExpandModal` for editing long prompts [frontend/src/components/modules/storyboard-r2v/PromptExpandModal.tsx]().
    -   `FieldTagChip` for structured prompt elements [frontend/src/components/modules/storyboard-r2v/FieldTagChip.tsx]().
    -   `PendingTaskAffordance` for displaying generation status [frontend/src/components/shared/PendingTaskAffordance.tsx]().

Sources: [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:1-179]()

### `ParamsSection`

The `ParamsSection` [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:79-87]() handles the configuration of generation parameters for a shot.

-   **Model Selection**: Displays a list of available models (filtered by the active `tabMode`) and allows the user to select one. Model parameters are dynamically loaded from the `modelCatalog` [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:113-114]().
-   **Basic Parameters**: Controls for duration, resolution, and aspect ratio.
-   **Advanced Parameters**: Collapsible section for negative prompt, seed, CFG scale, movement amplitude, sound, and watermark settings. The visibility of these parameters is driven by the `modelParams` defined in the model catalog [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:118-118]().
-   **State Management**: Uses `usePanelSectionState` [frontend/src/components/modules/storyboard-r2v/shot-panel/usePanelSectionState.ts]() to persist its open/closed state across renders.
-   **`ParamsState`**: Defines the structure of all configurable parameters [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:33-52]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:1-154]()

### `T2ISubsection`

The `T2ISubsection` [frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx:79-91]() is specific to the `t2i_i2v` workflow. It manages the Text-to-Image (T2I) generation step.

-   **Hero State**: When no T2I image or storyboard frame exists, it displays a "hero" state with CTAs for generating an image from the prompt or uploading an external image [frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx:104-114]().
-   **Compact State**: Once an image is available, it switches to a compact view, showing a carousel of generated T2I images.
-   **Image History**: Displays `t2iImageUrls` and allows selection of the active image (`t2iSelectedIndex`) [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:55-56]().
-   **Upload Functionality**: Supports uploading external images with validation for type and size [frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx:161-178]().
-   **Status Indicators**: Shows loading spinners and error messages during T2I generation or upload.

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx:1-181]()

### `CandidatesSection`

The `CandidatesSection` [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:111-127]() displays all video tasks generated for a shot, grouped into "batches."

-   **Batch Grouping**: Video tasks are grouped into batches based on their creation time and shared parameters (model, prompt) [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:71-108]().
-   **Filtering and Sorting**: Allows filtering by "all," "starred," or "this model," and sorting by time or model [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:130-151]().
-   **`CandidateThumb`**: Each video task is rendered as a `CandidateThumb` [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:1-10](), providing a preview, status, and controls.
-   **Compare Mode**: Supports selecting multiple candidates for comparison in the `CompareModal` [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:114-114]().
-   **Active Take Selection**: Users can "pin" a specific video task as the active take for the shot, which is then used in assembly [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:44-46]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:1-173]()

### `CandidateThumb`

A `CandidateThumb` [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:40-55]() represents a single video generation result within the `CandidatesSection`.

-   **Video Preview**: Displays a video preview using `PreviewVideo` [frontend/src/components/shared/preview/PreviewVideo.tsx]().
-   **Status Overlay**: Shows the status of the video task (pending, processing, completed, failed) [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:56-59]().
-   **Starring**: Allows users to mark favorite takes [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:31-31]().
-   **Labeling**: Users can add a short label to each take [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:32-32]().
-   **Pinning**: A "Pin" icon allows setting a task as the active take for the shot [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:35-36]().
-   **Compare Selection**: Supports `Shift+Click` for multi-selection to compare videos [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:8-8]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:1-145]()

### `CompareModal`

The `CompareModal` [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:28-28]() provides a side-by-side comparison view for up to four selected video candidates.

-   **Sync Playback**: By default, all videos play in sync, driven by a master clock [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:53-72]().
-   **Independent Playback**: A toggle allows each video to play on its own timeline [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:36-36]().
-   **Mute/Solo**: Videos are muted by default, with a "Solo" option to unmute one at a time [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:36-36]().
-   **Keyboard Shortcuts**: Supports `ESC` to close, `Space` to play/pause, and `S` to cycle solo mode [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:109-124]().
-   **Focus Trap**: Ensures accessibility by trapping keyboard focus within the modal [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:76-106]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:1-171]()

### `TaskQueuePanel`

The `TaskQueuePanel` [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:38-46]() is a slide-out side panel that provides an overview of all video tasks across the entire project.

-   **Task Buckets**: Organizes tasks into "Active," "Done," and "Failed" categories [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:50-65]().
-   **Task Cards**: Each task is displayed as a single-line card with status, shot label, and actions like "jump to shot," "cancel," or "retry" [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:33-35]().
-   **Responsive Layout**: Adapts its layout based on screen size, acting as an overlay on smaller screens and a pushing column on larger ones [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:81-100]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:1-149]()

### `AssetChipBar`

The `AssetChipBar` [frontend/src/components/modules/storyboard-r2v/AssetChipBar.tsx:9-10]() displays chips for characters, scenes, and props associated with the current project. Clicking a chip inserts the asset's name into the shot's prompt.

Sources: [frontend/src/components/modules/storyboard-r2v/AssetChipBar.tsx:1-53]()

### `AssetDrawer`

The `AssetDrawer` is a component that allows users to browse and select assets (characters, scenes, props) to be associated with a shot. It's opened via `onOpenDrawer` callback from `ShotCard` [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:125-125]().

Sources: [frontend/src/components/modules/storyboard-r2v/AssetDrawer.tsx]() (not provided in full, but referenced)

### `VideoConfigModal`

The `VideoConfigModal` (now largely replaced by `ParamsSection` per-shot) was previously used for global video configuration. Its functionality for model selection and duration is now integrated into `ParamsSection` [frontend/src/components/modules/StoryboardR2V.tsx:113-117]().

Sources: [frontend/src/components/modules/storyboard-r2v/VideoConfigModal.tsx]() (not provided in full, but referenced)

### `GenerationBanner`

The `GenerationBanner` [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:10-17]() provides real-time feedback on the overall generation process, especially during multi-step operations like prompt refinement or dialogue generation.

-   **States**: `idle`, `phase1` (initial generation), `phase2` (refinement), `dialogue` (audio generation), `summary` (completion summary) [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:8-8]().
-   **Dynamic Captions**: Displays rotating captions during `phase1` to keep the user informed [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:31-40]().
-   **Progress Indicators**: Shows progress for refinement and dialogue generation [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:71-74]().
-   **Summary**: Presents a summary of generated frames and dialogue status, with an optional CTA to generate missing dialogue [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:139-160]().

Sources: [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:1-165]()

### `PolishPanel`

The `PolishPanel` [frontend/src/components/modules/storyboard-r2v/PolishPanel.tsx]() allows users to refine the prompt for a shot using AI. It typically provides suggestions for improving the prompt's clarity or effectiveness.

Sources: [frontend/src/components/modules/storyboard-r2v/PolishPanel.tsx]() (not provided in full, but referenced)

### `DialogueAudioRow`

The `DialogueAudioRow` [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:43-60]() component manages the dialogue text and associated audio for a shot.

-   **Audio Generation**: Triggers text-to-speech (TTS) generation for the dialogue.
-   **Audio Playback**: Allows playing back the generated audio.
-   **Dubbing**: Provides functionality to preview and apply dubbed audio to a video, including adjusting the offset [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:57-58]().
-   **Dialogue Workbench Modal**: Opens a modal (`DialogueWorkbenchModal`) for detailed editing of dialogue, emotion, and delivery, as well as managing dubbing [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:115-135]().

Sources: [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:1-189]()

## Data Flow and Interactions

The `StoryboardR2V` component acts as the central hub, managing the `shots` array and passing individual `ShotNode` data and callbacks down to `ShotCard` instances. `ShotCard` then further delegates to its sub-components.

-   **Shot Updates**: Changes made within `ParamsSection`, `T2ISubsection`, or `DialogueAudioRow` are propagated up to `ShotCard` and then to `StoryboardR2V` via callbacks, which then updates the `shots` array state.
-   **Generation Triggers**: When a user initiates T2I or video generation from a `ShotCard`, the `handleGenerateT2I` or `handleGenerateVideo` callbacks in `StoryboardR2V` are invoked. These functions construct the necessary payload and call the backend API.
-   **Real-time Updates**: Server-Sent Events (SSE) are used to receive real-time updates on the status of generation tasks. The `handleSSEEvent` function processes these events and updates the `shots` state, triggering re-renders of affected `ShotCard`s and `CandidateThumb`s.
-   **Asset Integration**: `AssetChipBar` provides a quick way to insert asset names into the prompt. The `AssetDrawer` offers a more comprehensive asset browsing and selection experience.
-   **Persistence**: `ShotNode` data is ultimately persisted to the backend as part of the `Project`'s `frames` array. Local storage is used for transient preferences like `videoConfig` and `usePanelSectionState` for section collapse states.

This modular architecture ensures that each component has a clear responsibility, making the workbench maintainable and scalable.

## API Surface Used by This Module

```mermaid
graph TD
    subgraph "Frontend Components"
        SRV[StoryboardR2V]
        SC[ShotCard]
        PS[ParamsSection]
        TS[T2ISubsection]
        CS[CandidatesSection]
        CT[CandidateThumb]
        CM[CompareModal]
        TQP[TaskQueuePanel]
        DAR[DialogueAudioRow]
    end

    subgraph "Backend API (lib/api.ts)"
        A_GET_PROJECT[api.getProject]
        A_UPDATE_FRAME[api.updateFrame]
        A_RENDER_FRAME[api.renderFrame]
        A_REFINE_FRAME_PROMPT[api.refineFramePrompt]
        A_UPLOAD_T2I_FRAME[api.uploadT2IFrame]
        A_CREATE_VIDEO_TASK[api.createVideoTask]
        A_CANCEL_VIDEO_TASK[api.cancelVideoTask]
        A_RETRY_VIDEO_TASK[api.retryVideoTask]
        A_UPDATE_VIDEO_TASK[api.updateVideoTask]
        A_GET_VIDEO_TASKS[api.getVideoTasks]
        A_GENERATE_DIALOGUE[api.generateDialogue]
        A_PREVIEW_DUB[api.previewDub]
        A_APPLY_DUB[api.applyDub]
        A_REVERT_DUB[api.revertDub]
        A_SSE_REFINE_EVENTS[api.sseRefineEvents]
    end

    SRV --> A_GET_PROJECT
    SRV --> A_UPDATE_FRAME
    SRV --> A_RENDER_FRAME
    SRV --> A_REFINE_FRAME_PROMPT
    SRV --> A_UPLOAD_T2I_FRAME
    SRV --> A_CREATE_VIDEO_TASK
    SRV --> A_CANCEL_VIDEO_TASK
    SRV --> A_RETRY_VIDEO_TASK
    SRV --> A_UPDATE_VIDEO_TASK
    SRV --> A_GET_VIDEO_TASKS
    SRV --> A_GENERATE_DIALOGUE
    SRV --> A_PREVIEW_DUB
    SRV --> A_APPLY_DUB
    SRV --> A_REVERT_DUB
    SRV --> A_SSE_REFINE_EVENTS

    SC --> A_UPDATE_FRAME
    SC --> A_RENDER_FRAME
    SC --> A_REFINE_FRAME_PROMPT
    SC --> A_CREATE_VIDEO_TASK

    TS --> A_UPLOAD_T2I_FRAME
    TS --> A_RENDER_FRAME

    CS --> A_UPDATE_VIDEO_TASK
    CS --> A_CANCEL_VIDEO_TASK
    CS --> A_RETRY_VIDEO_TASK

    CT --> A_UPDATE_VIDEO_TASK
    CT --> A_CANCEL_VIDEO_TASK
    CT --> A_RETRY_VIDEO_TASK

    TQP --> A_CANCEL_VIDEO_TASK
    TQP --> A_RETRY_VIDEO_TASK

    DAR --> A_GENERATE_DIALOGUE
    DAR --> A_PREVIEW_DUB
    DAR --> A_APPLY_DUB
    DAR --> A_REVERT_DUB
```

| Function | HTTP Method | Endpoint | Description |
|---|---|---|---|
| `api.getProject` | `GET` | `/projects/{id}` | Fetches the current project data, including frames and video tasks. |
| `api.updateFrame` | `POST` | `/projects/{id}/frames/update` | Updates properties of a specific storyboard frame. |
| `api.renderFrame` | `POST` | `/projects/{id}/storyboard/render` | Triggers T2I image generation for a frame. |
| `api.refineFramePrompt` | `POST` | `/projects/{id}/storyboard/refine_prompt` | Refines a frame's prompt using AI. |
| `api.uploadT2IFrame` | `POST` | `/projects/{id}/frames/{frameId}/t2i_upload` | Uploads an image to be used as a T2I reference. |
| `api.createVideoTask` | `POST` | `/projects/{id}/video_tasks` | Creates a new video generation task for a frame. |
| `api.cancelVideoTask` | `POST` | `/projects/{id}/video_tasks/{taskId}/cancel` | Cancels an in-progress video task. |
| `api.retryVideoTask` | `POST` | `/projects/{id}/video_tasks/{taskId}/retry` | Retries a failed video task. |
| `api.updateVideoTask` | `POST` | `/projects/{id}/video_tasks/{taskId}/update` | Updates properties of a video task (e.g., starring, labeling, final take). |
| `api.getVideoTasks` | `GET` | `/projects/{id}/video_tasks` | Fetches all video tasks for a project. |
| `api.generateDialogue` | `POST` | `/projects/{id}/frames/{frameId}/generate_dialogue` | Generates audio for a frame's dialogue. |
| `api.previewDub` | `POST` | `/projects/{id}/video_tasks/{taskId}/preview_dub` | Generates a preview of a video with dubbed audio. |
| `api.applyDub` | `POST` | `/projects/{id}/video_tasks/{taskId}/apply_dub` | Applies dubbed audio to a video task. |
| `api.revertDub` | `POST` | `/projects/{id}/video_tasks/{taskId}/revert_dub` | Reverts dubbed audio from a video task. |
| `api.sseRefineEvents` | `GET` | `/projects/{id}/sse/refine_events` | Establishes an SSE connection for real-time generation updates. |

Sources: [frontend/src/lib/api.ts:367-586]()

---

