<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · extra page Message Rendering · fetched 2026-11-19 -->

# Message Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/mobileNativeChrome.ts](packages/ui/src/apps/mobileNativeChrome.ts)
- [packages/ui/src/components/chat/DiffPreview.tsx](packages/ui/src/components/chat/DiffPreview.tsx)
- [packages/ui/src/components/chat/FileAttachment.test.tsx](packages/ui/src/components/chat/FileAttachment.test.tsx)
- [packages/ui/src/components/chat/FileAttachment.tsx](packages/ui/src/components/chat/FileAttachment.tsx)
- [packages/ui/src/components/chat/MarkdownRenderer.tsx](packages/ui/src/components/chat/MarkdownRenderer.tsx)
- [packages/ui/src/components/chat/MarkdownRendererImpl.performance.test.tsx](packages/ui/src/components/chat/MarkdownRendererImpl.performance.test.tsx)
- [packages/ui/src/components/chat/MarkdownRendererImpl.test.ts](packages/ui/src/components/chat/MarkdownRendererImpl.test.ts)
- [packages/ui/src/components/chat/MarkdownRendererImpl.tsx](packages/ui/src/components/chat/MarkdownRendererImpl.tsx)
- [packages/ui/src/components/chat/PermissionCard.test.ts](packages/ui/src/components/chat/PermissionCard.test.ts)
- [packages/ui/src/components/chat/PermissionCard.tsx](packages/ui/src/components/chat/PermissionCard.tsx)
- [packages/ui/src/components/chat/composer/__tests__/dictationInsertAndSend.test.ts](packages/ui/src/components/chat/composer/__tests__/dictationInsertAndSend.test.ts)
- [packages/ui/src/components/chat/composer/comment/__tests__/useMobileCommentComposerMode.test.tsx](packages/ui/src/components/chat/composer/comment/__tests__/useMobileCommentComposerMode.test.tsx)
- [packages/ui/src/components/chat/composer/state/composerInsetReaders.test.ts](packages/ui/src/components/chat/composer/state/composerInsetReaders.test.ts)
- [packages/ui/src/components/chat/composer/state/composerInsetReaders.ts](packages/ui/src/components/chat/composer/state/composerInsetReaders.ts)
- [packages/ui/src/components/chat/composer/state/composerTailInset.test.ts](packages/ui/src/components/chat/composer/state/composerTailInset.test.ts)
- [packages/ui/src/components/chat/composer/state/composerTailInset.ts](packages/ui/src/components/chat/composer/state/composerTailInset.ts)
- [packages/ui/src/components/chat/composer/state/mobileComposerMorph.ts](packages/ui/src/components/chat/composer/state/mobileComposerMorph.ts)
- [packages/ui/src/components/chat/composer/state/useMobileComposerShell.ts](packages/ui/src/components/chat/composer/state/useMobileComposerShell.ts)
- [packages/ui/src/components/chat/composer/ui/ComposerActionButtons.test.tsx](packages/ui/src/components/chat/composer/ui/ComposerActionButtons.test.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerActionButtons.tsx](packages/ui/src/components/chat/composer/ui/ComposerActionButtons.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerAttachmentControls.tsx](packages/ui/src/components/chat/composer/ui/ComposerAttachmentControls.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerContextChips.tsx](packages/ui/src/components/chat/composer/ui/ComposerContextChips.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx](packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx)
- [packages/ui/src/components/chat/composer/ui/MobilePillComposer.test.tsx](packages/ui/src/components/chat/composer/ui/MobilePillComposer.test.tsx)
- [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx](packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx)
- [packages/ui/src/components/chat/fileReferenceParser.ts](packages/ui/src/components/chat/fileReferenceParser.ts)
- [packages/ui/src/components/chat/hooks/useStreamingTextThrottle.ts](packages/ui/src/components/chat/hooks/useStreamingTextThrottle.ts)
- [packages/ui/src/components/chat/lib/scroll/DOCUMENTATION.md](packages/ui/src/components/chat/lib/scroll/DOCUMENTATION.md)
- [packages/ui/src/components/chat/lib/scroll/followScroll.test.ts](packages/ui/src/components/chat/lib/scroll/followScroll.test.ts)
- [packages/ui/src/components/chat/lib/scroll/followScroll.ts](packages/ui/src/components/chat/lib/scroll/followScroll.ts)
- [packages/ui/src/components/chat/lib/scroll/keyboardFollowGlide.ts](packages/ui/src/components/chat/lib/scroll/keyboardFollowGlide.ts)
- [packages/ui/src/components/chat/markdown/decorate.bidi.test.ts](packages/ui/src/components/chat/markdown/decorate.bidi.test.ts)
- [packages/ui/src/components/chat/markdown/decorate.test.ts](packages/ui/src/components/chat/markdown/decorate.test.ts)
- [packages/ui/src/components/chat/markdown/decorate.ts](packages/ui/src/components/chat/markdown/decorate.ts)
- [packages/ui/src/components/chat/markdown/inlineMarkdownImages.test.ts](packages/ui/src/components/chat/markdown/inlineMarkdownImages.test.ts)
- [packages/ui/src/components/chat/markdown/inlineMarkdownImages.ts](packages/ui/src/components/chat/markdown/inlineMarkdownImages.ts)
- [packages/ui/src/components/chat/markdown/markdownCore.test.ts](packages/ui/src/components/chat/markdown/markdownCore.test.ts)
- [packages/ui/src/components/chat/markdown/markdownCore.ts](packages/ui/src/components/chat/markdown/markdownCore.ts)
- [packages/ui/src/components/chat/markdown/markdownDocumentHtml.test.ts](packages/ui/src/components/chat/markdown/markdownDocumentHtml.test.ts)
- [packages/ui/src/components/chat/markdown/markdownImageAssets.test.ts](packages/ui/src/components/chat/markdown/markdownImageAssets.test.ts)
- [packages/ui/src/components/chat/markdown/markdownImageAssets.ts](packages/ui/src/components/chat/markdown/markdownImageAssets.ts)
- [packages/ui/src/components/chat/markdown/markdownSecurity.ts](packages/ui/src/components/chat/markdown/markdownSecurity.ts)
- [packages/ui/src/components/chat/markdown/openFenceIncremental.test.ts](packages/ui/src/components/chat/markdown/openFenceIncremental.test.ts)
- [packages/ui/src/components/chat/markdown/openFenceIncremental.ts](packages/ui/src/components/chat/markdown/openFenceIncremental.ts)
- [packages/ui/src/components/chat/markdown/provisionalPaintGeometry.test.ts](packages/ui/src/components/chat/markdown/provisionalPaintGeometry.test.ts)
- [packages/ui/src/components/chat/markdown/selectionMarkdown.test.ts](packages/ui/src/components/chat/markdown/selectionMarkdown.test.ts)
- [packages/ui/src/components/chat/markdown/selectionMarkdown.ts](packages/ui/src/components/chat/markdown/selectionMarkdown.ts)
- [packages/ui/src/components/chat/markdown/tableWidthObserver.ts](packages/ui/src/components/chat/markdown/tableWidthObserver.ts)
- [packages/ui/src/components/chat/message/TextSelectionMenu.tsx](packages/ui/src/components/chat/message/TextSelectionMenu.tsx)
- [packages/ui/src/components/chat/message/ToolOutputDialog.test.ts](packages/ui/src/components/chat/message/ToolOutputDialog.test.ts)
- [packages/ui/src/components/chat/message/ToolOutputDialog.tsx](packages/ui/src/components/chat/message/ToolOutputDialog.tsx)
- [packages/ui/src/components/chat/message/__tests__/selectionMenuPosition.test.ts](packages/ui/src/components/chat/message/__tests__/selectionMenuPosition.test.ts)
- [packages/ui/src/components/chat/message/parts/DOCUMENTATION.md](packages/ui/src/components/chat/message/parts/DOCUMENTATION.md)
- [packages/ui/src/components/chat/message/parts/HtmlRenderFrame.tsx](packages/ui/src/components/chat/message/parts/HtmlRenderFrame.tsx)
- [packages/ui/src/components/chat/message/parts/ToolPart.test.ts](packages/ui/src/components/chat/message/parts/ToolPart.test.ts)
- [packages/ui/src/components/chat/message/parts/ToolPart.text-blocks.test.tsx](packages/ui/src/components/chat/message/parts/ToolPart.text-blocks.test.tsx)
- [packages/ui/src/components/chat/message/parts/UserContextPart.tsx](packages/ui/src/components/chat/message/parts/UserContextPart.tsx)
- [packages/ui/src/components/chat/message/parts/UserTextPart.attachments.test.tsx](packages/ui/src/components/chat/message/parts/UserTextPart.attachments.test.tsx)
- [packages/ui/src/components/chat/message/parts/UserTextPart.tsx](packages/ui/src/components/chat/message/parts/UserTextPart.tsx)
- [packages/ui/src/components/chat/message/parts/VirtualizedCodeBlock.tsx](packages/ui/src/components/chat/message/parts/VirtualizedCodeBlock.tsx)
- [packages/ui/src/components/chat/message/parts/__tests__/issue-2011-react-error-31.test.ts](packages/ui/src/components/chat/message/parts/__tests__/issue-2011-react-error-31.test.ts)
- [packages/ui/src/components/chat/message/parts/attachmentCitationChips.test.tsx](packages/ui/src/components/chat/message/parts/attachmentCitationChips.test.tsx)
- [packages/ui/src/components/chat/message/parts/attachmentCitationChips.tsx](packages/ui/src/components/chat/message/parts/attachmentCitationChips.tsx)
- [packages/ui/src/components/chat/message/parts/htmlRender.test.ts](packages/ui/src/components/chat/message/parts/htmlRender.test.ts)
- [packages/ui/src/components/chat/message/parts/htmlRender.ts](packages/ui/src/components/chat/message/parts/htmlRender.ts)
- [packages/ui/src/components/chat/message/parts/htmlRenderPage.test.ts](packages/ui/src/components/chat/message/parts/htmlRenderPage.test.ts)
- [packages/ui/src/components/chat/message/parts/renderPageImages.test.ts](packages/ui/src/components/chat/message/parts/renderPageImages.test.ts)
- [packages/ui/src/components/chat/message/parts/renderPageImages.ts](packages/ui/src/components/chat/message/parts/renderPageImages.ts)
- [packages/ui/src/components/chat/message/parts/toolOutput.ts](packages/ui/src/components/chat/message/parts/toolOutput.ts)
- [packages/ui/src/components/chat/message/parts/toolRenderUtils.ts](packages/ui/src/components/chat/message/parts/toolRenderUtils.ts)
- [packages/ui/src/components/chat/message/selectionMenuPosition.ts](packages/ui/src/components/chat/message/selectionMenuPosition.ts)
- [packages/ui/src/components/chat/message/toolRenderers.test.ts](packages/ui/src/components/chat/message/toolRenderers.test.ts)
- [packages/ui/src/components/chat/message/toolRenderers.tsx](packages/ui/src/components/chat/message/toolRenderers.tsx)
- [packages/ui/src/components/chat/message/useFactsFit.ts](packages/ui/src/components/chat/message/useFactsFit.ts)
- [packages/ui/src/components/chat/permissionCardPatterns.ts](packages/ui/src/components/chat/permissionCardPatterns.ts)
- [packages/ui/src/components/chat/permissionFilePreviews.ts](packages/ui/src/components/chat/permissionFilePreviews.ts)
- [packages/ui/src/components/chat/permissionSummary.ts](packages/ui/src/components/chat/permissionSummary.ts)
- [packages/ui/src/components/code/WorkerHighlightedCode.tsx](packages/ui/src/components/code/WorkerHighlightedCode.tsx)
- [packages/ui/src/components/code/carryHighlightedLines.test.ts](packages/ui/src/components/code/carryHighlightedLines.test.ts)
- [packages/ui/src/components/code/carryHighlightedLines.ts](packages/ui/src/components/code/carryHighlightedLines.ts)
- [packages/ui/src/components/code/useWorkerHighlightedLines.ts](packages/ui/src/components/code/useWorkerHighlightedLines.ts)
- [packages/ui/src/components/comments/InlineCommentCard.tsx](packages/ui/src/components/comments/InlineCommentCard.tsx)
- [packages/ui/src/components/comments/InlineCommentInput.tsx](packages/ui/src/components/comments/InlineCommentInput.tsx)
- [packages/ui/src/components/dictation/ComposerDictation.tsx](packages/ui/src/components/dictation/ComposerDictation.tsx)
- [packages/ui/src/components/views/files/previews/useMarkdownLocalAssets.test.tsx](packages/ui/src/components/views/files/previews/useMarkdownLocalAssets.test.tsx)
- [packages/ui/src/components/views/files/previews/useMarkdownLocalAssets.ts](packages/ui/src/components/views/files/previews/useMarkdownLocalAssets.ts)
- [packages/ui/src/lib/i18n/messages/html-render.i18n.ts](packages/ui/src/lib/i18n/messages/html-render.i18n.ts)
- [packages/ui/src/lib/messages/inlineMessageLinks.test.ts](packages/ui/src/lib/messages/inlineMessageLinks.test.ts)
- [packages/ui/src/lib/messages/inlineMessageLinks.ts](packages/ui/src/lib/messages/inlineMessageLinks.ts)
- [packages/ui/src/lib/opencode/tools.test.ts](packages/ui/src/lib/opencode/tools.test.ts)
- [packages/ui/src/lib/opencode/tools.ts](packages/ui/src/lib/opencode/tools.ts)
- [packages/ui/src/lib/path-utils.test.ts](packages/ui/src/lib/path-utils.test.ts)
- [packages/ui/src/lib/path-utils.ts](packages/ui/src/lib/path-utils.ts)
- [packages/web/server/lib/markdown-image-grants/DOCUMENTATION.md](packages/web/server/lib/markdown-image-grants/DOCUMENTATION.md)
- [packages/web/server/lib/markdown-image-grants/routes.js](packages/web/server/lib/markdown-image-grants/routes.js)
- [packages/web/server/lib/markdown-image-grants/routes.test.js](packages/web/server/lib/markdown-image-grants/routes.test.js)
- [packages/web/server/lib/openchamber-control/render-page.js](packages/web/server/lib/openchamber-control/render-page.js)

</details>



This page documents the components and utilities responsible for rendering individual chat messages in the OpenChamber UI. It covers the full rendering pipeline from the top-level `ChatMessage` component through message body dispatch, part-level renderers (`AssistantTextPart`, `UserTextPart`, `ToolPart`, `ReasoningPart`, `JustificationBlock`, `ProgressiveGroup`), the `MarkdownRenderer` with Shiki and Mermaid support, security isolation layers, `MarkdownImageGallery`, `TextSelectionMenu` interactions, the `ToolOutputDialog` modal, and the underlying CodeMirror-based composer architecture.

For the message list hosting these components (virtualization, scroll management, turn grouping), see [Chat Interface (3.2)](3.2). For state management of message data, see [Session and Message State (4.1)](4.1).

---

## Component Hierarchy

The core rendering components form a hierarchy rooted at `ChatMessage`, which renders message metadata and delegates to `MessageBody` for content rendering. The body further delegates part-specific rendering depending on message role and content parts. Dialogs such as `ToolOutputDialog` are lazily loaded to optimize startup performance.

```mermaid
graph TD
  CM["ChatMessage\n(packages/ui/src/components/chat/ChatMessage.tsx)"]
  MH["MessageHeader\n(packages/ui/src/components/chat/message/MessageHeader.tsx)"]
  MB["MessageBody\n(packages/ui/src/components/chat/message/MessageBody.tsx)"]
  UMB["UserMessageBody"]
  AMB["AssistantMessageBody"]
  UTP["UserTextPart\n(packages/ui/src/components/chat/message/parts/UserTextPart.tsx)"]
  PG["ProgressiveGroup\n(packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx)"]
  ATP["AssistantTextPart\n(packages/ui/src/components/chat/message/parts/AssistantTextPart.tsx)"]
  TP["ToolPart\n(packages/ui/src/components/chat/message/parts/ToolPart.tsx)"]
  RP["ReasoningPart\n(packages/ui/src/components/chat/message/parts/ReasoningPart.tsx)"]
  JB["JustificationBlock\n(packages/ui/src/components/chat/message/parts/JustificationBlock.tsx)"]
  MR["MarkdownRenderer\n(packages/ui/src/components/chat/MarkdownRendererImpl.tsx)"]
  RTB["ReasoningTimelineBlock\n(packages/ui/src/components/chat/message/parts/ReasoningPart.tsx)"]
  TOD["ToolOutputDialog\n(packages/ui/src/components/chat/message/ToolOutputDialog.tsx)"]

  CM --> MH
  CM --> MB
  MB --> UMB
  MB --> AMB
  UMB --> UTP
  AMB --> ATP
  AMB --> PG
  PG --> TP
  PG --> RP
  PG --> JB
  ATP --> MR
  ATP --> RTB
  RP --> RTB
  JB --> RTB
  CM -->|"lazyWithChunkRecovery"| TOD
```

Sources:  
[packages/ui/src/components/chat/ChatMessage.tsx:15-112](),  
[packages/ui/src/components/chat/message/MessageBody.tsx:4-55](),  
[packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx:9-25](),  
[packages/ui/src/components/chat/message/parts/ReasoningPart.tsx:99-108]()

---

## Turn Grouping System

OpenChamber groups related user and assistant messages into **turns** representing atomic conversational exchanges. This facilitates message sequencing, UI grouping, and rendering context.

### Data Model & React Context

| Entity               | Description                                                  | Location                                                     |
|----------------------|--------------------------------------------------------------|--------------------------------------------------------------|
| `TurnRecord`         | Represents a user-assistant exchange turn with messages and activities | [chat/lib/turns/types.ts:9-12]()                             |
| `TurnActivityRecord` | Individual assistant message parts like tool calls, reasoning, justifications | [chat/message/parts/ProgressiveGroup.tsx:4]()                |
| `TurnGroupingContext`| React context providing turn metadata and UI state for message rendering | [chat/message/MessageBody.tsx:10-12]()                      |

### Activity Classification

Assistant message parts are classified by the `kind` property in the turn activity records:

- **Tool parts (`kind: 'tool'`)**: Represent external/internal tool calls and outputs. Rendered by the `ToolPart` component.
- **Reasoning parts (`kind: 'reasoning'`)**: Represent LLM internal thought traces. Rendered by the `ReasoningPart` component.
- **Justification parts (`kind: 'justification'`)**: Provide textual explanations of tooling actions. Rendered by the `JustificationBlock` component.

The `ProgressiveGroup` component coordinates rendering these assistant activities in the sequence they were emitted, preserving logical and temporal order to avoid confusing interleavings or reorders.

```mermaid
graph LR
  NL["Assistant is thinking and using tools (Natural Language)"] --- CE["TurnActivityRecord\n(packages/ui/src/components/chat/lib/turns/types.ts)"]
  CE --> K1["kind: 'tool'"]
  CE --> K2["kind: 'reasoning'"]
  CE --> K3["kind: 'justification'"]
  
  K1 --> TP["ToolPart\n(packages/ui/src/components/chat/message/parts/ToolPart.tsx)"]
  K2 --> RP["ReasoningPart\n(packages/ui/src/components/chat/message/parts/ReasoningPart.tsx)"]
  K3 --> JB["JustificationBlock\n(packages/ui/src/components/chat/message/parts/JustificationBlock.tsx)"]
```

Sources:  
[packages/ui/src/components/chat/lib/turns/types.ts:1-16](),  
[packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx:4-25, 95-110]()

---

## `ChatMessage` and `MessageBody` Entry Points

### `ChatMessage` (packages/ui/src/components/chat/ChatMessage.tsx)

- Serves as the root React component for rendering each chat message.
- Determines the message role (`user`, `assistant`, or `system`) by `deriveMessageRole()`.
- Maintains sticky metadata for streaming/incremental message rendering, preserving stable role across updates.
- Tracks and manages expanded/collapsed UI state for detailed tool output panels with a bounded cache, evicting least recently used entries.
- Filters and normalizes message parts to hide non-visible parts.
- Delegates actual message content rendering to `MessageBody`.
- Lazily loads heavy or modal components such as `ToolOutputDialog` on demand to keep bundle size small.

### `MessageBody` (packages/ui/src/components/chat/message/MessageBody.tsx)

- Dispatches rendering strategies based on message role:
  - **User messages**: Renders textual content using `UserTextPart`, optionally truncating long text with collapse/expand UI. Supports inlined agent mentions and skill slash command links for interactive navigation.
  - **Assistant messages**: Delegates to `AssistantTextPart` for textual fragments with throttled streaming updates, and renders grouped activities (tools, reasonings, justifications) inside `ProgressiveGroup`.
- Supports displaying files associated with messages and various message-local UI decorations.

Sources:  
[packages/ui/src/components/chat/ChatMessage.tsx:15-112](),  
[packages/ui/src/components/chat/message/MessageBody.tsx:4-55](),  
[packages/ui/src/components/chat/message/parts/UserTextPart.tsx:23-65](),  
[packages/ui/src/components/chat/message/parts/AssistantTextPart.tsx:24-53]()

---

## Tool Execution and Diff Rendering (`ToolPart` & `ToolOutputDialog`)

### `ToolPart` (packages/ui/src/components/chat/message/parts/ToolPart.tsx)

- Renders individual tool calls and their outputs embedded within assistant messages.
- Handles all tool states: running, completed, errored, or cancelled with UI feedback.
- Displays elapsed runtime duration using a live timer component.
- Supports interactive expansion/collapse of detailed outputs.
- Uses dynamic/lazy imports for large dependencies:
  - Pierre's `PatchDiff` React component for diff rendering.
  - Shiki syntax highlighter for code rendering.
- Shows diff previews with syntax-highlighted patches or plaintext fallback while loading lazy dependencies.
- Specialized renderer functions in `toolRenderers.tsx` provide rich, domain-specific outputs for:
  - Grep search results
  - File glob listings
  - Web fetch summaries
  - JSON inspection (via `JsonTreeView` component)
  - Mermaid diagrams for complex visualizations
- Allows full output inspection in a modal dialog via `ToolOutputDialog`.

### `ToolOutputDialog` (packages/ui/src/components/chat/message/ToolOutputDialog.tsx)

- Modal dialog showing full tool output content.
- Supports:
  - Syntax-highlighted diffs using Pierre's `PatchDiff` for edit/write tool types.
  - Mermaid diagrams with interactive pan/zoom controls and copy/download buttons.
  - Highlighted shell/batch scripts and JSON outputs rendered via `WorkerHighlightedCode` and `JsonTreeView`.
- Intelligent content rendering chosen by tool type.
- Supports closing and toggling from the parent `ToolPart`.

```mermaid
graph TD
  NL["User Request: Show full file content"] --- Dialog["ToolOutputDialog\n(packages/ui/src/components/chat/message/ToolOutputDialog.tsx)"]
  Dialog --> R1["tool: 'read' → MarkdownRenderer\n(packages/ui/src/components/chat/MarkdownRendererImpl.tsx)"]
  Dialog --> R2["tool: 'edit' → PatchDiff\n(@pierre/diffs/react)"]
  Dialog --> R3["tool: 'bash' → WorkerHighlightedCode\n(packages/ui/src/components/code/WorkerHighlightedCode.tsx)"]
```

Sources:  
[packages/ui/src/components/chat/message/parts/ToolPart.tsx:29-71](),  
[packages/ui/src/components/chat/message/toolRenderers.tsx:1-25, 120-136](),  
[packages/ui/src/components/chat/message/ToolOutputDialog.tsx:1-151]()

---

## Reasoning and Justification Blocks

OpenChamber renders internal reasoning and justification steps from the assistant separately to enhance transparency.

- **`ReasoningPart`**:
  - Renders a reasoning activity part with a concise preview and optionally expanded full content.
  - Strips markdown formatting from the summary using helper utilities.
  - Displays via the reusable `ReasoningTimelineBlock` component with timing.
- **`JustificationBlock`**:
  - Wraps a `ReasoningTimelineBlock` with a header explicitly stating "Justification".
  - Provides textual explanations linked to a tooling action.

These components enable users to see assistant thought processes and explanations inline with tool invocations.

Sources:  
[packages/ui/src/components/chat/message/parts/ReasoningPart.tsx:41-116](),  
[packages/ui/src/components/chat/message/parts/JustificationBlock.tsx:25-35]()

---

## Markdown Renderer, Security, and Image Gallery

### `MarkdownRenderer` (packages/ui/src/components/chat/MarkdownRendererImpl.tsx)

- Parses assistant markdown message contents into safe, performant HTML.
- Features:
  - Syntax highlighting powered by Shiki in a dedicated Web Worker (`markdown-worker.ts`).
  - Mermaid diagram support via `beautiful-mermaid` with SVG and ASCII fallback rendering.
  - Interactive controls for Mermaid diagrams: copy, download, zoom in/out, reset.
  - Supports file path and reference detection in code blocks for clickable navigation to workspace files.
  - Security:
    - Escapes raw HTML from assistant markdown to inert visible text to prevent XSS attacks (`escapeRawMarkdownHtml` in `markdownSecurity.ts`).
    - Sanitizes output with DOMPurify and an allowlist for safe HTML tags, forbidding script/style and other dangerous elements.
    - Requires explicit confirmation before opening external or app links.
  - Supports theming with dynamic dark/light mode styling.
- Provides decorations such as image labels, disclosure icons, and code block line wrapping toggles.

### `MarkdownImageGallery` (packages/ui/src/components/chat/MarkdownImageGallery.tsx)

- Extracts image URLs from assistant markdown content using token scanning.
- Limits the number of displayed images to prevent UI overload.
- Supports local images served via OpenChamber HTTP asset endpoints or VSCode's file system bridges.
- Applies size and security checks for safety and performance.
- Renders an interactive gallery UI below assistant messages for browsing images referenced in the text.

Sources:  
[packages/ui/src/components/chat/MarkdownRendererImpl.tsx:1-184](),  
[packages/ui/src/components/chat/markdown/markdown-worker.ts:1-170](),  
[packages/ui/src/components/chat/markdown/markdownCore.ts:1-180](),  
[packages/ui/src/components/chat/MarkdownImageGallery.tsx:1-80]()

---

## Text Selection Menu

The `TextSelectionMenu` component is an interactive overlay shown when the user selects text in chat messages:

- Enables quoting selected text into the composer for follow-up questions or clarifications.
- Supports summarizing the selection into project notes with the small AI model.
- Calculates precise positioning near the selected content with fallback placements and mobile adjustments.
- Integrates state hooks from multiple stores managing session input, inline comment drafts, UI state, projects, and effective directories.
- Manages inline comment mode with auto-growing textareas, controlled focus, and overlay rectangle painting to highlight the quoted text fragment.
- Provides accessible keyboard and pointer interactions and maintains consistency during scroll and resize.

This enhances user interaction by facilitating context extraction and chat continuations from selections.

Sources:  
[packages/ui/src/components/chat/message/TextSelectionMenu.tsx:1-146]()

---

## Composer Architecture

The message composer is a rich, controlled editor based on CodeMirror 6 with custom extensions to support OpenChamber's chat and command semantics.

- **Custom Language Injection:** Includes tokenization for user mentions (`@agent`), slash commands (`/skill`), and snippet insertions (`#`) embedded into base markdown.
- **Range and Selection Management:** Utilities ensure Unicode normalization and newline conversion correctness upon text insertion.
- **Mobile/Desktop Selection:** Platform-specific extensions control native selection and cursor behavior for a smooth editing experience.
- **Integration with Chat State:** Supports inline comment drafts, slash command autocomplete, message context chips, and reactive state for input and selection.
- **Syntax Highlighting and Interaction:** Monospaced input for code blocks, path completions, and context chips are managed within this editor architecture.

This architecture guarantees high performance, robust editing, and seamless integration with message state and AI interaction features.

Sources:  
[packages/ui/src/components/chat/composer/editor/ComposerEditor.tsx:22-37](),  
[packages/ui/src/components/chat/composer/DOCUMENTATION.md:44-120]()

---

# Summary

OpenChamber’s message rendering pipeline is a multi-layered system delivering a rich, interactive chat UI with role- and content-specific dispatch. It blends user input, complex assistant output, tool calls, reasoning, and justifications with high performance and security. Intensive operations like syntax highlighting and diagram rendering are offloaded or lazily loaded to optimize responsiveness.

Security is enforced through strict markdown sanitization, raw HTML escaping, and requiring explicit action to open external/app links. User experience is enhanced with rich previews, an image gallery, selection-driven context capture, and a custom CodeMirror-based composer with advanced autocompletion.

This architecture forms the backbone of OpenChamber’s extensible chat interface tightly integrated with the OpenCode AI backend and tooling ecosystem.

---

# References

- [ChatMessage.tsx](packages/ui/src/components/chat/ChatMessage.tsx:1-170)  
- [MessageBody.tsx](packages/ui/src/components/chat/message/MessageBody.tsx:1-137)  
- [UserTextPart.tsx](packages/ui/src/components/chat/message/parts/UserTextPart.tsx:1-154)  
- [AssistantTextPart.tsx](packages/ui/src/components/chat/message/parts/AssistantTextPart.tsx)  
- [ToolPart.tsx](packages/ui/src/components/chat/message/parts/ToolPart.tsx:1-173)  
- [ProgressiveGroup.tsx](packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx:1-164)  
- [ReasoningPart.tsx](packages/ui/src/components/chat/message/parts/ReasoningPart.tsx:1-161)  
- [JustificationBlock.tsx](packages/ui/src/components/chat/message/parts/JustificationBlock.tsx)  
- [ToolOutputDialog.tsx](packages/ui/src/components/chat/message/ToolOutputDialog.tsx:1-151)  
- [MarkdownRendererImpl.tsx](packages/ui/src/components/chat/MarkdownRendererImpl.tsx:1-184)  
- [markdown-worker.ts](packages/ui/src/components/chat/markdown/markdown-worker.ts)  
- [MarkdownImageGallery.tsx](packages/ui/src/components/chat/MarkdownImageGallery.tsx:1-80)  
- [TextSelectionMenu.tsx](packages/ui/src/components/chat/message/TextSelectionMenu.tsx:1-146)  
- [ComposerEditor.tsx](packages/ui/src/components/chat/composer/editor/ComposerEditor.tsx:1-100)

---

# Appendix: Mermaid Diagrams Bridging Natural Language & Code Entities

## Turn Activity Classification: Natural Language to Code Entities

```mermaid
graph LR
  NL["User Message / Assistant Thought & Tools (Natural Language)"] --- CE["TurnActivityRecord\n(packages/ui/src/components/chat/lib/turns/types.ts)"]
  CE --> K1["Tool Activity (kind: 'tool')"]
  CE --> K2["Reasoning Activity (kind: 'reasoning')"]
  CE --> K3["Justification Activity (kind: 'justification')"]
  K1 --> TP["ToolPart\n(packages/ui/src/components/chat/message/parts/ToolPart.tsx)"]
  K2 --> RP["ReasoningPart\n(packages/ui/src/components/chat/message/parts/ReasoningPart.tsx)"]
  K3 --> JB["JustificationBlock\n(packages/ui/src/components/chat/message/parts/JustificationBlock.tsx)"]
```

## Tool Output Dialog Content Rendering: User Intent to Code Components

```mermaid
graph TD
  NL["User Request: Show full file content"] --- Dialog["ToolOutputDialog\n(packages/ui/src/components/chat/message/ToolOutputDialog.tsx)"]
  Dialog --> R1["Tool 'read' → MarkdownRenderer\n(packages/ui/src/components/chat/MarkdownRendererImpl.tsx)"]
  Dialog --> R2["Tool 'edit' → PatchDiff\n(@pierre/diffs/react)"]
  Dialog --> R3["Tool 'bash' → WorkerHighlightedCode\n(packages/ui/src/components/code/WorkerHighlightedCode.tsx)"]
```

Sources: Same as above citations.

---

