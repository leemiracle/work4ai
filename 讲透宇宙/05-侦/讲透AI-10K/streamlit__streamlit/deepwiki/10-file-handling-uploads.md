<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 10 File Handling & Uploads · fetched 2026-11-19 -->

# File Handling & Uploads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/st_file_uploader.py](e2e_playwright/st_file_uploader.py)
- [e2e_playwright/st_file_uploader_test.py](e2e_playwright/st_file_uploader_test.py)
- [frontend/lib/src/components/shared/ElementFullscreen/useFullscreen.test.tsx](frontend/lib/src/components/shared/ElementFullscreen/useFullscreen.test.tsx)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/createDropHandler.test.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/createDropHandler.test.ts)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/createDropHandler.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/createDropHandler.ts)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/fileUploadUtils.test.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/fileUploadUtils.test.ts)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/fileUploadUtils.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/fileUploadUtils.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/cells/JsonCell.test.tsx](frontend/lib/src/components/widgets/DataFrame/columns/cells/JsonCell.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/columns/cells/MediaCell.test.tsx](frontend/lib/src/components/widgets/DataFrame/columns/cells/MediaCell.test.tsx)
- [frontend/lib/src/components/widgets/Feedback/Feedback.test.tsx](frontend/lib/src/components/widgets/Feedback/Feedback.test.tsx)
- [frontend/lib/src/components/widgets/Feedback/Feedback.tsx](frontend/lib/src/components/widgets/Feedback/Feedback.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileDropzone.test.tsx](frontend/lib/src/components/widgets/FileUploader/FileDropzone.test.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileDropzone.tsx](frontend/lib/src/components/widgets/FileUploader/FileDropzone.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileUploader.test.tsx](frontend/lib/src/components/widgets/FileUploader/FileUploader.test.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx](frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx)
- [frontend/lib/src/components/widgets/FileUploader/styled-components.ts](frontend/lib/src/components/widgets/FileUploader/styled-components.ts)
- [frontend/lib/src/components/widgets/FileUploader/utils.test.ts](frontend/lib/src/components/widgets/FileUploader/utils.test.ts)
- [frontend/lib/src/components/widgets/FileUploader/utils.ts](frontend/lib/src/components/widgets/FileUploader/utils.ts)
- [frontend/lib/src/util/FileHelper.test.ts](frontend/lib/src/util/FileHelper.test.ts)
- [frontend/lib/src/util/FileHelper.ts](frontend/lib/src/util/FileHelper.ts)
- [lib/streamlit/commands/logo.py](lib/streamlit/commands/logo.py)
- [lib/streamlit/runtime/forward_msg_cache.py](lib/streamlit/runtime/forward_msg_cache.py)
- [lib/streamlit/runtime/media_file_manager.py](lib/streamlit/runtime/media_file_manager.py)
- [lib/streamlit/runtime/memory_media_file_storage.py](lib/streamlit/runtime/memory_media_file_storage.py)
- [lib/streamlit/runtime/memory_uploaded_file_manager.py](lib/streamlit/runtime/memory_uploaded_file_manager.py)
- [lib/streamlit/runtime/uploaded_file_manager.py](lib/streamlit/runtime/uploaded_file_manager.py)
- [lib/streamlit/user_info.py](lib/streamlit/user_info.py)
- [lib/tests/delta_generator_test_case.py](lib/tests/delta_generator_test_case.py)
- [lib/tests/exception_capturing_thread.py](lib/tests/exception_capturing_thread.py)
- [lib/tests/streamlit/runtime/forward_msg_cache_test.py](lib/tests/streamlit/runtime/forward_msg_cache_test.py)
- [lib/tests/streamlit/runtime/media_file_manager_test.py](lib/tests/streamlit/runtime/media_file_manager_test.py)
- [lib/tests/streamlit/runtime/memory_media_file_storage_test.py](lib/tests/streamlit/runtime/memory_media_file_storage_test.py)
- [lib/tests/streamlit/user_info_test.py](lib/tests/streamlit/user_info_test.py)
- [lib/tests/testutil.py](lib/tests/testutil.py)

</details>



## Purpose and Scope

This document covers Streamlit's file handling infrastructure, including the `FileUploader` widget, `CameraInput`, and `ChatInput` file management, as well as media file handling and temporary file cleanup. It details how users upload files, how these files are stored in the backend via managers, and how they are made available to user scripts through the `UploadedFile` interface.

For session state management, see [Session & State Management](). For general widget architecture, see [Widget System]().

---

## File Upload Architecture Overview

Streamlit's file handling system coordinates frontend UI components, a dedicated upload client, and backend managers that handle the lifecycle of uploaded data.

### System Data Flow

The following diagram bridges the "Natural Language Space" of user actions to the "Code Entity Space" of classes and methods in the codebase.

**Diagram: File Upload Data Flow**
```mermaid
graph TB
    subgraph "Frontend (React Space)"
        UI["FileUploader.tsx"]
        FUC["FileUploadClient.ts"]
        UFI["UploadFileInfo.ts"]
    end
    
    subgraph "Communication (HTTP/WS)"
        POST["POST /upload_file"]
        BMSG["BackMsg (FileUploaderState)"]
    end
    
    subgraph "Backend (Python Space)"
        UFM["UploadedFileManager (streamlit/runtime/uploaded_file_manager.py)"]
        UFH["UploadFileHandler (streamlit/web/server/upload_file_request_handler.py)"]
        SS["AppSession"]
    end

    UI -->|"triggers upload"| FUC
    FUC -->|"multipart/form-data"| POST
    POST -->|"handled by"| UFH
    UFH -->|"stores via"| UFM
    UFM -->|"returns FileURLs"| POST
    POST -->|"success callback"| UI
    UI -->|"updates status"| UFI
    UI -->|"sends state"| BMSG
    BMSG -->|"triggers rerun"| SS
    SS -->|"script access"| UFM
```
Sources: [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:125-140](), [lib/streamlit/runtime/uploaded_file_manager.py:124-184]()

---

## File Uploader Widget

The `st.file_uploader` widget is the primary interface for user-driven file ingestion.

### Frontend Implementation
The frontend component `FileUploader.tsx` manages a list of `UploadFileInfo` objects. It integrates `react-dropzone` via `FileDropzone.tsx` to handle drag-and-drop interactions and file selection dialogs [frontend/lib/src/components/widgets/FileUploader/FileDropzone.tsx:62-71]().

Key functions in `FileUploader.tsx`:
- `createInitialFiles`: Reconstructs the file list from `WidgetStateManager` on component initialization [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:64-95]().
- `toWidgetState`: Converts the local `UploadFileInfo` array into a `FileUploaderState` protobuf message sent back to the server [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:101-118]().
- `setFilesImmediate`: Synchronously updates file state using `flushSync` to prevent race conditions during upload callbacks [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:171-187]().

Sources: [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:17-119](), [frontend/lib/src/components/widgets/FileUploader/FileDropzone.tsx:51-71]()

---

## Uploaded File Management

The backend manages uploaded files through implementations of the `UploadedFileManager` protocol. Files are indexed by a `file_id` and tied to a specific `session_id` [lib/streamlit/runtime/uploaded_file_manager.py:124-164]().

### UploadedFile Class
When a user script accesses an uploaded file, it receives an instance of `UploadedFile` (which inherits from `io.BytesIO`) [lib/streamlit/runtime/uploaded_file_manager.py:61-123]().

**Diagram: UploadedFile Class Architecture**
```mermaid
classDiagram
    class UploadedFile {
        +str file_id
        +str name
        +str type
        +int size
        +bytes getvalue()
        +int read()
    }
    class UploadedFileManager {
        <<protocol>>
        +get_files(session_id, file_ids) List[UploadedFileRec]
        +remove_session_files(session_id) None
        +get_upload_urls(session_id, file_names) List[UploadFileUrlInfo]
    }
    class UploadedFileRec {
        +str file_id
        +str name
        +str type
        +bytes data
    }
    class UploadFileUrlInfo {
        +str file_id
        +str upload_url
        +str delete_url
    }
    
    UploadedFile --> UploadedFileRec : "initialized from"
    UploadedFileManager --> UploadedFileRec : "returns records"
    UploadedFileManager --> UploadFileUrlInfo : "returns URLs"
```
Sources: [lib/streamlit/runtime/uploaded_file_manager.py:30-123]()

---

## Media File Management

Media files (images, audio, and video generated or referenced by scripts) are handled by the `MediaFileManager` [lib/tests/delta_generator_test_case.py:93-93]().

### Lifecycle & Cleanup
1. **Registration**: When media rendering commands (like `st.image` or `st.audio`) execute, content is hashed and registered with the `MediaFileManager`.
2. **Serving**: Files are exposed via managed endpoints (e.g., `MEDIA_ENDPOINT`) [lib/tests/delta_generator_test_case.py:45-45]().
3. **Session Purging**: Files unreferenced after script reruns are cleaned up to prevent memory leakage.

Sources: [lib/tests/delta_generator_test_case.py:77-96](), [lib/tests/streamlit/runtime/media_file_manager_test.py:102-120]()

---

## File Status Tracking & Protobuf Integration

The frontend tracks upload progress and states using the `UploadFileInfo` class and synchronizes via protocol buffers.

| Protobuf Entity | Purpose |
|-----------------|---------|
| `FileUploaderState` | Container for all files associated with a widget instance [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:101-118](). |
| `UploadedFileInfo` | Metadata for a single file including `fileId`, `name`, `size`, and `fileUrls` [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:103-115](). |
| `FileURLs` | Holds `uploadUrl` and `deleteUrl` for client-side transport operations [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:83-88](). |

Sources: [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:22-28]()

---

## Testing Infrastructure

File handling functionality is thoroughly tested across layers:
- **Frontend Unit Tests**: `FileUploader.test.tsx` and `FileDropzone.test.tsx` validate rendering, drop behaviors, and `FileUploadClient` mock interactions [frontend/lib/src/components/widgets/FileUploader/FileUploader.test.tsx:136-170](), [frontend/lib/src/components/widgets/FileUploader/FileDropzone.test.tsx:34-48]().
- **End-to-End Tests**: Playwright tests in `st_file_uploader_test.py` use file choosers and temporary directory payloads to verify multi-file ingestion and error conditions [e2e_playwright/st_file_uploader_test.py:40-72](), [e2e_playwright/st_file_uploader_test.py:142-176]().

Sources: [frontend/lib/src/components/widgets/FileUploader/FileUploader.test.tsx:1-170](), [e2e_playwright/st_file_uploader_test.py:40-176]()

---

