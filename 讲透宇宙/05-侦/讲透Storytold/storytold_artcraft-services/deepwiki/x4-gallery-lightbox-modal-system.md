<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · extra page Gallery, Lightbox & Modal System · fetched 2026-11-16 -->

# Gallery, Lightbox & Modal System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-webapp/src/pages/pagescene/demo-output-overlay.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/demo-output-overlay.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/other-scenes-overlay.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/other-scenes-overlay.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/splash/example-scenes.ts](frontend/apps/artcraft-webapp/src/pages/pagescene/splash/example-scenes.ts)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/splash/useSceneSplashActions.ts](frontend/apps/artcraft-webapp/src/pages/pagescene/splash/useSceneSplashActions.ts)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/use-prompt-prefill-from-output.ts](frontend/apps/artcraft-webapp/src/pages/pagescene/use-prompt-prefill-from-output.ts)
- [frontend/apps/artcraft-webapp/tailwind.config.js](frontend/apps/artcraft-webapp/tailwind.config.js)
- [frontend/apps/artcraft-webapp/vite.config.ts](frontend/apps/artcraft-webapp/vite.config.ts)
- [frontend/libs/api/src/lib/GalleryModalApi.ts](frontend/libs/api/src/lib/GalleryModalApi.ts)
- [frontend/libs/common/src/lib/utils/thumbnail-utils.ts](frontend/libs/common/src/lib/utils/thumbnail-utils.ts)
- [frontend/libs/components/button-dropdown/src/lib/button-dropdown.tsx](frontend/libs/components/button-dropdown/src/lib/button-dropdown.tsx)
- [frontend/libs/components/gallery-modal/src/index.ts](frontend/libs/components/gallery-modal/src/index.ts)
- [frontend/libs/components/gallery-modal/src/lib/GalleryDragComponent.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryDragComponent.tsx)
- [frontend/libs/components/gallery-modal/src/lib/GalleryDraggableItem.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryDraggableItem.tsx)
- [frontend/libs/components/gallery-modal/src/lib/GalleryItemMenuItems.tsx](frontend/libs/components/gallery-modal/src/lib/GalleryItemMenuItems.tsx)
- [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx](frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx)
- [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts](frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts)
- [frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts](frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts)
- [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx](frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx)
- [frontend/libs/components/modal/src/lib/modal.module.css](frontend/libs/components/modal/src/lib/modal.module.css)
- [frontend/libs/components/modal/src/lib/modal.tsx](frontend/libs/components/modal/src/lib/modal.tsx)
- [frontend/libs/components/pagescene/src/lib/Stage3D.tsx](frontend/libs/components/pagescene/src/lib/Stage3D.tsx)
- [frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx](frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/AspectRatioMenu/AspectRatioMenu.tsx](frontend/libs/components/pagescene/src/lib/comps/AspectRatioMenu/AspectRatioMenu.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/CameraStatusPill/CameraStatusPill.tsx](frontend/libs/components/pagescene/src/lib/comps/CameraStatusPill/CameraStatusPill.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/CompletionModal/CompletionModal.tsx](frontend/libs/components/pagescene/src/lib/comps/CompletionModal/CompletionModal.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Controls3D/Controls3D.tsx](frontend/libs/components/pagescene/src/lib/comps/Controls3D/Controls3D.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ControlsTopButtons.tsx](frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ControlsTopButtons.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/ExitCameraView/ExitCameraView.tsx](frontend/libs/components/pagescene/src/lib/comps/ExitCameraView/ExitCameraView.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/RecordControls/RecordControls.tsx](frontend/libs/components/pagescene/src/lib/comps/RecordControls/RecordControls.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/SceneModePill/SceneModePill.tsx](frontend/libs/components/pagescene/src/lib/comps/SceneModePill/SceneModePill.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineTrackRow.tsx](frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineTrackRow.tsx)

</details>



This leaf page documents the technical implementation of the core frontend UI modal and asset management primitives within the `artcraft-services` monorepo: the `@storyteller/ui-modal` primitive layer, `@storyteller/ui-gallery-modal` (featuring client-side caching, bidirectionally virtualized date groups, and folder/marquee organization), `galleryDnd` (cross-component drag-and-drop), and `@storyteller/ui-lightbox-modal` (media viewing, Embla carousels, audio playback, 3D asset inspection, and metadata tagging).

---

## 1. Modal Primitive, Registry & ESC Stacking

The base modal primitive is built on top of `@radix-ui/react-dialog` [frontend/libs/components/modal/src/lib/modal.tsx:2]() combined with `react-spring` [frontend/libs/components/modal/src/lib/modal.tsx:10]() for mount/unmount animations. To handle multi-modal stacks, nested dialogs, and robust keyboard navigation, it implements a global module-level registry and escape-key dispatcher [frontend/libs/components/modal/src/lib/modal.tsx:33-120]().

### Registry and Z-Index Stack
Each mounted modal registers itself into a global `modalRegistry` array containing its unique identifier, computed z-index, closure callback, and escape-handling preference [frontend/libs/components/modal/src/lib/modal.tsx:33-40](). 

```mermaid
graph TD
    User["User Presses Escape"] --> GlobalListener["Window Keydown Listener"]
    GlobalListener --> CheckSafe["Check OUTSIDE_SAFE_SELECTOR"]
    CheckSafe -- "Found Active Dropdown" --> Ignore["Ignore Modal Dismiss"]
    CheckSafe -- "Clear" --> TopModal["getTopEscapableModal()"]
    TopModal --> DispatchClose["Invoke top.onClose()"]

    subgraph "Code Entities"
    GlobalListener -.->|Dispatches| ModalFile["frontend/libs/components/modal/src/lib/modal.tsx:108"]
    TopModal -.->|Filters by zIndex| Registry["modalRegistry (modal.tsx:40)"]
    DispatchClose -.->|Executes| CloseCallback["ModalRegistryEntry.onClose()"]
    end
```
Sources: [frontend/libs/components/modal/src/lib/modal.tsx:33-120]()

### Stranded Body Lock Recovery
Because `react-spring` owns the leave animation rather than Radix's internal presence manager, rapid closing and opening sequences can occasionally interrupt the leave spring mid-flight, leaving behind an invisible `pointer-events: none` property on the `<body>` element [frontend/libs/components/modal/src/lib/modal.tsx:43-55](). 

The `releaseStrandedBodyLock` function enforces safety by deferring a verification check past the leave animation settling time (`LEAVE_ANIMATION_SETTLE_MS`), ensuring that if no registered modals or active Radix dialogs remain on screen, the body pointer events lock is forcibly cleaned up [frontend/libs/components/modal/src/lib/modal.tsx:59-81]().

Sources: [frontend/libs/components/modal/src/lib/modal.tsx:18-120]()

---

## 2. GalleryModal Caching & Virtualization

`GalleryModal` manages media browsing, filtering by media class, and asset organization [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:1-106]().

### Module-Level Gallery Cache
To ensure instant content rendering across modal open/close transitions, items are persisted in a module-level `Map` structure (`galleryCacheMap`) [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:97-108](). 

```typescript
interface GalleryCacheEntry {
  items: GalleryItem[];
  pageIndex: number;
  hasMore: boolean;
  timestamp: number;
  cursor?: string; // Keyset cursor for mesh/splat tabs
}
```
* `clearGalleryCache()` is invoked upon user logout to prevent leaking stale session assets into subsequent user sessions [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:111-114]().

### Bidirectional Virtualized Date Groups (`LazyDateGroup`)
To handle large asset collections smoothly, items are bucketed into date groups wrapped by `LazyDateGroup` [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:167-184](). 
* **Intersection Observer**: Monitors items entering or leaving an 800px root margin buffer relative to the scroll container [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:208-214]().
* **Placeholder Sizing**: Retains the last measured height reference (`measuredHeightRef`) to keep the vertical scrollbar stable during mount and unmount cycles [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:194-202]().

```mermaid
graph TD
    ScrollContainer["Scroll Container Viewport"] --> Observer["IntersectionObserver (800px margin)"]
    Observer --> StateCheck{Is Near Viewport?}
    StateCheck -- "Yes" --> MountGroup["Render Actual Grid Content"]
    StateCheck -- "No" --> UnmountGroup["Render Height-Preserving Placeholder"]
    MountGroup --> Measure["Measure Height via measuredHeightRef"]
    Measure --> UnmountGroup

    subgraph "Code Entities"
    Observer -.->|Defined in| LazyFile["frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:208"]
    MountGroup -.->|Component| GroupComp["LazyDateGroup (gallery-modal.tsx:184)"]
    end
```
Sources: [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:97-215]()

---

## 3. Drag-and-Drop System (`galleryDnd`)

The `galleryDnd` utility manages dragging items out of the gallery modal and dropping them onto canvas surfaces or folders [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:9-33]().

### Drag Lifecycle & Transparency
1. **Pointer Down**: Initiated via `onPointerDown()` requiring a left-click (`event.button === 0`) [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:118-123]().
2. **Threshold Check**: Dragging activates once the cursor moves past `dragThreshold = 5` pixels [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:35](). A floating count preview chip is created via `createDragPreview()` [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:40-67]().
3. **Modal Transparency**: As the pointer moves outside the bounding rectangle of the modal (`isOutsideModal()`), the modal becomes pointer-transparent (`galleryModalDraggingUnder.value = true`), allowing drops to pass through to underlying elements like full-screen 3D editors [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:143-209](). The `galleryDragHidesImmediately` signal [frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts:18]() can be set by host pages (e.g., `/edit-3d` [frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx:130-135]()) to hide the gallery immediately upon drag start, optimizing for canvas drops.
4. **Folder Drop Events**: `galleryDnd` dispatches a custom `FOLDER_DROP_EVENT` when an item is dropped onto a folder chip [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:320-321](). The target folder is identified geometrically using `folderIdAt()` [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:161-177]().
5. **Drop Feedback**: Successful drops trigger an expanding brand-colored ring animation (`spawnDropRipple()`) [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:86-114]().

Sources: [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:1-209](), [frontend/libs/components/gallery-modal/src/lib/galleryModalSignals.ts:1-28](), [frontend/apps/artcraft-webapp/src/pages/pagescene/pagescene.tsx:130-135]()

---

## 4. LightboxModal Media Viewer

The `LightboxModal` component provides full-screen inspection of images, videos, audio streams, and 3D assets [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:48-127]().

```mermaid
graph TD
    Lightbox["LightboxModal (lightbox-modal.tsx:99)"] --> MediaCheck{Determine mediaClass}
    MediaCheck -- "image" --> ImgView["Standard Responsive Image View"]
    MediaCheck -- "video" --> VidView["HTML5 Video / Animated Preview"]
    MediaCheck -- "audio" --> AudioView["WaveformAudioPlayer & HTMLAudioElement"]
    MediaCheck -- "dimensional/mesh/splat" --> Viewer3D["Viewer3D Engine Instance"]
    
    Lightbox --> MetaPanel["Prompt Metadata & TagsSection"]

    subgraph "Code Entities"
    Viewer3D -.->|Imported from| ViewerPkg["@storyteller/ui-viewer-3d (lightbox-modal.tsx:9)"]
    AudioView -.->|Imported from| AudioPkg["@storyteller/ui-audio-player (lightbox-modal.tsx:10)"]
    MetaPanel -.->|Imported from| TagPkg["TagsSection (lightbox-modal.tsx:46)"]
    end
```
Sources: [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:1-189]()

### Key Subsystems
* **Audio Playback**: Managed via an internal `Audio` element ref and toggled using `handleAudioToggle()`, supporting independent volume configuration [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:158-187]().
* **3D Asset Inspection**: Leverages `Viewer3D` for rendering `.glb`, `.gltf`, `.fbx`, `.spz`, `.obj`, and `.ply` assets [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:9](), determined via extension checks (`is3DModelUrl`) [frontend/libs/common/src/lib/utils/thumbnail-utils.ts:183-193]().
* **Tagging & Autocomplete**: Incorporates `TagsSection` [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:46]() for managing media tags.

Sources: [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:1-189](), [frontend/libs/common/src/lib/utils/thumbnail-utils.ts:1-193]()

---

