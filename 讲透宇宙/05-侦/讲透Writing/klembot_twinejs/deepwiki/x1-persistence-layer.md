<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · extra page Persistence Layer · fetched 2026-11-12 -->

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/storage-quota/__tests__/storage-quota.test.tsx
- src/components/storage-quota/storage-quota.css
- src/components/storage-quota/storage-quota.tsx
- src/routes/story-list/toolbar/story-list-toolbar.tsx
- src/store/__tests__/state-loader.test.tsx
- src/store/persistence/electron-ipc/__tests__/save-json.test.ts
- src/store/persistence/electron-ipc/prefs/__tests__/load.test.ts
- src/store/persistence/electron-ipc/prefs/load.ts
- src/store/persistence/electron-ipc/prefs/save-middleware.ts
- src/store/persistence/electron-ipc/stories/__tests__/load.test.ts
- src/store/persistence/electron-ipc/stories/__tests__/save-middleware.test.ts
- src/store/persistence/electron-ipc/stories/load.ts
- src/store/persistence/electron-ipc/stories/save-middleware.ts
- src/store/persistence/electron-ipc/story-formats/__tests__/load.test.ts
- src/store/persistence/electron-ipc/story-formats/save-middleware.ts
- src/store/persistence/local-storage/prefs/__tests__/save-middleware.test.ts
- src/store/persistence/local-storage/prefs/save-middleware.ts
- src/store/persistence/local-storage/stories/save-middleware.ts
- src/store/persistence/local-storage/story-formats/save-middleware.ts
- src/store/prefs/__tests__/reducer.test.ts
- src/store/prefs/reducer.ts
- src/store/state-loader.tsx
- src/store/story-formats/__tests__/getters.test.ts
- src/store/story-formats/getters.ts

</details>



## Purpose and Scope

The persistence layer abstracts storage mechanisms across Twine's deployment targets, supporting both browser-based `localStorage` and desktop-based Electron IPC backends. It handles loading, saving, and repairing state for user preferences, story formats, and stories, while coordinating application bootstrapping during startup.

Sources: `[src/store/persistence/local-storage/stories/save-middleware.ts:24-198]()`, `[src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]`, `[src/store/state-loader.tsx:9-94]()`

---

## State Loader Bootstrapping

Application startup is managed by the `StateLoader` component [src/store/state-loader.tsx:9-94](). It acts as an asynchronous gatekeeper, loading persistent state from the active storage backend and dispatching initialization and sequential repair actions before rendering child components.

The bootstrapping sequence follows a strict dependency order:
1. **Load Phase**: Asynchronously fetches raw state for story formats, user preferences, and stories using persistence hooks [src/store/state-loader.tsx:28-40]().
2. **Init Phase**: Dispatches `init` actions to the respective context reducers with the loaded payloads [src/store/state-loader.tsx:35-37]().
3. **Repair Phase**: Dispatches `repair` actions sequentially (`storyFormats` -> `prefs` -> `stories`) so downstream stores can validate and correct references against upstream dependencies [src/store/state-loader.tsx:55-87](). Specifically, preferences require loaded format metadata to validate default story/proofing format preferences [src/store/prefs/reducer.ts:51-106]().

```mermaid
sequenceDiagram
    participant StateLoader as "StateLoader"
    participant Persistence as "usePersistence"
    participant FormatsCtx as "storyFormatsContext"
    participant PrefsCtx as "prefsContext"
    participant StoriesCtx as "storiesContext"

    StateLoader->>Persistence: "storyFormats.load(), prefs.load(), stories.load()"
    Persistence-->>StateLoader: "Raw State Payloads"
    StateLoader->>FormatsCtx: "dispatch({type: 'init', state: formatsState})"
    StateLoader->>PrefsCtx: "dispatch({type: 'init', state: prefsState})"
    StateLoader->>StoriesCtx: "dispatch({type: 'init', state: storiesState})"
    StateLoader->>FormatsCtx: "dispatch({type: 'repair'})"
    StateLoader->>PrefsCtx: "dispatch({type: 'repair', allFormats})"
    StateLoader->>StoriesCtx: "useStoriesRepair()"
```

Sources: `[src/store/state-loader.tsx:9-94]`, `[src/store/__tests__/state-loader.test.tsx:56-75]`, `[src/store/prefs/reducer.ts:13-109]()`

---

## Persistence Backends

Twine isolates storage implementation details behind uniform interfaces, switching adapters based on whether the application runs in a web browser or the Electron desktop environment.

### Web Application (`localStorage`)
In web builds, data is stored directly in browser storage keys via low-level serialization utilities. Storage quotas can be monitored via the browser's native `navigator.storage.estimate()` API [src/components/storage-quota/storage-quota.tsx:30-34](). The `<StorageQuota>` component displays available free space percentage if available [src/components/storage-quota/storage-quota.tsx:45-56]().

### Desktop Application (`Electron IPC`)
In the Electron environment, `localStorage` is bypassed in favor of direct file-system persistence managed by the main process. Renderer code communicates with the main process through an IPC bridge exposed on the global `window.twineElectron` object [src/store/persistence/electron-ipc/stories/save-middleware.ts:32-36]().

Sources: `[src/components/storage-quota/storage-quota.tsx:10-57]`, `[src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]`

---

## Save Middleware Architecture

State mutations in Twine are funneled through React reducers. To ensure persistence happens automatically without cluttering components, save middleware intercepts actions immediately *after* the reducer executes.

```mermaid
graph TD
    Action["StoriesAction"] --> Reducer["storiesReducer"]
    Reducer --> SM["saveMiddleware"]
    SM --> Check{"isElectronRenderer()?"}
    Check -- "False" --> Local["LocalStorageMiddleware src/store/persistence/local-storage/stories/save-middleware.ts"]
    Check -- "True" --> Electron["ElectronIPCMiddleware src/store/persistence/electron-ipc/stories/save-middleware.ts"]
    Local --> Trans["doUpdateTransaction()"]
    Electron --> IPC["window.twineElectron.saveStory()"]
```

### Local Storage Save Middleware
The local storage middleware (`[src/store/persistence/local-storage/stories/save-middleware.ts:24-198]()`) processes story actions and batches storage operations inside transactional scopes using `doUpdateTransaction` [src/store/persistence/local-storage/stories/save-middleware.ts:41-44](). It handles entity-specific persistence rules:
- **`createStory` / `createPassage`**: Saves the parent story and associated passages to storage [src/store/persistence/local-storage/stories/save-middleware.ts:33-82]().
- **`deleteStory`**: Uses cached `lastState` references to locate passages belonging to the deleted story and purges them before removing the story record [src/store/persistence/local-storage/stories/save-middleware.ts:113-129]().
- **`updatePassage` / `updateStory`**: Checks persistable change flags (`isPersistablePassageChange`, `isPersistableStoryChange`) to avoid unnecessary disk I/O on UI-only state mutations [src/store/persistence/local-storage/stories/save-middleware.ts:131-187]().

### Electron IPC Save Middleware
The Electron save middleware (`[src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]()`) adapts actions to file-system operations. Because desktop stories are stored as individual files on disk:
- Story renames trigger special file-system handling via `twineElectron.renameStory` paired with a one-time listener `twineElectron.onceStoryRenamed` before persisting subsequent updates [src/store/persistence/electron-ipc/stories/save-middleware.ts:62-83]().
- Deletions invoke `twineElectron.deleteStory` using cached state references [src/store/persistence/electron-ipc/stories/save-middleware.ts:54-60]().

Sources: `[src/store/persistence/local-storage/stories/save-middleware.ts:24-198]`, `[src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]`, `[src/store/persistence/persistable-changes.ts]()`

---

