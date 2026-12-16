<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · page 4 Translation Service Providers · fetched 2026-11-19 -->

# Translation Service Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/translation-engines.md](docs/config/translation-engines.md)
- [docs/en/config/translation-engines.md](docs/en/config/translation-engines.md)
- [scripts/testing/analyze-bundle-size.mjs](scripts/testing/analyze-bundle-size.mjs)
- [src/core/config/constants.ts](src/core/config/constants.ts)
- [src/features/settings/ui/services/ServiceCatalog.vue](src/features/settings/ui/services/ServiceCatalog.vue)
- [src/providers/translation/youdao.ts](src/providers/translation/youdao.ts)
- [src/providers/translation/zhipu.ts](src/providers/translation/zhipu.ts)
- [src/services/harness/modelGateway.ts](src/services/harness/modelGateway.ts)
- [src/services/translation/cache.ts](src/services/translation/cache.ts)
- [src/ui/view-model/serviceCatalog.ts](src/ui/view-model/serviceCatalog.ts)
- [tests/aiSdkEndpoints.test.ts](tests/aiSdkEndpoints.test.ts)
- [tests/aiSdkOpenAICompatible.test.ts](tests/aiSdkOpenAICompatible.test.ts)
- [tests/serviceCatalog.test.ts](tests/serviceCatalog.test.ts)

</details>



FluentRead employs a flexible service adapter pattern to decouple translation logic from specific vendor implementations. This architecture allows the extension to support a wide range of providers, from traditional machine translation (MT) engines and free fallback chains to modern Large Language Models (LLMs), local instances like Ollama, and browser-native APIs.

The core of this system resides in the provider registry and the translation broker, which routes requests to the appropriate adapter based on user configuration. For details on individual subsystems, see the child pages linked below.

## Service Dispatcher Architecture

The translation system uses a registry to map service identifiers to specific provider functions. When a translation request is initiated, the system looks up the adapter associated with the configured service ID.

**Translation Dispatcher Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Translation Request"]
        ProvSelect["Selected Provider (e.g., DeepSeek, Google)"]
    end

    subgraph "Code Entity Space"
        Broker["createTranslationBroker [src/services/translation/broker.ts]"]
        Registry["translationProviderRegistry [src/providers/translation/registry.ts]"]
        Config["config.service [src/services/config/store.ts]"]
        MT_Adapters["MT Adapters (microsoft, google, youdao, zhipu)"]
        AI_Adapters["AI SDK Adapters (openai-compatible)"]
    end

    UserReq --> Broker
    ProvSelect --> Config
    Config --> Broker
    Broker -- "Lookup via Registry" --> Registry
    Registry -- "Routes to" --> MT_Adapters
    Registry -- "Routes to" --> AI_Adapters
```
**Sources:**
- `src/providers/translation/registry.ts` ()
- `src/services/translation/broker.ts` ()
- `src/core/config/catalog.ts` ()

## Service Categories

Services are categorized in the `servicesType` catalog to determine UI behavior, credential requirements, and request formatting `[src/core/config/catalog.ts:49-210]()`.

| Category | Description | Examples |
| :--- | :--- | :--- |
| **Machine (MT)** | Traditional translation engines, often supporting batching or free fallback chains. | Microsoft, Google, DeepL, DeepLX, Youdao, Tencent |
| **AI (LLM)** | Generative models using prompt templates, thinking modes, and context. | OpenAI, Claude, Gemini, DeepSeek, Zhipu |
| **AI SDK** | Providers utilizing the Vercel AI SDK OpenAI-compatible transport. | Groq, SiliconCloud, OpenRouter, Custom Endpoints |

**Key Categorization Logic:**
- `servicesType.isMachine(service)`: Returns true if the service is a traditional MT provider `[src/core/config/catalog.ts:190-190]()`.
- `servicesType.isAI(service)`: Returns true if the service is an LLM-based provider `[src/core/config/catalog.ts:191-191]()`.
- `servicesType.isUseToken(service)`: Identifies if the provider requires an API Key/Token `[src/core/config/catalog.ts:197-197]()`.
- `servicesType.isUseModel(service)`: Identifies if a specific model selection is required `[src/core/config/catalog.ts:199-199]()`.

**Sources:**
- `src/core/config/catalog.ts:49-210` ()

---

## Child Pages Overview

### 4.1 Machine Translation Providers
Covers Microsoft, Google, DeepL, DeepLX, Youdao, Tencent, Hunyuan, Xiaoniu, and the free-translation fallback chain (`Microsoft -> DeepLX -> Google -> MyMemory`). Explains authentication patterns (such as Youdao's `appKey`/`appSecret` signature generation `[src/providers/translation/youdao.ts:29-53]()`), CORS workarounds, and batch support.
- **Key Files:** `src/providers/translation/microsoft.ts`, `src/providers/translation/google.ts`, `src/providers/translation/deepl.ts`, `src/providers/translation/youdao.ts`.
- **Details:** See [Machine Translation Providers](#4.1).

### 4.2 AI / LLM Translation Providers
Explores OpenAI-compatible adapters and Vercel AI SDK providers (DeepSeek, Claude, Gemini, Tongyi, Zhipu, Azure OpenAI, MiMo, MiniMax, custom endpoints). Details prompt templates, model thinking modes, custom body merging, and auth derivations like Zhipu's JWT generation from `id.secret` keys `[src/providers/translation/zhipu.ts:31-52]()`.
- **Key Files:** `src/providers/translation/ai-sdk/openai-compatible.ts`, `src/providers/translation/zhipu.ts`, `src/providers/translation/ai-sdk/endpoints.ts`.
- **Details:** See [AI / LLM Translation Providers](#4.2).

### 4.3 Chrome Built-in Translator Integration
Details the browser-native Chrome Translation API path, including the `chrome-translator` provider, preparation request models, offscreen translation bridge, settings preparation flows, and UI verification tests.
- **Key Files:** `src/providers/translation/chrome-translator.ts`, `src/app/offscreen/index.ts`.
- **Details:** See [Chrome Built-in Translator Integration](#4.3).

### 4.4 Service Catalog, Validation and Usage
Presents the service catalog view-model (`ServiceCatalog.vue`, `serviceCatalog.ts`), credential binding and validation, endpoint normalization and URL sanitization `[src/ui/view-model/serviceCatalog.ts:56-84]()`, connection testing (`CONNECTION_TEST_MESSAGE`), and the model usage dashboard with aggregation and request snapshot logging `[src/services/translation/requestSnapshot.ts]`.
- **Key Files:** `src/ui/view-model/serviceCatalog.ts`, `src/features/settings/ui/services/ServiceCatalog.vue`, `src/services/translation/requestSnapshot.ts`.
- **Details:** See [Service Catalog, Validation and Usage](#4.4).

---

## Adding a New Provider

To add a new translation provider to FluentRead:

1. **Define Service ID**: Add the service key to the `services` object in `src/core/config/catalog.ts`.
2. **Categorize**: Add the ID to the relevant `servicesType` sets (`machine`, `AI`, `useToken`, etc.) `[src/core/config/catalog.ts:49-188]()`.
3. **Set Endpoint**: Define the default API URL in the `urls` object in `src/core/config/constants.ts` `[src/core/config/constants.ts:48-77]()`.
4. **Implement Adapter**: Create a new file in `src/providers/translation/`. If the provider is OpenAI-compatible, add its ID to `AI_SDK_SERVICE_IDS` in `src/providers/translation/ai-sdk/endpoints.ts` `[tests/aiSdkEndpoints.test.ts:38-56]()`.
5. **Register**: Import and add the adapter to the `translationProviderRegistry` in `src/providers/translation/registry.ts`.

**Sources:**
- `src/providers/translation/registry.ts` ()
- `src/core/config/catalog.ts` ()
- `src/core/config/constants.ts:48-77` ()

---

