<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · extra page Scene Prompt Editor & Mentions · fetched 2026-11-12 -->

# Scene Prompt Editor & Mentions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/components/ScenePromptEditor.spec.ts
- web/src/components/ScenePromptEditor.vue
- web/src/components/ScenePromptFocusDialog.spec.ts
- web/src/components/ScenePromptFocusDialog.vue
- web/src/components/SceneReferenceMediaBar.spec.ts
- web/src/components/SceneReferenceMediaBar.vue
- web/src/shared/scenePromptReferences.spec.ts
- web/src/shared/scenePromptReferences.ts

</details>



This page details the implementation of the `ScenePromptEditor` rich-text editor, its support for various mention kinds and a mention picker, the `ScenePromptFocusDialog` for an expanded editing experience, and the parsing logic for `scenePromptReferences` to order video input references.

## Scene Prompt Editor (`ScenePromptEditor.vue`)

The `ScenePromptEditor` component provides a rich-text editing experience for scene prompts, allowing users to embed interactive "mentions" for various entities like characters, scenes, items, images, videos, audio, and duration. It's built as a `contenteditable` div, where mentions are rendered as custom `<span>` elements.

### Mention Kinds and Data Structure

Mentions are represented by the `ScenePromptMentionOption` interface [web/src/components/ScenePromptEditor.vue:12-24](), which defines properties such as `id`, `kind`, `label`, `syntax`, `group`, and optional `previewUrl`, `audioUrl`, `thumbnailUrl`, `fallbackUrl`, and `description`. The `kind` property [web/src/components/ScenePromptEditor.vue:10]() can be one of `'person'`, `'scene'`, `'item'`, `'image'`, `'video'`, `'audio'`, or `'duration'`.

The `iconFor` function [web/src/components/ScenePromptEditor.vue:89-96]() maps each `kind` to an appropriate Lucide icon for visual representation within the editor.

### Rendering Mentions

When a mention is inserted or the editor content is initialized, the `createMentionNode` function [web/src/components/ScenePromptEditor.vue:107-162]() is responsible for creating the interactive `<span>` element. This element has `contentEditable='false'` to prevent direct editing of the mention token itself. It also includes `data-mentionId`, `data-mentionKind`, and `data-syntax` attributes for programmatic identification and manipulation.

For specific mention kinds:
*   **Duration**: An icon (`Clock3`) is rendered inside the mention [web/src/components/ScenePromptEditor.vue:124-130]().
*   **Audio**: An icon (`Volume2` or `Pause`) is rendered, and the mention can be toggled to play/pause audio [web/src/components/ScenePromptEditor.vue:131-137]().
*   **Image/Video**: If `thumbnailUrl` or `previewUrl` is available, an `<img>` or `<video>` element is embedded within the mention [web/src/components/ScenePromptEditor.vue:139-156](). The `fallbackImage` utility [web/src/components/ScenePromptEditor.vue:153]() is used to handle broken image links.

### Mention Picker

The editor supports a mention picker that appears when the user types `@`.
*   `menuOpen` [web/src/components/ScenePromptEditor.vue:43]() controls the visibility of the picker.
*   `query` [web/src/components/ScenePromptEditor.vue:44]() stores the text typed after `@` to filter options.
*   `filteredOptions` [web/src/components/ScenePromptEditor.vue:62-67]() and `groupedOptions` [web/src/components/ScenePromptEditor.vue:69-77]() compute the available options based on the current query.
*   Navigation within the picker is handled by keyboard events (ArrowUp, ArrowDown, Enter) [web/src/components/ScenePromptEditor.vue:400-419]().
*   When an option is selected, `insertMention` [web/src/components/ScenePromptEditor.vue:421-434]() replaces the `@query` text with the corresponding mention node.

### Hover Previews

In `focusMode`, the editor provides hover previews for image and video mentions.
*   `hoverPreviewOption` [web/src/components/ScenePromptEditor.vue:50]() and `hoverPreviewPosition` [web/src/components/ScenePromptEditor.vue:51]() manage the state and position of the preview.
*   The `handleMentionPointerOver` and `handleMentionPointerOut` functions [web/src/components/ScenePromptEditor.vue:500-527]() trigger the display and hiding of the preview.
*   The `ScenePromptEditor.spec.ts` [web/src/components/ScenePromptEditor.spec.ts:86-162]() includes tests for hover preview behavior, including positioning logic.

### Duration Editor

A special mention kind is `duration`. When a duration mention is clicked, a small input field appears to allow the user to modify the duration value.
*   `durationEditorOpen` [web/src/components/ScenePromptEditor.vue:54]() and `durationValue` [web/src/components/ScenePromptEditor.vue:55]() manage the state of this editor.
*   The `DURATION_MENTION_PATTERN` regex [web/src/components/ScenePromptEditor.vue:60]() is used to parse and update duration values within the prompt string.
*   `updateDurationMention` [web/src/components/ScenePromptEditor.vue:600-619]() handles the logic for updating the mention's syntax.

### Audio Playback

Audio mentions can be played directly within the editor.
*   `playingAudioMentionId` [web/src/components/ScenePromptEditor.vue:57]() tracks the currently playing audio.
*   `toggleAudioMention` [web/src/components/ScenePromptEditor.vue:530-556]() handles playing and pausing audio, updating the mention's icon accordingly.

### Data Flow

The `ScenePromptEditor` is a controlled component, receiving `modelValue` as its content and emitting `update:modelValue` for changes. The internal `contenteditable` div's `input` event is debounced to update the `modelValue` [web/src/components/ScenePromptEditor.vue:360-363]().

```mermaid
graph TD
    A[Parent Component] -->|modelValue| B(ScenePromptEditor.vue)
    B -->|@input event (debounced)| C{updateContent}
    C -->|update:modelValue| A
    B -->|User types '@'| D{showMentionPicker}
    D --> E[filteredOptions]
    E --> F[groupedOptions]
    F --> G[Mention Picker UI]
    G -->|Select Option| H{insertMention}
    H --> C
    B -->|User clicks mention| I{handleMentionClick}
    I --> J{Open Lightbox / Play Audio / Open Duration Editor}
    J --> K[Lightbox / Audio Player / Duration Editor UI]
    K -->|User interaction| C
```
**Diagram 1: Scene Prompt Editor Data Flow**
Sources:
* [web/src/components/ScenePromptEditor.vue:38-40]()
* [web/src/components/ScenePromptEditor.vue:62-77]()
* [web/src/components/ScenePromptEditor.vue:360-363]()
* [web/src/components/ScenePromptEditor.vue:400-419]()
* [web/src/components/ScenePromptEditor.vue:421-434]()
* [web/src/components/ScenePromptEditor.vue:500-527]()
* [web/src/components/ScenePromptEditor.vue:530-556]()
* [web/src/components/ScenePromptEditor.vue:600-619]()

## Scene Prompt Focus Dialog (`ScenePromptFocusDialog.vue`)

The `ScenePromptFocusDialog` provides an enlarged, focused editing experience for a single scene prompt. It wraps the `ScenePromptEditor` component.

### Purpose and Accessibility

This dialog is designed to offer a distraction-free environment for editing lengthy prompts. It implements standard accessibility practices for modal dialogs:
*   `aria-modal="true"` [web/src/components/ScenePromptFocusDialog.vue:146]() and `role="dialog"` [web/src/components/ScenePromptFocusDialog.vue:146]().
*   Traps keyboard focus within the dialog using `focusableElements` [web/src/components/ScenePromptFocusDialog.vue:34-44]() and `handleKeydown` [web/src/components/ScenePromptFocusDialog.vue:73-96]() for Tab navigation.
*   Restores focus to the element that triggered the dialog upon closing [web/src/components/ScenePromptFocusDialog.vue:127]().
*   Prevents body scrolling when open by setting `document.body.style.overflow = 'hidden'` [web/src/components/ScenePromptFocusDialog.vue:119]().

### Closing Behavior

The dialog can be closed by:
*   Clicking the close button (`X` icon) [web/src/components/ScenePromptFocusDialog.vue:160]().
*   Pressing the `Escape` key. The `closeFromEscape` function [web/src/components/ScenePromptFocusDialog.vue:51-57]() handles this, including edge cases where Chrome might consume the keydown event [web/src/components/ScenePromptFocusDialog.spec.ts:97-113]().
*   Clicking outside the dialog on the backdrop [web/src/components/ScenePromptFocusDialog.vue:141]().
*   Losing focus from the dialog to an element outside of it, unless it's a pointer interaction within the dialog [web/src/components/ScenePromptFocusDialog.vue:63-71]().

### Integration with `ScenePromptEditor`

The `ScenePromptFocusDialog` renders an instance of `ScenePromptEditor` [web/src/components/ScenePromptFocusDialog.vue:164-170]() with the `focus-mode` prop enabled. This enables additional features in the editor, such as hover previews for mentions.

```mermaid
graph TD
    A[Storyboard Page] -->|open, modelValue, options| B(ScenePromptFocusDialog.vue)
    B --> C(ScenePromptEditor.vue)
    C -->|update:modelValue| B
    B -->|close event| A
    subgraph ScenePromptFocusDialog
        B -- "Traps focus, disables scroll" --> D[Document Body]
        B -- "Handles Esc key" --> E[Keyboard Events]
        B -- "Restores focus on close" --> F[Previous Active Element]
    end
```
**Diagram 2: Scene Prompt Focus Dialog Interaction**
Sources:
* [web/src/components/ScenePromptFocusDialog.vue:113-129]()
* [web/src/components/ScenePromptFocusDialog.vue:34-44]()
* [web/src/components/ScenePromptFocusDialog.vue:73-96]()
* [web/src/components/ScenePromptFocusDialog.vue:51-57]()
* [web/src/components/ScenePromptFocusDialog.vue:63-71]()
* [web/src/components/ScenePromptFocusDialog.vue:164-170]()

## Scene Prompt References Parsing and Video Input Reference Ordering

The `web/src/shared/scenePromptReferences.ts` utility file is crucial for extracting and ordering references from a scene prompt, particularly for video generation. It defines how mentions are parsed and how image and video references are prepared for the video generation API.

### Mention Syntax

The primary pattern for parsing mentions is `BRACED_ASSET_MENTION_PATTERN` [web/src/shared/scenePromptReferences.ts:5](), which matches `@{[anything]}`. This allows for flexible mention syntax.

For video reference media, `videoReferenceMentionSyntax` [web/src/shared/scenePromptReferences.ts:14-17]() generates the specific syntax `@{label:encoded_url}`. This ensures that even if the actual URL changes (e.g., signed OSS URLs), the stable `mention_url` can be used for identification.

### Referenced Video Media

The `referencedVideoMedia` function [web/src/shared/scenePromptReferences.ts:19-26]() identifies which `VideoReferenceMedia` items (uploaded images or videos) are explicitly mentioned in the prompt. It uses the `videoReferenceMentionSyntax` to check for inclusion in the prompt string. This is important for ensuring only relevant uploaded media are sent to the video generation service.

### Building Video Input Image References

The `buildVideoInputImageReferences` function [web/src/shared/scenePromptReferences.ts:33-106]() is responsible for creating an ordered list of image references (`VideoInputImageReference[]`) that will be sent to the video generation provider. The ordering is critical for providers that expect references in a specific sequence.

The process involves:
1.  **Collecting Asset Mentions**: It first identifies all asset mentions (e.g., characters, items) from the `assets` array, mapping their `mentionNames` to `VideoInputAssetImageSource` objects [web/src/shared/scenePromptReferences.ts:38-41]().
2.  **Finding Occurrences in Prompt**: It then scans the `prompt` for both braced mentions (`@{...}`) and legacy unbraced mentions (`@name`) to find their first occurrences [web/src/shared/scenePromptReferences.ts:45-64]().
3.  **Ordering Assets**: The identified asset sources are then ordered based on their first appearance in the prompt [web/src/shared/scenePromptReferences.ts:65-70]().
4.  **Constructing References**: For each ordered asset, its `imageUrls` are added to the `references` array. Each image gets a `number` (1-indexed), `url`, `label`, `source` ('asset'), `assetId`, and `assetImageIndex` [web/src/shared/scenePromptReferences.ts:72-86]().
5.  **Adding Uploaded Images**: Finally, explicitly referenced uploaded images (filtered by `referencedVideoMedia`) are appended to the `references` array, also with a `number`, `url`, `label`, `source` ('upload'), and `mediaIndex` [web/src/shared/scenePromptReferences.ts:88-103]().

This ensures that asset images mentioned first in the prompt are prioritized, followed by explicitly referenced uploaded images.

```mermaid
graph TD
    A[Scene Prompt String] -->|BRACED_ASSET_MENTION_PATTERN| B{Parse Mentions}
    B --> C[Asset Mentions (e.g., @{Character})]
    B --> D[Uploaded Media Mentions (e.g., @{视频:encoded_url})]

    E[Available Assets (VideoInputAssetImageSource[])] --> F{Map mentionNames to Assets}
    G[Uploaded Media (VideoReferenceMedia[])] --> H{Filter referencedVideoMedia}

    C & F --> I{Order Assets by first appearance in Prompt}
    D & H --> J{Append explicitly referenced Uploaded Images}

    I & J --> K[VideoInputImageReference[] (Ordered for API)]
```
**Diagram 3: Scene Prompt Reference Parsing and Ordering**
Sources:
* [web/src/shared/scenePromptReferences.ts:5]()
* [web/src/shared/scenePromptReferences.ts:14-17]()
* [web/src/shared/scenePromptReferences.ts:19-26]()
* [web/src/shared/scenePromptReferences.ts:33-106]()
* [web/src/shared/scenePromptReferences.spec.ts:26-39]()

### Scene Reference Media Bar (`SceneReferenceMediaBar.vue`)

The `SceneReferenceMediaBar` component [web/src/components/SceneReferenceMediaBar.vue]() displays and manages uploaded reference media (images and videos) for a scene. It shows counts of images and videos against model capabilities and allows users to upload new media or remove existing ones.

*   It uses `VideoGenerationModel` capabilities to determine allowed file types and maximum counts/durations [web/src/components/SceneReferenceMediaBar.vue:32-37]().
*   `assetImageCount` [web/src/components/SceneReferenceMediaBar.vue:117]() is passed in to account for images derived from project assets, which also count towards the total image limit.
*   Uploaded media are displayed with thumbnails, and images can be previewed in a lightbox [web/src/components/SceneReferenceMediaBar.vue:58-60]().
*   The component emits `upload` and `remove` events for parent components to handle media management [web/src/components/SceneReferenceMediaBar.vue:20-21]().
*   It highlights media that might have caused an error during generation using `highlightedMediaIndex` [web/src/components/SceneReferenceMediaBar.vue:108-118]().

Sources:
* [web/src/components/ScenePromptEditor.vue]()
* [web/src/components/ScenePromptFocusDialog.vue]()
* [web/src/components/ScenePromptFocusDialog.spec.ts]()
* [web/src/components/ScenePromptEditor.spec.ts]()
* [web/src/shared/scenePromptReferences.ts]()
* [web/src/shared/scenePromptReferences.spec.ts]()
* [web/src/components/SceneReferenceMediaBar.vue]()
* [web/src/components/SceneReferenceMediaBar.spec.ts]()

---

