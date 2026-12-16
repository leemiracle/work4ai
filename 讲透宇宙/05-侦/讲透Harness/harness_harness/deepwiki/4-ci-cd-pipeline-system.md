<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 4 CI/CD Pipeline System · fetched 2026-11-13 -->

# CI/CD Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/RouteDefinitions.ts](web/src/RouteDefinitions.ts)
- [web/src/RouteDestinations.tsx](web/src/RouteDestinations.tsx)
- [web/src/components/Console/Console.module.scss](web/src/components/Console/Console.module.scss)
- [web/src/components/Console/Console.module.scss.d.ts](web/src/components/Console/Console.module.scss.d.ts)
- [web/src/components/Console/Console.tsx](web/src/components/Console/Console.tsx)
- [web/src/components/ConsoleLogs/ConsoleLogs.module.scss](web/src/components/ConsoleLogs/ConsoleLogs.module.scss)
- [web/src/components/ConsoleLogs/ConsoleLogs.module.scss.d.ts](web/src/components/ConsoleLogs/ConsoleLogs.module.scss.d.ts)
- [web/src/components/ConsoleLogs/ConsoleLogs.tsx](web/src/components/ConsoleLogs/ConsoleLogs.tsx)
- [web/src/components/ConsoleStep/ConsoleStep.module.scss](web/src/components/ConsoleStep/ConsoleStep.module.scss)
- [web/src/components/ConsoleStep/ConsoleStep.module.scss.d.ts](web/src/components/ConsoleStep/ConsoleStep.module.scss.d.ts)
- [web/src/components/ConsoleStep/ConsoleStep.tsx](web/src/components/ConsoleStep/ConsoleStep.tsx)
- [web/src/components/ExecutionPageHeader/ExecutionPageHeader.tsx](web/src/components/ExecutionPageHeader/ExecutionPageHeader.tsx)
- [web/src/components/ExecutionStageList/ExecutionStageList.module.scss](web/src/components/ExecutionStageList/ExecutionStageList.module.scss)
- [web/src/components/ExecutionStageList/ExecutionStageList.module.scss.d.ts](web/src/components/ExecutionStageList/ExecutionStageList.module.scss.d.ts)
- [web/src/components/ExecutionStageList/ExecutionStageList.tsx](web/src/components/ExecutionStageList/ExecutionStageList.tsx)
- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss](web/src/components/NewPipelineModal/NewPipelineModal.module.scss)
- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts](web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts)
- [web/src/components/NewPipelineModal/NewPipelineModal.tsx](web/src/components/NewPipelineModal/NewPipelineModal.tsx)
- [web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx](web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx)
- [web/src/components/PipelineConfigPanel/types.ts](web/src/components/PipelineConfigPanel/types.ts)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss](web/src/components/PluginsPanel/PluginsPanel.module.scss)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts](web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts)
- [web/src/components/PluginsPanel/PluginsPanel.tsx](web/src/components/PluginsPanel/PluginsPanel.tsx)
- [web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx](web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss](web/src/components/RunPipelineModal/RunPipelineModal.module.scss)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts](web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts)
- [web/src/components/RunPipelineModal/RunPipelineModal.tsx](web/src/components/RunPipelineModal/RunPipelineModal.tsx)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx)
- [web/src/components/SourceCodeEditor/EditorUtils.ts](web/src/components/SourceCodeEditor/EditorUtils.ts)
- [web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx](web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx)
- [web/src/layouts/menu/DefaultMenu.tsx](web/src/layouts/menu/DefaultMenu.tsx)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx)
- [web/src/pages/AddUpdatePipeline/Constants.ts](web/src/pages/AddUpdatePipeline/Constants.ts)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json)
- [web/src/pages/Execution/Execution.module.scss](web/src/pages/Execution/Execution.module.scss)
- [web/src/pages/Execution/Execution.module.scss.d.ts](web/src/pages/Execution/Execution.module.scss.d.ts)
- [web/src/pages/Execution/Execution.tsx](web/src/pages/Execution/Execution.tsx)
- [web/src/pages/ExecutionList/ExecutionList.module.scss](web/src/pages/ExecutionList/ExecutionList.module.scss)
- [web/src/pages/ExecutionList/ExecutionList.module.scss.d.ts](web/src/pages/ExecutionList/ExecutionList.module.scss.d.ts)
- [web/src/pages/ExecutionList/ExecutionList.tsx](web/src/pages/ExecutionList/ExecutionList.tsx)
- [web/src/pages/PipelineList/PipelineList.module.scss](web/src/pages/PipelineList/PipelineList.module.scss)
- [web/src/pages/PipelineList/PipelineList.module.scss.d.ts](web/src/pages/PipelineList/PipelineList.module.scss.d.ts)
- [web/src/pages/PipelineList/PipelineList.tsx](web/src/pages/PipelineList/PipelineList.tsx)

</details>



## Purpose and Scope

The CI/CD Pipeline System provides YAML-based pipeline configuration and execution capabilities within Harness Gitness. Users can define continuous integration workflows using either Drone-compatible YAML (v0) or Harness-native YAML (v1) schemas. The system features a split-panel editor combining direct YAML editing with a visual configuration panel for adding and configuring pipeline steps and plugins.

This document provides a high-level overview of the pipeline configuration, execution lifecycle, and infrastructure.

---

## Child Pages

For detailed technical documentation on specific subsystems, see:

- [Pipeline Configuration and Plugin System](#4.1) — Detail the YAML-based pipeline configuration, plugin catalog, form generation, and bidirectional sync between YAML and UI.
- [Advanced YAML Editor and CodeLens](#4.2) — Explain the Monaco-based editor with schema validation, CodeLens features, and YAML AST manipulation.
- [Pipeline Schema Versions](#4.3) — Document the differences between V0 (Drone) and V1 (Harness) pipeline schema formats and their handling.
- [Pipeline Execution and Live Logs](#4.4) — Document the pipeline execution lifecycle, execution listing UI, console log streaming, and the livelog subsystem.

---

## Pipeline Architecture Overview

The system bridges the "Natural Language Space" of user configuration to the "Code Entity Space" through a set of React components and backend services.

### Configuration and Editor Architecture

```mermaid
graph TB
    subgraph "Frontend Editor Layer"
        AddUpdatePipeline["AddUpdatePipeline<br/>(Main Page Component)"]
        AdvancedSourceCodeEditor["AdvancedSourceCodeEditor<br/>(Monaco-based YAML)"]
        PluginsPanel["PluginsPanel<br/>(Visual Configuration)"]
        PipelineConfigPanel["PipelineConfigPanel<br/>(Form Wrapper)"]
    end

    subgraph "State & Sync"
        YAML_AST["YAML AST<br/>(yaml library)"]
        EntityAddUpdateInterface["EntityAddUpdateInterface<br/>(State Interface)"]
    end

    subgraph "Backend Services"
        PipelineStore["PipelineStore<br/>(Postgres/Sqlite)"]
        ExecutionStore["ExecutionStore<br/>(Postgres/Sqlite)"]
        PluginService["PluginService<br/>(/api/v1/plugins)"]
    end

    AddUpdatePipeline --> AdvancedSourceCodeEditor
    AddUpdatePipeline --> PipelineConfigPanel
    PipelineConfigPanel --> PluginsPanel
    
    AdvancedSourceCodeEditor <-->|Bidirectional Sync| EntityAddUpdateInterface
    EntityAddUpdateInterface <--> PluginsPanel
    
    AdvancedSourceCodeEditor -->|AST Manipulation| YAML_AST
    AddUpdatePipeline --> PipelineStore
    PluginsPanel --> PluginService
```

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:109-126](), [web/src/components/PluginsPanel/PluginsPanel.tsx:113-125](), [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:32-55]()

### Execution and Log Streaming Architecture

```mermaid
graph TB
    subgraph "Execution UI"
        ExecutionList["ExecutionList<br/>(Listing View)"]
        ExecutionPage["Execution<br/>(Execution Detail)"]
        Console["Console<br/>(Log Container)"]
        ConsoleStep["ConsoleStep<br/>(Step Component)"]
    end

    subgraph "Streaming Infrastructure"
        SSE["useSpaceSSE<br/>(Server-Sent Events)"]
        EventSource["EventSource<br/>(Browser API)"]
        LogStream["/api/v1/.../logs/.../stream<br/>(Log Endpoint)"]
    end

    ExecutionList --> SSE
    ExecutionPage --> SSE
    ExecutionPage --> Console
    Console --> ConsoleStep
    ConsoleStep --> EventSource
    EventSource --> LogStream
```

**Sources:** [web/src/pages/ExecutionList/ExecutionList.tsx:110-114](), [web/src/pages/Execution/Execution.tsx:90-95](), [web/src/components/ConsoleStep/ConsoleStep.tsx:69-73]()

---

## Key Concepts

### YAML Schema Versions
The system supports two primary schemas:
- **V0 (Drone)**: Legacy compatibility for Drone CI pipelines, typically identified by `.drone.yml` suffixes. [web/src/pages/AddUpdatePipeline/Constants.ts:45-45]()
- **V1 (Harness)**: The native Gitness format supporting advanced stages and typed steps. [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:49-72]()

For details, see [Pipeline Schema Versions](#4.3).

### Bidirectional Synchronization
The system maintains a real-time link between the YAML editor and the visual plugin forms. The `AddUpdatePipeline` component manages state via `entityDataFromYAML` [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:123-125](). Manual YAML edits are detected and surfaced in the UI via a synchronization toolbar in `PluginsPanel` [web/src/components/PluginsPanel/PluginsPanel.tsx:177-179]().

For details, see [Advanced YAML Editor and CodeLens](#4.2).

### Plugin Catalog
Steps within a pipeline are often backed by "Plugins". The `PluginsPanel` fetches a catalog of containerized plugins from the backend using the `/api/v1/plugins` endpoint [web/src/components/PluginsPanel/PluginsPanel.tsx:197-201]() and dynamically generates configuration forms based on the plugin's schema definition.

For details, see [Pipeline Configuration and Plugin System](#4.1).

### Execution Lifecycle
Executions are triggered by manual "Run" actions via `useRunPipelineModal` [web/src/components/RunPipelineModal/RunPipelineModal.tsx:61-84](). The system monitors progress using Server-Sent Events (SSE) via `useSpaceSSE` [web/src/pages/Execution/Execution.tsx:90-95]() and streams live logs for each step using standard `EventSource` connections in `ConsoleStep` [web/src/components/ConsoleStep/ConsoleStep.tsx:69-78]().

For details, see [Pipeline Execution and Live Logs](#4.4).

---

## Core Components Reference

| Component | Path | Role |
|-----------|------|------|
| `AddUpdatePipeline` | [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx]() | Parent container for the split-panel editor and save logic. |
| `AdvancedSourceCodeEditor` | [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx]() | Monaco-based YAML editor with CodeLens and schema validation. |
| `PluginsPanel` | [web/src/components/PluginsPanel/PluginsPanel.tsx]() | Visual panel for selecting and configuring pipeline steps. |
| `ExecutionList` | [web/src/pages/ExecutionList/ExecutionList.tsx]() | Tabular view of historical and running pipeline executions. |
| `Execution` | [web/src/pages/Execution/Execution.tsx]() | Detailed view of a specific execution, including stage selection. |
| `ConsoleStep` | [web/src/components/ConsoleStep/ConsoleStep.tsx]() | Handles log streaming and expansion logic for individual pipeline steps. |
| `RunPipelineModal` | [web/src/components/RunPipelineModal/RunPipelineModal.tsx]() | Modal for triggering manual pipeline executions on specific branches. |

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:109-109](), [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:32-32](), [web/src/components/PluginsPanel/PluginsPanel.tsx:113-113](), [web/src/pages/ExecutionList/ExecutionList.tsx:55-55](), [web/src/pages/Execution/Execution.tsx:39-39](), [web/src/components/ConsoleStep/ConsoleStep.tsx:37-37](), [web/src/components/RunPipelineModal/RunPipelineModal.tsx:47-47]()

---

