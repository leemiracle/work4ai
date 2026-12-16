<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-Windows · page 3 Model Management · fetched 2026-11-18 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.HuggingFace/Catalog.cs](LlamaApp.HuggingFace/Catalog.cs)
- [LlamaApp.HuggingFace/HubClient.cs](LlamaApp.HuggingFace/HubClient.cs)
- [LlamaApp.HuggingFace/HubJsonContext.cs](LlamaApp.HuggingFace/HubJsonContext.cs)
- [LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs](LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs)
- [LlamaApp.Tests/CatalogTests.cs](LlamaApp.Tests/CatalogTests.cs)
- [README.md](README.md)
- [Views/DownloadFailurePresentation.cs](Views/DownloadFailurePresentation.cs)

</details>



This parent page provides an architectural overview of how models are discovered, downloaded, imported, and located across the remote catalog, the Hugging Face Hub, and local user directories within the Llama for Windows application. 

Model management bridges remote repositories and the local runtime via unified abstractions like `IModel` [LlamaApp.Common/IModel.cs:1-33]() and `IModelSource` [LlamaApp.HuggingFace/Catalog.cs:15](). Detailed implementations, edge cases, and granular workflows are documented in the child pages linked below.

---

## Catalog and Hugging Face Hub Client

The application discovers remote models primarily through a curated catalog parsed from `https://llama.app/v1/catalog.json` [LlamaApp.HuggingFace/Catalog.cs:18](). The `Catalog` class implements `IModelSource` [LlamaApp.HuggingFace/Catalog.cs:15]() to fetch family hierarchies, sizes, and quant builds (`FetchFamiliesAsync` [LlamaApp.HuggingFace/Catalog.cs:25](), `FetchAsync` [LlamaApp.HuggingFace/Catalog.cs:35]()), flattening them into `Repository` records [LlamaApp.HuggingFace/Catalog.cs:94-118](). JSON parsing leverages source-generated serialization contexts in `HubJsonContext` [LlamaApp.HuggingFace/HubJsonContext.cs:15-24]().

Additionally, the `HubClient` enables broader search queries against the Hugging Face Hub (`GET /api/models`), while `HubUserInfoClient` manages authenticated user context through the `/whoami-v2` endpoint with bearer token validation [LlamaApp.HuggingFace/HubClient.cs:29-142](). Repo tree and file size lookups are handled via `ListRepoFilesAsync` and `ListRepoFileSizesAsync`, with structured exceptions like `HubSearchException` surfacing HTTP rejections [LlamaApp.HuggingFace/HubClient.cs:18-27]().

For detailed information on catalog schemas, `Repository` records, `IModel`/`IModelSource` abstractions, Hub search filters, avatar handling, and failure classifications, see [Catalog and Hugging Face Hub Client](#3.1).

Sources:
- `LlamaApp.HuggingFace/Catalog.cs:1-170`
- `LlamaApp.HuggingFace/HubClient.cs:18-142`
- `LlamaApp.HuggingFace/HubJsonContext.cs:15-24`
- `LlamaApp.Common/IModel.cs:1-33`

---

## Downloads and Progress Tracking

Once a model build is selected from the catalog or Hub search results, the download subsystem orchestrates retrieval. Downloads are handled asynchronously via methods such as `DownloadModelAsync`, integrating real-time Server-Sent Events (SSE) progress reporting and state accumulation into `ModelDownloadProgress` structures. 

Failure classification is managed by `DownloadFailurePresentation`, which translates raw HTTP statuses and exception types into structured `DownloadFailure` models [Views/DownloadFailurePresentation.cs:39-53]() and formats toast notification strings [Views/DownloadFailurePresentation.cs:62-71](). The system supports interruption flows including pause, resume, and cancellation.

For details on SSE progress parsing, download match rules, and failure presentation, see [Downloads and Progress Tracking](#3.2).

Sources:
- `LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:1-44`
- `Views/DownloadFailurePresentation.cs:17-80`
- `LlamaApp.HuggingFace/Catalog.cs:1-170`

---

## Local Models: Import, Enrolled Folders and File Location

Locally stored models are processed via `LocalModelImport`, which handles user-provided `.gguf` files and managed directory migrations. The application continuously monitors user directories using `EnrolledFolderWatcher` and `EnrolledFolderScanner`. 

Parsed metadata from files (`GgufFile` and `GgufMetadata`) feeds into `ModelFileLocator` to track model presence, missing snapshots, and local file locations, providing direct integration with Windows Explorer.

For details on local scanning logic, GGUF metadata parsing, snapshot tracking, and managed directory handling, see [Local Models: Import, Enrolled Folders and File Location](#3.3).

Sources:
- `LlamaApp.HuggingFace/Catalog.cs:138-170`

---

## Architecture Diagrams

### Diagram: Model Catalog & Hub Client Architecture (Natural Language to Code Space)
This diagram bridges natural language concepts of remote discovery to code entities, showing how `Catalog` and `HubClient` interact with remote endpoints and source-generated JSON metadata.

```mermaid
graph TD
    UserInterface["User Interface / Browse Panel"] -->|"Calls FetchFamiliesAsync"| CatalogClass["Catalog (LlamaApp.HuggingFace.Catalog)"]
    UserInterface -->|"Queries Search"| HubClientClass["HubClient (LlamaApp.HuggingFace.HubClient)"]
    CatalogClass -->|"Implements IModelSource"| IModelSourceInterface["IModelSource (LlamaApp.Common.IModelSource)"]
    CatalogClass -->|"Deserializes via HubJsonContext"| JsonContext["HubJsonContext (LlamaApp.HuggingFace.HubJsonContext)"]
    CatalogClass -->|"HTTP GET catalog.json"| HttpClientRemote["HttpClient (CatalogUrl)"]
    HubClientClass -->|"Queries api/models"| HubApi["Hugging Face API (/api/models)"]
    HubClientClass -->|"Invokes WhoAmI"| UserInfoClient["HubUserInfoClient (whoami-v2)"]
    HubClientClass -->|"Throws on error"| HubSearchEx["HubSearchException (LlamaApp.HuggingFace.HubSearchException)"]
```
Sources:
- `LlamaApp.HuggingFace/Catalog.cs:15-59`
- `LlamaApp.HuggingFace/HubClient.cs:18-142`
- `LlamaApp.HuggingFace/HubJsonContext.cs:15-24`

### Diagram: Download, Progress, and Local File Management Pipeline (Natural Language to Code Space)
This diagram maps download orchestration, failure classification, and local scanning to their corresponding classes and helper routines in the codebase.

```mermaid
graph TD
    CatalogSelection["Catalog / Hub Selection"] -->|"Initiates DownloadModelAsync"| DownloadManager["Download Manager"]
    DownloadManager -->|"Tracks Progress via SSE"| ProgressState["ModelDownloadProgress (LlamaApp.Common)"]
    ProgressState -->|"Drives Report"| FailurePresentation["DownloadFailurePresentation (Views.DownloadFailurePresentation)"]
    FailurePresentation -->|"Classifies via"| Classifier["DownloadFailureClassifier"]
    DownloadManager -->|"Saves .gguf to Disk"| LocalScan["EnrolledFolderScanner / Watcher"]
    LocalScan -->|"Parses Metadata"| GgufParser["GgufFile & GgufMetadata"]
    GgufParser -->|"Locates Files"| FileLocator["ModelFileLocator"]
```
Sources:
- `LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:1-44`
- `Views/DownloadFailurePresentation.cs:17-80`
- `LlamaApp.HuggingFace/Catalog.cs:138-170`

---

