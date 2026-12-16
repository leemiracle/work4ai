<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · extra page Create Pages & Generation UX · fetched 2026-11-16 -->

# Create Pages & Generation UX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-webapp/src/components/generation-gallery/GenerationGalleryGrid.tsx](frontend/apps/artcraft-webapp/src/components/generation-gallery/GenerationGalleryGrid.tsx)
- [frontend/apps/artcraft-webapp/src/components/generation-gallery/GenerationGalleryList.tsx](frontend/apps/artcraft-webapp/src/components/generation-gallery/GenerationGalleryList.tsx)
- [frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts](frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts)
- [frontend/apps/artcraft-webapp/src/components/lightbox/shared.ts](frontend/apps/artcraft-webapp/src/components/lightbox/shared.ts)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/PromptFullscreen.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/PromptFullscreen.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/ActiveSceneTitle.tsx](frontend/apps/artcraft-webapp/src/components/topbar/ActiveSceneTitle.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/TopBarActions.tsx](frontend/apps/artcraft-webapp/src/components/topbar/TopBarActions.tsx)
- [frontend/apps/artcraft-webapp/src/lib/cost-estimate-api.ts](frontend/apps/artcraft-webapp/src/lib/cost-estimate-api.ts)
- [frontend/apps/artcraft-webapp/src/lib/recreate.ts](frontend/apps/artcraft-webapp/src/lib/recreate.ts)
- [frontend/apps/artcraft-webapp/src/lib/resolve-model-setting.ts](frontend/apps/artcraft-webapp/src/lib/resolve-model-setting.ts)
- [frontend/apps/artcraft-webapp/src/lib/send-to-prompt.ts](frontend/apps/artcraft-webapp/src/lib/send-to-prompt.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-audio/create-audio.tsx](frontend/apps/artcraft-webapp/src/pages/create-audio/create-audio.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-image/create-image-store.ts](frontend/apps/artcraft-webapp/src/pages/create-image/create-image-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx](frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-image/generate-image-api.ts](frontend/apps/artcraft-webapp/src/pages/create-image/generate-image-api.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-object/components/MeshDeckSlots.tsx](frontend/apps/artcraft-webapp/src/pages/create-object/components/MeshDeckSlots.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-object/components/MeshInputsRow.tsx](frontend/apps/artcraft-webapp/src/pages/create-object/components/MeshInputsRow.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-object/components/mesh-upload.ts](frontend/apps/artcraft-webapp/src/pages/create-object/components/mesh-upload.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-object/create-object.tsx](frontend/apps/artcraft-webapp/src/pages/create-object/create-object.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts](frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx](frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.spec.ts](frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts](frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-world/components/ReferenceVideoSlot.tsx](frontend/apps/artcraft-webapp/src/pages/create-world/components/ReferenceVideoSlot.tsx)
- [frontend/apps/artcraft-webapp/src/pages/create-world/create-world-store.ts](frontend/apps/artcraft-webapp/src/pages/create-world/create-world-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/create-world/create-world.tsx](frontend/apps/artcraft-webapp/src/pages/create-world/create-world.tsx)
- [frontend/apps/artcraft-webapp/src/styles.css](frontend/apps/artcraft-webapp/src/styles.css)
- [frontend/libs/api/src/index.ts](frontend/libs/api/src/index.ts)
- [frontend/libs/api/src/lib/ApiManager.ts](frontend/libs/api/src/lib/ApiManager.ts)
- [frontend/libs/api/src/lib/OmniGenApi.ts](frontend/libs/api/src/lib/OmniGenApi.ts)
- [frontend/libs/api/src/lib/enums/UserFeatures.ts](frontend/libs/api/src/lib/enums/UserFeatures.ts)
- [frontend/libs/components/generation-list/src/index.ts](frontend/libs/components/generation-list/src/index.ts)
- [frontend/libs/components/generation-list/src/lib/GalleryCard.tsx](frontend/libs/components/generation-list/src/lib/GalleryCard.tsx)
- [frontend/libs/components/generation-list/src/lib/GalleryRow.tsx](frontend/libs/components/generation-list/src/lib/GalleryRow.tsx)
- [frontend/libs/components/generation-list/src/lib/GenerationGridView.tsx](frontend/libs/components/generation-list/src/lib/GenerationGridView.tsx)
- [frontend/libs/components/generation-list/src/lib/GenerationListView.tsx](frontend/libs/components/generation-list/src/lib/GenerationListView.tsx)
- [frontend/libs/components/promptbox/src/index.ts](frontend/libs/components/promptbox/src/index.ts)
- [frontend/libs/components/promptbox/src/lib/PromptBoxAudio.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxAudio.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptFullscreenModal.tsx](frontend/libs/components/promptbox/src/lib/PromptFullscreenModal.tsx)
- [frontend/libs/components/promptbox/src/lib/common/videoFiles.ts](frontend/libs/components/promptbox/src/lib/common/videoFiles.ts)
- [frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.spec.tsx](frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.spec.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx](frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/usePromptBoxDrop.tsx](frontend/libs/components/promptbox/src/lib/deck/usePromptBoxDrop.tsx)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelMapping.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelMapping.ts)

</details>



## Purpose and Scope
This page details the implementation of the generation creation workspace in `artcraft-webapp` (`frontend/apps/artcraft-webapp/`). It covers the primary creation pages (`CreateImage`, `CreateVideo`, `CreateAudio`, `CreateObject`, `CreateWorld`), their associated Zustand state stores, the `PromptBox` and `MediaReferenceRow` components, API invocation modules (`generate-image-api`, `generate-video-api`), the generation gallery grid and list layouts, and async job polling loops.

---

## 1. Create Pages & Store Architecture
The create workspace consists of isolated pages for each media modality. Each page binds a domain-specific Zustand store that manages sticky UI settings (such as aspect ratio, resolution, batch count, and model selection) independently from temporary prompt states.

For instance, `CreateImage` ([frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx:117-197]()) initializes hooks from `useCreateImageStore` ([frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx:127-128]()) to read UI states and resolve effective model options against fetched metadata from `useOmniGenImageModels` ([frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx:124-190]()). Similarly, `CreateVideo` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx:1-87]()) consumes `useCreateVideoStore` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:96-101]()) to track video model tokens like `DEFAULT_MODEL_ID = "seedance_2p5"` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx:90-90]()), reference decks, and trimming properties.

The Zustand stores, such as `useCreateVideoStore` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:96-101]()), are persisted using `zustand/middleware/persist` ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:97-97]()). This ensures that UI settings and pending batches are retained across sessions. The `migrate` function within the persistence configuration handles schema changes, for example, updating default model IDs or input modes for existing persisted state ([frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:197-217]()).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User selects model and prompt"]
    end

    subgraph "Code Entity Space"
        PageComponent["CreateImage / CreateVideo / CreateAudio / CreateObject / CreateWorld"]
        ZustandStore["useCreateImageStore / useCreateVideoStore / ..."]
        ModelResolver["resolveModelOption / resolveModelCount"]
        PromptBoxComp["PromptBox"]
        EnqueueApi["enqueueImageGeneration / enqueueVideoGeneration / ..."]
        OmniGenModelsHook["useOmniGenImageModels / useOmniGenVideoModels / ..."]
    end

    UserAction --> PageComponent
    PageComponent -- "Reads UI state" --> ZustandStore
    PageComponent -- "Fetches model info" --> OmniGenModelsHook
    OmniGenModelsHook --> ModelResolver
    ZustandStore --> ModelResolver
    ModelResolver -- "Provides effective settings" --> PromptBoxComp
    PromptBoxComp -- "Submits generation request" --> EnqueueApi

    style PageComponent fill:#f9f,stroke:#333,stroke-width:2px
    style ZustandStore fill:#ccf,stroke:#333,stroke-width:2px
    style ModelResolver fill:#cfc,stroke:#333,stroke-width:2px
    style PromptBoxComp fill:#ffc,stroke:#333,stroke-width:2px
    style EnqueueApi fill:#fcc,stroke:#333,stroke-width:2px
    style OmniGenModelsHook fill:#cff,stroke:#333,stroke-width:2px
```
**Diagram: Create Page Data Flow**

Sources: `frontend/apps/artcraft-webapp/src/pages/create-image/create-image.tsx:117-197`, `frontend/apps/artcraft-webapp/src/pages/create-video/create-video.tsx:1-87`, `frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:96-101`, `frontend/apps/artcraft-webapp/src/pages/create-video/create-video-store.ts:197-217`

---

## 2. PromptBox Suite & Media References
The `PromptBox` component ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx:51-131]()) provides a unified text input area with support for `@`-mentions, prompt expansion, drag-and-drop file uploads, and reference decks. It integrates `MentionTextarea` ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx:31-31]()) for character mentions and `ReferenceDeck` ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx:31-31]()) for visual references.

The `MediaReferenceRow` component ([frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx:48-63]()) handles video and audio reference attachments, enforcing duration boundaries (`maxVideoRefDuration`, `maxAudioRefDuration`) and verifying file types via helpers like `isVideoFile` ([frontend/libs/components/promptbox/src/lib/common/videoFiles.ts:1-1]()) and `isAudioFile` ([frontend/libs/components/promptbox/src/lib/common/audioFiles.ts:1-1]()). Underpinning this upload flow is `useDeckMedia` ([frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx:122-145]()), a headless state machine managing client-side preview object URLs, upload progress states, and media token resolution. The `usePromptBoxDrop` hook ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx:60-65]()) enables drag-and-drop functionality, routing files by MIME type and providing visual feedback (`DropDragState`) ([frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx:14-14]()).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserDrop["User drops video/audio file onto PromptBox"]
        UserPaste["User pastes file (clipboard)"]
    end

    subgraph "Code Entity Space"
        PromptBoxComp["PromptBox (frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx)"]
        PromptBoxDropZone["usePromptBoxDrop (frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx)"]
        MediaReferenceRow["MediaReferenceRow (frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx)"]
        DeckMediaHook["useDeckMedia (frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx)"]
        FileValidation["isVideoFile / isAudioFile"]
        DurationCheck["getVideoDuration / getAudioDuration"]
        UploadFunctions["uploadVideo / uploadAudio"]
        RefStateUpdate["onReferenceVideosChange / onReferenceAudiosChange"]
    end

    UserDrop --> PromptBoxDropZone
    UserPaste --> PromptBoxDropZone
    PromptBoxDropZone -- "Routes files" --> MediaReferenceRow
    MediaReferenceRow -- "Manages uploads" --> DeckMediaHook
    DeckMediaHook -- "Validates file type" --> FileValidation
    DeckMediaHook -- "Checks duration" --> DurationCheck
    DeckMediaHook -- "Initiates upload" --> UploadFunctions
    UploadFunctions -- "Updates state" --> RefStateUpdate

    style PromptBoxComp fill:#ffc,stroke:#333,stroke-width:2px
    style PromptBoxDropZone fill:#cff,stroke:#333,stroke-width:2px
    style MediaReferenceRow fill:#cfc,stroke:#333,stroke-width:2px
    style DeckMediaHook fill:#fcc,stroke:#333,stroke-width:2px
    style FileValidation fill:#f9f,stroke:#333,stroke-width:2px
    style DurationCheck fill:#f9f,stroke:#333,stroke-width:2px
    style UploadFunctions fill:#ccf,stroke:#333,stroke-width:2px
    style RefStateUpdate fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: PromptBox and Media Reference Flow**

Sources: `frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBox.tsx:51-131`, `frontend/apps/artcraft-webapp/src/components/prompt-box/MediaReferenceRow.tsx:48-63`, `frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.tsx:122-145`, `frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx:60-65`, `frontend/apps/artcraft-webapp/src/components/prompt-box/PromptBoxDropZone.tsx:14-14`, `frontend/libs/components/promptbox/src/lib/common/videoFiles.ts:1-1`, `frontend/libs/components/promptbox/src/lib/common/audioFiles.ts:1-1`

---

## 3. Generation API Modules & Request Hydration
When a user submits a prompt, the client builds a strongly-typed request payload defined in `OmniGenApi.ts` ([frontend/libs/api/src/lib/OmniGenApi.ts:50-70]()) and invokes execution handlers such as `enqueueVideoGeneration` ([frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts:5-5]()). These functions interact with the `OmniGenApi` client ([frontend/libs/api/src/lib/OmniGenApi.ts:1-1]()) to send requests to the backend.

On the backend, incoming requests hit Actix-web endpoints that call `hydrate_to_router_request` (`crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/hydrate_router_request.rs:22-88`). This function converts API parameters into typed `GenerateVideoRequestBuilder` structures, mapping enums for models, aspect ratios, resolutions, and associating reference media file tokens (`ImageRef::MediaFileToken`, `VideoListRef::MediaFileTokens`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        SubmitClick["User clicks 'Generate'"]
    end

    subgraph "Code Entity Space"
        ClientPage["CreateImage / CreateVideo / CreateAudio"]
        EnqueueFunction["enqueueImageGeneration / enqueueVideoGeneration / ..."]
        OmniGenApiModule["OmniGenApi (frontend/libs/api/src/lib/OmniGenApi.ts)"]
        OmniGenRequestTypes["OmniGenImageRequest / OmniGenVideoRequest / OmniGenAudioRequest"]
        BackendEndpoint["/v1/omni_gen/generate/image /video /audio"]
        HydrateFunction["hydrate_to_router_request (backend)"]
        RouterRequestBuilder["GenerateVideoRequestBuilder / ..."]
        ArtcraftRouter["artcraft_router (backend)"]
    end

    SubmitClick --> ClientPage
    ClientPage -- "Calls" --> EnqueueFunction
    EnqueueFunction -- "Constructs & Sends" --> OmniGenRequestTypes
    OmniGenRequestTypes -- "Via" --> OmniGenApiModule
    OmniGenApiModule -- "HTTP POST" --> BackendEndpoint
    BackendEndpoint -- "Processes with" --> HydrateFunction
    HydrateFunction -- "Builds" --> RouterRequestBuilder
    RouterRequestBuilder -- "Dispatches to" --> ArtcraftRouter
```
**Diagram: Generation Request Flow**

Sources: `frontend/libs/api/src/lib/OmniGenApi.ts:50-70`, `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/hydrate_router_request.rs:22-88`, `frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts:5-5`, `frontend/libs/api/src/lib/OmniGenApi.ts:1-1`

---

## 4. Generation Gallery & Job Polling UX
Generated assets appear in the generation gallery, which supports both grid (`GenerationGridView` [frontend/libs/components/generation-list/src/lib/GenerationGridView.tsx:1-1]()) and list views (`GenerationListView` [frontend/libs/components/generation-list/src/lib/GenerationListView.tsx:1-1]()). These views are composed of `GalleryCard` ([frontend/libs/components/generation-list/src/lib/GalleryCard.tsx:1-1]()) and `GalleryRow` ([frontend/libs/components/generation-list/src/lib/GalleryRow.tsx:1-1]()) components respectively. Real-time progress and completion states are monitored via the `useGenerationJobs` hook ([frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts:1-4]()), which polls active inference job tokens.

When an inference job completes successfully, the gallery refreshes data via `useGalleryData` and updates UI items, while failure events trigger appropriate error toasts or credit refunds. The `startVideoPolling` function ([frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts:50-50]()) is responsible for initiating the polling loop for video generation jobs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        JobEnqueued["Generation job enqueued"]
        UserViewsGallery["User views generation gallery"]
    end

    subgraph "Code Entity Space"
        EnqueueFunction["enqueueImageGeneration / enqueueVideoGeneration"]
        JobToken["inference_job_token"]
        PollingInitiator["startPolling / startVideoPolling"]
        UseGenerationJobsHook["useGenerationJobs (frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts)"]
        BackendJobStatusEndpoint["GET /v1/omni_gen/jobs/{token}"]
        JobStateCheck{"Job Status"}
        GalleryComponents["GenerationGalleryGrid / GenerationGalleryList"]
        GalleryItemUpdate["GalleryCard / GalleryRow"]
        ErrorHandling["toast.error"]
        UseGalleryDataHook["useGalleryData"]
    end

    EnqueueFunction --> JobToken
    JobToken --> PollingInitiator
    PollingInitiator --> UseGenerationJobsHook
    UseGenerationJobsHook -- "Polls" --> BackendJobStatusEndpoint
    BackendJobStatusEndpoint --> JobStateCheck
    JobStateCheck -- "Pending" --> UseGenerationJobsHook
    JobStateCheck -- "Success" --> UseGalleryDataHook
    UseGalleryDataHook --> GalleryComponents
    GalleryComponents --> GalleryItemUpdate
    JobStateCheck -- "Failed" --> ErrorHandling
    
    style EnqueueFunction fill:#fcc,stroke:#333,stroke-width:2px
    style JobToken fill:#cfc,stroke:#333,stroke-width:2px
    style PollingInitiator fill:#cff,stroke:#333,stroke-width:2px
    style UseGenerationJobsHook fill:#ccf,stroke:#333,stroke-width:2px
    style BackendJobStatusEndpoint fill:#f9f,stroke:#333,stroke-width:2px
    style JobStateCheck fill:#ffc,stroke:#333,stroke-width:2px
    style GalleryComponents fill:#cfc,stroke:#333,stroke-width:2px
    style GalleryItemUpdate fill:#cff,stroke:#333,stroke-width:2px
    style ErrorHandling fill:#fcc,stroke:#333,stroke-width:2px
    style UseGalleryDataHook fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Generation Gallery and Job Polling**

Sources: `frontend/apps/artcraft-webapp/src/components/generation-gallery/useGenerationJobs.ts:1-30`, `frontend/apps/artcraft-webapp/src/pages/create-video/generate-video-api.ts:50-50`, `frontend/libs/components/generation-list/src/lib/GenerationGridView.tsx:1-1`, `frontend/libs/components/generation-list/src/lib/GenerationListView.tsx:1-1`, `frontend/libs/components/generation-list/src/lib/GalleryCard.tsx:1-1`, `frontend/libs/components/generation-list/src/lib/GalleryRow.tsx:1-1`

---

