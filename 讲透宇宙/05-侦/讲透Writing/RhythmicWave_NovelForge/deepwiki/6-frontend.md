<!-- source: DeepWiki mcp.deepwiki.com · repo RhythmicWave/NovelForge · page 6 Frontend · fetched 2026-11-12 -->

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/.gitignore
- frontend/electron.vite.config.ts
- frontend/src/main/index.ts
- frontend/src/renderer/index.html
- frontend/src/renderer/src/App.vue
- frontend/src/renderer/src/components/Versions.vue
- frontend/src/renderer/src/components/common/Header.vue
- frontend/src/renderer/src/components/shared/SchemaStudio.vue
- frontend/src/renderer/src/env.d.ts
- frontend/src/renderer/src/main.ts
- frontend/src/renderer/src/services/updateService.ts
- frontend/src/renderer/src/web-mock.ts
- frontend/vite.config.web.ts

</details>



This page covers the top-level architecture of the NovelForge frontend: the two deployment targets (Electron app and browser web app), the Vite build pipelines that serve them, the application bootstrap sequence, the web-mock compatibility shim, and the high-level component hierarchy rooted at `App.vue`.

Detailed documentation for individual subsystems is in the child pages:
- Electron shell, IPC, and window management → [Application Shell](#6.1)
- Root view routing and global initialization → [App Root and Navigation](#6.2)
- The main editing workspace → [Editor View](#6.3)
- Chapter writing and AI continuation → [Chapter Editor](#6.4)
- Card editor, dynamic forms, and AI generation → [Card Editor and Dynamic Forms](#6.5)
- Prompt Workshop and Settings → [Prompt Workshop and Settings](#6.6)
- Pinia stores and the HTTP client → [State Management and API Client](#6.7)

---

## Deployment Targets

NovelForge ships as two distinct build artifacts from the same renderer source tree.

| Target | Entry Config | Output Dir | How it Runs |
|--------|-------------|-----------|-------------|
| **Electron** | `electron.vite.config.ts` | `out/` | `electron-vite` bundles main + preload + renderer; runs as a native desktop app |
| **Web** | `vite.config.web.ts` | `dist-web/` | Standard Vite SPA; served by any static host or local dev server |

The renderer source (`frontend/src/renderer/src/`) is shared by both targets. The only runtime divergence is controlled by `web-mock.ts`, which is described below.

Sources: [frontend/electron.vite.config.ts:1-41](), [frontend/vite.config.web.ts:1-59]()

---

## Build Pipeline

**Electron build** (`electron-vite`)

`electron.vite.config.ts` defines three sub-configs consumed by `electron-vite`:

- `main` – compiles `frontend/src/main/index.ts` (Node.js main process); deps are externalized via `externalizeDepsPlugin`.
- `preload` – compiles the preload script; also externalized.
- `renderer` – compiles the Vue SPA with `@vitejs/plugin-vue`; path alias `@renderer` and `@` both resolve to `src/renderer/src`.

**Web build** (`vite.config.web.ts`)

- Root is set to `src/renderer` so `index.html` is the entry point.
- A custom `html-transform` plugin rewrites the Content Security Policy meta tag to relax `connect-src` (allows any host for LAN/server deployment).
- Dev server runs on port 5173 and proxies `/api` and `/imgs` paths to `http://127.0.0.1:8000`.
- The `VITE_APP_VERSION` constant is injected at build time from `package.json`.

**Diagram: Build Pipeline**

```mermaid
flowchart TD
    src["frontend/src/renderer/src (shared)"]
    
    subgraph "Electron Build (electron-vite)"
        emain["main: src/main/index.ts"]
        epreload["preload/index.ts"]
        erenderer["renderer (Vue SPA)"]
        eout["out/ (native app)"]
        emain --> eout
        epreload --> eout
        erenderer --> eout
    end

    subgraph "Web Build (vite.config.web.ts)"
        wrenderer["renderer (Vue SPA)"]
        wout["dist-web/ (static files)"]
        wrenderer --> wout
    end

    src --> erenderer
    src --> wrenderer
```

Sources: [frontend/electron.vite.config.ts:1-41](), [frontend/vite.config.web.ts:1-59]()

---

## Application Bootstrap

**Entry point:** `frontend/src/renderer/index.html` mounts the SPA at `<div id="app">` and loads `src/main.ts`.

`frontend/src/renderer/src/main.ts` performs the bootstrap sequence:

1. `setupWebMock()` – installs the Electron API shim if `window.electron` is absent (see below).
2. `createApp(App)` – creates the Vue 3 application.
3. `createPinia()` + `app.use(pinia)` – installs Pinia state management.
4. `app.use(ElementPlus)` – registers Element Plus globally.
5. `useAppStore().initTheme()` – applies the persisted light/dark theme **before** mount to prevent flash.
6. `usePerCardAISettingsStore().loadFromLocal()` – hydrates per-card AI overrides from `localStorage`.
7. `app.mount('#app')` – mounts the root component.

**Diagram: Bootstrap Sequence**

```mermaid
sequenceDiagram
    participant html as "index.html"
    participant main as "main.ts"
    participant mock as "setupWebMock()"
    participant pinia as "createPinia()"
    participant ep as "ElementPlus"
    participant appstore as "useAppStore"
    participant dom as "#app (DOM)"

    html->>main: "load module"
    main->>mock: "setupWebMock()"
    main->>pinia: "createPinia()"
    main->>ep: "app.use(ElementPlus)"
    main->>appstore: "initTheme()"
    main->>dom: "app.mount('#app')"
```

Sources: [frontend/src/renderer/src/main.ts:1-29](), [frontend/src/renderer/index.html:1-21]()

---

## Web Mock Layer

When the app runs in a plain browser (web build, no Electron), `window.electron` and `window.api` are not defined. `web-mock.ts` fills these gaps so the same renderer code runs in both environments without `if (window.electron)` guards scattered throughout the codebase.

`setupWebMock()` is called as the very first statement in `main.ts`. It checks for each API surface and installs a stub only if it is missing:

| Stub object | Properties installed | Behavior |
|-------------|---------------------|---------|
| `window.electron` | `process`, `webUtils`, `webFrame`, `ipcRenderer` | All IPC calls (`invoke`, `on`, `once`, `send`, etc.) log to console and return `undefined` / no-ops |
| `window.api` | `setApiKey`, `getApiKey`, `openIdeasHome` | `setApiKey`/`getApiKey` return `{ success: true, apiKey: undefined }`; `openIdeasHome` opens `/#/ideas-home` in a new browser tab |

The real `window.api` surface is provided by the Electron preload script in desktop mode. The mock ensures web-mode users can still open the Ideas workbench (via `window.open`) and will receive graceful no-ops for secure key storage (which falls back to in-app storage).

Sources: [frontend/src/renderer/src/web-mock.ts:1-88]()

---

## Component Hierarchy

`App.vue` is the single root component. It controls which top-level view is rendered based on `useAppStore().currentView` and the URL hash.

**Diagram: Component Hierarchy (App.vue)**

```mermaid
flowchart TD
    AppVue["App.vue"]

    AppVue --> Header["Header.vue (v-if not ideas-home)"]
    AppVue --> Dashboard["Dashboard.vue (view=dashboard)"]
    AppVue --> Editor["Editor.vue (view=editor)"]
    AppVue --> IdeasHome["IdeasHome.vue (view=ideas, async)"]
    AppVue --> CodeWorkflowEditor["CodeWorkflowEditor.vue (view=workflows, async)"]
    AppVue --> SettingsDialog["SettingsDialog.vue (v-model settingsDialogVisible)"]
    AppVue --> WorkflowStatusBar["WorkflowStatusBar.vue (async, always mounted)"]

    Header --> ThemeToggle["theme toggle (useAppStore.toggleTheme)"]
    Header --> IdeasBtn["Ideas button (window.api.openIdeasHome)"]
    Header --> WorkflowBtn["Workflow button (#/workflows)"]
    Header --> SettingsBtn["Settings button (useAppStore.openSettings)"]
```

`IdeasHome` and `CodeWorkflowEditor` are loaded with `defineAsyncComponent`, meaning they are code-split and fetched only when first needed.

`WorkflowStatusBar` is always present in the DOM regardless of the current view, so workflow progress indicators persist during view transitions.

Sources: [frontend/src/renderer/src/App.vue:1-133](), [frontend/src/renderer/src/components/common/Header.vue:1-96]()

---

## View Routing

NovelForge does not use Vue Router. Navigation is handled by two mechanisms:

1. **`useAppStore.currentView`** — a Pinia state string (`'dashboard'` | `'editor'` | `'ideas'` | `'workflows'`) that controls `v-if`/`v-else-if` branches in `App.vue`.
2. **URL hash** — `App.vue` registers a `hashchange` listener (`syncViewFromHash`) on mount. Hashes `#/ideas-home`, `#/workflows`, and `#/code-workflows` each call the appropriate `appStore.goTo*()` action.

This means deep-linking works in both Electron (which opens specific hashes via `win.loadFile(..., { hash })`) and the web build.

| Hash | View Activated | Side Effect |
|------|---------------|------------|
| `#/ideas-home` | `ideas` | `projectStore.loadFreeProject()` |
| `#/workflows` | `workflows` | — |
| `#/code-workflows` | `workflows` | — |
| *(none / other)* | `dashboard` | — |

Sources: [frontend/src/renderer/src/App.vue:52-64](), [frontend/src/main/index.ts:58-79]()

---

## Global Initialization in App.vue

`onMounted` in `App.vue` performs four global actions after the DOM is ready:

1. `appStore.initTheme()` — re-applies theme (already called pre-mount in `main.ts`; this is a redundant safety call).
2. `schemaService.loadSchemas()` — fetches all card type schemas from the backend so `ModelDrivenForm` has them available immediately.
3. `syncViewFromHash()` — applies the current URL hash to the view state on initial load.
4. `workflowStore.setupWorkflowListener()` — installs a response-header interceptor that watches for `X-Workflows-Started` to surface workflow run notifications.

A separate call to `updateStore.autoCheck()` performs a background GitHub release check if the user has auto-update enabled; failures are swallowed silently.

Sources: [frontend/src/renderer/src/App.vue:67-90]()

---

## Key Dependencies

| Package | Role |
|---------|------|
| `electron` | Desktop shell, IPC, window management |
| `electron-vite` | Unified build tool for main/preload/renderer |
| `vue` 3 | Reactive UI framework |
| `pinia` | State management |
| `element-plus` | UI component library |
| `@vitejs/plugin-vue` | Vue SFC compilation in Vite |
| `keytar` | Secure OS keychain storage for API keys (Electron main process only) |
| `axios` | HTTP client used by `HttpClient` wrapper (see [State Management and API Client](#6.7)) |

Sources: [frontend/src/renderer/src/main.ts:1-29](), [frontend/src/main/index.ts:1-6](), [frontend/electron.vite.config.ts:1-41]()

---

