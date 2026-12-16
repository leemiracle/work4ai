<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · page 5 Synchronization and Backup · fetched 2026-11-19 -->

# Synchronization and Backup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/editor/markdown/sync/history-sheet.tsx](src/app/core/main/editor/markdown/sync/history-sheet.tsx)
- [src/app/core/setting/components/setting-tab.tsx](src/app/core/setting/components/setting-tab.tsx)
- [src/app/core/setting/components/upload-store.tsx](src/app/core/setting/components/upload-store.tsx)
- [src/lib/sync/gitea.ts](src/lib/sync/gitea.ts)
- [src/lib/sync/gitee.ts](src/lib/sync/gitee.ts)
- [src/lib/sync/github.ts](src/lib/sync/github.ts)
- [src/lib/sync/gitlab.ts](src/lib/sync/gitlab.ts)
- [src/lib/sync/remote-file.ts](src/lib/sync/remote-file.ts)
- [src/lib/sync/sync-push-queue.ts](src/lib/sync/sync-push-queue.ts)
- [src/stores/settingsSync.ts](src/stores/settingsSync.ts)

</details>



This document covers NoteGen's multi-platform synchronization and backup system, which provides data persistence and cross-device synchronization through Git-based providers (GitHub, GitLab, Gitee, Gitea) and configuration backup mechanisms. The system ensures markdown documents are version-controlled and application settings are portable across different devices.

The synchronization system operates bidirectionally: pushing local changes to remote repositories and pulling remote commits to restore historical versions. AI-generated commit messages and automatic sync intervals provide background synchronization during writing workflows.

For AI integration details, see [AI Integration](#4). For synchronization settings configuration, see [Synchronization Settings](#6.2).

## System Architecture

The synchronization system is built around a multi-provider architecture. Users configure a `primaryBackupMethod` that determines which provider is actively used for synchronization operations.

### Core Sync Architecture

```mermaid
graph TB
    subgraph "UI_Components"
        AppStatus["AppStatus Component"]
        SyncButton["Sync Component<br/>(Push)"]
        UploadStore["UploadStore Component<br/>(Settings Sync)"]
        HistorySheet["HistorySheet Component<br/>(File History)"]
    end
    
    subgraph "State_Management"
        useSettingStore["useSettingStore<br/>primaryBackupMethod, autoSync"]
        useSyncStore["useSyncStore<br/>syncRepoState, userInfo"]
        useSettingsSyncStore["useSettingsSyncStore<br/>uploadSettings(), downloadSettings()"]
        StoreJson["store.json<br/>Tauri Plugin Store"]
    end
    
    subgraph "Sync_Libraries"
        GithubLib["lib/sync/github.ts<br/>uploadFile, getFiles"]
        GiteeLib["lib/sync/gitee.ts<br/>uploadFile, getFiles"]
        GitlabLib["lib/sync/gitlab.ts<br/>uploadFile, getFileContent"]
        GiteaLib["lib/sync/gitea.ts<br/>uploadFile, getFiles"]
        SyncQueue["lib/sync/sync-push-queue.ts<br/>SyncPushQueue class"]
    end
    
    subgraph "External_APIs"
        GitHubAPI["GitHub REST API"]
        GiteeAPI["Gitee API"]
        GitLabAPI["GitLab API"]
        GiteaAPI["Gitea API"]
    end
    
    SyncButton --> SyncQueue
    SyncQueue --> GithubLib
    SyncQueue --> GiteeLib
    
    UploadStore --> useSettingsSyncStore
    useSettingsSyncStore --> GithubLib
    useSettingsSyncStore --> GiteeLib
    
    HistorySheet --> GithubLib
    HistorySheet --> GiteeLib
    HistorySheet --> GitlabLib
    HistorySheet --> GiteaLib
    
    GithubLib --> GitHubAPI
    GiteeLib --> GiteeAPI
    GitlabLib --> GitLabAPI
    GiteaLib --> GiteaAPI
```

The architecture separates concerns between UI components, state management via Zustand stores, and provider-specific libraries. All sync operations utilize base64 encoding for file contents as required by Git provider REST APIs.

Sources: [src/app/core/setting/components/upload-store.tsx:1-182](), [src/lib/sync/sync-push-queue.ts:63-250](), [src/stores/settingsSync.ts:22-168](), [src/lib/sync/github.ts:47-114]()

### Sync State Management

The `useSyncStore` maintains separate state for each provider: `syncRepoState` (GitHub), `giteeSyncRepoState` (Gitee), `gitlabSyncProjectState` (GitLab), and `giteaSyncRepoState` (Gitea). The `AppStatus` component displays colored status indicators based on the current `primaryBackupMethod`.

Sources: [src/lib/sync/gitea.ts:20-44](), [src/lib/sync/gitlab.ts:19-43](), [src/lib/sync/repo-utils.ts]() (implied from usage)

## Repository Synchronization

Multi-platform Git sync supports GitHub, GitLab, Gitee, and Gitea. It manages authentication via personal access tokens and handles conflict resolution through SHA verification. For details, see [Repository Synchronization](#5.1).

### Push Synchronization (Upload)

The push synchronization workflow uploads local markdown file changes to the remote Git repository. This can be triggered manually or via the `SyncPushQueue` which monitors file changes.

```mermaid
sequenceDiagram
    participant Editor
    participant SyncPushQueue
    participant ProviderLib
    participant RemoteAPI
    
    Editor->>SyncPushQueue: emitter.emit('article-saved')
    SyncPushQueue->>SyncPushQueue: addTask(path)
    SyncPushQueue->>SyncPushQueue: scheduleFlush() (Idle Wait)
    Note over SyncPushQueue: Wait for IDLE_THRESHOLD
    SyncPushQueue->>ProviderLib: uploadFile(content, sha)
    ProviderLib->>RemoteAPI: PUT /repos/:user/:repo/contents/:path
    RemoteAPI-->>ProviderLib: 200 OK (New SHA)
    ProviderLib-->>SyncPushQueue: Success
```

The `SyncPushQueue` implements an idle-detection mechanism where synchronization only occurs after the user has stopped typing for a duration defined by `IDLE_THRESHOLD`.

Sources: [src/lib/sync/sync-push-queue.ts:63-140](), [src/lib/sync/sync-push-queue.ts:173-197](), [src/lib/sync/github.ts:47-91]()

### Pull Synchronization (History and Restore)

The `HistorySheet` component allows users to browse the commit history of a specific file and restore it to a previous state.

| Provider | History Implementation | Content Retrieval |
|----------|------------------------|-------------------|
| GitHub | `getGithubFileCommits` | `getGithubFiles` with `ref` |
| Gitee | `getGiteeFileCommits` | `getGiteeFiles` with `ref` |
| GitLab | `getGitlabFileCommits` | `getGitlabFileContent` |
| Gitea | `getGiteaFileCommits` | `getGiteaFileContentFromCommit` |

Sources: [src/app/core/main/editor/markdown/sync/history-sheet.tsx:58-162](), [src/app/core/main/editor/markdown/sync/history-sheet.tsx:165-240]()

## Settings and State Backup

NoteGen provides a mechanism to backup application settings (`store.json`) to the remote repository. This ensures that AI configurations, UI preferences, and provider settings are synchronized across devices. For details, see [Settings and State Backup](#5.2).

### Settings Sync Workflow

```mermaid
graph LR
    subgraph "Local_Storage"
        Store["store.json"]
    end
    
    subgraph "Processing"
        Filter["filterSyncData()"]
        Merge["mergeSyncData()"]
    end
    
    subgraph "Remote_Storage"
        RemoteRepo[".settings/store.json"]
    end
    
    Store --> Filter -->|Upload| RemoteRepo
    RemoteRepo --> Merge -->|Download| Store
```

The system uses `filterSyncData` to exclude sensitive or environment-specific fields (like local workspace paths) before uploading. When downloading, `mergeSyncData` ensures local-only settings are preserved while updating global preferences.

Sources: [src/app/core/setting/components/upload-store.tsx:25-106](), [src/app/core/setting/components/upload-store.tsx:108-164](), [src/stores/settingsSync.ts:33-95]()

### Excluded Settings

To prevent synchronization conflicts or security leaks, certain settings are excluded from the sync process:
- `workspacePath`: Local file system paths vary by device.
- `lastSyncTime`: Specific to the local device's last operation.
- Certain temporary UI states.

Sources: [src/app/core/setting/components/upload-store.tsx:40-42](), [src/stores/settingsSync.ts:46-48]()

## Provider Implementations

### Gitea Integration
The Gitea provider supports both official and self-hosted instances. It handles path normalization by converting spaces to underscores and encoding URI components.

Sources: [src/lib/sync/gitea.ts:20-44](), [src/lib/sync/gitea.ts:126-138]()

### GitLab Integration
GitLab synchronization uses the Commits API to allow atomic file updates. It specifically handles project IDs and private tokens for authentication.

Sources: [src/lib/sync/gitlab.ts:46-60](), [src/lib/sync/gitlab.ts:149-179]()

### GitHub and Gitee
Both providers share similar logic for Base64 content handling and SHA-based conflict resolution via `PUT` requests.

Sources: [src/lib/sync/github.ts:79-91](), [src/lib/sync/gitee.ts:165-181]()

---

