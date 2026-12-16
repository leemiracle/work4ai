<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/ai · page 3 Provider Ecosystem · fetched 2026-11-19 -->

# Provider Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ai-functions/src/generate-text/anthropic/workload-identity-federation.ts](examples/ai-functions/src/generate-text/anthropic/workload-identity-federation.ts)
- [examples/ai-functions/src/generate-text/google/vertex-anthropic-eu-multi-region.ts](examples/ai-functions/src/generate-text/google/vertex-anthropic-eu-multi-region.ts)
- [examples/ai-functions/src/generate-text/mistral/web-search-tool.ts](examples/ai-functions/src/generate-text/mistral/web-search-tool.ts)
- [examples/ai-functions/src/lib/anthropic-workload-identity.ts](examples/ai-functions/src/lib/anthropic-workload-identity.ts)
- [examples/ai-functions/src/stream-text/mistral/web-search-tool.ts](examples/ai-functions/src/stream-text/mistral/web-search-tool.ts)
- [examples/next-google-vertex/package.json](examples/next-google-vertex/package.json)
- [packages/amazon-bedrock/CHANGELOG.md](packages/amazon-bedrock/CHANGELOG.md)
- [packages/amazon-bedrock/package.json](packages/amazon-bedrock/package.json)
- [packages/anthropic/CHANGELOG.md](packages/anthropic/CHANGELOG.md)
- [packages/anthropic/package.json](packages/anthropic/package.json)
- [packages/anthropic/src/anthropic-files.test.ts](packages/anthropic/src/anthropic-files.test.ts)
- [packages/anthropic/src/anthropic-files.ts](packages/anthropic/src/anthropic-files.ts)
- [packages/anthropic/src/anthropic-provider.test-d.ts](packages/anthropic/src/anthropic-provider.test-d.ts)
- [packages/anthropic/src/anthropic-provider.test.ts](packages/anthropic/src/anthropic-provider.test.ts)
- [packages/anthropic/src/anthropic-provider.ts](packages/anthropic/src/anthropic-provider.ts)
- [packages/azure/CHANGELOG.md](packages/azure/CHANGELOG.md)
- [packages/azure/package.json](packages/azure/package.json)
- [packages/google-vertex/CHANGELOG.md](packages/google-vertex/CHANGELOG.md)
- [packages/google-vertex/package.json](packages/google-vertex/package.json)
- [packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.test.ts](packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.test.ts)
- [packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.ts](packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.ts)
- [packages/google/CHANGELOG.md](packages/google/CHANGELOG.md)
- [packages/google/package.json](packages/google/package.json)
- [packages/google/src/google-provider.test.ts](packages/google/src/google-provider.test.ts)
- [packages/google/src/google-provider.ts](packages/google/src/google-provider.ts)
- [packages/google/src/google-supported-file-url.test.ts](packages/google/src/google-supported-file-url.test.ts)
- [packages/google/src/google-supported-file-url.ts](packages/google/src/google-supported-file-url.ts)
- [packages/mistral/CHANGELOG.md](packages/mistral/CHANGELOG.md)
- [packages/mistral/package.json](packages/mistral/package.json)
- [packages/mistral/src/index.ts](packages/mistral/src/index.ts)
- [packages/mistral/src/mistral-conversation-language-model.test.ts](packages/mistral/src/mistral-conversation-language-model.test.ts)
- [packages/mistral/src/mistral-conversation-prepare-tools.test.ts](packages/mistral/src/mistral-conversation-prepare-tools.test.ts)
- [packages/mistral/src/mistral-provider.ts](packages/mistral/src/mistral-provider.ts)
- [packages/openai/CHANGELOG.md](packages/openai/CHANGELOG.md)
- [packages/openai/package.json](packages/openai/package.json)
- [packages/openai/src/index.ts](packages/openai/src/index.ts)
- [packages/openai/src/openai-provider.ts](packages/openai/src/openai-provider.ts)
- [packages/provider-utils/CHANGELOG.md](packages/provider-utils/CHANGELOG.md)
- [packages/provider-utils/package.json](packages/provider-utils/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Provider Ecosystem encompasses over 15 AI provider integration packages that implement the unified provider interface specification, enabling seamless switching between different AI services. This page covers the provider abstraction layer, package organization, major commercial providers, cloud platform adapters, and specialized model providers.

For detailed information about the provider specification, see [Provider Architecture and V4 Specification](#3.1).

## Provider Package Organization

The provider ecosystem is structured as a collection of independent npm packages under the `@ai-sdk/` scope. Each package implements model interfaces defined in `@ai-sdk/provider` [packages/openai/package.json:50-53]() and utilizes helper utilities from `@ai-sdk/provider-utils` [packages/google/package.json:50-53]().

### Provider Package Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Core["Core Provider Spec"]
        NL_OpenAI["OpenAI Cloud API"]
        NL_Google["Google Gemini Cloud"]
    end
    
    subgraph "CodeEntitySpace"
        PROVIDER["@ai-sdk/provider<br/>LanguageModelV4<br/>EmbeddingModelV4"]
        OPENAI["@ai-sdk/openai<br/>OpenAIChatLanguageModel<br/>OpenAIResponsesLanguageModel"]
        GOOGLE["@ai-sdk/google<br/>GoogleGenerativeAILanguageModel"]
        UTILS["@ai-sdk/provider-utils<br/>postJsonToApi()<br/>loadApiKey()"]
    end
    
    NL_Core --> PROVIDER
    NL_OpenAI --> OPENAI
    NL_Google --> GOOGLE
    PROVIDER --> OPENAI
    PROVIDER --> GOOGLE
    UTILS --> OPENAI
```

**Diagram: Provider Package Hierarchy and Code Entities**

Sources: [pnpm-lock.yaml:149-177](), [packages/anthropic/package.json:50-53](), [packages/google/package.json:50-53](), [packages/google-vertex/package.json:86-93]()

## Provider Abstraction Layer

The provider abstraction layer relies on the **V4 specification** for language, embedding, image, speech, and transcription models, enforcing standard contracts like `doGenerate`, `doStream`, and `doEmbed`. For details, see [Provider Architecture and V4 Specification](#3.1).

### Provider Interface Implementation Contracts

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Gen["Text Generation Service"]
        NL_Embed["Vector Embeddings Service"]
    end
    
    subgraph "CodeEntitySpace"
        LMV4["LanguageModelV4<br/>doGenerate()<br/>doStream()"]
        EMV4["EmbeddingModelV4<br/>doEmbed()"]
        OPENAI_RESP["OpenAIResponsesLanguageModel"]
        ANTH_MSG["AnthropicMessagesLanguageModel"]
        GOOGLE_GEN["GoogleGenerativeAILanguageModel"]
    end
    
    NL_Gen --> LMV4
    NL_Embed --> EMV4
    LMV4 --> OPENAI_RESP
    LMV4 --> ANTH_MSG
    LMV4 --> GOOGLE_GEN
```

**Diagram: Provider Interface Implementation Contracts**

Sources: [packages/anthropic/package.json:37-49](), [packages/google/package.json:37-49](), [packages/openai/package.json:37-49]()

## Major Commercial Providers

- **OpenAI Provider**: Supports both the Chat Completions and Responses APIs via `OpenAIChatLanguageModel` and `OpenAIResponsesLanguageModel` [packages/openai/package.json:37-49](). For details, see [OpenAI Provider - Responses API](#3.2) and [OpenAI Provider - Chat Completions, Images, and Audio](#3.3).
- **Anthropic Provider**: Implemented via `AnthropicMessagesLanguageModel`, focusing on prompt caching, adaptive thinking, and provider-defined tools [packages/anthropic/package.json:37-49](). For details, see [Anthropic Provider](#3.4).
- **Google AI Providers**: Documented through `GoogleGenerativeAILanguageModel` for Gemini models, supporting safety settings, thinking configurations, and grounding metadata [packages/google/package.json:37-49](). For details, see [Google AI Providers (Generative AI and Vertex AI)](#3.5).

Sources: [packages/openai/package.json:37-49](), [packages/anthropic/package.json:37-49](), [packages/google/package.json:37-49]()

## Cloud Platform and Gateway Providers

Cloud platform packages wrap base provider implementations with enterprise authentication layers, regional endpoints, and custom routing behaviors.

- **Azure OpenAI Provider**: Extends OpenAI functionality with Azure-specific authentication, API versioning, and Responses API support [packages/azure/package.json:36-43](). For details, see [Azure OpenAI Provider](#3.6).
- **Amazon Bedrock**: Implements AWS SigV4 signing over the Converse API, supporting Anthropic and other foundation models [packages/amazon-bedrock/package.json:38-55](). For details, see [Mistral, Cohere, Amazon Bedrock, and Additional Providers](#3.8).
- **Vercel AI Gateway**: Provides unified routing via `GatewayModelId`, spend reporting, and OIDC auth [packages/google-vertex/package.json:86-93](). For details, see [Vercel AI Gateway](#3.11).

Sources: [packages/azure/package.json:36-43](), [packages/amazon-bedrock/package.json:38-55]()

## OpenAI-Compatible and Specialized Providers

- **OpenAI-Compatible Bridge**: Integrates providers like xAI, Fireworks, Cerebras, TogetherAI, DeepInfra, and DeepSeek via shared streaming and tool-handling logic [packages/google-vertex/package.json:86-93](). For details, see [OpenAI-Compatible Providers (xAI, Fireworks, Cerebras, TogetherAI, DeepInfra, DeepSeek)](#3.7).
- **Mistral, Cohere, and Audio Providers**: Support for Mistral models, Cohere citations/reranking, and media/audio models [packages/amazon-bedrock/package.json:38-55](). For details, see [Mistral, Cohere, Amazon Bedrock, and Additional Providers](#3.8).

Sources: [packages/google-vertex/package.json:86-93](), [packages/amazon-bedrock/package.json:38-55]()

## Common Infrastructure, Adapters, and Observability

- **Provider-Utils**: Shared utilities such as `postJsonToApi`, response validation, schema validation, and secure downloads [packages/google/CHANGELOG.md:160-165](). For details, see [Provider-Utils and Common Infrastructure](#3.9).
- **Framework Adapters**: LangChain and LlamaIndex integration layers [pnpm-lock.yaml:149-177](). For details, see [LangChain and LlamaIndex Adapters](#3.10).
- **Observability Integrations**: Third-party tracing and telemetry handlers connecting to OpenTelemetry [packages/google-vertex/package.json:86-93](). For details, see [Observability Integrations](#3.12).

Sources: [packages/google/CHANGELOG.md:160-165](), [pnpm-lock.yaml:149-177]()

---

