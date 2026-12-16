<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · extra page Document Chunks and Indexing · fetched 2026-11-13 -->

# Document Chunks and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/api/endpoints.ts](frontend/src/api/endpoints.ts)
- [frontend/src/api/services/userService.ts](frontend/src/api/services/userService.ts)
- [frontend/src/assets/search.svg](frontend/src/assets/search.svg)
- [frontend/src/components/Chunks.tsx](frontend/src/components/Chunks.tsx)
- [frontend/src/settings/index.tsx](frontend/src/settings/index.tsx)

</details>



This page explains the chunk management system in DocsGPT, including the UI for viewing and editing chunks, CRUD operations, pagination, search filtering, and the relationship between documents, paths, and chunks stored in vector databases.

For information about the initial document upload and ingestion process that creates chunks, see [Document Upload and Ingestion](#3.4.1). For information about incremental updates to chunks when sources are re-ingested, see [Incremental Re-ingestion and Sync](#3.4.3).

## Overview

After documents are ingested through the upload pipeline, they are split into **chunks**—smaller text segments that serve as the atomic units for semantic search and retrieval-augmented generation (RAG). Each chunk is:

- Embedded as a vector and stored in a vector database (FAISS, Elasticsearch, Qdrant, etc.)
- Associated with metadata including source file path, token count, and title
- Searchable through the chunk management interface
- Editable through CRUD operations

The chunk management system provides a UI for viewing, searching, adding, editing, and deleting chunks within a source document, with support for directory-based navigation when sources contain multiple files.

Sources: [application/worker.py:313-328](), [frontend/src/components/Chunks.tsx:1-698]()

## Chunk Data Model

### Chunk Structure

```mermaid
graph TB
    Chunk["Chunk Object"]
    
    subgraph "Core Fields"
        DocId["doc_id<br/>(unique identifier)"]
        Text["text<br/>(chunk content)"]
    end
    
    subgraph "Metadata Fields"
        Source["metadata.source<br/>(file path)"]
        SourceId["metadata.source_id<br/>(document ID)"]
        Title["metadata.title<br/>(chunk title)"]
        TokenCount["metadata.token_count<br/>(number of tokens)"]
    end
    
    Chunk --> DocId
    Chunk --> Text
    Chunk --> Source
    Chunk --> SourceId
    Chunk --> Title
    Chunk --> TokenCount
    
    VectorStore["Vector Store<br/>(FAISS/Elasticsearch/Qdrant)"]
    MongoDB["MongoDB sources collection"]
    
    Chunk -.stored in.-> VectorStore
    Source -.references.-> MongoDB
```

**Chunk Type Definition**

The TypeScript type for chunks in the frontend is defined as:

| Field | Type | Description |
|-------|------|-------------|
| `doc_id` | `string` | Unique identifier for the chunk in the vector store |
| `text` | `string` | The actual text content of the chunk |
| `metadata` | `object` | Additional information about the chunk |
| `metadata.source` | `string` | Relative file path within the source (e.g., `"docs/intro.md"`) |
| `metadata.source_id` | `string` | MongoDB ObjectId of the parent source document |
| `metadata.title` | `string` | Optional title or heading for the chunk |
| `metadata.token_count` | `number` | Number of tokens in the chunk text |

Sources: [frontend/src/components/Chunks.tsx:18](), [application/worker.py:176-180]()

## Chunk Management UI Component

### Component Architecture

```mermaid
graph TB
    ChunksComponent["Chunks Component<br/>frontend/src/components/Chunks.tsx"]
    
    subgraph "Props"
        DocumentId["documentId: string"]
        DocumentName["documentName: string"]
        HandleGoBack["handleGoBack: () => void"]
        Path["path?: string"]
        OnFileSearch["onFileSearch?: (query) => SearchResult[]"]
        OnFileSelect["onFileSelect?: (path) => void"]
    end
    
    subgraph "State"
        PaginatedChunks["paginatedChunks: ChunkType[]"]
        Page["page: number"]
        PerPage["perPage: number"]
        TotalChunks["totalChunks: number"]
        SearchTerm["searchTerm: string"]
        EditingChunk["editingChunk: ChunkType | null"]
        IsAddingChunk["isAddingChunk: boolean"]
    end
    
    subgraph "Child Components"
        LineNumberedTextarea["LineNumberedTextarea<br/>(chunk editor)"]
        PaginationComp["Pagination<br/>(page controls)"]
        ConfirmationModal["ConfirmationModal<br/>(delete confirm)"]
    end
    
    subgraph "API Services"
        GetChunks["userService.getDocumentChunks()"]
        AddChunk["userService.addChunk()"]
        UpdateChunk["userService.updateChunk()"]
        DeleteChunk["userService.deleteChunk()"]
    end
    
    ChunksComponent --> DocumentId
    ChunksComponent --> Path
    ChunksComponent --> PaginatedChunks
    ChunksComponent --> EditingChunk
    
    ChunksComponent --> LineNumberedTextarea
    ChunksComponent --> PaginationComp
    ChunksComponent --> ConfirmationModal
    
    ChunksComponent --> GetChunks
    ChunksComponent --> AddChunk
    ChunksComponent --> UpdateChunk
    ChunksComponent --> DeleteChunk
```

The `Chunks` component is the main UI for chunk management. It displays chunks in a paginated grid view, with each chunk shown as a card containing the token count and a preview of the text content.

Sources: [frontend/src/components/Chunks.tsx:97-113]()

### View Modes

The component operates in three distinct modes:

1. **List View**: Displays paginated chunk cards with search filtering
2. **Edit View**: Shows a single chunk with a line-numbered editor for modification
3. **Add View**: Provides an empty line-numbered editor to create a new chunk

Mode transitions are controlled by state variables `editingChunk` and `isAddingChunk`.

Sources: [frontend/src/components/Chunks.tsx:128-135]()

### Line-Numbered Text Editor

```mermaid
graph LR
    LineNumberedTextarea["LineNumberedTextarea Component"]
    
    subgraph "Features"
        LineNumbers["Dynamic line numbers<br/>(left gutter)"]
        AutoHeight["Auto-height calculation<br/>(based on content + viewport)"]
        ReadOnly["Read-only mode<br/>(editable prop)"]
        DoubleClick["Double-click to edit<br/>(onDoubleClick handler)"]
    end
    
    LineNumberedTextarea --> LineNumbers
    LineNumberedTextarea --> AutoHeight
    LineNumberedTextarea --> ReadOnly
    LineNumberedTextarea --> DoubleClick
    
    Textarea["<textarea> element<br/>(synchronized height)"]
    LineNumberDiv["Line number div<br/>(absolute positioned)"]
    
    LineNumberedTextarea --> Textarea
    LineNumberedTextarea --> LineNumberDiv
```

The line-numbered textarea provides a code-editor-like experience for viewing and editing chunk text. It automatically calculates the required number of lines based on content length and viewport height, ensuring the editor fills the available space.

Sources: [frontend/src/components/Chunks.tsx:23-90]()

## CRUD Operations

### API Endpoints

| Operation | Method | Endpoint | Request Body | Response |
|-----------|--------|----------|--------------|----------|
| **Read** | GET | `/api/get_chunks` | Query params: `id`, `page`, `per_page`, `path`, `search` | `{ chunks: [], page: number, per_page: number, total: number }` |
| **Create** | POST | `/api/add_chunk` | `{ id: string, text: string, metadata: object }` | Success status |
| **Update** | PUT | `/api/update_chunk` | `{ id: string, chunk_id: string, text: string, metadata: object }` | Success status |
| **Delete** | DELETE | `/api/delete_chunk` | Query params: `id`, `chunk_id` | Success status |

Sources: [frontend/src/api/endpoints.ts:43-56]()

### Read: Fetching Chunks

```mermaid
sequenceDiagram
    participant UI as "Chunks Component"
    participant Service as "userService"
    participant API as "GET /api/get_chunks"
    participant VectorStore as "Vector Store"
    
    UI->>Service: getDocumentChunks(docId, page, perPage, token, path, search)
    Service->>API: GET request with params
    API->>VectorStore: Query chunks with filters
    VectorStore-->>API: Chunk data
    API-->>Service: { chunks: [], page, per_page, total }
    Service-->>UI: Response
    UI->>UI: setPaginatedChunks(data.chunks)
    UI->>UI: setTotalChunks(data.total)
```

The `fetchChunks` function retrieves paginated chunks from the backend with optional filtering by file path and search term. The response includes the chunk array, current page number, items per page, and total chunk count.

Sources: [frontend/src/components/Chunks.tsx:139-168](), [frontend/src/api/services/userService.ts:87-98]()

### Create: Adding a Chunk

When adding a new chunk, the user enters text in the line-numbered editor and clicks "Add". The frontend constructs metadata including the source path and source ID:

```typescript
const metadata = {
  source: path || documentName,
  source_id: documentId,
  title: title,
};

userService.addChunk({
  id: documentId,
  text: text,
  metadata: metadata,
}, token);
```

After successful creation, the chunk list is refreshed to show the new chunk.

Sources: [frontend/src/components/Chunks.tsx:170-200]()

### Update: Editing a Chunk

```mermaid
graph TB
    ClickCard["User clicks chunk card"]
    SetEditingChunk["setEditingChunk(chunk)"]
    DisplayEditor["Display LineNumberedTextarea<br/>in read-only mode"]
    
    ClickCard --> SetEditingChunk
    SetEditingChunk --> DisplayEditor
    
    ClickEdit["User clicks Edit button"]
    SetIsEditing["setIsEditing(true)"]
    EnableEditor["Enable text editing"]
    
    DisplayEditor --> ClickEdit
    ClickEdit --> SetIsEditing
    SetIsEditing --> EnableEditor
    
    ModifyText["User modifies text"]
    ClickSave["User clicks Save"]
    CheckChanges["Compare with original"]
    
    EnableEditor --> ModifyText
    ModifyText --> ClickSave
    ClickSave --> CheckChanges
    
    HasChanges{"Has changes?"}
    CallUpdateAPI["userService.updateChunk()"]
    RefreshList["fetchChunks()"]
    
    CheckChanges --> HasChanges
    HasChanges -->|Yes| CallUpdateAPI
    HasChanges -->|No| DisplayEditor
    CallUpdateAPI --> RefreshList
    RefreshList --> DisplayEditor
```

The update flow uses a two-phase editing model:
1. Clicking a chunk card opens it in read-only view mode
2. Clicking "Edit" enables the textarea for modification
3. Changes are only saved when the user clicks "Save" and the text differs from the original

The update endpoint only modifies the `text` and `metadata.title` fields. Other metadata like `source` and `token_count` are managed by the backend.

Sources: [frontend/src/components/Chunks.tsx:202-236](), [frontend/src/components/Chunks.tsx:345-408]()

### Delete: Removing a Chunk

Deletion requires confirmation through a modal dialog. When confirmed, the `deleteChunk` API is called with the document ID and chunk ID:

```
DELETE /api/delete_chunk?id={documentId}&chunk_id={chunkId}
```

The vector store removes the chunk by its `doc_id`, and the UI refreshes to reflect the deletion.

Sources: [frontend/src/components/Chunks.tsx:238-270](), [frontend/src/api/endpoints.ts:54-55]()

## Pagination and Search

### Pagination Controls

```mermaid
graph LR
    PaginationState["Pagination State"]
    
    subgraph "State Variables"
        CurrentPage["page: number<br/>(current page)"]
        RowsPerPage["perPage: number<br/>(5, 10, 15, 25)"]
        TotalItems["totalChunks: number"]
    end
    
    PaginationState --> CurrentPage
    PaginationState --> RowsPerPage
    PaginationState --> TotalItems
    
    PaginationComponent["Pagination Component<br/>frontend/src/components/DocumentPagination"]
    
    subgraph "Controls"
        FirstPage["First Page button"]
        PrevPage["Previous Page button"]
        NextPage["Next Page button"]
        LastPage["Last Page button"]
        PerPageSelect["Rows per page dropdown"]
    end
    
    PaginationComponent --> FirstPage
    PaginationComponent --> PrevPage
    PaginationComponent --> NextPage
    PaginationComponent --> LastPage
    PaginationComponent --> PerPageSelect
    
    TotalPages["totalPages = Math.ceil(totalChunks / perPage)"]
    TotalItems --> TotalPages
```

The pagination component appears at the bottom of the chunk list when `totalChunks > perPage`. It provides navigation buttons and a dropdown to select the number of items per page (5, 10, 15, or 25).

Changing the page or rows per page triggers a new API call to fetch the corresponding chunk data.

Sources: [frontend/src/components/Chunks.tsx:669-679]()

### Search Filtering

The chunk management interface supports two types of search:

#### Text Search (Within Chunks)

A search input field at the top of the chunk list filters chunks by their text content:

```typescript
const [searchTerm, setSearchTerm] = useState<string>('');

// Debounced search with 300ms delay
useEffect(() => {
  const delayDebounceFn = setTimeout(() => {
    if (page !== 1) {
      setPage(1);  // Reset to first page
    } else {
      fetchChunks();
    }
  }, 300);
  return () => clearTimeout(delayDebounceFn);
}, [searchTerm]);
```

The search term is passed as a query parameter to the backend, which performs the filtering before returning results.

Sources: [frontend/src/components/Chunks.tsx:127](), [frontend/src/components/Chunks.tsx:272-282]()

#### File Search (Within Directory Structure)

When a source contains multiple files, a separate file search input allows users to search for specific files or directories:

```typescript
const handleFileSearchChange = (query: string) => {
  setFileSearchQuery(query);
  if (query.trim() && onFileSearch) {
    const results = onFileSearch(query);  // Returns SearchResult[]
    setFileSearchResults(results);
  }
};
```

Search results display in a dropdown with file/folder icons, and clicking a result navigates to that path.

Sources: [frontend/src/components/Chunks.tsx:440-463](), [frontend/src/components/Chunks.tsx:475-528]()

## Directory Structure and Navigation

### Path-Based Chunk Filtering

When a source document is actually a directory containing multiple files, chunks can be filtered by file path. The `path` prop determines which file's chunks are displayed:

```
GET /api/get_chunks?id={docId}&page=1&per_page=10&path=docs/intro.md
```

This returns only chunks where `metadata.source` matches the specified path.

Sources: [frontend/src/api/endpoints.ts:43-52]()

### Breadcrumb Navigation

```mermaid
graph LR
    Breadcrumb["Path Breadcrumb Display"]
    
    BackButton["Back Button<br/>(ArrowLeft icon)"]
    DocumentName["Document Name<br/>(purple highlight)"]
    Separator1["/"]
    PathPart1["Path Part 1<br/>(purple if navigable)"]
    Separator2["/"]
    PathPart2["Path Part 2<br/>(gray if current)"]
    
    Breadcrumb --> BackButton
    Breadcrumb --> DocumentName
    Breadcrumb --> Separator1
    Breadcrumb --> PathPart1
    Breadcrumb --> Separator2
    Breadcrumb --> PathPart2
```

The breadcrumb navigation shows the document name followed by the path parts, separated by forward slashes. The path is split by `/` and each segment is rendered with different styling:

- Earlier segments (navigable directories) appear in purple
- The final segment (current file) appears in gray
- Separators use gray color

The back button's behavior depends on the current context:
- If editing a chunk: returns to chunk list view
- If adding a chunk: cancels and returns to list view
- Otherwise: calls `handleGoBack()` to return to the parent view

Sources: [frontend/src/components/Chunks.tsx:137-138](), [frontend/src/components/Chunks.tsx:295-342]()

### Directory Structure API

The directory structure for a source is stored in MongoDB and can be retrieved via:

```
GET /api/directory_structure?id={docId}
```

This endpoint returns a nested object representing the file tree, with each file containing metadata like token count and file size:

```json
{
  "docs": {
    "intro.md": {
      "type": "file",
      "size_bytes": 1024,
      "token_count": 250
    },
    "api": {
      "endpoints.md": {
        "type": "file",
        "size_bytes": 2048,
        "token_count": 500
      }
    }
  }
}
```

Sources: [frontend/src/api/endpoints.ts:58-59](), [application/api/internal/routes.py:53-62]()

## Backend Storage and Retrieval

### Vector Store Integration

Chunks are stored in the configured vector store (FAISS, Elasticsearch, Qdrant, Milvus, or LanceDB). The vector store interface provides methods for chunk operations:

```python
# VectorCreator creates the appropriate vector store instance
vector_store = VectorCreator.create_vectorstore(
    settings.VECTOR_STORE,
    source_id,
    settings.EMBEDDINGS_KEY,
)

# CRUD operations
vector_store.add_chunk(text, metadata=meta)
vector_store.get_chunks()  # Returns all chunks
vector_store.delete_chunk(chunk_id)
```

Sources: [application/worker.py:508-512]()

### Chunk Creation During Ingestion

When documents are ingested, the `Chunker` class splits them into appropriately-sized chunks:

```python
chunker = Chunker(
    chunking_strategy="classic_chunk",
    max_tokens=MAX_TOKENS,  # 1250
    min_tokens=MIN_TOKENS,  # 150
    duplicate_headers=False,
)
raw_docs = chunker.chunk(documents=raw_docs)
```

After chunking, the chunks are embedded and stored:

```python
docs = [Document.to_langchain_format(raw_doc) for raw_doc in raw_docs]
embed_and_store_documents(docs, vector_store_path, id, self)
```

Each chunk's metadata includes the source file path (relative to the document root) and token count.

Sources: [application/worker.py:313-328](), [application/parser/chunking.py]()

### MongoDB Metadata Storage

While chunk embeddings and text content live in the vector store, the source document metadata is stored in MongoDB's `sources` collection:

```python
sources_collection.insert_one({
    "_id": ObjectId(id),
    "user": user,
    "name": job_name,
    "tokens": tokens,  # Total token count
    "retriever": retriever,
    "type": type,
    "file_path": file_path,
    "directory_structure": directory_structure,  # Nested file tree
    "date": datetime.datetime.now(),
})
```

The `directory_structure` field contains a nested dictionary mapping file paths to metadata, enabling the file tree navigation and path-based filtering.

Sources: [application/api/internal/routes.py:110-126](), [application/worker.py:337-347]()

### Incremental Updates

When a source is re-ingested (see [Incremental Re-ingestion and Sync](#3.4.3)), the system compares the old and new directory structures to determine which files were added or removed:

```python
old_files = _flatten_directory_structure(old_directory_structure)
new_files = _flatten_directory_structure(directory_structure)

added_files = sorted(new_files - old_files)
removed_files = sorted(old_files - new_files)

# Delete chunks from removed files
for chunk in vector_store.get_chunks():
    if chunk.metadata.get("source") in removed_files:
        vector_store.delete_chunk(chunk.doc_id)

# Add chunks from new files
# (process only added_files through the ingestion pipeline)
```

This ensures the vector store stays synchronized with the source document's actual file contents.

Sources: [application/worker.py:458-550]()

---

