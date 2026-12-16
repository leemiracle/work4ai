<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · extra page Clipboard Integration · fetched 2026-11-19 -->

# Clipboard Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/chat/image-attachments.tsx](src/app/core/main/chat/image-attachments.tsx)
- [src/app/core/main/editor/editor-layout.tsx](src/app/core/main/editor/editor-layout.tsx)
- [src/app/core/main/editor/image/image-editor.tsx](src/app/core/main/editor/image/image-editor.tsx)
- [src/app/core/main/editor/markdown/markdown-paragraph.ts](src/app/core/main/editor/markdown/markdown-paragraph.ts)
- [src/app/core/main/mark/control-scan.tsx](src/app/core/main/mark/control-scan.tsx)
- [src/components/image-viewer.tsx](src/components/image-viewer.tsx)
- [src/components/photo-preview-provider.tsx](src/components/photo-preview-provider.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/db/marks.ts](src/db/marks.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/tag.ts](src/stores/tag.ts)

</details>



## Purpose and Scope

The Clipboard Integration system provides automatic detection and processing of clipboard content (images and text) within the Recording Module. When enabled, the system monitors clipboard changes, applies a countdown mechanism to prevent false captures, and automatically creates entries from clipboard content. This feature enables rapid capture of fragmented knowledge without manual mark creation steps.

---

## System Architecture

### Component Overview

The clipboard integration consists of components that work together to monitor, process, and display clipboard content. It bridges the native clipboard state to the application's persistent storage.

```mermaid
graph TB
    subgraph "Frontend UI (Code Entity Space)"
        ControlScan["ControlScan Component"]
        ImageEditor["ImageEditor Component"]
        useMarkStore["useMarkStore (Zustand)"]
    end
    
    subgraph "Tauri Backend & Native (Code Entity Space)"
        TauriInvoke["Tauri Invoke (screenshot)"]
        NativeClipboard["Native Clipboard API"]
        FSPlugin["@tauri-apps/plugin-fs"]
    end
    
    subgraph "Data Layer"
        MarksDB["marks table (SQLite)"]
        StoreJson["store.json (Settings)"]
    end
    
    ControlScan -->|"invoke('screenshot')"| TauriInvoke
    TauriInvoke -->|"captures"| NativeClipboard
    ControlScan -->|"writes to"| FSPlugin
    FSPlugin -->|"screenshot/*.png"| MarksDB
    ControlScan -->|"insertMark()"| MarksDB
    useMarkStore -->|"manages queues"| ControlScan
    
    ControlScan -.->|"reads"| StoreJson
```

**Diagram: Clipboard and Screen Capture Architecture**

Sources: [src/app/core/main/mark/control-scan.tsx:86-116](), [src/db/marks.ts:100-113](), [src/stores/mark.ts:129-135]()

### Data Flow Pipeline

The clipboard integration follows a sequential processing pipeline from detection to storage, specifically within the context of screen capture and image processing.

```mermaid
sequenceDiagram
    participant User
    participant CS as ControlScan
    participant T as Tauri Backend
    participant Q as MarkQueue (useMarkStore)
    participant AI as AI Service (OCR/VLM)
    participant DB as marks table

    User->>CS: Trigger Scan/Capture
    CS->>T: invoke('screenshot')
    T-->>CS: Return ScreenshotImage[]
    User->>CS: Select area (Cropper)
    CS->>Q: addQueue(queueId, 'scan')
    
    alt OCR Method
        CS->>AI: ocr(imagePath)
        AI-->>CS: text content
    else VLM Method
        CS->>AI: fetchAiDescByImage(base64)
        AI-->>CS: visual description
    end
    
    CS->>DB: insertMark(tagId, type, content, url, desc)
    CS->>Q: removeQueue(queueId)
    DB-->>User: Mark appears in list
```

**Diagram: Screen Capture and Image Processing Flow**

Sources: [src/app/core/main/mark/control-scan.tsx:105-146](), [src/db/marks.ts:121-141](), [src/stores/mark.ts:178-207]()

---

## Content Processing

### Image Detection and Capture

When a user initiates a screen capture (often the primary way clipboard-like image data enters the system), the `ControlScan` component handles the lifecycle:

1.  **Capture**: Calls the Rust backend via `invoke('screenshot')` to get temporary system screenshots [src/app/core/main/mark/control-scan.tsx:86]().
2.  **Selection**: Uses `CropperJS` to allow the user to select a specific region [src/app/core/main/mark/control-scan.tsx:70-83]().
3.  **Persistence**: The cropped image is converted to a Blob and written to the application data directory under `screenshot/` [src/app/core/main/mark/control-scan.tsx:110-116]().
4.  **Queue Management**: During processing, a `MarkQueue` item is added to `useMarkStore` to show progress in the UI [src/app/core/main/mark/control-scan.tsx:126-135]().

Sources: [src/app/core/main/mark/control-scan.tsx:70-146](), [src/db/marks.ts:39-42]()

### AI-Enhanced Processing

Captured clipboard/screenshot images can be automatically processed based on user settings:

*   **OCR (Optical Character Recognition)**: If `primaryImageMethod` is not 'vlm', the system uses the `ocr` library to extract text from the saved image [src/app/core/main/mark/control-scan.tsx:135-136]().
*   **VLM (Vision Language Model)**: If `primaryImageMethod` is 'vlm', the image is sent to an AI provider via `fetchAiDescByImage` to generate a natural language description [src/app/core/main/mark/control-scan.tsx:129-133]().
*   **AI Refinement**: Extracted OCR text can be further refined into a description using `fetchAiDesc` if a `primaryModel` is configured [src/app/core/main/mark/control-scan.tsx:137-139]().

Sources: [src/app/core/main/mark/control-scan.tsx:124-143](), [src/stores/setting.ts:1]() (implied by usage)

---

## Integration with Mark System

### Mark Creation

Processed clipboard content is saved to the SQLite database as a `Mark` entity.

| Field | Purpose | Source in Capture |
| :--- | :--- | :--- |
| `tagId` | Categorization | `currentTagId` from `useTagStore` |
| `type` | Content type | Set to `'scan'` or `'image'` |
| `content` | Raw data | OCR text or VLM output |
| `url` | File reference | Path to saved file (e.g., `uuid.png`) |
| `desc` | AI description | Refined AI text or summary |

[src/db/marks.ts:6-15](), [src/app/core/main/mark/control-scan.tsx:145]()

### Queue and State Management

The `useMarkStore` tracks the progress of clipboard/scan operations through the `queues` array. This allows the UI to show "OCR-ing..." or "Saving..." states.

*   `addQueue`: Initializes the progress tracker [src/stores/mark.ts:179-185]().
*   `setQueue`: Updates the `progress` string (e.g., from "AI Analysis" to "Saving") [src/stores/mark.ts:186-200]().
*   `removeQueue`: Cleans up the state once the database insertion is complete [src/stores/mark.ts:201-207]().

Sources: [src/stores/mark.ts:17-23](), [src/stores/mark.ts:178-207]()

---

## Image Management and Editing

Captured clipboard images can be further manipulated using the `ImageEditor`.

### Transformation Features
The `ImageEditor` component [src/app/core/main/editor/image/image-editor.tsx:42]() provides:
*   **Rotation**: 90-degree increments [src/app/core/main/editor/image/image-editor.tsx:163-171]().
*   **Flipping**: Horizontal and vertical mirroring [src/app/core/main/editor/image/image-editor.tsx:173-191]().
*   **Cropping**: Precise region selection via `react-advanced-cropper` [src/app/core/main/editor/image/image-editor.tsx:4-5]().

### Asset Path Resolution
The system uses `getMarkLocalAssetPath` to resolve database URLs to physical file system paths:
*   `scan` types resolve to `screenshot/` [src/db/marks.ts:39-42]().
*   `image` types resolve to `image/` [src/db/marks.ts:44-47]().

Sources: [src/db/marks.ts:34-55](), [src/app/core/main/editor/image/image-editor.tsx:163-191]()

---

## Database Schema

Clipboard-derived marks are stored in the `marks` table.

```sql
create table if not exists marks (
  id integer primary key autoincrement,
  tagId integer not null,
  type text not null,
  content text default null,
  url text default null,
  desc text default null,
  deleted integer default 0,
  createdAt integer
)
```
Sources: [src/db/marks.ts:101-112]()

---

