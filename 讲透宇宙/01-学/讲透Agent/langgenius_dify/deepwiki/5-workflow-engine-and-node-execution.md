<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 5 Workflow Engine and Node Execution · fetched 2026-11-13 -->

# Workflow Engine and Node Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/core/app/apps/agent_app/app_config_manager.py](api/core/app/apps/agent_app/app_config_manager.py)
- [api/core/app/apps/agent_app/app_variable_projection.py](api/core/app/apps/agent_app/app_variable_projection.py)
- [api/core/app/apps/base_app_queue_manager.py](api/core/app/apps/base_app_queue_manager.py)
- [api/core/app/apps/message_based_app_queue_manager.py](api/core/app/apps/message_based_app_queue_manager.py)
- [api/core/app/apps/pipeline/pipeline_queue_manager.py](api/core/app/apps/pipeline/pipeline_queue_manager.py)
- [api/core/app/apps/workflow/app_queue_manager.py](api/core/app/apps/workflow/app_queue_manager.py)
- [api/core/workflow/workflow_entry.py](api/core/workflow/workflow_entry.py)
- [api/libs/json_in_md_parser.py](api/libs/json_in_md_parser.py)
- [api/libs/workflow_template_values.py](api/libs/workflow_template_values.py)
- [api/models/agent.py](api/models/agent.py)
- [api/repositories/knowledge/metadata_repository.py](api/repositories/knowledge/metadata_repository.py)
- [api/services/agent/composer_service.py](api/services/agent/composer_service.py)
- [api/services/agent/composer_validator.py](api/services/agent/composer_validator.py)
- [api/services/agent/workflow_publish_service.py](api/services/agent/workflow_publish_service.py)
- [api/services/legacy_model_type_migration.py](api/services/legacy_model_type_migration.py)
- [api/services/rag_pipeline/rag_pipeline.py](api/services/rag_pipeline/rag_pipeline.py)
- [api/services/retention/workflow_run/restore_archived_workflow_run.py](api/services/retention/workflow_run/restore_archived_workflow_run.py)
- [api/services/workflow_draft_variable_service.py](api/services/workflow_draft_variable_service.py)
- [api/services/workflow_service.py](api/services/workflow_service.py)
- [api/tests/unit_tests/core/app/app_config/features/suggested_questions_after_answer/test_manager.py](api/tests/unit_tests/core/app/app_config/features/suggested_questions_after_answer/test_manager.py)
- [api/tests/unit_tests/core/app/apps/agent_app/test_app_config_manager.py](api/tests/unit_tests/core/app/apps/agent_app/test_app_config_manager.py)
- [api/tests/unit_tests/core/app/apps/test_base_app_queue_manager.py](api/tests/unit_tests/core/app/apps/test_base_app_queue_manager.py)
- [api/tests/unit_tests/core/app/apps/test_message_based_app_queue_manager.py](api/tests/unit_tests/core/app/apps/test_message_based_app_queue_manager.py)
- [api/tests/unit_tests/core/app/apps/workflow/test_app_queue_manager.py](api/tests/unit_tests/core/app/apps/workflow/test_app_queue_manager.py)
- [api/tests/unit_tests/core/external_data_tool/test_external_data_fetch.py](api/tests/unit_tests/core/external_data_tool/test_external_data_fetch.py)
- [api/tests/unit_tests/core/rag/extractor/test_csv_extractor.py](api/tests/unit_tests/core/rag/extractor/test_csv_extractor.py)
- [api/tests/unit_tests/core/tools/plugin_tool/test_tool.py](api/tests/unit_tests/core/tools/plugin_tool/test_tool.py)
- [api/tests/unit_tests/core/workflow/test_workflow_entry.py](api/tests/unit_tests/core/workflow/test_workflow_entry.py)
- [api/tests/unit_tests/fields/test_file_fields.py](api/tests/unit_tests/fields/test_file_fields.py)
- [api/tests/unit_tests/libs/test_json_in_md_parser.py](api/tests/unit_tests/libs/test_json_in_md_parser.py)
- [api/tests/unit_tests/libs/test_workflow_template_values.py](api/tests/unit_tests/libs/test_workflow_template_values.py)
- [api/tests/unit_tests/services/agent/test_workflow_publish_service.py](api/tests/unit_tests/services/agent/test_workflow_publish_service.py)
- [api/tests/unit_tests/services/data_migration/test_dependency_discovery_service.py](api/tests/unit_tests/services/data_migration/test_dependency_discovery_service.py)
- [api/tests/unit_tests/services/knowledge/metadata/test_application.py](api/tests/unit_tests/services/knowledge/metadata/test_application.py)
- [api/tests/unit_tests/services/knowledge/test_dataset_read_service.py](api/tests/unit_tests/services/knowledge/test_dataset_read_service.py)
- [api/tests/unit_tests/services/retention/workflow_run/test_restore_archived_workflow_run.py](api/tests/unit_tests/services/retention/workflow_run/test_restore_archived_workflow_run.py)
- [api/tests/unit_tests/services/test_workflow_service.py](api/tests/unit_tests/services/test_workflow_service.py)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/__tests__/knowledge-entrypoints.spec.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/__tests__/knowledge-entrypoints.spec.tsx)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/__tests__/index.spec.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/__tests__/index.spec.tsx)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/classic-settings.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/classic-settings.tsx)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/dialog.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/dialog.tsx)
- [web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/index.tsx](web/features/agent-v2/agent-detail/configure/components/orchestrate/knowledge/index.tsx)

</details>



## Purpose and Scope

This page provides a high-level view of how Dify represents workflows as graphs, prepares runtime state, executes nodes, and exposes results to application and streaming layers. It maps core workflow concepts to code entities in `api/core/workflow/workflow_entry.py` and `api/services/workflow_service.py`. Detailed model implementations, node logic, and subsystems are covered by the child pages.

Sources: [api/core/workflow/workflow_entry.py:119-165](), [api/services/workflow_service.py:1-40]()

---

## Architecture Overview

### Workflow Execution Architecture

`WorkflowEntry` wraps a graph configuration and pre-created runtime state inside a `graphon.engine.Engine`. It configures execution limits via `ExecutionLimitsLayer`, file runtimes, and container handlers. `iter_dify_graph_engine_events` executes the engine and applies compatibility filters for workflow consumers. For models, runtime state, and lifecycle details, see [Workflow Definition and Execution Model](#5.1).

**Diagram: Workflow concepts mapped to execution entities**

```mermaid
flowchart LR
    workflowConfig["graph_config"] --> workflowEntry["WorkflowEntry"]
    workflowEntry --> graph["graphon.graph.Graph"]
    workflowEntry --> runtimeState["graphon.runtime.RuntimeState"]
    graph --> engine["graphon.engine.Engine"]
    runtimeState --> engine
    workflowEntry --> nodeFactory["DifyNodeFactory"]
    engine --> engineEvents["graphon.engine_events.EngineEvent"]
    engineEvents --> eventFilter["filter_engine_events"]
```

Sources: [api/core/workflow/workflow_entry.py:24-29](), [api/core/workflow/workflow_entry.py:50-64](), [api/core/workflow/workflow_entry.py:73-96](), [api/core/workflow/workflow_entry.py:119-165]()

### System Names and Code Entities

To bridge natural language descriptions to the codebase, the following diagram maps core workflow orchestration entities directly to their Python classes and module paths.

**Diagram: Natural language space to code entity space for workflow execution**

```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Space"]
        WEngine["Workflow Engine"]
        NFactory["Node Factory"]
        VarPool["Variable Pool"]
        EvtStream["Event Stream"]
    end

    subgraph CodeSpace["Code Entity Space"]
        WEntry["api/core/workflow/workflow_entry.py:WorkflowEntry"]
        GraphEngine["graphon.engine.Engine"]
        NodeFac["api/core/workflow/node_factory.py:DifyNodeFactory"]
        VariablePoolClass["graphon.runtime.VariablePool"]
        EventFilter["api/core/workflow/workflow_entry.py:iter_dify_graph_engine_events"]
    end

    WEngine --> WEntry
    WEntry --> GraphEngine
    NFactory --> NodeFac
    VarPool --> VariablePoolClass
    EvtStream --> EventFilter
```

Sources: [api/core/workflow/workflow_entry.py:24-29](), [api/core/workflow/workflow_entry.py:73-96](), [api/core/workflow/workflow_entry.py:119-165]()

---

## Workflow Definition and Lifecycle

Workflows are defined by persistent database models (`Workflow`, `WorkflowRun`) and executed via graph definitions loaded into `WorkflowEntry`. The system supports draft management, versioning, and publishing workflows through `WorkflowService` and `WorkflowAgentPublishService`. For details on database schemas and execution models, see [Workflow Definition and Execution Model](#5.1).

**Diagram: Natural language lifecycle to persistence and publish code entities**

```mermaid
flowchart LR
    subgraph NL["Lifecycle Actions"]
        Draft["Draft Edit"]
        Publish["Publish Workflow"]
        Run["Execute Run"]
    end

    subgraph Code["Code Entities"]
        DraftVar["api/services/workflow_draft_variable_service.py:WorkflowDraftVariableService"]
        PublishSvc["api/services/agent/workflow_publish_service.py:WorkflowAgentPublishService"]
        WorkflowSvc["api/services/workflow_service.py:WorkflowService"]
    end

    Draft --> DraftVar
    Publish --> PublishSvc
    Run --> WorkflowSvc
```

Sources: [api/services/workflow_service.py:1-40](), [api/services/workflow_draft_variable_service.py:79-110](), [api/services/agent/workflow_publish_service.py:53-75]()

---

## Node Types and Dependency Injection

Nodes within a workflow graph are instantiated dynamically using `DifyNodeFactory`. The factory maps node type identifiers to concrete implementations such as LLM nodes, HTTP request nodes, and agent nodes. For node factory patterns and dependency injection details, see [Node Factory and Dependency Injection](#5.2).

Sources: [api/core/workflow/workflow_entry.py:24-29](), [api/services/workflow_service.py:33-37]()

---

## Variable Management and Data Flow

Variable management spans system variables, environment variables, conversation variables, and node outputs. `DraftVarLoader` implements `VariableLoader` to fetch draft variables asynchronously or via database sessions, while `VariablePool` manages state during graph execution. For variable pool initialization and selectors, see [Workflow Definition and Execution Model](#5.1) and [Streaming Task Pipelines and Queue Managers](#5.9).

Sources: [api/core/workflow/workflow_entry.py:31-38](), [api/core/workflow/workflow_entry.py:61-64](), [api/services/workflow_draft_variable_service.py:79-110]()

---

## Execution Events, Streaming, and Queue Management

Execution events emitted by the graph engine are filtered and passed to application queue managers like `AppQueueManager` and `WorkflowAppQueueManager`. These managers convert engine events into SSE-compatible `WorkflowQueueMessage` objects for clients. For streaming architectures and task pipelines, see [Streaming Task Pipelines and Queue Managers](#5.9).

Sources: [api/core/workflow/workflow_entry.py:73-96](), [api/core/app/apps/base_app_queue_manager.py:50-109](), [api/core/app/apps/workflow/app_queue_manager.py:19-48]()

---

## Summary of Subsystems and Child Pages

- [Workflow Definition and Execution Model](#5.1) — Workflow and WorkflowRun models, GraphEngine architecture, `VariablePool`, execution lifecycle, and node execution repositories.
- [Node Factory and Dependency Injection](#5.2) — `DifyNodeFactory`, node instantiation, and dependency injection for different node types.
- [LLM Node Implementation](#5.3) — LLM node architecture, prompt construction, memory integration, and model invocation.
- [HTTP Request, Code and Document Extractor Nodes](#5.4) — HTTP request, code, and document extractor nodes, including security considerations.
- [Knowledge Retrieval Node](#5.5) — RAG retrieval integration and node configuration.
- [Human Input Node and Pause-Resume Mechanism](#5.6) — Human input forms, state persistence, and workflow resumption.
- [Agent Node in Workflows](#5.7) — Agent node implementation, strategy resolution, and agent-workflow binding.
- [Workflow Testing and Mock System](#5.8) — Mock node factory, mock configurations, and workflow testing.
- [Streaming Task Pipelines and Queue Managers](#5.9) — Queue managers, task entities, message cycles, and streaming response pipelines.
- [Workflow Comments and Canvas Collaboration](#5.10) — Workflow comments, replies, mentions, and canvas discussion endpoints.
- [Snippets — Reusable Workflow Fragments](#5.11) — Snippet model, service, DSL import/export, and the web snippets UI.

Sources: [api/core/workflow/workflow_entry.py:73-96](), [api/core/workflow/workflow_entry.py:119-165](), [api/core/app/apps/base_app_queue_manager.py:50-91](), [api/core/app/apps/workflow/app_queue_manager.py:19-48]()

---

