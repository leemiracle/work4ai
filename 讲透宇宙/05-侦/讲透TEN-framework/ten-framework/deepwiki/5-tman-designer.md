<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 5 TMAN Designer · fetched 2026-11-25 -->

# TMAN Designer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [README.md](README.md)
- [docs/README-CN.md](docs/README-CN.md)
- [docs/README-ES.md](docs/README-ES.md)
- [docs/README-FR.md](docs/README-FR.md)
- [docs/README-IT.md](docs/README-IT.md)
- [docs/README-JP.md](docs/README-JP.md)
- [docs/README-KR.md](docs/README-KR.md)

</details>



TMAN Designer is a web-based visual graph editor for composing and configuring TEN Framework applications. Accessible at `localhost:49483` during development, it provides an interactive interface for building AI agent pipelines through drag-and-drop graph manipulation. The Designer eliminates the need to manually edit `property.json` files by synchronizing visual edits directly to the filesystem through a REST API backend implemented in `ten_manager`.

The Designer serves as the primary development interface for TEN applications, bridging visual design with the underlying TEN runtime configuration system. Developers can add extension nodes, create message flow connections, configure properties, install packages from TEN Cloud Store, and monitor running applications through real-time log streaming.

**Key Functions:**

- **Visual Graph Composition**: Drag-and-drop node editor powered by `@xyflow/react`
- **Property Configuration**: Schema-driven forms and Monaco JSON editor for extension settings
- **Package Management**: Browse and install extensions from TEN Cloud Store
- **Application Lifecycle**: Load, create, run, and monitor TEN applications
- **Real-Time Monitoring**: WebSocket-based log streaming with `xterm.js` terminal

**Subsections:**

| Section | Content |
|---------|---------|
| **5.1 - Designer Overview** | Access methods, UI structure, frontend architecture, technology stack, internationalization |
| **5.2 - Visual Graph Editing** | Graph manipulation workflows, node operations, connection management, property editors, auto-layout |
| **5.3 - Designer Backend API** | REST endpoints for graphs/nodes/connections, WebSocket protocols, `property.json` persistence, state management |

**Sources:** [README.md:262-263](), [.devcontainer/devcontainer.json:23-24](), [core/src/ten_manager/src/designer/mod.rs]()
</thinking>

---

## Role in Development Workflow

The Designer integrates into the TEN Framework development lifecycle as the primary visual interface for application composition. It sits between the developer and the `ten_manager` backend, translating graph edits into atomic `property.json` updates through REST API transactions.

**Title: TMAN Designer in Development Flow**

```mermaid
graph TB
    Dev["Developer"]
    
    subgraph DesignerUI["Designer UI: localhost:49483"]
        AppManager["Application Manager<br/>POST /api/apps/load<br/>POST /api/apps/create<br/>POST /api/apps/run"]
        GraphCanvas["Graph Canvas<br/>@xyflow/react<br/>Node/Edge Editor"]
        PropertyEditor["Property Editor<br/>Monaco + AutoForm<br/>PATCH /api/designer/graphs/nodes/properties"]
        ExtensionStore["Extension Store<br/>TEN Cloud Store Browser<br/>tman install integration"]
        LogViewer["Log Viewer<br/>xterm.js<br/>WebSocket log stream"]
    end
    
    subgraph TenManagerBackend["ten_manager Rust Backend"]
        DesignerModRS["designer/mod.rs<br/>Axum Router"]
        GraphsCacheMap["graphs_cache<br/>HashMap<Uuid, GraphInfo>"]
        AppsRunRS["apps/run.rs<br/>Process Spawner"]
        PkgManagerRS["Package Manager<br/>install/uninstall"]
        PatchPropertyRS["fs/json/patch_property_json_file<br/>Atomic JSON Patching"]
    end
    
    subgraph FileSystem["File System"]
        PropertyJSONFile["property.json<br/>predefined_graphs[]"]
        ManifestJSONFile["manifest.json<br/>Extension Metadata"]
    end
    
    subgraph TenRuntime["TEN Runtime"]
        RuntimeEngine["ten_runtime<br/>Graph Executor"]
    end
    
    Dev --> AppManager
    Dev --> GraphCanvas
    Dev --> PropertyEditor
    Dev --> ExtensionStore
    
    AppManager --> DesignerModRS
    GraphCanvas --> DesignerModRS
    PropertyEditor --> DesignerModRS
    ExtensionStore --> PkgManagerRS
    LogViewer --> AppsRunRS
    
    DesignerModRS --> GraphsCacheMap
    DesignerModRS --> AppsRunRS
    DesignerModRS --> PatchPropertyRS
    GraphsCacheMap --> PropertyJSONFile
    PatchPropertyRS --> PropertyJSONFile
    PkgManagerRS --> ManifestJSONFile
    
    AppsRunRS --> RuntimeEngine
    RuntimeEngine --> PropertyJSONFile
```

**Workflow Phases:**

| Phase | Designer Operation | Backend Handler | File System Change |
|-------|-------------------|-----------------|-------------------|
| **1. Project Setup** | Load existing app via UI | `designer/apps/load.rs` | Read `property.json`, populate `graphs_cache` |
| **2. Graph Design** | Add extension nodes, create connections | `designer/graphs/nodes/add.rs`<br/>`designer/graphs/connections/add.rs` | Patch `property.json` with new nodes/connections |
| **3. Configuration** | Edit properties in Monaco/AutoForm | `designer/graphs/nodes/update_properties.rs` | Merge patch to `property.json` |
| **4. Package Install** | Install extension from store | `PkgManager::install()` | Update `manifest.json`, download to `ten_packages/` |
| **5. Testing** | Run app via UI | `designer/apps/run.rs` | Spawn `ten_runtime` process, stream logs |

**Sources:** [README.md:262-263](), [.devcontainer/devcontainer.json:23-24](), [core/src/ten_manager/src/designer/mod.rs](), [core/src/ten_manager/src/designer/apps/](), [core/src/ten_manager/src/graph/mod.rs](), [core/src/ten_manager/src/fs/json/patch_property_json_file]()

---

## Architecture Overview

(This section has been moved to the overview above)

---

## Technology Stack

The Designer uses a modern web stack for frontend and Rust backend services.

**Frontend Technologies:**

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Build** | `vite` | `^7.2.2` | Fast dev server, HMR, production bundling |
| **Framework** | `react` | `^18.3.1` | UI component rendering |
| **State** | `zustand` | `^5.0.8` | Global state management |
| **Graph Canvas** | `@xyflow/react` | `^12.9.3` | Interactive node-edge editor |
| **Auto-Layout** | `dagre` | `^0.8.5` | Graph layout algorithm |
| **Code Editor** | `monaco-editor`<br/>`@monaco-editor/react` | `^0.52.2`<br/>`^4.7.0` | IntelliSense-enabled JSON editing |
| **Terminal** | `@xterm/xterm`<br/>`@xterm/addon-*` | `^5.5.0` | ANSI terminal emulation, WebSocket attach |
| **Forms** | `@autoform/react`<br/>`react-hook-form` | `^4.0.0`<br/>`^7.66.1` | Schema-driven property forms |
| **Validation** | `zod` | `^4.1.12` | TypeScript schema validation |
| **i18n** | `i18next`<br/>`react-i18next` | `^24.2.3`<br/>`^15.7.4` | Multi-language support (4 locales) |
| **UI Components** | `@radix-ui/react-*`<br/>`tailwindcss` | Various<br/>`^4.1.17` | Accessible components, utility CSS |
| **Data Fetching** | `@tanstack/react-query`<br/>`swr` | `^5.90.10`<br/>`^2.3.6` | API client, caching, mutations |

**Backend Technologies:**

| Technology | Purpose |
|-----------|---------|
| **Axum** | HTTP routing, WebSocket server |
| **Tokio** | Async runtime for Rust |
| **Serde** | JSON serialization/deserialization |
| **Custom validation** | Graph compatibility checks in `graph/mod.rs` |

**Sources:** [core/src/ten_manager/designer_frontend/package.json:15-84](), [core/src/ten_manager/src/designer/mod.rs]()

---

## Accessing the Designer

The Designer is accessible at `http://localhost:49483` when running TEN applications in development mode.

**Port Configuration:**

The dev container forwards port `49483` for the Designer:

```json
// .devcontainer/devcontainer.json
{
  "forwardPorts": [3000, 49483, 8080, 49484],
  "portsAttributes": {
    "3000": {"label": "Agent Example UI"},
    "49483": {"label": "TMAN Designer"},
    "8080": {"label": "TEN API Server"},
    "49484": {"label": "TEN Service Hub"}
  }
}
```

**Starting the Designer:**

```bash
# Enter dev container
docker exec -it ten_agent_dev bash

# Navigate to example application
cd agents/examples/voice-assistant

# Install dependencies and start application
task install
task run

# Designer available at http://localhost:49483
```

**Access Points:**
- **Designer UI**: `http://localhost:49483` - Visual graph editor
- **Agent Example UI**: `http://localhost:3000` - Frontend for testing agent

**Sources:** [.devcontainer/devcontainer.json:13-31](), [README.md:226-263]()

---

## Typical Usage Workflow

The Designer follows a standard development cycle from loading an application to running and monitoring it.

**Title: Designer Development Cycle**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant DesignerUI as "Designer UI<br/>localhost:49483"
    participant LoadAPI as "designer/apps/load.rs<br/>load_app_endpoint"
    participant AddNodeAPI as "designer/graphs/nodes/add.rs<br/>add_graph_node_endpoint"
    participant AddConnAPI as "designer/graphs/connections/add.rs<br/>add_graph_connection_endpoint"
    participant UpdatePropsAPI as "designer/graphs/nodes/update_properties.rs"
    participant RunAPI as "designer/apps/run.rs<br/>run_app_endpoint"
    participant GraphsCache as "graphs_cache<br/>HashMap<Uuid, GraphInfo>"
    participant PropertyJSON as "property.json"
    participant TenRuntime as "ten_runtime"
    
    Dev->>DesignerUI: Open Designer in browser
    DesignerUI->>LoadAPI: POST /api/apps/load<br/>{base_dir}
    LoadAPI->>PropertyJSON: Parse property.json
    LoadAPI->>GraphsCache: Insert GraphInfo
    LoadAPI-->>DesignerUI: Return {app_uri, graphs[]}
    
    Dev->>DesignerUI: Add extension node<br/>(e.g., deepgram_asr)
    DesignerUI->>AddNodeAPI: POST /api/designer/graphs/nodes<br/>{graph_id, addon, name}
    AddNodeAPI->>GraphsCache: Validate compatibility
    AddNodeAPI->>PropertyJSON: Patch JSON<br/>(add node to predefined_graphs)
    AddNodeAPI-->>DesignerUI: 200 OK
    
    Dev->>DesignerUI: Create connection<br/>STT → LLM
    DesignerUI->>AddConnAPI: POST /api/designer/graphs/connections<br/>{cmd: "text_data"}
    AddConnAPI->>PropertyJSON: Patch JSON<br/>(add message_flow)
    AddConnAPI-->>DesignerUI: 200 OK
    
    Dev->>DesignerUI: Update extension properties<br/>(e.g., API keys)
    DesignerUI->>UpdatePropsAPI: PATCH /api/designer/graphs/nodes/properties<br/>{property_path, value}
    UpdatePropsAPI->>PropertyJSON: Atomic JSON merge patch
    UpdatePropsAPI-->>DesignerUI: 200 OK
    
    Dev->>DesignerUI: Run application
    DesignerUI->>RunAPI: POST /api/apps/run<br/>{script_name: "run.sh"}
    RunAPI->>TenRuntime: Spawn process
    TenRuntime->>RunAPI: stdout/stderr stream
    RunAPI->>DesignerUI: WebSocket log messages
    DesignerUI->>Dev: Display logs in xterm.js
```

**Workflow Steps:**

| Step | User Action | Backend Operation | File System Impact |
|------|-------------|-------------------|-------------------|
| **1. Load App** | Open Designer, select base directory | Parse `property.json`, populate cache | None (read-only) |
| **2. Add Node** | Drag extension from store to canvas | Validate compatibility, generate JSON patch | Append node to `predefined_graphs[]` |
| **3. Create Connection** | Draw edge between nodes | Validate message types, generate patch | Append to `connections[]` in graph |
| **4. Configure Properties** | Edit properties in Monaco/AutoForm | Apply merge patch | Update node `property` field in JSON |
| **5. Run App** | Click "Run" button | Spawn `ten_runtime` process | None (runtime reads JSON) |
| **6. Monitor Logs** | View terminal output | Parse logs, stream via WebSocket | None |

**Sources:** [core/src/ten_manager/src/designer/apps/load.rs](), [core/src/ten_manager/src/designer/graphs/nodes/add.rs](), [core/src/ten_manager/src/designer/graphs/connections/add.rs](), [core/src/ten_manager/src/designer/apps/run.rs]()

---

## Integration with TEN Framework

The Designer integrates with multiple TEN Framework subsystems to provide end-to-end application development.

**Title: Designer Integration Points**

```mermaid
graph TB
    DesignerUI["TMAN Designer<br/>localhost:49483"]
    
    subgraph PackageMgmt["Package Management - Page 3.4"]
        TmanInstall["tman install/uninstall"]
        CloudStoreAPI["TEN Cloud Store<br/>Package Registry"]
    end
    
    subgraph ConfigSystem["Configuration System - Page 3.5"]
        PropertyJSONFile["property.json<br/>predefined_graphs[]"]
        ManifestJSONFile["manifest.json<br/>Extension Metadata"]
        SchemaValidationRS["ten_rust/schema<br/>JSON Schema Validation"]
    end
    
    subgraph GraphSystem["Graph System - Page 3.2"]
        GraphFlattenRS["graph/flatten.rs<br/>Subgraph Expansion"]
        GraphValidationRS["graph/mod.rs<br/>Compatibility Checks"]
    end
    
    subgraph ExtensionSystem["Extension System - Page 3.3"]
        AddonLoader["Addon Loader<br/>Dynamic Loading"]
        LangBindings["Python/Go/Node.js<br/>Language Bindings"]
    end
    
    subgraph RuntimeSystem["Runtime System - Page 3.1"]
        TenRuntimeEngine["ten_runtime<br/>Graph Executor"]
        MessagePassingSystem["Message Router<br/>Cmd/Data/Frame"]
    end
    
    DesignerUI --> TmanInstall
    DesignerUI --> PropertyJSONFile
    DesignerUI --> ManifestJSONFile
    DesignerUI --> GraphValidationRS
    
    TmanInstall --> CloudStoreAPI
    PropertyJSONFile --> SchemaValidationRS
    PropertyJSONFile --> GraphFlattenRS
    GraphValidationRS --> GraphFlattenRS
    
    GraphFlattenRS --> TenRuntimeEngine
    TenRuntimeEngine --> AddonLoader
    AddonLoader --> LangBindings
    TenRuntimeEngine --> MessagePassingSystem
```

**Integration Points:**

| TEN Subsystem | Designer Interaction | Cross-Reference |
|--------------|---------------------|-----------------|
| **Package Management** | Extension store UI → `tman install` → `manifest.json` updates | Page 3.4 |
| **Configuration System** | Visual edits → REST API → `property.json` patches → schema validation | Page 3.5 |
| **Graph System** | Node/connection ops → compatibility checks → flattened graph | Page 3.2 |
| **Extension System** | Store browser → addon metadata → install triggers | Page 3.3 |
| **Runtime System** | "Run App" button → spawn `ten_runtime` → WebSocket log stream | Page 3.1 |

**Sources:** [core/src/ten_manager/src/designer/](), [core/src/ten_manager/src/graph/mod.rs](), [core/src/ten_rust/src/graph/flatten.rs]()

---

## Internationalization

The Designer provides UI localization for four languages through `i18next`.

**Supported Locales:**

| Locale | Code | Translation File |
|--------|------|-----------------|
| English (US) | `en-US` | [designer_frontend/public/locales/en-US/common.json]() (407 lines) |
| Simplified Chinese | `zh-CN` | [designer_frontend/public/locales/zh-CN/common.json]() |
| Traditional Chinese | `zh-TW` | [designer_frontend/public/locales/zh-TW/common.json]() |
| Japanese | `ja-JP` | [designer_frontend/public/locales/ja-JP/common.json]() |

**Locale Configuration:**

```typescript
// core/src/ten_manager/designer_frontend/src/types/apps.ts
enum EPreferencesLocale {
  EN_US = "en-US",
  ZH_CN = "zh-CN",
  ZH_TW = "zh-TW",
  JA_JP = "ja-JP"
}
```

**i18next Stack:**

| Package | Version | Purpose |
|---------|---------|---------|
| `i18next` | `^24.2.3` | Core i18n library |
| `i18next-browser-languagedetector` | `^8.2.0` | Auto-detect browser language |
| `i18next-http-backend` | `^3.0.2` | Lazy-load translation JSON files |
| `react-i18next` | `^15.7.4` | React bindings for i18next |

**Sources:** [core/src/ten_manager/designer_frontend/src/types/apps.ts:70-75](), [core/src/ten_manager/designer_frontend/public/locales/en-US/common.json:1-407](), [core/src/ten_manager/designer_frontend/package.json:56-59]()

---

## Summary

TMAN Designer serves as the primary visual development interface for TEN Framework applications, bridging graph-based visual programming with filesystem configuration management.

**Development Lifecycle Support:**

| Phase | Designer Feature | Backend Handler | Output |
|-------|-----------------|-----------------|--------|
| **Project Setup** | Create/load apps | `designer/apps/load.rs` | Populate `graphs_cache` |
| **Graph Composition** | Visual node/edge editing | `designer/graphs/nodes/add.rs` | Patch `property.json` |
| **Configuration** | Monaco + AutoForm editors | `designer/graphs/nodes/update_properties.rs` | Merge property patches |
| **Package Install** | Extension store browser | `tman install` integration | Update `manifest.json` |
| **Testing** | Run app + log viewer | `designer/apps/run.rs` | WebSocket log stream |

**Design Principles:**

1. **Visual-First, File-Backed**: UI edits immediately persist to `property.json` via atomic JSON patching
2. **Type-Safe**: Zod schema validation on frontend, Rust validation on backend before writes
3. **Real-Time**: WebSocket log streaming, instant UI feedback on API operations
4. **Multi-Language**: i18next support for EN/CN/TW/JP locales
5. **Developer-Friendly**: Monaco editor fallback, dev container integration, auto-layout

**Subsection Coverage:**

- **Section 5.1 - Designer Overview**: UI structure, access methods, frontend architecture, technology stack
- **Section 5.2 - Visual Graph Editing**: Graph manipulation workflows, node/connection operations, property editors
- **Section 5.3 - Designer Backend API**: REST endpoints, WebSocket protocols, `property.json` persistence, state management

**Sources:** [README.md:258-276](), [core/src/ten_manager/src/designer/](), [core/src/ten_manager/designer_frontend/](), [core/src/ten_manager/src/graph/mod.rs]()


---

---

## Detailed Content Sections

The following sections provide in-depth coverage of the Designer's subsystems. The content below has been moved to dedicated subsection pages:

- **Section 5.1 - Designer Overview**: Frontend structure, UI components, access methods
- **Section 5.2 - Visual Graph Editing**: Interactive workflows, node/connection management
- **Section 5.3 - Designer Backend API**: REST API reference, WebSocket protocols

---

### Legacy Content (To Be Migrated)

The sections below contain detailed technical content that will be reorganized into the subsection pages. This content is preserved here for reference during migration.

---

## High-Level Architecture (Legacy)

TMAN Designer is a React single-page application that communicates with `ten_manager` backend services. The frontend runs on port `49483` and uses REST APIs for graph operations and WebSocket connections for real-time log streaming.

**Title: TMAN Designer Architecture Components**

```mermaid
graph TB
    subgraph Browser["Browser: localhost:49483"]
        ViteApp["designer_frontend/<br/>Vite App Entry"]
        XYFlow["@xyflow/react<br/>Graph Canvas"]
        MonacoEditor["@monaco-editor/react<br/>Property Editor"]
        XtermTerminal["@xterm/xterm<br/>Log Viewer Terminal"]
        StoreUI["Extension Store<br/>Package Grid"]
    end
    
    subgraph TenManager["ten_manager Rust Backend"]
        DesignerAPI["designer/mod.rs<br/>REST Endpoints"]
        WSLogServer["WebSocket Server<br/>stdout/stderr streaming"]
        GraphsCache["graphs_cache<br/>HashMap<Uuid, GraphInfo>"]
        AppLifecycle["apps/load.rs<br/>apps/create.rs<br/>apps/run.rs"]
        PkgInstall["Package Manager<br/>install/uninstall"]
    end
    
    subgraph FileSystem["File System"]
        PropertyFile["property.json<br/>predefined_graphs[]"]
        ManifestFile["manifest.json<br/>pkg metadata"]
    end
    
    ViteApp --> DesignerAPI
    ViteApp --> WSLogServer
    XYFlow --> DesignerAPI
    MonacoEditor --> DesignerAPI
    XtermTerminal --> WSLogServer
    StoreUI --> DesignerAPI
    
    DesignerAPI --> GraphsCache
    DesignerAPI --> AppLifecycle
    DesignerAPI --> PkgInstall
    AppLifecycle --> PropertyFile
    PkgInstall --> ManifestFile
    GraphsCache --> PropertyFile
```

**Key Components:**

| Component | Path | Purpose |
|-----------|------|---------|
| Frontend Application | [core/src/ten_manager/designer_frontend/]() | React+Vite SPA for visual editing |
| Designer REST API | [core/src/ten_manager/src/designer/]() | Graph CRUD, app management endpoints |
| Graph Cache | [core/src/ten_manager/src/graph/mod.rs]() | In-memory `HashMap<Uuid, GraphInfo>` |
| Property Patcher | [core/src/ten_manager/src/fs/json/patch_property_json_file]() | Atomic `property.json` updates |
| Log Streaming | WebSocket server | Real-time stdout/stderr with metadata |

**Sources:** [.devcontainer/devcontainer.json:23-24](), [core/src/ten_manager/src/designer/graphs/connections/delete.rs:7-29](), [core/src/ten_manager/src/graph/mod.rs:1-17]()

---

## Technology Stack

The Designer frontend uses the following core technologies:

| Category | Technology | Purpose |
|----------|------------|---------|
| **Build System** | `vite@^7.2.2`, `@vitejs/plugin-react-swc` | Fast development server with HMR |
| **UI Framework** | `react@^18.3.1`, `zustand@^5.0.8` | Component rendering and state management |
| **Graph Editor** | `@xyflow/react@^12.9.3`, `dagre@^0.8.5` | Interactive node-edge canvas with auto-layout |
| **Code Editor** | `@monaco-editor/react@^4.7.0`, `monaco-editor@^0.52.2` | IntelliSense-enabled JSON/code editing |
| **Terminal Emulator** | `@xterm/xterm@^5.5.0`, `@xterm/addon-*` | ANSI terminal for log viewing |
| **Form Validation** | `react-hook-form@^7.66.1`, `@autoform/react@^4.0.0`, `zod@^4.1.12` | Schema-driven property forms |
| **Internationalization** | `i18next@^24.2.3`, `react-i18next@^15.7.4` | Multi-language UI (en-US, zh-CN, zh-TW, ja-JP) |
| **UI Components** | `@radix-ui/react-*`, `tailwindcss@^4.1.17` | Accessible design system primitives |
| **API Client** | `@tanstack/react-query@^5.90.10`, `swr@^2.3.6` | Data fetching and caching |
| **RTC Testing** | `agora-rtc-react@2.0.0`, `agora-token@^2.0.5` | In-browser audio/video testing |

**Sources:** [core/src/ten_manager/designer_frontend/package.json:15-84]()

---

## User Interface Structure

The Designer UI consists of a fixed layout with configurable dock panels and modal workflows.

**Title: TMAN Designer UI Layout**

```mermaid
graph TB
    subgraph MainLayout["Main Application Layout"]
        HeaderBar["Header Bar<br/>Menu + Actions"]
        GraphCanvas["Graph Canvas<br/>XYFlow ReactFlow component"]
        DockSystem["Resizable Dock System<br/>dnd-kit based"]
        StatusBar["Status Bar<br/>Workspace context"]
    end
    
    subgraph DockPanels["Dock Panels - User Configurable"]
        PropertyPanel["Property Editor Panel<br/>AutoForm or Monaco"]
        LogPanel["Log Viewer Panel<br/>xterm.js + filtering"]
        TerminalPanel["Terminal Panel<br/>xterm.js + WebSocket"]
        StorePanel["Extension Store Panel<br/>Package grid"]
    end
    
    subgraph Modals["Modal Dialogs"]
        AppsModal["Apps Manager<br/>Create/Load/Run/Unload"]
        AddNodeModal["Add Node Dialog<br/>Extension search"]
        AddConnModal["Add Connection Dialog<br/>Message flow routing"]
        PrefsModal["Preferences Dialog<br/>Locale/Log settings"]
    end
    
    HeaderBar --> GraphCanvas
    GraphCanvas --> DockSystem
    DockSystem --> PropertyPanel
    DockSystem --> LogPanel
    DockSystem --> TerminalPanel
    DockSystem --> StorePanel
    
    HeaderBar -.opens.-> AppsModal
    HeaderBar -.opens.-> AddNodeModal
    HeaderBar -.opens.-> AddConnModal
    HeaderBar -.opens.-> PrefsModal
```

**UI String Resources:** All UI text is localized through `i18next` with JSON files in [core/src/ten_manager/designer_frontend/public/locales/]().

**Sources:** [core/src/ten_manager/designer_frontend/public/locales/en-US/common.json:1-407]()

---

## Key Features

## Core Capabilities

### Application Management

The Designer manages TEN application lifecycle through `ten_manager` backend APIs:

| Operation | API Endpoint | Purpose |
|-----------|-------------|---------|
| **Load App** | `POST /api/apps/load` | Import existing app from filesystem, parse `property.json` |
| **Create App** | `POST /api/apps/create` | Generate new app from template (cpp/golang/python/typescript) |
| **Run App** | `POST /api/apps/run` | Execute app scripts with WebSocket log streaming |
| **Reload App** | `POST /api/apps/reload` | Re-parse `property.json` and refresh `graphs_cache` |
| **Unload App** | `POST /api/apps/unload` | Remove app from active `graphs_cache` |

**Title: Application Load/Run Flow**

```mermaid
sequenceDiagram
    participant Frontend as "Designer Frontend"
    participant LoadAPI as "designer/apps/load.rs<br/>load_app_endpoint"
    participant Parser as "parse_property_from_file"
    participant GraphCache as "graphs_cache<br/>HashMap<Uuid, GraphInfo>"
    participant RunAPI as "designer/apps/run.rs<br/>run_app_endpoint"
    
    Frontend->>LoadAPI: POST /api/apps/load<br/>{base_dir}
    LoadAPI->>Parser: Read property.json
    Parser->>Parser: Validate GraphContent
    Parser->>GraphCache: Insert GraphInfo by UUID
    LoadAPI-->>Frontend: 200 OK {app_uri, graphs[]}
    
    Frontend->>RunAPI: POST /api/apps/run<br/>{script_name}
    RunAPI->>RunAPI: Spawn process
    RunAPI-->>Frontend: WebSocket stream<br/>stdout/stderr
```

**Request/Response Types:**

```typescript
// core/src/ten_manager/designer_frontend/src/types/apps.ts
interface IApp {
  base_dir: string;        // Filesystem path to app
  app_uri: string | null;  // Optional app URI for multi-app graphs
}

interface IRunAppParams {
  base_dir: string;
  script_name: string;           // e.g., "run.sh", "start.py"
  stdout_is_log: boolean;        // Parse stdout as TEN logs
  stderr_is_log: boolean;        // Parse stderr as TEN logs
  run_with_agent: boolean;       // Launch TEN Agent integration
}
```

**Sources:** [core/src/ten_manager/designer_frontend/src/types/apps.ts:19-34](), [core/src/ten_manager/designer_frontend/public/locales/en-US/common.json:6-28]()

---

### Visual Graph Editing

Graph manipulation is performed through `@xyflow/react` canvas with backend synchronization to `property.json`.

**Node Operations:**

| Operation | Frontend Action | Backend API | Backend Handler |
|-----------|-----------------|-------------|-----------------|
| **Add Node** | User selects extension from store | `POST /api/designer/graphs/nodes` | [designer/graphs/nodes/add.rs]() |
| **Delete Node** | User clicks delete on node | `DELETE /api/designer/graphs/nodes` | [designer/graphs/nodes/delete.rs]() |
| **Replace Node** | User swaps extension type | `PUT /api/designer/graphs/nodes/replace` | [designer/graphs/nodes/replace.rs]() |
| **Update Properties** | Monaco editor or AutoForm edit | `PATCH /api/designer/graphs/nodes/properties` | Property patch via JSON merge |

**Connection Operations:**

| Operation | Message Types | Backend Handler |
|-----------|---------------|-----------------|
| **Add Connection** | `cmd`, `data`, `audio_frame`, `video_frame` | [designer/graphs/connections/add.rs]() |
| **Delete Connection** | Remove specific `GraphMessageFlow` | [designer/graphs/connections/delete.rs]() |
| **Update msg_conversion** | Add conversion rules | [designer/graphs/connections/msg_conversion/update.rs]() |

**Title: Graph Edit Synchronization Flow**

```mermaid
sequenceDiagram
    participant Canvas as "XYFlow Canvas<br/>@xyflow/react"
    participant Frontend as "Designer Frontend"
    participant AddNodeAPI as "designer/graphs/nodes/add.rs<br/>add_graph_node_endpoint"
    participant GraphUpdate as "graph/nodes/add.rs<br/>graph_add_extension_node"
    participant Patcher as "fs/json/patch_property_json_file"
    participant PropertyJSON as "property.json"
    
    Canvas->>Frontend: User adds node
    Frontend->>AddNodeAPI: POST /api/designer/graphs/nodes<br/>{graph_id, name, addon, app}
    AddNodeAPI->>GraphUpdate: Validate & add to Graph
    GraphUpdate->>GraphUpdate: Check compatibility
    AddNodeAPI->>Patcher: Generate JSON patch
    Patcher->>PropertyJSON: Atomic write
    AddNodeAPI-->>Frontend: 200 OK {success: true}
    Frontend->>Canvas: Update UI state
```

**Auto-Layout:** The Designer uses `dagre@^0.8.5` for automatic graph layout when the user triggers "Auto Layout" from the menu.

**Sources:** [core/src/ten_manager/designer_frontend/package.json:38,55](), [core/src/ten_manager/src/designer/graphs/nodes/delete.rs:1-80](), [core/src/ten_manager/src/designer/graphs/connections/delete.rs:1-110]()

---

### Extension Store Integration

The Designer provides a searchable interface to TEN Cloud Store packages and locally installed extensions.

**Store Capabilities:**

| Feature | Implementation |
|---------|----------------|
| **Search** | Filter by name, type, tags |
| **Package Types** | System, App, Extension, Protocol, Addon Loader |
| **Installation** | Install to loaded app via `tman install` |
| **Metadata Display** | Dependencies, compatibility, version history |
| **OS/Arch Selection** | Platform-specific package variants |

**Package Type Filtering:**

```typescript
// core/src/ten_manager/designer_frontend/public/locales/en-US/common.json
{
  "packageType": {
    "all": "All",
    "system": "System",          // Core framework packages
    "app": "App",                // Application templates
    "extension": "Extension",    // Runtime extensions (ASR, LLM, TTS, etc.)
    "protocol": "Protocol",      // Communication protocols
    "addonLoader": "Addon Loader" // Language binding loaders
  }
}
```

**Extension Schema:**

Extensions are typed using Zod schemas:

```typescript
// core/src/ten_manager/designer_frontend/src/types/apps.ts
interface IExtensionAddon extends z.infer<typeof TenLocalStorePackageSchema> {
  // Extends base package schema with:
  // - manifest.json fields
  // - Installation status
  // - Compatibility metadata
}
```

**Sources:** [core/src/ten_manager/designer_frontend/src/types/apps.ts:37-38](), [core/src/ten_manager/designer_frontend/public/locales/en-US/common.json:260-304]()

---

### Property Editor

The Designer provides two modes for editing extension properties:

**Title: Property Editor Modes**

```mermaid
graph LR
    PropertyPanel["Property Editor Panel"]
    AutoFormMode["AutoForm Mode<br/>@autoform/react + Zod"]
    MonacoMode["Monaco Editor Mode<br/>Raw JSON"]
    
    PropertyPanel --> AutoFormMode
    PropertyPanel --> MonacoMode
    
    AutoFormMode --> SchemaValidation["Zod Schema Validation<br/>Type-safe forms"]
    MonacoMode --> JSONValidation["JSON Schema Validation<br/>IntelliSense"]
    
    SchemaValidation --> PropertyAPI["PATCH /api/designer/graphs/<br/>nodes/properties"]
    JSONValidation --> PropertyAPI
```

**AutoForm Mode:**
- Automatic form generation from Zod schemas
- Type-safe field validation (string, number, boolean, object, array, enum)
- Nested object and array support
- Dynamic field addition at runtime

**Monaco Editor Mode:**
- Full `monaco-editor` integration with syntax highlighting
- IntelliSense for JSON schema completion
- Real-time validation feedback
- Direct JSON manipulation for complex configurations

**Dynamic Property Types:**

```typescript
// core/src/ten_manager/designer_frontend/public/locales/en-US/common.json
{
  "autoForm": {
    "addDynamicField": "Add Dynamic Field",
    "fieldType": "Field Type",
    "string": "String",
    "number": "Number",
    "object": "Object (JSON)",
    "defaultValue": "Default Value"
  }
}
```

**Sources:** [core/src/ten_manager/designer_frontend/package.json:16-19,69,83](), [core/src/ten_manager/designer_frontend/public/locales/en-US/common.json:385-405]()

---

### Log Viewer

The Log Viewer streams real-time output from running TEN applications via WebSocket connections.

**Streaming Architecture:**

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Frontend Display** | `@xterm/xterm@^5.5.0` | ANSI terminal emulation |
| **WebSocket Client** | Native WebSocket API | Receive log stream |
| **Backend Server** | `ten_manager` WebSocket handler | Stream stdout/stderr from spawned processes |
| **Log Parsing** | Zod schema validation | Extract structured metadata |

**Log Message Types:**

```typescript
// core/src/ten_manager/designer_frontend/src/types/apps.ts
enum EWSMessageType {
  STANDARD_OUTPUT = "stdout",          // Raw stdout
  STANDARD_ERROR = "stderr",           // Raw stderr
  STANDARD_OUTPUT_LOG = "stdout_log",  // Parsed TEN log from stdout
  STANDARD_ERROR_LOG = "stderr_log",   // Parsed TEN log from stderr
  EXIT = "exit",                       // Process termination
  NORMAL_LINE = "normal_line",         // Unparsed line
}
```

**TEN Log Metadata:**

TEN runtime logs include structured metadata that the Designer parses:

```typescript
enum ETenLogLevel {
  VERBOSE = "VERBOSE",
  DEBUG = "DEBUG",
  INFO = "INFO",
  WARN = "WARN",
  ERROR = "ERROR",
  FATAL = "FATAL",
  MANDATORY = "MANDATORY",
}

const LogLineMetadataSchema = z.object({
  graph_id: z.string().optional(),      // Graph UUID
  graph_name: z.string().optional(),    // Graph name from property.json
  extension: z.string().optional(),     // Extension instance name
  log_level: z.nativeEnum(ETenLogLevel).optional(),
});
```

**Filtering:** Users can filter logs by extension name via the UI. The log viewer supports configurable line buffering (default 1000 lines) to prevent memory overflow.

**Sources:** [core/src/ten_manager/designer_frontend/src/types/apps.ts:40-146](), [core/src/ten_manager/designer_frontend/public/locales/en-US/common.json:152-160]()

---

### Terminal Integration

The Designer includes an embedded `xterm.js` terminal for running shell commands within the browser.

**Terminal Technology Stack:**

| Package | Version | Purpose |
|---------|---------|---------|
| `@xterm/xterm` | `^5.5.0` | Core terminal emulator |
| `@xterm/addon-attach` | `^0.11.0` | WebSocket attachment for remote PTY |
| `@xterm/addon-fit` | `^0.10.0` | Auto-resize terminal to fit container |
| `@xterm/addon-unicode11` | `^0.8.0` | Full Unicode 11 character support |
| `@xterm/addon-web-links` | `^0.11.0` | Clickable hyperlinks in terminal output |

**Use Cases:**
- Run `tman install <pkg>` commands
- Execute build scripts (e.g., `task build`)
- Inspect filesystem with `ls`, `cat`, etc.
- Debug applications with shell commands

**Sources:** [core/src/ten_manager/designer_frontend/package.json:42-46]()

---

## Internationalization

The Designer supports four locales via `i18next`:

**Supported Languages:**

```typescript
// core/src/ten_manager/designer_frontend/src/types/apps.ts
enum EPreferencesLocale {
  EN_US = "en-US",  // English (United States)
  ZH_CN = "zh-CN",  // Simplified Chinese
  ZH_TW = "zh-TW",  // Traditional Chinese
  JA_JP = "ja-JP",  // Japanese
}
```

**Locale Files:**

Translation strings are stored in JSON files:

```
core/src/ten_manager/designer_frontend/public/locales/
├── en-US/common.json  (407 lines - source locale)
├── zh-CN/common.json  (Simplified Chinese translations)
├── zh-TW/common.json  (Traditional Chinese translations)
└── ja-JP/common.json  (Japanese translations)
```

**i18next Stack:**

| Package | Purpose |
|---------|---------|
| `i18next@^24.2.3` | Core i18n library |
| `i18next-browser-languagedetector@^8.2.0` | Auto-detect user language |
| `i18next-http-backend@^3.0.2` | Lazy-load translation files |
| `react-i18next@^15.7.4` | React bindings for i18next |

**Sources:** [core/src/ten_manager/designer_frontend/src/types/apps.ts:70-75](), [core/src/ten_manager/designer_frontend/public/locales/en-US/common.json:1-407]()

---

## User Preferences

User preferences are validated using Zod schemas and persisted in browser `localStorage`.

**Preference Schema:**

```typescript
// core/src/ten_manager/designer_frontend/src/types/apps.ts
const PREFERENCES_SCHEMA_LOG = z.object({
  logviewer_line_size: z.number().min(1).default(1000),  // Max log lines
});

const PREFERENCES_SCHEMA_TRULIENCE = z.object({
  trulience: z.object({
    enabled: z.boolean().default(false),
    trulienceAvatarId: z.string().default(""),
    trulienceAvatarToken: z.string().default(""),
    trulienceSdkUrl: z.string().default("https://trulience.com/sdk/trulience.sdk.js"),
    trulienceAnimationUrl: z.string().default("https://trulience.com"),
  }),
});

const PREFERENCES_SCHEMA = z.object({
  locale: z.nativeEnum(EPreferencesLocale).default(EPreferencesLocale.EN_US),
  ...PREFERENCES_SCHEMA_LOG.shape,
  ...PREFERENCES_SCHEMA_TRULIENCE.shape,
});
```

**Preference Categories:**

| Tab | Settings |
|-----|----------|
| **General** | `locale` - UI language selection |
| **Log** | `logviewer_line_size` - Terminal line buffer limit |
| **Trulience** | Avatar integration settings (optional RTC feature) |

**Sources:** [core/src/ten_manager/designer_frontend/src/types/apps.ts:49-81]()

---

## RTC Testing Interface

The Designer includes an optional RTC (Real-Time Communication) testing panel for in-browser agent interaction.

**Purpose:** Test AI agents with real-time audio/video streams directly from the Designer without deploying to an external client.

**RTC Stack:**

| Package | Version | Purpose |
|---------|---------|---------|
| `agora-rtc-react` | `2.0.0` | React bindings for Agora WebRTC SDK |
| `agora-token` | `^2.0.5` | Token generation for Agora authentication |
| `trulience-sdk` | (optional) | Avatar rendering integration |

**Video Source Options:**

```typescript
// core/src/ten_manager/designer_frontend/public/locales/en-US/common.json
{
  "videoSource": {
    "camera": "Camera",               // Use webcam
    "screen": "Screen",               // Screen sharing
    "cameraPlaceholder": "Select a camera"
  }
}
```

**Avatar Integration:**

The Designer optionally integrates with Trulience SDK for animated avatar rendering synchronized to TTS output.

**Sources:** [core/src/ten_manager/designer_frontend/package.json:48-49,82](), [core/src/ten_manager/designer_frontend/public/locales/en-US/common.json:309-322]()

---

## Development Setup

The Designer frontend is developed within a dev container and uses Vite for fast hot-reload.

**Development Container Configuration:**

```json
// .devcontainer/devcontainer.json
{
  "name": "ten_framework",
  "image": "ghcr.io/ten-framework/ten_agent_build:0.7.14",
  "forwardPorts": [3000, 49483, 8080, 49484],
  "portsAttributes": {
    "49483": {
      "label": "TMAN Designer"  // Frontend dev server
    }
  }
}
```

**Build Commands:**

```json
// core/src/ten_manager/designer_frontend/package.json
{
  "scripts": {
    "dev": "vite",                    // Start dev server on :49483
    "build": "tsc -b && vite build",  // TypeScript compile + production build
    "lint": "biome check --write",    // Lint and auto-fix with Biome
    "preview": "vite preview",        // Preview production build
    "test:prepare": "playwright install",
    "test:e2e": "playwright test"     // Run E2E tests
  }
}
```

**Title: Designer Development Workflow**

```mermaid
graph LR
    DevContainer["Dev Container<br/>.devcontainer/devcontainer.json"]
    VSCode["VS Code<br/>Remote Containers"]
    ViteDev["vite dev<br/>localhost:49483"]
    TypeScriptCompiler["tsc -b<br/>Type checking"]
    BiomeLinter["biome check<br/>Linting"]
    PlaywrightTests["playwright test<br/>E2E tests"]
    
    DevContainer --> VSCode
    VSCode --> ViteDev
    ViteDev --> TypeScriptCompiler
    ViteDev --> BiomeLinter
    PlaywrightTests --> ViteDev
```

**Sources:** [.devcontainer/devcontainer.json:1-38](), [core/src/ten_manager/designer_frontend/package.json:6-13]()

---

## Template-Based App Creation

The Designer provides a wizard for creating new applications from templates.

**Supported Template Languages:**

```typescript
// core/src/ten_manager/designer_frontend/src/types/apps.ts
enum ETemplateType {
  APP = "app",  // Application templates
}

enum ETemplateLanguage {
  CPP = "cpp",           // C++ app template
  GOLANG = "golang",     // Go app template
  PYTHON = "python",     // Python app template
  TYPESCRIPT = "typescript",  // TypeScript/Node.js app template
}
```

**Creation Request Schema:**

```typescript
const AppCreateReqSchema = z.object({
  base_dir: z.string().min(1),        // Parent directory for new app
  app_name: z.string().min(1),        // Name of the new application
  template_name: z.string().min(1),   // Template identifier (e.g., "default_app_cpp")
  template_version: z.string().optional(),  // Optional version pin
});

const TemplatePkgsReqSchema = z.object({
  pkg_type: z.nativeEnum(ETemplateType),      // Must be "app"
  language: z.nativeEnum(ETemplateLanguage),  // cpp/golang/python/typescript
});
```

**Title: App Creation Flow**

```mermaid
sequenceDiagram
    participant User
    participant CreateDialog as "Create App Dialog"
    participant TemplatesAPI as "GET /api/templates"
    participant CreateAPI as "POST /api/apps/create"
    participant TmanCLI as "tman CLI<br/>create --template"
    
    User->>CreateDialog: Click "Create App"
    CreateDialog->>TemplatesAPI: Request templates<br/>{pkg_type: "app"}
    TemplatesAPI-->>CreateDialog: Template list with languages
    User->>CreateDialog: Select language + enter app_name
    CreateDialog->>CreateAPI: POST {base_dir, app_name, template}
    CreateAPI->>TmanCLI: Execute tman create
    TmanCLI->>TmanCLI: Generate app from template
    TmanCLI-->>CreateAPI: Success
    CreateAPI-->>CreateDialog: 200 OK
    CreateDialog->>User: Show success notification
```

**Sources:** [core/src/ten_manager/designer_frontend/src/types/apps.ts:83-120]()

---

## Status Bar

The Designer's bottom status bar displays workspace context and system status.

**Status Bar Information:**

| Field | Description |
|-------|-------------|
| **Current Workspace** | Active `base_dir` and selected `graph_name` from `property.json` |
| **Apps Loaded** | Count of applications in `graphs_cache` |
| **Scripts Running** | Count of active background processes spawned by "Run App" |
| **Error Indicators** | Failed operations (e.g., load errors, validation failures) |

**Status Bar Localization:**

```json
// core/src/ten_manager/designer_frontend/public/locales/en-US/common.json
{
  "statusBar": {
    "appsLoadedWithCount": "{{count}} app(s) loaded",
    "scriptsRunningWithCount": "{{count}} script(s) running",
    "workspace": {
      "title": "Currently Working in",
      "baseDir": "Base Dir",          // Filesystem path
      "graphName": "Graph Name"       // Selected graph from property.json
    }
  }
}
```

**Sources:** [core/src/ten_manager/designer_frontend/public/locales/en-US/common.json:324-336]()

---

## Integration with TEN Framework

The Designer bridges the TEN runtime, package management, and configuration systems.

**Title: Designer System Integration**

```mermaid
graph TB
    DesignerFrontend["TMAN Designer Frontend<br/>localhost:49483"]
    
    subgraph TenManager["ten_manager Backend"]
        DesignerAPI["designer/<br/>REST API + WebSocket"]
        GraphCache["graphs_cache<br/>HashMap<Uuid, GraphInfo>"]
        GraphValidation["graph/mod.rs<br/>Validation + Compatibility"]
        PkgAPI["Package Manager API<br/>Install/Uninstall"]
        AppRunner["apps/run.rs<br/>Process Spawner"]
    end
    
    subgraph TenRuntime["ten_runtime"]
        RuntimeEngine["Runtime Engine<br/>Graph Execution"]
        ExtensionLoader["Extension Loader<br/>Language Bindings"]
    end
    
    subgraph Storage["File System"]
        PropertyJSON["property.json<br/>predefined_graphs[]"]
        ManifestJSON["manifest.json<br/>Extension Metadata"]
        TenCloudStore["TEN Cloud Store<br/>Extension Registry"]
    end
    
    DesignerFrontend --> DesignerAPI
    DesignerAPI --> GraphCache
    DesignerAPI --> GraphValidation
    DesignerAPI --> PkgAPI
    DesignerAPI --> AppRunner
    
    GraphCache --> PropertyJSON
    GraphValidation --> PropertyJSON
    PkgAPI --> ManifestJSON
    PkgAPI --> TenCloudStore
    
    AppRunner --> RuntimeEngine
    RuntimeEngine --> ExtensionLoader
    ExtensionLoader --> PropertyJSON
```

**API Categories:**

| Category | Operations | Backend Module |
|----------|-----------|----------------|
| **Graph Operations** | Add/delete nodes and connections, update properties | [designer/graphs/]() |
| **App Lifecycle** | Load, create, run, reload, unload applications | [designer/apps/]() |
| **Package Management** | Install/uninstall extensions, query TEN Cloud Store | Package Manager |
| **Log Streaming** | WebSocket-based stdout/stderr with TEN log metadata | WebSocket Server |
| **Template Management** | List and instantiate application templates | [designer/templates/]() |

**Sources:** [core/src/ten_manager/src/designer/graphs/connections/delete.rs:7-29](), [core/src/ten_manager/src/graph/mod.rs:1-17]()

---

## Summary

TMAN Designer provides a comprehensive visual development environment for TEN Framework applications, combining:

1. **Graph-based Visual Programming**: Drag-and-drop extension composition with `@xyflow/react`
2. **Property Management**: Schema-driven forms and Monaco editor for configuration
3. **Extension Marketplace**: Integrated TEN Cloud Store browsing and installation
4. **Real-time Monitoring**: WebSocket log streaming with xterm.js terminal emulation
5. **Multi-language Support**: i18next-based internationalization (EN, CN, TW, JP)
6. **Developer Experience**: Hot-reload, type-safe APIs, and dev container integration

The Designer bridges the gap between visual design and code generation, enabling rapid prototyping and configuration of complex AI agent pipelines without requiring deep knowledge of `property.json` schemas or REST API specifications.

---

