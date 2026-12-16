<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Models and Endpoints UI · fetched 2026-11-13 -->

# Models and Endpoints UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/proxy/_experimental/out/assets/aria-agent.png](litellm/proxy/_experimental/out/assets/aria-agent.png)
- [litellm/proxy/common_utils/registry_read_through.py](litellm/proxy/common_utils/registry_read_through.py)
- [litellm/proxy/management_endpoints/model_access_group_management_endpoints.py](litellm/proxy/management_endpoints/model_access_group_management_endpoints.py)
- [litellm/proxy/management_endpoints/model_management_endpoints.py](litellm/proxy/management_endpoints/model_management_endpoints.py)
- [litellm/proxy/public_endpoints/public_endpoints.py](litellm/proxy/public_endpoints/public_endpoints.py)
- [litellm/types/proxy/management_endpoints/model_management_endpoints.py](litellm/types/proxy/management_endpoints/model_management_endpoints.py)
- [litellm/types/proxy/public_endpoints/public_endpoints.py](litellm/types/proxy/public_endpoints/public_endpoints.py)
- [tests/integration/_support/database_relay.py](tests/integration/_support/database_relay.py)
- [tests/integration/management/test_credential_writes_survive_reload.py](tests/integration/management/test_credential_writes_survive_reload.py)
- [tests/integration/spend/test_daily_activity_key_metadata_query_timeout.py](tests/integration/spend/test_daily_activity_key_metadata_query_timeout.py)
- [tests/integration/spend/test_key_metadata_recovery_dropped_connection.py](tests/integration/spend/test_key_metadata_recovery_dropped_connection.py)
- [tests/unit/integration_support/test_database_relay.py](tests/unit/integration_support/test_database_relay.py)
- [tests/unit/proxy/common_utils/test_registry_read_through.py](tests/unit/proxy/common_utils/test_registry_read_through.py)
- [tests/unit/proxy/management_endpoints/test_model_management_endpoints.py](tests/unit/proxy/management_endpoints/test_model_management_endpoints.py)
- [tests/unit/proxy/public_endpoints/test_public_endpoints.py](tests/unit/proxy/public_endpoints/test_public_endpoints.py)

</details>



This page details the "Models and Endpoints" dashboard section of the LiteLLM Proxy Admin Dashboard. This interface allows administrators and authorized users to manage LLM deployments available through the proxy. It covers adding new models, editing existing model configurations, handling provider-specific fields, configuring auto-routers, managing model access groups, and rendering detailed model views.

## Overview and Scope

The Models and Endpoints dashboard area is hosted under `ui/litellm-dashboard/src/app/(dashboard)/models-and-endpoints/page.tsx`() and serves as the primary management plane for proxy deployments. The interface exposes several core tabs and panels:
* **Deployed Models / All Models Tab**: Handled by `AllModelsTab` [ui/litellm-dashboard/src/app/(dashboard)/models-and-endpoints/components/AllModelsTab.tsx:75]() and `AllModelsTable` [ui/litellm-dashboard/src/app/(dashboard)/models-and-endpoints/components/AllModelsTable.tsx](), rendering paginated, sortable deployments.
* **Add Model**: Managed via `AddModelPanel` [ui/litellm-dashboard/src/app/(dashboard)/models-and-endpoints/panels/AddModelPanel.tsx]() and associated form helper functions.
* **Auto-Routers**: Handles router configurations such as complexity-based routers, managed via `model_management_endpoints.py` [litellm/proxy/management_endpoints/model_management_endpoints.py:1-175]().
* **Model Info View**: Rendered via `ModelInfoView` [ui/litellm-dashboard/src/components/model_info_view.tsx:65]() for inspecting and mutating specific model parameters, handling credentials, and managing credentials lifecycle.

Sources: `ui/litellm-dashboard/src/app/(dashboard)/models-and-endpoints/page.tsx`(), `ui/litellm-dashboard/src/app/(dashboard)/models-and-endpoints/components/AllModelsTab.tsx`(), `litellm/proxy/management_endpoints/model_management_endpoints.py`(), `ui/litellm-dashboard/src/components/model_info_view.tsx`()

## Data Flow for Model Information

The UI retrieves deployment metadata by invoking the `useModelsInfo` hook [ui/litellm-dashboard/src/components/model_info_view.tsx:95](), which queries backend management routes. Retrieved rows are processed through `transformModelData` [ui/litellm-dashboard/src/components/model_info_view.tsx:4]() before being mapped into state tables or detail drawers. Persistence and read-through recovery across proxy replicas are managed via `RegistryReadThrough` [litellm/proxy/common_utils/registry_read_through.py:50-115]() and `ModelRepository` [litellm/repositories/model_repository.py]().

```mermaid
graph TD
    UIComponent["AllModelsTab"] --> HookCall["useModelsInfo"];
    HookCall --> ApiClient["modelInfoV1Call"];
    ApiClient --> RouteEndpoint["/v2/model/info"];
    RouteEndpoint -- "Raw Payload" --> ApiClient;
    ApiClient -- "Model Data" --> HookCall;
    HookCall --> Transform["transformModelData"];
    Transform -- "Transformed Data" --> TableComponent["AllModelsTable"];
    TableComponent --> DetailView["ModelInfoView"];
```
Diagram: Model Information Data Flow and Code Mapping
Sources: `ui/litellm-dashboard/src/app/(dashboard)/models-and-endpoints/components/AllModelsTab.tsx`(), `ui/litellm-dashboard/src/components/model_info_view.tsx`(), `litellm/proxy/common_utils/registry_read_through.py`()

## Adding and Editing Models

Adding or updating a model relies on structured forms that collect parameters, optional guardrails, pricing metadata, and provider-specific credentials. Backend model updates are processed by `patch_model` [litellm/proxy/management_endpoints/model_management_endpoints.py:43]() and `update_model` [litellm/proxy/management_endpoints/model_management_endpoints.py:44]() using Pydantic validation models such as `PatchModelRequest` [litellm/types/proxy/management_endpoints/model_management_endpoints.py:12-35]().

### Provider-Specific Fields and Metadata

When configuring a model, the UI dynamically displays authentication and parameter requirements via `ProviderSpecificFieldsContent` [ui/litellm-dashboard/src/components/add_model/provider_specific_fields.tsx:91](). 
* The component fetches field definitions from `useProviderFields` [ui/litellm-dashboard/src/app/(dashboard)/hooks/providers/useProviderFields:1]().
* Field definitions are mapped using `mapFieldMetadataToUiField` [ui/litellm-dashboard/src/components/add_model/provider_specific_fields.tsx:65]() to determine rendering types (`password`, `select`, `upload`, `textarea`, or `text`).
* Provider definitions and default mappings are backed by public routes like `/public/providers/fields` [litellm/proxy/public_endpoints/public_endpoints.py:102]() and serialised via Pydantic schemas like `ProviderCreateInfo` and `ProviderCredentialField` [litellm/types/proxy/public_endpoints/public_endpoints.py:19-36]().

```mermaid
graph TD
    Panel["AddModelPanel"] --> FieldContent["ProviderSpecificFieldsContent"];
    FieldContent --> HookProvider["useProviderFields"];
    HookProvider --> PublicRoute["/public/providers/fields"];
    FieldContent --> Mapper["mapFieldMetadataToUiField"];
    Mapper --> Render["Form Input Rendering"];
    Detail["ModelInfoView"] --> PatchCall["modelPatchUpdateCall"];
    PatchCall --> BackendRoute["patch_model"];
```
Diagram: Model Mutation and Provider Fields Workflow
Sources: `ui/litellm-dashboard/src/components/add_model/provider_specific_fields.tsx`(), `litellm/proxy/public_endpoints/public_endpoints.py`(), `litellm/types/proxy/public_endpoints/public_endpoints.py`(), `litellm/proxy/management_endpoints/model_management_endpoints.py`(), `ui/litellm-dashboard/src/components/model_info_view.tsx`()

## Auto-Router Configuration and Model Access Groups

Auto-routers act as virtual routing targets distributing requests based on criteria such as input complexity or model tier.
* **Identification**: Deployments configured with prefixes like `auto_router/` are recognized as routers [ui/litellm-dashboard/src/components/model_info_view.tsx:21-24]().
* **Complexity Routing**: Managed via configurations such as `ComplexityRouterConfig`, rubric prompts, and tier thresholds defined under `litellm/router_strategy/complexity_router/` and imported in model management [litellm/proxy/management_endpoints/model_management_endpoints.py:164-175]().
* **Model Access Groups**: Managed via endpoints in `model_access_group_management_endpoints.py` [litellm/proxy/management_endpoints/model_access_group_management_endpoints.py:1-13](), supporting creation (`POST /access_group/new`), updates (`PUT /access_group/{access_group}/update`), and shared group budgeting (`AccessGroupBudgetRequest` [litellm/types/proxy/management_endpoints/model_management_endpoints.py:98-105]()).

Sources: `litellm/proxy/management_endpoints/model_management_endpoints.py`(), `litellm/proxy/management_endpoints/model_access_group_management_endpoints.py`(), `litellm/types/proxy/management_endpoints/model_management_endpoints.py`(), `ui/litellm-dashboard/src/components/model_info_view.tsx`()

## Model Information Views and Credential Linking

The `ModelInfoView` component [ui/litellm-dashboard/src/components/model_info_view.tsx:65]() renders detailed attributes for individual models, integrating several network and state hooks:
* **Cost Mapping**: Utilizes `useModelCostMap` [ui/litellm-dashboard/src/components/model_info_view.tsx:96]() to display input/output pricing per token, backed by cost map loaders [litellm/litellm_core_utils/get_model_cost_map.py]().
* **Credentials Management**: Supports linking existing stored credentials via `ReuseCredentialsModal` [ui/litellm-dashboard/src/components/model_info_view.tsx:30]() or updating credentials through `UpdateModelCredentialsModal` [ui/litellm-dashboard/src/components/model_info_view.tsx:48](). Underlying credential items are queried via `credentialListCall` [ui/litellm-dashboard/src/components/model_info_view.tsx:38]() and managed via `CredentialsRepository` [litellm/repositories/credentials_repository.py]().
* **Resource Deletion**: Triggers clean-up actions using `DeleteResourceModal` [ui/litellm-dashboard/src/components/model_info_view.tsx:28]() which calls `modelDeleteCall` [ui/litellm-dashboard/src/components/model_info_view.tsx:40]() alongside backend synchronization helpers like `sync_access_groups_for_deleted_model` [litellm/proxy/management_helpers/access_group_model_sync.py:106]().

Sources: `ui/litellm-dashboard/src/components/model_info_view.tsx`(), `litellm/repositories/credentials_repository.py`(), `litellm/proxy/management_helpers/access_group_model_sync.py`()

---

