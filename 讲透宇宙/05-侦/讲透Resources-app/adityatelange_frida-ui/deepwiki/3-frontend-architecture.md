<!-- source: DeepWiki mcp.deepwiki.com · repo adityatelange/frida-ui · page 3 Frontend Architecture · fetched 2026-11-16 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/static/index.html](frida_ui/static/index.html)
- [frida_ui/static/script.js](frida_ui/static/script.js)
- [frida_ui/static/styles.css](frida_ui/static/styles.css)

</details>



## Purpose and Scope

This page documents the frontend architecture of Frida-UI, a single-page web application consisting of three static files: `index.html`, `script.js`, and `styles.css`. The frontend provides the complete user interface for device management, application selection, script editing, and console output visualization. 

For details on how the frontend communicates with the backend REST API, see [API Communication Layer](#3.3). For information about specific user workflows like session management and script execution, see [Core Workflows](#5).

**Sources:** [frida_ui/static/index.html:1-180](), [frida_ui/static/script.js:1-1405](), [frida_ui/static/styles.css:1-802]()

---

## Single-Page Application Architecture

Frida-UI implements a traditional SPA architecture where all application logic resides in the browser. The application never performs full-page reloads; instead, it dynamically updates the DOM in response to user interactions and server state changes.

### Three-File Architecture

**System Component Diagram**

```mermaid
graph TB
    subgraph Browser["Browser Runtime"]
        HTML["index.html<br/>DOM Structure<br/>177 lines"]
        JS["script.js<br/>Application Logic<br/>1405 lines"]
        CSS["styles.css<br/>Visual Theme<br/>802 lines"]
        
        Monaco["Monaco Editor<br/>CDN-loaded<br/>vs-dark theme"]
        LocalStorage["localStorage<br/>Persistence Layer"]
    end
    
    HTML -->|"defines structure"| JS
    CSS -->|"styles"| HTML
    JS -->|"manipulates"| HTML
    JS -->|"loads"| Monaco
    JS -->|"reads/writes"| LocalStorage
    
    JS -->|"apiCall()"| Backend["Backend REST API<br/>/api/*"]
    Backend -->|"JSON responses"| JS
```

**Sources:** [frida_ui/static/index.html:1-180](), [frida_ui/static/script.js:1-1405](), [frida_ui/static/styles.css:1-802]()

| File | Lines | Role | Key Features |
|------|-------|------|--------------|
| `index.html` | 177 | DOM structure definition | Header, sidebar, editor, console, controls |
| `script.js` | 1405 | Application state and logic | Global state, API calls, event handlers, polling |
| `styles.css` | 802 | Visual design system | Dark theme, CSS variables, responsive layout |

**Sources:** [frida_ui/static/index.html:1-180](), [frida_ui/static/script.js:1-1405](), [frida_ui/static/styles.css:1-802]()

### Initialization Sequence

When the page loads, the following initialization occurs:

```mermaid
sequenceDiagram
    participant Browser
    participant HTML as index.html
    participant CSS as styles.css
    participant JS as script.js
    participant API as Backend API
    
    Browser->>HTML: Load page
    HTML->>CSS: Link stylesheet
    CSS->>HTML: Apply dark theme
    HTML->>JS: Execute script
    
    Note over JS: Initialize global state<br/>lines 4-9
    JS->>JS: Query DOM elements<br/>els object (lines 19-60)
    JS->>JS: Setup resizers<br/>lines 1259-1261
    JS->>JS: Bind event listeners<br/>lines 1263-1397
    
    JS->>LocalStorage: Restore saved state<br/>QUEUE_KEY, SEARCH_KEY, etc.
    LocalStorage-->>JS: Return cached values
    
    JS->>JS: loadDevices()<br/>line 1402
    JS->>API: GET /api/devices
    API-->>JS: Device list
    JS->>JS: Populate device dropdown
    
    JS->>JS: renderCodeshareQueue()<br/>line 1403
    JS->>JS: setupMonacoEditor()<br/>line 1404
```

**Sources:** [frida_ui/static/script.js:1-1405](), [frida_ui/static/index.html:177]()

The initialization sequence executes synchronously at lines 1402-1404:
- `loadDevices()` populates the device dropdown
- `renderCodeshareQueue()` restores saved CodeShare URIs
- `setupMonacoEditor()` lazy-loads the Monaco editor from CDN

**Sources:** [frida_ui/static/script.js:1402-1404]()

---

## HTML Structure and DOM Elements

### Hierarchical Layout

The `index.html` file defines a fixed hierarchical structure with no dynamic template rendering:

```mermaid
graph TB
    Body["body"]
    
    Body --> Header["header<br/>Device controls & links"]
    Body --> Container["div.container<br/>Main layout"]
    
    Header --> H1["h1: 'Frida UI'"]
    Header --> DeviceControls["div.device-controls"]
    Header --> HeaderLinks["div.header-links"]
    
    DeviceControls --> DevicesSelect["select#devices<br/>Device dropdown"]
    DeviceControls --> RefreshBtn["button#refreshDevices"]
    DeviceControls --> RemoteForm["div#remoteForm<br/>Remote device form"]
    
    Container --> Sidebar["div.sidebar#sidebar"]
    Container --> SidebarResizer["div.resizer-h#sidebarResizer"]
    Container --> Workspace["div.workspace"]
    
    Sidebar --> SidebarHeader["div.sidebar-header"]
    Sidebar --> AppList["div#appList<br/>Application list"]
    
    SidebarHeader --> AppSearch["input#appSearch<br/>Search box"]
    SidebarHeader --> RefreshApps["button#refreshApps"]
    
    Workspace --> EmptyState["div#emptyState<br/>Device info panel"]
    Workspace --> SessionView["div#sessionView.hidden<br/>Main workspace"]
    
    SessionView --> SessionHeader["div.session-header"]
    SessionView --> EditorContainer["div#editorContainer<br/>Script editor"]
    SessionView --> EditorResizer["div.resizer-v#editorResizer"]
    SessionView --> ControlsArea["div#controlsArea<br/>Script controls"]
    SessionView --> ConsoleResizer["div.resizer-v#consoleResizer"]
    SessionView --> ConsoleContainer["div#consoleContainer<br/>Console output"]
```

**Sources:** [frida_ui/static/index.html:12-175]()

### DOM Element Registry

The `script.js` file maintains a centralized registry of all interactive DOM elements in the `els` object:

```javascript
// Lines 18-60
const els = {
    devices: document.getElementById('devices'),
    refreshDevices: document.getElementById('refreshDevices'),
    appList: document.getElementById('appList'),
    appSearch: document.getElementById('appSearch'),
    sessionView: document.getElementById('sessionView'),
    scriptArea: document.getElementById('scriptArea'),
    consoleOutput: document.getElementById('consoleOutput'),
    // ... 40+ more elements
};
```

This pattern eliminates repeated `document.getElementById()` calls and provides a single point of reference for all interactive elements.

**Sources:** [frida_ui/static/script.js:18-60]()

### Key UI Sections

| Section | Element ID | Purpose | Visibility |
|---------|-----------|---------|------------|
| Header | `header` | Device selection and navigation | Always visible |
| Sidebar | `sidebar` | Application list with search | Always visible (unless focus mode) |
| Empty State | `emptyState` | Device info when no app selected | Visible when `selectedApp === null` |
| Session View | `sessionView` | Main workspace for selected app | Visible when app selected |
| Editor Container | `editorContainer` | Script editing (Monaco or textarea) | Part of session view |
| Controls Area | `controlsArea` | CodeShare queue and action buttons | Part of session view |
| Console Container | `consoleContainer` | Real-time log output | Part of session view |

**Sources:** [frida_ui/static/index.html:13-175]()

---

## Global State Management

### State Variables

The application maintains all state in global JavaScript variables declared at the top of `script.js`:

```mermaid
graph TB
    subgraph "Global State Variables"
        AppSessions["appSessions<br/>{}<br/>Per-app session data"]
        AllApps["allApps<br/>[]<br/>Cached app list"]
        SelectedApp["selectedApp<br/>null<br/>Currently selected app"]
        CodeshareQueue["codeshareQueue<br/>[]<br/>URIs to load on spawn"]
        DeviceCache["deviceCache<br/>{}<br/>Device info cache"]
        MonacoEditor["monacoEditor<br/>null<br/>Editor instance"]
    end
    
    AppSessions -->|"Key: app.identifier"| SessionData["sessionId<br/>scriptIds[]<br/>consoleLog[]<br/>pollInterval"]
    SelectedApp -->|"References"| AllApps
    CodeshareQueue -->|"Persisted to"| LSQueue["localStorage<br/>QUEUE_KEY"]
    SelectedApp -->|"Persisted to"| LSApp["localStorage<br/>SELECTED_APP_KEY"]
```

**Sources:** [frida_ui/static/script.js:3-9]()

### Per-Application Session State

The `appSessions` object stores session data keyed by application identifier:

```javascript
// Lines 4, 111-118
let appSessions = {}; // { appIdentifier: { sessionId, scriptIds, consoleLog, pollInterval } }

function ensureAppSession() {
    if (!selectedApp) return null;
    if (!appSessions[selectedApp.identifier]) {
        appSessions[selectedApp.identifier] = {
            sessionId: null,
            scriptIds: [],
            consoleLog: [],
            pollInterval: null
        };
    }
    return appSessions[selectedApp.identifier];
}
```

This design allows users to switch between applications without losing console logs or session state.

**Sources:** [frida_ui/static/script.js:4](), [frida_ui/static/script.js:108-119]()

### LocalStorage Persistence

The application persists critical state to `localStorage` for session continuity:

| Key | Content | Write Location | Read Location |
|-----|---------|----------------|---------------|
| `QUEUE_KEY` | `codeshareQueue` array | `saveCodeshareQueue()` line 991 | `renderCodeshareQueue()` line 936 |
| `SEARCH_KEY` | Search filter text | `appSearch.oninput` line 1282 | Initialization line 1255 |
| `SELECTED_APP_KEY` | Selected app identifier + device | `selectApp()` line 478 | `loadDevices()` line 244 |
| `SELECTED_DEVICE_KEY` | Device ID | `devices.onchange` line 1294 | `loadDevices()` line 238 |
| `APP_LIST_SCROLL_KEY` | Sidebar scroll position | `appList.onscroll` line 1289 | `renderApps()` line 337 |
| `size-${targetId}` | Panel dimensions | `setupResizer()` line 1239 | `setupResizer()` line 1242 |

**Sources:** [frida_ui/static/script.js:11-16](), [frida_ui/static/script.js:1254-1261]()

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> NoDevices: Initial load
    NoDevices --> DevicesLoaded: loadDevices()
    DevicesLoaded --> NoAppSelected: Device selected
    NoAppSelected --> AppSelected: selectApp()
    
    AppSelected --> AttachInProgress: doAttach()
    AppSelected --> SpawnInProgress: doSpawn()
    AppSelected --> SpawnRunInProgress: doSpawnAndRun()
    
    AttachInProgress --> SessionActive: startSession()
    SpawnInProgress --> SessionActive: startSession()
    SpawnRunInProgress --> SessionActive: startSession()
    
    SessionActive --> PollingMessages: pollMessages() loop
    PollingMessages --> SessionActive: Session alive
    PollingMessages --> SessionEnded: Session dead
    
    SessionEnded --> AppSelected: updateSessionUI()
    AppSelected --> NoAppSelected: deselectApp()
    
    SessionActive --> SessionEnded: detach()
```

**Sources:** [frida_ui/static/script.js:341-505](), [frida_ui/static/script.js:523-560](), [frida_ui/static/script.js:789-872]()

---

## Event-Driven Architecture

### Event Listener Registration

All event listeners are registered at initialization in a dedicated section at the end of `script.js`:

**Event Registration Map**

```mermaid
graph LR
    subgraph "DOM Events (lines 1263-1397)"
        AppSearchInput["appSearch.oninput"]
        AppListScroll["appList.onscroll"]
        RefreshDevicesClick["refreshDevices.onclick"]
        DevicesChange["devices.onchange"]
        AttachClick["attachBtn.onclick"]
        SpawnClick["spawnBtn.onclick"]
        SendScriptClick["sendScript.onclick"]
        ToggleConsole["toggleConsoleBtn.onclick"]
    end
    
    AppSearchInput -->|"line 1281"| RenderApps["renderApps()"]
    AppListScroll -->|"line 1288"| SaveScroll["Save to localStorage"]
    RefreshDevicesClick -->|"line 1292"| LoadDevices["loadDevices()"]
    DevicesChange -->|"line 1293"| LoadApps["loadApps()"]
    AttachClick -->|"line 1308"| DoAttach["doAttach()"]
    SpawnClick -->|"line 1309"| DoSpawn["doSpawn()"]
    SendScriptClick -->|"line 1313"| RunScript["runScript()"]
    ToggleConsole -->|"line 1394"| ToggleConsoleMode["toggleConsoleMode()"]
```

**Sources:** [frida_ui/static/script.js:1263-1397]()

### Action Handler Functions

Button click handlers delegate to dedicated action functions:

| Handler Function | Lines | Triggered By | Backend API Called | State Updated |
|------------------|-------|--------------|-------------------|---------------|
| `doAttach()` | 591-634 | `attachBtn.onclick` | `POST /api/attach` | `startSession()`, update PID |
| `doSpawn()` | 636-665 | `spawnBtn.onclick` | `POST /api/spawn` | `startSession()`, update PID |
| `doSpawnAndRun()` | 667-701 | `spawnRunBtn.onclick` | `POST /api/spawn_and_run` | `startSession()`, add script ID |
| `detach()` | 703-722 | `detachBtn.onclick` | `POST /api/detach` | Clear session, stop polling |
| `killApp()` | 724-751 | `killBtn.onclick` | `POST /api/kill` | Clear session and PID |
| `runScript()` | 753-784 | `sendScript.onclick` | `POST /api/script` | Add script ID to session |

**Sources:** [frida_ui/static/script.js:589-786]()

### Keyboard Shortcuts

Global keyboard event listener handles application-wide shortcuts:

```javascript
// Lines 1266-1279
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        if (remoteForm.classList.contains('show')) {
            closeRemoteForm();
        } else if (document.body.classList.contains('editor-only')) {
            setEditorMode(false);
        } else if (document.body.classList.contains('console-only')) {
            setConsoleMode(false);
        } else if (selectedApp) {
            deselectApp();
        }
    }
});
```

The Escape key provides contextual navigation: close forms, exit focus modes, or deselect the current app.

**Sources:** [frida_ui/static/script.js:1266-1279]()

---

## API Communication Layer

### Centralized API Helper

All backend communication flows through the `apiCall()` helper function:

```javascript
// Lines 80-93
async function apiCall(endpoint, method = 'GET', body = null) {
    const opts = { method };
    if (body) {
        opts.headers = { 'Content-Type': 'application/json' };
        opts.body = JSON.stringify(body);
    }
    const r = await fetch(endpoint, opts);
    if (!r.ok) {
        let msg = 'Error';
        try { msg = (await r.json()).detail; } catch (e) { msg = await r.text(); }
        throw new Error(msg);
    }
    return r.json();
}
```

This function handles JSON serialization, error extraction from response bodies, and provides a consistent async/await interface.

**Sources:** [frida_ui/static/script.js:80-93]()

### API Endpoint Registry

All API endpoints are defined as constants in the `API` object:

```javascript
// Lines 62-77
const API = {
    DEVICES: '/api/devices',
    REMOTE_DEVICES: '/api/devices/remote',
    REMOTE_DEVICE: (id) => `/api/devices/remote/${id}`,
    APPS: (devId) => `/api/devices/${devId}/apps`,
    ATTACH: '/api/attach',
    SPAWN: '/api/spawn',
    SPAWN_AND_RUN: '/api/spawn_and_run',
    DETACH: '/api/detach',
    KILL: '/api/kill',
    SCRIPT: '/api/script',
    SESSION_ALIVE: (sessionId) => `/api/session/${sessionId}/alive`,
    SCRIPT_MESSAGES: (scriptId) => `/api/scripts/${scriptId}/messages?clear=true`,
    CODESHARE_LOAD: '/api/codeshare/load'
};
```

**Sources:** [frida_ui/static/script.js:62-77]()

### Polling Mechanism

The `pollMessages()` function implements a continuous polling loop to fetch new console messages:

```mermaid
sequenceDiagram
    participant JS as script.js
    participant API as Backend API
    participant Session as appSession
    
    loop Every 1 second
        JS->>API: GET /api/session/:id/alive
        API-->>JS: {alive: true/false}
        
        alt Session dead
            JS->>Session: Clear sessionId
            JS->>JS: Stop polling
            JS->>JS: updateSessionUI()
        else Session alive
            loop For each scriptId
                JS->>API: GET /api/scripts/:id/messages?clear=true
                API-->>JS: messages[]
                JS->>JS: Process messages
                JS->>JS: logConsole()
            end
            JS->>JS: setTimeout(pollMessages, 1000)
        end
    end
```

**Sources:** [frida_ui/static/script.js:789-872]()

The polling mechanism:
1. Checks session liveness every second (line 795)
2. Fetches messages from all active scripts (lines 818-867)
3. Processes different message types: `send`, `log`, `error` (lines 826-846)
4. Auto-detects console forwarding wrapper payloads (lines 828-832)
5. Reschedules itself via `setTimeout` (line 870)

**Sources:** [frida_ui/static/script.js:789-872]()

### Loading States

The `setLoading()` helper provides visual feedback during async operations:

```javascript
// Lines 563-587
function setLoading(btn, isLoading, loadingText) {
    if (!btn) return;
    if (isLoading) {
        if (btn.dataset.originalText === undefined) btn.dataset.originalText = btn.textContent;
        if (loadingText === null) {
            btn.classList.add('spinner-only');
        } else {
            btn.classList.remove('spinner-only');
        }
        if (loadingText !== undefined && loadingText !== null) {
            btn.textContent = loadingText;
        }
        btn.disabled = true;
        btn.classList.add('btn-loading');
    } else {
        if (btn.dataset.originalText !== undefined) btn.textContent = btn.dataset.originalText;
        btn.disabled = false;
        btn.classList.remove('btn-loading');
        btn.classList.remove('spinner-only');
    }
}
```

The `.btn-loading` class triggers a CSS spinner animation. When `loadingText` is `null`, the button enters spinner-only mode (line 570), hiding button text and centering the spinner.

**Sources:** [frida_ui/static/script.js:563-587](), [frida_ui/static/styles.css:523-562]()

---

## Visual Design System

### CSS Custom Properties Theme

The dark theme is implemented entirely with CSS custom properties defined in the `:root` selector:

```css
/* Lines 1-50 */
:root {
    /* Base Backgrounds */
    --bg-color: #0d0d0d;
    --sidebar-bg: #161616;
    --header-bg: #1e1e1e;
    --panel-bg: #161616;
    
    /* Text Colors */
    --text-color: #e0e0e0;
    --text-bright: #ffffff;
    --text-muted: #aaaaaa;
    
    /* Accents & Status */
    --accent-color: #59bcff;
    --success-color: #50fa7b;
    --danger-color: #ff6060;
    
    /* Borders & Separators */
    --border-color: #333333;
    --separator-color: #222222;
    
    /* ... 30+ more variables */
}
```

This design enables:
- Single point of theme customization
- Consistent color usage across components
- Easy theme switching (if needed in future)
- Semantic color naming (e.g., `--accent-color` vs `#59bcff`)

**Sources:** [frida_ui/static/styles.css:1-50]()

### Responsive Layout System

The layout uses flexbox with dynamic resizing:

```mermaid
graph TB
    Body["body<br/>display: flex<br/>flex-direction: column<br/>height: 100vh"]
    
    Body --> Header["header<br/>height: 50px<br/>flex-shrink: 0"]
    Body --> Container["div.container<br/>flex: 1<br/>display: flex"]
    
    Container --> Sidebar["div.sidebar<br/>width: 300px<br/>resizable"]
    Container --> SidebarResizer["div.resizer-h<br/>width: 4px<br/>cursor: ew-resize"]
    Container --> Workspace["div.workspace<br/>flex: 1<br/>display: flex<br/>flex-direction: column"]
    
    Workspace --> SessionView["div.session-view<br/>display: flex<br/>flex-direction: column"]
    
    SessionView --> SessionHeader["div.session-header<br/>flex-shrink: 0"]
    SessionView --> EditorContainer["div#editorContainer<br/>flex: 1<br/>resizable"]
    SessionView --> EditorResizer["div.resizer-v<br/>height: 4px"]
    SessionView --> ControlsArea["div#controlsArea<br/>min-height: 150px"]
    SessionView --> ConsoleResizer["div.resizer-v<br/>height: 4px"]
    SessionView --> ConsoleContainer["div#consoleContainer<br/>flex: 0 0 250px<br/>resizable"]
```

**Sources:** [frida_ui/static/styles.css:52-293]()

### Interactive Resizers

The `setupResizer()` function enables panel resizing via drag handles:

```javascript
// Lines 1196-1250
function setupResizer(resizerId, targetId, direction, property, invert = false, minSize = 50, maxSize = null) {
    const resizer = document.getElementById(resizerId);
    const target = document.getElementById(targetId);
    if (!resizer || !target) return;

    let startPos, startSize;

    resizer.addEventListener('mousedown', (e) => {
        e.preventDefault();
        resizer.classList.add('resizing');
        startPos = direction === 'v' ? e.clientY : e.clientX;
        // ... track startSize
        document.addEventListener('mousemove', onMouseMove);
        document.addEventListener('mouseup', onMouseUp);
    });
    // ... mousemove calculates delta and updates size
}
```

Three resizers are configured at initialization:
- `sidebarResizer`: Horizontal, controls sidebar width (200-600px)
- `editorResizer`: Vertical, controls editor height (100-800px)
- `consoleResizer`: Vertical inverted, controls console height (50-600px)

**Sources:** [frida_ui/static/script.js:1196-1250](), [frida_ui/static/script.js:1259-1261]()

### Focus Modes

The application supports two focus modes that hide unnecessary UI:

**Editor-Only Mode:**
```css
/* Lines 793-801 */
body.editor-only #sidebar,
body.editor-only #sidebarResizer,
body.editor-only #editorResizer,
body.editor-only #consoleContainer,
body.editor-only #controlsArea,
body.editor-only #consoleResizer {
    display: none !important;
}
```

**Console-Only Mode:**
```css
/* Lines 783-791 */
body.console-only #sidebar,
body.console-only #sidebarResizer,
body.console-only #editorContainer,
body.console-only #editorResizer,
body.console-only #controlsArea,
body.console-only #consoleResizer {
    display: none !important;
}
```

Toggle buttons apply/remove the `editor-only` or `console-only` class on the `<body>` element, triggering these CSS rules.

**Sources:** [frida_ui/static/styles.css:783-801](), [frida_ui/static/script.js:1163-1193]()

---

## Monaco Editor Integration

### Lazy Loading Strategy

The Monaco editor loads from CDN only when the page loads, avoiding a mandatory dependency:

```javascript
// Lines 1075-1127
function loadMonaco() {
    return new Promise((resolve, reject) => {
        if (window.require && window.monaco) return resolve();
        const loader = document.createElement('script');
        loader.src = 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.40.0/min/vs/loader.min.js';
        loader.onload = () => {
            require.config({ paths: { vs: 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.40.0/min/vs' } });
            require(['vs/editor/editor.main'], () => resolve(), reject);
        };
        loader.onerror = reject;
        document.head.appendChild(loader);
    });
}
```

On failure, the application falls back to a plain `<textarea>`:

```javascript
// Lines 1090-1127
function setupMonacoEditor() {
    if (!els.scriptEditor) return;
    loadMonaco().then(() => {
        monacoEditor = monaco.editor.create(els.scriptEditor, {
            value: els.scriptArea.value || '',
            language: 'javascript',
            automaticLayout: true,
            minimap: { enabled: false },
            fontSize: 13,
            theme: 'vs-dark',
            scrollBeyondLastLine: false,
        });
        // Sync Monaco -> textarea
        monacoEditor.getModel().onDidChangeContent(() => {
            const text = monacoEditor.getValue();
            if (els.scriptArea) els.scriptArea.value = text;
        });
        els.scriptEditor.classList.remove('hidden');
        if (els.scriptArea) els.scriptArea.classList.add('hidden');
    }).catch(e => {
        console.warn('Failed to load Monaco editor', e);
        // Ensure fallback textarea is visible
        if (els.scriptArea) els.scriptArea.classList.remove('hidden');
        els.scriptEditor.classList.add('hidden');
    });
}
```

**Monaco Configuration:**
- Language: JavaScript with syntax highlighting
- Theme: `vs-dark` (matches application dark theme)
- Minimap: Disabled to save space
- `automaticLayout: true`: Auto-resizes with container

**Sources:** [frida_ui/static/script.js:1075-1127]()

### Dual Editor Architecture

The HTML contains both editor elements:

```html
<!-- Lines 105-107 -->
<textarea id="scriptArea" spellcheck="false" autocomplete="off"></textarea>
<div id="scriptEditor" class="monaco-editor hidden" role="textbox"></div>
```

The `setupMonacoEditor()` function:
1. Attempts to load Monaco from CDN
2. On success: shows `#scriptEditor`, hides `#scriptArea`
3. On failure: shows `#scriptArea`, hides `#scriptEditor`
4. Syncs content bidirectionally when Monaco is active

**Sources:** [frida_ui/static/index.html:105-107](), [frida_ui/static/script.js:1090-1127]()

---

## Application Lifecycle Summary

**Complete Initialization and Runtime Flow**

```mermaid
graph TB
    PageLoad["Page Load<br/>index.html"]
    
    PageLoad --> CSSLoad["Load styles.css<br/>Apply dark theme"]
    PageLoad --> JSLoad["Load script.js<br/>Parse & execute"]
    
    JSLoad --> InitState["Initialize global state<br/>appSessions, selectedApp, etc."]
    JSLoad --> InitEls["Query DOM elements<br/>els object"]
    JSLoad --> InitResizers["Setup resizers<br/>3 resizable panels"]
    JSLoad --> InitEvents["Bind event listeners<br/>40+ UI interactions"]
    
    InitEvents --> RestoreState["Restore from localStorage<br/>Device, app, queue, scroll"]
    RestoreState --> LoadDevices["loadDevices()<br/>GET /api/devices"]
    LoadDevices --> RenderQueue["renderCodeshareQueue()"]
    RenderQueue --> SetupMonaco["setupMonacoEditor()<br/>Lazy load from CDN"]
    
    SetupMonaco --> Ready["Ready State<br/>Awaiting user interaction"]
    
    Ready --> UserAction["User Action<br/>Click, type, select"]
    UserAction --> EventHandler["Event handler<br/>Function call"]
    EventHandler --> StateUpdate["Update global state<br/>selectedApp, appSessions"]
    StateUpdate --> APICall["apiCall()<br/>Backend communication"]
    APICall --> DOMUpdate["Update DOM<br/>renderApps(), logConsole()"]
    DOMUpdate --> PersistState["Save to localStorage<br/>Selected app, queue, etc."]
    PersistState --> Ready
    
    StateUpdate --> StartPolling["startSession()<br/>Begin pollMessages loop"]
    StartPolling --> PollLoop["Every 1 second:<br/>Check alive, fetch messages"]
    PollLoop --> ProcessMessages["Process console.log<br/>Update console output"]
    ProcessMessages --> PollLoop
    PollLoop --> StopPolling["Session ended<br/>Stop polling"]
    StopPolling --> Ready
```

**Sources:** [frida_ui/static/script.js:1-1405](), [frida_ui/static/index.html:1-180](), [frida_ui/static/styles.css:1-802]()

---

