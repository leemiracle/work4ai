<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/.env.example](api/.env.example)
- [api/configs/feature/__init__.py](api/configs/feature/__init__.py)
- [api/configs/middleware/__init__.py](api/configs/middleware/__init__.py)
- [api/configs/packaging/__init__.py](api/configs/packaging/__init__.py)
- [api/controllers/console/app/workflow_comment.py](api/controllers/console/app/workflow_comment.py)
- [api/core/app/apps/agent_chat/app_runner.py](api/core/app/apps/agent_chat/app_runner.py)
- [api/core/app/apps/base_app_runner.py](api/core/app/apps/base_app_runner.py)
- [api/core/app/apps/chat/app_runner.py](api/core/app/apps/chat/app_runner.py)
- [api/core/app/apps/completion/app_runner.py](api/core/app/apps/completion/app_runner.py)
- [api/core/callback_handler/index_tool_callback_handler.py](api/core/callback_handler/index_tool_callback_handler.py)
- [api/core/entities/provider_configuration.py](api/core/entities/provider_configuration.py)
- [api/core/memory/token_buffer_memory.py](api/core/memory/token_buffer_memory.py)
- [api/core/plugin/backwards_invocation/app.py](api/core/plugin/backwards_invocation/app.py)
- [api/core/prompt/utils/get_thread_messages_length.py](api/core/prompt/utils/get_thread_messages_length.py)
- [api/core/provider_manager.py](api/core/provider_manager.py)
- [api/core/rag/datasource/retrieval_service.py](api/core/rag/datasource/retrieval_service.py)
- [api/core/rag/retrieval/dataset_retrieval.py](api/core/rag/retrieval/dataset_retrieval.py)
- [api/core/tools/utils/dataset_retriever/dataset_multi_retriever_tool.py](api/core/tools/utils/dataset_retriever/dataset_multi_retriever_tool.py)
- [api/core/tools/utils/dataset_retriever/dataset_retriever_tool.py](api/core/tools/utils/dataset_retriever/dataset_retriever_tool.py)
- [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py](api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py)
- [api/extensions/ext_celery.py](api/extensions/ext_celery.py)
- [api/migrations/versions/2025_03_29_2227-6a9f914f656c_change_documentsegment_and_childchunk_.py](api/migrations/versions/2025_03_29_2227-6a9f914f656c_change_documentsegment_and_childchunk_.py)
- [api/models/account.py](api/models/account.py)
- [api/models/api_based_extension.py](api/models/api_based_extension.py)
- [api/models/comment.py](api/models/comment.py)
- [api/models/credential_permission.py](api/models/credential_permission.py)
- [api/models/dataset.py](api/models/dataset.py)
- [api/models/model.py](api/models/model.py)
- [api/models/oauth.py](api/models/oauth.py)
- [api/models/onboarding.py](api/models/onboarding.py)
- [api/models/provider.py](api/models/provider.py)
- [api/models/source.py](api/models/source.py)
- [api/models/task.py](api/models/task.py)
- [api/models/tools.py](api/models/tools.py)
- [api/models/trigger.py](api/models/trigger.py)
- [api/models/web.py](api/models/web.py)
- [api/models/workflow.py](api/models/workflow.py)
- [api/pyproject.toml](api/pyproject.toml)
- [api/repositories/app/workflow_comment_repository.py](api/repositories/app/workflow_comment_repository.py)
- [api/schedule/queue_monitor_task.py](api/schedule/queue_monitor_task.py)
- [api/services/app/workflow_comment_mention_gateway.py](api/services/app/workflow_comment_mention_gateway.py)
- [api/services/app/workflow_comment_service.py](api/services/app/workflow_comment_service.py)
- [api/services/hit_testing_service.py](api/services/hit_testing_service.py)
- [api/services/model_load_balancing_service.py](api/services/model_load_balancing_service.py)
- [api/tests/unit_tests/core/app/apps/completion/test_app_runner.py](api/tests/unit_tests/core/app/apps/completion/test_app_runner.py)
- [api/tests/unit_tests/core/app/task_pipeline/test_message_cycle_manager.py](api/tests/unit_tests/core/app/task_pipeline/test_message_cycle_manager.py)
- [api/tests/unit_tests/core/callback_handler/test_index_tool_callback_handler.py](api/tests/unit_tests/core/callback_handler/test_index_tool_callback_handler.py)
- [api/tests/unit_tests/core/memory/test_token_buffer_memory.py](api/tests/unit_tests/core/memory/test_token_buffer_memory.py)
- [api/tests/unit_tests/core/rag/retrieval/test_dataset_retrieval.py](api/tests/unit_tests/core/rag/retrieval/test_dataset_retrieval.py)
- [api/tests/unit_tests/core/test_provider_manager.py](api/tests/unit_tests/core/test_provider_manager.py)
- [api/tests/unit_tests/models/test_provider.py](api/tests/unit_tests/models/test_provider.py)
- [api/tests/unit_tests/models/test_workflow.py](api/tests/unit_tests/models/test_workflow.py)
- [api/tests/unit_tests/services/test_agent_service.py](api/tests/unit_tests/services/test_agent_service.py)
- [api/tests/unit_tests/services/test_hit_testing_service.py](api/tests/unit_tests/services/test_hit_testing_service.py)
- [api/tests/unit_tests/services/test_model_load_balancing_service.py](api/tests/unit_tests/services/test_model_load_balancing_service.py)
- [api/uv.lock](api/uv.lock)
- [cli/package.json](cli/package.json)
- [dify-agent/pyproject.toml](dify-agent/pyproject.toml)
- [dify-agent/src/dify_agent/adapters/shell/__init__.py](dify-agent/src/dify_agent/adapters/shell/__init__.py)
- [dify-agent/src/dify_agent/adapters/shell/protocols.py](dify-agent/src/dify_agent/adapters/shell/protocols.py)
- [dify-agent/src/dify_agent/adapters/shell/shellctl.py](dify-agent/src/dify_agent/adapters/shell/shellctl.py)
- [dify-agent/src/dify_agent/runtime_backend/e2b.py](dify-agent/src/dify_agent/runtime_backend/e2b.py)
- [dify-agent/tests/local/dify_agent/adapters/shell/test_shellctl.py](dify-agent/tests/local/dify_agent/adapters/shell/test_shellctl.py)
- [dify-agent/tests/local/dify_agent/runtime_backend/test_e2b.py](dify-agent/tests/local/dify_agent/runtime_backend/test_e2b.py)
- [dify-agent/tests/local/test_packaging.py](dify-agent/tests/local/test_packaging.py)
- [dify-agent/uv.lock](dify-agent/uv.lock)
- [docker/.env.example](docker/.env.example)
- [docker/docker-compose-template.yaml](docker/docker-compose-template.yaml)
- [docker/docker-compose.middleware.yaml](docker/docker-compose.middleware.yaml)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [web/package.json](web/package.json)

</details>



## Purpose and Scope

This page defines codebase-specific terms for onboarding engineers, connecting product and domain language to the code symbols and files used in Dify. It covers core models, workflows, RAG, agents, tools, deployments, and runtime terminology.

Sources: [api/models/model.py:32-56](), [api/models/workflow.py:120-169](), [api/models/dataset.py:146-201]()

## 1. Core Domain Concepts

### Tenant

A `Tenant` is the workspace-level ownership concept used to scope Dify resources. For example, `Dataset` has a `tenant_id` field, and workflow code resolves an app’s owning tenant through its `App.tenant_id`. [api/models/account.py:1-32](), [api/models/model.py:74-95](), [api/models/dataset.py:150-169]()

Sources: [api/models/account.py:1-32](), [api/models/model.py:74-95](), [api/models/dataset.py:150-169]()

### App

An `App` is an application record associated with a tenant. In `api/models/model.py`, application-related types include status and mode references; `WorkflowType.from_app_mode()` maps app mode to a workflow type. [api/models/model.py:32-56](), [api/models/workflow.py:143-154]()

Sources: [api/models/model.py:32-56](), [api/models/workflow.py:143-154]()

### Dataset

A `Dataset` is the persisted knowledge collection model. It stores tenant ownership, permission, data-source and indexing configuration, embedding model information, and retrieval settings. [api/models/dataset.py:150-201]()

Sources: [api/models/dataset.py:150-201]()

### Document

A document is an indexed content item associated with a dataset. The `DocumentDict` shape includes source information, processing timestamps, indexing status, error and pause state, and segment-related counts. [api/models/dataset.py:96-144]()

Sources: [api/models/dataset.py:96-144]()

### Workflow

A `Workflow` stores the graph configuration for a workflow app or chat app workflow mode. The graph represents canvas configuration, including nodes and edges; the model also records tenant, app, type, and version information. [api/models/workflow.py:169-211]()

Sources: [api/models/workflow.py:169-211]()

### Workflow Type

`WorkflowType` distinguishes `WORKFLOW`, `CHAT`, `RAG_PIPELINE`, and `SNIPPET`. Its `from_app_mode()` helper maps app modes to `WORKFLOW` or `CHAT`; the other values identify additional workflow content categories. [api/models/workflow.py:120-154]()

Sources: [api/models/workflow.py:120-154]()

## 2. Retrieval-Augmented Generation (RAG)

### RAG

Retrieval-Augmented Generation (RAG) is the knowledge-retrieval pattern represented in Dify’s dataset settings and workflow types. Dataset configuration includes retrieval-model, reranking, score-threshold, and metadata-filtering fields; `WorkflowType` includes `RAG_PIPELINE`. [api/models/model.py:209-222](), [api/models/workflow.py:120-128]()

Sources: [api/models/model.py:209-222](), [api/models/workflow.py:120-128]()

### KnowledgeFS

**KnowledgeFS** refers to the knowledge system and its associated interface and services. In deployment configuration, the KnowledgeFS Celery worker is a separate worker profile: its image must bundle the KnowledgeFS engine, and the configuration supplies KnowledgeFS-specific environment files and worker settings. [docker/docker-compose.yaml:148-188](), [docker/docker-compose-template.yaml:142-189]()

Sources: [docker/docker-compose.yaml:148-188](), [docker/docker-compose-template.yaml:142-189]()

### VDB

**VDB** means vector database. Dify’s Python workspace declares separately packaged `dify-vdb-*` providers, including Milvus, Qdrant, pgvector, and Weaviate. The API project configures these as workspace sources, separating provider packages from the main API package. [api/uv.lock:22-51](), [api/pyproject.toml:74-112]()

Sources: [api/uv.lock:22-51](), [api/pyproject.toml:74-112]()

### Indexing Technique

`Dataset.indexing_technique` records the indexing approach. The model declares the supported values `high_quality`, `economy`, and `None`; dataset models also import index-technique and index-structure types. [api/models/dataset.py:13-18](), [api/models/dataset.py:150-182]()

Sources: [api/models/dataset.py:13-18](), [api/models/dataset.py:150-182]()

### Retrieval Configuration

Retrieval configuration is represented by typed dataset settings such as `retrieval_model`, `top_k`, score thresholds, reranking options, and metadata-filtering conditions. These fields define configuration shape; the declaration alone does not specify the full retrieval execution path. [api/models/model.py:209-222]()

Sources: [api/models/model.py:209-222]()

## 3. Agent, Tool, and Trigger Concepts

### Agent V2

**Agent V2** denotes the newer agent authoring and roster system, distinguished in the repository structure from classic agent runners. Backend configuration types include `AgentToolConfig` and `AgentModeConfig`. [api/models/model.py:146-160]()

Sources: [api/models/model.py:146-160]()

### Tool

A tool is an action that an agent or workflow can invoke. The model layer exposes agent tool configuration fields such as `provider_type`, `provider_id`, `tool_name`, parameters, and optional plugin or credential identifiers. [api/models/model.py:147-160]()

Sources: [api/models/model.py:147-160]()

### Trigger

A **trigger** is a workflow entry mechanism associated with trigger node types and event-driven execution. The workflow model imports `TRIGGER_PLUGIN_NODE_TYPE` and `is_trigger_node_type`. [api/models/workflow.py:27-29]()

Sources: [api/models/workflow.py:27-29]()

## 4. Reusable Workflow and Skill Concepts

### Snippet

A **snippet** is a reusable workflow fragment represented in workflow terminology by `WorkflowType.SNIPPET`. The workflow model’s enum provides the canonical type string, `snippet`. [api/models/workflow.py:120-128]()

Sources: [api/models/workflow.py:120-128]()

### Skill

A **skill** is a managed, reusable capability associated with agent workflows and prompt execution environments.

Sources: [api/models/workflow.py:120-128]()

## 5. Deployments and Runtime

### Deployments

**Deployments** refers to the management of app releases, environments, and access channels across infrastructure tiers.

Sources: [docker/docker-compose.yaml:148-188]()

### `MODE`

`MODE` selects a container runtime role in Compose configuration. The KnowledgeFS worker configuration sets `MODE: worker`; the broader API/worker mode configuration is shared through Compose anchors and environment files. [docker/docker-compose.yaml:148-188](), [docker/docker-compose-template.yaml:1-18]()

Sources: [docker/docker-compose.yaml:148-188](), [docker/docker-compose-template.yaml:1-18]()

### Celery Worker

A **Celery worker** runs background tasks. The Compose configuration defines shared worker settings and a distinct KnowledgeFS worker profile, including its `MODE`, pool, prefetch multiplier, and task-recycling configuration. [docker/docker-compose.yaml:78-146](), [docker/docker-compose.yaml:148-188]()

Sources: [docker/docker-compose.yaml:78-146](), [docker/docker-compose.yaml:148-188]()

### Go Agent Runtime

The **Go Agent Runtime** is the shell-control and sandbox runtime associated with execution environments, configured with shared tokens for the agent backend. [docker/.env.example:13-15](), [docker/docker-compose.yaml:148-188]()

Sources: [docker/.env.example:13-15](), [docker/docker-compose.yaml:148-188]()

## 6. Configuration and Dependency Terminology

### `VECTOR_STORE`

`VECTOR_STORE` is the deployment configuration concept used to select a vector-store provider. The Compose example notes that vector-store service profiles should match `VECTOR_STORE` when using bundled services; provider packages are declared in the API’s UV workspace. [docker/.env.example:8-11](), [api/pyproject.toml:74-112]()

Sources: [docker/.env.example:8-11](), [api/pyproject.toml:74-112]()

### UV Workspace

The API UV workspace is the Python package workspace declared in `api/pyproject.toml`. Its members include the VDB and trace provider packages, which are also represented as workspace packages in the lockfile. [api/pyproject.toml:74-121](), [api/uv.lock:10-51]()

Sources: [api/pyproject.toml:74-121](), [api/uv.lock:10-51]()

### OpenDAL

**OpenDAL** is a storage abstraction configured through `STORAGE_TYPE=opendal` and OpenDAL-specific settings such as `OPENDAL_SCHEME` and `OPENDAL_FS_ROOT`. [api/.env.example:140-160]()

Sources: [api/.env.example:140-160]()

## 7. Code-Entity Maps

### Diagram: Knowledge Retrieval Terminology Mapped to Declared Code Entities

```mermaid
flowchart LR
    sub5["KnowledgeCollection"] --> sub6["Dataset"]
    sub6 --> sub7["DatasetIndexingTechnique"]
    sub6 --> sub8["DatasetEmbeddingModel"]
    sub9["RetrievalSettings"] --> sub10["DatasetConfigs"]
    sub10 --> sub11["retrieval_model"]
    sub10 --> sub12["reranking_enabled"]
    sub10 --> sub13["metadata_filtering_conditions"]
    sub14["VectorDatabase"] --> sub15["dify_vdb_workspace_packages"]
    sub16["WorkflowCategory"] --> sub17["WorkflowTypeRAG_PIPELINE"]
```

Sources: [api/models/dataset.py:150-201](), [api/models/model.py:209-222](), [api/models/workflow.py:120-128](), [api/pyproject.toml:74-112]()

### Diagram: Agent and Workflow Terminology Mapped to Code Entities

```mermaid
flowchart LR
    sub18["AgentV2"] --> sub19["AgentModeConfig"]
    sub18 --> sub20["AgentToolConfig"]
    sub21["WorkflowCanvas"] --> sub22["Workflow"]
    sub23["WorkflowCategory"] --> sub24["WorkflowType"]
    sub25["ReusableWorkflowFragment"] --> sub26["WorkflowTypeSNIPPET"]
    sub27["TriggerNodeRecognition"] --> sub28["is_trigger_node_type"]
```

Sources: [api/models/model.py:146-160](), [api/models/workflow.py:27-29](), [api/models/workflow.py:120-211]()

### Diagram: Deployment Configuration Mapped to Compose Entities

```mermaid
flowchart LR
    sub29["ComposeRuntimeRole"] --> sub30["MODE"]
    sub31["BackgroundProcessing"] --> sub32["shared_worker_config"]
    sub33["KnowledgeFSBackgroundProcessing"] --> sub34["knowledge_fs_celery_worker"]
    sub35["KnowledgeFSWorkerProfile"] --> sub36["knowledge_fs_celery"]
    sub37["VectorStoreServiceSelection"] --> sub38["COMPOSE_PROFILES"]
    sub39["VectorStoreSelection"] --> sub40["VECTOR_STORE"]
```

Sources: [docker/docker-compose.yaml:78-188](), [docker/.env.example:8-11]()

## 8. Abbreviations

| Term | Meaning in Dify | Code pointer |
|---|---|---|
| API | Application programming interface; the backend package is named `dify-api`. | [api/pyproject.toml:1-4]() |
| RAG | Retrieval-Augmented Generation; represented by dataset retrieval settings and `WorkflowType.RAG_PIPELINE`. | [api/models/model.py:209-222](), [api/models/workflow.py:120-128]() |
| VDB | Vector database; provider packages use the `dify-vdb-*` naming convention. | [api/pyproject.toml:74-112]() |
| UV | Python package and workspace manager used by the API project configuration. | [api/pyproject.toml:74-80]() |
| SSE | Server-Sent Events; the API declares `sseclient-py` and `httpx-sse` dependencies. | [api/pyproject.toml:24-26](), [api/pyproject.toml:54-61]() |

Sources: [api/pyproject.toml:1-4](), [api/pyproject.toml:24-26](), [api/pyproject.toml:54-61](), [api/pyproject.toml:74-112](), [api/models/model.py:209-222](), [api/models/workflow.py:120-128]()