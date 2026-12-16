<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · extra page Library, Folders, Tags & Lightbox · fetched 2026-11-16 -->

# Library, Folders, Tags & Lightbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/performance/user-media-library.md](docs/performance/user-media-library.md)
- [frontend/apps/artcraft-webapp/src/app/app.tsx](frontend/apps/artcraft-webapp/src/app/app.tsx)
- [frontend/apps/artcraft-webapp/src/components/global-action-reminder.tsx](frontend/apps/artcraft-webapp/src/components/global-action-reminder.tsx)
- [frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx](frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx)
- [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx](frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx)
- [frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx](frontend/apps/artcraft-webapp/src/components/sidebar/app-sidebar.tsx)
- [frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx](frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx)
- [frontend/apps/artcraft-webapp/src/components/sidebar/library-tags-nav.tsx](frontend/apps/artcraft-webapp/src/components/sidebar/library-tags-nav.tsx)
- [frontend/apps/artcraft-webapp/src/components/tags/TagsSection.tsx](frontend/apps/artcraft-webapp/src/components/tags/TagsSection.tsx)
- [frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx](frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx)
- [frontend/apps/artcraft-webapp/src/lib/download-media.ts](frontend/apps/artcraft-webapp/src/lib/download-media.ts)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/extraction-panel.tsx](frontend/apps/artcraft-webapp/src/pages/frame-extractor/extraction-panel.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/frame-extractor.tsx](frontend/apps/artcraft-webapp/src/pages/frame-extractor/frame-extractor.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/frames-grid.tsx](frontend/apps/artcraft-webapp/src/pages/frame-extractor/frames-grid.tsx)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/index.ts](frontend/apps/artcraft-webapp/src/pages/frame-extractor/index.ts)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/extract-frames.ts](frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/extract-frames.ts)
- [frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/frame-actions.ts](frontend/apps/artcraft-webapp/src/pages/frame-extractor/lib/frame-actions.ts)
- [frontend/apps/artcraft-webapp/src/pages/home/home.tsx](frontend/apps/artcraft-webapp/src/pages/home/home.tsx)
- [frontend/apps/artcraft-webapp/src/pages/library/folder-move.spec.ts](frontend/apps/artcraft-webapp/src/pages/library/folder-move.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/folder-move.ts](frontend/apps/artcraft-webapp/src/pages/library/folder-move.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.spec.ts](frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts](frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library-tags-store.ts](frontend/apps/artcraft-webapp/src/pages/library/library-tags-store.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/library.tsx](frontend/apps/artcraft-webapp/src/pages/library/library.tsx)
- [frontend/apps/artcraft-webapp/src/pages/library/move-folder-dialog.tsx](frontend/apps/artcraft-webapp/src/pages/library/move-folder-dialog.tsx)
- [frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.spec.ts](frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.spec.ts)
- [frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.ts](frontend/apps/artcraft-webapp/src/pages/library/use-folder-drag.ts)
- [frontend/libs/api/src/lib/FoldersApi.ts](frontend/libs/api/src/lib/FoldersApi.ts)
- [frontend/libs/components/button/tsconfig.json](frontend/libs/components/button/tsconfig.json)
- [frontend/libs/components/button/tsconfig.lib.json](frontend/libs/components/button/tsconfig.lib.json)
- [frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx)
- [frontend/libs/components/lightbox-modal/src/index.ts](frontend/libs/components/lightbox-modal/src/index.ts)
- [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx](frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx)
- [frontend/libs/components/lightbox-modal/src/lib/tags/TagsSection.tsx](frontend/libs/components/lightbox-modal/src/lib/tags/TagsSection.tsx)

</details>



## Purpose and Scope
This document details the architecture, state management, and component implementations for the user media library interface within the `artcraft-webapp` frontend application (`frontend/apps/artcraft-webapp/`). It covers the primary `Library` page routing, the Zustand-backed folder and selection stores, sidebar hierarchical navigation components, tag chip input mechanics, and the media viewing `Lightbox` alongside its metadata details panel.

---

## 1. Library Page Architecture & Routing

The user library is structured as a single-page workspace mounted at `/library` with dynamic parameter support (`/library/:slug`) [frontend/apps/artcraft-webapp/src/app/app.tsx:175-175](). The core container component `Library` inspects the route parameters to determine the active navigation mode, category filter, or asset categorization state [frontend/apps/artcraft-webapp/src/pages/library/library.tsx:181-207]().

Route segments (`slug`) map to specific filtering behaviors:
- Static tabs like `/library/folders`, `/library/folderless`, and `/library/tags` dictate top-level structural views.
- Media class filters (e.g., `images`, `videos`, `audio`, `meshes`, `splats`) map to `ROUTE_TO_FILTER` dictionaries and call backend list endpoints with restricted `FilterMediaClasses` enums [frontend/apps/artcraft-webapp/src/pages/library/library.tsx:90-140]().
- Token prefixes such as `folder_` or `tag_` load scoped subsets of media belonging to a specific folder ID or tag token [frontend/apps/artcraft-webapp/src/pages/library/library.tsx:189-192]().

Breadcrumb navigation is resolved dynamically by `resolveCrumbs()` based on the current `pathname`, ensuring correct UI hierarchy rendering in the application topbar [frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx:45-73]().

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub5_1["All Assets / Media Classes"] --> sub6["Code Entity Space"]
    sub5_2["Folder View"] --> sub6
    sub5_3["Tag Navigation"] --> sub6

    sub6["App Router & Library Component"] -->|"match /library/:slug"| A["Library() in library.tsx"]
    A -->|"parse route slug"| B{"Slug Type?"}
    B -->|"/library/folders"| C["onFoldersRoute = true"]
    B -->|"/library/folderless"| D["onFolderlessRoute = true"]
    B -->|"/library/tags or tag_*"| E["onTagsRoute = true"]
    B -->|"images/videos/audio"| F["filterParam active -> ROUTE_TO_FILTER"]
    
    A --> G["Breadcrumbs() in breadcrumbs.tsx"]
    G -->|"resolveCrumbs()"| H["Render dynamic UI breadcrumb chain"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H code;
```
*Figure 1: Bridging Natural Language library views to `Library` route resolution and component state.*

### Sources
- [frontend/apps/artcraft-webapp/src/app/app.tsx:175-175]()
- [frontend/apps/artcraft-webapp/src/pages/library/library.tsx:90-207]()
- [frontend/apps/artcraft-webapp/src/components/topbar/breadcrumbs.tsx:45-73]()

---

## 2. Folder State Management & Move Dialogs

Folder structures and bulk selection states are isolated inside dedicated Zustand stores rather than localized page state, preventing unnecessary re-renders across grid tiles [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts:14-197]().

### Stores & State Containers
- `useLibrarySelectionStore`: Manages a `Set<string>` of selected item IDs, exposing optimized toggle, batch addition, and clearing actions [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts:19-51]().
- `useLibraryFoldersStore`: Manages folder metadata (`UiFolder`), active folder selection, paginated folder media caches, and modal states for creation and renaming [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts:66-121]().

Folders are rendered in the gallery grid using `GalleryFolderChip`, which manages custom covers, auto-generated $2\times2$ collages from recent media items, favorite star badges, and drag-and-drop drop targets via `.folder-drag-over` CSS states [frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx:42-79]().

Sidebar navigation is handled by `LibraryFoldersNav`, which computes the active folder ancestor branch and recursively renders tree nodes [frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx:32-118]().

```mermaid
graph TD
    sub1["Natural Language Space"]
    sub1_1["Folder Selection Store"] --> sub2["Code Entity Space"]
    sub1_2["Folder Metadata & Media Cache"] --> sub2

    sub2["Zustand Store Module"] --> A["useLibrarySelectionStore"]
    sub2 --> B["useLibraryFoldersStore"]
    
    A -->|"toggle(id), setIds()"| C["Set<string> selected IDs"]
    B -->|"loadFolders()"| D["FoldersApi client"]
    B -->|"loadFolderMedia()"| E["MediaFilesApi client"]
    
    B --> F["GalleryFolderChip in GalleryFolderChip.tsx"]
    F -->|"render cover/collage"| G["DOM Element data-folder-id"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G code;
```
*Figure 2: Zustand folder and selection state architecture mapping to API clients and UI chips.*

### Sources
- [frontend/apps/artcraft-webapp/src/pages/library/library-folders-store.ts:14-197]()
- [frontend/libs/components/gallery-modal/src/lib/GalleryFolderChip.tsx:42-79]()
- [frontend/apps/artcraft-webapp/src/components/sidebar/library-folders-nav.tsx:32-118]()

---

## 3. Tag Navigation & Chip Input

Tags provide secondary categorical indexing for media files. The sidebar component `LibraryTagsNav` extracts the user's top-used tags via `compareTagsByUseCount` and renders interactive filter rows with context menus for renaming and deletion [frontend/apps/artcraft-webapp/src/components/sidebar/library-tags-nav.tsx:24-47]().

Tag creation and modification inside modals or details panels are powered by `TagChipInput` [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:31-38](). 

### Key Behaviors of `TagChipInput`:
- **Autocomplete & Filtering**: Filters `suggestions` against the current draft query while omitting existing chips (case-insensitive checks) [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:54-64]().
- **Commit Mechanics**: Splits comma-separated raw text inputs, trims whitespace, rejects local duplicates, and triggers visual flashing on already-existing chips via `flashChip()` [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:77-97]().
- **Keyboard Navigation**: Supports `Enter` and `,` to commit drafts or select highlighted autocomplete items, and `Backspace` on an empty draft to remove the trailing chip [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:106-126]().

### Sources
- [frontend/apps/artcraft-webapp/src/components/sidebar/library-tags-nav.tsx:24-47]()
- [frontend/libs/components/lightbox-modal/src/lib/tags/TagChipInput.tsx:31-126]()

---

## 4. Lightbox Media Viewer & Metadata Details

The `Lightbox` component provides an immersive media viewing experience accompanied by a comprehensive metadata drawer (`LightboxDetails`) [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:63-76](), [frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx:78-93]().

### Data Flow & Operations
1. **Token Initialization**: When `mediaToken` changes, `Lightbox` queries `MediaFilesApi.GetMediaFileByToken` to retrieve file metadata, including creator information, creation timestamp, and associated prompt tokens [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:107-135]().
2. **Prompt Hydration**: If a prompt token is present, `PromptsApi.GetPromptsByToken` is invoked to fetch prompt text, provider details, model configuration, and generation parameters [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:132-140]().
3. **Batch Carousel Discovery**: Discovers batch tokens (`maybe_batch_token`) and fetches sibling media items via `MediaFilesApi.GetMediaFilesByBatchToken` to construct a carousel [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:129-195]().
4. **Metadata & Action Controls**: `LightboxDetails` renders structured info rows (`InfoRow`), prompt copying utilities with visual feedback (`useCopyFeedback`), share link generation (`SHARE_URL_BASE`), and audio preview handlers [frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx:46-176]().

```mermaid
graph TD
    sub3["Natural Language Space"]
    sub3_1["Media Token Change"] --> sub4["Code Entity Space"]
    sub3_2["Prompt & Batch Data Fetch"] --> sub4
    sub3_3["Metadata Display & Actions"] --> sub4

    sub4["Lightbox Component"] --> A["useEffect on mediaToken change"]
    A --> B["MediaFilesApi.GetMediaFileByToken"]
    B --> C{"mediaResponse.success?"}
    C -->|Yes| D["setCreator, setCreatedAt, setDiscoveredBatchToken"]
    D --> E{"file.maybe_prompt_token?"}
    E -->|Yes| F["PromptsApi.GetPromptsByToken"]
    F --> G["setPromptData"]
    D --> H{"effectiveBatchToken?"}
    H -->|Yes| I["MediaFilesApi.GetMediaFilesByBatchToken"]
    I --> J["setBatchImages, setBatchTokens"]
    
    sub4 --> K["LightboxDetails Component"]
    K -->|"props: promptData, mediaToken, mediaUrl, creator, etc."| L["Render InfoRow, TagsSection, action buttons"]
    L --> M["handleCopyPrompt, handleCopyShareLink, handleAudioToggle"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J,K,L,M code;
```
*Figure 3: Lightbox data flow from media token change to metadata display and user actions.*

### Sources
- [frontend/apps/artcraft-webapp/src/components/lightbox/lightbox.tsx:63-195]()
- [frontend/apps/artcraft-webapp/src/components/lightbox/LightboxDetails.tsx:46-176]()

---

