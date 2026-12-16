<!-- source: DeepWiki mcp.deepwiki.com · repo mckaywrigley/chatbot-ui · page 4 File and Retrieval System · fetched 2026-11-19 -->

# File and Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/api/retrieval/process/route.ts](app/api/retrieval/process/route.ts)
- [components/chat/chat-hooks/use-select-file-handler.tsx](components/chat/chat-hooks/use-select-file-handler.tsx)
- [db/files.ts](db/files.ts)
- [db/storage/files.ts](db/storage/files.ts)

</details>



This document describes the File and Retrieval System within Chatbot UI. This system allows users to upload various document types, processes them into searchable text chunks, generates embeddings, and enables semantic retrieval of content during chat conversations. For information about the Chat System that uses this retrieval capability, see [Chat System](#3).

## Overview

The File and Retrieval System provides document-based knowledge to enhance the chatbot's responses with specific information from user files. It supports multiple file formats, different embedding providers, and integrates with the workspace system.

```mermaid
flowchart TD
    subgraph "File Upload Flow"
        Upload["File Upload"] --> Validation["File Validation"]
        Validation --> Storage["Supabase Storage"]
        Storage --> Processing["File Processing"]
        Processing --> Chunking["Text Chunking"]
        Chunking --> Embedding["Embedding Generation"]
        Embedding --> Database[(Supabase Database)]
    end

    subgraph "Retrieval Flow"
        Query["User Query"] --> Similarity["Similarity Search"]
        Similarity --> Fetch["Fetch Relevant Chunks"]
        Fetch --> Context["Add to Chat Context"]
        Database --> Similarity
    end
```

Sources: [db/files.ts:61-154](), [app/api/retrieval/process/route.ts:16-175](), [components/chat/chat-hooks/use-select-file-handler.tsx:48-198]()

## Supported File Types

The system accepts and processes these file formats:

| File Extension | MIME Type | Processing Function |
|----------------|-----------|---------------------|
| .pdf | application/pdf | processPdf |
| .txt | text/plain | processTxt |
| .csv | text/csv | processCSV |
| .json | application/json | processJSON |
| .md | text/markdown | processMarkdown |
| .docx | application/vnd.openxmlformats-officedocument.wordprocessingml.document | Special handling via mammoth |

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:8-15](), [app/api/retrieval/process/route.ts:78-98]()

## System Components

### File Upload and Storage

```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant FileHandler as "useSelectFileHandler"
    participant FileDB as "files.ts DB Functions"
    participant Storage as "Supabase Storage"
    participant API as "Process API Route"
    participant DB as "Supabase Database"
    
    Client->>FileHandler: Select File
    FileHandler->>FileHandler: Validate File Type & Size
    FileHandler->>FileDB: createFile() or createDocXFile()
    FileDB->>DB: Insert file metadata
    FileDB->>Storage: uploadFile()
    FileDB->>API: POST /api/retrieval/process
    API->>Storage: Download file
    API->>API: Process by file type
    API->>API: Generate embeddings
    API->>DB: Store chunks & embeddings
    API->>DB: Update file tokens count
    API->>Client: Response
```

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:48-198](), [db/files.ts:61-218](), [db/storage/files.ts:4-35](), [app/api/retrieval/process/route.ts:16-175]()

### Database Structure

```mermaid
erDiagram
    files ||--o{ file_items : contains
    files ||--o{ file_workspaces : belongs_to
    workspaces ||--o{ file_workspaces : contains
    
    files {
        string id PK
        string user_id FK
        string name
        string description
        string file_path
        number size
        string type
        number tokens
    }
    
    file_items {
        string id PK
        string file_id FK
        string user_id FK
        string content
        number tokens
        vector openai_embedding
        vector local_embedding
    }
    
    file_workspaces {
        string id PK
        string file_id FK
        string workspace_id FK
        string user_id FK
    }
    
    workspaces {
        string id PK
        string name
        string user_id FK
    }
```

Sources: [db/files.ts:7-39](), [app/api/retrieval/process/route.ts:140-153]()

## File Processing Pipeline

The file processing pipeline handles different file types and converts them into usable text chunks for embedding.

### Detailed Processing Flow

```mermaid
flowchart TD
    Upload["File Upload"] --> FileExtCheck{"Check File Extension"}
    
    FileExtCheck -- ".docx" --> DocxHandler["mammoth.extractRawText()"]
    DocxHandler --> CreateDocXFile["createDocXFile()"]
    
    FileExtCheck -- "other files" --> CreateFile["createFile()"]
    
    CreateDocXFile --> SaveFileRecord["Save File Record"]
    CreateFile --> SaveFileRecord
    
    SaveFileRecord --> UploadToStorage["Upload to Supabase Storage"]
    UploadToStorage --> CallProcessAPI["Call Process API"]
    
    CallProcessAPI -- ".docx" --> DocxProcessAPI["/api/retrieval/process/docx"]
    CallProcessAPI -- "other files" --> ProcessAPI["/api/retrieval/process"]
    
    ProcessAPI --> FileTypeProcessor{"Process By File Type"}
    
    FileTypeProcessor -- ".pdf" --> PdfProcessor["processPdf()"]
    FileTypeProcessor -- ".txt" --> TxtProcessor["processTxt()"]
    FileTypeProcessor -- ".csv" --> CsvProcessor["processCSV()"]
    FileTypeProcessor -- ".json" --> JsonProcessor["processJSON()"]
    FileTypeProcessor -- ".md" --> MdProcessor["processMarkdown()"]
    
    PdfProcessor --> Chunks["Text Chunks"]
    TxtProcessor --> Chunks
    CsvProcessor --> Chunks
    JsonProcessor --> Chunks
    MdProcessor --> Chunks
    DocxProcessAPI --> Chunks
    
    Chunks --> EmbeddingProvider{"Embedding Provider?"}
    
    EmbeddingProvider -- "OpenAI" --> OpenAIEmbed["OpenAI Embeddings API"]
    EmbeddingProvider -- "Local" --> LocalEmbed["generateLocalEmbedding()"]
    
    OpenAIEmbed --> StoreInDB["Store Chunks & Embeddings in DB"]
    LocalEmbed --> StoreInDB
    
    StoreInDB --> UpdateTokenCount["Update File Token Count"]
```

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:48-198](), [db/files.ts:61-218](), [app/api/retrieval/process/route.ts:16-175]()

## Embedding Generation

The system supports two embedding providers:

1. **OpenAI Embeddings**: Uses OpenAI's embedding API (text-embedding-3-small model)
2. **Local Embeddings**: Generates embeddings locally with `generateLocalEmbedding()`

```mermaid
flowchart TD
    Chunks["Text Chunks"] --> EmbeddingProvider{"embeddingsProvider?"}
    
    EmbeddingProvider -- "openai" --> CheckAPIKey["Check API Key"]
    CheckAPIKey -- "Azure OpenAI" --> AzureConfig["Configure Azure OpenAI Client"]
    CheckAPIKey -- "OpenAI" --> OpenAIConfig["Configure OpenAI Client"]
    
    AzureConfig --> GenerateOpenAIEmbeddings["Generate Embeddings with text-embedding-3-small"]
    OpenAIConfig --> GenerateOpenAIEmbeddings
    
    EmbeddingProvider -- "local" --> LocalEmbedding["Generate Local Embeddings"]
    
    GenerateOpenAIEmbeddings --> MapEmbeddings["Map Embeddings to Chunks"]
    LocalEmbedding --> MapEmbeddings
    
    MapEmbeddings --> StoreInDB["Store in file_items Table"]
```

Sources: [app/api/retrieval/process/route.ts:61-153]()

## Storage Architecture

The system uses Supabase for both file storage and database:

```mermaid
flowchart TD
    subgraph "User File Interaction"
        Upload["File Upload Component"]
        Download["File Download Component"]
    end
    
    subgraph "Storage Services"
        SupabaseStorage["Supabase Storage: 'files' Bucket"]
        SupabaseDB["Supabase Database"]
        
        subgraph "Database Tables"
            FilesTable["files Table"]
            FileItemsTable["file_items Table"]
            FileWorkspacesTable["file_workspaces Table"]
        end
    end
    
    Upload --> UploadFunction["uploadFile()"]
    UploadFunction --> SupabaseStorage
    UploadFunction --> FilesTable
    
    Download --> GetFileFunction["getFileFromStorage()"]
    GetFileFunction --> SupabaseStorage
    
    ProcessFunction["processFile()"] --> FileItemsTable
    
    SupabaseStorage -- "filePath reference" --> FilesTable
    FilesTable -- "file_id reference" --> FileItemsTable
    FilesTable -- "file_id reference" --> FileWorkspacesTable
```

Sources: [db/storage/files.ts:4-57](), [db/files.ts:7-39](), [app/api/retrieval/process/route.ts:140-162]()

## File Processing Implementation

The system processes files differently based on their type. The main processing happens in the `/api/retrieval/process/route.ts` API endpoint:

1. **File Retrieval**: Downloads the file from Supabase storage
2. **Content Extraction**: Extracts text based on file type using specialized processors
3. **Text Chunking**: Divides text into manageable chunks
4. **Embedding Generation**: Creates vector embeddings for each chunk
5. **Database Storage**: Stores chunks and embeddings in the `file_items` table

Special handling is implemented for DOCX files, which are processed using the mammoth library to extract text.

Sources: [app/api/retrieval/process/route.ts:16-175](), [db/files.ts:156-218](), [components/chat/chat-hooks/use-select-file-handler.tsx:83-135]()

## Integration with Chat System

When the chat system needs to retrieve context from files, it:

1. Searches the database for similar content based on embedding similarity
2. Retrieves the most relevant chunks
3. Includes these chunks in the context sent to the LLM

This enables the chatbot to provide responses informed by the contents of uploaded files, effectively creating a retrieval-augmented generation (RAG) system.

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:17-47]()

## Error Handling

The system implements robust error handling throughout the pipeline:

1. **File Validation**: Checks file type and size before processing
2. **Processing Errors**: Catches and reports file processing errors
3. **Embedding Errors**: Handles failures in embedding generation
4. **Storage Errors**: Manages Supabase storage errors
5. **Cleanup**: Removes invalid files from the system on processing failure

Sources: [db/files.ts:135-149](), [db/files.ts:203-212](), [components/chat/chat-hooks/use-select-file-handler.tsx:187-195](), [db/storage/files.ts:36-44]()

## Security Considerations

The system implements several security measures:

1. **File Size Limits**: Enforces configurable size limits (default 10MB)
2. **User Authorization**: Verifies file ownership before processing
3. **Safe File Naming**: Sanitizes filenames to prevent injection attacks
4. **API Key Validation**: Checks required API keys for embedding generation

Sources: [db/storage/files.ts:12-20](), [app/api/retrieval/process/route.ts:46-48](), [db/files.ts:94-103](), [app/api/retrieval/process/route.ts:61-73]()

---

