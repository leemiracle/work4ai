<!-- source: DeepWiki mcp.deepwiki.com · repo syrizelink/OpenFic · page 4 LLM Model Provider System · fetched 2026-11-12 -->

# LLM Model Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/models.py
- backend/app/api/schemas/model.py
- backend/app/models/adapters/__init__.py
- backend/app/models/catalog/service.py
- backend/app/models/clients/model_factory.py
- backend/app/models/entities/model_provider.py
- backend/app/models/registry.py
- backend/app/models/services/model_provider_service.py
- backend/app/models/services/model_service.py
- backend/tests/agent_runtime/test_model_factory.py
- backend/tests/api/test_model_providers.py
- backend/tests/api/test_models.py
- backend/tests/models/test_model_provider_catalog_service.py
- backend/tests/models/test_model_provider_service.py
- backend/tests/models/test_model_registry.py
- frontend/src/components/model-capability-tags.tsx
- frontend/src/components/model-id-select.tsx
- frontend/src/components/provider-id-select.css
- frontend/src/components/provider-id-select.tsx
- frontend/src/features/settings/components/connection-form-dialog.tsx
- frontend/src/features/settings/components/connections-settings.tsx
- frontend/src/features/settings/components/model-form-dialog.tsx
- frontend/src/features/settings/components/models-settings.tsx
- frontend/src/features/settings/lib/model-api.ts
- frontend/src/features/settings/lib/provider-utils.ts

</details>



The LLM Model Provider System is a multi-layered abstraction designed to unify disparate AI service providers (OpenAI, Anthropic, Google Gemini, etc.) into a consistent interface for the [AI Agent Runtime](#3). It handles model configuration, API compatibility adapters, credential encryption, and a dynamic model catalog.

## System Architecture

The system follows a factory pattern where a `ModelConfig` is transformed into a `Runnable` chat model via an adapter registry.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Selection (UI)"]
    end

    subgraph "Code Entity Space"
        CatalogService["ModelProviderCatalogService"]
        ProviderService["ModelProviderService"]
        Registry["AdapterRegistry"]
        Factory["model_factory.py"]
        
        subgraph "Adapters"
            OA["OpenAIAdapter"]
            ANT["AnthropicAdapter"]
            GEM["GeminiAdapter"]
        end
    end

    User -->|CRUD| ProviderService
    ProviderService -->|Matches| CatalogService
    ProviderService -->|Requests Adapter| Registry
    Registry --> OA & ANT & GEM
    Factory -->|create_chat_model| Registry
    Factory -->|Returns| LangChainModel["Runnable[LanguageModelInput, BaseMessage]"]

    style OA stroke-dasharray: 5 5
    style ANT stroke-dasharray: 5 5
    style GEM stroke-dasharray: 5 5
```
**Sources:** [backend/app/models/clients/model_factory.py:137-140](), [backend/app/models/registry.py:1-20](), [backend/app/models/services/model_provider_service.py:34-50]()

## Provider Abstraction & Adapters

OpenFic supports both native and compatible provider types. The `AdapterRegistry` manages these mappings, allowing the system to treat a custom OpenAI-compatible endpoint the same as the official OpenAI API while maintaining specific logic for unique providers like DeepSeek or Anthropic.

### Supported Provider Types
| Category | Types | Role |
| :--- | :--- | :--- |
| **Native** | `openai`, `anthropic`, `google-genai`, `deepseek` | Optimized native SDK integrations. |
| **Compatible** | `openai-compatible`, `anthropic-compatible`, `gemini-compatible` | Allows custom URLs and headers for gateways (e.g., OpenRouter, OneAPI). |
| **Specialized** | `ollama`, `nvidia-ai-endpoints`, `groq` | Pre-configured for specific inference backends. |

For implementation details on specific adapters and the factory logic, see **[Model Factory & Adapters](#4.1)**.

**Sources:** [backend/app/models/entities/model_provider.py:38-46](), [backend/app/models/services/model_provider_service.py:24-31](), [backend/app/models/clients/model_factory.py:142-200]()

## Model Catalog & Discovery

The system maintains a comprehensive catalog of AI models via the `ModelProviderCatalogService`. This service bridges the gap between raw API endpoints and human-readable metadata.

*   **Models.dev Integration:** The catalog synchronizes with `models.dev` to provide up-to-date information on model capabilities (e.g., reasoning, tool calling) and pricing [backend/app/models/catalog/service.py:34-66]().
*   **Capability Tags:** Models are tagged with capabilities such as `reasoning` or `tool_use`, which the UI uses to render visual badges [frontend/src/components/model-capability-tags.tsx]().
*   **Automatic Matching:** When a user adds a custom provider, the `match_saved_provider` method attempts to identify the underlying service by URL normalization to apply the correct icon and metadata [backend/app/models/catalog/service.py:228-250]().

For details on CRUD operations and the catalog snapshot mechanism, see **[Provider & Model Management](#4.2)**.

**Sources:** [backend/app/models/catalog/service.py:87-113](), [backend/app/models/services/model_provider_service.py:67-70]()

## Security & Persistence

Sensitive credentials and custom configurations are handled with strict isolation:
*   **Encryption:** `api_key` and `custom_headers` are encrypted using `EncryptionService` before being stored in the SQLite database `model_providers` table [backend/app/models/entities/model_provider.py:33-37](), [backend/app/models/services/model_provider_service.py:205-221]().
*   **Header Normalization:** Custom providers support arbitrary headers (e.g., `X-Title` for OpenRouter), which are normalized and securely retrieved only at runtime [backend/app/models/services/model_provider_service.py:97-157]().
*   **Settings Lock:** During active agent sessions, a "Settings Lock" mechanism prevents modification of providers to ensure execution stability [frontend/src/features/settings/components/connections-settings.tsx:50-55]().

### Data Flow: Configuration to Runtime

```mermaid
sequenceDiagram
    participant UI as Connections UI
    participant MPS as ModelProviderService
    participant DB as SQLite (model_providers)
    participant MF as ModelFactory
    participant LC as LangChain Adapter

    UI->>MPS: Create Provider (API Key + Headers)
    MPS->>MPS: Encrypt Sensitive Data
    MPS->>DB: Persist ModelProvider Entity
    Note over UI, DB: --- Runtime Initiation ---
    MF->>DB: Load ModelProvider
    MF->>MPS: Decrypt API Key & Headers
    MF->>MF: Construct ModelConfig
    MF->>LC: Instantiate Chat Model (e.g. ChatOpenAI)
    LC-->>MF: Return Runnable
```
**Sources:** [backend/app/models/services/model_provider_service.py:180-223](), [backend/app/models/clients/model_factory.py:137-140](), [backend/tests/api/test_model_providers.py:45-74]()

## Reasoning Effort Normalization

A key feature of the OpenFic model system is the normalization of "reasoning effort" across different providers. The `ModelConfig` and `create_chat_model` factory translate a unified `ReasoningEffort` enum (low, medium, high) into provider-specific parameters:
*   **OpenAI:** Maps to the `reasoning_effort` field [backend/app/models/clients/model_factory.py:116]().
*   **Google Gemini:** Maps to `thinking_level` [backend/app/models/clients/model_factory.py:169]().
*   **DeepSeek:** Handled via a specific payload patcher to ensure compatibility with their unique reasoning output format [backend/app/models/clients/model_factory.py:9]().

**Sources:** [backend/app/models/clients/model_factory.py:74-85](), [backend/app/models/clients/model_params.py:19-22]()

---

