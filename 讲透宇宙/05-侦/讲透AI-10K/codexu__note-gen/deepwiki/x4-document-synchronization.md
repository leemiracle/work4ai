<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · extra page Document Synchronization · fetched 2026-11-19 -->

# Document Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/editor/markdown/sync/conflict-dialog.tsx](src/app/core/main/editor/markdown/sync/conflict-dialog.tsx)
- [src/app/core/main/editor/markdown/sync/history-sheet.tsx](src/app/core/main/editor/markdown/sync/history-sheet.tsx)
- [src/app/core/main/editor/markdown/sync/pull-button.tsx](src/app/core/main/editor/markdown/sync/pull-button.tsx)
- [src/app/core/main/editor/markdown/sync/sync-button.tsx](src/app/core/main/editor/markdown/sync/sync-button.tsx)
- [src/app/core/main/file/folder-item/sync-folder.tsx](src/app/core/main/file/folder-item/sync-folder.tsx)
- [src/hooks/use-sync-settings.ts](src/hooks/use-sync-settings.ts)
- [src/lib/sync/auto-sync.ts](src/lib/sync/auto-sync.ts)
- [src/lib/sync/folder-sync-helper.ts](src/lib/sync/folder-sync-helper.ts)
- [src/lib/sync/folder-sync-payload.ts](src/lib/sync/folder-sync-payload.ts)
- [src/lib/sync/folder-sync.ts](src/lib/sync/folder-sync.ts)
- [src/lib/sync/gitea.ts](src/lib/sync/gitea.ts)
- [src/lib/sync/gitlab.ts](src/lib/sync/gitlab.ts)
- [src/lib/sync/sync-manager.ts](src/lib/sync/sync-manager.ts)
- [src/lib/sync/sync-push-queue.ts](src/lib/sync/sync-push-queue.ts)

</details>



This document covers the document synchronization system within NoteGen's Writing Module, which enables automatic and manual synchronization of markdown files to cloud providers. The system supports Git-based providers (GitHub, Gitee, GitLab, Gitea) and storage-based providers (S3, WebDAV), providing version history management and conflict resolution.

## System Overview

The document synchronization system operates at the individual file level, uploading markdown documents to configured repositories whenever content changes occur. It utilizes a background queue system to manage uploads without blocking the user interface.

```mermaid
graph TB
    subgraph "Editor Layer"
        TiptapEditor["Tiptap Editor"]
        EditorEvents["emitter.emit('article-saved')"]
    end
    
    subgraph "Sync Management"
        SyncPushQueue["SyncPushQueue Class"]
        AutoSyncHandler["auto-sync.ts Logic"]
        ConflictResolution["conflict-resolution.ts"]
    end
    
    subgraph "Provider Modules"
        GitHubLib["github.ts"]
        GiteeLib["gitee.ts"]
        GitLabLib["gitlab.ts"]
        GiteaLib["gitea.ts"]
        S3Lib["s3.ts"]
        WebDAVLib["webdav.ts"]
    end
    
    subgraph "Storage & Config"
        TauriStore["store.json (Settings)"]
        FileSystem["@tauri-apps/plugin-fs"]
    end
    
    TiptapEditor --> EditorEvents
    EditorEvents --> SyncPushQueue
    SyncPushQueue --> AutoSyncHandler
    AutoSyncHandler --> GitHubLib
    AutoSyncHandler --> GiteeLib
    AutoSyncHandler --> GitLabLib
    AutoSyncHandler --> GiteaLib
    AutoSyncHandler --> S3Lib
    AutoSyncHandler --> WebDAVLib
    
    AutoSyncHandler --> ConflictResolution
    AutoSyncHandler --> TauriStore
    AutoSyncHandler --> FileSystem
    
    style SyncPushQueue fill:#e1f5fe
    style AutoSyncHandler fill:#e8f5e8
    style ConflictResolution fill:#fff3e0
```

**Sources:** [src/lib/sync/sync-push-queue.ts:63-91](), [src/lib/sync/auto-sync.ts:1-26](), [src/lib/sync/sync-manager.ts:103-117]()

## Manual Synchronization

Manual synchronization is triggered through the `SyncButton` or `PullButton` components in the editor toolbar. The system differentiates between "Pushing" (uploading local changes) and "Pulling" (fetching remote updates).

### Push Process Flow
The `SyncButton` handles manual uploads by reading the file from the local workspace and invoking the provider-specific upload function.

```mermaid
flowchart TD
    TriggerPush["User clicks SyncButton"]
    ReadConfig["Load primaryBackupMethod from store.json"]
    GetContent["readTextFile from local path"]
    GenMsg["generateCommitMessage via AI"]
    GetSHA["Get remote file SHA (Git providers)"]
    Upload["Call provider.uploadFile()"]
    Notify["emitter.emit('sync-push-completed')"]
    
    TriggerPush --> ReadConfig
    ReadConfig --> GetContent
    GetContent --> GenMsg
    GenMsg --> GetSHA
    GetSHA --> Upload
    Upload --> Notify
```

**Sources:** [src/app/core/main/editor/markdown/sync/sync-button.tsx:103-198](), [src/lib/sync/github.ts:133-172]()

### AI-Generated Commit Messages
When pushing to Git providers, the system can generate commit messages using AI. The `generateCommitMessage` function sends the first 1000 characters of the document to the configured AI model with a prompt to generate a concise summary.

**Sources:** [src/app/core/main/editor/markdown/sync/sync-button.tsx:87-100]()

## Automatic Synchronization

Automatic synchronization is managed by the `SyncPushQueue`, which implements an "Idle Threshold" strategy to avoid excessive API calls during active typing.

### Idle Threshold Logic
1.  **Input Detection**: The queue listens for `editor-input` and `article-saved` events [src/lib/sync/sync-push-queue.ts:98-107]().
2.  **Debouncing**: Every change resets a timer. The synchronization only triggers if the user has been idle for a duration defined by the `autoSync` setting (defaulting to several seconds) [src/lib/sync/sync-push-queue.ts:173-197]().
3.  **Queue Processing**: The `flush()` method groups tasks by path, ensuring only the latest version of a file is pushed if multiple changes occurred during the idle period [src/lib/sync/sync-push-queue.ts:203-219]().

**Sources:** [src/lib/sync/sync-push-queue.ts:69-82](), [src/lib/sync/sync-push-queue.ts:145-168]()

## Conflict Resolution

NoteGen implements a robust conflict detection system by comparing local file metadata with remote state.

### Detection Mechanism
The `compareFileVersions` function in `auto-sync.ts` evaluates the sync state:
- **`synced`**: Local SHA matches the recorded remote SHA.
- **`pull`**: Remote SHA has changed since the last sync.
- **`push`**: Local content has changed, but remote remains the same as the last recorded state.
- **`conflict`**: Both local and remote have changed independently.

### Conflict Handling
When a conflict is detected, the `ConflictDialog` component is presented to the user. It performs a line-by-line diff using a simple comparison algorithm to highlight additions and removals between the `localContent` (from Tiptap) and `remoteContent` (fetched via provider API).

| Action | Logic |
| :--- | :--- |
| **Keep Local** | Updates the local sync timestamp to match the remote, effectively "ignoring" the remote change until the next local save [src/app/core/main/editor/markdown/sync/conflict-dialog.tsx:106-122](). |
| **Keep Remote** | Overwrites the local file using `saveLocalFile` and updates the editor content via `editor.commands.setContent` [src/app/core/main/editor/markdown/sync/conflict-dialog.tsx:124-141](). |

**Sources:** [src/lib/sync/auto-sync.ts:107-155](), [src/app/core/main/editor/markdown/sync/conflict-dialog.tsx:27-67](), [src/app/core/main/editor/markdown/sync/pull-button.tsx:132-170]()

## Version History

The `HistorySheet` component allows users to browse and restore previous versions of a document by interacting with the Git provider's Commit API.

1.  **Fetching History**: The component calls provider-specific functions like `getGithubFileCommits` or `getGiteaFileCommits` [src/app/core/main/editor/markdown/sync/history-sheet.tsx:70-92]().
2.  **Normalization**: Commit data (SHA, message, author, date) is normalized into a standard `CommitInfo` interface [src/app/core/main/editor/markdown/sync/history-sheet.tsx:132-142]().
3.  **Restoration**: When a user selects a version, the system fetches the file content at that specific `commitSha`, saves it locally, and reloads the editor [src/app/core/main/editor/markdown/sync/history-sheet.tsx:165-200]().

**Sources:** [src/app/core/main/editor/markdown/sync/history-sheet.tsx:21-30](), [src/lib/sync/gitea.ts:246-258]()

## Folder Synchronization

Beyond individual file sync, NoteGen supports bulk synchronization of entire directories via the `FolderSync` class.

- **Collection**: Uses `collectMarkdownFiles` to find all `.md` files in a local path [src/lib/sync/folder-sync.ts:46]().
- **Batching**:
    - **GitHub**: Uses the Trees API to create a single commit with multiple blobs [src/lib/sync/folder-sync.ts:198-230]().
    - **GitLab**: Uses the Commits API with an array of `actions` (create/update) [src/lib/sync/folder-sync-payload.ts:45-52]().
    - **Gitea/Gitee**: Typically falls back to sequential uploads if batch APIs are unavailable [src/lib/sync/folder-sync.ts:102-110]().

**Sources:** [src/lib/sync/folder-sync.ts:40-155](), [src/app/core/main/file/folder-item/sync-folder.tsx:16-46]()

---

