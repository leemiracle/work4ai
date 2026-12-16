<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 4 LLM Providers & Model Management · fetched 2026-11-19 -->

# LLM Providers & Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/api/types/provider.ts](console/src/api/types/provider.ts)
- [console/src/pages/Settings/Models/components/modals/CustomProviderModal.test.tsx](console/src/pages/Settings/Models/components/modals/CustomProviderModal.test.tsx)
- [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx](console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx)
- [console/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx](console/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx)
- [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx](console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx)
- [console/src/pages/Settings/Models/index.module.less](console/src/pages/Settings/Models/index.module.less)
- [src/qwenpaw/app/routers/providers.py](src/qwenpaw/app/routers/providers.py)
- [src/qwenpaw/providers/adapters/request_context.py](src/qwenpaw/providers/adapters/request_context.py)
- [src/qwenpaw/providers/anthropic_provider.py](src/qwenpaw/providers/anthropic_provider.py)
- [src/qwenpaw/providers/dashscope_provider.py](src/qwenpaw/providers/dashscope_provider.py)
- [src/qwenpaw/providers/gemini_provider.py](src/qwenpaw/providers/gemini_provider.py)
- [src/qwenpaw/providers/multimodal_prober.py](src/qwenpaw/providers/multimodal_prober.py)
- [src/qwenpaw/providers/ollama_provider.py](src/qwenpaw/providers/ollama_provider.py)
- [src/qwenpaw/providers/openai_chat_model_compat.py](src/qwenpaw/providers/openai_chat_model_compat.py)
- [src/qwenpaw/providers/openai_provider.py](src/qwenpaw/providers/openai_provider.py)
- [src/qwenpaw/providers/openrouter_provider.py](src/qwenpaw/providers/openrouter_provider.py)
- [src/qwenpaw/providers/provider.py](src/qwenpaw/providers/provider.py)
- [src/qwenpaw/providers/provider_manager.py](src/qwenpaw/providers/provider_manager.py)
- [src/qwenpaw/providers/provider_manager_discovery.py](src/qwenpaw/providers/provider_manager_discovery.py)
- [tests/unit/app/routers/test_provider_discovery.py](tests/unit/app/routers/test_provider_discovery.py)
- [tests/unit/local_models/test_llamacpp_backend.py](tests/unit/local_models/test_llamacpp_backend.py)
- [tests/unit/local_models/test_local_model_manager.py](tests/unit/local_models/test_local_model_manager.py)
- [tests/unit/providers/test_anthropic_provider.py](tests/unit/providers/test_anthropic_provider.py)
- [tests/unit/providers/test_dashscope_tool_schema_compat.py](tests/unit/providers/test_dashscope_tool_schema_compat.py)
- [tests/unit/providers/test_gemini_provider.py](tests/unit/providers/test_gemini_provider.py)
- [tests/unit/providers/test_openai_provider.py](tests/unit/providers/test_openai_provider.py)
- [tests/unit/providers/test_opencode_provider.py](tests/unit/providers/test_opencode_provider.py)
- [tests/unit/providers/test_provider_manager.py](tests/unit/providers/test_provider_manager.py)

</details>



## Purpose and Scope

QwenPaw’s model-management layer connects configured providers and model selections to the application’s model APIs and settings UI. It covers remote providers, local inference options, and the model instances used by the agent runtime. This page provides a high-level overview of the subsystem, with implementation details delegated to the respective child pages [src/qwenpaw/providers/provider_manager.py:90-131](), [src/qwenpaw/app/routers/providers.py:66-79](), [console/src/pages/Settings/Models/index.tsx:47-76]().

Sources: [src/qwenpaw/providers/provider_manager.py:90-131](), [src/qwenpaw/app/routers/providers.py:66-79](), [console/src/pages/Settings/Models/index.tsx:47-76]()

## Remote Provider Management

`ProviderManager` maintains separate collections for built-in, custom, and plugin providers, alongside default model slots. Its initialization prepares provider storage, initializes built-ins, loads stored configuration, and applies capability annotations [src/qwenpaw/providers/provider_manager.py:90-133](). The provider API exposes model routes under `/models`, including provider-manager access and model-slot request types [src/qwenpaw/app/routers/providers.py:66-79](), [src/qwenpaw/app/routers/providers.py:99-110](), [src/qwenpaw/app/routers/providers.py:187-198]().

The Models settings page presents provider configuration and model-management flows. `ProviderConfigModal` and `RemoteModelManageModal` support provider settings and model-pool operations through the frontend API [console/src/pages/Settings/Models/index.tsx:23-31](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:43-49](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:83-114](). For provider lifecycle, credentials, discovery, and probing details, see [Remote Provider Management](#4.1).

Sources: [src/qwenpaw/providers/provider_manager.py:90-133](), [src/qwenpaw/app/routers/providers.py:66-79](), [src/qwenpaw/app/routers/providers.py:99-110](), [src/qwenpaw/app/routers/providers.py:187-198](), [console/src/pages/Settings/Models/index.tsx:23-31](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:43-49](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:83-114]()

## Local Model Inference (llama.cpp)

The Models page separates local and cloud provider views, while the local-model management modal exposes local model, download, and server-status state [console/src/pages/Settings/Models/index.tsx:73-76](), [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx:117-168](). QwenPaw’s model documentation describes QwenPaw Local as a llama.cpp-based option and identifies Ollama and LM Studio as other local providers [website/public/docs/models.en.md:7-19]().

For GGUF downloads, local server lifecycle, and the `LocalModelManageModal` interface, see [Local Model Inference (llama.cpp)](#4.2).

Sources: [console/src/pages/Settings/Models/index.tsx:73-76](), [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx:117-168](), [website/public/docs/models.en.md:7-19]()

## Model Factory & Message Normalization

The provider and model APIs represent a selected model as a `ModelSlotConfig` containing `provider_id` and `model`. The backend’s `/models` routes distinguish global and agent-specific selections, while the frontend exposes the corresponding model-slot types [src/qwenpaw/app/routers/providers.py:76-79](), [src/qwenpaw/app/routers/providers.py:187-198](), [console/src/api/types/provider.ts:160-184](). The provider manager imports AgentScope’s `ChatModelBase`, establishing the model abstraction used in this subsystem [src/qwenpaw/providers/provider_manager.py:14-18]().

For AgentScope model construction, message normalization, retry and fallback behavior, and token usage, see [Model Factory & Message Normalization](#4.3).

Sources: [src/qwenpaw/app/routers/providers.py:76-79](), [src/qwenpaw/app/routers/providers.py:187-198](), [console/src/api/types/provider.ts:160-184](), [src/qwenpaw/providers/provider_manager.py:14-18]()

## Architectural Mapping

### Provider Management: Product Concepts to Code Entities

```mermaid
flowchart LR
    subgraph Natural_Language_Space
        ModelSettings["Models settings"]
        ProviderSetup["Configure a provider"]
        Catalog["Manage model catalog"]
    end

    subgraph Code_Entity_Space
        ModelsPage["ModelsPage"]
        ProviderConfigModal["ProviderConfigModal"]
        RemoteModelManageModal["RemoteModelManageModal"]
        ProviderManager["ProviderManager"]
        ModelsRouter["router /models"]
        ProviderInfo["ProviderInfo"]
    end

    ModelSettings --> ModelsPage
    ProviderSetup --> ProviderConfigModal
    Catalog --> RemoteModelManageModal
    ModelsPage --> ProviderConfigModal
    ModelsPage --> RemoteModelManageModal
    ProviderConfigModal --> ModelsRouter
    RemoteModelManageModal --> ModelsRouter
    ModelsRouter --> ProviderManager
    ProviderManager --> ProviderInfo
```

Sources: [console/src/pages/Settings/Models/index.tsx:47-76](), [console/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx:22-33](), [console/src/pages/Settings/Models/components/modals/RemoteModelManageModal.tsx:19-49](), [src/qwenpaw/app/routers/providers.py:66-110](), [src/qwenpaw/providers/provider_manager.py:90-117](), [src/qwenpaw/providers/provider.py:131-158]()

### Model Selection: User Settings to Runtime-Facing Slot

```mermaid
flowchart LR
    subgraph Natural_Language_Space
        ChooseProvider["Choose local or cloud provider"]
        ChooseModel["Choose model"]
        SetDefault["Set global or agent model"]
    end

    subgraph Code_Entity_Space
        ModelsPage["ModelsPage"]
        ProviderInfo["ProviderInfo"]
        ModelInfo["ModelInfo"]
        ModelSlotRequest["ModelSlotRequest"]
        ModelSlotConfig["ModelSlotConfig"]
        ActiveModelsInfo["ActiveModelsInfo"]
        ProviderManager["ProviderManager"]
    end

    ChooseProvider --> ModelsPage
    ChooseModel --> ProviderInfo
    ProviderInfo --> ModelInfo
    SetDefault --> ModelSlotRequest
    ModelSlotRequest --> ModelSlotConfig
    ModelSlotConfig --> ActiveModelsInfo
    ProviderManager --> ActiveModelsInfo
```

Sources: [console/src/pages/Settings/Models/index.tsx:47-76](), [console/src/api/types/provider.ts:12-75](), [console/src/api/types/provider.ts:77-107](), [console/src/api/types/provider.ts:160-184](), [src/qwenpaw/app/routers/providers.py:187-198](), [src/qwenpaw/app/routers/providers.py:113-129](), [src/qwenpaw/providers/provider_manager.py:90-108]()

## Child Pages

- [Remote Provider Management](#4.1) — `ProviderManager` lifecycle, built-in/custom/plugin providers, API key encryption, model catalog and discovery, and multimodal probing.
- [Local Model Inference (llama.cpp)](#4.2) — Local inference, GGUF downloads from HuggingFace/ModelScope, server lifecycle, and `LocalModelManageModal`.
- [Model Factory & Message Normalization](#4.3) — AgentScope model creation, cross-provider normalization, media capping, retry/fallback/rate-limited chat models, and token usage.

Sources: [src/qwenpaw/providers/provider_manager.py:90-117](), [console/src/pages/Settings/Models/index.tsx:47-76](), [console/src/pages/Settings/Models/components/modals/LocalModelManageModal.tsx:117-168](), [src/qwenpaw/app/routers/providers.py:66-79]()

---

