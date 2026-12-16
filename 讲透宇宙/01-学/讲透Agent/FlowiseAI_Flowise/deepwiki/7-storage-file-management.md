<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 7 Storage & File Management · fetched 2026-11-13 -->

# Storage & File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/agentflow/utils.ts](packages/components/nodes/agentflow/utils.ts)
- [packages/components/src/followUpPrompts.ts](packages/components/src/followUpPrompts.ts)
- [packages/components/src/storageUtils.ts](packages/components/src/storageUtils.ts)
- [packages/server/src/controllers/get-upload-file/index.ts](packages/server/src/controllers/get-upload-file/index.ts)
- [packages/server/src/utils/logger.ts](packages/server/src/utils/logger.ts)
- [packages/ui/src/ui-component/extended/FollowUpPrompts.jsx](packages/ui/src/ui-component/extended/FollowUpPrompts.jsx)
- [packages/ui/src/ui-component/markdown/Markdown.css](packages/ui/src/ui-component/markdown/Markdown.css)
- [packages/ui/src/views/agentexecutions/NodeExecutionDetails.jsx](packages/ui/src/views/agentexecutions/NodeExecutionDetails.jsx)

</details>



This section provides a high-level overview of Flowise's storage and file management subsystem, which handles file uploads, multi-modal image processing, document loaders, and web scraping. The system abstracts over multiple storage backends (`local`, `s3`, `gcs`, `azure`) and provides security validation, quota management, and stream retrieval [packages/components/src/storageUtils.ts:50-65]().

**Related Topics:**
- For multi-backend details, storage quotas, and configuration, see [Multi-Backend Storage System (#7.1)]()
- For file upload flows, MIME validation, and multi-modal handling, see [File Upload & Processing (#7.2)]()
- For document loaders, parsers, and web scrapers, see [Document Loaders & Web Scraping (#7.3)]()

## Storage Architecture Overview

Flowise implements a unified storage abstraction layer via `StorageProviderFactory` and `storageUtils.ts`, allowing seamless integration with local filesystems or cloud object stores based on the `STORAGE_TYPE` environment variable [packages/components/src/storageUtils.ts:12-65]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["Client File Request"]
        CloudStore["Cloud Storage Backend"]
    end

    subgraph "Code Entity Space"
        Factory["StorageProviderFactory.getProvider()"]
        Utils["storageUtils.ts"]
        Local["LocalStorageProvider"]
        S3["S3StorageProvider"]
        GCS["GCSStorageProvider"]
        Azure["AzureStorageProvider"]
    end

    Req -->|"Triggers"| Factory
    Factory -->|"Evaluates STORAGE_TYPE"| Utils
    Utils --> Local
    Utils --> S3
    Utils --> GCS
    Utils --> Azure
    S3 -.->|"Cloud Object"| CloudStore
    GCS -.->|"Cloud Object"| CloudStore
    Azure -.->|"Cloud Object"| CloudStore

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging storage user requests to `StorageProviderFactory` and backend providers.*

**Sources:** [packages/components/src/storageUtils.ts:12-65](), [packages/server/src/utils/logger.ts:11-14]()

## Core Storage Operations

File operations such as storing base64 assets, streaming attachments, and checking quotas are routed through unified helper functions. For instance, file retrieval and streaming are managed securely through controllers like `streamUploadedFile` [packages/server/src/controllers/get-upload-file/index.ts:11-71]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Upload["File Upload Flow"]
        Stream["File Stream Request"]
    end

    subgraph "Code Entity Space"
        Controller["streamUploadedFile() in index.ts"]
        Validator["isUnsafeFilePath()"]
        StreamUtils["streamStorageFile() in storageUtils.ts"]
        Provider["StorageProviderFactory"]
    end

    Upload --> Provider
    Stream --> Controller
    Controller -->|"Validates UUID & Path"| Validator
    Validator -->|"Calls"| StreamUtils
    StreamUtils -->|"Delegates"| Provider

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Flow of file requests through validation and streaming code entities.*

**Sources:** [packages/server/src/controllers/get-upload-file/index.ts:11-71](), [packages/components/src/storageUtils.ts:87-95]()

## Security & Path Validation

To protect against vulnerabilities such as path traversal and MIME spoofing, Flowise validates file paths and inputs prior to execution [packages/server/src/controllers/get-upload-file/index.ts:21-33](). Request logging and sanitization helpers in `logger.ts` also mask sensitive fields and headers before persisting logs [packages/server/src/utils/logger.ts:57-90]().

**Sources:** [packages/server/src/controllers/get-upload-file/index.ts:21-33](), [packages/server/src/utils/logger.ts:57-90]()

---

For detailed technical breakdowns, refer to the child pages:
- [Multi-Backend Storage System (#7.1)]() — Covers `storageUtils.ts`, configuration options, and backend implementations.
- [File Upload & Processing (#7.2)]() — Covers upload workflows, MIME validation, and multi-modal support.
- [Document Loaders & Web Scraping (#7.3)]() — Covers scrapers (Puppeteer, Playwright, Cheerio) and document loaders.

---

