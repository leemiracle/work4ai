<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · extra page Labeling Editor (LSF) · fetched 2026-11-19 -->

# Labeling Editor (LSF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pre-commit-dev.yaml](.pre-commit-dev.yaml)
- [docs/source/includes/tags/audio.md](docs/source/includes/tags/audio.md)
- [docs/source/includes/tags/rating.md](docs/source/includes/tags/rating.md)
- [docs/source/includes/tags/video.md](docs/source/includes/tags/video.md)
- [label_studio/io_storages/README.md](label_studio/io_storages/README.md)
- [label_studio/io_storages/functions.py](label_studio/io_storages/functions.py)
- [label_studio/io_storages/proxy_api.py](label_studio/io_storages/proxy_api.py)
- [label_studio/io_storages/s3/tests/__init__.py](label_studio/io_storages/s3/tests/__init__.py)
- [label_studio/io_storages/s3/tests/test_resolve_s3_url.py](label_studio/io_storages/s3/tests/test_resolve_s3_url.py)
- [label_studio/io_storages/tests/test_proxy_api.py](label_studio/io_storages/tests/test_proxy_api.py)
- [web/apps/labelstudio/src/components/DraftGuard/DraftGuard.jsx](web/apps/labelstudio/src/components/DraftGuard/DraftGuard.jsx)
- [web/apps/labelstudio/src/utils/routeHelpers.jsx](web/apps/labelstudio/src/utils/routeHelpers.jsx)
- [web/bunfig.toml](web/bunfig.toml)
- [web/libs/core/src/hooks/useResolveUser.ts](web/libs/core/src/hooks/useResolveUser.ts)
- [web/libs/core/src/lib/hooks/usePersistentState.test.ts](web/libs/core/src/lib/hooks/usePersistentState.test.ts)
- [web/libs/core/src/lib/topbar/__tests__/review-accepted-state.test.ts](web/libs/core/src/lib/topbar/__tests__/review-accepted-state.test.ts)
- [web/libs/core/src/lib/topbar/index.ts](web/libs/core/src/lib/topbar/index.ts)
- [web/libs/core/src/lib/topbar/review-accepted-state.ts](web/libs/core/src/lib/topbar/review-accepted-state.ts)
- [web/libs/core/src/lib/utils/ImageCache.test.ts](web/libs/core/src/lib/utils/ImageCache.test.ts)
- [web/libs/core/src/lib/utils/ImageCache.ts](web/libs/core/src/lib/utils/ImageCache.ts)
- [web/libs/core/src/lib/utils/annotation-cache.ts](web/libs/core/src/lib/utils/annotation-cache.ts)
- [web/libs/datamanager/src/components/CellViews/SubmissionCell.jsx](web/libs/datamanager/src/components/CellViews/SubmissionCell.jsx)
- [web/libs/datamanager/src/components/Common/Tabs/TabsMenu.jsx](web/libs/datamanager/src/components/Common/Tabs/TabsMenu.jsx)
- [web/libs/datamanager/src/sdk/__tests__/lsf-sdk.test.js](web/libs/datamanager/src/sdk/__tests__/lsf-sdk.test.js)
- [web/libs/datamanager/src/sdk/comments-sdk.js](web/libs/datamanager/src/sdk/comments-sdk.js)
- [web/libs/datamanager/src/sdk/lsf-sdk.js](web/libs/datamanager/src/sdk/lsf-sdk.js)
- [web/libs/datamanager/src/sdk/special-errors.js](web/libs/datamanager/src/sdk/special-errors.js)
- [web/libs/editor/src/components/BottomBar/Controls.tsx](web/libs/editor/src/components/BottomBar/Controls.tsx)
- [web/libs/editor/src/components/BottomBar/__tests__/Controls.test.tsx](web/libs/editor/src/components/BottomBar/__tests__/Controls.test.tsx)
- [web/libs/editor/src/components/BottomBar/buttons.tsx](web/libs/editor/src/components/BottomBar/buttons.tsx)
- [web/libs/editor/src/components/Comments/Comment/CommentForm.tsx](web/libs/editor/src/components/Comments/Comment/CommentForm.tsx)
- [web/libs/editor/src/components/Comments/Comment/CommentFormButtons.tsx](web/libs/editor/src/components/Comments/Comment/CommentFormButtons.tsx)
- [web/libs/editor/src/components/Comments/Comment/CommentItem.tsx](web/libs/editor/src/components/Comments/Comment/CommentItem.tsx)
- [web/libs/editor/src/components/Comments/Comment/CommentsList.tsx](web/libs/editor/src/components/Comments/Comment/CommentsList.tsx)
- [web/libs/editor/src/components/Comments/Comment/LinkState.tsx](web/libs/editor/src/components/Comments/Comment/LinkState.tsx)
- [web/libs/editor/src/components/Comments/CommentFormBase.tsx](web/libs/editor/src/components/Comments/CommentFormBase.tsx)
- [web/libs/editor/src/components/Comments/Comments.tsx](web/libs/editor/src/components/Comments/Comments.tsx)
- [web/libs/editor/src/components/ImageView/ImageView.jsx](web/libs/editor/src/components/ImageView/ImageView.jsx)
- [web/libs/editor/src/components/KonvaVector/KonvaVector.tsx](web/libs/editor/src/components/KonvaVector/KonvaVector.tsx)
- [web/libs/editor/src/components/KonvaVector/__tests__/pointCreationManager.test.ts](web/libs/editor/src/components/KonvaVector/__tests__/pointCreationManager.test.ts)
- [web/libs/editor/src/components/KonvaVector/__tests__/resolveDrawingOriginPointId.test.ts](web/libs/editor/src/components/KonvaVector/__tests__/resolveDrawingOriginPointId.test.ts)
- [web/libs/editor/src/components/KonvaVector/components/GhostLine.tsx](web/libs/editor/src/components/KonvaVector/components/GhostLine.tsx)
- [web/libs/editor/src/components/KonvaVector/components/GhostPoint.tsx](web/libs/editor/src/components/KonvaVector/components/GhostPoint.tsx)
- [web/libs/editor/src/components/KonvaVector/components/ProxyNodes.tsx](web/libs/editor/src/components/KonvaVector/components/ProxyNodes.tsx)
- [web/libs/editor/src/components/KonvaVector/components/VectorPoints.tsx](web/libs/editor/src/components/KonvaVector/components/VectorPoints.tsx)
- [web/libs/editor/src/components/KonvaVector/components/VectorShape.tsx](web/libs/editor/src/components/KonvaVector/components/VectorShape.tsx)
- [web/libs/editor/src/components/KonvaVector/components/VectorTransformer.tsx](web/libs/editor/src/components/KonvaVector/components/VectorTransformer.tsx)
- [web/libs/editor/src/components/KonvaVector/components/index.ts](web/libs/editor/src/components/KonvaVector/components/index.ts)
- [web/libs/editor/src/components/KonvaVector/constants.ts](web/libs/editor/src/components/KonvaVector/constants.ts)
- [web/libs/editor/src/components/KonvaVector/eventHandlers/__tests__/drawing.test.ts](web/libs/editor/src/components/KonvaVector/eventHandlers/__tests__/drawing.test.ts)
- [web/libs/editor/src/components/KonvaVector/eventHandlers/__tests__/pointSelection.test.ts](web/libs/editor/src/components/KonvaVector/eventHandlers/__tests__/pointSelection.test.ts)
- [web/libs/editor/src/components/KonvaVector/eventHandlers/drawing.ts](web/libs/editor/src/components/KonvaVector/eventHandlers/drawing.ts)
- [web/libs/editor/src/components/KonvaVector/eventHandlers/mouseHandlers.ts](web/libs/editor/src/components/KonvaVector/eventHandlers/mouseHandlers.ts)
- [web/libs/editor/src/components/KonvaVector/eventHandlers/pointSelection.ts](web/libs/editor/src/components/KonvaVector/eventHandlers/pointSelection.ts)
- [web/libs/editor/src/components/KonvaVector/eventHandlers/types.ts](web/libs/editor/src/components/KonvaVector/eventHandlers/types.ts)
- [web/libs/editor/src/components/KonvaVector/pointCreationManager.ts](web/libs/editor/src/components/KonvaVector/pointCreationManager.ts)
- [web/libs/editor/src/components/KonvaVector/types.ts](web/libs/editor/src/components/KonvaVector/types.ts)
- [web/libs/editor/src/components/KonvaVector/utils/transformUtils.ts](web/libs/editor/src/components/KonvaVector/utils/transformUtils.ts)
- [web/libs/editor/src/components/NewTaxonomy/NewTaxonomy.tsx](web/libs/editor/src/components/NewTaxonomy/NewTaxonomy.tsx)
- [web/libs/editor/src/components/Node/Node.tsx](web/libs/editor/src/components/Node/Node.tsx)
- [web/libs/editor/src/components/SidePanels/DetailsPanel/RegionDetails.tsx](web/libs/editor/src/components/SidePanels/DetailsPanel/RegionDetails.tsx)
- [web/libs/editor/src/components/SidePanels/DetailsPanel/RegionEditor.tsx](web/libs/editor/src/components/SidePanels/DetailsPanel/RegionEditor.tsx)
- [web/libs/editor/src/components/SidePanels/DetailsPanel/RegionItem.tsx](web/libs/editor/src/components/SidePanels/DetailsPanel/RegionItem.tsx)
- [web/libs/editor/src/components/SidePanels/OutlinerPanel/OutlinerTree.tsx](web/libs/editor/src/components/SidePanels/OutlinerPanel/OutlinerTree.tsx)
- [web/libs/editor/src/components/SidePanels/OutlinerPanel/RegionLabel.tsx](web/libs/editor/src/components/SidePanels/OutlinerPanel/RegionLabel.tsx)
- [web/libs/editor/src/components/SidePanels/OutlinerPanel/TreeView.prefix.css](web/libs/editor/src/components/SidePanels/OutlinerPanel/TreeView.prefix.css)
- [web/libs/editor/src/components/SidePanels/OutlinerPanel/__tests__/OutlinerTree.test.tsx](web/libs/editor/src/components/SidePanels/OutlinerPanel/__tests__/OutlinerTree.test.tsx)
- [web/libs/editor/src/components/SidePanels/TabPanels/SideTabsPanels.tsx](web/libs/editor/src/components/SidePanels/TabPanels/SideTabsPanels.tsx)
- [web/libs/editor/src/components/SidePanels/TabPanels/__tests__/utils.test.tsx](web/libs/editor/src/components/SidePanels/TabPanels/__tests__/utils.test.tsx)
- [web/libs/editor/src/components/SidePanels/TabPanels/types.ts](web/libs/editor/src/components/SidePanels/TabPanels/types.ts)
- [web/libs/editor/src/components/SidePanels/TabPanels/utils.ts](web/libs/editor/src/components/SidePanels/TabPanels/utils.ts)
- [web/libs/editor/src/components/TaskSummary/Aggregation.tsx](web/libs/editor/src/components/TaskSummary/Aggregation.tsx)
- [web/libs/editor/src/components/TaskSummary/DataSummary.tsx](web/libs/editor/src/components/TaskSummary/DataSummary.tsx)
- [web/libs/editor/src/components/TaskSummary/LabelingSummary.tsx](web/libs/editor/src/components/TaskSummary/LabelingSummary.tsx)
- [web/libs/editor/src/components/TaskSummary/TaskSummary.tsx](web/libs/editor/src/components/TaskSummary/TaskSummary.tsx)
- [web/libs/editor/src/components/TaskSummary/__tests__/TaskSummary.test.tsx](web/libs/editor/src/components/TaskSummary/__tests__/TaskSummary.test.tsx)
- [web/libs/editor/src/components/TaskSummary/labelings.tsx](web/libs/editor/src/components/TaskSummary/labelings.tsx)
- [web/libs/editor/src/components/TaskSummary/utils.ts](web/libs/editor/src/components/TaskSummary/utils.ts)
- [web/libs/editor/src/components/TimeDurationControl/TimeBox.tsx](web/libs/editor/src/components/TimeDurationControl/TimeBox.tsx)
- [web/libs/editor/src/components/TimeDurationControl/TimeDurationControl.tsx](web/libs/editor/src/components/TimeDurationControl/TimeDurationControl.tsx)
- [web/libs/editor/src/components/Timeline/Controls.tsx](web/libs/editor/src/components/Timeline/Controls.tsx)
- [web/libs/editor/src/components/Timeline/Controls/VideoConfigControl.tsx](web/libs/editor/src/components/Timeline/Controls/VideoConfigControl.tsx)
- [web/libs/editor/src/components/Timeline/Seeker.prefix.css](web/libs/editor/src/components/Timeline/Seeker.prefix.css)
- [web/libs/editor/src/components/Timeline/Seeker.tsx](web/libs/editor/src/components/Timeline/Seeker.tsx)
- [web/libs/editor/src/components/Timeline/Timeline.tsx](web/libs/editor/src/components/Timeline/Timeline.tsx)
- [web/libs/editor/src/components/Timeline/Types.ts](web/libs/editor/src/components/Timeline/Types.ts)
- [web/libs/editor/src/components/Timeline/__tests__/Controls.test.tsx](web/libs/editor/src/components/Timeline/__tests__/Controls.test.tsx)
- [web/libs/editor/src/components/VideoCanvas/VideoCanvas.tsx](web/libs/editor/src/components/VideoCanvas/VideoCanvas.tsx)
- [web/libs/editor/src/components/VideoCanvas/VirtualVideo.tsx](web/libs/editor/src/components/VideoCanvas/VirtualVideo.tsx)
- [web/libs/editor/src/components/VideoCanvas/__tests__/VideoCanvas.test.tsx](web/libs/editor/src/components/VideoCanvas/__tests__/VideoCanvas.test.tsx)
- [web/libs/editor/src/core/Constants.ts](web/libs/editor/src/core/Constants.ts)
- [web/libs/editor/src/core/TimeTraveller.js](web/libs/editor/src/core/TimeTraveller.js)
- [web/libs/editor/src/core/__tests__/TimeTraveller.test.js](web/libs/editor/src/core/__tests__/TimeTraveller.test.js)
- [web/libs/editor/src/hooks/index.ts](web/libs/editor/src/hooks/index.ts)
- [web/libs/editor/src/hooks/useAnnotationQuery.ts](web/libs/editor/src/hooks/useAnnotationQuery.ts)
- [web/libs/editor/src/lib/AudioUltra/Media/AudioDecoderPool.ts](web/libs/editor/src/lib/AudioUltra/Media/AudioDecoderPool.ts)
- [web/libs/editor/src/lib/AudioUltra/Media/BaseAudioDecoder.ts](web/libs/editor/src/lib/AudioUltra/Media/BaseAudioDecoder.ts)
- [web/libs/editor/src/lib/AudioUltra/Media/MediaLoader.ts](web/libs/editor/src/lib/AudioUltra/Media/MediaLoader.ts)
- [web/libs/editor/src/lib/AudioUltra/Regions/Regions.ts](web/libs/editor/src/lib/AudioUltra/Regions/Regions.ts)
- [web/libs/editor/src/lib/AudioUltra/Regions/Segment.ts](web/libs/editor/src/lib/AudioUltra/Regions/Segment.ts)
- [web/libs/editor/src/lib/AudioUltra/Visual/Layer.ts](web/libs/editor/src/lib/AudioUltra/Visual/Layer.ts)
- [web/libs/editor/src/lib/AudioUltra/Visual/Renderer/WaveformRenderer.ts](web/libs/editor/src/lib/AudioUltra/Visual/Renderer/WaveformRenderer.ts)
- [web/libs/editor/src/lib/AudioUltra/Visual/Visualizer.ts](web/libs/editor/src/lib/AudioUltra/Visual/Visualizer.ts)
- [web/libs/editor/src/lib/AudioUltra/Waveform.ts](web/libs/editor/src/lib/AudioUltra/Waveform.ts)
- [web/libs/editor/src/lib/AudioUltra/react/index.ts](web/libs/editor/src/lib/AudioUltra/react/index.ts)
- [web/libs/editor/src/mixins/Regions.js](web/libs/editor/src/mixins/Regions.js)
- [web/libs/editor/src/regions/AliveRegion.tsx](web/libs/editor/src/regions/AliveRegion.tsx)
- [web/libs/editor/src/regions/Area.js](web/libs/editor/src/regions/Area.js)
- [web/libs/editor/src/regions/BrushRegion.jsx](web/libs/editor/src/regions/BrushRegion.jsx)
- [web/libs/editor/src/regions/Result.js](web/libs/editor/src/regions/Result.js)
- [web/libs/editor/src/regions/VectorRegion.jsx](web/libs/editor/src/regions/VectorRegion.jsx)
- [web/libs/editor/src/regions/__tests__/BrushRegion.test.js](web/libs/editor/src/regions/__tests__/BrushRegion.test.js)
- [web/libs/editor/src/regions/__tests__/BrushRegion.test.jsx](web/libs/editor/src/regions/__tests__/BrushRegion.test.jsx)
- [web/libs/editor/src/regions/__tests__/PolygonRegion.test.jsx](web/libs/editor/src/regions/__tests__/PolygonRegion.test.jsx)
- [web/libs/editor/src/regions/index.js](web/libs/editor/src/regions/index.js)
- [web/libs/editor/src/stores/Annotation/Annotation.js](web/libs/editor/src/stores/Annotation/Annotation.js)
- [web/libs/editor/src/stores/Annotation/__tests__/Annotation.test.js](web/libs/editor/src/stores/Annotation/__tests__/Annotation.test.js)
- [web/libs/editor/src/stores/AppStore.js](web/libs/editor/src/stores/AppStore.js)
- [web/libs/editor/src/stores/Comment/Comment.js](web/libs/editor/src/stores/Comment/Comment.js)
- [web/libs/editor/src/stores/Comment/CommentStore.js](web/libs/editor/src/stores/Comment/CommentStore.js)
- [web/libs/editor/src/stores/Comment/__tests__/CommentStore.test.ts](web/libs/editor/src/stores/Comment/__tests__/CommentStore.test.ts)
- [web/libs/editor/src/stores/CustomButton.ts](web/libs/editor/src/stores/CustomButton.ts)
- [web/libs/editor/src/stores/__tests__/AppStore.test.js](web/libs/editor/src/stores/__tests__/AppStore.test.js)
- [web/libs/editor/src/stores/types.d.ts](web/libs/editor/src/stores/types.d.ts)
- [web/libs/editor/src/tags/Custom.jsx](web/libs/editor/src/tags/Custom.jsx)
- [web/libs/editor/src/tags/control/Label.jsx](web/libs/editor/src/tags/control/Label.jsx)
- [web/libs/editor/src/tags/control/Rating.jsx](web/libs/editor/src/tags/control/Rating.jsx)
- [web/libs/editor/src/tags/control/TextArea/TextArea.jsx](web/libs/editor/src/tags/control/TextArea/TextArea.jsx)
- [web/libs/editor/src/tags/control/__tests__/TextArea.draft.test.jsx](web/libs/editor/src/tags/control/__tests__/TextArea.draft.test.jsx)
- [web/libs/editor/src/tags/control/index.js](web/libs/editor/src/tags/control/index.js)
- [web/libs/editor/src/tags/object/Audio/model.js](web/libs/editor/src/tags/object/Audio/model.js)
- [web/libs/editor/src/tags/object/Image/Image.js](web/libs/editor/src/tags/object/Image/Image.js)
- [web/libs/editor/src/tags/object/Image/__tests__/Image.test.js](web/libs/editor/src/tags/object/Image/__tests__/Image.test.js)
- [web/libs/editor/src/tags/object/Paragraphs/HtxParagraphs.jsx](web/libs/editor/src/tags/object/Paragraphs/HtxParagraphs.jsx)
- [web/libs/editor/src/tags/object/Video/HtxVideo.jsx](web/libs/editor/src/tags/object/Video/HtxVideo.jsx)
- [web/libs/editor/src/tags/object/Video/Video.js](web/libs/editor/src/tags/object/Video/Video.js)
- [web/libs/editor/src/tags/object/Video/VideoRegions.jsx](web/libs/editor/src/tags/object/Video/VideoRegions.jsx)
- [web/libs/editor/src/tags/object/Video/__tests__/HtxVideo.test.jsx](web/libs/editor/src/tags/object/Video/__tests__/HtxVideo.test.jsx)
- [web/libs/editor/src/tags/object/Video/__tests__/VideoRegions.test.jsx](web/libs/editor/src/tags/object/Video/__tests__/VideoRegions.test.jsx)
- [web/libs/editor/src/tags/visual/View.jsx](web/libs/editor/src/tags/visual/View.jsx)
- [web/libs/editor/src/tools/Brush.jsx](web/libs/editor/src/tools/Brush.jsx)
- [web/libs/editor/src/tools/Erase.jsx](web/libs/editor/src/tools/Erase.jsx)
- [web/libs/editor/src/tools/KeyPoint.js](web/libs/editor/src/tools/KeyPoint.js)
- [web/libs/editor/src/tools/Vector.js](web/libs/editor/src/tools/Vector.js)
- [web/libs/editor/src/tools/__tests__/Brush.test.js](web/libs/editor/src/tools/__tests__/Brush.test.js)
- [web/libs/editor/src/tools/__tests__/Erase.test.jsx](web/libs/editor/src/tools/__tests__/Erase.test.jsx)
- [web/libs/editor/src/tools/index.js](web/libs/editor/src/tools/index.js)
- [web/libs/editor/src/utils/__tests__/html.test.ts](web/libs/editor/src/utils/__tests__/html.test.ts)
- [web/libs/editor/src/utils/__tests__/utilities.test.js](web/libs/editor/src/utils/__tests__/utilities.test.js)
- [web/libs/editor/src/utils/html.js](web/libs/editor/src/utils/html.js)
- [web/libs/editor/tests/integration/data/control_tags/textarea.ts](web/libs/editor/tests/integration/data/control_tags/textarea.ts)
- [web/libs/editor/tests/integration/data/image_segmentation/stage_interactions.ts](web/libs/editor/tests/integration/data/image_segmentation/stage_interactions.ts)
- [web/libs/editor/tests/integration/data/view_all/readonly.ts](web/libs/editor/tests/integration/data/view_all/readonly.ts)
- [web/libs/editor/tests/integration/e2e/audio/audio_regions.cy.ts](web/libs/editor/tests/integration/e2e/audio/audio_regions.cy.ts)
- [web/libs/editor/tests/integration/e2e/control_tags/textarea.cy.ts](web/libs/editor/tests/integration/e2e/control_tags/textarea.cy.ts)
- [web/libs/editor/tests/integration/e2e/image_segmentation/stage_interactions.cy.ts](web/libs/editor/tests/integration/e2e/image_segmentation/stage_interactions.cy.ts)
- [web/libs/editor/tests/integration/e2e/sync/audio_video_paragraphs.cy.ts](web/libs/editor/tests/integration/e2e/sync/audio_video_paragraphs.cy.ts)
- [web/libs/editor/tests/integration/e2e/utils/constants.ts](web/libs/editor/tests/integration/e2e/utils/constants.ts)
- [web/libs/editor/tests/integration/e2e/view_all/readonly.cy.ts](web/libs/editor/tests/integration/e2e/view_all/readonly.cy.ts)
- [web/libs/frontend-test/src/helpers/LSF/AudioView.ts](web/libs/frontend-test/src/helpers/LSF/AudioView.ts)
- [web/libs/frontend-test/src/helpers/LSF/Hotkeys.ts](web/libs/frontend-test/src/helpers/LSF/Hotkeys.ts)
- [web/libs/frontend-test/src/helpers/LSF/ImageView.ts](web/libs/frontend-test/src/helpers/LSF/ImageView.ts)
- [web/libs/frontend-test/src/helpers/LSF/VideoView.ts](web/libs/frontend-test/src/helpers/LSF/VideoView.ts)
- [web/libs/ui/src/assets/icons/checklist.svg](web/libs/ui/src/assets/icons/checklist.svg)
- [web/libs/ui/src/lib/label/label.tsx](web/libs/ui/src/lib/label/label.tsx)

</details>



This page provides a deep technical exploration of the Label Studio Frontend (LSF) labeling editor, focusing on the core MobX-State-Tree (MST) models, the implementation of various object and control tags like Image, Video, Audio, RichText, TextArea, Taxonomy, and TimeSeries, as well as the key UI components including regions and drawing tools, side panels and outliner, timeline, comments, and the task summary. It explains the underlying data flow, key classes and functions, and interaction patterns that define the behavior of the labeling editor.

---

## 1. Overview of Labeling Editor Architecture

Label Studio Frontend (LSF) is a React-based monorepo with robust state management powered by MobX-State-Tree (MST). At the core of the labeling editor lies the `AppStore` model, orchestrating data for tasks, projects, annotations, predictions, comments, users, settings, and UI states.

LSF supports a diverse set of media types and annotation modalities via a rich set of object and control tags such as `ImageModel`, `VideoModel`, `AudioModel`, `RichTextModel`, `TextAreaModel`, and others. Each tag encapsulates specific MST models and React components aligned with rendering and interaction needs.

Annotations are represented as regions within these objects, implemented as specialized MST region models like `PolygonRegionModel`, `RectRegionModel`, `VectorRegionModel`, and `BrushRegionModel`. These regions underpin the drawing tools for annotation.

The editor UI is composed of panels: a main annotation canvas (e.g., through `ImageView`), side panels like the `OutlinerPanel` for hierarchical region management, a timeline for temporal media, and overlays for comments. A bottom bar provides control buttons for primary annotation actions (submit, skip, accept, reject), with extensibility via custom buttons.

---

## 2. Core MobX-State-Tree Model: AppStore

The `AppStore` MST model is the central state container of the labeling editor, coordinating numerous sub-stores and flags.

### Key Properties:

- `config`: Holds the labeling configuration as XML defining UI and annotation format.
- `task`: The current annotation task data, including data payload.
- `project`: The active project metadata.
- `annotationStore`: Manages the collection of annotations, predictions, and their states.
- `commentStore`: Controls comment threads for annotations.
- `user`: Reference to the current annotator user.
- `settings`: Global application and UI settings.
- `interfaces`: Array of active UI interface modules (menus, bars, tabs).
- Flags capturing UI/loading states like `isLoading`, `isSubmitting`, `overlapReached`.
- `customButtons`: A map supporting extensible UI buttons configurable via project or user settings.
- History tracking for task/annotation navigation.

### Behavior:

- Preprocesses snapshots to normalize user references (`user` field) and legacy custom button formats for backward compatibility.
- Tracks automations and suggestion flags from `localStorage`.
- Emits events and manages hotkey mappings.
- Manages enabling/disabling of annotation features based on project config and feature flags [web/libs/editor/src/stores/AppStore.js:29-217]()

The `AppStore` instance is provided via React context to component trees, enabling reactive UI updates and unified state management.

---

## 3. Object and Control Tags

LSF supports multiple object and control tags representing the data input sources and annotation UI elements.

### 3.1 Image Object Tag

The `ImageModel` represents the `Image` object tag, responsible for rendering images and managing associated spatial annotations.

- Coordinates for regions are stored as relative percentages (0-100) to ensure scalability and portability.
- Supports interactive features including zoom, rotation, brightness/contrast controls, grid overlays.
- Coordinates conversion between image pixels and relative coordinates handled internally.
- Annotation regions (e.g., rectangles, polygons) reference the `ImageModel` for context.
- Provides React components rendering the image canvas and managing user interaction [web/libs/editor/src/tags/object/Image/Image.js:1-127]()

### 3.2 Video Object Tag

The `VideoModel` handles video playback and temporal annotations.

- Manages video frame rate, length, and current frame tracking.
- Timeline controls allow scrubbing, looped playback regions, and playback speed adjustment.
- Supports specialized region types (e.g., `VideoVectorRegion`) synchronized to video frames.
- Integrates with React components rendering a video canvas and timeline UI with interactive overlays.
- Uses refs to control video playback and manage annotated regions across frames [web/libs/editor/src/tags/object/Video/Video.js:1-151](), [web/libs/editor/src/tags/object/Video/HtxVideo.jsx:1-207]()

### 3.3 Audio Object Tag

- Although less detailed in provided excerpts, audio tags follow a similar MST + React pattern, managing audio playback and aligned region annotations for transcription and time-based labeling tasks.

### 3.4 RichText and TextArea Control Tags

- `TextAreaModel` provides a control tag for free-text inputs, used for transcription, captioning, or paraphrasing.
- Supports an array of per-region inputs, management of submission counts, editable states, and UI modes (per-region or tag-wide inputs).
- Conditional showing of add/submit buttons depending on row count and submission context.
- Implements validation and integration into task annotation flows [web/libs/editor/src/tags/control/TextArea/TextArea.jsx:1-155]()

### 3.5 Taxonomy and TimeSeries Tags

- Specialized tag models enabling classification hierarchies and sequential time-series annotations. Details are omitted in the shown slices but follow similar patterns.

---

## 4. Regions and Drawing Tools

Annotation regions represent labeled areas or segments over objects such as images and videos. They define drawing and editing behavior.

### 4.1 VectorRegion Model and KonvaVector Integration

- `VectorRegion` is an MST model storing vertices of polygonal or polyline shapes in relative coordinates.
- Implements methods for converting coordinates between Label Studio's relative % format and the pixel-based coordinates used by the `KonvaVector` React component.
- Supports properties like `closable`, `minPoints`, `maxPoints`, and transformation modes (`transformMode` for whole-shape transform vs individual point editing).
- Includes computed views to indicate region status like `incomplete` and `finished`.
- Manages interactive state properties (e.g., selected points, drawing mode) [web/libs/editor/src/regions/VectorRegion.jsx:1-189]()

- `KonvaVector` is an advanced vector graphics React component supporting:
  - Drawing/editing of polylines and polygons.
  - Dual point formats: simple `[x,y]` arrays or detailed bezier point objects.
  - Bezier curve creation and editing with control handles.
  - Interactive features: point add, delete, multi-select, path closing/opening.
  - Keyboard shortcuts and drag operations.
  - Export and import of vector shapes in multiple formats.
  - Support for point styling and path-breaking UX [web/libs/editor/src/components/KonvaVector/KonvaVector.tsx:1-173]()

### 4.2 Other Region Types

- Additional region types provide specialized annotation modalities:
  - `BrushRegion` handles pixel-level brush strokes.
  - `EllipseRegion` for ellipse shapes.
  - `PolygonRegion` for polygons.
  - `RectRegion` for rectangular bounding boxes.

These region models offer respective drawing, hit-testing, serialization, and editing logic optimized for each shape type.

---

## 5. Side Panels and Outliner

### 5.1 OutlinerPanel and OutlinerTree

- Provides a hierarchical tree view of annotation regions for user navigation.
- Utilizes `rc-tree` React component with custom renderers for node labels, icons, and interaction buttons.
- Allows region visibility toggling, locking/unlocking, and metadata icon rendering.
- Supports grouping modes (e.g., by label), manual drag-and-drop sorting (when enabled) and collapse/expand state persistence in local storage.
- Integrates labeling telemetry to track user interaction with regions.
- Optimized rendering with virtualization for handling large annotation sets [web/libs/editor/src/components/SidePanels/OutlinerPanel/OutlinerTree.tsx:1-215]()

---

## 6. Timeline and Comments

### 6.1 Timeline Component

- Designed to support media timeline navigation for video/audio annotation.
- Manages current playback position, looping regions, and frame control.
- Provides UI for scrubbing, playback speed changes, and temporal annotations.
- Coordinates with video/audio tag models to sync annotations with media playback frames.

### 6.2 Comments Overlay

- Comments are encapsulated in a dedicated `CommentStore` MST model managing lists of comments per annotation.
- The UI overlays form interactable comment threads anchored to annotation regions.
- Supports task-wide toggling of comments section visibility.
- Enforces comment validation and policy compliance (e.g., requiring comments before rejecting/skipping tasks).
- User events related to comments are tracked for analytics and telemetry [web/libs/editor/src/stores/Comment/CommentStore.js](), [web/libs/editor/src/components/Comments/Comments.tsx]()

---

## 7. Task Summary and Bottom Bar Controls

### 7.1 Bottom Bar Controls

- Hosts primary annotation action buttons such as submit, accept, reject, skip, update.
- Buttons enable or disable dynamically based on annotation state, task permissions, submission progress, and active feature flags like reviewer flow.
- Reject button may reveal dropdown with reject reasons.
- Handles validating comment presence for reject/skip per project policy.
- Supports hotkeys for fast annotation actions.
- Custom buttons extend the control panel for project-specific actions or integrations [web/libs/editor/src/components/BottomBar/Controls.tsx:1-163]()

---

## 8. Data Flow and Interaction Summary

LSF editor’s layered data flow ensures smooth annotation and reactive updates:

- On task load, `AppStore` initializes current `task`, `project`, and loads annotations and predictions.
- React components instantiate object tags (e.g., Image, Video) rendering annotation canvases.
- User drawing interacts with region models (e.g., `VectorRegion`) and tools, which update annotation states.
- Region models serialize to relative coordinates; control tags reflect and modify state.
- MST's observable tree propagates changes, triggering UI rerenders.
- Comment interactions update `CommentStore` state, with validation on action triggers.
- Bottom bar controls utilize MST state for enabling submission and reviewing annotations.
- Side panels like the Outliner display a curated hierarchical view of active regions.
- Telemetry collects interaction data for auditing and analytics.

---

## 9. Mermaid Diagrams

### 9.1 LSF Data Model and UI Component Associations

```mermaid
graph TD
  AppStore["AppStore (MST)"]
  AnnotationStore["AnnotationStore"]
  CommentStore["CommentStore"]
  SettingsStore["SettingsStore"]
  UserStore["UserExtended"]
  TaskStore["TaskStore"]
  ProjectStore["ProjectStore"]

  ImageModel["ImageModel (Object Tag)"]
  VideoModel["VideoModel (Object Tag)"]
  TextAreaModel["TextAreaModel (Control Tag)"]

  VectorRegionModel["VectorRegionModel (Region)"]
  KonvaVectorComponent["KonvaVector (React Component)"]

  BottomBarControls["BottomBar Controls"]
  OutlinerTreeComponent["OutlinerTree"]
  TimelineComponent["Timeline"]
  CommentsOverlay["Comments Overlay"]

  %% Relationships
  AppStore --> TaskStore
  AppStore --> ProjectStore
  AppStore --> AnnotationStore
  AppStore --> CommentStore
  AppStore --> SettingsStore
  AppStore --> UserStore

  AnnotationStore --> VectorRegionModel
  VectorRegionModel <--> KonvaVectorComponent

  ProjectStore --> ImageModel
  ProjectStore --> VideoModel
  ProjectStore --> TextAreaModel

  KonvaVectorComponent -->|user interaction| VectorRegionModel
  VectorRegionModel -->|serialization| AnnotationStore

  AnnotationStore --> BottomBarControls
  AnnotationStore --> OutlinerTreeComponent
  AnnotationStore --> TimelineComponent
  AnnotationStore --> CommentsOverlay

  CommentStore --> CommentsOverlay
  BottomBarControls --> AppStore
```

### 9.2 User Interaction Flow: Drawing a Polygon Region

```mermaid
sequenceDiagram
  participant User as Annotator
  participant UI as KonvaVector Component
  participant Region as VectorRegion Model
  participant Store as AnnotationStore (MST)

  User->>UI: Click to add points
  UI->>Region: Update vertices in pixel coords
  Region->>Region: Convert vertices to relative coords
  Region->>Store: Update annotation state
  Store->>UI: Trigger rerender with updated region
  UI->>User: Show updated polygon shape
```

---

# Summary

The Labeling Editor (LSF) is a complex, extensible React and MobX-State-Tree powered system designed to support multifaceted annotation workflows. It orchestrates multiple object/control tag types, diverse region drawing tools with advanced vector editing through KonvaVector, and comprehensive UI panels for managing tasks, annotations, comments, and timeline interactions.

Its core MST models, like `AppStore`, `AnnotationStore`, and specific tag models like `ImageModel` and `VideoModel`, maintain the state and business logic, while React components visualize and handle user interaction events.

This architecture supports robust annotation processes for image, video, audio, text, and time-series data, enabling customizable, interactive, and collaborative data labeling at scale.

---

## Sources

- [web/libs/editor/src/stores/AppStore.js:1-221]()
- [web/libs/editor/src/regions/VectorRegion.jsx:1-189]()
- [web/libs/editor/src/components/KonvaVector/KonvaVector.tsx:1-173]()
- [web/libs/editor/src/tags/object/Image/Image.js:1-127]()
- [web/libs/editor/src/tags/object/Video/Video.js:1-151]()
- [web/libs/editor/src/tags/object/Video/HtxVideo.jsx:1-207]()
- [web/libs/editor/src/tags/control/TextArea/TextArea.jsx:1-155]()
- [web/libs/editor/src/components/SidePanels/OutlinerPanel/OutlinerTree.tsx:1-215]()
- [web/libs/editor/src/components/BottomBar/Controls.tsx:1-163]()

---

