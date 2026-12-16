<!-- source: DeepWiki mcp.deepwiki.com · repo LibreChat-AI/LibreChat · page 6 Files, Media & Storage · fetched 2026-11-13 -->

# Files, Media & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/services/Files/process.js](api/server/services/Files/process.js)
- [api/server/services/Files/process.spec.js](api/server/services/Files/process.spec.js)
- [api/server/services/Files/strategies.js](api/server/services/Files/strategies.js)
- [client/src/data-provider/Files/mutations.ts](client/src/data-provider/Files/mutations.ts)
- [client/src/hooks/Conversations/__tests__/useNewChat.spec.ts](client/src/hooks/Conversations/__tests__/useNewChat.spec.ts)
- [client/src/hooks/Conversations/useNewChat.ts](client/src/hooks/Conversations/useNewChat.ts)
- [client/src/hooks/Files/__tests__/useFileHandling.test.ts](client/src/hooks/Files/__tests__/useFileHandling.test.ts)
- [client/src/hooks/Files/useFileHandling.ts](client/src/hooks/Files/useFileHandling.ts)
- [client/src/utils/__tests__/retainedFileDeletions.spec.ts](client/src/utils/__tests__/retainedFileDeletions.spec.ts)
- [client/src/utils/files.ts](client/src/utils/files.ts)
- [e2e/specs/mock/scenarios/upload-error-toast.spec.ts](e2e/specs/mock/scenarios/upload-error-toast.spec.ts)
- [packages/api/src/files/code/delete.spec.ts](packages/api/src/files/code/delete.spec.ts)
- [packages/api/src/files/code/delete.ts](packages/api/src/files/code/delete.ts)
- [packages/api/src/files/index.ts](packages/api/src/files/index.ts)
- [packages/client/src/components/Toast.tsx](packages/client/src/components/Toast.tsx)
- [packages/client/src/components/__tests__/Toast.spec.tsx](packages/client/src/components/__tests__/Toast.spec.tsx)
- [packages/client/src/hooks/useLocalize.ts](packages/client/src/hooks/useLocalize.ts)
- [packages/client/src/hooks/useToast.ts](packages/client/src/hooks/useToast.ts)
- [packages/client/src/store.ts](packages/client/src/store.ts)
- [packages/data-provider/src/file-config.spec.ts](packages/data-provider/src/file-config.spec.ts)
- [packages/data-provider/src/file-config.ts](packages/data-provider/src/file-config.ts)
- [packages/data-provider/src/types/files.ts](packages/data-provider/src/types/files.ts)

</details>



This page provides a high-level overview of how LibreChat handles file uploads, various storage strategies, and multimodal encoding. It covers the core components involved in managing files, from their initial upload to their processing and storage, and how they integrate with different services. For detailed information on specific aspects, please refer to the linked child pages.

Sources:
- [packages/data-provider/src/types/files.ts:1-20]()
- [api/server/services/Files/process.js:1-30]()

## Upload Pipeline & Storage Strategies

LibreChat implements a modular file upload pipeline supporting multiple storage backends defined in `FileSources` [packages/data-provider/src/types/files.ts:5-20](). The `api/server/services/Files/process.js` module orchestrates file sanitization, processing, and interactions with underlying storage strategies. Filename sanitization is standardized globally via `createSanitizedUploadWrapper` [api/server/services/Files/process.js:89-102]().

Storage strategies manage operations like upload, deletion, and stream retrieval across local storage, Firebase, Azure Blob, Amazon S3, CloudFront CDN, and vector databases. The `getStrategyFunctions` utility [api/server/services/Files/strategies.js:78-222]() provides the appropriate handlers for each `FileSource`. Avatars, message attachments, and tool resources are managed through these strategies with strict permission checks and retention policies.

For details, see [Upload Pipeline & Storage Strategies](#6.1).

Sources:
- [packages/data-provider/src/types/files.ts:5-20]()
- [api/server/services/Files/process.js:89-102]()
- [api/server/services/Files/strategies.js:78-222]()

## Encoding, OCR, RAG & Vector Search

LibreChat supports multimodal capabilities by processing various media formats, including documents, images, audio, and video, as outlined in `fullMimeTypesList` [packages/data-provider/src/file-config.ts:37-103](). The system performs document extraction and Optical Character Recognition (OCR) using supported providers and configuration parameters, with `ocr.supportedMimeTypes` [packages/data-provider/src/types/files.ts:91-93]() defining eligible file types.

Extracted text and embedded files feed into Retrieval-Augmented Generation (RAG) and vector search pipelines (`FileSources.vectordb`) [packages/data-provider/src/types/files.ts:13](). Agents can query indexed content to supply relevant context during execution through resource priming. The `getUploadExtractedTextPlan` function [api/server/services/Files/process.js:40]() determines the appropriate extraction method (OCR, RAG, or document parser).

For details, see [Encoding, OCR, RAG & Vector Search](#6.2).

Sources:
- [packages/data-provider/src/file-config.ts:37-103]()
- [packages/data-provider/src/types/files.ts:5-20]()
- [packages/data-provider/src/types/files.ts:91-93]()
- [api/server/services/Files/process.js:40]()

## Speech: STT and TTS

Speech-to-Text (STT) and Text-to-Speech (TTS) integration allows voice-based interactions within the chat interface. The `STTService` [api/server/services/Files/process.js:77]() handles the ingestion and transcription of audio buffers using backend audio processing pipelines. Client-side audio hooks and recorders interface with these backend endpoints to support streaming and playback. The `stt.supportedMimeTypes` [packages/data-provider/src/types/files.ts:98-100]() configuration dictates which audio formats are supported for transcription.

For details, see [Speech: STT and TTS](#6.3).

Sources:
- [api/server/services/Files/process.js:77]()
- [packages/data-provider/src/types/files.ts:98-100]()

### File Upload and Processing Flow

The following diagram bridges natural language upload concepts to the specific code functions and routes responsible for handling uploads in the backend codebase.

Title: File Upload and Processing Flow
```mermaid
graph TD
    Client["ClientUploadRequest (useUploadFileMutation)"] --> Route["POST /files (api/server/routes/files/files.js)"];
    Route --> Auth["verifyAgentUploadPermission"];
    Auth --> Endpoint["resolveUploadEndpoint"];
    Endpoint --> Process["processAgentFileUpload (api/server/services/Files/process.js)"];
    Process --> Sanitize["sanitizeFilename"];
    Sanitize --> StrategyMap["getStrategyFunctions (api/server/services/Files/strategies.js)"];
    StrategyMap --> Storage["handleFileUpload (e.g., uploadFileToS3)"];
    Storage --> Parse["extractFileContent"];
    Parse --> DB["updateFile (db.File.update)"];
    DB --> Response["sendUploadSuccess"];

    subgraph "Code Entity Space"
        Route
        Auth
        Endpoint
        Process
        Sanitize
        StrategyMap
        Storage
        Parse
        DB
        Response
    end
```
Sources:
- [api/server/services/Files/process.js:89-102]()
- [api/server/services/Files/strategies.js:78-222]()
- [client/src/data-provider/Files/mutations.ts:20-49]()

### File Deletion and Retention

File deletion utilizes `enqueueDeleteOperation` and `getDeleteMethod` to safely execute deletions across primary and secondary storage targets [api/server/services/Files/process.js:116-182]().

Title: File Deletion and Retention Flow
```mermaid
graph TD
    DeleteReq["UserDeleteRequest (useDeleteFilesMutation)"] --> ApiRoute["DELETE /files Route"];
    ApiRoute --> ProcessDel["processDeleteRequest"];
    ProcessDel --> GetDeleter["getDeleteMethod (api/server/services/Files/process.js)"];
    GetDeleter --> Enqueue["enqueueDeleteOperation"];
    Enqueue --> StrategyDelete["deleteFile (e.g., deleteFileFromS3)"];
    StrategyDelete --> RemoveDB["Database Record Removal (db.File.deleteMany)"];

    subgraph "Retention Sweep Engine"
        Leader["isLeader Check"] --> Sweep["sweepExpiredFilesWithDeps"];
        Sweep --> ProcessDel;
    end

    subgraph "Code Entity Space"
        ApiRoute
        ProcessDel
        GetDeleter
        Enqueue
        StrategyDelete
        RemoveDB
        Leader
        Sweep
    end
```
Sources:
- [api/server/services/Files/process.js:116-182]()
- [client/src/data-provider/Files/mutations.ts:180-187]()

### File Access Control

File access relies on middleware and schema scopes to verify file ownership and agent-based permissions before returning assets to clients.

Title: File Access Control Flow
```mermaid
graph TD
    Request["FileAccessRequest"] --> Middleware["fileAccessMiddleware"];
    Middleware --> CheckId["Verify file_id and userId"];
    CheckId --> Retrieve["Retrieve MongoFile (db.File.findById)"];
    Retrieve --> CheckTenant["Verify tenantId"];
    CheckTenant --> CheckOwner["Check File Ownership"];
    CheckOwner -- "Not Owner" --> AgentCheck["filterFilesByAgentAccess"];
    CheckOwner -- "Owner" --> Grant["Grant Access"];
    AgentCheck -- "Allowed" --> Grant;
    AgentCheck -- "Denied" --> Reject["Return 403/404 Error"];

    subgraph "Code Entity Space"
        Request
        Middleware
        CheckId
        Retrieve
        CheckTenant
        CheckOwner
        AgentCheck
        Grant
        Reject
    end
```
Sources:
- [packages/api/src/files/access.ts:1-40]() (example of file access logic)

---

