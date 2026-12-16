<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 4 AI Integration · fetched 2026-11-19 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/credentials_service.py](api/credentials_service.py)
- [api/routers/models.py](api/routers/models.py)
- [docs/4-AI-PROVIDERS/index.md](docs/4-AI-PROVIDERS/index.md)
- [docs/5-CONFIGURATION/ai-providers.md](docs/5-CONFIGURATION/ai-providers.md)
- [open_notebook/ai/connection_tester.py](open_notebook/ai/connection_tester.py)
- [open_notebook/ai/model_discovery.py](open_notebook/ai/model_discovery.py)
- [open_notebook/ai/models.py](open_notebook/ai/models.py)
- [open_notebook/ai/provider_registry.py](open_notebook/ai/provider_registry.py)
- [open_notebook/ai/provision.py](open_notebook/ai/provision.py)
- [open_notebook/utils/url_validation.py](open_notebook/utils/url_validation.py)
- [tests/test_anthropic_compatible_provider.py](tests/test_anthropic_compatible_provider.py)
- [tests/test_connection_test_classification.py](tests/test_connection_test_classification.py)
- [tests/test_credentials_api.py](tests/test_credentials_api.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_models_api.py](tests/test_models_api.py)
- [tests/test_podcast_anthropic_compatible.py](tests/test_podcast_anthropic_compatible.py)
- [tests/test_url_validation.py](tests/test_url_validation.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the AI integration architecture in Open Notebook, covering credential management, model provisioning, and provider abstraction. Open Notebook supports 24+ AI providers for chat, embedding, speech-to-text (STT), and text-to-speech (TTS) modalities [docs/4-AI-PROVIDERS/index.md:83-107]().

This is a parent page. For detailed technical implementations, refer to the child pages:
- **Multi-Provider Support**: Documenting supported AI providers, their capabilities across LLM, embedding, STT, and TTS modalities, the provider registry, and the credential system. For details, see [Multi-Provider Support](#4.1).
- **Esperanto Abstraction Layer**: Explaining the role of the `esperanto` library in abstracting AI providers, `provision.py`, and the factory pattern. For details, see [Esperanto Abstraction Layer](#4.2).
- **Model Configuration & Selection**: Documenting model discovery, registration, default models, endpoint overrides, and the fallback system. For details, see [Model Configuration & Selection](#4.3).

Sources: [docs/4-AI-PROVIDERS/index.md:83-107]()

---

## Architecture Overview

The AI integration layer sits between application workflows (such as chat, search, and podcast generation) and external AI service providers. It unifies cloud-native models, enterprise setups, and local runners through a secure credential storage system and provider registry.

### AI Integration Architecture

```mermaid
graph TB
    subgraph "Frontend"
        FE_APIKeys["frontend/src/app/(dashboard)/settings/api-keys/page.tsx"]:::code
        FE_useCredentials["useCredentials"]:::code
        FE_credentialsApi["credentialsApi"]:::code

        FE_APIKeys --> FE_useCredentials
        FE_useCredentials --> FE_credentialsApi
    end
    
    subgraph "API_Layer"
        API_RouterCred["api.routers.credentials.py"]:::code
        API_CredService["api.credentials_service.py"]:::code
        Domain_Credential["open_notebook.domain.credential.Credential"]:::code

        FE_credentialsApi -- "POST /api/credentials" --> API_RouterCred
        API_RouterCred --> API_CredService
        API_CredService --> Domain_Credential
    end

    subgraph "AI_Core"
        AI_AIFactory["esperanto.AIFactory"]:::code
        AI_provisionKeys["open_notebook.ai.key_provider.provision_provider_keys"]:::code
        AI_ModelRegistry["open_notebook.ai.provider_registry.PROVIDERS"]:::code

        AI_provisionKeys -- "Loads from" --> Domain_Credential
        AI_AIFactory -- "Abstracts" --> AI_ModelRegistry
    end

    subgraph "Storage"
        DB_CredentialTable["SurrealDB_credential_table"]
        Domain_Credential -- "Persists to" --> DB_CredentialTable
    end

    classDef code font-family:monospace, font-weight:bold;
```

For detailed multi-provider support details, see [Multi-Provider Support](#4.1). For abstraction details, see [Esperanto Abstraction Layer](#4.2).

Sources: [open_notebook/ai/provider_registry.py:1-76](), [api/credentials_service.py:10-58]()

---

## Credential Management & Security

Open Notebook manages AI provider keys through database-backed `Credential` records encrypted using `OPEN_NOTEBOOK_ENCRYPTION_KEY` [api/credentials_service.py:64-70](). The provider registry (`open_notebook/ai/provider_registry.py`) serves as the single source of truth for provider metadata, environment configuration, and modalities [open_notebook/ai/provider_registry.py:1-25]().

| Provider Category | Examples | Key Configuration Fields |
|:---|:---|:---|
| **Cloud** | OpenAI, Anthropic, OpenRouter, DeepSeek | `api_key` |
| **Local** | Ollama, oMLX, OpenAI-Compatible | `base_url`, `api_key` (optional) |
| **Enterprise** | Azure OpenAI, Vertex AI | `endpoint`, `project`, `location`, `credentials_path` |

For deep dives into the credential system and supported provider capabilities, see [Multi-Provider Support](#4.1).

Sources: [api/credentials_service.py:50-180](), [open_notebook/ai/provider_registry.py:31-76]()

---

## Model Provisioning & Abstraction Layer

The application uses the `esperanto` library to abstract underlying provider APIs into unified model types (`LanguageModel`, `EmbeddingModel`, `SpeechToTextModel`, `TextToSpeechModel`) [open_notebook/ai/connection_tester.py:17-23](). Provisioning utilities handle fallback configuration, environment variable migration, and dynamic endpoint resolution.

### Provisioning Flow

```mermaid
sequenceDiagram
    participant App as Workflow
    participant MM as ModelManager
    participant DB as SurrealDB
    participant KP as open_notebook.ai.key_provider
    participant ESP as esperanto.AIFactory

    App->>MM: get_model(model_id)
    MM->>DB: Fetch Model Record
    DB-->>MM: Model(provider, credential_id)
    alt Has Credential
        MM->>DB: Get Credential Object
        DB-->>MM: Credential
        MM->>MM: to_esperanto_config()
    else No Credential
        MM->>KP: provision_provider_keys(provider)
        KP-->>MM: Env Vars Loaded
    end
    MM->>ESP: AIFactory create methods
    ESP-->>MM: Model Instance
    MM-->>App: Ready-to-use Model
```

For details on the `esperanto` abstraction layer, `provision.py`, and factory patterns, see [Esperanto Abstraction Layer](#4.2).

Sources: [open_notebook/ai/models.py:1-79](), [open_notebook/ai/connection_tester.py:17-23]()

---

## Model Configuration, Discovery & Selection

Models can be automatically discovered from providers via endpoints like `/models` or registered manually [open_notebook/ai/model_discovery.py:1-29](). Discovered models are classified into modalities using name-pattern rules and capability flags [open_notebook/ai/model_discovery.py:44-209](). Default model assignments (chat, embedding, TTS, STT) are managed globally via the `DefaultModels` record [open_notebook/ai/models.py:165-179]().

For detailed model discovery, registration, default model assignments, and the fallback system, see [Model Configuration & Selection](#4.3).

Sources: [open_notebook/ai/model_discovery.py:1-209](), [open_notebook/ai/models.py:165-179]()

---

