<!-- source: DeepWiki mcp.deepwiki.com · repo syrizelink/OpenFic · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .release-please-manifest.json
- CHANGELOG.md
- backend/app/agent_runtime/context/compaction/service.py
- backend/app/agent_runtime/context/compaction/window.py
- backend/app/agent_runtime/context/processors/filter.py
- backend/app/agent_runtime/fork.py
- backend/app/agent_runtime/graph/orchestrator/graph.py
- backend/app/agent_runtime/graph/react_agent.py
- backend/app/agent_runtime/plan/service.py
- backend/app/agent_runtime/runner/checkpointer.py
- backend/app/agent_runtime/runner/session_runner.py
- backend/app/agent_runtime/runner/subagent_runner.py
- backend/app/agent_runtime/tools/impls/interaction/ask_user.py
- backend/app/agent_runtime/tools/impls/plan/write_plan.py
- backend/app/api/routers/agent_runtime.py
- backend/app/api/routers/background.py
- backend/app/api/routers/health.py
- backend/app/api/routers/settings.py
- backend/app/api/schemas/agent.py
- backend/app/api/schemas/setting.py
- backend/app/background/jobs/definitions/session_title.py
- backend/app/background/jobs/repos.py
- backend/app/background/jobs/service.py
- backend/app/background/runtime/supervisor.py
- backend/app/background/runtime/worker.py
- backend/app/cli.py
- backend/app/models/adapters/__init__.py
- backend/app/models/catalog/service.py
- backend/app/models/clients/model_factory.py
- backend/app/models/entities/model_provider.py
- backend/app/models/registry.py
- backend/app/models/services/model_provider_service.py
- backend/app/retrieval/engine.py
- backend/justfile
- backend/pyproject.toml
- backend/tests/agent_runtime/context/processors/test_filter.py
- backend/tests/agent_runtime/context/test_compaction_primitives.py
- backend/tests/agent_runtime/context/test_compaction_service.py
- backend/tests/agent_runtime/plan/test_service.py
- backend/tests/agent_runtime/test_checkpointer.py
- backend/tests/agent_runtime/test_model_factory.py
- backend/tests/agent_runtime/test_react_agent.py
- backend/tests/agent_runtime/test_session_runner.py
- backend/tests/agent_runtime/tools/test_ask_user.py
- backend/tests/agent_runtime/tools/test_plan_tools.py
- backend/tests/agent_runtime/tools/test_search_chapters.py
- backend/tests/api/test_agent.py
- backend/tests/api/test_health.py
- backend/tests/api/test_model_providers.py
- backend/tests/api/test_retrieval_index.py
- backend/tests/api/test_settings.py
- backend/tests/background/test_background_jobs.py
- backend/tests/background/test_retrieval_chapter_index_batch.py
- backend/tests/background/test_supervisor_socket_bridge.py
- backend/tests/models/test_model_provider_catalog_service.py
- backend/tests/models/test_model_provider_service.py
- backend/tests/models/test_model_registry.py
- backend/tests/retrieval/test_service.py
- backend/tests/test_cli.py
- backend/uv.lock
- desktop/package.json
- desktop/src/main/ipc.ts
- desktop/src/preload/preload.mts
- desktop/src/shared/ipc.ts
- desktop/src/ui/app.tsx
- desktop/src/ui/components/header.tsx
- desktop/src/ui/global.d.ts
- desktop/src/ui/locales/en.json
- desktop/src/ui/locales/zh-CN.json
- desktop/src/ui/pages/setup/page.tsx
- desktop/src/ui/pages/setup/setup.css
- desktop/src/ui/styles.css
- frontend/e2e/question-panel-collapse.spec.ts
- frontend/package.json
- frontend/src/features/assistant/components/agent/agent-markdown-content.tsx
- frontend/src/features/assistant/components/agent/agent-messages.tsx
- frontend/src/features/assistant/components/agent/agent-sidebar.tsx
- frontend/src/features/assistant/components/agent/agent-special-panels-state.ts
- frontend/src/features/assistant/components/agent/agent-status-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/blocks/reasoning/agent-thinking-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/messages/special/agent-output-message.tsx
- frontend/src/features/assistant/components/agent/message-blocks/panels/clarification-special-panel.tsx
- frontend/src/features/assistant/components/agent/message-blocks/panels/special-panel-shell.tsx
- frontend/src/features/assistant/components/agent/virtualized-message-content.css
- frontend/src/features/assistant/components/agent/virtualized-message-content.tsx
- frontend/src/features/assistant/components/assistant-sidebar.css
- frontend/src/features/assistant/components/assistant-sidebar.tsx
- frontend/src/features/assistant/hooks/use-agent-session.ts
- frontend/src/features/assistant/hooks/use-subagent-session.ts
- frontend/src/features/settings/components/editor-settings.tsx
- frontend/src/features/settings/lib/provider-utils.ts
- frontend/src/features/settings/lib/settings-api.ts
- frontend/src/features/settings/lib/settings.types.ts
- frontend/src/features/writing/components/chapter-editor.tsx
- frontend/src/features/writing/lib/editor-config.ts
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/lib/agent.types.ts
- frontend/src/lib/api-client.ts
- frontend/src/styles/overrides/tiptap.css

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout OpenFic. It serves as a technical reference for engineers to map natural language concepts to their underlying code entities.

## 1. Agent Runtime Concepts

The Agent Runtime is the orchestration layer responsible for managing AI interactions, tool execution, and state persistence.

### Agent Definition & Types
*   **Agent Definition**: A YAML-based configuration that defines an agent's identity (icon, color), system prompts, and available tool categories. Built-in agents include `writer`, `reviewer`, and `composer` [backend/app/api/routers/agent_runtime.py:18-18]().
*   **Main Agent**: The primary entry point for a user session, typically the `build` agent [backend/app/api/routers/agent_runtime.py:165-165]().
*   **Subagent**: A specialized agent dispatched by the Main Agent to handle specific sub-tasks (e.g., searching world info). Managed via `SubagentRunner` [backend/app/api/routers/agent_runtime.py:49-49]().

### Execution & State
*   **Session**: A continuous conversation thread between a user and an agent, identified by a `session_id` [backend/app/api/routers/agent_runtime.py:169-169]().
*   **Checkpoint**: A persisted snapshot of the LangGraph state, allowing for session recovery, rollbacks, and forks. Stored in `checkpoints.db` [backend/tests/api/test_agent.py:53-54]().
*   **Interrupt**: A pause in agent execution requiring human intervention, such as a `ToolApproval` or a `Clarification` request [backend/app/api/routers/agent_runtime.py:64-74]().
*   **Compaction**: The process of summarizing or pruning conversation history to fit within LLM context limits [backend/app/api/routers/agent_runtime.py:25-25]().

### Natural Language to Code Entity Map: Agent Flow
This diagram maps the logical agent lifecycle to the internal classes and API schemas.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User sends a message"]
        AgentThink["Agent decides to use a tool"]
        UserApprove["User approves tool execution"]
    end

    subgraph "Code Entity Space"
        API_Msg["POST /agent/sessions/{id}/message"]
        Schema_Req["AgentSendMessageRequest"]
        Runner["SessionRunner.run()"]
        Registry["RunRegistry"]
        Interrupt["AgentInterruptResumeRequest"]
        
        API_Msg --> Schema_Req
        Schema_Req --> Runner
        Runner --> Registry
        Registry -- "Wait for Human-in-the-loop" --> Interrupt
    end

    UserMsg --> API_Msg
    AgentThink --> Registry
    UserApprove --> Interrupt
```
**Sources:** [backend/app/api/routers/agent_runtime.py:68-74](), [backend/app/agent_runtime/runner/session_runner.py:1-20](), [backend/app/agent_runtime/runner/run_registry.py:1-20]()

---

## 2. LLM & Model Provider System

OpenFic abstracts various LLM providers through a unified factory pattern.

*   **Model Provider**: A service (OpenAI, Anthropic, DeepSeek, etc.) that hosts LLMs. Managed by `ModelProviderService` [backend/app/models/services/model_provider_service.py:1-20]().
*   **Model Config**: A structure containing parameters like `temperature`, `top_p`, and `reasoning_effort` used to instantiate a model [backend/app/models/clients/model_factory.py:31-47]().
*   **Reasoning Effort**: A normalized parameter (`low`, `medium`, `high`) used for models with internal reasoning capabilities like DeepSeek Reasoner or OpenAI o1 [backend/app/models/clients/model_factory.py:78-84]().
*   **Tiktoken Bundling**: Offline encoding support for token counting, initialized via `seed_bundled_encodings` [backend/app/models/clients/model_factory.py:8-8]().

### Model Provider Mapping
| Term | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| Provider Record | `ModelProvider` | Database entity for API keys/URLs [backend/app/models/entities/model_provider.py:1-20]() |
| Model Factory | `create_chat_model` | Returns a LangChain `Runnable` [backend/app/models/clients/model_factory.py:137-137]() |
| Reasoning Patch | `patch_deepseek_reasoning_payload` | Handles provider-specific API quirks [backend/app/models/clients/model_params.py:1-20]() |

**Sources:** [backend/app/models/clients/model_factory.py:31-157](), [backend/app/models/services/model_provider_service.py:1-20]()

---

## 3. Desktop & Infrastructure

Concepts specific to the Electron-based distribution and monorepo management.

*   **Portable Python**: A self-contained Python environment downloaded and managed by the desktop app [desktop/package.json:35-39]().
*   **Instance**: A specific workspace directory containing a database and configuration, isolated from other instances.
*   **IPC (Inter-Process Communication)**: The bridge between Electron's Main process and the Renderer process, defined in `preload.mts` and `ipc.ts` [desktop/src/preload/preload.mts:1-10](), [desktop/src/main/ipc.ts:1-10]().
*   **Release-Please**: The automated versioning and changelog system used in the CI/CD pipeline [CHANGELOG.md:1-10](), [.release-please-manifest.json:1-3]().

### System Architecture Diagram
Mapping the three-tier architecture to specific project directories and communication protocols.

```mermaid
graph LR
    subgraph "Desktop Shell (desktop/)"
        Electron["Electron Main"]
        IPC["IPC Handler (ipc.ts)"]
    end

    subgraph "Frontend (frontend/)"
        React["React UI"]
        Zustand["Zustand Store"]
    end

    subgraph "Backend (backend/)"
        FastAPI["FastAPI App"]
        LangGraph["LangGraph Engine"]
        SQLite["SQLite (app.db)"]
    end

    React -- "Socket.IO / REST" --> FastAPI
    Electron -- "Spawn Process" --> FastAPI
    React -- "window.openficDesktop" --> IPC
    FastAPI -- "SQLAlchemy" --> SQLite
    LangGraph -- "Checkpointer" --> SQLite
```
**Sources:** [frontend/package.json:1-20](), [backend/pyproject.toml:1-30](), [desktop/package.json:1-20]()

---

## 4. Writing & Editor Domain

Domain-specific terms for the fiction writing workflow.

*   **World Book (Workspace)**: A collection of "World Info" entries (lore, settings) and "Characters" [frontend/src/i18n/locales/en.json:70-71]().
*   **Chapter Snapshot**: A versioned copy of a chapter's content stored during an agent run, mapped via `RevisionChapterSnapshot` [backend/tests/api/test_agent.py:43-43]().
*   **Writing Draft**: The local-first, unsaved state of the editor before it is committed to the database.
*   **Skill**: A reusable prompt snippet or tool capability that can be "injected" into an agent's context [backend/app/api/routers/agent_runtime.py:140-141]().

**Sources:** [frontend/src/i18n/locales/en.json:120-175](), [backend/app/api/routers/agent_runtime.py:100-144]()