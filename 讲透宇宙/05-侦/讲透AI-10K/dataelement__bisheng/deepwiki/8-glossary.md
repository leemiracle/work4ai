<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/v3.0.0-beta1/053-openapi-auth-and-identity/openapi-v2-key-auth-api.md](features/v3.0.0-beta1/053-openapi-auth-and-identity/openapi-v2-key-auth-api.md)
- [features/v3.0.0-beta1/073-openapi-task-mode/task-mode-api.md](features/v3.0.0-beta1/073-openapi-task-mode/task-mode-api.md)
- [src/backend/bisheng/api/services/assistant.py](src/backend/bisheng/api/services/assistant.py)
- [src/backend/bisheng/api/services/assistant_agent.py](src/backend/bisheng/api/services/assistant_agent.py)
- [src/backend/bisheng/api/services/flow.py](src/backend/bisheng/api/services/flow.py)
- [src/backend/bisheng/api/services/workflow.py](src/backend/bisheng/api/services/workflow.py)
- [src/backend/bisheng/api/v1/assistant.py](src/backend/bisheng/api/v1/assistant.py)
- [src/backend/bisheng/api/v1/callback.py](src/backend/bisheng/api/v1/callback.py)
- [src/backend/bisheng/api/v1/flows.py](src/backend/bisheng/api/v1/flows.py)
- [src/backend/bisheng/api/v1/schema/workflow.py](src/backend/bisheng/api/v1/schema/workflow.py)
- [src/backend/bisheng/api/v1/schemas.py](src/backend/bisheng/api/v1/schemas.py)
- [src/backend/bisheng/api/v1/skillcenter.py](src/backend/bisheng/api/v1/skillcenter.py)
- [src/backend/bisheng/api/v1/workflow.py](src/backend/bisheng/api/v1/workflow.py)
- [src/backend/bisheng/core/openfga/authorization_model.py](src/backend/bisheng/core/openfga/authorization_model.py)
- [src/backend/bisheng/database/models/assistant.py](src/backend/bisheng/database/models/assistant.py)
- [src/backend/bisheng/database/models/flow.py](src/backend/bisheng/database/models/flow.py)
- [src/backend/bisheng/database/models/flow_version.py](src/backend/bisheng/database/models/flow_version.py)
- [src/backend/bisheng/database/models/template.py](src/backend/bisheng/database/models/template.py)
- [src/backend/bisheng/linsight/api/endpoints/linsight.py](src/backend/bisheng/linsight/api/endpoints/linsight.py)
- [src/backend/bisheng/linsight/domain/services/agent_factory.py](src/backend/bisheng/linsight/domain/services/agent_factory.py)
- [src/backend/bisheng/linsight/domain/services/binary_content_guard.py](src/backend/bisheng/linsight/domain/services/binary_content_guard.py)
- [src/backend/bisheng/linsight/domain/services/state_message_manager.py](src/backend/bisheng/linsight/domain/services/state_message_manager.py)
- [src/backend/bisheng/linsight/domain/services/unattended_run.py](src/backend/bisheng/linsight/domain/services/unattended_run.py)
- [src/backend/bisheng/linsight/domain/services/workbench_impl.py](src/backend/bisheng/linsight/domain/services/workbench_impl.py)
- [src/backend/bisheng/linsight/domain/task_exec.py](src/backend/bisheng/linsight/domain/task_exec.py)
- [src/backend/bisheng/linsight/domain/utils.py](src/backend/bisheng/linsight/domain/utils.py)
- [src/backend/bisheng/permission/domain/schemas/f048.py](src/backend/bisheng/permission/domain/schemas/f048.py)
- [src/backend/bisheng/permission/domain/schemas/permission_schema.py](src/backend/bisheng/permission/domain/schemas/permission_schema.py)
- [src/backend/bisheng/permission/domain/services/owner_service.py](src/backend/bisheng/permission/domain/services/owner_service.py)
- [src/backend/bisheng/permission/domain/services/permission_service.py](src/backend/bisheng/permission/domain/services/permission_service.py)
- [src/backend/bisheng/workstation/api/endpoints/chat.py](src/backend/bisheng/workstation/api/endpoints/chat.py)
- [src/backend/bisheng/workstation/api/endpoints/config.py](src/backend/bisheng/workstation/api/endpoints/config.py)
- [src/backend/bisheng/workstation/domain/schemas/workstation_schema.py](src/backend/bisheng/workstation/domain/schemas/workstation_schema.py)
- [src/backend/bisheng/workstation/domain/services/chat_helpers.py](src/backend/bisheng/workstation/domain/services/chat_helpers.py)
- [src/backend/bisheng/workstation/domain/services/chat_service.py](src/backend/bisheng/workstation/domain/services/chat_service.py)
- [src/backend/bisheng/workstation/domain/services/workstation_service.py](src/backend/bisheng/workstation/domain/services/workstation_service.py)
- [src/backend/test/linsight/_e2e_abc_runner.py](src/backend/test/linsight/_e2e_abc_runner.py)
- [src/backend/test/linsight/test_agent_factory_unattended.py](src/backend/test/linsight/test_agent_factory_unattended.py)
- [src/backend/test/linsight/test_ask_user_coercion.py](src/backend/test/linsight/test_ask_user_coercion.py)
- [src/backend/test/linsight/test_binary_content_guard.py](src/backend/test/linsight/test_binary_content_guard.py)
- [src/backend/test/linsight/test_code_interpreter_root_relocation.py](src/backend/test/linsight/test_code_interpreter_root_relocation.py)
- [src/backend/test/linsight/test_e2e_abc.py](src/backend/test/linsight/test_e2e_abc.py)
- [src/backend/test/linsight/test_final_result_selection.py](src/backend/test/linsight/test_final_result_selection.py)
- [src/backend/test/linsight/test_init_config_tools.py](src/backend/test/linsight/test_init_config_tools.py)
- [src/backend/test/linsight/test_model_vision_flag.py](src/backend/test/linsight/test_model_vision_flag.py)
- [src/backend/test/linsight/test_phantom_deliverable_detection.py](src/backend/test/linsight/test_phantom_deliverable_detection.py)
- [src/backend/test/linsight/test_step_persistence.py](src/backend/test/linsight/test_step_persistence.py)
- [src/backend/test/linsight/test_task_exec_llm_resolution.py](src/backend/test/linsight/test_task_exec_llm_resolution.py)
- [src/backend/test/linsight/test_terminate_persists_task_turn.py](src/backend/test/linsight/test_terminate_persists_task_turn.py)
- [src/backend/test/linsight/test_unified_history_summary.py](src/backend/test/linsight/test_unified_history_summary.py)
- [src/backend/test/linsight/test_workbench_attachments.py](src/backend/test/linsight/test_workbench_attachments.py)
- [src/backend/test/linsight/test_workspace_backend_binary.py](src/backend/test/linsight/test_workspace_backend_binary.py)
- [src/backend/test/linsight/test_workspace_dual_track.py](src/backend/test/linsight/test_workspace_dual_track.py)
- [src/backend/test/linsight/test_workspace_original_sync.py](src/backend/test/linsight/test_workspace_original_sync.py)
- [src/backend/test/permission/test_f048_owner_projection.py](src/backend/test/permission/test_f048_owner_projection.py)
- [src/backend/test/workstation/test_default_daily_config.py](src/backend/test/workstation/test_default_daily_config.py)
- [src/frontend/client/src/types/chat/config.ts](src/frontend/client/src/types/chat/config.ts)
- [src/frontend/platform/src/controllers/API/permission.ts](src/frontend/platform/src/controllers/API/permission.ts)
- [src/frontend/platform/src/test/f048PermissionGrantTab.test.tsx](src/frontend/platform/src/test/f048PermissionGrantTab.test.tsx)
- [src/frontend/platform/src/test/f048PermissionRoster.test.tsx](src/frontend/platform/src/test/f048PermissionRoster.test.tsx)

</details>



## Purpose and scope

This page defines Bisheng terms that can be grounded in the supplied code excerpts, and maps product language to backend code entities. It focuses on the exposed implementations of flows, assistants, chat, citations, Linsight, tenant fields, and F048 authorization. Some requested terms are not defined in the excerpts; those are identified as **not established here** rather than assigned unsupported implementation details. [src/backend/bisheng/database/models/flow.py:28-40]()

Sources: [src/backend/bisheng/database/models/flow.py:28-40]()

## Product and application terms

| Term | Meaning in this code | Code pointers |
|---|---|---|
| **Flow** | A persisted application record with an ID, tenant, status, type, and JSON `data`. For graph-backed flows, `data` must contain `nodes` and `edges`. [src/backend/bisheng/database/models/flow.py:52-100]() | `FlowBase`, `Flow`, `FlowDao` [src/backend/bisheng/database/models/flow.py:52-100]() |
| **Workflow** | A flow with `flow_type == FlowType.WORKFLOW.value` (`10`). It is handled as resource type `"workflow"` in `WorkFlowService`; the workflow API is mounted at `/workflow`. [src/backend/bisheng/database/models/flow.py:28-40]()[src/backend/bisheng/api/services/workflow.py:87-92]()[src/backend/bisheng/api/v1/workflow.py:37-37]() | `FlowType.WORKFLOW`, `WorkFlowService`, `router` |
| **Assistant** | A separately modelled application type with `FlowType.ASSISTANT.value` (`5`). Assistant listings check actions such as `use` and `edit`; assistant execution is assembled in `AssistantAgent`-related services. [src/backend/bisheng/database/models/flow.py:28-40]()[src/backend/bisheng/api/services/assistant.py:80-93]()[src/backend/bisheng/api/services/assistant_agent.py:49-68]() | `FlowType.ASSISTANT`, `AssistantService`, `AssistantCitationToolWrapper` |
| **Workbench / Workstation** | The excerpts show both names in different subsystems: Linsight execution imports `LinsightWorkbenchImpl`, while chat imports `WorkStationService`. They do not establish that these names designate the same feature or service. [src/backend/bisheng/linsight/domain/task_exec.py:35-47]()[src/backend/bisheng/workstation/domain/services/chat_service.py:111-111]() | `LinsightWorkbenchImpl`, `WorkStationService` |
| **Linsight / Task Mode** | `FlowType.LINSIGHT` is numeric type `20`. The execution path in `task_exec.py` wires together a Linsight agent, workbench implementation, task/session-version models, state-message manager, and stream-event mapper. The factory uses `deepagents.create_deep_agent` and returns a graph driven by streaming. [src/backend/bisheng/database/models/flow.py:33-40]()[src/backend/bisheng/linsight/domain/task_exec.py:24-49]()[src/backend/bisheng/linsight/domain/services/agent_factory.py:1-19]() | `FlowType.LINSIGHT`, `create_linsight_agent`, `LinsightStateMessageManager`, `StreamEventMapper` |
| **Knowledge Space** | `FlowType.KNOLEDGE_SPACE` (spelled this way in the enum) has value `30`. The provided excerpts do not include its model, API, or UI implementation, so this enum entry alone does not establish its storage or permission behavior. [src/backend/bisheng/database/models/flow.py:33-40]() | `FlowType.KNOLEDGE_SPACE` |
| **Channel Article** | `FlowType.CHANNEL_ARTICLE` has value `25` and is described in the enum as a channel-article AI assistant. The supplied excerpts do not show the channel service implementation. [src/backend/bisheng/database/models/flow.py:33-40]() | `FlowType.CHANNEL_ARTICLE` |
| **Flow type** | The enum distinguishes assistant, workflow, workstation, Linsight, channel-article, and knowledge-space types. `WorkFlowService` explicitly treats only workflow and assistant as supported app types in the shown service code. [src/backend/bisheng/database/models/flow.py:33-40]()[src/backend/bisheng/api/services/workflow.py:87-96]() | `FlowType`, `WorkFlowService.SUPPORTED_APP_TYPES` |
| **Flow version** | Creating a flow creates a default `FlowVersion` named `v0` using the flow’s data. Flow-service operations check visibility or edit actions before listing, deleting, or switching versions. [src/backend/bisheng/database/models/flow.py:151-189]()[src/backend/bisheng/api/services/flow.py:52-69]()[src/backend/bisheng/api/services/flow.py:91-122]() | `FlowDao.create_flow`, `FlowService` |

Sources: [src/backend/bisheng/database/models/flow.py:28-40]()[src/backend/bisheng/database/models/flow.py:52-100]()[src/backend/bisheng/database/models/flow.py:151-189]()[src/backend/bisheng/api/services/workflow.py:87-96]()[src/backend/bisheng/api/services/assistant.py:80-93]()[src/backend/bisheng/linsight/domain/task_exec.py:24-49]()[src/backend/bisheng/linsight/domain/services/agent_factory.py:1-19]()

### Natural-language terms mapped to code entities: application types

This diagram maps product-facing application names to the enum values and service symbols visible in the excerpts. [src/backend/bisheng/database/models/flow.py:28-40]()[src/backend/bisheng/api/services/workflow.py:87-96]()[src/backend/bisheng/api/services/assistant.py:80-93]()[src/backend/bisheng/linsight/domain/task_exec.py:24-49]()

**Diagram: Application vocabulary to code entities**

```mermaid
flowchart LR
    Flow["Flow"] --> FlowBase["FlowBase"]
    Flow --> FlowModel["Flow"]
    Flow --> FlowType["FlowType"]
    Workflow["Workflow"] --> WorkflowType["FlowType.WORKFLOW"]
    Workflow --> WorkflowService["WorkFlowService"]
    Workflow --> WorkflowRouter["/workflow"]
    Assistant["Assistant"] --> AssistantType["FlowType.ASSISTANT"]
    Assistant --> AssistantService["AssistantService"]
    Assistant --> AssistantAgent["AssistantCitationToolWrapper"]
    Linsight["Linsight / Task Mode"] --> LinsightType["FlowType.LINSIGHT"]
    Linsight --> TaskExec["task_exec.py"]
    TaskExec --> AgentFactory["create_linsight_agent"]
    TaskExec --> Workbench["LinsightWorkbenchImpl"]
    KnowledgeSpace["Knowledge Space"] --> KnowledgeSpaceType["FlowType.KNOLEDGE_SPACE"]
```

Sources: [src/backend/bisheng/database/models/flow.py:28-40]()[src/backend/bisheng/database/models/flow.py:52-100]()[src/backend/bisheng/api/services/workflow.py:87-96]()[src/backend/bisheng/api/services/assistant.py:80-93]()[src/backend/bisheng/api/services/assistant_agent.py:49-68]()[src/backend/bisheng/linsight/domain/task_exec.py:24-49]()

## Authorization and tenant terms

| Term | Meaning in this code | Code pointers |
|---|---|---|
| **F048** | A feature identifier used in comments and runtime integration for permission work. The workflow service obtains the F048 runtime and uses business-action checks; the Linsight executor has a readiness check that expects a permission runtime with role `"linsight"`. [src/backend/bisheng/api/services/workflow.py:34-39]()[src/backend/bisheng/api/services/workflow.py:57-63]()[src/backend/bisheng/linsight/domain/task_exec.py:77-92]() | `get_f048_runtime`, `batch_check_business_actions`, `ensure_linsight_permission_runtime` |
| **ReBAC** | Relationship-based authorization is named in service comments as fine-grained filtering. In the assistant cursor scan, database batches are filtered by concrete F048 actions, and the scan continues until enough visible rows are accumulated or the database is exhausted. [src/backend/bisheng/api/services/assistant.py:52-55]()[src/backend/bisheng/api/services/assistant.py:140-160]() | `_scan_visible_assistants_cursor` |
| **OpenFGA** | The shown code checks `settings.openfga.enabled` before initializing the Linsight permission runtime. The workflow service also documents an OpenFGA result cap for visible applications. The excerpts do not show OpenFGA client construction or authorization-model definitions. [src/backend/bisheng/linsight/domain/task_exec.py:77-92]()[src/backend/bisheng/api/services/workflow.py:57-63]() | `settings.openfga.enabled`, `_APP_VISIBLE_MAX_RESULTS` |
| **Business action** | An action such as `visible`, `use`, `edit`, or `share` checked for a resource. Workflow report-file access requires `visible`; write authorization checks `edit`; app sharing enrichment checks `share`. [src/backend/bisheng/api/v1/workflow.py:95-105]()[src/backend/bisheng/api/v1/workflow.py:54-83]()[src/backend/bisheng/api/services/workflow.py:140-155]() | `check_business_action`, `require_business_action`, `_application_action_map` |
| **Tenant ID** | A persisted field on `FlowBase`, with a server default of `1`. Assistant creation explicitly sets `tenant_id` from the logged-in user and notes a database `before_flush` hook as a fallback for callers without HTTP middleware. [src/backend/bisheng/database/models/flow.py:52-58]()[src/backend/bisheng/api/v1/assistant.py:87-104]() | `FlowBase.tenant_id`, `create_assistant` |
| **Tenant mount** | Not established by the supplied excerpts. They show tenant context helpers being imported and tenant filters being referenced, but do not expose mount configuration or mount resolution behavior. [src/backend/bisheng/linsight/domain/task_exec.py:19-20]()[src/backend/bisheng/api/v1/assistant.py:94-97]() | Tenant-mount implementation not shown |
| **Quota** | The shown assistant-create endpoint is decorated with `require_quota(QuotaResourceType.ASSISTANT)`. The workflow API imports the same quota mechanism, but the provided workflow excerpt does not show a specific quota-decorated operation. [src/backend/bisheng/api/v1/assistant.py:19-20]()[src/backend/bisheng/api/v1/assistant.py:87-90]()[src/backend/bisheng/api/v1/workflow.py:27-32]() | `require_quota`, `QuotaResourceType.ASSISTANT` |

Sources: [src/backend/bisheng/api/services/workflow.py:34-63]()[src/backend/bisheng/api/services/workflow.py:140-155]()[src/backend/bisheng/api/services/assistant.py:52-55]()[src/backend/bisheng/api/services/assistant.py:140-160]()[src/backend/bisheng/linsight/domain/task_exec.py:77-92]()[src/backend/bisheng/database/models/flow.py:52-58]()[src/backend/bisheng/api/v1/assistant.py:87-104]()[src/backend/bisheng/api/v1/workflow.py:95-105]()

### Natural-language terms mapped to code entities: authorization and tenant context

The diagram shows the visible path from request-level actions and tenant fields to authorization helpers and runtime checks. It does not imply an OpenFGA client implementation beyond what the excerpts expose. [src/backend/bisheng/api/v1/workflow.py:54-83]()[src/backend/bisheng/api/v1/workflow.py:95-105]()[src/backend/bisheng/api/services/workflow.py:34-39]()[src/backend/bisheng/linsight/domain/task_exec.py:77-92]()[src/backend/bisheng/database/models/flow.py:52-58]()

**Diagram: Authorization vocabulary to code entities**

```mermaid
flowchart LR
    Tenant["Tenant"] --> TenantField["FlowBase.tenant_id"]
    TenantField --> AssistantCreate["create_assistant"]
    Tenant --> TenantContext["current_tenant_id"]
    F048["F048"] --> BusinessAction["check_business_action"]
    ReBAC["ReBAC action filtering"] --> BusinessAction
    BusinessAction --> Visible["action: visible"]
    BusinessAction --> Edit["action: edit"]
    BusinessAction --> Share["action: share"]
    BusinessAction --> Runtime["get_f048_runtime"]
    OpenFGA["OpenFGA setting"] --> LinsightReady["ensure_linsight_permission_runtime"]
    LinsightReady --> Role["expected_role: linsight"]
```

Sources: [src/backend/bisheng/database/models/flow.py:52-58]()[src/backend/bisheng/api/v1/assistant.py:87-104]()[src/backend/bisheng/api/v1/workflow.py:54-83]()[src/backend/bisheng/api/v1/workflow.py:95-105]()[src/backend/bisheng/api/services/workflow.py:34-39]()[src/backend/bisheng/linsight/domain/task_exec.py:19-20]()[src/backend/bisheng/linsight/domain/task_exec.py:77-92]()

## Linsight and agent-execution terms

| Term | Meaning in this code | Code pointers |
|---|---|---|
| **deepagents** | The agent-factory module describes `create_linsight_agent` as the assembly point calling `deepagents.create_deep_agent`; the executor drives the resulting graph with `agent.astream(...)`. [src/backend/bisheng/linsight/domain/services/agent_factory.py:1-19]() | `create_linsight_agent`, `deepagents.create_deep_agent` |
| **Agent factory** | `create_linsight_agent` assembles the Linsight agent, including model injection, a checkpointer, prompt, tools, and middleware. The shown factory documentation notes `InMemorySaver` and a fake workspace backend for its Wave 1 scope. [src/backend/bisheng/linsight/domain/services/agent_factory.py:1-19]() | `create_linsight_agent` |
| **Middleware** | The factory imports builders for resilience, invalid-tool-call repair, tool-loop breaking, and binary-content guards. These are agent assembly components; the excerpts do not detail each middleware’s full runtime behavior. [src/backend/bisheng/linsight/domain/services/agent_factory.py:39-50]() | `build_resilience_middleware`, `build_invalid_tool_call_repair_middleware`, `build_tool_loop_breaker_middleware`, `build_binary_guards` |
| **Subagent / researcher** | The factory defines a researcher prompt and a denylist for interrupt and write-side-effect tools. The prompt describes isolated research and a distilled, sourced summary returned to the main agent. [src/backend/bisheng/linsight/domain/services/agent_factory.py:52-92]() | `_SUBAGENT_TOOL_DENY`, `_LINSIGHT_RESEARCHER_PROMPT_TEMPLATE_ZH` |
| **HITL / `ask_user`** | The Linsight prompt instructs the main agent to use `ask_user` for a single clarification round before task planning; the factory keeps that tool out of the researcher subagent. [src/backend/bisheng/linsight/domain/services/agent_factory.py:64-75]()[src/backend/bisheng/linsight/domain/services/agent_factory.py:113-130]() | `ask_user`, `_KNOWN_HITL_TOOL_NAMES` |
| **Task execution** | `task_exec.py` imports task and session-version models, creates or resolves the agent, manages stream mapping and state messages, and defines errors for execution, termination, and already-in-progress cases. [src/backend/bisheng/linsight/domain/task_exec.py:24-68]() | `TaskExecutionError`, `UserTerminationError`, `TaskAlreadyInProgressError` |
| **Recursion limit** | The executor documents a four-super-step-per-model-turn estimate and a margin of twenty steps; it also defines user-facing outcomes for step-limit exhaustion. [src/backend/bisheng/linsight/domain/task_exec.py:95-145]() | `_STEPS_PER_MODEL_TURN`, `_RECURSION_LIMIT_MARGIN` |
| **Workspace backend** | The executor imports `LinsightWorkbenchImpl` and `UPLOADS_DIR`; the agent-factory documentation distinguishes a Wave 1 fake workspace backend from a later real backend. [src/backend/bisheng/linsight/domain/task_exec.py:35-47]()[src/backend/bisheng/linsight/domain/services/agent_factory.py:16-19]() | `LinsightWorkbenchImpl`, `UPLOADS_DIR`, `FakeWorkspaceBackend` |
| **Skill pack** | The excerpts refer to selected skills and a skill-load-failure step name, but do not define a skill-pack format, storage model, or packaging API. [src/backend/bisheng/linsight/domain/task_exec.py:146-156]() | `skill_load_failed` |
| **SOP** | Not established by the supplied excerpts. The Linsight factory excerpt describes task planning and execution prompts, but does not define an SOP entity or editor. [src/backend/bisheng/linsight/domain/services/agent_factory.py:105-130]() | SOP implementation not shown |
| **Mark task** | Not established by the supplied excerpts. The task-execution excerpt contains task models and statuses but does not expose a “mark task” operation or its API contract. [src/backend/bisheng/linsight/domain/task_exec.py:24-35]() | Mark-task implementation not shown |

Sources: [src/backend/bisheng/linsight/domain/services/agent_factory.py:1-19]()[src/backend/bisheng/linsight/domain/services/agent_factory.py:39-50]()[src/backend/bisheng/linsight/domain/services/agent_factory.py:52-92]()[src/backend/bisheng/linsight/domain/services/agent_factory.py:105-130]()[src/backend/bisheng/linsight/domain/task_exec.py:24-68]()[src/backend/bisheng/linsight/domain/task_exec.py:95-156]()

## Chat, streaming, and citation terms

| Term | Meaning in this code | Code pointers |
|---|---|---|
| **Chat message** | `ChatMessage` is a schema with message content, type, category, intermediate steps, files, user/session/application identifiers, and feedback fields. `ChatResponse` adds citation registry fields and validates stream event types. [src/backend/bisheng/api/v1/schemas.py:158-195]() | `ChatMessage`, `ChatResponse` |
| **Stream event** | `AsyncStreamingLLMCallbackHandler` sends token responses over a WebSocket as `ChatResponse(type="stream")`; it can also queue reasoning and answer content for later persistence. [src/backend/bisheng/api/v1/callback.py:23-64]() | `AsyncStreamingLLMCallbackHandler.on_llm_new_token` |
| **Tool-call rendering data** | The callback emits intermediate-step text for tool input and output as stream responses. The supplied excerpt establishes these payloads, not the complete frontend rendering behavior. [src/backend/bisheng/api/v1/callback.py:95-129]() | `on_tool_start`, `on_tool_end` |
| **Citation registry item** | A citation item is represented by `CitationRegistryItemSchema`. Chat responses expose `citations` and `citation_registry_items`; assistant tool wrappers collect citation items for web and knowledge retrieval results. [src/backend/bisheng/api/v1/schemas.py:178-185]()[src/backend/bisheng/api/services/assistant_agent.py:49-68]()[src/backend/bisheng/api/services/assistant_agent.py:76-112]() | `CitationRegistryItemSchema`, `AssistantCitationToolWrapper` |
| **Citation handle** | Not established as a standalone type by the supplied excerpts. The workstation chat service imports citation-handle conversion and cleanup helpers, and daily citation helpers produce handles for chunks and web results. [src/backend/bisheng/workstation/domain/services/chat_service.py:25-41]()[src/backend/bisheng/workstation/domain/services/chat_service.py:103-110]() | `HandleStreamConverter`, `handles_for_chunks`, `handles_for_web_results` |
| **Citation collection** | The assistant wrapper annotates web results and RAG documents, collects registry items, caches them, and extends a per-turn collector. [src/backend/bisheng/api/services/assistant_agent.py:76-112]()[src/backend/bisheng/api/services/assistant_agent.py:127-137]() | `collect_web_citation_registry_items`, `collect_rag_citation_registry_items`, `CitationRegistryCollector` |
| **Knowledge chunk format** | The assistant wrapper formats retrieved documents through `KnowledgeUtils.format_retrieved_chunk` and serializes the results as JSON; its comments describe a `<chunk_id>` tool-output format carrying citation keys. [src/backend/bisheng/api/services/assistant_agent.py:102-125]() | `_format_knowledge_results`, `_dump_knowledge_chunks` |

Sources: [src/backend/bisheng/api/v1/schemas.py:158-195]()[src/backend/bisheng/api/v1/callback.py:23-64]()[src/backend/bisheng/api/v1/callback.py:95-129]()[src/backend/bisheng/api/services/assistant_agent.py:49-68]()[src/backend/bisheng/api/services/assistant_agent.py:76-137]()[src/backend/bisheng/workstation/domain/services/chat_service.py:25-41]()[src/backend/bisheng/workstation/domain/services/chat_service.py:103-110]()

### Chat and citation data path

This diagram follows symbols shown in the callback, response schema, and assistant citation wrapper. It distinguishes WebSocket stream payloads from citation collection; it does not assert an unshown client-side rendering implementation. [src/backend/bisheng/api/v1/callback.py:23-64]()[src/backend/bisheng/api/v1/schemas.py:178-195]()[src/backend/bisheng/api/services/assistant_agent.py:76-137]()

**Diagram: Chat stream and citation entities**

```mermaid
flowchart LR
    LLM["LLM token / chunk"] --> Callback["AsyncStreamingLLMCallbackHandler"]
    Callback --> ChatResponse["ChatResponse"]
    ChatResponse --> WebSocket["websocket.send_json"]
    Callback --> StreamQueue["stream_queue"]
    Tool["Assistant tool output"] --> CitationWrapper["AssistantCitationToolWrapper"]
    CitationWrapper --> AnnotateRAG["annotate_rag_documents_with_citations"]
    CitationWrapper --> AnnotateWeb["annotate_web_results_with_citations"]
    AnnotateRAG --> Registry["CitationRegistryItemSchema"]
    AnnotateWeb --> Registry
    Registry --> Collector["CitationRegistryCollector"]
    Registry --> Cache["cache_citation_registry_items"]
    ChatResponse --> CitationFields["citations / citation_registry_items"]
```

Sources: [src/backend/bisheng/api/v1/callback.py:23-64]()[src/backend/bisheng/api/v1/schemas.py:178-195]()[src/backend/bisheng/api/services/assistant_agent.py:76-137]()

## Integration and administrative terms not established by the excerpts

| Term | What can be established from the supplied excerpts |
|---|---|
| **PAT** | Personal access token behavior, token schema, authentication, and management endpoints are not shown in the supplied code excerpts. |
| **DSH** | Desktop integration contracts and model-access behavior are not shown in the supplied code excerpts. |
| **Approval scenario** | Approval scenario definitions, approver resolution, and approval APIs are not shown in the supplied code excerpts. |
| **Channel** | The enum contains `FlowType.CHANNEL_ARTICLE`, but channel repositories, subscriptions, crawling, and article APIs are not shown in the supplied excerpts. [src/backend/bisheng/database/models/flow.py:33-40]() |
| **Unified permission UI** | The excerpts show backend business-action checks, but do not include permission-dialog component definitions or frontend behavior. [src/backend/bisheng/api/services/workflow.py:34-39]() |
| **Quota hierarchy** | The assistant creation endpoint applies `require_quota(QuotaResourceType.ASSISTANT)`, but the quota service implementation and any tenant or organization hierarchy are not included. [src/backend/bisheng/api/v1/assistant.py:87-90]() |

Sources: [src/backend/bisheng/database/models/flow.py:33-40]()[src/backend/bisheng/api/services/workflow.py:34-39]()[src/backend/bisheng/api/v1/assistant.py:87-90]()

## Related schema and response vocabulary

| Term | Meaning in the shown schema |
|---|---|
| **Unified response** | `UnifiedResponseModel` carries `status_code`, `status_message`, and `data`; `resp_200` and `resp_500` construct the corresponding response envelopes. [src/backend/bisheng/api/v1/schemas.py:75-98]() |
| **Flow graph data** | `GraphData` contains `nodes` and `edges`; `ExportedFlow` wraps graph data with name, ID, and description. [src/backend/bisheng/api/v1/schemas.py:47-61]() |
| **Build status** | `BuildStatus` enumerates `success`, `failure`, `started`, and `in_progress`. [src/backend/bisheng/api/v1/schemas.py:38-45]() |
| **Chat category and type** | `ChatMessage` distinguishes a message’s `type` and `category`; `ChatResponse` restricts event types to a defined set such as `start`, `stream`, `end`, `error`, and `file`. [src/backend/bisheng/api/v1/schemas.py:158-195]() |

Sources: [src/backend/bisheng/api/v1/schemas.py:38-61]()[src/backend/bisheng/api/v1/schemas.py:75-98]()[src/backend/bisheng/api/v1/schemas.py:158-195]()