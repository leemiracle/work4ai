<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · extra page Mark System · fetched 2026-11-19 -->

# Mark System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/chat/image-attachments.tsx](src/app/core/main/chat/image-attachments.tsx)
- [src/app/core/main/editor/editor-layout.tsx](src/app/core/main/editor/editor-layout.tsx)
- [src/app/core/main/editor/image/image-editor.tsx](src/app/core/main/editor/image/image-editor.tsx)
- [src/app/core/main/editor/markdown/markdown-paragraph.ts](src/app/core/main/editor/markdown/markdown-paragraph.ts)
- [src/app/core/main/mark/control-scan.tsx](src/app/core/main/mark/control-scan.tsx)
- [src/app/core/main/mark/image-gallery.tsx](src/app/core/main/mark/image-gallery.tsx)
- [src/app/core/main/mark/mark-item.tsx](src/app/core/main/mark/mark-item.tsx)
- [src/app/core/main/mark/mark-open-path.ts](src/app/core/main/mark/mark-open-path.ts)
- [src/components/image-viewer.tsx](src/components/image-viewer.tsx)
- [src/components/photo-preview-provider.tsx](src/components/photo-preview-provider.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/db/marks.ts](src/db/marks.ts)
- [src/lib/mark-to-markdown.ts](src/lib/mark-to-markdown.ts)
- [src/lib/ocr.ts](src/lib/ocr.ts)
- [src/lib/pdf.ts](src/lib/pdf.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/tag.ts](src/stores/tag.ts)

</details>



## Purpose and Scope

The Mark System is a core component of NoteGen's Recording Module that enables users to capture, organize, and manage various types of information snippets ("marks"). It provides functionality for recording different types of content (screenshots, text, images, links, audio, and files) with associated metadata, organizing them with tags, and supporting operations like updating, deleting, and restoring. The system features deep AI integration for OCR, Visual Language Models (VLM), and Speech-to-Text (STT) to automatically generate descriptions and searchable content from media.

## Mark System Architecture

The Mark System follows a modular architecture pattern with clear separation between data storage, state management, and UI components.

```mermaid
graph TD
    subgraph "Mark System Components [Frontend Space]"
        MS["useMarkStore (src/stores/mark.ts)"]
        MC["ControlScan / ControlImage / ControlText"]
        MI["MarkWrapper (src/app/core/main/mark/mark-item.tsx)"]
        MT["MarkToolbar"]
    end
    
    subgraph "Database Layer [Data Space]"
        MD["marks.ts DB Functions (src/db/marks.ts)"]
        DB[("SQLite 'marks' table")]
    end
    
    subgraph "Processing & Storage"
        AI["AI Service (OCR/VLM/STT)"]
        FS["File System (AppData/screenshot, AppData/image, AppData/recordings)"]
    end
    
    MI -->|"Displays"| MS
    MS -->|"CRUD Operations"| MD
    MD -->|"SQL Queries"| DB
    MC -->|"Creates marks via insertMark()"| MD
    MT -->|"Contains"| MC
    
    MS -->|"Uses for descriptions"| AI
    MD -->|"Manages assets"| FS
```

Sources: [src/stores/mark.ts:129-234](), [src/db/marks.ts:83-113](), [src/app/core/main/mark/mark-item.tsx:150-170]()

## Data Model

### Mark Schema

The Mark System stores data in a SQLite table called `marks`.

```mermaid
erDiagram
    marks {
        integer id PK "Primary Key"
        integer tagId FK "Tag reference"
        text type "scan | text | image | link | file | recording | todo"
        text content "Extracted text or main content"
        text url "Resource path or URL"
        text desc "AI-generated or manual description"
        integer deleted "Trash flag (0/1)"
        integer createdAt "Timestamp"
    }
```

Sources: [src/db/marks.ts:6-15](), [src/db/marks.ts:101-112]()

### Mark Types and Asset Mapping

The system handles local assets by mapping the `url` field to specific subdirectories within the application's data directory.

| Type | Description | Visual Indicator | Local Path Mapping |
|------|-------------|------------------|--------------------|
| `scan` | Screenshots with OCR/VLM | Cyan Badge | `screenshot/{filename}` |
| `text` | Plain text snippets | Lime Badge | N/A (DB only) |
| `image` | Uploaded images | Fuchsia Badge | `image/{filename}` |
| `link` | Hyperlinks | Blue Badge | N/A (DB only) |
| `file` | Document content | Orange Badge | N/A (DB only) |
| `recording` | Audio notes with STT | Purple Badge | `recordings/{filename}` |
| `todo` | Task items | Priority Dot | N/A (DB only) |

Sources: [src/db/marks.ts:34-55](), [src/app/core/main/mark/mark-item.tsx:40-41]()

## State Management

The `useMarkStore` (Zustand) manages the application's reactive state for marks, including filters, view modes, and an asynchronous processing queue.

### Processing Queue (`MarkQueue`)

When media (images, audio) is processed, it enters a queue to track background AI tasks (OCR, VLM, STT).

```typescript
export interface MarkQueue {
  queueId: string
  tagId: number
  type: Mark["type"]
  progress: string // e.g., "OCR", "AI Analysis"
  startTime: number
}
```

Sources: [src/stores/mark.ts:17-23](), [src/stores/mark.ts:178-207]()

### Filters and View Modes

Users can filter marks by type, time, and search queries. These settings are persisted to `store.json`.
- **View Modes**: `list`, `compact`, `cards`.
- **Time Presets**: `all`, `today`, `last7Days`, `last30Days`.

Sources: [src/stores/mark.ts:25-50](), [src/stores/mark.ts:107-118]()

## AI Processing Workflows

### Screenshot & Image Workflow (OCR/VLM)

The `ControlScan` component orchestrates screenshot capture and AI analysis.

```mermaid
sequenceDiagram
    participant UI as ControlScan (Frontend)
    participant Rust as main.rs (Backend)
    participant AI as AI Service (VLM/OCR)
    participant DB as marks.ts
    
    UI->>Rust: invoke("screenshot")
    Rust-->>UI: ScreenshotImage path
    UI->>UI: Cropper.js (User selects area)
    UI->>DB: insertMark() [Save local PNG]
    
    alt if primaryImageMethod == 'vlm'
        UI->>AI: fetchAiDescByImage(base64)
    else if primaryImageMethod == 'ocr'
        UI->>AI: ocr(path) via Tesseract.js
        UI->>AI: fetchAiDesc(text)
    end
    
    AI-->>UI: Generated Content/Description
    UI->>DB: updateMark(id, content, desc)
```

Sources: [src/app/core/main/mark/control-scan.tsx:85-150](), [src/lib/ocr.ts:5-24](), [src/lib/ai/description.ts:1-20]()

### Audio Recording Workflow (STT)

Audio is recorded and then transcribed using the configured STT model (e.g., OpenAI Whisper).

1. **Capture**: Audio is saved to the `recordings/` directory.
2. **Transcription**: The `transcribeRecording` function is called.
3. **Storage**: The transcription is stored in the `content` field, while the file path is in `url`.

Sources: [src/app/core/main/mark/mark-item.tsx:39-43](), [src/db/marks.ts:92-95]()

## UI and Management

### Mark Item Components

- **`MarkWrapper`**: The primary renderer for a mark in the list. It handles conditional rendering based on `mark.type` and provides the checkbox for multi-select mode. [src/app/core/main/mark/mark-item.tsx:150-170]()
- **`DetailViewer`**: A `Sheet` (drawer) component that allows full-screen viewing and editing of mark content and descriptions. [src/app/core/main/mark/mark-item.tsx:77-145]()
- **`ImageGallery`**: A specialized view that groups image-type marks without text content into a collapsible grid. [src/app/core/main/mark/image-gallery.tsx:178-216]()

### Management Operations

The system supports standard CRUD and advanced organization:
- **Trash System**: Marks are soft-deleted (`deleted: 1`) and can be restored or permanently purged. [src/db/marks.ts:157-178]()
- **Batch Operations**: Users can select multiple marks to move them to a different tag or delete them in bulk. [src/stores/mark.ts:210-233]()
- **Path Resolution**: `getMarkOpenAction` determines how to open the source file or containing folder using the Tauri `opener` plugin. [src/app/core/main/mark/mark-open-path.ts:129-145]()

Sources: [src/app/core/main/mark/mark-item.tsx:210-250](), [src/db/marks.ts:200-212]()

## Synchronization

Marks are synchronized as a JSON file (`marks.json`) stored in a hidden `.data` folder on the configured remote platform (GitHub, Gitee, GitLab, Gitea, S3, or WebDAV).

1. **Upload**: `uploadMarks()` fetches all records from SQLite, serializes them, and pushes to the remote. [src/stores/mark.ts:125-127]()
2. **Download**: `downloadMarks()` retrieves the remote JSON and performs a bulk `insertMarks()` or `updateMarks()` to reconcile the local database. [src/stores/mark.ts:126-127]()

Sources: [src/stores/mark.ts:2-10](), [src/components/title-bar-toolbars/sync-toggle.tsx:108-160]()

---

