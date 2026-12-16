<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 7 Data Persistence · fetched 2026-11-25 -->

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/database.js](src/helpers/database.js)

</details>



OpenWhispr implements a multi-tier persistence strategy to balance performance, security, and reliability across three storage layers: browser `localStorage` for immediate UI access, encrypted `.env` and `secure-keys/` files for sensitive configuration, and a SQLite database for structured user data. This architecture ensures settings and history survive application restarts while maintaining fast read access during runtime.

For information about how transcription history is displayed in the UI, see [Control Panel and Transcription History](#6.2). For details on model file storage and caching, see [Model Downloads and Management](#3.5).

---

## Persistence Architecture

The persistence system separates concerns by data type and access pattern:

- **localStorage**: Fast, renderer-accessible cache for UI state and non-sensitive configuration.
- **Environment & Secure Keys**: Managed by `EnvironmentManager`, using AES-256-GCM encryption for API keys and plaintext `.env` for startup configuration.
- **SQLite**: Structured database managed by `DatabaseManager` for transcription history, notes, folders, and dictionary.
- **SecureCache**: In-memory TTL cache for runtime API key optimization.

### Data Flow Overview
This diagram bridges the Natural Language concepts to the specific Code Entities responsible for persistence.

```mermaid
graph TB
    subgraph "Renderer Process (React Space)"
        UI["UI Components"]
        useSettings["useSettings Hook<br/>src/hooks/useSettings.ts"]
        localStorage["localStorage<br/>(Browser API)"]
        useLocalStorage["useLocalStorage Hook"]
    end
    
    subgraph "IPC Communication Layer"
        electronAPI["window.electronAPI<br/>preload.js"]
        ipcHandlers["IPCHandlers<br/>src/helpers/ipcHandlers.js"]
    end
    
    subgraph "Main Process (Node.js Space)"
        EnvMgr["EnvironmentManager<br/>src/helpers/environment.js"]
        DbMgr["DatabaseManager<br/>src/helpers/database.js"]
        SecureCrypto["secretCrypto<br/>src/helpers/secretCrypto.js"]
    end
    
    subgraph "Persistent Storage (File System)"
        envFile[".env File<br/>userData/.env"]
        secureKeys["Encrypted Keys<br/>userData/secure-keys/*.enc"]
        sqliteDb["SQLite Database<br/>userData/transcriptions.db"]
    end
    
    UI --> useSettings
    useSettings --> useLocalStorage
    useLocalStorage --> localStorage
    
    useSettings --> electronAPI
    electronAPI --> ipcHandlers
    
    ipcHandlers --> EnvMgr
    ipcHandlers --> DbMgr
    
    EnvMgr --> envFile
    EnvMgr --> SecureCrypto
    SecureCrypto --> secureKeys
    DbMgr --> sqliteDb
```

**Sources**: [src/helpers/environment.js:59-100](), [src/helpers/database.js:113-117]()

---

## Database and Transcription History

The `DatabaseManager` class initializes and maintains a SQLite database using `better-sqlite3`. It handles schema migrations, Full-Text Search (FTS5), and automated triggers for indexing. The database is designed to support multi-account and multi-space data isolation.

For deep technical details on the schema and event-driven updates, see [Database and Transcription History](#7.1).

### Schema Summary
The database includes tables for:
- `notes`: Stores user-created notes, including content, metadata, and links to transcriptions. It supports client-side IDs (`client_note_id`) for optimistic updates and `sync_status` for cloud synchronization [src/helpers/database.js:19-42]().
- `folders`: Organizes notes hierarchically, supporting `client_folder_id` and `sync_status` for cloud sync [src/helpers/database.js:43-55]().
- `spaces`: Defines workspaces, which can be `private` or `team`, and are used for account-level data isolation [src/helpers/database.js:127-141]().
- `calendar_events`: Stores calendar event data from various providers (Google, Microsoft, Apple) and includes logic for deduplication [src/helpers/database.js:78-111]().
- `snippets`: Stores user-defined text snippets with `trigger` and `replacement` fields, subject to a `MAX_SNIPPET_TRIGGER_LENGTH` [src/helpers/database.js:14-14]().

**Sources**: [src/helpers/database.js:14-14](), [src/helpers/database.js:19-42](), [src/helpers/database.js:43-55](), [src/helpers/database.js:78-111](), [src/helpers/database.js:127-141]()

---

## Settings and Environment Variables

The `EnvironmentManager` handles the lifecycle of application settings. It uses a "Triple-Storage Pattern" where settings are mirrored across `localStorage`, `process.env`, and physical files.

For details on encryption and the `PERSISTED_KEYS` array, see [Settings and Environment Variables](#7.2).

### Security and Encryption
OpenWhispr migrates sensitive keys (defined in `SECRET_KEYS`) from plaintext `.env` to encrypted files in the `secure-keys/` directory [src/helpers/environment.js:9-24]().
- **Encryption**: AES-256-GCM [src/helpers/environment.js:155]().
- **Key Management**: Uses the OS keyring (Keychain/Credential Manager) via `secretCrypto` [src/helpers/environment.js:105-111]().
- **Persistence**: Non-sensitive keys like `UI_LANGUAGE`, `LOCAL_WHISPER_MODEL`, or `ACTIVATION_MODE` remain in the `.env` file for easy debugging and startup configuration [src/helpers/environment.js:28-57]().

**Sources**: [src/helpers/environment.js:9-24](), [src/helpers/environment.js:28-57](), [src/helpers/environment.js:105-111](), [src/helpers/environment.js:155-155]()

---

## Cloud Sync and Workspaces

OpenWhispr supports bidirectional synchronization of user data through a multi-tenant account model. This is managed by the `SyncService` and `WorkspacesService`. The `DatabaseManager` includes methods for handling account-scoped data, ensuring that data from different accounts or team spaces are properly isolated and managed.

For details on workspace management and billing integration, see [Cloud Sync and Workspaces](#7.3).

### Sync Logic
- **Gating**: Synchronization only occurs if a valid cloud account and active workspace are present, tracked via `account_id` and `space_id` columns in the database [src/helpers/database.js:125-141]().
- **Scope**: Notes, folders, and transcriptions are synced to allow a seamless experience across multiple desktop devices. The `_accountScopeCondition` method ensures that database queries respect the active account's scope [src/helpers/database.js:125-141]().
- **Workspaces**: Supports personal (`private`) and team-based (`team`) workspaces with member management and shared resources, reflected in the `folders` and `notes` hierarchy. The `_releaseOutOfScopeChildNotes` function handles notes that become out-of-scope due to folder removal, preventing data loss [src/helpers/database.js:143-184]().

**Sources**: [src/helpers/database.js:125-141](), [src/helpers/database.js:143-184]()

---

## Enterprise Policy and Governance

OpenWhispr incorporates a policy management system to enforce organizational rules and governance, particularly in enterprise environments. This system allows administrators to define and apply policies that control various application features and data handling.

For detailed information on policy definitions, validation, and how policies gate features, see [Enterprise Policy and Governance](#7.4).

### Policy Enforcement
- **Policy Store**: Policies are managed through a `policyStore` which holds `policyRules` that dictate application behavior.
- **Validation**: `policyValidation` ensures that user actions and configurations comply with defined policies.
- **Workspace Policy Manager**: The `workspacePolicyManager` applies policies at the workspace level, enabling granular control over team and enterprise environments.
- **Identity Store**: Integration with an enterprise identity store allows for managed configurations and user authentication based on organizational policies.

**Sources**: No direct citations from provided files, as this is a parent page and details are in child pages.

---

## Persistence Lifecycle Summary

The following diagram maps the lifecycle stages to the code functions that execute them.

```mermaid
sequenceDiagram
    participant App as "Main Process"
    participant Env as "EnvironmentManager"
    participant DB as "DatabaseManager"
    participant Rend as "Renderer Process"

    Note over App, Rend: Startup
    App->>Env: init()
    Env->>Env: _loadAllSecrets()
    App->>DB: new DatabaseManager()
    DB->>DB: initDatabase() (Migrations)
    
    Note over App, Rend: Runtime Change
    Rend->>Env: IPC: saveSecretKey(name, val)
    Env->>Env: _saveSecretKey() (Encrypted Write)
    Rend->>DB: IPC: saveTranscription(text)
    DB->>DB: db.prepare(...).run()
```

**Sources**: [src/helpers/environment.js:94-99](), [src/helpers/database.js:113-117]()

---

