<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · extra page AI Toolbar Extensions · fetched 2026-11-19 -->

# AI Toolbar Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/keywords.rs](src-tauri/src/keywords.rs)
- [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx](src/app/core/main/editor/markdown/ai-suggestion-floating.tsx)
- [src/app/core/main/editor/markdown/bubble-menu.tsx](src/app/core/main/editor/markdown/bubble-menu.tsx)
- [src/app/core/main/editor/markdown/md-editor-wrapper.tsx](src/app/core/main/editor/markdown/md-editor-wrapper.tsx)
- [src/app/core/main/editor/markdown/tiptap-editor.tsx](src/app/core/main/editor/markdown/tiptap-editor.tsx)
- [src/hooks/use-toolbar-shortcuts.ts](src/hooks/use-toolbar-shortcuts.ts)
- [src/lib/ai/description.ts](src/lib/ai/description.ts)
- [src/lib/ai/rewrite.ts](src/lib/ai/rewrite.ts)
- [src/lib/ai/sanitize.ts](src/lib/ai/sanitize.ts)
- [src/lib/ai/translate.ts](src/lib/ai/translate.ts)
- [src/lib/emitter.ts](src/lib/emitter.ts)
- [src/lib/toolbar-shortcuts.ts](src/lib/toolbar-shortcuts.ts)

</details>



This document covers the AI-powered toolbar extensions that enhance the markdown editor in NoteGen's Writing Module. These extensions provide intelligent text manipulation capabilities through integration with various AI models and services, primarily utilizing the Tiptap editor framework.

The AI toolbar extensions consist of two main categories: persistent custom toolbar tools and contextual bubble menus that appear on text selection. For general markdown editor functionality, see [Markdown Editor (3.2.2)](). For AI service configuration, see [AI Service Architecture (4.1)]().

## System Architecture

The AI toolbar extensions are integrated into the `TipTapEditor` component and communicate via a centralized event emitter system.

### Component Structure

```mermaid
graph TB
    subgraph EditorModule["TipTapEditor Component"]
        TiptapCore["Tiptap Editor Instance"]
        BubbleMenu["BubbleMenu"]
        AISuggestion["AISuggestionFloating"]
        SlashCommand["SlashCommand"]
    end
    
    subgraph ToolbarExtensions["Toolbar Extensions"]
        Continue["toolbar-continue"]
        Translation["toolbar-translation"]
        Mark["toolbar-mark"]
    end
    
    subgraph BubbleMenuActions["Bubble Menu Actions"]
        Polish["onAIPolish"]
        Concise["onAIConcise"]
        Expand["onAIExpand"]
        Translate["onAITranslate"]
    end
    
    subgraph AIServices["AI Library (src/lib/ai/*)"]
        fetchAiPolishStream["fetchAiPolishStream"]
        fetchAiTranslateStream["fetchAiTranslateStream"]
        fetchCompletionStream["fetchCompletionStream"]
    end
    
    subgraph EventSystem["Event System (mitt)"]
        emitter["emitter"]
    end
    
    TiptapCore --> BubbleMenu
    TiptapCore --> AISuggestion
    
    emitter -- "trigger" --> Continue
    emitter -- "trigger" --> Translation
    
    BubbleMenuActions --> AIServices
    AIServices -- "stream" --> AISuggestion
    AISuggestion -- "insert" --> TiptapCore
```

Sources: [src/app/core/main/editor/markdown/tiptap-editor.tsx:41-53](), [src/lib/emitter.ts:67-71](), [src/app/core/main/editor/markdown/bubble-menu.tsx:40-56]()

### Data Flow: AI Rewrite Pipeline

The rewrite pipeline (Polish, Concise, Expand) follows a streaming data flow from the AI provider to a floating suggestion UI before final insertion into the document.

```mermaid
graph LR
    subgraph UI["User Interface"]
        Selection["Text Selection"]
        BubbleBtn["Bubble Menu Button"]
    end
    
    subgraph Logic["AI Logic"]
        RewriteFn["fetchAiPolishStream (rewrite.ts)"]
        Processor["createAiStreamContentProcessor (sanitize.ts)"]
    end
    
    subgraph Feedback["Visual Feedback"]
        FloatingUI["AISuggestionFloating"]
        Thinking["Thinking Content"]
    end
    
    Selection --> BubbleBtn
    BubbleBtn --> RewriteFn
    RewriteFn --> Processor
    Processor -- "onThinkingUpdate" --> Thinking
    Processor -- "onChunk" --> FloatingUI
    FloatingUI -- "Apply" --> Editor["Tiptap Editor"]
```

Sources: [src/lib/ai/rewrite.ts:123-147](), [src/lib/ai/sanitize.ts:75-82](), [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:136-164]()

## Contextual Bubble Menu

The `BubbleMenu` appears when text is selected, offering formatting and AI-powered transformations.

### AI Rewrite Tools
The bubble menu provides three primary rewrite functions via `src/lib/ai/rewrite.ts`:
*   **Polish**: Improves prose quality while preserving meaning. [src/lib/ai/rewrite.ts:123-128]()
*   **Concise**: Shortens text to be more brief. [src/lib/ai/rewrite.ts:205-210]()
*   **Expand**: Adds detail and elaboration. [src/lib/ai/rewrite.ts:287-292]()

### Translation Submenu
The translation tool supports a list of popular languages and custom language input.
*   **Logic**: Uses `fetchAiTranslateStream` to stream the translation. [src/lib/ai/translate.ts:40-46]()
*   **UI**: Includes a nested menu for language selection (`POPULAR_LANGUAGES`). [src/app/core/main/editor/markdown/bubble-menu.tsx:28-38]()
*   **Prompting**: Instructs the AI to maintain original formatting and markdown syntax. [src/lib/ai/translate.ts:54-55]()

## AI Suggestion & Streaming

The `AISuggestionFloating` component manages the state of AI-generated content before it is committed to the editor.

### Features
*   **Thinking Process**: Displays the AI's "reasoning" or "thinking" tokens (e.g., from DeepSeek or similar models) in an expandable section. [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:64-65]()
*   **Sanitization**: Uses `createAiStreamContentProcessor` to separate `<think>` tags from the actual output content. [src/lib/ai/sanitize.ts:75-80]()
*   **Positioning**: Calculates its coordinates based on the editor's scroll container and the text selection bounds. [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:29-55]()
*   **Abort Support**: Allows users to terminate a stream mid-generation via an `AbortController`. [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:66-82]()

Sources: [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:1-220](), [src/lib/ai/sanitize.ts:1-148]()

## Toolbar & Shortcut Integration

AI features are also accessible via global shortcuts and the main application toolbar.

### Shortcut Resolution
The system maps numeric shortcuts (e.g., `Alt+1`, `Cmd+2`) to toolbar items based on the user's configuration.
*   **Platform Detection**: Adjusts modifiers between `metaKey` (macOS) and `altKey` (Windows/Linux). [src/hooks/use-toolbar-shortcuts.ts:15-28]()
*   **Event Dispatch**: Emits events like `toolbar-shortcut-recording` or `toolbar-continue` based on the configured order. [src/hooks/use-toolbar-shortcuts.ts:40-54]()

### Key AI Toolbar Events
| Event | Function | Source |
| :--- | :--- | :--- |
| `toolbar-continue` | Triggers AI completion from the current cursor. | [src/lib/emitter.ts:68]() |
| `toolbar-translation` | Opens the translation interface. | [src/lib/emitter.ts:70]() |
| `toolbar-mark` | Opens the mark insertion panel. | [src/lib/emitter.ts:67]() |
| `toolbar-question` | Triggers a contextual AI query. | [src/lib/emitter.ts:69]() |

Sources: [src/hooks/use-toolbar-shortcuts.ts:1-90](), [src/lib/toolbar-shortcuts.ts:12-35](), [src/lib/emitter.ts:67-71]()

## Implementation Patterns

### Streaming Processor Pattern
To handle modern LLMs that output reasoning tags, NoteGen uses a lookback-buffer strategy:
1.  **Buffer**: `STREAM_LOOKBACK` (32 characters) is used to detect partial tags like `<thi`. [src/lib/ai/sanitize.ts:1-3]()
2.  **Separation**: The processor identifies content inside `<think>` tags and routes it to `onThinkingUpdate`, while other text goes to `onChunk`. [src/lib/ai/sanitize.ts:82-132]()
3.  **Finalization**: `flush()` ensures any remaining text in the buffer is emitted when the stream ends. [src/lib/ai/sanitize.ts:134-147]()

### Editor Interaction Pattern
When an AI suggestion is "Accepted":
1.  The `AISuggestionFloating` component calls `editor.chain()`.
2.  It deletes the original selection (if any).
3.  It inserts the `suggestedText`.
4.  It focuses the editor.

Sources: [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:210-218]()

---

