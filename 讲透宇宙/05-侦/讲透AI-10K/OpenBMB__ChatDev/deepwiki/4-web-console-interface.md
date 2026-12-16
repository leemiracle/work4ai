<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 4 Web Console Interface · fetched 2026-11-19 -->

# Web Console Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/SettingsModal.vue](frontend/src/components/SettingsModal.vue)
- [frontend/src/components/StartNode.vue](frontend/src/components/StartNode.vue)
- [frontend/src/components/WorkflowEdge.vue](frontend/src/components/WorkflowEdge.vue)
- [frontend/src/components/WorkflowNode.vue](frontend/src/components/WorkflowNode.vue)
- [frontend/src/pages/LaunchView.vue](frontend/src/pages/LaunchView.vue)
- [frontend/src/pages/WorkflowView.vue](frontend/src/pages/WorkflowView.vue)
- [frontend/src/utils/configStore.js](frontend/src/utils/configStore.js)
- [frontend/src/utils/helpContent.js](frontend/src/utils/helpContent.js)

</details>



The Web Console Interface is ChatDev 2.0's browser-based graphical user interface for visual workflow design, execution, and monitoring. It provides a zero-code experience for building and running multi-agent systems without writing Python code.

This document covers the overall architecture and access patterns for the Web Console. For detailed documentation on specific interfaces, see:
- [Tutorial Interface](#4.1) — TutorialView and public tutorial-en/zh markdown guided onboarding, HomeView landing page
- [Workflow Canvas](#4.2) — WorkflowView graph editor, WorkflowNode/StartNode/WorkflowEdge components, YAML<->graph sync, WorkflowList/Workbench, settings and configStore
- [Launch and Monitoring](#4.3) — LaunchView execution, WebSocket log streaming, artifacts, attachments, sprite animations, human-in-the-loop feedback, log download
- [Batch Run View](#4.4) — Running many tasks from a file via the Batch Run page, parallelism and log level options
- [Internationalization](#4.5) — i18n setup, en.json/zh.json locale catalogs, language switching in settings and bilingual docs/tutorials

For programmatic workflow execution without the Web Console, see [Python SDK](#5).

## System Overview

The Web Console is a Vue 3 single-page application (SPA) built with Vite, serving as the primary visual interface for ChatDev 2.0. It communicates with the FastAPI backend via HTTP REST API to execute workflows, stream logs, and retrieve results.

**Architecture Location:**

```mermaid
graph TB
    User["User<br/>(Browser)"]

    subgraph "Web Console (Port 5173)"
        ViteDevServer["Vite Dev Server"]
        VueApp["Vue 3 Application<br/>frontend/"]
        TutorialView["TutorialView<br/>(Tutorial Interface)"]
        WorkflowView["WorkflowView<br/>(Workflow Canvas)"]
        LaunchView["LaunchView<br/>(Launch and Monitoring)"]
        BatchRunView["BatchRunView<br/>(Batch Run View)"]
    end

    subgraph "Backend (Port 6400)"
        FastAPI["FastAPI Server<br/>server_main.py"]
        WorkflowEngine["Workflow Engine<br/>workflow/"]
        Runtime["Runtime Layer<br/>runtime/"]
    end

    User -->|"http://localhost:5173"| ViteDevServer
    ViteDevServer --> VueApp
    VueApp --> TutorialView
    VueApp --> WorkflowView
    VueApp --> LaunchView
    VueApp --> BatchRunView

    TutorialView -->|"HTTP GET/POST<br/>http://localhost:6400"| FastAPI
    WorkflowView -->|"HTTP GET/POST"| FastAPI
    LaunchView -->|"HTTP POST<br/>WebSocket"| FastAPI
    BatchRunView -->|"HTTP POST"| FastAPI

    FastAPI --> WorkflowEngine
    WorkflowEngine --> Runtime
```
**Diagram: Web Console System Position**

Sources: [README.md:131-136](), [README-zh.md:128-134]()

## Technology Stack

The Web Console is built on modern frontend technologies optimized for developer experience and production performance.

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Framework** | Vue 3 | Reactive UI framework with Composition API |
| **Build Tool** | Vite | Fast development server with HMR (Hot Module Replacement) |
| **Package Manager** | npm | JavaScript dependency management |
| **Development Server** | Vite Dev Server | Serves on port 5173 with live reload |
| **API Communication** | Fetch API / Axios | HTTP requests to backend on port 6400 |
| **Routing** | Vue Router | Client-side routing for Tutorial/Workflow/Launch/Batch tabs |
| **Graph Editor** | VueFlow | Interactive node-based graph visualization and editing |
| **State Management** | `configStore` | Reactive store for user settings and preferences |

Sources: [README.md:104-121](), [frontend/src/utils/configStore.js:1-21](), [frontend/src/pages/WorkflowView.vue:35-47]()

## Component Architecture

The frontend is organized into primary interface components, each serving a distinct purpose in the workflow lifecycle.

**Frontend Component Structure:**

```mermaid
graph TB
    subgraph "frontend/"
        App["App.vue<br/>(Root Component)"]
        Router["Vue Router<br/>(Tab Navigation)"]
        
        subgraph "Main Interfaces"
            TutorialView["TutorialView<br/>(Onboarding & Docs)"]
            WorkflowView["WorkflowView<br/>(Visual Designer)"]
            LaunchView["LaunchView<br/>(Execution & Monitoring)"]
            BatchRunView["BatchRunView<br/>(Batch Execution)"]
        end
        
        subgraph "Shared Components"
            WorkflowNode["WorkflowNode<br/>(Graph Node)"]
            StartNode["StartNode<br/>(Graph Start Node)"]
            WorkflowEdge["WorkflowEdge<br/>(Graph Edge)"]
            SettingsModal["SettingsModal<br/>(User Preferences)"]
            RichTooltip["RichTooltip<br/>(Contextual Help)"]
        end
    end
    
    App --> Router
    Router --> TutorialView
    Router --> WorkflowView
    Router --> LaunchView
    Router --> BatchRunView
    
    WorkflowView --> WorkflowNode
    WorkflowView --> StartNode
    WorkflowView --> WorkflowEdge
    WorkflowView --> SettingsModal
    LaunchView --> SettingsModal
    
    WorkflowNode --> RichTooltip
    StartNode --> RichTooltip
    WorkflowEdge --> RichTooltip
```
**Diagram: Frontend Component Hierarchy**

Sources: [README.md:150-159](), [README-zh.md:148-157](), [frontend/src/pages/WorkflowView.vue:48-75](), [frontend/src/components/WorkflowNode.vue:1-163](), [frontend/src/components/StartNode.vue:1-35](), [frontend/src/components/WorkflowEdge.vue:1-100](), [frontend/src/components/SettingsModal.vue:1-47]()

## Communication Model

The Web Console communicates with the FastAPI backend through a REST API and WebSocket for real-time updates. All API calls are prefixed with the `VITE_API_BASE_URL` environment variable.

**Request Flow:**

```mermaid
sequenceDiagram
    participant Browser as "Browser<br/>(localhost:5173)"
    participant Vite as "Vite Dev Server"
    participant Vue as "Vue Components"
    participant API as "FastAPI Backend<br/>(localhost:6400)"
    participant Engine as "Workflow Engine"
    
    Browser->>Vite: "GET /"
    Vite->>Vue: "Serve App.vue"
    Vue->>Browser: "Render UI (Tutorial/Workflow/Launch)"
    
    Note over Vue,API: User Interaction - Launch Workflow
    
    Vue->>API: "POST /execute_workflow<br/>{yaml_file, task_prompt, attachments}"
    API->>Engine: "Initialize workflow instance"
    Engine->>Engine: "Process nodes sequentially"
    Engine-->>API: "Node completion events"
    API-->>Vue: "JSON response {status, logs, results}"
    Vue->>Browser: "Display results & artifacts"
    
    Note over Vue,API: Real-time Log Streaming
    Vue->>API: "WebSocket /ws/logs"
    API-->>Vue: "Stream: {node_id, message, timestamp}"
```
**Diagram: HTTP and WebSocket Communication Pattern**

**Key API Endpoints (Referenced by Frontend):**

| Endpoint | Method | Purpose | Consumed By |
|----------|--------|---------|-------------|
| `/execute_workflow` | POST | Execute a workflow with parameters | LaunchView |
| `/workflows` | GET | List available YAML workflow files | WorkflowView, LaunchView |
| `/workflow/{name}` | GET | Retrieve specific workflow definition | WorkflowView |
| `/upload` | POST | Upload attachments (CSV, PDFs, etc.) | LaunchView |
| `/artifacts/{id}` | GET | Download generated artifacts | LaunchView |
| `/ws/logs` | WebSocket | Stream real-time execution logs | LaunchView |
| `/batch/run` | POST | Execute multiple workflows from a file | BatchRunView |

Sources: [README.md:131-136](), [server_main.py]() (inferred from architecture), [frontend/src/pages/LaunchView.vue:1-137]()

## Access and Configuration

### Starting the Web Console

**Prerequisites:**
- Backend must be running on port 6400
- Node.js 18+ and npm installed
- Frontend dependencies installed via `npm install`

**Launch Command:**
```bash
cd frontend
VITE_API_BASE_URL=http://localhost:6400 npm run dev
```

The Vite development server starts on port 5173 by default. Access the Web Console at:
```
http://localhost:5173
```

Sources: [README.md:131-136](), [README-zh.md:128-134]()

### Environment Configuration

The Web Console uses environment variables for backend communication:

| Variable | Purpose | Example |
|----------|---------|---------|
| `VITE_API_BASE_URL` | Backend API endpoint | `http://localhost:6400` |

This variable is set at build/dev time and embedded into the Vite build. For production deployments, set it to the production backend URL.

Sources: [README.md:131-136]()

### User Settings

User-specific settings, such as language preferences and UI behaviors, are managed via the `configStore` and persisted in `localStorage`. These settings can be accessed and modified through the `SettingsModal` component.

```mermaid
graph TD
    User["User Interaction"] --> SettingsModal["SettingsModal.vue"]
    SettingsModal --> configStore["configStore.js"]
    configStore -- "Persists to" --> LocalStorage["Browser localStorage"]
    configStore -- "Updates" --> VueI18n["Vue i18n<br/>(locale.value)"]
    configStore -- "Influences UI" --> WorkflowView["WorkflowView.vue"]
    configStore -- "Influences UI" --> LaunchView["LaunchView.vue"]
    configStore -- "Influences UI" --> RichTooltip["RichTooltip.vue"]
```
**Diagram: User Settings Flow**

Sources: [frontend/src/components/SettingsModal.vue:1-47](), [frontend/src/utils/configStore.js:1-21](), [frontend/src/components/WorkflowNode.vue:45](), [frontend/src/components/StartNode.vue:19](), [frontend/src/components/WorkflowEdge.vue:7]()

## User Interface Tabs

The Web Console presents multiple primary tabs, each corresponding to a phase or aspect of the workflow lifecycle:

### Tutorial Interface

Provides integrated documentation, getting-started guides, and contextual help for new users. Includes step-by-step walkthroughs of workflow creation and execution patterns.

**Features:**
- Interactive tutorials
- Embedded documentation
- Feature demonstrations
- Quick-start guides

For details, see [Tutorial Interface](#4.1).

Sources: [README.md:150-153](), [README-zh.md:148-151]()

### Workflow Canvas

Visual canvas for designing multi-agent workflows through drag-and-drop interaction. Users configure agent nodes, define context flows, and set up data passing between agents. The canvas uses `VueFlow` to render `WorkflowNode`, `StartNode`, and `WorkflowEdge` components.

**Features:**
- Node-based workflow designer
- Drag-and-drop interface
- Parameter configuration forms
- Context flow definition
- YAML export/import

For details, see [Workflow Canvas](#4.2).

Sources: [README.md:154-157](), [README-zh.md:152-155](), [frontend/src/pages/WorkflowView.vue:35-78](), [frontend/src/components/WorkflowNode.vue:1-163](), [frontend/src/components/StartNode.vue:1-35](), [frontend/src/components/WorkflowEdge.vue:1-100]()

### Launch and Monitoring

Execution interface for running workflows with custom prompts and attachments. Provides real-time monitoring, log streaming via WebSockets, artifact inspection, and human-in-the-loop feedback. Sprite animations on `WorkflowNode` components indicate active nodes during execution.

**Features:**
- Workflow selection from `yaml_instance/`
- File upload for attachments
- Task prompt input
- Real-time log viewer
- Artifact download
- Human feedback integration
- Sprite animations for active nodes

For details, see [Launch and Monitoring](#4.3).

Sources: [README.md:158-159](), [README-zh.md:156-157](), [frontend/src/pages/LaunchView.vue:1-137](), [frontend/src/components/WorkflowNode.vue:33-84]()

### Batch Run View

Allows users to execute multiple tasks defined in a file in parallel. This page provides options for controlling parallelism and log verbosity for batch operations.

**Features:**
- Upload a file containing multiple tasks
- Configure parallelism for concurrent runs
- Set log level for output verbosity
- Monitor batch execution progress

For details, see [Batch Run View](#4.4).

Sources: [server/services/batch_run_service.py](), [server/routes/batch.py]() (inferred from page title)

### Internationalization

The Web Console supports multiple languages, primarily English (`en`) and Simplified Chinese (`zh`). The `vue-i18n` library is used for managing translations, with locale catalogs stored in `en.json` and `zh.json`. Users can switch languages via the `SettingsModal`.

**Features:**
- Language switching in settings
- Bilingual documentation and tutorials
- Dynamic translation of UI elements

For details, see [Internationalization](#4.5).

Sources: [frontend/src/components/SettingsModal.vue:32-36](), [frontend/src/utils/configStore.js:9]() (inferred from page title)

## Development vs. Production

### Development Mode

In development, the Vite dev server provides:
- Hot Module Replacement (HMR) for instant updates
- Source maps for debugging
- Fast rebuild on file changes
- Development-friendly error messages

```bash
npm run dev
# Vite dev server starts on http://localhost:5173
# Proxies API requests to http://localhost:6400
```

### Production Build

For production deployment:
```bash
npm run build
# Outputs optimized static files to frontend/dist/
```

The built files can be served by any static file server (nginx, Apache, CDN) or integrated into the FastAPI backend as static routes.

Sources: [README.md:117-121](), inferred from Vite architecture

## Architecture Characteristics

The Web Console follows these design principles:

**Zero-Code Interface:**
- No Python or programming knowledge required
- Visual workflow composition
- Form-based configuration
- Template-based starting points

**Real-Time Feedback:**
- Live log streaming during execution
- Progress indicators for long-running workflows
- Immediate validation errors
- Artifact preview

**Human-in-the-Loop:**
- Pause points for review
- Feedback injection
- Manual approval gates
- Result refinement

**Template-Driven:**
- Pre-built workflows in `yaml_instance/`
- Domain-specific templates (data viz, 3D, research)
- Example configurations
- Best-practice patterns

Sources: [README.md:1-23](), [README-zh.md:1-24]()

## Relationship to Python SDK

The Web Console and Python SDK are two independent access methods to the same underlying workflow engine:

```mermaid
graph LR
    subgraph "Access Methods"
        WebConsole["Web Console<br/>(Browser UI)<br/>Port 5173"]
        PythonSDK["Python SDK<br/>(runtime.sdk)<br/>Direct Import"]
    end
    
    subgraph "Backend Layer"
        FastAPI["FastAPI Server<br/>server_main.py<br/>Port 6400"]
        WorkflowEngine["Workflow Engine<br/>workflow/"]
    end
    
    WebConsole -->|"HTTP POST / WebSocket"| FastAPI
    PythonSDK -->|"Direct Function Call"| WorkflowEngine
    FastAPI --> WorkflowEngine
    
    Note1["Web Console:<br/>- Interactive design<br/>- Real-time monitoring<br/>- Human feedback<br/>- Visual debugging"]
    Note2["Python SDK:<br/>- Automation<br/>- Batch processing<br/>- CI/CD integration<br/>- Programmatic control"]
    
    WebConsole -.-> Note1
    PythonSDK -.-> Note2
```
**Diagram: Dual Access Patterns**

**Use Cases:**

| Scenario | Recommended Interface |
|----------|----------------------|
| Initial workflow design | Web Console |
| Interactive debugging | Web Console |
| One-off exploratory tasks | Web Console |
| Production automation | Python SDK |
| Batch processing | Python SDK |
| CI/CD pipelines | Python SDK |
| Scheduled tasks | Python SDK |

Sources: [README.md:146-177](), Diagram 3 from system architecture

## Future Enhancements

Planned improvements to the Web Console include:

- **Collaborative Editing:** Multi-user workflow design
- **Version Control Integration:** Git-based workflow versioning
- **Template Marketplace:** Community-contributed workflow templates
- **Advanced Visualizations:** Execution graphs, performance metrics
- **Offline Support:** Progressive Web App (PWA) capabilities

Sources: Inferred from architecture patterns and common Vite/Vue 3 capabilities

---

