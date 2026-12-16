<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · extra page Editor Persistence and Derivation · fetched 2026-11-12 -->

# Editor Persistence and Derivation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts
- frontend/src/components/modules/ScriptEditor/hooks/useDerivation.ts
- frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts
- frontend/src/components/modules/ScriptEditor/hooks/useOfflineCache.ts
- frontend/src/components/modules/ScriptEditor/hooks/useViewMode.ts
- frontend/src/components/modules/ScriptEditor/panels/L3CompletionPanel.tsx
- frontend/src/lib/scriptEditorApi.ts
- frontend/src/store/editorStore.ts

</details>



This section documents the implementation details of editor persistence and data derivation in the Script Editor module of LumenX Studio. It covers how the script editor content is saved persistently to the backend, cached offline for resilience, versioned via snapshots, and how the raw editor content is analyzed and derived into structured pipeline entities such as scenes and characters. It also explains the L3 completion mechanism, which uses AI-generated incremental data to assist script authors.

---

## 1. Editor Persistence: Saving, Loading, Snapshots, and Import/Export

Persistence operations for script editor contents rely on the `scriptEditorApi.ts` module, which exports an API client wrapping backend HTTP endpoints for document operations. The API base URL is resolved dynamically based on environment variables and runtime context, supporting dev/staging/production environments smoothly [frontend/src/lib/scriptEditorApi.ts:1-129]().

**Key API methods:**

| Method            | Parameters                                   | Description                                                                                   |
|-------------------|----------------------------------------------|-----------------------------------------------------------------------------------------------|
| `saveDocument`    | `projectId: string`, `content: object`, `createSnapshot?: boolean` | Saves the editor document content to backend, optionally creating a snapshot for versioning. |
| `loadDocument`    | `projectId: string`                           | Loads the latest saved document content for a project.                                       |
| `listSnapshots`   | `projectId: string`                           | Lists all available snapshots for a project.                                                 |
| `createSnapshot`  | `projectId: string`                           | Creates a snapshot of the current document state.                                            |
| `restoreSnapshot` | `projectId: string`, `timestamp: string`     | Restores a specific snapshot by timestamp.                                                   |
| `importDocument`  | `projectId: string`, `file: File`             | Imports a document file (FDX, Fountain, TXT) and converts it to Tiptap JSON format.           |
| `exportDocument`  | `projectId: string`, `content: any`, `format: string` | Exports the editor content to formats like PDF or DOCX, returning a Blob.                     |
| `syncDerivation`  | `projectId: string`, `data: any`              | Syncs derived entities (scenes, characters, etc.) to backend.                                |
| `deriveGaps`      | `projectId: string`, `params: { already_extracted?, gaps? }` | Requests L3 AI to incrementally fill missing metadata gaps.                                  |
| `confirmShotBlock`| `projectId: string`, `shotId: string`, `data: any` | Confirms edits on a ShotBlock entity.                                                       |

The HTTP client uses Axios and uses environment variables for backend URL resolution supporting multiple deployment scenarios.

### Data Flow for Persistence

```mermaid
flowchart LR
  A[Tiptap Editor Content]
  B[scriptEditorApi.saveDocument()]
  C[Backend API: /projects/:id/document (POST)]
  D[Persistent Document Storage]
  E[Snapshots Management in Backend]
  F[scriptEditorApi.loadDocument()]
  G[Editor Content Loading]

  A --> B --> C --> D
  C --> E
  F --> C --> G
```

- The editor content JSON AST is sent to backend via `saveDocument`.
- Backend stores the document and optionally records a snapshot.
- `loadDocument` fetches the latest saved content to initialize editor state.

Sources: [frontend/src/lib/scriptEditorApi.ts:1-129]()


---

## 2. Editor State Management: `editorStore`

The editor state including persistence metadata, view modes, and derived data are managed centrally in a Zustand store `editorStore.ts`. This store maintains essential flags like `isDirty`, `lastSavedAt`, loading state, and UI state (view mode, sidebar visibility). It also holds derived data such as extracted scenes, characters, script statistics, and L3 completion results.

**State structure highlights:**

- `projectId`: currently loaded project ID
- `isDirty`: whether editor content has unsaved changes
- `lastSavedAt`: timestamp of last save
- `currentFormat` & `currentRendering`: script format and rendering mode
- `viewMode`: one of `'edit' | 'storyboard' | 'read' | 'focus'`
- `derivedScenes[]`: array of scene objects {id, number, location, timeOfDay, title}
- `derivedCharacters[]`: array of character objects {id, name, occurrences, firstAppearance}
- `wordCount`, `estimatedDuration`, `confidenceScore`: script metadata
- L3 completion fields: status, results, last fetch time

The store exposes setter methods to update each of these properties and reset the store to initial state.

### State Update for Derived Data

Derived scenes and characters are updated via a single `updateDerivation` method that accepts partial data, allowing incremental derivation updates.

Sources: [frontend/src/store/editorStore.ts:1-158]()

---

## 3. Auto Save Mechanism: `useAutoSave`

The `useAutoSave` hook implements automatic persistence for the editor:

- Automatically saves every 30 seconds if the editor content is dirty.
- Supports manual save on Cmd+S / Ctrl+S keypress with snapshot creation.
- Intercepts the browser `beforeunload` event to warn users of unsaved changes and attempts a last-second save using beacon API.
- Prevents concurrent saves with a guard flag.

The save logic calls `scriptEditorApi.saveDocument` with the raw JSON content from the Tiptap editor.

### Auto Save Data Flow

```mermaid
flowchart LR
  A[Tiptap Editor]
  B[useAutoSave Hook]
  C[Timer: 30s interval]
  D[Cmd+S / Ctrl+S Key Capture]
  E[scriptEditorApi.saveDocument]
  F[Backend Persistence]

  A --> B
  B --> C --> E --> F
  B --> D --> E --> F
```

- The hook subscribes to timers and key events to trigger saves.
- Saves content via API and updates `isDirty` and `lastSavedAt` in `editorStore`.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts:1-92]()

---

## 4. Offline Caching: `useOfflineCache`

To improve resilience especially for unstable network scenarios, an IndexedDB-backed offline cache exists implemented in `useOfflineCache`.

**Core features:**

- Stores document content keyed by `projectId` in IndexedDB `scriptEditorCache` store.
- After each successful auto-save, writes the content to IndexedDB.
- On editor initialization, compares local cache age to decide if a "restore local changes" banner should be shown.
- When offline, continues saving content locally on editor updates.
- When network reconnects (`online` event), triggers synchronization back to backend.
- Provides APIs to restore from local cache or dismiss the prompt.

### Offline Cache Logical Flow

```mermaid
flowchart LR
  A[Tiptap Editor Updates]
  B[useOfflineCache Hook]
  C[IndexedDB Cache]
  D[Network Online/Offline Events]
  E[Backend API Sync]

  A --> B
  B --> C
  D --> B
  B --> E
```

The hook uses `indexedDB` APIs via helper functions (`openDB`, `getCache`, `setCache`) to read/write cached editor content.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useOfflineCache.ts:1-165]()

---

## 5. View Mode Management: `useViewMode`

`useViewMode` hook manages editor view modes defining UI behaviors and editing capabilities:

- **edit:** Full editing with toolbars and sidebars visible.
- **storyboard:** Shows ShotBlock grid view, toolbar visible, sidebars hidden except grid.
- **read:** Read-only mode hides toolbar, disables editing.
- **focus:** Full screen focused mode hides toolbars and sidebars, editor centered.

The hook exposes current mode, setter callback, and derived booleans for controlling whether the editor should render as read-only, show toolbars, and display sidebars.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useViewMode.ts:1-54]()

---

## 6. Real-time Data Derivation: `useDerivation`

The `useDerivation` hook handles real-time structural analysis and extraction of key entities from the editor document AST (Abstract Syntax Tree). It implements an L1 derivation engine that runs on editor updates, debounced by 500ms.

**Derivation logic includes:**

- Parsing scene headings to extract scene metadata:
  - Scene number (incremented per heading)
  - Interior/Exterior tag (`intExt`)
  - Location and time of day parsed from heading text via regex (supporting English and Chinese formats)
  - Scene title text
- Identifying character cues and extracting unique characters with first appearance scene and occurrence counts.
- Computing:
  - Total character count in script (approximate word count)
  - Estimated duration assuming ~60s per scene
  - Confidence score measuring how much text is structurally tagged versus raw (ratio of structured chars to total chars)

The derived scene and character arrays plus stats are saved to the global editor store.

### Derivation Flowchart

```mermaid
flowchart LR
  A[Editor Document AST]
  B[useDerivation Hook]
  C[Scene Headings Extraction]
  D[Character Cues Extraction]
  E[Statistics Calculation]
  F[Derived Scene & Character Arrays]
  G[Update editorStore with Derived Data]

  A --> B --> C
  A --> B --> D
  B --> E
  E --> F
  F --> G
```

This derivation enables downstream pipeline stages to consume structured pipeline-ready entities.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useDerivation.ts:1-161]()

---

## 7. L3 AI Incremental Completion: `useL3Completion`

Beyond L1 structure extraction, an L3 layer leverages AI to fill gaps such as missing props, beats, and locations.

**Key points:**

- The hook watches the script confidence score and triggers an API call to `/derive_gaps` 2 seconds after the user stops typing, when confidence is below a threshold (0.7).
- Calls are debounced to avoid excessive requests, and results are cached for 5 minutes.
- On success, AI-suggested entities are stored in `editorStore.l3Results`, with status updated accordingly.
- Failure or cancelation does not block editing.
- Provides callbacks for applying or rejecting suggested entities (connected to UI panel).
- Integrates tightly with the backend L3 processing pipeline.

### L3 Completion Flow

```mermaid
flowchart TD
  E[Tiptap Editor Edits] -->|stops typing| D(Debounce Timer 2s)
  D -->|Check confidence < threshold| C{Trigger L3 derive_gaps API?}
  C -- Yes --> B[scriptEditorApi.deriveGaps]
  B --> A[L3 AI Completion Results]
  A --> editorStore.l3Results
  A --> Update l3Status

  note right of E
    User edits script <br/>
    Confidence score tracks quality of L1 extraction
  end
```

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts:1-148]()

---

## Summary Diagram: End-to-End Editor Persistence and Derivation Pipeline

```mermaid
flowchart LR
  subgraph EditorContentSpace["Editor Content Space"]
    E[Tiptap Editor Content (JSON AST)]
    S[SceneHeadings, CharacterCues Nodes]
    W[Raw Word Count]
  end

  subgraph DerivationLayer["Derivation & AI Assistance"]
    L1[useDerivation Hook: Extract Scenes & Characters]
    L3[useL3Completion Hook: AI-incremental Gap Filling]
  end

  subgraph EditorStateStore["EditorStore State"]
    DS[derivedScenes[]]
    DC[derivedCharacters[]]
    WC[wordCount]
    CONF[confidenceScore]
    L3R[l3Results]
  end

  subgraph PersistenceAPI["Backend Persistence API (scriptEditorApi)"]
    Save[saveDocument()]
    Load[loadDocument()]
    Snapshot[createSnapshot(), listSnapshots(), restoreSnapshot()]
    SyncDeriv[syncDerivation()]
  end

  subgraph OfflineCacheLayer["Offline Cache (IndexedDB)"]
    CacheDB["IndexedDB: scriptEditorCache"]
  end

  %% Flows
  E --> S --> L1
  E --> W --> L1
  L1 --> DS & DC & WC & CONF --> EditorStateStore
  EditorStateStore -->|L3 trigger| L3 --> L3R --> EditorStateStore

  EditorStateStore --> Save --> PersistenceAPI
  PersistenceAPI --> Load --> E
  EditorStateStore --> SyncDeriv --> PersistenceAPI
  Save --> CacheDB
  CacheDB --> E

  %% Keyboard and timer triggers
  E --> AutoSave["useAutoSave: Timer & Cmd+S triggers"] --> Save
  CacheDB -- localRestore --> E

  %% View mode control
  EditorStateStore --> ViewMode["useViewMode Hook: edit, read, storyboard, focus"]

```

This diagram illustrates the interaction between the editor AST, derivation logic, editor state, backend persistence API, offline cache, and AI completion layers.

---

# Conclusion

The LumenX Script Editor integrates a tightly coupled system for persistence, offline caching, real-time structural derivation, and AI-assisted incremental data completion:

- The editor content is persistently saved and versioned via snapshots through a carefully designed API wrapper (`scriptEditorApi.ts`).
- A global `editorStore` maintains UI states and derived metadata accessible to the entire editor UI.
- Auto save mechanisms continuously persist changes with manual snapshot support.
- Offline resilience is achieved by storing editor content in IndexedDB and synchronizing once the network is restored.
- Immediate structural data extraction (L1) derives scenes and characters from the Tiptap AST for pipeline consumption.
- An L3 AI layer supplements missing elements proactively to improve completeness and script quality.
- View modes adapt the UI for editing, reading, storyboard visualization, and focus workflows.

Together these subsystems enable robust editing experiences with continuous data synchronization and intelligent enhancement.

---

### Sources

- [frontend/src/lib/scriptEditorApi.ts:1-129]()
- [frontend/src/store/editorStore.ts:1-158]()
- [frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts:1-92]()
- [frontend/src/components/modules/ScriptEditor/hooks/useOfflineCache.ts:1-165]()
- [frontend/src/components/modules/ScriptEditor/hooks/useViewMode.ts:1-54]()
- [frontend/src/components/modules/ScriptEditor/hooks/useDerivation.ts:1-161]()
- [frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts:1-148]()

---

