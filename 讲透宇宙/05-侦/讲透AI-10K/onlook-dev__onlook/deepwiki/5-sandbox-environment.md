<!-- source: DeepWiki mcp.deepwiki.com · repo onlook-dev/onlook · page 5 Sandbox Environment · fetched 2026-11-19 -->

# Sandbox Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree-search.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree-search.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/brand-tab/font-panel/index.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/brand-tab/font-panel/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-operations.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-operations.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/image-grid.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/image-grid.tsx)
- [apps/web/client/src/components/store/editor/sandbox/index.ts](apps/web/client/src/components/store/editor/sandbox/index.ts)
- [apps/web/client/src/services/sync-engine/sync-engine.ts](apps/web/client/src/services/sync-engine/sync-engine.ts)
- [packages/file-system/src/code-fs.ts](packages/file-system/src/code-fs.ts)
- [packages/file-system/src/fs.ts](packages/file-system/src/fs.ts)
- [packages/file-system/src/hooks/use-dir.ts](packages/file-system/src/hooks/use-dir.ts)
- [packages/file-system/src/hooks/use-fs.tsx](packages/file-system/src/hooks/use-fs.tsx)

</details>



## Purpose and Scope

The Sandbox Environment provides isolated code execution for user projects through provider abstraction (CodeSandbox, Freestyle). It orchestrates the connection between the editor and remote code environments, manages file system operations, handles synchronization, and injects instrumentation scripts for visual editing capabilities.

This page covers the high-level sandbox orchestration through `SandboxManager`. For detailed information about:
- File system architecture and OID injection, see [File System Architecture](#5.1)
- Synchronization mechanisms and provider integration, see [Sync Engine & Provider Integration](#5.2)
- Session and terminal management, see [Session & Terminal Management](#5.3)

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:1-225]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Editor Layer"
        EE["EditorEngine"]
        EM["ErrorManager"]
    end
    
    subgraph "Sandbox Orchestration"
        SM["SandboxManager"]
        SM_SESSION["session: SessionManager"]
        SM_GIT["gitManager: GitManager"]
        SM_SYNC["sync: CodeProviderSync | null"]
        SM_ROUTER["routerConfig: RouterConfig | null"]
        SM_PRELOAD["preloadScriptState: PreloadScriptState"]
    end
    
    subgraph "Provider Layer"
        PROVIDER["Provider<br/>(CodeSandbox/Freestyle)"]
        WATCHER["ProviderFileWatcher"]
    end
    
    subgraph "File System Layer"
        CFS["CodeFileSystem<br/>(Virtual FS + OID Injection)"]
        FS_BASE["FileSystem<br/>(ZenFS Wrapper)"]
    end
    
    subgraph "Data Models"
        BRANCH["Branch<br/>(branchId, sandbox.id)"]
        RC["RouterConfig<br/>(routerType, layoutPath)"]
    end
    
    EE -->|"creates with branch"| SM
    EM -->|"passed to"| SM
    SM -->|"manages"| SM_SESSION
    SM -->|"manages"| SM_GIT
    SM -->|"initializes"| SM_SYNC
    
    SM_SESSION -->|"connects to"| PROVIDER
    SM_SYNC -->|"syncs files"| PROVIDER
    SM_SYNC -->|"reads/writes"| CFS
    
    PROVIDER -->|"watches"| WATCHER
    WATCHER -->|"notifies"| SM_SYNC
    
    CFS -->|"extends"| FS_BASE
    SM -->|"file operations"| CFS
    
    BRANCH -->|"initializes"| SM
    SM -->|"detects"| RC
    RC -->|"determines layout path"| SM_PRELOAD
```

**Diagram: Sandbox Environment Component Architecture**

The `SandboxManager` serves as the central orchestrator, managing three primary subsystems: session management for provider connectivity, Git operations for version control, and bidirectional file synchronization. It receives a `Branch` model containing the sandbox ID and coordinates with `CodeFileSystem` for file operations while maintaining router configuration state for framework-specific behaviors.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:20-37](), [packages/file-system/src/code-fs.ts:31-44]()

---

## SandboxManager Class

The `SandboxManager` class is the primary interface for sandbox operations, implemented as a MobX observable store to enable reactive UI updates.

### Class Structure

| Property | Type | Purpose |
|----------|------|---------|
| `session` | `SessionManager` | Manages provider connection and terminal sessions |
| `gitManager` | `GitManager` | Handles Git operations (init, commit, restore) |
| `sync` | `CodeProviderSync \| null` | Bidirectional file synchronization engine |
| `preloadScriptState` | `PreloadScriptState` | Tracks preload script injection status |
| `routerConfig` | `RouterConfig \| null` | Cached router configuration (Next.js App/Pages) |

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:20-36]()

### Constructor Parameters

```typescript
constructor(
    branch: Branch,
    editorEngine: EditorEngine,
    errorManager: ErrorManager,
    fs: CodeFileSystem
)
```

The constructor receives:
- `branch` - Branch model containing `sandbox.id` for provider connection
- `editorEngine` - Reference to the editor for coordinated operations
- `errorManager` - Error reporting interface shared across sandbox components
- `fs` - Virtual file system instance scoped to this project/branch

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:28-37]()

---

## Initialization Flow

```mermaid
sequenceDiagram
    participant EE as "EditorEngine"
    participant SM as "SandboxManager"
    participant SESSION as "SessionManager"
    participant PROVIDER as "Provider"
    participant SYNC as "CodeProviderSync"
    participant CFS as "CodeFileSystem"
    participant GIT as "GitManager"
    
    EE->>SM: "init()"
    
    Note over SM: "Start provider connection (async)"
    SM->>SESSION: "start(sandbox.id)"
    SESSION-->>PROVIDER: "connect asynchronously"
    
    Note over SM: "Setup MobX reaction for provider"
    SM->>SM: "reaction(() => session.provider)"
    
    Note over PROVIDER: "Connection completes"
    PROVIDER-->>SESSION: "provider ready"
    
    Note over SM: "Reaction fires when provider available"
    SM->>SYNC: "getInstance(provider, fs, sandboxId)"
    SYNC-->>SM: "sync instance (ref counted)"
    
    SM->>SYNC: "start()"
    SYNC->>PROVIDER: "pullFromSandbox()"
    PROVIDER-->>SYNC: "all files"
    SYNC->>CFS: "writeFile() for each"
    SYNC->>PROVIDER: "setupWatching()"
    SYNC->>CFS: "watchDirectory('/')"
    Note over SYNC: "Bidirectional sync active"
    
    SM->>SYNC: "pushModifiedFilesToSandbox()"
    Note over SYNC: "Push JSX files with OIDs"
    
    SM->>SM: "ensurePreloadScriptExists()"
    SM->>SM: "getRouterConfig()"
    SM->>SM: "copyPreloadScriptToPublic()"
    
    SM->>CFS: "rebuildIndex()"
    Note over CFS: "Build OID metadata cache"
    
    SM->>GIT: "init()"
    Note over GIT: "Initialize Git operations"
```

**Diagram: Sandbox Initialization Sequence**

The initialization process is asynchronous and non-blocking. The provider connection starts immediately but doesn't block initialization. A MobX reaction monitors `session.provider` and triggers sync engine setup when the connection becomes available. This design ensures the editor remains responsive even if the provider connection is slow.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:39-63](), [apps/web/client/src/components/store/editor/sandbox/index.ts:76-89]()

---

## PreloadScriptState Enum

```typescript
enum PreloadScriptState {
    NOT_INJECTED = 'not-injected',
    LOADING = 'loading',
    INJECTED = 'injected'
}
```

The preload script state machine tracks the injection status of the DOM instrumentation script required for visual editing capabilities. The script must be copied to the project's public directory and referenced in the root layout file.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:15-19]()

---

## Preload Script Injection

```mermaid
graph LR
    SM["SandboxManager"]
    RC["getRouterConfig()"]
    DETECT["detectRouterConfig()"]
    LAYOUT["detectLayoutPath()"]
    COPY["copyPreloadScriptToPublic()"]
    PROVIDER["Provider"]
    
    SM -->|"1. Check state"| NOT_INJECTED{"preloadScriptState<br/>== NOT_INJECTED?"}
    NOT_INJECTED -->|"Yes"| SET_LOADING["Set state = LOADING"]
    SET_LOADING --> RC
    RC --> DETECT
    DETECT -->|"Scan package.json,<br/>next.config.js"| ROUTER_TYPE["RouterType<br/>(APP/PAGES)"]
    ROUTER_TYPE --> LAYOUT
    LAYOUT -->|"Find root layout"| LAYOUT_PATH["layoutPath"]
    LAYOUT_PATH --> COPY
    COPY -->|"writeFile()"| PROVIDER
    PROVIDER -->|"Success"| SET_INJECTED["Set state = INJECTED"]
    
    NOT_INJECTED -->|"No"| SKIP["Skip (already done)"]
```

**Diagram: Preload Script Injection Flow**

The preload script injection occurs during sync engine initialization. The process:

1. Checks `preloadScriptState` to avoid redundant injection
2. Detects router configuration (Next.js App Router vs Pages Router)
3. Locates the root layout file based on router type
4. Copies the preload script to the appropriate public directory
5. Updates state to `INJECTED` to prevent re-injection

The preload script enables DOM instrumentation by injecting OID attributes that link runtime DOM nodes back to their source code positions.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:91-117](), [apps/web/client/src/components/store/editor/sandbox/preload-script.ts]()

---

## Router Configuration Detection

The sandbox detects the project's routing framework to determine file structure conventions:

### RouterConfig Model

| Field | Type | Description |
|-------|------|-------------|
| `routerType` | `RouterType` | `APP` or `PAGES` for Next.js routing modes |
| `layoutPath` | `string` | Path to root layout file |
| `publicDir` | `string` | Public assets directory path |

### Detection Process

```typescript
async getRouterConfig(): Promise<RouterConfig | null> {
    if (!!this.routerConfig) {
        return this.routerConfig;
    }
    if (!this.session.provider) {
        throw new Error('Provider not initialized');
    }
    this.routerConfig = await detectRouterConfig(this.session.provider);
    return this.routerConfig;
}
```

The `detectRouterConfig` function scans:
- `package.json` for Next.js version and dependencies
- `next.config.js` for custom routing configuration
- File system structure (`app/` vs `pages/` directories)

The result is cached in `routerConfig` to avoid repeated detection.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:65-74](), [apps/web/client/src/components/store/editor/pages/helper.ts]()

---

## File Operations API

`SandboxManager` provides a high-level file operations API that delegates to `CodeFileSystem`:

### Read Operations

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `readFile` | `path: string` | `string \| Uint8Array` | Read file content |
| `readDir` | `dir: string` | `FileEntry[]` | List directory contents |
| `fileExists` | `path: string` | `boolean` | Check file existence |
| `listAllFiles` | - | `FileEntry[]` | List all files recursively |
| `listFilesRecursively` | `dir: string` | `string[]` | List file paths in directory |

### Write Operations

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `writeFile` | `path: string, content: string \| Uint8Array` | `void` | Write/update file |
| `copyFile` | `path: string, targetPath: string` | `void` | Copy file |
| `copyDirectory` | `path: string, targetPath: string` | `void` | Copy directory recursively |
| `deleteFile` | `path: string` | `void` | Delete file |
| `deleteDirectory` | `path: string` | `void` | Delete directory recursively |
| `rename` | `oldPath: string, newPath: string` | `void` | Rename/move file |

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:135-189]()

### File Operations Flow

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant SM as "SandboxManager"
    participant CFS as "CodeFileSystem"
    participant SYNC as "CodeProviderSync"
    participant PROVIDER as "Provider"
    
    UI->>SM: "writeFile(path, content)"
    SM->>CFS: "writeFile(path, content)"
    
    Note over CFS: "Is JSX file?"
    CFS->>CFS: "processJsxFile()<br/>(add OIDs, format)"
    CFS->>CFS: "updateMetadataForFile()<br/>(update index)"
    
    CFS->>CFS: "super.writeFile()<br/>(ZenFS write)"
    
    Note over CFS: "Trigger local watcher"
    CFS->>SYNC: "FileChangeEvent{type: 'update'}"
    
    SYNC->>SYNC: "Check hash to avoid echo"
    SYNC->>PROVIDER: "writeFile(path, content)"
    
    Note over PROVIDER: "Hot reload triggered"
    PROVIDER-->>UI: "Preview updates"
```

**Diagram: File Write Operation with Sync**

All write operations flow through `CodeFileSystem`, which processes JSX files by injecting OIDs and updating the metadata index. The local file system watcher detects the change and triggers `CodeProviderSync` to propagate to the remote provider, which hot-reloads the preview.

**Sources:** [packages/file-system/src/code-fs.ts:46-60](), [apps/web/client/src/services/sync-engine/sync-engine.ts:594-711]()

---

## Download Files

```typescript
async downloadFiles(projectName?: string): Promise<{downloadUrl: string; fileName: string} | null>
```

The `downloadFiles` method generates a downloadable zip archive of the entire project:

1. Calls `provider.downloadFiles({ args: { path: './' } })`
2. Provider generates a zip file and returns a download URL
3. Returns URL and generated filename: `{projectName}-{timestamp}.zip`

This enables users to export their edited projects for local development.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:191-214]()

---

## Resource Management and Cleanup

```mermaid
graph TB
    CLEAR["SandboxManager.clear()"]
    REACTION["Dispose provider reaction"]
    SYNC["Release sync engine"]
    SESSION["Clear session"]
    
    CLEAR --> REACTION
    CLEAR --> SYNC
    CLEAR --> SESSION
    
    SYNC --> SYNC_RELEASE["sync.release()"]
    SYNC_RELEASE --> REF_COUNT{"refCount > 0?"}
    REF_COUNT -->|"Yes"| DEC["Decrement refCount"]
    REF_COUNT -->|"No"| STOP["sync.stop()"]
    STOP --> UNWATCHER["Stop watchers"]
    STOP --> CLEAR_HASH["Clear fileHashes"]
    STOP --> UNREGISTER["Remove from instances Map"]
    
    SESSION --> SESSION_CLEAR["session.clear()"]
    SESSION_CLEAR --> DISCONNECT["Disconnect provider"]
    SESSION_CLEAR --> TERM["Close terminal sessions"]
```

**Diagram: Resource Cleanup Flow**

The `clear()` method ensures proper resource disposal:

1. **Provider Reaction Disposal**: Stops MobX reaction monitoring provider state
2. **Sync Engine Release**: Decrements reference count (shared across branches)
3. **Session Cleanup**: Disconnects provider and closes terminal sessions
4. **State Reset**: Resets `preloadScriptState` to `NOT_INJECTED`

The sync engine uses reference counting because multiple branches may share the same provider connection.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:216-224](), [apps/web/client/src/services/sync-engine/sync-engine.ts:103-124]()

---

## Integration with Editor Engine

```mermaid
graph LR
    EE["EditorEngine"]
    BM["BranchesManager"]
    SM["SandboxManager"]
    ACTIVE["activeSandbox"]
    
    EE -->|"manages"| BM
    BM -->|"current branch"| SM
    EE -->|"getter"| ACTIVE
    ACTIVE -->|"returns current"| SM
    
    subgraph "Access Patterns"
        EE_FS["editorEngine.fs<br/>(CodeFileSystem)"]
        EE_PROVIDER["editorEngine.activeSandbox.session.provider"]
        EE_SYNC["editorEngine.activeSandbox.syncEngine"]
        EE_GIT["editorEngine.activeSandbox.gitManager"]
    end
    
    EE --> EE_FS
    EE --> EE_PROVIDER
    EE --> EE_SYNC
    EE --> EE_GIT
```

**Diagram: Editor Engine Integration Points**

`EditorEngine` maintains a `BranchesManager` that tracks the current branch's `SandboxManager`. The editor accesses sandbox functionality through the `activeSandbox` getter, which returns the current branch's sandbox instance. This provides convenient access to file system operations, provider state, sync status, and Git operations throughout the editor.

**Sources:** [apps/web/client/src/components/store/editor/engine/index.ts](), [apps/web/client/src/components/store/editor/sandbox/index.ts:28-37]()

---

## Error Handling

The `SandboxManager` integrates with `ErrorManager` to track and display errors:

```typescript
get errors() {
    return this.errorManager.errors;
}
```

Errors from provider connection failures, sync conflicts, or file operations are aggregated in the error manager and displayed to users through the UI. The observable `errors` getter enables reactive error display in the editor interface.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:127-129]()

---

## Usage Example: File Tree Component

The file tree component demonstrates typical sandbox usage:

```typescript
// Hook provides CodeFileSystem instance
const { fs } = useFS(projectId, branchId);

// Read directory through file system
const { entries, loading } = useDirectory(projectId, branchId, '/');

// File operations
const handleFileSelect = async (path: string) => {
    const content = await editorEngine.readFile(path);
    // Display in editor
};

const handleRename = async (oldPath: string, newName: string) => {
    await editorEngine.rename(oldPath, newName);
    // UI updates automatically via MobX
};
```

The `useFS` hook initializes a `CodeFileSystem` instance, while `useDirectory` provides reactive directory watching. File operations flow through `EditorEngine`, which delegates to the active `SandboxManager`.

**Sources:** [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx:1-240](), [packages/file-system/src/hooks/use-fs.tsx:1-48](), [packages/file-system/src/hooks/use-dir.ts:1-54]()

---

