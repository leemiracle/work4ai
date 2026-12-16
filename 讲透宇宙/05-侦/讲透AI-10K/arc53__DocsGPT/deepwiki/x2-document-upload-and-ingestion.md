<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · extra page Document Upload and Ingestion · fetched 2026-11-19 -->

# Document Upload and Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/assets/git_nav.svg](frontend/src/assets/git_nav.svg)
- [frontend/src/components/ConnectorAuth.tsx](frontend/src/components/ConnectorAuth.tsx)
- [frontend/src/components/FilePicker.tsx](frontend/src/components/FilePicker.tsx)
- [frontend/src/components/GoogleDrivePicker.tsx](frontend/src/components/GoogleDrivePicker.tsx)
- [frontend/src/components/Table.tsx](frontend/src/components/Table.tsx)
- [frontend/src/upload/Upload.tsx](frontend/src/upload/Upload.tsx)
- [frontend/src/upload/types/ingestor.ts](frontend/src/upload/types/ingestor.ts)

</details>



This document describes the complete document upload and ingestion pipeline in DocsGPT, covering the frontend upload modal, supported ingestor types, OAuth authentication for cloud providers, file upload mechanisms, and the background processing system that transforms uploaded documents into searchable vector embeddings.

For information about managing uploaded sources after ingestion, see [Document Chunks and Indexing](#3.4.2). For details on incremental updates and synchronization, see [Incremental Re-ingestion and Sync](#3.4.3).

## Overview

The document ingestion system follows a multi-stage asynchronous architecture:

1. **Frontend Upload Modal** - User selects ingestor type and configures upload parameters
2. **File Upload/Selection** - Local files are uploaded via XHR, or cloud files are selected through OAuth-authenticated pickers
3. **Task Submission** - Frontend submits a Celery task and receives a task ID
4. **Background Processing** - Celery worker downloads, parses, chunks, and embeds documents
5. **Vector Store Indexing** - Processed chunks are stored in a vector database for semantic search
6. **Database Updates** - Source metadata is persisted to MongoDB

```mermaid
graph TB
    User["User"]
    UploadModal["Upload.tsx<br/>Upload Modal Component"]
    IngestorSelection["Ingestor Selection<br/>local_file, crawler, url,<br/>github, reddit, google_drive"]
    FileSelection["File Selection UI"]
    LocalFilePicker["Drag & Drop<br/>react-dropzone"]
    CloudFilePicker["FilePicker.tsx<br/>OAuth + File Browser"]
    GooglePicker["GoogleDrivePicker.tsx<br/>Google Drive Picker"]
    
    UploadEndpoint["/api/upload<br/>Local file upload"]
    RemoteEndpoint["/api/remote<br/>Remote source upload"]
    
    IngestTask["ingest_task<br/>Celery worker"]
    IngestRemoteTask["ingest_remote_task<br/>Celery worker"]
    IngestConnectorTask["ingest_connector_task<br/>Celery worker"]
    
    IngestWorker["ingest_worker()<br/>application/worker.py"]
    RemoteWorker["remote_worker()<br/>application/worker.py"]
    ConnectorWorker["ingest_connector()<br/>application/worker.py"]
    
    Parser["SimpleDirectoryReader<br/>File parsing"]
    Chunker["Chunker<br/>Document chunking"]
    Embedder["embed_and_store_documents()<br/>Embedding generation"]
    
    UploadIndexEndpoint["/api/upload_index<br/>Index upload endpoint"]
    VectorStore["Vector Store<br/>FAISS/Elasticsearch/etc."]
    MongoDB["MongoDB<br/>sources collection"]
    
    User --> UploadModal
    UploadModal --> IngestorSelection
    IngestorSelection --> FileSelection
    FileSelection --> LocalFilePicker
    FileSelection --> CloudFilePicker
    FileSelection --> GooglePicker
    
    LocalFilePicker --> UploadEndpoint
    CloudFilePicker --> RemoteEndpoint
    GooglePicker --> RemoteEndpoint
    
    UploadEndpoint --> IngestTask
    RemoteEndpoint --> IngestRemoteTask
    RemoteEndpoint --> IngestConnectorTask
    
    IngestTask --> IngestWorker
    IngestRemoteTask --> RemoteWorker
    IngestConnectorTask --> ConnectorWorker
    
    IngestWorker --> Parser
    RemoteWorker --> Parser
    ConnectorWorker --> Parser
    
    Parser --> Chunker
    Chunker --> Embedder
    Embedder --> UploadIndexEndpoint
    
    UploadIndexEndpoint --> VectorStore
    UploadIndexEndpoint --> MongoDB
```

**Sources:** [frontend/src/upload/Upload.tsx](), [application/worker.py](), [application/api/internal/routes.py:36-128](), [application/api/user/tasks.py]()

## Upload Modal and User Interface

The upload modal is implemented in the `Upload` component and provides a two-step interface: ingestor selection followed by configuration.

### Component Structure

The `Upload` component [frontend/src/upload/Upload.tsx:38-913]() manages the complete upload flow using React state:

| State Variable | Type | Purpose |
|---------------|------|---------|
| `ingestor` | `IngestorConfig` | Current ingestor type, name, and configuration |
| `files` | `File[]` | Selected local files |
| `selectedFiles` | `string[]` | Selected cloud file IDs |
| `selectedFolders` | `string[]` | Selected cloud folder IDs |
| `showAdvancedOptions` | `boolean` | Toggle for advanced configuration fields |

### Ingestor Selection Interface

Users first select an ingestor type from a grid of options [frontend/src/upload/Upload.tsx:791-822](). Each option is rendered as a clickable card showing an icon and label.

```mermaid
graph LR
    IngestorOptions["IngestorFormSchemas"]
    ValidateFilter["validate() check"]
    RenderGrid["Grid of Ingestor Cards"]
    IngestorState["ingestor.type state"]
    ConfigForm["Configuration Form"]
    
    IngestorOptions --> ValidateFilter
    ValidateFilter --> RenderGrid
    RenderGrid --> IngestorState
    IngestorState --> ConfigForm
```

The available ingestors are filtered by their `validate()` function. For example, Google Drive is only shown if `VITE_GOOGLE_CLIENT_ID` is configured [frontend/src/upload/types/ingestor.ts:137-140]().

### Configuration Forms

Once an ingestor is selected, the component renders a dynamic form based on `IngestorFormSchemas` [frontend/src/upload/types/ingestor.ts:56-150](). The form includes:

- **Name input** - Required for all ingestors [frontend/src/upload/Upload.tsx:858-873]()
- **Dynamic fields** - Rendered by `renderFormFields()` based on field type [frontend/src/upload/Upload.tsx:64-97]()
- **Advanced options** - Collapsible section for optional fields [frontend/src/upload/Upload.tsx:79-94]()

#### Field Types

The component supports six field types, each rendered differently:

| Field Type | Rendered As | Example Usage |
|-----------|-------------|---------------|
| `string` | `Input` text field | URL, repository URL |
| `number` | `Input` number field | Number of posts |
| `enum` | `Dropdown` select | Choice options |
| `boolean` | `ToggleSwitch` | Enable/disable flags |
| `local_file_picker` | Drag & drop zone | Local file upload |
| `remote_file_picker` | `FilePicker` | Cloud file browser |
| `google_drive_picker` | `GoogleDrivePicker` | Google Drive picker |

**Sources:** [frontend/src/upload/Upload.tsx:99-258](), [frontend/src/upload/types/ingestor.ts:29-54]()

## Ingestor Types

DocsGPT supports six ingestor types, each with specific configuration requirements:

| Ingestor | Key | Icon | Fields | Description |
|----------|-----|------|--------|-------------|
| Local File | `local_file` | FileUploadIcon | `files` (local_file_picker) | Upload files from local filesystem |
| Web Crawler | `crawler` | CrawlerIcon | `url` (string) | Crawl website starting from URL |
| Link | `url` | UrlIcon | `url` (string) | Fetch content from single URL |
| GitHub | `github` | GithubIcon | `repo_url` (string) | Clone GitHub repository |
| Reddit | `reddit` | RedditIcon | `client_id`, `client_secret`, `user_agent`, `search_queries`, `number_posts` | Scrape Reddit posts |
| Google Drive | `google_drive` | DriveIcon | `files` (google_drive_picker) | Import from Google Drive |

### Ingestor Configuration Schema

Each ingestor is defined in `IngestorFormSchemas` [frontend/src/upload/types/ingestor.ts:56-150]() with the following structure:

```typescript
interface IngestorSchema {
  key: IngestorType;
  label: string;
  icon: string;
  heading: string;
  validate?: () => boolean;
  fields: FormField[];
}
```

### Default Configurations

Default configurations for each ingestor are stored in `IngestorDefaultConfigs` [frontend/src/upload/types/ingestor.ts:152-178]():

```typescript
const IngestorDefaultConfigs: Record<IngestorType, Omit<IngestorConfig, 'type'>> = {
  crawler: { name: '', config: { url: '' } },
  url: { name: '', config: { url: '' } },
  reddit: { name: '', config: { client_id: '', client_secret: '', user_agent: '', search_queries: '', number_posts: 10 } },
  github: { name: '', config: { repo_url: '' } },
  google_drive: { name: '', config: { file_ids: '', folder_ids: '', recursive: true } },
  local_file: { name: '', config: { files: [] } }
};
```

**Sources:** [frontend/src/upload/types/ingestor.ts:1-192]()

## File Upload Process

The upload process differs between local files and remote sources, but both follow a similar pattern: submit upload request → receive task ID → poll for status → update UI.

### Local File Upload via XHR

For local files, the `uploadFile()` function [frontend/src/upload/Upload.tsx:431-503]() uses XMLHttpRequest to enable upload progress tracking:

```mermaid
graph TB
    PrepareFormData["Prepare FormData<br/>files + name + user"]
    CreateXHR["Create XMLHttpRequest"]
    AddProgressListener["xhr.upload.addEventListener<br/>'progress'"]
    UpdateProgress["updateUploadTask<br/>progress percentage"]
    OnLoad["xhr.onload<br/>Parse response"]
    ExtractTaskId["Extract task_id"]
    StartTracking["trackTraining()<br/>Poll task status"]
    
    PrepareFormData --> CreateXHR
    CreateXHR --> AddProgressListener
    AddProgressListener --> UpdateProgress
    CreateXHR --> OnLoad
    OnLoad --> ExtractTaskId
    ExtractTaskId --> StartTracking
```

Key implementation details:

1. **FormData construction** [frontend/src/upload/Upload.tsx:432-438]()
   - Appends each file with key `'file'`
   - Includes `name` and `user` fields

2. **Progress tracking** [frontend/src/upload/Upload.tsx:450-461]()
   - Calculates percentage: `(loaded / total) * 100`
   - Dispatches `updateUploadTask` Redux action

3. **Response handling** [frontend/src/upload/Upload.tsx:463-494]()
   - Parses JSON response to extract `task_id`
   - Initiates task status polling if task_id is present

### Remote Source Upload

For remote sources (crawler, URL, GitHub, Reddit), the `uploadRemote()` function [frontend/src/upload/Upload.tsx:505-619]() constructs a different payload:

```typescript
formData.append('name', ingestor.name);
formData.append('user', 'local');
formData.append('source', ingestor.type as string);
formData.append('data', JSON.stringify(configData));
```

The endpoint selection logic [frontend/src/upload/Upload.tsx:552-555]():
- `local_file` → `/api/upload`
- All others → `/api/remote`

### Cloud Connector Upload

Cloud providers (Google Drive) use the connector flow [frontend/src/upload/Upload.tsx:539-547]():

```typescript
configData = {
  provider: ingestor.type as string,
  session_token: sessionToken,
  file_ids: selectedFiles,
  folder_ids: selectedFolders,
};
```

The `session_token` is retrieved from session storage using `getSessionToken()` [frontend/src/upload/Upload.tsx:540]().

**Sources:** [frontend/src/upload/Upload.tsx:431-619]()

## OAuth Authentication for Cloud Connectors

Cloud connectors (Google Drive, GitHub) require OAuth authentication before file selection.

### ConnectorAuth Component

The `ConnectorAuth` component [frontend/src/components/ConnectorAuth.tsx:18-194]() provides a reusable OAuth flow:

```mermaid
graph TB
    ClickConnect["User clicks<br/>Connect button"]
    FetchAuthURL["Fetch /api/connectors/auth<br/>with provider param"]
    OpenPopup["window.open()<br/>OAuth popup"]
    ListenMessage["window.addEventListener<br/>'message'"]
    ReceiveCallback["OAuth callback posts<br/>message to opener"]
    ExtractToken["Extract session_token<br/>from event.data"]
    CallOnSuccess["onSuccess callback<br/>with session_token"]
    StoreToken["setSessionToken()<br/>localStorage"]
    
    ClickConnect --> FetchAuthURL
    FetchAuthURL --> OpenPopup
    OpenPopup --> ListenMessage
    ListenMessage --> ReceiveCallback
    ReceiveCallback --> ExtractToken
    ExtractToken --> CallOnSuccess
    CallOnSuccess --> StoreToken
```

### Authentication Flow

1. **Initiate OAuth** [frontend/src/components/ConnectorAuth.tsx:65-98]()
   - Fetch authorization URL from `/api/connectors/auth?provider={provider}`
   - Open popup window with dimensions `500x600`

2. **Message Handling** [frontend/src/components/ConnectorAuth.tsx:42-63]()
   - Listen for `postMessage` events with type `connector_auth_success` or `{provider}_auth_success`
   - Extract `session_token` and `user_email` from event data

3. **Session Storage** [frontend/src/utils/providerUtils.ts]()
   - Store `session_token` in localStorage with key `{provider}_session_token`
   - Token is used for subsequent API calls

### Session Validation

Before displaying file pickers, the system validates the stored session [frontend/src/components/FilePicker.tsx:159-220]():

```typescript
const validateResponse = await fetch(`${apiHost}/api/connectors/validate-session`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`,
  },
  body: JSON.stringify({
    provider: provider,
    session_token: sessionToken,
  }),
});
```

If validation fails, the user is prompted to reconnect [frontend/src/components/FilePicker.tsx:184-188]().

**Sources:** [frontend/src/components/ConnectorAuth.tsx:1-195](), [frontend/src/components/FilePicker.tsx:159-220](), [frontend/src/components/GoogleDrivePicker.tsx:51-105]()

## Cloud File Pickers

Once authenticated, users can browse and select files from cloud providers.

### FilePicker Component

The `FilePicker` component [frontend/src/components/FilePicker.tsx:47-538]() provides a file browser interface for generic cloud providers:

#### Features

| Feature | Implementation | Description |
|---------|---------------|-------------|
| Folder Navigation | `folderPath` state | Breadcrumb-style navigation |
| File Listing | `/api/connectors/files` | Paginated file list |
| Search | Debounced search | Filter files by name |
| Infinite Scroll | `scrollContainerRef` | Load more on scroll |
| Multi-Select | Checkboxes | Select files and folders |

#### File Loading

Files are loaded via the `/api/connectors/files` endpoint [frontend/src/components/FilePicker.tsx:103-157]():

```typescript
const response = await fetch(`${apiHost}/api/connectors/files`, {
  method: 'POST',
  body: JSON.stringify({
    provider: provider,
    session_token: sessionToken,
    folder_id: folderId,
    limit: 10,
    page_token: pageToken,
    search_query: searchQuery,
  }),
});
```

The response includes:
- `files`: Array of file metadata
- `next_page_token`: Token for pagination
- `success`: Boolean status

### GoogleDrivePicker Component

The `GoogleDrivePicker` component [frontend/src/components/GoogleDrivePicker.tsx:26-419]() uses the official Google Drive Picker API for a native Google Drive experience:

```typescript
openPicker({
  clientId: clientId,
  appId: appId,
  viewId: 'DOCS',
  multiselect: true,
  token: accessToken,
  viewMimeTypes: 'application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,...',
  callbackFunction: (data) => {
    if (data.action === 'picked') {
      const docs = data.docs;
      // Process selected files
    }
  },
});
```

The picker is configured to show only supported file types [frontend/src/components/GoogleDrivePicker.tsx:148-149](), including PDFs, Office documents, and plain text files.

**Sources:** [frontend/src/components/FilePicker.tsx:1-539](), [frontend/src/components/GoogleDrivePicker.tsx:1-420]()

## Background Processing Pipeline

Once files are uploaded or selected, background Celery tasks handle the heavy processing.

### Celery Task Routing

Three main Celery tasks handle document ingestion [application/api/user/tasks.py:15-84]():

```mermaid
graph LR
    IngestTask["ingest()<br/>Local files"]
    IngestRemoteTask["ingest_remote()<br/>Remote sources"]
    IngestConnectorTask["ingest_connector_task()<br/>Cloud connectors"]
    
    IngestWorker["ingest_worker()"]
    RemoteWorker["remote_worker()"]
    ConnectorWorker["ingest_connector()"]
    
    IngestTask --> IngestWorker
    IngestRemoteTask --> RemoteWorker
    IngestConnectorTask --> ConnectorWorker
```

### Local File Processing (ingest_worker)

The `ingest_worker()` function [application/worker.py:218-361]() processes locally uploaded files:

#### Processing Steps

1. **File Download from Storage** [application/worker.py:249-295]()
   - Creates temporary directory
   - Downloads files from storage backend (local/S3)
   - Preserves directory structure
   - Extracts ZIP files recursively [application/worker.py:67-95]()

2. **Document Parsing** [application/worker.py:300-308]()
   ```python
   reader = SimpleDirectoryReader(
       input_dir=temp_dir,
       input_files=input_files,
       recursive=recursive,
       required_exts=formats,
       exclude_hidden=exclude,
       file_metadata=metadata_from_filename,
   )
   raw_docs = reader.load_data()
   ```

3. **Chunking** [application/worker.py:313-319]()
   ```python
   chunker = Chunker(
       chunking_strategy="classic_chunk",
       max_tokens=MAX_TOKENS,  # 1250
       min_tokens=MIN_TOKENS,  # 150
       duplicate_headers=False,
   )
   raw_docs = chunker.chunk(documents=raw_docs)
   ```

4. **Embedding Generation** [application/worker.py:328-330]()
   ```python
   embed_and_store_documents(docs, vector_store_path, id, self)
   ```
   This function generates embeddings for each chunk and stores them in the vector store.

5. **Token Counting** [application/worker.py:330]()
   ```python
   tokens = count_tokens_docs(docs)
   ```

6. **Index Upload** [application/worker.py:337-349]()
   Constructs metadata and calls `upload_index()`:
   ```python
   file_data = {
       "name": job_name,
       "file": filename,
       "user": user,
       "tokens": tokens,
       "retriever": retriever,
       "id": str(id),
       "type": "local",
       "file_path": file_path,
       "directory_structure": json.dumps(directory_structure),
   }
   upload_index(vector_store_path, file_data)
   ```

### Remote Source Processing (remote_worker)

The `remote_worker()` function [application/worker.py:680-751]() handles web crawling and remote fetching:

#### Key Differences from Local Processing

1. **Remote Loader** [application/worker.py:697-699]()
   ```python
   remote_loader = RemoteCreator.create_loader(loader)
   raw_docs = remote_loader.load_data(source_data)
   ```
   The `RemoteCreator` factory returns specialized loaders for different source types (crawler, GitHub, Reddit, etc.).

2. **Metadata Structure** [application/worker.py:723-732]()
   Includes `remote_data` and `sync_frequency` for scheduled re-ingestion:
   ```python
   file_data = {
       "name": name_job,
       "user": user,
       "tokens": tokens,
       "retriever": retriever,
       "id": str(id),
       "type": loader,
       "remote_data": source_data,
       "sync_frequency": sync_frequency,
   }
   ```

### Connector Processing (ingest_connector)

The connector worker [application/worker.py:877-1040]() handles OAuth-authenticated cloud providers:

#### Connector Flow

1. **Session Validation** [application/worker.py:894-903]()
   Validates the OAuth session token before proceeding

2. **File Download** [application/worker.py:906-960]()
   Uses provider-specific connector to download files:
   ```python
   connector = ConnectorCreator.create_connector(
       source_type, session_token=session_token
   )
   connector.download_files(
       file_ids=file_ids,
       folder_ids=folder_ids,
       destination=temp_dir,
       recursive=recursive,
   )
   ```

3. **Processing** [application/worker.py:970-1040]()
   Same as local file processing: parse → chunk → embed → index

**Sources:** [application/worker.py:218-361](), [application/worker.py:680-751](), [application/worker.py:877-1040](), [application/api/user/tasks.py:15-84]()

## Vector Store and Database Updates

After processing, the system uploads the index and updates MongoDB.

### Index Upload Endpoint

The `/api/upload_index` endpoint [application/api/internal/routes.py:36-128]() receives the processed index:

```mermaid
graph TB
    ReceiveRequest["POST /api/upload_index"]
    ExtractData["Extract form data<br/>name, tokens, id, type, etc."]
    CheckVectorStore["settings.VECTOR_STORE == 'faiss'?"]
    SaveFAISS["Save index.faiss<br/>and index.pkl to storage"]
    SkipFiles["Skip file save<br/>(other vector stores)"]
    CheckExisting["sources_collection.find_one<br/>by _id"]
    UpdateDocument["update_one()<br/>Set metadata"]
    InsertDocument["insert_one()<br/>New source document"]
    
    ReceiveRequest --> ExtractData
    ExtractData --> CheckVectorStore
    CheckVectorStore -->|Yes| SaveFAISS
    CheckVectorStore -->|No| SkipFiles
    SaveFAISS --> CheckExisting
    SkipFiles --> CheckExisting
    CheckExisting -->|Exists| UpdateDocument
    CheckExisting -->|Not exists| InsertDocument
```

### MongoDB Source Document

The sources collection stores metadata for each ingested source [application/api/internal/routes.py:88-127]():

| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | Unique source identifier |
| `user` | string | Owner user identifier |
| `name` | string | Display name |
| `date` | datetime | Last updated timestamp |
| `model` | string | Embedding model used |
| `type` | string | Ingestor type (local, crawler, etc.) |
| `tokens` | int | Total token count |
| `retriever` | string | Retriever type (classic, etc.) |
| `remote_data` | object | Remote source configuration (if applicable) |
| `sync_frequency` | string | Sync schedule (never, daily, weekly, monthly) |
| `file_path` | string | Storage path for local files |
| `directory_structure` | object | Nested directory structure with file metadata |

### Directory Structure

The `directory_structure` field [application/worker.py:310-311](), [application/api/internal/routes.py:53-62]() stores a nested representation of the source's file hierarchy:

```json
{
  "folder1": {
    "file1.pdf": {
      "type": "file",
      "size_bytes": 12345,
      "token_count": 5000
    },
    "subfolder": {
      "file2.txt": {
        "type": "file",
        "size_bytes": 6789,
        "token_count": 2500
      }
    }
  }
}
```

This structure is used for incremental re-ingestion (see [Incremental Re-ingestion and Sync](#3.4.3)) to detect which files have been added or removed.

**Sources:** [application/api/internal/routes.py:36-128](), [application/worker.py:337-349]()

## Task Status Polling and Progress Updates

The frontend polls the backend for task status to provide real-time progress updates.

### Frontend Polling Loop

The `trackTraining()` function [frontend/src/upload/Upload.tsx:304-408]() implements the polling mechanism:

```mermaid
graph TB
    StartPolling["trackTraining()<br/>Called with task_id"]
    InitPoll["setTimeout(poll, 3000)<br/>Initial 3s delay"]
    FetchStatus["userService.getTaskStatus()<br/>/api/task_status"]
    CheckStatus["Check data.status"]
    Success["status === 'SUCCESS'"]
    Failure["status === 'FAILURE'"]
    Progress["status === 'PROGRESS'"]
    UpdateRedux["updateUploadTask()<br/>Redux action"]
    RefreshDocs["getDocs() + setSourceDocs<br/>Refresh source list"]
    ScheduleNext["setTimeout(poll, 5000)<br/>Next poll in 5s"]
    
    StartPolling --> InitPoll
    InitPoll --> FetchStatus
    FetchStatus --> CheckStatus
    CheckStatus --> Success
    CheckStatus --> Failure
    CheckStatus --> Progress
    Success --> RefreshDocs
    Success --> UpdateRedux
    Failure --> UpdateRedux
    Progress --> UpdateRedux
    Progress --> ScheduleNext
    ScheduleNext --> FetchStatus
```

### Task Status Response Format

The `/api/task_status` endpoint returns different response structures based on task state:

| Status | Response Fields | Frontend Action |
|--------|----------------|-----------------|
| `PROGRESS` | `status`, `result.current` (0-100) | Update progress bar [frontend/src/upload/Upload.tsx:381-391]() |
| `SUCCESS` | `status`, `result.limited` (boolean) | Mark completed or show limit warning [frontend/src/upload/Upload.tsx:322-374]() |
| `FAILURE` | `status`, `result.message` | Display error message [frontend/src/upload/Upload.tsx:375-380]() |
| Error | `success: false`, `message` | Display error and stop polling [frontend/src/upload/Upload.tsx:313-320]() |

### Redux State Management

Upload tasks are managed through the `uploadSlice` [frontend/src/upload/uploadSlice.ts]() with actions:

1. **addUploadTask** - Initialize new task with `preparing` status
   ```typescript
   dispatch(addUploadTask({
     id: clientTaskId,
     fileName: displayName,
     progress: 0,
     status: 'preparing',
   }))
   ```

2. **updateUploadTask** - Update task state
   ```typescript
   dispatch(updateUploadTask({
     id: clientTaskId,
     updates: {
       status: 'training',
       progress: 50,
     },
   }))
   ```

Task statuses include: `preparing`, `uploading`, `training`, `completed`, `failed`.

### Source List Update

Upon successful completion, the frontend refreshes the source list [frontend/src/upload/Upload.tsx:328-349]():

1. Fetch updated docs via `getDocs(token)`
2. Dispatch `setSourceDocs` to update Redux store
3. Identify newly added source by comparing IDs
4. Dispatch `setSelectedDocs` to auto-select the new source

This ensures the UI immediately reflects the new source without requiring a page refresh.

**Sources:** [frontend/src/upload/Upload.tsx:304-408](), [frontend/src/upload/uploadSlice.ts]()

## Supported File Formats

The system supports a wide range of document formats through the drag-and-drop configuration [frontend/src/upload/Upload.tsx:670-691]():

| Format | Extension | MIME Type |
|--------|-----------|-----------|
| PDF | `.pdf` | `application/pdf` |
| Plain Text | `.txt` | `text/plain` |
| reStructuredText | `.rst` | `text/x-rst` |
| Markdown | `.md` | `text/x-markdown` |
| Word | `.docx` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` |
| ZIP Archive | `.zip` | `application/zip` |
| JSON | `.json` | `application/json` |
| CSV | `.csv` | `text/csv` |
| HTML | `.html` | `text/html` |
| EPUB | `.epub` | `application/epub+zip` |
| Excel | `.xlsx` | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` |
| PowerPoint | `.pptx` | `application/vnd.openxmlformats-officedocument.presentationml.presentation` |
| Images | `.png`, `.jpg`, `.jpeg` | `image/png`, `image/jpeg` |

The maximum file size is 25 MB [frontend/src/upload/Upload.tsx:669]().

**Sources:** [frontend/src/upload/Upload.tsx:663-691]()

## Error Handling

The system implements comprehensive error handling at multiple levels:

### Frontend Error Handling

1. **Upload Validation** [frontend/src/upload/Upload.tsx:693-754]()
   - Checks for required fields
   - Validates file selection
   - Disables submit button when invalid

2. **XHR Error Handling** [frontend/src/upload/Upload.tsx:492-498]()
   ```typescript
   xhr.onerror = () => {
     handleTaskFailure(clientTaskId);
   };
   ```

3. **Task Status Error Handling** [frontend/src/upload/Upload.tsx:313-320]()
   - Displays error messages from backend
   - Stops polling on failure
   - Updates Redux state with error

### Backend Error Handling

1. **Worker Try-Catch** [application/worker.py:250-252](), [application/worker.py:696-738]()
   - Wraps processing in try-catch blocks
   - Logs errors with traceback
   - Re-raises exceptions for Celery to handle

2. **File Download Errors** [application/worker.py:273-277]()
   - Continues processing remaining files if one fails
   - Logs individual file errors

3. **Validation Errors**
   - Session validation failures [frontend/src/components/FilePicker.tsx:184-188]()
   - OAuth callback errors [frontend/src/components/ConnectorAuth.tsx:56-62]()

**Sources:** [frontend/src/upload/Upload.tsx:289-302](), [frontend/src/upload/Upload.tsx:693-754](), [application/worker.py:250-252]()

---

