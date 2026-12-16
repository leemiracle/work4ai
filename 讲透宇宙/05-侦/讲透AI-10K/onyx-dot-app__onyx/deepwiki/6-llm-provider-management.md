<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 6 LLM Provider Management · fetched 2026-11-19 -->

# LLM Provider Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alembic/versions/37b5864e9cff_dalle3_deprecation.py](backend/alembic/versions/37b5864e9cff_dalle3_deprecation.py)
- [backend/ee/onyx/configs/multi_tenant_gating_config.py](backend/ee/onyx/configs/multi_tenant_gating_config.py)
- [backend/onyx/db/llm.py](backend/onyx/db/llm.py)
- [backend/onyx/error_handling/error_codes.py](backend/onyx/error_handling/error_codes.py)
- [backend/onyx/llm/constants.py](backend/onyx/llm/constants.py)
- [backend/onyx/llm/factory.py](backend/onyx/llm/factory.py)
- [backend/onyx/llm/utils.py](backend/onyx/llm/utils.py)
- [backend/onyx/llm/well_known_providers/constants.py](backend/onyx/llm/well_known_providers/constants.py)
- [backend/onyx/llm/well_known_providers/llm_provider_options.py](backend/onyx/llm/well_known_providers/llm_provider_options.py)
- [backend/onyx/server/manage/llm/api.py](backend/onyx/server/manage/llm/api.py)
- [backend/onyx/server/manage/llm/models.py](backend/onyx/server/manage/llm/models.py)
- [backend/onyx/server/manage/llm/utils.py](backend/onyx/server/manage/llm/utils.py)
- [backend/tests/external_dependency_unit/llm/test_llm_provider.py](backend/tests/external_dependency_unit/llm/test_llm_provider.py)
- [backend/tests/external_dependency_unit/llm/test_llm_provider_api_base.py](backend/tests/external_dependency_unit/llm/test_llm_provider_api_base.py)
- [backend/tests/external_dependency_unit/llm/test_llm_provider_auto_mode.py](backend/tests/external_dependency_unit/llm/test_llm_provider_auto_mode.py)
- [backend/tests/external_dependency_unit/llm/test_llm_provider_default_model_protection.py](backend/tests/external_dependency_unit/llm/test_llm_provider_default_model_protection.py)
- [backend/tests/external_dependency_unit/llm/test_llm_provider_task_defaults.py](backend/tests/external_dependency_unit/llm/test_llm_provider_task_defaults.py)
- [backend/tests/integration/tests/llm_provider/test_llm_provider.py](backend/tests/integration/tests/llm_provider/test_llm_provider.py)
- [backend/tests/integration/tests/llm_provider/test_llm_provider_persona_access.py](backend/tests/integration/tests/llm_provider/test_llm_provider_persona_access.py)
- [backend/tests/unit/onyx/chat/test_send_chat_message_setup_error.py](backend/tests/unit/onyx/chat/test_send_chat_message_setup_error.py)
- [backend/tests/unit/onyx/db/test_llm_sync.py](backend/tests/unit/onyx/db/test_llm_sync.py)
- [backend/tests/unit/onyx/error_handling/test_error_contract.py](backend/tests/unit/onyx/error_handling/test_error_contract.py)
- [backend/tests/unit/onyx/llm/test_factory.py](backend/tests/unit/onyx/llm/test_factory.py)
- [backend/tests/unit/onyx/server/manage/llm/test_fetch_models_api.py](backend/tests/unit/onyx/server/manage/llm/test_fetch_models_api.py)
- [backend/tests/unit/onyx/server/manage/llm/test_llm_provider_utils.py](backend/tests/unit/onyx/server/manage/llm/test_llm_provider_utils.py)
- [backend/tests/unit/onyx/server/manage/llm/test_model_configuration.py](backend/tests/unit/onyx/server/manage/llm/test_model_configuration.py)
- [documentation/developers/guides/chat_new_guide.mdx](documentation/developers/guides/chat_new_guide.mdx)
- [web/src/lib/languageModels/svc.ts](web/src/lib/languageModels/svc.ts)
- [web/src/lib/languageModels/types.ts](web/src/lib/languageModels/types.ts)
- [web/src/sections/modals/languageModels/OpenRouterModal.tsx](web/src/sections/modals/languageModels/OpenRouterModal.tsx)
- [web/src/sections/modals/languageModels/shared.tsx](web/src/sections/modals/languageModels/shared.tsx)

</details>



This page provides a high-level overview of how Onyx manages the configuration, discovery, capabilities, and runtime usage of multiple Large Language Model (LLM) providers. The platform integrates diverse providers—such as OpenAI, Anthropic, Azure, AWS Bedrock, Google Vertex AI, Ollama, OpenRouter, and more—enabling flexible administrative control, model syncing, and runtime selection.

As a parent page, this document outlines the macro architecture and core concepts. For detailed technical specifications, refer to the child pages:
- [Provider Configuration](#6.1) — Details on `LLMConfig` fields, supported providers, and the `LLM` abstract interface.
- [Model Selection Hierarchy](#6.2) — Precedence rules from user overrides to system defaults and the model selector UI.
- [Model Capabilities and Requirements](#6.3) — Capability detection, recommended models metadata, fetch utilities, and runtime requirements.
- [Access Control for LLM Providers](#6.4) — Persona filtering, group restrictions, admin access, and usage budgeting.

For related downstream systems, see [Chat and Conversation System](#4) and [AI Assistants and Personas](#5).

---

## Architecture Overview

The LLM provider management architecture connects administrative setup screens with backend routing, database persistence, and runtime execution factories. Administrators configure and test providers via the admin UI and backend API routes defined in `backend/onyx/server/manage/llm/api.py`. Configurations are stored via SQLAlchemy models in PostgreSQL (`backend/onyx/db/llm.py`), while runtime resolution relies on model resolution functions like `get_llm_for_persona` (`backend/onyx/llm/factory.py`).

### Diagram: LLM Provider Management System Components and Flow

```mermaid
graph TB
    subgraph "Admin UI & Setup"
        AdminUI["Language Models UI"]
        ProviderForm["Form Components (shared.tsx)"]
        FetchModels["fetch*Models Utilities"]
    end
    
    subgraph "FastAPI Layer"
        AdminRouter["admin_router [/admin/llm] (api.py)"]
        BasicRouter["basic_router [/llm] (api.py)"]
    end
    
    subgraph "Backend Core & DB"
        APIHandler["API Handlers (api.py)"]
        DBLayer["DB Functions (db/llm.py)"]
        LLMProviderTable["LLMProvider Model"]
        ModelConfigTable["ModelConfiguration Model"]
    end
    
    subgraph "Runtime Invocation"
        BackendFactory["get_llm_for_persona() (factory.py)"]
        LitellmWrapper["LitellmLLM (multi_llm.py)"]
    end

    AdminUI --> ProviderForm
    ProviderForm --> FetchModels
    FetchModels --> AdminRouter
    ProviderForm --> AdminRouter
    
    AdminRouter --> APIHandler
    BasicRouter --> APIHandler
    
    APIHandler --> DBLayer
    DBLayer --> LLMProviderTable
    DBLayer --> ModelConfigTable
    
    BackendFactory --> DBLayer
    BackendFactory --> LitellmWrapper
```

This modular separation ensures that configuration changes and model discovery do not interfere with active chat request lifecycles.

Sources:
[backend/onyx/server/manage/llm/api.py:185-186](),
[backend/onyx/db/llm.py:14-27](),
[backend/onyx/llm/factory.py:159-180](),
[web/src/sections/modals/languageModels/shared.tsx:80-141]()

---

## Database Schema Overview

Onyx persists provider configurations, associated model details, and granular access control rules using several core database tables.

| Table | Key Columns | Description |
|-------|-------------|-------------|
| `LLMProvider` | `id`, `name`, `provider`, `api_key`, `api_base`, `is_public`, `custom_config` | Stores provider-level connection parameters, auth credentials, and flags. |
| `ModelConfiguration` | `id`, `llm_provider_id`, `name`, `is_visible`, `max_input_tokens`, `supports_image_input` | Stores individual model entries synced or configured for a provider. |
| `LLMProvider__UserGroup` | `llm_provider_id`, `user_group_id` | Associates providers with user groups for access scoping. |
| `LLMProvider__Persona` | `llm_provider_id`, `persona_id` | Associates providers with specific assistants (personas). |

Sources:
[backend/onyx/db/llm.py:14-27](),
[backend/onyx/db/models.py:12-28]()

---

## Provider Configuration

Onyx supports both commercial well-known providers (such as OpenAI, Anthropic, Azure, and AWS Bedrock) and dynamic/self-hosted providers (such as Ollama, OpenRouter, and OpenAI-compatible proxies) identified in `LlmProviderNames` (`backend/onyx/llm/constants.py`). Administrators manage keys, custom base URLs, and parameters using form elements like `APIKeyField` and `APIBaseField` (`web/src/sections/modals/languageModels/shared.tsx`). 

For details on configuration parameters, supported providers, and the underlying `LLM` abstract interface, see [Provider Configuration](#6.1).

Sources:
[backend/onyx/llm/constants.py:11-36](),
[backend/onyx/server/manage/llm/api.py:185-207](),
[web/src/sections/modals/languageModels/shared.tsx:109-195]()

---

## Model Selection Hierarchy

When a user or assistant triggers a generation request, Onyx evaluates a strict precedence hierarchy to determine which provider and model to instantiate. This selection cascade checks user session overrides, assistant-specific configurations, user preferences, and finally system-wide defaults via `get_llm_for_persona` (`backend/onyx/llm/factory.py`).

For details on resolution precedence and the model selector interface, see [Model Selection Hierarchy](#6.2).

Sources:
[backend/onyx/llm/factory.py:159-180]()

---

## Model Capabilities and Requirements

Onyx tracks model properties such as context window limits (`max_input_tokens`), vision support (`supports_image_input`), reasoning effort configurations (`ReasoningEffort`), and decision support. Dynamic providers fetch catalogs live through dedicated endpoints (`backend/onyx/server/manage/llm/api.py`), while static providers rely on vendored metadata and recommendation files (`backend/onyx/llm/well_known_providers/llm_provider_options.py`).

For details on capability detection, fetching utilities, and requirements, see [Model Capabilities and Requirements](#6.3).

Sources:
[backend/onyx/llm/well_known_providers/llm_provider_options.py:81-115](),
[backend/onyx/server/manage/llm/models.py:13-32]()

---

## Access Control for LLM Providers

Access to specific LLM providers is governed by `can_user_access_llm_provider` (`backend/onyx/db/llm.py`). Providers can be restricted to specific user groups (`LLMProvider__UserGroup`) or locked down to individual assistants (`LLMProvider__Persona`). Administrators (`MANAGE_LLMS`) bypass group restrictions, but persona rules remain strictly enforced.

For details on permission scoping, descriptor validation, and budgets, see [Access Control for LLM Providers](#6.4).

Sources:
[backend/onyx/db/llm.py:117-186]()

---

# Bridging Natural Language to Code Entities: LLM Provider System

## Diagram 1: System Architecture and Code Entity Mapping

```mermaid
graph TD
    UserAdmin["Administrator"] -->|Configures via| SharedForm["shared.tsx: APIKeyField / APIBaseField"]
    SharedForm -->|Submits to| AdminAPI["api.py: admin_router"]
    AdminAPI -->|Persists via| DBFunc["db/llm.py: upsert_llm_provider()"]
    DBFunc --> DBModels["db/models.py: LLMProvider & ModelConfiguration"]

    EndUser["Chat User"] -->|Invokes Assistant| Persona["db/models.py: Persona"]
    Persona -->|Resolves model via| Factory["factory.py: get_llm_for_persona()"]
    Factory -->|Instantiates| MultiLLM["multi_llm.py: LitellmLLM"]
    MultiLLM -->|Calls upstream| ThirdParty["LiteLLM Library"]
```

This diagram maps natural language actor roles and operations directly to their corresponding FastAPI routers, React form components, database modules, and execution classes.

Sources:
[backend/onyx/server/manage/llm/api.py:185-186](),
[backend/onyx/db/llm.py:14-44](),
[backend/onyx/llm/factory.py:159-180](),
[web/src/sections/modals/languageModels/shared.tsx:109-195]()

---

## Diagram 2: Runtime Model Resolution Flow

```mermaid
flowchart TB
    StartReq["Chat Request Execution"] --> CheckOverride["LLMOverride / model_configuration_id"]
    CheckOverride -->|Present| ResolveOverride["factory.py: _resolve_provider_and_model()"]
    CheckOverride -->|Absent| CheckPersona["Persona default_model_configuration_id"]
    
    CheckPersona -->|Present| ResolvePersona["Fetch Provider from Persona Config"]
    CheckPersona -->|Absent| FallbackDefault["factory.py: get_default_llm()"]
    
    ResolveOverride --> BuildLLM["Instantiate LLM for Request"]
    ResolvePersona --> BuildLLM
    FallbackDefault --> BuildLLM
    
    BuildLLM --> InvokeLLM["LitellmLLM.invoke()"]
```

This flow diagram illustrates how runtime parameter resolution traverses override layers, persona settings, and defaults within `factory.py`.

Sources:
[backend/onyx/llm/factory.py:97-180]()

---

# References

- [backend/onyx/server/manage/llm/api.py]()
- [backend/onyx/db/llm.py]()
- [backend/onyx/llm/factory.py]()
- [backend/onyx/llm/constants.py]()
- [backend/onyx/llm/well_known_providers/llm_provider_options.py]()
- [web/src/sections/modals/languageModels/shared.tsx]()

---

