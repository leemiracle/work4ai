<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · extra page Legacy Storyboard, Motion and Assembly · fetched 2026-11-12 -->

# Legacy Storyboard, Motion and Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/CharacterWorkbench.tsx
- frontend/src/components/modules/ConsistencyVault.tsx
- frontend/src/components/modules/PromptBuilder.tsx
- frontend/src/components/modules/PropertiesPanel.tsx
- frontend/src/components/modules/ScriptProcessor.tsx
- frontend/src/components/modules/StoryboardComposer.tsx
- frontend/src/components/modules/VideoAssembly.tsx
- frontend/src/components/modules/VideoCreator.tsx
- frontend/src/components/modules/VideoGenerator.tsx
- frontend/src/components/modules/VideoQueue.tsx
- frontend/src/components/modules/VideoSidebar.tsx
- frontend/src/components/project/CreateProjectDialog.tsx
- src/apps/comic_gen/assets.py

</details>



This page documents the legacy I2V (Image-to-Video) path within LumenX Studio, covering the `StoryboardComposer` for frame management, the `PropertiesPanel` for contextual information, the `VideoGenerator` module (comprising `VideoCreator`, `VideoSidebar`, `VideoQueue`, and `PromptBuilder`) for motion generation, and `VideoAssembly` for timeline merging and export. This workflow is distinct from the newer R2V (Reference-to-Video) workflow.

For documentation of the backend API endpoints that receive video task requests, see [2.3](). For the `WanxModel` backend class that executes I2V and R2V generation, see [2.6](). For the `VideoTask` TypeScript interface and `api.createVideoTask` method, see [3.3](). For the `VideoVariantSelector` shared component, see [3.5]().

---

## StoryboardComposer: Frame Grid and Rendering

The `StoryboardComposer` component [frontend/src/components/modules/StoryboardComposer.tsx]() provides the primary interface for managing storyboard frames in the legacy I2V workflow. It displays frames in a grid, allows for creation, deletion, copying, reordering, and editing of individual frames.

### Key Features

-   **Frame Grid Display**: Renders `currentProject.frames` as a series of cards. Each card displays the frame's image, description, and dialogue. [frontend/src/components/modules/StoryboardComposer.tsx:600-605]()
-   **Frame Actions**:
    -   **Delete**: `handleDeleteFrame` [frontend/src/components/modules/StoryboardComposer.tsx:90-103]()
    -   **Copy**: `handleCopyFrame` [frontend/src/components/modules/StoryboardComposer.tsx:105-117]()
    -   **Move**: `handleMoveFrame` allows reordering frames up or down. [frontend/src/components/modules/StoryboardComposer.tsx:137-164]()
    -   **Create**: `handleCreateFrame` adds a new frame, optionally at a specific index. [frontend/src/components/modules/StoryboardComposer.tsx:119-135]()
-   **Frame Editing**: Clicking a frame opens `StoryboardFrameEditor` for detailed editing of its properties (image, prompt, dialogue, etc.). [frontend/src/components/modules/StoryboardComposer.tsx:85-88]()
-   **Image Upload**: Users can upload images to a frame, which are then processed and stored. [frontend/src/components/modules/StoryboardComposer.tsx:43-45]()
-   **AI Analysis to Storyboard**: The `handleAnalyzeToStoryboard` function [frontend/src/components/modules/StoryboardComposer.tsx:49-82]() takes the project's `originalText` and sends it to the backend API (`api.analyzeToStoryboard`) to generate an initial set of storyboard frames. This is a core AI-driven feature for quickly populating the storyboard.
-   **Extract Last Frame**: `handleExtractLastFrame` [frontend/src/components/modules/VideoCreator.tsx:97-122]() allows extracting the last frame of a previously generated video and using it as the input image for the next storyboard frame, promoting visual continuity.

### Data Flow

```mermaid
graph TD
    User[User Interaction] --> StoryboardComposer["StoryboardComposer (frontend/src/components/modules/StoryboardComposer.tsx)"]
    StoryboardComposer --> useProjectStore["useProjectStore (Zustand)"]
    StoryboardComposer --> api["API Calls (lib/api.ts)"]
    useProjectStore -- "currentProject.frames" --> StoryboardComposer
    api -- "updateProject" --> useProjectStore
    api -- "analyzeToStoryboard" --> Backend["Backend (src/apps/comic_gen/storyboard.py)"]
    api -- "crudApi.deleteFrame" --> Backend
    api -- "crudApi.copyFrame" --> Backend
    api -- "crudApi.createFrame" --> Backend
    api -- "crudApi.reorderFrames" --> Backend
    api -- "api.extractLastFrame" --> Backend
    Backend -- "Updated Project Data" --> api
```

Sources: [frontend/src/components/modules/StoryboardComposer.tsx:11-135](), [frontend/src/components/modules/StoryboardComposer.tsx:49-82]()

---

## PropertiesPanel: Contextual Inspector

The `PropertiesPanel` [frontend/src/components/modules/PropertiesPanel.tsx]() provides contextual information and controls based on the currently active step in the pipeline. For the legacy I2V workflow, it offers insights into the script, assets, and storyboard.

### Role in I2V Workflow

-   **Script Inspector**: Displays basic statistics about the script (word count, character count, scene count) and the applied art direction style. [frontend/src/components/modules/PropertiesPanel.tsx:66-90]()
-   **Assets Inspector**: Shows an overview of assets and allows setting aspect ratios for characters, scenes, and props. This is crucial for controlling the output dimensions of generated images. [frontend/src/components/modules/PropertiesPanel.tsx:94-158]()
-   **Storyboard Inspector**: When the "storyboard" step is active, this inspector would typically show details about the selected storyboard frame or overall storyboard statistics.

The panel is hidden for the "motion" and "assembly" steps, as these steps have their own dedicated sidebars (`VideoSidebar` and `VideoAssembly`'s right panel, respectively). [frontend/src/components/modules/PropertiesPanel.tsx:20-22]()

### Data Flow

The `PropertiesPanel` primarily reads from the `currentProject` state managed by `useProjectStore` to display relevant information. It can also trigger updates to project settings, such as aspect ratios, via API calls.

```mermaid
graph TD
    ProjectStore["useProjectStore (Zustand)"] --> PropertiesPanel["PropertiesPanel (frontend/src/components/modules/PropertiesPanel.tsx)"]
    PropertiesPanel --> ScriptInspector
    PropertiesPanel --> AssetsInspector
    PropertiesPanel --> StoryboardInspector
    AssetsInspector -- "api.updateModelSettings" --> API["API Calls (lib/api.ts)"]
    API -- "updateProject" --> ProjectStore
```

Sources: [frontend/src/components/modules/PropertiesPanel.tsx:18-19](), [frontend/src/components/modules/PropertiesPanel.tsx:96-128]()

---

## VideoGenerator: Motion Generation Orchestrator

The `VideoGenerator` component [frontend/src/components/modules/VideoGenerator.tsx]() is the main entry point for the motion generation step. It orchestrates the `VideoCreator` (for submitting tasks) and `VideoSidebar` (for settings and queue management).

### Component Hierarchy

```mermaid
graph TD
    VG["VideoGenerator\n(frontend/src/components/modules/VideoGenerator.tsx)"]
    VC["VideoCreator\n(frontend/src/components/modules/VideoCreator.tsx)\n70% width"]
    VS["VideoSidebar\n(frontend/src/components/modules/VideoSidebar.tsx)\n30% width"]
    VQ["VideoQueue\n(frontend/src/components/modules/VideoQueue.tsx)"]
    PB["PromptBuilder\n(frontend/src/components/modules/PromptBuilder.tsx)"]
    TC["TaskCard\n(frontend/src/components/modules/VideoQueue.tsx)"]

    VG --> VC
    VG --> VS
    VS --> VQ
    VC --> PB
    VQ --> TC
```

Sources: [frontend/src/components/modules/VideoGenerator.tsx:160-172]()

`VideoGenerator` holds the shared `params` state for video generation settings and the `tasks` array for tracking video generation tasks. It also manages `remixData` for iterating on previous generations.

### Task Lifecycle and Polling

`VideoGenerator` implements a polling mechanism to update the status of video generation tasks.

```mermaid
sequenceDiagram
    participant User
    participant VideoCreator
    participant VideoGenerator
    participant API as "api.createVideoTask"
    participant Poll as "setInterval (3s)"
    participant VQ as "VideoQueue"

    User->>VideoCreator: "Submit (Ctrl+Enter or button)"
    VideoCreator->>VideoGenerator: "onTaskCreated(optimisticProject)"
    VideoGenerator->>VQ: "setTasks(optimisticTasks)"
    VideoCreator->>API: "api.createVideoTask(...)"
    API-->>VideoCreator: "task created"
    VideoCreator->>API: "api.getProject(id)"
    API-->>VideoCreator: "updatedProject"
    VideoCreator->>VideoGenerator: "onTaskCreated(updatedProject)"
    VideoGenerator->>VQ: "setTasks(server tasks)"
    loop "while pending or processing tasks exist"
        Poll->>API: "api.getProject(id)"
        API-->>Poll: "project with video_tasks"
        Poll->>VideoGenerator: "setTasks + updateProject"
        VideoGenerator->>VQ: "render updated statuses"
    end
```

Sources: [frontend/src/components/modules/VideoGenerator.tsx:74-91]()

Key behaviors:
-   **Optimistic update**: `VideoCreator.handleSubmit` immediately pushes `temp-{timestamp}` task objects into the queue before awaiting the API response, giving instant visual feedback.
-   **Polling interval**: 3000 ms, active only when at least one task has `status === "pending"` or `status === "processing"`.
-   **Batch submission**: For each selected image, `api.createVideoTask` is called once with `batchSize` controlling the number of videos generated server-side per call.

---

## VideoCreator: Task Submission Interface

`VideoCreator` [frontend/src/components/modules/VideoCreator.tsx]() is the left panel of the `VideoGenerator` module, responsible for configuring and submitting video generation tasks.

### Generation Modes

`VideoCreator` supports two modes: I2V (Image-to-Video) and R2V (Reference-to-Video). The mode is selected via a toggle. [frontend/src/components/modules/VideoCreator.tsx:87-95]()

#### I2V Mode

1.  **Frame Selection Tab**: Displays `currentProject.frames` as a thumbnail grid. Clicking a frame calls `handleFrameSelect`, which sets `selectedImages` to that frame's `image_url` and auto-fills the prompt from `frame.image_prompt`, `frame.action_description`, and `frame.dialogue`. [frontend/src/components/modules/VideoCreator.tsx:124-144]()
2.  **Upload Tab**: Accepts file upload via `<input type="file" accept="image/*" multiple>`. Each file is converted to a blob URL and immediately uploaded via `api.uploadFile`; the resulting server URL is stored in `uploadingPaths` keyed by blob URL. [frontend/src/components/modules/VideoCreator.tsx:80-81]()
3.  **Quick Select**: The upload tab also shows thumbnails of character and scene assets from `currentProject` for quick selection.

#### R2V Mode

R2V generates video by animating reference character videos into a new scene. Switching to R2V forces the model to `wan2.6-i2v` in `params`, then submits with `model: 'wan2.6-r2v'` and a `referenceVideos` array. [frontend/src/components/modules/VideoCreator.tsx:91-95]()

-   **Cast slot structure**: `castSlots` is an array of `{ url: string; name: string }` objects. Slots correspond to `@Ref_A`, `@Ref_B`, `@Ref_C` tags in the generated video. [frontend/src/components/modules/VideoCreator.tsx:85-85]()
-   **Available reference videos** are assembled from:
    -   `character.full_body.video_variants` → label: `"{name} - Full Body Motion Reference"`
    -   `character.head_shot.video_variants` → label: `"{name} - Headshot Motion Reference"`
    -   `character.video_assets` (legacy)
    -   `scene.video_assets`
    -   `prop.video_assets`

The `insertCharacter` method on `PromptBuilderRef` inserts a `[character1:name]` token at the cursor position in the prompt text area. This token maps slot index 0 → `character1`, 1 → `character2`, 2 → `character3`. [frontend/src/components/modules/PromptBuilder.tsx:210-213]()

### Prompt Polish

`VideoCreator` exposes a Polish button that calls either:
-   `api.polishVideoPrompt(prompt)` in I2V mode
-   `api.polishR2VPrompt(prompt, slotInfo)` in R2V mode, where `slotInfo` contains the `description` for each filled cast slot

The response `{ prompt_cn, prompt_en }` is stored in `polishedPrompt` state and shown inline. The polished prompt is not automatically applied to the main prompt; the user inspects it separately. [frontend/src/components/modules/VideoCreator.tsx:159-161]()

### Motion Description Injection

Camera and subject motion parameters from `params` are converted to English text via `getMotionDescription()` and appended to the user prompt at submit time. [frontend/src/components/modules/VideoCreator.tsx:40-77]()

```typescript
finalPrompt = `${prompt}, ${motionDesc}`
```

`cameraMovement` maps preset keys like `pan_left_slow` → `"camera slowly pans to the left"`. `subjectMotion` maps `dynamic` → `"dynamic action"`, etc. Motion description is omitted if both fields are at their default values (`none` and `still`).

---

## VideoSidebar: Settings and Queue

`VideoSidebar` [frontend/src/components/modules/VideoSidebar.tsx]() is the right panel of the `VideoGenerator` module, providing access to generation settings and the task queue.

### Tabs

It features two tabs rendered with `framer-motion` `AnimatePresence`: **Motion Params** (settings) and **Queue** (renders `VideoQueue`). [frontend/src/components/modules/VideoSidebar.tsx:155-158]()

The Queue tab badge shows the count of active (`pending` or `processing`) tasks. [frontend/src/components/modules/VideoSidebar.tsx:145-149]()

### Settings Panel Sections

| Section | Controls |
|---|---|
| Basic Settings | Model selection (from `I2V_MODELS`), Duration (5s/10s), Shot Type (single/multi, wan2.6-i2v only) |
| Quality & Specs | Resolution (480p/720p/1080p), Batch Size (1x/2x/4x) |
| Creative & Audio | Prompt Enhancer toggle, Audio mode (Mute/AI Sound/Sound Driven), Negative Prompt (collapsible) |
| Advanced | Seed input with randomize button |

**Audio mode logic** (`setAudioMode`): [frontend/src/components/modules/VideoSidebar.tsx:98-113]()
-   `mute` → `generateAudio: false, audioUrl: ""`
-   `ai` → `generateAudio: true, audioUrl: ""`
-   `custom` → `generateAudio: false`, triggers file upload if `audioUrl` is empty

Audio settings are grayed out (`opacity-50 pointer-events-none`) unless `params.model` is `"wan2.5-i2v-preview"` or `"wan2.6-i2v"` (`isAudioSupported`).

In R2V mode, all model buttons except `wan2.6-i2v` are `disabled`.

---

## PromptBuilder: Structured Prompt Editing

`PromptBuilder` [frontend/src/components/modules/PromptBuilder.tsx]() is a text-area-based prompt editor used within `VideoCreator` that understands typed tokens for camera moves and character references.

### Segment Format

| Segment Type | Serialized Form | Example |
|---|---|---|
| `text` | Plain string | `a dragon flies over the city` |
| `camera` | `(camera: <value>)` | `(camera: camera pans left)` |
| `character` | `[<id>:<label>]` | `[character1:雷震]` |

Sources: [frontend/src/components/modules/PromptBuilder.tsx:66-77]()

`parseTextToSegments` uses a single regex to split raw textarea content back into the typed segment array. `segmentsToText` reconstructs the serialized string from segments. This round-trip is used to detect external prop changes without overwriting local cursor state.

### Imperative Methods

`PromptBuilderRef` exposes three imperative methods callable from `VideoCreator` via `promptBuilderRef.current`: [frontend/src/components/modules/PromptBuilder.tsx:202-214]()

| Method | Effect |
|---|---|
| `insertCamera()` | Inserts `(camera: camera pans left)` at cursor |
| `insertText(text)` | Inserts arbitrary text at cursor |
| `insertCharacter(index, name, thumbnail?)` | Inserts `[characterN:name]` at cursor |

**CAMERA_GROUPS** defines two preset categories used in the camera picker UI: [frontend/src/components/modules/PromptBuilder.tsx:22-45]()

-   **Basic Movement**: pan left/right, tilt up/down, zoom in/out
-   **Cinematic**: orbit, FPV, drone, handheld, tracking, static

IME composition events (`onCompositionStart`, `onCompositionEnd`) gate segment parsing to avoid mid-composition parses that corrupt CJK input. [frontend/src/components/modules/PromptBuilder.tsx:162-171]()

---

## VideoQueue: Task Monitoring

`VideoQueue` [frontend/src/components/modules/VideoQueue.tsx]() displays the list of video generation tasks and their statuses. It is rendered within `VideoSidebar`.

### TaskCard Rendering

`TaskCard` renders differently depending on `task.status`: [frontend/src/components/modules/VideoQueue.tsx:76-234]()

```mermaid
flowchart TD
    status{"task.status"}
    status -- "pending or processing" --> P["Compact card:\nLoader spinner, truncated prompt,\n'排队中' or '生成中...' label"]
    status -- "completed" --> C["Detailed card:\nInput/Output comparison\nRemix button\nCopy/Download actions"]
    status -- "failed" --> F["Error card:\nAlertCircle icon\n'重试任务' button (calls onRemix)"]

    C --> CV["Input side: image_url OR\nreference_video_urls grid\nwith @A/@B/@C badges"]
    C --> CO["Output side: video element\nwith controls"]
```

When `task.image_url` is absent but `task.reference_video_urls` has entries, the input side renders a 2×2 grid of `<video>` thumbnails with colored `@A`, `@B`, `@C` badges indicating slot assignments. This is the R2V completed-task view. [frontend/src/components/modules/VideoQueue.tsx:150-167]()

Filter tabs allow narrowing the displayed list to `all`, `processing` (pending + processing), or `completed`. Tasks are always displayed in reverse chronological order (newest first). [frontend/src/components/modules/VideoQueue.tsx:17-24]()

### Remix Functionality

`VideoQueue.TaskCard` renders a **Remix** button on completed tasks that calls `onRemix(task)`, which bubbles up to `VideoGenerator.handleRemix`. This handler: [frontend/src/components/modules/VideoQueue.tsx:138-143]()

1.  Sets `remixData` to a partial `VideoTask` (image_url, prompt, negative_prompt, seed, duration, audio_url, prompt_extend).
2.  Merges compatible params (duration, seed, resolution, generateAudio, audioUrl, promptExtend, negativePrompt) into the `params` state.
3.  Resets `cameraMovement` and `subjectMotion` to defaults (since motion description is embedded in the prompt text, not stored separately in the task).

`VideoCreator` detects `remixData` via `useEffect` and applies it by setting `selectedImages` and `segments`, then calls `onRemixClear()`. [frontend/src/components/modules/VideoGenerator.tsx:100-124]()

---

## VideoAssembly: Timeline Merge and Export

The `VideoAssembly` component [frontend/src/components/modules/VideoAssembly.tsx]() is responsible for merging selected video clips from individual storyboard frames into a final video and handling its export.

### Phases

The assembly process is divided into three phases, controlled by tabs: "Takes", "Mix", and "Export". [frontend/src/components/modules/VideoAssembly.tsx:135-141]()

1.  **Takes**: In this phase, users select the best video variant for each storyboard frame.
    -   `videosByFrame` memoizes completed video tasks grouped by their `frame_id`. [frontend/src/components/modules/VideoAssembly.tsx:28-41]()
    -   `handleSelectVideo` allows users to choose a specific video variant for a given frame, updating `currentProject.frames[].selected_video_id`. [frontend/src/components/modules/VideoAssembly.tsx:43-51]()
    -   A visual timeline displays frames, indicating which ones have a selected video.
2.  **Mix**: This phase (not fully detailed in provided code, but implied by the tab) would typically involve audio mixing, adding background music, sound effects, and voiceovers.
3.  **Export**: This phase handles the final merging and downloading of the video.
    -   `handleMerge` triggers the backend API (`api.mergeVideos`) to combine all selected video clips into a single `merged_video_url`. [frontend/src/components/modules/VideoAssembly.tsx:53-74]()
    -   `handleDownload` initiates the download of the `merged_video_url` to the user's local machine. It handles proxying in development and direct asset URL resolution in production. [frontend/src/components/modules/VideoAssembly.tsx:78-105]()

### Data Flow

```mermaid
graph TD
    ProjectStore["useProjectStore (Zustand)"] --> VideoAssembly["VideoAssembly (frontend/src/components/modules/VideoAssembly.tsx)"]
    VideoAssembly -- "currentProject.video_tasks" --> videosByFrame["Grouped Video Variants"]
    VideoAssembly -- "currentProject.frames" --> FrameSelection["Frame Selection UI"]
    FrameSelection -- "handleSelectVideo" --> API_SelectVideo["api.selectVideo"]
    API_SelectVideo -- "updateProject" --> ProjectStore
    VideoAssembly -- "handleMerge" --> API_MergeVideos["api.mergeVideos"]
    API_MergeVideos -- "updateProject" --> ProjectStore
    VideoAssembly -- "handleDownload" --> DownloadMergedVideo["Download Merged Video"]
```

Sources: [frontend/src/components/modules/VideoAssembly.tsx:18-20](), [frontend/src/components/modules/VideoAssembly.tsx:28-41](), [frontend/src/components/modules/VideoAssembly.tsx:43-51](), [frontend/src/components/modules/VideoAssembly.tsx:53-74](), [frontend/src/components/modules/VideoAssembly.tsx:78-105]()

---

