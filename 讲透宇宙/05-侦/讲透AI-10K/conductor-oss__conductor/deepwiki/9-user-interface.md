<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 9 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose-ui-e2e.yaml](docker/docker-compose-ui-e2e.yaml)
- [scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/config/AbstractSchedulerAutoConfigurationSmokeTest.java](scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/config/AbstractSchedulerAutoConfigurationSmokeTest.java)
- [scheduler/postgres-persistence/src/main/java/org/conductoross/conductor/scheduler/postgres/config/PostgresSchedulerConfiguration.java](scheduler/postgres-persistence/src/main/java/org/conductoross/conductor/scheduler/postgres/config/PostgresSchedulerConfiguration.java)
- [ui-next/.gitignore](ui-next/.gitignore)
- [ui-next/.husky/pre-commit](ui-next/.husky/pre-commit)
- [ui-next/.npmrc](ui-next/.npmrc)
- [ui-next/README.md](ui-next/README.md)
- [ui-next/package.json](ui-next/package.json)
- [ui-next/pnpm-lock.yaml](ui-next/pnpm-lock.yaml)
- [ui-next/pnpm-workspace.yaml](ui-next/pnpm-workspace.yaml)
- [ui-next/vite.config.ts](ui-next/vite.config.ts)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/src/components/formik/FormikVersionDropdown.jsx](ui/src/components/formik/FormikVersionDropdown.jsx)
- [ui/src/pages/definition/SaveTaskDialog.jsx](ui/src/pages/definition/SaveTaskDialog.jsx)
- [ui/src/pages/definition/SaveWorkflowDialog.jsx](ui/src/pages/definition/SaveWorkflowDialog.jsx)
- [ui/src/pages/definition/WorkflowDefinition.jsx](ui/src/pages/definition/WorkflowDefinition.jsx)
- [ui/src/pages/execution/TaskDetails.jsx](ui/src/pages/execution/TaskDetails.jsx)
- [ui/yarn.lock](ui/yarn.lock)

</details>



## Purpose and Scope

The User Interface provides a web-based graphical interface for managing workflow and task definitions, monitoring workflow executions, and visualizing workflow structures in the Conductor system. This document describes the architecture, components, and integration patterns of the React-based ecosystem, which includes the classic UI and the next-generation `ui-next`.

For information about the REST API endpoints that the UI communicates with, see [REST API](#8.1). For details on workflow definition schemas and validation, see [Workflow and Task Definitions](#3.2). For comprehensive coverage of the UI's build system and deployment, see [UI Architecture and Build System](#9.1).

## Technology Stack

The UI ecosystem consists of two primary applications:

| Technology | Classic UI (`ui`) | UI-Next (`ui-next`) | Purpose |
|------------|-------------------|---------------------|---------|
| **Language** | JavaScript | TypeScript | Core logic |
| **Framework** | React 18.3.1 | React 18.3.1 | UI Library |
| **Styling** | Material-UI v4 | MUI v7 (@mui/material) | Design System |
| **State** | React Query v3 | React Query v3 + XState + Jotai | State Management |
| **Editor** | Monaco 0.44.0 | Monaco 0.55.1 | JSON/Code Editing |
| **Bundler** | Webpack (CRA) | Vite | Build Tooling |
| **Package Mgr** | Yarn 1.22.22 | pnpm 10.34.1 | Dependency Mgmt |

**Sources:** [ui/package.json:1-101](), [ui-next/package.json:1-201]()

## Application Architecture

```mermaid
graph TB
    subgraph "Client Space (Browser)"
        subgraph "Classic UI (ui/)"
            C_Router["react-router-dom v5"]
            C_Pages["WorkflowDefinition<br/>TaskDetails"]
            C_Viz["orkes-workflow-visualizer"]
        end

        subgraph "UI-Next (ui-next/)"
            N_Router["react-router v7"]
            N_Pages["ScheduleDefinitions<br/>WorkflowDefinition"]
            N_State["XState Machines<br/>Jotai Atoms"]
            N_Viz["reaflow / react-vis-timeline"]
        end
    end

    subgraph "Code Entity Space (Backend)"
        API["REST API<br/>MetadataResource<br/>WorkflowResource"]
        Auth["window.authConfig<br/>(public/context.js)"]
    end

    C_Pages -- "GET /api/metadata" --> API
    N_Pages -- "GET /api/workflow" --> API
    N_Pages -- "Config" --> Auth

    style C_Pages stroke-dasharray: 5 5
    style N_Pages stroke-dasharray: 5 5
```

**Sources:** [ui/package.json:28-44](), [ui-next/package.json:78-128](), [ui-next/README.md:36-44]()

## Component Hierarchy and Routing

The ecosystem uses different routing strategies. The classic UI uses `react-router-dom` v5 [ui/package.json:37](), while `ui-next` utilizes `react-router` v7 [ui-next/package.json:72]().

| Feature | Classic Route | UI-Next Route |
|--------------|-----------|---------|
| Workflow Search | `/workflowDef` | `/definitions/workflow` |
| Workflow Edit | `/workflowDef/:name/:version` | `/definitions/workflow/:name/:version` |
| Execution Detail | `/execution/:id` | `/executions/:id` |
| Schedulers | N/A | `/schedulers` |

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:105-114](), [ui-next/README.md:1-200]()

## Workflow Definition Editor

The `WorkflowDefinition` component provides a dual-pane interface for editing workflow definitions with simultaneous JSON editing and visual preview. For details, see [Workflow Definition Editor](#9.2).

### Editor Layout and State Management

```mermaid
graph TB
    subgraph "WorkflowDefinition.jsx"
        Editor["Monaco Editor<br/>(@monaco-editor/react)"]
        Viz["WorkflowVisualizerJson<br/>(orkes-workflow-visualizer)"]
        
        subgraph "Internal State"
            isModified["isModified (useState)"]
            jsonErrors["jsonErrors (useState)"]
            dispatch["workflowDefState (useReducer)"]
        end
        
        subgraph "Save Logic"
            SaveDialog["SaveWorkflowDialog.jsx"]
            UseSave["useSaveWorkflow (Hook)"]
        end
    end

    Editor -- "onChange" --> isModified
    Viz -- "onClick" --> Editor
    SaveDialog -- "mutate" --> UseSave
```

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:104-240](), [ui/src/pages/definition/SaveWorkflowDialog.jsx:85-103]()

### Key Interactions

- **Monaco Configuration**: Real-time validation is enabled via `configureMonaco` [ui/src/pages/definition/WorkflowDefinition.jsx:233-235]().
- **Sync Logic**: Clicking a node in the diagram triggers `handleWorkflowNodeClick`, which uses `editorRef.current.revealLineInCenter` to highlight the corresponding JSON [ui/src/pages/definition/WorkflowDefinition.jsx:255-275]().
- **Version Management**: `FormikVersionDropdown` allows switching between versions by fetching data via the `useWorkflowVersions` hook [ui/src/components/formik/FormikVersionDropdown.jsx:1-75]().

## Execution Monitoring

The `TaskDetails` component provides three views for monitoring workflow executions: diagram, task list, and timeline. For details, see [Execution Monitoring](#9.3).

### Monitoring Architecture

The component uses a `tabIndex` state to toggle between views [ui/src/pages/execution/TaskDetails.jsx:29-56]():
1. **Diagram View**: Uses `WorkflowVisualizerJson` with `executionMode={true}` [ui/src/pages/execution/TaskDetails.jsx:64-66]().
2. **Task List**: Renders the `TaskList` component with hierarchical task data [ui/src/pages/execution/TaskDetails.jsx:97-103]().
3. **Timeline**: Utilizes `react-vis-timeline-2` for a temporal view of task execution [ui/src/pages/execution/TaskDetails.jsx:106-111]().

**Sources:** [ui/src/pages/execution/TaskDetails.jsx:1-117]()

## UI-Next (Next-Generation UI)

`ui-next` is a modern TypeScript/React application located in the `ui-next/` directory. It is designed to be both a standalone app and an npm library [ui-next/README.md:1-4](). For details, see [UI-Next (Next-Generation UI)](#9.4).

### Key Architectural Features

- **State Machines**: Uses `xstate` for complex UI logic, such as the workflow editor state and flow manipulations [ui-next/package.json:127]().
- **Build System**: Powered by Vite for fast development and HMR [ui-next/package.json:183]().
- **Plugin Infrastructure**: Supports enterprise extensions via a plugin system that can register routes and components [ui-next/README.md:1-4]().
- **Testing**: Comprehensive suite including Vitest for unit tests and Playwright for E2E/Integration tests [ui-next/README.md:46-155]().
- **Runtime Config**: Loads configuration from `public/context.js` at startup, allowing environment changes without rebuilds [ui-next/README.md:36-44]().

### Scheduler Management
Unlike the classic UI, `ui-next` provides first-class support for the Conductor Scheduler, including views for viewing and managing cron-based workflow triggers [ui-next/package.json:79,95-96]().

**Sources:** [ui-next/package.json:1-201](), [ui-next/README.md:1-200]()

---

