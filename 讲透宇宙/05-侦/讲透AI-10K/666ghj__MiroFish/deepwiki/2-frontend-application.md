<!-- source: DeepWiki mcp.deepwiki.com · repo 666ghj/MiroFish · page 2 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/index.html](frontend/index.html)
- [frontend/package.json](frontend/package.json)
- [frontend/public/icon.png](frontend/public/icon.png)
- [frontend/src/App.vue](frontend/src/App.vue)
- [frontend/src/assets/logo/MiroFish_logo_left.jpeg](frontend/src/assets/logo/MiroFish_logo_left.jpeg)
- [frontend/src/i18n/index.js](frontend/src/i18n/index.js)
- [frontend/src/main.js](frontend/src/main.js)
- [frontend/vite.config.js](frontend/vite.config.js)

</details>



The MiroFish frontend is a Single Page Application (SPA) built with **Vue.js 3** and **Vite**. It serves as the primary interface for managing the end-to-end simulation lifecycle, from document ingestion to interactive report analysis. The application follows a structured five-step workflow, guiding users through graph construction, environment setup, execution, and final interaction.

## Core Technology Stack

The frontend is decoupled from the backend and communicates via a RESTful API layer.

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Framework** | `Vue.js 3` | Component-based UI architecture [[frontend/package.json:14-14]]() |
| **Routing** | `Vue Router 4` | SPA navigation and view management [[frontend/src/main.js:8-8]]() |
| **Build Tool** | `Vite` | Development server and bundling [[frontend/vite.config.js:6-25]]() |
| **HTTP Client** | `Axios` | Backend API communication [[frontend/package.json:12-12]]() |
| **Visualization** | `D3.js` | Knowledge graph rendering [[frontend/package.json:13-13]]() |
| **Internationalization** | `vue-i18n` | Multi-language support [[frontend/package.json:15-15]]() |

Sources: [[frontend/package.json:11-17]](), [[frontend/vite.config.js:1-26]](), [[frontend/src/main.js:1-11]]()

## Routing & View Hierarchy

The application uses `vue-router` to manage the transition between simulation stages. Each route corresponds to a major phase of the MiroFish workflow. The global state is managed within individual views or passed via route parameters like `projectId` and `simulationId`. The main application entry point is `frontend/src/main.js` which mounts the root `App.vue` component, responsible for rendering the `router-view` [[frontend/src/App.vue:2-2]]().

### Navigation Map
The following diagram maps the logical application flow to the specific Vue components and route definitions.

**Application Flow to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Start Project"]
        Build["Build Knowledge Graph"]
        Setup["Configure Agents"]
        Run["Run Simulation"]
        Analyze["Analyze Results"]
        Chat["Interact with World"]
    end

    subgraph "Code Entity Space (Vue Router)"
        Home["Home.vue (/)"]
        Process["MainView.vue (/process/:projectId)"]
        Simulation["SimulationView.vue (/simulation/:simulationId)"]
        SimulationRun["SimulationRunView.vue (/simulation/:simulationId/start)"]
        Report["ReportView.vue (/report/:reportId)"]
        Interaction["InteractionView.vue (/interaction/:reportId)"]
    end

    Start --> Home
    Build --> Process
    Setup --> Simulation
    Run --> SimulationRun
    Analyze --> Report
    Chat --> Interaction

    Home -.->|push| Process
    Process -.->|simulationId| Simulation
    Simulation -.->|start| SimulationRun
    SimulationRun -.->|reportId| Report
    Report -.-> Interaction
```
Sources: [[frontend/src/router/index.js:9-45]](), [[frontend/src/main.js:8-8]](), [[frontend/src/App.vue:1-3]]()

## Five-Step Workflow UI

The UI is organized around a linear progression model, ensuring that complex backend operations are presented clearly.

### 1. Project Initialization
The landing page handles the ingestion of "Reality Seeds" (PDF, MD, TXT files) and the initial simulation requirement. It initiates the project workflow by preparing data for the graph construction phase.
*   For details, see [Home & Project Initialization](#2.1)
*   **Key Components:** `Home.vue` [[frontend/src/router/index.js:10-14]]()

### 2. Graph Construction
This phase visualizes the transformation of unstructured text into a structured knowledge graph. It features a split-view layout with a real-time graph panel and task progress monitor.
*   For details, see [Graph Construction UI (Step 1)](#2.2)
*   **Key Components:** `MainView.vue` [[frontend/src/router/index.js:15-20]]()

### 3. Environment Setup
Users configure simulation parameters and monitor the generation of agent personas. The UI manages the transition from entity extraction to profile generation via `prepareSimulation` [[frontend/src/api/simulation.js:15-17]]().
*   For details, see [Environment Setup UI (Step 2)](#2.3)
*   **Key Components:** `SimulationView.vue` [[frontend/src/router/index.js:21-26]]()

### 4. Simulation Execution
A dual-timeline interface displays live actions from Twitter and Reddit agents. The UI performs high-frequency polling via `getRunStatusDetail` [[frontend/src/api/simulation.js:109-111]]() to render agent activities.
*   For details, see [Simulation Execution UI (Step 3)](#2.4)
*   **Key Components:** `SimulationRunView.vue` [[frontend/src/router/index.js:27-32]]()

### 5. Report & Interaction
The final stage provides an interactive workbench. Users can read generated analysis or chat with the "Report Agent" to query simulation memory using `chatWithReport` [[frontend/src/api/report.js:49-51]]().
*   For details, see [Report & Interaction UI (Steps 4 & 5)](#2.5)
*   **Key Components:** `ReportView.vue` [[frontend/src/router/index.js:33-38]](), `InteractionView.vue` [[frontend/src/router/index.js:39-44]]()

Sources: [[frontend/src/router/index.js:9-45]]()

## Shared Infrastructure

### API Client Layer
All backend communication is centralized in `src/api/`.
*   **Simulation Management:** `simulation.js` handles creation, preparation, and execution [[frontend/src/api/simulation.js:1-189]]().
*   **Reporting & Logs:** `report.js` manages report generation and incremental log fetching [[frontend/src/api/report.js:1-52]]().
*   **Proxy Configuration:** The Vite dev server proxies `/api` requests to the Flask backend at `http://localhost:5001` [[frontend/vite.config.js:17-23]]().
*   For details, see [Frontend API Client Layer](#2.6)

The following diagram bridges user-facing workflow operations to specific API module functions in the codebase.

**Workflow Operations to API Client Functions**
```mermaid
graph TD
    subgraph "Natural Language Space"
        OpCreate["Create Simulation Job"]
        OpPrepare["Prepare Agent Environment"]
        OpRun["Execute Simulation Run"]
        OpReport["Generate Analytics Report"]
    end

    subgraph "Code Entity Space (frontend/src/api/)"
        ApiSimCreate["createSimulation()"]
        ApiSimPrep["prepareSimulation()"]
        ApiSimStart["startSimulation()"]
        ApiRepGen["generateReport()"]
    end

    OpCreate --> ApiSimCreate
    OpPrepare --> ApiSimPrep
    OpRun --> ApiSimStart
    OpReport --> ApiRepGen

    style ApiSimCreate fill:#f9f,stroke:#333,stroke-width:2px
    style ApiSimPrep fill:#f9f,stroke:#333,stroke-width:2px
    style ApiSimStart fill:#f9f,stroke:#333,stroke-width:2px
    style ApiRepGen fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [[frontend/src/api/simulation.js:7-17]](), [[frontend/src/api/simulation.js:85-87]](), [[frontend/src/api/report.js:7-9]]()

### Internationalization (i18n)
The frontend supports multiple languages using `vue-i18n` [[frontend/package.json:15-15]](). Language files are loaded dynamically from the `locales` directory, and the default locale is set based on `localStorage` or defaults to Chinese (`zh`) [[frontend/src/i18n/index.js:17-22]]().
*   For details, see [Frontend API Client Layer](#2.6)

**i18n Module Structure**
```mermaid
graph TD
    A[frontend/src/main.js] --> B{createI18n}
    B --> C[frontend/src/i18n/index.js]
    C --> D[locales/languages.json]
    C --> E[locales/*.json]
    D -- "Defines available locales" --> C
    E -- "Contains translation messages" --> C
    C -- "Exports i18n instance" --> A
    A -- "Uses i18n instance" --> F[App.vue and other components]
```
Sources: [[frontend/src/i18n/index.js:1-27]](), [[frontend/src/main.js:9-9]](), [[frontend/package.json:15-15]]()

### State Management & Lifecycle
The application manages complex lifecycles like polling for simulation status or logs using component-level state.
*   **Polling:** Components use timers for real-time updates, such as `getRunStatusDetail` [[frontend/src/api/simulation.js:109-111]]() and `getAgentLog` [[frontend/src/api/report.js:24-26]]().
*   **Incremental Updates:** Logs are fetched incrementally using `fromLine` parameters to minimize payload size [[frontend/src/api/report.js:24-35]]().
*   **Environment Management:** The UI provides controls for starting [[frontend/src/api/simulation.js:85-87]](), stopping [[frontend/src/api/simulation.js:93-95]](), and closing simulation environments [[frontend/src/api/simulation.js:161-163]]().

Sources: [[frontend/src/api/simulation.js:1-189]](), [[frontend/src/api/report.js:1-52]]()

---

