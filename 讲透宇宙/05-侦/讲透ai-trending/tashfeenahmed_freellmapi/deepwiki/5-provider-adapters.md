<!-- source: DeepWiki mcp.deepwiki.com · repo tashfeenahmed/freellmapi · page 5 Provider Adapters · fetched 2026-11-19 -->

# Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/providers/01-supported-platforms.md](docs/en/providers/01-supported-platforms.md)
- [docs/en/providers/04-recurring-credit-gateways.md](docs/en/providers/04-recurring-credit-gateways.md)
- [docs/en/providers/OVERVIEW.md](docs/en/providers/OVERVIEW.md)
- [docs/zh-cn/providers/01-supported-platforms.md](docs/zh-cn/providers/01-supported-platforms.md)
- [docs/zh-cn/providers/04-recurring-credit-gateways.md](docs/zh-cn/providers/04-recurring-credit-gateways.md)
- [docs/zh-cn/providers/OVERVIEW.md](docs/zh-cn/providers/OVERVIEW.md)
- [server/src/__tests__/providers/google.test.ts](server/src/__tests__/providers/google.test.ts)
- [server/src/__tests__/providers/openai-compat.test.ts](server/src/__tests__/providers/openai-compat.test.ts)
- [server/src/__tests__/providers/recurring-credit-gateways.test.ts](server/src/__tests__/providers/recurring-credit-gateways.test.ts)
- [server/src/providers/aihorde.ts](server/src/providers/aihorde.ts)
- [server/src/providers/base.ts](server/src/providers/base.ts)
- [server/src/providers/cloudflare.ts](server/src/providers/cloudflare.ts)
- [server/src/providers/cohere.ts](server/src/providers/cohere.ts)
- [server/src/providers/electronhub.ts](server/src/providers/electronhub.ts)
- [server/src/providers/google.ts](server/src/providers/google.ts)
- [server/src/providers/openai-compat.ts](server/src/providers/openai-compat.ts)

</details>



The **Provider Adapter** layer serves as the translation and normalization tier between FreeLLMAPI's internal routing engine and the diverse APIs of various LLM providers [docs/en/providers/01-supported-platforms.md:1-12](). By implementing a unified interface, the system can treat heterogeneous services (like Google Gemini's native format, Cloudflare Workers AI, and standard OpenAI endpoints) as interchangeable components in a fallback chain.

### Provider Registry Pattern

FreeLLMAPI uses a registry pattern to manage available platforms across its supported ecosystem. Each platform is associated with a specific implementation of the `BaseProvider` class [server/src/providers/base.ts:1-154]().

*   **Registry Initialization**: The providers map serves as the central lookup table for supported platforms [server/src/providers/index.ts:12-174]().
*   **Registration**: Providers are instantiated and registered during server startup with platform-specific configuration like custom timeouts or headers [server/src/providers/index.ts:14-174]().
*   **Resolution**: The routing engine and key management routes use the `Platform` type to retrieve the appropriate adapter at runtime [server/src/routes/keys.ts:7]().

For detailed information on registry internals, model discovery, tombstoning, and custom endpoints, see [Provider Registry & Custom Providers](#5.3).

Sources: [server/src/providers/index.ts:12-174](), [server/src/routes/keys.ts:7](), [server/src/providers/base.ts:1-154]()

### The BaseProvider Interface

All adapters extend the `BaseProvider` abstract class, which defines the contract for chat completions, streaming, and key validation.

| Method / Property | Description |
| :--- | :--- |
| `chatCompletion` | Executes a non-streaming chat request and returns a normalized `ChatCompletionResponse` [server/src/providers/base.ts:100-154](). |
| `streamChatCompletion` | Returns an `AsyncGenerator` yielding `ChatCompletionChunk` objects for SSE streaming [server/src/providers/base.ts:100-154](). |
| `validateKey` | Probes the provider's API endpoint to check key health and report validation status [server/src/providers/base.ts:131-147](). |
| `readSseStream` | A utility for parsing Server-Sent Events with inactivity timeouts and first-byte grace budgets [server/src/providers/base.ts:1-14](). |
| `keyless` | A boolean flag indicating if the provider supports anonymous access (e.g., Kilo, OVH, AI Horde) [server/src/providers/aihorde.ts:65-72](). |

Sources: [server/src/providers/base.ts:1-154](), [server/src/providers/aihorde.ts:65-72]()

### Entity Mapping: Code to Logic

The following diagrams bridge natural language system descriptions to concrete code entities within the codebase.

#### Provider Registry Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P1["Google Gemini"]
        P2["NVIDIA NIM"]
        P3["Cohere"]
        P4["Cloudflare Workers AI"]
        P5["AI Horde"]
        P6["OpenAI-Compatible (Generic)"]
        P7["Custom OpenAI Endpoint"]
    end

    subgraph "CodeEntitySpace"
        Registry["providersMap"]
        Base["BaseProvider"]
        
        Google["GoogleProvider"]
        OpenAICompat["OpenAICompatProvider"]
        Cohere["CohereProvider"]
        Cloudflare["CloudflareProvider"]
        AIHorde["AIHordeProvider"]
    end

    P1 --> Google
    P2 --> OpenAICompat
    P3 --> Cohere
    P4 --> Cloudflare
    P5 --> AIHorde
    P6 --> OpenAICompat
    P7 --> OpenAICompat

    Google -- "extends" --> Base
    OpenAICompat -- "extends" --> Base
    Cohere -- "extends" --> Base
    Cloudflare -- "extends" --> Base
    AIHorde -- "extends" --> Base

    Google -- "register" --> Registry
    OpenAICompat -- "register" --> Registry
    Cohere -- "register" --> Registry
    Cloudflare -- "register" --> Registry
    AIHorde -- "register" --> Registry
```
Sources: [server/src/providers/openai-compat.ts:67-106](), [server/src/providers/google.ts:10-15](), [server/src/providers/cloudflare.ts:26-36]()

#### Request Execution Flow
```mermaid
sequenceDiagram
    participant R as "routingEngine"
    participant P as "ProviderRegistry"
    participant A as "BaseProviderAdapter"
    participant U as "UpstreamAPI"

    R->>P: "resolveProvider(platform)"
    P-->>R: "Instance of BaseProvider"
    R->>A: "chatCompletion(apiKey, messages, modelId, options)"
    A->>A: "fetchWithTimeout()"
    A->>U: "HTTP POST (Provider Endpoint)"
    U-->>A: "Raw JSON or SSE Stream"
    A->>A: "recordQuotaObservationsFromResponse()"
    A-->>R: "Normalized ChatCompletionResponse"
```
Sources: [server/src/providers/openai-compat.ts:157-223](), [server/src/providers/cloudflare.ts:52-106](), [server/src/services/provider-quota.ts:1-100]()

### Specialized Provider Implementations

While a vast majority of registered platforms ride directly on the `OpenAICompatProvider` base class [docs/en/providers/01-supported-platforms.md:1-12](), several providers require dedicated native subclasses to handle unique payload structures, authentication formats, or protocol quirks:

*   **OpenAI-Compatible Provider (Base Class)**: Powers the majority of integrated platforms (Groq, Mistral, Cerebras, OpenRouter, etc.). This class handles common OpenAI-compatible API interactions, including request preparation, SSE streaming, tool-call rescue, and response normalization. It also includes logic for keyless support and platform-specific quirks like Moonshot's `partial` prefill flag [server/src/providers/openai-compat.ts:77-116](). For details, see [OpenAI-Compatible Provider (Base Class)](#5.1).
*   **Google Gemini Provider**: Implements native Gemini wire-format translation, multimodal input conversion, and `thoughtSignature` caching. It handles the specific requirements of the Gemini API, such as `systemInstruction` translation and streaming SSE deduplication. For details, see [Google Gemini Provider](#5.2).
*   **Cloudflare Workers AI**: Handles compound credential parsing (`account_id:api_token`), message content flattening, and extended timeouts for reasoning models [server/src/providers/cloudflare.ts:26-50]().
*   **Cohere**: Sanitizes JSON-Schema parameters for compatibility with Cohere's OpenAI-compatible endpoint, stripping unsupported keys like `additionalProperties` and `$schema` [server/src/providers/cohere.ts:15-30]().
*   **AI Horde**: Manages queued execution, token usage estimation from kudos, and anonymous sentinel key support. It also normalizes OpenAI parameters that the AI Horde proxy rejects, such as `max_tokens` and `stop` format [server/src/providers/aihorde.ts:13-42]().
*   **ElectronHub & Experiential Labs**: Manages shared weekly/monthly credit pools and handles specific proxy-error banners or model sampling compatibility [docs/en/providers/04-recurring-credit-gateways.md:1-40]().

Sources: [docs/en/providers/01-supported-platforms.md:1-52](), [server/src/providers/cloudflare.ts:26-50](), [server/src/providers/cohere.ts:15-30](), [server/src/providers/aihorde.ts:13-42](), [docs/en/providers/04-recurring-credit-gateways.md:1-40](), [server/src/providers/openai-compat.ts:77-116]()

---

