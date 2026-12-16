<!-- source: DeepWiki mcp.deepwiki.com · repo Portkey-AI/gateway · page 3 Provider Integrations · fetched 2026-11-13 -->

# Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.cn.md](.github/CONTRIBUTING.cn.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/README.cn.md](.github/README.cn.md)
- [.github/README.jp.md](.github/README.jp.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [README.md](README.md)
- [docs/images/cookbook-header.png](docs/images/cookbook-header.png)
- [docs/images/cookbooks/101-configs-1.png](docs/images/cookbooks/101-configs-1.png)
- [docs/images/cookbooks/101-configs-2.png](docs/images/cookbooks/101-configs-2.png)
- [src/data/models.json](src/data/models.json)
- [src/data/providers.json](src/data/providers.json)
- [src/globals.ts](src/globals.ts)
- [src/handlers/modelsHandler.ts](src/handlers/modelsHandler.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/iointelligence/api.ts](src/providers/iointelligence/api.ts)
- [src/providers/iointelligence/index.ts](src/providers/iointelligence/index.ts)
- [src/providers/matterai/api.ts](src/providers/matterai/api.ts)
- [src/providers/matterai/chatComplete.ts](src/providers/matterai/chatComplete.ts)
- [src/providers/matterai/index.ts](src/providers/matterai/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/providers/ovhcloud/api.ts](src/providers/ovhcloud/api.ts)
- [src/providers/ovhcloud/chatComplete.ts](src/providers/ovhcloud/chatComplete.ts)
- [src/providers/ovhcloud/index.ts](src/providers/ovhcloud/index.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



Portkey AI Gateway provides a unified interface to over 45 LLM providers and 250+ models [src/globals.ts:117-192](). By normalizing disparate API schemas into a single OpenAI-compatible format, the gateway allows developers to switch between models like `gpt-4o`, `claude-3-5-sonnet`, and `gemini-1.5-pro` by simply changing a header or a config property [src/globals.ts:13-28]().

## Architectural Pattern

Every provider integration in the gateway follows a consistent modular structure located in `src/providers/`. This modularity ensures that the core gateway logic remains decoupled from specific provider quirks.

### The Provider Module Structure
A standard provider integration consists of at least two core files:

1.  **`api.ts`**: Defines the `ProviderAPIConfig`. This file specifies how to construct the base URL, how to handle authentication headers, and how to map unified gateway functions (e.g., `chatComplete`, `embed`) to specific provider endpoints [src/providers/monsterapi/api.ts:3-16]().
2.  **`index.ts`**: The entry point for the provider. It exports a `ProviderConfigs` object that bundles the API configuration, parameter transformations, and response mappings [src/providers/monsterapi/index.ts:8-14](), [src/providers/ovhcloud/index.ts:9-18]().

### Provider Registration
All supported providers are registered in the central `Providers` registry in `src/providers/index.ts` [src/providers/index.ts:78-151](). This registry maps a string identifier (e.g., `anthropic`, `openai`) to its corresponding configuration object. The gateway uses this identifier to resolve the correct transformation logic during request processing.

**Entity Mapping: Code to Integration Logic**

| System Name | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Provider ID** | `VALID_PROVIDERS` | String constants used in headers (e.g., `x-portkey-provider`) [src/globals.ts:117-192](). |
| **API Config** | `ProviderAPIConfig` | Interface defining `getBaseURL`, `getEndpoint`, and `headers` [src/providers/monsterapi/api.ts:3](). |
| **Request Transform** | `ProviderConfig` | Interface for mapping OpenAI parameters to provider fields [src/providers/monsterapi/chatComplete.ts:13](). |
| **Response Transform** | `responseTransforms` | Normalizes provider responses back to OpenAI format [src/providers/monsterapi/index.ts:11-13](). |

**Sources:** `src/providers/index.ts`, `src/providers/monsterapi/api.ts`, `src/providers/monsterapi/chatComplete.ts`, `src/globals.ts`.

## Provider Families

The gateway categorizes integrations into families based on their API signatures and underlying infrastructure.

### OpenAI & Azure OpenAI
The reference implementation. Most other providers are mapped *to* this schema. Azure OpenAI adds complexities such as deployment-based routing and specialized authentication modes like Entra ID [src/middlewares/requestValidator/schema/config.ts:123-126]().
*   For details, see [OpenAI & Azure OpenAI](#3.1).

### Anthropic & Anthropic-Base
Handles the Anthropic Messages API [src/data/providers.json:20-25](). This family includes shared utilities used by other platforms that host Anthropic models (like Vertex AI or Azure AI Inference). It manages specific features like `cache_control` and "Extended Thinking".
*   For details, see [Anthropic & Anthropic-Base](#3.2).

### Google (Gemini & Vertex AI)
Integrates both Google AI Studio (Gemini API) and the enterprise Vertex AI platform [src/data/providers.json:90-109](). It handles OAuth2/JWT authentication and complex multimodal payloads [src/middlewares/requestValidator/schema/config.ts:94-96]().
*   For details, see [Google (Gemini & Vertex AI)](#3.3).

### Amazon Bedrock
A unique integration that uses AWS Signature V4 signing and supports both the `Converse` API and legacy `InvokeModel` paths [src/data/providers.json:34-39](). It requires specific AWS credentials in the config [src/middlewares/requestValidator/schema/config.ts:49-52]().
*   For details, see [Amazon Bedrock](#3.4).

### Azure AI Inference
Covers Azure's unified inference endpoints for models like Llama and Mistral, distinct from the standard Azure OpenAI service [src/providers/index.ts:38-40]().
*   For details, see [Azure AI Inference & Other Azure Services](#3.5).

### OpenAI-Compatible Providers
A large group of providers that natively support the OpenAI schema (e.g., Groq, Mistral, Together AI, Perplexity) [src/data/providers.json:83-88](). These often reuse the `open-ai-base` utilities to minimize code duplication [src/providers/ovhcloud/index.ts:12-15]().
*   For details, see [OpenAI-Compatible Providers](#3.6).

### Specialized & Niche Providers
Providers with unique API shapes, such as image generation specialists (Stability AI), 3D generation (Tripo3D), or local model runners (Ollama) [src/providers/index.ts:93-144](). Includes newer additions like Bytez [src/providers/index.ts:136](), MatterAI [src/providers/index.ts:141](), and IO Intelligence [src/providers/index.ts:148]().
*   For details, see [Specialized & Niche Providers](#3.7).

## Adding a New Provider

To add a new provider to the Portkey AI Gateway:

1.  **Define Constants**: Add the provider name to the `VALID_PROVIDERS` list in `src/globals.ts` [src/globals.ts:117-192]().
2.  **Create Directory**: Create a new folder in `src/providers/{provider-name}/`.
3.  **Implement `api.ts`**: Define the `getBaseURL` and `getEndpoint` logic [src/providers/monsterapi/api.ts:3-16]().
4.  **Implement Transforms**: Define how `chatComplete` or `embed` parameters should be transformed [src/providers/monsterapi/chatComplete.ts:13-58]().
5.  **Export in `index.ts`**: Bundle the configurations into a `ProviderConfigs` object [src/providers/monsterapi/index.ts:8-14]().
6.  **Register**: Import and add the new config to the central `Providers` registry in `src/providers/index.ts` [src/providers/index.ts:78-151]().

**Provider Request Flow**

```mermaid
graph TD
    subgraph "Request Phase"
        "UnifiedRequest"["Unified Request (OpenAI Schema)"] --> "transformToProviderRequest"["transformToProviderRequest"]
        "transformToProviderRequest" --> "ProviderConfig"["ProviderConfig (chatComplete.ts)"]
        "ProviderConfig" --> "ProviderAPIConfig"["ProviderAPIConfig (api.ts)"]
    end

    subgraph "Execution Phase"
        "ProviderAPIConfig" --> "fetch"["fetch(Provider Endpoint)"]
    end

    subgraph "Response Phase"
        "fetch" --> "ResponseTransformers"["Response Transformers"]
        "ResponseTransformers" --> "UnifiedResponse"["Unified Response (OpenAI Schema)"]
    end
```

**Provider Component Associations**

```mermaid
graph LR
    subgraph "src/providers/[provider]/"
        "api.ts"["api.ts (ProviderAPIConfig)"]
        "index.ts"["index.ts (ProviderConfigs)"]
        "chatComplete.ts"["chatComplete.ts (ProviderConfig)"]
    end

    "index.ts" --> "api.ts"
    "index.ts" --> "chatComplete.ts"
    "chatComplete.ts" -.-> "Params"["Params (Unified Template)"]
    "api.ts" --> "getBaseURL"["getBaseURL()"]
    "api.ts" --> "getEndpoint"["getEndpoint()"]
```

**Sources:**
- [src/providers/monsterapi/api.ts:1-18]() (API Config Pattern)
- [src/providers/monsterapi/index.ts:1-16]() (Module Export Pattern)
- [src/providers/monsterapi/chatComplete.ts:13-92]() (Request/Response Transform Pattern)
- [src/providers/index.ts:1-153]() (Central Provider Registry)
- [src/globals.ts:117-192]() (Provider Identifiers)
- [src/data/providers.json:1-110]() (Provider Metadata)

---

