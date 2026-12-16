<!-- source: DeepWiki mcp.deepwiki.com · repo VectifyAI/PageIndex · page 4 SDK & Client API · fetched 2026-11-19 -->

# SDK & Client API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/client.py](pageindex/client.py)

</details>



This page provides an overview of the Python SDK surface in PageIndex, centered around `PageIndexClient` and its pinned subclasses (`PageIndexLocalClient` and `PageIndexCloudClient`), alongside the underlying `LocalAPI` and `CloudAPI` adapters that power self-hosted and cloud execution modes [pageindex/client.py:1-12](), [pageindex/cloud_api.py:17-20](), [pageindex/local_api.py:37-38]().

For deep technical details, implementation specifics, and complete API contracts, see the child pages:
- [PageIndexClient Reference](#4.1)
- [Local API & Document Store](#4.2)
- [Cloud API Client](#4.3)
- [Types, Errors & Imaging Helpers](#4.4)

Sources: [pageindex/client.py:1-12](), [pageindex/cloud_api.py:17-20](), [pageindex/local_api.py:37-38]()

## SDK Architecture & Client Routing

The PageIndex SDK provides a unified client surface [pageindex/client.py:1-12]() that dynamically resolves execution slots based on configuration parameters or environment variables [pageindex/client.py:143-174](). Depending on whether a local model or a cloud API key is provided, requests are routed either to local processing engines via `LocalAPI` [pageindex/local_api.py:37-38]() or to remote endpoints via `CloudAPI` [pageindex/cloud_api.py:17-20]().

Diagram: SDK routing from natural language intent to code entities.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Client["PageIndexClient"]
        LocalSub["PageIndexLocalClient"]
        CloudSub["PageIndexCloudClient"]
        LAPI["LocalAPI"]
        CAPI["CloudAPI"]
        Store["DocStore"]
    end

    subgraph "Natural Language Space"
        UserCode["User Application Code"]
        LocalMode["Local Self-Hosted Execution"]
        CloudMode["Managed Cloud Service"]
    end

    UserCode --> Client
    Client --> LocalSub
    Client --> CloudSub
    LocalSub --> LAPI
    CloudSub --> CAPI
    LAPI --> Store

    LocalSub -.-> LocalMode
    CloudSub -.-> CloudMode
```
Sources: [pageindex/client.py:1-12](), [pageindex/cloud_api.py:17-20](), [pageindex/local_api.py:37-38]()

## PageIndexClient Reference

The `PageIndexClient` handles parameter validation, slot resolution for indexing and chat models, and method dispatch [pageindex/client.py:1-12](). For specific parameters, slot resolution rules (`index`/`chat`, model and backend arguments), document submission, tree retrieval, structure queries, page content fetching, OCR access, folders, and citation parsing, refer to the child page.

For details, see [PageIndexClient Reference](#4.1).

Sources: [pageindex/client.py:1-12](), [pageindex/client.py:124-174]()

## Local API & Document Store

When operating in local mode, `LocalAPI` orchestrates document parsing (using the flash or standard indexing paths) and coordinates persistence through `DocStore` [pageindex/local_api.py:37-48](). It manages `manifest.json`, `doc.json`, `tree.json`, and `pages.json`, ensuring atomic file writes and handling surrogate character scrubbing [pageindex/local_api.py:20-27]().

For details, see [Local API & Document Store](#4.2).

Sources: [pageindex/local_api.py:20-48](), [pageindex/local_api.py:60-161]()

Diagram: Persistence and entity mapping for local storage.

```mermaid
graph TD
    subgraph "Code Entity Space"
        LocalAPI["LocalAPI"]
        DocStore["DocStore"]
        Manifest["manifest.json"]
        DocJSON["doc.json"]
        TreeJSON["tree.json"]
        PagesJSON["pages.json"]
    end

    subgraph "Natural Language Space"
        Workspace["Local Workspace Storage"]
        DocRegistry["Global Document Registry"]
        DocTree["Hierarchical Tree Structure"]
    end

    LocalAPI --> DocStore
    DocStore -- "writes" --> Manifest
    DocStore -- "writes" --> DocJSON
    DocStore -- "writes" --> TreeJSON
    DocStore -- "writes" --> PagesJSON

    Manifest -.-> DocRegistry
    TreeJSON -.-> DocTree
    DocStore -.-> Workspace
```
Sources: [pageindex/local_api.py:37-48](), [pageindex/local_api.py:140-161]()

## Cloud API Client

The `CloudAPI` class provides a Python interface over the PageIndex cloud HTTP surface [pageindex/cloud_api.py:17-20](). It handles document uploads with polling, tree/OCR/block/image endpoints, retrieval submissions, chat completions with Server-Sent Events (SSE) streaming, folder management, beta headers, and structured error propagation [pageindex/cloud_api.py:38-183]().

For details, see [Cloud API Client](#4.3).

Sources: [pageindex/cloud_api.py:17-183]()

## Types, Errors & Imaging Helpers

The SDK maintains type safety and robust error handling through shared modules. `types.py` supplies TypedDict definitions and `py.typed` markers, `errors.py` defines the `PageIndexAPIError` taxonomy, and `imaging.py` offers page rendering and base64 image conversion utilities necessary for multimodal RAG workflows.

For details, see [Types, Errors & Imaging Helpers](#4.4).

Sources: [pageindex/client.py:13-14](), [pageindex/local_api.py:13-14](), [pageindex/cloud_api.py:8-10]()

---

