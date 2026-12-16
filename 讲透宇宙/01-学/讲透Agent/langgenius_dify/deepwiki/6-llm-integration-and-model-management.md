<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 6 LLM Integration and Model Management · fetched 2026-11-13 -->

# LLM Integration and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/controllers/console/app/workflow_comment.py](api/controllers/console/app/workflow_comment.py)
- [api/core/app/llm/__init__.py](api/core/app/llm/__init__.py)
- [api/core/app/llm/model_access.py](api/core/app/llm/model_access.py)
- [api/core/app/llm/quota.py](api/core/app/llm/quota.py)
- [api/core/app/workflow/layers/__init__.py](api/core/app/workflow/layers/__init__.py)
- [api/core/entities/knowledge_entities.py](api/core/entities/knowledge_entities.py)
- [api/core/entities/provider_configuration.py](api/core/entities/provider_configuration.py)
- [api/core/entities/provider_entities.py](api/core/entities/provider_entities.py)
- [api/core/memory/token_buffer_memory.py](api/core/memory/token_buffer_memory.py)
- [api/core/model_manager.py](api/core/model_manager.py)
- [api/core/plugin/impl/model.py](api/core/plugin/impl/model.py)
- [api/core/plugin/impl/model_runtime.py](api/core/plugin/impl/model_runtime.py)
- [api/core/prompt/utils/get_thread_messages_length.py](api/core/prompt/utils/get_thread_messages_length.py)
- [api/core/provider_manager.py](api/core/provider_manager.py)
- [api/core/trigger/entities/entities.py](api/core/trigger/entities/entities.py)
- [api/core/workflow/node_factory.py](api/core/workflow/node_factory.py)
- [api/core/workflow/node_runtime.py](api/core/workflow/node_runtime.py)
- [api/events/event_handlers/update_provider_when_message_created.py](api/events/event_handlers/update_provider_when_message_created.py)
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
- [api/repositories/app/workflow_comment_repository.py](api/repositories/app/workflow_comment_repository.py)
- [api/services/app/workflow_comment_mention_gateway.py](api/services/app/workflow_comment_mention_gateway.py)
- [api/services/app/workflow_comment_service.py](api/services/app/workflow_comment_service.py)
- [api/services/model_load_balancing_service.py](api/services/model_load_balancing_service.py)
- [api/tests/unit_tests/core/app/llm/test_model_access.py](api/tests/unit_tests/core/app/llm/test_model_access.py)
- [api/tests/unit_tests/core/app/task_pipeline/test_message_cycle_manager.py](api/tests/unit_tests/core/app/task_pipeline/test_message_cycle_manager.py)
- [api/tests/unit_tests/core/memory/test_token_buffer_memory.py](api/tests/unit_tests/core/memory/test_token_buffer_memory.py)
- [api/tests/unit_tests/core/test_model_manager.py](api/tests/unit_tests/core/test_model_manager.py)
- [api/tests/unit_tests/core/test_provider_manager.py](api/tests/unit_tests/core/test_provider_manager.py)
- [api/tests/unit_tests/core/workflow/test_node_factory.py](api/tests/unit_tests/core/workflow/test_node_factory.py)
- [api/tests/unit_tests/core/workflow/test_node_runtime.py](api/tests/unit_tests/core/workflow/test_node_runtime.py)
- [api/tests/unit_tests/models/test_provider.py](api/tests/unit_tests/models/test_provider.py)
- [api/tests/unit_tests/models/test_workflow.py](api/tests/unit_tests/models/test_workflow.py)
- [api/tests/unit_tests/services/test_model_load_balancing_service.py](api/tests/unit_tests/services/test_model_load_balancing_service.py)

</details>



## Purpose and Scope

This page introduces how Dify organizes model providers, tenant configuration, runtime model access, and hosted-model quota handling. It is a parent-page overview; details are covered in the linked child pages.

The main path connects tenant-scoped provider configuration to model invocation, with quota management applying to system-hosted models. For implementation details, see [Provider and Model Architecture](#6.1), [Model Invocation Pipeline](#6.2), [Quota Management and Credit Pools](#6.3), and [Classic Agent Runners (CoT / Function Calling)](#6.4). [api/core/provider_manager.py:43-63]() [api/core/model_manager.py:45-73]() [api/core/app/llm/quota.py:136-174]()

Sources: [api/core/provider_manager.py:43-63](), [api/core/model_manager.py:45-73](), [api/core/app/llm/quota.py:136-174]()

## Provider and Model Architecture

`ProviderManager` coordinates provider configuration, while `ProviderConfiguration` represents tenant-scoped system and custom configuration, model settings, and load-balancing settings. Provider data is represented through entities such as `SystemConfiguration`, `CustomConfiguration`, `ModelSettings`, and quota-related configuration objects. [api/core/provider_manager.py:43-63]() [api/core/entities/provider_configuration.py:84-113]() [api/core/entities/provider_entities.py:61-71]() [api/core/entities/provider_entities.py:83-165]()

For provider catalogs, credential lifecycle, configuration caching, and load-balancing details, see [Provider and Model Architecture](#6.1).

Sources: [api/core/provider_manager.py:43-63](), [api/core/entities/provider_configuration.py:84-113](), [api/core/entities/provider_entities.py:61-71](), [api/core/entities/provider_entities.py:83-165]()

## Model Invocation Pipeline

`ModelInstance` packages a resolved provider/model bundle with credentials and model-type runtime state. It can obtain credentials from the bundle and configure a load-balancing manager when the provider configuration enables load balancing. [api/core/model_manager.py:45-73]() [api/core/model_manager.py:92-143]()

Workflow and other application code can use `DifyCredentialsProvider` and `DifyModelFactory` as adapters for resolving credentials and creating model instances within a run context. For the complete invocation flow and plugin runtime integration, see [Model Invocation Pipeline](#6.2). [api/core/app/llm/model_access.py:18-33]() [api/core/app/llm/model_access.py:87-128]()

Sources: [api/core/model_manager.py:45-73](), [api/core/model_manager.py:92-143](), [api/core/app/llm/model_access.py:18-33](), [api/core/app/llm/model_access.py:87-128]()

### Runtime access: natural-language concepts to code entities

The diagram connects the operational concepts of selecting a provider, resolving credentials, and invoking a model to the code entities shown in the repository. [api/core/provider_manager.py:43-63]() [api/core/app/llm/model_access.py:18-33]() [api/core/app/llm/model_access.py:87-128]() [api/core/model_manager.py:45-73]()

**Diagram: Provider selection and model access**

```mermaid
flowchart LR
    User["Select a tenant provider and model"] --> PM["ProviderManager"]
    PM --> PC["ProviderConfiguration"]
    PC --> DP["DifyCredentialsProvider"]
    DP --> MF["DifyModelFactory"]
    MF --> MM["ModelManager"]
    MM --> MI["ModelInstance"]
    MI --> LB["LBModelManager"]
```

Sources: [api/core/provider_manager.py:43-63](), [api/core/app/llm/model_access.py:18-33](), [api/core/app/llm/model_access.py:87-128](), [api/core/model_manager.py:45-73]()

## Quota and Credit Management

Provider quota configuration distinguishes `PAID`, `FREE`, and `TRIAL` quota types and `TIMES`, `TOKENS`, and `CREDITS` units. `reserve_model_quota_for_model` resolves the tenant’s provider configuration and reserves quota for system-hosted models; reservation objects track commit or release state. [api/core/entities/provider_entities.py:18-39]() [api/core/app/llm/quota.py:44-108]() [api/core/app/llm/quota.py:116-174]()

Message creation also has a provider-update handler that updates provider last-used information and, for applicable system-provider configurations, calculates and deducts quota. For checks, settlement, credit pools, and billing or feature gating, see [Quota Management and Credit Pools](#6.3). [api/events/event_handlers/update_provider_when_message_created.py:95-166]()

Sources: [api/core/entities/provider_entities.py:18-39](), [api/core/app/llm/quota.py:44-108](), [api/core/app/llm/quota.py:116-174](), [api/events/event_handlers/update_provider_when_message_created.py:95-166]()

## Model Settings and Load Balancing

`ModelSettings` captures whether a model is enabled and whether load balancing is enabled, along with its load-balancing configurations. `ModelLoadBalancingService` resolves a tenant’s provider configuration and exposes operations to enable or disable load balancing for a model. [api/core/entities/provider_entities.py:141-165]() [api/services/model_load_balancing_service.py:48-93]()

When `ModelInstance` is initialized, it checks the provider configuration for model load-balancing settings and can create an `LBModelManager`. See [Provider and Model Architecture](#6.1) for configuration and credential details. [api/core/model_manager.py:109-143]()

Sources: [api/core/entities/provider_entities.py:141-165](), [api/services/model_load_balancing_service.py:48-93](), [api/core/model_manager.py:109-143]()

### Configuration and invocation: natural-language concepts to code entities

This diagram maps workspace configuration and hosted quota concepts to the code entities involved in configuration and invocation. [api/core/provider_manager.py:43-63]() [api/core/entities/provider_entities.py:61-91]() [api/core/model_manager.py:45-73]() [api/core/app/llm/quota.py:136-174]()

**Diagram: Workspace model configuration and hosted quota**

```mermaid
flowchart LR
    Admin["Configure workspace provider and model"] --> PM["ProviderManager"]
    PM --> PC["ProviderConfiguration"]
    PC --> MS["ModelSettings"]
    PC --> SC["SystemConfiguration"]
    SC --> QC["QuotaConfiguration"]
    PC --> MI["ModelInstance"]
    MI --> RM["reserve_model_quota_for_model"]
    RM --> MR["ModelQuotaReservation"]
```

Sources: [api/core/provider_manager.py:43-63](), [api/core/entities/provider_entities.py:61-91](), [api/core/entities/provider_entities.py:141-165](), [api/core/model_manager.py:45-73](), [api/core/app/llm/quota.py:44-108](), [api/core/app/llm/quota.py:136-174]()

## Classic Agent Runners (CoT / Function Calling)

Classic agent runners are a separate legacy-runtime topic in this page’s scope. For `BaseAgentRunner`, CoT and function-calling runners, prompt transforms, and agent-chat integration, see [Classic Agent Runners (CoT / Function Calling)](#6.4).

Sources: [api/core/model_manager.py:45-73]()

## Related Links

- [Provider and Model Architecture](#6.1)
- [Model Invocation Pipeline](#6.2)
- [Quota Management and Credit Pools](#6.3)
- [Classic Agent Runners (CoT / Function Calling)](#6.4)

Sources: [api/core/provider_manager.py:43-63](), [api/core/app/llm/model_access.py:87-128](), [api/core/app/llm/quota.py:136-174](), [api/core/model_manager.py:45-73]()

---

