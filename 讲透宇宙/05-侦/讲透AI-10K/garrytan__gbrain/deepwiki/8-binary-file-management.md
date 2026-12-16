<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 8 Binary File Management · fetched 2026-11-19 -->

# Binary File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check-bun-test-timeout.sh](scripts/check-bun-test-timeout.sh)
- [scripts/check-test-isolation.sh](scripts/check-test-isolation.sh)
- [src/commands/files.ts](src/commands/files.ts)
- [src/core/link-semantics-pack.ts](src/core/link-semantics-pack.ts)
- [src/core/ops/files.ts](src/core/ops/files.ts)
- [src/core/ops/sync-status.ts](src/core/ops/sync-status.ts)
- [src/core/storage.ts](src/core/storage.ts)
- [src/core/storage/local.ts](src/core/storage/local.ts)
- [src/core/storage/s3.ts](src/core/storage/s3.ts)
- [src/core/storage/supabase.ts](src/core/storage/supabase.ts)
- [test/brain-durability-hook.serial.test.ts](test/brain-durability-hook.serial.test.ts)
- [test/e2e/doctor-progress.test.ts](test/e2e/doctor-progress.test.ts)
- [test/e2e/graph-quality.test.ts](test/e2e/graph-quality.test.ts)
- [test/e2e/jsonb-roundtrip.test.ts](test/e2e/jsonb-roundtrip.test.ts)
- [test/e2e/migration-flow.test.ts](test/e2e/migration-flow.test.ts)
- [test/e2e/minions-resilience.test.ts](test/e2e/minions-resilience.test.ts)
- [test/e2e/multi-source.test.ts](test/e2e/multi-source.test.ts)
- [test/e2e/search-quality.test.ts](test/e2e/search-quality.test.ts)
- [test/e2e/single-write-fast-path-postgres.test.ts](test/e2e/single-write-fast-path-postgres.test.ts)
- [test/files.test.ts](test/files.test.ts)
- [test/import-file.test.ts](test/import-file.test.ts)
- [test/scripts/check-test-isolation-r8.test.ts](test/scripts/check-test-isolation-r8.test.ts)
- [test/scripts/check-test-isolation-r9.test.ts](test/scripts/check-test-isolation-r9.test.ts)
- [test/scripts/check-test-isolation.test.ts](test/scripts/check-test-isolation.test.ts)
- [test/storage-backfill.test.ts](test/storage-backfill.test.ts)
- [test/storage-upload-file.test.ts](test/storage-upload-file.test.ts)
- [test/write-verify-guard.test.ts](test/write-verify-guard.test.ts)

</details>



## Purpose and Scope

The `gbrain files` subsystem manages binary files (images, videos, PDFs, etc.) associated with the knowledge base. It implements a migration lifecycle for files that moves data from local disk storage to mirrored cloud backends and eventually to redirected references, maintaining integrity and usability throughout.

This page gives a high-level overview of the file migration lifecycle stages (local → mirrored → redirected → cleaned), the role of `.redirect` breadcrumbs and `.supabase` markers, the abstract `StorageBackend` interface and its main implementations, the transparent file resolver, and storage tiering concepts. 

For comprehensive technical details, see the child pages:
- [Storage Backends & File Resolver](#8.1) — StorageBackend interface, S3/Supabase/local backends, the file-resolver chain, and the migration ledger.
- [Storage Tiering & gbrain.yml](#8.2) — db_tracked vs db_only tiers, loadStorageConfig parsing of gbrain.yml, path-segment matching, derive-phase defaults, automatic .gitignore management, and silent-death doctor checks.

Sources: [src/commands/files.ts:95-150]()

---

## File Migration Lifecycle

GBrain handles binary files through a staged migration to external storage backends, enabling efficient offload of large assets while preserving local usability and references. Files transition through these states with associated local and cloud artifacts:

| State         | Description                                                            | Local Artifacts                              | Cloud Storage                      |
|---------------|------------------------------------------------------------------------|----------------------------------------------|----------------------------------|
| **Local**     | Files live solely on disk in the brain repo.                         | Original file                                | None                             |
| **Mirrored**  | Files uploaded to cloud, but local copies remain intact.             | Original file + `.supabase` marker file     | Full copy stored in the backend  |
| **Redirected**| Local files removed and replaced with `.redirect.yaml` breadcrumbs pointing to remote storage. | `.redirect.yaml` breadcrumbs (v0.9+) or legacy `.redirect` | Full copy stored in the backend  |
| **Cleaned**   | Breadcrumb files deleted locally; cloud storage is authoritative.   | No local copy                               | Full copy stored in the backend  |

### Migration Commands & Workflow

The `gbrain files` command provides subcommands to manage this lifecycle:
- `mirror <dir>`: Uploads files from a directory to the configured backend and writes `.supabase` marker files to indicate mirroring [src/commands/files.ts:110]().
- `redirect <dir>`: Deletes local files in a directory and replaces them with `.redirect.yaml` metadata files containing storage location, SHA-256 hash, media type, upload timestamp, and other info [src/commands/files.ts:117]().
- `restore <dir>`: Downloads missing redirected or mirrored files back to local disk to restore presence [src/commands/files.ts:120]().
- `clean <dir>`: Removes `.redirect.yaml` breadcrumbs after migration is complete to finalize reliance solely on cloud storage [src/commands/files.ts:123]().
- `upload <file> --page <slug>`: Uploads a single file linked to a specific page [src/commands/files.ts:102]().
- `sync <dir>`: Uploads an entire directory to storage [src/commands/files.ts:105]().

Maintaining this migration lifecycle ensures local files can be managed efficiently at scale while preserving exact references and content authenticity.

Sources: [src/commands/files.ts:95-150]()

---

## Transparent File Resolution

The core `resolveFile(filePath)` function abstracts all file access, seamlessly handling local files, redirect breadcrumbs, legacy redirects, and supabase markers. It encapsulates a fallback chain:

- Confirm path traversal safety.  
- Check if the local file exists and return immediately if so.  
- Otherwise, attempt to locate and parse a `.redirect.yaml` file pointing to remote storage, fetch the file bytes from there.  
- If no `.redirect.yaml`, fall back to legacy `.redirect` redirects.  
- If no legacy redirect, check for `.supabase` marker files that indicate mirrored file presence in cloud storage, and attempt to download.  
- On failure, optionally fallback to local file if possible, or throw a file-not-found error.

This layered resolution allows clients to transparently access files regardless of their migration state.

### File Resolver Resolution Flow

```mermaid
graph TD
    Start["resolveFile"] --> Security["validatePathTraversal"]
    Security --> CheckLocal{"LocalFileExists"}
    CheckLocal -- Yes --> ReturnLocal["ReturnLocalData"]
    CheckLocal -- No --> CheckRedirectYaml{"ExistsRedirectYaml"}
    CheckRedirectYaml -- Yes --> ParseYaml["ParseRedirectYaml"]
    ParseYaml --> StorageDownload1["DownloadStorageBackend"]
    StorageDownload1 --> ReturnRedirect["ReturnRedirectedData"]
    CheckRedirectYaml -- No --> CheckLegacyRedirect{"ExistsLegacyRedirect"}
    CheckLegacyRedirect -- Yes --> ParseLegacy["ParseLegacyRedirect"]
    ParseLegacy --> StorageDownload2["DownloadStorageBackend"]
    StorageDownload2 --> ReturnLegacyRedirect["ReturnLegacyData"]
    CheckLegacyRedirect -- No --> CheckMarker{"ExistsSupabaseMarker"}
    CheckMarker -- Yes --> ReadMarker["ParseMarker"]
    ReadMarker --> TryStorageDownload["DownloadByPrefix"]
    TryStorageDownload -- Success --> ReturnStorage["ReturnStorageData"]
    TryStorageDownload -- Failure --> LocalFallback["TryLocalFallback"]
    LocalFallback -- No --> Throw["ThrowNotFoundError"]
    CheckMarker -- No --> Throw
```
Sources: [src/commands/files.ts:1-117]()

---

## StorageBackend Interface and Implementations

The `StorageBackend` interface defines the contract for managed storage: uploading, downloading, deleting files, checking existence, listing, and generating signed URLs. It abstracts the storage mechanism in a polymorphic way.

### Significant Implementations

- **SupabaseStorage**: Uses Supabase's Storage REST API with two upload strategies:  
  - Files < 100 MB use a single POST request upload via `uploadStandard` [src/core/storage/supabase.ts:48-50](), [src/core/storage/supabase.ts:78-93]().  
  - Files ≥ 100 MB employ TUS resumable uploads via `uploadTus` in 6 MB chunks with retry and exponential backoff logic [src/core/storage/supabase.ts:48-50](), [src/core/storage/supabase.ts:95-177]().  
  - The `uploadFile` method handles large files by reading chunks directly from disk, ensuring memory usage is bounded by the chunk size [src/core/storage/supabase.ts:55-76]().

- **S3Storage**: Supports AWS S3 and compatible services like Cloudflare R2 and MinIO. It uses multipart uploads for large files, streaming parts from disk to keep memory usage bounded [src/core/storage/s3.ts:78-123]().

- **LocalStorage**: Stores files purely on local filesystem; used for development and testing [src/core/storage/local.ts:11-86]().

### Storage Architecture Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StorageProvider["Storage Provider"]
        FileResolver["File Resolver"]
        StorageFactory["Storage Factory"]
    end

    subgraph "CodeEntitySpace"
        StorageBackend["Interface: StorageBackend"]
        SupabaseStorage["Class: SupabaseStorage"]
        S3Storage["Class: S3Storage"]
        LocalStorage["Class: LocalStorage"]
        createStorage["Function: createStorage"]
        uploadTus["Method: uploadTus"]
        uploadFileSupabase["Method: SupabaseStorage.uploadFile"]
        uploadFileS3["Method: S3Storage.uploadFile"]
        resolveFile["Function: resolveFile"]
    end

    StorageProvider --> StorageBackend
    StorageFactory --> createStorage
    createStorage --> StorageBackend
    StorageBackend --> SupabaseStorage
    StorageBackend --> S3Storage
    StorageBackend --> LocalStorage
    SupabaseStorage --> uploadTus
    SupabaseStorage --> uploadFileSupabase
    S3Storage --> uploadFileS3
    FileResolver --> resolveFile
    resolveFile --> StorageBackend
```
Sources: [src/core/storage/supabase.ts:19-177](), [src/core/storage/s3.ts:31-123](), [src/core/storage/local.ts:11-86]()

---

## Storage Tiering & gbrain.yml (High-Level Overview)

GBrain supports sophisticated storage tiering via the `storage` section in the `gbrain.yml` configuration file, enabling separation of version-controlled human-edited content from bulk machine-generated data. This helps keep git repositories lean by offloading large binary or transient data to the database or cloud storage.

### Tier Types

- **db_tracked:** Directories under version control and committed to git (e.g., `people/`, `concepts/`). These files live both on disk and tracked in the DB.  
- **db_only:** Directories intended for large, generated content stored only in the database/cloud backend with a local cache for convenience. These directories are automatically added to `.gitignore` during `gbrain sync` to prevent bloating git history.

For comprehensive details on loading, segment matching, derive-phase defaults, and doctor validation, see [Storage Tiering & gbrain.yml](#8.2).

Sources: [src/commands/files.ts:95-150]()

---

## File Metadata Tracking and Safety Controls

All binary files tracked by GBrain appear in the SQL `files` table, which maintains metadata attributes such as filename, storage path, content hash (SHA-256), MIME type, size, and creation timestamp [src/commands/files.ts:15-25](). Crucially, the table only stores metadata, never blobs, ensuring that storage backends handle actual bytes.

### Fail-Closed Enforcement on Storage Backend Presence

Any `files` subsystem command that relies on storage (upload, sync, redirect, etc.) runs a preliminary check using the `requireStorageBackend()` function at command start [src/commands/files.ts:81-93](). If no storage backend is configured in the brain configuration, the command refuses to proceed, printing `noStorageBackendMessage()` and exiting immediately [src/commands/files.ts:61-69](), [src/commands/files.ts:84-89]().

This fail-closed approach prevents:
- Insertion of DB file rows without actual file bytes uploaded.  
- Deletion or unlinking of local files that are not safely stored remotely.

### File Commands and Storage Safety Check Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CommandDispatcher["CLI Command Dispatcher"]
        StoragePrecondition["Storage Precondition"]
        FileRecordTable["Files Metadata Table"]
    end

    subgraph "CodeEntitySpace"
        runFiles["Function: runFiles"]
        requireStorageBackend["Function: requireStorageBackend"]
        noStorageBackendMessage["Function: noStorageBackendMessage"]
        filesTable["SQL Table: files"]
    end

    CommandDispatcher --> runFiles
    runFiles --> requireStorageBackend
    requireStorageBackend --> noStorageBackendMessage
    requireStorageBackend --> filesTable
```
Sources: [src/commands/files.ts:61-93](), [src/commands/files.ts:95-150]()

---

## Summary

GBrain's binary file management system orchestrates the lifecycle of assets from local disk storage through cloud mirroring, redirection, and final cleanup. The system embodies:

- A staged migration lifecycle to ensure safe, incremental offload of files.  
- Transparent file resolution that abstracts access across local and remote storage transparently.  
- A polymorphic `StorageBackend` interface with implementations for Supabase, S3, and local backends including large-file optimized uploads.  
- Strong metadata tracking in the database that separates binary blobs from page text data.  
- Storage tiering configuration via `gbrain.yml` that delineates version-controlled versus bulk db-only content with automation for `.gitignore` and restoration.  
- Fail-closed precondition checks on storage backend presence to maintain file integrity and consistency.

For in-depth technical detail, please consult the child pages:
- [Storage Backends & File Resolver](#8.1)
- [Storage Tiering & gbrain.yml](#8.2)

Sources: [src/commands/files.ts:1-150](), [src/core/storage/supabase.ts:1-177]()

---

