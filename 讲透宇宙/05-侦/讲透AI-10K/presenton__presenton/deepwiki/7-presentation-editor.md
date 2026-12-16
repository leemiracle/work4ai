<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 7 Presentation Editor · fetched 2026-11-19 -->

# Presentation Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The Presentation Editor is the interactive editing interface where users modify generated presentations. It provides real-time editing capabilities for text, images, and icons, along with undo/redo functionality, auto-save, and export options. The editor supports both manual editing and AI-assisted regeneration.

For information about the generation pipeline that creates presentations, see [Presentation Generation](#5). For template rendering details, see [Template System](#6). For export functionality specifics, see [Export & Conversion](#8).

---

## Editor Architecture

The Presentation Editor is composed of three main layers: the UI component layer (`PresentationPage`, `Header`, `SidePanel`), the editing layer (`TiptapTextReplacer`, `EditableLayoutWrapper`, `ImageEditor`, `IconsEditor`), and the state management layer (Redux `presentationGeneration` slice with `undoRedo` slice).

### System Component Map

The following diagram maps high-level editor features to their corresponding code entities, bridging the gap between natural language concepts and the "Code Entity Space".

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["User Interface"]
        TextEdit["Text Editing"]
        AssetEdit["Image/Icon Editing"]
        History["Undo/Redo"]
        AIChat["AI Chat Assistant"]
    end

    subgraph "Code Entity Space"
        PresentationPage["PresentationPage.tsx"]
        TiptapReplacer["TiptapTextReplacer.tsx"]
        EditableWrapper["EditableLayoutWrapper.tsx"]
        UndoRedoHook["usePresentationUndoRedo.ts"]
        ChatComponent["Chat.tsx"]
        ChatService["PresentationChatService.py"]
    end

    UI --- PresentationPage
    TextEdit --- TiptapReplacer
    AssetEdit --- EditableWrapper
    History --- UndoRedoHook
    AIChat --- ChatComponent
    ChatComponent --- ChatService
```
**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:1-191](), [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:1-370](), [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:1-471]()

---

## Component Hierarchy

### PresentationPage

The `PresentationPage` component is the root component that orchestrates the entire editor interface. It manages presentation state, slide navigation, and rendering modes (edit vs. presentation).

| Responsibility | Implementation |
|----------------|----------------|
| **State Initialization** | Fetches presentation data via `usePresentationData` hook [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:47-51]() |
| **Streaming Support** | Handles real-time generation updates via `usePresentationStreaming` [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:68-74]() |
| **Auto-Save** | Debounced auto-save every 2 seconds via `useAutoSave` [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:41-44]() |
| **Undo/Redo** | Initializes history tracking via `usePresentationUndoRedo` [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:76-76]() |
| **Mode Switching** | Toggles between edit and presentation modes [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:91-102]() |

**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:1-191]()

---

### SidePanel and Slide Navigation

The `SidePanel` provides a thumbnail view of all slides and supports drag-and-drop reordering using `@dnd-kit`. It also houses the AI Chat interface as a primary interaction tab.

```mermaid
graph LR
    subgraph "SidePanel.tsx"
        DndContext["DndContext"]
        SortableSlide["SortableSlide"]
        ChatTab["Chat Tab"]
    end

    subgraph "Redux Store"
        setPresentationData["setPresentationData()"]
        addNewSlide["addNewSlide()"]
    end

    DndContext -- "onDragEnd" --> handleDragEnd["handleDragEnd()"]
    handleDragEnd -- "reorder array" --> setPresentationData
    ChatTab -- "renders" --> Chat["Chat.tsx"]
```
**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:81-113](), [servers/nextjs/store/slices/presentationGeneration.ts:81-83]()

---

## Text Editing System

The text editing system uses a two-component architecture: `TiptapTextReplacer` (DOM processor) and `TiptapText` (rich text editor). It dynamically identifies text nodes in the rendered template and maps them to the presentation data structure.

For details, see [Text Editing](#7.2).

**Sources:** [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:1-370]()

---

## Image and Icon Editing

The editor provides a robust asset management system. `EditableLayoutWrapper` resolves DOM elements to their underlying data paths in the presentation state using `findBestDataPath`.

- **ImageEditor**: Provides tabs for AI Generation, Upload, and Properties (cropping/focus) [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:1-620]().
- **IconsEditor**: Allows searching and replacing SVG icons within the presentation layout.

For details, see [Image & Icon Editing](#7.3).

**Sources:** [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:1-620](), [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:1-471]()

---

## AI Chat and Assistance

The editor features a sophisticated AI Chat interface that allows users to modify the presentation through natural language.

### AI Chat Architecture
The system uses a tool-calling pattern where the LLM can interact with the presentation data.

```mermaid
graph TD
    subgraph "Frontend"
        ChatUI["Chat.tsx"]
        MsgAPI["POST /chat/message"]
    end

    subgraph "Backend Service Layer"
        ChatService["PresentationChatService.py"]
        Mem0["Mem0 Memory Integration"]
        Tools["Presentation Tools"]
    end

    ChatUI --> MsgAPI
    MsgAPI --> ChatService
    ChatService --> Mem0
    ChatService --> Tools
    
    Tools -- "getPresentationOutline" --> DB["Database"]
    Tools -- "saveSlide" --> DB
```

For details on tool-calling and memory integration, see [AI Chat Interface](#7.7). For prompt-based slide editing, see [AI-Assisted Editing](#7.6).

**Sources:** [servers/fastapi/services/presentation_chat_service.py:1-200](), [servers/nextjs/app/(presentation-generator)/presentation/components/Chat.tsx:1-150]()

---

## State Management and Undo/Redo

The `presentationGeneration` Redux slice is the single source of truth for the editor. It tracks all modifications to slides, layouts, and assets.

- **History Tracking**: The `undoRedo` slice captures snapshots of the presentation state [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:76-76]().
- **Auto-Save**: The system periodically persists the Redux state to the backend database [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:41-44]().

For details, see [State Management](#7.4) and [Undo/Redo System](#7.5).

**Sources:** [servers/nextjs/store/slices/presentationGeneration.ts:1-400]()

---

## Child Pages

- [Editor Interface](#7.1) — Detailed breakdown of `PresentationPage`, `SidePanel`, and `Header`.
- [Text Editing](#7.2) — Deep dive into `TiptapTextReplacer` and `dataPath` resolution.
- [Image & Icon Editing](#7.3) — Workflows for `ImageEditor`, `IconsEditor`, and asset persistence.
- [State Management](#7.4) — Detailed explanation of the Redux slice and nested state updates.
- [Undo/Redo System](#7.5) — Implementation of history tracking and state restoration.
- [AI-Assisted Editing](#7.6) — How prompts are used to regenerate and modify slide content.
- [AI Chat Interface](#7.7) — Guide to the tool-calling system, `PresentationChatService`, and mem0 memory integration.

---

