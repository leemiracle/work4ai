<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · extra page Markdown Editor · fetched 2026-11-19 -->

# Markdown Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/chat/onboarding-typing.ts](src/app/core/main/chat/onboarding-typing.ts)
- [src/app/core/main/editor/empty-state-actions.ts](src/app/core/main/editor/empty-state-actions.ts)
- [src/app/core/main/editor/empty-state.tsx](src/app/core/main/editor/empty-state.tsx)
- [src/app/core/main/editor/markdown/md-editor-wrapper.tsx](src/app/core/main/editor/markdown/md-editor-wrapper.tsx)
- [src/app/core/main/editor/markdown/outline.tsx](src/app/core/main/editor/markdown/outline.tsx)
- [src/app/core/main/editor/markdown/slash-command/suggestion.tsx](src/app/core/main/editor/markdown/slash-command/suggestion.tsx)
- [src/app/core/main/editor/markdown/style.css](src/app/core/main/editor/markdown/style.css)
- [src/app/core/main/editor/markdown/tiptap-editor.tsx](src/app/core/main/editor/markdown/tiptap-editor.tsx)
- [src/app/core/main/editor/tab-bar.tsx](src/app/core/main/editor/tab-bar.tsx)
- [src/app/core/main/file/index.tsx](src/app/core/main/file/index.tsx)
- [src/app/core/setting/editor/outline.tsx](src/app/core/setting/editor/outline.tsx)
- [src/app/core/setting/editor/page.tsx](src/app/core/setting/editor/page.tsx)
- [src/app/core/setting/editor/show-undo-redo.tsx](src/app/core/setting/editor/show-undo-redo.tsx)
- [src/components/ui/diff-viewer.tsx](src/components/ui/diff-viewer.tsx)
- [src/lib/agent/react-diff-helpers.ts](src/lib/agent/react-diff-helpers.ts)
- [src/lib/editor-layout-styles.ts](src/lib/editor-layout-styles.ts)
- [src/lib/emitter.ts](src/lib/emitter.ts)
- [src/lib/is-editable-keyboard-target.ts](src/lib/is-editable-keyboard-target.ts)
- [src/lib/outline-preferences.ts](src/lib/outline-preferences.ts)
- [src/lib/outline-styles.ts](src/lib/outline-styles.ts)

</details>



## Purpose and Scope

The Markdown Editor is the core editing component of NoteGen's Writing Module. It provides a structured document editing system based on the **TipTap** framework (migrated from Vditor), featuring AI-powered inline completion, a responsive toolbar, document outline navigation, and an event-driven architecture. The editor handles markdown persistence, image management, and real-time AI assistance within a Tauri-based desktop environment.

---

## Component Architecture

The editor is structured as a wrapper-based architecture where `MdEditor` (the container) manages file loading and lifecycle, while `TipTapEditor` handles the rendering and editing logic.

### Editor Hierarchy and Dependencies

```mermaid
graph TB
    MdEditor["MdEditor Wrapper<br/>(md-editor-wrapper.tsx)"]
    
    subgraph "Core Editor"
        TipTapEditor["TipTapEditor Component<br/>(tiptap-editor.tsx)"]
        useEditor["useEditor Hook<br/>(Tiptap Core)"]
    end
    
    subgraph "Feature Extensions"
        SlashCommand["SlashCommand<br/>(suggestion.tsx)"]
        Outline["Outline Component<br/>(outline.tsx)"]
        AiSuggestion["AISuggestion<br/>(ai-suggestion.tsx)"]
        Mermaid["MermaidDiagram<br/>(mermaid-extension.ts)"]
        Math["MathExtension<br/>(math-extension.ts)"]
    end
    
    subgraph "State & Events"
        ArticleStore["useArticleStore<br/>(article.ts)"]
        Emitter["Emitter<br/>(emitter.ts)"]
        SettingStore["useSettingStore<br/>(setting.ts)"]
    end
    
    MdEditor --> TipTapEditor
    TipTapEditor --> useEditor
    TipTapEditor --> SlashCommand
    TipTapEditor --> Outline
    TipTapEditor --> AiSuggestion
    TipTapEditor --> Emitter
    TipTapEditor --> ArticleStore
    TipTapEditor --> SettingStore
    useEditor --> Mermaid
    useEditor --> Math
```

**Sources:** [src/app/core/main/editor/markdown/md-editor-wrapper.tsx:1-47](), [src/app/core/main/editor/markdown/tiptap-editor.tsx:1-71]()

---

## Editor Initialization and Content Flow

The initialization process involves loading content from the file system or cache and mounting the TipTap instance with a suite of extensions.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Wrapper as MdEditor Wrapper
    participant Store as ArticleStore
    participant FS as @tauri-apps/plugin-fs
    participant Editor as TipTapEditor
    
    Wrapper->>Store: Check activeFilePath
    Wrapper->>FS: readTextFile(path)
    FS-->>Wrapper: markdown content
    Wrapper->>Editor: Pass initialContent
    Editor->>Editor: useEditor() with Extensions
    Note over Editor: StarterKit, Markdown, Math, Mermaid,<br/>SlashCommand, SearchAndReplace
    Editor-->>Wrapper: onEditorReady(editor)
    Wrapper->>Wrapper: setIsLoading(false)
```

**Key Extensions:**
*   **Markdown:** Handles the conversion between TipTap's JSON structure and Markdown strings [src/app/core/main/editor/markdown/tiptap-editor.tsx:21-21]().
*   **PasteMarkdown:** A custom extension that uses heuristics (`looksLikeMarkdown`) to detect if pasted text should be parsed as markdown [src/app/core/main/editor/markdown/tiptap-editor.tsx:76-135]().
*   **Lowlight:** Provides syntax highlighting for code blocks [src/app/core/main/editor/markdown/tiptap-editor.tsx:20-20]().
*   **UniqueId:** Assigns IDs to nodes for stable tracking [src/app/core/main/editor/markdown/tiptap-editor.tsx:23-23]().

**Sources:** [src/app/core/main/editor/markdown/md-editor-wrapper.tsx:154-185](), [src/app/core/main/editor/markdown/tiptap-editor.tsx:3-30]()

---

## AI-Powered Editing System

The editor integrates deeply with AI services for content generation, polishing, and completion.

### AI Completion and Streaming

The editor uses a streaming architecture to insert AI-generated text in real-time. It supports "Continue", "Polish", "Concise", and "Translate" operations.

```mermaid
graph LR
    subgraph "Trigger"
        Slash["Slash Command"]
        Toolbar["Toolbar Extension"]
        Emitter["Emitter Event"]
    end
    
    subgraph "AI Pipeline"
        Fetch["fetchCompletionStream<br/>(completion.ts)"]
        Stream["Streaming Response"]
    end
    
    subgraph "Editor Insertion"
        Insert["editor.commands.insertContent"]
        Diff["react-diff-helpers.ts<br/>replaceLinesInRange"]
    end
    
    Trigger --> Fetch
    Fetch --> Stream
    Stream --> Insert
    Stream --> Diff
```

**Key Implementation Details:**
*   **Slash Commands:** Typing `/` triggers a suggestion menu for AI actions like "Continue" [src/app/core/main/editor/markdown/slash-command/suggestion.tsx:214-221]().
*   **Streaming State:** The `editor-ai-streaming` event notifies the UI to show loading states or termination buttons [src/lib/emitter.ts:37-37]().
*   **Diffing:** For "Polish" or "Rewrite" tasks, the system uses `replaceLinesInRange` to apply changes precisely [src/app/core/main/editor/markdown/tiptap-editor.tsx:40-40]().

**Sources:** [src/app/core/main/editor/markdown/tiptap-editor.tsx:49-53](), [src/app/core/main/editor/markdown/slash-command/suggestion.tsx:32-61](), [src/lib/emitter.ts:81-108]()

---

## Responsive Toolbar and UI Controls

The editor UI adapts to both desktop and mobile environments, providing contextual controls.

### Desktop vs. Mobile Interface

| Feature | Desktop Implementation | Mobile Implementation |
| :--- | :--- | :--- |
| **Toolbar** | Fixed/Floating top toolbar | `MobileEditorContextBar` at bottom [src/app/core/main/editor/markdown/tiptap-editor.tsx:64-64]() |
| **Outline** | Side panel (Left/Right) [src/lib/outline-styles.ts:4-17]() | Bottom Drawer [src/app/core/main/editor/markdown/outline.tsx:9-13]() |
| **Menu** | Bubble Menu on selection [src/app/core/main/editor/markdown/tiptap-editor.tsx:41-41]() | `MobileEditorMoreSheet` [src/app/core/main/editor/markdown/tiptap-editor.tsx:65-65]() |

### Document Outline Navigation

The `Outline` component extracts headings from the TipTap document and synchronizes the active heading with the scroll position.

```mermaid
graph TD
    Doc["editor.state.doc"]
    Extract["extractHeadings()"]
    Scroll["Scroll Event"]
    Active["findActiveHeadingByScroll()"]
    UI["Render OutlineItems"]
    
    Doc --> Extract
    Extract --> UI
    Scroll --> Active
    Active --> UI
```

**Sources:** [src/app/core/main/editor/markdown/outline.tsx:136-161](), [src/app/core/main/editor/markdown/outline.tsx:223-260]()

---

## Event-Driven Architecture

The editor communicates with the rest of the application via a global `emitter`. This allows external modules (like the Chat Agent or File Manager) to manipulate the editor without direct coupling.

### Global Editor Events

| Event Name | Purpose | Source |
| :--- | :--- | :--- |
| `editor-get-content` | Requests the current markdown, text, and word count | [src/lib/emitter.ts:112-112]() |
| `editor-insert` | Inserts content at the current cursor position | [src/lib/emitter.ts:113-113]() |
| `editor-replace` | Replaces a specific range or line with new content | [src/lib/emitter.ts:119-128]() |
| `editor-undo-redo-changed` | Notifies UI to update Undo/Redo button states | [src/lib/emitter.ts:118-118]() |
| `sync-content-updated` | Updates editor content after a Git pull | [src/lib/emitter.ts:51-51]() |

**Sources:** [src/lib/emitter.ts:110-131](), [src/app/core/main/editor/tab-bar.tsx:226-248]()

---

## Image Management and Assets

Images are handled via the `handleImageUpload` utility, which supports local workspace storage and Tauri asset protocol resolution.

1.  **Paste/Drop:** Images pasted into the editor trigger `handleImageUpload` [src/app/core/main/editor/markdown/tiptap-editor.tsx:34-34]().
2.  **Path Resolution:** Markdown paths (e.g., `./assets/img.png`) are resolved to full system paths using `resolveImagePathFromMarkdown` [src/app/core/main/editor/markdown/tiptap-editor.tsx:37-37]().
3.  **Asset Protocol:** Tauri's `convertFileSrc` (wrapped in `convertImageByWorkspace`) converts local paths to `asset://` URLs for rendering in the webview [src/app/core/main/editor/markdown/tiptap-editor.tsx:36-36]().

**Sources:** [src/app/core/main/editor/markdown/tiptap-editor.tsx:34-37](), [src/app/core/main/editor/markdown/tiptap-editor.tsx:58-58]()

---

## Settings and Customization

Editor behavior is controlled via `useSettingStore` and the `EditorSettingPage`.

*   **Centered Content:** Adjusts the editor width for a focused writing experience [src/lib/editor-layout-styles.ts:17-19]().
*   **Undo/Redo Visibility:** Toggles the display of history controls in the tab bar [src/app/core/setting/editor/show-undo-redo.tsx:1-10]().
*   **Outline Preferences:** Users can toggle the outline and choose its position (Left/Right) [src/app/core/setting/editor/outline.tsx:1-10]().

**Sources:** [src/app/core/setting/editor/page.tsx:10-21](), [src/lib/outline-preferences.ts:1-15]()

---

