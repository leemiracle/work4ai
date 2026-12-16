<!-- source: DeepWiki mcp.deepwiki.com · repo unslothai/unsloth · page 12 Recipe Studio and Data Designer · fetched 2026-11-19 -->

# Recipe Studio and Data Designer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [studio/frontend/src/features/recipe-studio/blocks/definitions.ts](studio/frontend/src/features/recipe-studio/blocks/definitions.ts)
- [studio/frontend/src/features/recipe-studio/components/block-sheet.tsx](studio/frontend/src/features/recipe-studio/components/block-sheet.tsx)
- [studio/frontend/src/features/recipe-studio/components/recipe-graph-node.tsx](studio/frontend/src/features/recipe-studio/components/recipe-graph-node.tsx)
- [studio/frontend/src/features/recipe-studio/dialogs/seed/seed-dialog.tsx](studio/frontend/src/features/recipe-studio/dialogs/seed/seed-dialog.tsx)
- [studio/frontend/src/features/recipe-studio/executions/run-settings.ts](studio/frontend/src/features/recipe-studio/executions/run-settings.ts)
- [studio/frontend/src/features/recipe-studio/recipe-studio-page.tsx](studio/frontend/src/features/recipe-studio/recipe-studio-page.tsx)
- [studio/frontend/src/features/recipe-studio/stores/recipe-studio.ts](studio/frontend/src/features/recipe-studio/stores/recipe-studio.ts)
- [studio/frontend/src/features/recipe-studio/types/index.ts](studio/frontend/src/features/recipe-studio/types/index.ts)
- [studio/frontend/src/features/recipe-studio/utils/config-factories.ts](studio/frontend/src/features/recipe-studio/utils/config-factories.ts)
- [studio/frontend/src/features/recipe-studio/utils/import/importer.ts](studio/frontend/src/features/recipe-studio/utils/import/importer.ts)
- [studio/frontend/src/features/recipe-studio/utils/import/parsers/seed-config-parser.ts](studio/frontend/src/features/recipe-studio/utils/import/parsers/seed-config-parser.ts)
- [studio/frontend/src/features/recipe-studio/utils/node-data.ts](studio/frontend/src/features/recipe-studio/utils/node-data.ts)
- [studio/frontend/src/features/recipe-studio/utils/payload/build-payload.ts](studio/frontend/src/features/recipe-studio/utils/payload/build-payload.ts)
- [studio/frontend/src/features/recipe-studio/utils/payload/builders-seed.ts](studio/frontend/src/features/recipe-studio/utils/payload/builders-seed.ts)
- [studio/frontend/src/features/recipe-studio/utils/payload/types.ts](studio/frontend/src/features/recipe-studio/utils/payload/types.ts)
- [studio/frontend/src/features/recipe-studio/utils/validation.ts](studio/frontend/src/features/recipe-studio/utils/validation.ts)

</details>



Recipe Studio is a visual, graph-based environment for designing and executing complex data generation pipelines. It leverages the **DataDesigner** execution engine to orchestrate large-scale synthetic data generation, validation, and transformation tasks. Users create "recipes" by connecting modular blocks (nodes) representing data sources, LLM prompts, samplers, validators, and related infrastructure.

## System Overview

The system is composed of a React-based visual editor (Recipe Studio) on the frontend and a Python-based execution backend (DataDesigner). These two parts work together to enable users to author, run, and manage rich data generation workflows visually and programmatically.

### High-Level Architecture

Title: System Architecture Bridging Natural Language to Code Entities

```mermaid
graph LR
  subgraph "Natural Language Space"
    UI["Recipe Studio UI (React)"]
    Users["Users define datasets and transformations visually"]
    Recipes["Data Generation Recipes"]
  end

  subgraph "Code Entity Space - Frontend"
    RecipeStudioPage["RecipeStudioPage (recipe-studio-page.tsx)"]
    useRecipeStudioStore["useRecipeStudioStore (recipe-studio.ts)"]
    ReactFlow["ReactFlow Graph Canvas"]
    buildRecipePayload["buildRecipePayload() (build-payload.ts)"]
  end

  subgraph "Code Entity Space - Backend"
    JobManager["JobManager (manager.py)"]
    runJobProcess["run_job_process() (worker.py)"]
    DataDesigner["DataDesigner (service.py)"]
    DataRecipes["Data Recipes Library"]
    LogHandler["_QueueLogHandler (log parsing)"]
  end

  Users --> UI
  UI --> RecipeStudioPage
  RecipeStudioPage --> ReactFlow
  RecipeStudioPage --> useRecipeStudioStore
  RecipeStudioPage --> buildRecipePayload
  buildRecipePayload --> JobManager
  JobManager --> runJobProcess
  runJobProcess --> DataDesigner
  DataDesigner --> DataRecipes
  runJobProcess --> LogHandler --> JobManager
```

Sources:
- [studio/frontend/src/features/recipe-studio/recipe-studio-page.tsx:112-200]()
- [studio/frontend/src/features/recipe-studio/stores/recipe-studio.ts:64-129]()
- [studio/frontend/src/features/recipe-studio/utils/payload/build-payload.ts:95-102]()

---

## Recipe Studio Visual Editor

The visual editor provides an interactive, drag-and-drop graph canvas built with React Flow that allows users to assemble complex data generation pipelines by connecting blocks representing different data operations.

Node definitions are organized into functional groups (`sampler`, `seed`, `llm`, `validator`, `expression`, `note`) managed by `BlockSheet` and instantiated via helper functions [studio/frontend/src/features/recipe-studio/blocks/definitions.ts:116-153](). Graph interactions, node updates, and validation states are centralized inside the Zustand store `useRecipeStudioStore` [studio/frontend/src/features/recipe-studio/stores/recipe-studio.ts:64-129]().

For detailed technical documentation, see the child page [Recipe Studio Visual Editor](#12.1).

Sources:
- [studio/frontend/src/features/recipe-studio/blocks/definitions.ts:116-153]()
- [studio/frontend/src/features/recipe-studio/stores/recipe-studio.ts:64-129]()
- [studio/frontend/src/features/recipe-studio/components/block-sheet.tsx:101-124]()

---

## DataDesigner Backend Execution

The DataDesigner execution engine runs serialized data recipes in isolated subprocesses to generate, transform, sample, and validate data.

Graph payloads are serialized using `buildRecipePayload`, which validates model alias links, provider configurations, and dataset columns before dispatching execution [studio/frontend/src/features/recipe-studio/utils/payload/build-payload.ts:95-225](). Jobs are then orchestrated via backend worker processes that stream logs and persist Parquet artifacts [studio/frontend/src/features/recipe-studio/utils/payload/types.ts:4-36]().

For detailed technical documentation, see the child page [DataDesigner Backend Execution](#12.2).

Sources:
- [studio/frontend/src/features/recipe-studio/utils/payload/build-payload.ts:95-225]()
- [studio/frontend/src/features/recipe-studio/utils/payload/types.ts:4-36]()

---

## Learning Recipes and Templates

The system includes built-in templates to jumpstart dataset creation for specific use cases.

Templates utilize factory functions like `makeSamplerConfig`, `makeLlmConfig`, and `makeSeedConfig` to generate nodes with sensible defaults for tasks such as category sampling, document ingestion, or LLM-based judges [studio/frontend/src/features/recipe-studio/utils/config-factories.ts:63-212]().

For detailed technical documentation, see the child page [Learning Recipes and Templates](#12.3).

Sources:
- [studio/frontend/src/features/recipe-studio/utils/config-factories.ts:63-212]()

---

## Execution Workflow

Title: Execution Workflow from Natural Language Request to Subprocess Worker

```mermaid
graph LR
  subgraph "Natural Language Space"
    UserAction["User Clicks Run Recipe"]
    PreviewReq["Preview or Full Generation Request"]
  end

  subgraph "Code Entity Space"
    PayloadBuilder["buildRecipePayload() (build-payload.ts)"]
    Store["useRecipeStudioStore (recipe-studio.ts)"]
    Validator["getConfigErrors() (validation.ts)"]
    APIEndpoint["FastAPI /data-recipe Routes"]
    SubprocessWorker["run_job_process() (worker.py)"]
  end

  UserAction --> Store
  Store --> PayloadBuilder
  PayloadBuilder --> Validator
  Validator --> APIEndpoint
  APIEndpoint --> SubprocessWorker
```

Sources:
- [studio/frontend/src/features/recipe-studio/stores/recipe-studio.ts:64-129]()
- [studio/frontend/src/features/recipe-studio/utils/payload/build-payload.ts:95-102]()
- [studio/frontend/src/features/recipe-studio/utils/validation.ts:14-18]()

---

## Key Components Reference

| Component | File Path | Role |
| :--- | :--- | :--- |
| `RecipeStudioPage` | `studio/frontend/src/features/recipe-studio/recipe-studio-page.tsx` | Main visual editor component [studio/frontend/src/features/recipe-studio/recipe-studio-page.tsx:112-118]() |
| `useRecipeStudioStore` | `studio/frontend/src/features/recipe-studio/stores/recipe-studio.ts` | State manager for nodes, edges, and configs [studio/frontend/src/features/recipe-studio/stores/recipe-studio.ts:64-129]() |
| `buildRecipePayload` | `studio/frontend/src/features/recipe-studio/utils/payload/build-payload.ts` | Serializer for converting the visual graph into a JSON recipe [studio/frontend/src/features/recipe-studio/utils/payload/build-payload.ts:95-95]() |
| `getConfigErrors` | `studio/frontend/src/features/recipe-studio/utils/validation.ts` | Validation checks for node parameters and rules [studio/frontend/src/features/recipe-studio/utils/validation.ts:14-18]() |

Sources:
- [studio/frontend/src/features/recipe-studio/recipe-studio-page.tsx:112-118]()
- [studio/frontend/src/features/recipe-studio/stores/recipe-studio.ts:64-129]()
- [studio/frontend/src/features/recipe-studio/utils/payload/build-payload.ts:95-95]()
- [studio/frontend/src/features/recipe-studio/utils/validation.ts:14-18]()

---

This page provides a high-level overview of the Recipe Studio and DataDesigner system. Consult the respective child pages for in-depth descriptions:
- [Recipe Studio Visual Editor](#12.1)
- [DataDesigner Backend Execution](#12.2)
- [Learning Recipes and Templates](#12.3)

---

