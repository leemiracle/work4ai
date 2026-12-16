<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 14 Agent Roster and Composer System · fetched 2026-11-19 -->

# Agent Roster and Composer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/controllers/console/agent/roster.py](api/controllers/console/agent/roster.py)
- [api/controllers/console/workspace/error.py](api/controllers/console/workspace/error.py)
- [api/controllers/console/workspace/trigger_providers.py](api/controllers/console/workspace/trigger_providers.py)
- [api/fields/agent_fields.py](api/fields/agent_fields.py)
- [api/libs/workflow_template_values.py](api/libs/workflow_template_values.py)
- [api/models/agent.py](api/models/agent.py)
- [api/openapi/markdown/console-openapi.md](api/openapi/markdown/console-openapi.md)
- [api/repositories/knowledge/metadata_repository.py](api/repositories/knowledge/metadata_repository.py)
- [api/services/agent/composer_service.py](api/services/agent/composer_service.py)
- [api/services/agent/composer_validator.py](api/services/agent/composer_validator.py)
- [api/services/agent/roster_service.py](api/services/agent/roster_service.py)
- [api/services/agent/workflow_publish_service.py](api/services/agent/workflow_publish_service.py)
- [api/services/legacy_model_type_migration.py](api/services/legacy_model_type_migration.py)
- [api/services/rag_pipeline/rag_pipeline.py](api/services/rag_pipeline/rag_pipeline.py)
- [api/services/workflow_draft_variable_service.py](api/services/workflow_draft_variable_service.py)
- [api/services/workflow_service.py](api/services/workflow_service.py)
- [api/tests/unit_tests/controllers/console/agent/test_roster.py](api/tests/unit_tests/controllers/console/agent/test_roster.py)
- [api/tests/unit_tests/controllers/console/workspace/test_trigger_providers.py](api/tests/unit_tests/controllers/console/workspace/test_trigger_providers.py)
- [api/tests/unit_tests/libs/test_workflow_template_values.py](api/tests/unit_tests/libs/test_workflow_template_values.py)
- [api/tests/unit_tests/services/agent/test_workflow_publish_service.py](api/tests/unit_tests/services/agent/test_workflow_publish_service.py)
- [api/tests/unit_tests/services/knowledge/metadata/test_application.py](api/tests/unit_tests/services/knowledge/metadata/test_application.py)
- [api/tests/unit_tests/services/knowledge/test_dataset_read_service.py](api/tests/unit_tests/services/knowledge/test_dataset_read_service.py)
- [api/tests/unit_tests/services/test_workflow_service.py](api/tests/unit_tests/services/test_workflow_service.py)
- [packages/contracts/generated/api/console/agent/orpc.gen.ts](packages/contracts/generated/api/console/agent/orpc.gen.ts)
- [packages/contracts/generated/api/console/agent/types.gen.ts](packages/contracts/generated/api/console/agent/types.gen.ts)
- [packages/contracts/generated/api/console/agent/zod.gen.ts](packages/contracts/generated/api/console/agent/zod.gen.ts)
- [packages/contracts/generated/api/console/apps/orpc.gen.ts](packages/contracts/generated/api/console/apps/orpc.gen.ts)
- [packages/contracts/generated/api/console/apps/types.gen.ts](packages/contracts/generated/api/console/apps/types.gen.ts)
- [packages/contracts/generated/api/console/apps/zod.gen.ts](packages/contracts/generated/api/console/apps/zod.gen.ts)
- [packages/contracts/generated/api/console/errors.gen.ts](packages/contracts/generated/api/console/errors.gen.ts)
- [packages/contracts/generated/api/console/workspaces/errors.gen.ts](packages/contracts/generated/api/console/workspaces/errors.gen.ts)
- [packages/contracts/generated/api/console/workspaces/orpc.gen.ts](packages/contracts/generated/api/console/workspaces/orpc.gen.ts)
- [packages/contracts/generated/api/console/workspaces/types.gen.ts](packages/contracts/generated/api/console/workspaces/types.gen.ts)
- [packages/contracts/generated/api/console/workspaces/zod.gen.ts](packages/contracts/generated/api/console/workspaces/zod.gen.ts)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/__tests__/knowledge-entrypoints.spec.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/__tests__/knowledge-entrypoints.spec.tsx)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/__tests__/index.spec.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/__tests__/index.spec.tsx)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/classic-settings.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/classic-settings.tsx)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/dialog.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/dialog.tsx)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/index.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/index.tsx)

</details>



## Purpose and scope

This page gives a high-level map of the Agent V2 backend: roster lifecycle, composer configuration, versioning, and the connections between Agent Apps and workflow agents. It is a parent page; follow the child links for implementation details. The console roster controller depends on `AgentRosterService` and `AgentComposerService`, while the composer routes expose separate operations for workflow agents. [api/controllers/console/agent/roster.py:81-103](), [api/services/agent/composer_service.py:1-50]()

Sources: [api/controllers/console/agent/roster.py:81-103](), [api/services/agent/composer_service.py:1-50]()

## Roster lifecycle at a glance

`AgentRosterService` represents roster agents and their active configuration versions in its serialized responses. The roster distinguishes `AgentScope.ROSTER` from `AgentScope.WORKFLOW_ONLY`; the serialized agent data also includes backing-app and workflow identifiers. The model is connected to drafts, snapshots, and revisions, with response fields distinguishing a user-facing version from an immutable snapshot sequence. For CRUD, backing-app creation, copy/publish flows, and lifecycle rules, see [Agent Roster Service and Lifecycle](#14.1). [api/services/agent/roster_service.py:13-35](), [api/services/agent/roster_service.py:59-126](), [api/fields/agent_fields.py:35-60]()

Sources: [api/services/agent/roster_service.py:13-35](), [api/services/agent/roster_service.py:59-126](), [api/fields/agent_fields.py:35-60]()

## Composer and configuration

The console composer routes dispatch to `AgentComposerService` for both roster Agent Apps and workflow-agent configuration. The workflow composer API loads and saves configuration for a specific workflow app and node; a separate endpoint copies a roster agent configuration into a workflow composer. `ComposerSavePayload` is the shared request shape for composer saves. The detailed strategy dispatch, `AgentSoulConfig` schema, validation, and debug-build behavior are covered in [Agent Composer and Soul Configuration](#14.2). [api/services/agent/composer_service.py:1-50](), [packages/contracts/generated/api/console/agent/types.gen.ts:231-247]()

Sources: [api/services/agent/composer_service.py:1-50](), [packages/contracts/generated/api/console/agent/types.gen.ts:231-247]()

## Natural-language concepts mapped to code

The diagram connects roster and workflow concepts to the code entities named in the backend. It shows the main association points, rather than detailing service internals.

### Diagram: Roster and workflow concepts to backend entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        Roster["Reusable agent roster"]
        Inline["Workflow-specific agent"]
        Soul["Agent configuration"]
        Versions["Draft snapshot revision history"]
    end

    subgraph "Code Entity Space"
        Agent["models.agent.Agent"]
        Scope["AgentScope.ROSTER"]
        WorkflowOnly["AgentScope.WORKFLOW_ONLY"]
        Binding["WorkflowAgentNodeBinding"]
        SoulConfig["models.agent_config_entities.AgentSoulConfig"]
        Draft["AgentConfigDraft"]
        Snapshot["AgentConfigSnapshot"]
        Revision["AgentConfigRevision"]
        RosterService["services.agent.roster_service.AgentRosterService"]
    end

    Roster --> Agent
    Agent --> Scope
    Inline --> Agent
    Agent --> WorkflowOnly
    Inline --> Binding
    Soul --> SoulConfig
    Versions --> Draft
    Versions --> Snapshot
    Versions --> Revision
    RosterService --> Agent
    RosterService --> Snapshot
```

Sources: [api/services/agent/roster_service.py:13-35](), [api/services/agent/roster_service.py:59-126](), [api/fields/agent_fields.py:35-60]()

## Agent Apps, workflow agents, and runtime boundary

Agent V2 has separate console surfaces for roster agents and workflow composer operations. The roster response includes fields such as `app_id`, `backing_app_id`, and workflow identifiers; the workflow composer route is scoped to an app and node. Generated contracts also expose Agent API access information, including chat and messages endpoint fields. Together, these identify the backend-facing boundaries for Agent Apps and workflow agents; runtime execution details are outside this parent page. See [Agent DSL, Packages and Workflow Publishing](#14.3) for workflow publishing and binding behavior. [api/services/agent/roster_service.py:93-111](), [packages/contracts/generated/api/console/agent/types.gen.ts:40-75](), [packages/contracts/generated/api/console/agent/types.gen.ts:102-118]()

### Diagram: Console surfaces and Agent API boundary

```mermaid
graph LR
    subgraph "Natural Language Space"
        Manage["Manage roster Agent Apps"]
        Configure["Configure workflow agent"]
        Publish["Use Agent API"]
        Runtime["Dify Agent Runtime"]
    end

    subgraph "Code Entity Space"
        RosterRoute["controllers.console.agent.roster"]
        RosterService["AgentRosterService"]
        ComposerRoute["WorkflowAgentComposerApi"]
        ComposerService["AgentComposerService"]
        AgentRecord["models.agent.Agent"]
        Soul["AgentSoulConfig"]
        ApiContract["AgentApiAccessResponse"]
        ChatEndpoint["chat_endpoint"]
        MessagesEndpoint["messages_endpoint"]
    end

    Manage --> RosterRoute
    RosterRoute --> RosterService
    RosterService --> AgentRecord
    Configure --> ComposerRoute
    ComposerRoute --> ComposerService
    ComposerService --> Soul
    Publish --> ApiContract
    ApiContract --> ChatEndpoint
    ApiContract --> MessagesEndpoint
    ChatEndpoint -. "runtime-facing integration boundary" .-> Runtime
    MessagesEndpoint -. "runtime-facing integration boundary" .-> Runtime
```

Sources: [api/controllers/console/agent/roster.py:81-103](), [api/services/agent/roster_service.py:59-126](), [api/services/agent/composer_service.py:1-50](), [packages/contracts/generated/api/console/agent/types.gen.ts:102-118]()

## DSL, workflow publishing, and skills

Roster agents and workflow configuration also connect to packaging and publishing concerns. Agent DSL import/export and roster package handling are covered in [Agent DSL, Packages and Workflow Publishing](#14.3); skill creation, packaging, and prompt references are covered in [Skills Management and Packages](#14.4). The generated app contracts include roster-package import error types. [packages/contracts/generated/api/console/apps/types.gen.ts:92-120]()

Sources: [packages/contracts/generated/api/console/apps/types.gen.ts:92-120]()

## Child pages

- [Agent Roster Service and Lifecycle](#14.1) — `AgentRosterService` CRUD, `AgentScope`, backing-app creation, copy/publish flows, and Snapshot/Draft/Revision versioning.
- [Agent Composer and Soul Configuration](#14.2) — `AgentComposerService` strategies, `AgentSoulConfig`, validation, and debug-build isolation.
- [Agent DSL, Packages and Workflow Publishing](#14.3) — Agent DSL export/import, roster packages, and workflow-publish binding behavior.
- [Skills Management and Packages](#14.4) — Backend skill services and the skills UI, including packaging and prompt references.

Sources: [api/services/agent/roster_service.py:13-35](), [api/services/agent/composer_service.py:1-50](), [packages/contracts/generated/api/console/apps/types.gen.ts:92-120]()

---

