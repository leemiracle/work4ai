<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · extra page Bundled Plugins & Apps · fetched 2026-11-19 -->

# Bundled Plugins & Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/plugins-release.yml](.github/workflows/plugins-release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx](console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx)
- [console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.test.ts](console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.test.ts)
- [console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.ts](console/src/pages/Settings/PluginManager/hooks/useOfficialPlugins.ts)
- [plugins/apps/qwenpaw-creator/backend/models/config.py](plugins/apps/qwenpaw-creator/backend/models/config.py)
- [plugins/apps/qwenpaw-creator/backend/models/vlm_model.py](plugins/apps/qwenpaw-creator/backend/models/vlm_model.py)
- [plugins/apps/qwenpaw-creator/backend/skills/professional-media-prompts/SKILL.md](plugins/apps/qwenpaw-creator/backend/skills/professional-media-prompts/SKILL.md)
- [plugins/apps/qwenpaw-creator/backend/tests/file_agent_runtime/test_driver.py](plugins/apps/qwenpaw-creator/backend/tests/file_agent_runtime/test_driver.py)
- [plugins/apps/qwenpaw-creator/backend/tests/file_agent_runtime/test_model_client.py](plugins/apps/qwenpaw-creator/backend/tests/file_agent_runtime/test_model_client.py)
- [plugins/apps/qwenpaw-creator/backend/tests/prompts/test_prompt_surface.py](plugins/apps/qwenpaw-creator/backend/tests/prompts/test_prompt_surface.py)
- [plugins/apps/qwenpaw-creator/plugin.json](plugins/apps/qwenpaw-creator/plugin.json)
- [plugins/apps/qwenpaw-creator/ui/package-lock.json](plugins/apps/qwenpaw-creator/ui/package-lock.json)
- [plugins/apps/qwenpaw-creator/ui/package.json](plugins/apps/qwenpaw-creator/ui/package.json)
- [plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx](plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx)
- [plugins/bundle/cloudpaw/README.md](plugins/bundle/cloudpaw/README.md)
- [plugins/bundle/cloudpaw/README_ja.md](plugins/bundle/cloudpaw/README_ja.md)
- [plugins/bundle/cloudpaw/README_ru.md](plugins/bundle/cloudpaw/README_ru.md)
- [plugins/bundle/cloudpaw/README_zh.md](plugins/bundle/cloudpaw/README_zh.md)
- [plugins/bundle/cloudpaw/agents_setup.py](plugins/bundle/cloudpaw/agents_setup.py)
- [plugins/bundle/cloudpaw/hooks.py](plugins/bundle/cloudpaw/hooks.py)
- [plugins/bundle/cloudpaw/plugin.json](plugins/bundle/cloudpaw/plugin.json)
- [plugins/bundle/cloudpaw/plugin.py](plugins/bundle/cloudpaw/plugin.py)
- [plugins/bundle/cloudpaw/requirements.txt](plugins/bundle/cloudpaw/requirements.txt)
- [plugins/bundle/cloudpaw/routers_setup.py](plugins/bundle/cloudpaw/routers_setup.py)
- [plugins/bundle/cloudpaw/ui/dist/index.js](plugins/bundle/cloudpaw/ui/dist/index.js)
- [plugins/bundle/cloudpaw/ui/package.json](plugins/bundle/cloudpaw/ui/package.json)
- [plugins/bundle/cloudpaw/ui/src/index.ts](plugins/bundle/cloudpaw/ui/src/index.ts)
- [plugins/hub/aliyun-hub/plugin.json](plugins/hub/aliyun-hub/plugin.json)
- [plugins/hub/clawhub-hub/plugin.json](plugins/hub/clawhub-hub/plugin.json)
- [plugins/hub/modelscope-hub/plugin.json](plugins/hub/modelscope-hub/plugin.json)
- [plugins/hub/qwenpaw-hub/plugin.json](plugins/hub/qwenpaw-hub/plugin.json)
- [scripts/pack/generate_plugin_metadata.py](scripts/pack/generate_plugin_metadata.py)
- [src/qwenpaw/market/builtin.py](src/qwenpaw/market/builtin.py)
- [src/qwenpaw/plugins/download_catalog.py](src/qwenpaw/plugins/download_catalog.py)
- [tests/unit/app/routers/test_pawapps_build_info.py](tests/unit/app/routers/test_pawapps_build_info.py)
- [tests/unit/plugins/test_cloudpaw_mission_prompt_patch.py](tests/unit/plugins/test_cloudpaw_mission_prompt_patch.py)
- [tests/unit/plugins/test_download_catalog.py](tests/unit/plugins/test_download_catalog.py)
- [tests/unit/plugins/test_generate_plugin_metadata.py](tests/unit/plugins/test_generate_plugin_metadata.py)
- [website/package.json](website/package.json)
- [website/pnpm-lock.yaml](website/pnpm-lock.yaml)

</details>



## Purpose and Scope

This section provides a complete technical tour of the bundled plugins and applications shipped under the `plugins/` directory of the QwenPaw repository. These packages extend the core system with domain-specific features—ranging from cloud infrastructure orchestration (`CloudPaw`) and desktop companion event systems (`QwenPaw Pet`) to low-level computer-use server dispatching, browser integration extensions, generative multimodal tool plugins, memory backends, and full-fledged PawApps (such as `qwenpaw-creator`, `qwenpaw-data`, and `agent-kanban`).

---

## 1. CloudPaw Plugin

### Overview and Architecture

CloudPaw is a cloud deployment orchestration plugin that converts natural language instructions into infrastructure-as-code workflows. It combines the QwenPaw multi-agent subsystem with Alibaba Cloud CLI and `iac-code` [plugins/bundle/cloudpaw/README.md]().

- **Workspace Setup (`agents_setup.py`)**: Registers three specialized agents: `CloudPaw-Master` for orchestration, `CloudPaw-Executor` for executing deployment tasks, and `CloudPaw-Verifier` for post-execution validation and compliance checking [plugins/bundle/cloudpaw/agents_setup.py]().
- **Runtime Hooks & Environment Validation (`hooks.py`)**: Implements startup checks that verify the presence of the `iac-code` binary and required Alibaba Cloud credentials (`ALIBABA_CLOUD_ACCESS_KEY_ID`, `ALIBABA_CLOUD_ACCESS_KEY_SECRET`) [plugins/bundle/cloudpaw/hooks.py:61-128](). It also patches ACP permissions to auto-approve trusted runners like `iac-code` [plugins/bundle/cloudpaw/hooks.py:145-198]() and injects additional tools and prompt supplements for the `cloud-orchestrator` agent [plugins/bundle/cloudpaw/hooks.py:200-706]().
- **Frontend React Plugin (`ui/src/index.ts`)**: Registers custom tool call renderers in the web console [plugins/bundle/cloudpaw/ui/src/index.ts]()—specifically `proposal_choice` for interactive resource proposal selection tables and `manage_prd` for mission-mode product requirement document workflows.

### Natural Language to Code Entity Execution Flow

```mermaid
flowchart TB
  subgraph "NaturalLanguageSpace"
    UserNL["UserNaturalLanguageInput"]
  end

  subgraph "CodeEntitySpace"
    MasterAgent["CloudPaw-Master\n(plugins/bundle/cloudpaw/agents_setup.py)"]
    EnvChecker["_check_environment_ready()\n(plugins/bundle/cloudpaw/hooks.py)"]
    ACPPatcher["_patch_acp_permission_request()\n(plugins/bundle/cloudpaw/hooks.py)"]
    PromptPatcher["_patch_mission_master_prompt()\n(plugins/bundle/cloudpaw/hooks.py)"]
    ToolkitPatcher["_patch_build_toolkit()\n(plugins/bundle/cloudpaw/hooks.py)"]
    ExecutorAgent["CloudPaw-Executor\n(plugins/bundle/cloudpaw/agents_setup.py)"]
    VerifierAgent["CloudPaw-Verifier\n(plugins/bundle/cloudpaw/agents_setup.py)"]
    FrontendRenderer["ProposalChoice UI Renderer\n(plugins/bundle/cloudpaw/ui/src/index.ts)"]
    IacCodeCLI["iac-code Process"]
  end

  UserNL --> MasterAgent
  MasterAgent -- "Initializes" --> EnvChecker
  MasterAgent -- "Initializes" --> ACPPatcher
  MasterAgent -- "Initializes" --> PromptPatcher
  MasterAgent -- "Initializes" --> ToolkitPatcher
  EnvChecker --> MasterAgent
  ACPPatcher -->|"Auto-approves trusted runners"| IacCodeCLI
  PromptPatcher -->|"Modifies agent prompts"| MasterAgent
  ToolkitPatcher -->|"Injects tools"| MasterAgent
  MasterAgent -->|"Delegates Task"| ExecutorAgent
  MasterAgent -->|"Delegates Verification"| VerifierAgent
  ExecutorAgent -->|"Renders UI"| FrontendRenderer
  ExecutorAgent -->|"Runs Templates"| IacCodeCLI
```

Sources: `plugins/bundle/cloudpaw/hooks.py:1-198`, `plugins/bundle/cloudpaw/hooks.py:61-128`, `plugins/bundle/cloudpaw/hooks.py:145-198`, `plugins/bundle/cloudpaw/hooks.py:200-707`, `plugins/bundle/cloudpaw/agents_setup.py`, `plugins/bundle/cloudpaw/ui/src/index.ts`, `tests/unit/plugins/test_cloudpaw_mission_prompt_patch.py:66-68`

---

## 2. QwenPaw Pet Plugin

### Overview and Implementation

The QwenPaw Pet plugin provides a desktop companion UI that reacts visually to system events and agent approval lifecycles.

- **Event Emitter (`emitter.py`)**: Implements asynchronous and blocking event dispatching via authenticated HTTP POST requests to the local desktop companion server, utilizing `schedule_emit_pet_event` to prevent blocking the asyncio event loop [plugins/bundle/qwenpaw-pet/emitter.py]().
- **Approval Service Patching (`patch_approval.py`)**: Wraps core methods (`create_pending`, `resolve_request`, `cancel_all_pending_by_root_session`) of `ApprovalService` to trigger visual pet state updates during pending, approved, denied, or timed-out tool executions [plugins/bundle/qwenpaw-pet/patch_approval.py:19-154]().

### Approval Lifecycle to Pet State Flow

```mermaid
flowchart LR
  ApprovalService["ApprovalService\n(qwenpaw.app.approvals.service.ApprovalService)"]
  PatchService["patch_approval_service()\n(plugins/bundle/qwenpaw-pet/patch_approval.py)"]
  Emitter["schedule_emit_pet_event()\n(plugins/bundle/qwenpaw-pet/emitter.py)"]
  PetUI["Desktop Pet UI Process"]

  ApprovalService --> PatchService
  PatchService --> Emitter
  Emitter -->|"HTTP POST /event"| PetUI
```

Sources: `plugins/bundle/qwenpaw-pet/emitter.py`, `plugins/bundle/qwenpaw-pet/patch_approval.py:19-154`

---

## 3. Computer-Use Plugin

### Overview

The `computer-use` plugin exposes a Rust-based protocol server and client framework for low-level desktop control and input simulation.

- **Request Dispatch (`dispatch.rs`)**: Implements `dispatch_request` in Rust, verifying protocol versions, acquiring the `DESKTOP_HELD` concurrency mutex for exclusive desktop input, and routing commands to platform-specific accessibility APIs [console/src-tauri/src/computer_use_server/dispatch.rs]().
- **Python Client & Tests**: Encapsulates request dispatching in Python client classes and validates protocol compliance via unit tests [tests/unit/plugins/computer_use/test_computer_use_protocol.py]().

Sources: `console/src-tauri/src/computer_use_server/dispatch.rs`, `tests/unit/plugins/computer_use/test_computer_use_protocol.py`

---

## 4. Chrome Extension Plugin

### Overview

Provides browser automation integration via Chrome Native Messaging.

- **Native Messaging Host Installation (`extension_setup.py`)**: Manages platform-specific registration of the native manifest (`com.qwenpaw.browser`) and executable binaries in user profile directories [plugins/bundle/chrome/extension_setup.py]().
- **Frontend UI (`frontend/src/index.tsx`)**: Exposes connection diagnostics and host availability status within the console settings [plugins/bundle/chrome/frontend/src/index.tsx]().

Sources: `plugins/bundle/chrome/extension_setup.py`, `plugins/bundle/chrome/frontend/src/index.tsx`

---

## 5. Tool, Workflow & Middleware Plugins

- **omp_workflows**: Shipped middleware examples that intercept the agent ReAct loop and tool call lifecycles [src/qwenpaw/plugins/registry.py:172-208]().
- **Generative Tool Plugins**: Includes multimodal plugins like `qwen-image`, `wan27`, and `gpt-image2` that register dynamic image and video generation tools via `PluginApi.register_tool` [src/qwenpaw/plugins/api.py:108-147]().

Sources: `src/qwenpaw/plugins/api.py:108-147`, `src/qwenpaw/plugins/registry.py:172-208`

---

## 6. Channel & Memory Backend Plugins

- **Azure Bot Channel (`azure_bot`)**: Integrates Microsoft Azure Bot Service webhooks as a native messaging channel.
- **Memory Backends (`adbpg`, `powercontext`, `openviking`)**: Provide long-term vector database persistence, recall tools, and context compaction initialization hooks [website/public/docs/plugins.en.md](). The `openviking` plugin, for example, includes a backend manager (`plugins/memory/openviking/backend/manager.py`) and a frontend component (`plugins/memory/openviking/frontend/src/index.tsx`) for managing memory configurations.

Sources: `website/public/docs/plugins.en.md`, `plugins/memory/openviking/backend/manager.py`, `plugins/memory/openviking/frontend/src/index.tsx`

---

## 7. Bundled Apps

QwenPaw includes several PawApp SDK applications combining backend API routes with React frontend consoles:

- **qwenpaw-creator**: An interactive skill authoring workspace and media creation application.
  - **Backend Services**: Utilizes `AtomicJsonRecordStore` for crash-safe JSON records [plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py:21-217](), `ProjectReviewService` for managing review decisions [plugins/apps/qwenpaw-creator/backend/services/project_files/review.py:54-230](), and `CreatorFileServices` as an async facade for filesystem primitives [plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py:16-47](). It also handles project lifecycle routes [plugins/apps/qwenpaw-creator/backend/api/project_routes.py:1-216]() and ensures logging handles are closed before file operations [plugins/apps/qwenpaw-creator/backend/tests/api/test_delete_closes_logging_before_rename.py:18-100]().
  - **Frontend UI**: Provides a `ModelConfigModal` for configuring models [plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx]() and a `CodeModeCard` for displaying code execution results, including text, data, images, audio, and video outputs [console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx:45-109]().
- **qwenpaw-data**: Dataset ingestion, versioning, and export utility [src/qwenpaw/plugins/architecture.py:40-44]().
- **agent-kanban**: Agent-powered project management Kanban board.

### Creator Natural Language to Code Entity Execution Flow

```mermaid
flowchart TB
  subgraph "NaturalLanguageSpace"
    UserPrompt["SkillGenerationPromptInput"]
  end

  subgraph "CodeEntitySpace"
    ApiRouter["FastAPI Project Routes\n(plugins/apps/qwenpaw-creator/backend/api/project_routes.py)"]
    CreatorFacade["CreatorFileServices\n(plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py)"]
    AgentRuntime["FileCreatorAgentRuntime\n(plugins/apps/qwenpaw-creator/backend/services/file_agent_runtime/driver.py)"]
    AtomicStore["AtomicJsonRecordStore\n(plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py)"]
  end

  UserPrompt --> ApiRouter
  ApiRouter -- "Invokes facade" --> CreatorFacade
  CreatorFacade -- "Executes agent loop" --> AgentRuntime
  AgentRuntime -- "Persists JSON data" --> AtomicStore
```

Sources: `plugins/apps/qwenpaw-creator/backend/api/project_routes.py:1-216`, `plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py:16-47`, `plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py:21-217`

### qwenpaw-creator Backend Architecture

```mermaid
graph TD
    subgraph "qwenpaw-creator Backend"
        API_Router["FastAPI Project Routes\n(api/project_routes.py)"]
        CreatorFileServices["CreatorFileServices\n(services/project_files/facade.py)"]
        ProjectStore["ProjectStore\n(services/project_files/store.py)"]
        AtomicJsonRecordStore["AtomicJsonRecordStore\n(services/runtime_files/atomic_store.py)"]
        ProjectReviewService["ProjectReviewService\n(services/project_files/review.py)"]
        RuntimeSessionStore["ProjectRuntimeSessionStore\n(services/runtime_files/session_store.py)"]
        FileAgentRuntime["FileCreatorAgentRuntime\n(services/file_agent_runtime/driver.py)"]
    end

    API_Router -- "Uses" --> CreatorFileServices
    CreatorFileServices -- "Manages" --> ProjectStore
    CreatorFileServices -- "Manages" --> RuntimeSessionStore
    CreatorFileServices -- "Manages" --> ProjectReviewService
    ProjectStore -- "Persists data with" --> AtomicJsonRecordStore
    ProjectReviewService -- "Persists decisions with" --> AtomicJsonRecordStore
    API_Router -- "Interacts with" --> FileAgentRuntime
    FileAgentRuntime -- "Reads/Writes" --> ProjectStore
    FileAgentRuntime -- "Manages" --> RuntimeSessionStore
```

Sources: `src/qwenpaw/plugins/architecture.py:40-44`, `.github/workflows/plugins-release.yml:4-5`, `plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py:21-217`, `plugins/apps/qwenpaw-creator/backend/services/project_files/review.py:54-230`, `plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py:16-47`, `plugins/apps/qwenpaw-creator/backend/api/project_routes.py:1-216`, `plugins/apps/qwenpaw-creator/backend/tests/api/test_delete_closes_logging_before_rename.py:18-101`, `plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx`, `console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx:45-109`

---

## Summary Table of Bundled Plugins & Apps

| Plugin / App       | Directory                           | Description                                   | Key Code Files                                           |
|--------------------|-------------------------------------|-----------------------------------------------|----------------------------------------------------------|
| CloudPaw           | `plugins/bundle/cloudpaw`           | Alibaba Cloud deployment & IaC orchestration  | `plugin.py`, `agents_setup.py`, `hooks.py`, `ui/src/index.ts` |
| QwenPaw Pet        | `plugins/bundle/qwenpaw-pet`        | Desktop companion pet event emitter & approval| `emitter.py`, `patch_approval.py`, `plugin.py`           |
| computer-use       | `plugins/bundle/computer-use`       | Low-level desktop control protocol & server   | `dispatch.rs`, Python wrappers                           |
| chrome extension   | `plugins/bundle/chrome`             | Browser Native Messaging bridge & UI          | `extension_setup.py`, frontend UI                        |
| omp_workflows      | `plugins/bundle/omp_workflows`       | Middleware orchestration demos                | Middleware factory scripts                               |
| Tool plugins       | `plugins/bundle/{qwen-image,wan27}` | Generative image/video tools                  | Tool registration entrypoints                            |
| azure_bot channel  | `plugins/bundle/azure_bot`          | Microsoft Azure Bot channel integration       | Channel webhook handlers                                 |
| Memory backends    | `plugins/bundle/{adbpg,powercontext,openviking}`| Long-term memory vector backends              | Client and schema registration modules, `manager.py`, `index.tsx` |
| qwenpaw-creator    | `plugins/apps/qwenpaw-creator`      | Skill authoring & media creation application  | Backend services (`atomic_store.py`, `review.py`, `facade.py`), API routes, Frontend UI (`ModelConfigModal.tsx`, `CodeModeCard.tsx`) |
| qwenpaw-data       | `plugins/apps/qwenpaw-data`         | Dataset ingestion & versioning application    | Data pipeline modules                                    |
| agent-kanban       | `plugins/apps/agent-kanban`         | Agent-powered Kanban project tracker          | UI components and backend routes                         |

Sources: `plugins/bundle/cloudpaw/plugin.json`, `plugins/bundle/cloudpaw/hooks.py:1-198`, `plugins/bundle/qwenpaw-pet/emitter.py`, `console/src-tauri/src/computer_use_server/dispatch.rs`, `src/qwenpaw/plugins/api.py:108-147`, `src/qwenpaw/plugins/architecture.py:40-44`, `plugins/memory/openviking/backend/manager.py`, `plugins/memory/openviking/frontend/src/index.tsx`, `plugins/apps/qwenpaw-creator/backend/services/runtime_files/atomic_store.py:21-217`, `plugins/apps/qwenpaw-creator/backend/services/project_files/review.py:54-230`, `plugins/apps/qwenpaw-creator/backend/services/project_files/facade.py:16-47`, `plugins/apps/qwenpaw-creator/backend/api/project_routes.py:1-216`, `plugins/apps/qwenpaw-creator/ui/src/components/creator/ModelConfigModal.tsx`, `console/src/components/Chat/ToolCards/cards/CodeModeCard.tsx:45-109`

---

