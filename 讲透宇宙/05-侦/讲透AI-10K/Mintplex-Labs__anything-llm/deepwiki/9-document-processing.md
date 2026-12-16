<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 9 Document Processing · fetched 2026-11-19 -->

# Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [collector/__tests__/processLink/convert/generic.test.js](collector/__tests__/processLink/convert/generic.test.js)
- [collector/__tests__/utils/downloadURIToFile/index.test.js](collector/__tests__/utils/downloadURIToFile/index.test.js)
- [collector/__tests__/utils/url/index.test.js](collector/__tests__/utils/url/index.test.js)
- [collector/index.js](collector/index.js)
- [collector/processLink/convert/generic.js](collector/processLink/convert/generic.js)
- [collector/processLink/helpers/index.js](collector/processLink/helpers/index.js)
- [collector/processLink/index.js](collector/processLink/index.js)
- [collector/utils/downloadURIToFile/index.js](collector/utils/downloadURIToFile/index.js)
- [collector/utils/extensions/YoutubeTranscript/YoutubeLoader/index.js](collector/utils/extensions/YoutubeTranscript/YoutubeLoader/index.js)
- [collector/utils/extensions/YoutubeTranscript/YoutubeLoader/youtube-transcript.js](collector/utils/extensions/YoutubeTranscript/YoutubeLoader/youtube-transcript.js)
- [collector/utils/runtimeSettings/index.js](collector/utils/runtimeSettings/index.js)
- [collector/utils/url/index.js](collector/utils/url/index.js)
- [server/utils/collectorApi/index.js](server/utils/collectorApi/index.js)

</details>



Document processing is the system responsible for ingesting, parsing, and storing documents that can be used for retrieval-augmented generation (RAG) in workspaces. This includes uploading files, scraping web content, processing raw text, and maintaining document metadata and vector caches. The processed documents are stored as JSON files and can be associated with multiple workspaces.

For information about how these documents are vectorized and embedded into workspaces, see [Document Vectorization](#6.2). For document retrieval and similarity search, see [Similarity Search and Reranking](#6.4).

## Overview and Architecture

The document processing system operates as a two-stage pipeline: **upload/ingest** and **process/store**. Documents enter through the main server via API endpoints, are temporarily staged in a "hot directory", and are then processed by a separate Collector service running on port `8888` [collector/index.js:21-22](). Processed documents are stored as JSON files in a structured folder hierarchy under `server/storage/documents/` [server/utils/files/index.js:7-10]().

### Document Processing Pipeline

```mermaid
sequenceDiagram
    participant Client as "Client/UI"
    participant API as "Document API<br/>server/endpoints/api/document/index.js"
    participant Multer as "Multer Middleware<br/>handleAPIFileUpload"
    participant HotDir as "Hot Directory<br/>collector/hotdir"
    participant CollectorApi as "CollectorApi Class<br/>server/utils/collectorApi/index.js"
    participant CollectorService as "Collector Service<br/>collector/index.js"
    participant ProcessSingleFile as "processSingleFile()<br/>collector/processSingleFile/index.js"
    participant DocsPath as "Documents Storage<br/>server/storage/documents"
    
    Client->>API: "POST /v1/document/upload"
    API->>Multer: "Process multipart/form-data"
    Multer->>HotDir: "Write file temporarily"
    API->>CollectorApi: "processDocument(filename, metadata)"
    CollectorApi->>CollectorService: "POST /process"
    CollectorService->>ProcessSingleFile: "processSingleFile(targetFilename, options, metadata)"
    ProcessSingleFile->>DocsPath: "writeToServerDocuments(data)"
    ProcessSingleFile-->>CollectorService: "Return document metadata"
    CollectorService-->>CollectorApi: "Return processed document info"
    CollectorApi-->>API: "Return processed document info"
    API->>Client: "Return processed document info"
```

**Sources:** [collector/index.js:45-73](), [collector/processSingleFile/index.js:24-91](), [server/utils/collectorApi/index.js:112-142](), [server/utils/files/multer.js:31-45]()

## Collector Service

The Collector is a standalone Express service responsible for the heavy lifting of parsing various file formats and scraping web content. It provides several specialized endpoints for different ingestion types. The `CollectorApi` class in the main server interacts with this service via HTTP requests signed with a communication key [server/utils/collectorApi/index.js:20-55]().

- **File Processing**: The `/process` endpoint handles files staged in the hot directory [collector/index.js:45-73]().
- **Link Scraping**: The `/process-link` endpoint handles URLs, utilizing specialized converters to extract text [collector/index.js:109-132]().
- **Raw Text**: The `/process-raw-text` endpoint converts direct string input into structured document JSON [collector/index.js:179-204]().

For deep technical details on supported formats (PDF, Office, audio, etc.) and the parsing logic, see [Collector Service](#9.2).

**Sources:** [collector/index.js:6-18](), [server/utils/collectorApi/index.js:86-103]()

## Document Upload and Ingestion

AnythingLLM supports multiple ingestion paths for bringing data into the system.

### File Uploads
Files are uploaded via the server and passed to the Collector. The system uses `multer` middleware to handle `multipart/form-data` and ensure files are safely written to the `hotdir` before processing [server/utils/files/multer.js:11-25]().

For details on the upload API and middleware, see [Document Upload](#9.1).

### Web Scraping and Links
The system can ingest content from URLs. It distinguishes between generic web pages and specialized data connectors. The `processLink` function in the Collector service handles URL validation and content extraction [collector/processLink/index.js:13-24]().

- **Generic Scraping**: Uses `scrapeGenericUrl` to extract text or HTML [collector/processLink/index.js:17]().
- **Link Utilities**: Provides `getLinkText` for agentic flows where saving as a persistent document is not required [collector/processLink/index.js:33-42]().

For details on scraping capabilities and external connectors, see [Data Connectors](#9.3).

**Sources:** [collector/processLink/index.js:1-47](), [server/endpoints/api/document/index.js:50-173]()

## Storage and Data Structure

Processed documents are saved as JSON objects. This format includes the extracted text along with metadata required for RAG.

### Document Entity Relationship

```mermaid
classDiagram
    class CollectorApi {
        +processDocument(filename, metadata)
        +processLink(link, scraperHeaders)
        +processRawText(textContent, metadata)
    }
    class CollectorService {
        +POST /process
        +POST /process-link
        +POST /process-raw-text
    }
    class ProcessSingleFile {
        +processSingleFile(targetFilename, options, metadata)
    }
    class ProcessLink {
        +processLink(link, scraperHeaders, metadata)
    }
    class writeToServerDocuments {
        +destination: server/storage/documents/custom-documents
    }

    CollectorApi --|> CollectorService : "HTTP + X-Integrity"
    CollectorService --> ProcessSingleFile : "calls for /process"
    CollectorService --> ProcessLink : "calls for /process-link"
    ProcessSingleFile --> writeToServerDocuments : "persists JSON"
```

### File System Structure
The system organizes files into specific directories within the `storage` volume:

| Path | Purpose | Code Reference |
|-------|-------------|--------|
| `/storage/documents` | Final JSON document storage | [server/utils/files/index.js:7-10]() |
| `/storage/direct-uploads` | Files DnD'd into chat (not for RAG) | [server/utils/files/index.js:11-14]() |
| `/collector/hotdir` | Temporary staging for parsing | [server/utils/files/index.js:19-22]() |
| `/storage/vector-cache` | Cached embeddings for documents | [server/utils/files/index.js:15-18]() |

**Sources:** [server/utils/files/index.js:1-26](), [collector/utils/files/index.js:9-22]()

## Security and Path Validation

The system implements strict path validation to prevent directory traversal attacks (CWE-22).
- **Normalization**: All filenames and paths are normalized to resolve `..` patterns [server/utils/files/index.js:32]().
- **Boundary Checks**: The `isWithin` utility ensures that resolved absolute paths remain within the designated storage boundaries [server/utils/files/index.js:33](). This check is used in `fileData` [server/utils/files/index.js:33-36]() and `DocumentManager` [server/utils/DocumentManager/index.js:40-44]().
- **MIME Inspection**: The Collector uses `MimeDetector` to verify file types before attempting to parse them, falling back to buffer inspection for unknown text types [collector/utils/files/index.js:31-37]().

**Sources:** [collector/processSingleFile/index.js:25-39](), [collector/utils/files/index.js:195-200](), [collector/utils/files/mime.js:1-60](), [server/utils/files/index.js:33-36](), [server/utils/DocumentManager/index.js:40-44]()

---

