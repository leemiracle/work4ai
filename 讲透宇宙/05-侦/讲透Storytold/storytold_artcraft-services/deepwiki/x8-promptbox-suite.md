<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · extra page PromptBox Suite · fetched 2026-11-16 -->

# PromptBox Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-webapp/src/components/prompt-box/CharactersModal.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/CharactersModal.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/ImagePromptRow.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/ImagePromptRow.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/index.ts](frontend/apps/artcraft-webapp/src/components/prompt-box/index.ts)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/MobilePromptForm.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/MobilePromptForm.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/SettingsDrawer.tsx](frontend/apps/artcraft-webapp/src/components/prompt-box/mobile/SettingsDrawer.tsx)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/types.ts](frontend/apps/artcraft-webapp/src/components/prompt-box/types.ts)
- [frontend/apps/artcraft-webapp/src/components/prompt-box/upload-media.ts](frontend/apps/artcraft-webapp/src/components/prompt-box/upload-media.ts)
- [frontend/apps/artcraft-webapp/src/components/ui/sheet.tsx](frontend/apps/artcraft-webapp/src/components/ui/sheet.tsx)
- [frontend/apps/artcraft-webapp/src/components/ui/sidebar.tsx](frontend/apps/artcraft-webapp/src/components/ui/sidebar.tsx)
- [frontend/libs/api/src/lib/CharactersApi.ts](frontend/libs/api/src/lib/CharactersApi.ts)
- [frontend/libs/api/src/lib/models/Character.ts](frontend/libs/api/src/lib/models/Character.ts)
- [frontend/libs/components/button/src/lib/ToggleButton.tsx](frontend/libs/components/button/src/lib/ToggleButton.tsx)
- [frontend/libs/components/button/src/lib/button.tsx](frontend/libs/components/button/src/lib/button.tsx)
- [frontend/libs/components/input/src/lib/input.tsx](frontend/libs/components/input/src/lib/input.tsx)
- [frontend/libs/components/label/src/lib/label.tsx](frontend/libs/components/label/src/lib/label.tsx)
- [frontend/libs/components/model-selector/src/index.ts](frontend/libs/components/model-selector/src/index.ts)
- [frontend/libs/components/model-selector/src/lib/classy-model-selector-store.ts](frontend/libs/components/model-selector/src/lib/classy-model-selector-store.ts)
- [frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx](frontend/libs/components/model-selector/src/lib/classy-model-selector.tsx)
- [frontend/libs/components/model-selector/src/lib/defaultModelForPage.ts](frontend/libs/components/model-selector/src/lib/defaultModelForPage.ts)
- [frontend/libs/components/model-selector/src/lib/model-pages.ts](frontend/libs/components/model-selector/src/lib/model-pages.ts)
- [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx](frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx)
- [frontend/libs/components/popover/src/lib/popover.tsx](frontend/libs/components/popover/src/lib/popover.tsx)
- [frontend/libs/components/promptbox/src/lib/CharactersModal.tsx](frontend/libs/components/promptbox/src/lib/CharactersModal.tsx)
- [frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx](frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx)
- [frontend/libs/components/promptbox/src/lib/MentionChipMenu.tsx](frontend/libs/components/promptbox/src/lib/MentionChipMenu.tsx)
- [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx](frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx](frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx](frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/DeckCard.tsx](frontend/libs/components/promptbox/src/lib/deck/DeckCard.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx](frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx](frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx)
- [frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts](frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts)
- [frontend/libs/components/promptbox/src/lib/promptStore.ts](frontend/libs/components/promptbox/src/lib/promptStore.ts)
- [frontend/libs/components/select/src/lib/select.tsx](frontend/libs/components/select/src/lib/select.tsx)
- [frontend/libs/components/tooltip/src/lib/tooltip.tsx](frontend/libs/components/tooltip/src/lib/tooltip.tsx)
- [frontend/libs/model-list/src/index.ts](frontend/libs/model-list/src/index.ts)
- [frontend/libs/model-list/src/lib/classes/ImageModel.ts](frontend/libs/model-list/src/lib/classes/ImageModel.ts)
- [frontend/libs/model-list/src/lib/classes/Model.ts](frontend/libs/model-list/src/lib/classes/Model.ts)
- [frontend/libs/model-list/src/lib/classes/Object3DModel.ts](frontend/libs/model-list/src/lib/classes/Object3DModel.ts)
- [frontend/libs/model-list/src/lib/classes/VideoModel.ts](frontend/libs/model-list/src/lib/classes/VideoModel.ts)
- [frontend/libs/model-list/src/lib/legacy/ModelConfig.ts](frontend/libs/model-list/src/lib/legacy/ModelConfig.ts)
- [frontend/libs/model-list/src/lib/lists/AllModels.ts](frontend/libs/model-list/src/lib/lists/AllModels.ts)
- [frontend/libs/model-list/src/lib/lists/ImageModels.ts](frontend/libs/model-list/src/lib/lists/ImageModels.ts)
- [frontend/libs/model-list/src/lib/lists/Object3DModels.ts](frontend/libs/model-list/src/lib/lists/Object3DModels.ts)
- [frontend/libs/model-list/src/lib/lists/VideoModels.ts](frontend/libs/model-list/src/lib/lists/VideoModels.ts)
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueImageToVideo.ts](frontend/libs/tauri-api/src/lib/enqueue/EnqueueImageToVideo.ts)
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts](frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts)
- [frontend/libs/tauri-api/src/lib/sora/SoraImageRemix.ts](frontend/libs/tauri-api/src/lib/sora/SoraImageRemix.ts)

</details>



## Purpose and Scope

The PromptBox Suite (`frontend/libs/components/promptbox`) provides a modular, high-performance set of React components and state stores for user prompt input, reference media management, model parameter tuning, and generation execution across 2D, 3D, Image, Video, Edit, and Audio creation surfaces. This suite serves as the primary creative input interface for `artcraft-webapp` and Tauri desktop clients, integrating rich text formatting, drag-and-drop file handling, character tagging via `@`-mentions, and modal fullscreen editing.

Sources: `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:1-55`()

---

## State Management: Prompt Stores

Prompt configuration state across modalities is decoupled from UI rendering components using Zustand stores defined in `frontend/libs/components/promptbox/src/lib/promptStore.ts`. Separate store contracts maintain isolated states for different media workflows:

- **`usePrompt2DStore` / `usePromptStore`**: Manages `prompt`, `aspectRatio` (`"wide" | "tall" | "square"`), `resolution` (`"1k" | "2k" | "4k"`), `useSystemPrompt`, `referenceImages`, and `generationCount` [frontend/libs/components/promptbox/src/lib/promptStore.ts:37-67]().
- **`usePrompt3DStore`**: Extends text prompt state with `promptHistory` (capped at 20 entries, newest-first, de-duplicated) [frontend/libs/components/promptbox/src/lib/promptStore.ts:73-107]().
- **`usePromptImageStore`**: Adds modern typed descriptors like `commonAspectRatio`, `commonResolution`, and `commonQuality` alongside legacy fields [frontend/libs/components/promptbox/src/lib/promptStore.ts:110-151]().
- **`usePromptVideoStore`**: Manages complex video generation inputs including `referenceVideos`, `referenceAudios`, `endFrameImage`, `generateWithSound`, `duration`, `bitrate`, and `inputMode` (`"keyframe" | "reference"`) [frontend/libs/components/promptbox/src/lib/promptStore.ts:156-196]().

```mermaid
graph TD
    A["User Input Action"] --> B["usePromptVideoStore"]
    A --> C["usePromptImageStore"]
    A --> D["usePrompt3DStore"]
    A --> E["usePrompt2DStore"]
    B --> F["PromptBoxVideo Component"]
    C --> G["PromptBoxImage Component"]
    D --> H["PromptBox3D Component"]
    E --> I["PromptBox2D Component"]
```
Sources: `frontend/libs/components/promptbox/src/lib/promptStore.ts:1-196`()

---

## Modality-Specific Prompt Boxes

The suite provides specialized input boxes tailored to each target generation domain:

### PromptBox2D & PromptBoxImage
Designed for text-to-image and image-to-image pipelines. They integrate aspect ratio selection (`wide`, `tall`, `square`), resolution scaling (`1K`, `2K`, `4K`), generation count configuration via `GenerationCountPicker`, and an embedded `ImagePromptRow` for reference image management [frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx:30-72](), [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:40-65]().

### PromptBoxVideo
Handles complex video generation models (e.g., Kling, Grok Video, Sora). It supports resolution selectors (`720p`, `480p`), aspect ratio configurations, sound generation toggles (`generateWithSound`), video duration sliders, and multi-modal reference decks [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:85-117](). The available resolutions and aspect ratios are dynamically determined by the `selectedModel`'s `sizeOptions` [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:19-20](), [frontend/libs/model-list/src/lib/lists/VideoModels.ts:22-37]().

### PromptBox3D
Integrates 3D scene controls, camera list management, focal length dragging states, grid visibility, and dual build modes (`manual` vs `prompted`) [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:46-103]().

### PromptBoxEdit & PromptBoxAudio
`PromptBoxEdit` manages inpainting, masked editing, undo/redo hooks (`onUndo`, `onRedo`), and drawing tools [frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx:24-51](). `PromptBoxAudio` handles audio prompt generation constraints.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_IMG["Text-to-Image Prompt"]
        NL_VID["Video Duration & Audio"]
        NL_3D["Scene Camera & Prompt"]
    end
    subgraph "CodeEntitySpace"
        CB_IMG["PromptBoxImage.tsx"]
        CB_VID["PromptBoxVideo.tsx"]
        CB_3D["PromptBox3D.tsx"]
        STORE_IMG["usePromptImageStore"]
        STORE_VID["usePromptVideoStore"]
        STORE_3D["usePrompt3DStore"]
    end
    NL_IMG --> CB_IMG
    NL_VID --> CB_VID
    NL_3D --> CB_3D
    CB_IMG --> STORE_IMG
    CB_VID --> STORE_VID
    CB_3D --> STORE_3D
```
Sources: `frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx:30-72`(), `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:85-117`(), `frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:46-103`(), `frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx:24-51`(), `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:19-20`(), `frontend/libs/model-list/src/lib/lists/VideoModels.ts:22-37`()

---

## MentionTextarea & Chip System

`MentionTextarea` (`MentionTextarea.tsx`) is a rich text contenteditable wrapper that enables inline `@`-mentions for characters, images, videos, and audio assets [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:30-58](). It supports dynamic character loading via `CharactersApi` [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:175-176]() and manages mention selections to identify specific character tokens [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:160-164]().

- **Atomic Chips**: Mentions render as inline atomic elements (`CHIP_CLASS`) containing a small thumbnail image and name span [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:85-89](). The `rendersAsChip` function determines if a `MentionItem` should be rendered as a visual chip (e.g., characters, images) or plain text (e.g., video, audio) [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:143-145]().
- **Serialization**: Because standard `innerText` fails to serialize chips properly (omitting the `@` prefix), `serializeEditor()` walks the DOM tree to construct the accurate plain-text prompt string [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:163-180]().
- **Normalization**: `normalizeHTML()` round-trips generated markup through a hidden container to prevent serialization drift [frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:117-125]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_MENTION["User types @CharacterName"]
    end
    subgraph "CodeEntitySpace"
        TA["MentionTextarea.tsx"]
        CHIP["MentionChipMenu.tsx"]
        SER["serializeEditor()"]
        STORE["usePromptVideoStore"]
        API["CharactersApi"]
    end
    NL_MENTION --> TA
    TA --> CHIP
    TA --> SER
    SER --> STORE
    TA -- "Loads characters" --> API
```
Sources: `frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:1-191`(), `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:160-164`(), `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:175-176`(), `frontend/libs/components/promptbox/src/lib/MentionTextarea.tsx:143-145`()

---

## Reference Decks, Keyframe Cards & Drop Zones

The suite manages multi-media reference inputs through specialized sub-components:

- **`ReferenceDeck` & `KeyframeCards`**: Render horizontal sorting strips for reference images, videos, and audio items using `@dnd-kit` sensors and sorting strategies [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:31-33](), [frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx:29-44](). `ReferenceDeck` is a generic component that displays `DeckItem`s, which can be images, videos, or audio, and provides actions for adding new items [frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx](), [frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts](). `KeyframeCards` is specifically used in `PromptBoxVideo` for managing keyframe images [frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx]().
- **`useDeckMedia`**: Hook providing upload queue states, gallery integration, and slot limit checks. It processes image, video, and audio files for display and upload [frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.ts]().
- **`usePromptBoxDrop` & `PromptBoxDropOverlay`**: Handle global drag-and-drop file ingestion, verifying file mime types against supported modalities (images, videos, audio) before pushing to the deck [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:34-38](). The `PromptBoxDropOverlay` provides visual feedback during drag operations [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:159-166]().

Sources: `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:31-38`(), `frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx:29-44`(), `frontend/libs/components/promptbox/src/lib/deck/ReferenceDeck.tsx`(), `frontend/libs/components/promptbox/src/lib/deck/deckTypes.ts`(), `frontend/libs/components/promptbox/src/lib/deck/KeyframeCards.tsx`(), `frontend/libs/components/promptbox/src/lib/deck/useDeckMedia.ts`(), `frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:159-166`()

---

## Fullscreen Mode & Modals

To support deep prompt authoring, prompt boxes integrate with `PromptFullscreenModal` and the `useFullscreenPrompt` hook [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:50-53](). When expanded, the prompt editor transitions into a modal overlay, locking background interaction while preserving store state and enabling large multiline text manipulation. The `PromptFullscreenButton` component triggers this mode [frontend/libs/components/promptbox/src/lib/PromptFullscreenButton.tsx]().

Sources: `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:50-53`(), `frontend/libs/components/promptbox/src/lib/PromptFullscreenButton.tsx`()

---

