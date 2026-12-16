<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 3 AI Model Provider Integration · fetched 2026-11-19 -->

# AI Model Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locales/en-US/modelProvider.json](locales/en-US/modelProvider.json)
- [locales/zh-CN/modelProvider.json](locales/zh-CN/modelProvider.json)
- [packages/locales/src/default/modelProvider.ts](packages/locales/src/default/modelProvider.ts)
- [packages/locales/src/lobehubOnlineModelDescriptions.test.ts](packages/locales/src/lobehubOnlineModelDescriptions.test.ts)
- [packages/locales/src/lobehubOnlineModelDescriptions.ts](packages/locales/src/lobehubOnlineModelDescriptions.ts)
- [packages/model-bank/package.json](packages/model-bank/package.json)
- [packages/model-bank/src/aiModels/index.ts](packages/model-bank/src/aiModels/index.ts)
- [packages/model-bank/src/const/modelProvider.ts](packages/model-bank/src/const/modelProvider.ts)
- [packages/model-bank/src/modelProviders/index.test.ts](packages/model-bank/src/modelProviders/index.test.ts)
- [packages/model-bank/src/modelProviders/index.ts](packages/model-bank/src/modelProviders/index.ts)
- [packages/model-bank/src/types/aiModel.ts](packages/model-bank/src/types/aiModel.ts)
- [packages/model-runtime/src/core/anthropicCompatibleFactory/handleAnthropicError.ts](packages/model-runtime/src/core/anthropicCompatibleFactory/handleAnthropicError.ts)
- [packages/model-runtime/src/core/streams/anthropic.test.ts](packages/model-runtime/src/core/streams/anthropic.test.ts)
- [packages/model-runtime/src/core/streams/anthropic.ts](packages/model-runtime/src/core/streams/anthropic.ts)
- [packages/model-runtime/src/core/streams/openai/openai.test.ts](packages/model-runtime/src/core/streams/openai/openai.test.ts)
- [packages/model-runtime/src/core/streams/openai/openai.ts](packages/model-runtime/src/core/streams/openai/openai.ts)
- [packages/model-runtime/src/core/streams/openai/responsesStream.test.ts](packages/model-runtime/src/core/streams/openai/responsesStream.test.ts)
- [packages/model-runtime/src/core/streams/openai/responsesStream.ts](packages/model-runtime/src/core/streams/openai/responsesStream.ts)
- [packages/model-runtime/src/core/streams/protocol.test.ts](packages/model-runtime/src/core/streams/protocol.test.ts)
- [packages/model-runtime/src/core/streams/protocol.ts](packages/model-runtime/src/core/streams/protocol.ts)
- [packages/model-runtime/src/core/streams/qwen.test.ts](packages/model-runtime/src/core/streams/qwen.test.ts)
- [packages/model-runtime/src/core/streams/qwen.ts](packages/model-runtime/src/core/streams/qwen.ts)
- [packages/model-runtime/src/core/streams/spark.test.ts](packages/model-runtime/src/core/streams/spark.test.ts)
- [packages/model-runtime/src/core/streams/spark.ts](packages/model-runtime/src/core/streams/spark.ts)
- [packages/model-runtime/src/index.ts](packages/model-runtime/src/index.ts)
- [packages/model-runtime/src/runtimeMap.ts](packages/model-runtime/src/runtimeMap.ts)
- [packages/model-runtime/src/types/chat.ts](packages/model-runtime/src/types/chat.ts)
- [packages/model-runtime/src/types/type.ts](packages/model-runtime/src/types/type.ts)
- [packages/model-runtime/src/utils/modelExtendParams.test.ts](packages/model-runtime/src/utils/modelExtendParams.test.ts)
- [packages/model-runtime/src/utils/modelExtendParams.ts](packages/model-runtime/src/utils/modelExtendParams.ts)
- [packages/types/src/agent/chatConfig.ts](packages/types/src/agent/chatConfig.ts)
- [packages/types/src/user/settings/keyVaults.ts](packages/types/src/user/settings/keyVaults.ts)
- [src/features/ModelSwitchPanel/components/ControlsForm/ControlsForm.tsx](src/features/ModelSwitchPanel/components/ControlsForm/ControlsForm.tsx)
- [src/routes/(main)/[workspaceSlug]/settings/provider/index.test.tsx](src/routes/(main)/[workspaceSlug]/settings/provider/index.test.tsx)
- [src/routes/(main)/settings/provider/index.tsx](src/routes/(main)/settings/provider/index.tsx)
- [src/services/chat/mecha/modelParamsResolver.test.ts](src/services/chat/mecha/modelParamsResolver.test.ts)
- [src/services/chat/mecha/modelParamsResolver.ts](src/services/chat/mecha/modelParamsResolver.ts)

</details>



The AI Model Provider Integration layer is the backbone of LobeHub's multi-model capabilities. It follows a decoupled, two-package architecture designed to separate static model metadata (definitions, pricing, and capabilities) from the execution logic required to interact with various AI provider APIs.

## Architectural Overview

LobeHub separates model concerns into two primary packages:

1.  **`model-bank`**: A registry of static metadata [packages/model-bank/package.json:2-105](). It defines what models exist, what they can do (vision, tool calling, reasoning), and how much they cost.
2.  **`model-runtime`**: An execution abstraction layer [packages/model-runtime/src/index.ts:1-10](). It provides a unified interface to interact with diverse provider SDKs (OpenAI, Anthropic, Google, etc.) and handles the transformation of LobeHub's internal chat protocol into provider-specific formats.

### Model Integration Pipeline

Title: "Chat Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI["UI selects model and reasoning options"]
    end

    subgraph "FrontendSpace"
        A["aiInfraStore"] -- "provides" --> B["aiModelSelectors"]
    end

    subgraph "ConfigurationSpace"
        C["LobeAgentChatConfig"] -- "user settings" --> D["modelParamsResolver"]
        B -- "model capabilities" --> D
        D -- "maps to" --> E["ModelExtendParams"]
    end

    subgraph "ExecutionSpace"
        E -- "passed to" --> F["ModelRuntime"]
        F -- "dispatch via" --> G["providerRuntimeMap"]
        G -- "instantiate" --> H["LobeRuntimeAI Implementation"]
    end

    H -- "HTTPS Request" --> I["AIProviderAPI"]

    style UI stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
Sources: [packages/model-runtime/src/index.ts:1-80](), [packages/types/src/agent/chatConfig.ts:27-201]()

---

## Core Components

### 3.1 Model Bank and Definitions
The `model-bank` package acts as the "Source of Truth" for model characteristics. It uses TypeScript interfaces like `AIChatModelCard` and `AIBaseModelCard` to define context windows, pricing structures, and specific abilities like `functionCall`, `vision`, or `reasoning`.

For details, see [Model Bank and Definitions](#3.1).

Sources: [packages/model-bank/package.json:1-120](), [packages/model-bank/src/types/aiModel.ts:51-88]()

### 3.2 Model Runtime Layer
The `model-runtime` package abstracts the complexity of different LLM APIs. It defines a standard `ModelRuntime` class that orchestrates requests. It also includes factory functions like `createOpenAICompatibleRuntime` to handle multi-provider dispatching and error taxonomy.

For details, see [Model Runtime Layer](#3.2).

Sources: [packages/model-runtime/src/index.ts:1-105]()

### 3.3 Provider Configuration
Providers are enabled and configured through environment variables and internal mapping tables. The system uses a dispatch table to route requests to the correct implementation and manages sensitive credentials securely via user vaults.

For details, see [Provider Configuration](#3.3).

Sources: [packages/model-runtime/src/runtimeMap.ts:1-164]()

### 3.4 Model Localization
To support a global user base, model descriptions and display names are localized via structured JSON files (`locales/*/modelProvider.json`), defining keys for provider settings, UI controls, and model metadata.

For details, see [Model Localization](#3.4).

Sources: [locales/en-US/modelProvider.json:1-103](), [locales/zh-CN/modelProvider.json:1-131]()

### 3.5 Extended Model Parameters
Beyond standard parameters, LobeHub supports extended parameters like reasoning budgets, thinking levels, and adaptive thinking. These are mapped via `modelParamsResolver` and applied through helper utilities such as `applyModelExtendParams`.

For details, see [Extended Model Parameters](#3.5).

Sources: [packages/model-runtime/src/utils/modelExtendParams.ts:1-107](), [src/services/chat/mecha/modelParamsResolver.ts:1-125]()

### 3.6 Image and Video Generation Runtimes
Handling multimodal asset generation via models from providers like Stepfun, Zhipu, and XAI through specific generation pipelines and UI generation stores.

For details, see [Image and Video Generation Runtimes](#3.6).

Sources: [packages/model-runtime/src/index.ts:75-92]()

---

## Code Entity Mapping

This table bridges high-level system concepts to specific code entities and their locations.

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Model Metadata** | `AIChatModelCard` | [packages/model-bank/src/types/aiModel.ts:1-50]() |
| **Runtime Interface** | `ModelRuntime` | [packages/model-runtime/src/index.ts:9]() |
| **Provider Dispatcher** | `providerRuntimeMap` | [packages/model-runtime/src/runtimeMap.ts:1-100]() |
| **Model Parameters** | `applyModelExtendParams` | [packages/model-runtime/src/utils/modelExtendParams.ts:1-50]() |
| **Chat Config** | `LobeAgentChatConfig` | [packages/types/src/agent/chatConfig.ts:31-50]() |

Sources: [packages/model-bank/src/types/aiModel.ts](), [packages/model-runtime/src/index.ts](), [packages/types/src/agent/chatConfig.ts]()

---

